"""SAVER on the reproduced DIAMOND Atari models. Spec (pre-registered): saver_atari/PLAN.md.
Phases:  run --game G      (GPU)  held-out windows per run, all arms rolled out, LPIPS/PSNR -> out/<game>/run<p>.npz
         analyze --game G  (CPU)  decision rules D, C1, C2 -> out/<game>/report.json
The sampler below is the official DiffusionSampler.sample (order 1, no churn) with two additions: it records the
clean-frame estimates of every Euler step (for the M1 score) and it can average the estimates of K denoisers (M3)."""
import argparse, json, random, sys, time
from pathlib import Path
import numpy as np, torch
from torch.distributions.categorical import Categorical

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'code/src'))
import os
SMOKE = os.environ.get('SMOKE') == '1'                        # pipeline check only: 2 episodes, 20 windows, separate folder
OUT = ROOT / ('saver_atari/out_smoke' if SMOKE else 'saver_atari/out')
OUTSUB = os.environ.get('OUTSUB', '')                        # e.g. _v2 for the Boxing re-run with the A2 arms
H, L, BUDGET, EPS = int(os.environ.get('H', 15)), 4, 0.30, 0.01   # A9: H env for the long-horizon report
NW, NEP = (20, 2) if SMOKE else (int(os.environ.get('NW', 200)), int(os.environ.get('NEP', 20)))   # A5: larger fresh block
JUDGES, JSIG = (990, 970, 1000), (0.3, 0.6, 1.0)   # A5: judge checkpoints and probe sigmas for the I2 picker
SNAPS = (960, 980, 1000)
CANDS = (1000, 960, 980, 990, 970, 950, 995, 985, 975, 965, 955)   # A3: selection candidates, fixed order (1000 = A)
CNAME = lambda e: 'A' if e == 1000 else f'S{e}'
ARMS = ['A', 'ALL', 'SNAPALL', 'A2', 'ALL2', 'A6', 'Aseed'] + [CNAME(e) for e in CANDS[1:]]   # A2/ALL2: M2 anchoring; A6: 6 Euler steps; Aseed/S*: baselines (A2), S*: candidates (A3)
ARMS += ['W3', 'W11', 'WE', 'AG05', 'AG10', 'GRD']   # Amendment A6: weight soups, autoguidance, per-frame greedy selection
ARMS += ['WE6', 'WE10']   # Amendment A8: the WE soup with 6 / 10 Euler steps
if os.environ.get('ARMS'): ARMS = os.environ['ARMS'].split(',')   # A8 runs only the arms it needs, e.g. A,S960,S980,WE,WE6,WE10


def run_cfg(run):
    from omegaconf import OmegaConf
    if not OmegaConf.has_resolver('eval'): OmegaConf.register_new_resolver('eval', eval)
    return OmegaConf.load(run / 'config/trainer.yaml')


def make_env(run, device):
    from envs import make_atari_env
    return make_atari_env(num_envs=1, device=device, **run_cfg(run).env.test)


def load_agent(run, epoch, device, num_actions):
    from hydra.utils import instantiate
    from agent import Agent
    agent = Agent(instantiate(run_cfg(run).agent, num_actions=num_actions)).to(device).eval()
    agent.load(run / f'checkpoints/agent_versions/agent_epoch_{epoch:05d}.pt', load_rew_end_model=False)
    return agent


@torch.no_grad()
def collect(agent, env, device, n_ep, seed):
    """Real play by the run's own final agent (epsilon 0.01). Returns list of (frames uint8 [T+1,3,64,64], actions [T])."""
    random.seed(seed); torch.manual_seed(seed)
    ac, eps = agent.actor_critic, []
    obs, _ = env.reset(seed=[seed])
    for _ in range(n_ep):
        hx = torch.zeros(1, ac.lstm_dim, device=device); cx = torch.zeros_like(hx)
        frames, acts = [obs[0]], []
        while True:
            logits, _, (hx, cx) = ac.predict_act_value(obs, (hx, cx))
            a = Categorical(logits=logits).sample()
            if random.random() < EPS: a = torch.randint(env.num_actions, (1,), device=device)
            obs, rew, end, trunc, info = env.step(a)
            acts.append(int(a))
            if bool(end.any() or trunc.any()):
                frames.append(info['final_observation'][0]); break
            frames.append(obs[0])
        f = torch.stack(frames).add(1).div(2).mul(255).round().clamp(0, 255).byte().cpu().numpy()
        eps.append((f, np.array(acts, np.int64)))
    return eps


def windows(eps, seed):
    pos = [(e, t) for e, (f, a) in enumerate(eps) for t in range(len(a) - (L + H) + 2)]
    rng = np.random.default_rng(seed); pick = rng.choice(len(pos), size=min(NW, len(pos)), replace=False)
    sel = [pos[i] for i in sorted(pick)]
    fr = np.stack([eps[e][0][t:t + L + H] for e, t in sel]); ac = np.stack([eps[e][1][t:t + L + H - 1] for e, t in sel])
    return fr, ac, np.array([e for e, _ in sel]), np.array([t for _, t in sel])


def step(dens, x, prev, a, sigmas):
    """One frame of the official Euler sampler with K-denoiser averaging. Returns frame, z (M1) and zl (A6 local M1: max 8x8-patch mean)."""
    Ds = []
    for sig, nsig in zip(sigmas[:-1], sigmas[1:]):
        den = torch.stack([d.denoise(x, sig, prev, a) for d in dens]).mean(0)
        Ds.append(den); x = x + (x - den) / sig * (nsig - sig)
    d2 = (Ds[1] - Ds[0]) ** 2
    return x, d2.mean((1, 2, 3)), torch.nn.functional.avg_pool2d(d2.mean(1, keepdim=True), 8).amax((1, 2, 3))


@torch.no_grad()
def rollout(dens, ctx, acts, noise, sigmas, anchor=None, greedy=None, repair=None):
    """ctx [B,L,3,64,64] in [-1,1]; acts [B,L+H-1]; noise [B,H,3,64,64]. Returns preds [B,H,...], z [B,H], zl [B,H].
    greedy (A6): list of denoisers; each frame is made by every one of them and the lowest-z frame is kept."""
    B = ctx.size(0); obs = ctx.clone(); preds, z, zl = [], [], []
    for k in range(H):
        a = acts[:, k:k + L]; prev = obs.reshape(B, L * 3, *obs.shape[-2:])
        if greedy is None:
            x, zk, zlk = step(dens, noise[:, k], prev, a, sigmas)
            if repair is not None:   # A9: repair this frame before it becomes context; z stays the base frame's score
                rd, tau, frac = repair; hit = zk > tau if tau is not None else torch.rand(B, device=zk.device) < frac
                if hit.any():
                    x = x.clone(); x[hit] = step(rd, noise[:, k][hit], prev[hit], a[hit], sigmas)[0]
        else:
            c = [step([d], noise[:, k], prev, a, sigmas) for d in greedy]
            j = torch.stack([ci[1] for ci in c]).argmin(0); i = torch.arange(B, device=j.device)
            x, zk, zlk = (torch.stack([ci[m] for ci in c])[j, i] for m in range(3))
        z.append(zk); zl.append(zlk)
        if anchor is not None:
            keep = (x - anchor).abs().amax(1, keepdim=True) <= 24 / 255   # 12/255 in [0,1] units
            x = torch.where(keep, anchor, x)
        preds.append(x); obs = torch.cat([obs[:, 1:], x[:, None]], 1)
    return torch.stack(preds, 1), torch.stack(z, 1), torch.stack(zl, 1)


def soup(dens, w):
    """A6: one denoiser whose float weights are the w-weighted mean of dens (post-hoc SWA / EMA of own checkpoints)."""
    import copy
    out = copy.deepcopy(dens[0]); sds = [d.state_dict() for d in dens]; w = [x / sum(w) for x in w]
    out.load_state_dict({k: sum(wi * sd[k].float() for wi, sd in zip(w, sds)).to(v.dtype) if v.is_floating_point() else v for k, v in sds[0].items()})
    return out


class AutoGuide:
    """A6: autoguidance D = good + w (good - bad), clamped and 8-bit quantized like the official wrap_model_output."""
    def __init__(self, good, bad, w): self.good, self.bad, self.w = good, bad, w
    def denoise(self, x, sig, prev, a):
        g = self.good.denoise(x, sig, prev, a); d = g + self.w * (g - self.bad.denoise(x, sig, prev, a))
        return d.clamp(-1, 1).add(1).div(2).mul(255).byte().div(255).mul(2).sub(1)


def run(game, device):
    import lpips
    from models.diffusion.diffusion_sampler import build_sigmas
    out = OUT / (game.lower() + OUTSUB); out.mkdir(parents=True, exist_ok=True)
    runs = [ROOT / f'runs/{game.lower()}_seed{p}' for p in range(5)]
    assert all((r / '.run_is_over').exists() for r in runs), 'not all 5 runs are over'
    lp = lpips.LPIPS(net='alex', verbose=False).to(device).eval()
    env0 = make_env(runs[0], device); NA = int(env0.num_actions); env0.close()
    finals = [load_agent(r, 1000, device, NA).denoiser for r in runs]
    sigmas = build_sigmas(3, 2e-3, 5.0, 7, device); sigmas6 = build_sigmas(6, 2e-3, 5.0, 7, device)
    SIG = dict(A6=sigmas6, WE6=sigmas6, WE10=build_sigmas(10, 2e-3, 5.0, 7, device))   # arms with more Euler steps
    for p, r in enumerate(runs):
        f = out / f'run{p}.npz'
        if f.exists(): print('skip', f); continue
        t0 = time.time(); seed = int(os.environ.get('SEED0', 20261025 if SMOKE else 20261026)) + 1000 * p   # A1 fresh seed; SEED0: A4 fresh episodes
        agent, env = load_agent(r, 1000, device, NA), make_env(r, device)
        eps = collect(agent, env, device, NEP, seed); env.close()
        fr, ac, ep, ts = windows(eps, seed)
        truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1)       # [B, L+H, 3, 64, 64]
        acts = torch.tensor(ac, device=device); ctx = truth[:, :L]; tgt = truth[:, L:]
        g = torch.Generator().manual_seed(seed); noise = torch.randn(len(fr), H, 3, 64, 64, generator=g).to(device)
        noise2 = torch.randn(len(fr), H, 3, 64, 64, generator=g).to(device)        # drawn after noise: A's noise unchanged
        snaps = [load_agent(r, e, device, NA).denoiser for e in SNAPS]
        others = [finals[(p + k) % 5] for k in (1, 2, 3)]
        sets = dict(A=([finals[p]], None), ALL=(others, None), SNAPALL=(snaps, None), A2=([finals[p]], ctx[:, -1]), ALL2=(others, ctx[:, -1]),
                    A6=([finals[p]], None), Aseed=([finals[p]], None))
        sets.update({CNAME(e): ([load_agent(r, e, device, NA).denoiser], None) for e in CANDS[1:]})
        own = {e: finals[p] if e == 1000 else sets[CNAME(e)][0][0] for e in CANDS}   # A6
        w11 = soup([own[e] for e in CANDS], [1] * len(CANDS))
        sets.update(W3=([soup([own[e] for e in SNAPS], [1, 1, 1])], None), W11=([w11], None),
                    WE=([soup([own[e] for e in CANDS], [0.8 ** ((1000 - e) / 5) for e in CANDS])], None),
                    AG05=([AutoGuide(w11, finals[p], 0.5)], None), AG10=([AutoGuide(w11, finals[p], 1.0)], None), GRD=([finals[p]], None))
        sets.update(WE6=sets['WE'], WE10=sets['WE'], FR10=sets['WE'], FR30=sets['WE'], RR10=sets['WE'], RR30=sets['WE'])
        LP, PS, Z, ZL, EX, KEEP = [], [], {}, {}, {}, {}
        M, MV, TAU = {}, {}, {}   # A9: scene motion, moving-pixel error, frame-repair thresholds
        for arm in ARMS:
            dens, anc = sets[arm]; preds, z, zl = [], [], []
            rep = None
            if arm[:2] == 'FR': TAU[arm] = float(np.quantile(Z['WE'], 1 - int(arm[2:]) / 100)); rep = (snaps, TAU[arm], None)   # WE must come first in ARMS
            if arm[:2] == 'RR': rep = (snaps, None, int(arm[2:]) / 100)
            for b in range(0, len(fr), 50):
                nz = noise2 if arm == 'Aseed' else noise; sg = SIG.get(arm, sigmas)
                pr, zz, zzl = rollout(dens, ctx[b:b + 50], acts[b:b + 50], nz[b:b + 50], sg, None if anc is None else anc[b:b + 50],
                                      greedy=[own[e] for e in SNAPS[::-1]] if arm == 'GRD' else None, repair=rep)
                preds.append(pr); z.append(zz); zl.append(zzl)
            pred = torch.cat(preds); Z[arm] = torch.cat(z).cpu().numpy(); ZL[arm] = torch.cat(zl).cpu().numpy()
            with torch.no_grad():
                pf, tf = pred.flatten(0, 1).float(), tgt.flatten(0, 1).float()
                d = torch.cat([lp(pf[i:i + 1000], tf[i:i + 1000]).flatten() for i in range(0, len(pf), 1000)]).view(len(fr), H).cpu().numpy()
            mse = ((pred.add(1).div(2) - tgt.add(1).div(2)) ** 2).mean((2, 3, 4)).clamp_min(1e-10)
            LP.append(d); PS.append((10 * torch.log10(1 / mse)).cpu().numpy())
            M[arm] = ((pred - torch.cat([ctx[:, -1:], pred[:, :-1]], 1)) ** 2).mean((2, 3, 4)).cpu().numpy()
            mask = ((tgt - ctx[:, -1:]).abs().amax(2, keepdim=True) > 24 / 255).float()   # 12/255 in [0,1] units
            MV[arm] = (((pred - tgt) ** 2).mean(2, keepdim=True) * mask).sum((2, 3, 4)).div(mask.sum((2, 3, 4)).clamp_min(1)).cpu().numpy()
            if arm in ('A', 'ALL'): EX[arm] = pred[:16].add(1).div(2).mul(255).round().byte().cpu().numpy()
            if arm == 'Aseed' or arm in map(CNAME, CANDS): KEEP[arm] = pred
        full = {'Aseed', *map(CNAME, CANDS)} <= set(ARMS); extra = {}   # an ARMS subset (A8) skips the seed/snapshot/candidate extras and judges
        if full:
            z_seed = ((KEEP['A'] - KEEP['Aseed']) ** 2).mean((2, 3, 4)).cpu().numpy()
            z_snap = torch.stack([KEEP['S960'], KEEP['S980'], KEEP['A']]).var(0, unbiased=False).mean((2, 3, 4)).cpu().numpy()
            C = [KEEP[CNAME(e)] for e in CANDS]       # A3: per-window mean squared distance between candidate rollouts [B, K, K]
            cand_dist = torch.stack([torch.stack([((a - b) ** 2).mean((1, 2, 3, 4)) for b in C], 1) for a in C], 1).cpu().numpy(); del C
            extra = dict(z_seed=z_seed, z_snap=z_snap, cand=np.array(CANDS), cand_dist=cand_dist)
        # A5 judge score r = mean_px (D_J(x + s eps | own context, real actions) - x)^2 per candidate frame; eps shared by all candidates
        jd = {e: finals[p] if e == 1000 else sets[CNAME(e)][0][0] for e in JUDGES}
        jeps = torch.randn(len(fr), H, 3, 64, 64, generator=torch.Generator().manual_seed(seed + 7)).to(device)
        RJ = {}
        for e in (() if os.environ.get('NOJUDGE') == '1' or not full else CANDS):   # A6 runs skip the (killed) I2 judge scoring
            seq = torch.cat([ctx, KEEP[CNAME(e)]], 1)
            for je in JUDGES:
                for si, s in enumerate(JSIG):
                    sg, rr = torch.tensor(s, device=device), []
                    for t in range(H):
                        x, prev, a = seq[:, L + t], seq[:, t:t + L].flatten(1, 2), acts[:, t:t + L]
                        rr.append(torch.cat([((jd[je].denoise(x[b:b + 50] + s * jeps[b:b + 50, t], sg, prev[b:b + 50], a[b:b + 50]) - x[b:b + 50]) ** 2)
                                             .mean((1, 2, 3)) for b in range(0, len(fr), 50)]))
                    RJ[f'r_{CNAME(e)}_{je}_{si}'] = torch.stack(rr, 1).cpu().numpy()
        del KEEP
        tmp = f.with_name(f'run{p}.part.npz')   # write then rename: a requeue never skips a half-written file
        np.savez_compressed(tmp, arms=np.array(ARMS), lpips=np.stack(LP, 1), psnr=np.stack(PS, 1), **{f'z_{a}': Z[a] for a in ARMS}, **{f'zl_{a}': ZL[a] for a in ARMS}, **{f'm_{a}': M[a] for a in ARMS}, **{f'mv_{a}': MV[a] for a in ARMS},
                            **{f'tau_{a}': v for a, v in TAU.items()}, **extra, **RJ,
                            episode=ep, t0=ts, ep_len=np.array([len(a) for _, a in eps]), ex_truth=fr[:16], **{f'ex_{a}': v for a, v in EX.items()})
        os.replace(tmp, f)
        print(f'run {p}: {len(fr)} windows from {len(eps)} episodes, {time.time() - t0:.0f}s, LPIPS ' +
              ', '.join(f'{a} {LP[i].mean():.4f}' for i, a in enumerate(ARMS)), flush=True)


def analyze(game, draws=10000):
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    has2 = 'z_seed' in Z[0].files
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    rows = []
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); s = np.array([wscore(v) for v in z['z_A']]); s2 = np.array([wscore(v) for v in z['z_A2']])
        flag = s >= np.quantile(s, 1 - BUDGET); flag2 = s2 >= np.quantile(s2, 1 - BUDGET)
        A, ALL, SNAP, A2, ALL2 = (lpw[:, col[a]] for a in ('A', 'ALL', 'SNAPALL', 'A2', 'ALL2'))
        lab = A >= np.quantile(A, 1 - BUDGET)
        if has2: ss = np.array([wscore(v) for v in z['z_seed']]); sn = np.array([wscore(v) for v in z['z_snap']]); A6 = lpw[:, col['A6']]
        for i in range(len(A)):
            rows.append(dict(p=p, cl=p * 1000 + int(z['episode'][i]), s=s[i], lab=lab[i], A=A[i], ALL=ALL[i], SV=ALL[i] if flag[i] else A[i],
                             RND=(1 - BUDGET) * A[i] + BUDGET * ALL[i], SNAPSV=SNAP[i] if flag[i] else A[i], RNDS=(1 - BUDGET) * A[i] + BUDGET * SNAP[i],
                             SNAPALL=SNAP[i], A2=A2[i], SV2=ALL2[i] if flag2[i] else A2[i],
                             **(dict(s_seed=ss[i], s_snap=sn[i], A6=A6[i]) if has2 else {})))
    R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    cl = R['cl']; u = np.unique(cl); idx = [np.flatnonzero(cl == c) for c in u]; rng = np.random.default_rng(20261025)
    boots = [np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))]) for _ in range(draws)]
    def auc(i, key='s'):
        v = []
        for p in range(5):
            m = R['p'][i] == p; y = R['lab'][i][m]
            if 0 < y.sum() < len(y): v.append(au(y, R[key][i][m]))
        return float(np.mean(v))
    def rel(a, b): return lambda i: float(R[a][i].sum() / R[b][i].sum() - 1)
    def est(fn):
        v = np.array([fn(i) for i in boots]); return dict(value=fn(np.arange(len(cl))), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])
    res = dict(game=game, windows=len(cl), clusters=len(u), plan='saver_atari/PLAN.md',
               mean_lpips={k: float(R[k].mean()) for k in ('A', 'RNDS', 'SNAPSV', 'SNAPALL', 'RND', 'SV', 'ALL', 'A2', 'SV2')},
               D_auroc=est(auc), C1_SNAPSV_vs_A=est(rel('SNAPSV', 'A')), C2_SNAPSV_vs_RNDS=est(rel('SNAPSV', 'RNDS')), SNAPALL_vs_A=est(rel('SNAPALL', 'A')),
               secondary=dict(SV_vs_A=est(rel('SV', 'A')), SV_vs_RND=est(rel('SV', 'RND')), ALL_vs_A=est(rel('ALL', 'A')), SV2_vs_A=est(rel('SV2', 'A')), A2_vs_A=est(rel('A2', 'A'))))
    res['pass'] = dict(D=res['D_auroc']['ci95'][0] > 0.5, C1=res['C1_SNAPSV_vs_A']['ci95'][1] < 0, C2=res['C2_SNAPSV_vs_RNDS']['ci95'][1] < 0)
    if has2:   # Amendment A2
        res['A2'] = dict(mean_lpips_A6=float(R['A6'].mean()), C3_SNAPSV_vs_A6=est(rel('SNAPSV', 'A6')), A6_vs_A=est(rel('A6', 'A')),
                         auroc_seedvar=est(lambda i: auc(i, 's_seed')), auroc_snapdis=est(lambda i: auc(i, 's_snap')),
                         D2_M1_minus_seedvar=est(lambda i: auc(i) - auc(i, 's_seed')), D3_M1_minus_snapdis=est(lambda i: auc(i) - auc(i, 's_snap')))
        a2 = res['A2']; res['pass'].update(C3=a2['C3_SNAPSV_vs_A6']['ci95'][1] < 0, D2=a2['D2_M1_minus_seedvar']['ci95'][0] > -0.05,
                                           D3=a2['D3_M1_minus_snapdis']['ci95'][0] > -0.05)
    (out / 'report.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
    if 'cand_dist' in Z[0].files: select(game, draws)
    if f'r_A_{JUDGES[0]}_0' in Z[0].files: judge(game)
    if 'zl_W11' in Z[0].files: a6(game); a7(game)


def select(game, draws=10000):
    """Amendment A3: repair by self-verified selection among the run's own checkpoints -> out/<game>/report_select.json."""
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    R = {}
    for p, z in enumerate(Z):
        assert tuple(z['cand']) == CANDS
        lpw = z['lpips'].mean(2); n = len(lpw); i = np.arange(n)
        flag = (s := np.array([wscore(v) for v in z['z_A']])) >= np.quantile(s, 1 - BUDGET)
        L = np.stack([lpw[:, col[CNAME(e)]] for e in CANDS], 1)                                  # [n, K] window LPIPS
        S = np.stack([[wscore(v) for v in z[f'z_{CNAME(e)}']] for e in CANDS], 1)                # [n, K] own M1 window score
        Rk = np.stack([rankdata(S[:, k]) for k in range(len(CANDS))], 1)                          # rank within each checkpoint
        D, A = z['cand_dist'], L[:, 0]
        sv = lambda v: np.where(flag, v, A)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], flag=flag, A=A, SNAPSV=sv(lpw[:, col['SNAPALL']]),
                 SELSV=sv(L[i, S[:, :3].argmin(1)]), RNDSEL=sv(L[:, :3].mean(1)), RANKSV=sv(L[i, Rk[:, :3].argmin(1)]),
                 MEDSV=sv(L[i, D[:, :3, :3].sum(2).argmin(1)]), ORASV=sv(L[:, :3].min(1)))
        for k in (1, 2, 3, 5, 7, 11):
            r.update({f'SEL{k}': sv(L[i, S[:, :k].argmin(1)]), f'RND{k}': sv(L[:, :k].mean(1)), f'ORA{k}': sv(L[:, :k].min(1)),
                      f'MED{k}': sv(L[i, D[:, :k, :k].sum(2).argmin(1)])})
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    cl = R['cl']; u = np.unique(cl); idx = [np.flatnonzero(cl == c) for c in u]; rng = np.random.default_rng(20261026)
    boots = [np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))]) for _ in range(draws)]
    def est(a, b, only_flag=False):
        f = lambda i: float(R[a][i].sum() / R[b][i].sum() - 1)
        g = (lambda i: f(i[R['flag'][i]])) if only_flag else f
        v = np.array([g(i) for i in boots]); return dict(value=g(np.arange(len(cl))), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])
    res = dict(game=game, plan='saver_atari/PLAN.md A3', windows=len(cl), mean_lpips={k: float(R[k].mean()) for k in R if k not in ('p', 'cl', 'flag')},
               E1_SELSV_vs_A=est('SELSV', 'A'), E2_SELSV_vs_SNAPSV=est('SELSV', 'SNAPSV'), E3_SELSV_vs_RNDSEL=est('SELSV', 'RNDSEL'),
               secondary={f'{a}_vs_A': est(a, 'A') for a in ('SNAPSV', 'RANKSV', 'MEDSV', 'ORASV', 'RNDSEL')},
               flagged_only={f'{a}_vs_A': est(a, 'A', True) for a in ('SELSV', 'SNAPSV', 'RANKSV', 'MEDSV', 'ORASV')},
               scaling={k: {r: est(f'{r}{k}', 'A') for r in ('SEL', 'MED', 'RND', 'ORA')} for k in (1, 2, 3, 5, 7, 11)})
    res['pass'] = {e: res[e]['ci95'][1] < 0 for e in ('E1_SELSV_vs_A', 'E2_SELSV_vs_SNAPSV', 'E3_SELSV_vs_RNDSEL')}
    (out / 'report_select.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def hboot(run_ids, cl, draws, seed):
    """Hierarchical bootstrap index sets: resample runs, then episode clusters within each drawn run (A5)."""
    rng = np.random.default_rng(seed); runs = np.unique(run_ids)
    per = {r: [np.flatnonzero(cl == c) for c in np.unique(cl[run_ids == r])] for r in runs}
    return [np.concatenate([per[r][j] for r in rng.choice(runs, len(runs)) for j in rng.integers(0, len(per[r]), len(per[r]))]) for _ in range(draws)]


def judge(game, draws=4000):
    """Amendment A5: I2 judge picker (DEV: choose + freeze config, LORO, kill criteria) and I5 wider SEL budget -> report_judge.json."""
    from scipy.stats import spearmanr
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    def rho(S, L, f): return np.array([spearmanr(S[w], L[w])[0] if f[w] and np.ptp(S[w]) > 0 and np.ptp(L[w]) > 0 else np.nan for w in range(len(f))])
    POOL, CFGS = (1000, 960, 980), [(je, si) for je in JUDGES for si in range(len(JSIG))]
    R = {}
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); n = len(lpw); i = np.arange(n); A = lpw[:, col['A']]
        s = np.array([wscore(v) for v in z['z_A']]); fl = {b: s >= np.quantile(s, 1 - b / 100) for b in (30, 45, 75)}
        L3 = np.stack([lpw[:, col[CNAME(e)]] for e in POOL], 1)
        M = np.stack([[wscore(v) for v in z[f'z_{CNAME(e)}']] for e in POOL], 1)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], A=A, SNAP30=np.where(fl[30], lpw[:, col['SNAPALL']], A), rho_M1=rho(M, L3, fl[30]))
        for b, f in fl.items():
            r.update({f'SELM{b}': np.where(f, L3[i, M.argmin(1)], A), f'RND{b}': np.where(f, L3.mean(1), A), f'SWAP{b}': np.where(f, L3[:, 1:].mean(1), A)})
        for je, si in CFGS:
            J = np.stack([[wscore(v) for v in z[f'r_{CNAME(e)}_{je}_{si}']] for e in POOL], 1)
            r[f'SELJ_{je}_{si}'] = np.where(fl[30], L3[i, J.argmin(1)], A); r[f'SELJ75_{je}_{si}'] = np.where(fl[75], L3[i, J.argmin(1)], A)
            r[f'rho_{je}_{si}'] = rho(J, L3, fl[30])
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    rel = lambda a, b, m=slice(None): float(R[a][m].sum() / R[b][m].sum() - 1)
    cfg_path = os.environ.get('JUDGE_CFG') or (None if out.name == 'boxing_v4' else str(OUT / 'boxing_v4/judge_config.json'))
    dev = cfg_path is None
    res = dict(game=game, plan='saver_atari/PLAN.md A5', windows=len(R['A']), role='DEV (choose and freeze config)' if dev else f'CONFIRM with {cfg_path}',
               per_config={f'{je}_{si}': dict(sigma=JSIG[si], SELJ_vs_A=rel(f'SELJ_{je}_{si}', 'A'), rho=float(np.nanmean(R[f'rho_{je}_{si}']))) for je, si in CFGS},
               rho_M1=float(np.nanmean(R['rho_M1'])), SELM30_vs_A=rel('SELM30', 'A'))
    if dev:
        best = min(CFGS, key=lambda c: rel(f'SELJ_{c[0]}_{c[1]}', 'A'))
        num = den = 0.0
        for p in range(5):   # leave-one-run-out: choose on the other 4 runs, score on run p
            o, m = R['p'] != p, R['p'] == p
            c = min(CFGS, key=lambda c: rel(f'SELJ_{c[0]}_{c[1]}', 'A', o))
            num += R[f'SELJ_{c[0]}_{c[1]}'][m].sum(); den += R['A'][m].sum()
        loro = num / den - 1; rb = float(np.nanmean(R[f'rho_{best[0]}_{best[1]}']))
        cfg = dict(judge=best[0], sigma_idx=best[1], sigma=JSIG[best[1]], rho=rb, LORO_SELJ_vs_A=float(loro), SELM30_vs_A=res['SELM30_vs_A'],
                   kill_rho_ok=bool(rb >= 0.25), kill_gain_ok=bool(loro <= res['SELM30_vs_A'] - 0.015))
        cfg['I2_alive'] = cfg['kill_rho_ok'] and cfg['kill_gain_ok']
        (out / 'judge_config.json').write_text(json.dumps(cfg, indent=1)); res['frozen_config'] = cfg
    else:
        cfg = json.loads(Path(cfg_path).read_text()); res['frozen_config'] = cfg
    J = f"SELJ_{cfg['judge']}_{cfg['sigma_idx']}"; J75 = f"SELJ75_{cfg['judge']}_{cfg['sigma_idx']}"
    boots = hboot(R['p'], R['cl'], draws, 20261027)
    def est(a, b):
        v = np.array([rel(a, b, ix) for ix in boots]); per = [rel(a, b, R['p'] == p) for p in range(5)]
        return dict(value=rel(a, b), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()), per_run=per)
    res['I2'] = dict(J1_SELJ_vs_SELM30=est(J, 'SELM30'), J2_SELJ_vs_SNAP30=est(J, 'SNAP30'), SELJ_vs_A=est(J, 'A'), SELJ75_vs_SELM75=est(J75, 'SELM75'))
    ps = sorted([('J1', res['I2']['J1_SELJ_vs_SELM30']['p_one_sided']), ('J2', res['I2']['J2_SELJ_vs_SNAP30']['p_one_sided'])], key=lambda x: x[1])
    holm = {ps[0][0]: ps[0][1] <= 0.025 / 2}; holm[ps[1][0]] = holm[ps[0][0]] and ps[1][1] <= 0.025
    res['I2']['pass_holm'] = holm
    res['I5'] = dict(H5_SELM45_vs_SNAP30=est('SELM45', 'SNAP30'), RND45_vs_SNAP30=est('RND45', 'SNAP30'), SWAP45_vs_A=est('SWAP45', 'A'),
                     SELM45_vs_SWAP45=est('SELM45', 'SWAP45'), SELM45_vs_SELM30=est('SELM45', 'SELM30'), SELM30_vs_A=est('SELM30', 'A'), SNAP30_vs_A=est('SNAP30', 'A'))
    res['I5']['pass_H5'] = res['I5']['H5_SELM45_vs_SNAP30']['ci95'][1] < 0
    (out / 'report_judge.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def a6(game, draws=4000):
    """Amendment A6: weight soups, autoguidance, per-frame greedy selection, local M1 -> report_a6.json (DEV: a6_config.json)."""
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    POOL = (1000, 960, 980)
    R, auc = {}, dict(M1=[], local=[])
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); n = len(lpw); i = np.arange(n); A = lpw[:, col['A']]; g = lambda a: lpw[:, col[a]]
        s = np.array([wscore(v) for v in z['z_A']]); sl = np.array([wscore(v) for v in z['zl_A']])
        f30, f45, fl30 = s >= np.quantile(s, 0.70), s >= np.quantile(s, 0.55), sl >= np.quantile(sl, 0.70)
        lab = A >= np.quantile(A, 0.70); auc['M1'].append(au(lab, s)); auc['local'].append(au(lab, sl))
        L3 = np.stack([g(CNAME(e)) for e in POOL], 1)
        M = np.stack([[wscore(v) for v in z[f'z_{CNAME(e)}']] for e in POOL], 1); ML = np.stack([[wscore(v) for v in z[f'zl_{CNAME(e)}']] for e in POOL], 1)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], A=A, SNAP30=np.where(f30, g('SNAPALL'), A),
                 SEL30=np.where(f30, L3[i, M.argmin(1)], A), SEL45=np.where(f45, L3[i, M.argmin(1)], A),
                 SELL30=np.where(f30, L3[i, ML.argmin(1)], A), SELLL30=np.where(fl30, L3[i, ML.argmin(1)], A), GRDSV=np.where(f30, g('GRD'), A))
        for a in ('W3', 'W11', 'WE'): r[f'{a}ALL'] = g(a); r[f'{a}SV'] = np.where(f30, g(a), A)
        for a in ('AG05', 'AG10'): r[f'{a}SV'] = np.where(f30, g(a), A)
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    rel = lambda a, b, m=slice(None): float(R[a][m].sum() / R[b][m].sum() - 1)
    COST = dict(SEL30=1.6, SEL45=1.9, SNAP30=1.9, W3ALL=1.0, W11ALL=1.0, WEALL=1.0, W3SV=1.3, W11SV=1.3, WESV=1.3, AG05SV=1.6, AG10SV=1.6,
                GRDSV=1.9, SELL30=1.6, SELLL30=1.6)
    # comparator at equal or lower cost, and the DEV advance rule of PLAN.md A6
    COMP = dict(W3ALL='A', W11ALL='A', WEALL='A', W3SV='SEL30', W11SV='SEL30', WESV='SEL30', AG05SV='SEL30', AG10SV='SEL30', GRDSV='SEL45',
                SELL30='SEL30', SELLL30='SEL30')
    vsA = {a: rel(a, 'A') for a in COMP}
    cfg_path = os.environ.get('A6_CFG') or (None if out.name == 'boxing_v5' else str(OUT / 'boxing_v5/a6_config.json'))
    res = dict(game=game, plan='saver_atari/PLAN.md A6', windows=len(R['A']), cost_calls_per_step=COST, vs_A=vsA,
               SEL30_vs_A=rel('SEL30', 'A'), SEL45_vs_A=rel('SEL45', 'A'), SNAP30_vs_A=rel('SNAP30', 'A'),
               flag_auroc=dict(M1=float(np.mean(auc['M1'])), local=float(np.mean(auc['local']))))
    if cfg_path is None:
        best = lambda c: min(c, key=lambda a: vsA[a])
        picks = dict(soup_all=best(['W3ALL', 'W11ALL', 'WEALL']), soup_sv=best(['W3SV', 'W11SV', 'WESV']), autoguide=best(['AG05SV', 'AG10SV']),
                     greedy='GRDSV', local=best(['SELL30', 'SELLL30']))
        adv = {k: a for k, a in picks.items() if vsA[a] <= (-0.02 if COMP[a] == 'A' else rel(COMP[a], 'A') - 0.01)}
        cfg = dict(picks=picks, advanced=adv); (out / 'a6_config.json').write_text(json.dumps(cfg, indent=1))
    else:
        cfg = json.loads(Path(cfg_path).read_text())
    res['config'] = cfg
    boots = hboot(R['p'], R['cl'], draws, 20261028)
    def est(a, b):
        v = np.array([rel(a, b, ix) for ix in boots])
        return dict(value=rel(a, b), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()),
                    per_run=[rel(a, b, R['p'] == p) for p in range(5)])
    res['tests'] = {a: dict(vs_comparator=est(a, COMP[a]), comparator=COMP[a], vs_SNAP30=est(a, 'SNAP30'), vs_A=est(a, 'A')) for a in cfg['picks'].values()}
    adv = sorted(cfg['advanced'].values(), key=lambda a: res['tests'][a]['vs_comparator']['p_one_sided'])
    ok, holm = True, {}
    for j, a in enumerate(adv):   # Holm, one-sided alpha 0.025, over the advanced ideas only
        ok = ok and res['tests'][a]['vs_comparator']['p_one_sided'] <= 0.025 / (len(adv) - j); holm[a] = ok
    res['pass_holm'] = holm
    (out / 'report_a6.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def a7(game, draws=4000):
    """Amendment A7 (offline): SAVER on top of the WE soup -> report_a7.json (DEV boxing_v5: a7_config.json)."""
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    POOLS = dict(P1=('WE', 'A', 'S980'), P2=('WE', 'A', 'S960'), P3=('WE', 'W11', 'A'), P4=('WE', 'W3', 'W11'), P5=('WE', 'A', 'S980', 'S960', 'W11'))
    COST = dict(P1=1.6, P2=1.6, P3=1.6, P4=1.6, P5=2.2)
    R, auc = {}, []
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); n = len(lpw); i = np.arange(n); g = lambda a: lpw[:, col[a]]; A, WE = g('A'), g('WE')
        sa = np.array([wscore(v) for v in z['z_A']]); fa = sa >= np.quantile(sa, 0.70)
        sw = np.array([wscore(v) for v in z['z_WE']]); fw = sw >= np.quantile(sw, 0.70); auc.append(au(WE >= np.quantile(WE, 0.70), sw))
        M3 = np.stack([[wscore(v) for v in z[f'z_{CNAME(e)}']] for e in (1000, 960, 980)], 1)
        L3 = np.stack([g(CNAME(e)) for e in (1000, 960, 980)], 1)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], A=A, WEALL=WE, SEL30=np.where(fa, L3[i, M3.argmin(1)], A))
        for k, pool in POOLS.items():
            S = np.stack([[wscore(v) for v in z[f'z_{a}']] for a in pool], 1); Lp = np.stack([g(a) for a in pool], 1)
            r[k] = np.where(fw, Lp[i, S.argmin(1)], WE)
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    rel = lambda a, b, m=slice(None): float(R[a][m].sum() / R[b][m].sum() - 1)
    cfg_path = os.environ.get('A7_CFG') or (None if out.name == 'boxing_v5' else str(OUT / 'boxing_v5/a7_config.json'))
    res = dict(game=game, plan='saver_atari/PLAN.md A7', windows=len(R['A']), cost=COST, auroc_WE_M1=float(np.mean(auc)),
               vs_WEALL={k: rel(k, 'WEALL') for k in POOLS}, vs_A={k: rel(k, 'A') for k in list(POOLS) + ['WEALL', 'SEL30']})
    if cfg_path is None:
        best = min(POOLS, key=lambda k: rel(k, 'WEALL'))
        cfg = dict(pool=best, members=POOLS[best], advanced=bool(rel(best, 'WEALL') <= -0.01)); (out / 'a7_config.json').write_text(json.dumps(cfg, indent=1))
    else:
        cfg = json.loads(Path(cfg_path).read_text())
    res['config'] = cfg
    boots = hboot(R['p'], R['cl'], draws, 20261029)
    def est(a, b):
        v = np.array([rel(a, b, ix) for ix in boots])
        return dict(value=rel(a, b), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()),
                    per_run=[rel(a, b, R['p'] == p) for p in range(5)])
    k = cfg['pool']
    res['tests'] = dict(H7_vs_WEALL=est(k, 'WEALL'), vs_SEL30=est(k, 'SEL30'), vs_A=est(k, 'A'), WEALL_vs_A=est('WEALL', 'A'), WEALL_vs_SEL30=est('WEALL', 'SEL30'))
    res['pass_H7'] = res['tests']['H7_vs_WEALL']['ci95'][1] < 0
    (out / 'report_a7.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def a8(game, draws=4000):
    """Amendment A8: more denoising steps on WE's flagged windows -> report_a8.json (DEV boxing_a8dev: a8_config.json)."""
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    R = {}
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); n = len(lpw); i = np.arange(n); g = lambda a: lpw[:, col[a]]; A, WE, WE10 = g('A'), g('WE'), g('WE10')
        sa = np.array([wscore(v) for v in z['z_A']]); fa = sa >= np.quantile(sa, 1 - BUDGET)
        sw = np.array([wscore(v) for v in z['z_WE']]); fw = sw >= np.quantile(sw, 1 - BUDGET)
        M3 = np.stack([[wscore(v) for v in z[f'z_{CNAME(e)}']] for e in SNAPS], 1); L3 = np.stack([g(CNAME(e)) for e in SNAPS], 1)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], flag=fw, A=A, WEALL=WE, WE6ALL=g('WE6'), WE10ALL=WE10,
                 SV10=np.where(fw, WE10, WE), SV6=np.where(fw, g('WE6'), WE), RND10=(1 - BUDGET) * WE + BUDGET * WE10,
                 SEL30=np.where(fa, L3[i, M3.argmin(1)], A))
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    rel = lambda a, b, m=slice(None): float(R[a][m].sum() / R[b][m].sum() - 1)
    dev = out.name == 'boxing_a8dev'
    res = dict(game=game, plan='saver_atari/PLAN.md A8', windows=len(R['A']), role='DEV' if dev else 'CONFIRM',
               cost=dict(WEALL=1.0, SV6=1.6, SV10=2.0, RND10=2.0, WE6ALL=2.0, WE10ALL=10 / 3),
               mean_lpips={k: float(R[k].mean()) for k in R if k not in ('p', 'cl', 'flag')},
               WE10_vs_WE_flagged=rel('WE10ALL', 'WEALL', R['flag']), WE10_vs_WE_unflagged=rel('WE10ALL', 'WEALL', ~R['flag']))
    if dev:
        ref = [np.load(OUT / f'boxing_v5/run{p}.npz') for p in range(5)]
        res['A_WE_equal_boxing_v5'] = bool(all(np.allclose(z['lpips'][:, col[a]], v['lpips'][:, list(v['arms']).index(a)], atol=1e-5)
                                               for z, v in zip(Z, ref) for a in ('A', 'WE')))
        cfg = dict(SV10_vs_WEALL=rel('SV10', 'WEALL'), A_WE_equal_boxing_v5=res['A_WE_equal_boxing_v5'],
                   advanced=bool(rel('SV10', 'WEALL') <= -0.010 and res['A_WE_equal_boxing_v5'])); (out / 'a8_config.json').write_text(json.dumps(cfg, indent=1))
        res['config'] = cfg
    boots = hboot(R['p'], R['cl'], draws, 20261030)
    def est(a, b):
        v = np.array([rel(a, b, ix) for ix in boots])
        return dict(value=rel(a, b), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()),
                    per_run=[rel(a, b, R['p'] == p) for p in range(5)])
    res['tests'] = dict(H8a_SV10_vs_WEALL=est('SV10', 'WEALL'), H8b_SV10_vs_RND10=est('SV10', 'RND10'), H8c_SV10_vs_WE6ALL=est('SV10', 'WE6ALL'),
                        SV10_vs_SEL30=est('SV10', 'SEL30'), SV10_vs_A=est('SV10', 'A'), WE10ALL_vs_WEALL=est('WE10ALL', 'WEALL'), SV6_vs_WEALL=est('SV6', 'WEALL'))
    ps = sorted([(k, res['tests'][k]['p_one_sided']) for k in ('H8a_SV10_vs_WEALL', 'H8b_SV10_vs_RND10', 'H8c_SV10_vs_WE6ALL')], key=lambda x: x[1])
    ok, holm = True, {}
    for j, (k, pv) in enumerate(ps):   # Holm, one-sided alpha 0.025
        ok = ok and pv <= 0.025 / (len(ps) - j); holm[k] = ok
    res['pass_holm'] = holm
    (out / 'report_a8.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


def a9(game, draws=4000):
    """Amendment A9: motion-normalised check, frame-level repair, horizon and moving-pixel reports -> report_a9.json (DEV boxing_a9dev: a9_config.json)."""
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    fr = [a for a in ('FR10', 'FR30') if a in col]
    show = [a for a in arms if a in ('A', 'WE', 'FR10', 'FR30', 'RR10', 'RR30')]
    R, share = {}, {a: [] for a in fr}
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); n = len(lpw)
        r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'])
        for b in ('A', 'WE'):
            zb, mb = z[f'z_{b}'], z[f'm_{b}']; L1 = lpw[:, col[b]]
            r[f'lab_{b}'] = L1 >= np.quantile(L1, 1 - BUDGET)
            r[f's_{b}'] = np.array([wscore(v) for v in zb])
            r[f'sn_{b}'] = np.array([wscore(v) for v in zb / np.maximum(mb, np.median(mb))])
        for a in show:
            r[a] = lpw[:, col[a]]; r[f'mv_{a}'] = z[f'mv_{a}'].mean(1)
            if H > 15: r[f'{a}_h15'] = z['lpips'][:, col[a], :15].mean(1)
        for a in fr: share[a].append(float((z[f'z_{a}'] > z[f'tau_{a}']).mean()))
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}
    rel = lambda a, b, m=slice(None): float(R[a][m].sum() / R[b][m].sum() - 1)
    def auc(i, s, b):
        v = []
        for p in range(5):
            m = R['p'][i] == p; y = R[f'lab_{b}'][i][m]
            if 0 < y.sum() < len(y): v.append(au(y, R[s][i][m]))
        return float(np.mean(v))
    boots = hboot(R['p'], R['cl'], draws, 20261104)
    def est(fn):
        v = np.array([fn(ix) for ix in boots])
        return dict(value=fn(np.arange(len(R['p']))), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()))
    def diff(a, b): return est(lambda ix: rel(a, b, ix))
    res = dict(game=game, plan='saver_atari/PLAN.md A9', windows=len(R['p']), H=H,
               auroc={f'{s}_{b}': auc(np.arange(len(R['p'])), f'{s}_{b}', b) for s in ('s', 'sn') for b in ('A', 'WE')},
               D9={b: est(lambda ix: -(auc(ix, f'sn_{b}', b) - auc(ix, f's_{b}', b))) for b in ('A', 'WE')},   # value = minus the gain, so p_one_sided reads as for LPIPS
               mean_lpips={a: float(R[a].mean()) for a in show}, moving_vs_WE={a: rel(f'mv_{a}', 'mv_WE') for a in show})
    if H > 15: res['horizon_vs_WE'] = {a: dict(h15=rel(f'{a}_h15', 'WE_h15'), hall=rel(a, 'WE')) for a in show}
    if fr:
        res['frame_share'] = {a: float(np.mean(v)) for a, v in share.items()}; res['vs_WEALL'] = {a: rel(a, 'WE') for a in fr}
        cfg_path = OUT / 'boxing_a9dev/a9_config.json'
        if out.name == 'boxing_a9dev':
            ref = [np.load(OUT / f'boxing_v5/run{p}.npz') for p in range(5)]
            same = bool(all(np.allclose(z['lpips'][:, col[a]], v['lpips'][:, list(v['arms']).index(a)], atol=1e-5) for z, v in zip(Z, ref) for a in ('A', 'WE')))
            pick = min(fr, key=lambda a: rel(a, 'WE'))
            cfg = dict(pick=pick, vs_WEALL=rel(pick, 'WE'), A_WE_equal_boxing_v5=same, advanced=bool(rel(pick, 'WE') <= -0.010 and same))
            cfg_path.write_text(json.dumps(cfg, indent=1))
        else: cfg = json.loads(cfg_path.read_text())
        res['config'] = cfg; k = cfg['pick']; c = 'RR' + k[2:]
        res['tests'] = dict(H9a_pick_vs_WEALL=diff(k, 'WE'), H9b_pick_vs_random=diff(k, c), pick_vs_A=diff(k, 'A'))
        ps = sorted([(t, res['tests'][t]['p_one_sided']) for t in ('H9a_pick_vs_WEALL', 'H9b_pick_vs_random')], key=lambda x: x[1])
        holm = {ps[0][0]: ps[0][1] <= 0.025 / 2}; holm[ps[1][0]] = holm[ps[0][0]] and ps[1][1] <= 0.025
        res['pass_holm'] = holm
    (out / 'report_a9.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=['run', 'analyze', 'select', 'judge', 'a6', 'a7', 'a8', 'a9']); ap.add_argument('--game', required=True)
    a = ap.parse_args()
    {'run': lambda: run(a.game, torch.device('cuda')), 'analyze': lambda: analyze(a.game), 'select': lambda: select(a.game), 'judge': lambda: judge(a.game), 'a6': lambda: a6(a.game), 'a7': lambda: a7(a.game), 'a8': lambda: a8(a.game), 'a9': lambda: a9(a.game)}[a.phase]()
