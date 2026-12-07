"""A20 (saver_atari/PLAN.md A20; exploratory, report-only, nothing picked): charged ceiling of a 31% skip mask, and a reward-share null for
the learning-signal share. Usage: a20_ceiling.py a18 | a19.
  a18  the six A18 blocks (stored A16/A16k/A16n arrays) -> saver_atari/RESULT_a20_ceiling.md
  a19  the 26 A19 games (DIAMOND's released models) -> saver_atari/RESULT_a20_ceiling_a19.md; with A19_OUT=<dir> (and GAMES=...) it is the
       code-path check on the A19 dry-run arrays and writes <dir>/RESULT_a20_dry.md (numbers not reported)
a18_audit.py's block() and tools() and a16_steploc.py's load/retall/top run unchanged from their own source (as a19_26games.py score does).
New draws: rng 20261209. Reads only run*.npz arrays and, in mode a19, the A19 result file for one sanity value. No agent log, wandb or
runs/ file. Run with python -I -B."""
import hashlib, os, sys, time, warnings
import numpy as np
MODE = sys.argv[1]; assert MODE in ('a18', 'a19'), MODE   # read before the A18 header resets sys.argv
D = os.path.dirname(os.path.abspath(__file__)); A18 = f'{D}/a18_audit.py'
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
assert sha(A18).startswith('fd198b74'), 'a18_audit.py is not the A18 version (fd198b74)'
g = {'__name__': 'a18_audit', '__file__': A18}
exec(compile(open(A18).read().split('\n# ---- load every block')[0], A18, 'exec'), g)   # A18 header: A16 machinery, block(), tools()
OUT, H, retall, top, block, tools, BLOCKS, pc, pt, minus = (g[k] for k in ('OUT', 'H', 'retall', 'top', 'block', 'tools', 'BLOCKS', 'pc', 'pt', 'minus'))
RATE, MASKS = 0.31, ('sig', 'oracle', 'rnd', 'opt')


def ceiling(R, masks, rng):
    """R: p, cl, e, VT = |V_k - T_k| (charge of a skipped step), LS / LSi (learning signal, real / imagined), Rt / Ri (|reward|, their nulls)."""
    rel, card5, allsteps, ratio, ap, runs = tools(R); e, VT = R['e'], R['VT']; M = dict(masks, opt=np.zeros(e.shape, bool))
    for m in runs: M['opt'][m] = top(e[m] - VT[m], RATE, rng)   # charged-optimal 31%: per run, top 31% of the gain of skipping
    C = {s: np.where(f, VT, e) for s, f in M.items()}; C['unc'] = np.minimum(e, VT)
    for m in runs:   # optimal by construction (same step count per run); a failure is a code error
        assert len({int(f[m].sum()) for f in M.values()}) == 1, 'masks differ in step count'
        assert all(C['opt'][m].sum() <= C[s][m].sum() + 1e-6 for s in M) and C['unc'][m].sum() <= C['opt'][m].sum() + 1e-6, 'optimum not optimal'
    x = dict(N=len(e), bar=float(e.mean()), skip=float((VT < e).mean()), events=int((R['Rt'] > 0).sum()),
             raw={s: float(c.mean()) for s, c in C.items()}, chg={s: allsteps(c, e) for s, c in C.items()})
    x['d_opt'] = minus(x['chg']['opt'], x['chg']['oracle'])
    for s, f in M.items():
        for k, r in (('LS', 'Rt'), ('LSi', 'Ri')):
            a, b = ratio((R[k] * f).sum(1), R[k].sum(1)), ratio((R[r] * f).sum(1), R[r].sum(1)); x[s, k] = (a, b, minus(a, b))
    return x


t0, rng, res, sanity, fail = time.time(), np.random.default_rng(20261209), [], [], []
if MODE == 'a18':
    ORC = {'Qbert DEV': 5.9, 'Qbert fresh': -0.6, 'Boxing fresh': -23.9, 'Krull K1': -14.4, 'Krull K2': -14.3,
           'Qbert fresh, live dG form (A16n)': -0.6}                                                    # RESULT_a18_audit.md oracle rows
    CRED = {'Qbert DEV': 1.78, 'Qbert fresh': 1.87, 'Qbert fresh, live dG form (A16n)': 1.82}           # RESULT_a16n.md A16t, credit / 0.31
    for lab, game, sub, live, noise, *_ in BLOCKS:
        R, _ = block(game, sub, live, noise); ref = 'dGi' if live else 'dG'
        Vr = np.concatenate([np.load(f'{OUT}/{game}_{sub}/run{p}.npz')['V_real'] for p in range(5)]); G = retall(R['rs'], R['V'])
        dT, dE = np.abs(retall(R['r_true'], Vr) - R['T']).max(), np.abs(np.abs(G - R['T']) - R['e']).max()
        assert dT < 1e-6 and dE < 1e-6, f'{lab}: V_real or G not aligned with the A16 unit ({dT}, {dE})'
        R.update(VT=np.abs(R['V'][:, :H] - R['T']), LS=np.abs(R['T'] - Vr[:, :H]), LSi=np.abs(G - R['V'][:, :H]), Rt=np.abs(R['r_true']).astype(float),
                 Ri=np.abs(R['rs']))
        x = ceiling(R, dict(sig=R[f'f_{ref}_0.31'], oracle=R['f_oracle_0.31'], rnd=R['f_rnd_0.31']), rng); x.update(lab=lab, ref=ref)
        chk = [('top-e_k oracle charged change vs WE (%)', 100 * x['chg']['oracle'][0], ORC[lab], 0.1, 'RESULT_a18_audit.md')]
        if lab in CRED: chk.append((f'{ref} share of |T - V_real| / 0.31', x['sig', 'LS'][0][0] / RATE, CRED[lab], 0.01, 'RESULT_a16n.md, A16t'))
        for nm, v, want, tol, wf in chk:
            ok = abs(v - want) < tol; sanity.append(f'{lab}: {nm} {v:+.3f}; reference {want:+.2f} ({wf}): {"PASS" if ok else "FAIL"}')
            print('SANITY', sanity[-1], flush=True); fail += [] if ok else [sanity[-1]]
        res.append(x)
else:
    warnings.simplefilter('ignore', RuntimeWarning)   # 0/0 in a game or bootstrap draw without a reward event prints as nan
    DRY = 'A19_OUT' in os.environ; OUT19 = os.environ.get('A19_OUT', OUT)
    ALL = ('Alien', 'Amidar', 'Assault', 'Asterix', 'BankHeist', 'BattleZone', 'Boxing', 'Breakout', 'ChopperCommand', 'CrazyClimber',
           'DemonAttack', 'Freeway', 'Frostbite', 'Gopher', 'Hero', 'Jamesbond', 'Kangaroo', 'Krull', 'KungFuMaster', 'MsPacman', 'Pong',
           'PrivateEye', 'Qbert', 'RoadRunner', 'Seaquest', 'UpNDown')   # PLAN.md A19 list (code/src/utils.py ATARI_100K_GAMES)
    GAMES = os.environ['GAMES'].split(',') if os.environ.get('GAMES') else ALL
    RF19 = f'{OUT19}/RESULT_a19_dry.md' if DRY else f'{D}/RESULT_a19_26games.md'; A19R = open(RF19).read().splitlines()
    for game in GAMES:
        rng0, R = np.random.default_rng(20261109), {}   # a19_26games.py score flag stream, same draw order
        for p in range(5):
            z = np.load(f'{OUT19}/a19_{game.lower()}/run{p}.npz'); rt = z['r_true']; T = retall(rt, z['V_real'])
            rs = np.where(z['u'] < z['pm_A'], -1., np.where(z['u'] > 1 - z['pp_A'], 1., 0.)); G = retall(rs, z['V_A']); e = np.abs(G - T)
            S = dict(dN=np.abs(retall(z['pp_A'] - z['pm_A'], z['V_A']) - retall(z['pp_Ai'] - z['pm_Ai'], z['V_Ai'])), h=z['h_A'].astype(float),
                     rnd=rng0.random(rt.shape), step=np.broadcast_to(np.arange(H, dtype=float), rt.shape).copy(), oracle=e)
            F = {s: top(v, RATE, rng0) for s, v in S.items()}
            r = dict(p=np.full(len(rt), p), cl=p * 1000 + z['episode'], e=e, VT=np.abs(z['V_A'][:, :H] - T), LS=np.abs(T - z['V_real'][:, :H]),
                     LSi=np.abs(G - z['V_A'][:, :H]), Rt=np.abs(rt).astype(float), Ri=np.abs(rs), f_sig=F['dN'], f_oracle=F['oracle'], f_rnd=F['rnd'])
            for k, v in r.items(): R.setdefault(k, []).append(v)
        R = {k: np.concatenate(v) for k, v in R.items()}
        want = float(next(l for l in A19R if l.startswith(f'| {game} |')).split('|')[-2])   # first table: mean e_k is the last column
        ok = abs(R['e'].mean() - want) < 1e-4
        sanity.append(f'{game}: mean e_k {R["e"].mean():.5f}; A19 {want:.4f} ({os.path.basename(RF19)}): {"PASS" if ok else "FAIL"}'); print('SANITY', sanity[-1], flush=True)
        if not ok: fail.append(sanity[-1]); continue
        x = ceiling(R, dict(sig=R['f_sig'], oracle=R['f_oracle'], rnd=R['f_rnd']), rng); x.update(lab=game, ref='dN'); res.append(x)
if fail:
    print('SANITY FAIL, stop: no A20 number printed or written'); sys.exit(2)
print(f'sanity PASS ({time.time() - t0:.0f} s)', flush=True)

# ---- numbers (log), then the result file
sh = lambda t: f'{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]'
cell_a = lambda x, s: f'{x["raw"][s]:.4f} ({pc(x["chg"][s])})'
cell_b = lambda t: f'{sh(t[0])} / {t[1][0]:.3f} / {pt(t[2])}'
for x in res:
    print(f'{x["lab"]}: mean e {x["bar"]:.4f}; charged {x["ref"]} / oracle / rnd / opt: ' + '; '.join(cell_a(x, s) for s in MASKS)
          + f'; opt minus oracle {pt(x["d_opt"])}; unconstrained {cell_a(x, "unc")}, skips {x["skip"]:.3f}', flush=True)
    for s in MASKS: print(f'{x["lab"]} {s}: learning signal share / reward share / excess {cell_b(x[s, "LS"])}; imagined {cell_b(x[s, "LSi"])}', flush=True)
job, commit, plan = (os.environ.get(k, '?') for k in ('SLURM_JOB_ID', 'COMMIT', 'A20_PLAN'))
A19M = MODE == 'a19'; DRYRUN = A19M and DRY
SIG = 'dN mask' if A19M else 'dG mask (dGi in the live block)'
NM = dict(sig=SIG, oracle='top-e_k oracle 31%', rnd='random 31%', opt='charged-optimal 31%', unc='unconstrained optimum')
V, Bk = ('V^A', 'Game') if A19M else ('V^WE', 'Block')
L = [('# RESULT A20 DRY RUN (code-path check on the A19 dry-run arrays; numbers not reported)' if DRYRUN else
      f'# RESULT A20{" (c), 26 A19 games" if A19M else " (a, b)"}: charged ceiling of a 31% skip mask and a reward-share null for the learning-signal share'),
     '**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A20). '
     'Offline proxy (critic-target error of a fixed final agent), not agent score.**',
     f'Plan: saver_atari/PLAN.md A20 ({plan}), filed before any of these numbers existed. Job {job} on {os.uname()[1]}, {time.strftime("%Y-%m-%dT%H:%M:%S%z")}, '
     f'log joblogs/a20_{job}.out; repo commit {commit}.',
     f'Script saver_atari/a20_ceiling.py sha256 {sha(os.path.abspath(__file__))}; a18_audit.py (sha256 {sha(A18)}) block() and tools() and',
     f'a16_steploc.py load/retall/top run unchanged. Python {sys.executable}, numpy {np.__version__}.',
     (f'Data: {OUT19}/a19_<game>/run0-4.npz (A19: 5 collection blocks per game of one released model); sanity value from {RF19}.' if A19M else
      f'Data (stored arrays, nothing new generated): the A18 blocks in {OUT}/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2,'
      ' qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz.') + ' No agent log, wandb or runs/ file was read.',
     f'Unit: e_k = |G_k - T_k| (sign-clipped reward points, lower is better; G = imagined lambda-return with the sampled sign reward and the imagined',
     f'critic values {V}_k, T = lambda-return of the true sign rewards on V_real; gamma 0.985, lambda 0.95, H 15). Charge: a skipped step keeps no target, so',
     f'the critic stays at its own value and the step is charged |{V}_k - T_k|; a kept step keeps e_k. Charged error = mean over ALL steps, raw (change vs no',
     'mask). Every mask flags 31% of the steps of each ' + ('collection block' if A19M else 'run') + '; charged-optimal 31% = the top 31% of e_k - '
     f'|{V}_k - T_k| (tie-breaks rng 20261209); unconstrained optimum = mean(min(e_k, |{V}_k - T_k|)).',
     'Hierarchical bootstrap (' + ('blocks' if A19M else 'runs') + ', then episodes), 4000 draws, seed 20261108, 95% in brackets; "minus" and "excess" in points on the same draws.',
     '', '## Sanity (run first; every line must pass before any A20 number is printed or written)'] + [f'- {s}' for s in sanity] + [
     '- By construction (asserted per ' + ('block' if A19M else 'run') + '): the charged-optimal 31% total is at most every other 31% mask\'s, the unconstrained optimum at most that.',
     '', '## (a) Charged error over all steps: raw (change vs no mask) [95%]', '',
     f'| {Bk} | mean e_k, no mask | ' + ' | '.join(NM[s] for s in MASKS) + ' | charged-optimal minus top-e_k oracle (points) | unconstrained optimum (share of steps skipped) |',
     '|---|---|---|---|---|---|---|---|']
L += [f'| {x["lab"]} | {x["bar"]:.4f} | ' + ' | '.join(cell_a(x, s) for s in MASKS) + f' | {pt(x["d_opt"])} | {cell_a(x, "unc")}; {x["skip"]:.3f} |' for x in res]
if not A19M:
    q = next(x for x in res if x['lab'] == 'Qbert fresh'); c = q['chg']['opt']
    L += ['', f'**Pre-registered reading (A20): the charged-optimal 31% mask on Qbert fresh changes the charged error by {pc(c)}. ' +
          ('This is -15.0% or lower, so "skip masks are capped on Qbert" is not supported on this proxy.' if 100 * c[0] <= -15 else
           'This is above -15.0%: no 31% skip mask, even one built from the true target, lowers the charged error on Qbert fresh by 15% or more on this proxy.')
          + (' Its interval includes 0: not shown.' if c[1] <= 0 <= c[2] else '') + '**']
L += ['', '## (b) Learning-signal share of the flagged steps vs its reward-share null',
      'Each cell: learning-signal share on the flagged steps [95%] / reward share on the same steps (null) / excess = share minus null, points [95%].',
      'Reading (descriptive): an excess whose interval includes 0 means the share is what the mask\'s share of reward events gives.']
for k, nm in (('LS', 'learning signal |T_k - V_real_k| (A16t / offline.tex definition); null = share of |r_true_k| (true reward events)'),
              ('LSi', f'imagined form |G_k - {V}_k| (the agent\'s own target minus value); null = share of the sampled imagined |r_k|')):
    L += ['', f'### {nm}', '', f'| {Bk} | ' + ' | '.join(NM[s] for s in MASKS) + ' |', '|---|---|---|---|---|']
    L += [f'| {x["lab"]} | ' + ' | '.join(cell_b(x[s, k]) for s in MASKS) + ' |' for x in res]
if A19M:
    md = lambda f: float(np.nanmedian([f(x) for x in res]))
    co = [x['chg']['opt'] for x in res]
    L += ['', f'## Across the {len(res)} games (descriptive; nothing picked)',
          '- Charged change vs no mask, median over games: ' + '; '.join(f'{NM[s]} {100 * md(lambda x: x["chg"][s][0]):+.1f}%' for s in MASKS + ('unc',)) + '.',
          f'- Charged-optimal 31%: interval below 0 in {sum(t[2] < 0 for t in co)} games, above 0 in {sum(t[1] > 0 for t in co)}.',
          '- Median excess (points), learning signal / imagined form: ' + '; '.join(f'{NM[s]} {100 * md(lambda x: x[s, "LS"][2][0]):+.1f} / '
                                                                                   f'{100 * md(lambda x: x[s, "LSi"][2][0]):+.1f}' for s in MASKS) + '.',
          '- No true reward event in the windows (learning-signal null undefined, nan): ' + (', '.join(x['lab'] for x in res if x['events'] == 0) or 'none') + '.']
L += ['', '## Limits', 'Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. The charge assumes a',
      'skipped step leaves the critic at its own value and does not model what the actor loses. The charged-optimal masks use the true target: they are',
      'ceilings, not usable signals. T is a window-truncated lambda-return on V_real (critic bootstrap at the window end).'] + (
     ['No dG on the A19 arrays (one released checkpoint per game, no weight average); dN is not dG. The blocks are collection seeds of one model, not',
      'training seeds. The released models are not our reproduced runs.'] if A19M else
     ['Every block was read before (A16, A16k, A16n, A17, A18): this is a re-score with new metrics, not a new confirmation. Rows other than the dGi mask',
      'and its excess in the live block equal Qbert fresh.'])
rf = f'{OUT19}/RESULT_a20_dry.md' if DRYRUN else f'{D}/RESULT_a20_ceiling{"_a19" if A19M else ""}.md'
open(rf, 'w').write('\n'.join(L) + '\n'); print(f'wrote {rf} ({time.time() - t0:.0f} s)'); print('done')
