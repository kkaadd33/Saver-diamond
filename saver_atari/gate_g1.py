"""G1 of saver_atari/PLAN_AGENT.md A3.3 (= E1, registered 25 Oct): SAVER labels 0-4 minus the 5 reproduced Qbert runs.
Welch 95% interval, pass only if the lower bound > 0. Also, per A3.4: the same without run 0 and an exact permutation test.
Reads only labels 0-4 and the reproduced runs; prints nothing about any other arm. Used only for the lane rule A3.8.
Refuses to run unless all of labels 0-4 have .run_is_over."""
import glob, itertools, os, re, subprocess, sys
import numpy as np
from scipy import stats

P = '/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019'
B = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019'
LINE = re.compile(r'final_return_mean\s+(-?[0-9.]+)')


def score(job, k):
    """Last final_return_mean line over all logs of this run, newest file last. Returns (value, file:line)."""
    logs = sorted(set(glob.glob(f'{P}/logs/dmd_{job}_s{k}_*.out') + glob.glob(f'{B}/logs/dmd_{job}_s{k}_*.out')),
                  key=os.path.getmtime)
    hit = None
    for f in logs:
        with open(f, errors='replace') as fh:
            for i, l in enumerate(fh, 1):
                m = LINE.search(l)
                if m:
                    hit = (float(m.group(1)), f'{f}:{i}')
    if hit is None:
        sys.exit(f'no final_return_mean for {job} label {k}')
    return hit


def welch(a, b):
    a, b = np.asarray(a), np.asarray(b)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d, se = a.mean() - b.mean(), np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = stats.t.ppf(0.975, df) * se
    p = stats.ttest_ind(a, b, equal_var=False).pvalue
    return d, d - h, d + h, df, p


def perm(a, b):
    """Exact two-sided permutation p on |mean difference|, all splits."""
    x, n, obs = np.r_[a, b], len(a), abs(np.mean(a) - np.mean(b))
    hits = tot = 0
    for idx in itertools.combinations(range(len(x)), n):
        m = np.zeros(len(x), bool); m[list(idx)] = True
        hits += abs(x[m].mean() - x[~m].mean()) >= obs - 1e-9; tot += 1
    return hits / tot, tot


if os.environ.get('G1_SELFTEST'):  # reads reproduced runs only; checks welch against scipy and the reproduced mean
    R = [score('qbert', k)[0] for k in range(5)]
    a = np.array(R) + 500
    ci = stats.ttest_ind(a, R, equal_var=False).confidence_interval(0.95)
    print('repro', R, 'mean', np.mean(R), 'welch', welch(a, R), 'scipy ci', ci, 'perm', perm(a, R))
    sys.exit(0)

missing = [k for k in range(5) if not os.path.exists(f'{P}/runs/qbert_saver_seed{k}/.run_is_over')]
if missing:
    sys.exit(f'labels {missing} not over: G1 not read')

saver = [score('qbertsaver', k) for k in range(5)]
repro = [score('qbert', k) for k in range(5)]
S, R = [v for v, _ in saver], [v for v, _ in repro]
commit = subprocess.run(['git', '-C', P, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()

out = [f'# G1 on Qbert (PLAN_AGENT.md A3.3 = E1), job {os.environ.get("SLURM_JOB_ID", "?")}, commit {commit}', '',
       'Score = final_return_mean, mean return over the last 100-episode test (raw game points; paper DIAMOND Qbert 4499.3).', '',
       '| Run | Score | Source |', '|---|---|---|']
out += [f'| SAVER label {k} | {v:.1f} | {s} |' for k, (v, s) in enumerate(saver)]
out += [f'| DIAMOND reproduced run {k} | {v:.1f} | {s} |' for k, (v, s) in enumerate(repro)]
out += ['', f'SAVER mean {np.mean(S):.1f} (SD {np.std(S, ddof=1):.1f}); reproduced mean {np.mean(R):.1f} (SD {np.std(R, ddof=1):.1f}; RESULT_qbert.md says 4367.7)', '']
for name, a in [('G1 (labels 0-4)', S), ('Without run 0 (A3.4, sensitivity only)', S[1:])]:
    d, lo, hi, df, p = welch(a, R)
    pp, n = perm(a, R)
    out.append(f'- {name}: difference {d:+.1f} ({d / np.mean(R) * 100:+.1f}% of reproduced mean), Welch 95% [{lo:+.1f}, {hi:+.1f}], '
               f'df {df:.1f}, p {p:.4f}; exact permutation p {pp:.4f} over {n} splits')
d, lo, hi, _, _ = welch(S, R)
verdict = 'PASS (lower bound > 0)' if lo > 0 else ('shown behind (upper bound < 0, outcome 6)' if hi < 0 else 'not shown (interval includes 0, outcome 5)')
out += ['', f'**G1: {verdict}.** Only use before the other arms finish: lane rule A3.8 (CrazyClimber arms start only if G1 passed).']
text = '\n'.join(out) + '\n'
print(text)
with open(f'{P}/saver_atari/RESULT_g1.md', 'x') as f:
    f.write(text)
