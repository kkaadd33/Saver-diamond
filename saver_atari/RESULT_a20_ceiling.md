# RESULT A20 (a, b): charged ceiling of a 31% skip mask and a reward-share null for the learning-signal share
**Exploratory, report-only: every line below is exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A20). Offline proxy (critic-target error of a fixed final agent), not agent score.**
Plan: saver_atari/PLAN.md A20 (commit d3855b8, 2026-12-07T11:45:20+04:00), filed before any of these numbers existed. Job 463509 on cn-11, 2026-12-07T11:45:50+0400, log joblogs/a20_463509.out; repo commit f4a4ded.
Script saver_atari/a20_ceiling.py sha256 39aaba4afb05201a44640a0249e0216c56606b57986b01e7840d99e2f49bee6c; a18_audit.py (sha256 fd198b744d58d2a101fb163094e3484315d72153d6358aaede9f547fb016b24c) block() and tools() and
a16_steploc.py load/retall/top run unchanged. Python /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python, numpy 1.26.0.
Data (stored arrays, nothing new generated): the A18 blocks in /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/ (qbert_a15dev, qbert_a15fresh, boxing_a15fresh, krull_a16k1, krull_a16k2, qbert_a16n_a15dev, qbert_a16n_a15fresh), run0-4.npz. No agent log, wandb or runs/ file was read.
Unit: e_k = |G_k - T_k| (sign-clipped reward points, lower is better; G = imagined lambda-return with the sampled sign reward and the imagined
critic values V^WE_k, T = lambda-return of the true sign rewards on V_real; gamma 0.985, lambda 0.95, H 15). Charge: a skipped step keeps no target, so
the critic stays at its own value and the step is charged |V^WE_k - T_k|; a kept step keeps e_k. Charged error = mean over ALL steps, raw (change vs no
mask). Every mask flags 31% of the steps of each run; charged-optimal 31% = the top 31% of e_k - |V^WE_k - T_k| (tie-breaks rng 20261209); unconstrained optimum = mean(min(e_k, |V^WE_k - T_k|)).
Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets; "minus" and "excess" in points on the same draws.

## Sanity (run first; every line must pass before any A20 number is printed or written)
- Qbert DEV: top-e_k oracle charged change vs WE (%) +5.877; reference +5.90 (RESULT_a18_audit.md): PASS
- Qbert DEV: dG share of |T - V_real| / 0.31 +1.781; reference +1.78 (RESULT_a16n.md, A16t): PASS
- Qbert fresh: top-e_k oracle charged change vs WE (%) -0.591; reference -0.60 (RESULT_a18_audit.md): PASS
- Qbert fresh: dG share of |T - V_real| / 0.31 +1.866; reference +1.87 (RESULT_a16n.md, A16t): PASS
- Boxing fresh: top-e_k oracle charged change vs WE (%) -23.930; reference -23.90 (RESULT_a18_audit.md): PASS
- Krull K1: top-e_k oracle charged change vs WE (%) -14.383; reference -14.40 (RESULT_a18_audit.md): PASS
- Krull K2: top-e_k oracle charged change vs WE (%) -14.260; reference -14.30 (RESULT_a18_audit.md): PASS
- Qbert fresh, live dG form (A16n): top-e_k oracle charged change vs WE (%) -0.591; reference -0.60 (RESULT_a18_audit.md): PASS
- Qbert fresh, live dG form (A16n): dGi share of |T - V_real| / 0.31 +1.819; reference +1.82 (RESULT_a16n.md, A16t): PASS
- By construction (asserted per run): the charged-optimal 31% total is at most every other 31% mask's, the unconstrained optimum at most that.

## (a) Charged error over all steps: raw (change vs no mask) [95%]

| Block | mean e_k, no mask | dG mask (dGi in the live block) | top-e_k oracle 31% | random 31% | charged-optimal 31% | charged-optimal minus top-e_k oracle (points) | unconstrained optimum (share of steps skipped) |
|---|---|---|---|---|---|---|---|
| Qbert DEV | 0.6290 | 0.7157 (+13.8% [+7.2, +25.3]) | 0.6659 (+5.9% [-2.7, +16.9]) | 0.6758 (+7.4% [+5.1, +11.3]) | 0.5201 (-17.3% [-23.4, -12.1]) | -23.2 [-33.0, -17.2] | 0.5200 (-17.3% [-23.5, -12.1]); 0.326 |
| Qbert fresh | 0.6956 | 0.7676 (+10.4% [+1.0, +18.0]) | 0.6915 (-0.6% [-9.9, +8.0]) | 0.7409 (+6.5% [+3.0, +9.3]) | 0.5674 (-18.4% [-26.3, -11.7]) | -17.8 [-22.7, -14.4] | 0.5674 (-18.4% [-26.3, -11.7]); 0.323 |
| Boxing fresh | 0.8278 | 0.7514 (-9.2% [-12.7, -6.0]) | 0.6297 (-23.9% [-30.0, -15.8]) | 0.8024 (-3.1% [-6.5, +0.3]) | 0.5384 (-35.0% [-39.5, -29.1]) | -11.0 [-17.2, -8.2] | 0.5185 (-37.4% [-43.1, -30.7]); 0.448 |
| Krull K1 | 2.4879 | 2.3652 (-4.9% [-7.3, -2.6]) | 2.1300 (-14.4% [-17.3, -11.3]) | 2.4361 (-2.1% [-3.4, -0.8]) | 1.8978 (-23.7% [-26.1, -21.3]) | -9.3 [-10.6, -8.2] | 1.8809 (-24.4% [-26.9, -21.9]); 0.493 |
| Krull K2 | 2.4602 | 2.3641 (-3.9% [-6.4, -1.2]) | 2.1094 (-14.3% [-16.8, -11.7]) | 2.4084 (-2.1% [-3.0, -1.1]) | 1.8606 (-24.4% [-26.4, -22.4]) | -10.1 [-11.5, -8.8] | 1.8452 (-25.0% [-27.1, -23.0]); 0.486 |
| Qbert fresh, live dG form (A16n) | 0.6956 | 0.7694 (+10.6% [+0.8, +18.2]) | 0.6915 (-0.6% [-9.9, +8.0]) | 0.7409 (+6.5% [+3.0, +9.3]) | 0.5674 (-18.4% [-26.3, -11.7]) | -17.8 [-22.7, -14.4] | 0.5674 (-18.4% [-26.3, -11.7]); 0.323 |

**Pre-registered reading (A20): the charged-optimal 31% mask on Qbert fresh changes the charged error by -18.4% [-26.3, -11.7]. This is -15.0% or lower, so "skip masks are capped on Qbert" is not supported on this proxy.**

## (b) Learning-signal share of the flagged steps vs its reward-share null
Each cell: learning-signal share on the flagged steps [95%] / reward share on the same steps (null) / excess = share minus null, points [95%].
Reading (descriptive): an excess whose interval includes 0 means the share is what the mask's share of reward events gives.

### learning signal |T_k - V_real_k| (A16t / offline.tex definition); null = share of |r_true_k| (true reward events)

| Block | dG mask (dGi in the live block) | top-e_k oracle 31% | random 31% | charged-optimal 31% |
|---|---|---|---|---|
| Qbert DEV | 0.552 [0.478, 0.636] / 0.538 / +1.4 [-5.6, +8.9] | 0.682 [0.579, 0.778] / 0.481 / +20.1 [+14.3, +25.3] | 0.298 [0.281, 0.319] / 0.305 / -0.7 [-2.4, +1.1] | 0.291 [0.246, 0.341] / 0.303 / -1.2 [-5.5, +4.3] |
| Qbert fresh | 0.578 [0.524, 0.654] / 0.542 / +3.6 [-1.0, +8.8] | 0.644 [0.547, 0.742] / 0.481 / +16.3 [+9.3, +22.8] | 0.318 [0.299, 0.336] / 0.294 / +2.4 [+0.3, +4.3] | 0.285 [0.247, 0.336] / 0.329 / -4.3 [-10.2, +2.1] |
| Boxing fresh | 0.402 [0.320, 0.582] / 0.274 / +12.7 [+2.6, +31.9] | 0.453 [0.354, 0.645] / 0.303 / +15.0 [+0.2, +37.7] | 0.309 [0.297, 0.319] / 0.310 / -0.1 [-1.8, +1.6] | 0.253 [0.227, 0.283] / 0.308 / -5.5 [-8.2, -2.4] |
| Krull K1 | 0.455 [0.416, 0.495] / 0.388 / +6.7 [+2.7, +10.7] | 0.658 [0.622, 0.692] / 0.359 / +29.9 [+25.8, +34.2] | 0.308 [0.294, 0.322] / 0.313 / -0.5 [-1.9, +0.9] | 0.347 [0.319, 0.375] / 0.402 / -5.5 [-8.8, -2.2] |
| Krull K2 | 0.487 [0.448, 0.526] / 0.392 / +9.6 [+4.9, +14.0] | 0.647 [0.609, 0.683] / 0.367 / +27.9 [+23.7, +32.1] | 0.306 [0.295, 0.317] / 0.310 / -0.4 [-1.6, +0.9] | 0.334 [0.308, 0.358] / 0.400 / -6.7 [-9.7, -3.7] |
| Qbert fresh, live dG form (A16n) | 0.564 [0.514, 0.629] / 0.538 / +2.6 [-2.3, +7.7] | 0.644 [0.547, 0.742] / 0.481 / +16.3 [+9.3, +22.8] | 0.318 [0.299, 0.336] / 0.294 / +2.4 [+0.3, +4.3] | 0.285 [0.247, 0.336] / 0.329 / -4.3 [-10.2, +2.1] |

### imagined form |G_k - V^WE_k| (the agent's own target minus value); null = share of the sampled imagined |r_k|

| Block | dG mask (dGi in the live block) | top-e_k oracle 31% | random 31% | charged-optimal 31% |
|---|---|---|---|---|
| Qbert DEV | 0.602 [0.539, 0.677] / 0.558 / +4.4 [-2.2, +10.5] | 0.606 [0.544, 0.685] / 0.491 / +11.6 [+7.3, +16.4] | 0.290 [0.271, 0.304] / 0.308 / -1.8 [-4.3, +0.1] | 0.287 [0.224, 0.337] / 0.314 / -2.7 [-7.9, +2.3] |
| Qbert fresh | 0.614 [0.566, 0.676] / 0.564 / +5.0 [+1.3, +9.6] | 0.580 [0.525, 0.650] / 0.501 / +7.9 [+2.9, +14.1] | 0.309 [0.297, 0.322] / 0.298 / +1.1 [-0.6, +2.7] | 0.314 [0.255, 0.382] / 0.334 / -2.0 [-9.1, +4.5] |
| Boxing fresh | 0.453 [0.349, 0.650] / 0.270 / +18.3 [+5.3, +39.0] | 0.542 [0.441, 0.732] / 0.253 / +28.9 [+17.6, +48.1] | 0.313 [0.302, 0.323] / 0.307 / +0.5 [-1.2, +2.3] | 0.501 [0.441, 0.556] / 0.274 / +22.6 [+15.1, +29.3] |
| Krull K1 | 0.535 [0.498, 0.570] / 0.385 / +14.9 [+10.8, +19.3] | 0.618 [0.592, 0.642] / 0.332 / +28.5 [+25.6, +31.4] | 0.312 [0.303, 0.321] / 0.310 / +0.2 [-0.8, +1.1] | 0.545 [0.506, 0.584] / 0.374 / +17.2 [+14.2, +20.1] |
| Krull K2 | 0.550 [0.512, 0.591] / 0.386 / +16.4 [+10.9, +22.1] | 0.630 [0.589, 0.674] / 0.333 / +29.7 [+24.9, +35.0] | 0.309 [0.299, 0.320] / 0.310 / -0.1 [-1.0, +0.9] | 0.537 [0.494, 0.577] / 0.369 / +16.8 [+12.8, +21.0] |
| Qbert fresh, live dG form (A16n) | 0.607 [0.556, 0.674] / 0.559 / +4.8 [+1.0, +9.5] | 0.580 [0.525, 0.650] / 0.501 / +7.9 [+2.9, +14.1] | 0.309 [0.297, 0.322] / 0.298 / +1.1 [-0.6, +2.7] | 0.314 [0.255, 0.382] / 0.334 / -2.0 [-9.1, +4.5] |

## Limits
Offline proxy: critic-target error of a fixed final agent; lower target error has not been shown to raise agent score. The charge assumes a
skipped step leaves the critic at its own value and does not model what the actor loses. The charged-optimal masks use the true target: they are
ceilings, not usable signals. T is a window-truncated lambda-return on V_real (critic bootstrap at the window end).
Every block was read before (A16, A16k, A16n, A17, A18): this is a re-score with new metrics, not a new confirmation. Rows other than the dGi mask
and its excess in the live block equal Qbert fresh.
