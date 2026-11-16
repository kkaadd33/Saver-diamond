"""A16n (saver_atari/PLAN.md, filed 16 Nov): rebuild the A15 Qbert block's base-A rollout twice, with the A15 noise (determinism check vs the
stored npz) and with independent noise (the live A4 dG form: main and shadow noise differ). Inputs exactly as eval_a15.run.
Usage: a16n_data.py a15dev 20266301 | a15fresh 20266701. Writes out/qbert_a16n_<sub>/run<p>.npz. Reads no agent logs."""
import os, sys, time
sys.path.insert(0, '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari')
import numpy as np, torch
import eval_a15 as e15
from eval_saver import H, L, NEP, OUT, ROOT, load_agent, make_env, windows
from eval_a12 import collect, values
from eval_a13 import BATCH

SUB, SEED0 = sys.argv[1], int(sys.argv[2]); assert SUB in ('a15dev', 'a15fresh')


@torch.no_grad()
def roll(den, rm, ctx, acts, noise, s3, ac):
    P, pm, pp = [], [], []
    for b in range(0, len(ctx), BATCH):
        sl = slice(b, b + BATCH)
        pr, o = e15.rollout(den, None, None, {}, rm, ctx[sl], acts[sl], noise[sl], None, None, s3)
        P.append(values(ac, ctx[sl], pr)); pm.append(o['pm']); pp.append(o['pp'])
    return torch.cat(P).cpu().numpy(), torch.cat(pm).cpu().numpy(), torch.cat(pp).cpu().numpy()


def main(device):
    from models.diffusion.diffusion_sampler import build_sigmas
    src, out = OUT / f'qbert_{SUB}', OUT / f'qbert_a16n_{SUB}'; out.mkdir(parents=True, exist_ok=True)
    runs = [ROOT / f'runs/qbert_seed{p}' for p in range(5)]
    env0 = make_env(runs[0], device); NA = int(env0.num_actions); env0.close()
    s3 = build_sigmas(3, 2e-3, 5.0, 7, device)
    for p, r in enumerate(runs):
        f = out / f'run{p}.npz'
        if f.exists(): print('skip', f); continue
        t0 = time.time(); seed = SEED0 + 1000 * p
        agent, env = load_agent(r, 1000, device, NA), make_env(r, device)
        agent.load(r / 'checkpoints/agent_versions/agent_epoch_01000.pt', load_denoiser=False, load_actor_critic=False)
        rm = agent.rew_end_model.eval()
        eps = collect(agent, env, device, NEP, seed); env.close()
        fr, ac, ep, ts = windows([e[:2] for e in eps], seed)
        n = len(fr) // BATCH * BATCH
        rng = np.random.default_rng([seed, 13]); o = rng.permutation(len(fr))[:n]
        fr, ac, ep, ts = fr[o], ac[o], ep[o], ts[o]
        rt = np.stack([eps[e][2][t + L - 1:t + L - 1 + H] for e, t in zip(ep, ts)])
        ref = np.load(src / f'run{p}.npz')
        same = dict(r_true=bool(np.array_equal(rt, ref['r_true'])), episode=bool(np.array_equal(ep, ref['episode'])), t0=bool(np.array_equal(ts, ref['t0'])))
        truth = torch.tensor(fr, device=device).float().div(255).mul(2).sub(1); acts = torch.tensor(ac, device=device); ctx = truth[:, :L]
        g = torch.Generator().manual_seed(seed); noise = torch.randn(n, H, 3, 64, 64, generator=g).to(device)   # eval_a15's first draw
        gi = torch.Generator().manual_seed(seed + 7919); noise_i = torch.randn(n, H, 3, 64, 64, generator=gi).to(device)   # independent
        V, pm, pp = roll(agent.denoiser, rm, ctx, acts, noise, s3, agent.actor_critic)
        Vi, pmi, ppi = roll(agent.denoiser, rm, ctx, acts, noise_i, s3, agent.actor_critic)
        dev = dict(V=float(np.abs(V - ref['V_A']).max()), pm=float(np.abs(pm - ref['pm_A']).max()), pp=float(np.abs(pp - ref['pp_A']).max()))
        np.savez_compressed(f.with_name(f'run{p}.part.npz'), V_Ar=V, pm_Ar=pm, pp_Ar=pp, V_Ai=Vi, pm_Ai=pmi, pp_Ai=ppi, episode=ep, t0=ts)
        os.replace(f.with_name(f'run{p}.part.npz'), f)
        print(f'run {p}: {n} windows, {len(eps)} episodes, {time.time() - t0:.0f}s, same data {same}, max|rebuilt A - stored A| {dev}', flush=True)


if __name__ == '__main__':
    main(torch.device('cuda'))
