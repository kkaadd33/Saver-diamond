"""Logic checks of the A3.7 arms, CPU, seconds. job_arms.sh runs this before every smoke: PYTHONPATH=src python tests/test_arms.py"""
import importlib.util
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace

import torch

from envs import WorldModelEnv
from models.actor_critic import compute_lambda_returns
from models.diffusion import DiffusionSamplerConfig
from saver_sampler import AveragedSampler, SaverSampler

CFG = DiffusionSamplerConfig(num_steps_denoising=3)
OBS, ACT = torch.zeros(32, 4, 3, 8, 8), torch.zeros(32, 4, dtype=torch.long)
Z = torch.arange(32.0)   # top 10 frames are 22..31; 70th percentile is 21.7


class Fake:
    device = torch.device('cpu')
    def __init__(self, a): self.a = a
    def denoise(self, x, sigma, obs, act): return (self.a * x).tanh()


def sampler(arm, cls=SaverSampler):
    os.environ['SAVER_ARM'] = arm
    s = cls(Fake(0.5), CFG, Path('/nonexistent'))
    s._base, s._rep, s.refresh = s._base_impl, s._rep_impl, (lambda: None)
    s.snaps = [Fake(0.4), Fake(0.6)]
    return s


def scripted(arm, rep_outputs=()):
    """Base loop gives zeros and scores Z; each repair call returns the next scripted (x, z) and records its noise."""
    s = sampler(arm)
    s._base = lambda x0, o, a: (torch.zeros_like(x0), Z.clone())
    outs, s.noise = iter(rep_outputs), []
    def rep(x0, o, a):
        s.noise.append(x0)
        return next(outs)
    s._rep = rep
    return s


def test_default_matches_frozen_code_saver():
    path = Path(__file__).parents[2] / 'code_saver/src/saver_sampler.py'
    spec = importlib.util.spec_from_file_location('frozen_sampler', path)
    frozen = importlib.util.module_from_spec(spec); spec.loader.exec_module(frozen)
    for flags in ('0', '1'):
        os.environ['SAVER_RANDOM_FLAGS'] = flags
        out = []
        for cls in (frozen.SaverSampler, SaverSampler):
            torch.manual_seed(0)
            out.append(sampler('', cls).sample(OBS, ACT)[0])
        assert torch.equal(*out), flags
    os.environ['SAVER_RANDOM_FLAGS'] = '0'


def test_retry():
    n = 10
    x1, x2 = torch.ones(n, 3, 8, 8), 2 * torch.ones(n, 3, 8, 8)
    z1 = torch.tensor([30.0, 30, 30, 5, 5, 5, 5, 5, 5, 5])    # first three stay above 21.7
    z2 = torch.tensor([10.0, 40, 30, 1, 1, 1, 1, 1, 1, 1])    # only the first improves; try 2 is ignored below the threshold
    s = scripted('retry', [(x1, z1), (x2, z2)])
    x = s.sample(OBS, ACT)[0]
    assert x[torch.topk(Z, n).indices[0]].eq(2).all()
    assert x[torch.topk(Z, n).indices[1:]].eq(1).all()
    assert x[:22].eq(0).all()
    assert len(s.noise) == 2 and not torch.equal(s.noise[0], s.noise[1])


def test_h_flags_by_entropy():
    s = scripted('h', [(torch.ones(10, 3, 8, 8), torch.zeros(10))])
    s.score = lambda x: 32 - Z   # highest on frames 0..9, the opposite of z
    x = s.sample(OBS, ACT)[0]
    assert x[:10].eq(1).all() and x[10:].eq(0).all()


def test_truncate_and_lucid_never_regenerate():
    for arm in ('truncate', 'lucid'):
        s = scripted(arm)
        def boom(): raise AssertionError('refresh called')
        s.refresh, s.snaps = boom, []
        x = s.sample(OBS, ACT)[0]
        assert x.eq(0).all()
    s = scripted('truncate'); s.refresh, s.snaps = (lambda: None), []
    s.sample(OBS, ACT)
    assert s.tau[:22].eq(1).all() and s.tau[22:].eq(0).all()
    s = scripted('lucid'); s.refresh, s.snaps = (lambda: None), []
    s.sample(OBS, ACT)
    m = Z.quantile(0.5)
    assert torch.allclose(s.tau, (m / Z.clamp_min(1e-9)).clamp(max=1))


def test_lambda_returns():
    torch.manual_seed(0)
    rew, val = torch.randn(4, 6), torch.randn(4, 6)
    end, trunc = torch.zeros(4, 6, dtype=torch.long), torch.zeros(4, 6, dtype=torch.long)
    trunc[:, -1] = 1
    assert torch.allclose(compute_lambda_returns(rew, end, trunc, val, 0.9, 0.8),
                          compute_lambda_returns(rew, end, trunc, val, 0.9, 0.8, torch.ones(4, 6)))
    tau = torch.ones(4, 6); tau[:, 2] = 0   # flagged step 2: returns up to there must not see anything later
    a = compute_lambda_returns(rew, end, trunc, val, 0.9, 0.8, tau)
    rew2, val2 = rew.clone(), val.clone()
    rew2[:, 3:] *= -1; val2[:, 3:] += 5
    b = compute_lambda_returns(rew2, end, trunc, val2, 0.9, 0.8, tau)
    assert torch.equal(a[:, :3], b[:, :3]) and not torch.equal(a[:, 3:], b[:, 3:])
    assert torch.allclose(a[:, 2], rew[:, 2].sign() + 0.9 * val[:, 2])


def test_reward_entropy_keeps_hidden_state():
    hx, cx = torch.zeros(1, 2, 4), torch.zeros(1, 2, 4)
    model = SimpleNamespace(predict_rew_end=lambda o, a, n, hc: (torch.zeros(2, 1, 3), torch.zeros(2, 1, 2), (hx + 1, cx + 1)))
    env = SimpleNamespace(rew_end_model=model, obs_buffer=torch.zeros(2, 4, 3, 8, 8), act_buffer=torch.zeros(2, 4, dtype=torch.long), hx_rew_end=hx, cx_rew_end=cx)
    h = WorldModelEnv.reward_entropy(env, torch.zeros(2, 3, 8, 8))
    assert env.hx_rew_end is hx and env.cx_rew_end is cx and hx.eq(0).all()
    assert h.shape == (2,) and torch.allclose(h, torch.log(torch.tensor(3.0)).expand(2))


def test_averaged():
    class Tiny(torch.nn.Module):
        device = torch.device('cpu')
        def __init__(self):
            super().__init__()
            self.w = torch.nn.Parameter(torch.ones(1))
    os.environ['SAVER_ARM'] = 'averaged'
    with tempfile.TemporaryDirectory() as d:
        torch.save({'denoiser.w': torch.tensor([3.0]), 'actor_critic.x': torch.zeros(1)}, f'{d}/agent_epoch_00005.pt')
        torch.save({'denoiser.w': torch.tensor([5.0]), 'actor_critic.x': torch.zeros(1)}, f'{d}/agent_epoch_00009.pt')
        current = Tiny()
        s = AveragedSampler(current, CFG, Path(d))
        p = s.denoiser.w
        s.refresh()
    w5, w9 = 0.8 ** (5 / 5), 0.8 ** (1 / 5)   # the current model is epoch 10
    want = (1 + 3 * w5 + 5 * w9) / (1 + w5 + w9)
    assert abs(p.item() - want) < 1e-5 and s.denoiser.w is p   # in place
    assert current.w.item() == 1




def test_loss_mask():
    """A4: dgmask drops the round(0.31 n) steps with the largest return gap; rndmask the same count at random; other arms untouched."""
    from models.actor_critic import loss_mask
    c = SimpleNamespace(gamma=0.985, lambda_=0.95)
    B, T = 32, 15
    end, trunc = torch.zeros(B, T, dtype=torch.long), torch.zeros(B, T, dtype=torch.long)
    trunc[:, -1] = 1
    torch.manual_seed(0)
    rew, vb = torch.randn(B, T), torch.randn(B, T)
    rs = vb.clone(); rs[:5] += 3.0   # rows 0-4: the shadow disagrees at every step (no other row does)
    infos = [dict(rhat_main=rew[:, t], rhat_shadow=rew[:, t], val_shadow=rs[:, t]) for t in range(T)]
    os.environ['SAVER_ARM'] = 'dgmask'
    keep, extra = loss_mask(rew, end, trunc, vb, infos, c)
    n = round(0.31 * B * T)
    assert keep.shape == (B, T) and int((keep == 0).sum()) == n == 149
    assert (keep[:5] == 0).all()   # the 75 disagreeing steps are all masked
    assert abs(extra['masked_frac'].item() - n / (B * T)) < 1e-6
    os.environ['SAVER_ARM'] = 'rndmask'
    keep, _ = loss_mask(rew, end, trunc, vb, [{}] * T, c)
    assert int((keep == 0).sum()) == n
    os.environ['SAVER_ARM'] = 'averaged'
    assert loss_mask(rew, end, trunc, vb, infos, c) == (None, {})
    a = compute_lambda_returns(rew, end, trunc, vb, 0.9, 0.8, clip=False)
    assert not torch.allclose(a, compute_lambda_returns(rew, end, trunc, vb, 0.9, 0.8))   # unclipped differs from sign-clipped


def test_dgmask_step_same_noise():
    """A4: with the same denoiser in both rollouts, the shadow frame equals the main frame (same noise), the RNG continues as without
    the shadow, and both expected rewards match."""
    from models.diffusion import DiffusionSampler
    B = 4
    def rm_predict(o, a, n, hc):
        lr = torch.tensor([[0.1, 0.2, 0.7]]).log().expand(B, 1, 3)
        le = torch.tensor([[10.0, -10.0]]).expand(B, 1, 2)
        return lr, le, hc
    def make(shadow):
        e = SimpleNamespace(obs_buffer=torch.zeros(B, 4, 3, 8, 8), act_buffer=torch.zeros(B, 4, dtype=torch.long),
                            hx_rew_end=torch.zeros(1, B, 4), cx_rew_end=torch.zeros(1, B, 4), ep_len=torch.zeros(B, dtype=torch.long),
                            horizon=100, return_denoising_trajectory=False, device=torch.device('cpu'),
                            rew_end_model=SimpleNamespace(predict_rew_end=rm_predict), sampler=DiffusionSampler(Fake(0.5), CFG),
                            shadow=DiffusionSampler(Fake(0.5), CFG) if shadow else None)
        if shadow: e.sobs, e.shx, e.scx = e.obs_buffer.clone(), e.hx_rew_end.clone(), e.cx_rew_end.clone()
        e.predict_next_obs = lambda: WorldModelEnv.predict_next_obs(e)
        e.predict_rew_end = lambda n: WorldModelEnv.predict_rew_end(e, n)
        return e
    act = torch.zeros(B, dtype=torch.long)
    torch.manual_seed(1); e = make(True); obs, *_, info = WorldModelEnv.step(e, act); after = torch.rand(1)
    torch.manual_seed(1); e0 = make(False); obs0, *_, info0 = WorldModelEnv.step(e0, act); after0 = torch.rand(1)
    assert torch.equal(obs, obs0) and torch.equal(info['shadow_obs'], obs) and torch.equal(after, after0)
    assert torch.allclose(info['rhat_main'], torch.full((B,), 0.6)) and torch.allclose(info['rhat_shadow'], info['rhat_main'])
    assert 'shadow_obs' not in info0


if __name__ == '__main__':
    for name, f in list(globals().items()):
        if name.startswith('test_'):
            f()
            print('ok', name, flush=True)
