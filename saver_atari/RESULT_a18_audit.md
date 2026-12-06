# RESULT A18: open audit items on the stored arrays (exploratory, report-only, no pick)
**Exploratory. Nothing is picked and nothing here is a claim (saver_atari/PLAN.md A18). Offline proxy (critic-target error of the epoch-1000 agent), not agent score.**
Plan: saver_atari/PLAN.md A18 (commit 3646252, filed 2026-12-06T23:13:20+04:00, before any of these numbers existed). Job 462536 on cn-02, 2026-12-06T23:22:43+0400, log joblogs/a18_audit_462536.out; repo commit ed80741.
Script saver_atari/a18_audit.py sha256 fd198b744d58d2a101fb163094e3484315d72153d6358aaede9f547fb016b24c; it runs a16_steploc.py (sha256 82d52a77bd3f14adf1c5563a0185764cd6ab0586cc2fde99c274832ff6c19990) load, retall, top and
hboot_counts unchanged. Python /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python, numpy 1.26.0, scipy 1.15.3.
Data (stored arrays, nothing new generated): /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/ qbert_a15dev, qbert_a15fresh, boxing_a15fresh (A16), krull_a16k1, krull_a16k2 (A16k),
qbert_a16n_a15dev and qbert_a16n_a15fresh (A16n: live dGi and the second-noise A rollout), each run0-4.npz. No agent log, wandb or runs/ file was read.
Unit as A16: e_k = |G_k - T_k| of the WE rollout (sign-clipped reward points, lower is better), flags = top 31% of a signal per run.
Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% in brackets. A16 flags (rng 20261109) for dG, h, pr, prfut, random, step,
oracle; A17 flags (rng 20261206) for absG, Gpos, dGi; dG0, dN, dGinv flags, AP and decile tie-breaks and the tau shuffle from rng 20261207.

## Sanity (run first; every line must pass before any A18 number is computed)
- Qbert DEV: per-step-lambda return with constant lambda repeats e_k, max difference 2.9e-06 (float32 rounding in retall)
- Qbert DEV: dG card 5 at 31% vs WE -44.112% (per run -36.7 -59.2 -30.6 -37.5 -54.0); reference -44.1% (RESULT_a16.md): PASS
- Qbert fresh: per-step-lambda return with constant lambda repeats e_k, max difference 2.9e-06 (float32 rounding in retall)
- Qbert fresh: dG card 5 at 31% vs WE -50.874% (per run -47.8 -67.3 -47.8 -67.9 -31.2); reference -50.9% (RESULT_a16.md): PASS
- Qbert fresh: absG card 5 at 31% vs WE -38.291% (per run -11.0 -50.7 -39.7 -44.1 -36.2); reference -38.3% (RESULT_cheapflags.md l54): PASS
- Boxing fresh: per-step-lambda return with constant lambda repeats e_k, max difference 2.4e-06 (float32 rounding in retall)
- Boxing fresh: dG card 5 at 31% vs WE -25.318% (per run -25.3 -13.4 -6.8 -82.4 -65.8); reference -25.3% (RESULT_a16.md): PASS
- Krull K1: per-step-lambda return with constant lambda repeats e_k, max difference 4.9e-06 (float32 rounding in retall)
- Krull K1: dG card 5 at 31% vs WE -25.021% (per run -21.8 -28.4 -23.5 -25.4 -26.5); reference -25.0% (RESULT_a16k.md): PASS
- Krull K2: per-step-lambda return with constant lambda repeats e_k, max difference 4.9e-06 (float32 rounding in retall)
- Krull K2: dG card 5 at 31% vs WE -28.545% (per run -38.8 -30.4 -19.6 -34.9 -18.4); reference -28.5% (RESULT_a16k.md): PASS
- Qbert fresh, live dG form (A16n): per-step-lambda return with constant lambda repeats e_k, max difference 2.9e-06 (float32 rounding in retall)
- Qbert fresh, live dG form (A16n): dGi card 5 at 31% vs WE -48.102% (per run -49.0 -62.7 -45.4 -62.5 -29.2); reference -48.1% (RESULT_a16n.md): PASS
- dGthr threshold = 0.11782 (69th percentile of dG, Qbert DEV pooled).

## (a) R2 ranking metrics, lost-data charge, and (c) R10 target without critic bootstrap
AP = average precision of the signal's ranking of a run's steps against the oracle label (top 31% of e_k in that run), mean over the 5 runs (chance 0.31,
oracle 1). Precision at 31% = share of flagged steps inside the oracle top 31% (= recall; chance 0.31). Card 5 = mean e_k over kept steps, change vs WE.
Charged = lost-data charge: a flagged step keeps no target, so skipping it leaves the critic at its own value (zero TD error, no gradient); its charged
error is |V^WE_k - T_k|, kept steps keep e_k; mean over ALL steps: raw (change vs WE, no mask). "minus ref" = charged change minus the reference
signal's, in points (positive = worse than the reference). R10 card 5: same drop as card 5 on e0_k = |G0_k - T0_k|, G0/T0 = discounted (gamma 0.985)
sum of the WE sampled / true sign rewards over the rest of the window, no critic.

### Qbert DEV: out/qbert_a15dev (dN: out/qbert_a16n_a15dev)
3200 windows; WE per-target error 0.6290; WE no-bootstrap error e0 0.1287. Reference = dG.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dG (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dG, shared noise (2.0x) | 0.578 [0.525, 0.635] | 0.571 [0.525, 0.614] | -44.1% [-59.2, -30.6] | 0.7157 (+13.8% [+7.2, +25.3]) | 0 (reference) | -65.3% [-81.5, -47.2] |
| dG0, dG with critic values set to 0 (2.0x) | 0.455 [0.418, 0.491] | 0.426 [0.378, 0.469] | -24.8% [-40.3, -10.6] | 0.7124 (+13.3% [+5.2, +26.0]) | -0.5 [-4.9, +4.7] | -73.8% [-86.8, -55.6] |
| dN, same model, two noises (2.0x) | 0.508 [0.462, 0.557] | 0.499 [0.464, 0.535] | -40.8% [-55.5, -29.4] | 0.7008 (+11.4% [+5.6, +20.4]) | -2.4 [-6.4, +0.3] | -49.3% [-59.8, -37.0] |
| dGinv = -dG, inverted (2.0x) | 0.219 [0.200, 0.244] | 0.165 [0.127, 0.213] | +22.9% [+14.1, +31.3] | 0.6595 (+4.9% [+3.4, +6.8]) | -8.9 [-19.5, -2.1] | +30.1% [+18.9, +38.7] |
| dGthr, dG > fixed Qbert-DEV threshold (2.0x), flags 31.0% of steps | same ranking as dG | 0.552 [0.477, 0.668] | -45.4% [-63.9, -29.4] | 0.7247 (+15.2% [+8.6, +25.2]) | +1.4 [-2.1, +6.0] | -62.2% [-79.0, -43.8] |
| absG = abs(G^WE_k) (1.0x) | 0.498 [0.410, 0.602] | 0.441 [0.343, 0.520] | -28.1% [-45.2, -9.6] | 0.7285 (+15.8% [+8.9, +28.1]) | +2.0 [-0.5, +4.6] | -33.7% [-51.8, -8.8] |
| Gpos = G^WE_k (1.0x) | 0.498 [0.410, 0.602] | 0.441 [0.343, 0.520] | -28.1% [-45.2, -9.6] | 0.7285 (+15.8% [+8.9, +28.1]) | +2.0 [-0.5, +4.6] | -33.7% [-51.8, -8.8] |
| pr = p(+1)+p(-1) (1.0x) | 0.382 [0.345, 0.423] | 0.374 [0.339, 0.409] | -15.8% [-31.7, -3.8] | 0.6968 (+10.8% [+5.7, +18.8]) | -3.0 [-8.5, +1.3] | -36.8% [-43.7, -27.8] |
| prfut (1.0x) | 0.399 [0.344, 0.459] | 0.319 [0.261, 0.379] | -16.3% [-33.9, -3.6] | 0.7111 (+13.1% [+5.4, +26.1]) | -0.7 [-4.3, +3.2] | -50.4% [-64.0, -28.6] |
| h, reward-head entropy (1.0x) | 0.365 [0.337, 0.393] | 0.351 [0.316, 0.386] | -10.1% [-25.4, +2.3] | 0.6892 (+9.6% [+5.3, +16.6]) | -4.2 [-10.0, +0.0] | -27.1% [-37.9, -15.0] |
| random (reference) | 0.310 [0.292, 0.328] | 0.310 [0.291, 0.330] | +0.7% [-1.9, +2.8] | 0.6758 (+7.4% [+5.1, +11.3]) | -6.3 [-14.6, -1.2] | +2.1% [-1.1, +5.1] |
| step index (reference) | 0.337 [0.318, 0.357] | 0.346 [0.325, 0.366] | -5.2% [-7.3, -3.4] | 0.6584 (+4.7% [+3.0, +7.3]) | -9.1 [-18.5, -3.3] | +19.6% [+16.9, +21.9] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -87.7% [-91.7, -83.2] | 0.6659 (+5.9% [-2.7, +16.9]) | -7.9 [-13.6, -3.5] | -94.7% [-97.1, -91.6] |

R10, dG at 31% on e0: vs WE -65.3% [-81.5, -47.2] (per run -52.4 -52.3 -56.0 -52.7 -88.4); vs random 31% -66.1% [-82.0, -47.4]; vs step index 31% -71.0% [-84.5, -55.7]; share of e0 on flagged steps 0.761.

### Qbert fresh: out/qbert_a15fresh (dN: out/qbert_a16n_a15fresh)
3200 windows; WE per-target error 0.6956; WE no-bootstrap error e0 0.1347. Reference = dG.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dG (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dG, shared noise (2.0x) | 0.600 [0.516, 0.669] | 0.564 [0.505, 0.621] | -50.9% [-66.3, -37.2] | 0.7676 (+10.4% [+1.0, +18.0]) | 0 (reference) | -59.3% [-75.4, -40.8] |
| dG0, dG with critic values set to 0 (2.0x) | 0.441 [0.382, 0.496] | 0.405 [0.373, 0.439] | -24.8% [-41.8, -9.1] | 0.7585 (+9.0% [+0.3, +17.2]) | -1.3 [-3.8, +1.2] | -69.8% [-79.7, -57.8] |
| dN, same model, two noises (2.0x) | 0.494 [0.428, 0.563] | 0.476 [0.416, 0.535] | -36.5% [-52.7, -20.0] | 0.7732 (+11.1% [+4.0, +18.3]) | +0.8 [-2.1, +4.7] | -41.2% [-61.5, -18.9] |
| dGinv = -dG, inverted (2.0x) | 0.214 [0.197, 0.234] | 0.150 [0.120, 0.184] | +26.0% [+17.9, +32.6] | 0.7277 (+4.6% [+3.5, +6.1]) | -5.7 [-13.0, +3.5] | +30.2% [+20.6, +37.1] |
| dGthr, dG > fixed Qbert-DEV threshold (2.0x), flags 32.3% of steps | same ranking as dG | 0.549 [0.453, 0.678] | -57.5% [-66.9, -46.9] | 0.7669 (+10.2% [-0.9, +19.3]) | -0.1 [-3.1, +3.1] | -68.7% [-76.8, -56.0] |
| absG = abs(G^WE_k) (1.0x) | 0.498 [0.406, 0.584] | 0.453 [0.330, 0.534] | -38.3% [-50.4, -24.5] | 0.7720 (+11.0% [+4.8, +17.6]) | +0.6 [-3.4, +5.5] | -48.1% [-61.8, -27.6] |
| Gpos = G^WE_k (1.0x) | 0.498 [0.406, 0.584] | 0.453 [0.330, 0.534] | -38.3% [-50.4, -24.5] | 0.7720 (+11.0% [+4.8, +17.6]) | +0.6 [-3.4, +5.5] | -48.1% [-61.8, -27.6] |
| pr = p(+1)+p(-1) (1.0x) | 0.385 [0.343, 0.431] | 0.371 [0.331, 0.413] | -19.5% [-40.8, -4.6] | 0.7476 (+7.5% [+2.2, +12.1]) | -2.9 [-6.8, +1.6] | -37.5% [-49.7, -26.9] |
| prfut (1.0x) | 0.410 [0.345, 0.475] | 0.337 [0.281, 0.391] | -23.9% [-43.6, -10.1] | 0.7539 (+8.4% [+2.3, +14.8]) | -2.0 [-7.2, +3.1] | -57.9% [-67.0, -46.8] |
| h, reward-head entropy (1.0x) | 0.363 [0.330, 0.400] | 0.349 [0.310, 0.389] | -13.5% [-32.1, -0.4] | 0.7477 (+7.5% [+2.6, +11.5]) | -2.9 [-7.2, +2.0] | -26.8% [-39.9, -16.6] |
| random (reference) | 0.308 [0.291, 0.327] | 0.303 [0.285, 0.322] | -2.1% [-4.6, +0.3] | 0.7409 (+6.5% [+3.0, +9.3]) | -3.8 [-9.0, +2.2] | -0.8% [-5.0, +2.4] |
| step index (reference) | 0.338 [0.319, 0.357] | 0.347 [0.327, 0.368] | -5.2% [-7.0, -3.2] | 0.7237 (+4.0% [+2.5, +5.7]) | -6.3 [-12.9, +1.9] | +21.5% [+19.2, +23.8] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -88.8% [-92.0, -84.7] | 0.6915 (-0.6% [-9.9, +8.0]) | -10.9 [-19.4, -5.0] | -94.9% [-97.9, -91.3] |

R10, dG at 31% on e0: vs WE -59.3% [-75.4, -40.8] (per run -48.4 -74.3 -65.7 -77.6 -37.1); vs random 31% -59.0% [-75.1, -40.5]; vs step index 31% -66.5% [-79.8, -51.1]; share of e0 on flagged steps 0.719.

### Boxing fresh: out/boxing_a15fresh
3200 windows; WE per-target error 0.8278; WE no-bootstrap error e0 0.3582. Reference = dG.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dG (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dG, shared noise (2.0x) | 0.543 [0.415, 0.672] | 0.532 [0.417, 0.652] | -25.3% [-54.6, -11.5] | 0.7514 (-9.2% [-12.7, -6.0]) | 0 (reference) | -23.8% [-55.4, -9.7] |
| dG0, dG with critic values set to 0 (2.0x) | 0.502 [0.409, 0.598] | 0.497 [0.397, 0.606] | -24.2% [-52.7, -9.7] | 0.7632 (-7.8% [-11.6, -4.4]) | +1.4 [-0.3, +2.9] | -38.2% [-65.7, -23.4] |
| dGinv = -dG, inverted (2.0x) | 0.223 [0.195, 0.252] | 0.146 [0.088, 0.205] | +20.5% [+11.5, +36.2] | 0.8341 (+0.8% [-3.0, +4.1]) | +10.0 [+6.2, +14.2] | +21.2% [+11.9, +37.4] |
| dGthr, dG > fixed Qbert-DEV threshold (2.0x), flags 53.8% of steps | same ranking as dG | 0.426 [0.343, 0.632] | -64.3% [-72.6, -39.0] | 0.7332 (-11.4% [-20.4, -2.3]) | -2.2 [-9.9, +4.4] | -65.6% [-74.1, -38.3] |
| absG = abs(G^WE_k) (1.0x) | 0.222 [0.190, 0.261] | 0.109 [0.058, 0.174] | +28.6% [+22.4, +36.5] | 0.8410 (+1.6% [+0.9, +2.2]) | +10.8 [+7.4, +14.3] | +30.7% [+26.4, +36.5] |
| Gpos = G^WE_k (1.0x) | 0.222 [0.190, 0.261] | 0.109 [0.058, 0.174] | +28.6% [+22.4, +36.5] | 0.8410 (+1.6% [+0.9, +2.2]) | +10.8 [+7.4, +14.3] | +30.7% [+26.4, +36.5] |
| pr = p(+1)+p(-1) (1.0x) | 0.316 [0.295, 0.335] | 0.341 [0.318, 0.363] | -4.4% [-6.4, -3.0] | 0.8010 (-3.2% [-6.5, -0.2]) | +6.0 [+3.1, +9.6] | -6.3% [-9.3, -4.5] |
| prfut (1.0x) | 0.246 [0.227, 0.268] | 0.181 [0.156, 0.212] | +17.9% [+12.9, +26.4] | 0.8270 (-0.1% [-1.7, +1.6]) | +9.1 [+6.3, +12.6] | +9.6% [+4.5, +19.3] |
| h, reward-head entropy (1.0x) | 0.399 [0.366, 0.436] | 0.384 [0.358, 0.412] | -10.7% [-17.8, -7.3] | 0.7893 (-4.6% [-8.1, -1.2]) | +4.6 [+1.8, +7.5] | -9.9% [-16.3, -7.0] |
| random (reference) | 0.309 [0.290, 0.329] | 0.310 [0.290, 0.330] | -0.2% [-1.4, +0.9] | 0.8024 (-3.1% [-6.5, +0.3]) | +6.2 [+3.2, +9.4] | +0.3% [-1.1, +1.6] |
| step index (reference) | 0.329 [0.308, 0.351] | 0.333 [0.311, 0.356] | -2.7% [-4.2, -1.7] | 0.7912 (-4.4% [-6.0, -2.9]) | +4.8 [+2.4, +8.2] | +22.7% [+20.0, +24.3] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -63.5% [-84.0, -53.4] | 0.6297 (-23.9% [-30.0, -15.8]) | -14.7 [-19.6, -8.0] | -58.6% [-79.4, -49.1] |

R10, dG at 31% on e0: vs WE -23.8% [-55.4, -9.7] (per run -29.3 -10.3 -4.5 -83.5 -69.0); vs random 31% -24.0% [-55.5, -10.2]; vs step index 31% -37.9% [-63.3, -26.4]; share of e0 on flagged steps 0.474.

### Krull K1: out/krull_a16k1
3200 windows; WE per-target error 2.4879; WE no-bootstrap error e0 0.7853. Reference = dG.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dG (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dG, shared noise (2.0x) | 0.527 [0.494, 0.561] | 0.511 [0.481, 0.539] | -25.0% [-29.6, -20.6] | 2.3652 (-4.9% [-7.3, -2.6]) | 0 (reference) | -24.3% [-28.9, -20.0] |
| dG0, dG with critic values set to 0 (2.0x) | 0.437 [0.410, 0.465] | 0.438 [0.409, 0.467] | -15.6% [-22.2, -10.5] | 2.3729 (-4.6% [-6.6, -2.7]) | +0.3 [-1.2, +1.8] | -35.2% [-44.7, -28.2] |
| dGinv = -dG, inverted (2.0x) | 0.212 [0.200, 0.226] | 0.125 [0.105, 0.145] | +24.4% [+20.4, +28.3] | 2.4858 (-0.1% [-0.7, +0.5]) | +4.8 [+2.4, +7.4] | +28.9% [+25.6, +32.8] |
| dGthr, dG > fixed Qbert-DEV threshold (2.0x), flags 66.4% of steps | same ranking as dG | 0.400 [0.379, 0.419] | -51.6% [-60.3, -42.9] | 2.3166 (-6.9% [-10.8, -3.1]) | -2.0 [-3.9, +0.2] | -60.0% [-66.5, -53.5] |
| absG = abs(G^WE_k) (1.0x) | 0.256 [0.240, 0.274] | 0.160 [0.134, 0.186] | +23.5% [+18.6, +28.3] | 2.4890 (+0.0% [-0.8, +0.8]) | +5.0 [+2.9, +7.1] | +12.5% [+6.8, +18.8] |
| Gpos = G^WE_k (1.0x) | 0.256 [0.240, 0.274] | 0.160 [0.134, 0.186] | +23.5% [+18.6, +28.3] | 2.4890 (+0.0% [-0.8, +0.8]) | +5.0 [+2.9, +7.1] | +12.5% [+6.8, +18.8] |
| pr = p(+1)+p(-1) (1.0x) | 0.327 [0.309, 0.348] | 0.319 [0.296, 0.346] | +6.3% [+2.6, +9.6] | 2.4296 (-2.3% [-3.9, -0.7]) | +2.6 [+0.9, +4.3] | -5.4% [-9.2, -1.4] |
| prfut (1.0x) | 0.301 [0.283, 0.321] | 0.288 [0.266, 0.311] | +10.8% [+6.6, +14.4] | 2.4626 (-1.0% [-2.6, +0.6]) | +3.9 [+2.3, +5.6] | -7.5% [-11.4, -3.2] |
| h, reward-head entropy (1.0x) | 0.361 [0.337, 0.386] | 0.359 [0.331, 0.389] | -11.3% [-15.8, -7.7] | 2.4327 (-2.2% [-3.8, -0.7]) | +2.7 [+0.8, +4.5] | -9.4% [-15.8, -4.7] |
| random (reference) | 0.310 [0.294, 0.328] | 0.311 [0.294, 0.329] | +0.1% [-1.7, +1.7] | 2.4361 (-2.1% [-3.4, -0.8]) | +2.8 [+1.5, +4.3] | +0.9% [-0.3, +2.0] |
| step index (reference) | 0.319 [0.302, 0.337] | 0.318 [0.299, 0.336] | -4.5% [-5.4, -3.5] | 2.4490 (-1.6% [-2.3, -0.8]) | +3.4 [+1.3, +5.4] | +22.8% [+21.5, +24.6] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -79.8% [-82.9, -76.8] | 2.1300 (-14.4% [-17.3, -11.3]) | -9.5 [-11.2, -7.6] | -57.0% [-65.3, -49.9] |

R10, dG at 31% on e0: vs WE -24.3% [-28.9, -20.0] (per run -25.7 -27.3 -21.1 -26.9 -22.3); vs random 31% -24.9% [-29.6, -20.7]; vs step index 31% -38.4% [-42.6, -34.5]; share of e0 on flagged steps 0.478.

### Krull K2: out/krull_a16k2
3200 windows; WE per-target error 2.4602; WE no-bootstrap error e0 0.7578. Reference = dG.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dG (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dG, shared noise (2.0x) | 0.539 [0.501, 0.577] | 0.525 [0.491, 0.558] | -28.5% [-36.9, -20.6] | 2.3641 (-3.9% [-6.4, -1.2]) | 0 (reference) | -24.4% [-33.6, -17.7] |
| dG0, dG with critic values set to 0 (2.0x) | 0.423 [0.385, 0.460] | 0.434 [0.401, 0.466] | -16.1% [-23.7, -7.8] | 2.3720 (-3.6% [-6.0, -1.3]) | +0.3 [-1.1, +1.8] | -34.1% [-43.9, -25.9] |
| dGinv = -dG, inverted (2.0x) | 0.211 [0.199, 0.224] | 0.120 [0.104, 0.137] | +25.1% [+20.7, +28.9] | 2.4547 (-0.2% [-1.0, +0.5]) | +3.7 [+0.9, +6.5] | +26.9% [+23.3, +30.6] |
| dGthr, dG > fixed Qbert-DEV threshold (2.0x), flags 65.1% of steps | same ranking as dG | 0.407 [0.388, 0.428] | -52.3% [-60.7, -42.4] | 2.3136 (-6.0% [-9.1, -2.6]) | -2.1 [-3.2, -0.8] | -56.3% [-62.5, -49.3] |
| absG = abs(G^WE_k) (1.0x) | 0.259 [0.245, 0.275] | 0.154 [0.134, 0.175] | +24.7% [+20.6, +28.8] | 2.4672 (+0.3% [-0.3, +0.9]) | +4.2 [+1.5, +6.7] | +16.5% [+9.8, +23.7] |
| Gpos = G^WE_k (1.0x) | 0.259 [0.245, 0.276] | 0.154 [0.134, 0.175] | +24.7% [+20.6, +28.8] | 2.4672 (+0.3% [-0.3, +0.9]) | +4.2 [+1.5, +6.7] | +16.5% [+9.8, +23.7] |
| pr = p(+1)+p(-1) (1.0x) | 0.327 [0.307, 0.347] | 0.321 [0.296, 0.346] | +6.5% [+2.4, +10.1] | 2.4067 (-2.2% [-3.4, -0.8]) | +1.7 [-0.1, +3.6] | -3.9% [-8.9, +1.0] |
| prfut (1.0x) | 0.299 [0.280, 0.319] | 0.284 [0.256, 0.310] | +11.7% [+7.6, +15.5] | 2.4350 (-1.0% [-2.1, +0.1]) | +2.9 [+0.7, +5.0] | -2.8% [-8.2, +2.7] |
| h, reward-head entropy (1.0x) | 0.358 [0.334, 0.379] | 0.350 [0.322, 0.375] | -10.1% [-14.3, -6.2] | 2.4059 (-2.2% [-3.5, -0.9]) | +1.7 [-0.1, +3.4] | -8.1% [-13.4, -3.5] |
| random (reference) | 0.310 [0.294, 0.326] | 0.310 [0.293, 0.326] | +0.5% [-1.1, +2.0] | 2.4084 (-2.1% [-3.0, -1.1]) | +1.8 [-0.1, +3.6] | +0.7% [-0.6, +2.0] |
| step index (reference) | 0.320 [0.303, 0.337] | 0.323 [0.304, 0.343] | -4.8% [-5.7, -3.9] | 2.4287 (-1.3% [-2.0, -0.5]) | +2.6 [+0.1, +4.8] | +22.2% [+20.8, +23.8] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -79.8% [-83.7, -75.4] | 2.1094 (-14.3% [-16.8, -11.7]) | -10.4 [-12.3, -8.6] | -58.5% [-68.0, -50.2] |

R10, dG at 31% on e0: vs WE -24.4% [-33.6, -17.7] (per run -40.6 -20.1 -18.5 -25.7 -20.6); vs random 31% -24.9% [-34.1, -18.2]; vs step index 31% -38.2% [-45.5, -32.7]; share of e0 on flagged steps 0.478.

### Qbert fresh, live dG form (A16n): out/qbert_a15fresh + out/qbert_a16n_a15fresh
3200 windows; WE per-target error 0.6956; WE no-bootstrap error e0 0.1347. Reference = dGi.

| Signal (cost) | AP vs oracle top 31% | precision at 31% | card 5 vs WE | charged error, raw (change vs WE) | charged minus dGi (points) | R10 card 5 vs WE |
|---|---|---|---|---|---|---|
| dGi, live form (2.0x) | 0.588 [0.506, 0.659] | 0.562 [0.503, 0.619] | -48.1% [-62.3, -35.0] | 0.7694 (+10.6% [+0.8, +18.2]) | 0 (reference) | -58.7% [-71.7, -44.6] |
| dG0, dG with critic values set to 0 (2.0x) | 0.441 [0.382, 0.496] | 0.405 [0.373, 0.439] | -24.8% [-41.8, -9.1] | 0.7585 (+9.0% [+0.3, +17.2]) | -1.6 [-4.2, +1.1] | -69.8% [-79.7, -57.8] |
| dN, same model, two noises (2.0x) | 0.494 [0.428, 0.563] | 0.476 [0.416, 0.535] | -36.5% [-52.7, -20.0] | 0.7732 (+11.1% [+4.0, +18.3]) | +0.5 [-2.6, +4.9] | -41.2% [-61.5, -18.9] |
| dGinv = -dG, inverted (2.0x) | 0.214 [0.197, 0.234] | 0.150 [0.120, 0.184] | +26.0% [+17.9, +32.6] | 0.7277 (+4.6% [+3.5, +6.1]) | -6.0 [-13.3, +3.7] | +30.2% [+20.6, +37.1] |
| absG = abs(G^WE_k) (1.0x) | 0.498 [0.406, 0.584] | 0.453 [0.330, 0.534] | -38.3% [-50.4, -24.5] | 0.7720 (+11.0% [+4.8, +17.6]) | +0.4 [-3.9, +5.8] | -48.1% [-61.8, -27.6] |
| Gpos = G^WE_k (1.0x) | 0.498 [0.406, 0.584] | 0.453 [0.330, 0.534] | -38.3% [-50.4, -24.5] | 0.7720 (+11.0% [+4.8, +17.6]) | +0.4 [-3.9, +5.8] | -48.1% [-61.8, -27.6] |
| pr = p(+1)+p(-1) (1.0x) | 0.385 [0.343, 0.431] | 0.371 [0.331, 0.413] | -19.5% [-40.8, -4.6] | 0.7476 (+7.5% [+2.2, +12.1]) | -3.1 [-7.2, +1.8] | -37.5% [-49.7, -26.9] |
| prfut (1.0x) | 0.410 [0.345, 0.475] | 0.337 [0.281, 0.391] | -23.9% [-43.6, -10.1] | 0.7539 (+8.4% [+2.3, +14.8]) | -2.2 [-7.6, +3.3] | -57.9% [-67.0, -46.8] |
| h, reward-head entropy (1.0x) | 0.363 [0.330, 0.400] | 0.349 [0.310, 0.389] | -13.5% [-32.1, -0.4] | 0.7477 (+7.5% [+2.6, +11.5]) | -3.1 [-7.6, +2.1] | -26.8% [-39.9, -16.6] |
| random (reference) | 0.308 [0.291, 0.327] | 0.303 [0.285, 0.322] | -2.1% [-4.6, +0.3] | 0.7409 (+6.5% [+3.0, +9.3]) | -4.1 [-9.1, +2.4] | -0.8% [-5.0, +2.4] |
| step index (reference) | 0.338 [0.319, 0.357] | 0.347 [0.327, 0.368] | -5.2% [-7.0, -3.2] | 0.7237 (+4.0% [+2.5, +5.7]) | -6.6 [-13.1, +2.1] | +21.5% [+19.2, +23.8] |
| oracle, top 31% of e_k (reference) | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | -88.8% [-92.0, -84.7] | 0.6915 (-0.6% [-9.9, +8.0]) | -11.2 [-19.6, -5.2] | -94.9% [-97.9, -91.3] |

R10, dGi at 31% on e0: vs WE -58.7% [-71.7, -44.6] (per run -51.6 -73.0 -64.4 -67.7 -44.1); vs random 31% -58.4% [-71.3, -44.1]; vs step index 31% -66.0% [-76.9, -54.4]; share of e0 on flagged steps 0.715.

## (b) P9 calibration: mean e_k by decile of the reference signal (deciles per run; D10 = largest signal)
Raw mean e_k per decile pooled over runs [95%], and (x) its ratio to the block mean. Spearman rho(signal, e_k): per run, mean of 5, pooled over the block.

| Block (ref) | Spearman per run | mean | pooled | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 | D9 | D10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qbert DEV (dG) | 0.244 0.453 0.410 0.436 0.472 | 0.403 | 0.451 | 0.256 [0.125, 0.443] (0.41x) | 0.301 [0.178, 0.489] (0.48x) | 0.344 [0.170, 0.619] (0.55x) | 0.330 [0.177, 0.565] (0.52x) | 0.357 [0.218, 0.521] (0.57x) | 0.451 [0.248, 0.656] (0.72x) | 0.429 [0.188, 0.699] (0.68x) | 0.666 [0.375, 0.957] (1.06x) | 0.934 [0.539, 1.357] (1.48x) | 2.221 [1.286, 3.356] (3.53x) |
| Qbert fresh (dG) | 0.334 0.509 0.475 0.469 0.342 | 0.426 | 0.475 | 0.349 [0.167, 0.669] (0.50x) | 0.252 [0.123, 0.426] (0.36x) | 0.285 [0.133, 0.506] (0.41x) | 0.293 [0.154, 0.480] (0.42x) | 0.386 [0.155, 0.686] (0.55x) | 0.393 [0.186, 0.651] (0.56x) | 0.444 [0.205, 0.721] (0.64x) | 0.793 [0.369, 1.271] (1.14x) | 1.072 [0.669, 1.525] (1.54x) | 2.689 [1.866, 3.586] (3.87x) |
| Boxing fresh (dG) | 0.534 0.266 0.169 0.496 0.632 | 0.419 | 0.653 | 0.414 [0.094, 0.756] (0.50x) | 0.425 [0.079, 0.785] (0.51x) | 0.504 [0.128, 0.892] (0.61x) | 0.592 [0.184, 1.007] (0.72x) | 0.742 [0.280, 1.205] (0.90x) | 0.786 [0.321, 1.215] (0.95x) | 0.892 [0.439, 1.290] (1.08x) | 1.023 [0.607, 1.329] (1.24x) | 1.208 [0.903, 1.469] (1.46x) | 1.691 [1.444, 1.968] (2.04x) |
| Krull K1 (dG) | 0.506 0.525 0.554 0.519 0.526 | 0.526 | 0.528 | 0.619 [0.401, 0.891] (0.25x) | 1.278 [0.932, 1.662] (0.51x) | 1.432 [1.080, 1.812] (0.58x) | 2.023 [1.640, 2.454] (0.81x) | 2.257 [1.762, 2.823] (0.91x) | 2.667 [2.251, 3.106] (1.07x) | 2.884 [2.442, 3.370] (1.16x) | 3.017 [2.572, 3.486] (1.21x) | 3.769 [3.262, 4.340] (1.51x) | 4.932 [4.187, 5.750] (1.98x) |
| Krull K2 (dG) | 0.556 0.552 0.553 0.522 0.485 | 0.534 | 0.544 | 0.694 [0.362, 1.090] (0.28x) | 1.024 [0.779, 1.369] (0.42x) | 1.473 [1.154, 1.841] (0.60x) | 2.085 [1.457, 2.837] (0.85x) | 2.205 [1.528, 3.086] (0.90x) | 2.309 [1.771, 2.952] (0.94x) | 2.594 [2.252, 2.973] (1.05x) | 3.223 [2.712, 3.752] (1.31x) | 3.875 [2.940, 4.945] (1.57x) | 5.122 [4.210, 6.079] (2.08x) |
| Qbert fresh, live dG form (A16n) (dGi) | 0.321 0.499 0.441 0.454 0.340 | 0.411 | 0.464 | 0.310 [0.153, 0.551] (0.45x) | 0.310 [0.167, 0.516] (0.45x) | 0.241 [0.162, 0.340] (0.35x) | 0.313 [0.176, 0.484] (0.45x) | 0.478 [0.200, 0.820] (0.69x) | 0.475 [0.209, 0.790] (0.68x) | 0.443 [0.187, 0.736] (0.64x) | 0.763 [0.400, 1.162] (1.10x) | 1.053 [0.664, 1.485] (1.51x) | 2.568 [1.783, 3.447] (3.69x) |

## (d) R11 dG-form rivals (nothing dropped; error over ALL steps vs WE, raw (change))
Truncate-ref: lambda_k = 0 at the reference signal's top-31% steps (each step's return stops at the next flagged step, which keeps r_k + gamma V_{k+1});
control: the A16 random 31% flags. LucidWM-ref: tau_k = min(1, median of the signal over the 32 windows of its batch at step k / signal_k), lambda_k =
lambda tau_k; control: the same tau values shuffled within each run. "minus" = rival change minus its control, points (negative = the signal helps).
Last column: the reference mask's lost-data charged change from (a), the comparable all-step number for skipping.

| Block (ref) | Truncate-ref | random truncate | minus | LucidWM-ref (mean tau) | shuffled tau | minus | mask, charged |
|---|---|---|---|---|---|---|---|
| Qbert DEV (dG) | 0.7074 (+12.5% [+6.6, +22.4]) | 0.7291 (+15.9% [+10.7, +25.1]) | -3.5 [-7.2, +0.3] | 0.7098 (+12.9% [+7.2, +22.2]; tau 0.703) | 0.7155 (+13.8% [+8.9, +21.2]) | -0.9 [-4.6, +3.1] | 0.7157 (+13.8% [+7.2, +25.3]) |
| Qbert fresh (dG) | 0.7634 (+9.7% [+2.1, +16.2]) | 0.7874 (+13.2% [+6.4, +18.8]) | -3.5 [-5.4, -1.1] | 0.7628 (+9.7% [+1.6, +16.2]; tau 0.700) | 0.7716 (+10.9% [+4.7, +16.2]) | -1.3 [-3.7, +1.4] | 0.7676 (+10.4% [+1.0, +18.0]) |
| Boxing fresh (dG) | 0.7635 (-7.8% [-11.0, -4.4]) | 0.7819 (-5.5% [-12.4, +1.2]) | -2.2 [-6.4, +2.7] | 0.7563 (-8.6% [-12.0, -5.1]; tau 0.695) | 0.7677 (-7.2% [-13.0, -1.8]) | -1.4 [-4.2, +1.9] | 0.7514 (-9.2% [-12.7, -6.0]) |
| Krull K1 (dG) | 2.3819 (-4.3% [-6.8, -1.8]) | 2.3822 (-4.2% [-7.0, -1.7]) | -0.0 [-1.2, +1.2] | 2.3435 (-5.8% [-8.5, -3.2]; tau 0.693) | 2.3429 (-5.8% [-8.7, -3.1]) | +0.0 [-1.0, +1.1] | 2.3652 (-4.9% [-7.3, -2.6]) |
| Krull K2 (dG) | 2.3682 (-3.7% [-6.1, -1.2]) | 2.3630 (-3.9% [-6.2, -1.4]) | +0.2 [-1.1, +1.5] | 2.3397 (-4.9% [-7.4, -2.0]; tau 0.689) | 2.3387 (-4.9% [-7.4, -2.2]) | +0.0 [-1.0, +1.2] | 2.3641 (-3.9% [-6.4, -1.2]) |
| Qbert fresh, live dG form (A16n) (dGi) | 0.7626 (+9.6% [+1.5, +16.1]) | 0.7874 (+13.2% [+6.4, +18.8]) | -3.6 [-5.7, -1.3] | 0.7644 (+9.9% [+1.5, +16.4]; tau 0.701) | 0.7707 (+10.8% [+4.2, +16.1]) | -0.9 [-3.6, +1.7] | 0.7694 (+10.6% [+0.8, +18.2]) |
Quoted, not recomputed: A16 card 4 (cut at the first dG flag in the window, later steps dropped) at 31% vs WE, Qbert fresh -45.3% [-59.8, -32.1]
(RESULT_a16.md l45), Krull K2 -33.7% [-42.1, -25.2] (RESULT_a16k.md l25).

## R3 run-level tests: reference card 5 at 31% vs WE (5 runs per block)
Paired t-test (df 4) on per-run mean error, masked vs WE; exact sign test on the count of runs with masked < WE (5 of 5 gives two-sided 1/16,
one-sided 1/32, the minimum). The per-run signs were already in RESULT_a16, a16k and a16n; these restate them as run-level tests.

| Block (ref) | per-run mean error, masked / WE | paired t (df 4) | p two-sided | p one-sided | sign test | p two-sided | p one-sided | bootstrap (A16) |
|---|---|---|---|---|---|---|---|---|
| Qbert DEV (dG) | 0.233/0.368 0.279/0.685 0.621/0.896 0.278/0.444 0.346/0.752 | -4.84 | 0.0084 | 0.0042 | 5/5 | 0.0625 | 0.0312 | -44.1% [-59.2, -30.6] |
| Qbert fresh (dG) | 0.213/0.408 0.209/0.638 0.527/1.010 0.192/0.596 0.568/0.825 | -6.49 | 0.0029 | 0.0015 | 5/5 | 0.0625 | 0.0312 | -50.9% [-66.3, -37.2] |
| Boxing fresh (dG) | 0.704/0.942 1.012/1.168 1.146/1.229 0.047/0.267 0.183/0.533 | -4.71 | 0.0092 | 0.0046 | 5/5 | 0.0625 | 0.0312 | -25.3% [-54.6, -11.5] |
| Krull K1 (dG) | 1.930/2.467 1.686/2.357 2.146/2.804 1.890/2.534 1.675/2.278 | -25.78 | 0.0000 | 0.0000 | 5/5 | 0.0625 | 0.0312 | -25.0% [-29.6, -20.6] |
| Krull K2 (dG) | 1.659/2.713 1.783/2.563 2.264/2.816 1.388/2.131 1.695/2.078 | -6.21 | 0.0034 | 0.0017 | 5/5 | 0.0625 | 0.0312 | -28.5% [-36.9, -20.6] |
| Qbert fresh, live dG form (A16n) (dGi) | 0.208/0.408 0.238/0.638 0.552/1.010 0.223/0.596 0.584/0.825 | -6.83 | 0.0024 | 0.0012 | 5/5 | 0.0625 | 0.0312 | -48.1% [-62.3, -35.0] |

## Covered elsewhere: R5 event-proximity baseline and R14 (pr, prfut: RESULT_cheapflags.md, A17; repeated in table (a)).

## Not computable from the stored arrays (cost estimates from job 410908: ~2 min per run for 40 episodes plus two plain rollouts)
- P5 disagreement of two independently trained runs: one plain rollout per run with another run's denoiser and critic on the same windows; ~1 GPU-hour for 5 blocks.
- P5 3-5 checkpoint snapshot ensemble (epochs 950-1000 are the only ones kept): 2-4 extra plain rollouts per run; ~1.5-2 GPU-hours for 5 blocks.
- R5 dG against a single old checkpoint (epoch 950 alone): one plain rollout per run; ~1 GPU-hour for 5 blocks (can share the P5 job).
- R10 full-episode return target: the npz keep only the 15 window rewards; re-collect the same episodes (collection repeats exactly, A16n) and store
  full reward sequences; <1 GPU-hour for 5 blocks. R4 live estimator (independent noise) on Krull and Boxing: ~0.5 GPU-hour per block; mid-training
  checkpoints were not kept, so "signal over training" needs new training runs or the logged dG_mean only.

## Limits
Offline proxy: critic-target error of the epoch-1000 agent; lower target error has not been shown to raise agent score. All blocks were read before
(A16, A16k, A16n, A17); this is a re-score with new metrics, not a new confirmation. The charged metric assumes a skipped step leaves the critic at its
own value; it does not model what the actor loses. The R10 target is truncated at the window end. Rows other than dGi in the live block equal Qbert fresh.
