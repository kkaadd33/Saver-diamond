"""A4.23 (saver_atari/PLAN_AGENT.md): the world model as a judge of trained policies. Exploratory, post hoc on Qbert, report-only.
  run     (GPU) one npz per (judge, policy) in OUT, finished pairs are skipped (resume after requeue); no score is printed
  report  (CPU, numpy) writes saver_atari/RESULT_a423_judge.md (never overwrites)
DRY=1: 2 policies, 1 judge, 8 windows, H 15, 2 real episodes, own folder; run also repeats the first pair and prints the checks of A4.23.10.
Reused: eval_saver load_agent, make_env, soup, step, windows, run_cfg, CANDS; eval_a12.collect; eval_last11's label table and score regex.
Real scores come only from saver_atari/RESULT_a4.md and RESULT_qbert.md (and RESULT_a4_last11.md if it exists)."""
import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
import numpy as np

P = Path('/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019')
BK = Path('/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019')
DRY = os.environ.get('DRY') == '1'
OUT = P / ('saver_atari/out/a423_dry' if DRY else 'saver_atari/out/a423_judge')
DST = OUT / 'RESULT_dry.md' if DRY else P / 'saver_atari/RESULT_a423_judge.md'
ARMS = {'DIAMOND 3 steps (reproduced)': [900, 901, 902, 903, 904], 'dG mask': [*range(100, 105), *range(110, 115)],
        'Averaged': [*range(30, 40)], 'Random mask': [*range(105, 110), 120, 121]}   # 900 + seed = reproduced run, as eval_last11
LABELS = [L for v in ARMS.values() for L in v]
JUDGES, N, H, HS, B, NEP = range(5), 512, 50, 15, 256, 40
if DRY: LABELS, JUDGES, N, H, B, NEP = [900, 100], [0], int(os.environ.get('DRYN', 8)), 15, int(os.environ.get('DRYN', 8)), 2
L, GAMMA, LAM, RATE, SEED, DRAWS, NTRAIN = 4, 0.985, 0.95, 0.31, 20261207, 4000, 100
TAG = 'exploratory, post hoc, report-only, does not change G5/G6'
KEYS = ('rA', 'eA', 'rW', 'VoA', 'VoW', 'VjA', 'VjW')
CALLS = {'i': N * HS * 3, 'ii': N * H * 3, 'iii': N * H * 6, 'iv': N * H * 6, 'v': 0, 'vi': N * H * 3, 'vii': N * H * 3, 'viii': 0}
NAMES = {'i': f'plain H={HS}', 'ii': f'plain H={H}', 'iii': f'verified H={H} (d_G cut, own critic)', 'iv': f'verified H={H}, shared critic + bootstrap',
         'v': 'control: own critic value at start', 'vi': 'control: random drop, matched cut steps', 'vii': 'control: |G| cut', 'viii': 'control: training return'}


def run_dir(Lb): return BK / f'runs/qbert_seed{Lb - 900}' if Lb >= 900 else P / f'runs/qbert_saver_seed{Lb}'
def pair(p, Lb): return OUT / f'J{p}_L{Lb}.npz'
def name(Lb): return f'seed {Lb - 900}' if Lb >= 900 else str(Lb)


def save(f, **kw):
    tmp = f.with_name(f.stem + '.part.npz'); np.savez_compressed(tmp, **kw); os.replace(tmp, f)


# ---------------------------------------------------------------- run (GPU)
def contexts(p, agent, dev):
    """The A16 fresh block of run p, collected again by the same calls (A4.23.4). Returns frames [N,L,3,64,64] uint8, actions [N,L-1]."""
    import eval_saver as es
    from eval_a12 import collect
    f = OUT / f'ctx{p}.npz'
    if not f.exists():
        seed = 20266701 + 1000 * p; env = es.make_env(run_dir(900 + p), dev)
        eps = collect(agent, env, dev, NEP, seed); env.close()
        fr, ac, ep, ts = es.windows([e[:2] for e in eps], seed)
        o = np.random.default_rng([seed, 13]).permutation(len(fr))[:len(fr) // 32 * 32]; fr, ac, ep, ts = fr[o], ac[o], ep[o], ts[o]
        z = np.load(BK / f'saver_atari/out/qbert_a15fresh/run{p}.npz')
        same = len(ep) == len(z['episode']) and bool((ep == z['episode']).all() and (ts == z['t0']).all())
        assert len(fr) >= N, f'{len(fr)} windows, need {N}'
        save(f, ctx=fr[:N, :L], act=ac[:N, :L - 1], same=same, n_all=len(fr), n_ep=len(eps))
        print(f'judge {p}: {len(eps)} real episodes, {len(fr)} windows, identical to stored A16 fresh block: {same}', flush=True)
    z = np.load(f); return z['ctx'], z['act']


def load_ac(Lb, dev, na):
    import torch, eval_saver as es
    from omegaconf import OmegaConf
    from models.actor_critic import ActorCritic, ActorCriticConfig
    from utils import extract_state_dict
    kw = {k: v for k, v in OmegaConf.to_container(es.run_cfg(run_dir(Lb)).agent.actor_critic, resolve=True).items() if k != '_target_'}
    ac = ActorCritic(ActorCriticConfig(**kw, num_actions=na)).to(dev).eval()
    sd = torch.load(run_dir(Lb) / 'checkpoints/agent_versions/agent_epoch_01000.pt', map_location=dev, weights_only=True)
    ac.load_state_dict(extract_state_dict(sd, 'actor_critic')); return ac


def train_returns():
    """Score (viii): mean return of the last NTRAIN completed training episodes (one life each) per policy run. nan if unreadable."""
    import torch
    from data import Dataset
    f = OUT / 'train_return.json'; R = json.loads(f.read_text()) if f.exists() else {}
    for Lb in LABELS:
        if str(Lb) in R: continue
        try:
            ds = Dataset(run_dir(Lb) / 'dataset/train', save_on_disk=False); ds.load_from_default_path(); rets, i = [], ds.num_episodes - 1
            while len(rets) < NTRAIN and i >= 0:
                e = torch.load(ds._get_episode_path(i), map_location='cpu', weights_only=False); i -= 1
                if int(e['end'][-1]) or int(e['trunc'][-1]): rets.append(float(e['rew'].sum()))
            R[str(Lb)] = dict(mean=float(np.mean(rets)), n=len(rets), episodes=int(ds.num_episodes))
        except Exception as ex:
            R[str(Lb)] = dict(mean=float('nan'), n=0, error=repr(ex)[:200])
        f.write_text(json.dumps(R))
    print(f'training buffers read: {sum(r["n"] > 0 for r in R.values())} of {len(R)}', flush=True)


def roll(es, A, W, rm, ac, acj, ctx, act, noise, u, sig):
    """ctx [n,L,3,64,64] real frames, act [n,L-1] real actions, noise [n,H,3,64,64], u [n,H] uniforms. The policy ac acts on the frames of
    the current denoiser A; the averaged copy W replays the same actions and noise. acj: the judge run's critic. Returns KEYS arrays:
    rA, eA, rW [n,H] expected reward / end probability; V* [n,H+1] critics (index 0 = start state, k+1 = imagined frame k)."""
    import torch
    n = ctx.size(0)

    def burn(m):
        st = (torch.zeros(n, m.lstm_dim, device=ctx.device),) * 2
        for t in range(L): la, v, st = m.predict_act_value(ctx[:, t], st)
        return la, v, st

    def frame(den, o, a4, h, k):
        x = es.step([den], noise[:, k], o.flatten(1, 2), a4, sig)[0]
        lr, le, h = rm.predict_rew_end(o[:, -1:], a4[:, -1:], x[:, None], h)
        pr = lr[:, 0].softmax(-1)
        return x, torch.cat([o[:, 1:], x[:, None]], 1), h, pr[:, 2] - pr[:, 0], le[:, 0].softmax(-1)[:, 1]

    la, v, sa = burn(ac); _, vj, ja = burn(acj); sw, jw = sa, ja
    *_, ha = rm.predict_rew_end(ctx[:, :-1], act, ctx[:, 1:]); hw = ha; oa = ow = ctx
    o = dict(rA=[], eA=[], rW=[], VoA=[v], VoW=[v], VjA=[vj], VjW=[vj])
    for k in range(H):
        a = (la.softmax(-1).cumsum(-1) < u[:, k:k + 1]).sum(-1).clamp(max=la.size(-1) - 1)   # inverse CDF, shared uniforms
        a4 = torch.cat([act, a[:, None]], 1); act = a4[:, 1:]
        xa, oa, ha, r, e = frame(A, oa, a4, ha, k); o['rA'].append(r); o['eA'].append(e)
        xw, ow, hw, r, _ = frame(W, ow, a4, hw, k); o['rW'].append(r)
        la, v, sa = ac.predict_act_value(xa, sa); o['VoA'].append(v)
        _, v, sw = ac.predict_act_value(xw, sw); o['VoW'].append(v)
        _, v, ja = acj.predict_act_value(xa, ja); o['VjA'].append(v)
        _, v, jw = acj.predict_act_value(xw, jw); o['VjW'].append(v)
    return {k: torch.stack(v, 1).float().cpu().numpy() for k, v in o.items()}


def run():
    import torch
    sys.path.insert(0, str(P / 'code/src')); sys.path.insert(0, str(P / 'saver_atari'))
    for k in ('H', 'SMOKE', 'OUTSUB'): os.environ.pop(k, None)
    os.environ.update(NW='640', NEP=str(NEP))   # the A16 fresh block's window settings (read by eval_saver at import)
    import eval_saver as es
    from models.diffusion.diffusion_sampler import build_sigmas
    dev = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); OUT.mkdir(parents=True, exist_ok=True)
    assert DRY or dev.type == 'cuda', 'no GPU'
    sig = build_sigmas(3, 2e-3, 5.0, 7, dev); train_returns(); t00, done = time.time(), 0
    for p in JUDGES:
        todo = [Lb for Lb in LABELS if not pair(p, Lb).exists()]
        if not todo: continue
        r = run_dir(900 + p); env = es.make_env(r, dev); na = int(env.num_actions); env.close()
        agent = es.load_agent(r, 1000, dev, na)
        agent.load(r / 'checkpoints/agent_versions/agent_epoch_01000.pt', load_denoiser=False, load_actor_critic=False)   # + reward/end head
        W = es.soup([agent.denoiser if e == 1000 else es.load_agent(r, e, dev, na).denoiser for e in es.CANDS], [0.8 ** ((1000 - e) / 5) for e in es.CANDS]).eval()
        fr, ac_real = contexts(p, agent, dev)
        ctx = torch.tensor(fr, device=dev).float().div(255).mul(2).sub(1); act = torch.tensor(ac_real, device=dev)

        def one(Lb):
            pol, parts = load_ac(Lb, dev, na), []
            with torch.no_grad():
                for bi, b in enumerate(range(0, N, B)):
                    g = torch.Generator(device=dev).manual_seed(SEED + 1000 * p + bi); n = ctx[b:b + B].size(0)
                    noise = torch.randn(n, H, 3, 64, 64, generator=g, device=dev); u = torch.rand(n, H, generator=g, device=dev)
                    parts.append(roll(es, agent.denoiser, W, agent.rew_end_model, pol, agent.actor_critic, ctx[b:b + B], act[b:b + B], noise, u, sig))
            return {k: np.concatenate([q[k] for q in parts]) for k in KEYS}

        for Lb in todo:
            t0 = time.time(); z = one(Lb); assert all(np.isfinite(z[k]).all() for k in KEYS), f'non-finite arrays, judge {p} label {Lb}'
            save(pair(p, Lb), **z); done += 1
            print(f"{time.strftime('%F %T')} judge {p} policy {name(Lb)}: {N} windows x {H} steps in {time.time() - t0:.0f}s; "
                  f"{done} pairs in {(time.time() - t00) / 60:.1f} min this job", flush=True)   # no score in the job log
        if DRY:   # A4.23.10 checks
            z, z2 = dict(np.load(pair(p, LABELS[0]))), one(LABELS[0]); dG = np.abs(lamret(z['rA'], z['VoA']) - lamret(z['rW'], z['VoW']))
            D = np.concatenate([np.abs(lamret(y['rA'], y['VoA']) - lamret(y['rW'], y['VoW'])).ravel() for y in (np.load(pair(p, Lb)) for Lb in LABELS)])
            print('DRY shapes', {k: z[k].shape for k in KEYS}); print('DRY repeat, max abs difference', max(float(np.abs(z[k] - z2[k]).max()) for k in KEYS))
            s = np.load(BK / f'saver_atari/out/qbert_a15fresh/run{p}.npz')   # code check: the judge's own agent should imagine about its real reward rate
            print(f'DRY reward-head check, mean 15-step sum: own agent acting {z["rA"].sum(1).mean():.3f} (windows with any step above 0.5: {float((z["rA"] > .5).any(1).mean()):.2f}); '
                  f'stored A16 fresh block, real actions {(s["pp_A"] - s["pm_A"]).sum(1).mean():.3f}, real rewards {s["r_true"].sum(1).mean():.3f} '
                  f'(windows with a reward {float((s["r_true"] != 0).any(1).mean()):.2f})')
            print(f'DRY d_G: share equal to 0 {float((dG == 0).mean()):.3f}, mean {dG.mean():.5f}, max {dG.max():.5f}; pooled share above the 69th percentile '
                  f'{float((D > np.quantile(D, 1 - RATE)).mean()):.3f}; finite {bool(np.isfinite(D).all())}; end prob in [{z["eA"].min():.4f}, {z["eA"].max():.4f}]')
    print('run done', flush=True)


# ---------------------------------------------------------------- report (CPU)
def lamret(r, V):
    """lambda-return from every step k to the end, ends ignored (a16_steploc.retall). r [n,H], V [n,H+1] -> [n,H]."""
    G, out = V[:, -1].copy(), np.empty(r.shape)
    for k in reversed(range(r.shape[1])):
        G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G); out[:, k] = G
    return out


def judge_scores(p):
    """All per-policy scores of one judge (A4.23.5) and its diagnostics."""
    Z = {Lb: np.load(pair(p, Lb)) for Lb in LABELS}; h = np.arange(H)[None]; rows = np.arange(N)
    GA = {Lb: lamret(z['rA'], z['VoA']) for Lb, z in Z.items()}
    dGo = {Lb: np.abs(GA[Lb] - lamret(z['rW'], z['VoW'])) for Lb, z in Z.items()}
    dGj = {Lb: np.abs(lamret(z['rA'], z['VjA']) - lamret(z['rW'], z['VjW'])) for Lb, z in Z.items()}
    thr = lambda d: np.quantile(np.concatenate([x.ravel() for x in d.values()]), 1 - RATE)
    to, tj, tg = thr(dGo), thr(dGj), thr({Lb: np.abs(g) for Lb, g in GA.items()})
    cut = lambda f: np.where(f.any(1), f.argmax(1), H)          # first flagged step, H = never
    upto = lambda c, x: (x * (h < c[:, None])).sum(1).mean()    # mean over windows of the sum over steps before the cut
    S, diag = {k: [] for k in ('i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii')}, []
    for Lb, z in Z.items():
        surv = np.concatenate([np.ones((N, 1)), np.cumprod(1 - z['eA'].astype(float), 1)], 1)   # [N,H+1]: not ended before step k
        w = surv[:, :H] * z['rA']; co, cj, cg = cut(dGo[Lb] > to), cut(dGj[Lb] > tj), cut(np.abs(GA[Lb]) > tg)
        S['i'].append(w[:, :HS].sum(1).mean()); S['ii'].append(w.sum(1).mean()); S['iii'].append(upto(co, w))
        S['iv'].append(upto(cj, w * GAMMA ** h) + (GAMMA ** cj * surv[rows, cj] * z['VjA'][rows, cj]).mean())
        S['v'].append(z['VoA'][:, 0].mean()); S['vi'].append(upto(np.random.default_rng([SEED, p, Lb]).permutation(co), w)); S['vii'].append(upto(cg, w))
        diag.append([(dGo[Lb] > to).mean(), (dGo[Lb] == 0).mean(), co.mean(), (co == 0).mean(), cj.mean(), (cj == 0).mean()])
    return {k: np.array(v) for k, v in S.items()}, np.mean(diag, 0)


def real_scores():
    t = (P / 'saver_atari/RESULT_a4.md').read_text()
    F = {int(k): float(v) for k, v in re.findall(r'^\| (?:dG mask|Averaged|Random mask) \| (\d+) \| ([0-9.]+) \|', t, re.M)}
    ours = re.search(r'^\| Ours \| ([0-9., ]+) \|', (P / 'RESULT_qbert.md').read_text(), re.M).group(1).split(', ')
    assert len(ours) == 5; F.update({900 + i: float(v) for i, v in enumerate(ours)})
    y = np.array([F[Lb] for Lb in LABELS]); y11, f = None, P / 'saver_atari/RESULT_a4_last11.md'
    if f.exists():
        m = {(int(k[5:]) + 900 if k.startswith('seed') else int(k)): float(v) for k, v in
             re.findall(r'^\| (?:DIAMOND 3 steps \(reproduced\)|dG mask|Averaged|Random mask) \| (seed \d|\d+) \| ([0-9.]+) \|', f.read_text(), re.M)}
        if all(Lb in m for Lb in LABELS): y11 = np.array([m[Lb] for Lb in LABELS])
    return y, y11


def spear(a, b):
    from scipy.stats import rankdata
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0: return np.nan
    return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])


def stats(X, y, groups):
    """X: score -> [judges, policies]. Returns the 5-judge mean Spearman per score: point, bootstrap draws [DRAWS], per judge; over all
    policies (groups = one group) or as the size-weighted mean of the within-group Spearman (bootstrap inside groups)."""
    rng = np.random.default_rng(SEED); ks = list(X)
    def rho(k, sel):
        v = [[spear(X[k][j, g], y[g]) for j in range(len(X[k]))] for g in sel]; wt = np.array([len(g) for g in sel], float)[:, None]
        v = np.array(v); ok = ~np.isnan(v)
        return (np.where(ok, v, 0) * wt).sum(0) / np.maximum((ok * wt).sum(0), 1e-12)   # per judge
    pt = {k: rho(k, groups) for k in ks}; bs = {k: np.empty(DRAWS) for k in ks}
    for d in range(DRAWS):
        sel = [g[rng.integers(0, len(g), len(g))] for g in groups]
        for k in ks: bs[k][d] = rho(k, sel).mean()
    return pt, bs


def report():
    if DST.exists(): sys.exit(f'{DST} exists: never overwritten')
    miss = [(p, Lb) for p in JUDGES for Lb in LABELS if not pair(p, Lb).exists()]
    if miss: sys.exit(f'{len(miss)} pairs not finished: {miss[:6]}')
    y, y11 = real_scores(); J = list(JUDGES); X, DG = {}, []
    for p in J:
        s, dg = judge_scores(p); DG.append(dg)
        for k, v in s.items(): X.setdefault(k, []).append(v)
    X = {k: np.array(v) for k, v in X.items()}
    TR = json.loads((OUT / 'train_return.json').read_text()); tr = np.array([TR[str(Lb)]['mean'] for Lb in LABELS])
    if np.isfinite(tr).all(): X['viii'] = np.repeat(tr[None], len(J), 0)
    allg = [np.arange(len(LABELS))]; arms = [np.array([LABELS.index(Lb) for Lb in v if Lb in LABELS]) for v in ARMS.values()]; arms = [g for g in arms if len(g)]
    ci = lambda v: f'[{np.nanquantile(v, .025):+.2f}, {np.nanquantile(v, .975):+.2f}]'
    sha = lambda f: hashlib.sha256((P / f).read_bytes()).hexdigest()
    commit = subprocess.run(['git', '-C', str(P), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    same = [bool(np.load(OUT / f'ctx{p}.npz')['same']) for p in J]
    o = [f'# RESULT A4.23: the world model as a judge of trained policies, Qbert (PLAN_AGENT.md A4.23): {TAG}', '',
         f'Every line of this file: {TAG}. Job {os.environ.get("SLURM_JOB_ID", "?")}, commit {commit}, saver_atari/a423_judge.py sha256 {sha("saver_atari/a423_judge.py")}, '
         f'saver_atari/job_a423.sh sha256 {sha("saver_atari/job_a423.sh")}; arrays in {OUT} ({TAG}).',
         f'{len(LABELS)} policies (epoch-1000 actor-critic) x {len(J)} judges (reproduced DIAMOND Qbert world models, epoch 1000, with their averaged copy WE), '
         f'{N} start windows per judge, horizons {HS} and {H}, the same windows, noise and action random numbers for every policy within a judge. '
         f'Start windows identical to the stored A16 fresh block, per judge: {same} ({TAG}).',
         f'Scales: imagined scores are sums of expected clipped rewards (reward-head units, not game points); real score = final_return_mean, Qbert game points, '
         f'100 test episodes of the epoch-1000 agent (a noisy one-epoch snapshot, A4.22). Spearman is between -1 and 1. Regret is in game points; '
         f'% are of the reproduced DIAMOND mean 4367.7 ({TAG}).',
         f'd_G check per judge (mean over policies): share of steps above the pooled 69th percentile, share of d_G equal to 0, mean cut step of (iii), share of '
         f'windows cut at step 0 in (iii), mean cut step of (iv), share cut at step 0 in (iv): ' + '; '.join(f'judge {p}: ' + ', '.join(f'{v:.3f}' for v in d) for p, d in zip(J, DG)) + f' ({TAG}).']
    if 'viii' not in X: o.append(f'Score (viii) skipped: training buffer not readable for {[name(Lb) for Lb in LABELS if not TR[str(Lb)]["n"]]} ({TAG}).')

    def block(yy, title):
        pt, bs = stats(X, yy, allg); wpt, wbs = stats(X, yy, arms); m = {k: float(np.nanmean(pt[k])) for k in X}; best = np.sort(yy)[::-1]
        o.extend(['', f'## Against {title} ({TAG})', '',
                  '| score | denoiser calls per policy evaluation, per judge | Spearman per judge | 5-judge mean [95% bootstrap over policies] | within-arm mean [95%] | '
                  'top-1 regret | top-3 regret | status |', '|---|---|---|---|---|---|---|---|'])
        for k in X:
            order = np.argsort(-X[k], 1); r1 = np.mean([best[0] - yy[i[0]] for i in order]); r3 = np.mean([best[:3].mean() - yy[i[:3]].mean() for i in order])
            o.append(f'| ({k}) {NAMES[k]} | {CALLS[k]:,} | ' + ' '.join(f'{v:+.2f}' for v in pt[k]) + f' | {m[k]:+.2f} {ci(bs[k])} | {np.nanmean(wpt[k]):+.2f} {ci(wbs[k])} | '
                     f'{r1:.0f} ({r1 / 43.677:.1f}%) | {r3:.0f} ({r3 / 43.677:.1f}%) | {TAG} |')
        o.append(f'| random pick | 0 | - | 0 | 0 | {best[0] - yy.mean():.0f} ({(best[0] - yy.mean()) / 43.677:.1f}%) | {best[:3].mean() - yy.mean():.0f} '
                 f'({(best[:3].mean() - yy.mean()) / 43.677:.1f}%) | {TAG} |')
        fam = [('iii', c) for c in ('ii', 'vi', 'vii', 'v')]; D = {c: bs[a] - bs[c] for a, c in fam}
        pv = {c: min(1., 2 * min(float((d <= 0).mean()), float((d >= 0).mean()))) for c, d in D.items()}; rej, go = {}, True
        for i, c in enumerate(sorted(pv, key=pv.get)): go = go and pv[c] <= .05 / (4 - i); rej[c] = go
        o.extend(['', f'Attribution family, paired differences of the 5-judge mean Spearman, Holm at 0.05 over 4 ({TAG}):'])
        for a, c in fam:
            o.append(f'- ({a}) minus ({c}): {m[a] - m[c]:+.2f} {ci(D[c])}, two-sided bootstrap p {pv[c]:.4f}, Holm {"rejected" if rej[c] else "not rejected"} ({TAG})')
        credit = all(rej[c] and m['iii'] - m[c] > 0 for c in ('ii', 'vi'))
        o.append(f'- Credit for the check (A4.23.6: (iii) minus (ii) and (iii) minus (vi) both above 0 and rejected): {"yes" if credit else "no"} ({TAG})')
        for c in ('ii', 'vi', 'vii', 'v'):
            d = bs['iv'] - bs[c]; o.append(f'- outside the family, (iv) minus ({c}): {m["iv"] - m[c]:+.2f} {ci(d)} ({TAG})')
        ver = max(('iii', 'iv'), key=m.get); pl = max(m['i'], m['ii']); g = bs[ver] - bs['ii']; inc0 = np.nanquantile(g, .025) <= 0 <= np.nanquantile(g, .975)
        if pl >= .3: v = 'direction continues' + ('' if credit else ', without a claim for the check')
        elif m[ver] < .3 or inc0: v = 'direction dropped'
        else: v = 'direction continues (verified at or above 0.3 and its gain over plain excludes 0)'
        o.append(f'- Kill lines (A4.23.8): verified = ({ver}) {m[ver]:+.2f}; plain = {pl:+.2f}; verified minus (ii) {m[ver] - m["ii"]:+.2f} {ci(g)}: **{v}** ({TAG})')
        return m

    block(y, 'final_return_mean (RESULT_a4.md, RESULT_qbert.md)')
    if y11 is not None: block(y11, 'the last-11 score (RESULT_a4_last11.md, A4.22), recomputed beside the first')
    else: o.extend(['', f'saver_atari/RESULT_a4_last11.md did not exist (or was incomplete) at report time: last-11 correlation not computed ({TAG}).'])
    o.extend(['', f'Per policy: real score and 5-judge mean of each score ({TAG}):', '', '| arm | label | final_return_mean | ' + ' | '.join(f'({k})' for k in X) + ' | status |',
              '|---|---|---|' + '---|' * (len(X) + 1)])
    for a, v in ARMS.items():
        for Lb in v:
            if Lb in LABELS: i = LABELS.index(Lb); o.append(f'| {a} | {name(Lb)} | {y[i]:.1f} | ' + ' | '.join(f'{X[k][:, i].mean():.3f}' for k in X) + f' | {TAG} |')
    DST.write_text('\n'.join(o) + '\n'); print('\n'.join(o))


if __name__ == '__main__':
    run() if sys.argv[1] == 'run' else report()
