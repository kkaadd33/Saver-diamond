"""A15 (saver_atari/A15_DRAFT.md until filed in PLAN.md): offline screen of three repairs on the agent's unit. Report-only for agent runs.
Unit as eval_a13: per imagined step the top K=10 of 32 frames in the batch are flagged and remade; the repaired frame stays in the context.
  SC3  flag by z (M1). Remake 3 samples, each from new noise, with the current denoiser only (A15.1, cost-matched to SAVER); keep the medoid
       (least summed pixel L2 distance to the other two).
  BZ3  the same 3 samples; keep the one with the lowest z, from the current denoiser's own estimates inside its sampling loop.
  HWE  flag by h, the reward head's entropy on the plain frame (the head's memory is not moved by this read); remake from the same
       noise with WE (soup over CANDS, w 0.8^((1000-e)/5), as eval_a12).
Comparators: A, WE, FL10, RND10, WE_RND10 exactly as eval_a13, plus RND10_WE (random flags, WE repair, base A: HWE's matched
random control, reported only). Shared by all arms: windows, batches, base noise, random flags ur, reward draws u; SC3 and BZ3 share
their 3 new noises. Denoiser calls per frame: CALLS below (3 Euler steps per frame).
Phases: run --game G (GPU) -> out/<game><OUTSUB>/run<p>.npz; a15 --game G (CPU) -> report_a15.json. Qbert DEV writes out/qbert_a15dev/a15_config.json.
Reused: eval_saver step, windows, hboot, load_agent, make_env, soup; eval_a12 collect, mean_reward, values, ret; eval_a13 BATCH, K, REP, LIMIT, err."""
import argparse, json, os, time
import numpy as np, torch
import eval_saver as es
from eval_saver import BUDGET, CANDS, H, L, NEP, OUT, OUTSUB, ROOT, hboot, load_agent, make_env, soup, step, windows
from eval_a12 import GAMMA, LAM, collect, mean_reward, ret, values
from eval_a13 import BATCH, K, LIMIT, REP, err   # importing eval_a13 also sets the smoke window count to 2 batches

DEV_DIR, IDEAS, NS = 'qbert_a15dev', ('SC3', 'BZ3', 'HWE'), 3   # NS: new-noise samples per flagged frame (SC3, BZ3)
ARMS = {'A': ('A', None, None), 'WE': ('WE', None, None), 'FL10': ('A', 'z', 'rep'), 'RND10': ('A', 'ur', 'rep'), 'WE_RND10': ('WE', 'ur', 'rep'),
        'RND10_WE': ('A', 'ur', 'we'), 'SC3': ('A', 'z', 'sc3'), 'BZ3': ('A', 'z', 'bz3'), 'HWE': ('A', 'h', 'we')}   # arm: (base, flag, repair)
COST = {None: 0, 'rep': len(REP), 'we': 1, 'sc3': NS, 'bz3': NS}   # denoiser calls per Euler step for one remade frame
CALLS = {a: 3 * (1 + K / BATCH * COST[f]) for a, (_, _, f) in ARMS.items()}   # A, WE 3; FL10, RND10, WE_RND10 5.81; RND10_WE, HWE 3.94; SC3, BZ3 11.44


def head(logits):
    """Reward-head probabilities [B,3] of one step and their entropy h [B]."""
    p = logits.softmax(-1)[:, 0]; return p, -(p * p.clamp_min(1e-9).log()).sum(-1)


@torch.no_grad()
def rollout(base, flag, fix, dens, rm, ctx, acts, noise, noise2, ur, sigmas):
    """eval_a13.rollout with the A15 repairs. flag None, 'z', 'ur' or 'h' picks the K frames; fix 'rep', 'we', 'sc3' or 'bz3' remakes them.
    dens: {'rep': REP denoisers, 'we': [WE]}. noise2 [B,H,NS,3,64,64]. Returns frames [B,H,...] and dict of [B,H]: z (base frame's), h, pm, pp after the repair."""
    B = ctx.size(0); obs = ctx.clone(); preds, out = [], {k: [] for k in ('z', 'h', 'pm', 'pp')}
    *_, hc = rm.predict_rew_end(ctx[:, :-1], acts[:, :L - 1], ctx[:, 1:])
    for k in range(H):
        a = acts[:, k:k + L]; prev = obs.reshape(B, L * 3, *obs.shape[-2:])
        x, z, _ = step([base], noise[:, k], prev, a, sigmas)
        if flag:
            s = z if flag == 'z' else ur[:, k] if flag == 'ur' else head(rm.predict_rew_end(obs[:, -1:], a[:, -1:], x[:, None], hc)[0])[1]   # h: returned memory dropped
            i = s.topk(K).indices
            if fix in ('sc3', 'bz3'):   # the NS samples of all K frames in one call, sample-major
                xs, zs, _ = step(dens['cur'], noise2[i, k].transpose(0, 1).flatten(0, 1), prev[i].repeat(NS, 1, 1, 1), a[i].repeat(NS, 1), sigmas)
                xs, zs = xs.view(NS, K, *x.shape[1:]), zs.view(NS, K)
                j = zs.argmin(0) if fix == 'bz3' else (xs[:, None] - xs[None]).flatten(3).norm(dim=-1).sum(1).argmin(0)   # [K]
                x[i] = xs[j, torch.arange(K, device=x.device)]
            else:
                x[i] = step(dens[fix], noise[i, k], prev[i], a[i], sigmas)[0]
        fin, _, hc = rm.predict_rew_end(obs[:, -1:], a[:, -1:], x[:, None], hc)   # after the repair: the head reads the frame the context keeps
        p, h = head(fin)
        out['z'].append(z); out['pm'].append(p[:, 0]); out['pp'].append(p[:, 2]); out['h'].append(h)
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
    s3 = build_sigmas(3, 2e-3, 5.0, 7, device)
    for p, r in enumerate(runs):
        f = out / f'run{p}.npz'
        if f.exists(): print('skip', f); continue
        t0 = time.time(); seed = int(os.environ['SEED0']) + 1000 * p
        agent, env = load_agent(r, 1000, device, NA), make_env(r, device)
        agent.load(r / 'checkpoints/agent_versions/agent_epoch_01000.pt', load_denoiser=False, load_actor_critic=False)
        rm = agent.rew_end_model.eval()
        eps = collect(agent, env, device, NEP, seed); env.close()
        fr, ac, ep, ts = windows([e[:2] for e in eps], seed)
        n = len(fr) // BATCH * BATCH; assert n, f'{len(fr)} windows cannot fill a batch of {BATCH}'
        rng = np.random.default_rng([seed, 13]); o = rng.permutation(len(fr))[:n]   # as eval_a13: the agent's batches are mixed
        fr, ac, ep, ts = fr[o], ac[o], ep[o], ts[o]
        rt = np.stack([eps[e][2][t + L - 1:t + L - 1 + H] for e, t in zip(ep, ts)])
        truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1)
        acts = torch.tensor(ac, device=device); ctx, tgt = truth[:, :L], truth[:, L:]
        g = torch.Generator().manual_seed(seed)   # first draw = eval_a13's noise for the same seed; noise2 continues the stream
        noise = torch.randn(n, H, 3, 64, 64, generator=g).to(device); noise2 = torch.randn(n, H, NS, 3, 64, 64, generator=g)   # noise2 on CPU, ~1.4 GB
        u, ur = rng.random((n, H)), torch.tensor(rng.random((n, H)), device=device)
        own = {e: agent.denoiser if e == 1000 else load_agent(r, e, device, NA).denoiser for e in CANDS}
        dens = dict(rep=[own[e] for e in REP], cur=[own[1000]], we=[soup([own[e] for e in CANDS], [0.8 ** ((1000 - e) / 5) for e in CANDS])])
        bases = dict(A=own[1000], WE=dens['we'][0])
        res = dict(arms=np.array(list(ARMS)), calls=np.array([CALLS[a] for a in ARMS]), u=u, r_true=rt, episode=ep, t0=ts, n_ep=np.array(len(eps)))
        batches = [slice(b, b + BATCH) for b in range(0, n, BATCH)]
        with torch.no_grad():
            real = []
            for b in batches:
                c, v, y = ctx[b], acts[b], tgt[b]
                *_, hc = rm.predict_rew_end(c[:, :-1], v[:, :L - 1], c[:, 1:])
                lg, *_ = rm.predict_rew_end(torch.cat([c[:, -1:], y[:, :-1]], 1), v[:, L - 1:L - 1 + H], y, hc)
                real.append(mean_reward(lg))
            res['r_real'] = torch.cat(real).cpu().numpy()
        res['V_real'] = torch.cat([values(agent.actor_critic, ctx[b], tgt[b]) for b in batches]).cpu().numpy()
        for arm, (base, flag, fix) in ARMS.items():
            P, O = [], []
            for b in batches:
                n2 = noise2[b].to(device) if fix in ('sc3', 'bz3') else None
                pr, o = rollout(bases[base], flag, fix, dens, rm, ctx[b], acts[b], noise[b], n2, ur[b], s3); P.append(pr); O.append(o)
            pred = torch.cat(P)
            res[f'V_{arm}'] = torch.cat([values(agent.actor_critic, ctx[b], pred[b]) for b in batches]).cpu().numpy()
            for k in O[0]: res[f'{k}_{arm}'] = torch.cat([o[k] for o in O]).cpu().numpy()
            with torch.no_grad():
                pf, tf = pred.flatten(0, 1).float(), tgt.flatten(0, 1).float()
                res[f'lp_{arm}'] = torch.cat([lp(pf[i:i + 1000], tf[i:i + 1000]).flatten() for i in range(0, len(pf), 1000)]).view(n, H).cpu().numpy()
        tmp = f.with_name(f'run{p}.part.npz'); np.savez_compressed(tmp, **res); os.replace(tmp, f)
        T = ret(rt, res['V_real'])
        print(f'run {p}: {n} windows, {len(eps)} episodes, {time.time() - t0:.0f}s, reward steps {float((rt != 0).mean()):.3f}, ' +
              ', '.join(f'{a} LPIPS {res[f"lp_{a}"].mean():.4f} E {err(res, a, T).mean():.4f}' for a in ARMS), flush=True)


def a15(game, draws=4000):
    from scipy.stats import rankdata
    G = lambda x: (x * GAMMA ** np.arange(H)).sum(1)
    score = lambda v: np.array([np.convolve(x, np.ones(3) / 3, mode='valid').max() for x in v])
    def au(y, x):
        n = y.sum(); return float((rankdata(x)[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))) if 0 < n < len(y) else np.nan
    out = OUT / (game.lower() + OUTSUB); Z = [np.load(out / f'run{p}.npz') for p in range(5)]; R = {}
    for p, z in enumerate(Z):   # as eval_a13.a13
        T = ret(z['r_true'], z['V_real']); r = dict(p=np.full(len(T), p), cl=p * 1000 + z['episode'], E_real=np.abs(ret(z['r_real'], z['V_real']) - T))
        for a in ARMS: r[f'LP_{a}'] = z[f'lp_{a}'].mean(1); r[f'E_{a}'] = err(z, a, T)
        r['ev'] = (z['r_true'] != 0).any(1); g = G(z['r_true'])
        for b in ('A', 'WE'):
            e = np.abs(G(z[f'pp_{b}'] - z[f'pm_{b}']) - g); r[f'lab_{b}'] = e >= np.quantile(e, 1 - BUDGET)
            for c in 'hz': r[f's_{c}_{b}'] = score(z[f'{c}_{b}'])
        for k, v in r.items(): R.setdefault(k, []).append(v)
    R = {k: np.concatenate(v) for k, v in R.items()}; all_ix = np.arange(len(R['p']))
    boots = hboot(R['p'], R['cl'], draws, 20261108)
    def rel(a, b):
        f = lambda ix: float(R[a][ix].sum() / R[b][ix].sum() - 1); v = np.array([f(ix) for ix in boots])
        return dict(value=f(all_ix), ci95=[float(np.quantile(v, .025)), float(np.quantile(v, .975))], p_one_sided=float((v >= 0).mean()),
                    per_run=[f(np.flatnonzero(R['p'] == p)) for p in range(5)])
    def event_auroc(c, b):
        per_run = lambda ix: [au(R[f'lab_{b}'][j], R[f's_{c}_{b}'][j]) for j in (ix[(R['p'][ix] == p) & R['ev'][ix]] for p in range(5))]
        v = np.array([np.nanmean(per_run(ix)) for ix in boots]); pr = per_run(all_ix)
        return dict(value=float(np.nanmean(pr)), ci95=[float(np.nanquantile(v, .025)), float(np.nanquantile(v, .975))], per_run=pr)
    mean_E = {a: float(R[f'E_{a}'].mean()) for a in ARMS}; mean_E_real = float(R['E_real'].mean())
    pairs = [(i, b) for i in IDEAS for b in ('WE', 'WE_RND10', 'FL10', 'A')] + [('HWE', 'RND10_WE'), ('FL10', 'A'), ('FL10', 'RND10'), ('WE', 'A')]
    res = dict(game=game, plan='saver_atari/A15_DRAFT.md (to be filed in PLAN.md)', role='report-only for agent runs', limit=LIMIT, seed0=os.environ.get('SEED0'),
               block=out.name, windows=len(all_ix), batch=BATCH, k=K, denoisers=REP, samples=NS, H=H, gamma=GAMMA, lam=LAM, calls_per_frame=CALLS,
               mean_lpips={a: float(R[f'LP_{a}'].mean()) for a in ARMS}, mean_E=mean_E, mean_E_real=mean_E_real,
               tests={f'{m}_{x}_vs_{y}': rel(f'{m}_{x}', f'{m}_{y}') for m in ('LP', 'E') for x, y in pairs},
               event_windows=float(R['ev'].mean()), event_auroc={b: dict(h=event_auroc('h', b), M1=event_auroc('z', b)) for b in ('A', 'WE')},
               sanity=dict(same_step0_z=bool(all(np.allclose(z[f'z_{b}'][:, 0], z[f'z_{a}'][:, 0]) for z in Z for a, (b, *_) in ARMS.items())), E_real_below_A=bool(mean_E_real < mean_E['A'])))
    ref = OUT / (game.lower() + '_a13')   # smoke reuses A13's smoke seed: the shared arms should repeat A13's frames
    if es.SMOKE and ref.exists():
        res['sanity']['lpips_matches_a13_smoke'] = {a: bool(all(np.allclose(np.load(ref / f'run{p}.npz')[f'lp_{a}'], z[f'lp_{a}'], atol=1e-4) for p, z in enumerate(Z)))
                                                    for a in ('A', 'FL10', 'RND10', 'WE', 'WE_RND10')}
    cfg_path = out / 'a15_config.json' if es.SMOKE else OUT / DEV_DIR / 'a15_config.json'
    if out.name == DEV_DIR or es.SMOKE:   # DEV pick: lowest mean E among ideas whose E change vs WE has 95% upper bound <= -1.0%
        vs = {i: res['tests'][f'E_{i}_vs_WE'] for i in IDEAS}; ok = [i for i in IDEAS if vs[i]['ci95'][1] <= -.01]
        sane = mean_E_real < mean_E['A']; pick = min(ok, key=mean_E.get) if ok else None
        cfg = dict(block=out.name, eligible=ok, pick=pick, mean_E={i: mean_E[i] for i in IDEAS}, vs_WE=vs, sanity=bool(sane), advance=bool(sane and pick is not None))
        cfg_path.write_text(json.dumps(cfg, indent=1))
    res['config'] = json.loads(cfg_path.read_text()) if cfg_path.exists() else None
    if out.name.endswith('_a15fresh') or es.SMOKE:   # confirmation: pick vs WE and vs WE_RND10 on E, Holm, one-sided 0.025
        cfg = res['config']; assert es.SMOKE or cfg['advance'], 'DEV did not advance: no fresh block'
        k = cfg['pick'] or IDEAS[-1]   # the fallback only lets the smoke run this code
        t = dict(H15a=rel(f'E_{k}', 'E_WE'), H15b=rel(f'E_{k}', 'E_WE_RND10')); o = sorted(t, key=lambda n: t[n]['p_one_sided'])
        ok = t[o[0]]['p_one_sided'] <= .025 / 2
        res['confirm'] = dict(pick=k, tests=t, pass_holm={o[0]: ok, o[1]: ok and t[o[1]]['p_one_sided'] <= .025},
                              claim_needs='both tests pass in both out/qbert_a15fresh and out/boxing_a15fresh')
    (out / 'report_a15.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('phase', choices=['run', 'a15']); ap.add_argument('--game', required=True); a = ap.parse_args()
    run(a.game, torch.device('cuda')) if a.phase == 'run' else a15(a.game)
