"""A18 (saver_atari/PLAN.md, commit 3646252, filed before any of its numbers): open audit items R2, R3, R5 part, R10, R11, P5 part, P9 on
the stored A16/A16k/A16n arrays. Exploratory, report-only, no pick. a16_steploc.py's load, retall, top and hboot_counts run unchanged (its
source is read up to the dev/fresh branch, as a16k.py and a17_cheapflags.py do). A17's absG, Gpos and dGi flags are rebuilt exactly as
a17_cheapflags.block (rng 20261206); every new signal and draw uses rng 20261207. Sanity first: dG card 5 at 31% repeats RESULT_a16/a16k/
a16n and A17 absG on Qbert fresh to 0.1 point, else exit 2 before any A18 number. Reads only out/*/run*.npz. No agent logs.
Writes saver_atari/RESULT_a18_audit.md."""
import hashlib, os, sys, time
import numpy as np, scipy
from scipy.stats import binomtest, spearmanr, ttest_rel
D = os.path.dirname(os.path.abspath(__file__)); A16 = f'{D}/a16_steploc.py'
src = open(A16).read().split("\nif BLOCK == 'dev':")[0]
sys.argv = ['a16_steploc.py', 'fresh']; g = {'__name__': 'a16_steploc'}; exec(compile(src, A16, 'exec'), g)
OUT, H, GAMMA, LAM, RATES, load, retall, top, hboot_counts = (g[k] for k in
    ('OUT', 'H', 'GAMMA', 'LAM', 'RATES', 'load', 'retall', 'top', 'hboot_counts'))
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
assert sha(A16).startswith('82d52a77'), 'a16_steploc.py is not the A16 version (82d52a77)'
NB, BATCH, DRAWS = 4000, 32, 4000
NAME = dict(dG='dG, shared noise (2.0x)', dGi='dGi, live form (2.0x)', dG0='dG0, dG with critic values set to 0 (2.0x)',
            dN='dN, same model, two noises (2.0x)', dGinv='dGinv = -dG, inverted (2.0x)', dGthr='dGthr, dG > fixed Qbert-DEV threshold (2.0x)',
            absG='absG = abs(G^WE_k) (1.0x)', Gpos='Gpos = G^WE_k (1.0x)', pr='pr = p(+1)+p(-1) (1.0x)', prfut='prfut (1.0x)',
            h='h, reward-head entropy (1.0x)', rnd='random (reference)', step='step index (reference)', oracle='oracle, top 31% of e_k (reference)')
# label, game, sub, live-form dir (dGi), second-noise A dir (dN), reference card 5 at 31% (%), its file
BLOCKS = (('Qbert DEV', 'qbert', 'a15dev', None, 'qbert_a16n_a15dev', -44.1, 'RESULT_a16.md'),
          ('Qbert fresh', 'qbert', 'a15fresh', None, 'qbert_a16n_a15fresh', -50.9, 'RESULT_a16.md'),
          ('Boxing fresh', 'boxing', 'a15fresh', None, None, -25.3, 'RESULT_a16.md'),
          ('Krull K1', 'krull', 'a16k1', None, None, -25.0, 'RESULT_a16k.md'),
          ('Krull K2', 'krull', 'a16k2', None, None, -28.5, 'RESULT_a16k.md'),
          ('Qbert fresh, live dG form (A16n)', 'qbert', 'a15fresh', 'qbert_a16n_a15fresh', 'qbert_a16n_a15fresh', -48.1, 'RESULT_a16n.md'))
ABSG_QF = -38.3   # A17 absG card 5 at 31% vs WE, Qbert fresh (RESULT_cheapflags.md l54)


def disc(x):   # sum_{j>=k} gamma^(j-k) x_j over the window, no critic
    o = x.copy()
    for k in reversed(range(H - 1)): o[:, k] += GAMMA * o[:, k + 1]
    return o


def retl(r, V, lam):   # retall with a per-step lambda [N, H] (live compute_lambda_returns with tau)
    G, out = V[:, H].copy(), np.empty(r.shape)
    for k in reversed(range(H)):
        G = r[:, k] + GAMMA * ((1 - lam[:, k]) * V[:, k + 1] + lam[:, k] * G); out[:, k] = G
    return out


def block(game, sub, live, noise):
    rng = np.random.default_rng(20261109); R = load(game, sub, rng)   # A16 flags and rng sequence, unchanged
    r2, add = np.random.default_rng(20261206), {}                     # A17 stream, unchanged
    r3 = np.random.default_rng(20261207)                              # A18 stream
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); GW = retall(z['pp_WE'] - z['pm_WE'], z['V_WE'])
        S = dict(absG=np.abs(GW), Gpos=GW)
        if live:
            y = np.load(f'{OUT}/{live}/run{p}.npz')
            assert np.array_equal(z['episode'], y['episode']) and np.array_equal(z['t0'], y['t0']), f'run {p}: live windows differ'
            S['dGi'] = np.abs(retall(y['pp_Ai'] - y['pm_Ai'], y['V_Ai']) - GW)
        add.setdefault('chk', []).append(np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - GW))
        for s, v in S.items():
            add.setdefault(f's_{s}', []).append(v)
            for rate in RATES: add.setdefault(f'f_{s}_{rate}', []).append(top(v, rate, r2))   # A17 flags per run
        rhA, rhW, V0 = z['pp_A'] - z['pm_A'], z['pp_WE'] - z['pm_WE'], np.zeros_like(z['V_WE'])
        X = dict(dG0=np.abs(retall(rhA, V0) - retall(rhW, V0)))
        if noise:
            y = np.load(f'{OUT}/{noise}/run{p}.npz')
            assert np.array_equal(z['episode'], y['episode']) and np.array_equal(z['t0'], y['t0']), f'run {p}: noise windows differ'
            X['dN'] = np.abs(retall(rhA, z['V_A']) - retall(y['pp_Ai'] - y['pm_Ai'], y['V_Ai']))
        X['dGinv'] = -add['chk'][-1]
        for s, v in X.items():
            add.setdefault(f's_{s}', []).append(v); add.setdefault(f'f_{s}_0.31', []).append(top(v, 0.31, r3))
        add.setdefault('r_true', []).append(z['r_true'])
    add = {k: np.concatenate(v) for k, v in add.items()}
    assert np.array_equal(add.pop('chk'), R['s_dG']), 'alignment: G^WE here is not the G^WE inside A16 dG'
    R.update(add); return R, r3


def tools(R):
    N = len(R['p']); C, ci = hboot_counts(R['p'], R['cl'], DRAWS, 20261108); runs = [R['p'] == p for p in range(5)]
    cs = lambda x: np.bincount(ci, x, minlength=C.shape[1])
    one, hh = np.ones(N), np.full(N, float(H))

    def rel(num, den, n0, d0):   # a17 rel: point, lo, hi, per run, draws
        v = (C @ cs(num)) / (C @ cs(den)) / ((C @ cs(n0)) / (C @ cs(d0))) - 1
        f = lambda m: num[m].sum() / den[m].sum() / (n0[m].sum() / d0[m].sum()) - 1
        return f(np.ones(N, bool)), np.quantile(v, .025), np.quantile(v, .975), [f(m) for m in runs], v

    def card5(e, f, base=None):   # drop flagged steps; vs WE (all steps) or vs another mask
        kp = ~f; kb = np.ones_like(f) if base is None else ~base
        return rel((e * kp).sum(1), kp.sum(1).astype(float), (e * kb).sum(1), kb.sum(1).astype(float))

    def allsteps(c, e):   # error over all steps, c vs e
        return rel(c.sum(1), hh, e.sum(1), hh)

    def ratio(num, den):   # sum num / sum den, as a value (not a change)
        t = rel(num, den, one, one); return (t[0] + 1, t[1] + 1, t[2] + 1, [x + 1 for x in t[3]], t[4] + 1)

    W = C[:, ci]   # bootstrap window weights [draws, N]

    def ap(score, lab, rng):   # average precision per run against lab; run AP weighted by drawn windows
        pts, num, den = [], np.zeros(DRAWS), np.zeros(DRAWS)
        for p in range(5):
            m = np.flatnonzero(R['p'] == p); s = score[m].ravel(); y = lab[m].ravel().astype(float)
            o = np.lexsort((rng.random(s.size), -s)); yo, wi = y[o], np.repeat(m, H)[o]
            pts.append(float((yo * np.cumsum(yo) / np.arange(1, yo.size + 1)).sum() / yo.sum()))
            apr = np.empty(DRAWS)
            for a in range(0, DRAWS, 500):
                w = W[a:a + 500][:, wi]; wy = w * yo; tp, al = np.cumsum(wy, 1), np.cumsum(w, 1)
                apr[a:a + 500] = (wy * np.divide(tp, al, out=np.zeros_like(tp), where=al > 0)).sum(1) / np.maximum(wy.sum(1), 1e-12)
            wr = W[:, m].sum(1); num += wr * apr; den += wr
        v = num / den
        return float(np.mean(pts)), np.quantile(v, .025), np.quantile(v, .975), pts, v
    return rel, card5, allsteps, ratio, ap, runs


pc = lambda t: f'{100 * t[0]:+.1f}% [{100 * t[1]:+.1f}, {100 * t[2]:+.1f}]'
pt = lambda t: f'{100 * t[0]:+.1f} [{100 * t[1]:+.1f}, {100 * t[2]:+.1f}]'
pv = lambda t: f'{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]'
runs_s = lambda t: ' '.join(f'{100 * x:+.1f}' for x in t[3])
minus = lambda c, r: (c[0] - r[0], np.quantile(c[4] - r[4], .025), np.quantile(c[4] - r[4], .975), [a - b for a, b in zip(c[3], r[3])])

# ---- load every block, then sanity: no A18 number before these pass
t0 = time.time(); state, sanity, fail, thr = [], [], [], None
for lab, game, sub, live, noise, ref_pct, rfile in BLOCKS:
    R, r3 = block(game, sub, live, noise); ref = 'dGi' if live else 'dG'
    dl = float(np.abs(np.abs(retl(R['rs'], R['V'], np.full(R['e'].shape, LAM)) - R['T']) - R['e']).max())   # retall mixes float32 terms
    print(f'{lab}: max |retl(constant lambda) - A16 unit| {dl:.2e}', flush=True); sanity.append(f'{lab}: per-step-lambda return with constant lambda repeats e_k, max difference {dl:.1e} (float32 rounding in retall)')
    assert dl < 1e-4, 'retl with constant lambda is not the A16 unit'
    rel, card5, allsteps, ratio, ap, runs = tools(R)
    checks = [(ref, ref_pct, rfile)] + ([('absG', ABSG_QF, 'RESULT_cheapflags.md l54')] if lab == 'Qbert fresh' else [])
    for s, want, wf in checks:
        c = card5(R['e'], R[f'f_{s}_0.31']); ok = abs(100 * c[0] - want) < 0.1
        line = f'{lab}: {s} card 5 at 31% vs WE {100 * c[0]:+.3f}% (per run {runs_s(c)}); reference {want:+.1f}% ({wf}): {"PASS" if ok else "FAIL"}'
        print('SANITY', line, flush=True); sanity.append(line)
        if not ok: fail.append(line)
    if lab == 'Qbert DEV': thr = float(np.quantile(R['s_dG'], 0.69))   # dGthr: 69th percentile of dG pooled over Qbert DEV
    state.append((lab, game, sub, live, noise, ref, R, r3, rel, card5, allsteps, ratio, ap, runs))
if fail:
    print('SANITY FAIL, stop: no A18 number computed, no result written'); sys.exit(2)
print(f'sanity PASS ({time.time() - t0:.0f} s); dGthr threshold {thr:.5f}', flush=True)

# ---- A18 numbers
res = []
for lab, game, sub, live, noise, ref, R, r3, rel, card5, allsteps, ratio, ap, runs in state:
    N, e = len(R['p']), R['e']; O = R['f_oracle_0.31']; VT = np.abs(R['V'][:, :H] - R['T'])
    if not live: R['s_dGthr'] = R['s_dG']; R['f_dGthr_0.31'] = R['s_dG'] > thr
    rows = [ref, 'dG0'] + (['dN'] if noise else []) + ['dGinv'] + ([] if live else ['dGthr']) + ['absG', 'Gpos', 'pr', 'prfut', 'h', 'rnd', 'step', 'oracle']
    e0 = np.abs(disc(R['rs']) - disc(R['r_true']))   # R10 unit
    print(f'=== {lab}: {N} windows; WE per-target error {e.mean():.4f}; no-bootstrap WE error e0 {e0.mean():.4f}', flush=True)
    fr = R[f'f_{ref}_0.31']; chg_ref = allsteps(np.where(fr, VT, e), e); out = {}
    for s in rows:   # (a) R2 and (c) R10 per signal
        f = R[f'f_{s}_0.31']; c = np.where(f, VT, e)
        a = None if s == 'dGthr' else ap(R[f's_{s}'], O, r3)
        prc = ratio((f & O).sum(1).astype(float), f.sum(1).astype(float))
        chg = allsteps(c, e)
        out[s] = dict(ap=a, prec=prc, share=float(f.mean()), c5=card5(e, f), chg=chg, chg_raw=float(c.mean()), dchg=minus(chg, chg_ref), c5e0=card5(e0, f))
        print(f'{lab} {s}: flag share {f.mean():.3f}; AP {pv(a) if a else "-"}; precision@31 {pv(prc)}; card5 {pc(out[s]["c5"])}; '
              f'charged {c.mean():.4f} {pc(chg)} minus {ref} {pt(out[s]["dchg"])}; R10 card5 {pc(out[s]["c5e0"])}', flush=True)
    r10 = dict(WE=out[ref]['c5e0'], rnd=card5(e0, fr, R['f_rnd_0.31']), step=card5(e0, fr, R['f_step_0.31']), share=float((e0 * fr).sum() / e0.sum()))
    print(f'{lab} R10 {ref}: vs WE {pc(r10["WE"])}; vs rnd {pc(r10["rnd"])}; vs step {pc(r10["step"])}; e0 share {r10["share"]:.3f}', flush=True)
    # (b) P9 calibration
    sc = R[f's_{ref}']; dec = np.empty(e.shape, int); rho = []
    for m in runs:
        s = sc[m].ravel(); o = np.lexsort((r3.random(s.size), s)); rk = np.empty(s.size, int); rk[o] = np.arange(s.size)
        dec[m] = (rk * 10 // s.size).reshape(-1, H); rho.append(float(spearmanr(s, e[m].ravel())[0]))
    rho_pool = float(spearmanr(sc.ravel(), e.ravel())[0])
    decs = []   # (mean e_k in decile q with bootstrap, its ratio to the block mean)
    for q in range(10):
        d = ratio((e * (dec == q)).sum(1), (dec == q).sum(1).astype(float)); decs.append((d, d[0] / e.mean()))
    print(f'{lab} P9 {ref}: Spearman per run {" ".join(f"{x:.3f}" for x in rho)}, mean {np.mean(rho):.3f}, pooled {rho_pool:.3f}; deciles mean e '
          + ' '.join(f'{d[0]:.3f}' for d, _ in decs), flush=True)
    # (d) R11 dG-form rivals, nothing dropped
    tau = np.ones(e.shape)
    for m in runs:
        ix = np.flatnonzero(m)
        for b in range(0, len(ix), BATCH):
            w = ix[b:b + BATCH]; md = np.median(sc[w], axis=0); tau[w] = np.where(sc[w] > md, md / np.where(sc[w] > md, sc[w], 1.), 1.)
    tau_s = tau.copy()
    for m in runs: tau_s[m] = r3.permutation(tau[m].ravel()).reshape(-1, H)
    riv = {}
    for k, lam in (('trunc', LAM * ~fr), ('trunc_rnd', LAM * ~R['f_rnd_0.31']), ('lucid', LAM * tau), ('lucid_shuf', LAM * tau_s)):
        er = np.abs(retl(R['rs'], R['V'], lam.astype(float)) - R['T']); riv[k] = (float(er.mean()), allsteps(er, e))
    riv['d_trunc'], riv['d_lucid'] = minus(riv['trunc'][1], riv['trunc_rnd'][1]), minus(riv['lucid'][1], riv['lucid_shuf'][1])
    riv['tau_mean'] = float(tau.mean())
    print(f'{lab} R11: trunc-{ref} {riv["trunc"][0]:.4f} {pc(riv["trunc"][1])}; random trunc {riv["trunc_rnd"][0]:.4f} {pc(riv["trunc_rnd"][1])}; minus {pt(riv["d_trunc"])}; '
          f'lucid-{ref} {riv["lucid"][0]:.4f} {pc(riv["lucid"][1])}; shuffled tau {riv["lucid_shuf"][0]:.4f} {pc(riv["lucid_shuf"][1])}; minus {pt(riv["d_lucid"])}; '
          f'mean tau {riv["tau_mean"]:.3f}; {ref} mask charged {pc(chg_ref)}', flush=True)
    # R3 run-level tests, dG (dGi live) card 5 at 31% vs WE
    kp = ~fr; mk = np.array([(e[m] * kp[m]).sum() / kp[m].sum() for m in runs]); wk = np.array([e[m].mean() for m in runs])
    k5 = int((mk < wk).sum()); tt2, tt1 = ttest_rel(mk, wk), ttest_rel(mk, wk, alternative='less')
    r3t = dict(m=mk, w=wk, t=float(tt2.statistic), p2=float(tt2.pvalue), p1=float(tt1.pvalue), k=k5,
               s2=float(binomtest(k5, 5, .5).pvalue), s1=float(binomtest(k5, 5, .5, alternative='greater').pvalue), boot=out[ref]['c5'])
    print(f'{lab} R3 {ref}: per run masked {" ".join(f"{x:.4f}" for x in mk)} vs WE {" ".join(f"{x:.4f}" for x in wk)}; paired t {r3t["t"]:.2f} df 4 '
          f'p two-sided {r3t["p2"]:.4f} one-sided {r3t["p1"]:.4f}; sign {k5}/5 p two-sided {r3t["s2"]:.4f} one-sided {r3t["s1"]:.4f}; bootstrap {pc(r3t["boot"])}', flush=True)
    res.append(dict(lab=lab, game=game, sub=sub, live=live, noise=noise, ref=ref, N=N, bar=float(e.mean()), bar0=float(e0.mean()), rows=rows, out=out,
                    r10=r10, rho=rho, rho_pool=rho_pool, decs=decs, riv=riv, r3=r3t))

# ---- RESULT_a18_audit.md
job, commit = os.environ.get('SLURM_JOB_ID', 'none'), os.environ.get('COMMIT', 'unknown')
L = ['# RESULT A18: open audit items on the stored arrays (exploratory, report-only, no pick)',
     '**Exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A18). Offline proxy (critic-target error of the epoch-1000 agent), not agent score.**',
     f'Plan: saver_atari/PLAN.md A18 (commit 3646252, filed 2026-12-06T23:13:20+04:00, before any of these numbers existed). Job {job} on {os.uname()[1]}, '
     f'{time.strftime("%Y-%m-%dT%H:%M:%S%z")}, log joblogs/a18_audit_{job}.out; repo commit {commit}.',
     f'Script saver_atari/a18_audit.py sha256 {sha(os.path.abspath(__file__))}; it runs a16_steploc.py (sha256 {sha(A16)}) load, retall, top and',
     f'hboot_counts unchanged. Python {sys.executable}, numpy {np.__version__}, scipy {scipy.__version__}.',
     f'Data (stored arrays, nothing new generated): {OUT}/ qbert_a15dev, qbert_a15fresh, boxing_a15fresh (A16), krull_a16k1, krull_a16k2 (A16k),',
     'qbert_a16n_a15dev and qbert_a16n_a15fresh (A16n: live dGi and the second-noise A rollout), each run0-4.npz. No agent log, wandb or runs/ file was read.',
     'Unit as A16: e_k = |G_k - T_k| of the WE rollout (sign-clipped reward points, lower is better), flags = top 31% of a signal per run.',
     'Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets. A16 flags (rng 20261109) for dG, h, pr, prfut, random, step,',
     'oracle; A17 flags (rng 20261206) for absG, Gpos, dGi; dG0, dN, dGinv flags, AP and decile tie-breaks and the tau shuffle from rng 20261207.',
     '', '## Sanity (run first; every line must pass before any A18 number is computed)'] + [f'- {x}' for x in sanity] + [
     f'- dGthr threshold = {thr:.5f} (69th percentile of dG, Qbert DEV pooled).',
     '', '## (a) R2 ranking metrics, lost-data charge, and (c) R10 target without critic bootstrap',
     'AP = average precision of the signal\'s ranking of a run\'s steps against the oracle label (top 31% of e_k in that run), mean over the 5 runs (chance 0.31,',
     'oracle 1). Precision at 31% = share of flagged steps inside the oracle top 31% (= recall; chance 0.31). Card 5 = mean e_k over kept steps, change vs WE.',
     'Charged = lost-data charge: a flagged step keeps no target, so skipping it leaves the critic at its own value (zero TD error, no gradient); its charged',
     'error is |V^WE_k - T_k|, kept steps keep e_k; mean over ALL steps: raw (change vs WE, no mask). "minus ref" = charged change minus the reference',
     'signal\'s, in points (positive = worse than the reference). R10 card 5: same drop as card 5 on e0_k = |G0_k - T0_k|, G0/T0 = discounted (gamma 0.985)',
     'sum of the WE sampled / true sign rewards over the rest of the window, no critic.']
for r in res:
    o, ref = r['out'], r['ref']
    L += ['', f'### {r["lab"]}: out/{r["game"]}_{r["sub"]}' + (f' + out/{r["live"]}' if r['live'] else '') + (f' (dN: out/{r["noise"]})' if r['noise'] and not r['live'] else ''),
          f'{r["N"]} windows; WE per-target error {r["bar"]:.4f}; WE no-bootstrap error e0 {r["bar0"]:.4f}. Reference = {ref}.', '',
          f'| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus {ref} (points) | R10 card 5 vs WE |',
          '|---|---|---|---|---|---|---|']
    for s in r['rows']:
        x = o[s]; nm = NAME[s] + (f', flags {100 * x["share"]:.1f}% of steps' if s == 'dGthr' else '')
        L.append(f'| {nm} | {pv(x["ap"]) if x["ap"] else "same ranking as dG"} | {pv(x["prec"])} | {pc(x["c5"])} | {x["chg_raw"]:.4f} ({pc(x["chg"])}) | '
                 + ('0 (reference)' if s == ref else pt(x['dchg'])) + f' | {pc(x["c5e0"])} |')
    q = r['r10']
    L += ['', f'R10, {ref} at 31% on e0: vs WE {pc(q["WE"])} (per run {runs_s(q["WE"])}); vs random 31% {pc(q["rnd"])}; vs step index 31% {pc(q["step"])}; '
          f'share of e0 on flagged steps {q["share"]:.3f}.']
L += ['', '## (b) P9 calibration: mean e_k by decile of the reference signal (deciles per run; D10 = largest signal)',
      'Raw mean e_k per decile pooled over runs [95%], and (x) its ratio to the block mean. Spearman rho(signal, e_k): per run, mean of 5, pooled over the block.', '',
      '| Block (ref) | Spearman per run | mean | pooled | ' + ' | '.join(f'D{i + 1}' for i in range(10)) + ' |', '|---|---|---|---|' + '---|' * 10]
for r in res:
    L.append(f'| {r["lab"]} ({r["ref"]}) | {" ".join(f"{x:.3f}" for x in r["rho"])} | {np.mean(r["rho"]):.3f} | {r["rho_pool"]:.3f} | '
             + ' | '.join(f'{d[0]:.3f} [{d[1]:.3f}, {d[2]:.3f}] ({x:.2f}x)' for d, x in r['decs']) + ' |')
L += ['', '## (d) R11 dG-form rivals (nothing dropped; error over ALL steps vs WE, raw (change))',
      'Truncate-ref: lambda_k = 0 at the reference signal\'s top-31% steps (each step\'s return stops at the next flagged step, which keeps r_k + gamma V_{k+1});',
      'control: the A16 random 31% flags. LucidWM-ref: tau_k = min(1, median of the signal over the 32 windows of its batch at step k / signal_k), lambda_k =',
      'lambda tau_k; control: the same tau values shuffled within each run. "minus" = rival change minus its control, points (negative = the signal helps).',
      'Last column: the reference mask\'s lost-data charged change from (a), the comparable all-step number for skipping.', '',
      '| Block (ref) | Truncate-ref | random truncate | minus | LucidWM-ref (mean tau) | shuffled tau | minus | mask, charged |', '|---|---|---|---|---|---|---|---|']
for r in res:
    v = r['riv']
    L.append(f'| {r["lab"]} ({r["ref"]}) | {v["trunc"][0]:.4f} ({pc(v["trunc"][1])}) | {v["trunc_rnd"][0]:.4f} ({pc(v["trunc_rnd"][1])}) | {pt(v["d_trunc"])} | '
             f'{v["lucid"][0]:.4f} ({pc(v["lucid"][1])}; tau {v["tau_mean"]:.3f}) | {v["lucid_shuf"][0]:.4f} ({pc(v["lucid_shuf"][1])}) | {pt(v["d_lucid"])} | '
             f'{r["out"][r["ref"]]["chg_raw"]:.4f} ({pc(r["out"][r["ref"]]["chg"])}) |')
L += ['Quoted, not recomputed: A16 card 4 (cut at the first dG flag in the window, later steps dropped) at 31% vs WE, Qbert fresh -45.3% [-59.8, -32.1]',
      '(RESULT_a16.md l45), Krull K2 -33.7% [-42.1, -25.2] (RESULT_a16k.md l25).',
      '', '## R3 run-level tests: reference card 5 at 31% vs WE (5 runs per block)',
      'Paired t-test (df 4) on per-run mean error, masked vs WE; exact sign test on the count of runs with masked < WE (5 of 5 gives two-sided 1/16,',
      'one-sided 1/32, the minimum). The per-run signs were already in RESULT_a16, a16k and a16n; these restate them as run-level tests.', '',
      '| Block (ref) | per-run mean error, masked / WE | paired t (df 4) | p two-sided | p one-sided | sign test | p two-sided | p one-sided | bootstrap (A16) |',
      '|---|---|---|---|---|---|---|---|---|']
for r in res:
    t = r['r3']
    L.append(f'| {r["lab"]} ({r["ref"]}) | ' + ' '.join(f'{a:.3f}/{b:.3f}' for a, b in zip(t['m'], t['w'])) +
             f' | {t["t"]:.2f} | {t["p2"]:.4f} | {t["p1"]:.4f} | {t["k"]}/5 | {t["s2"]:.4f} | {t["s1"]:.4f} | {pc(t["boot"])} |')
L += ['', '## Covered elsewhere: R5 event-proximity baseline and R14 (pr, prfut: RESULT_cheapflags.md, A17; repeated in table (a)).',
      '', '## Not computable from the stored arrays (cost estimates from job 410908: ~2 min per run for 40 episodes plus two plain rollouts)',
      '- P5 disagreement of two independently trained runs: one plain rollout per run with another run\'s denoiser and critic on the same windows; ~1 GPU-hour for 5 blocks.',
      '- P5 3-5 checkpoint snapshot ensemble (epochs 950-1000 are the only ones kept): 2-4 extra plain rollouts per run; ~1.5-2 GPU-hours for 5 blocks.',
      '- R5 dG against a single old checkpoint (epoch 950 alone): one plain rollout per run; ~1 GPU-hour for 5 blocks (can share the P5 job).',
      '- R10 full-episode return target: the npz keep only the 15 window rewards; re-collect the same episodes (collection repeats exactly, A16n) and store',
      '  full reward sequences; <1 GPU-hour for 5 blocks. R4 live estimator (independent noise) on Krull and Boxing: ~0.5 GPU-hour per block; mid-training',
      '  checkpoints were not kept, so "signal over training" needs new training runs or the logged dG_mean only.',
      '', '## Limits',
      'Offline proxy: critic-target error of the epoch-1000 agent; lower target error has not been shown to raise agent score. All blocks were read before',
      '(A16, A16k, A16n, A17); this is a re-score with new metrics, not a new confirmation. The charged metric assumes a skipped step leaves the critic at its',
      'own value; it does not model what the actor loses. The R10 target is truncated at the window end. Rows other than dGi in the live block equal Qbert fresh.']
open(f'{D}/RESULT_a18_audit.md', 'w').write('\n'.join(L) + '\n')
print(f'wrote {D}/RESULT_a18_audit.md ({time.time() - t0:.0f} s)'); print('done')
