# A12 result (PLAN.md A12): cutting the imagined return at flagged steps killed on DEV

Run record: Slurm job 371968, gpu-07, 5 Nov 03:13 to 03:25 (12 min), command `sbatch job_a12.sh`, tree
/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari. eval_a12.py sha256 dfb1a0997ca2a5f1, job_a12.sh 22b763f40f86f4e2.
Checkpoints: own Qbert runs, epoch 1000. Seed 20264001 + 1000 p, 3000 windows, H 15, gamma 0.985, lambda 0.95. Reports: a12_reports/.
Unit of E: |imagined lambda-return - the same return on real frames|, in return points, critic on both sides.

DEV picked CUT10, cut on average at step 8.9 of 15. Kill rule fired: no fresh block, seed 20264501 unused.

| DEV Qbert, mean E | S (plain) | CUT10 | RND10 | CUT30 | RND30 | V0 (critic alone) | Real frames |
|---|---|---|---|---|---|---|---|
| Base A | 0.686 | 0.707 | 0.717 | 0.749 | 0.771 | 0.782 | 0.029 |
| Base WE | 0.562 | 0.682 | 0.645 | 0.737 | 0.730 | 0.782 | |

- CUT10 vs S: +3.1% [-9.8, +17.1], needed at most -1.0%. CUT10 vs RND10: -1.3% [-11.5, +10.9], needed at most -2.0%. Both failed.
- V0 vs S: +14.0% [-0.4, +29.5]. Imagining is better than not imagining, even with its errors, so cutting it loses more than it saves.
- WE vs A on S: -18.1% [-35.6, +1.4].

## Reading across A10, A11, A12
Three repairs failed: averaged checkpoints at flagged windows, adjusted reward, cut return. The check still stands (RESULT_a10.md).
One effect repeated in all three blocks without any check: WE, the averaged model used everywhere, is closer than A on Qbert: mean E 0.175 vs 0.378 (A10), 0.249 vs 0.389 (A11), lambda-return 0.562 vs 0.686 (A12). Krull: 1.007 vs 1.075 (A10), 1.111 vs 1.176 (A11).
That effect was reported, not tested, and Qbert run 4 drives much of it. It costs no extra denoiser calls at imagination time. It needs its own pre-registered test.

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.8)
"Imagining is better than not imagining" is not shown: V0 vs S +14.0% [-0.4, +29.5] includes 0. Read: cutting the return
was not shown to help, and not shown to hurt.
