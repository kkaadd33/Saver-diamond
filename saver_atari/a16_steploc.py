"""A16 (saver_atari/PLAN.md): can any label-free signal find the bad imagined STEP? Exploratory, report-only.
Units, bootstrap and cards 4-5 exactly as docs/ceiling_cards_20261109_c45.py (job 381111); the bootstrap is the same hboot draw sequence,
summed per cluster (identical draws, faster). Usage: a16_steploc.py dev | fresh. dev writes out/qbert_a15dev/a16_pick.json;
fresh reads that pick and refuses to run without it. Reads only out/<game>_a15{dev,fresh}/run*.npz. No agent logs."""
import json, sys
import numpy as np
OUT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
H, GAMMA, LAM, RATES, MDE = 15, 0.985, 0.95, (0.31, 0.10, 0.05, 0.02), {'qbert': 0.170, 'boxing': 0.097}
SIGS = ('h', 'dh', 'hcum', 'hfut', 'z', 'zfut', 'pr', 'prfut', 'dr', 'dV', 'dG')   # candidates (A16)
REFS = ('rnd', 'step', 'winh', 'oracle')                                           # references, never picked
BLOCK = sys.argv[1]; assert BLOCK in ('dev', 'fresh')
PICK = f'{OUT}/qbert_a15dev/a16_pick.json'


def retall(r, V, cut=None):   # c45.retall
    G, out = V[:, H].copy(), np.empty(r.shape)
    for k in reversed(range(H)):
        if cut is not None: G = np.where(cut == k + 1, V[:, k + 1], G)
        G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G); out[:, k] = G
    return out


def fut(x):   # sum_{j>=k} (gamma lambda)^{j-k} x_j
    f = x.copy()
    for k in reversed(range(H - 1)): f[:, k] += GAMMA * LAM * f[:, k + 1]
    return f


def top(s, rate, rng):   # c45.top
    f = np.zeros(s.size, bool); f[np.lexsort((rng.random(s.size), -s.ravel()))[:round(rate * s.size)]] = True; return f.reshape(s.shape)


def seg_sim(rs, V, T, L, rng):   # c45.seg_sim, unchanged
    o = rng.permutation(len(L)); keep = np.arange(H)[None] < L[o][:, None]
    r, vn, t, tr = rs[o][keep], V[o][:, 1:][keep], T[o][keep], (np.arange(H)[None] == L[o][:, None] - 1)[keep]
    n = len(r) // H * H; r, vn, t, tr = (x[:n].reshape(-1, H) for x in (r, vn, t, tr))
    G, err = vn[:, -1], np.empty(r.shape)
    for k in reversed(range(H)):
        last = vn[:, k] if k == H - 1 else np.where(tr[:, k], vn[:, k], G)
        G = r[:, k] + GAMMA * ((1 - LAM) * vn[:, k] + LAM * last); err[:, k] = np.abs(G - t[:, k])
    return float(err.mean())


def hboot_counts(run_ids, cl, draws, seed):
    """Same rng call sequence as eval_saver.hboot; returns cluster counts [draws, n_clusters] and each window's cluster index."""
    rng = np.random.default_rng(seed); runs = np.unique(run_ids); ucl, ci = np.unique(cl, return_inverse=True)
    per = {r: np.searchsorted(ucl, np.unique(cl[run_ids == r])) for r in runs}; C = np.zeros((draws, len(ucl)))
    for d in range(draws):
        for r in rng.choice(runs, len(runs)): np.add.at(C[d], per[r][rng.integers(0, len(per[r]), len(per[r]))], 1)
    return C, ci


def auc_rows(s, lab, rng):   # AUROC per row (random tie-break); rows with no positive or no negative -> nan
    s = s + 1e-9 * (np.abs(s).max() + 1) * rng.random(s.shape); rk = s.argsort(1).argsort(1) + 1.
    n1 = lab.sum(1); n0 = lab.shape[1] - n1
    with np.errstate(invalid='ignore', divide='ignore'): return ((rk * lab).sum(1) - n1 * (n1 + 1) / 2) / (n1 * n0)


def load(game, sub, rng):
    R = {}
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); rt = z['r_true']; T = retall(rt, z['V_real'])
        rsW = np.where(z['u'] < z['pm_WE'], -1., np.where(z['u'] > 1 - z['pp_WE'], 1., 0.))
        e = np.abs(retall(rsW, z['V_WE']) - T)
        rsH = np.where(z['u'] < z['pm_HWE'], -1., np.where(z['u'] > 1 - z['pp_HWE'], 1., 0.))
        rhA, rhW = z['pp_A'] - z['pm_A'], z['pp_WE'] - z['pm_WE']; h = z['h_WE']; n = len(rt)
        S = dict(h=h, dh=np.diff(h, axis=1, prepend=h[:, :1]), hcum=h.cumsum(1), hfut=fut(h), z=z['z_WE'], zfut=fut(z['z_WE']),
                 pr=z['pp_WE'] + z['pm_WE'], prfut=fut(z['pp_WE'] + z['pm_WE']), dr=np.abs(rhA - rhW), dV=np.abs(z['V_A'] - z['V_WE'])[:, 1:],
                 dG=np.abs(retall(rhA, z['V_A']) - retall(rhW, z['V_WE'])), rnd=rng.random(rt.shape), step=np.broadcast_to(np.arange(H, dtype=float), rt.shape).copy(),
                 winh=np.repeat(h.max(1, keepdims=True), H, 1), oracle=e)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], T=T, rs=rsW, V=z['V_WE'], e=e, eH=np.abs(retall(rsH, z['V_HWE']) - T))
        for s, v in S.items():
            r[f's_{s}'] = v
            for rate in RATES: r[f'f_{s}_{rate}'] = top(v, rate, rng)   # flags per run
        for k, v in r.items(): R.setdefault(k, []).append(v)
    return {k: np.concatenate(v) for k, v in R.items()}


def analyse(game, sub, only=None):
    rng = np.random.default_rng(20261109); R = load(game, sub, rng); N = len(R['p']); e = R['e']
    C, ci = hboot_counts(R['p'], R['cl'], 4000, 20261108); runs = [R['p'] == p for p in range(5)]
    cs = lambda x: np.bincount(ci, x, minlength=C.shape[1])
    num0, den0 = e.sum(1), np.full(N, float(H))

    def rel(num, den, n0=num0, d0=den0):   # (sum num / sum den) / (sum n0 / sum d0) - 1: point, lo, hi, per run, one-sided p (share >= 0)
        v = (C @ cs(num)) / (C @ cs(den)) / ((C @ cs(n0)) / (C @ cs(d0))) - 1
        f = lambda m: num[m].sum() / den[m].sum() / (n0[m].sum() / d0[m].sum()) - 1
        return f(np.ones(N, bool)), np.quantile(v, .025), np.quantile(v, .975), [f(m) for m in runs], float((v >= 0).mean())

    fmt = lambda t: f"{100 * t[0]:+.1f}% [{100 * t[1]:+.1f}, {100 * t[2]:+.1f}] per run " + " ".join(f"{100 * x:+.1f}" for x in t[3])
    print(f'=== {game} {sub}: {N} windows, H {H}; MDE {100 * MDE[game]:.1f} points')
    hw = rel(R['eH'][:, 0], np.ones(N), e[:, 0], np.ones(N))
    print(f'{game} sanity step0 E_WE {e[:, 0].mean():.4f}; HWE vs WE {fmt(hw)} (DEV must repeat report_a15.json E_HWE_vs_WE)')
    if sub.endswith('dev'):
        ref = json.load(open(f'{OUT}/{game}_{sub}/report_a15.json'))['tests']['E_HWE_vs_WE']['value']
        assert abs(hw[0] - ref) < 1e-6, f'sanity FAIL: HWE vs WE {hw[0]} != report {ref}'
        print(f'{game} sanity PASS (report {100 * ref:+.1f}%)')
    print(f'{game} bar WE per-target error {e.mean():.4f}; seg-sim plain WE {seg_sim(R["rs"], R["V"], R["T"], np.full(N, H), rng):.4f} (must equal bar)')
    lab = np.zeros(e.shape, bool); lab[np.arange(N)[:, None], np.lexsort((rng.random(e.shape), -e), axis=1)[:, :3]] = True   # top 3 of 15 per window
    out, cards = {}, {}
    for s in (only or SIGS + REFS):
        sc = R[f's_{s}']; a = auc_rows(sc, lab, rng); ok = ~np.isnan(a)
        aw = [x + 1 for x in rel(np.where(ok, a, 0), ok.astype(float), np.ones(N), np.ones(N))[:3]]   # mean AUROC over windows, bootstrap
        kk = []   # within-k AUROC, label top 10% of e at that k in that run
        for m in runs:
            for k in range(H):
                ek = e[m, k]; lb = np.zeros(len(ek), bool); lb[np.argsort(-ek)[:max(1, round(.1 * len(ek)))]] = True
                kk.append(auc_rows(sc[m, k][None], lb[None], rng)[0])
        print(f'{game} {s}: within-window AUROC {aw[0]:.3f} [{aw[1]:.3f}, {aw[2]:.3f}]; within-k AUROC {np.nanmean(kk):.3f}; '
              f'error share at 31%/10% {(e * R[f"f_{s}_0.31"]).sum() / e.sum():.3f}/{(e * R[f"f_{s}_0.1"]).sum() / e.sum():.3f}')
        for rate in RATES:
            f = R[f'f_{s}_{rate}']; kp = ~f
            c5 = {'WE': rel((e * kp).sum(1), kp.sum(1).astype(float))}
            for b in ('rnd', 'step'):
                kb = ~R[f'f_{b}_{rate}']; c5[b] = rel((e * kp).sum(1), kp.sum(1).astype(float), (e * kb).sum(1), kb.sum(1).astype(float))
            def c4L(fl): return np.where(fl.any(1), fl.argmax(1), H - 1) + 1
            def c4S(L): c = np.abs(retall(R['rs'], R['V'], cut=L) - R['T']); return (c * (np.arange(H)[None] < L[:, None])).sum(1)
            L = c4L(f); S4 = c4S(L); c4 = {'WE': rel(S4, L.astype(float))}
            for b in ('rnd', 'step'):
                Lb = c4L(R[f'f_{b}_{rate}']); c4[b] = rel(S4, L.astype(float), c4S(Lb), Lb.astype(float))
            c4['seg'] = seg_sim(R['rs'], R['V'], R['T'], L, rng) / e.mean() - 1
            print(f'{game} {s} rate {rate}: card5 vs WE {fmt(c5["WE"])}; vs rnd {fmt(c5["rnd"])}; vs step {fmt(c5["step"])}')
            print(f'{game} {s} rate {rate}: card4 vs WE {fmt(c4["WE"])}; vs rnd {fmt(c4["rnd"])}; vs step {fmt(c4["step"])}; seg-sim {100 * c4["seg"]:+.1f}%')
            cards[(s, rate)] = {'card5': c5, 'card4': c4}
    return cards


if BLOCK == 'dev':
    res = {g: analyse(g, 'a15dev') for g in ('qbert', 'boxing')}; elig = []
    for (s, rate), cd in res['qbert'].items():
        if s in REFS: continue
        for card in ('card5', 'card4'):
            c = cd[card]; good = c['WE'][0] <= -MDE['qbert'] and c['WE'][2] < 0 and c['rnd'][2] < 0 and c['step'][2] < 0
            if card == 'card4': good = good and c['seg'] <= -MDE['qbert']
            if good: elig.append((c['WE'][0], s, rate, card))
    print('qbert DEV eligible (change vs WE, signal, rate, card):', sorted(elig) or 'none')
    b = min(elig) if elig else (None, None, None, None)
    pick = dict(signal=b[1], rate=b[2], card=b[3], advance=bool(elig), n_eligible=len(elig))
    json.dump(pick, open(PICK, 'x')); print('pick', pick, '->', PICK)
else:
    pk = json.load(open(PICK)); assert pk['advance'], 'A16 DEV did not advance: kill rule, fresh block not read'
    print('frozen pick', pk)
    for g in ('qbert', 'boxing'):
        c = analyse(g, 'a15fresh', only=(pk['signal'],))[(pk['signal'], pk['rate'])][pk['card']]
        ps = sorted((c[b][4], b) for b in ('WE', 'rnd', 'step'))   # Holm, one-sided alpha 0.025: p_(i) <= 0.025 / (3 - i), stop at first miss
        rej = []
        for i, (p, b) in enumerate(ps):
            if p > 0.025 / (3 - i): break
            rej.append(b)
        print(f'{g} fresh H16 (WE=a, rnd=b, step=c) one-sided p: ' + ', '.join(f'{b} {p:.4f}' for p, b in ps) +
              f'; Holm rejects {rej}; {"PASS" if len(rej) == 3 else "not shown"}' + (' (Boxing decides nothing)' if g == 'boxing' else ''))
print('done')
