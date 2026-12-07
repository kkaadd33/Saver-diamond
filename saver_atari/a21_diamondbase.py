"""A21 (saver_atari/PLAN.md A21; exploratory, report-only, nothing picked): SAVER's 31% skip when the agent imagines with plain DIAMOND
(current weights A, the main rollout) and WE is only the check copy. a18_audit.py block() and tools() and a16_steploc.py load/retall/top run
unchanged from their own source (as a20_ceiling.py does). New draws: rng 20261210. Reads only run*.npz arrays and, for one sanity value,
out/qbert_a15dev/report_a15.json. No agent log, wandb or runs/ file. Run with python -I -B. Writes saver_atari/RESULT_a21_diamondbase.md."""
import hashlib, json, os, sys, time
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); A18 = f'{D}/a18_audit.py'
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
assert sha(A18).startswith('fd198b74'), 'a18_audit.py is not the A18 version (fd198b74)'
g = {'__name__': 'a18_audit', '__file__': A18}
exec(compile(open(A18).read().split('\n# ---- load every block')[0], A18, 'exec'), g)   # A18 header: A16 machinery, block(), tools()
OUT, H, retall, top, block, tools, BLOCKS, pc, pt, minus, runs_s = (g[k] for k in
    ('OUT', 'H', 'retall', 'top', 'block', 'tools', 'BLOCKS', 'pc', 'pt', 'minus', 'runs_s'))
RATE, BATCH, MASKS = 0.31, 32, ('sig', 'rnd', 'opt')
WE_A18 = {'Qbert DEV': 0.6290, 'Qbert fresh': 0.6956, 'Boxing fresh': 0.8278, 'Krull K1': 2.4879, 'Krull K2': 2.4602,
          'Qbert fresh, live dG form (A16n)': 0.6956}   # RESULT_a18_audit.md "WE per-target error"
A15_A = json.load(open(f'{OUT}/qbert_a15dev/report_a15.json'))['mean_E']['A']   # RESULT_a15.md l29 "A (plain DIAMOND) 0.624"


def amain(game, sub, src, k):
    """Main rollout k ('A' stored in the block, or 'Ai' from the A16n dir src): e_k, charge |V_k - T_k|, T, max |V_0 - V_real_0|."""
    e, VT, T, v0 = [], [], [], 0.
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); y = np.load(f'{OUT}/{src}/run{p}.npz') if src else z
        assert np.array_equal(z['episode'], y['episode']) and np.array_equal(z['t0'], y['t0']), f'run {p}: windows differ'
        t = retall(z['r_true'], z['V_real']); V = y[f'V_{k}']
        rs = np.where(z['u'] < y[f'pm_{k}'], -1., np.where(z['u'] > 1 - y[f'pp_{k}'], 1., 0.))   # shared draws u, as eval_a13.err
        e.append(np.abs(retall(rs, V) - t)); VT.append(np.abs(V[:, :H] - t)); T.append(t); v0 = max(v0, float(np.abs(V[:, 0] - z['V_real'][:, 0]).max()))
    return np.concatenate(e), np.concatenate(VT), np.concatenate(T), v0


def topb(s, rng):   # live loss_mask: top round(0.31 x 32 x 15) = 149 steps of each 32-window batch (a16 top, tie-breaks rng)
    f = np.zeros(s.shape, bool)
    for b in range(0, len(s), BATCH): f[b:b + BATCH] = top(s[b:b + BATCH], RATE, rng)
    return f


t0, rng, res, sanity, fail = time.time(), np.random.default_rng(20261210), [], [], []
for lab, game, sub, live, noise, *_ in BLOCKS:
    R, _ = block(game, sub, live, noise); ref = 'dGi' if live else 'dG'; N = len(R['p'])
    assert np.all(np.diff(R['p']) >= 0) and np.all(np.bincount(R['p']) % BATCH == 0), f'{lab}: runs not in 32-window batches'
    rel, card5, allsteps, ratio, ap, runs = tools(R)
    chk = [(f'{lab}: WE per-target error, all steps (A18 unit)', R['e'].mean(), WE_A18[lab], 1e-4, 'RESULT_a18_audit.md')]
    for k in (('A', 'Ai') if live else ('A',)):
        eA, VT, T, v0 = amain(game, sub, live if k == 'Ai' else None, k)
        nm = lab + (', main Ai (A16n second-noise A rollout)' if k == 'Ai' else ', main A')
        dT = float(np.abs(T - R['T']).max())
        chk.append((f'{nm}: max |T - A18 T|', dT, 0., 1e-6, 'a16_steploc.load'))
        if lab == 'Qbert DEV': chk.append((f'{nm}: step-0 mean e^A_0', eA[:, 0].mean(), A15_A, 1e-6, 'qbert_a15dev/report_a15.json mean_E.A; RESULT_a15.md l29 0.624'))
        M = dict(sig=topb(R[f's_{ref}'], rng), rnd=topb(rng.random(eA.shape), rng), opt=topb(eA - VT, rng))
        C = {s: np.where(f, VT, eA) for s, f in M.items()}; bs = lambda x: x.reshape(-1, BATCH * H).sum(1)
        assert all(np.all(bs(f) == round(RATE * BATCH * H)) for f in M.values()), 'a mask does not skip 149 steps per batch'
        assert all(np.all(bs(C['opt']) <= bs(C[s]) + 1e-6) for s in M), 'charged optimum not optimal per batch'
        x = dict(lab=nm, ref=ref, N=N, bar=float(eA.mean()), barWE=float(R['e'].mean()), v0=v0, d=None)
        for s, f in M.items():
            x[s] = dict(kept_raw=float(eA[~f].mean()), kept=card5(eA, f), chg_raw=float(C[s].mean()), chg=allsteps(C[s], eA))
        x['d'] = minus(x['sig']['chg'], x['rnd']['chg']); res.append(x)
    for nm, v, want, tol, wf in chk:
        ok = abs(v - want) <= tol; sanity.append(f'{nm} {v:.7f}; reference {want:.7f} ({wf}, tolerance {tol:g}): {"PASS" if ok else "FAIL"}')
        print('SANITY', sanity[-1], flush=True); fail += [] if ok else [sanity[-1]]
if fail:
    print('SANITY FAIL, stop: no A21 number printed or written'); sys.exit(2)
print(f'sanity PASS ({time.time() - t0:.0f} s)', flush=True)

# ---- numbers (log), then the result file
cell = lambda x, s, m: f'{x[s][m + "_raw"]:.4f} ({pc(x[s][m])})'
for x in res:
    print(f'{x["lab"]}: mean e^A {x["bar"]:.4f} (WE {x["barWE"]:.4f}); ' + '; '.join(f'{s} kept {cell(x, s, "kept")} charged {cell(x, s, "chg")}' for s in MASKS)
          + f'; {x["ref"]} minus random charged {pt(x["d"])}; {x["ref"]} charged per run {runs_s(x["sig"]["chg"])}; max |V^A_0 - V_real_0| {x["v0"]:.2e}', flush=True)
q = next(x for x in res if x['lab'] == 'Qbert fresh, main A'); c = q['sig']['chg']; below = c[2] < 0
job, commit, plan = (os.environ.get(k, '?') for k in ('SLURM_JOB_ID', 'COMMIT', 'A21_PLAN'))
NM = dict(sig='dG mask (dGi in the live block)', rnd='random 31%', opt='charged-optimal 31% (A20 oracle)')
L = ['# RESULT A21: SAVER\'s 31% skip with plain DIAMOND (current weights A) as the imagining model, WE only as the check copy',
     '**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A21). '
     'Offline proxy (critic-target error of a fixed final agent), not agent score.**',
     f'Plan: saver_atari/PLAN.md A21 ({plan}), filed before any of these numbers existed. Job {job} on {os.uname()[1]}, {time.strftime("%Y-%m-%dT%H:%M:%S%z")}, '
     f'log joblogs/a21_{job}.out; repo commit {commit}.',
     f'Script saver_atari/a21_diamondbase.py sha256 {sha(os.path.abspath(__file__))}; a18_audit.py (sha256 {sha(A18)}) block() and tools() and',
     f'a16_steploc.py load/retall/top run unchanged. Python {sys.executable}, numpy {np.__version__}.',
     f'Data (stored arrays, nothing new generated): the A18 blocks in {OUT}/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2,'
     ' qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz; one sanity value from qbert_a15dev/report_a15.json. No agent log, wandb or runs/ file was read.',
     'Unit: e^A_k = |G^A_k - T_k| (sign-clipped reward points, lower is better). G^A = lambda-return of the main A rollout (epoch-1000 current denoiser,',
     'same context, actions and noise as WE) with its sampled sign reward (shared draws u) and its critic values V^A; T = lambda-return of the true',
     'sign rewards on V_real, the same single critic run on the real frames (T uses neither V^A nor V^WE, so it is the A18 T unchanged); gamma 0.985,',
     'lambda 0.95, H 15. Masks skip the top 149 of the 480 steps of each 32-window batch (live loss_mask). Kept = mean e^A over kept steps; charged =',
     'mean over ALL steps of e^A_k (kept) and |V^A_k - T_k| (skipped, the A18 lost-data charge). Changes are vs no skip on A (mean e^A over all steps).',
     'Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets; "minus" in points on the same draws. New draws: rng 20261210.',
     '', '## Sanity (run first; every line must pass before any A21 number is printed or written)'] + [f'- {s}' for s in sanity] + [
     '- RESULT_a18_audit.md has no A-rollout row; the A15 Qbert DEV step-0 E of A (above) is the only A error printed before for these blocks.',
     '- By construction (asserted per batch): every mask skips 149 steps; the charged-optimal total is at most dG\'s and random\'s.',
     '- max |V^A_0 - V_real_0| per row (both are the critic on the last real context frame): ' + '; '.join(f'{x["lab"]} {x["v0"]:.1e}' for x in res) + '.',
     '', '## Kept-step and charged error with A as the main rollout: raw (change vs no skip on A) [95%]', '',
     '| Block, main rollout (flag) | mean e^A, no skip (WE, A18) | ' + ' | '.join(f'{NM[s]}: kept | {NM[s]}: charged' for s in MASKS)
     + ' | dG (dGi) minus random, charged (points) | dG (dGi) charged, per run |', '|---|---|' + '---|' * 8]
L += [f'| {x["lab"]} ({x["ref"]}) | {x["bar"]:.4f} ({x["barWE"]:.4f}) | ' + ' | '.join(f'{cell(x, s, "kept")} | {cell(x, s, "chg")}' for s in MASKS)
      + f' | {pt(x["d"])} | {runs_s(x["sig"]["chg"])} |' for x in res]
L += ['', f'**Pre-registered decision line (A21): the charged dG-skip change on Qbert fresh, main A, is {pc(c)}. ' +
      ('Its 95% interval lies below 0: this offline proxy is consistent with "SAVER skip on plain DIAMOND" on Qbert; any agent arm still needs its own '
       'PLAN_AGENT.md amendment, cost check and ceiling card.' if below else
       'Its 95% interval does not lie below 0: "SAVER skip on plain DIAMOND" is not supported offline on Qbert, and no agent arm is built from this.')
      + (' The interval includes 0: not shown.' if c[1] <= 0 <= c[2] else '') + '**',
      '', '## Limits', 'Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. The charge assumes a',
      'skipped step leaves the critic at its own value and does not model what the actor loses; one fixed critic, no training feedback. The charged-optimal',
      'mask uses the true target: a ceiling, not a usable signal. T is a window-truncated lambda-return on V_real. In the live block with main A, the A part of',
      'dGi is the second-noise A rollout, not the main one; the main-Ai row is the live form with the roles swapped. Every block was read before (A16, A16k,',
      'A16n, A17, A18, A20): this is a re-score, not a new confirmation.']
rf = f'{D}/RESULT_a21_diamondbase.md'; open(rf, 'w').write('\n'.join(L) + '\n'); print(f'wrote {rf} ({time.time() - t0:.0f} s)'); print('done')
