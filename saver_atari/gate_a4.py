"""A4 gate of saver_atari/PLAN_AGENT.md A4 + A4.6'/A4.7 (filed 16 Nov 2026 12:38, written before any A4 label reported).
G5 (primary): dG mask minus Averaged; G6: dG mask minus random mask. Welch 95% two-sided interval; one-sided alpha 0.025 (Welch t,
H1: difference > 0), Holm across G5 and G6 (smaller one-sided p <= 0.0125, then the other <= 0.025). Interval including 0 = not shown.
G5 needs >= 10 runs in each of its arms (A4.7.3), else "underpowered, not shown". G4 (A3, estimate only): SAVER 0-9 minus all Averaged.
Started = runs/qbert_saver_seed<k>/ exists. Every started label must be .run_is_over or in DROPS (comma list, each drop in docs/RUNS.md),
else the read stops. Score = last final_return_mean line of the run's logs (as gate_qbert.py). Writes saver_atari/RESULT_a4.md (never
overwrites). Synthetic self-test, no log read: G_SELFTEST=1."""
import glob, os, re, sys
import numpy as np
from scipy import stats

P = '/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019'
B = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019'
LINE = re.compile(r'final_return_mean\s+(-?[0-9.]+)')
ARMS = {'dG mask': [*range(100, 105), *range(110, 120)], 'Averaged': [*range(30, 40), *range(130, 135)],
        'Random mask': [*range(105, 110), *range(120, 125)], 'SAVER': [*range(0, 10)]}


def score(job, k):   # copied from gate_qbert.py
    logs = sorted(set(glob.glob(f'{P}/logs/dmd_{job}_s{k}_*.out') + glob.glob(f'{B}/logs/dmd_{job}_s{k}_*.out')), key=os.path.getmtime)
    hit = None
    for f in logs:
        with open(f, errors='replace') as fh:
            for i, l in enumerate(fh, 1):
                m = LINE.search(l)
                if m: hit = (float(m.group(1)), f'{f}:{i}')
    return hit


def welch(a, b):   # difference, 95% two-sided interval, df, one-sided p for H1: mean(a) > mean(b)
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d, se = a.mean() - b.mean(), np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = stats.t.ppf(0.975, df) * se
    return d, d - h, d + h, df, float(stats.t.sf(d / se, df))


def gates(arm):
    """Returns dict name -> (diff, lo, hi, df, p1, n_a, n_b, verdict) for G5, G6 and G4."""
    g = {}
    for key, a, b in (('G5', 'dG mask', 'Averaged'), ('G6', 'dG mask', 'Random mask'), ('G4', 'SAVER', 'Averaged')):
        g[key] = (*welch(arm[a], arm[b]), len(arm[a]), len(arm[b])) if min(len(arm[a]), len(arm[b])) >= 2 else None
    order = sorted((k for k in ('G5', 'G6') if g[k]), key=lambda k: g[k][4])
    holm, alive = {}, True
    for i, k in enumerate(order):
        alive = alive and g[k][4] <= 0.025 / (len(order) - i); holm[k] = alive
    out = {}
    for k in ('G5', 'G6'):
        if g[k] is None: out[k] = None; continue
        under = k == 'G5' and min(g[k][5], g[k][6]) < 10
        v = ('underpowered, not shown' if under else 'PASS (Holm)' if holm[k] and g[k][1] > 0 else 'not shown')
        out[k] = (*g[k], v)
    if g['G4']:
        d, lo, hi = g['G4'][:3]
        out['G4'] = (*g['G4'], 'SAVER shown ahead' if lo > 0 else 'Averaged shown ahead' if hi < 0 else 'no difference shown')
    return out


def fmt(k, t, ref):
    d, lo, hi, df, p1, na, nb, v = t
    return (f'- {k} ({na} vs {nb}): difference {d:+.1f} ({d / ref * 100:+.1f}% of the reproduced DIAMOND mean), Welch 95% [{lo:+.1f}, {hi:+.1f}], '
            f'df {df:.1f}, one-sided p {p1:.4f}: **{v}**')


if os.environ.get('G_SELFTEST'):   # synthetic only: Welch vs scipy, Holm order, underpowered rule
    rng = np.random.default_rng(1)
    a, b = rng.normal(5000, 450, 15), rng.normal(4400, 450, 15)
    d, lo, hi, df, p1 = welch(a, b); ci = stats.ttest_ind(a, b, equal_var=False).confidence_interval(0.95)
    assert abs(lo - ci.low) < 1e-6 and abs(hi - ci.high) < 1e-6
    assert abs(p1 - stats.ttest_ind(a, b, equal_var=False, alternative='greater').pvalue) < 1e-9
    arm = {'dG mask': a, 'Averaged': b, 'Random mask': rng.normal(4400, 450, 10), 'SAVER': rng.normal(4900, 450, 10)}
    r = gates(arm); print({k: (round(v[0], 1), round(v[4], 5), v[-1]) for k, v in r.items()})
    assert r['G5'][-1] == 'PASS (Holm)'
    r2 = gates({**arm, 'Averaged': b[:9]}); assert r2['G5'][-1] == 'underpowered, not shown', r2['G5']
    r3 = gates({**arm, 'dG mask': b + rng.normal(0, 1, 15)}); assert r3['G5'][-1] == 'not shown' and r3['G6'][-1] == 'not shown'
    print('selftest PASS'); sys.exit(0)

drops = {int(x) for x in os.environ.get('DROPS', '').split(',') if x}
started = {n: [k for k in r if os.path.isdir(f'{P}/runs/qbert_saver_seed{k}') and k not in drops] for n, r in ARMS.items()}
open_ = [k for r in started.values() for k in r if not os.path.exists(f'{P}/runs/qbert_saver_seed{k}/.run_is_over')]
if open_: sys.exit(f'labels {open_} started but neither over nor in DROPS: A4 gate not read')
dst = f'{P}/saver_atari/RESULT_a4.md'
if os.path.exists(dst): sys.exit(f'{dst} exists: never overwritten')
repro = [score('qbert', k)[0] for k in range(5)]; ref = float(np.mean(repro))
S = {k: score('qbertsaver', k) for r in started.values() for k in r}
miss = [k for k, v in S.items() if v is None]
if miss: sys.exit(f'labels {miss} over but no final_return_mean line: record as dead (A3.5) and pass via DROPS')
arm = {n: [S[k][0] for k in r] for n, r in started.items()}
res = gates(arm)
out = ['# RESULT A4: dG mask agent test on Qbert (PLAN_AGENT.md A4, A4.6\'+A4.7), read once', '',
       f'Script saver_atari/gate_a4.py; drops {sorted(drops) or "none"}; reproduced DIAMOND mean {ref:.1f} (5 runs).',
       f'Started and over per arm: ' + '; '.join(f'{n} {len(v)} ({min(v) if v else "-"}-{max(v) if v else "-"})' for n, v in started.items()), '']
out += [fmt(k, res[k], ref) for k in ('G5', 'G6', 'G4') if res.get(k)]
out += ['', '| arm | label | final_return_mean | source |', '|---|---|---|---|']
out += [f'| {n} | {k} | {S[k][0]:.1f} | {S[k][1]} |' for n, r in started.items() for k in r]
out += ['', 'Reported, no gate (A4.2): add dG mask vs reproduced / 6 steps / SAVER and random mask vs Averaged with costs in the write-up.']
open(dst, 'x').write('\n'.join(out) + '\n'); print('\n'.join(out))
