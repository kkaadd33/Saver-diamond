# A9 result, 4 Nov 2026 (PLAN.md A9)
Run record: job 368653, code saver_atari/eval_saver.py as of 4 Nov 02:58, script saver_atari/job_a9_nfs.sh, seed 20261026 (DEV), 5 runs per game, 1000 windows, hierarchical bootstrap 4000 draws. Reports: saver_atari/a9_reports/. Arrays: khaled_backup/data/.../saver_atari/out/{boxing_a9dev,boxing_a9long,krull_a9}.
Sanity: A and WE equal boxing_v5; Krull A 0.01730 and WE 0.01652 equal the earlier run.

Motion-normalised check, A9.1: FAILED. Rule was lower bound of the gain > 0 on Boxing DEV and Krull.
- Boxing H 15: A 0.816 -> 0.826, gain +0.010 [+0.003, +0.017]; WE 0.781 -> 0.797, gain +0.016 [+0.006, +0.027]
- Krull H 15: A 0.536 -> 0.525, gain -0.011 [-0.024, +0.001]; WE 0.563 -> 0.556, gain -0.007 [-0.017, +0.003]
- Boxing H 30, reported only: A 0.796 -> 0.811, WE 0.793 -> 0.800

Frame-level repair, A9.2: KILLED on DEV. Rule was pick beats WEALL by at least 1.0 point.
- Boxing H 15 LPIPS: A 0.02606, WE 0.02456, FR10 0.02486, FR30 0.02530, RR10 0.02475, RR30 0.02477
- Pick FR10 vs WE +1.2% [-1.2, +3.9]; vs its random control +0.5% [-2.5, +3.9]
- Boxing H 30, reported only: FR10 vs WE -0.3% [-3.9, +3.2]
- Fresh block out/boxing_fresh4 was not run, so it stays unused.
