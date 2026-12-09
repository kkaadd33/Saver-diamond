# Claims sheet (built 9 Dec 2026)

The single list of facts that a message or paper text may use. One row per claim. A new claim gets its row first, read from the source line.

Words used: "our check" = the disagreement between two imagined futures (current weights vs an average of recent weights); "our method" = training that skips the 31% of imagined steps our check flags; "weight averaging" = the same training with averaged weights and no skipping; "random skipping" = skipping a random 31% of steps; "reproduced DIAMOND" = our own runs of the unchanged DIAMOND code; "error" in the quick tests = how far the imagined return of a step is from the return computed with the real rewards (clipped reward units, lower is better); "kept steps" = the 69% of steps that are not skipped.

Sources read for this sheet: saver_atari/RESULT_a4.md, RESULT_a4_last11.md, RESULT_a16.md, RESULT_a16k.md, RESULT_a18_audit.md, RESULT_a19_26games.md, RESULT_a20_ceiling_a19.md, RESULT_r6_equivalence.md, RESULT_ideap_smoke.md, RESULT_g1.md, saver_atari/PLAN_AGENT.md, docs/RUNS.md (lines 409-433), docs/TODO.md (lines 329-340), docs/drafts/prof_sent_20261129_actual.md. File names below are short for these paths. No Krull, Amidar or other new-game agent score is in this sheet.

Status words: pre-registered-passed, pre-registered-not-shown, report-only, exploratory, arithmetic (computed here from a table; the sum is shown), run record, plan (an estimate with a date, not a result).

## A. Reproduction of DIAMOND

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C1 | Our 5 runs of the unchanged DIAMOND code on Qbert average 4,367.7 points. The DIAMOND paper reports 4,499.3. | 4367.7 (SD 376.3, 5 runs) = 97.1% of the paper's 4499.3. Sum: 4367.7 / 4499.3 = 0.9708; gap -131.6 points | RESULT_g1.md:3, :12-16, :18; RESULT_a4.md:8 | arithmetic (the 97.1%); the mean is report-only | Qbert only. No test of "equal to the paper" was run. Reproduction on Krull and Boxing has no source line in this sheet (see "No source found"). |
| C2 | Reproduced DIAMOND runs the official code with no change. | official commit 5bcd159, no tracked changes | RESULT_r6_equivalence.md:9, :30 | run record | The baseline runs were made in October, the other groups in November-December, on mixed GPU types (RESULT_r6_equivalence.md:91-92). |

## B. Qbert score test (final score: mean of 100 test episodes of the last checkpoint, game points)

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C3 | The four group averages on Qbert. | our method 6350.2 (SD 3400.0, 10 runs); weight averaging 6027.9 (SD 1419.0, 10 runs); random skipping 4757.0 (SD 988.6, 7 runs); reproduced DIAMOND 4367.7 (SD 376.3, 5 runs) | RESULT_a4.md:8-11 | report-only (table of the pre-registered test) | Highest average is not a passed test (C5, C6). Our method uses 2x the imagination compute (C14). |
| C4 | Every training run that had started before the cut-off we fixed in advance is finished and counted; none was dropped. | 10 + 10 + 7 = 27 runs, plus 5 reproduced DIAMOND runs = 32 | RESULT_a4.md:3-4; PLAN_AGENT.md:355-356 | arithmetic (the sum) / run record | Random skipping has 7 runs, not 10. |
| C5 | First comparison fixed in advance, our method vs weight averaging: not shown. | +322.3 points (+7.4% of reproduced DIAMOND's mean 4367.7); 95% interval -2215.1 to +2859.7 (-50.7% to +65.5%); one-sided p 0.3934; 10 vs 10 runs | RESULT_a4.md:14 | pre-registered-not-shown | Interval includes zero. "Not shown" is not "no effect" (PLAN_AGENT.md:289). Our method 2x compute, weight averaging 1x. |
| C6 | Second comparison fixed in advance, our method vs random skipping: not shown. | +1593.2 points (+36.5% of reproduced DIAMOND's mean); 95% interval -910.3 to +4096.8 (-20.8% to +93.8%); one-sided p 0.0945; 10 vs 7 runs | RESULT_a4.md:15 | pre-registered-not-shown | Interval includes zero. 2x compute vs 1x. |
| C7 | Our method vs reproduced DIAMOND. | +1982.6 points (+45.4% of reproduced DIAMOND's mean); 95% interval -462.1 to +4427.2; 10 vs 5 runs | RESULT_a4.md:18 | report-only | Interval includes zero. 2x compute. Weight averaging alone is already +38.0% (C11). Baseline runs are from October (C2). |
| C8 | The spread of our method's 10 runs is very large, far above what the plan assumed. | lowest run 587.0, highest 13009.8; SD 3400.0. Plan assumed an SD of 376 to 660 points | RESULT_a4.md:9, :30, :31; PLAN_AGENT.md:288-289 | report-only | The lowest run's final score is a one-checkpoint snapshot: the same run averages 4121.1 over its last 11 checkpoints (RESULT_a4_last11.md:65; PLAN_AGENT.md:432). |
| C9 | The top run lifts our method's average. Without it the average is below weight averaging. | Sum of the 10 runs 63502.6; minus 13009.8 = 50492.8; / 9 = 5610.3. That is 417.6 points below weight averaging (6027.9) and +28.5% above reproduced DIAMOND (5610.3 / 4367.7 = 1.285) | RESULT_a4.md:27-36, :10 | arithmetic | Post hoc. Removing a run by its score is not a test. It is one-sided: without the lowest run instead, the average is 6990.6 (62915.6 / 9). |
| C10 | The middle run (median) of our method is below the median of weight averaging. | ours: (4871.5 + 6983.0) / 2 = 5927.3; weight averaging: (6079.2 + 6507.5) / 2 = 6293.4 | RESULT_a4.md:27-46 | arithmetic | Post hoc, descriptive only. |
| C11 | Weight averaging alone is above reproduced DIAMOND. | 6027.9 - 4367.7 = +1660.2 points = +38.0% of reproduced DIAMOND's mean | RESULT_a4.md:8, :10 | arithmetic | Exploratory comparison (PLAN_AGENT.md:426). Its interval is not in the sources of this sheet; docs/RUNS.md:419 says only "interval above 0". Baseline runs are from October (C2). |
| C12 | Random skipping scored lower than weight averaging. | -1270.9 points (-29.1% of reproduced DIAMOND's mean); 95% interval -2515.6 to -26.3; 7 vs 10 runs | RESULT_a4.md:19 | report-only | Not one of the two tests fixed in advance. Both groups use 1x compute. |
| C13 | Side checks of the two comparisons agree with the main reading. | permutation p 0.3958 (vs weight averaging) and 0.1247 (vs random skipping) | RESULT_a4.md:22-23 | report-only | None |
| C14 | Our method needs twice the world-model calls during imagination; the other groups need the normal amount. | 2.0x denoiser calls vs 1.0x | RESULT_a4.md:17; RESULT_a16.md:24 | run record | "Twice" refers to imagination (denoiser calls), not to the whole training run. No extra network is trained (RESULT_a16.md:24). |

## C. Last-11 score on Qbert (each run: mean over its last 11 saved checkpoints, 100 test episodes each, game points)

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C15 | The order of the four groups is the same on the last-11 score. | our method 6756.6 (151.1%); weight averaging 5819.3 (130.2%); random skipping 4792.1 (107.2%); reproduced DIAMOND 4471.0 (100%). % of reproduced DIAMOND's last-11 mean 4471.0 | RESULT_a4_last11.md:10-13 | exploratory | Defined after the main result was seen (PLAN_AGENT.md:432). It does not change C5 or C6. |
| C16 | Last-11, our method vs weight averaging: interval includes zero. | +937.3 points (+21.0% of reproduced DIAMOND's last-11 mean); 95% interval -1180.8 to +3055.4 (-26.4% to +68.3%); p 0.1775 | RESULT_a4_last11.md:16 | exploratory | Post hoc. 2x compute vs 1x. |
| C17 | Last-11, our method vs random skipping: interval includes zero (narrowly). | +1964.5 points (+43.9%); 95% interval -106.6 to +4035.6 (-2.4% to +90.3%); p 0.0304 | RESULT_a4_last11.md:17 | exploratory | Post hoc. 2x compute vs 1x. |
| C18 | Last-11, our method vs reproduced DIAMOND: interval above zero. | +2285.5 points (+51.1% of reproduced DIAMOND's last-11 mean); 95% interval +228.1 to +4343.0 (+5.1% to +97.1%); 10 vs 5 runs | RESULT_a4_last11.md:18 | exploratory | Post hoc, so not a passed test. 2x compute. Weight averaging alone is at 130.2% (C15). Baseline runs are from October (C2). |
| C19 | Last-11, random skipping vs weight averaging. | -1027.2 points (-23.0%); 95% interval -2080.7 to +26.3 | RESULT_a4_last11.md:19 | exploratory | Interval includes zero (narrowly). |
| C20 | The last-11 score rests on 11 times more episodes per run. The spread between runs is smaller for three groups and larger for reproduced DIAMOND. | SD across runs, last-11 vs final: our method 2820.7 vs 3400.0; weight averaging 1250.1 vs 1419.0; random skipping 783.7 vs 988.6; reproduced DIAMOND 573.3 vs 376.3. 352 checkpoints, 35,200 episodes | RESULT_a4_last11.md:6, :10-13; RESULT_a4.md:8-11 | exploratory | "Less noisy" is true per run by design, not for every group's spread. |
| C21 | The re-evaluation matches the original final scores. | 24 of 27 runs within 2 standard errors (about 84% expected) | RESULT_a4_last11.md:21 | exploratory | None |

## D. Quick tests on trained models (offline): Qbert fresh block, Krull block K2, Boxing

All numbers here are errors of imagined returns of the final agent, not game scores. "Lower error has not been shown to raise score" (RESULT_a16k.md:32; RESULT_a18_audit.md:211).

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C22 | Qbert, test fixed in advance on new data: when the steps our check flags are left out, the average error of the kept steps is about half the error with weight averaging and no skipping. | -50.9% (95% -66.3 to -37.2), % of the error with weight averaging (0.696) | RESULT_a16.md:34-36, :40, :44 | pre-registered-passed | Kept steps only (the 31% left out are not counted). Offline, not game score. The rule was chosen on a first data block among 17 candidates (RESULT_a16.md:22), then fixed and confirmed on a new block. |
| C23 | Qbert, same test against two simple alternatives: both passed. | vs random skipping -49.8% (-65.3 to -36.0); vs skipping by position in the imagined sequence -48.2% (-64.5 to -33.7); base: kept-steps error of that alternative | RESULT_a16.md:41-42, :44 | pre-registered-passed | Kept steps only. Offline. |
| C24 | Krull, the same frozen rule, test fixed in advance: passed and repeated on a second block. | vs weight averaging -28.5% (-36.9 to -20.6), % of the error with weight averaging (2.4602); vs random skipping -28.9% (-37.0 to -20.6); vs position -24.9% (-33.5 to -16.6). Second block: -25.0% (-29.6 to -20.6) | RESULT_a16k.md:13-17, :22 | pre-registered-passed | Kept steps only. Offline. This is a quick test on Krull, not the Krull score test (C52). |
| C25 | Boxing, extra check with the same rule: same direction. | -25.3% (-54.6 to -11.5), % of the error with weight averaging (0.828) | RESULT_a16.md:36, :46 | report-only | Stated in advance to decide nothing. Wide interval. Kept steps only. Offline. |
| C26 | The kept-steps error drops in every one of the 5 reproduced models on each game. | Qbert -47.8 -67.3 -47.8 -67.9 -31.2; Krull -38.8 -30.4 -19.6 -34.9 -18.4; Boxing -25.3 -13.4 -6.8 -82.4 -65.8 (% of each model's error with weight averaging); 5 of 5 each | RESULT_a16.md:40; RESULT_a16k.md:14, :23; RESULT_a18_audit.md:19, :194-197 | report-only | "Every run" means 5 models per game. With 5 of 5 the smallest possible sign-test p is 1/32. Kept steps only. |
| C27 | Leaving out random steps barely changes the kept-steps error. | Qbert -2.1% (-4.6 to +0.3); Krull +0.5% (-1.1 to +2.0); Boxing -0.2% (-1.4 to +0.9); % of the error with weight averaging | RESULT_a18_audit.md:72, :132, :92 | exploratory | None |
| C28 | Of the steps our check flags, a little over half are among the worst 31% of steps by error; a random pick gets about 31%. | Qbert 0.564 (0.505 to 0.621); Boxing 0.532 (0.417 to 0.652); Krull 0.525 (0.491 to 0.558). Random 0.303, 0.310, 0.310. Base: share of flagged steps | RESULT_a18_audit.md:62, :83, :123; :72, :92, :132; definition :30 | exploratory | A re-score of data blocks already read, "not a new confirmation" (RESULT_a18_audit.md:2, :211-212). It is not what the tests fixed in advance measured (those are C22-C24). Krull is 52.5%. Almost half of the flagged steps are not among the worst 31%. |
| C29 | Stricter count over all steps (a skipped step is charged the error of the agent's own value estimate): skipping makes the Qbert error worse, and helps a little on Krull and Boxing. | Qbert +10.4% (+1.0 to +18.0); Krull -3.9% (-6.4 to -1.2); Boxing -9.2% (-12.7 to -6.0); % of the error with weight averaging and no skipping | RESULT_a18_audit.md:62, :123, :83; definition :31-32 | exploratory | The charge is an assumption about what a skipped step costs (RESULT_a18_audit.md:212). On Qbert even skipping the truly worst 31% gives -0.6% (RESULT_a18_audit.md:74). |
| C30 | On the stricter count, our check is no better than random skipping on Qbert, not clearly better on Krull K2, and better on Boxing. | random skipping: Qbert +6.5% (+3.0 to +9.3), Krull -2.1%, Boxing -3.1%. Random minus ours, in points: Qbert -3.8 (-9.0 to +2.2); Krull +1.8 (-0.1 to +3.6); Boxing +6.2 (+3.2 to +9.4) | RESULT_a18_audit.md:72, :132, :92 | exploratory | Same assumption as C29. On the first Krull block the difference is clear (+2.8, +1.5 to +4.3; RESULT_a18_audit.md:112). |
| C31 | Simpler rules at the same cost also lower the kept-steps error, less than our check. | our check without the value estimate: Qbert -24.8%, Krull -16.1%, Boxing -24.2%. The same model run twice with different noise: Qbert -36.5% (-52.7 to -20.0). % of the error with weight averaging | RESULT_a18_audit.md:63, :124, :84, :64 | exploratory | The two-noise rule was scored on Qbert only in these blocks. On Qbert its interval overlaps ours. |
| C32 | A cheaper rule (normal compute) also works on all three games, with a smaller drop: the uncertainty of the model's reward prediction. | Qbert -13.5% (-32.1 to -0.4); Krull -10.1% (-14.3 to -6.2); Boxing -10.7% (-17.8 to -7.3); % of the error with weight averaging; 1.0x compute | RESULT_a18_audit.md:71, :131, :91 | exploratory | About a quarter to two fifths of our check's drop, at half the imagination compute. |
| C33 | Another cheap rule, flagging the steps with the largest imagined return, works on Qbert but makes Krull and Boxing worse. | Qbert -38.3% (-50.4 to -24.5); Krull +24.7% (+20.6 to +28.8); Boxing +28.6% (+22.4 to +36.5); 1.0x compute | RESULT_a18_audit.md:67, :127, :87 | exploratory | On Qbert its interval overlaps ours (C22). |
| C34 | Skipping by position alone gives a small drop on all three games. | Qbert -5.2% (-7.0 to -3.2); Krull -4.8% (-5.7 to -3.9); Boxing -2.7% (-4.2 to -1.7) | RESULT_a18_audit.md:73, :133, :93 | exploratory | None |

## E. Analysis of all 26 Atari 100k games (DIAMOND's released models)

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C35 | In 17 of the 26 games, imagination errors concentrate at steps where a reward occurs. | 17 of 26 games with the lower end of the interval above 1; median ratio 1.52 (share of error at reward steps divided by share of steps) | RESULT_a19_26games.md:200 | exploratory | One released model per game, not our runs. In Frostbite, KungFuMaster and MsPacman reward steps hold less than their share (RESULT_a19_26games.md:57, :63, :64). |
| C36 | A related check (the same model run twice with different random noise) beats a random pick in 23 of the 26 games on the kept-steps error. | interval below zero in 23 games, above zero in 1 (MsPacman), includes zero in 2 (Frostbite, KungFuMaster). 23 + 1 + 2 = 26 | RESULT_a19_26games.md:198, :152, :158, :159 | exploratory | A different signal than our check: one released model has no weight average (RESULT_a19_26games.md:204). Kept steps only. 2x compute. Released models, not our runs. |
| C37 | Medians of the related check over the 26 games. | median ranking quality 0.463 vs 0.310 for random (1 = perfect); median share of error on flagged steps 14.2 points above random | RESULT_a19_26games.md:198 | exploratory | Same as C36. |
| C38 | Stricter count over all steps, 26 games: the related check lowers the error by about 1% in the median game; random skipping by 0%. | median -1.1% (related check); -0.0% (random); -8.8% (skipping the truly worst 31%); -19.3% (best possible 31% under this count). % of the error with no skipping | RESULT_a20_ceiling_a19.md:140 | exploratory | Related check, not our check (RESULT_a20_ceiling_a19.md:149). Same charging assumption as C29. |
| C39 | The cheaper reward-uncertainty rule beats a random pick in 15 of the 26 games and is worse in 4. | 15 below zero, 4 above zero; median ranking quality 0.347 | RESULT_a19_26games.md:199 | exploratory | Kept steps only. |
| C40 | The 26-game analysis is exploratory and makes no claim about game score. | 26 games, 5 data blocks per game from one model | RESULT_a19_26games.md:2, :202-205 | exploratory | Blocks differ only in the episodes played, not in training seeds. |

## F. Code equivalence test

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C41 | With the method switched off, our code trains bit-for-bit like the official DIAMOND code. | 0 of 377 logged values differ; all weights and collected episodes identical; 3 code versions checked | RESULT_r6_equivalence.md:24, :72-74 | report-only (a code check, not a pre-registered test, :3-4) | A short test: 3 epochs, CPU, batch 8. GPU arithmetic and the compiled model were not run (RESULT_r6_equivalence.md:87-90). |
| C42 | Weight averaging trains identically on the two code builds that the Qbert groups used, so the two fixed comparisons are not confounded by code. | bitwise identical | RESULT_r6_equivalence.md:75, :99-101 | report-only | Two other possible causes stay open: mixed GPU types, and baseline runs from October vs the other groups from November-December (RESULT_r6_equivalence.md:91-92). |

## G. First version of the method

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C43 | The first version (it regenerates flagged frames) scored +12% above reproduced DIAMOND on Qbert; not shown. | 4902.9 vs 4367.7: +535.2 points (+12.3% of reproduced DIAMOND's mean); 95% interval -285.4 to +1355.8; 5 vs 5 runs | RESULT_g1.md:18, :20, :23; PLAN_AGENT.md:115 | pre-registered-not-shown | Interval includes zero. A different method with a different signal than our check. One run carries much of it: without it +5.7% (RESULT_g1.md:21). |

## H. Planning with the world model at play time

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C44 | Letting a trained agent plan with the world model while it plays lowered the Qbert score, with and without our check, and the idea was stopped by a rule set in advance. | no planning 4312.5; planning 2182.5 (-49.4% of the no-planning score, interval -3231 to -1049 points); planning with our check 2546.2 (-41.0%, -3036 to -526). Two further planning variants: -31.9% and -70.5% | RESULT_ideap_smoke.md:1, :6-10, :12 | exploratory | Small test: 5 agents x 4 episodes = 20 episodes per variant. All four planning variants were lower. |

## I. Run status and dated plan (as of 9 Dec 2026)

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C45 | Krull score test: 6 of its 15 runs are finished; no score has been read. | 6 of 15 | docs/RUNS.md:432, :429; PLAN_AGENT.md:294 | run record | Scores stay unread until all started Krull runs are over. |
| C46 | The GPU cluster had faults on 9 Dec. | 5 faulty nodes; 5 GPUs running, 4 training; cap 11 | docs/RUNS.md:429-433 | run record | None |
| C47 | Krull is expected complete on 27 Dec at the current 4 to 5 GPUs (23 Dec only with 7), latest 3 Jan. | 27 Dec / 23 Dec / 3 Jan | PLAN_AGENT.md:498; docs/TODO.md:335 | plan | An estimate (assumes 75% uptime). 23 Dec needs more GPUs than run now. |
| C48 | Amidar, the first extra game, is expected complete on 6 Jan at the current GPUs (28 Dec only with 7), latest 10 Jan; 3 runs of our method and 3 of weight averaging. | 6 Jan / 28 Dec / 10 Jan; 3 + 3 runs | PLAN_AGENT.md:498, :489, :495 | plan | Same as C47. A game counts as complete only with all 6 runs over (PLAN_AGENT.md:490). |
| C49 | BattleZone, Frostbite and KungFuMaster are expected to be incomplete at the 10 Jan cut on the current GPUs. | last start 3 Jan, cut 10 Jan | PLAN_AGENT.md:497, :490, :494; docs/TODO.md:335 | plan | The plan states "incomplete", not "at risk". They are reported with their run counts. |
| C50 | On 29 Nov Prof. Shen was told the paper would have scores on six games. | Qbert, Krull, Amidar, BattleZone, Frostbite, KungFuMaster | docs/drafts/prof_sent_20261129_actual.md:9-10 | run record (what was sent) | He was not told the run counts 10/10/7 or the 3 Jan / 10 Jan limits (same file :2-3). |
| C51 | Draft dates. | 11 Dec: draft with a page of listed gaps. 16 Dec (latest 18 Dec): complete compiled draft | docs/TODO.md:336 | plan | 14 pending items and a related-work pass are still open (same line). |
| C52 | The Krull score test is the only registered test left. Because the Qbert comparisons were not shown, Krull is reported as a second estimate that cannot support a claim on its own. | 15 runs | PLAN_AGENT.md:427, :496, :294; docs/RUNS.md:419 | plan (pre-registered rule) | Must travel with any sentence about what Krull will show. |
| C53 | ICML 2027 dates. | abstract 14 Jan 2027, paper 22 Jan 2027 (AoE); title and abstract can be edited until 22 Jan | PLAN_AGENT.md:303; docs/TODO.md:338; docs/drafts/prof_sent_20261129_actual.md:14 | plan | Dates are from project notes, not re-read from the ICML call here. |
| C54 | The Qbert result is in the paper draft. | final scores filled 7 Dec; last-11 numbers 8 Dec | docs/RUNS.md:419; docs/TODO.md:333 | run record | LaTeX build and 14 pending items still open (docs/TODO.md:333). |
| C55 | Same-compute DIAMOND on Qbert (6 denoising steps): three of its 10 runs are still unstarted or waiting; 7 to 9 of 10 are expected by 10 Jan. | 3 waiting (runs 27, 28, 29); 7 to 9 of 10 expected | PLAN_AGENT.md:495, :497 | plan | Its comparison with our method has not been read (PLAN_AGENT.md:359). "7 finished" has no line in the named range (see "No source found"). |
| C56 | The script that reads the Krull result is due 14 Dec and does not exist yet. | 14 Dec | docs/TODO.md:337; PLAN_AGENT.md:498 | plan | None |
| C57 | The title is not decided. Two internal reviews said "Repair" and "Self-Verifying" overreach; final wording comes after the Krull read. | none | docs/TODO.md:338 | plan | None |
| C58 | Prof. Shen has had no update since 29 Nov and has not yet been asked about the reviewer duty and author accounts. | accounts for all authors by 8 Jan | docs/TODO.md:339-340 | run record | None |

## No source found (not usable in a message until a source line is added)

- Reproduction of DIAMOND on Krull and Boxing ("all three match the paper"): only the 29 Nov text to Prof. Shen says so (docs/drafts/prof_sent_20261129_actual.md:5). No result line in the sources of this sheet.
- Interval for weight averaging vs reproduced DIAMOND (C11): docs/RUNS.md:419 says "interval above 0"; the value is in saver_atari/RESULT_a4_explain.md, which is not in the source list.
- "7 of 10 same-compute DIAMOND runs are finished": no line in docs/RUNS.md 409-433 or docs/TODO.md 329-340. The only line found is docs/RUNS.md:318 (21 Nov, outside the named range): "6-step arm 20-29 now 7 over". C55 is consistent with it.
- "5 runs per method on Krull": implied (15 runs, three groups; PLAN_AGENT.md:294, :495), not stated in one line of the named ranges.
- "A training run takes about a week": no line. Quick tests "hours to a few days" is partly covered (70 minutes for the Krull quick test, RESULT_a16k.md:8; about 58 hours on CPU for the 26 games, docs/RUNS.md:412).
- "Authors cannot be added after 14 Jan": no line (docs/TODO.md:339 only says accounts for all authors by 8 Jan).
- "I will confirm by 20 Dec" (the three late games) and "comments by 5 Jan": no plan line.
- "Alek and I have settled on a plan": no line in the sources.
