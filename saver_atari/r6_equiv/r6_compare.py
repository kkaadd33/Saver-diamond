"""R6: compare r6_run.py records of several trees against the official tree's record.
Usage: python r6_compare.py <work dir> <reference variant> <variant>...   Writes <work dir>/compare_vs_<reference>.json, prints a summary."""
import json
import math
from pathlib import Path
import sys

import torch

WORK, REF, VARIANTS = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
ATOL, RTOL = 1e-6, 1e-5   # tolerance for "equivalent within tolerance"; bitwise equality is reported separately
SKIP = ("duration",)       # wall-clock time, the only logged value that is not a function of seed and code


def load(v):
    return json.loads((WORK / f"{v}.json").read_text())


def cmp_values(a, b, where, out):
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            cmp_values(x, y, f"{where}[{i}]", out)
        return
    out["n"] += 1
    if a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b)):
        return
    num = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b))
    d = abs(a - b) if num else math.inf
    out["max_abs"] = max(out["max_abs"], d)
    out["first_inexact"] = out["first_inexact"] or f"{where}: {a!r} vs {b!r}"
    if not (num and d <= ATOL + RTOL * abs(b)):
        out["first_out_of_tol"] = out["first_out_of_tol"] or f"{where}: {a!r} vs {b!r}"


def cmp_logs(la, lb):
    out = dict(n=0, max_abs=0.0, first_inexact=None, first_out_of_tol=None, rows=(len(la), len(lb)))
    if len(la) != len(lb):
        out["first_out_of_tol"] = f"log rows {len(la)} vs {len(lb)}"
    for i, ((ea, da), (eb, db)) in enumerate(zip(la, lb)):
        if ea != eb or set(da) != set(db):
            out["first_out_of_tol"] = out["first_out_of_tol"] or f"row {i}: epoch/keys differ {ea} {sorted(set(da) ^ set(db))}"
            continue
        for k in sorted(da):
            if not k.endswith(SKIP):
                cmp_values(da[k], db[k], f"row {i} epoch {ea} {k}", out)
    return out


def cmp_states(sa, sb):
    out = dict(epochs=len(sa), first_diff=None, n_diff_paths=0, components_differing=[])
    for a, b in zip(sa, sb):
        da, db = a["digests"], b["digests"]
        diff = sorted(k for k in set(da) | set(db) if da.get(k) != db.get(k))
        if diff and out["first_diff"] is None:
            out["first_diff"] = f"epoch {a['epoch']}: {len(diff)} entries, first {diff[0]}"
            out["components_differing"] = sorted({"/".join(k.split("/")[1:3]) for k in diff})
        out["n_diff_paths"] += len(diff)
    if len(sa) != len(sb):
        out["first_diff"] = out["first_diff"] or f"states {len(sa)} vs {len(sb)}"
    return out


def tensors(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from tensors(v, f"{prefix}/{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from tensors(v, f"{prefix}[{i}]")
    elif isinstance(x, torch.Tensor) and x.is_floating_point():
        yield prefix, x


def max_abs_by_component(fa, fb):
    """Full-precision parameter (and optimiser) comparison of two saved checkpoints: max |a - b| per component."""
    ta = dict(tensors(torch.load(fa, map_location="cpu", weights_only=False)))
    tb = dict(tensors(torch.load(fb, map_location="cpu", weights_only=False)))
    res = {}
    for k in set(ta) | set(tb):
        p = k.split("/")   # state.pt: /agent/denoiser.x, /opt/denoiser/state/0/exp_avg; agent_epoch_*.pt: /denoiser.x
        comp = "agent/" + p[2].split(".")[0] if p[1] == "agent" else "/".join(p[1:3]) if p[1] in ("opt", "lr_sched") else p[1].split(".")[0]
        if k not in ta or k not in tb or ta[k].shape != tb[k].shape:
            res[comp] = math.inf
            continue
        res[comp] = max(res.get(comp, 0.0), (ta[k].double() - tb[k].double()).abs().max().item() if ta[k].numel() else 0.0)
    return dict(sorted(res.items()))


ref = load(REF)
summary = {"reference": REF, "atol": ATOL, "rtol": RTOL, "variants": {}}
for v in VARIANTS:
    r = load(v)
    s = {"tree": r["tree"], "env": r["env"], "rl_env": r["rl_env"],
         "modules_from_tree": all(f is None or f.startswith(r["tree"]) for f in r["modules"].values()),
         "saver_sampler_imported": "saver_sampler" in r["modules"],
         "logs": cmp_logs(ref["logs"], r["logs"]), "states": cmp_states(ref["states"], r["states"]),
         "datasets_identical": ref["datasets"] == r["datasets"],
         "episodes": {k: len(x) for k, x in r["datasets"].items()}}
    ra, rb = Path(ref["run_dir"]) / "checkpoints", Path(r["run_dir"]) / "checkpoints"
    s["params_max_abs_per_epoch"] = {f.stem: max(max_abs_by_component(f, rb / "agent_versions" / f.name).values())
                                     for f in sorted((ra / "agent_versions").glob("agent_epoch_*.pt"))}
    s["final_state_max_abs"] = max_abs_by_component(ra / "state.pt", rb / "state.pt")
    bitwise = s["logs"]["first_inexact"] is None and s["states"]["first_diff"] is None and s["datasets_identical"]
    within = s["logs"]["first_out_of_tol"] is None and s["datasets_identical"] and \
        max(s["final_state_max_abs"].values(), default=0) <= ATOL and max(s["params_max_abs_per_epoch"].values(), default=0) <= ATOL
    s["verdict"] = "bitwise identical" if bitwise else ("equivalent within tolerance" if within else
                   f"differs: first log difference {s['logs']['first_out_of_tol'] or s['logs']['first_inexact']}; first state difference {s['states']['first_diff']}")
    summary["variants"][v] = s
    print(f"== {v} vs {REF}: {s['verdict']}")
    print(f"   tree {r['tree']}  env {r['env']}  rl_env {r['rl_env']}  modules from tree {s['modules_from_tree']}  saver_sampler imported {s['saver_sampler_imported']}")
    print(f"   logs: rows {s['logs']['rows']}, values compared {s['logs']['n']}, max abs diff {s['logs']['max_abs']:.3g}, first inexact: {s['logs']['first_inexact']}")
    print(f"   states: {s['states']['epochs']} epochs, differing entries {s['states']['n_diff_paths']}, first: {s['states']['first_diff']}, components {s['states']['components_differing']}")
    print(f"   agent params max abs diff per epoch: {s['params_max_abs_per_epoch']}")
    print(f"   final state.pt max abs diff per component: {s['final_state_max_abs']}")
    print(f"   datasets identical: {s['datasets_identical']} {s['episodes']}")
(WORK / f"compare_vs_{REF}.json").write_text(json.dumps(summary, indent=1, default=str))
