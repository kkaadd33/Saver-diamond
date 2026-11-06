"""Amendment A10 (PLAN.md): do free checks find imagined reward error, and does repair lower it?
Phases: run --game G (GPU) -> out/<game><OUTSUB>/run<p>.npz; a10 --game G (CPU) -> report_a10.json. DEV writes out/qbert_a10dev/a10_config.json."""
import argparse, json, os, random, time
import numpy as np, torch
from torch.distributions.categorical import Categorical
import eval_saver as es
from eval_saver import BUDGET, CANDS, EPS, H, L, NEP, OUT, OUTSUB, ROOT, SNAPS, hboot, load_agent, make_env, soup, windows

GAMMA, DEV_DIR, CHECKS = 0.985, 'qbert_a10dev', ('z', 'h', 'd')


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
    B = ctx.size(0); obs = ctx.clone(); preds, out = [], {k: [] for k in 'rzhdm'}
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
        out['r'].append(r); out['d'].append((mean_reward(rough)[:, 0] - r).abs())
        out['h'].append(-(p * p.clamp_min(1e-9).log()).sum(-1)); out['z'].append(((Ds[1] - Ds[0]) ** 2).mean((1, 2, 3)))
        out['m'].append(((x - obs[:, -1]) ** 2).mean((1, 2, 3)))
        preds.append(x); obs = torch.cat([obs[:, 1:], x[:, None]], 1)
    return torch.stack(preds, 1), {k: torch.stack(v, 1) for k, v in out.items()}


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
        arms = dict(A=([own[1000]], s3), WE=([we], s3), SNAPALL=([own[e] for e in SNAPS], s3), A6=([own[1000]], s6))
        res = dict(arms=np.array(list(arms)), r_true=rt, episode=ep, t0=ts, n_ep=np.array(len(eps)))
        with torch.no_grad():
            real = []
            for b in range(0, len(fr), 50):
                c, u, y = ctx[b:b + 50], acts[b:b + 50], tgt[b:b + 50]
                *_, hc = rm.predict_rew_end(c[:, :-1], u[:, :L - 1], c[:, 1:])
                lg, *_ = rm.predict_rew_end(torch.cat([c[:, -1:], y[:, :-1]], 1), u[:, L - 1:L - 1 + H], y, hc)
                real.append(mean_reward(lg))
            res['r_real'] = torch.cat(real).cpu().numpy()
        for arm, (dens, sg) in arms.items():
            P, O = [], []
            for b in range(0, len(fr), 50):
                pr, o = rollout(dens, rm, ctx[b:b + 50], acts[b:b + 50], noise[b:b + 50], sg); P.append(pr); O.append(o)
            pred = torch.cat(P)
            for k in O[0]: res[f'{k}_{arm}'] = torch.cat([o[k] for o in O]).cpu().numpy()
            with torch.no_grad():
                pf, tf = pred.flatten(0, 1).float(), tgt.flatten(0, 1).float()
                res[f'lp_{arm}'] = torch.cat([lp(pf[i:i + 1000], tf[i:i + 1000]).flatten() for i in range(0, len(pf), 1000)]).view(len(fr), H).cpu().numpy()
        tmp = f.with_name(f'run{p}.part.npz'); np.savez_compressed(tmp, **res); os.replace(tmp, f)
        G = lambda x: (x * GAMMA ** np.arange(H)).sum(1); e = lambda a: float(np.abs(G(res[f'r_{a}']) - G(rt)).mean())
        print(f'run {p}: {len(fr)} windows, {len(eps)} episodes, {time.time() - t0:.0f}s, reward steps {float((rt != 0).mean()):.3f}, E real {e("real"):.4f}, ' +
              ', '.join(f'{a} {e(a):.4f}' for a in arms), flush=True)


def a10(game, draws=4000):
    from scipy.stats import rankdata
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]
    score = lambda v: np.array([np.convolve(x, np.ones(3) / 3, mode='valid').max() for x in v])
    G = lambda x: (x * GAMMA ** np.arange(H)).sum(1)
    au = lambda y, x: float((rankdata(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (len(y) - y.sum())))
    R, tops = {}, {}
    for p, z in enumerate(Z):
        n = len(z['episode']); g = G(z['r_true']); r = dict(p=np.full(n, p), cl=p * 1000 + z['episode'], E_real=np.abs(G(z['r_real']) - g))
        for a in ('A', 'WE', 'SNAPALL', 'A6'): r[f'E_{a}'] = np.abs(G(z[f'r_{a}']) - g)
        for b in ('A', 'WE'):
            r[f'lab_{b}'] = r[f'E_{b}'] >= np.quantile(r[f'E_{b}'], 1 - BUDGET)
            for c in (*CHECKS, 'm'): r[f's_{c}_{b}'] = score(z[f'{c}_{b}'])
            r[f's_lp_{b}'] = z[f'lp_{b}'].mean(1)
            for c in CHECKS:
                s = r[f's_{c}_{b}']; top = s >= np.quantile(s, 1 - BUDGET)
                r[f'E_SV_{c}_{b}'] = np.where(top, r['E_SNAPALL'], r[f'E_{b}'])
        ev = z['r_true'] != 0; ev = ev | np.pad(ev, ((0, 0), (1, 0)))[:, :-1] | np.pad(ev, ((0, 0), (0, 1)))[:, 1:]
        err = np.abs(z['r_A'] - z['r_true']) * GAMMA ** np.arange(H)
        tops.setdefault('ev_cov', []).append(float(ev.mean())); tops.setdefault('ev_err', []).append(float(err[ev].sum() / err.sum()))
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; all_ix = np.arange(len(R['p']))
    R['E_RND_WE'] = (1 - BUDGET) * R['E_WE'] + BUDGET * R['E_SNAPALL']
    boots = hboot(R['p'], R['cl'], draws, 20261105)
    def auc(s, b, ix):
        v = []
        for p in range(5):
            i = ix[R['p'][ix] == p]; y = R[f'lab_{b}'][i]
            if 0 < y.sum() < len(y): v.append(au(y, R[f's_{s}_{b}'][i]))
        return float(np.mean(v))
    def est(fn, p):   # p(v) = bootstrap draws on the wrong side
        v = np.array([fn(ix) for ix in boots]); return dict(value=fn(all_ix), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float(p(v).mean()))
    rel = lambda a, b: est(lambda ix: float(R[a][ix].sum() / R[b][ix].sum() - 1), lambda v: v >= 0)
    res = dict(game=game, plan='saver_atari/PLAN.md A10', windows=len(all_ix), H=H, gamma=GAMMA,
               mean_E={a: float(R[f'E_{a}'].mean()) for a in ('real', 'A', 'WE', 'SNAPALL', 'A6')},
               auroc={b: {c: auc(c, b, all_ix) for c in (*CHECKS, 'm', 'lp')} for b in ('A', 'WE')},
               event=dict(coverage=float(np.mean(tops['ev_cov'])), share_of_error=float(np.mean(tops['ev_err']))),
               SV_vs_WE={c: rel(f'E_SV_{c}_WE', 'E_WE')['value'] for c in CHECKS}, SV_vs_RND={c: rel(f'E_SV_{c}_WE', 'E_RND_WE')['value'] for c in CHECKS})
    for a in ('SNAPALL', 'A6', 'A'): res[f'{a}_vs_WE'] = rel(f'E_{a}', 'E_WE')
    cfg_path = out / 'a10_config.json' if es.SMOKE else OUT / DEV_DIR / 'a10_config.json'
    if out.name == DEV_DIR or es.SMOKE:
        pick = max(CHECKS, key=lambda c: res['auroc']['WE'][c])
        ca, cm = est(lambda ix: auc(pick, 'WE', ix), lambda v: v <= .5), est(lambda ix: auc(pick, 'WE', ix) - auc('m', 'WE', ix), lambda v: v <= 0)
        sane = res['mean_E']['real'] < res['mean_E']['A']
        cfg = dict(pick=pick, auroc=ca, vs_motion=cm, SV_vs_WE=res['SV_vs_WE'][pick], SV_vs_RND=res['SV_vs_RND'][pick], sanity=bool(sane),
                   advance_check=bool(sane and ca['ci95'][0] > .5 and cm['value'] >= .02 and cm['ci95'][0] > 0),
                   advance_repair=bool(sane and res['SV_vs_WE'][pick] <= -.01 and res['SV_vs_RND'][pick] <= -.02))
        cfg_path.write_text(json.dumps(cfg, indent=1))
    else: cfg = json.loads(cfg_path.read_text())
    res['config'] = cfg; k = cfg['pick']; res['tests'] = {}
    def holm(a, b):
        t = sorted([(n, res['tests'][n]['p_one_sided']) for n in (a, b)], key=lambda x: x[1]); ok = t[0][1] <= .025 / 2
        return {t[0][0]: ok, t[1][0]: ok and t[1][1] <= .025}
    res['pass_holm'] = {}
    if cfg['advance_check']:
        res['tests'].update(H10a=est(lambda ix: auc(k, 'WE', ix), lambda v: v <= .5), H10b=est(lambda ix: auc(k, 'WE', ix) - auc('m', 'WE', ix), lambda v: v <= 0))
        res['pass_holm'].update(holm('H10a', 'H10b'))
    if cfg['advance_repair']:
        res['tests'].update(H10c=rel(f'E_SV_{k}_WE', 'E_WE'), H10d=rel(f'E_SV_{k}_WE', 'E_RND_WE')); res['pass_holm'].update(holm('H10c', 'H10d'))
    (out / 'report_a10.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=['run', 'a10']); ap.add_argument('--game', required=True); a = ap.parse_args()
    run(a.game, torch.device('cuda')) if a.phase == 'run' else a10(a.game)
