"""Exploratory, report-only. Ceiling card 2 (check-prioritised self-forcing), docs/ceiling_cards_20261108.md.
Does the imagined error compound with the imagined step index (exposure-bias signature)? On the saved A15 DEV npz, arms A and WE:
per step k = 0..14, mean LPIPS, and at true reward-event steps the expected-reward error of the imagined frames |(pp - pm) - r_true|
minus the same head's error on the real frames |r_real - r_true| (= drift excess). Early = k 0-2, late = k 8-14.
Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261110. Reads only out/<game>_a15dev/run*.npz. No agent logs."""
import json
import numpy as np
OUT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
H, EARLY, LATE = 15, slice(0, 3), slice(8, 15)


def hboot(run_ids, cl, draws, seed):   # eval_saver.hboot, as copied in saver_atari/sf2_oracle.py
    rng = np.random.default_rng(seed); runs = np.unique(run_ids)
    per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run_ids == r])] for r in runs}
    return [np.concatenate([per[r][j] for r in rng.choice(runs, len(runs)) for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(draws)]


res = {}
for game in ('qbert', 'boxing'):
    R = {}
    for p in range(5):
        z = np.load(f'{OUT}/{game}_a15dev/run{p}.npz'); rt = z['r_true']
        r = dict(p=np.full(len(rt), p), cl=p * 1000 + z['episode'], ev=(rt != 0).astype(float), er=np.abs(z['r_real'] - rt))
        for a in ('A', 'WE'):
            r[f'lp_{a}'] = z[f'lp_{a}']; r[f'ei_{a}'] = np.abs(z[f'pp_{a}'] - z[f'pm_{a}'] - rt)
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; ix0 = np.arange(len(R['p'])); boots = hboot(R['p'], R['cl'], 4000, 20261110)
    ev = R['ev']

    def stat(f):
        v = np.array([f(ix) for ix in boots]); return dict(value=float(f(ix0)), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])
    evm = lambda x, ix, s: (x[ix][:, s] * ev[ix][:, s]).sum() / ev[ix][:, s].sum()   # mean over event steps in step range s
    out = dict(windows=len(ix0), event_steps_per_k=ev.sum(0).astype(int).tolist(),
               real_head_event_err_per_k=[float(evm(R['er'], ix0, slice(k, k + 1))) for k in range(H)])
    for a in ('A', 'WE'):
        exc = R[f'ei_{a}'] - R['er']
        out[a] = dict(lp_per_k=R[f'lp_{a}'].mean(0).tolist(),
                      event_err_per_k=[float(evm(R[f'ei_{a}'], ix0, slice(k, k + 1))) for k in range(H)],
                      lp_late_over_early=stat(lambda ix: R[f'lp_{a}'][ix][:, LATE].mean() / R[f'lp_{a}'][ix][:, EARLY].mean()),
                      event_excess_early=stat(lambda ix: evm(exc, ix, EARLY)), event_excess_late=stat(lambda ix: evm(exc, ix, LATE)),
                      event_excess_late_over_early=stat(lambda ix: evm(exc, ix, LATE) / evm(exc, ix, EARLY)),
                      early_share_of_late_excess=stat(lambda ix: evm(exc, ix, EARLY) / evm(exc, ix, LATE)))
    res[game] = out
print(json.dumps(res, indent=1))
