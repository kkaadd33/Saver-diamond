# DIAMOND reproduction: Atari 100k Krull - REPRODUCED (30 Oct 2026)

Rule (PLAN.md A7, fixed 23 Oct before any Krull score was seen): our 5-run mean inside the paper's run range
[7246.9, 9341.0] AND the Welch 95% interval of (ours - paper) includes 0.

| | Runs (final_return_mean, 100 test episodes each) | Mean | SD |
|---|---|---|---|
| Paper (code/results/data/DIAMOND.json) | 9137.3, 7246.9, 8139.0, 9341.0, 9186.5 | 8610.1 | 897.9 |
| Ours | 9252.3, 8682.0, 6963.5, 8334.9, 8491.4 | 8344.8 | 846.6 |

- Difference ours - paper: -265.3, Welch 95% interval [-1538.7, +1008.1] (df 8.0, p = 0.64): includes 0.
- Our mean 8344.8 lies inside [7246.9, 9341.0].
- Verdict: REPRODUCED by the pre-registered rule: consistent with the paper, no significant difference. With 5 runs
  per side the test can only rule out differences larger than about +-1300 points (about 15%).

## Run records
- Code, config, env, protocol: as RESULT.md (official DIAMOND commit 5bcd159, paper hyperparameters,
  env.train.id=KrullNoFrameskip-v4, final test of 100 episodes, epsilon 0, last agent).
- Jobs (runs continued across jobs from per-epoch checkpoints): seed 0: 341326; seed 1: 341330; seed 2: 341960;
  seed 3: worker 343868 (finished Thu 29 Oct 23:23); seed 4: worker 343870 (requeued 29 Oct, finished Fri 30 Oct 02:53).
  Logs: logs/dmd_krull_s<k>_<job>.out (last final_return_mean line).
- Welch test: scipy.stats.ttest_ind(ours, paper, equal_var=False); interval from the Welch df (computed 30 Oct 02:55).
