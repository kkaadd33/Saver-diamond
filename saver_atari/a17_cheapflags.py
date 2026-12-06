"""A17 (saver_atari/PLAN.md, commit 24b00d6): cheap 1.0x flags vs dG on the stored A16/A16k/A16n arrays. Exploratory, report-only, no pick.
a16_steploc.py's load, retall, top, hboot_counts, auc_rows and seg_sim run unchanged (its source is read up to the dev/fresh branch, as a16k.py
does). score() repeats a16_steploc.analyse's metric lines: unit e_k = |G_k - T_k| vs WE, card 5, hboot 4000 draws seed 20261108, analysis rng
20261109. A16's own flags are used for dG, pr, prfut, random and step index; absG, Gpos (and dGi in the live block) take tie-breaks from a
separate rng (20261206), so no A16 flag changes. Sanity first: dG card 5 at 31% repeats RESULT_a16/a16k/a16n and pr on Qbert DEV repeats
-15.8% to 0.1 point, else exit 2 before any A17 number. Reads only out/*/run*.npz. No agent logs. Writes saver_atari/RESULT_cheapflags.md."""
import hashlib, os, sys, time
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); A16 = f'{D}/a16_steploc.py'
src = open(A16).read().split("\nif BLOCK == 'dev':")[0]
sys.argv = ['a16_steploc.py', 'fresh']; g = {'__name__': 'a16_steploc'}; exec(compile(src, A16, 'exec'), g)
OUT, H, RATES, load, retall, top, hboot_counts, auc_rows, seg_sim = (g[k] for k in
    ('OUT', 'H', 'RATES', 'load', 'retall', 'top', 'hboot_counts', 'auc_rows', 'seg_sim'))
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
assert sha(A16).startswith('82d52a77'), 'a16_steploc.py is not the A16 version (82d52a77)'
CHEAP = ('absG', 'Gpos', 'pr', 'prfut')
NAME = dict(absG='absG = abs(G^WE_k) (1.0x)', Gpos='Gpos = G^WE_k (1.0x)', pr='pr = p(+1)+p(-1) (1.0x)', prfut='prfut, pr summed forward (1.0x)',
            dG='dG, shared noise (2.0x, reference)', dGi='dGi, live form (2.0x, reference)', rnd='random (reference)', step='step index (reference)')
# label, game, sub, live-form dir, dG card 5 at 31% vs WE (%) in the RESULT file, that file
BLOCKS = (('Qbert DEV', 'qbert', 'a15dev', None, -44.1, 'RESULT_a16.md'), ('Qbert fresh', 'qbert', 'a15fresh', None, -50.9, 'RESULT_a16.md'),
          ('Boxing fresh', 'boxing', 'a15fresh', None, -25.3, 'RESULT_a16.md'), ('Krull K1', 'krull', 'a16k1', None, -25.0, 'RESULT_a16k.md'),
          ('Krull K2', 'krull', 'a16k2', None, -28.5, 'RESULT_a16k.md'),
          ('Qbert fresh, live dG form (A16n)', 'qbert', 'a15fresh', 'qbert_a16n_a15fresh', -48.1, 'RESULT_a16n.md'))
PR_DEV = -15.8   # pr card 5 at 31% vs WE, Qbert DEV, joblogs/a16_dev_381249.out line 63


def block(game, sub, live):
    rng = np.random.default_rng(20261109); R = load(game, sub, rng)   # A16 flags and rng sequence, unchanged
    r2, add = np.random.default_rng(20261206), {}                     # A17 signals: own tie-break stream
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); GW = retall(z['pp_WE'] - z['pm_WE'], z['V_WE'])   # G^WE as inside A16 dG
        S = dict(absG=np.abs(GW), Gpos=GW)
        if live:
            y = np.load(f'{OUT}/{live}/run{p}.npz')
            assert np.array_equal(z['episode'], y['episode']) and np.array_equal(z['t0'], y['t0']), f'run {p}: live windows differ'
            S['dGi'] = np.abs(retall(y['pp_Ai'] - y['pm_Ai'], y['V_Ai']) - GW)   # a16n_score.py dGi
        add.setdefault('chk', []).append(np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - GW))
        for s, v in S.items():
            add.setdefault(f's_{s}', []).append(v)
            for rate in RATES: add.setdefault(f'f_{s}_{rate}', []).append(top(v, rate, r2))   # flags per run
    add = {k: np.concatenate(v) for k, v in add.items()}
    assert np.array_equal(add.pop('chk'), R['s_dG']), 'alignment: G^WE here is not the G^WE inside A16 dG'
    R.update(add); return R, rng


def tools(R):
    N = len(R['p']); C, ci = hboot_counts(R['p'], R['cl'], 4000, 20261108); runs = [R['p'] == p for p in range(5)]
    cs = lambda x: np.bincount(ci, x, minlength=C.shape[1])

    def rel(num, den, n0, d0):   # a16_steploc.analyse rel, plus the bootstrap draws
        v = (C @ cs(num)) / (C @ cs(den)) / ((C @ cs(n0)) / (C @ cs(d0))) - 1
        f = lambda m: num[m].sum() / den[m].sum() / (n0[m].sum() / d0[m].sum()) - 1
        return f(np.ones(N, bool)), np.quantile(v, .025), np.quantile(v, .975), [f(m) for m in runs], v

    def card5(s, rate):   # a16_steploc.analyse card 5 vs WE
        e = R['e']; kp = ~R[f'f_{s}_{rate}']
        return rel((e * kp).sum(1), kp.sum(1).astype(float), e.sum(1), np.full(N, float(H)))
    return rel, card5, runs


pc = lambda t: f'{100 * t[0]:+.1f}% [{100 * t[1]:+.1f}, {100 * t[2]:+.1f}]'
pt = lambda t: f'{100 * t[0]:+.1f} [{100 * t[1]:+.1f}, {100 * t[2]:+.1f}]'
runs_s = lambda t: ' '.join(f'{100 * x:+.1f}' for x in t[3])

# ---- sanity first: no A17 number before these pass
t0 = time.time(); state, sanity, fail = [], [], []
for lab, game, sub, live, ref_pct, rfile in BLOCKS:
    R, rng = block(game, sub, live); rel, card5, runs = tools(R); ref = 'dGi' if live else 'dG'
    checks = [(ref, ref_pct, rfile)] + ([('pr', PR_DEV, 'joblogs/a16_dev_381249.out l63')] if (game, sub) == ('qbert', 'a15dev') else [])
    for s, want, wf in checks:
        c = card5(s, 0.31); ok = abs(100 * c[0] - want) < 0.1
        line = f'{lab}: {s} card 5 at 31% vs WE {100 * c[0]:+.3f}% (per run {runs_s(c)}); reference {want:+.1f}% ({wf}): {"PASS" if ok else "FAIL"}'
        print('SANITY', line, flush=True); sanity.append(line)
        if not ok: fail.append(line)
    state.append((lab, game, sub, live, ref, R, rng, rel, card5, runs))
if fail:
    print('SANITY FAIL, stop: no A17 number computed, no result written'); sys.exit(2)
print(f'sanity PASS ({time.time() - t0:.0f} s)', flush=True)

# ---- A17 table (metric lines as a16_steploc.analyse)
res = []
for lab, game, sub, live, ref, R, rng, rel, card5, runs in state:
    N, e = len(R['p']), R['e']
    sim = seg_sim(R['rs'], R['V'], R['T'], np.full(N, H), rng)   # same rng position as analyse (then the window label)
    lw = np.zeros(e.shape, bool); lw[np.arange(N)[:, None], np.lexsort((rng.random(e.shape), -e), axis=1)[:, :3]] = True   # top 3 of 15 per window
    print(f'=== {lab} ({game}_{sub}{", " + live if live else ""}): {N} windows; bar WE per-target error {e.mean():.4f}; seg-sim plain WE {sim:.4f}')
    rc, rows = card5(ref, 0.31), []
    for s in CHEAP + (ref, 'rnd', 'step'):
        sc = R[f's_{s}']; a = auc_rows(sc, lw, rng); ok = ~np.isnan(a)
        aw = [x + 1 for x in rel(np.where(ok, a, 0), ok.astype(float), np.ones(N), np.ones(N))[:3]]   # mean AUROC over windows, bootstrap
        kk = []   # within-k AUROC, label top 10% of e at that k in that run
        for m in runs:
            for k in range(H):
                ek = e[m, k]; lb = np.zeros(len(ek), bool); lb[np.argsort(-ek)[:max(1, round(.1 * len(ek)))]] = True
                kk.append(auc_rows(sc[m, k][None], lb[None], rng)[0])
        share = (e * R[f'f_{s}_0.31']).sum() / e.sum()
        c5 = {rate: card5(s, rate) for rate in RATES}; c = c5[0.31]; dv = c[4] - rc[4]
        dd = (c[0] - rc[0], np.quantile(dv, .025), np.quantile(dv, .975), [a - b for a, b in zip(c[3], rc[3])])
        print(f'{lab} {s}: within-window AUROC {aw[0]:.3f} [{aw[1]:.3f}, {aw[2]:.3f}]; within-k AUROC {np.nanmean(kk):.3f}; error share top 31% {share:.3f}')
        for rate in RATES: print(f'{lab} {s} rate {rate}: card5 vs WE {pc(c5[rate])} per run {runs_s(c5[rate])}')
        print(f'{lab} {s} minus {ref} at 31% (points): {pt(dd)} per run {runs_s(dd)}', flush=True)
        rows.append((s, aw, np.nanmean(kk), share, c5, dd))
    res.append((lab, game, sub, live, ref, N, e.mean(), rows))

# ---- RESULT_cheapflags.md
job, commit = os.environ.get('SLURM_JOB_ID', 'none'), os.environ.get('COMMIT', 'unknown')
L = ['# RESULT A17: cheap 1.0x flags vs dG (exploratory, report-only, no pick)',
     '**Exploratory baseline comparison. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A17). Offline proxy, not agent score.**',
     f'Plan: saver_atari/PLAN.md A17 (commit 24b00d6, filed before any of these numbers existed). Job {job} on {os.uname()[1]}, '
     f'{time.strftime("%Y-%m-%dT%H:%M:%S%z")}, log joblogs/a17_cheapflags_{job}.out; repo commit {commit}.',
     f'Script saver_atari/a17_cheapflags.py sha256 {sha(os.path.abspath(__file__))}; it runs a16_steploc.py (sha256 {sha(A16)}) load, retall, top,',
     f'hboot_counts, auc_rows and seg_sim unchanged. Python {sys.executable}, numpy {np.__version__}.',
     f'Data (stored arrays, nothing new generated): {OUT}/ qbert_a15dev, qbert_a15fresh, boxing_a15fresh (A16), krull_a16k1, krull_a16k2 (A16k),',
     'qbert_a16n_a15fresh (A16n live dGi), each run0-4.npz. No agent log, wandb or runs/ file was read.',
     'Unit as A16: per-step critic-target error e_k = |G_k - T_k| of the WE rollout (sign-clipped reward points, lower is better). Card 5 = drop',
     'the flagged steps (top x% of the signal per run) from the error; change vs WE in % of the WE per-target error (negative = less error).',
     '"minus dG" = signal change minus dG change at 31%, in percentage points, on the same bootstrap draws (positive = the signal leaves more',
     'error than dG; an interval including 0 means no difference shown). Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108;',
     'A16 analysis rng 20261109 (A16 flags for dG, pr, prfut, random, step unchanged); absG, Gpos and dGi tie-breaks from rng 20261206.',
     'Within-window AUROC: label = top 3 of 15 steps by e_k in the window, mean over windows (0.5 = chance). Within-k AUROC: label = top 10% of',
     'e_k among the run\'s windows at the same k, mean over runs and k. Error share: share of all e_k on the top 31% of steps (random about 0.31).',
     'G^WE_k = lambda-return of the WE rollout with expected reward p(+1) - p(-1) on the WE critic (the G^WE inside dG). 5 runs x 640 windows x 15 steps per block.',
     '', '## Sanity (run first; every line must pass before any A17 number is computed)'] + [f'- {x}' for x in sanity]
for lab, game, sub, live, ref, N, bar, rows in res:
    L += ['', f'## {lab}: out/{game}_{sub}' + (f' + out/{live}' if live else ''),
          f'{N} windows; bar: WE per-target error {bar:.4f}. Reference for "minus" = {ref}.', '',
          f'| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus {ref} at 31% (points) |',
          '|---|---|---|---|---|---|']
    for s, aw, kk, share, c5, dd in rows:
        L.append(f'| {NAME[s]} | {aw[0]:.3f} [{aw[1]:.3f}, {aw[2]:.3f}] | {kk:.3f} | {share:.3f} | {pc(c5[0.31])} | '
                 + ('0 (reference)' if s == ref else pt(dd)) + ' |')
    L += ['', '| Signal | card 5 at 10% vs WE | at 5% | at 2% |', '|---|---|---|---|']
    L += [f'| {NAME[s]} | {pc(c5[0.1])} | {pc(c5[0.05])} | {pc(c5[0.02])} |' for s, aw, kk, share, c5, dd in rows]
L += ['', '## Limits',
      'Offline proxy: critic-target error of the epoch-1000 agent; card 5 drops the flagged targets and does not charge for the lost data.',
      'Lower target error has not been shown to raise agent score. The blocks were all read before (A16, A16k, A16n); this is a re-score with',
      'new signals, not a new confirmation. Signal rows other than dGi in the live block equal the Qbert fresh rows (same WE arrays and flags).']
open(f'{D}/RESULT_cheapflags.md', 'w').write('\n'.join(L) + '\n')
print(f'wrote {D}/RESULT_cheapflags.md ({time.time() - t0:.0f} s)'); print('done')
