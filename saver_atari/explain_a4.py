"""E1-E4 explanation checks after the one Qbert read (docs/plan_20261127/DECISION_TREE.md section 2, frozen 27 Nov; saver_atari/PLAN_AGENT.md
A4.21.2, A4.21.4). Exploratory, report-only, no claim: the pre-registered G5/G6 verdicts stay those of saver_atari/RESULT_a4.md.
Reads result files only, never logs/, wandb/ or runs/: per-run A4 scores, G5/G6 and report-only lines from saver_atari/RESULT_a4.md;
the 5 reproduced DIAMOND runs from RESULT_qbert.md; E4 inputs from saver_atari/RESULT_a16.md, RESULT_a16k.md, RESULT_a14_krull.md;
E1 context from saver_atari/RESULT_a15.md. welch() is imported unchanged from saver_atari/gate_a4.py.
E1: Averaged (labels 30-39 of docs/a4_started_set.txt; 130-134 never started) minus the 5 reproduced runs, Welch 95% two-sided, raw and %
of the reproduced mean; exact two-sided permutation p as sensitivity. E2: G5 and G6 side by side plus random mask minus Averaged.
E3: for each gate not shown, the upper end of its 95% interval in A4.21.4 wording. E4: offline dG skip change vs reward-event share.
Writes saver_atari/RESULT_a4_explain.md (never overwrites; the script must be committed and unchanged). PREVIEW=1: print only, no file.
E_SELFTEST=1: synthetic checks, no result file read."""
import hashlib, itertools, os, re, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)   # python -I drops the script folder from sys.path
import numpy as np
from scipy import stats
from gate_a4 import welch   # the A4 read's Welch code, reused exactly

P = os.path.dirname(HERE)
N = r'([+-]?[0-9]+(?:\.[0-9]+)?)'
TAG = '(exploratory, report-only, no claim)'
E3_WORDS = 'gains larger than {x}% are unlikely at 95%; smaller gains are not excluded'   # A4.21.4, verbatim
A4, QB = 'saver_atari/RESULT_a4.md', 'RESULT_qbert.md'
A15, A16, A16K, A14 = (f'saver_atari/RESULT_{x}.md' for x in ('a15', 'a16', 'a16k', 'a14_krull'))


def lines(rel, pat):   # every (match, 'file lN') whose line matches pat
    with open(os.path.join(P, rel)) as fh:
        return [(m, f'{rel} l{i}') for i, l in enumerate(fh, 1) if (m := re.search(pat, l.rstrip('\n')))]


def one(rel, pat):   # the single matching line; stops if there is none or several
    h = lines(rel, pat)
    if len(h) != 1: sys.exit(f'{rel}: {len(h)} lines match {pat!r}, need exactly 1')
    return h[0]


def perm_p2(a, b):   # exact two-sided permutation p: share of all relabelings with |mean(a) - mean(b)| >= observed
    x = np.concatenate([a, b]).astype(float); n, obs = len(a), abs(np.mean(a) - np.mean(b)); hits = tot = 0
    for idx in itertools.combinations(range(len(x)), n):
        m = np.zeros(len(x), bool); m[list(idx)] = True
        hits += abs(x[m].mean() - x[~m].mean()) >= obs - 1e-9; tot += 1
    return hits / tot, tot


def side(lo, hi): return 'interval includes 0' if lo <= 0 <= hi else 'interval above 0' if lo > 0 else 'interval below 0'


def sha(rel, k=64): return hashlib.sha256(open(os.path.join(P, rel), 'rb').read()).hexdigest()[:k]


def git(*a): return subprocess.run(['git', '-C', P, *a], capture_output=True, text=True).stdout.strip()


def read_a4():
    """Per-run scores by arm (checked against the printed n, mean, SD), G5/G6 lines, the report-only random-minus-Averaged line."""
    head, _ = one(A4, rf'job (\d+), commit ([0-9a-f]{{40}});.*reproduced DIAMOND mean {N} \(5 runs')
    arm, src = {}, {}
    for m, s in lines(A4, rf'^\| (dG mask|Averaged|Random mask) \| (\d+) \| {N} \| \d+ \| [^|]+ \| [^|]+ \|$'):
        arm.setdefault(m.group(1), {})[int(m.group(2))] = float(m.group(3)); src.setdefault(m.group(1), []).append(s)
    summ = {m.group(1): (int(m.group(2)), float(m.group(3)), float(m.group(4)), s)
            for m, s in lines(A4, rf'^\| (DIAMOND 3 steps \(reproduced\)|dG mask|Averaged|Random mask) \| (\d+) \| {N} \| {N} \|$')}
    if set(arm) != {'dG mask', 'Averaged', 'Random mask'} or len(summ) != 4: sys.exit(f'{A4}: arm tables not as expected')
    for k, v in arm.items():   # scores are printed to 0.1 points, so means may move by <= 0.05
        x = np.array(list(v.values())); n, mu, sd, s = summ[k]
        if len(x) != n or abs(x.mean() - mu) > 0.1 or abs(x.std(ddof=1) - sd) > 0.2: sys.exit(f'{k}: per-run table disagrees with {s}')
    keys = 'g na nb d dp lo lop hi hip lo975 lo975p hi975 hi975p df p v'.split()
    G = {}
    for m, s in lines(A4, rf'^- (G5|G6) \((\d+) vs (\d+) over\): difference {N} \({N}%\), Welch 95% \[{N} \({N}%\), {N} \({N}%\)\], '
                          rf'97\.5% \[{N} \({N}%\), {N} \({N}%\)\], df {N}, one-sided p {N}: \*\*(.+)\*\*$'):
        g = dict(zip(keys, m.groups())); G[g['g']] = {k: (g[k] if k in ('g', 'v') else float(g[k])) for k in keys} | {'src': s}
    if set(G) != {'G5', 'G6'}: sys.exit(f'{A4}: G5/G6 lines not found')
    m, s = one(A4, rf'^- Random mask minus Averaged \((\d+) vs (\d+)\): {N} \({N}%\), Welch 95% \[{N}, {N}\], df {N} \(report-only\)$')
    rr = dict(zip('na nb d dp lo hi df'.split(), map(float, m.groups()))) | {'src': s}
    return dict(job=head.group(1), commit=head.group(2), ref=float(head.group(3)), arm=arm, src=src, summ=summ, G=G, rr=rr)


def read_repro():
    m, s = one(QB, rf'^\| Ours \| ([0-9.]+(?:, [0-9.]+)*) \| {N} \| {N} \|$')
    x = np.array([float(v) for v in m.group(1).split(', ')])
    if len(x) != 5 or abs(x.mean() - float(m.group(2))) > 0.05 or abs(x.std(ddof=1) - float(m.group(3))) > 0.05: sys.exit(f'{s}: not 5 runs or mean/SD off')
    return x, s


def read_e4():
    """Offline dG skip change vs WE (fresh blocks, frozen A16 pick) and the share of steps with a reward event (A13; A10 where given)."""
    q, sq = one(A16, rf'^\| H16a vs WE \| {N}% \[{N}, {N}\] \|')
    b, sb = one(A16, rf'^Boxing fresh \(decides nothing\): mask 31% {N}% \[{N}, {N}\]')
    one(A16K, r'^\| Krull, dG mask 31%, card 5 \| K1 \(SEED0 \d+, replicate\) \| K2 \(SEED0 \d+, decides\) \|$')   # column order K1, K2
    k, sk = one(A16K, rf'^\| vs WE \(H16a\) \| {N}% \[{N}, {N}\]; runs [^|]+\| \*\*{N}% \[{N}, {N}\]\*\*')
    h, _ = one(A14, r'^\| Measure \|(.+)\|$'); r, sr = one(A14, r'^\| Steps with a reward event \|(.+)\|$')
    share = dict(zip([c.strip() for c in h.group(1).split('|')], [float(c.strip().rstrip('%')) for c in r.group(1).split('|')]))
    f = lambda m, i=0: tuple(map(float, m.groups()[i:i + 3]))
    return [dict(game='Qbert', dg=f(q), note='fresh block, H16a', src=sq, a13=share['Qbert A13'], a10=share.get('Qbert A10'), ssrc=sr),
            dict(game='Krull', dg=f(k, 3), note=f'K2 block, decides; K1 {f(k)[0]:+.1f}% [{f(k)[1]:+.1f}, {f(k)[2]:+.1f}]', src=sk,
                 a13=share['Krull A13'], a10=share.get('Krull A10'), ssrc=sr),
            dict(game='Boxing', dg=f(b), note='fresh block', src=sb, a13=share['Boxing A13'], a10=share.get('Boxing A10'), ssrc=sr)]


def build(job, commit):
    a4 = read_a4(); repro, srepro = read_repro(); ref = float(repro.mean())
    if abs(ref - a4['ref']) > 0.05: sys.exit(f'reproduced mean {ref} differs from RESULT_a4.md {a4["ref"]}')
    n5, mu5, sd5, _ = a4['summ']['DIAMOND 3 steps (reproduced)']
    if n5 != 5 or abs(mu5 - ref) > 0.05 or abs(sd5 - repro.std(ddof=1)) > 0.05: sys.exit('RESULT_a4.md reproduced row differs from RESULT_qbert.md')
    started = [int(x) for x in open(f'{P}/docs/a4_started_set.txt').read().split()]
    avg_l = sorted(k for k in started if 30 <= k <= 39)
    if avg_l != list(range(30, 40)) or any(130 <= k <= 134 for k in started) or sorted(a4['arm']['Averaged']) != avg_l:
        sys.exit('Averaged labels are not 30-39 of docs/a4_started_set.txt (A4.21.2)')
    arm = {k: np.array([v[x] for x in sorted(v)]) for k, v in a4['arm'].items()}
    pc = lambda x: f'{x:+.1f} ({x / ref * 100:+.1f}%)'
    # recompute G5, G6 and the report-only line from the per-run table (0.1-point scores); stop if they do not repeat RESULT_a4.md
    gap = 0.0
    for g, x, y in (('G5', 'dG mask', 'Averaged'), ('G6', 'dG mask', 'Random mask'), ('rr', 'Random mask', 'Averaged')):
        t = a4['rr'] if g == 'rr' else a4['G'][g]; d, lo, hi, df, p = welch(arm[x], arm[y])
        gap = max(gap, abs(d - t['d']), abs(lo - t['lo']), abs(hi - t['hi']))
        if gap > 1.0 or abs(df - t['df']) > 0.1 or (len(arm[x]), len(arm[y])) != (t['na'], t['nb']) or (g != 'rr' and abs(p - t['p']) > 0.002):
            sys.exit(f'{g}: recomputed Welch differs from {t["src"]}')
    # E1
    d, lo, hi, df, p1 = welch(arm['Averaged'], repro); p2w = 2 * min(p1, 1 - p1); pp, tot = perm_p2(arm['Averaged'], repro)
    wa, sa = one(A15, rf'^\| WE vs A \| {N}% \[{N}, {N}\] \|')
    G5, G6, rr = a4['G']['G5'], a4['G']['G6'], a4['rr']
    out = ['# RESULT A4 explain: checks E1-E4 after the one Qbert read (exploratory, report-only, no claim)', '',
           f'Script saver_atari/explain_a4.py sha256 {sha("saver_atari/explain_a4.py")}, job {job}, commit {commit}; welch() imported unchanged '
           f'from saver_atari/gate_a4.py (sha256 {sha("saver_atari/gate_a4.py")}).',
           'Rules: docs/plan_20261127/DECISION_TREE.md section 2 (E1-E4, frozen 27 Nov); saver_atari/PLAN_AGENT.md A4.21.2 (E1), A4.21.4 (E3 wording).',
           'Inputs, sha256 first 16 hex: ' + ', '.join(f'{f} {sha(f, 16)}' for f in (A4, QB, 'docs/a4_started_set.txt', A15, A16, A16K, A14)) + '.',
           f'No file under logs/, wandb/ or runs/ is read: A4 scores are the per-run values printed in {A4} (read job {a4["job"]}, to 0.1 points).',
           f'Scale: Qbert game score points (final_return_mean, 100 test episodes per run); % are of the reproduced DIAMOND mean {ref:.1f} '
           '(5 runs), as in RESULT_a4.md.',
           f'Every line below is exploratory, report-only, no claim. The pre-registered verdicts are those of RESULT_a4.md: G5 {G5["v"]}, G6 {G6["v"]}.', '',
           '## E1. Does lower imagination error buy score at all? (A4.21.2)',
           f'- E1, Averaged (labels 30-39) minus reproduced DIAMOND 3 steps ({len(arm["Averaged"])} vs {len(repro)}), 1.0x vs 1.0x denoiser calls: '
           f'{pc(d)}, Welch 95% [{pc(lo)}, {pc(hi)}], df {df:.1f}, two-sided p {p2w:.4f} {TAG}',
           f'- E1 sensitivity: exact permutation two-sided p {pp:.4f} (all {tot} relabelings of the {len(arm["Averaged"]) + len(repro)} runs; '
           f'|difference of means| >= observed; assumes the runs exchangeable under no difference, while the SDs differ, '
           f'{arm["Averaged"].std(ddof=1):.1f} vs {repro.std(ddof=1):.1f}) {TAG}',
           f'- E1 context (decision tree E1): offline imagined-return error E of the averaged model vs plain DIAMOND on Qbert '
           f'{float(wa.group(1)):+.1f}% [{float(wa.group(2)):+.1f}, {float(wa.group(3)):+.1f}] ({sa}, DEV block, lower is better) {TAG}',
           '- E1 caveat: the 5 reproduced runs were read 28 Oct (RESULT_qbert.md), before and apart from the A4 arms, which were interleaved only '
           'with each other (PLAN_AGENT.md A4.3); dates, nodes and resume counts are not matched. Not a gate; no multiplicity correction ' + TAG,
           f'- E1 inputs: Averaged ' + ', '.join(f'{k} {a4["arm"]["Averaged"][k]:.1f}' for k in avg_l) + f' ({a4["src"]["Averaged"][0]}-'
           f'{a4["src"]["Averaged"][-1].split()[-1]}); reproduced ' + ', '.join(f'{x:.1f}' for x in repro) + f' ({srepro}) {TAG}', '',
           '## E2. Is the gain from choosing steps or from removing data?',
           'Decision tree: "G6 (dG skip minus random skip) read beside G5; if both skip arms sit together, data removal offsets the cleaning."', '',
           '| line | comparison (denoiser calls) | runs | difference | Welch 95% | df | one-sided p | read | status |', '|---|---|---|---|---|---|---|---|---|']
    for g, name in (('G5', 'dG mask minus Averaged (2.0x vs 1.0x)'), ('G6', 'dG mask minus Random mask (2.0x vs 1.0x)')):
        t = a4['G'][g]
        out.append(f'| {g} | {name} | {t["na"]:.0f} vs {t["nb"]:.0f} | {pc(t["d"])} | [{pc(t["lo"])}, {pc(t["hi"])}] | {t["df"]:.1f} | {t["p"]:.4f} | '
                   f'{t["v"]} (gate, {t["src"]}) | restated; E2 reading exploratory, report-only, no claim |')
    out.append(f'| report-only | Random mask minus Averaged (1.0x vs 1.0x) | {rr["na"]:.0f} vs {rr["nb"]:.0f} | {pc(rr["d"])} | [{pc(rr["lo"])}, '
               f'{pc(rr["hi"])}] | {rr["df"]:.1f} | n/a | {side(rr["lo"], rr["hi"])}, report-only (A4.2, {rr["src"]}) | exploratory, report-only, no claim |')
    tog = ('neither shown nor excluded: the G6 interval includes 0, and no equivalence margin was pre-registered (A4.11.4)'
           if G6['lo'] <= 0 <= G6['hi'] else f'excluded at 95%: the G6 interval lies {side(G6["lo"], G6["hi"]).split()[-2]} 0')
    out += ['', f'- E2 check: G5, G6 and the report-only line recomputed with welch() from the per-run table repeat RESULT_a4.md within '
                f'{gap:.1f} points (scores printed to 0.1) {TAG}',
            f'- E2 reading: dG skip minus random skip {pc(G6["d"])} ({side(G6["lo"], G6["hi"])}); dG skip minus Averaged {pc(G5["d"])} '
            f'({side(G5["lo"], G5["hi"])}); random skip minus Averaged {pc(rr["d"])} ({side(rr["lo"], rr["hi"])}, report-only, no multiplicity '
            f'correction). Whether both skip arms sit together, the decision-tree case for "data removal offsets the cleaning", is {tog} {TAG}', '',
            f'## E3. How large could a hidden effect be? (A4.21.4 wording; % of the reproduced DIAMOND mean {ref:.1f})']
    for g, name in (('G5', 'dG mask minus Averaged'), ('G6', 'dG mask minus Random mask')):
        t = a4['G'][g]; x = f'{t["hip"]:.1f}'
        out.append(f'- {g}, {name}: {t["v"]}, no bound needed {TAG}' if t['v'].startswith('PASS') else
                   f'- {g}, {name}: "{E3_WORDS.format(x=x)}" (upper end of the Welch 95% interval, {t["hi"]:+.1f} points; '
                   f'{t["src"]}) {TAG}')
    out += [f'- A gate that is not shown is never read as a small effect (A4.11.4) {TAG}', '',
            '## E4. Does the offline effect track reward frequency? (descriptive only, 3 games)',
            'Offline unit: per-step critic-target error |G_k - T_k| (sign-clipped reward points), change of the frozen A16 pick (dG, mask top 31%, '
            'card 5) vs WE, hierarchical bootstrap 95%, negative = less error. Event share: steps with a reward event, base A (A13; A10 in brackets).', '',
            '| game | offline dG skip change vs WE, 95% | source | steps with a reward event, A13 (A10) | source | status |', '|---|---|---|---|---|---|']
    E4 = read_e4()
    for e in E4:
        c, lo4, hi4 = e['dg']; a10 = 'n/a' if e['a10'] is None else f'{e["a10"]:.1f}%'
        out.append(f'| {e["game"]} | {c:+.1f}% [{lo4:+.1f}, {hi4:+.1f}] ({e["note"]}) | {e["src"]} | {e["a13"]:.1f}% '
                   f'({a10}) | {e["ssrc"]} | exploratory, report-only, no claim |')
    srt = sorted(E4, key=lambda e: e['a13']); red = [-e['dg'][0] for e in srt]
    mono = all(red[i] > red[i + 1] for i in range(len(red) - 1))
    out += ['', '- E4 reading: by reward-event share (A13) ' + '; '.join(f'{e["game"]} {e["a13"]:.1f}% -> {e["dg"][0]:+.1f}%' for e in srt)
            + f'. The offline reduction {"falls" if mono else "does not fall"} monotonically as event share rises. The two columns come from '
            f'different data blocks (dG: A16/A16k fresh blocks; event share: A13); 3 games, no trend claimed {TAG}']
    return '\n'.join(out) + '\n'


def selftest():
    import tempfile
    rng = np.random.default_rng(7)
    s, w = rng.normal(0, 1, 6), rng.normal(0.5, 1, 4)   # exact two-sided permutation p vs scipy's exact test on |difference|
    ref = stats.permutation_test((s, w), lambda x, y: abs(np.mean(x) - np.mean(y)), permutation_type='independent',
                                 alternative='greater', n_resamples=np.inf).pvalue
    p, tot = perm_p2(s, w); assert abs(p - ref) < 1e-9 and tot == 210, (p, ref, tot)
    p, tot = perm_p2(np.arange(10.) + 100, np.arange(5.)); assert tot == 3003 and abs(p - 1 / 3003) < 1e-12, (p, tot)   # only the observed split is as extreme
    a, b = rng.normal(6000, 1400, 10), rng.normal(4400, 380, 5)   # the imported welch() still matches scipy's Welch interval
    d, lo, hi, df, p1 = welch(a, b); ci = stats.ttest_ind(a, b, equal_var=False).confidence_interval(0.95)
    assert abs(lo - ci.low) < 1e-6 and abs(hi - ci.high) < 1e-6
    assert abs(2 * min(p1, 1 - p1) - stats.ttest_ind(a, b, equal_var=False).pvalue) < 1e-9
    assert side(-1, 2) == 'interval includes 0' and side(1, 2) == 'interval above 0' and side(-2, -1) == 'interval below 0'
    assert E3_WORDS.format(x='65.5') == 'gains larger than 65.5% are unlikely at 95%; smaller gains are not excluded'
    f = tempfile.NamedTemporaryFile('w', suffix='.md', delete=False); f.write('| x | 1.0 |\n| x | 2.0 |\n'); f.close()
    assert len(lines(f.name, r'^\| x \|')) == 2
    try: one(f.name, r'^\| x \|'); raise AssertionError('two matching lines accepted')
    except SystemExit: pass
    try: one(f.name, r'^\| y \|'); raise AssertionError('no matching line accepted')
    except SystemExit: pass
    os.unlink(f.name); print('selftest PASS')


if __name__ == '__main__':
    if os.environ.get('E_SELFTEST'): selftest(); sys.exit(0)
    job, commit = os.environ.get('SLURM_JOB_ID', '?'), git('rev-parse', 'HEAD')
    if os.environ.get('PREVIEW'): print(build(job, commit + ' (preview, script not yet committed)'), end=''); sys.exit(0)
    dst = f'{P}/saver_atari/RESULT_a4_explain.md'
    if os.path.exists(dst): sys.exit(f'{dst} exists: never overwritten')
    if git('status', '--porcelain', '--', 'saver_atari/explain_a4.py'): sys.exit('saver_atari/explain_a4.py is not committed or changed since its commit')
    text = build(job, commit); open(dst, 'x').write(text); print(text, end='')
