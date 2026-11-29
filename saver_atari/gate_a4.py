"""A4 gate, Qbert (saver_atari/PLAN_AGENT.md A4, A4.6'+A4.7, A4.11.3, A4.16). Rewritten 29 Nov 2026 while every A4 score is blinded.
G5 (primary): dG mask minus Averaged; G6: dG mask minus random mask. Welch, H1: difference > 0, Holm across G5 and G6 (smaller one-sided
p <= 0.0125, then the other <= 0.025); the first Holm step is decided by the 97.5% two-sided interval, printed beside the 95%.
Interval including 0 = not shown.
Arm membership: docs/a4_started_set.txt only (A4.16.1; 27 labels: Averaged 10, dG mask 10, random mask 7). The minimum-10 rule for G5
counts started labels; dead-run drops (DROPS, comma list, each recorded in docs/RUNS.md) do not change it (A4.11.3). If G5 is
underpowered it leaves the Holm family and G6 is reported alone at one-sided 0.0125, labelled exploratory.
Read once, when every started label is .run_is_over or in DROPS (A4.16.2). SAVER 0-9 are not needed; G4 and G8 belong to the G2/G3 read.
Sensitivity, report-only (A4.11.3): exact permutation p for G5 and G6; resume count and GPU type per run; G5/G6 with resume count as a
covariate. Score = last final_return_mean line of the run's logs. Writes saver_atari/RESULT_a4.md (never overwrites).
G_SELFTEST=1: synthetic self-test (no log is read)."""
import glob, itertools, os, re, sys
import numpy as np
from scipy import stats

P = os.environ.get('GATE_ROOT', '/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019')   # GATE_ROOT: fake run tree (job_gate_a4_selftest.sh)
B = os.environ.get('GATE_ROOT', '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019')
LINE = re.compile(r'final_return_mean\s+(-?[0-9.]+)')
RANGES = {'dG mask': [*range(100, 105), *range(110, 120)], 'Averaged': [*range(30, 40), *range(130, 135)],
          'Random mask': [*range(105, 110), *range(120, 125)]}
EXPECT = {'Averaged': 10, 'dG mask': 10, 'Random mask': 7}   # A4.16.1
MIN_FINAL = {'Averaged': 8, 'dG mask': 8, 'Random mask': 6}   # A3.5 (8 of 10); A4.20 (6 of 7, same 80% share rounded up)
DROP_LINE = 'listed drop: Qbert label {k}'   # A4.20: the exact phrase a drop's docs/RUNS.md line must contain


def started_set(path):
    """Labels of the frozen started set, grouped by arm. Stops on any label outside the three A4 arms or a count other than A4.16.1."""
    labels = [int(x) for x in open(path).read().split()]
    arm = {n: [k for k in labels if k in r] for n, r in RANGES.items()}
    if len(set(labels)) != len(labels) or sum(map(len, arm.values())) != len(labels): sys.exit(f'{path}: duplicate or non-A4 label')
    if {n: len(v) for n, v in arm.items()} != EXPECT: sys.exit(f'{path}: counts {[(n, len(v)) for n, v in arm.items()]} differ from A4.16.1')
    return arm


def score(job, k):   # copied from gate_qbert.py
    logs = sorted(set(glob.glob(f'{P}/logs/dmd_{job}_s{k}_*.out') + glob.glob(f'{B}/logs/dmd_{job}_s{k}_*.out')), key=os.path.getmtime)
    hit = None
    for f in logs:
        with open(f, errors='replace') as fh:
            for i, l in enumerate(fh, 1):
                m = LINE.search(l)
                if m: hit = (float(m.group(1)), f'{f}:{i}')
    return hit


def welch(a, b, level=0.95):   # difference, two-sided interval, df, one-sided p for H1: mean(a) > mean(b)
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d, se = a.mean() - b.mean(), np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = stats.t.ppf(0.5 + level / 2, df) * se
    return d, d - h, d + h, df, float(stats.t.sf(d / se, df))


def perm_p(a, b):   # exact one-sided permutation p of mean(a) - mean(b) over all relabelings
    x = np.concatenate([a, b]).astype(float); n, obs = len(a), np.mean(a) - np.mean(b); hits = tot = 0
    for idx in itertools.combinations(range(len(x)), n):
        m = np.zeros(len(x), bool); m[list(idx)] = True
        hits += x[m].mean() - x[~m].mean() >= obs - 1e-9; tot += 1
    return hits / tot


def gates(arm, n_started):
    """arm: name -> scores of labels over (drops removed); n_started: name -> started count. Returns name -> dict.
    A gate with fewer final scores than MIN_FINAL in either arm is 'not shown' and leaves the Holm family (A3.5, A4.20)."""
    out = {}
    for k, a, b in (('G5', 'dG mask', 'Averaged'), ('G6', 'dG mask', 'Random mask')):
        if min(len(arm[a]), len(arm[b])) < 2: out[k] = dict(na=len(arm[a]), nb=len(arm[b]), v='not shown (fewer than 2 final scores)'); continue
        d, lo, hi, df, p = welch(arm[a], arm[b]); _, lo975, hi975, _, _ = welch(arm[a], arm[b], 0.975)
        out[k] = dict(d=d, lo=lo, hi=hi, lo975=lo975, hi975=hi975, df=df, p=p, na=len(arm[a]), nb=len(arm[b]))
        if len(arm[a]) < MIN_FINAL[a] or len(arm[b]) < MIN_FINAL[b]: out[k]['v'] = 'not shown (too few final scores, A3.5/A4.20)'
    if min(n_started['dG mask'], n_started['Averaged']) < 10 and 'v' not in out['G5']: out['G5']['v'] = 'underpowered, not shown'
    fam = [k for k in ('G5', 'G6') if 'v' not in out[k]]
    if 'v' in out['G5'] and fam == ['G6']:   # G5 out of the family: G6 alone at one-sided 0.0125, exploratory (A4.11.3)
        out['G6']['v'] = 'exploratory: shown at one-sided 0.0125' if out['G6']['p'] <= 0.0125 and out['G6']['lo975'] > 0 else 'exploratory: not shown'
        return out
    alive = True   # Holm over the fixed family of 2: step 1 at 0.0125 (97.5% interval), step 2 at 0.025 (95%); a lone G5 keeps 0.0125 (A4.20)
    for i, k in enumerate(sorted(fam, key=lambda k: out[k]['p'])):
        alive = alive and out[k]['p'] <= 0.025 / (2 - i) and out[k]['lo975' if i == 0 else 'lo'] > 0
        out[k]['v'] = f'PASS (Holm step {i + 1})' if alive else 'not shown'
    return out


def check_drops(drops, started, is_over, runs_md):
    """A3.5: a drop must be a started label that is not over and has its docs/RUNS.md line (never a finished run, never by score)."""
    bad = [k for k in drops if all(k not in v for v in started.values())]
    bad += [k for k in drops if is_over(k)]
    bad += [k for k in drops if DROP_LINE.format(k=k) not in runs_md]
    if bad: sys.exit(f'DROPS {sorted(set(bad))}: not started, already over, or no "{DROP_LINE}" line in docs/RUNS.md')


def manifest(k):   # (resume count, GPU types) from docs/manifests/Qbert_<k>.txt; one 'job=' line per start or resume
    try: t = open(f'{P}/docs/manifests/Qbert_{k}.txt').read()
    except OSError: sys.exit(f'docs/manifests/Qbert_{k}.txt missing: resume count unknown')
    return max(t.count(' job=') - 1, 0), '+'.join(sorted(set(re.findall(r'GPU 0: (.+?) \(UUID', t)))) or 'unknown'


def covariate(a, b, ra, rb):   # OLS score ~ 1 + arm + resumes: arm coefficient and 95% interval; None if not estimable
    y = np.r_[a, b]; X = np.c_[np.ones(len(y)), np.r_[np.ones(len(a)), np.zeros(len(b))], np.r_[ra, rb]]
    if np.linalg.matrix_rank(X) < 3 or len(y) <= 3: return None
    beta, *_ = np.linalg.lstsq(X, y, rcond=None); res = y - X @ beta; dof = len(y) - 3
    se = np.sqrt(res @ res / dof * np.linalg.inv(X.T @ X)[1, 1]); h = stats.t.ppf(0.975, dof) * se
    return beta[1], beta[1] - h, beta[1] + h


def fmt(k, g, ref):
    if 'd' not in g: return f"- {k} ({g['na']} vs {g['nb']} over): **{g['v']}**"
    pc = lambda x: f'{x:+.1f} ({x / ref * 100:+.1f}%)'
    return (f"- {k} ({g['na']} vs {g['nb']} over): difference {pc(g['d'])}, Welch 95% [{pc(g['lo'])}, {pc(g['hi'])}], "
            f"97.5% [{pc(g['lo975'])}, {pc(g['hi975'])}], df {g['df']:.1f}, one-sided p {g['p']:.4f}: **{g['v']}**")


def report(name, a, b, ref):   # report-only Welch 95% line, no verdict (A4.2)
    d, lo, hi, df, _ = welch(a, b)
    return f'- {name} ({len(a)} vs {len(b)}): {d:+.1f} ({d / ref * 100:+.1f}%), Welch 95% [{lo:+.1f}, {hi:+.1f}], df {df:.1f} (report-only)'


def selftest():
    import tempfile
    rng = np.random.default_rng(1)
    f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False)
    f.write('\n'.join(map(str, [*range(30, 40), *range(100, 105), *range(110, 115), *range(105, 110), 120, 121])) + '\n'); f.close()
    arm_l = started_set(f.name); assert {n: len(v) for n, v in arm_l.items()} == EXPECT and 112 in arm_l['dG mask'] and 121 in arm_l['Random mask']
    with open(f.name, 'a') as fh: fh.write('80\n')
    try: started_set(f.name); raise AssertionError('non-A4 label accepted')
    except SystemExit: pass
    a, b = rng.normal(5000, 450, 10), rng.normal(4400, 450, 10)
    d, lo, hi, df, p1 = welch(a, b); t = stats.ttest_ind(a, b, equal_var=False); ci = t.confidence_interval(0.95)
    assert abs(lo - ci.low) < 1e-6 and abs(hi - ci.high) < 1e-6
    assert abs(welch(a, b, 0.975)[1] - t.confidence_interval(0.975).low) < 1e-6
    assert abs(p1 - stats.ttest_ind(a, b, equal_var=False, alternative='greater').pvalue) < 1e-9
    s, w = rng.normal(0, 1, 5), rng.normal(0, 1, 4)   # permutation p vs scipy's exact permutation test
    ref = stats.permutation_test((s, w), lambda x, y: np.mean(x) - np.mean(y), permutation_type='independent', alternative='greater', n_resamples=np.inf).pvalue
    assert abs(perm_p(s, w) - ref) < 1e-9, (perm_p(s, w), ref)
    full = dict(Averaged=10, **{'dG mask': 10, 'Random mask': 7})
    arm = {'dG mask': a, 'Averaged': b, 'Random mask': rng.normal(4000, 300, 7)}   # clear gaps, so the both-pass path is tested
    r = gates(arm, full); assert r['G5']['v'].startswith('PASS') and r['G6']['v'].startswith('PASS'), r
    r = gates({**arm, 'Averaged': b[:9]}, full); assert r['G5']['v'].startswith('PASS'), 'a drop must not make G5 underpowered (A4.11.3)'
    r = gates(arm, {**full, 'Averaged': 9}); assert r['G5']['v'] == 'underpowered, not shown' and r['G6']['v'].startswith('exploratory'), r
    r = gates({**arm, 'dG mask': b + rng.normal(0, 1, 10)}, full); assert r['G5']['v'] == r['G6']['v'] == 'not shown', r
    r = gates({**arm, 'Random mask': a[:7] + 2000}, full); assert r['G6']['v'] == 'not shown' and r['G5']['v'] == 'PASS (Holm step 1)', r
    # Holm order: G6 has the smaller p, G5 has p in (0.0125, 0.025] -> G6 step 1 passes, G5 passes at step 2 only
    base = np.linspace(-1, 1, 10)
    mk = lambda gap5, gap6, sd=450: {'dG mask': 5000 + sd * base, 'Averaged': 5000 - gap5 + sd * base, 'Random mask': 5000 - gap6 + sd * base[:7]}
    gap = next(g for g in np.arange(100, 1000, 1.0) if 0.0125 < welch(*[mk(g, 0)[x] for x in ('dG mask', 'Averaged')])[4] <= 0.025)
    r = gates(mk(gap, 2000), full); assert r['G6']['v'] == 'PASS (Holm step 1)' and r['G5']['v'] == 'PASS (Holm step 2)', r
    g6 = next(g for g in np.arange(100, 1500, 1.0) if 0.0125 < welch(mk(0, g)['dG mask'], mk(0, g)['Random mask'])[4] <= 0.025)
    r = gates(mk(gap, g6), full); assert r['G5']['v'] == r['G6']['v'] == 'not shown', ('both p in (0.0125, 0.025]: step 1 fails, so step 2 must not pass', r)
    # underpowered: G6 alone at 0.0125, so p in (0.0125, 0.025] is not shown
    r = gates(mk(2000, g6), {**full, 'Averaged': 9}); assert r['G6']['v'] == 'exploratory: not shown', r
    # A3.5/A4.20: 7 of 10 final scores -> not shown even if large; random mask 5 of 7 -> G6 not shown, lone G5 keeps 0.0125
    r = gates({**mk(2000, 2000), 'dG mask': (5000 + 450 * base)[:7]}, full); assert r['G5']['v'].startswith('not shown (too few') and r['G6']['v'].startswith('not shown (too few'), r
    r = gates({**mk(gap, 2000), 'Random mask': (3000 + 450 * base)[:5]}, full); assert r['G6']['v'].startswith('not shown (too few') and r['G5']['v'] == 'not shown', r
    # drops: a finished label, an unlisted one, or one outside the set stops; a listed open one passes and does not change n
    st = {'Averaged': [30, 31], 'dG mask': [100], 'Random mask': [105]}; runs_md = DROP_LINE.format(k=31) + '\n'
    for bad, over_ in (({31}, {31}), ({30}, set()), ({99}, set())):
        try: check_drops(bad, st, lambda k: k in over_, runs_md); raise AssertionError(f'drop {bad} accepted')
        except SystemExit: pass
    check_drops({31}, st, lambda k: False, runs_md)
    beta = covariate(a, b, rng.integers(0, 3, 10), rng.integers(0, 3, 10)); assert beta is not None and beta[1] < beta[0] < beta[2]
    os.unlink(f.name); print('selftest PASS')


if __name__ == '__main__':
    if os.environ.get('G_SELFTEST'): selftest(); sys.exit(0)
    import subprocess
    started = started_set(f'{P}/docs/a4_started_set.txt')
    drops = {int(x) for x in os.environ.get('DROPS', '').split(',') if x}
    is_over = lambda k: os.path.exists(f'{P}/runs/qbert_saver_seed{k}/.run_is_over')
    check_drops(drops, started, is_over, open(f'{P}/docs/RUNS.md').read())
    open_ = [k for v in started.values() for k in v if k not in drops and not is_over(k)]
    if open_: sys.exit(f'labels {open_} started but neither over nor in DROPS: A4 gate not read')
    dst = f'{P}/saver_atari/RESULT_a4.md'
    if os.path.exists(dst): sys.exit(f'{dst} exists: never overwritten')
    over = {n: [k for k in v if k not in drops] for n, v in started.items()}
    M = {k: manifest(k) for v in over.values() for k in v}   # stops before any score is read if a manifest is missing
    S = {k: score('qbertsaver', k) for v in over.values() for k in v}
    miss = [k for k, v in S.items() if v is None]
    if miss: sys.exit(f'labels {miss} over but no final_return_mean line: record as dead (A3.5) and pass via DROPS')
    R = [score('qbert', k) for k in range(5)]
    if None in R: sys.exit('reproduced Qbert logs missing')
    repro = np.array([x[0] for x in R]); ref = float(repro.mean())
    arm = {n: np.array([S[k][0] for k in v]) for n, v in over.items()}
    res = gates(arm, {n: len(v) for n, v in started.items()})
    commit = subprocess.run(['git', '-C', P, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    out = [f"# RESULT A4: dG mask agent test on Qbert (PLAN_AGENT.md A4, A4.6'+A4.7, A4.11.3, A4.16, A4.20), read once", '',
           f'Script saver_atari/gate_a4.py, job {os.environ.get("SLURM_JOB_ID", "?")}, commit {commit}; started set docs/a4_started_set.txt; drops {sorted(drops) or "none"}; '
           f'reproduced DIAMOND mean {ref:.1f} (5 runs; % below are of this mean). Scale: Qbert game score points (final_return_mean, 100 test episodes per run).',
           'Started / over per arm: ' + '; '.join(f'{n} {len(started[n])} / {len(over[n])}' for n in started), '',
           '| arm | runs | mean | SD |', '|---|---|---|---|', f'| DIAMOND 3 steps (reproduced) | 5 | {ref:.1f} | {repro.std(ddof=1):.1f} |']
    out += [f'| {n} | {len(v)} | {v.mean():.1f} | {v.std(ddof=1):.1f} |' for n, v in arm.items() if len(v) > 1]
    out += ['', 'Gates (A4, A4.11.3):'] + [fmt(k, res[k], ref) for k in ('G5', 'G6')]
    out += ['', 'Report-only (A4.2), compute beside each: dG mask 2.0x denoiser calls, the others 1.0x (A4.11.5):',
            report('dG mask minus reproduced DIAMOND 3 steps', arm['dG mask'], repro, ref),
            report('Random mask minus Averaged', arm['Random mask'], arm['Averaged'], ref)]
    out += ['', 'Sensitivity (report-only, A4.11.3):']
    for k, a, b in (('G5', 'dG mask', 'Averaged'), ('G6', 'dG mask', 'Random mask')):
        c = covariate(arm[a], arm[b], [M[x][0] for x in over[a]], [M[x][0] for x in over[b]])
        out.append(f'- {k}: exact permutation one-sided p {perm_p(arm[a], arm[b]):.4f}; with resume count as covariate: '
                   + (f'{c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]' if c else 'not estimable'))
    out += ['', '| arm | label | final_return_mean | resumes | GPU | source |', '|---|---|---|---|---|---|']
    out += [f'| {n} | {k} | {S[k][0]:.1f} | {M[k][0]} | {M[k][1]} | {S[k][1]} |' for n, v in over.items() for k in v]
    out += ['', 'Reported elsewhere: G4 and G8 with the G2/G3 read, G7 when 80-84 are over (A4.16.2); costs beside every result (A4.11.5).']
    open(dst, 'x').write('\n'.join(out) + '\n'); print('\n'.join(out))
