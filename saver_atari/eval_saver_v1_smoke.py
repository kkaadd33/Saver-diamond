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
H, L, BUDGET, EPS = 15, 4, 0.30, 0.01
NW, NEP = (20, 2) if SMOKE else (200, 20)
ARMS = ['A', 'ALL', 'SNAPALL', 'A2', 'ALL2']                      # A2/ALL2: with M2 anchoring (secondary)
SNAPS = (960, 980, 1000)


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


@torch.no_grad()
def rollout(dens, ctx, acts, noise, sigmas, anchor=None):
    """ctx [B,L,3,64,64] in [-1,1]; acts [B,L+H-1]; noise [B,H,3,64,64]. Returns preds [B,H,...], z [B,H]."""
    B = ctx.size(0); obs = ctx.clone(); preds, z = [], []
    for k in range(H):
        a = acts[:, k:k + L]; prev = obs.reshape(B, L * 3, *obs.shape[-2:]); x = noise[:, k]; Ds = []
        for sig, nsig in zip(sigmas[:-1], sigmas[1:]):
            den = torch.stack([d.denoise(x, sig, prev, a) for d in dens]).mean(0)
            Ds.append(den); x = x + (x - den) / sig * (nsig - sig)
        z.append(((Ds[1] - Ds[0]) ** 2).mean((1, 2, 3)))
        if anchor is not None:
            keep = (x - anchor).abs().amax(1, keepdim=True) <= 24 / 255   # 12/255 in [0,1] units
            x = torch.where(keep, anchor, x)
        preds.append(x); obs = torch.cat([obs[:, 1:], x[:, None]], 1)
    return torch.stack(preds, 1), torch.stack(z, 1)


def run(game, device):
    import lpips
    from models.diffusion.diffusion_sampler import build_sigmas
    out = OUT / game.lower(); out.mkdir(parents=True, exist_ok=True)
    runs = [ROOT / f'runs/{game.lower()}_seed{p}' for p in range(5)]
    assert all((r / '.run_is_over').exists() for r in runs), 'not all 5 runs are over'
    lp = lpips.LPIPS(net='alex', verbose=False).to(device).eval()
    env0 = make_env(runs[0], device); NA = int(env0.num_actions); env0.close()
    finals = [load_agent(r, 1000, device, NA).denoiser for r in runs]
    sigmas = build_sigmas(3, 2e-3, 5.0, 7, device)
    for p, r in enumerate(runs):
        f = out / f'run{p}.npz'
        if f.exists(): print('skip', f); continue
        t0 = time.time(); seed = 20261025 + 1000 * p
        agent, env = load_agent(r, 1000, device, NA), make_env(r, device)
        eps = collect(agent, env, device, NEP, seed); env.close()
        fr, ac, ep, ts = windows(eps, seed)
        truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1)       # [B, L+H, 3, 64, 64]
        acts = torch.tensor(ac, device=device); ctx = truth[:, :L]; tgt = truth[:, L:]
        g = torch.Generator().manual_seed(seed); noise = torch.randn(len(fr), H, 3, 64, 64, generator=g).to(device)
        snaps = [load_agent(r, e, device, NA).denoiser for e in SNAPS]
        others = [finals[(p + k) % 5] for k in (1, 2, 3)]
        sets = dict(A=([finals[p]], None), ALL=(others, None), SNAPALL=(snaps, None), A2=([finals[p]], ctx[:, -1]), ALL2=(others, ctx[:, -1]))
        LP, PS, Z, EX = [], [], {}, {}
        for arm in ARMS:
            dens, anc = sets[arm]; preds, z = [], []
            for b in range(0, len(fr), 50):
                pr, zz = rollout(dens, ctx[b:b + 50], acts[b:b + 50], noise[b:b + 50], sigmas, None if anc is None else anc[b:b + 50])
                preds.append(pr); z.append(zz)
            pred = torch.cat(preds); Z[arm] = torch.cat(z).cpu().numpy()
            with torch.no_grad():
                pf, tf = pred.flatten(0, 1).float(), tgt.flatten(0, 1).float()
                d = torch.cat([lp(pf[i:i + 1000], tf[i:i + 1000]).flatten() for i in range(0, len(pf), 1000)]).view(len(fr), H).cpu().numpy()
            mse = ((pred.add(1).div(2) - tgt.add(1).div(2)) ** 2).mean((2, 3, 4)).clamp_min(1e-10)
            LP.append(d); PS.append((10 * torch.log10(1 / mse)).cpu().numpy())
            if arm in ('A', 'ALL'): EX[arm] = pred[:16].add(1).div(2).mul(255).round().byte().cpu().numpy()
        np.savez_compressed(f, arms=np.array(ARMS), lpips=np.stack(LP, 1), psnr=np.stack(PS, 1), z_A=Z['A'], z_A2=Z['A2'],
                            episode=ep, t0=ts, ep_len=np.array([len(a) for _, a in eps]), ex_truth=fr[:16], ex_A=EX['A'], ex_ALL=EX['ALL'])
        print(f'run {p}: {len(fr)} windows from {len(eps)} episodes, {time.time() - t0:.0f}s, LPIPS ' +
              ', '.join(f'{a} {LP[i].mean():.4f}' for i, a in enumerate(ARMS)), flush=True)


def analyze(game, draws=10000):
    from scipy.stats import rankdata
    out = OUT / game.lower(); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    arms = list(Z[0]['arms']); col = {a: i for i, a in enumerate(arms)}
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    def wscore(z): return np.convolve(z, np.ones(3) / 3, mode='valid').max()
    rows = []
    for p, z in enumerate(Z):
        lpw = z['lpips'].mean(2); s = np.array([wscore(v) for v in z['z_A']]); s2 = np.array([wscore(v) for v in z['z_A2']])
        flag = s >= np.quantile(s, 1 - BUDGET); flag2 = s2 >= np.quantile(s2, 1 - BUDGET)
        A, ALL, SNAP, A2, ALL2 = (lpw[:, col[a]] for a in ('A', 'ALL', 'SNAPALL', 'A2', 'ALL2'))
        lab = A >= np.quantile(A, 1 - BUDGET)
        for i in range(len(A)):
            rows.append(dict(p=p, cl=p * 1000 + int(z['episode'][i]), s=s[i], lab=lab[i], A=A[i], ALL=ALL[i], SV=ALL[i] if flag[i] else A[i],
                             RND=(1 - BUDGET) * A[i] + BUDGET * ALL[i], SNAPSV=SNAP[i] if flag[i] else A[i], A2=A2[i], SV2=ALL2[i] if flag2[i] else A2[i]))
    R = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    cl = R['cl']; u = np.unique(cl); idx = [np.flatnonzero(cl == c) for c in u]; rng = np.random.default_rng(20261025)
    boots = [np.concatenate([idx[j] for j in rng.integers(0, len(u), len(u))]) for _ in range(draws)]
    def auc(i): return float(np.mean([au(R['lab'][i][R['p'][i] == p], R['s'][i][R['p'][i] == p]) for p in range(5)]))
    def rel(a, b): return lambda i: float(R[a][i].sum() / R[b][i].sum() - 1)
    def est(fn):
        v = np.array([fn(i) for i in boots]); return dict(value=fn(np.arange(len(cl))), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))])
    res = dict(game=game, windows=len(cl), clusters=len(u), plan='saver_atari/PLAN.md',
               mean_lpips={k: float(R[k].mean()) for k in ('A', 'RND', 'SV', 'ALL', 'SNAPSV', 'A2', 'SV2')},
               D_auroc=est(auc), C1_SV_vs_A=est(rel('SV', 'A')), C2_SV_vs_RND=est(rel('SV', 'RND')),
               ALL_vs_A=est(rel('ALL', 'A')), SNAPSV_vs_A=est(rel('SNAPSV', 'A')), SV2_vs_A=est(rel('SV2', 'A')), A2_vs_A=est(rel('A2', 'A')))
    res['pass'] = dict(D=res['D_auroc']['ci95'][0] > 0.5, C1=res['C1_SV_vs_A']['ci95'][1] < 0, C2=res['C2_SV_vs_RND']['ci95'][1] < 0)
    (out / 'report.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=['run', 'analyze']); ap.add_argument('--game', required=True)
    a = ap.parse_args()
    run(a.game, torch.device('cuda')) if a.phase == 'run' else analyze(a.game)
