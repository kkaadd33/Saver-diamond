"""Qbert gate of saver_atari/PLAN_AGENT.md A3 (MASTER_PLAN S17). G1: SAVER 0-4 vs 5 reproduced; G2: SAVER 0-9 vs
6 steps 20-29; G3: SAVER 0-9 vs random flags 10-19. Welch 95% interval, pass only if lower bound > 0 (A3.3).
Sensitivity (A3.4, never decides): all gates without run 0, exact permutation p, SAVER 0-9 vs reproduced, and how
far each lower bound is from 0. Outcome row from A3.9. Minimums from A3.5: 8 scores per 10-run arm, 4 of labels 0-4.
Labels that are neither .run_is_over nor listed in DROPS (comma list, each drop recorded in docs/RUNS.md) stop the read.
Writes saver_atari/RESULT_agent_qbert.md (never overwrites). Self-test on reproduced runs only: G_SELFTEST=1."""
import glob, itertools, os, re, subprocess, sys
import numpy as np
from scipy import stats

P = '/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019'
B = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019'
LINE = re.compile(r'final_return_mean\s+(-?[0-9.]+)')
ARMS = {'SAVER': range(0, 10), 'Random flags': range(10, 20), 'DIAMOND 6 steps': range(20, 30)}


def score(job, k):
    """Last final_return_mean line over all logs of this run, newest file last. Returns (value, file:line) or None."""
    logs = sorted(set(glob.glob(f'{P}/logs/dmd_{job}_s{k}_*.out') + glob.glob(f'{B}/logs/dmd_{job}_s{k}_*.out')),
                  key=os.path.getmtime)
    hit = None
    for f in logs:
        with open(f, errors='replace') as fh:
            for i, l in enumerate(fh, 1):
                m = LINE.search(l)
                if m:
                    hit = (float(m.group(1)), f'{f}:{i}')
    return hit


def welch(a, b):
    a, b = np.asarray(a), np.asarray(b)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d, se = a.mean() - b.mean(), np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = stats.t.ppf(0.975, df) * se
    return d, d - h, d + h, df, stats.ttest_ind(a, b, equal_var=False).pvalue


def perm(a, b):
    """Exact two-sided permutation p on |mean difference|, all splits."""
    x, n, obs = np.r_[a, b], len(a), abs(np.mean(a) - np.mean(b))
    hits = tot = 0
    for idx in itertools.combinations(range(len(x)), n):
        m = np.zeros(len(x), bool); m[list(idx)] = True
        hits += abs(x[m].mean() - x[~m].mean()) >= obs - 1e-9; tot += 1
    return hits / tot, tot


def line(name, a, b, ref):
    d, lo, hi, df, p = welch(a, b)
    pp, n = perm(a, b)
    return (f'- {name} ({len(a)} vs {len(b)}): difference {d:+.1f} ({d / ref * 100:+.1f}%), Welch 95% [{lo:+.1f}, {hi:+.1f}], '
            f'df {df:.1f}, p {p:.4f}; lower bound {"clears" if lo > 0 else "misses"} 0 by {abs(lo):.1f}; '
            f'exact permutation p {pp:.4f} over {n} splits'), lo, hi


repro = [score('qbert', k) for k in range(5)]
R = [v for v, _ in repro]
if os.environ.get('G_SELFTEST'):  # reproduced runs only: welch vs scipy, permutation size 10 vs 10
    a = np.array(R) + 500
    print('repro', R, 'mean', np.mean(R), 'welch', welch(a, R),
          'scipy ci', stats.ttest_ind(a, R, equal_var=False).confidence_interval(0.95))
    print('perm 10v10', perm(np.r_[a, a + 1], np.r_[R, np.array(R) + 1]))
    sys.exit(0)

drops = {int(x) for x in os.environ.get('DROPS', '').split(',') if x}
open_labels = [k for r in ARMS.values() for k in r
               if k not in drops and not os.path.exists(f'{P}/runs/qbert_saver_seed{k}/.run_is_over')]
if open_labels:
    sys.exit(f'labels {open_labels} neither over nor in DROPS: gate not read')

S = {}  # label -> (value, source)
for k in sorted(set(range(30)) - drops):
    S[k] = score('qbertsaver', k)
    if S[k] is None:
        sys.exit(f'label {k} is over but has no final_return_mean: record it as a drop first')
arm = {n: [S[k][0] for k in r if k in S] for n, r in ARMS.items()}
ref = np.mean(R)
commit = subprocess.run(['git', '-C', P, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()

out = [f'# Qbert agent gate (PLAN_AGENT.md A3), job {os.environ.get("SLURM_JOB_ID", "?")}, commit {commit}', '',
       'Score = final_return_mean, mean return over the last 100-episode test (raw game points; paper DIAMOND Qbert 4499.3).',
       f'Percent = difference / reproduced DIAMOND 3-step mean ({ref:.1f}). Drops (A3.5): {sorted(drops) or "none"}.', '',
       '| Arm | Label | Score | Source |', '|---|---|---|---|']
out += [f'| {n} | {k} | {S[k][0]:.1f} | {S[k][1]} |' for n, r in ARMS.items() for k in r if k in S]
out += [f'| DIAMOND 3 steps (reproduced) | run {k} | {v:.1f} | {s} |' for k, (v, s) in enumerate(repro)]
out += ['', '| Arm | n | Mean | SD |', '|---|---|---|---|']
out += [f'| {n} | {len(v)} | {np.mean(v):.1f} | {np.std(v, ddof=1):.1f} |' for n, v in arm.items()]
out += [f'| DIAMOND 3 steps (reproduced) | 5 | {ref:.1f} | {np.std(R, ddof=1):.1f} |', '', '## Gates (A3.3)']

g1s = [S[k][0] for k in range(5) if k in S]
sv, g = arm['SAVER'], {}
for key, name, a, b, need in [('G1', 'G1: SAVER 0-4 minus reproduced', g1s, R, 4),
                              ('G2', 'G2: SAVER 0-9 minus DIAMOND 6 steps', sv, arm['DIAMOND 6 steps'], 8),
                              ('G3', 'G3: SAVER 0-9 minus random flags', sv, arm['Random flags'], 8)]:
    if min(len(a), len(b)) < need:
        out.append(f'- {name}: not shown (fewer than {need} scores, A3.5)'); g[key] = (None, None); continue
    txt, lo, hi = line(name, a, b, ref); out.append(txt); g[key] = (lo, hi)

out += ['', '## Sensitivity, never decides (A3.4)']
s1 = [S[k][0] for k in range(1, 10) if k in S]
out += [line(n, a, b, ref)[0] for n, a, b in [('G1 without run 0', [S[k][0] for k in range(1, 5) if k in S], R),
                                               ('G2 without run 0', s1, arm['DIAMOND 6 steps']),
                                               ('G3 without run 0', s1, arm['Random flags']),
                                               ('Report-only: SAVER 0-9 minus reproduced', sv, R)]]

ok = {k: v[0] is not None and v[0] > 0 for k, v in g.items()}
hi1 = g['G1'][1]
row = (6 if hi1 is not None and hi1 < 0 else 5 if not ok['G1'] else
       {(True, True): 1, (True, False): 2, (False, True): 3, (False, False): 4}[(ok['G2'], ok['G3'])])
behind = [k for k in ('G2', 'G3') if g[k][1] is not None and g[k][1] < 0]
withrun0 = [k for k in ('G1', 'G2', 'G3') if ok[k]]
out += ['', f'**Outcome row {row} of A3.9.** Gates passed: {withrun0 or "none"}. '
        + (f'Shown behind on: {behind}. ' if behind else '')
        + 'Any gate that passes with run 0 and fails without it is worded "passes only with run 0, a score known before '
          'this design was fixed" (A3.4). Not passed means not shown, never no effect.']
text = '\n'.join(out) + '\n'
print(text)
with open(f'{P}/saver_atari/RESULT_agent_qbert.md', 'x') as f:
    f.write(text)
