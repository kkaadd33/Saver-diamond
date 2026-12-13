# SAVER on DIAMOND: project facts for quick Q&A (built 11 Dec 2026)

## PART 1: Questions Prof. Shen may ask, with answers

# Question-and-answer sheet for the meeting (9 Dec 2026)

For Khaled, to answer Prof. Shen's 30 questions on docs/drafts/group_teams_20261209.md. Same order as the question list. Each answer names its source: a row of docs/CLAIMS.md (C..) or file:line. Short file names: PLAN.md = saver_atari/PLAN.md, PLAN_AGENT.md = saver_atari/PLAN_AGENT.md, RESULT_a*.md = saver_atari/RESULT_a*.md, main.tex = paper/overleaf/main.tex. "Not in the files" means the listed sources hold no answer. No Krull, Amidar or other new-game score is in this sheet; none has been read.

Weak points to say plainly, before he asks:
- No gain in game score is statistically shown: not against reproduced DIAMOND, not against either control (C5, C6, C7).
- Scores will exist on three games (Qbert, Krull, Amidar), and only Qbert has 10 runs per method (C47, C48, C49).
- Once skipped steps are charged, skipping does not lower the offline error on Qbert (C29, C30).
- Our method costs twice the world-model calls of its controls, and the same-compute baseline has not been read (C14, C55).
- The title word "Repair" is not supported by a result (C57).

## MUST

**1. What is "error"? Against which ground truth? Unit? Per step or per rollout?**
Per imagined step. It is the gap between the return the agent learns from in imagination (imagined rewards plus the agent's value estimates on the imagined frames) and the same return computed from the real rewards and real frames. Unit: clipped reward points (each reward counted as +1, 0 or -1), lower is better. The real side exists because the trained agent plays new real episodes and the world model imagines 15 steps from 4 real frames with the same recorded actions. It is not a pixel error.
Source: C59, C60 (main.tex:273-276; PLAN.md:11-14, :312).

**2. Disagree in what quantity? Which distance? 31% per batch or a threshold?**
In the imagined return. Both futures start from the same frames with the same actions; per step we take the absolute difference of the two returns. In training, the 31% is taken per batch: 149 of the 480 steps (32 futures of 15 steps) get no actor and no critic loss. In the offline tests the 31% was taken per trained agent.
Source: C61 (main.tex:200-205; PLAN_AGENT.md:180-185; RESULT_a18_audit.md:8).

**3. Why 31%? Chosen on which data, before the tests? How sensitive?**
It was picked once on a first block of Qbert data, among four rates (2, 5, 10, 31%), by a rule written in advance, and committed before the test block existed. It also equals the budget of the first version (10 of 32 frames). Offline, lower rates give smaller drops on the Qbert test block (10%: -31.8%, 5%: -23.0%, 2%: -12.6%). Sensitivity of the game score to the rate: Not in the files; no other rate was run in training, and that would need new training runs.
Source: C62 (main.tex:205-206, :285-289; RESULT_a16.md:4, :21-22, :45; PLAN_AGENT.md:201).

**4. Is the average an EMA? Over what horizon? What does the "weight averaging alone" control do? Why is it 38% above reproduced DIAMOND?**
It is a weighted average of the world model's own saved checkpoints (up to 12 kept, weight 0.8 per 5 epochs of age), recomputed at each agent-training phase, with no extra training. It is not a running average updated every step. In the control, the agent learns from the imagination of this averaged model with no skipping, at normal compute. Its lead is +1,660 points (+38.0%), 95% interval +608 to +2,713, exploratory. Why it helps: Not in the files as a tested explanation. What the files give: offline, the averaged model has a 24.0% lower error than plain DIAMOND on Qbert development data, and the comparison is not clean (baseline runs from October, the others from November and December). A test would need baseline runs made in the same weeks.
Source: C63, C64, C70, C11 (main.tex:197-199, :208, :723-727).

**5. What exactly was the test fixed in advance? Where and when? What would a failure look like?**
Quantity: average error over the kept steps when the flagged 31% are left out. Three comparisons on new Qbert data: against weight averaging with no skipping, against skipping a random 31%, and against skipping by position in the imagined sequence. Pass rule: the upper end of each 95% bootstrap interval is below zero, with Holm correction over the three. All three passed (-50.9%, -49.8%, -48.2%). It was written as amendment A16 on 9 Nov and committed before any run; the choice of check and rate was committed before the test block existed. A failure would have been any of the three intervals including zero, or no eligible candidate on the first block (then the test block would not have been read).
Source: C22, C23, C65 (PLAN.md:325-332; RESULT_a16.md:3-4, :40-44).

**6. 50% of what raw value? Why is the reference weight averaging and not plain DIAMOND? Same set of steps?**
Raw reference errors, in clipped reward points: Qbert 0.696, Krull 2.4602, Boxing 0.828 (weight averaging, no skipping, all steps). The reference is weight averaging because the agent in our method imagines with the averaged model, so that is the model whose steps we skip; an earlier test also showed the averaged model alone had the lowest error, so a check has to beat it. It is not the same set of steps: ours is the kept 69%, the reference is all steps. That is the caveat in the message. The comparison with random skipping does compare kept sets of the same size (C23). With plain DIAMOND as the base, the kept-steps drop is -57.2% on Qbert, -30.9% on Krull and -32.4% on Boxing (exploratory).
Source: C22, C24, C25 (RESULT_a16.md:36; RESULT_a16k.md:13; PLAN.md:247-249; main.tex:435-436).

**7. How can skipping change the error on skipped steps? What stands in for a skipped step? Why worse on Qbert? Which number does the agent experience?**
A skipped step gives the agent no learning target, so its value estimate stays where it was. In the stricter count, a skipped step is charged the error of the agent's own value estimate at that step, and kept steps keep their error. It gets worse on Qbert because a step with a wrong target can still be closer to the truth than the agent's own estimate: on Qbert even skipping the truly worst 31% gives only -0.6%. The agent's losses see only the kept steps (the 50% number); the stricter count is our estimate of what the lost targets cost. It is an assumption, and it does not model what the actor loses.
Source: C29, C30 (RESULT_a18_audit.md:31-32, :212; main.tex:395-408).

**8. With 56% against 31%, and no drop in total error, by what mechanism should skipping raise the score?**
The hypothesis was: the agent learns from targets, so removing the targets with the largest error should give it cleaner learning (kept-steps error -50.9% on Qbert). Honest answer: the stricter count does not support this on Qbert, and the score test did not show a gain. A shown mechanism is Not in the files. The paper says so: a lower model error need not give a higher score, and removing a step also removes its target.
Source: PLAN_AGENT.md:174-176; main.tex:738-747, :771-776; C29.

**9. Which interval, which correction? Actual intervals? What was the test powered for?**
Welch test, 95% two-sided interval, one-sided level 0.025, Holm correction across the two comparisons. Against weight averaging: +322 points, 95% interval -2,215 to +2,860, p 0.39. Against random skipping: +1,593 points, interval -910 to +4,097, p 0.09. Planned power at 10 against 10 runs: 80% for a true gain of about 1.48 standard deviations, which is 13 to 22% of the reproduced Qbert mean for the planned spread. With the observed spread the test resolves only much larger gains.
Source: C5, C6, C71 (RESULT_a4.md:14-15; PLAN_AGENT.md:188-190, :288-289).

**10. Why is the spread so large? Normal for Qbert? What spread was planned?**
The plan assumed a standard deviation of 376 to 660 points. Observed: reproduced DIAMOND 376, published DIAMOND 427, random skipping 989, weight averaging 1,419, our method 3,400. So the spread is far above DIAMOND's, and largest for our method. One description from the exploratory re-evaluation: 15.6% of our method's test episodes score above 10,000 points, against 0.01% for weight averaging and 0% for the other two, and the agent moves between score levels from one checkpoint to the next. The cause is Not in the files; it is a weak point. It would need a study of the training curves of these runs.
Source: C8, C3, C71 (RESULT_qbert.md:8-9; RESULT_a4_last11.md:10-13; PLAN_AGENT.md:288-289, :432).

**11. Why 7 runs of random skipping? 27 of how many? What is the cut-off, and when was it set?**
40 runs were planned: 15 of our method, 15 of weight averaging, 10 of random skipping. The rule, written on 16 Nov with all scores hidden, was that any run not started by 1 Dec is not run. 27 had started: 10, 10 and 7. None failed and none was dropped; the other 13 never started, because free GPUs went to Krull first, by a rule that used no score. The 7 are the first 7 in a fixed start order, so the set was not chosen by score. With 7 runs the second comparison has less power.
Source: C68, C4 (PLAN_AGENT.md:216-218, :223, :325-329, :355-356; RESULT_a4.md:4).

**12. What does the DIAMOND paper report for Qbert? Does the reproduction match? On how many games?**
Three games, 5 runs each, by a rule fixed before the scores were seen: Qbert 4,367.7 against the published 4,499.3 (97.1%), Krull 8,344.8 against 8,610.1, Boxing 93.9 against 86.9. All three pass. Our Qbert baseline is 131.6 points (2.9%) below the published one, so percentages against it are slightly higher than against the published number: our method would be about 41% above the published mean (6,350.2 / 4,499.3) instead of 45%.
Source: C1, C69 (RESULT_qbert.md:3-12; RESULT_krull.md:3-12; RESULT.md:3-12). The 41% is arithmetic made here.

**13. What is the paper's claim on agent performance, in one sentence?**
The paper claims a label-free check that finds unreliable imagined steps offline (fixed in advance on Qbert, repeated on Krull), and it reports that skipping those steps did not give a score gain that the pre-registered Qbert test could show, at twice the world-model calls. So yes: an offline result with an inconclusive score result. "Not shown" is not "no effect": the intervals are wide.
Source: main.tex:783-789; C5, C6, C7; PLAN_AGENT.md:289.

**14. How is the extra compute spent in the same-compute baseline? Its score? Why is it not in the results?**
It is plain DIAMOND with 6 denoising steps per frame instead of 3, which is 2.0x the world-model calls, the same as our method. Its score has not been read: by the rule set in advance it is read once, when its group of runs is over, and it is report-only. A second same-compute baseline (plain DIAMOND with about 1.9x more imagination, 5 runs) is also running. Weak point: this is the comparison a reviewer asks for first and we do not have it yet. Note: "7 of 10 finished" has only one source line, docs/RUNS.md:318 of 21 Nov (see the "No source found" list in CLAIMS.md); the plan expects 7 to 9 of 10 by 10 Jan.
Source: C55 (PLAN_AGENT.md:304-305, :318-322, :359, :497; main.tex:706-707).

**15. Twice which cost? Wall-clock and total training cost?**
Twice the denoiser (world-model) calls during imagination: two passes per imagined frame instead of one. The controls and reproduced DIAMOND use the normal amount. It is not twice the whole training run. A measured wall-clock or total cost per run is Not in the files. The only number is a planning estimate from run speeds, about 5 epochs per hour for our method against about 7 for the others; a measured figure would need the run times from the job records.
Source: C14 (RESULT_a4.md:17; main.tex:207; PLAN_AGENT.md:331).

**16. How is the "related check" related? Why not the same check? What does it tell about our method? What about the 3 games?**
It compares two imagined futures of the same single model that differ only in random noise; ours compares the current model with its weight average. We could not run ours there because a released model is one checkpoint and has no weight average. "Beats random" means a lower error on the kept steps than skipping a random 31%; median ranking quality is 0.463 against 0.310 for random. On Qbert, where we have both, the noise-only check gives about 0.7 of our check's drop (-36.5% against -50.9%). So the 26 games show that disagreement between two imagined futures finds bad steps broadly; they do not test our exact check. The 3 games: MsPacman is worse than random; Frostbite and KungFuMaster include zero. Under the stricter count the gain is about 1% in the median game.
Source: C36, C37, C38, C31 (RESULT_a19_26games.md:198, :204; main.tex:477-481).

**17. What is a reward step? What does "concentrate" mean? The other 9 games? Does the check just detect reward steps?**
A reward step is a step where the real game gives a non-zero reward. "Concentrate" means reward steps hold a larger share of the error than their share of steps; the median ratio is 1.52, and in 17 games the lower end of the interval is above 1. In the other 9 it is not shown; in Frostbite, KungFuMaster and MsPacman reward steps hold less than their share. Simple reward-based flags were tried: the model's probability of a reward makes the kept-steps error worse on Krull, and the uncertainty of the reward prediction lowers it by 10 to 13% on the three games, against 25 to 51% for our check. On Qbert only about 16% of the flagged steps are reward steps, so the check is not a reward detector, though it does take 54.2% of the reward steps there.
Source: C66, C35, C32 (PLAN.md:455-456; main.tex:468-473, :484, :775-777).

**18. 44% of flagged steps are not bad. What is the recall? Is 56% useful? What would an oracle give?**
The flagged set and the "worst 31%" set have the same size, so recall equals precision: the check misses about 44% of the worst steps on Qbert, 47% on Boxing and 47.5% on Krull. An oracle that skips the truly worst 31% gives, under the stricter count, -0.6% on Qbert, -14.3% on Krull and -23.9% on Boxing; the best possible skip of 31% gives -18.4%, -24.4% and -35.0%. So a better skip exists on every game, and our check takes part of that room on Krull and Boxing and none on Qbert. An oracle on game score is Not in the files, and cannot be run in training, because it needs the real future.
Source: C28, C29 (RESULT_a18_audit.md:30; main.tex:402-408, :431-432).

**19. Separate Krull offline from Krull online. If Krull cannot support a claim alone, what Krull result would change the conclusion? Why spend the GPUs?**
Krull offline test: done and passed (-28.5% on the deciding block, repeated on a second block). Krull score test: running, 6 of 15 runs finished, no score read. By the rule set in advance, since Qbert did not pass, no Krull result can make a method claim; it gives a second estimate of the same two differences. We run it because its 15 runs were registered to finish whatever Qbert shows, and because one trained game is the standard reviewer objection. Weak point: with 5 against 5 runs Krull only detects gains of about 20 to 23%.
Source: C24, C45, C52 (PLAN_AGENT.md:258, :294-297, :427).

**20. The title promises "Repair". Which result shows repair?**
None. The regeneration version is not shown (+12%, interval includes zero) and the skip version is not shown on score. The title is a working title and not decided; two internal reviews already said "Repair" and "Self-Verifying" overreach. The final wording comes after the Krull result.
Source: C57, C43, C5, C6 (docs/TODO.md:338).

**21. Is three games enough for ICML main track? How were the games chosen, and before seeing scores?**
Qbert was fixed on 25 Oct before any run (room to improve). Krull was chosen after its offline test passed and while every Qbert score of this method was hidden; the paper discloses this. The four extra games come from an outside rule (the games in both Atari-10 and Atari 100k), fixed before any of their runs existed. Amidar has 3 runs of our method and 3 of weight averaging; it has no random-skipping control and no baseline of our own (the published DIAMOND scores serve as a reference column). Whether this is enough: Not in the files as an answer. Our own check of the literature found no accepted world-model paper whose main result rests on 2 Atari games; the 26-game offline analysis is our breadth. This is a weak point.
Source: PLAN_AGENT.md:7, :257-261, :295, :334-336, :364-370; C48, C49.

## NICE

**22. Score of which checkpoint, which policy, after how many steps, raw or normalised?**
The final agent of each run (epoch 1000, after 100k real game steps) plays 100 test episodes of the real game with the official test settings (epsilon 0). The score is their mean, in raw game points, not human-normalised.
Source: C67 (RESULT.md:21-22; PLAN_AGENT.md:16, :433; RESULT_a4.md:3).

**23. Why 11 checkpoints? What span? How do I know 11 was not chosen to exclude zero? What do 5 or 20 give?**
11 is the number of agent checkpoints every run keeps under the official DIAMOND setting (one every 5 epochs, the last 11 kept), so it covers epochs 950 to 1000 of 1000. The definition was written and dated before any last-11 number or its script existed, but after the main Qbert result was seen, so it is post hoc and exploratory. 20 is not possible (only 11 are kept). 5 or other counts: Not in the files; it could be computed from the stored episodes.
Source: C15, C18 (PLAN_AGENT.md:431-433).

**24. What is the median per method? Why means only?**
Medians: our method 5,927, weight averaging 6,293, random skipping 4,216, reproduced DIAMOND 4,272. Our median is below weight averaging's: a weak point, and consistent with "not shown". Means are reported because the test fixed in advance is a Welch test on means.
Source: C10 (RESULT_a4.md:27-53; RESULT_g1.md:12-16; PLAN_AGENT.md:188). The last two medians are read here from the run tables.

**25. "Bit-for-bit" on what, for how long? What does it rule out?**
All 377 logged values, all weights, optimiser states and collected episodes are identical over 3 epochs, on CPU with a small batch, for three versions of our code with the method off. It rules out that a code difference explains the gap between reproduced DIAMOND and the other groups, or between the groups that ran on two code builds. It does not rule out mixed GPU types or the October against November-December timing.
Source: C41, C42 (RESULT_r6_equivalence.md:24, :72-75, :87-92).

**26. Why was the first version dropped? When? Is the new one still label-free?**
Two reasons, both before the new method was built. The first check found bad windows but not bad steps (flagged steps held 37.9% of the error against 30.4% for random), and its score test on Qbert was not shown (+12.3%, interval includes zero). The new method was written on 9 Nov before any of its code or runs existed. It is label-free in the same sense: no labels, no extra trained network, only a second imagined future.
Source: C43 (PLAN.md:303-304; RESULT_g1.md:20-23; PLAN_AGENT.md:173-176; RESULT_a16.md:24).

**27. Define "exploratory". Consequence for the paper?**
Exploratory means the analysis is not one of the tests fixed in advance. It decides nothing and is not a claim; in the paper it is labelled and serves as supporting material. Some exploratory analyses were written down before their numbers (the 26 games), one was defined after seeing a result (the last-11 score).
Source: C65 (RESULT_a19_26games.md:2; RESULT_a18_audit.md:2, :211-212; PLAN_AGENT.md:432).

**28. Are the 5 models the same ones on which 31% was chosen? Is the test data held out?**
On Qbert, yes: the same 5 trained agents, with new episodes and new windows for the test. The test data is new real play that was never used in training. On Krull and Boxing nothing was chosen; the frozen rule from Qbert was applied. Weak point: the test uses new data from the same trained models, not newly trained models.
Source: C60, C22 (main.tex:289-290; PLAN.md:11, :372).

**29. Which four planning versions, how many runs, which game? Into the paper?**
Qbert, the 5 reproduced DIAMOND agents, 20 episodes per version (4 per agent): plain planning (-49.4%), planning with our check (-41.0%), planning with two futures per action and no check (-31.9%), planning with random dropping (-70.5%), all against no planning. It was a small pilot, stopped by a rule set in advance. The draft has it as a pending appendix item.
Source: C44 (RESULT_ideap_smoke.md:6-12; PLAN_AGENT.md:395-400; main.tex:710).

**30. What cluster issues, how many GPUs, what is cut first? Who is Alek?**
On 9 Dec five nodes were faulty; 5 GPUs were running (4 training) against a cap of 11. If the latest dates slip, cut first: BattleZone, Frostbite and KungFuMaster (reported as incomplete with their run counts), then the same-compute baselines are reported with the runs that are over. Krull comes first in the queue. Alek and his part: Not in the files.
Source: C46, C47, C49 (docs/RUNS.md:429-433; PLAN_AGENT.md:495-497).

## Notes on the revised message

- Every sentence added to the message comes from rows C59 to C68 plus C14, C24, C29, C36 and C45.
- No sentence was left without a source. Three things asked in the questions were kept out of the message because the files have no measured answer: total wall-clock cost (15), the cause of the large spread (10), the score of the same-compute baseline (14).
- Still without a source line in CLAIMS.md and already in the message before this revision: "Alek and I have settled on a plan", "7 of 10 are finished" (same-compute runs), "comments by 5 Jan".

## PART 2: Claims sheet (every number with its base, source, status, caveat)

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

## J. Definitions and design facts (added 9 Dec, evening, for the group message; each read from the source line)

Further sources read for this section: paper/overleaf/main.tex (method, reproduction, offline and agent sections), saver_atari/PLAN.md (header, A15, A16, A16k, A19), RESULT.md, RESULT_qbert.md, RESULT_krull.md (project root).

| id | claim in plain words | number(s) and base | source file:line | status | caveat that must travel |
|---|---|---|---|---|---|
| C59 | "Error" in the quick tests is defined per imagined step: the gap between the return the agent learns from in imagination and the same return computed from the real game. | e_k = abs(G_k - T_k). G_k = lambda-return of the imagined rewards with the agent's value estimates on the imagined frames; T_k = lambda-return of the real rewards with the value estimates on the real frames. Unit: sign-clipped reward points, lower is better; gamma 0.985, lambda 0.95, 15 steps | main.tex:273-276; PLAN.md:312; RESULT_a16.md:5; RESULT_a20_ceiling_a19.md:7-8 | definition | It is an error of the learning target, not of pixels and not a game score. The real target still uses the agent's own value estimate at the end (main.tex:276). Measured with the final (epoch-1000) agents only. |
| C60 | The real side of the error exists because the world model imagines from real play: the trained agent plays new real episodes, and the world model imagines 15 steps from 4 real frames with the same recorded actions, so every imagined step has a real step beside it. | 40 new episodes and 640 windows of 15 steps per trained agent, 5 agents per game; new real play, never used in training | PLAN.md:11-14, :251-252; main.tex:277-278; RESULT_a16k.md:7 | definition | New episodes of the same five trained agents per game, not new trained models (main.tex:289-290). |
| C61 | What the two imagined futures disagree in: the return. Both start from the same frames and use the same actions; per step the check is the absolute difference of the two imagined returns. In training, the 31% of steps with the largest difference in each batch get no actor and no critic loss. | d_G(k) = abs(G^A_k - G^W_k); batch 32 x 15 = 480 steps, 149 skipped | main.tex:200-205, :215-221; PLAN_AGENT.md:180-185 | definition | The check uses the agent's value estimates, so it depends on the critic (main.tex:202). The offline tests took the 31% per trained agent, not per batch, and used shared noise (main.tex:208-209, :278; RESULT_a18_audit.md:8). |
| C62 | Where 31% came from: it was picked once on a first (development) block of Qbert data, among four rates (2, 5, 10, 31%), by a rule written in advance, and committed before the test data existed. No other rate was run in training. | 88 combinations (11 signals x 4 rates x 2 uses), 17 eligible; the pick gave -44.1% (-59.2 to -30.6) on the development block. 31% equals the budget of the first version (10 of 32 frames) | main.tex:205-206, :285-289; PLAN.md:325-329; RESULT_a16.md:4, :21-22; PLAN_AGENT.md:201 | definition / run record | Best of many on one block is optimistic; that is why a new block was used for the test. Other rates offline on the Qbert test block: 10% -31.8%, 5% -23.0%, 2% -12.6% (RESULT_a16.md:45). No test of other rates on game score. |
| C63 | "An average of its recent weights" is a weighted average of the world model's own recently saved checkpoints, newer ones weighted more, with no extra training. | weights 0.8^(age/5), age in epochs; recomputed at each actor-critic phase from the current weights and every kept checkpoint (up to 12). The offline tests used a fixed average of the epoch 950-1000 checkpoints | main.tex:197-199, :208-209; PLAN.md:254 | definition | It is an average over saved checkpoints, not a running average updated every training step. |
| C64 | The "weight averaging alone" control: the agent learns from the imagination of the averaged model, with no second rollout and no skipping. Our method and random skipping also imagine with the averaged model. | 1.0x denoiser calls | main.tex:200, :633-634; PLAN_AGENT.md:180, :186 | definition | None |
| C65 | "Fixed in advance" means the test and its pass rule were written as a dated amendment before its data or scores existed. "Exploratory" means an analysis that is not one of those tests; it decides nothing and is not a claim. | Qbert offline test: plan committed 5ae6d5b before any run, pick committed d8a8e70 before the test block existed. Krull offline: filed 20 Nov before any Krull data. Score test: written 9 Nov before any code or run; later changes written while all scores were hidden | RESULT_a16.md:3-4; PLAN.md:302, :329, :368; RESULT_a16k.md:3; PLAN_AGENT.md:173, :211, :272; exploratory: RESULT_a18_audit.md:2, :211-212; RESULT_a19_26games.md:2; PLAN_AGENT.md:432 | definition | Some exploratory analyses were also filed before their numbers (A18, A19, A20) but still decide nothing; the last-11 score was defined after the Qbert result was seen. |
| C66 | A "reward step" is a step where the real game gives a non-zero reward. "Concentrate" means reward steps hold a larger share of the error than their share of steps. | ratio = share of error at reward steps / share of steps; 1.0 = no concentration | PLAN.md:455-456; RESULT_a19_26games.md:200 | definition | See C35. |
| C67 | "Game score" of a run: the final agent (after 100k real game steps, epoch 1000) plays 100 test episodes of the real game; the score is their mean, in raw game points. | 100 episodes, epsilon 0, last agent | RESULT.md:21-22; RESULT_a4.md:3; PLAN_AGENT.md:16, :433 | definition | Raw points, not human-normalised. One checkpoint only (see C8). |
| C68 | Planned and started runs of the Qbert score test: 40 were planned (15 our method, 15 weight averaging, 10 random skipping). Any run not started by the cut-off was not run. 27 started: 10, 10 and 7. | 15 + 15 + 10 = 40 planned; cut-off 1 Dec 2026 00:00 GST, written 16 Nov; started set frozen 29 Nov | PLAN_AGENT.md:216-218, :223, :279-282, :355-356 | run record | The cut-off and the frozen set were written while every score was hidden (PLAN_AGENT.md:211, :272, :352). Free GPUs went to Krull before the cut-off, by a rule that used no score (PLAN_AGENT.md:325-329). With 7 runs the second comparison has less power (PLAN_AGENT.md:289). |
| C69 | DIAMOND is reproduced on three games by a rule fixed before the scores were seen: Boxing, Qbert, Krull. | Boxing 93.9 (SD 4.9) vs published 86.9 (SD 11.6); Qbert 4367.7 (376.3) vs 4499.3 (427.2); Krull 8344.8 (846.6) vs 8610.1 (897.9); 5 runs per side | RESULT.md:3-12; RESULT_qbert.md:3-12; RESULT_krull.md:3-12; main.tex:254-256 | pre-registered-passed (reproduction rule) | With 5 runs per side the rule excludes only differences above about 15% (RESULT_qbert.md:13-14). |
| C70 | Interval of weight averaging alone vs reproduced DIAMOND on Qbert. | +1660.2 points (+38.0%); Welch 95% interval +607.9 to +2712.6 | main.tex:723-724 | exploratory | Not a registered test; baseline runs from October, the others November-December (main.tex:725-727). |
| C71 | The score test statistics as fixed in advance. | Welch test, 95% two-sided interval, one-sided alpha 0.025, Holm correction across the two comparisons. Planned power: at 10 vs 10 runs, 80% power for a true gain of about 1.48 SD = 13-22% of the reproduced Qbert mean, for an assumed SD of 376-660 points | PLAN_AGENT.md:188-190, :288-289; main.tex:637-640 | plan (pre-registered rule) | The observed SDs were 3400.0, 1419.0 and 988.6, so the test resolves only much larger gains. |

## No source found (not usable in a message until a source line is added)

- Reproduction of DIAMOND on Krull and Boxing: now sourced, see C69.
- Interval for weight averaging vs reproduced DIAMOND (C11): now sourced from main.tex, see C70.
- "7 of 10 same-compute DIAMOND runs are finished": no line in docs/RUNS.md 409-433 or docs/TODO.md 329-340. The only line found is docs/RUNS.md:318 (21 Nov, outside the named range): "6-step arm 20-29 now 7 over". C55 is consistent with it.
- "5 runs per method on Krull": implied (15 runs, three groups; PLAN_AGENT.md:294, :495), not stated in one line of the named ranges.
- "A training run takes about a week": no line. Quick tests "hours to a few days" is partly covered (70 minutes for the Krull quick test, RESULT_a16k.md:8; about 58 hours on CPU for the 26 games, docs/RUNS.md:412).
- "Authors cannot be added after 14 Jan": no line (docs/TODO.md:339 only says accounts for all authors by 8 Jan).
- "I will confirm by 20 Dec" (the three late games) and "comments by 5 Jan": no plan line.
- "Alek and I have settled on a plan": no line in the sources.

## PART 3: The group message of 9 Dec

Hello everyone,

Alek and I have settled on a plan up to the submission date. Here it is, together with our progress. We will go through it in detail at our next meeting.

Some terms first. Quick tests (offline) take models that are already trained and measure how wrong their imagined futures are. They take hours to a few days. Error is, for each imagined step, the gap between the return the agent learns from in imagination and the same return computed from the real game. We have the real one because the world model imagines from new real episodes with the same actions. Training runs (online) train a new agent from scratch and give the game score. Each one takes several days. Reproduced DIAMOND means our own runs of the unchanged DIAMOND baseline. The two controls are weight averaging alone and random skipping. In weight averaging alone, the agent learns from a world model whose weights are an average of its recently saved checkpoints, and no step is skipped. In random skipping, random steps are skipped instead of the flagged ones. Fixed in advance means written down and dated before we had seen any of the numbers. Exploratory means not one of those tests. It decides nothing and is not a claim by itself.

In short: our check flags the steps where the world model's imagination is unreliable. It passed an offline test fixed in advance on Qbert, and Krull repeated it. Two exploratory analyses add to this. A little over half of the steps it flags (56% on Qbert, 53% on Boxing, 52.5% on Krull) are among the worst 31% of steps by error, where a random pick gets 31%. And a related check beats a random pick on 23 of the 26 Atari 100k games. On game score, our method has the highest average on Qbert, but the spread between runs is large and its lead over the two controls is not statistically clear. Krull is running as the second score test.

1. Progress
- I reproduced DIAMOND and finished the main Qbert test. All 27 new training runs (of 40 planned) that started before the cut-off date we had set are done, plus the 5 reproduced DIAMOND runs.
- Krull, the same score test on a second game, is running. 6 of its 15 runs are finished. Its offline test is done and passed.
- The error analysis covers all 26 Atari 100k games.
- In a short test, our code with the method switched off trains bit-for-bit like the official DIAMOND code, which argues against the code as a cause of differences between the Qbert groups.
- The Qbert result is in the paper draft.

The method: the world model imagines the same future twice, once with its current weights and once with an average of its recent weights (its recently saved checkpoints, newer ones weighted more). The agent then leaves out of its learning the 31% of steps in each batch where the two disagree most on the return (the flagged steps). We picked 31% among four rates on a first block of Qbert data, before the test data existed. We train no extra network, but imagination needs twice the world-model calls.

As in our original idea, the check runs at world-model inference, that is, while the world model imagines, with no labels and no trained extra network. The agent only uses imagination while it learns, so the check runs during agent training, not when the trained agent plays. Both the signal and the fix changed. The first version scored each imagined frame from the model's own denoising steps and regenerated the flagged frames. The current version compares two copies of the model and has the agent skip the flagged steps.

2. Results

Quick tests (offline): the check picks out bad steps.
- When the flagged steps are left out, the average error of the remaining steps is about 50% lower on Qbert, 28% on Krull and 25% on Boxing than the error with weight averaging and no skipping. This holds for each of the 5 reproduced DIAMOND models on every game, and leaving out random steps barely changes the error. We fixed the Qbert test in advance and it passed. Krull repeated it offline. Boxing was an extra check.
- In an exploratory re-analysis, a little over half of the steps the check flags (56% on Qbert, 53% on Boxing, 52.5% on Krull) are among the worst 31% of steps by error, where a random pick gets 31%.
- On DIAMOND's released models for all 26 games, imagination errors concentrate at reward steps (steps where the real game gives a reward) in 17 games. A related check, which runs the same model twice with different random noise, beats a random pick in 23 games. It is not our check, because a released model has no weight average. This analysis is exploratory.
- One caveat on these numbers. They count only the steps we keep. We can also count the error on all steps. A skipped step is then charged the error of the agent's own value estimate, because the agent learns nothing there. On this count, skipping makes the Qbert error about 10% worse. That is no better than skipping random steps. On Krull and Boxing it helps a little (about 4% and 9%). Across the 26 games the related check lowers the error by about 1% in the median game, and random skipping by 0%. The check tells us where the errors are. Whether skipping them helps is a question for the game score.

Training runs (online): highest average on Qbert, not clear against the controls.
- Each run's final agent plays 100 test episodes of the real game. The average Qbert score is: our method 6,350 (10 runs), weight averaging alone 6,028 (10 runs), random skipping 4,757 (7 runs), reproduced DIAMOND 4,368 (5 runs). Random skipping has 7 runs because only 7 of its 10 planned runs had started by the cut-off.
- We fixed two comparisons in advance, against weight averaging (322 points) and against random skipping (1,593 points). Neither passed. Our runs ranged from 587 to 13,010, far more than I had planned for, so both intervals include zero. The top run lifts our average. Without it our method would be at about 5,600, about 420 points below weight averaging (without its lowest run it would be at about 6,990).
- Our method is 45% above reproduced DIAMOND. That interval also includes zero, our method needs twice the world-model calls in imagination, and weight averaging alone is already 38% above reproduced DIAMOND.
- I also averaged each run's last 11 saved checkpoints, which rests on 11 times more test episodes per run. The order stays the same: 6,757, 5,819, 4,792 and 4,471. On this score our method is 51% above reproduced DIAMOND, with a 95% interval from +5% to +97%. The gaps to the two controls still include zero. I computed this score after seeing the result, so it is exploratory.
- Two side results. The first version of the method, which regenerates flagged steps, scored 12% above reproduced DIAMOND on Qbert (5 runs each, not statistically clear). Letting the agent plan with the world model while it plays lowered the score in all four versions we tried, so we stopped that idea.

3. Plan
We have had some issues with the GPU cluster, so the draft and run dates below come with a latest date.
- 11 Dec: draft with a list of what is still open. 16 Dec (latest 18 Dec): complete draft, with Krull and the extra games marked as pending.
- Around 27 Dec (latest 3 Jan): Krull, 5 runs per method.
- Around 6 Jan (latest 10 Jan): the first extra game, Amidar, 3 runs each of our method and of weight averaging. So I expect scores on three games (Qbert, Krull, Amidar), not the six we first planned. BattleZone, Frostbite and KungFuMaster will probably not be complete by 10 Jan. The paper would list them as incomplete, with their run counts.
- A separate set of runs, DIAMOND on Qbert with the same extra compute as our method: 7 of 10 are finished and go into the paper.
- 14 Jan: title, abstract and full author list. 22 Jan: final paper. Prof. Shen, your comments on the 16 Dec draft by 5 Jan would help most.

4. The paper
The paper leads with what the results support: a check that needs no labels and flags unreliable imagined steps. We show it in an offline test fixed in advance on Qbert and repeated on Krull. An exploratory analysis of a related check on all 26 games supports it (it beats a random pick in 23). The paper then reports the game-score test on Qbert as it came out. The Krull score test repeats that test on a second game. With 5 runs per method it gives a second estimate, and by the rule we set in advance it cannot support a claim by itself.

I suggest a working title, with the final wording after the Krull result: "Can Diffusion World Models Verify Their Own Imagination? Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL". ICML allows title changes until 22 January.

Best,
Khaled

## PART 4: Setup facts
- Atari 100k, DIAMOND official code, frame skip 4: the emulator runs at 60 fps, the agent and world model work at 15 steps per second (code/src/envs/env.py:33). 64x64 frames. Imagination horizon 15 steps (1 second of game time).
