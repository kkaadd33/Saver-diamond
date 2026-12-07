# RESULT A21: SAVER's 31% skip with plain DIAMOND (current weights A) as the imagining model, WE only as the check copy
**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A21). Offline proxy (critic-target error of a fixed final agent), not agent score.**
Plan: saver_atari/PLAN.md A21 (commit bad2542, 2026-12-07T11:53:49+04:00), filed before any of these numbers existed. Job 463527 on cn-11, 2026-12-07T11:55:24+0400, log joblogs/a21_463527.out; repo commit 99b26f6.
Script saver_atari/a21_diamondbase.py sha256 c6fa313b550ce3d4d508714f5f52e8f05050e4468504c429c3244fb86792d118; a18_audit.py (sha256 fd198b744d58d2a101fb163094e3484315d72153d6358aaede9f547fb016b24c) block() and tools() and
a16_steploc.py load/retall/top run unchanged. Python /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python, numpy 1.26.0.
Data (stored arrays, nothing new generated): the A18 blocks in /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2, qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz; one sanity value from qbert_a15dev/report_a15.json. No agent log, wandb or runs/ file was read.
Unit: e^A_k = |G^A_k - T_k| (sign-clipped reward points, lower is better). G^A = lambda-return of the main A rollout (epoch-1000 current denoiser,
same context, actions and noise as WE) with its sampled sign reward (shared draws u) and its critic values V^A; T = lambda-return of the true
sign rewards on V_real, the same single critic run on the real frames (T uses neither V^A nor V^WE, so it is the A18 T unchanged); gamma 0.985,
lambda 0.95, H 15. Masks skip the top 149 of the 480 steps of each 32-window batch (live loss_mask). Kept = mean e^A over kept steps; charged =
mean over ALL steps of e^A_k (kept) and |V^A_k - T_k| (skipped, the A18 lost-data charge). Changes are vs no skip on A (mean e^A over all steps).
Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets; "minus" in points on the same draws. New draws: rng 20261210.

## Sanity (run first; every line must pass before any A21 number is printed or written)
- Qbert DEV: WE per-target error, all steps (A18 unit) 0.6289634; reference 0.6290000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert DEV, main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Qbert DEV, main A: step-0 mean e^A_0 0.6243936; reference 0.6243936 (qbert_a15dev/report_a15.json mean_E.A; RESULT_a15.md l29 0.624, tolerance 1e-06): PASS
- Qbert fresh: WE per-target error, all steps (A18 unit) 0.6956061; reference 0.6956000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert fresh, main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Boxing fresh: WE per-target error, all steps (A18 unit) 0.8277566; reference 0.8278000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Boxing fresh, main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Krull K1: WE per-target error, all steps (A18 unit) 2.4878760; reference 2.4879000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Krull K1, main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Krull K2: WE per-target error, all steps (A18 unit) 2.4601905; reference 2.4602000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Krull K2, main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Qbert fresh, live dG form (A16n): WE per-target error, all steps (A18 unit) 0.6956061; reference 0.6956000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert fresh, live dG form (A16n), main A: max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- Qbert fresh, live dG form (A16n), main Ai (A16n second-noise A rollout): max |T - A18 T| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-06): PASS
- RESULT_a18_audit.md has no A-rollout row; the A15 Qbert DEV step-0 E of A (above) is the only A error printed before for these blocks.
- By construction (asserted per batch): every mask skips 149 steps; the charged-optimal total is at most dG's and random's.
- max |V^A_0 - V_real_0| per row (both are the critic on the last real context frame): Qbert DEV, main A 0.0e+00; Qbert fresh, main A 0.0e+00; Boxing fresh, main A 0.0e+00; Krull K1, main A 0.0e+00; Krull K2, main A 0.0e+00; Qbert fresh, live dG form (A16n), main A 0.0e+00; Qbert fresh, live dG form (A16n), main Ai (A16n second-noise A rollout) 0.0e+00.

## Kept-step and charged error with A as the main rollout: raw (change vs no skip on A) [95%]

| Block, main rollout (flag) | mean e^A, no skip (WE, A18) | dG mask (dGi in the live block): kept | dG mask (dGi in the live block): charged | random 31%: kept | random 31%: charged | charged-optimal 31% (A20 oracle): kept | charged-optimal 31% (A20 oracle): charged | dG (dGi) minus random, charged (points) | dG (dGi) charged, per run |
|---|---|---|---|---|---|---|---|---|---|
| Qbert DEV, main A (dG) | 0.7974 (0.6290) | 0.3586 (-55.0% [-67.9, -41.4]) | 0.7865 (-1.4% [-7.0, +5.0]) | 0.8000 (+0.3% [-1.7, +2.5]) | 0.8228 (+3.2% [+1.3, +5.5]) | 0.4301 (-46.1% [-58.5, -36.6]) | 0.6357 (-20.3% [-27.1, -14.0]) | -4.5 [-8.6, -0.2] | -2.1 +5.3 +1.4 -1.4 -8.8 |
| Qbert fresh, main A (dG) | 0.8224 (0.6956) | 0.3522 (-57.2% [-67.7, -49.1]) | 0.8143 (-1.0% [-10.3, +8.9]) | 0.8204 (-0.2% [-3.0, +2.6]) | 0.8394 (+2.1% [-1.6, +5.9]) | 0.4838 (-41.2% [-50.8, -31.2]) | 0.6607 (-19.7% [-27.1, -11.9]) | -3.1 [-9.0, +3.5] | -3.1 +10.2 +7.7 +2.4 -14.0 |
| Boxing fresh, main A (dG) | 0.9263 (0.8278) | 0.6264 (-32.4% [-60.9, -18.1]) | 0.7941 (-14.3% [-21.8, -7.8]) | 0.9261 (-0.0% [-1.2, +1.4]) | 0.8819 (-4.8% [-9.2, +0.1]) | 0.5286 (-42.9% [-59.7, -33.6]) | 0.5954 (-35.7% [-42.7, -29.4]) | -9.5 [-14.9, -6.4] | -13.9 -3.3 -16.4 -26.9 -21.9 |
| Krull K1, main A (dG) | 2.6360 (2.4879) | 1.9147 (-27.4% [-33.4, -21.9]) | 2.4403 (-7.4% [-9.6, -5.3]) | 2.6233 (-0.5% [-1.8, +0.8]) | 2.5578 (-3.0% [-3.9, -2.0]) | 1.7128 (-35.0% [-39.1, -31.0]) | 2.0017 (-24.1% [-26.2, -22.0]) | -4.5 [-6.2, -2.7] | -5.4 -9.0 -5.5 -9.1 -8.2 |
| Krull K2, main A (dG) | 2.6026 (2.4602) | 1.7987 (-30.9% [-37.6, -24.0]) | 2.4044 (-7.6% [-10.3, -4.5]) | 2.6231 (+0.8% [-0.4, +2.0]) | 2.5230 (-3.1% [-4.1, -1.9]) | 1.6659 (-36.0% [-40.1, -32.1]) | 1.9374 (-25.6% [-28.0, -23.1]) | -4.6 [-6.6, -2.3] | -6.4 -8.9 -9.4 -9.8 -2.7 |
| Qbert fresh, live dG form (A16n), main A (dGi) | 0.8224 (0.6956) | 0.3865 (-53.0% [-63.4, -44.8]) | 0.8228 (+0.1% [-8.2, +9.1]) | 0.8069 (-1.9% [-5.5, +0.9]) | 0.8448 (+2.7% [-0.9, +6.6]) | 0.4838 (-41.2% [-50.8, -31.2]) | 0.6607 (-19.7% [-27.1, -11.9]) | -2.7 [-7.6, +2.8] | -2.4 +10.6 +7.8 +1.7 -11.2 |
| Qbert fresh, live dG form (A16n), main Ai (A16n second-noise A rollout) (dGi) | 0.8300 (0.6956) | 0.3743 (-54.9% [-64.8, -46.3]) | 0.8168 (-1.6% [-9.9, +7.2]) | 0.8471 (+2.1% [-0.3, +4.4]) | 0.8530 (+2.8% [-0.4, +6.3]) | 0.4666 (-43.8% [-53.2, -35.2]) | 0.6644 (-20.0% [-27.3, -12.4]) | -4.4 [-9.8, +1.5] | -2.2 +6.4 +6.8 +0.5 -13.1 |

**Pre-registered decision line (A21): the charged dG-skip change on Qbert fresh, main A, is -1.0% [-10.3, +8.9]. Its 95% interval does not lie below 0: "SAVER skip on plain DIAMOND" is not supported offline on Qbert, and no agent arm is built from this. The interval includes 0: not shown.**

## Limits
Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. The charge assumes a
skipped step leaves the critic at its own value and does not model what the actor loses; one fixed critic, no training feedback. The charged-optimal
mask uses the true target: a ceiling, not a usable signal. T is a window-truncated lambda-return on V_real. In the live block with main A, the A part of
dGi is the second-noise A rollout, not the main one; the main-Ai row is the live form with the roles swapped. Every block was read before (A16, A16k,
A16n, A17, A18, A20): this is a re-score, not a new confirmation.
