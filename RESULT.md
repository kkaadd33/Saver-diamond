# DIAMOND reproduction: Atari 100k Boxing - REPRODUCED (25 Oct 2026)

Rule (PLAN.md, fixed 19 Oct before any run; A2: 5 runs): our 5-run mean inside the paper's run range [71.4, 99.4]
AND the Welch 95% interval of (ours - paper) includes 0.

| | Runs (final_return_mean, 100 test episodes each) | Mean | SD |
|---|---|---|---|
| Paper (code/results/data/DIAMOND.json) | 99.4, 84.0, 97.5, 71.4, 82.2 | 86.9 | 11.6 |
| Ours | 91.05, 89.38, 90.68, 99.69, 98.71 | 93.9 | 4.9 |

- Difference ours - paper: +7.0, Welch 95% interval [-7.2, +21.2] (df 5.4, p = 0.27): includes 0.
- Our mean 93.9 lies inside [71.4, 99.4].
- Verdict: REPRODUCED. Our runs are, if anything, slightly higher and less spread than the paper's; the difference is
  not significant.

## Run records
- Code: official DIAMOND, commit 5bcd159 (paper numbers came from a1311e9; evaluation code identical, PLAN.md A1.4).
- Config: official config/trainer.yaml, env/atari.yaml, agent/default.yaml; overrides: env.train.id=BoxingNoFrameskip-v4,
  common.devices=all, hydra.run.dir, wandb offline. Env: envs/diamond_atari (docs/pip_freeze.txt). A100 40GB, 1 GPU per run.
- Seeds: run labels only; the official code draws an unlogged random seed per run (PLAN.md A1.1), like the paper.
- Data: Atari 100k Boxing collected online by each run (100k environment steps); score = final test of 100 episodes,
  epsilon 0, last agent (official trainer.collect_test(final=True)).
- Jobs (runs continued across jobs from per-epoch checkpoints because of the 3-day wall limit, PLAN.md A4/A6):
  seed 0: 327231 -> 338576; seed 1: 327232 -> 338587; seed 2: 327233 -> 338593; seed 3: 328959 -> 338570;
  seed 4: 328960 -> 338571. Logs: logs/dmd_box_s<k>_<job>.out; per-episode returns + test: docs/result_boxing.json.
- Command to recompute: see the analysis in docs/result_boxing.json (Welch t-test, scipy.stats).
