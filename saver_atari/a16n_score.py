"""A16n score (saver_atari/PLAN.md A16n): card 5 at 31% for dGs (A16, stored arrays), dGr (rebuilt shared-noise A) and dGi (independent
noise, the live A4 form). retall, top and hboot_counts are copied unchanged from a16_steploc.py. CPU, numpy only. Reads no agent logs."""
import json
import numpy as np
from scipy.stats import spearmanr
OUT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
H, GAMMA, LAM, RATE, MDE = 15, 0.985, 0.95, 0.31, 0.170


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
    rng = np.random.default_rng(20261116); R = {}
    for p in range(5):
        z, y = np.load(f'{OUT}/qbert_{sub}/run{p}.npz'), np.load(f'{OUT}/qbert_a16n_{sub}/run{p}.npz')
        assert np.array_equal(z['episode'], y['episode']) and np.array_equal(z['t0'], y['t0']), f'run {p}: rebuilt windows differ'
        T = retall(z['r_true'], z['V_real'])
        rsW = np.where(z['u'] < z['pm_WE'], -1., np.where(z['u'] > 1 - z['pp_WE'], 1., 0.))
        e = np.abs(retall(rsW, z['V_WE']) - T); GW = retall(z['pp_WE'] - z['pm_WE'], z['V_WE'])
        S = dict(dGs=np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - GW), dGr=np.abs(retall(y['pp_Ar'] - y['pm_Ar'], y['V_Ar']) - GW),
                 dGi=np.abs(retall(y['pp_Ai'] - y['pm_Ai'], y['V_Ai']) - GW), rnd=rng.random(e.shape),
                 step=np.broadcast_to(np.arange(H, dtype=float), e.shape).copy())
        r = dict(p=np.full(len(e), p), cl=p * 1000 + z['episode'], e=e, **{f's_{k}': v for k, v in S.items()},
                 **{f'f_{k}': top(v, RATE, rng) for k, v in S.items()})
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; N, e = len(R['p']), R['e']
    C, ci = hboot_counts(R['p'], R['cl'], 4000, 20261108); runs = [R['p'] == p for p in range(5)]
    cs = lambda x: np.bincount(ci, x, minlength=C.shape[1])
    def rel(num, den, n0, d0):
        v = (C @ cs(num)) / (C @ cs(den)) / ((C @ cs(n0)) / (C @ cs(d0))) - 1
        f = lambda m: num[m].sum() / den[m].sum() / (n0[m].sum() / d0[m].sum()) - 1
        return dict(value=float(f(np.ones(N, bool))), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))],
                    per_run=[float(f(m)) for m in runs], p_one_sided=float((v >= 0).mean()))
    res = dict(block=sub, windows=N, bar_WE=float(e.mean()))
    for s in ('dGs', 'dGr', 'dGi'):
        kp = ~R[f'f_{s}']; num, den = (e * kp).sum(1), kp.sum(1).astype(float)
        c = dict(WE=rel(num, den, e.sum(1), np.full(N, float(H))))
        for b in ('rnd', 'step'):
            kb = ~R[f'f_{b}']; c[b] = rel(num, den, (e * kb).sum(1), kb.sum(1).astype(float))
        c['error_share_top31'] = float((e * R[f'f_{s}']).sum() / e.sum())
        c['spearman_vs_dGs'] = float(spearmanr(R[f's_{s}'].ravel(), R['s_dGs'].ravel())[0])
        c['eligible_A16_dev_rule'] = bool(c['WE']['value'] <= -MDE and c['WE']['ci95'][1] < 0 and c['rnd']['ci95'][1] < 0 and c['step']['ci95'][1] < 0)
        ps = sorted((c[b]['p_one_sided'], b) for b in ('WE', 'rnd', 'step')); rej = []
        for i, (pv, b) in enumerate(ps):
            if pv > 0.025 / (3 - i): break
            rej.append(b)
        c['holm_rejects'] = rej; res[s] = c
    return res


def pct(t): return f"{100 * t['value']:+.1f}% [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}] per run " + ' '.join(f'{100 * x:+.1f}' for x in t['per_run'])


rep = {}
for sub, a16 in (('a15dev', -0.441), ('a15fresh', -0.509)):
    r = block(sub); rep[sub] = r
    r['sanity_dGs_repeats_A16'] = bool(abs(r['dGs']['WE']['value'] - a16) < 0.001)
    r['determinism_ok'] = bool(abs(r['dGr']['WE']['value'] - r['dGs']['WE']['value']) <= 0.020)
    print(f"=== qbert {sub}: {r['windows']} windows, bar WE per-target error {r['bar_WE']:.4f}; sanity dGs repeats A16 {r['sanity_dGs_repeats_A16']}; "
          f"determinism ok {r['determinism_ok']}")
    for s in ('dGs', 'dGr', 'dGi'):
        c = r[s]
        print(f"{sub} {s} card5 31%: vs WE {pct(c['WE'])}; vs rnd {pct(c['rnd'])}; vs step {pct(c['step'])}; error share {c['error_share_top31']:.3f}; "
              f"spearman vs dGs {c['spearman_vs_dGs']:.3f}; A16 DEV rule {c['eligible_A16_dev_rule']}; Holm rejects {c['holm_rejects']}")
d = rep['a15dev']
ok = d['sanity_dGs_repeats_A16'] and d['determinism_ok']
rep['decision'] = ('no decision: sanity or determinism FAIL' if not ok else
                   'ON SPEC: labels 100-104 stay the A4 dG arm' if d['dGi']['eligible_A16_dev_rule'] else
                   'NOT ON SPEC: 100-104 off-spec; shared-noise dG arm becomes the G5/G6 arm')
print('DECISION (Qbert DEV, A16n):', rep['decision'])
json.dump(rep, open(f'{OUT}/qbert_a16n_report.json', 'w'), indent=1)
print('done')
