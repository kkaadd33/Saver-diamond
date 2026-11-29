"""Idea P smoke (saver_atari/PLAN_AGENT.md A4.19): decision-time planning with the frozen reproduced DIAMOND Qbert agents.
Arms N, P, PD, T, R (A4.19.2). One json per (agent, arm) in OUT; existing files are skipped (resume after requeue).
Env: DRY=1 -> CPU-friendly pipeline check (1 agent, 2 episodes, 12-step cap, own folder). Reads no training-run logs."""
import json, os, random, sys, time
from pathlib import Path
import torch
from torch.distributions.categorical import Categorical

P = Path('/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019')
RUNS = Path('/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/runs')
sys.path.insert(0, str(P / 'code/src')); sys.path.insert(0, str(P / 'saver_atari'))
from eval_saver import load_agent, make_env, soup   # unchanged helpers used by A6-A16

DRY = os.environ.get('DRY') == '1'
OUT = P / ('saver_atari/out/ideap_dry' if DRY else 'saver_atari/out/ideap_smoke')
AGENTS, NEP, CAP = ([0], 2, 12) if DRY else (range(5), 4, 27000)
ARMS = ('N', 'P', 'PD', 'T', 'R')
H, L, GAMMA, LAM, NDROP, SEED0 = 15, 4, 0.985, 0.95, 2, 20261900
WE_EPOCHS = range(950, 1001, 5)


def euler(den, x, prev, act, sig):
    """Official DiffusionSampler.sample, order 1, s_churn 0, with the start noise x given."""
    prev = prev.flatten(1, 2)
    for s, ns in zip(sig[:-1], sig[1:]):
        x = x + (x - den.denoise(x, s, prev, act)) / s * (ns - s)
    return x


@torch.no_grad()
def imagine(den, rm, ac, obs, act, hx, cx, noise, sig, forced=None):
    """obs [B,L,3,64,64], act [B,L] (last = first action), noise [B,H,3,64,64]. forced [B,H-1]: actions to replay (WE copy).
    Returns lambda-return at step 0 [B] and the sampled later actions [B,H-1]."""
    *_, hc = rm.predict_rew_end(obs[:, :-1], act[:, :-1], obs[:, 1:])
    r, V, A = [], [], []
    for k in range(H):
        x = euler(den, noise[:, k], obs, act, sig)
        lr, _, hc = rm.predict_rew_end(obs[:, -1:], act[:, -1:], x[:, None], hc)
        p = lr[:, 0].softmax(-1); r.append(p[:, 2] - p[:, 0])
        la, v, (hx, cx) = ac.predict_act_value(x, (hx, cx)); V.append(v)
        if k < H - 1:
            a = forced[:, k] if forced is not None else Categorical(logits=la).sample(); A.append(a)
            obs = torch.cat([obs[:, 1:], x[:, None]], 1); act = torch.cat([act[:, 1:], a[:, None]], 1)
    G = V[-1]   # V[k] is the critic at imagined frame k+1; same recursion as a16t.retall
    for k in reversed(range(H)):
        G = r[k] + GAMMA * ((1 - LAM) * V[k] + LAM * G)
    return G, torch.stack(A, 1)


def plan(arm, agent, we, obs, act, hx, cx, na, sig, gen):
    """One planning call for E envs. obs [E,L,...], act [E,L-1] (actions at the first L-1 frames). Returns chosen actions [E]."""
    E, dev = obs.size(0), obs.device; K = na * (2 if arm == 'T' else 1)
    first = torch.arange(na, device=dev).repeat(K // na)                                      # plan j has first action j % na
    rep = lambda t: t.repeat_interleave(K, 0)
    o, a = rep(obs), torch.cat([rep(act), first.repeat(E)[:, None]], 1)
    noise = torch.randn(E * K, H, 3, 64, 64, generator=gen, device=dev)
    G, A = imagine(agent.denoiser, agent.rew_end_model, agent.actor_critic, o, a, rep(hx), rep(cx), noise, sig)
    G = G.view(E, K)
    if arm == 'T': G = G.view(E, 2, na).mean(1)
    if arm == 'PD':
        Gw, _ = imagine(we, agent.rew_end_model, agent.actor_critic, o, a, rep(hx), rep(cx), noise, sig, forced=A)
        drop = (G - Gw.view(E, K)).abs().topk(NDROP, 1).indices
        G = G.scatter(1, drop, float('-inf'))
    if arm == 'R':
        drop = torch.rand(E, na, generator=gen, device=dev).argsort(1)[:, :NDROP]
        G = G.scatter(1, drop, float('-inf'))
    return G.argmax(1)


@torch.no_grad()
def play(arm, agent, we, env, seeds, sig, gen):
    """One episode per env slot, slots in lockstep. Returns returns, lengths, capped flags, planned steps, seconds."""
    ac, dev, E, na = agent.actor_critic, agent.device, len(seeds), int(env.num_actions)
    obs, _ = env.reset(seed=seeds)
    hx = torch.zeros(E, ac.lstm_dim, device=dev); cx = torch.zeros_like(hx)
    hist_o, hist_a = [obs], []
    ret, length, alive = [0.0] * E, [0] * E, [True] * E
    t, nplan, t0 = 0, 0, time.time()
    while any(alive) and t < CAP:
        la, _, (hx, cx) = ac.predict_act_value(obs, (hx, cx))
        a = Categorical(logits=la).sample()
        if arm != 'N' and len(hist_o) == L:
            i = torch.tensor([e for e in range(E) if alive[e]], device=dev)
            a[i] = plan(arm, agent, we, torch.stack(hist_o, 1)[i], torch.stack(hist_a, 1)[i], hx[i], cx[i], na, sig, gen)
            nplan += len(i)
        obs, rew, end, trunc, _ = env.step(a)
        for e in range(E):
            if alive[e]:
                ret[e] += float(rew[e]); length[e] += 1
                if bool(end[e] or trunc[e]): alive[e] = False
        hist_o = (hist_o + [obs])[-L:]; hist_a = (hist_a + [a])[-(L - 1):]; t += 1
    return dict(returns=ret, lengths=length, capped=[bool(x) for x in alive], planned_steps=nplan, seconds=time.time() - t0)


def main():
    from models.diffusion.diffusion_sampler import build_sigmas
    from envs import make_atari_env
    from eval_saver import run_cfg
    dev = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); OUT.mkdir(parents=True, exist_ok=True)
    sig = build_sigmas(3, 2e-3, 5.0, 7, dev)
    for p in AGENTS:
        todo = [arm for arm in ARMS if not (OUT / f'agent{p}_{arm}.json').exists()]
        if not todo: continue
        r = RUNS / f'qbert_seed{p}'; env = make_env(r, dev); na = int(env.num_actions); env.close()
        seeds = [SEED0 + 100 * p + i for i in range(NEP)]
        agent = load_agent(r, 1000, dev, na)
        agent.load(r / 'checkpoints/agent_versions/agent_epoch_01000.pt', load_denoiser=False, load_actor_critic=False)   # + reward/end head
        we = soup([load_agent(r, e, dev, na).denoiser for e in WE_EPOCHS], [0.8 ** ((1000 - e) / 5) for e in WE_EPOCHS]).eval()
        for arm in todo:
            j = ARMS.index(arm); random.seed(SEED0 + 100 * p + j); torch.manual_seed(SEED0 + 100 * p + j)
            gen = torch.Generator(device=dev).manual_seed(SEED0 + 100 * p + 10 + j)
            env = make_atari_env(num_envs=NEP, device=dev, **run_cfg(r).env.test)
            res = play(arm, agent, we, env, seeds, sig, gen); env.close()
            res.update(agent=p, arm=arm, seeds=seeds, device=str(dev), sec_per_planned_step=res['seconds'] / max(res['planned_steps'], 1),
                       sec_per_real_step=res['seconds'] / max(max(res['lengths']), 1), sec_per_episode=res['seconds'] / NEP)
            f = OUT / f'agent{p}_{arm}.json'; json.dump(res, open(f.with_suffix('.part'), 'w')); os.replace(f.with_suffix('.part'), f)
            print(f"{time.strftime('%F %T')} agent {p} arm {arm}: {len(seeds)} episodes, lengths {res['lengths']}, capped {sum(res['capped'])}, "
                  f"{res['seconds']:.0f}s, {res['sec_per_planned_step']:.3f}s per planned env-step", flush=True)   # returns stay in the json (A4.19.4: read once)
    print('done')


if __name__ == '__main__':
    main()
