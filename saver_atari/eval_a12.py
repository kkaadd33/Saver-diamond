"""Amendment A12 (PLAN.md): cut the imagined lambda-return at the first flagged step. Derived from eval_a11.py, same windows and rollout.
Phases: run --game G (GPU) -> out/<game><OUTSUB>/run<p>.npz; a12 --game G (CPU) -> report_a12.json. DEV writes out/qbert_a12dev/a12_config.json."""
import argparse, json, os, random, time
import numpy as np, torch
from torch.distributions.categorical import Categorical
import eval_saver as es
from eval_saver import BUDGET, CANDS, EPS, H, L, NEP, OUT, OUTSUB, ROOT, SNAPS, hboot, load_agent, make_env, soup, windows

GAMMA, LAM, DEV_DIR, REPAIRS = 0.985, 0.95, 'qbert_a12dev', ('CUT10', 'CUT30')


@torch.no_grad()
def collect(agent, env, device, n_ep, seed):
    """es.collect plus the real reward sign of every step."""
    random.seed(seed); torch.manual_seed(seed)
    ac, eps = agent.actor_critic, []
    obs, _ = env.reset(seed=[seed])
    for _ in range(n_ep):
        hx = torch.zeros(1, ac.lstm_dim, device=device); cx = torch.zeros_like(hx)
        frames, acts, rews = [obs[0]], [], []
        while True:
            logits, _, (hx, cx) = ac.predict_act_value(obs, (hx, cx))
            a = Categorical(logits=logits).sample()
            if random.random() < EPS: a = torch.randint(env.num_actions, (1,), device=device)
            obs, rew, end, trunc, info = env.step(a)
            acts.append(int(a)); rews.append(float(torch.sign(rew[0])))
            if bool(end.any() or trunc.any()):
                frames.append(info['final_observation'][0]); break
            frames.append(obs[0])
        f = torch.stack(frames).add(1).div(2).mul(255).round().clamp(0, 255).byte().cpu().numpy()
        eps.append((f, np.array(acts, np.int64), np.array(rews, np.float32)))
    return eps


def mean_reward(logits): p = logits.softmax(-1); return p[..., 2] - p[..., 0]


@torch.no_grad()
def rollout(dens, rm, ctx, acts, noise, sigmas):
    """es.rollout plus the reward head. Returns frames [B,H,...] and dict of [B,H]: r, z, h, d, m."""
    B = ctx.size(0); obs = ctx.clone(); preds, out = [], {k: [] for k in ('r', 'z', 'h', 'd', 'm', 'pm', 'pp')}
    *_, hc = rm.predict_rew_end(ctx[:, :-1], acts[:, :L - 1], ctx[:, 1:])
    for k in range(H):
        a = acts[:, k:k + L]; prev = obs.reshape(B, L * 3, *obs.shape[-2:]); x = noise[:, k]; Ds = []
        for sig, nsig in zip(sigmas[:-1], sigmas[1:]):
            den = torch.stack([d.denoise(x, sig, prev, a) for d in dens]).mean(0)
            Ds.append(den); x = x + (x - den) / sig * (nsig - sig)
        last, act = obs[:, -1:], a[:, -1:]
        rough, *_ = rm.predict_rew_end(last, act, Ds[0][:, None], hc)
        fin, _, hc = rm.predict_rew_end(last, act, x[:, None], hc)   # only the finished frame moves the head's memory
        r = mean_reward(fin)[:, 0]; p = fin.softmax(-1)[:, 0]
        out['pm'].append(p[:, 0]); out['pp'].append(p[:, 2]); out['r'].append(r); out['d'].append((mean_reward(rough)[:, 0] - r).abs())
        out['h'].append(-(p * p.clamp_min(1e-9).log()).sum(-1)); out['z'].append(((Ds[1] - Ds[0]) ** 2).mean((1, 2, 3)))
        out['m'].append(((x - obs[:, -1]) ** 2).mean((1, 2, 3)))
        preds.append(x); obs = torch.cat([obs[:, 1:], x[:, None]], 1)
    return torch.stack(preds, 1), {k: torch.stack(v, 1) for k, v in out.items()}


@torch.no_grad()
def values(ac, ctx, fr):
    """Critic along a window: burnt in on the real context, then fed fr. Returns V [B, H + 1]."""
    hx = torch.zeros(ctx.size(0), ac.lstm_dim, device=ctx.device); cx = torch.zeros_like(hx)
    for t in range(L): _, v, (hx, cx) = ac.predict_act_value(ctx[:, t], (hx, cx))
    vs = [v]
    for k in range(H):
        _, v, (hx, cx) = ac.predict_act_value(fr[:, k].float(), (hx, cx)); vs.append(v)
    return torch.stack(vs, 1)


def run(game, device):
    import lpips
    from models.diffusion.diffusion_sampler import build_sigmas
    out = OUT / (game.lower() + OUTSUB); out.mkdir(parents=True, exist_ok=True)
    runs = [ROOT / f'runs/{game.lower()}_seed{p}' for p in range(5)]
    assert all((r / '.run_is_over').exists() for r in runs), 'not all 5 runs are over'
    lp = lpips.LPIPS(net='alex', verbose=False).to(device).eval()
    env0 = make_env(runs[0], device); NA = int(env0.num_actions); env0.close()
    s3, s6 = build_sigmas(3, 2e-3, 5.0, 7, device), build_sigmas(6, 2e-3, 5.0, 7, device)
    for p, r in enumerate(runs):
        f = out / f'run{p}.npz'
        if f.exists(): print('skip', f); continue
        t0 = time.time(); seed = int(os.environ['SEED0']) + 1000 * p
        agent, env = load_agent(r, 1000, device, NA), make_env(r, device)
        agent.load(r / 'checkpoints/agent_versions/agent_epoch_01000.pt', load_denoiser=False, load_actor_critic=False)
        rm = agent.rew_end_model.eval()
        eps = collect(agent, env, device, NEP, seed); env.close()
        fr, ac, ep, ts = windows([e[:2] for e in eps], seed)
        rt = np.stack([eps[e][2][t + L - 1:t + L - 1 + H] for e, t in zip(ep, ts)])
        truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1)
        acts = torch.tensor(ac, device=device); ctx, tgt = truth[:, :L], truth[:, L:]
        noise = torch.randn(len(fr), H, 3, 64, 64, generator=torch.Generator().manual_seed(seed)).to(device)
        own = {e: load_agent(r, e, device, NA).denoiser for e in CANDS}
        we = soup([own[e] for e in CANDS], [0.8 ** ((1000 - e) / 5) for e in CANDS])
        arms = dict(A=([own[1000]], s3), WE=([we], s3))
        res = dict(arms=np.array(list(arms)), u=np.random.default_rng(seed).random((len(fr), H)), r_true=rt, episode=ep, t0=ts, n_ep=np.array(len(eps)))
        with torch.no_grad():
            real = []
            for b in range(0, len(fr), 50):
                c, u, y = ctx[b:b + 50], acts[b:b + 50], tgt[b:b + 50]
                *_, hc = rm.predict_rew_end(c[:, :-1], u[:, :L - 1], c[:, 1:])
                lg, *_ = rm.predict_rew_end(torch.cat([c[:, -1:], y[:, :-1]], 1), u[:, L - 1:L - 1 + H], y, hc)
                real.append(mean_reward(lg))
            res['r_real'] = torch.cat(real).cpu().numpy()
        res['V_real'] = torch.cat([values(agent.actor_critic, ctx[b:b + 50], tgt[b:b + 50]) for b in range(0, len(fr), 50)]).cpu().numpy()
        for arm, (dens, sg) in arms.items():
            P, O = [], []
            for b in range(0, len(fr), 50):
                pr, o = rollout(dens, rm, ctx[b:b + 50], acts[b:b + 50], noise[b:b + 50], sg); P.append(pr); O.append(o)
            pred = torch.cat(P)
            res[f'V_{arm}'] = torch.cat([values(agent.actor_critic, ctx[b:b + 50], pred[b:b + 50]) for b in range(0, len(fr), 50)]).cpu().numpy()
            for k in O[0]: res[f'{k}_{arm}'] = torch.cat([o[k] for o in O]).cpu().numpy()
            with torch.no_grad():
                pf, tf = pred.flatten(0, 1).float(), tgt.flatten(0, 1).float()
                res[f'lp_{arm}'] = torch.cat([lp(pf[i:i + 1000], tf[i:i + 1000]).flatten() for i in range(0, len(pf), 1000)]).view(len(fr), H).cpu().numpy()
        tmp = f.with_name(f'run{p}.part.npz'); np.savez_compressed(tmp, **res); os.replace(tmp, f)
        G = lambda x: (x * GAMMA ** np.arange(H)).sum(1); e = lambda a: float(np.abs(G(res[f'r_{a}']) - G(rt)).mean())
        print(f'run {p}: {len(fr)} windows, {len(eps)} episodes, {time.time() - t0:.0f}s, reward steps {float((rt != 0).mean()):.3f}, E real {e("real"):.4f}, ' +
              ', '.join(f'{a} {e(a):.4f}' for a in arms), flush=True)


def ret(r, V, cut=None):
    """lambda-return from step 0. r [N, H], V [N, H + 1]. cut [N]: step where the return stops and trusts V (H = never)."""
    G = V[:, H].copy()
    for k in reversed(range(H)):
        G = r[:, k] + GAMMA * ((1 - LAM) * V[:, k + 1] + LAM * G)
        if cut is not None: G = np.where(cut == k, V[:, k], G)
    return G


def a12(game, draws=4000):
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    R, steps = {}, {}
    for p, z in enumerate(Z):
        T = ret(z['r_true'], z['V_real']); r = dict(p=np.full(len(T), p), cl=p * 1000 + z['episode'], E_real=np.abs(ret(z['r_real'], z['V_real']) - T))
        for b in ('A', 'WE'):
            pm, pp, h, u, V = z[f'pm_{b}'], z[f'pp_{b}'], z[f'h_{b}'], z['u'], z[f'V_{b}']
            s = np.where(u < pm, -1., np.where(u > 1 - pp, 1., 0.)); r[f'E_S_{b}'] = np.abs(ret(s, V) - T); r[f'E_V0_{b}'] = np.abs(V[:, 0] - T)
            for tag, q in (('10', .1), ('30', .3)):
                f = h >= np.quantile(h, 1 - q); cut = np.where(f.any(1), f.argmax(1), H)
                r[f'E_CUT{tag}_{b}'] = np.abs(ret(s, V, cut) - T)
                r[f'E_RND{tag}_{b}'] = np.abs(ret(s, V, np.random.default_rng(20261105 + p).permutation(cut)) - T)
                if b == 'A': steps.setdefault(tag, []).append(float(cut.mean()))
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; all_ix = np.arange(len(R['p']))
    boots = hboot(R['p'], R['cl'], draws, 20261105)
    def rel(a, b):
        f = lambda ix: float(R[a][ix].sum() / R[b][ix].sum() - 1); v = np.array([f(ix) for ix in boots])
        return dict(value=f(all_ix), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()))
    names = ('S', 'CUT10', 'CUT30', 'RND10', 'RND30', 'V0')
    res = dict(game=game, plan='saver_atari/PLAN.md A12', windows=len(all_ix), H=H, gamma=GAMMA, lam=LAM, mean_E_real=float(R['E_real'].mean()),
               mean_E={b: {a: float(R[f'E_{a}_{b}'].mean()) for a in names} for b in ('A', 'WE')}, mean_cut_step={k: float(np.mean(v)) for k, v in steps.items()},
               per_run_E_A={a: [float(R[f'E_{a}_A'][R['p'] == p].mean()) for p in range(5)] for a in names})
    cfg_path = out / 'a12_config.json' if es.SMOKE else OUT / DEV_DIR / 'a12_config.json'
    if out.name == DEV_DIR or es.SMOKE:
        pick = min(REPAIRS, key=lambda a: res['mean_E']['A'][a]); vs, vr = rel(f'E_{pick}_A', 'E_S_A'), rel(f'E_{pick}_A', f'E_RND{pick[3:]}_A')
        sane = res['mean_E_real'] < res['mean_E']['A']['S']
        cfg = dict(pick=pick, vs_S=vs, vs_RND=vr, sanity=bool(sane), advance=bool(sane and vs['value'] <= -.01 and vr['value'] <= -.02))
        cfg_path.write_text(json.dumps(cfg, indent=1))
    else: cfg = json.loads(cfg_path.read_text())
    k = cfg['pick']; res['config'] = cfg
    res['tests'] = dict(H12a=rel(f'E_{k}_A', 'E_S_A'), H12b=rel(f'E_{k}_A', f'E_RND{k[3:]}_A'))
    t = sorted(res['tests'], key=lambda n: res['tests'][n]['p_one_sided']); ok = res['tests'][t[0]]['p_one_sided'] <= .025 / 2
    res['pass_holm'] = {t[0]: ok, t[1]: ok and res['tests'][t[1]]['p_one_sided'] <= .025}
    res['reported'] = dict(V0_vs_S=rel('E_V0_A', 'E_S_A'), pick_vs_V0=rel(f'E_{k}_A', 'E_V0_A'), WE_pick_vs_S=rel(f'E_{k}_WE', 'E_S_WE'), WE_S_vs_A_S=rel('E_S_WE', 'E_S_A'))
    (out / 'report_a12.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=['run', 'a12']); ap.add_argument('--game', required=True); a = ap.parse_args()
    run(a.game, torch.device('cuda')) if a.phase == 'run' else a12(a.game)
