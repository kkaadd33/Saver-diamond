from pathlib import Path
import os
from dataclasses import dataclass
from typing import Any, Dict, Generator, List, Tuple

import torch
from torch import Tensor
from torch.distributions.categorical import Categorical
from torch.utils.data import DataLoader

from coroutines import coroutine
from models.diffusion import Denoiser, DiffusionSampler, DiffusionSamplerConfig
from models.rew_end_model import RewEndModel

ResetOutput = Tuple[torch.FloatTensor, Dict[str, Any]]
StepOutput = Tuple[Tensor, Tensor, Tensor, Tensor, Dict[str, Any]]
InitialCondition = Tuple[Tensor, Tensor, Tuple[Tensor, Tensor]]


@dataclass
class WorldModelEnvConfig:
    horizon: int
    num_batches_to_preload: int
    diffusion_sampler: DiffusionSamplerConfig


class WorldModelEnv:
    def __init__(
        self,
        denoiser: Denoiser,
        rew_end_model: RewEndModel,
        data_loader: DataLoader,
        cfg: WorldModelEnvConfig,
        return_denoising_trajectory: bool = False,
    ) -> None:
        arm = os.environ.get('SAVER_ARM', '')   # PLAN_AGENT.md A3.7, A4
        self.shadow = None   # A4 dG mask: plain sampler on the current denoiser, same start, actions and noise as the main rollout
        if arm in ('averaged', 'dgmask', 'rndmask'):
            from saver_sampler import AveragedSampler
            self.sampler = AveragedSampler(denoiser, cfg.diffusion_sampler, Path(os.environ.get('SAVER_SNAP_DIR', 'checkpoints/agent_versions')))
            if arm == 'dgmask':
                self.shadow = DiffusionSampler(denoiser, cfg.diffusion_sampler)
        elif arm or os.environ.get('SAVER_IMAGINATION') == '1':   # SAVER overlay (saver_atari/PLAN_AGENT.md)
            from saver_sampler import SaverSampler
            self.sampler = SaverSampler(denoiser, cfg.diffusion_sampler, Path(os.environ.get('SAVER_SNAP_DIR', 'checkpoints/agent_versions')))
        else:
            self.sampler = DiffusionSampler(denoiser, cfg.diffusion_sampler)
        if arm == 'h':
            self.sampler.score = torch.compile(self.reward_entropy, mode='reduce-overhead')
        self.rew_end_model = rew_end_model
        self.horizon = cfg.horizon
        self.return_denoising_trajectory = return_denoising_trajectory
        self.num_envs = data_loader.batch_sampler.batch_size
        self.generator_init = self.make_generator_init(data_loader, cfg.num_batches_to_preload)

    @property
    def device(self) -> torch.device:
        return self.sampler.denoiser.device

    @torch.no_grad()
    def reset(self, **kwargs) -> ResetOutput:
        obs, act, (hx, cx) = self.generator_init.send(self.num_envs)
        self.obs_buffer = obs
        self.act_buffer = act
        self.hx_rew_end = hx
        self.cx_rew_end = cx
        self.ep_len = torch.zeros(self.num_envs, dtype=torch.long, device=obs.device)
        if self.shadow is not None:
            self.sobs, self.shx, self.scx = obs.clone(), hx.clone(), cx.clone()
        return self.obs_buffer[:, -1], {}

    @torch.no_grad()
    def reset_dead(self, dead: torch.BoolTensor) -> None:
        obs, act, (hx, cx) = self.generator_init.send(dead.sum().item())
        self.obs_buffer[dead] = obs
        self.act_buffer[dead] = act
        self.hx_rew_end[:, dead] = hx
        self.cx_rew_end[:, dead] = cx
        self.ep_len[dead] = 0
        if self.shadow is not None:
            self.sobs[dead], self.shx[:, dead], self.scx[:, dead] = obs, hx, cx

    @torch.no_grad()
    def step(self, act: torch.LongTensor) -> StepOutput:
        self.act_buffer[:, -1] = act

        if self.shadow is not None:   # A4: same diffusion noise for both rollouts, then the RNG continues as after the main sample
            rng0 = torch.cuda.get_rng_state(self.device) if self.device.type == 'cuda' else torch.get_rng_state()
        next_obs, denoising_trajectory = self.predict_next_obs()
        info = {}
        if self.shadow is not None:
            cuda = self.device.type == 'cuda'
            rng1 = torch.cuda.get_rng_state(self.device) if cuda else torch.get_rng_state()
            torch.cuda.set_rng_state(rng0, self.device) if cuda else torch.set_rng_state(rng0)
            snext, _ = self.shadow.sample(self.sobs, self.act_buffer)
            torch.cuda.set_rng_state(rng1, self.device) if cuda else torch.set_rng_state(rng1)
            lr_s, _, (self.shx, self.scx) = self.rew_end_model.predict_rew_end(self.sobs[:, -1:], self.act_buffer[:, -1:], snext.unsqueeze(1), (self.shx, self.scx))
            p = lr_s.softmax(-1)[:, 0]
            info["rhat_shadow"] = p[:, 2] - p[:, 0]
            self.sobs = self.sobs.roll(-1, dims=1)
            self.sobs[:, -1] = snext
            info["shadow_obs"] = snext
        rew, end = self.predict_rew_end(next_obs.unsqueeze(1))
        if self.shadow is not None:
            info["rhat_main"] = self.last_rhat

        self.ep_len += 1
        trunc = (self.ep_len >= self.horizon).long()

        self.obs_buffer = self.obs_buffer.roll(-1, dims=1)
        self.act_buffer = self.act_buffer.roll(-1, dims=1)
        self.obs_buffer[:, -1] = next_obs

        dead = torch.logical_or(end, trunc)

        if self.return_denoising_trajectory:
            info["denoising_trajectory"] = torch.stack(denoising_trajectory, dim=1)
        if getattr(self.sampler, "tau", None) is not None:
            info["tau"] = self.sampler.tau

        if dead.any():
            self.reset_dead(dead)
            info["final_observation"] = next_obs[dead]
            if self.shadow is not None:
                info["shadow_final_observation"] = info["shadow_obs"][dead]
            info["burnin_obs"] = self.obs_buffer[dead, :-1]

        return self.obs_buffer[:, -1], rew, end, trunc, info

    @torch.no_grad()
    def reward_entropy(self, next_obs: Tensor) -> Tensor:
        """Arm h: entropy of the reward head on an imagined frame, as in eval_a10.py. The new hidden state is dropped."""
        logits_rew, _, _ = self.rew_end_model.predict_rew_end(
            self.obs_buffer[:, -1:],
            self.act_buffer[:, -1:],
            next_obs.unsqueeze(1),
            (self.hx_rew_end, self.cx_rew_end),
        )
        p = logits_rew.softmax(-1)[:, 0]
        return -(p * p.clamp_min(1e-9).log()).sum(-1)

    @torch.no_grad()
    def predict_next_obs(self) -> Tuple[Tensor, List[Tensor]]:
        return self.sampler.sample(self.obs_buffer, self.act_buffer)

    @torch.no_grad()
    def predict_rew_end(self, next_obs: Tensor) -> Tuple[Tensor, Tensor]:
        logits_rew, logits_end, (self.hx_rew_end, self.cx_rew_end) = self.rew_end_model.predict_rew_end(
            self.obs_buffer[:, -1:],
            self.act_buffer[:, -1:],
            next_obs,
            (self.hx_rew_end, self.cx_rew_end),
        )
        if self.shadow is not None:   # A4: expected reward p(+1) - p(-1) of the main rollout
            p = logits_rew.softmax(-1)[:, 0]
            self.last_rhat = p[:, 2] - p[:, 0]
        rew = Categorical(logits=logits_rew).sample().squeeze(1) - 1.0  # in {-1, 0, 1}
        end = Categorical(logits=logits_end).sample().squeeze(1)
        return rew, end

    @coroutine
    def make_generator_init(
        self,
        data_loader: DataLoader,
        num_batches_to_preload: int,
    ) -> Generator[InitialCondition, None, None]:
        num_dead = yield
        data_iterator = iter(data_loader)

        while True:
            # Preload on device and burnin rew/end model
            obs_, act_, hx_, cx_ = [], [], [], []
            for _ in range(num_batches_to_preload):
                batch = next(data_iterator)
                obs = batch.obs.to(self.device)
                act = batch.act.to(self.device)
                with torch.no_grad():
                    *_, (hx, cx) = self.rew_end_model.predict_rew_end(obs[:, :-1], act[:, :-1], obs[:, 1:])  # Burn-in of rew/end model
                assert hx.size(0) == cx.size(0) == 1
                obs_.extend(list(obs))
                act_.extend(list(act))
                hx_.extend(list(hx[0]))
                cx_.extend(list(cx[0]))

            # Yield new initial conditions for dead envs
            c = 0
            while c + num_dead <= len(obs_):
                obs = torch.stack(obs_[c : c + num_dead])
                act = torch.stack(act_[c : c + num_dead])
                hx = torch.stack(hx_[c : c + num_dead]).unsqueeze(0)
                cx = torch.stack(cx_[c : c + num_dead]).unsqueeze(0)
                c += num_dead
                num_dead = yield obs, act, (hx, cx)
