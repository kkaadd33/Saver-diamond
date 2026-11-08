"""Exploratory, report-only. SF-3 ceiling card (docs/ROOT_CAUSE_IDEAS_20261108.md l188-205), on the saved A15 DEV npz, base WE.
Share of WE's return error E held by the top 30% windows per run, ranked by h (and M1, and the true E as an oracle), raw and
minus the real-frame error E_real in those windows. Reads only out/<game>_a15dev/run*.npz. No agent logs."""
import json, sys
import numpy as np
B = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari'; sys.path.insert(0, B)
from eval_saver import BUDGET, OUT, hboot
from eval_a12 import ret
from eval_a13 import err

score = lambda v: np.array([np.convolve(x, np.ones(3) / 3, mode='valid').max() for x in v])   # as eval_a15.a15
res = {}
for game in ('qbert', 'boxing'):
    R = {}
    for p in range(5):
        z = np.load(OUT / f'{game}_a15dev' / f'run{p}.npz'); T = ret(z['r_true'], z['V_real'])
        e, er = err(z, 'WE', T), np.abs(ret(z['r_real'], z['V_real']) - T)
        top = lambda s: s >= np.quantile(s, 1 - BUDGET)
        r = dict(p=np.full(len(T), p), cl=p * 1000 + z['episode'], E=e, Er=er, ev=(z['r_true'] != 0).any(1),
                 f_h=top(score(z['h_WE'])), f_z=top(score(z['z_WE'])), f_or=top(e))
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; ix0 = np.arange(len(R['p'])); boots = hboot(R['p'], R['cl'], 4000, 20261109)
    def stat(f):
        v = np.array([f(ix) for ix in boots]); return dict(value=float(f(ix0)), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))],
                                                          per_run=[float(f(np.flatnonzero(R['p'] == p))) for p in range(5)])
    out = dict(windows=len(ix0), budget=BUDGET, mean_E_WE=float(R['E'].mean()), mean_E_real=float(R['Er'].mean()),
               all_minus_real=stat(lambda ix: 1 - R['Er'][ix].sum() / R['E'][ix].sum()),
               event_share=stat(lambda ix: R['E'][ix][R['ev'][ix]].sum() / R['E'][ix].sum()), event_windows=float(R['ev'].mean()))
    for f in ('f_h', 'f_z', 'f_or'):
        out[f'{f}_share'] = stat(lambda ix: R['E'][ix][R[f][ix]].sum() / R['E'][ix].sum())
        out[f'{f}_minus_real'] = stat(lambda ix: (R['E'][ix][R[f][ix]] - R['Er'][ix][R[f][ix]]).sum() / R['E'][ix].sum())
        out[f'{f}_mean_E_in'], out[f'{f}_mean_E_real_in'] = float(R['E'][R[f]].mean()), float(R['Er'][R[f]].mean())
    res[game] = out
print(json.dumps(res, indent=1))
