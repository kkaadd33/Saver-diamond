"""Recompute C1 (SNAPSV vs A, relative LPIPS change) with the hierarchical bootstrap (runs, then episode clusters within
each drawn run), the stricter interval quoted in MASTER_PLAN Section 2 (AB 5.4). Same window rows as eval_saver.analyze();
also prints the written cluster bootstrap as a check that the rows match the reports. Report-only, decides nothing."""
import json, sys
import numpy as np

B = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
BUDGET, DRAWS = 0.3, 4000


def rows(game):
    A, S, run, cl = [], [], [], []
    for p in range(5):
        z = np.load(f'{B}/{game}/run{p}.npz'); col = {a: i for i, a in enumerate(z['arms'])}
        lpw = z['lpips'].mean(2)
        s = np.array([np.convolve(v, np.ones(3) / 3, mode='valid').max() for v in z['z_A']])
        flag = s >= np.quantile(s, 1 - BUDGET)
        a, snap = lpw[:, col['A']], lpw[:, col['SNAPALL']]
        A += list(a); S += list(np.where(flag, snap, a)); run += [p] * len(a); cl += list(p * 1000 + z['episode'].astype(int))
    return np.array(A), np.array(S), np.array(run), np.array(cl)


def ci(A, S, sets):
    v = np.array([S[i].sum() / A[i].sum() - 1 for i in sets]); return [float(np.quantile(v, .025)), float(np.quantile(v, .975))]


out = {}
for game in sys.argv[1:]:
    A, S, run, cl = rows(game)
    u = np.unique(cl); idx = [np.flatnonzero(cl == c) for c in u]; rng = np.random.default_rng(20261025)
    flat = [np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))]) for _ in range(DRAWS)]
    rng = np.random.default_rng(20261108); per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run == r])] for r in range(5)}
    hier = [np.concatenate([per[r][j] for r in rng.choice(5, 5) for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(DRAWS)]
    out[game] = dict(value=float(S.sum() / A.sum() - 1), cluster_ci95=ci(A, S, flat), hier_ci95=ci(A, S, hier),
                     per_run=[float(S[run == r].sum() / A[run == r].sum() - 1) for r in range(5)], windows=len(A), draws=DRAWS)
print(json.dumps(out, indent=1))
