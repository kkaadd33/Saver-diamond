"""SF-2 (docs/ROOT_CAUSE_IDEAS_20261108.md lines 179-187). Exploratory, report-only, decides nothing. CPU, numpy only.
(a) Window-level E oracle over the arms saved in the A15 DEV npz: per window, the lowest E among the arms; share of WE's
    remaining error it removes = (E_WE - E_oracle) / (E_WE - E_real). Also restricted to arms at <= 1.94x calls and to {A, WE}.
(b) Where WE's gain over A comes from: sum(E_A - E_WE) split by event / non-event windows and by run.
E, E_real, event label and the hierarchical bootstrap are copied from eval_a15.a15 / eval_a13.err / eval_a12.ret /
eval_saver.hboot (khaled_backup/.../saver_atari, eval_a15.py identical to saver_atari/a15_code/eval_a15.py).
Usage: python -I sf2_oracle.py OUTDIR REPORTDIR game ..."""
import json, sys
import numpy as np

H, GAMMA, LAM, DRAWS, SEED = 15, 0.985, 0.95, 4000, 20261108   # eval_saver H, eval_a12 GAMMA/LAM, eval_a15 draws and bootstrap seed
ORACLE_ARMS = ('A', 'WE', 'FL10', 'RND10', 'WE_RND10', 'SC3', 'BZ3', 'HWE', 'RND10_WE')
CAP = 1.94   # x plain DIAMOND (3.0 calls per frame)
REF = dict(qbert=dict(A=0.624, WE=0.475), boxing=dict(A=0.714, WE=0.666))   # RESULT_a15.md "All arms" table


def ret(r, V):   # eval_a12.ret, cut=None
    G = V[:, H].copy()
    for k in reversed(range(H)): G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G)
    return G


def err(z, a, T):   # eval_a13.err
    pm, pp, u = z[f'pm_{a}'], z[f'pp_{a}'], z['u']
    return np.abs(ret(np.where(u < pm, -1., np.where(u > 1 - pp, 1., 0.)), z[f'V_{a}']) - T)


def hboot(run_ids, cl, draws, seed):   # eval_saver.hboot
    rng = np.random.default_rng(seed); runs = np.unique(run_ids)
    per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run_ids == r])] for r in runs}
    return [np.concatenate([per[r][j] for r in rng.choice(runs, len(runs)) for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(draws)]


def within_run_boot(run_ids, cl, draws, seed):   # all 5 runs kept, episodes resampled within each run (for per-run shares)
    rng = np.random.default_rng(seed); runs = np.unique(run_ids)
    per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run_ids == r])] for r in runs}
    return [np.concatenate([per[r][j] for r in runs for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(draws)]


def stat(f, all_ix, boots):
    v = np.array([f(ix) for ix in boots])
    return dict(value=float(f(all_ix)), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])


def game_report(outdir, game):
    rep = json.load(open(f'{outdir}/{game}_a15dev/report_a15.json'))
    Z = [np.load(f'{outdir}/{game}_a15dev/run{p}.npz') for p in range(5)]
    arms = [str(a) for a in Z[0]['arms']]; calls = dict(zip(arms, map(float, Z[0]['calls'])))
    present = [a for a in ORACLE_ARMS if a in arms]
    R = {}
    for p, z in enumerate(Z):   # as eval_a15.a15
        assert [str(a) for a in z['arms']] == arms
        T = ret(z['r_true'], z['V_real'])
        r = dict(p=np.full(len(T), p), cl=p * 1000 + z['episode'], E_real=np.abs(ret(z['r_real'], z['V_real']) - T), ev=(z['r_true'] != 0).any(1))
        for a in present: r[f'E_{a}'] = err(z, a, T)
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; n = len(R['p']); all_ix = np.arange(n)
    mean_E = {a: float(R[f'E_{a}'].mean()) for a in present}
    # sanity: reproduce report_a15.json exactly and RESULT_a15.md to 3 decimals
    checks = {f'{a}_vs_report': abs(mean_E[a] - rep['mean_E'][a]) < 1e-9 for a in present}
    checks.update({f'{a}_vs_RESULT_a15': round(mean_E[a], 3) == REF[game][a] for a in ('A', 'WE')})
    checks['E_real_vs_report'] = abs(float(R['E_real'].mean()) - rep['mean_E_real']) < 1e-9
    checks['event_share_vs_report'] = abs(float(R['ev'].mean()) - rep['event_windows']) < 1e-9
    checks['windows_vs_report'] = n == rep['windows']
    ok = all(checks.values())
    print(f'{game} sanity {"PASS" if ok else "FAIL"}: mean E A {mean_E["A"]:.4f} (RESULT {REF[game]["A"]}), WE {mean_E["WE"]:.4f} (RESULT {REF[game]["WE"]}), {checks}', flush=True)
    if not ok: raise SystemExit(f'{game}: sanity FAIL, stopping')
    boots = hboot(R['p'], R['cl'], DRAWS, SEED)
    sets = {'all_arms': present, f'calls_le_{CAP}x': [a for a in present if calls[a] / 3.0 <= CAP + 1e-9], 'A_WE': ['A', 'WE'],
            'luck_control_A_SC3_BZ3': [a for a in ('A', 'SC3', 'BZ3') if a in present]}   # same denoiser, 10/32 frames redrawn from new noise: oracle gain from luck alone
    Er, Ew = R['E_real'], R['E_WE']
    oracle = {}
    for name, S in sets.items():
        M = np.stack([R[f'E_{a}'] for a in S], 1); Eo = M.min(1); pick = np.array(S)[M.argmin(1)]
        share = lambda ix: (Ew[ix].sum() - Eo[ix].sum()) / (Ew[ix].sum() - Er[ix].sum())
        oracle[name] = dict(arms=S, mean_E_oracle=stat(lambda ix: Eo[ix].mean(), all_ix, boots), share=stat(share, all_ix, boots),
                            oracle_vs_WE=stat(lambda ix: Eo[ix].sum() / Ew[ix].sum() - 1, all_ix, boots),
                            oracle_vs_A=stat(lambda ix: Eo[ix].sum() / R['E_A'][ix].sum() - 1, all_ix, boots),
                            pick_freq={a: float((pick == a).mean()) for a in S}, cost_if_all_arms_run_x=float(sum(calls[a] for a in S) / 3.0))
        print(f'{game} oracle {name}: E_oracle {Eo.mean():.4f}, share {oracle[name]["share"]}', flush=True)
    d = R['E_A'] - Ew; ev = R['ev']; wb = within_run_boot(R['p'], R['cl'], DRAWS, SEED + 1)
    gain = dict(sum_E_A_minus_E_WE=float(d.sum()), mean_per_window=float(d.mean()), windows=n, event_windows=int(ev.sum()),
                event_share_of_windows=float(ev.mean()),
                event_share_of_gain=stat(lambda ix: d[ix][ev[ix]].sum() / d[ix].sum(), all_ix, boots),
                nonevent_share_of_gain=stat(lambda ix: d[ix][~ev[ix]].sum() / d[ix].sum(), all_ix, boots),
                mean_gain_event_window=stat(lambda ix: d[ix][ev[ix]].mean(), all_ix, boots),
                mean_gain_nonevent_window=stat(lambda ix: d[ix][~ev[ix]].mean(), all_ix, boots) if (~ev).any() else None,
                rel_change_event=stat(lambda ix: Ew[ix][ev[ix]].sum() / R['E_A'][ix][ev[ix]].sum() - 1, all_ix, boots),
                rel_change_nonevent=stat(lambda ix: Ew[ix][~ev[ix]].sum() / R['E_A'][ix][~ev[ix]].sum() - 1, all_ix, boots) if (~ev).any() else None,
                per_run={p: dict(share_of_gain=stat(lambda ix, p=p: d[ix][R['p'][ix] == p].sum() / d[ix].sum(), all_ix, wb),
                                 mean_E_A=float(R['E_A'][R['p'] == p].mean()), mean_E_WE=float(Ew[R['p'] == p].mean()),
                                 rel_change=stat(lambda ix, p=p: Ew[ix][R['p'][ix] == p].sum() / R['E_A'][ix][R['p'][ix] == p].sum() - 1, all_ix, wb))
                         for p in range(5)},
                per_run_interval='episodes resampled within each run, all 5 runs kept (seed %d); other intervals hierarchical (runs, then episodes, seed %d)' % (SEED + 1, SEED))
    print(f'{game} WE gain: event share {gain["event_share_of_gain"]}, per run {[round(gain["per_run"][p]["share_of_gain"]["value"], 3) for p in range(5)]}', flush=True)
    return dict(game=game, label='exploratory', source=f'{outdir}/{game}_a15dev', windows=n, draws=DRAWS, seed=SEED, sanity=dict(ok=ok, **checks),
                calls_x=dict((a, calls[a] / 3.0) for a in present), mean_E=mean_E, mean_E_real=float(Er.mean()), oracle=oracle, we_gain=gain)


if __name__ == '__main__':
    outdir, repdir, games = sys.argv[1], sys.argv[2], sys.argv[3:]
    for g in games:
        res = game_report(outdir, g)
        with open(f'{repdir}/sf2_{g}.json', 'w') as f: json.dump(res, f, indent=1)
        print(json.dumps(res, indent=1), flush=True)
