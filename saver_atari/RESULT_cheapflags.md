# RESULT A17: cheap 1.0x flags vs dG (exploratory, report-only, no pick)
**Exploratory baseline comparison. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A17). Offline proxy, not agent score.**
Plan: saver_atari/PLAN.md A17 (commit 24b00d6, filed before any of these numbers existed). Job 462414 on cn-11, 2026-12-06T22:16:37+0400, log joblogs/a17_cheapflags_462414.out; repo commit cb61560.
Script saver_atari/a17_cheapflags.py sha256 24a8bd53de7d1b4510aa4c9327b5b424680a9504b96d5e499c3c057487b957f7; it runs a16_steploc.py (sha256 82d52a77bd3f14adf1c5563a0185764cd6ab0586cc2fde99c274832ff6c19990) load, retall, top,
hboot_counts, auc_rows and seg_sim unchanged. Python /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python, numpy 1.26.0.
Data (stored arrays, nothing new generated): /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/ qbert_a15dev, qbert_a15fresh, boxing_a15fresh (A16), krull_a16k1, krull_a16k2 (A16k),
qbert_a16n_a15fresh (A16n live dGi), each run0-4.npz. No agent log, wandb or runs/ file was read.
Unit as A16: per-step critic-target error e_k = |G_k - T_k| of the WE rollout (sign-clipped reward points, lower is better). Card 5 = drop
the flagged steps (top x% of the signal per run) from the error; change vs WE in % of the WE per-target error (negative = less error).
"minus dG" = signal change minus dG change at 31%, in percentage points, on the same bootstrap draws (positive = the signal leaves more
error than dG; an interval including 0 means no difference shown). Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108;
A16 analysis rng 20261109 (A16 flags for dG, pr, prfut, random, step unchanged); absG, Gpos and dGi tie-breaks from rng 20261206.
Within-window AUROC: label = top 3 of 15 steps by e_k in the window, mean over windows (0.5 = chance). Within-k AUROC: label = top 10% of
e_k among the run's windows at the same k, mean over runs and k. Error share: share of all e_k on the top 31% of steps (random about 0.31).
G^WE_k = lambda-return of the WE rollout with expected reward p(+1) - p(-1) on the WE critic (the G^WE inside dG). 5 runs x 640 windows x 15 steps per block.

## Sanity (run first; every line must pass before any A17 number is computed)
- Qbert DEV: dG card 5 at 31% vs WE -44.112% (per run -36.7 -59.2 -30.6 -37.5 -54.0); reference -44.1% (RESULT_a16.md): PASS
- Qbert DEV: pr card 5 at 31% vs WE -15.783% (per run -3.0 -40.5 -2.2 -16.2 -15.5); reference -15.8% (joblogs/a16_dev_381249.out l63): PASS
- Qbert fresh: dG card 5 at 31% vs WE -50.874% (per run -47.8 -67.3 -47.8 -67.9 -31.2); reference -50.9% (RESULT_a16.md): PASS
- Boxing fresh: dG card 5 at 31% vs WE -25.318% (per run -25.3 -13.4 -6.8 -82.4 -65.8); reference -25.3% (RESULT_a16.md): PASS
- Krull K1: dG card 5 at 31% vs WE -25.021% (per run -21.8 -28.4 -23.5 -25.4 -26.5); reference -25.0% (RESULT_a16k.md): PASS
- Krull K2: dG card 5 at 31% vs WE -28.545% (per run -38.8 -30.4 -19.6 -34.9 -18.4); reference -28.5% (RESULT_a16k.md): PASS
- Qbert fresh, live dG form (A16n): dGi card 5 at 31% vs WE -48.102% (per run -49.0 -62.7 -45.4 -62.5 -29.2); reference -48.1% (RESULT_a16n.md): PASS

## Qbert DEV: out/qbert_a15dev
3200 windows; bar: WE per-target error 0.6290. Reference for "minus" = dG.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dG at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.623 [0.588, 0.652] | 0.674 | 0.504 | -28.1% [-45.2, -9.6] | +16.0 [+4.2, +33.3] |
| Gpos = G^WE_k (1.0x) | 0.608 [0.578, 0.635] | 0.674 | 0.504 | -28.1% [-45.2, -9.6] | +16.0 [+4.2, +33.3] |
| pr = p(+1)+p(-1) (1.0x) | 0.505 [0.496, 0.514] | 0.599 | 0.419 | -15.8% [-31.7, -3.8] | +28.3 [+17.1, +37.9] |
| prfut, pr summed forward (1.0x) | 0.315 [0.300, 0.330] | 0.596 | 0.423 | -16.3% [-33.9, -3.6] | +27.8 [+12.9, +43.5] |
| dG, shared noise (2.0x, reference) | 0.695 [0.677, 0.712] | 0.752 | 0.614 | -44.1% [-59.2, -30.6] | 0 (reference) |
| random (reference) | 0.503 [0.493, 0.514] | 0.498 | 0.305 | +0.7% [-1.9, +2.8] | +44.8 [+30.8, +60.0] |
| step index (reference) | 0.806 [0.791, 0.820] | 0.499 | 0.346 | -5.2% [-7.3, -3.4] | +38.9 [+25.4, +53.6] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | -22.4% [-37.4, -10.1] | -14.7% [-24.4, -6.8] | -8.1% [-15.6, -2.2] |
| Gpos = G^WE_k (1.0x) | -22.4% [-37.4, -10.1] | -14.7% [-24.4, -6.8] | -8.1% [-15.6, -2.2] |
| pr = p(+1)+p(-1) (1.0x) | -16.1% [-29.4, -7.8] | -7.5% [-14.2, -2.6] | -2.8% [-5.1, -1.2] |
| prfut, pr summed forward (1.0x) | -18.0% [-29.0, -8.9] | -17.3% [-27.9, -9.5] | -6.5% [-10.6, -3.5] |
| dG, shared noise (2.0x, reference) | -28.1% [-44.7, -16.3] | -17.9% [-29.6, -9.5] | -7.8% [-12.6, -4.5] |
| random (reference) | +0.7% [-0.5, +2.0] | -0.1% [-1.2, +0.8] | +0.0% [-0.5, +0.5] |
| step index (reference) | -1.8% [-3.2, -0.6] | -1.0% [-2.0, -0.2] | -0.6% [-1.2, -0.1] |

## Qbert fresh: out/qbert_a15fresh
3200 windows; bar: WE per-target error 0.6956. Reference for "minus" = dG.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dG at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.629 [0.615, 0.644] | 0.690 | 0.574 | -38.3% [-50.4, -24.5] | +12.6 [-0.1, +28.7] |
| Gpos = G^WE_k (1.0x) | 0.612 [0.596, 0.629] | 0.691 | 0.574 | -38.3% [-50.4, -24.5] | +12.6 [-0.1, +28.7] |
| pr = p(+1)+p(-1) (1.0x) | 0.514 [0.503, 0.526] | 0.609 | 0.445 | -19.5% [-40.8, -4.6] | +31.4 [+16.9, +45.0] |
| prfut, pr summed forward (1.0x) | 0.315 [0.301, 0.329] | 0.620 | 0.475 | -23.9% [-43.6, -10.1] | +27.0 [+13.7, +38.8] |
| dG, shared noise (2.0x, reference) | 0.707 [0.681, 0.729] | 0.772 | 0.661 | -50.9% [-66.3, -37.2] | 0 (reference) |
| random (reference) | 0.499 [0.488, 0.509] | 0.510 | 0.325 | -2.1% [-4.6, +0.3] | +48.7 [+35.3, +64.0] |
| step index (reference) | 0.808 [0.795, 0.821] | 0.500 | 0.346 | -5.2% [-7.0, -3.2] | +45.7 [+32.0, +61.4] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | -25.5% [-43.5, -13.8] | -16.8% [-30.1, -8.5] | -7.5% [-18.2, -2.2] |
| Gpos = G^WE_k (1.0x) | -25.5% [-43.5, -13.8] | -16.8% [-30.1, -8.5] | -7.5% [-18.2, -2.2] |
| pr = p(+1)+p(-1) (1.0x) | -18.2% [-35.9, -7.2] | -8.7% [-18.5, -2.7] | -3.9% [-8.5, -1.1] |
| prfut, pr summed forward (1.0x) | -23.2% [-38.6, -12.7] | -19.1% [-34.7, -8.8] | -7.2% [-15.2, -2.1] |
| dG, shared noise (2.0x, reference) | -31.8% [-48.1, -19.3] | -23.0% [-38.0, -12.2] | -12.6% [-23.8, -5.1] |
| random (reference) | -0.7% [-2.2, +0.6] | +0.0% [-0.8, +0.8] | -0.1% [-0.8, +0.4] |
| step index (reference) | -1.6% [-2.4, -0.8] | -0.3% [-0.9, +0.3] | -0.4% [-1.1, +0.0] |

## Boxing fresh: out/boxing_a15fresh
3200 windows; bar: WE per-target error 0.8278. Reference for "minus" = dG.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dG at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.476 [0.423, 0.526] | 0.142 | 0.113 | +28.6% [+22.4, +36.5] | +53.9 [+36.5, +91.2] |
| Gpos = G^WE_k (1.0x) | 0.476 [0.423, 0.526] | 0.142 | 0.113 | +28.6% [+22.4, +36.5] | +53.9 [+36.5, +91.2] |
| pr = p(+1)+p(-1) (1.0x) | 0.537 [0.520, 0.556] | 0.542 | 0.340 | -4.4% [-6.4, -3.0] | +21.0 [+7.4, +49.0] |
| prfut, pr summed forward (1.0x) | 0.352 [0.298, 0.403] | 0.350 | 0.187 | +17.9% [+12.9, +26.4] | +43.2 [+25.8, +81.3] |
| dG, shared noise (2.0x, reference) | 0.673 [0.648, 0.697] | 0.748 | 0.485 | -25.3% [-54.6, -11.5] | 0 (reference) |
| random (reference) | 0.501 [0.494, 0.509] | 0.502 | 0.311 | -0.2% [-1.4, +0.9] | +25.1 [+11.5, +54.0] |
| step index (reference) | 0.731 [0.695, 0.767] | 0.494 | 0.329 | -2.7% [-4.2, -1.7] | +22.6 [+8.8, +51.1] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | +8.1% [+6.8, +9.4] | +3.7% [+2.7, +4.5] | +1.3% [+0.3, +1.8] |
| Gpos = G^WE_k (1.0x) | +8.1% [+6.8, +9.4] | +3.7% [+2.7, +4.5] | +1.3% [+0.3, +1.8] |
| pr = p(+1)+p(-1) (1.0x) | +2.7% [+1.9, +4.1] | +1.3% [+0.9, +1.8] | +0.5% [+0.3, +0.7] |
| prfut, pr summed forward (1.0x) | +6.1% [+5.3, +7.5] | +3.1% [+2.6, +3.8] | +1.3% [+1.1, +1.5] |
| dG, shared noise (2.0x, reference) | -11.6% [-27.0, -4.5] | -7.0% [-16.8, -2.4] | -3.4% [-8.9, -1.1] |
| random (reference) | -0.1% [-0.6, +0.4] | -0.2% [-0.6, +0.2] | +0.1% [-0.1, +0.4] |
| step index (reference) | -0.3% [-1.3, +0.2] | -0.0% [-0.3, +0.3] | +0.0% [-0.2, +0.2] |

## Krull K1: out/krull_a16k1
3200 windows; bar: WE per-target error 2.4879. Reference for "minus" = dG.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dG at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.499 [0.473, 0.526] | 0.312 | 0.148 | +23.5% [+18.6, +28.3] | +48.5 [+41.3, +56.1] |
| Gpos = G^WE_k (1.0x) | 0.482 [0.445, 0.521] | 0.312 | 0.148 | +23.5% [+18.6, +28.3] | +48.5 [+41.3, +56.1] |
| pr = p(+1)+p(-1) (1.0x) | 0.491 [0.479, 0.502] | 0.464 | 0.266 | +6.3% [+2.6, +9.6] | +31.3 [+25.7, +36.9] |
| prfut, pr summed forward (1.0x) | 0.352 [0.326, 0.378] | 0.413 | 0.236 | +10.8% [+6.6, +14.4] | +35.8 [+29.7, +41.7] |
| dG, shared noise (2.0x, reference) | 0.660 [0.643, 0.676] | 0.656 | 0.483 | -25.0% [-29.6, -20.6] | 0 (reference) |
| random (reference) | 0.498 [0.492, 0.505] | 0.499 | 0.309 | +0.1% [-1.7, +1.7] | +25.1 [+20.3, +30.0] |
| step index (reference) | 0.732 [0.712, 0.751] | 0.496 | 0.341 | -4.5% [-5.4, -3.5] | +20.5 [+15.8, +25.5] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | +6.8% [+5.4, +8.3] | +3.3% [+2.5, +4.1] | +1.3% [+0.8, +1.7] |
| Gpos = G^WE_k (1.0x) | +6.8% [+5.4, +8.3] | +3.3% [+2.5, +4.1] | +1.3% [+0.8, +1.7] |
| pr = p(+1)+p(-1) (1.0x) | +1.5% [+0.3, +2.7] | +0.8% [+0.2, +1.4] | +0.3% [-0.0, +0.5] |
| prfut, pr summed forward (1.0x) | +4.2% [+3.0, +5.4] | +2.2% [+1.6, +2.9] | +0.9% [+0.7, +1.2] |
| dG, shared noise (2.0x, reference) | -10.9% [-14.3, -7.9] | -7.2% [-9.8, -4.8] | -4.4% [-6.5, -2.7] |
| random (reference) | +0.1% [-0.7, +0.8] | +0.1% [-0.4, +0.6] | +0.0% [-0.3, +0.3] |
| step index (reference) | -0.8% [-1.3, -0.3] | -0.6% [-1.0, -0.3] | -0.2% [-0.5, +0.1] |

## Krull K2: out/krull_a16k2
3200 windows; bar: WE per-target error 2.4602. Reference for "minus" = dG.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dG at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.491 [0.461, 0.520] | 0.313 | 0.139 | +24.7% [+20.6, +28.8] | +53.3 [+42.4, +63.8] |
| Gpos = G^WE_k (1.0x) | 0.479 [0.446, 0.513] | 0.314 | 0.139 | +24.7% [+20.6, +28.8] | +53.3 [+42.4, +63.8] |
| pr = p(+1)+p(-1) (1.0x) | 0.489 [0.475, 0.502] | 0.457 | 0.265 | +6.5% [+2.4, +10.1] | +35.0 [+25.5, +44.9] |
| prfut, pr summed forward (1.0x) | 0.346 [0.320, 0.371] | 0.408 | 0.229 | +11.7% [+7.6, +15.5] | +40.2 [+30.4, +50.5] |
| dG, shared noise (2.0x, reference) | 0.664 [0.647, 0.681] | 0.683 | 0.507 | -28.5% [-36.9, -20.6] | 0 (reference) |
| random (reference) | 0.501 [0.494, 0.507] | 0.501 | 0.307 | +0.5% [-1.1, +2.0] | +29.1 [+20.6, +37.2] |
| step index (reference) | 0.739 [0.719, 0.759] | 0.508 | 0.343 | -4.8% [-5.7, -3.9] | +23.8 [+15.9, +31.7] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | +6.5% [+5.0, +8.0] | +3.1% [+2.1, +3.9] | +1.0% [+0.5, +1.5] |
| Gpos = G^WE_k (1.0x) | +6.5% [+5.0, +8.0] | +3.1% [+2.1, +3.9] | +1.0% [+0.5, +1.5] |
| pr = p(+1)+p(-1) (1.0x) | +1.5% [+0.5, +2.5] | +0.7% [+0.2, +1.2] | +0.3% [+0.1, +0.6] |
| prfut, pr summed forward (1.0x) | +4.5% [+3.1, +5.8] | +2.3% [+1.5, +3.0] | +0.9% [+0.6, +1.2] |
| dG, shared noise (2.0x, reference) | -12.0% [-15.4, -8.9] | -7.6% [-10.0, -5.5] | -4.7% [-7.1, -2.7] |
| random (reference) | +0.3% [-0.4, +1.1] | -0.1% [-0.5, +0.3] | -0.2% [-0.6, +0.1] |
| step index (reference) | -1.3% [-1.8, -0.9] | -0.4% [-0.7, -0.1] | -0.0% [-0.3, +0.2] |

## Qbert fresh, live dG form (A16n): out/qbert_a15fresh + out/qbert_a16n_a15fresh
3200 windows; bar: WE per-target error 0.6956. Reference for "minus" = dGi.

| Signal (cost) | within-window AUROC | within-k AUROC | error share, top 31% | card 5 at 31%: change vs WE | minus dGi at 31% (points) |
|---|---|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | 0.629 [0.615, 0.644] | 0.690 | 0.574 | -38.3% [-50.4, -24.5] | +9.8 [-2.4, +26.3] |
| Gpos = G^WE_k (1.0x) | 0.612 [0.596, 0.629] | 0.691 | 0.574 | -38.3% [-50.4, -24.5] | +9.8 [-2.4, +26.3] |
| pr = p(+1)+p(-1) (1.0x) | 0.514 [0.503, 0.526] | 0.609 | 0.445 | -19.5% [-40.8, -4.6] | +28.6 [+13.6, +42.5] |
| prfut, pr summed forward (1.0x) | 0.315 [0.301, 0.329] | 0.620 | 0.475 | -23.9% [-43.6, -10.1] | +24.2 [+10.3, +36.6] |
| dGi, live form (2.0x, reference) | 0.708 [0.688, 0.727] | 0.763 | 0.642 | -48.1% [-62.3, -35.0] | 0 (reference) |
| random (reference) | 0.499 [0.488, 0.509] | 0.510 | 0.325 | -2.1% [-4.6, +0.3] | +46.0 [+33.5, +59.9] |
| step index (reference) | 0.808 [0.795, 0.821] | 0.500 | 0.346 | -5.2% [-7.0, -3.2] | +42.9 [+30.1, +57.3] |

| Signal | card 5 at 10% vs WE | at 5% | at 2% |
|---|---|---|---|
| absG = abs(G^WE_k) (1.0x) | -25.5% [-43.5, -13.8] | -16.8% [-30.1, -8.5] | -7.5% [-18.2, -2.2] |
| Gpos = G^WE_k (1.0x) | -25.5% [-43.5, -13.8] | -16.8% [-30.1, -8.5] | -7.5% [-18.2, -2.2] |
| pr = p(+1)+p(-1) (1.0x) | -18.2% [-35.9, -7.2] | -8.7% [-18.5, -2.7] | -3.9% [-8.5, -1.1] |
| prfut, pr summed forward (1.0x) | -23.2% [-38.6, -12.7] | -19.1% [-34.7, -8.8] | -7.2% [-15.2, -2.1] |
| dGi, live form (2.0x, reference) | -29.9% [-44.7, -18.5] | -21.7% [-37.1, -11.2] | -12.2% [-23.6, -4.7] |
| random (reference) | -0.7% [-2.2, +0.6] | +0.0% [-0.8, +0.8] | -0.1% [-0.8, +0.4] |
| step index (reference) | -1.6% [-2.4, -0.8] | -0.3% [-0.9, +0.3] | -0.4% [-1.1, +0.0] |

## Limits
Offline proxy: critic-target error of the epoch-1000 agent; card 5 drops the flagged targets and does not charge for the lost data.
Lower target error has not been shown to raise agent score. The blocks were all read before (A16, A16k, A16n); this is a re-score with
new signals, not a new confirmation. Signal rows other than dGi in the live block equal the Qbert fresh rows (same WE arrays and flags).
