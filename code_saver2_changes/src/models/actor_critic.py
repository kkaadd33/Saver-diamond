from collections import namedtuple
from dataclasses import dataclass
import math
import os
from typing import List, Optional, Tuple, Union

import torch
from torch import Tensor
import torch.nn as nn
from torch.distributions.categorical import Categorical
import torch.nn.functional as F

from .blocks import Conv3x3, SmallResBlock
from coroutines.env_loop import make_env_loop
from envs import TorchEnv, WorldModelEnv
from utils import init_lstm, LossAndLogs


ActorCriticOutput = namedtuple("ActorCriticOutput", "logits_act val hx_cx")


@dataclass
class ActorCriticLossConfig:
    backup_every: int
    gamma: float
    lambda_: float
    weight_value_loss: float
    weight_entropy_loss: float


@dataclass
class ActorCriticConfig:
    lstm_dim: int
    img_channels: int
    img_size: int
    channels: List[int]
    down: List[int]
    num_actions: Optional[int] = None


class ActorCritic(nn.Module):
    def __init__(self, cfg: ActorCriticConfig) -> None:
        super().__init__()
        self.encoder = ActorCriticEncoder(cfg)
        self.lstm_dim = cfg.lstm_dim
        input_dim_lstm = cfg.channels[-1] * (cfg.img_size // 2 ** (sum(cfg.down))) ** 2
        self.lstm = nn.LSTMCell(input_dim_lstm, cfg.lstm_dim)
        self.critic_linear = nn.Linear(cfg.lstm_dim, 1)
        self.actor_linear = nn.Linear(cfg.lstm_dim, cfg.num_actions)

        self.actor_linear.weight.data.fill_(0)
        self.actor_linear.bias.data.fill_(0)
        self.critic_linear.weight.data.fill_(0)
        self.critic_linear.bias.data.fill_(0)
        init_lstm(self.lstm)

        self.env_loop = None
        self.loss_cfg = None

    @property
    def device(self) -> torch.device:
        return self.lstm.weight_hh.device

    def setup_training(self, rl_env: Union[TorchEnv, WorldModelEnv], loss_cfg: ActorCriticLossConfig) -> None:
        assert self.env_loop is None and self.loss_cfg is None
        self.env_loop = make_env_loop(rl_env, self)
        self.loss_cfg = loss_cfg

    def predict_act_value(self, obs: Tensor, hx_cx: Tuple[Tensor, Tensor]) -> ActorCriticOutput:
        assert obs.ndim == 4
        x = self.encoder(obs)
        x = x.flatten(start_dim=1)
        hx, cx = self.lstm(x, hx_cx)
        return ActorCriticOutput(self.actor_linear(hx), self.critic_linear(hx).squeeze(dim=1), (hx, cx))

    def forward(self) -> LossAndLogs:
        c = self.loss_cfg
        _, act, rew, end, trunc, logits_act, val, val_bootstrap, infos = self.env_loop.send(c.backup_every)

        d = Categorical(logits=logits_act)
        entropy = d.entropy().mean()

        tau = torch.stack([i["tau"] for i in infos], dim=1) if "tau" in infos[0] else None  # Truncate, LucidWM-form (A3.7)
        lambda_returns = compute_lambda_returns(rew, end, trunc, val_bootstrap, c.gamma, c.lambda_, tau)

        keep, extra = loss_mask(rew, end, trunc, val_bootstrap, infos, c)   # A4: None for every other arm
        if keep is None:
            loss_actions = (-d.log_prob(act) * (lambda_returns - val).detach()).mean()
            loss_values = c.weight_value_loss * F.mse_loss(val, lambda_returns)
        else:
            loss_actions = (-d.log_prob(act) * (lambda_returns - val).detach() * keep).sum() / keep.sum()
            loss_values = c.weight_value_loss * ((val - lambda_returns) ** 2 * keep).sum() / keep.sum()
        loss_entropy = -c.weight_entropy_loss * entropy

        loss = loss_actions + loss_entropy + loss_values

        metrics = {
            "policy_entropy": entropy.detach() / math.log(2),
            "loss_actions": loss_actions.detach(),
            "loss_entropy": loss_entropy.detach(),
            "loss_values": loss_values.detach(),
            "loss_total": loss.detach(),
            **extra,
        }

        return loss, metrics


class ActorCriticEncoder(nn.Module):
    def __init__(self, cfg: ActorCriticConfig) -> None:
        super().__init__()
        assert len(cfg.channels) == len(cfg.down)
        encoder_layers = [Conv3x3(cfg.img_channels, cfg.channels[0])]
        for i in range(len(cfg.channels)):
            encoder_layers.append(SmallResBlock(cfg.channels[max(0, i - 1)], cfg.channels[i]))
            if cfg.down[i]:
                encoder_layers.append(nn.MaxPool2d(2))
        self.encoder = nn.Sequential(*encoder_layers)

    def forward(self, x: Tensor) -> Tensor:
        return self.encoder(x)


MASK_RATE = 0.31   # A4: share of the batch's imagined steps with no actor and no critic loss


@torch.no_grad()
def loss_mask(rew: Tensor, end: Tensor, trunc: Tensor, val_bootstrap: Tensor, infos: list, c) -> Tuple[Optional[Tensor], dict]:
    """A4 (saver_atari/PLAN_AGENT.md). dgmask: dG = |G^shadow - G^main|, lambda-returns from each rollout's expected reward and its own
    critic bootstraps, same end/trunc; the top MASK_RATE of the B x T steps get keep 0. rndmask: the same count, at random. Else None."""
    arm = os.environ.get("SAVER_ARM", "")
    if arm not in ("dgmask", "rndmask"):
        return None, {}
    n = round(MASK_RATE * rew.numel())
    if arm == "dgmask":
        rm, rs, vs = (torch.stack([i[k] for i in infos], dim=1) for k in ("rhat_main", "rhat_shadow", "val_shadow"))
        gm = compute_lambda_returns(rm, end, trunc, val_bootstrap, c.gamma, c.lambda_, clip=False)
        gs = compute_lambda_returns(rs, end, trunc, vs, c.gamma, c.lambda_, clip=False)
        score = (gs - gm).abs()
    else:
        score = torch.rand(rew.shape, device=rew.device)
    keep = torch.ones(rew.numel(), device=rew.device)
    keep[score.flatten().topk(n).indices] = 0
    keep = keep.view(rew.shape)
    extra = {"masked_frac": 1 - keep.mean()}
    if arm == "dgmask":
        extra["dG_mean"] = score.mean()
    return keep, extra


@torch.no_grad()
def compute_lambda_returns(
    rew: Tensor,
    end: Tensor,
    trunc: Tensor,
    val_bootstrap: Tensor,
    gamma: float,
    lambda_: float,
    tau: Optional[Tensor] = None,
    clip: bool = True,
) -> Tensor:
    assert rew.ndim == 2 and rew.size() == end.size() == trunc.size() == val_bootstrap.size()

    rew = rew.sign() if clip else rew.float()  # clip reward (A4 dG uses the unclipped expected reward)

    end_or_trunc = (end + trunc).clip(max=1)
    not_end = 1 - end
    not_trunc = 1 - trunc

    lam = lambda_ if tau is None else lambda_ * tau  # lambda_t = lambda x tau_t: the recursion compounds it along the rollout
    lambda_returns = rew + not_end * gamma * (not_trunc * (1 - lam) + trunc) * val_bootstrap

    if lambda_ == 0:
        return lambda_returns

    last = val_bootstrap[:, -1]
    for t in reversed(range(rew.size(1))):
        lam_t = lam if tau is None else lam[:, t]
        lambda_returns[:, t] += end_or_trunc[:, t].logical_not() * gamma * lam_t * last
        last = lambda_returns[:, t]

    return lambda_returns
