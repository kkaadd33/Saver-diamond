"""A16n full-code noise check (saver_atari/PLAN.md A16n). code_saver2 WorldModelEnv, arm dgmask, the averaged copy equal to the current
weights (empty snapshot dir, no refresh), predict_next_obs / predict_rew_end compiled as trainer.py does. With equal weights and equal start,
main and shadow frames differ only through the noise. Prints max |main - shadow| per step, with and without fallback_random. No run is touched."""
import os, sys, tempfile
from types import SimpleNamespace
P = '/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019'
sys.path.insert(0, f'{P}/code_saver2/src')
os.environ['SAVER_ARM'] = 'dgmask'; os.environ['SAVER_SNAP_DIR'] = tempfile.mkdtemp()
import torch, torch._inductor.config as ic
from omegaconf import OmegaConf
from hydra.utils import instantiate
from agent import Agent
from envs.world_model_env import WorldModelEnv
OmegaConf.register_new_resolver('eval', eval)
cfg = OmegaConf.load(f'{P}/runs/qbert_saver_seed100/config/trainer.yaml')
CKPT = '/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/runs/qbert_seed0/checkpoints/agent_versions/agent_epoch_01000.pt'
dev = torch.device('cuda'); torch.manual_seed(0)
agent = Agent(instantiate(cfg.agent, num_actions=6)).to(dev).eval(); agent.load(CKPT)
B, L = 32, cfg.agent.denoiser.inner_model.num_steps_conditioning
obs = torch.rand(B, L, 3, 64, 64, device=dev) * 2 - 1; act = torch.randint(6, (B, L), device=dev)   # as one initial condition
for fallback in (False, True):
    ic.fallback_random = fallback; torch._dynamo.reset()
    env = WorldModelEnv(agent.denoiser, agent.rew_end_model, SimpleNamespace(batch_size=B, batch_sampler=SimpleNamespace(batch_size=B)),
                        instantiate(cfg.world_model_env))
    assert env.shadow is not None and all(torch.equal(a, b) for a, b in zip(env.sampler.denoiser.state_dict().values(), agent.denoiser.state_dict().values()))
    if cfg.training.compile_wm:
        env.predict_next_obs = torch.compile(env.predict_next_obs, mode='reduce-overhead')
        env.predict_rew_end = torch.compile(env.predict_rew_end, mode='reduce-overhead')
    with torch.no_grad():
        *_, (hx, cx) = agent.rew_end_model.predict_rew_end(obs[:, :-1], act[:, :-1], obs[:, 1:])
    env.obs_buffer, env.act_buffer, env.hx_rew_end, env.cx_rew_end = obs.clone(), act.clone(), hx.clone(), cx.clone()
    env.ep_len = torch.zeros(B, dtype=torch.long, device=dev); env.horizon = 10 ** 6
    env.sobs, env.shx, env.scx = env.obs_buffer.clone(), hx.clone(), cx.clone()
    for k in range(5):
        main, _, _, _, info = env.step(torch.randint(6, (B,), device=dev))
        d = (main - info['shadow_obs']).abs()
        print(f'compile_wm={cfg.training.compile_wm} fallback_random={fallback} step {k}: max|main-shadow| {d.max().item():.3e} '
              f'mean {d.mean().item():.3e} (step 0 has equal inputs)', flush=True)
print(f'torch {torch.__version__}; done')
