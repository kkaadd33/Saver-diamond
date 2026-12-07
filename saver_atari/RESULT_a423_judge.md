# RESULT A4.23: the world model as a judge of trained policies, Qbert (PLAN_AGENT.md A4.23): exploratory, post hoc, report-only, does not change G5/G6

Every line of this file: exploratory, post hoc, report-only, does not change G5/G6. Job 463979, commit 0358a01efddb664e8b1e514507d968db2bc713c4, saver_atari/a423_judge.py sha256 a8a8673baeed9b35ae3708c3a7a416981c3c775445cebac5a89dc8fe53c59298, saver_atari/job_a423.sh sha256 14f839dd730f3cc067eb9503f429a6641a477b02fa43f7a311209ac91edc9094; arrays in /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari/out/a423_judge (exploratory, post hoc, report-only, does not change G5/G6).
32 policies (epoch-1000 actor-critic) x 5 judges (reproduced DIAMOND Qbert world models, epoch 1000, with their averaged copy WE), 512 start windows per judge, horizons 15 and 50, the same windows, noise and action random numbers for every policy within a judge. Start windows identical to the stored A16 fresh block, per judge: [True, True, True, True, True] (exploratory, post hoc, report-only, does not change G5/G6).
Scales: imagined scores are sums of expected clipped rewards (reward-head units, not game points); real score = final_return_mean, Qbert game points, 100 test episodes of the epoch-1000 agent (a noisy one-epoch snapshot, A4.22). Spearman is between -1 and 1. Regret is in game points; % are of the reproduced DIAMOND mean 4367.7 (exploratory, post hoc, report-only, does not change G5/G6).
d_G check per judge (mean over policies): share of steps above the pooled 69th percentile, share of d_G equal to 0, mean cut step of (iii), share of windows cut at step 0 in (iii), mean cut step of (iv), share cut at step 0 in (iv): judge 0: 0.310, 0.000, 31.330, 0.164, 31.070, 0.149; judge 1: 0.310, 0.000, 31.882, 0.173, 32.294, 0.187; judge 2: 0.310, 0.000, 30.389, 0.190, 30.519, 0.189; judge 3: 0.310, 0.000, 31.088, 0.176, 30.961, 0.189; judge 4: 0.310, 0.000, 30.971, 0.195, 31.261, 0.198 (exploratory, post hoc, report-only, does not change G5/G6).

## Against final_return_mean (RESULT_a4.md, RESULT_qbert.md) (exploratory, post hoc, report-only, does not change G5/G6)

| score | denoiser calls per policy evaluation, per judge | Spearman per judge | 5-judge mean [95% bootstrap over policies] | within-arm mean [95%] | top-1 regret | top-3 regret | status |
|---|---|---|---|---|---|---|---|
| (i) plain H=15 | 23,040 | +0.07 +0.04 -0.19 +0.02 -0.15 | -0.04 [-0.24, +0.17] | -0.09 [-0.28, +0.14] | 7690 (176.1%) | 4349 (99.6%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (ii) plain H=50 | 76,800 | +0.40 +0.37 +0.15 -0.06 +0.06 | +0.18 [-0.03, +0.38] | +0.09 [-0.13, +0.31] | 8642 (197.9%) | 4433 (101.5%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (iii) verified H=50 (d_G cut, own critic) | 153,600 | +0.34 +0.41 +0.25 -0.11 +0.31 | +0.24 [+0.01, +0.45] | +0.11 [-0.16, +0.35] | 8046 (184.2%) | 4580 (104.9%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (iv) verified H=50, shared critic + bootstrap | 153,600 | +0.26 +0.38 +0.11 +0.03 +0.09 | +0.18 [-0.05, +0.38] | +0.05 [-0.17, +0.25] | 8705 (199.3%) | 4768 (109.2%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (v) control: own critic value at start | 0 | +0.27 +0.34 +0.13 +0.21 +0.07 | +0.20 [-0.15, +0.53] | +0.10 [-0.28, +0.46] | 8774 (200.9%) | 4835 (110.7%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (vi) control: random drop, matched cut steps | 76,800 | +0.04 +0.10 -0.17 -0.17 -0.10 | -0.06 [-0.32, +0.20] | -0.08 [-0.33, +0.20] | 8642 (197.9%) | 5210 (119.3%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (vii) control: |G| cut | 76,800 | +0.01 +0.13 -0.05 -0.05 -0.06 | -0.01 [-0.35, +0.34] | -0.02 [-0.31, +0.29] | 10052 (230.1%) | 6395 (146.4%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (viii) control: training return | 0 | +0.66 +0.66 +0.66 +0.66 +0.66 | +0.66 [+0.35, +0.88] | +0.54 [+0.13, +0.85] | 0 (0.0%) | 1210 (27.7%) | exploratory, post hoc, report-only, does not change G5/G6 |
| random pick | 0 | - | 0 | 0 | 7419 (169.9%) | 4468 (102.3%) | exploratory, post hoc, report-only, does not change G5/G6 |

Attribution family, paired differences of the 5-judge mean Spearman, Holm at 0.05 over 4 (exploratory, post hoc, report-only, does not change G5/G6):
- (iii) minus (ii): +0.06 [-0.15, +0.26], two-sided bootstrap p 0.5990, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (vi): +0.30 [+0.12, +0.48], two-sided bootstrap p 0.0005, Holm rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (vii): +0.25 [-0.05, +0.54], two-sided bootstrap p 0.1135, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (v): +0.04 [-0.44, +0.54], two-sided bootstrap p 0.9100, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- Credit for the check (A4.23.6: (iii) minus (ii) and (iii) minus (vi) both above 0 and rejected): no (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (ii): -0.01 [-0.13, +0.12] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (vi): +0.24 [-0.02, +0.49] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (vii): +0.18 [-0.23, +0.59] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (v): -0.03 [-0.41, +0.38] (exploratory, post hoc, report-only, does not change G5/G6)
- Kill lines (A4.23.8): verified = (iii) +0.24; plain = +0.18; verified minus (ii) +0.06 [-0.15, +0.26]: **direction dropped** (exploratory, post hoc, report-only, does not change G5/G6)

## Against the last-11 score (RESULT_a4_last11.md, A4.22), recomputed beside the first (exploratory, post hoc, report-only, does not change G5/G6)

| score | denoiser calls per policy evaluation, per judge | Spearman per judge | 5-judge mean [95% bootstrap over policies] | within-arm mean [95%] | top-1 regret | top-3 regret | status |
|---|---|---|---|---|---|---|---|
| (i) plain H=15 | 23,040 | +0.01 +0.14 -0.27 -0.01 -0.16 | -0.06 [-0.25, +0.15] | -0.06 [-0.27, +0.16] | 8040 (184.1%) | 4268 (97.7%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (ii) plain H=50 | 76,800 | +0.33 +0.45 +0.04 -0.10 +0.00 | +0.14 [-0.06, +0.33] | +0.12 [-0.11, +0.32] | 8932 (204.5%) | 4466 (102.2%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (iii) verified H=50 (d_G cut, own critic) | 153,600 | +0.27 +0.42 +0.08 -0.23 +0.32 | +0.17 [-0.07, +0.36] | +0.08 [-0.19, +0.31] | 8469 (193.9%) | 4645 (106.3%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (iv) verified H=50, shared critic + bootstrap | 153,600 | +0.21 +0.44 +0.05 -0.02 +0.06 | +0.15 [-0.07, +0.35] | +0.08 [-0.16, +0.28] | 8962 (205.2%) | 4644 (106.3%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (v) control: own critic value at start | 0 | +0.35 +0.44 +0.19 +0.30 +0.16 | +0.29 [-0.03, +0.55] | +0.22 [-0.12, +0.50] | 8651 (198.1%) | 4490 (102.8%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (vi) control: random drop, matched cut steps | 76,800 | -0.04 +0.07 -0.35 -0.28 -0.16 | -0.15 [-0.36, +0.06] | -0.11 [-0.37, +0.12] | 8932 (204.5%) | 5165 (118.2%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (vii) control: |G| cut | 76,800 | -0.02 +0.09 -0.07 -0.09 -0.10 | -0.04 [-0.35, +0.28] | -0.06 [-0.35, +0.22] | 9107 (208.5%) | 5245 (120.1%) | exploratory, post hoc, report-only, does not change G5/G6 |
| (viii) control: training return | 0 | +0.83 +0.83 +0.83 +0.83 +0.83 | +0.83 [+0.61, +0.93] | +0.76 [+0.42, +0.92] | 0 (0.0%) | 643 (14.7%) | exploratory, post hoc, report-only, does not change G5/G6 |
| random pick | 0 | - | 0 | 0 | 7726 (176.9%) | 4360 (99.8%) | exploratory, post hoc, report-only, does not change G5/G6 |

Attribution family, paired differences of the 5-judge mean Spearman, Holm at 0.05 over 4 (exploratory, post hoc, report-only, does not change G5/G6):
- (iii) minus (ii): +0.03 [-0.18, +0.24], two-sided bootstrap p 0.7755, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (vi): +0.32 [+0.14, +0.50], two-sided bootstrap p 0.0000, Holm rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (vii): +0.21 [-0.09, +0.50], two-sided bootstrap p 0.1685, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- (iii) minus (v): -0.11 [-0.53, +0.29], two-sided bootstrap p 0.5875, Holm not rejected (exploratory, post hoc, report-only, does not change G5/G6)
- Credit for the check (A4.23.6: (iii) minus (ii) and (iii) minus (vi) both above 0 and rejected): no (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (ii): +0.00 [-0.12, +0.13] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (vi): +0.30 [+0.04, +0.52] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (vii): +0.19 [-0.22, +0.58] (exploratory, post hoc, report-only, does not change G5/G6)
- outside the family, (iv) minus (v): -0.14 [-0.44, +0.17] (exploratory, post hoc, report-only, does not change G5/G6)
- Kill lines (A4.23.8): verified = (iii) +0.17; plain = +0.14; verified minus (ii) +0.03 [-0.18, +0.24]: **direction dropped** (exploratory, post hoc, report-only, does not change G5/G6)

Per policy: real score and 5-judge mean of each score (exploratory, post hoc, report-only, does not change G5/G6):

| arm | label | final_return_mean | (i) | (ii) | (iii) | (iv) | (v) | (vi) | (vii) | (viii) | status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DIAMOND 3 steps (reproduced) | seed 0 | 4538.5 | 1.404 | 3.930 | 1.720 | 5.652 | 3.798 | 2.729 | 1.907 | 1092.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 1 | 4935.0 | 1.459 | 4.306 | 1.627 | 5.757 | 8.796 | 2.944 | 0.869 | 1198.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 2 | 4271.5 | 1.465 | 4.477 | 1.623 | 5.835 | 5.241 | 2.978 | 1.135 | 974.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 3 | 4038.5 | 1.463 | 4.206 | 1.534 | 5.726 | 5.745 | 2.929 | 0.956 | 989.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 4 | 4055.0 | 1.461 | 4.068 | 1.634 | 5.693 | 5.329 | 2.790 | 1.191 | 1102.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 100 | 9296.8 | 1.431 | 4.142 | 1.790 | 5.791 | 7.622 | 2.407 | 0.931 | 1731.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 101 | 7683.5 | 1.399 | 4.099 | 1.813 | 5.693 | 6.250 | 2.768 | 1.221 | 1527.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 102 | 4871.5 | 1.396 | 3.812 | 1.712 | 5.676 | 5.721 | 2.576 | 1.203 | 1338.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 103 | 587.0 | 1.338 | 3.466 | 1.542 | 5.521 | 2.921 | 2.440 | 1.968 | 1074.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 104 | 13009.8 | 1.375 | 4.107 | 1.679 | 5.797 | 8.816 | 2.330 | 0.556 | 2694.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 110 | 4223.5 | 1.416 | 4.020 | 1.987 | 5.782 | 6.653 | 2.899 | 1.079 | 1108.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 111 | 4808.8 | 1.368 | 3.935 | 1.605 | 5.688 | 5.562 | 2.653 | 1.154 | 1198.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 112 | 6983.0 | 1.379 | 3.881 | 1.706 | 5.762 | 5.982 | 2.499 | 1.325 | 1414.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 113 | 4243.2 | 1.415 | 4.078 | 1.433 | 5.700 | 9.772 | 2.210 | 0.661 | 1532.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 114 | 7795.5 | 1.350 | 3.658 | 1.767 | 5.571 | 5.770 | 2.552 | 1.211 | 1307.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 30 | 7040.2 | 1.424 | 4.281 | 1.619 | 5.767 | 8.740 | 2.383 | 0.662 | 1451.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 31 | 7834.8 | 1.467 | 4.303 | 1.674 | 5.723 | 7.367 | 2.723 | 0.843 | 1244.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 32 | 6079.2 | 1.472 | 4.247 | 1.745 | 5.802 | 8.074 | 2.850 | 0.963 | 1183.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 33 | 7872.5 | 1.381 | 3.681 | 1.465 | 5.567 | 9.141 | 2.095 | 0.625 | 1467.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 34 | 6647.0 | 1.356 | 3.791 | 1.354 | 5.587 | 8.906 | 2.039 | 0.696 | 1364.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 35 | 4413.5 | 1.409 | 4.298 | 1.794 | 5.799 | 6.749 | 2.706 | 1.124 | 1111.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 36 | 5569.0 | 1.401 | 4.188 | 1.616 | 5.693 | 8.187 | 2.586 | 0.846 | 1130.500 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 37 | 4124.0 | 1.423 | 4.047 | 1.550 | 5.715 | 7.769 | 2.568 | 0.783 | 1053.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 38 | 4191.8 | 1.418 | 4.163 | 1.542 | 5.793 | 9.946 | 2.233 | 0.687 | 1427.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 39 | 6507.5 | 1.447 | 4.131 | 1.679 | 5.789 | 6.554 | 2.633 | 1.068 | 1459.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 105 | 4017.8 | 1.379 | 3.700 | 1.258 | 5.559 | 10.792 | 1.786 | 0.521 | 1443.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 106 | 4968.5 | 1.421 | 4.048 | 1.393 | 5.670 | 7.072 | 2.598 | 0.750 | 1168.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 107 | 4186.8 | 1.450 | 4.102 | 1.719 | 5.676 | 6.568 | 2.871 | 0.913 | 1071.750 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 108 | 6796.0 | 1.338 | 3.710 | 1.640 | 5.643 | 7.178 | 2.393 | 0.989 | 1212.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 109 | 4216.0 | 1.379 | 3.734 | 1.389 | 5.514 | 6.483 | 2.343 | 0.631 | 977.250 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 120 | 4100.0 | 1.383 | 3.647 | 1.408 | 5.563 | 7.309 | 2.568 | 0.575 | 1036.000 | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 121 | 5014.0 | 1.423 | 4.012 | 1.603 | 5.619 | 7.284 | 2.757 | 0.824 | 1114.750 | exploratory, post hoc, report-only, does not change G5/G6 |
