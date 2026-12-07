# RESULT A22: cheap ceilings and kill tests for inference-time uses of the self-check (exploratory, report-only, nothing picked)
**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A22). Offline proxy (critic-target error of a fixed final agent), not agent score.**
Plan: saver_atari/PLAN.md A22 (commit 48cb7b0, 2026-12-07T14:47:44+04:00), filed before any of these numbers or this script existed. Job 463942 on cn-11, 2026-12-07T14:51:53+0400, log joblogs/a22_463942.out; repo commit 33ee923.
Script saver_atari/a22_inference.py sha256 0c99badff3aebd0252591279b20f3117005a03d25a13cc86ac0f5062dae1993b; a21_diamondbase.py header (sha256 c6fa313b550ce3d4d508714f5f52e8f05050e4468504c429c3244fb86792d118), a18_audit.py
(sha256 fd198b744d58d2a101fb163094e3484315d72153d6358aaede9f547fb016b24c) block() and tools() and a16_steploc.py load/retall/top run unchanged. Python /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python, numpy 1.26.0.
Data (stored arrays, nothing new generated): the A18 blocks in /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2,
qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz; one sanity file qbert_a15dev/report_a15.json. No agent log, wandb or runs/ file was read.
Unit: e^m_k = |G^m_k - T_k| in sign-clipped reward points (lower is better), m = A (plain DIAMOND, epoch-1000 current denoiser) or WE (its weight
average); G^m = lambda-return of m's sampled sign reward on its own critic values, T = lambda-return of the true sign rewards on V_real; gamma 0.985,
lambda 0.95, H 15. Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets; changes are paired on the same draws.
New draws: rng 20261211. In the live block A, WE and T are the Qbert fresh arrays, so (a)-(c) are not repeated there.

## Pre-registered lines (exploratory readings, fixed in A22 before the run)
- (a) kill line, pooled |signed| / |abs| < 0.2 means calibration is dead in that cell. Qbert fresh: dead (|ratio| < 0.2): A all steps (+0.13), WE event steps (+0.04); not dead: A event steps (-0.22), A non-event steps (+0.24), WE non-event steps (+0.24), WE all steps (+0.20). Krull K2: dead (|ratio| < 0.2): A non-event steps (-0.19), WE non-event steps (-0.17); not dead: A event steps (-0.29), A all steps (-0.24), WE event steps (-0.24), WE all steps (-0.21).
- (b) no line: an interval that includes 0 means not shown (table below).
- (c) kill line: ensemble vs WE on Qbert fresh +4.7% [-5.7, +17.2]: interval not below 0, the ensemble is dead. Krull K2 -0.7% [-3.1, +1.7].
- (d) go/no-go line: charged area vs |G|: dG Qbert fresh -0.9% [-4.5, +1.5]; dG Krull K2 -4.2% [-7.4, -1.0]; h Qbert fresh -2.2% [-4.9, +0.2]; h Krull K2 -3.2% [-5.7, -1.0]. NO-GO: neither dG nor h beats |G| on both blocks; no 26-game abstention analysis.

## Sanity (run first; every line must pass before any A22 number is printed or written)
- Qbert DEV: mean e^WE 0.6289634; reference 0.6290000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert DEV: max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Qbert DEV: mean e^A 0.7974455; reference 0.7974000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Qbert DEV: max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS
- Qbert DEV: event-window AUROC of h (WE, A15 label, win() score) 0.9072397; reference 0.9072397 (qbert_a15dev/report_a15.json, tolerance 1e-06): PASS
- Qbert DEV: share of event windows 0.5081250; reference 0.5081250 (qbert_a15dev/report_a15.json, tolerance 1e-06): PASS
- Qbert fresh: mean e^WE 0.6956061; reference 0.6956000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert fresh: max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Qbert fresh: mean e^A 0.8223629; reference 0.8224000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Qbert fresh: max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS
- Qbert fresh: dG AP vs oracle top 31% 0.6000230; reference 0.6000000 (RESULT_a18_audit.md, tolerance 0.001): PASS
- Boxing fresh: mean e^WE 0.8277566; reference 0.8278000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Boxing fresh: max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Boxing fresh: mean e^A 0.9263096; reference 0.9263000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Boxing fresh: max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS
- Krull K1: mean e^WE 2.4878760; reference 2.4879000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Krull K1: max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Krull K1: mean e^A 2.6360097; reference 2.6360000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Krull K1: max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS
- Krull K2: mean e^WE 2.4601905; reference 2.4602000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Krull K2: max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Krull K2: mean e^A 2.6025608; reference 2.6026000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Krull K2: max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS
- Krull K2: dG AP vs oracle top 31% 0.5389879; reference 0.5390000 (RESULT_a18_audit.md, tolerance 0.001): PASS
- Qbert fresh, live dG form (A16n): mean e^WE 0.6956061; reference 0.6956000 (RESULT_a18_audit.md, tolerance 0.0001): PASS
- Qbert fresh, live dG form (A16n): max |rebuilt e^WE - A18 e_k| 0.0000000; reference 0.0000000 (a16_steploc.load, tolerance 1e-09): PASS
- Qbert fresh, live dG form (A16n): mean e^A 0.8223629; reference 0.8224000 (RESULT_a21_diamondbase.md, tolerance 0.0001): PASS
- Qbert fresh, live dG form (A16n): max |e^A - a21 amain()| 0.0000000; reference 0.0000000 (a21_diamondbase.amain, tolerance 1e-09): PASS

## (a) Signed bias of the imagined return: d = G_k - T_k
Event step = true sign reward nonzero at step k. Signed = mean d, abs = mean |d| (raw reward points); ratio = sum d / sum |d| pooled over the 15
horizon steps (+1 = all error is over-estimate, -1 = all under-estimate, 0 = no bias). Per-step columns are point values for k = 0..14.

### Qbert DEV

| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |
|---|---|---|---|---|---|---|---|---|
| A, event steps | 0.090 | -0.572 [-2.047, 1.077] | 2.308 [1.442, 3.390] | -0.248 [-0.851, 0.370] | no | 7 | +0.19 +0.05 +0.11 +0.01 -0.00 -0.15 -0.17 -0.23 -0.22 -0.23 -0.34 -0.49 -0.41 -0.46 -0.59 | +0.229 +0.078 +0.196 +0.011 -0.009 -0.328 -0.358 -0.537 -0.560 -0.626 -0.962 -1.492 -1.208 -1.189 -1.843 |
| A, non-event steps | 0.910 | 0.029 [-0.151, 0.243] | 0.648 [0.427, 0.882] | 0.045 [-0.315, 0.301] | yes | 15 | +0.08 +0.10 +0.06 +0.08 +0.06 +0.08 +0.07 +0.07 +0.04 +0.01 +0.02 +0.06 -0.01 -0.03 +0.03 | +0.043 +0.055 +0.036 +0.047 +0.038 +0.053 +0.048 +0.047 +0.025 +0.004 +0.015 +0.043 -0.008 -0.024 +0.021 |
| A, all steps | 1.000 | -0.025 [-0.279, 0.225] | 0.797 [0.608, 0.984] | -0.031 [-0.405, 0.262] | yes | 15 | +0.10 +0.09 +0.07 +0.06 +0.04 +0.03 +0.01 -0.01 -0.03 -0.06 -0.08 -0.11 -0.13 -0.15 -0.17 | +0.060 +0.057 +0.050 +0.044 +0.034 +0.020 +0.009 -0.007 -0.028 -0.048 -0.071 -0.093 -0.111 -0.132 -0.152 |
| WE, event steps | 0.090 | -0.027 [-0.846, 1.009] | 1.568 [0.966, 2.403] | -0.017 [-0.616, 0.480] | yes | 6 | +0.52 +0.36 +0.29 +0.32 +0.28 +0.03 +0.10 -0.00 +0.03 +0.17 -0.14 -0.26 -0.31 -0.30 -0.46 | +0.445 +0.386 +0.381 +0.436 +0.347 +0.045 +0.157 -0.006 +0.052 +0.258 -0.259 -0.513 -0.643 -0.516 -0.961 |
| WE, non-event steps | 0.910 | 0.038 [-0.071, 0.151] | 0.536 [0.346, 0.744] | 0.071 [-0.178, 0.232] | yes | 15 | +0.02 +0.03 +0.03 +0.03 +0.03 +0.08 +0.05 +0.08 +0.06 +0.01 +0.08 +0.11 +0.13 +0.10 +0.18 | +0.008 +0.015 +0.013 +0.013 +0.018 +0.042 +0.029 +0.042 +0.033 +0.009 +0.044 +0.066 +0.074 +0.062 +0.103 |
| WE, all steps | 1.000 | 0.032 [-0.105, 0.171] | 0.629 [0.445, 0.816] | 0.051 [-0.204, 0.258] | yes | 15 | +0.10 +0.10 +0.09 +0.09 +0.08 +0.07 +0.07 +0.06 +0.05 +0.04 +0.03 +0.02 +0.02 +0.01 +0.01 | +0.048 +0.049 +0.047 +0.048 +0.048 +0.043 +0.042 +0.038 +0.035 +0.030 +0.018 +0.015 +0.012 +0.009 +0.005 |

### Qbert fresh

| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |
|---|---|---|---|---|---|---|---|---|
| A, event steps | 0.090 | -0.469 [-1.632, 1.048] | 2.113 [1.416, 3.048] | -0.222 [-0.785, 0.384] | no | 8 | +0.13 -0.18 +0.02 -0.13 -0.10 -0.17 -0.11 -0.04 -0.36 -0.29 -0.30 -0.26 -0.30 -0.48 -0.42 | +0.208 -0.264 +0.036 -0.231 -0.175 -0.373 -0.226 -0.088 -0.876 -0.702 -0.757 -0.679 -0.659 -1.203 -0.996 |
| A, non-event steps | 0.910 | 0.167 [-0.014, 0.378] | 0.695 [0.393, 1.041] | 0.240 [-0.029, 0.410] | no | 4 | +0.24 +0.31 +0.25 +0.29 +0.26 +0.29 +0.24 +0.21 +0.30 +0.26 +0.25 +0.20 +0.17 +0.19 +0.16 | +0.142 +0.191 +0.165 +0.190 +0.184 +0.197 +0.173 +0.151 +0.216 +0.190 +0.180 +0.142 +0.125 +0.142 +0.118 |
| A, all steps | 1.000 | 0.110 [-0.110, 0.317] | 0.822 [0.544, 1.127] | 0.134 [-0.170, 0.353] | yes | 12 | +0.22 +0.22 +0.21 +0.20 +0.19 +0.18 +0.16 +0.15 +0.14 +0.12 +0.10 +0.08 +0.06 +0.03 +0.02 | +0.148 +0.151 +0.153 +0.153 +0.152 +0.146 +0.137 +0.130 +0.120 +0.109 +0.092 +0.071 +0.050 +0.028 +0.014 |
| WE, event steps | 0.090 | 0.074 [-0.638, 1.129] | 1.665 [1.039, 2.532] | 0.045 [-0.472, 0.491] | yes | 10 | +0.52 +0.10 +0.43 +0.15 +0.33 +0.15 +0.18 +0.19 -0.16 -0.08 -0.10 -0.02 -0.07 -0.23 -0.22 | +0.650 +0.135 +0.514 +0.206 +0.452 +0.245 +0.315 +0.318 -0.279 -0.143 -0.208 -0.041 -0.125 -0.462 -0.409 |
| WE, non-event steps | 0.910 | 0.146 [0.038, 0.255] | 0.600 [0.383, 0.835] | 0.243 [0.078, 0.372] | no | 3 | +0.16 +0.26 +0.18 +0.24 +0.19 +0.23 +0.22 +0.20 +0.29 +0.27 +0.28 +0.25 +0.25 +0.29 +0.29 | +0.077 +0.131 +0.098 +0.132 +0.111 +0.136 +0.129 +0.129 +0.185 +0.173 +0.179 +0.156 +0.169 +0.192 +0.190 |
| WE, all steps | 1.000 | 0.139 [0.013, 0.269] | 0.696 [0.502, 0.895] | 0.200 [0.021, 0.379] | no | 7 | +0.23 +0.23 +0.23 +0.22 +0.22 +0.22 +0.21 +0.20 +0.20 +0.19 +0.19 +0.18 +0.18 +0.17 +0.17 | +0.123 +0.131 +0.136 +0.139 +0.143 +0.146 +0.146 +0.146 +0.145 +0.145 +0.143 +0.139 +0.140 +0.136 +0.134 |

### Boxing fresh

| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |
|---|---|---|---|---|---|---|---|---|
| A, event steps | 0.173 | -0.548 [-1.001, -0.287] | 0.832 [0.467, 1.369] | -0.659 [-0.830, -0.464] | no | 0 | -0.59 -0.52 -0.53 -0.55 -0.60 -0.64 -0.74 -0.56 -0.69 -0.63 -0.80 -0.70 -0.76 -0.69 -0.73 | -0.366 -0.321 -0.357 -0.403 -0.444 -0.516 -0.613 -0.477 -0.671 -0.552 -0.768 -0.664 -0.780 -0.615 -0.672 |
| A, non-event steps | 0.827 | -0.517 [-0.886, -0.228] | 0.946 [0.626, 1.240] | -0.547 [-0.796, -0.252] | no | 0 | -0.45 -0.48 -0.50 -0.53 -0.54 -0.55 -0.55 -0.58 -0.57 -0.59 -0.56 -0.57 -0.56 -0.57 -0.56 | -0.344 -0.389 -0.427 -0.468 -0.503 -0.525 -0.535 -0.588 -0.568 -0.610 -0.574 -0.589 -0.557 -0.564 -0.523 |
| A, all steps | 1.000 | -0.523 [-0.897, -0.252] | 0.926 [0.593, 1.257] | -0.564 [-0.800, -0.289] | no | 0 | -0.47 -0.48 -0.50 -0.53 -0.55 -0.57 -0.57 -0.58 -0.59 -0.60 -0.60 -0.60 -0.59 -0.59 -0.59 | -0.348 -0.377 -0.415 -0.456 -0.493 -0.524 -0.548 -0.568 -0.586 -0.600 -0.607 -0.602 -0.594 -0.573 -0.549 |
| WE, event steps | 0.173 | -0.487 [-0.893, -0.216] | 0.745 [0.373, 1.286] | -0.654 [-0.761, -0.541] | no | 0 | -0.50 -0.51 -0.47 -0.58 -0.62 -0.55 -0.75 -0.53 -0.72 -0.62 -0.76 -0.72 -0.81 -0.70 -0.76 | -0.256 -0.281 -0.286 -0.365 -0.426 -0.368 -0.546 -0.412 -0.626 -0.526 -0.615 -0.599 -0.701 -0.606 -0.675 |
| WE, non-event steps | 0.827 | -0.454 [-0.716, -0.237] | 0.845 [0.525, 1.123] | -0.537 [-0.702, -0.383] | no | 0 | -0.39 -0.41 -0.46 -0.48 -0.51 -0.55 -0.53 -0.57 -0.56 -0.59 -0.58 -0.59 -0.57 -0.60 -0.60 | -0.262 -0.296 -0.343 -0.380 -0.414 -0.464 -0.464 -0.518 -0.501 -0.537 -0.537 -0.542 -0.517 -0.534 -0.500 |
| WE, all steps | 1.000 | -0.459 [-0.732, -0.235] | 0.828 [0.492, 1.145] | -0.555 [-0.710, -0.410] | no | 0 | -0.40 -0.42 -0.46 -0.50 -0.52 -0.55 -0.56 -0.57 -0.58 -0.59 -0.60 -0.61 -0.61 -0.62 -0.63 | -0.261 -0.294 -0.333 -0.377 -0.416 -0.448 -0.478 -0.499 -0.523 -0.535 -0.550 -0.552 -0.548 -0.547 -0.530 |

### Krull K1

| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |
|---|---|---|---|---|---|---|---|---|
| A, event steps | 0.491 | -0.806 [-1.215, -0.474] | 2.696 [2.412, 3.009] | -0.299 [-0.432, -0.177] | no | 0 | -0.24 -0.24 -0.20 -0.25 -0.28 -0.28 -0.29 -0.31 -0.29 -0.29 -0.34 -0.33 -0.35 -0.37 -0.36 | -0.537 -0.550 -0.484 -0.640 -0.711 -0.758 -0.788 -0.902 -0.850 -0.846 -0.981 -0.950 -0.987 -1.070 -1.037 |
| A, non-event steps | 0.509 | -0.658 [-1.027, -0.297] | 2.578 [2.318, 2.841] | -0.255 [-0.390, -0.117] | no | 3 | -0.30 -0.31 -0.36 -0.31 -0.30 -0.30 -0.29 -0.27 -0.28 -0.28 -0.23 -0.22 -0.19 -0.14 -0.13 | -0.568 -0.631 -0.783 -0.708 -0.718 -0.750 -0.782 -0.706 -0.777 -0.787 -0.652 -0.656 -0.570 -0.416 -0.363 |
| A, all steps | 1.000 | -0.731 [-1.066, -0.441] | 2.636 [2.414, 2.863] | -0.277 [-0.398, -0.164] | no | 0 | -0.27 -0.27 -0.28 -0.28 -0.29 -0.29 -0.29 -0.29 -0.29 -0.29 -0.28 -0.27 -0.27 -0.26 -0.24 | -0.553 -0.591 -0.637 -0.675 -0.714 -0.754 -0.785 -0.803 -0.813 -0.816 -0.812 -0.798 -0.772 -0.742 -0.697 |
| WE, event steps | 0.491 | -0.669 [-0.902, -0.431] | 2.493 [2.260, 2.786] | -0.268 [-0.362, -0.174] | no | 3 | -0.20 -0.20 -0.16 -0.20 -0.21 -0.21 -0.25 -0.28 -0.26 -0.26 -0.32 -0.31 -0.35 -0.37 -0.36 | -0.419 -0.420 -0.352 -0.456 -0.494 -0.529 -0.629 -0.736 -0.705 -0.703 -0.872 -0.843 -0.924 -0.995 -0.959 |
| WE, non-event steps | 0.509 | -0.568 [-0.914, -0.249] | 2.483 [2.206, 2.755] | -0.229 [-0.368, -0.103] | no | 3 | -0.25 -0.26 -0.31 -0.28 -0.28 -0.29 -0.26 -0.24 -0.26 -0.27 -0.21 -0.21 -0.16 -0.12 -0.10 | -0.443 -0.512 -0.654 -0.628 -0.662 -0.709 -0.669 -0.612 -0.680 -0.709 -0.565 -0.575 -0.467 -0.335 -0.287 |
| WE, all steps | 1.000 | -0.617 [-0.863, -0.378] | 2.488 [2.267, 2.721] | -0.248 [-0.352, -0.149] | no | 0 | -0.22 -0.23 -0.24 -0.24 -0.25 -0.25 -0.26 -0.26 -0.26 -0.26 -0.26 -0.26 -0.25 -0.24 -0.23 | -0.431 -0.466 -0.506 -0.544 -0.579 -0.621 -0.649 -0.673 -0.692 -0.706 -0.714 -0.704 -0.689 -0.664 -0.621 |

### Krull K2

| Copy, steps | share of steps | signed, raw | abs, raw | ratio | dead (< 0.2) | steps of 15 with abs(ratio) < 0.2 | ratio per step k = 0..14 | signed per step k = 0..14 |
|---|---|---|---|---|---|---|---|---|
| A, event steps | 0.489 | -0.800 [-1.043, -0.571] | 2.734 [2.357, 3.145] | -0.293 [-0.368, -0.214] | no | 2 | -0.18 -0.20 -0.20 -0.20 -0.25 -0.25 -0.27 -0.29 -0.32 -0.34 -0.35 -0.34 -0.38 -0.37 -0.35 | -0.380 -0.445 -0.469 -0.477 -0.639 -0.644 -0.760 -0.850 -1.000 -1.053 -1.091 -1.056 -1.123 -1.075 -0.975 |
| A, non-event steps | 0.511 | -0.466 [-0.784, -0.168] | 2.477 [2.128, 2.870] | -0.188 [-0.321, -0.068] | yes | 7 | -0.33 -0.30 -0.30 -0.32 -0.27 -0.28 -0.26 -0.23 -0.18 -0.15 -0.12 -0.11 -0.05 -0.04 -0.04 | -0.623 -0.629 -0.681 -0.738 -0.654 -0.692 -0.633 -0.574 -0.445 -0.384 -0.308 -0.282 -0.139 -0.113 -0.107 |
| A, all steps | 1.000 | -0.629 [-0.821, -0.433] | 2.603 [2.300, 2.921] | -0.242 [-0.322, -0.163] | no | 1 | -0.25 -0.25 -0.25 -0.26 -0.26 -0.26 -0.26 -0.26 -0.26 -0.25 -0.24 -0.23 -0.22 -0.20 -0.18 | -0.500 -0.538 -0.576 -0.610 -0.646 -0.669 -0.694 -0.708 -0.714 -0.707 -0.693 -0.660 -0.623 -0.576 -0.525 |
| WE, event steps | 0.489 | -0.624 [-0.853, -0.392] | 2.552 [2.199, 2.936] | -0.244 [-0.329, -0.156] | no | 5 | -0.12 -0.13 -0.16 -0.12 -0.18 -0.20 -0.23 -0.26 -0.29 -0.29 -0.32 -0.30 -0.34 -0.33 -0.29 | -0.235 -0.269 -0.335 -0.280 -0.422 -0.485 -0.602 -0.698 -0.818 -0.834 -0.932 -0.882 -0.941 -0.900 -0.754 |
| WE, non-event steps | 0.511 | -0.414 [-0.799, -0.071] | 2.372 [2.034, 2.745] | -0.175 [-0.341, -0.031] | yes | 7 | -0.30 -0.28 -0.27 -0.32 -0.28 -0.26 -0.23 -0.21 -0.16 -0.15 -0.09 -0.10 -0.04 -0.03 -0.05 | -0.543 -0.569 -0.582 -0.698 -0.629 -0.615 -0.553 -0.492 -0.387 -0.363 -0.231 -0.243 -0.113 -0.084 -0.124 |
| WE, all steps | 1.000 | -0.517 [-0.770, -0.254] | 2.460 [2.158, 2.768] | -0.210 [-0.323, -0.104] | no | 3 | -0.20 -0.21 -0.21 -0.22 -0.23 -0.23 -0.23 -0.23 -0.23 -0.22 -0.21 -0.21 -0.19 -0.18 -0.16 | -0.387 -0.420 -0.459 -0.493 -0.528 -0.552 -0.577 -0.592 -0.596 -0.590 -0.575 -0.555 -0.520 -0.477 -0.428 |

## (b) Calibration ceiling: 1-D maps per trained agent (run) and horizon step
Return map: G_k -> T_k. Reward map: expected imagined reward p(+1) - p(-1) -> true sign reward, then the lambda-return on the copy's own critic values.
Affine = least squares; isotonic = increasing least squares (pool-adjacent-violators). Transfer = fitted on the other block of the same game (Qbert DEV
for Qbert fresh, Krull K1 for Krull K2); oracle = fitted on the block itself (in-sample ceiling, optimistic, more so for isotonic). Cells: raw mean error
over all steps, and the paired change vs the same copy with no calibration and vs WE with no calibration (the bar). The maps use true rewards and V_real:
they are not label-free.

### Qbert DEV, copy A: no calibration 0.7974

| Map | error, raw | change vs A, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.7962 | -0.2% [-0.5, +0.1] | +26.6% [+12.8, +48.3] |
| return map, affine, oracle (fitted on this block) | 1.0349 | +29.8% [+15.4, +47.5] | +64.5% [+42.1, +100.3] |
| reward map, affine, oracle (fitted on this block) | 0.8144 | +2.1% [-0.4, +4.8] | +29.5% [+15.4, +52.9] |
| return map, isotonic, oracle (fitted on this block) | 0.9105 | +14.2% [+2.7, +27.1] | +44.8% [+28.3, +77.8] |
| reward map, isotonic, oracle (fitted on this block) | 0.7924 | -0.6% [-4.4, +2.7] | +26.0% [+13.4, +48.2] |

### Qbert DEV, copy WE: no calibration 0.6290

| Map | error, raw | change vs WE, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.6303 | +0.2% [-0.1, +0.7] | +0.2% [-0.1, +0.7] |
| return map, affine, oracle (fitted on this block) | 0.8013 | +27.4% [+13.8, +43.2] | +27.4% [+13.8, +43.2] |
| reward map, affine, oracle (fitted on this block) | 0.6449 | +2.5% [+0.7, +4.6] | +2.5% [+0.7, +4.6] |
| return map, isotonic, oracle (fitted on this block) | 0.7085 | +12.6% [+3.1, +23.4] | +12.6% [+3.1, +23.4] |
| reward map, isotonic, oracle (fitted on this block) | 0.6324 | +0.6% [-1.7, +2.6] | +0.6% [-1.7, +2.6] |

### Qbert fresh, copy A: no calibration 0.8224

| Map | error, raw | change vs A, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.8204 | -0.2% [-0.6, +0.1] | +17.9% [-4.7, +47.4] |
| return map, affine, transfer from Qbert DEV | 1.0578 | +28.6% [+11.8, +53.8] | +52.1% [+24.0, +85.7] |
| reward map, affine, transfer from Qbert DEV | 0.8313 | +1.1% [-2.9, +5.0] | +19.5% [-1.9, +45.7] |
| return map, isotonic, transfer from Qbert DEV | 1.0382 | +26.2% [+9.7, +52.3] | +49.3% [+27.0, +81.6] |
| reward map, isotonic, transfer from Qbert DEV | 0.8208 | -0.2% [-5.2, +4.7] | +18.0% [-1.8, +42.0] |
| return map, affine, oracle (fitted on this block) | 1.0320 | +25.5% [+13.1, +43.7] | +48.4% [+21.1, +78.5] |
| reward map, affine, oracle (fitted on this block) | 0.8256 | +0.4% [-3.3, +3.7] | +18.7% [-2.2, +44.7] |
| return map, isotonic, oracle (fitted on this block) | 0.9073 | +10.3% [+0.5, +22.2] | +30.4% [+10.0, +54.5] |
| reward map, isotonic, oracle (fitted on this block) | 0.8053 | -2.1% [-6.8, +2.0] | +15.8% [-3.9, +39.1] |

### Qbert fresh, copy WE: no calibration 0.6956

| Map | error, raw | change vs WE, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.6945 | -0.2% [-0.4, +0.1] | -0.2% [-0.4, +0.1] |
| return map, affine, transfer from Qbert DEV | 0.8620 | +23.9% [+11.5, +39.1] | +23.9% [+11.5, +39.1] |
| reward map, affine, transfer from Qbert DEV | 0.7117 | +2.3% [+0.5, +4.0] | +2.3% [+0.5, +4.0] |
| return map, isotonic, transfer from Qbert DEV | 0.8684 | +24.8% [+16.5, +38.9] | +24.8% [+16.5, +38.9] |
| reward map, isotonic, transfer from Qbert DEV | 0.7081 | +1.8% [-0.2, +3.9] | +1.8% [-0.2, +3.9] |
| return map, affine, oracle (fitted on this block) | 0.9132 | +31.3% [+20.1, +48.0] | +31.3% [+20.1, +48.0] |
| reward map, affine, oracle (fitted on this block) | 0.7071 | +1.6% [-0.4, +3.5] | +1.6% [-0.4, +3.5] |
| return map, isotonic, oracle (fitted on this block) | 0.7766 | +11.6% [+4.6, +19.2] | +11.6% [+4.6, +19.2] |
| reward map, isotonic, oracle (fitted on this block) | 0.6950 | -0.1% [-2.2, +2.1] | -0.1% [-2.2, +2.1] |

### Boxing fresh, copy A: no calibration 0.9263

| Map | error, raw | change vs A, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.9263 | -0.0% [-0.2, +0.2] | +11.9% [+1.7, +26.7] |
| return map, affine, oracle (fitted on this block) | 0.7410 | -20.0% [-35.0, -4.2] | -10.5% [-23.4, +5.3] |
| reward map, affine, oracle (fitted on this block) | 0.8797 | -5.0% [-10.7, +0.3] | +6.3% [-1.2, +22.4] |
| return map, isotonic, oracle (fitted on this block) | 0.6552 | -29.3% [-43.6, -14.2] | -20.8% [-31.4, -10.6] |
| reward map, isotonic, oracle (fitted on this block) | 0.8533 | -7.9% [-12.3, -2.8] | +3.1% [-4.3, +18.5] |

### Boxing fresh, copy WE: no calibration 0.8278

| Map | error, raw | change vs WE, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 0.8283 | +0.1% [-0.1, +0.3] | +0.1% [-0.1, +0.3] |
| return map, affine, oracle (fitted on this block) | 0.7104 | -14.2% [-26.4, -1.5] | -14.2% [-26.4, -1.5] |
| reward map, affine, oracle (fitted on this block) | 0.8003 | -3.3% [-7.4, +1.4] | -3.3% [-7.4, +1.4] |
| return map, isotonic, oracle (fitted on this block) | 0.6306 | -23.8% [-34.4, -13.9] | -23.8% [-34.4, -13.9] |
| reward map, isotonic, oracle (fitted on this block) | 0.7823 | -5.5% [-8.8, -1.2] | -5.5% [-8.8, -1.2] |

### Krull K1, copy A: no calibration 2.6360

| Map | error, raw | change vs A, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 2.6333 | -0.1% [-0.2, +0.0] | +5.8% [+1.9, +10.2] |
| return map, affine, oracle (fitted on this block) | 2.9724 | +12.8% [+10.6, +15.4] | +19.5% [+14.8, +24.7] |
| reward map, affine, oracle (fitted on this block) | 2.7487 | +4.3% [+3.2, +5.4] | +10.5% [+6.3, +15.0] |
| return map, isotonic, oracle (fitted on this block) | 2.6073 | -1.1% [-4.5, +2.8] | +4.8% [+0.5, +9.6] |
| reward map, isotonic, oracle (fitted on this block) | 2.6946 | +2.2% [+0.7, +3.9] | +8.3% [+4.3, +12.7] |

### Krull K1, copy WE: no calibration 2.4879

| Map | error, raw | change vs WE, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 2.4858 | -0.1% [-0.2, +0.0] | -0.1% [-0.2, +0.0] |
| return map, affine, oracle (fitted on this block) | 2.8140 | +13.1% [+10.9, +15.7] | +13.1% [+10.9, +15.7] |
| reward map, affine, oracle (fitted on this block) | 2.5972 | +4.4% [+3.5, +5.4] | +4.4% [+3.5, +5.4] |
| return map, isotonic, oracle (fitted on this block) | 2.4938 | +0.2% [-3.0, +4.1] | +0.2% [-3.0, +4.1] |
| reward map, isotonic, oracle (fitted on this block) | 2.5498 | +2.5% [+1.5, +3.5] | +2.5% [+1.5, +3.5] |

### Krull K2, copy A: no calibration 2.6026

| Map | error, raw | change vs A, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 2.5970 | -0.2% [-0.4, -0.1] | +5.6% [+0.6, +10.1] |
| return map, affine, transfer from Krull K1 | 2.9699 | +14.1% [+10.4, +19.5] | +20.7% [+14.0, +29.0] |
| reward map, affine, transfer from Krull K1 | 2.7188 | +4.5% [+3.2, +5.9] | +10.5% [+4.6, +15.9] |
| return map, isotonic, transfer from Krull K1 | 2.8659 | +10.1% [+5.2, +16.8] | +16.5% [+9.2, +25.6] |
| reward map, isotonic, transfer from Krull K1 | 2.6825 | +3.1% [+2.0, +4.1] | +9.0% [+3.3, +14.0] |
| return map, affine, oracle (fitted on this block) | 2.9089 | +11.8% [+9.5, +14.2] | +18.2% [+12.4, +23.5] |
| reward map, affine, oracle (fitted on this block) | 2.7145 | +4.3% [+3.3, +5.4] | +10.3% [+4.8, +15.4] |
| return map, isotonic, oracle (fitted on this block) | 2.5817 | -0.8% [-3.3, +1.9] | +4.9% [-0.0, +9.8] |
| reward map, isotonic, oracle (fitted on this block) | 2.6717 | +2.7% [+1.6, +3.8] | +8.6% [+3.1, +13.4] |

### Krull K2, copy WE: no calibration 2.4602

| Map | error, raw | change vs WE, no calibration | change vs WE, no calibration |
|---|---|---|---|
| expected reward, no calibration (identity reward map) | 2.4586 | -0.1% [-0.2, +0.1] | -0.1% [-0.2, +0.1] |
| return map, affine, transfer from Krull K1 | 2.8181 | +14.5% [+10.9, +20.1] | +14.5% [+10.9, +20.1] |
| reward map, affine, transfer from Krull K1 | 2.5762 | +4.7% [+3.3, +6.3] | +4.7% [+3.3, +6.3] |
| return map, isotonic, transfer from Krull K1 | 2.7474 | +11.7% [+7.0, +18.4] | +11.7% [+7.0, +18.4] |
| reward map, isotonic, transfer from Krull K1 | 2.5410 | +3.3% [+2.0, +4.6] | +3.3% [+2.0, +4.6] |
| return map, affine, oracle (fitted on this block) | 2.7570 | +12.1% [+9.7, +14.6] | +12.1% [+9.7, +14.6] |
| reward map, affine, oracle (fitted on this block) | 2.5703 | +4.5% [+3.5, +5.6] | +4.5% [+3.5, +5.6] |
| return map, isotonic, oracle (fitted on this block) | 2.4678 | +0.3% [-2.2, +2.9] | +0.3% [-2.2, +2.9] |
| reward map, isotonic, oracle (fitted on this block) | 2.5296 | +2.8% [+1.7, +4.0] | +2.8% [+1.7, +4.0] |

## (c) Output-space ensemble: G^ens = (G^A + G^WE) / 2, error over all steps

| Block | WE alone, raw | A alone, raw | ensemble, raw | ensemble vs WE | ensemble vs A | A vs WE |
|---|---|---|---|---|---|---|
| Qbert DEV | 0.6290 | 0.7974 | 0.6821 | +8.4% [+3.3, +17.9] | -14.5% [-21.8, -7.5] | +26.8% [+13.0, +48.5] |
| Qbert fresh | 0.6956 | 0.8224 | 0.7284 | +4.7% [-5.7, +17.2] | -11.4% [-20.9, -1.1] | +18.2% [-4.3, +47.8] |
| Boxing fresh | 0.8278 | 0.9263 | 0.8312 | +0.4% [-6.2, +9.5] | -10.3% [-14.2, -7.3] | +11.9% [+1.8, +26.8] |
| Krull K1 | 2.4879 | 2.6360 | 2.4769 | -0.4% [-2.3, +1.6] | -6.0% [-8.5, -3.8] | +6.0% [+2.0, +10.4] |
| Krull K2 | 2.4602 | 2.6026 | 2.4437 | -0.7% [-3.1, +1.7] | -6.1% [-8.4, -3.7] | +5.8% [+0.8, +10.4] |

## (d) Abstention on event windows (risk-coverage)
Event window = at least one true nonzero reward in its 15 steps (RESULT_a10.md "event windows only"; a10_posthoc.py and eval_a15.py:
(r_true != 0).any(1)). E_w = mean e^WE over the window; an abstained window is charged C_w = mean |V^WE_k - T_k| (A18 lost-data charge). Window score =
largest 3-step mean of the signal (A15). Per run the top round(a x n) event windows by score are dropped, a = 5%..95%. Charged risk = mean over all
event windows of E_w (kept) and C_w (dropped); uncharged risk = mean E_w over kept windows. Area = mean over the 19 rates; changes vs no abstention.
Curves: raw risk at coverage 90 / 80 / 70 / 50 / 30%. Stored arrays: h in all six blocks; dN only in the two Qbert fresh/DEV blocks (skipped elsewhere,
not approximated).

### Qbert DEV
1626 event windows (50.8% of windows; per run 291 317 358 338 322); no abstention E 0.7738; all abstained (critic only) 0.9817.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 0.8881 (+14.8% [+6.6, +28.6]) | -3.0% [-5.7, -0.5] | +0.4% [-3.0, +3.6] | 0.7968 / 0.8214 / 0.8545 / 0.8918 / 0.9317 | 0.8255 (+6.7% [-37.7, +55.9]) | 0.6805 / 0.6249 / 0.6074 / 0.6110 / 0.8207 |
| dN, same model, two noises (2.0x) | 0.9030 (+16.7% [+7.7, +31.3]) | -1.3% [-4.4, +1.5] | +2.1% [-2.2, +6.5] | 0.8193 / 0.8334 / 0.8668 / 0.9149 / 0.9435 | 0.3820 (-50.6% [-62.4, -38.0]) | 0.6050 / 0.5124 / 0.4432 / 0.3141 / 0.2660 |
| dG, shared noise (2.0x) | 0.9147 (+18.2% [+8.7, +34.0]) | -0.0% [-1.9, +2.1] | +3.4% [-0.3, +7.8] | 0.8525 / 0.8673 / 0.8855 / 0.9189 / 0.9468 | 0.4185 (-45.9% [-69.4, -24.0]) | 0.5515 / 0.4392 / 0.4164 / 0.4130 / 0.4175 |
| abs(G) = absG (1.0x) | 0.9151 (+18.3% [+9.2, +34.7]) | 0 (reference) | +3.5% [-0.1, +7.1] | 0.8250 / 0.8636 / 0.8978 / 0.9176 / 0.9546 | 0.9060 (+17.1% [-32.8, +63.5]) | 0.6156 / 0.5340 / 0.5192 / 0.6495 / 0.8864 |
| random (reference) | 0.8844 (+14.3% [+7.3, +27.4]) | -3.4% [-6.6, +0.1] | 0 (reference) | 0.7937 / 0.8299 / 0.8534 / 0.8868 / 0.9159 | 0.6977 (-9.8% [-25.4, +5.2]) | 0.7688 / 0.7873 / 0.7546 / 0.7380 / 0.6252 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 0.7187 (-7.1% [-12.5, -2.5]) | -21.5% [-29.8, -15.1] | -18.7% [-26.3, -12.7] | 0.6870 / 0.6828 / 0.6855 / 0.7004 / 0.7291 | 0.0716 (-90.8% [-93.8, -87.0]) | 0.1855 / 0.1157 / 0.0815 / 0.0468 / 0.0271 |

### Qbert fresh
1595 event windows (49.8% of windows; per run 276 293 354 319 353); no abstention E 0.9255; all abstained (critic only) 1.0800.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 0.9997 (+8.0% [-0.9, +16.6]) | -2.2% [-4.9, +0.2] | +0.7% [-3.6, +4.4] | 0.9417 / 0.9599 / 0.9696 / 0.9882 / 1.0298 | 0.8532 (-7.8% [-48.5, +46.7]) | 0.7842 / 0.7218 / 0.6697 / 0.6245 / 0.7355 |
| dN, same model, two noises (2.0x) | 1.0124 (+9.4% [-1.0, +19.2]) | -0.9% [-3.6, +1.4] | +1.9% [-3.2, +6.8] | 0.9657 / 0.9805 / 0.9816 / 1.0060 / 1.0416 | 0.4416 (-52.3% [-66.1, -35.9]) | 0.7018 / 0.6218 / 0.5003 / 0.4078 / 0.2969 |
| dG, shared noise (2.0x) | 1.0128 (+9.4% [-2.5, +20.2]) | -0.9% [-4.5, +1.5] | +2.0% [-4.5, +7.2] | 0.9407 / 0.9711 / 0.9855 / 1.0190 / 1.0478 | 0.4593 (-50.4% [-70.5, -27.8]) | 0.6121 / 0.5045 / 0.4216 / 0.3959 / 0.4211 |
| abs(G) = absG (1.0x) | 1.0218 (+10.4% [+1.4, +19.9]) | 0 (reference) | +2.9% [-0.7, +7.0] | 0.9551 / 0.9816 / 1.0059 / 1.0267 / 1.0441 | 0.8993 (-2.8% [-46.2, +48.7]) | 0.7059 / 0.5664 / 0.5217 / 0.6588 / 0.8166 |
| random (reference) | 0.9932 (+7.3% [+1.6, +12.8]) | -2.8% [-6.6, +0.7] | 0 (reference) | 0.9314 / 0.9427 / 0.9558 / 0.9831 / 1.0293 | 0.8450 (-8.7% [-27.6, +7.6]) | 0.9201 / 0.9353 / 0.9026 / 0.8603 / 0.8179 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 0.8277 (-10.6% [-19.4, -3.7]) | -19.0% [-25.9, -13.6] | -16.7% [-23.2, -11.5] | 0.7950 / 0.7876 / 0.7899 / 0.8058 / 0.8378 | 0.0819 (-91.2% [-94.0, -87.9]) | 0.2208 / 0.1291 / 0.0911 / 0.0510 / 0.0300 |

### Boxing fresh
2939 event windows (91.8% of windows; per run 557 543 574 633 632); no abstention E 0.8202; all abstained (critic only) 0.7042.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 0.7325 (-10.7% [-15.9, -5.2]) | -10.0% [-13.9, -6.1] | -4.0% [-6.6, -1.6] | 0.7949 / 0.7691 / 0.7453 / 0.7176 / 0.7092 | 0.5477 (-33.2% [-53.4, -23.4]) | 0.7576 / 0.6759 / 0.6132 / 0.5136 / 0.4683 |
| dG, shared noise (2.0x) | 0.7216 (-12.0% [-16.5, -6.7]) | -11.3% [-15.6, -7.4] | -5.4% [-7.8, -3.4] | 0.7734 / 0.7548 / 0.7304 / 0.7053 / 0.6974 | 0.4991 (-39.1% [-67.9, -24.2]) | 0.7269 / 0.6736 / 0.5954 / 0.4955 / 0.3743 |
| abs(G) = absG (1.0x) | 0.8137 (-0.8% [-3.5, +1.8]) | 0 (reference) | +6.7% [+2.2, +11.0] | 0.8252 / 0.8303 / 0.8334 / 0.8245 / 0.8105 | 1.4213 (+73.3% [+44.9, +133.8]) | 0.8892 / 0.9685 / 1.0672 / 1.2718 / 1.5919 |
| random (reference) | 0.7626 (-7.0% [-11.9, -1.0]) | -6.3% [-9.9, -2.1] | 0 (reference) | 0.8114 / 0.7922 / 0.7852 / 0.7617 / 0.7449 | 0.8286 (+1.0% [-7.2, +8.4]) | 0.8246 / 0.8198 / 0.8273 / 0.8296 / 0.8555 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 0.5861 (-28.5% [-33.7, -22.3]) | -28.0% [-33.3, -22.8] | -23.2% [-27.4, -20.5] | 0.6671 / 0.6024 / 0.5682 / 0.5457 / 0.5552 | 0.2365 (-71.2% [-86.0, -63.6]) | 0.5606 / 0.4284 / 0.3308 / 0.1873 / 0.0914 |

### Krull K1
2399 event windows (75.0% of windows; per run 464 472 482 481 500); no abstention E 2.8155; all abstained (critic only) 2.5611.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 2.6901 (-4.5% [-7.1, -1.9]) | -3.2% [-5.2, -1.4] | +0.3% [-1.3, +1.9] | 2.7784 / 2.7690 / 2.7306 / 2.7006 / 2.6498 | 2.3949 (-14.9% [-23.5, -7.2]) | 2.6515 / 2.5697 / 2.5495 / 2.4301 / 2.2630 |
| dG, shared noise (2.0x) | 2.6382 (-6.3% [-9.1, -3.4]) | -5.0% [-7.1, -3.0] | -1.7% [-3.2, -0.1] | 2.7297 / 2.6874 / 2.6694 / 2.6412 / 2.5958 | 2.0780 (-26.2% [-33.0, -18.3]) | 2.5749 / 2.4189 / 2.2783 / 2.0792 / 1.8658 |
| abs(G) = absG (1.0x) | 2.7780 (-1.3% [-3.0, +0.3]) | 0 (reference) | +3.5% [+1.7, +5.6] | 2.8144 / 2.8157 / 2.8201 / 2.8270 / 2.7914 | 5.1765 (+83.9% [+66.8, +101.2]) | 3.0317 / 3.2807 / 3.5512 / 4.4329 / 5.9803 |
| random (reference) | 2.6830 (-4.7% [-6.9, -2.4]) | -3.4% [-5.3, -1.7] | 0 (reference) | 2.7900 / 2.7560 / 2.7489 / 2.6781 / 2.6395 | 2.7664 (-1.7% [-12.4, +9.0]) | 2.8235 / 2.8268 / 2.8334 / 2.7790 / 2.7603 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 2.2484 (-20.1% [-22.6, -17.7]) | -19.1% [-21.0, -17.2] | -16.2% [-17.8, -14.6] | 2.4106 / 2.2648 / 2.1996 / 2.1604 / 2.1868 | 0.6996 (-75.2% [-78.1, -72.1]) | 1.6109 / 1.1701 / 0.8841 / 0.5579 / 0.3458 |

### Krull K2
2394 event windows (74.8% of windows; per run 480 472 476 458 508); no abstention E 2.7715; all abstained (critic only) 2.5379.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 2.6474 (-4.5% [-6.8, -2.3]) | -3.2% [-5.7, -1.0] | +0.0% [-1.4, +1.5] | 2.7497 / 2.7109 / 2.6955 / 2.6501 / 2.5956 | 2.4238 (-12.5% [-19.5, -5.3]) | 2.6672 / 2.6010 / 2.5133 / 2.2601 / 2.3030 |
| dG, shared noise (2.0x) | 2.6199 (-5.5% [-8.5, -2.4]) | -4.2% [-7.4, -1.0] | -1.0% [-2.7, +0.8] | 2.7193 / 2.6823 / 2.6525 / 2.6104 / 2.5693 | 2.0067 (-27.6% [-38.4, -16.8]) | 2.5672 / 2.3902 / 2.2231 / 1.9398 / 1.8311 |
| abs(G) = absG (1.0x) | 2.7359 (-1.3% [-2.5, -0.0]) | 0 (reference) | +3.4% [+1.0, +6.0] | 2.7717 / 2.7733 / 2.7697 / 2.7781 / 2.7639 | 5.0920 (+83.7% [+65.7, +100.0]) | 2.9681 / 3.2246 / 3.5147 / 4.4159 / 5.9761 |
| random (reference) | 2.6470 (-4.5% [-6.8, -2.3]) | -3.2% [-5.7, -1.0] | 0 (reference) | 2.7471 / 2.7108 / 2.6811 / 2.6481 / 2.6133 | 2.7851 (+0.5% [-5.9, +7.5]) | 2.7834 / 2.7273 / 2.7658 / 2.7699 / 2.7827 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 2.1970 (-20.7% [-23.1, -18.3]) | -19.7% [-22.2, -17.0] | -17.0% [-18.8, -15.2] | 2.3552 / 2.2090 / 2.1455 / 2.1071 / 2.1380 | 0.7012 (-74.7% [-78.6, -70.0]) | 1.6351 / 1.1679 / 0.8822 / 0.5558 / 0.3426 |

### Qbert fresh, live dG form (A16n)
1595 event windows (49.8% of windows; per run 276 293 354 319 353); no abstention E 0.9255; all abstained (critic only) 1.0800.

| Score (cost) | charged area, raw (change vs no abstention) | charged area vs abs(G) | charged area vs random | charged risk at 90/80/70/50/30% | uncharged area, raw (change vs no abstention) | uncharged risk at 90/80/70/50/30% |
|---|---|---|---|---|---|---|
| h, reward-head entropy (1.0x) | 0.9997 (+8.0% [-0.9, +16.6]) | -2.2% [-4.9, +0.2] | -0.4% [-3.9, +3.6] | 0.9417 / 0.9599 / 0.9696 / 0.9882 / 1.0298 | 0.8532 (-7.8% [-48.5, +46.7]) | 0.7842 / 0.7218 / 0.6697 / 0.6245 / 0.7355 |
| dN, same model, two noises (2.0x) | 1.0124 (+9.4% [-1.0, +19.2]) | -0.9% [-3.6, +1.4] | +0.8% [-3.2, +5.5] | 0.9657 / 0.9805 / 0.9816 / 1.0060 / 1.0416 | 0.4416 (-52.3% [-66.1, -35.9]) | 0.7018 / 0.6218 / 0.5003 / 0.4078 / 0.2969 |
| dGi, live form (2.0x) | 1.0134 (+9.5% [-2.4, +20.2]) | -0.8% [-4.3, +1.4] | +0.9% [-4.2, +5.9] | 0.9463 / 0.9623 / 0.9819 / 1.0208 / 1.0474 | 0.4627 (-50.0% [-70.7, -26.6]) | 0.6222 / 0.5068 / 0.4199 / 0.4008 / 0.3662 |
| abs(G) = absG (1.0x) | 1.0218 (+10.4% [+1.4, +19.9]) | 0 (reference) | +1.8% [-1.4, +5.8] | 0.9551 / 0.9816 / 1.0059 / 1.0267 / 1.0441 | 0.8993 (-2.8% [-46.2, +48.7]) | 0.7059 / 0.5664 / 0.5217 / 0.6588 / 0.8166 |
| random (reference) | 1.0042 (+8.5% [+1.6, +14.9]) | -1.7% [-5.5, +1.4] | 0 (reference) | 0.9443 / 0.9645 / 0.9727 / 0.9960 / 1.0377 | 0.9138 (-1.3% [-21.6, +26.9]) | 0.9182 / 0.9219 / 0.8954 / 0.9406 / 0.9370 |
| oracle (charged: top E_w - C_w; uncharged: top E_w) | 0.8277 (-10.6% [-19.4, -3.7]) | -19.0% [-25.9, -13.6] | -17.6% [-24.1, -12.2] | 0.7950 / 0.7876 / 0.7899 / 0.8058 / 0.8378 | 0.0819 (-91.2% [-94.0, -87.9]) | 0.2208 / 0.1291 / 0.0911 / 0.0510 / 0.0300 |

## Not computed
- dN on Boxing fresh, Krull K1 and Krull K2: no second-noise A rollout is stored for these blocks (A16n covers Qbert only).
- Per-step intervals in (a): point values only, as pre-registered; intervals are on the pooled cells.

## Limits
Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. T is a window-truncated
lambda-return on V_real. The charge assumes a dropped window leaves the critic at its own value and does not model what the actor loses. The calibration
maps use labels (true rewards and V_real) and the oracle fits are in-sample. Every block was read before (A16, A16k, A16n, A17, A18, A20, A21): this is a
re-score, not a new confirmation. An interval that includes 0 means not shown, not no effect.
