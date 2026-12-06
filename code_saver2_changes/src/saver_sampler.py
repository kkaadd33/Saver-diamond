"""SAVER imagination sampler (saver_atari/PLAN_AGENT.md + A1). Same Euler sampler as models/diffusion/diffusion_sampler.py
(order 1, no churn), plus: free check z = mean (D1 - D0)^2 from the sampler's own clean-frame estimates, and repair of
the top 30% of frames in the batch (fixed k = round(0.3 b)) with the per-step average of the current denoiser and the two
most recent saved checkpoints of this run. Without two checkpoints yet, it is exactly the official sampler.
Both Euler loops are compiled with static shapes; snapshot weights are copied in place so compiled graphs stay valid.
code_saver2 only: rival arms of PLAN_AGENT.md A3.7, chosen by env SAVER_ARM. Unset means SAVER exactly as in code_saver."""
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
        self.stats = dict(frames=0, repaired=0, second_try_kept=0, tau_sum=0.0)
        self.arm = os.environ.get('SAVER_ARM', '')
        assert self.arm in ('', 'truncate', 'lucid', 'h', 'retry')
        self.tau = None     # truncate, lucid: per-frame trust, read by WorldModelEnv.step
        self.score = None   # h: frame -> per-frame score, set by WorldModelEnv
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
        Ds = []   # the current denoiser's own estimates, so z has the same scale as in _base_impl and costs no extra call
        for sigma, next_sigma in zip(self.sigmas[:-1], self.sigmas[1:]):
            ests = [d.denoise(x, sigma, prev_obs, prev_act) for d in dens]; Ds.append(ests[0])
            den = torch.stack(ests).mean(0)
            x = x + (x - den) / sigma * (next_sigma - sigma)
        return x, ((Ds[1] - Ds[0]) ** 2).mean((1, 2, 3))

    @torch._dynamo.disable
    @torch.no_grad()
    def sample(self, prev_obs: Tensor, prev_act: Tensor) -> Tuple[Tensor, List[Tensor]]:
        if self.calls % 100 == 0 and self.arm not in ('truncate', 'lucid'): self.refresh()   # these two never regenerate
        if self.calls % 2000 == 0 and self.calls:
            print(f"[saver] imagined frames {self.stats['frames']}, repaired {self.stats['repaired']}", flush=True)
            if self.arm: print(f'[arm] {self.arm} {self.stats}', flush=True)
        self.calls += 1
        b, t, c, h, w = prev_obs.size()
        prev_obs = prev_obs.reshape(b, t * c, h, w)
        x0 = torch.randn(b, c, h, w, device=prev_obs.device)
        x, z = self._base(x0, prev_obs, prev_act); x, z = x.clone(), z.clone()
        self.stats['frames'] += b
        k = round(BUDGET * b)
        if self.arm == 'truncate':   # return stops at flagged frames: lambda_t = 0
            self.tau = torch.ones_like(z); self.tau[torch.topk(z, k).indices] = 0
        elif self.arm == 'lucid':    # tau_t = min(1, median(z) / z_t)
            m = z.quantile(0.5); self.tau = torch.where(z > m, m / z, torch.ones_like(z))
        if self.tau is not None: self.stats['tau_sum'] += self.tau.sum().item()
        if len(self.snaps) == 2 and k > 0:
            score = self.score(x) if self.arm == 'h' else z
            idx = torch.randperm(b, device=z.device)[:k] if os.environ.get('SAVER_RANDOM_FLAGS') == '1' else torch.topk(score, k).indices
            x1, z1 = self._rep(x0[idx], prev_obs[idx], prev_act[idx]); x1, z1 = x1.clone(), z1.clone()
            if self.arm == 'retry':   # try 2 with new noise is always paid (static shapes), kept only if try 1 stayed above threshold and try 2 is lower
                x2, z2 = self._rep(torch.randn_like(x1), prev_obs[idx], prev_act[idx])
                second = (z1 > z.quantile(0.7)) & (z2 < z1)
                x1[second] = x2[second]
                self.stats['second_try_kept'] += second.sum().item()
            x[idx] = x1
            self.stats['repaired'] += k
        return x, [x0, x]


class AveragedSampler(DiffusionSampler):
    """Averaged model arm (A3.7). The plain sampler on one frozen copy of the denoiser. refresh(), called by the trainer at the
    start of each actor-critic phase, sets that copy to the mean of the current model and every file then in ckpt_dir,
    w proportional to 0.8^(age / 5 epochs). Copied in place, so compiled graphs stay valid. Training weights do not change."""

    def __init__(self, denoiser: Denoiser, cfg: DiffusionSamplerConfig, ckpt_dir: Path) -> None:
        super().__init__(copy.deepcopy(denoiser).eval().requires_grad_(False), cfg)
        self.current = denoiser
        self.ckpt_dir = Path(ckpt_dir)
        self.cache = {}   # file name -> denoiser weights: 12 x 54 MB from /nfs-stor each epoch is otherwise wasted

    def load(self, f: Path) -> dict:
        sd = torch.load(f, map_location=self.denoiser.device)
        return {k[len('denoiser.'):]: v for k, v in sd.items() if k.startswith('denoiser.')}

    @torch.no_grad()
    def refresh(self) -> None:
        files = sorted(self.ckpt_dir.glob('agent_epoch_*.pt'))
        self.cache = {f.name: self.cache.get(f.name) or self.load(f) for f in files}
        epochs = [int(f.stem[len('agent_epoch_'):]) for f in files]
        now = max(epochs, default=-1) + 1   # the current model is one epoch past the newest file
        avg = {k: v.clone() for k, v in self.current.state_dict().items()}
        total = 1.0
        for f, e in zip(files, epochs):
            w = 0.8 ** ((now - e) / 5)
            total += w
            for k in avg:
                avg[k] += w * self.cache[f.name][k]
        self.denoiser.load_state_dict({k: v / total for k, v in avg.items()})
        print(f'[averaged] epoch {now}: current + {len(files)} files {epochs[:1]}..{epochs[-1:]}, weight of current {1 / total:.3f}', flush=True)
