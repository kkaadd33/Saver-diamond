# SAVER on DIAMOND

Research code and records for a label-free check of imagined rollouts in the DIAMOND diffusion world model (Atari 100k).

The method in one paragraph: during agent training, each imagined rollout is made twice from the same frames and actions, once with
the current denoiser and once with a weighted average of its recently saved checkpoints. Per step, the check d_G is the absolute
difference of the two imagined returns. The 31% of steps with the largest d_G in each batch get no actor and no critic loss (the
"mask"). The first version (SAVER) instead scored each imagined frame and regenerated the flagged ones. An "arm" is one variant
that we train and compare.

Private repository; the paper is not submitted yet.

Base: the official DIAMOND code, https://github.com/eloialonso/diamond, commit 5bcd159 (MIT licence, kept in `LICENSE` on the
code branches).

## See what we changed in DIAMOND

| What | Link |
|---|---|
| Current method (the mask) | https://github.com/kkaadd33/Saver-diamond/compare/diamond-original...method-current |
| First version (regenerate flagged frames) | https://github.com/kkaadd33/Saver-diamond/compare/diamond-original...method-first-version |

The current method changes 5 source files and adds one test file:

- `src/saver_sampler.py` (new): the samplers for the method and its control arms.
- `src/envs/world_model_env.py`: picks the sampler; the second imagined rollout.
- `src/models/actor_critic.py`: the mask in the actor and critic loss.
- `src/coroutines/env_loop.py`, `src/trainer.py`: small hooks.
- `tests/test_arms.py` (new): logic checks of the arms, CPU, seconds.

## Branches

| Branch | Content |
|---|---|
| `main` | Plans, pre-registration, results, run records, job scripts, paper draft. Our code changes are in `code_saver2_changes/` (current) and `code_saver/` (first version). |
| `diamond-original` | The official DIAMOND code with its own history. Never commit here. |
| `method-current` | `diamond-original` plus one commit: the current method. Runnable code. |
| `method-first-version` | `diamond-original` plus one commit: the first version. |

## Get the code

```
git clone https://github.com/kkaadd33/Saver-diamond.git
cd Saver-diamond
git checkout method-current        # runnable DIAMOND with our changes
```

Install and run as in the official README: `pip install -r requirements.txt`, then
`python src/main.py env.train.id=QbertNoFrameskip-v4 common.devices=0`. No config change is needed.

The variant is chosen by environment variables, read in `src/saver_sampler.py`, `src/envs/world_model_env.py`,
`src/models/actor_critic.py` and
`src/trainer.py`. With none of them set the code runs plain DIAMOND.

- `SAVER_ARM=dgmask`: our method. `SAVER_ARM=averaged`: weight averaging alone. `SAVER_ARM=rndmask`: random mask.
  Older arms `truncate`, `lucid`, `h`, `retry` also exist; any other non-empty value stops with an assert.
- `SAVER_IMAGINATION=1`: the first version. `SAVER_RANDOM_FLAGS=1` with it: random flags instead of the score.
- `SAVER_SNAP_DIR` (optional, default `checkpoints/agent_versions` in the run folder): the saved agent checkpoints that the
  weight average, and the first version's regeneration, are built from.

Run the checks before a change and after it: `PYTHONPATH=src python tests/test_arms.py`. Its first test compares against the
first version and loads `code_saver/src/saver_sampler.py` from the folder next to the checkout, so put the `code_saver/` folder
of `main` beside your clone, or that one test fails.

## Where things are on `main`

- `docs/CLAIMS.md`: every result we state, with its number, source line, status and caveat. Start here.
- `docs/drafts/group_teams_20261209.md`: the last written summary for the group.
- `saver_atari/PLAN_AGENT.md`, `saver_atari/PLAN.md`, `PLAN.md`: the pre-registration. Append-only.
- `RESULT*.md`, `saver_atari/RESULT*.md`: results. `docs/RUNS.md`: one line per run or action.
- `saver_atari/*.py`: offline analysis and gate scripts. `job_*.sh`, `worker.sh`: Slurm jobs for our cluster.
- `paper/`: the ICML 2027 draft. `docs/diff_vs_diamond/`: the same code changes as patch files.

Not in the repository: checkpoints, datasets, logs, wandb folders. They stay on the cluster.

## Rules for changes

1. Work on your own branch, started from `method-current` for code or from `main` for documents. Open a pull request; do not
   push to `main`, `method-current` or `diamond-original`.
2. The pre-registration files are append-only. A new arm, game, test or setting is a dated amendment written before its runs report.
3. Each test has one planned read of its scores, fixed in advance. Scores of runs before that read stay unread (Krull, the new
   games, some Qbert runs). Do not open or print
   their logs or wandb files, and do not add them to the repository.
4. No method, threshold or setting is chosen by final game score.
5. Every number in a text comes from a row of `docs/CLAIMS.md`.
