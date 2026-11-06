"""SAVER imagination sampler (saver_atari/PLAN_AGENT.md + A1). Same Euler sampler as models/diffusion/diffusion_sampler.py
(order 1, no churn), plus: free check z = mean (D1 - D0)^2 from the sampler's own clean-frame estimates, and repair of
the top 30% of frames in the batch (fixed k = round(0.3 b)) with the per-step average of the current denoiser and the two
most recent saved checkpoints of this run. Without two checkpoints yet, it is exactly the official sampler.
Both Euler loops are compiled with static shapes; snapshot weights are copied in place so compiled graphs stay valid."""
import copy
import os
from pathlib import Path
from typing import List, Tuple

import torch
from torch import Tensor

from models.diffusion.diffusion_sampler import DiffusionSampler, DiffusionSamplerConfig
from models.diffusion.denoiser import Denoiser

BUDGET = 0.30


class SaverSampler(DiffusionSampler):
    def __init__(self, denoiser: Denoiser, cfg: DiffusionSamplerConfig, ckpt_dir: Path) -> None:
        super().__init__(denoiser, cfg)
        assert cfg.order == 1 and cfg.s_churn == 0
        self.ckpt_dir = Path(ckpt_dir)
        self.snaps: List[Denoiser] = []
        self.snap_names: Tuple[str, ...] = ()
        self.calls = 0
        self.stats = dict(frames=0, repaired=0)
        self._base = torch.compile(self._base_impl, mode='reduce-overhead')
        self._rep = torch.compile(self._rep_impl, mode='reduce-overhead')

    def refresh(self) -> None:
        names = tuple(sorted(f.name for f in self.ckpt_dir.glob('agent_epoch_*.pt'))[-2:]) if self.ckpt_dir.exists() else ()
        if len(names) < 2 or names == self.snap_names:
            return
        if not self.snaps:
            self.snaps = [copy.deepcopy(self.denoiser).eval().requires_grad_(False) for _ in range(2)]
        for d, n in zip(self.snaps, names):
            sd = torch.load(self.ckpt_dir / n, map_location=self.denoiser.device)
            d.load_state_dict({k[len('denoiser.'):]: v for k, v in sd.items() if k.startswith('denoiser.')})   # in place
        self.snap_names = names
        print(f'[saver] repair checkpoints: {names}', flush=True)

    def _base_impl(self, x: Tensor, prev_obs: Tensor, prev_act: Tensor):
        Ds = []
        for sigma, next_sigma in zip(self.sigmas[:-1], self.sigmas[1:]):
            den = self.denoiser.denoise(x, sigma, prev_obs, prev_act); Ds.append(den)
            x = x + (x - den) / sigma * (next_sigma - sigma)
        return x, ((Ds[1] - Ds[0]) ** 2).mean((1, 2, 3))

    def _rep_impl(self, x: Tensor, prev_obs: Tensor, prev_act: Tensor):
        dens = [self.denoiser] + self.snaps
        for sigma, next_sigma in zip(self.sigmas[:-1], self.sigmas[1:]):
            den = torch.stack([d.denoise(x, sigma, prev_obs, prev_act) for d in dens]).mean(0)
            x = x + (x - den) / sigma * (next_sigma - sigma)
        return x

    @torch._dynamo.disable
    @torch.no_grad()
    def sample(self, prev_obs: Tensor, prev_act: Tensor) -> Tuple[Tensor, List[Tensor]]:
        if self.calls % 100 == 0: self.refresh()
        if self.calls % 2000 == 0 and self.calls:
            print(f"[saver] imagined frames {self.stats['frames']}, repaired {self.stats['repaired']}", flush=True)
        self.calls += 1
        b, t, c, h, w = prev_obs.size()
        prev_obs = prev_obs.reshape(b, t * c, h, w)
        x0 = torch.randn(b, c, h, w, device=prev_obs.device)
        x, z = self._base(x0, prev_obs, prev_act); x, z = x.clone(), z.clone()
        self.stats['frames'] += b
        k = round(BUDGET * b)
        if len(self.snaps) == 2 and k > 0:
            idx = torch.randperm(b, device=z.device)[:k] if os.environ.get('SAVER_RANDOM_FLAGS') == '1' else torch.topk(z, k).indices
            x[idx] = self._rep(x0[idx], prev_obs[idx], prev_act[idx]).clone()
            self.stats['repaired'] += k
        return x, [x0, x]
