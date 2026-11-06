# DIAMOND reproduction: Atari 100k Qbert - REPRODUCED (28 Oct 2026)

Rule (PLAN.md A3, fixed 22 Oct before any Qbert score was seen): our 5-run mean inside the paper's run range
[3890.8, 5041.8] AND the Welch 95% interval of (ours - paper) includes 0.

| | Runs (final_return_mean, 100 test episodes each) | Mean | SD |
|---|---|---|---|
| Paper (code/results/data/DIAMOND.json) | 4506.5, 3890.8, 4707.2, 5041.8, 4350.2 | 4499.3 | 427.2 |
| Ours | 4538.5, 4935.0, 4271.5, 4038.5, 4055.0 | 4367.7 | 376.3 |

- Difference ours - paper: -131.6, Welch 95% interval [-720.4, +457.2] (df 7.9, p = 0.62): includes 0.
- Our mean 4367.7 lies inside [3890.8, 5041.8].
- Verdict: REPRODUCED by the pre-registered rule: consistent with the paper, no significant difference. With 5 runs
  per side the test can only rule out differences larger than about +-700 points (about 15%).

## Run records
- Code, config, env, protocol: as RESULT.md (official DIAMOND commit 5bcd159, paper hyperparameters,
  env.train.id=QbertNoFrameskip-v4, final test of 100 episodes, epsilon 0, last agent).
- Jobs (runs continued across jobs from per-epoch checkpoints): seed 0: 331609; seed 1: 331595 -> 338572;
  seed 2: 332477 -> 339148; seed 3: worker 340542 (requeued 27 Oct); seed 4: worker 340682 (requeued 27 Oct).
  Logs: logs/dmd_qbert_s<k>_<job>.out (last final_return_mean line).
- Welch test: scipy.stats.ttest_ind(ours, paper, equal_var=False); interval from the Welch df (computed 28 Oct 13:20).
