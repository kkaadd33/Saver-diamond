"""Exploratory, report-only. Ceiling cards 4 (check-triggered restart) and 5 (flag-and-mask), docs/ceiling_cards_20261108.md.
A15 DEV npz, base WE. Unit: the critic's training targets, i.e. the lambda-return G_k at every imagined step k (sampled reward with
the shared u, critic on the arm's frames, as eval_a13.err), error |G_k - T_k| against the same return on real frames and true rewards
(T_k, critic on real frames); sign-clipped reward points. "mass" = summed target error per imagined frame (equal frames).
Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108 (as eval_a15, so step-0 HWE vs WE must repeat report_a15.json).
Reads only out/<game>_a15dev/run*.npz. No agent logs."""
import numpy as np
OUT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out'
H, GAMMA, LAM, RATES = 15, 0.985, 0.95, (0.31, 0.10, 0.05, 0.02)   # 0.31 = 10 of 32, the A3.7 budget


def hboot(run_ids, cl, draws, seed):   # eval_saver.hboot, as copied in saver_atari/sf2_oracle.py
    rng = np.random.default_rng(seed); runs = np.unique(run_ids)
    per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run_ids == r])] for r in runs}
    return [np.concatenate([per[r][j] for r in rng.choice(runs, len(runs)) for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(draws)]


def retall(r, V, cut=None):
    """lambda-return at every step k. r [N,H], V [N,H+1]. cut [N]: the branch ends after step cut-1 and bootstraps V[:, cut] (H = never)."""
    G, out = V[:, H].copy(), np.empty(r.shape)
    for k in reversed(range(H)):
        if cut is not None: G = np.where(cut == k + 1, V[:, k + 1], G)
        G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G); out[:, k] = G
    return out


def top(s, rate, rng):   # top `rate` share of steps in one run, random tie-break
    f = np.zeros(s.size, bool); f[np.lexsort((rng.random(s.size), -s.ravel()))[:round(rate * s.size)]] = True; return f.reshape(s.shape)


def seg_sim(rs, V, T, L, rng):
    """DIAMOND's loop: each row runs branches back to back, the actor-critic takes 15-step segments (backup_every 15) and bootstraps
    at a branch end (trunc) and at the segment end. Branch i keeps steps 0..L_i-1. Returns the mean target error per frame."""
    o = rng.permutation(len(L)); keep = np.arange(H)[None] < L[o][:, None]
    r, vn, t, tr = rs[o][keep], V[o][:, 1:][keep], T[o][keep], (np.arange(H)[None] == L[o][:, None] - 1)[keep]
    n = len(r) // H * H; r, vn, t, tr = (x[:n].reshape(-1, H) for x in (r, vn, t, tr))
    G, err = vn[:, -1], np.empty(r.shape)
    for k in reversed(range(H)):
        last = vn[:, k] if k == H - 1 else np.where(tr[:, k], vn[:, k], G)
        G = r[:, k] + GAMMA * ((1 - LAM) * vn[:, k] + LAM * last); err[:, k] = np.abs(G - t[:, k])
    return float(err.mean())


rng = np.random.default_rng(20261109)
for game in ('qbert', 'boxing'):
    R = {}
    for p in range(5):
        z = np.load(f'{OUT}/{game}_a15dev/run{p}.npz'); rt = z['r_true']; T = retall(rt, z['V_real'])
        rs = {a: np.where(z['u'] < z[f'pm_{a}'], -1., np.where(z['u'] > 1 - z[f'pp_{a}'], 1., 0.)) for a in ('WE', 'HWE')}
        e = {a: np.abs(retall(rs[a], z[f'V_{a}']) - T) for a in ('WE', 'HWE')}
        r = dict(p=np.full(len(rt), p), cl=p * 1000 + z['episode'], T=T, rs=rs['WE'], V=z['V_WE'], e=e['WE'], eH=e['HWE'],
                 s_h=z['h_WE'], s_or=np.abs(z['pp_WE'] - z['pm_WE'] - rt))
        for rate in RATES:   # flags per run: h, oracle (true imagined reward error for card 4, true target error for card 5), random
            r[f'f_h_{rate}'], r[f'f_rnd_{rate}'] = top(z['h_WE'], rate, rng), top(rng.random(rt.shape), rate, rng)
            r[f'f_or4_{rate}'], r[f'f_or5_{rate}'] = top(r['s_or'], rate, rng), top(e['WE'], rate, rng)
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; N = len(R['p']); ix0 = np.arange(N); boots = hboot(R['p'], R['cl'], 4000, 20261108)
    e, num0, den0 = R['e'], R['e'].sum(1), np.full(N, float(H))

    def rel(num, den, n0=num0, d0=den0, mde=False):   # (sum num / sum den) / (sum n0 / sum d0) - 1, paired over windows
        f = lambda ix: num[ix].sum() / den[ix].sum() / (n0[ix].sum() / d0[ix].sum()) - 1; v = np.array([f(ix) for ix in boots])
        per = [f(np.flatnonzero(R['p'] == p)) for p in range(5)]
        lo, hi = np.quantile(v, .025), np.quantile(v, .975); tail = f"; MDE = 1.43 x half-width = {143 * (hi - lo) / 2:.1f} points" if mde else ""
        return f"{100 * f(ix0):+.1f}% [{100 * lo:+.1f}, {100 * hi:+.1f}] per run " + " ".join(f"{100 * x:+.1f}" for x in per) + tail

    print(f'=== {game}: {N} windows, H {H}, gamma {GAMMA}, lambda {LAM}')
    print(f'{game} sanity step0 E_WE {e[:, 0].mean():.4f} (report_a15.json mean_E WE); E_HWE {R["eH"][:, 0].mean():.4f}')
    print(f'{game} sanity step0 HWE vs WE {rel(R["eH"][:, 0], np.ones(N), e[:, 0], np.ones(N), mde=True)} (must repeat report_a15.json E_HWE_vs_WE)')
    print(f'{game} bar WE mass per frame (all targets) {e.mean():.4f}; per k ' + ' '.join(f'{x:.3f}' for x in e.mean(0)))
    print(f'{game} all-target unit: HWE vs WE {rel(R["eH"].sum(1), den0, mde=True)}')
    print(f'{game} sim check: plain WE through seg_sim {seg_sim(R["rs"], R["V"], R["T"], np.full(N, H), rng):.4f} (must equal bar)')
    early = np.array([e[R['p'] == p, :3].mean() for p in range(5)])[R['p']][:, None]   # each run's own k 0-2 target error (job 381109 used the pooled level)
    for fl in ('h', 'or4', 'rnd'):
        for rate in RATES:
            f = R[f'f_{fl}_{rate}']; L = np.where(f.any(1), f.argmax(1), H - 1) + 1   # restart after the flagged step t: steps 0..t kept
            c = np.abs(retall(R['rs'], R['V'], cut=L) - R['T']); m = np.arange(H)[None] < L[:, None]; S = (c * m).sum(1)
            cut = L < H; last = c[cut, L[cut] - 1]; lastWE = e[cut, L[cut] - 1]
            acct = np.where(np.arange(H)[None] > (L - 1)[:, None], early, e).sum(1)   # post-flag targets at the k 0-2 level, no cut cost
            print(f'{game} card4 {fl} rate {rate}: cut {cut.mean():.3f} of branches, mean length {L.mean():.2f}; mass vs WE {rel(S, L.astype(float))}; '
                  f'seg-sim {seg_sim(R["rs"], R["V"], R["T"], L, rng) / e.mean() - 1:+.3f}; cut-step target err {last.mean():.3f} vs WE there {lastWE.mean():.3f}; '
                  f'accounting bound {rel(acct, den0)}')
    for fl in ('h', 'or5', 'rnd'):
        for rate in RATES:
            f = R[f'f_{fl}_{rate}']; keep = ~f
            print(f'{game} card5 {fl} rate {rate}: masked {f.mean():.3f}; per-trained-target error vs WE {rel((e * keep).sum(1), keep.sum(1).astype(float))}; '
                  f'error share on masked steps {(e * f).sum() / e.sum():.3f}')
print('done')
