# RESULT A4.24 free ceiling for checkpoint selection on Qbert (PLAN_AGENT.md A4.24): exploratory, post hoc, report-only, does not change G5/G6

Every line of this file: exploratory, post hoc, report-only, does not change G5/G6; nothing is picked. The 7 Dec read (saver_atari/RESULT_a4.md: G5, G6 not shown) stands.
Job 463988; commit e616228f6478ce98d192121276a87b714c8ef366; saver_atari/a424_ceiling.py sha256 41a977fc7c8bd664d3df35024d7692614fefc42b8176f31ab2bb0c321fd1e99b (exploratory, post hoc, report-only, does not change G5/G6).
Data: saver_atari/out/a4_last11, 352 files, 32 Qbert runs x 11 checkpoints x 100 real test episodes (A4.22); sanity passed: last-11 means per arm equal RESULT_a4_last11.md (DIAMOND 4471.0, dG mask 6756.6, Averaged 5819.3, Random mask 4792.1) (exploratory, post hoc, report-only, does not change G5/G6).
Method: per run, 2000 random splits of each checkpoint's 100 episodes into halves A and B (50 each); pick on A, score on B; per-run value = mean over splits. Scale: Qbert game score points; % are of 4367.7 (reproduced DIAMOND final_return_mean). Brackets: 95% percentile interval, cluster bootstrap over runs within arm, 4000 draws; rough for arms of 5 or 7 runs; an interval that includes 0 means not shown, not no effect (exploratory, post hoc, report-only, does not change G5/G6).
These are ceilings: the selector sees 50 real test episodes per checkpoint; a label-free selector can only do worse (exploratory, post hoc, report-only, does not change G5/G6).

**Kill line (A4.24.6): not fired: pooled (a) +696.5 is at or above 436.8, and also without the three collapsed checkpoints (+578.7)** (exploratory, post hoc, report-only, does not change G5/G6).
Pooled (a): all data +696.5 (+15.9%); without label 104 +671.7 (+15.4%); without the three collapsed checkpoints +578.7 (+13.2%) (exploratory, post hoc, report-only, does not change G5/G6).

All data, 32 runs (exploratory, post hoc, report-only, does not change G5/G6):

| arm | runs | (a) best-of-11 minus final | (b) best-of-11 minus last-11 mean | (c) avoid the worst minus last-11 mean | (d) rollback minus final | (f) runs with final more than 2 SE below the other checkpoints | status |
|---|---|---|---|---|---|---|---|
| DIAMOND | 5 | +491.8 (+11.3%) [+54.4, +1106.4] | +385.7 (+8.8%) [+137.5, +721.2] | +76.9 (+1.8%) [+44.1, +109.5] | +160.8 (+3.7%) [-12.5, +494.9] | 1 of 5 (labels 901) | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 10 | +1186.5 (+27.2%) [+282.0, +2201.3] | +765.5 (+17.5%) [+313.5, +1283.8] | +193.7 (+4.4%) [+63.2, +339.2] | +11.6 (+0.3%) [-1107.6, +1135.6] | 3 of 10 (labels 103, 110, 113) | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 10 | +385.4 (+8.8%) [+125.6, +695.4] | +505.6 (+11.6%) [+270.8, +740.7] | +56.7 (+1.3%) [+31.9, +81.2] | +143.4 (+3.3%) [+0.1, +344.3] | 3 of 10 (labels 36, 37, 39) | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 7 | +587.3 (+13.4%) [+5.7, +1410.5] | +611.1 (+14.0%) [+197.3, +1156.3] | +42.0 (+1.0%) [+16.6, +68.6] | +6.2 (+0.1%) [-0.3, +17.2] | 2 of 7 (labels 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |
| Pooled | 32 | +696.5 (+15.9%) [+356.1, +1061.2] | +591.2 (+13.5%) [+391.4, +812.3] | +99.4 (+2.3%) [+57.2, +146.1] | +74.9 (+1.7%) [-250.1, +414.1] | 9 of 32 (labels 901, 103, 110, 113, 36, 37, 39, 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |

(e1) label 104 removed, 31 runs (exploratory, post hoc, report-only, does not change G5/G6):

| arm | runs | (a) best-of-11 minus final | (b) best-of-11 minus last-11 mean | (c) avoid the worst minus last-11 mean | (d) rollback minus final | (f) runs with final more than 2 SE below the other checkpoints | status |
|---|---|---|---|---|---|---|---|
| DIAMOND | 5 | +491.8 (+11.3%) [+54.4, +1106.4] | +385.7 (+8.8%) [+137.5, +721.2] | +76.9 (+1.8%) [+44.1, +109.5] | +160.8 (+3.7%) [-12.5, +494.9] | 1 of 5 (labels 901) | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 9 | +1155.4 (+26.5%) [+129.5, +2312.2] | +720.6 (+16.5%) [+254.2, +1321.2] | +195.1 (+4.5%) [+50.2, +366.5] | +9.8 (+0.2%) [-1235.3, +1260.9] | 3 of 9 (labels 103, 110, 113) | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 10 | +385.4 (+8.8%) [+124.4, +697.0] | +505.6 (+11.6%) [+271.7, +742.1] | +56.7 (+1.3%) [+32.4, +81.2] | +143.4 (+3.3%) [+0.1, +344.3] | 3 of 10 (labels 36, 37, 39) | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 7 | +587.3 (+13.4%) [+10.9, +1414.7] | +611.1 (+14.0%) [+215.3, +1176.4] | +42.0 (+1.0%) [+16.9, +68.6] | +6.2 (+0.1%) [-0.3, +17.2] | 2 of 7 (labels 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |
| Pooled | 31 | +671.7 (+15.4%) [+323.0, +1080.8] | +572.5 (+13.1%) [+379.2, +804.7] | +96.8 (+2.2%) [+53.3, +147.7] | +76.4 (+1.7%) [-269.1, +420.9] | 9 of 31 (labels 901, 103, 110, 113, 36, 37, 39, 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |

(e2) the three collapsed checkpoints removed (103 epoch 1000, 101 epoch 965, 113 epoch 995; those runs have 10 checkpoints, final = the last one left); not a selection rule, it only shows how much rests on these events (exploratory, post hoc, report-only, does not change G5/G6):

| arm | runs | (a) best-of-11 minus final | (b) best-of-11 minus last-11 mean | (c) avoid the worst minus last-11 mean | (d) rollback minus final | (f) runs with final more than 2 SE below the other checkpoints | status |
|---|---|---|---|---|---|---|---|
| DIAMOND | 5 | +491.8 (+11.3%) [+54.4, +1106.4] | +385.7 (+8.8%) [+137.5, +721.2] | +76.9 (+1.8%) [+44.1, +109.5] | +160.8 (+3.7%) [-12.5, +494.9] | 1 of 5 (labels 901) | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 10 | +809.3 (+18.5%) [+122.1, +1692.0] | +610.8 (+14.0%) [+199.7, +1077.1] | +67.3 (+1.5%) [+22.6, +123.0] | +105.8 (+2.4%) [-1.8, +308.5] | 3 of 10 (labels 103, 110, 113) | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 10 | +385.4 (+8.8%) [+125.6, +695.4] | +505.6 (+11.6%) [+270.8, +740.7] | +56.7 (+1.3%) [+31.9, +81.2] | +143.4 (+3.3%) [+0.1, +344.3] | 3 of 10 (labels 36, 37, 39) | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 7 | +587.3 (+13.4%) [+5.7, +1410.5] | +611.1 (+14.0%) [+197.3, +1156.3] | +42.0 (+1.0%) [+16.6, +68.6] | +6.2 (+0.1%) [-0.3, +17.2] | 2 of 7 (labels 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |
| Pooled | 32 | +578.7 (+13.2%) [+281.7, +928.3] | +542.8 (+12.4%) [+352.9, +753.4] | +59.9 (+1.4%) [+42.5, +80.6] | +104.4 (+2.4%) [+23.1, +206.2] | 9 of 32 (labels 901, 103, 110, 113, 36, 37, 39, 105, 121) | exploratory, post hoc, report-only, does not change G5/G6 |

Per run, all data (exploratory, post hoc, report-only, does not change G5/G6):

| arm | label | (a) best-of-11 minus final | (b) best-of-11 minus last-11 mean | (c) avoid the worst minus last-11 mean | (d) rollback minus final | share of splits where rollback fires | (f) final more than 2 SE below the other ten | status |
|---|---|---|---|---|---|---|---|---|
| DIAMOND | seed 0 | +226.8 | +368.3 | +118.0 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND | seed 1 | +1674.1 | +1053.0 | +118.7 | +824.8 | 98.2% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND | seed 2 | +48.0 | +101.8 | +74.3 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND | seed 3 | -25.3 | +78.7 | +14.6 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| DIAMOND | seed 4 | +535.3 | +326.6 | +58.6 | -20.8 | 10.5% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 100 | +27.3 | +413.9 | +80.6 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 101 | +87.8 | +731.9 | +652.7 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 102 | +1604.5 | +1673.1 | +47.1 | -2.3 | 0.4% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 103 | +3828.2 | +366.7 | +346.2 | +3772.5 | 100.0% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 104 | +1466.9 | +1170.1 | +180.4 | +28.0 | 10.3% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 110 | +175.3 | +87.8 | +5.7 | +44.5 | 48.4% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 111 | +14.4 | +17.6 | +6.1 | -0.3 | 0.2% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 112 | +53.1 | +378.3 | +56.7 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 113 | +4408.9 | +2645.7 | +548.3 | -3719.9 | 100.0% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| dG mask | 114 | +198.8 | +170.3 | +12.9 | -6.7 | 5.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 30 | -6.1 | +1002.0 | +73.5 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 31 | -24.6 | +59.6 | +13.9 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 32 | +293.5 | +784.1 | +106.3 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 33 | -89.7 | +704.0 | +94.2 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 34 | +615.3 | +994.2 | +95.2 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 35 | +76.0 | +8.1 | +5.2 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 36 | +974.3 | +339.2 | +48.1 | +854.9 | 93.2% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 37 | +307.4 | +153.9 | +12.4 | +0.8 | 100.0% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 38 | +268.7 | +219.1 | +22.6 | +1.0 | 45.8% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Averaged | 39 | +1439.1 | +791.6 | +95.7 | +577.3 | 90.6% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 105 | +2868.8 | +2090.7 | +76.4 | +38.2 | 100.0% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 106 | -37.9 | +504.9 | +37.4 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 107 | +230.5 | +200.3 | +8.7 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 108 | -71.0 | +689.8 | +84.3 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 109 | +46.7 | +36.4 | +8.5 | +0.0 | 0.0% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 120 | +16.8 | +24.0 | -1.2 | -0.9 | 1.6% | no | exploratory, post hoc, report-only, does not change G5/G6 |
| Random mask | 121 | +1057.4 | +731.8 | +79.9 | +5.9 | 46.2% | yes | exploratory, post hoc, report-only, does not change G5/G6 |
