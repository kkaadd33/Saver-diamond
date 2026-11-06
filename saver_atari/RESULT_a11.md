# A11 result (PLAN.md A11): repairing the imagined reward failed on fresh data

Run record: Slurm job 371793, gpu-07, 5 Nov 02:25 to 03:01 (36 min), command `sbatch job_a11.sh`, tree
/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari. eval_a11.py sha256 b16c4368b46b9d95, job_a11.sh aed865bafb904db1.
Job 371642 crashed in the smoke test (KeyError 'pm', my sed missed one line), before any data. Checkpoints: own Qbert and Krull runs, epoch 1000.
Seeds: DEV 20263001 + 1000 p, fresh 20263501 + 1000 p. 3000 windows per block, H 15, gamma 0.985. Reports: a11_reports/.

DEV picked SH30 and advanced: -2.9% vs S, -2.0% vs RND (the bar was -1.0% and -2.0%).

| Fresh, base A, mean E | S (sampled, DIAMOND) | SH30 (repair) | MALL (no check) | Real frames |
|---|---|---|---|---|
| Qbert | 0.389 | 0.382 | 0.391 | 0.033 |
| Krull | 1.176 | 1.185 | 1.179 | 0.204 |

| Fresh test | Qbert | Krull |
|---|---|---|
| H11a SH30 vs S | -1.6% [-3.2, +2.2], p 0.146, fail | +0.7% [-0.2, +1.8], p 0.930, fail |
| H11b SH30 vs RND | -1.4% [-2.5, +1.7], p 0.138, fail | +0.5% [-0.2, +1.4], p 0.916, fail |

Reported, not decision:
- Sampling is not the problem. Expected reward everywhere vs sampled: Qbert +0.6% [-0.8, +2.2], Krull +0.2% [-0.4, +1.0]. My stated reason for A11 was wrong.
- M30 equals MALL to 6 digits: unflagged steps are near-certain, so sampled and expected reward agree there.
- WE vs A on sampled rewards: Qbert -36.1% [-57.7, +5.0], Krull -5.6% [-12.2, +0.5]. Qbert run 4 drives it: A 1.114 against 0.143 to 0.300 for the others.

## Reading
No claim. The head on real frames has about a tenth (Qbert) to a sixth (Krull) of the error, so the error comes from what the rollout draws, and adjusting the read-out cannot remove it.
That is two failed repairs of imagined reward: averaged checkpoints (A10) and adjusted reward (A11). Two-strikes rule: this line is dropped. Next: stop trusting flagged steps in the return (A12).
