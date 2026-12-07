"""A4.24 (saver_atari/PLAN_AGENT.md): free ceiling for checkpoint selection on Qbert, from the stored last-11 episodes only
(saver_atari/out/a4_last11, A4.22). Exploratory, post hoc, report-only, does not change G5/G6; nothing is picked.
Per run: 2000 random splits of each checkpoint's 100 episodes into halves A and B; pick on A, score on B.
Writes saver_atari/RESULT_a424_ceiling.md (never overwrites). numpy only, no new episode."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]
OUT, DST = P / 'saver_atari/out/a4_last11', P / 'saver_atari/RESULT_a424_ceiling.md'
ARMS = {'DIAMOND': [900, 901, 902, 903, 904], 'dG mask': [*range(100, 105), *range(110, 115)],
        'Averaged': [*range(30, 40)], 'Random mask': [*range(105, 110), 120, 121]}
LAST11 = {'DIAMOND': 4471.0, 'dG mask': 6756.6, 'Averaged': 5819.3, 'Random mask': 4792.1}   # RESULT_a4_last11.md
EPOCHS = list(range(950, 1001, 5))
COLLAPSED = {103: 1000, 101: 965, 113: 995}
REF, KILL, NS, NB = 4367.7, 436.8, 2000, 4000
TAG = 'exploratory, post hoc, report-only, does not change G5/G6'
Q = ['(a) best-of-11 minus final', '(b) best-of-11 minus last-11 mean', '(c) avoid the worst minus last-11 mean', '(d) rollback minus final']


def gap_se(m, s, n):   # last checkpoint minus the mean of the others, and the SE of that difference (A4.24.3 d)
    k = m.shape[-1] - 1
    return m[..., -1] - m[..., :-1].mean(-1), np.sqrt(s[..., -1] ** 2 / n + (s[..., :-1] ** 2).sum(-1) / n / k ** 2)


def run_stats(L, R, keep):   # R (11, 100) in epoch order -> (a), (b), (c), (d), share of splits where rollback fires, (f) flag
    idx = np.random.default_rng([20261207, L]).random((NS, 11, 100)).argsort(-1)[:, keep]   # same splits for every variant
    X = np.take_along_axis(np.broadcast_to(R[keep], idx.shape), idx, -1)
    a, b, s = X[..., :50].mean(-1), X[..., 50:].mean(-1), X[..., :50].std(-1, ddof=1)
    n, best, worst = np.arange(NS), a.argmax(1), a.argmin(1)
    g, e = gap_se(a, s, 50); fire = g < -2 * e
    g1, e1 = gap_se(R[keep].mean(1), R[keep].std(1, ddof=1), 100)
    return [(b[n, best] - b[:, -1]).mean(), (b[n, best] - b.mean(1)).mean(),
            ((b.sum(1) - b[n, worst]) / (len(keep) - 1) - b.mean(1)).mean(), np.where(fire, b[:, -2] - b[:, -1], 0.).mean(),
            fire.mean(), float(g1 < -2 * e1)]


def variant(D, drop_runs=(), drop_ckpt=None):   # arm -> (labels, array runs x 6)
    V = {}
    for arm, v in ARMS.items():
        ls = [L for L in v if L not in drop_runs]
        V[arm] = (ls, np.array([run_stats(L, D[L], [i for i, ep in enumerate(EPOCHS) if (drop_ckpt or {}).get(L) != ep]) for L in ls]))
    return V


def table(V):   # lines, pooled point estimate of (a)
    rng = np.random.default_rng(20261208)
    draws = {arm: x[rng.integers(0, len(x), (NB, len(x)))][..., :4] for arm, (_, x) in V.items()}   # (NB, runs, 4), within arm
    rows = [(arm, x[:, :4].mean(0), draws[arm].mean(1), ls, x[:, 5]) for arm, (ls, x) in V.items()]
    allx = np.concatenate([x for _, x in V.values()]); alll = [L for ls, _ in V.values() for L in ls]
    rows.append(('Pooled', allx[:, :4].mean(0), np.concatenate(list(draws.values()), 1).mean(1), alll, allx[:, 5]))
    o = ['| arm | runs | ' + ' | '.join(Q) + ' | (f) runs with final more than 2 SE below the other checkpoints | status |', '|---|---|---|---|---|---|---|---|']
    for arm, m, d, ls, f in rows:
        lo, hi = np.percentile(d, [2.5, 97.5], axis=0)
        cells = [f'{m[j]:+.1f} ({m[j] / REF * 100:+.1f}%) [{lo[j]:+.1f}, {hi[j]:+.1f}]' for j in range(4)]
        fl = [str(L) for L, x in zip(ls, f) if x]
        o.append(f'| {arm} | {len(ls)} | ' + ' | '.join(cells) + f' | {len(fl)} of {len(ls)}' + (f' (labels {", ".join(fl)})' if fl else '') + f' | {TAG} |')
    return o, float(rows[-1][1][0])


def main():
    if DST.exists(): sys.exit(f'{DST} exists: never overwritten')
    files = sorted(OUT.glob('L*_e*.json')); assert len(files) == 352, len(files)
    D = {L: np.array([json.loads((OUT / f'L{L}_e{e}.json').read_text())['returns'] for e in EPOCHS], float) for v in ARMS.values() for L in v}
    assert all(x.shape == (11, 100) for x in D.values())
    for arm, v in ARMS.items():   # A4.24.5: stop unless the last-11 means of RESULT_a4_last11.md are reproduced
        m = np.mean([D[L].mean() for L in v]); assert abs(m - LAST11[arm]) < 0.051, f'last-11 mean of {arm}: {m:.2f} is not {LAST11[arm]}'
    V = variant(D); t0, pa = table(V); t1, p1 = table(variant(D, drop_runs=(104,))); t2, p2 = table(variant(D, drop_ckpt=COLLAPSED))
    kill = (f'FIRED: pooled (a) {pa:+.1f} is under {KILL}; checkpoint selection (the A4.23 direction) is dropped' if pa < KILL else
            f'not fired on all data (pooled (a) {pa:+.1f}, line {KILL}), but it passes ONLY BECAUSE OF THE COLLAPSED CHECKPOINTS: without them pooled (a) is {p2:+.1f}, under the line'
            if p2 < KILL else f'not fired: pooled (a) {pa:+.1f} is at or above {KILL}, and also without the three collapsed checkpoints ({p2:+.1f})')
    commit = subprocess.run(['git', '-C', str(P), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    o = [f'# RESULT A4.24 free ceiling for checkpoint selection on Qbert (PLAN_AGENT.md A4.24): {TAG}', '',
         f'Every line of this file: {TAG}; nothing is picked. The 7 Dec read (saver_atari/RESULT_a4.md: G5, G6 not shown) stands.',
         f'Job {os.environ.get("SLURM_JOB_ID", "?")}; commit {commit}; saver_atari/a424_ceiling.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()} ({TAG}).',
         f'Data: saver_atari/out/a4_last11, 352 files, 32 Qbert runs x 11 checkpoints x 100 real test episodes (A4.22); sanity passed: last-11 means per arm equal RESULT_a4_last11.md '
         f'({", ".join(f"{k} {x}" for k, x in LAST11.items())}) ({TAG}).',
         f'Method: per run, {NS} random splits of each checkpoint\'s 100 episodes into halves A and B (50 each); pick on A, score on B; per-run value = mean over splits. '
         f'Scale: Qbert game score points; % are of {REF} (reproduced DIAMOND final_return_mean). Brackets: 95% percentile interval, cluster bootstrap over runs within arm, {NB} draws; '
         f'rough for arms of 5 or 7 runs; an interval that includes 0 means not shown, not no effect ({TAG}).',
         f'These are ceilings: the selector sees 50 real test episodes per checkpoint; a label-free selector can only do worse ({TAG}).', '',
         f'**Kill line (A4.24.6): {kill}** ({TAG}).', f'Pooled (a): all data {pa:+.1f} ({pa / REF * 100:+.1f}%); without label 104 {p1:+.1f} ({p1 / REF * 100:+.1f}%); '
         f'without the three collapsed checkpoints {p2:+.1f} ({p2 / REF * 100:+.1f}%) ({TAG}).', '', f'All data, 32 runs ({TAG}):', '', *t0, '',
         f'(e1) label 104 removed, 31 runs ({TAG}):', '', *t1, '',
         f'(e2) the three collapsed checkpoints removed (103 epoch 1000, 101 epoch 965, 113 epoch 995; those runs have 10 checkpoints, final = the last one left); '
         f'not a selection rule, it only shows how much rests on these events ({TAG}):', '', *t2, '',
         f'Per run, all data ({TAG}):', '', '| arm | label | ' + ' | '.join(Q) + ' | share of splits where rollback fires | (f) final more than 2 SE below the other ten | status |',
         '|---|---|---|---|---|---|---|---|---|']
    for arm, (ls, x) in V.items():
        o += [f'| {arm} | {L if L < 900 else f"seed {L - 900}"} | ' + ' | '.join(f'{r[j]:+.1f}' for j in range(4)) + f' | {r[4] * 100:.1f}% | {"yes" if r[5] else "no"} | {TAG} |' for L, r in zip(ls, x)]
    DST.write_text('\n'.join(o) + '\n'); print(f'written {DST.name}: {len(o)} lines')


if __name__ == '__main__': main()
