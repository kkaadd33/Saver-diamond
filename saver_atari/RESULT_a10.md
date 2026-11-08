# A10 result (PLAN.md A10): check on imagined reward error. Check passed, repair failed.

Run record: Slurm job 369282, gpu-07, 5 Nov 01:04 to 01:56 (52 min), command `sbatch job_a10.sh`, time limit 6 h, tree
/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari. eval_a10.py sha256 5c8289c1d841a4ca, job_a10.sh db1474a8713eb756.
Checkpoints: own Qbert and Krull runs, epoch 1000, 5 runs each. Windows 3000 per block (600 x 5 runs), H 15, gamma 0.985.
Seeds: DEV 20262001 + 1000 p; fresh 20262501 + 1000 p. Not under git: the hashes above are the code record. Reports: a10_reports/.
Unit of E: |imagined discounted reward over 15 steps - true one|, in reward points (rewards are sign-clipped, so -1, 0 or +1 per step).

## Decision
- DEV picked h, the entropy of the reward head on the final frame. Sanity passed.
- A10.1 advanced: AUROC 0.937 [0.907, 0.965], +0.331 [0.293, 0.371] over motion.
- A10.2 did not advance: SV was WORSE than WEALL (+2.4%) and than RND (+0.9%). H10c and H10d were not tested.
- Fresh: H10a and H10b pass Holm in both games, so the pre-registered check claim holds.

| Fresh block, base WE | Qbert | Krull |
|---|---|---|
| AUROC h, worst 30% windows (H10a) | 0.951 [0.930, 0.971] | 0.719 [0.691, 0.745] |
| h minus motion (H10b) | +0.310 [0.272, 0.351] | +0.075 [0.026, 0.124] |
| d, z (M1), motion, LPIPS (needs real frames) | 0.940, 0.728, 0.641, 0.703 | 0.726, 0.586, 0.644, 0.693 |

| Fresh block, mean E | Real frames | A | WE | SNAPALL | A6 (2x compute) |
|---|---|---|---|---|---|
| Qbert | 0.055 | 0.378 | 0.175 | 0.192 | 0.320 |
| Krull | 0.205 | 1.075 | 1.007 | 1.003 | 1.084 |

Reported, not decision:
- SNAPALL vs WE: Qbert +9.8% [-9.7, +44.9], Krull -0.4% [-3.7, +3.0]. The repair does not lower reward error.
- A vs WE: Qbert +116% [+3.6, +268], Krull +6.8% [+1.0, +12.1]. One run drives Qbert: run 4, A 1.222 vs WE 0.281. The other 4 runs: 0.670 vs 0.594 in sum.
- Event steps (with their neighbours): Qbert 19.4% of steps, 63.2% of error. Krull 56.9% of steps, 83.2% of error.

## Post-hoc checks, NOT pre-registered, decide nothing (job 371620, a10_posthoc.py sha256 445037d8e92aa8e7, a10_reports/a10_posthoc.json)
Why: h comes from the same head that makes the error, so a high AUROC could be built in. Qbert / Krull, fresh, base WE:
- Beats "how much reward was imagined": +0.241 [0.213, 0.269] / +0.151 [0.106, 0.199].
- No-event windows are partly built in: there E is just the imagined reward, so that amount alone gets 0.9999 / 0.9991.
- Honest number, event windows only: h 0.917 / 0.606. M1 0.750 / 0.586. Motion 0.520 / 0.480. Krull's gain over M1 is small.
- World-model part (E minus error on real frames): h 0.848 / 0.698, M1 0.704 / 0.587.
- Head's own error on real frames: h 0.896 / 0.757, so h also tracks the head's own weakness, not only the rollout.
- Flagged 30% hold this share of total E: h 77.6% / 49.1%, M1 75.1% / 36.5%, true reward count 57.2% / 45.1%, random 30%. On Qbert M1 is nearly as useful.
- Inside h-flagged windows: E 0.447 / 1.622 against 0.135 / 0.353 on real frames, so most of that error comes from the rollout.
- Per-run AUROC h: Qbert 0.918 to 0.979, Krull 0.669 to 0.741.

## Reading
SAVER's check now finds imagined reward error without labels, on fresh data, in 2 games. Its repair still does nothing for it.
The check is not new science alone: reward-head uncertainty is a known idea, and the claim is an imagination diagnostic. Agent score remains the deciding test.

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.6)
"Its repair still does nothing for it" is too strong. Against plain DIAMOND, repair of all windows lowered mean reward error
(Qbert 0.378 to 0.192, Krull 1.075 to 1.003, fresh block), with no interval computed, and run 4 drives the Qbert drop.
What A10 shows is narrower: the repair does not lower reward error below the averaged model WE (SNAPALL vs WE Qbert +9.8%
[-9.7, +44.9], Krull -0.4% [-3.7, +3.0]), and it repairs all windows, not flagged ones.
