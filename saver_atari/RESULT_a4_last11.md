# RESULT A4 last-11 score on Qbert (PLAN_AGENT.md A4.22.2): exploratory, report-only, does not change G5/G6

Every line of this file: exploratory, report-only, does not change G5/G6. The 7 Dec read (saver_atari/RESULT_a4.md: G5, G6 not shown) stands.
Script saver_atari/eval_last11.py sha256 1756741559afe11c29d2b67092ea3c1ee8becc6a765250a11ac78205382585a7, commit d25eeb3d24e0c75edd1e2b106801455a82bd3efe; evaluation jobs 463553, 463626; report job 463626 (exploratory, report-only, does not change G5/G6).
Last-11 score of a run = mean over its kept checkpoints (epochs 950..1000 step 5) of the mean return of 100 real-environment test episodes (official test path, epsilon 0, seed 1000 x L + epoch). Scale: Qbert game score points; % are of the reproduced DIAMOND last-11 mean 4471.0 (its final_return_mean was 4367.7 in RESULT_a4.md) (exploratory, report-only, does not change G5/G6).
Evaluated: 352 checkpoints, 35200 episodes, 190.0 process-hours of play (one policy process and one emulator process each, no GPU, no denoiser calls); checkpoints per run: all 11 (exploratory, report-only, does not change G5/G6).

| arm | runs | last-11 mean | SD across runs | mean within-run SD of the 11 checkpoint scores | share of episodes above 10000 | episodes | status |
|---|---|---|---|---|---|---|---|
| DIAMOND 3 steps (reproduced) | 5 | 4471.0 (100.0%) | 573.3 | 372.5 | 0.00% | 5500 | exploratory, report-only, does not change G5/G6 |
| dG mask | 10 | 6756.6 (151.1%) | 2820.7 | 879.5 | 15.55% | 11000 | exploratory, report-only, does not change G5/G6 |
| Averaged | 10 | 5819.3 (130.2%) | 1250.1 | 379.9 | 0.01% | 11000 | exploratory, report-only, does not change G5/G6 |
| Random mask | 7 | 4792.1 (107.2%) | 783.7 | 362.2 | 0.00% | 7700 | exploratory, report-only, does not change G5/G6 |

Welch differences of the last-11 score (gate_a4.welch; no verdict, no Holm step; compute beside each: dG mask 2.0x denoiser calls in training, the others 1.0x) (exploratory, report-only, does not change G5/G6):
- dG mask minus Averaged (10 vs 10): +937.3 (+21.0%), Welch 95% [-1180.8 (-26.4%), +3055.4 (+68.3%)], 97.5% [-1549.0 (-34.6%), +3423.6 (+76.6%)], df 12.4, one-sided p 0.1775 (exploratory, report-only, does not change G5/G6)
- dG mask minus Random mask (10 vs 7): +1964.5 (+43.9%), Welch 95% [-106.6 (-2.4%), +4035.6 (+90.3%)], 97.5% [-476.3 (-10.7%), +4405.3 (+98.5%)], df 10.9, one-sided p 0.0304 (exploratory, report-only, does not change G5/G6)
- dG mask minus DIAMOND 3 steps (reproduced) (10 vs 5): +2285.5 (+51.1%), Welch 95% [+228.1 (+5.1%), +4343.0 (+97.1%)], df 10.4 (exploratory, report-only, does not change G5/G6)
- Random mask minus Averaged (7 vs 10): -1027.2 (-23.0%), Welch 95% [-2080.7 (-46.5%), +26.3 (+0.6%)], df 14.9 (exploratory, report-only, does not change G5/G6)

Check of the evaluation itself: epoch-1000 checkpoint, 100 new episodes, beside the run's final_return_mean; 24 of 27 labels within 2 SE of the new mean (the old mean has its own sampling error, about the same size, so about 84% within 2 SE is expected when both are the same policy) (exploratory, report-only, does not change G5/G6):

| label | final_return_mean (7 Dec read) | epoch-1000 checkpoint, 100 new episodes | SE of the new mean | difference / SE | SD of the 100 new episodes | status |
|---|---|---|---|---|---|---|
| 100 | 9296.8 | 9267.8 | 216.9 | -0.13 | 2157.9 | exploratory, report-only, does not change G5/G6 |
| 101 | 7683.5 | 7778.2 | 110.0 | +0.86 | 1094.9 | exploratory, report-only, does not change G5/G6 |
| 102 | 4871.5 | 4839.5 | 120.7 | -0.27 | 1200.9 | exploratory, report-only, does not change G5/G6 |
| 103 | 587.0 | 659.5 | 52.3 | +1.39 | 520.4 | exploratory, report-only, does not change G5/G6 |
| 104 | 13009.8 | 13102.0 | 194.9 | +0.47 | 1939.4 | exploratory, report-only, does not change G5/G6 |
| 110 | 4223.5 | 4175.2 | 36.2 | -1.33 | 360.1 | exploratory, report-only, does not change G5/G6 |
| 111 | 4808.8 | 4820.8 | 87.6 | +0.14 | 871.6 | exploratory, report-only, does not change G5/G6 |
| 112 | 6983.0 | 6788.8 | 169.1 | -1.15 | 1682.0 | exploratory, report-only, does not change G5/G6 |
| 113 | 4243.2 | 4138.5 | 10.9 | -9.62 | 108.3 | exploratory, report-only, does not change G5/G6 |
| 114 | 7795.5 | 7780.5 | 49.5 | -0.30 | 492.3 | exploratory, report-only, does not change G5/G6 |
| 30 | 7040.2 | 7103.2 | 126.5 | +0.50 | 1258.3 | exploratory, report-only, does not change G5/G6 |
| 31 | 7834.8 | 7913.5 | 50.9 | +1.55 | 506.2 | exploratory, report-only, does not change G5/G6 |
| 32 | 6079.2 | 5956.5 | 166.2 | -0.74 | 1654.2 | exploratory, report-only, does not change G5/G6 |
| 33 | 7872.5 | 7759.0 | 115.6 | -0.98 | 1149.8 | exploratory, report-only, does not change G5/G6 |
| 34 | 6647.0 | 6504.2 | 180.2 | -0.79 | 1793.0 | exploratory, report-only, does not change G5/G6 |
| 35 | 4413.5 | 4320.8 | 69.4 | -1.34 | 690.9 | exploratory, report-only, does not change G5/G6 |
| 36 | 5569.0 | 5194.2 | 147.3 | -2.54 | 1466.0 | exploratory, report-only, does not change G5/G6 |
| 37 | 4124.0 | 4069.0 | 38.4 | -1.43 | 382.2 | exploratory, report-only, does not change G5/G6 |
| 38 | 4191.8 | 4218.2 | 37.4 | +0.71 | 371.9 | exploratory, report-only, does not change G5/G6 |
| 39 | 6507.5 | 6360.2 | 169.0 | -0.87 | 1681.5 | exploratory, report-only, does not change G5/G6 |
| 105 | 4017.8 | 3913.2 | 111.4 | -0.94 | 1108.7 | exploratory, report-only, does not change G5/G6 |
| 106 | 4968.5 | 5026.0 | 138.2 | +0.42 | 1374.7 | exploratory, report-only, does not change G5/G6 |
| 107 | 4186.8 | 4317.2 | 71.6 | +1.82 | 712.5 | exploratory, report-only, does not change G5/G6 |
| 108 | 6796.0 | 7073.8 | 129.1 | +2.15 | 1284.9 | exploratory, report-only, does not change G5/G6 |
| 109 | 4216.0 | 4245.8 | 35.3 | +0.84 | 351.3 | exploratory, report-only, does not change G5/G6 |
| 120 | 4100.0 | 4116.8 | 9.4 | +1.78 | 93.5 | exploratory, report-only, does not change G5/G6 |
| 121 | 5014.0 | 5021.5 | 125.2 | +0.06 | 1245.8 | exploratory, report-only, does not change G5/G6 |

Checkpoint scores per run, epochs 950..1000 step 5 (exploratory, report-only, does not change G5/G6):

| arm | label | last-11 score | min | max | 950 | 955 | 960 | 965 | 970 | 975 | 980 | 985 | 990 | 995 | 1000 | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DIAMOND 3 steps (reproduced) | seed 0 | 4412.8 | 3235 | 4888 | 4821 | 4696 | 4434 | 4888 | 4372 | 4094 | 4317 | 4461 | 3235 | 4666 | 4556 | exploratory, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 1 | 5426.9 | 4213 | 6512 | 5356 | 5882 | 4213 | 6023 | 5960 | 5730 | 5282 | 6512 | 4276 | 5652 | 4808 | exploratory, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 2 | 4157.7 | 3416 | 4319 | 4256 | 3416 | 4272 | 4238 | 3994 | 4227 | 4226 | 4295 | 4319 | 4280 | 4212 | exploratory, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 3 | 3925.2 | 3677 | 4054 | 3944 | 4037 | 3799 | 3966 | 4054 | 4036 | 3720 | 3677 | 3992 | 3925 | 4029 | exploratory, report-only, does not change G5/G6 |
| DIAMOND 3 steps (reproduced) | seed 4 | 4432.6 | 3816 | 4822 | 4682 | 4575 | 4560 | 4600 | 4822 | 4435 | 3816 | 4557 | 4225 | 4262 | 4224 | exploratory, report-only, does not change G5/G6 |
| dG mask | 100 | 8875.3 | 7865 | 9638 | 7865 | 8411 | 9638 | 8390 | 8960 | 9217 | 8657 | 9457 | 9470 | 8295 | 9268 | exploratory, report-only, does not change G5/G6 |
| dG mask | 101 | 7136.4 | 610 | 7974 | 7862 | 7929 | 7974 | 610 | 7739 | 7734 | 7863 | 7791 | 7772 | 7447 | 7778 | exploratory, report-only, does not change G5/G6 |
| dG mask | 102 | 4769.9 | 4280 | 6434 | 4699 | 4280 | 4752 | 4496 | 4876 | 4487 | 4465 | 4524 | 6434 | 4617 | 4840 | exploratory, report-only, does not change G5/G6 |
| dG mask | 103 | 4121.1 | 660 | 4526 | 4443 | 4472 | 4499 | 4475 | 4526 | 4458 | 4489 | 4439 | 4440 | 4432 | 660 | exploratory, report-only, does not change G5/G6 |
| dG mask | 104 | 13403.2 | 11582 | 14782 | 14782 | 14472 | 12996 | 14448 | 14418 | 13216 | 11582 | 12594 | 12077 | 13749 | 13102 | exploratory, report-only, does not change G5/G6 |
| dG mask | 110 | 4262.0 | 4175 | 4404 | 4219 | 4256 | 4252 | 4228 | 4346 | 4254 | 4249 | 4404 | 4245 | 4254 | 4175 | exploratory, report-only, does not change G5/G6 |
| dG mask | 111 | 4818.1 | 4690 | 4958 | 4690 | 4776 | 4865 | 4711 | 4860 | 4770 | 4958 | 4922 | 4742 | 4885 | 4821 | exploratory, report-only, does not change G5/G6 |
| dG mask | 112 | 6469.1 | 5726 | 7023 | 6892 | 6066 | 5726 | 7023 | 6998 | 6296 | 6560 | 6605 | 6357 | 5849 | 6789 | exploratory, report-only, does not change G5/G6 |
| dG mask | 113 | 5901.3 | 420 | 8686 | 7847 | 8686 | 5910 | 8177 | 4539 | 7026 | 8582 | 4444 | 5145 | 420 | 4138 | exploratory, report-only, does not change G5/G6 |
| dG mask | 114 | 7809.2 | 7607 | 8071 | 8005 | 7771 | 7740 | 7707 | 7607 | 7778 | 7969 | 8071 | 7720 | 7752 | 7780 | exploratory, report-only, does not change G5/G6 |
| Averaged | 30 | 6093.8 | 5247 | 7103 | 5635 | 5522 | 5247 | 5721 | 5911 | 5994 | 6403 | 6439 | 6510 | 6546 | 7103 | exploratory, report-only, does not change G5/G6 |
| Averaged | 31 | 7830.5 | 7590 | 8000 | 7842 | 7590 | 7849 | 7731 | 7921 | 7689 | 7852 | 7836 | 7912 | 8000 | 7914 | exploratory, report-only, does not change G5/G6 |
| Averaged | 32 | 5472.1 | 4393 | 6380 | 5071 | 4393 | 5442 | 4629 | 6380 | 5334 | 5177 | 6201 | 5808 | 5800 | 5956 | exploratory, report-only, does not change G5/G6 |
| Averaged | 33 | 6962.2 | 5968 | 7759 | 6387 | 6559 | 5968 | 6782 | 6750 | 6944 | 7446 | 7060 | 7422 | 7506 | 7759 | exploratory, report-only, does not change G5/G6 |
| Averaged | 34 | 6118.7 | 5116 | 7206 | 6996 | 6270 | 5510 | 7206 | 6098 | 6003 | 6063 | 5652 | 5888 | 5116 | 6504 | exploratory, report-only, does not change G5/G6 |
| Averaged | 35 | 4388.6 | 4258 | 4468 | 4286 | 4437 | 4468 | 4426 | 4412 | 4447 | 4398 | 4380 | 4441 | 4258 | 4321 | exploratory, report-only, does not change G5/G6 |
| Averaged | 36 | 5828.5 | 5194 | 6358 | 5587 | 6174 | 5458 | 6358 | 6120 | 5766 | 5536 | 6353 | 5439 | 6128 | 5194 | exploratory, report-only, does not change G5/G6 |
| Averaged | 37 | 4222.1 | 4069 | 4408 | 4399 | 4270 | 4408 | 4169 | 4224 | 4226 | 4300 | 4147 | 4164 | 4069 | 4069 | exploratory, report-only, does not change G5/G6 |
| Averaged | 38 | 4266.4 | 4016 | 4506 | 4263 | 4344 | 4275 | 4016 | 4506 | 4219 | 4315 | 4294 | 4223 | 4257 | 4218 | exploratory, report-only, does not change G5/G6 |
| Averaged | 39 | 7010.0 | 5983 | 7860 | 6477 | 7360 | 7587 | 7748 | 7860 | 7398 | 6466 | 6838 | 5983 | 7034 | 6360 | exploratory, report-only, does not change G5/G6 |
| Random mask | 105 | 4689.6 | 3780 | 6889 | 6863 | 6889 | 4843 | 4849 | 4152 | 4233 | 3780 | 4214 | 3904 | 3947 | 3913 | exploratory, report-only, does not change G5/G6 |
| Random mask | 106 | 4477.9 | 4077 | 5026 | 4528 | 4450 | 4461 | 4762 | 4077 | 4096 | 4191 | 4490 | 4634 | 4542 | 5026 | exploratory, report-only, does not change G5/G6 |
| Random mask | 107 | 4349.0 | 4147 | 4559 | 4147 | 4282 | 4340 | 4559 | 4306 | 4390 | 4364 | 4359 | 4372 | 4403 | 4317 | exploratory, report-only, does not change G5/G6 |
| Random mask | 108 | 6314.3 | 5391 | 7074 | 5769 | 6455 | 6599 | 6461 | 6159 | 6443 | 6080 | 6266 | 5391 | 6760 | 7074 | exploratory, report-only, does not change G5/G6 |
| Random mask | 109 | 4255.8 | 4163 | 4304 | 4170 | 4163 | 4269 | 4271 | 4284 | 4254 | 4266 | 4304 | 4296 | 4292 | 4246 | exploratory, report-only, does not change G5/G6 |
| Random mask | 120 | 4109.8 | 4082 | 4155 | 4085 | 4142 | 4155 | 4102 | 4106 | 4082 | 4105 | 4100 | 4106 | 4106 | 4117 | exploratory, report-only, does not change G5/G6 |
| Random mask | 121 | 5348.3 | 4540 | 6159 | 5472 | 5726 | 4940 | 5784 | 4870 | 6159 | 4540 | 5477 | 5693 | 5150 | 5022 | exploratory, report-only, does not change G5/G6 |
