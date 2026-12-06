"""R6 equivalence harness (docs/plan_20261127/PUBLICATION_AUDIT.md R6). Runs one code tree's own main.py / Trainer, unchanged, on CPU
with a fixed seed and a tiny config, and records every logged metric, a digest of the full trainer state (agent, optimisers, LR
schedules, counters, dataset index) after every epoch, the collected episodes, and which modules and samplers were used.
The same file drives every tree. Usage: python r6_run.py <tree> <record.json> <hydra overrides...>"""
import hashlib
import json
import os
from pathlib import Path
import sys

TREE, RECORD, OVERRIDES = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
SEED = 1234

import numpy as np
import torch

torch.seed = lambda: SEED   # the official Trainer seeds with set_seed(torch.seed() % 10**9) and ignores common.seed
sys.path = [str(TREE / "src")] + [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]
os.chdir(TREE)   # hydra's original cwd: the Trainer copies src/ and scripts/ from here
import runpy   # noqa: E402
import trainer as T   # noqa: E402  (from TREE/src; main.py's "from trainer import Trainer" gets this patched module)


def digest(x) -> str:
    if isinstance(x, torch.Tensor):
        x = x.detach().cpu().contiguous()
        return f"{x.dtype}{tuple(x.shape)}:" + hashlib.sha256(x.numpy().tobytes()).hexdigest()[:20]
    if isinstance(x, np.ndarray):
        return f"np{x.dtype}{x.shape}:" + hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()[:20]
    if isinstance(x, (int, float, str, bool, type(None), np.generic)):
        return repr(x)
    return type(x).__name__   # functions etc. (e.g. LambdaLR lambdas): type only, never a memory address


def flatten(x, prefix=""):
    if isinstance(x, dict):
        for k in sorted(x, key=str):
            yield from flatten(x[k], f"{prefix}/{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, digest(x)


def to_py(v):
    if isinstance(v, torch.Tensor):
        v = v.detach().cpu()
        return v.item() if v.numel() == 1 else v.tolist()
    if isinstance(v, (np.ndarray, np.generic)):
        return v.tolist()
    return v if isinstance(v, (int, float, str, bool, type(None))) else repr(type(v))


rec = {"tree": str(TREE), "overrides": OVERRIDES, "seed": SEED, "torch": torch.__version__, "threads": torch.get_num_threads(),
       "env": {k: os.environ.get(k) for k in ("SAVER_ARM", "SAVER_IMAGINATION", "SAVER_RANDOM_FLAGS", "SAVER_SNAP_DIR", "PYTHONHASHSEED")},
       "logs": [], "states": [], "datasets": {}, "modules": {}, "rl_env": {}}
T.wandb_log = lambda logs, epoch: rec["logs"].extend([epoch, {k: to_py(v) for k, v in d.items()}] for d in logs)
_save, _run = T.Trainer.save_checkpoint, T.Trainer.run


def save_checkpoint(self):   # called at init (epoch 0) and after every epoch
    _save(self)
    rec["states"].append({"epoch": self.epoch, "digests": dict(flatten(self.state_dict()))})


def run(self):
    rec["trainer"] = self
    _run(self)


T.Trainer.save_checkpoint, T.Trainer.run = save_checkpoint, run
sys.argv = [str(TREE / "src" / "main.py")] + OVERRIDES
runpy.run_path(sys.argv[0], run_name="__main__")   # as "python src/main.py ...": hydra finds ../config from the file

t = rec.pop("trainer")
env = t.agent.actor_critic.env_loop.gi_frame.f_locals["env"]   # the WorldModelEnv the actor-critic trained in
rec["rl_env"] = {"type": type(env).__name__, "sampler": type(env.sampler).__name__, "shadow": repr(getattr(env, "shadow", None))}
for ds in (t.train_dataset, t.test_dataset):
    rec["datasets"][ds.name] = [dict(flatten({k: v for k, v in ds.load_episode(i).__dict__.items() if k != "info"}))
                                for i in range(ds.num_episodes)]
rec["modules"] = {n: getattr(sys.modules[n], "__file__", None) for n in sorted(sys.modules)
                  if n in ("trainer", "agent", "utils", "saver_sampler") or n.split(".")[0] in ("envs", "coroutines", "models", "data")}
rec["run_dir"] = next(o.split("=", 1)[1] for o in OVERRIDES if o.startswith("hydra.run.dir="))
RECORD.write_text(json.dumps(rec, indent=0))
print(f"R6 record written: {RECORD} ({len(rec['logs'])} log rows, {len(rec['states'])} states, sampler {rec['rl_env']['sampler']})")
