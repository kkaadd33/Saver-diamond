"""A22 (saver_atari/PLAN.md A22; exploratory, report-only, nothing picked): cheap ceilings and kill tests for inference-time uses of the
self-check on the six A18 blocks: (a) signed bias, (b) calibration ceiling, (c) output-space ensemble, (d) abstention on event windows.
a21_diamondbase.py's header (which runs a18_audit.py block()/tools() and a16_steploc.py load/retall/top unchanged) is executed from its own
source. New draws: rng 20261211. Reads only run*.npz arrays and, for one sanity value, out/qbert_a15dev/report_a15.json. No agent log, wandb
or runs/ file. Run with python -I -B. Writes saver_atari/RESULT_a22_inference.md."""
import hashlib, json, os, sys, time, warnings
import numpy as np
from scipy.stats import rankdata
D = os.path.dirname(os.path.abspath(__file__)); A21 = f'{D}/a21_diamondbase.py'
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
assert sha(A21).startswith('c6fa313b'), 'a21_diamondbase.py is not the A21 version (c6fa313b)'
g = {'__name__': 'a21_diamondbase', '__file__': A21}
exec(compile(open(A21).read().split('\nt0, rng, res, sanity, fail')[0], A21, 'exec'), g)   # A21 header: A18/A16 machinery, amain()
OUT, H, retall, block, tools, BLOCKS, pc, pt, WE_A18, amain = (g[k] for k in
    ('OUT', 'H', 'retall', 'block', 'tools', 'BLOCKS', 'pc', 'pt', 'WE_A18', 'amain'))
GAMMA, pv = g['g']['GAMMA'], g['g']['pv']
warnings.simplefilter('ignore', RuntimeWarning)   # 0/0 in rare bootstrap draws prints as nan
A_A21 = {'Qbert DEV': 0.7974, 'Qbert fresh': 0.8224, 'Boxing fresh': 0.9263, 'Krull K1': 2.6360, 'Krull K2': 2.6026,
         'Qbert fresh, live dG form (A16n)': 0.8224}   # RESULT_a21_diamondbase.md "mean e^A, no skip"
AP_A18 = {'Qbert fresh': 0.600, 'Krull K2': 0.539}    # RESULT_a18_audit.md l62, l123: dG AP vs oracle top 31%
A15 = json.load(open(f'{OUT}/qbert_a15dev/report_a15.json'))
PAIR = {'Qbert fresh': 'Qbert DEV', 'Krull K2': 'Krull K1'}   # test block: its fitting block
GRID, SHOW = [j / 20 for j in range(1, 20)], (0.1, 0.2, 0.3, 0.5, 0.7)
win = lambda s: np.array([np.convolve(x, np.ones(3) / 3, mode='valid').max() for x in s])   # A15 window score: largest 3-step mean


def arrays(game, sub, noise):
    """Per window and copy m in (A, WE): G_m (sampled sign reward, shared u, own critic values), rh_m = p(+1) - p(-1), V_m; true reward rt."""
    X = {}
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); r = dict(rt=z['r_true'].astype(float))
        for m in ('A', 'WE'):
            rs = np.where(z['u'] < z[f'pm_{m}'], -1., np.where(z['u'] > 1 - z[f'pp_{m}'], 1., 0.))
            r[f'G_{m}'] = retall(rs, z[f'V_{m}']); r[f'rh_{m}'] = z[f'pp_{m}'] - z[f'pm_{m}']; r[f'V_{m}'] = z[f'V_{m}']
        for k, v in r.items(): X.setdefault(k, []).append(v)
    return {k: np.concatenate(v) for k, v in X.items()}


def a15_check(game, sub):   # eval_a15.a15 event_auroc('h', 'WE') and event_windows, rebuilt with win() and the (d) event mask
    Gd = lambda x: (x * GAMMA ** np.arange(H)).sum(1); au, evs = [], []
    for p in range(5):
        z = np.load(f'{OUT}/{game}_{sub}/run{p}.npz'); ev = (z['r_true'] != 0).any(1)
        e = np.abs(Gd(z['pp_WE'] - z['pm_WE']) - Gd(z['r_true'])); y = (e >= np.quantile(e, 1 - 0.30))[ev]; x = win(z['h_WE'])[ev]; n = y.sum()
        au.append(float((rankdata(x)[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n)))); evs.append(ev)
    return float(np.mean(au)), float(np.concatenate(evs).mean())


def bias(d, m, ratio):   # (a) signed and absolute mean of d = G - T on the steps in mask m, and their ratio
    if not m.any(): return None
    mf = m.astype(float); n, s, a = mf.sum(1), (d * mf).sum(1), (np.abs(d) * mf).sum(1)
    kr = [(d[:, k] * mf[:, k]).sum() / max((np.abs(d[:, k]) * mf[:, k]).sum(), 1e-12) for k in range(H)]
    ks = [(d[:, k] * mf[:, k]).sum() / max(mf[:, k].sum(), 1.) for k in range(H)]
    return dict(share=float(m.mean()), sgn=ratio(s, n), ab=ratio(a, n), rt=ratio(s, a), kr=kr, ks=ks)


def pava(x, y):   # isotonic (increasing) least squares: knots xu and fitted values
    xu, inv, cnt = np.unique(x, return_inverse=True, return_counts=True); ys = np.bincount(inv, y, minlength=len(xu)) / cnt
    v, w, n = [], [], []
    for yi, wi in zip(ys, cnt):
        v.append(float(yi)); w.append(float(wi)); n.append(1)
        while len(v) > 1 and v[-2] > v[-1]:
            ww = w[-2] + w[-1]; v[-2] = (v[-2] * w[-2] + v[-1] * w[-1]) / ww; w[-2] = ww; n[-2] += n[-1]; v.pop(); w.pop(); n.pop()
    return xu, np.repeat(v, n)


def fit(kind, x, y):
    x, y = x.astype(float), y.astype(float)
    if kind == 'aff':
        if np.ptp(x) == 0: return lambda q, c=float(y.mean()): np.full(q.shape, c)
        b, a = np.polyfit(x, y, 1); return lambda q: a + b * q
    xu, yu = pava(x, y); return lambda q: np.interp(q, xu, yu)


def calib(kind, tr, te, m):   # (b) per run p and step k: maps fitted on tr, applied to te; errors of the return map and the reward map
    Gc, rc = np.empty(te['T'].shape), np.empty(te['T'].shape)
    for p in range(5):
        a, b = np.flatnonzero(tr['p'] == p), np.flatnonzero(te['p'] == p)
        for k in range(H):
            Gc[b, k] = fit(kind, tr[f'G_{m}'][a, k], tr['T'][a, k])(te[f'G_{m}'][b, k].astype(float))
            rc[b, k] = fit(kind, tr[f'rh_{m}'][a, k], tr['rt'][a, k])(te[f'rh_{m}'][b, k].astype(float))
    return np.abs(Gc - te['T']), np.abs(retall(rc, te[f'V_{m}']) - te['T'])


def rank(s, ev, p, rng):   # rank inside the run's event windows, 0 = largest score (abstained first); -1 outside
    r = np.full(len(s), -1)
    for q in range(5):
        ix = np.flatnonzero(ev & (p == q)); r[ix[np.lexsort((rng.random(len(ix)), -s[ix]))]] = np.arange(len(ix))
    return r


def abstain(R, X, ref, noise, rel, ratio, rng):   # (d)
    ev = (X['rt'] != 0).any(1); evf = ev.astype(float); E = R['e'].mean(1); Cw = np.abs(R['V'][:, :H] - R['T']).mean(1)
    nev = np.bincount(R['p'][ev], minlength=5)[R['p']]
    S = dict(h=win(R['s_h']))
    if noise: S['dN'] = win(R['s_dN'])
    S.update({ref: win(R[f's_{ref}']), 'absG': win(R['s_absG']), 'rnd': rng.random(len(E))})
    rk = {s: (rank(v, ev, R['p'], rng),) * 2 for s, v in S.items()}
    rk['oracle'] = (rank(E - Cw, ev, R['p'], rng), rank(E, ev, R['p'], rng))   # charged optimum, uncharged optimum
    ab = lambda r, a: ev & (r < np.round(a * nev)); out = {}
    for s, (rc, ru) in rk.items():
        kap = np.mean([~ab(rc, a) for a in GRID], 0); xb = np.where(ev, kap * E + (1 - kap) * Cw, 0.)
        unc = [rel(E * (ev & ~ab(ru, a)), (ev & ~ab(ru, a)).astype(float), E * evf, evf) for a in GRID]; uv = np.mean([u[4] for u in unc], 0)
        out[s] = dict(xb=xb, area_c=float(xb[ev].mean()), area_c_chg=rel(xb, evf, E * evf, evf),
                      area_u=float(np.mean([E[ev & ~ab(ru, a)].mean() for a in GRID])),
                      area_u_chg=(float(np.mean([u[0] for u in unc])), np.quantile(uv, .025), np.quantile(uv, .975)),
                      cur_c=[float(np.where(ab(rc, a), Cw, E)[ev].mean()) for a in SHOW], cur_u=[float(E[ev & ~ab(ru, a)].mean()) for a in SHOW])
    for s in out:
        for b in ('absG', 'rnd'): out[s][f'vs_{b}'] = rel(out[s]['xb'], evf, out[b]['xb'], evf)
    return dict(n=int(ev.sum()), per_run=np.bincount(R['p'][ev], minlength=5).tolist(), share=float(ev.mean()), E0=float(E[ev].mean()),
                C0=float(Cw[ev].mean()), rows=out)


# ---- load every block, then sanity: no A22 number before these pass
t0, rng, state, sanity, fail = time.time(), np.random.default_rng(20261211), {}, [], []
def chk(nm, v, want, tol, wf):
    ok = abs(v - want) <= tol; sanity.append(f'{nm} {v:.7f}; reference {want:.7f} ({wf}, tolerance {tol:g}): {"PASS" if ok else "FAIL"}')
    print('SANITY', sanity[-1], flush=True); fail.extend([] if ok else [sanity[-1]])
for lab, game, sub, live, noise, *_ in BLOCKS:
    R, r3 = block(game, sub, live, noise); X = arrays(game, sub, noise); tl = tools(R)
    X.update(p=R['p'], T=R['T'], eW=np.abs(X['G_WE'] - R['T']), eA=np.abs(X['G_A'] - R['T']))
    chk(f'{lab}: mean e^WE', float(R['e'].mean()), WE_A18[lab], 1e-4, 'RESULT_a18_audit.md')
    chk(f'{lab}: max |rebuilt e^WE - A18 e_k|', float(np.abs(X['eW'] - R['e']).max()), 0., 1e-9, 'a16_steploc.load')
    chk(f'{lab}: mean e^A', float(X['eA'].mean()), A_A21[lab], 1e-4, 'RESULT_a21_diamondbase.md')
    chk(f'{lab}: max |e^A - a21 amain()|', float(np.abs(X['eA'] - amain(game, sub, None, 'A')[0]).max()), 0., 1e-9, 'a21_diamondbase.amain')
    if lab in AP_A18: chk(f'{lab}: dG AP vs oracle top 31%', tl[4](R['s_dG'], R['f_oracle_0.31'], r3)[0], AP_A18[lab], 1e-3, 'RESULT_a18_audit.md')
    if lab == 'Qbert DEV':
        au, evs = a15_check(game, sub)
        chk(f'{lab}: event-window AUROC of h (WE, A15 label, win() score)', au, A15['event_auroc']['WE']['h']['value'], 1e-6, 'qbert_a15dev/report_a15.json')
        chk(f'{lab}: share of event windows', evs, A15['event_windows'], 1e-6, 'qbert_a15dev/report_a15.json')
    state[lab] = (R, X, tl, 'dGi' if live else 'dG', live, noise)
if fail:
    print('SANITY FAIL, stop: no A22 number printed or written'); sys.exit(2)
print(f'sanity PASS ({time.time() - t0:.0f} s)', flush=True)

# ---- numbers
MAIN = [b[0] for b in BLOCKS[:5]]; CLS = (('event steps', lambda ev: ev), ('non-event steps', lambda ev: ~ev), ('all steps', lambda ev: np.ones_like(ev)))
resA, resB, resC, resD = {}, {}, {}, {}
for lab in MAIN:
    R, X, (rel, card5, allsteps, ratio, ap, runs), ref, live, noise = state[lab]; ev = X['rt'] != 0
    resA[lab] = [(m, cn, bias(X[f'G_{m}'] - X['T'], cf(ev), ratio)) for m in ('A', 'WE') for cn, cf in CLS]
    for m, cn, x in resA[lab]:
        print(f'(a) {lab} {m} {cn}: ' + ('no such step' if x is None else f'share {x["share"]:.3f}; signed {pv(x["sgn"])}; abs {pv(x["ab"])}; ratio {pv(x["rt"])}; '
              f'per-step ratio {" ".join(f"{v:+.2f}" for v in x["kr"])}; per-step signed {" ".join(f"{v:+.3f}" for v in x["ks"])}'), flush=True)
    resB[lab] = {}
    for m in ('A', 'WE'):
        e0 = X[f'e{m[0]}']; out = [('expected reward, no calibration (identity reward map)', np.abs(retall(X[f'rh_{m}'], X[f'V_{m}']) - X['T']))]
        for src, tag in ((state[PAIR[lab]][1] if lab in PAIR else None, f'transfer from {PAIR.get(lab)}'), (X, 'oracle (fitted on this block)')):
            if src is None: continue
            for kind, kn in (('aff', 'affine'), ('iso', 'isotonic')):
                cg, cr = calib(kind, src, X, m); out += [(f'return map, {kn}, {tag}', cg), (f'reward map, {kn}, {tag}', cr)]
        resB[lab][m] = (float(e0.mean()), [(nm, float(c.mean()), allsteps(c, e0), allsteps(c, X['eW'])) for nm, c in out])
        for nm, raw, c1, c2 in resB[lab][m][1]: print(f'(b) {lab} {m} (no calibration {e0.mean():.4f}) {nm}: {raw:.4f} vs same copy {pc(c1)}; vs WE {pc(c2)}', flush=True)
    eE = np.abs(0.5 * (X['G_A'] + X['G_WE']) - X['T'])
    resC[lab] = dict(raw=float(eE.mean()), WE=float(X['eW'].mean()), A=float(X['eA'].mean()), vsWE=allsteps(eE, X['eW']), vsA=allsteps(eE, X['eA']), AvsWE=allsteps(X['eA'], X['eW']))
    c = resC[lab]; print(f'(c) {lab}: ensemble {c["raw"]:.4f}; WE {c["WE"]:.4f}; A {c["A"]:.4f}; vs WE {pc(c["vsWE"])}; vs A {pc(c["vsA"])}; A vs WE {pc(c["AvsWE"])}', flush=True)
for lab, (R, X, (rel, card5, allsteps, ratio, ap, runs), ref, live, noise) in state.items():
    resD[lab] = d = abstain(R, X, ref, noise, rel, ratio, rng); d['ref'] = ref
    for s, x in d['rows'].items():
        print(f'(d) {lab} {s}: charged area {x["area_c"]:.4f} {pc(x["area_c_chg"])}; vs absG {pc(x["vs_absG"])}; vs rnd {pc(x["vs_rnd"])}; uncharged area {x["area_u"]:.4f} '
              f'{pc(x["area_u_chg"])}; charged curve {" ".join(f"{v:.4f}" for v in x["cur_c"])}; uncharged curve {" ".join(f"{v:.4f}" for v in x["cur_u"])}', flush=True)

# ---- pre-registered lines
QF, K2 = 'Qbert fresh', 'Krull K2'
dead = lambda lab: [f'{m} {cn} ({x["rt"][0]:+.2f})' for m, cn, x in resA[lab] if x is not None and abs(x['rt'][0]) < 0.2]
alive = lambda lab: [f'{m} {cn} ({x["rt"][0]:+.2f})' for m, cn, x in resA[lab] if x is not None and abs(x['rt'][0]) >= 0.2]
cQ = resC[QF]['vsWE']; ens_alive = cQ[2] < 0
beats = {s: all(resD[lab]['rows'][s]['vs_absG'][2] < 0 for lab in (QF, K2)) for s in ('dG', 'h')}
go = [s for s, b in beats.items() if b]
LINE_A = [f'{lab}: dead (|ratio| < 0.2): {", ".join(dead(lab)) or "none"}; not dead: {", ".join(alive(lab)) or "none"}.' for lab in (QF, K2)]
LINE_C = (f'ensemble vs WE on Qbert fresh {pc(cQ)}: ' + ('interval below 0, the ensemble is not dead.' if ens_alive else 'interval not below 0, the ensemble is dead.')
          + f' Krull K2 {pc(resC[K2]["vsWE"])}.')
LINE_D = ('charged area vs |G|: ' + '; '.join(f'{s} {lab} {pc(resD[lab]["rows"][s]["vs_absG"])}' for s in ('dG', 'h') for lab in (QF, K2)) + '. '
          + (f'GO through {" and ".join(go)}: abstention goes to the 26-game arrays' + (' (through dG alone: flagged, the 26-game arrays can only test dN in its place).' if go == ['dG'] else '.')
             if go else 'NO-GO: neither dG nor h beats |G| on both blocks; no 26-game abstention analysis.'))
for x in LINE_A + [LINE_C, LINE_D]: print('LINE', x, flush=True)

# ---- RESULT_a22_inference.md
job, commit, plan = (os.environ.get(k, '?') for k in ('SLURM_JOB_ID', 'COMMIT', 'A22_PLAN'))
SN = dict(h='h, reward-head entropy (1.0x)', dN='dN, same model, two noises (2.0x)', dG='dG, shared noise (2.0x)', dGi='dGi, live form (2.0x)',
          absG='abs(G) = absG (1.0x)', rnd='random (reference)', oracle='oracle (charged: top E_w - C_w; uncharged: top E_w)')
L = ['# RESULT A22: cheap ceilings and kill tests for inference-time uses of the self-check (exploratory, report-only, nothing picked)',
     '**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A22). '
     'Offline proxy (critic-target error of a fixed final agent), not agent score.**',
     f'Plan: saver_atari/PLAN.md A22 ({plan}), filed before any of these numbers or this script existed. Job {job} on {os.uname()[1]}, '
     f'{time.strftime("%Y-%m-%dT%H:%M:%S%z")}, log joblogs/a22_{job}.out; repo commit {commit}.',
     f'Script saver_atari/a22_inference.py sha256 {sha(os.path.abspath(__file__))}; a21_diamondbase.py header (sha256 {sha(A21)}), a18_audit.py',
     f'(sha256 {sha(g["A18"])}) block() and tools() and a16_steploc.py load/retall/top run unchanged. Python {sys.executable}, numpy {np.__version__}.',
     f'Data (stored arrays, nothing new generated): the A18 blocks in {OUT}/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2,',
     'qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz; one sanity file qbert_a15dev/report_a15.json. No agent log, wandb or runs/ file was read.',
     'Unit: e^m_k = |G^m_k - T_k| in sign-clipped reward points (lower is better), m = A (plain DIAMOND, epoch-1000 current denoiser) or WE (its weight',
     'average); G^m = lambda-return of m\'s sampled sign reward on its own critic values, T = lambda-return of the true sign rewards on V_real; gamma 0.985,',
     'lambda 0.95, H 15. Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets; changes are paired on the same draws.',
     'New draws: rng 20261211. In the live block A, WE and T are the Qbert fresh arrays, so (a)-(c) are not repeated there.',
     '', '## Pre-registered lines (exploratory readings, fixed in A22 before the run)',
     '- (a) kill line, pooled |signed| / |abs| < 0.2 means calibration is dead in that cell. ' + ' '.join(LINE_A),
     '- (b) no line: an interval that includes 0 means not shown (table below).', f'- (c) kill line: {LINE_C}', f'- (d) go/no-go line: {LINE_D}',
     '', '## Sanity (run first; every line must pass before any A22 number is printed or written)'] + [f'- {s}' for s in sanity] + [
     '', '## (a) Signed bias of the imagined return: d = G_k - T_k',
     'Event step = true sign reward nonzero at step k. Signed = mean d, abs = mean |d| (raw reward points); ratio = sum d / sum |d| pooled over the 15',
     'horizon steps (+1 = all error is over-estimate, -1 = all under-estimate, 0 = no bias). Per-step columns are point values for k = 0..14.']
for lab in MAIN:
    L += ['', f'### {lab}', '', '| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |',
          '|---|---|---|---|---|---|---|---|---|']
    L += [f'| {m}, {cn} | - | no such step | - | - | - | - | - | - |' if x is None else
          f'| {m}, {cn} | {x["share"]:.3f} | {pv(x["sgn"])} | {pv(x["ab"])} | {pv(x["rt"])} | {"yes" if abs(x["rt"][0]) < 0.2 else "no"} | {sum(abs(v) < 0.2 for v in x["kr"])} | '
          f'{" ".join(f"{v:+.2f}" for v in x["kr"])} | {" ".join(f"{v:+.3f}" for v in x["ks"])} |' for m, cn, x in resA[lab]]
L += ['', '## (b) Calibration ceiling: 1-D maps per trained agent (run) and horizon step',
      'Return map: G_k -> T_k. Reward map: expected imagined reward p(+1) - p(-1) -> true sign reward, then the lambda-return on the copy\'s own critic values.',
      'Affine = least squares; isotonic = increasing least squares (pool-adjacent-violators). Transfer = fitted on the other block of the same game (Qbert DEV',
      'for Qbert fresh, Krull K1 for Krull K2); oracle = fitted on the block itself (in-sample ceiling, optimistic, more so for isotonic). Cells: raw mean error',
      'over all steps, and the paired change vs the same copy with no calibration and vs WE with no calibration (the bar). The maps use true rewards and V_real:',
      'they are not label-free.']
for lab in MAIN:
    for m in ('A', 'WE'):
        e0, rows = resB[lab][m]
        L += ['', f'### {lab}, copy {m}: no calibration {e0:.4f}', '', f'| Map | error, raw | change vs {m}, no calibration | change vs WE, no calibration |', '|---|---|---|---|']
        L += [f'| {nm} | {raw:.4f} | {pc(c1)} | {pc(c2)} |' for nm, raw, c1, c2 in rows]
L += ['', '## (c) Output-space ensemble: G^ens = (G^A + G^WE) / 2, error over all steps', '',
      '| Block | WE alone, raw | A alone, raw | ensemble, raw | ensemble vs WE | ensemble vs A | A vs WE |', '|---|---|---|---|---|---|---|']
L += [f'| {lab} | {c["WE"]:.4f} | {c["A"]:.4f} | {c["raw"]:.4f} | {pc(c["vsWE"])} | {pc(c["vsA"])} | {pc(c["AvsWE"])} |' for lab, c in resC.items()]
L += ['', '## (d) Abstention on event windows (risk-coverage)',
      'Event window = at least one true nonzero reward in its 15 steps (RESULT_a10.md "event windows only"; a10_posthoc.py and eval_a15.py:',
      '(r_true != 0).any(1)). E_w = mean e^WE over the window; an abstained window is charged C_w = mean |V^WE_k - T_k| (A18 lost-data charge). Window score =',
      'largest 3-step mean of the signal (A15). Per run the top round(a x n) event windows by score are dropped, a = 5%..95%. Charged risk = mean over all',
      'event windows of E_w (kept) and C_w (dropped); uncharged risk = mean E_w over kept windows. Area = mean over the 19 rates; changes vs no abstention.',
      'Curves: raw risk at coverage 90 / 80 / 70 / 50 / 30%. Stored arrays: h in all six blocks; dN only in the two Qbert fresh/DEV blocks (skipped elsewhere,',
      'not approximated).']
for lab, d in resD.items():
    L += ['', f'### {lab}', f'{d["n"]} event windows ({100 * d["share"]:.1f}% of windows; per run {" ".join(map(str, d["per_run"]))}); no abstention E {d["E0"]:.4f}; all abstained (critic only) {d["C0"]:.4f}.', '',
          '| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |',
          '|---|---|---|---|---|---|---|']
    L += [f'| {SN[s]} | {x["area_c"]:.4f} ({pc(x["area_c_chg"])}) | {"0 (reference)" if s == "absG" else pc(x["vs_absG"])} | {"0 (reference)" if s == "rnd" else pc(x["vs_rnd"])} | '
          f'{" / ".join(f"{v:.4f}" for v in x["cur_c"])} | {x["area_u"]:.4f} ({pc(x["area_u_chg"])}) | {" / ".join(f"{v:.4f}" for v in x["cur_u"])} |' for s, x in d['rows'].items()]
L += ['', '## Not computed', '- dN on Boxing fresh, Krull K1 and Krull K2: no second-noise A rollout is stored for these blocks (A16n covers Qbert only).',
      '- Per-step intervals in (a): point values only, as pre-registered; intervals are on the pooled cells.',
      '', '## Limits', 'Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. T is a window-truncated',
      'lambda-return on V_real. The charge assumes a dropped window leaves the critic at its own value and does not model what the actor loses. The calibration',
      'maps use labels (true rewards and V_real) and the oracle fits are in-sample. Every block was read before (A16, A16k, A16n, A17, A18, A20, A21): this is a',
      're-score, not a new confirmation. An interval that includes 0 means not shown, not no effect.']
rf = f'{D}/RESULT_a22_inference.md'; open(rf, 'w').write('\n'.join(L) + '\n'); print(f'wrote {rf} ({time.time() - t0:.0f} s)'); print('done')
