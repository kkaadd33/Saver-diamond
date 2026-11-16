"""A16t (saver_atari/PLAN.md): T1 (event / pre-event / credit share of the dG top-31% mask) and T2 (signed WE return error at events) on the
A15 Qbert DEV and fresh npz, plus dGi from out/qbert_a16n_<sub> when present. Descriptive, report-only. CPU, numpy only. No agent logs.
retall, top, hboot_counts copied unchanged from a16_steploc.py."""
import json, os
import numpy as np
OUT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
H, GAMMA, LAM, RATE = 15, 0.985, 0.95, 0.31


def retall(r, V, cut=None):
    G, out = V[:, H].copy(), np.empty(r.shape)
    for k in reversed(range(H)):
        if cut is not None: G = np.where(cut == k + 1, V[:, k + 1], G)
        G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G); out[:, k] = G
    return out


def top(s, rate, rng):
    f = np.zeros(s.size, bool); f[np.lexsort((rng.random(s.size), -s.ravel()))[:round(rate * s.size)]] = True; return f.reshape(s.shape)


def hboot_counts(run_ids, cl, draws, seed):
    rng = np.random.default_rng(seed); runs = np.unique(run_ids); ucl, ci = np.unique(cl, return_inverse=True)
    per = {r: np.searchsorted(ucl, np.unique(cl[run_ids == r])) for r in runs}; C = np.zeros((draws, len(ucl)))
    for d in range(draws):
        for r in rng.choice(runs, len(runs)): np.add.at(C[d], per[r][rng.integers(0, len(per[r]), len(per[r]))], 1)
    return C, ci


def block(sub):
    rng = np.random.default_rng(20261116); R = {}; have_i = os.path.exists(f'{OUT}/qbert_a16n_{sub}/run4.npz')
    for p in range(5):
        z = np.load(f'{OUT}/qbert_{sub}/run{p}.npz'); T = retall(z['r_true'], z['V_real'])
        GW = retall(z['pp_WE'] - z['pm_WE'], z['V_WE'])
        ev = z['r_true'] != 0; pre = ev.copy()
        for s in (1, 2, 3): pre[:, :-s] |= ev[:, s:]
        S = dict(dGs=np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - GW))
        if have_i:
            y = np.load(f'{OUT}/qbert_a16n_{sub}/run{p}.npz'); S['dGi'] = np.abs(retall(y['pp_Ai'] - y['pm_Ai'], y['V_Ai']) - GW)
        r = dict(p=np.full(len(T), p), cl=p * 1000 + z['episode'], ev=ev, pre=pre, cred=np.abs(T - z['V_real'][:, :H]), sgn=GW - T,
                 **{f'f_{k}': top(v, RATE, rng) for k, v in S.items()})
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; N = len(R['p'])
    C, ci = hboot_counts(R['p'], R['cl'], 4000, 20261108); cs = lambda x: np.bincount(ci, x, minlength=C.shape[1])
    def ratio(num, den, n0, d0):   # (sum num / sum den) / (sum n0 / sum d0), point and 95% interval
        v = (C @ cs(num)) / (C @ cs(den)) / ((C @ cs(n0)) / (C @ cs(d0)))
        return [float(num.sum() / den.sum() / (n0.sum() / d0.sum())), float(np.quantile(v, .025)), float(np.quantile(v, .975))]
    one = np.full(N, float(H)); res = dict(block=sub, windows=N, event_rate=float(R['ev'].mean()), pre_event_rate=float(R['pre'].mean()))
    for s in [k[2:] for k in R if k.startswith('f_')]:
        f = R[f'f_{s}']; nf = f.sum(1).astype(float)
        res[f'T1_{s}'] = dict(event_share_ratio=ratio((f & R['ev']).sum(1), nf, R['ev'].sum(1), one),
                              pre_event_share_ratio=ratio((f & R['pre']).sum(1), nf, R['pre'].sum(1), one),
                              credit_share_over_031=[x * float(f.mean()) / RATE for x in ratio((R['cred'] * f).sum(1), nf, R['cred'].sum(1), one)],
                              starves_actor_rule_gt_1_3=None)
        res[f'T1_{s}']['starves_actor_rule_gt_1_3'] = bool(res[f'T1_{s}']['pre_event_share_ratio'][0] > 1.3)
    e = R['ev']; n_ev = e.sum(1).astype(float); keep = n_ev > 0
    v = (C @ cs((R['sgn'] * e).sum(1))) / (C @ cs(n_ev))
    res['T2_mean_signed_GWE_minus_T_at_events'] = [float((R['sgn'] * e).sum() / e.sum()), float(np.quantile(v, .025)), float(np.quantile(v, .975))]
    res['T2_mean_signed_all_steps'] = float(R['sgn'].mean()); res['windows_with_event'] = int(keep.sum())
    return res


rep = {sub: block(sub) for sub in ('a15dev', 'a15fresh')}
for sub, r in rep.items():
    print(f"=== qbert {sub}: {r['windows']} windows; event rate {r['event_rate']:.3f}, event-or-3-before rate {r['pre_event_rate']:.3f}")
    for k in [k for k in r if k.startswith('T1_')]:
        t = r[k]; f = lambda x: f'{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]'
        print(f"{sub} {k}: events in mask / base {f(t['event_share_ratio'])}; events+pre {f(t['pre_event_share_ratio'])}; "
              f"credit share / 0.31 {f(t['credit_share_over_031'])}; >1.3 rule {t['starves_actor_rule_gt_1_3']}")
    t = r['T2_mean_signed_GWE_minus_T_at_events']
    print(f"{sub} T2 mean signed G_WE - T at events {t[0]:+.4f} [{t[1]:+.4f}, {t[2]:+.4f}] (all steps {r['T2_mean_signed_all_steps']:+.4f})")
json.dump(rep, open(f'{OUT}/qbert_a16t_report.json', 'w'), indent=1); print('done')
