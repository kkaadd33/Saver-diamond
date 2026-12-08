# Project report: self-verifying world models, 19 June to 7 December 2026

Written 7 Dec 2026 for Khaled. Every number carries its source file. Parts 0 to 4 follow in time order; each was written from the
files by a separate writer and ends with what it could not source. Scores of Krull and the new games are unread and do not appear.

## One-page summary

**Timeline**

| Period | What we worked on | Outcome | Part |
|---|---|---|---|
| 19 Jun - 11 Sep | TinyWorlds / LPWM on Zelda and three paper transfers (a different project) | Left when Prof. Shen asked for self-verification on 11 Sep | 0 |
| 14 Sep - 3 Oct | First self-verification versions (verifier network, then no new network); MiniGrid, Heist | Gain only on a weakly trained MiniGrid base (SAVER v1, E+U 7.91% to 3.67%, -4.23 pp [-6.83, -1.22]; Heist failed); a well-trained base left nothing to fix; none of the five 2-3 Oct studies showed a gain | 0 |
| 4 - 18 Oct | SAVER rework on Procgen Heist | Frame error (LPIPS) -1.8% [-3.0, -0.7] against random repair at equal compute; agent-position error not shown (-0.06 pp [-0.16, +0.03]); left | 1 |
| 19 Oct - 5 Nov | DIAMOND reproduced on Boxing, Qbert, Krull; first SAVER offline tests | Reproduction: no difference found on 3 games | 1 |
| 5 - 15 Nov | SAVER = flag frames and regenerate them at inference; offline series A1-A15; first Qbert agent test | Agent score +12.3%, not shown (9 Nov) | 2 |
| 15 Nov - 6 Dec | Main bet is the d_G skip in agent training (filed 9 Nov, runs from 15 Nov); A4 design; ICML plan | Offline localisation holds on 3 games; charged count mixed | 3 |
| 7 Dec | The one pre-registered Qbert read; follow-ups; return to inference-time uses | Read: not shown. Six inference-time uses: none shows a gain | 4 |

**What is established** (sources in Parts 2 to 4)
- DIAMOND reproduced on three games (no difference found; 5 runs per game cannot see gaps under about 15%; RESULT_qbert.md, RESULT_krull.md).
- The label-free check d_G finds the imagined steps with the largest return error on Qbert, Krull and Boxing (AP 0.600 on Qbert fresh
  against chance 0.31; saver_atari/RESULT_a18_audit.md).
- Imagined-return error sits at reward events (saver_atari/RESULT_a10.md).
- A best-possible 31% skip would cut charged critic-target error by 18.4% (Qbert) to 35.0% (Boxing) (saver_atari/RESULT_a20_ceiling.md).

**What is not shown**
- That skipping the flagged steps raises Qbert score: d_G skip minus averaged model +322.3 points (+7.4%), 95% [-50.7%, +65.5%];
  minus random skip +1593.2 (+36.5%), [-20.8%, +93.8%] (saver_atari/RESULT_a4.md). Compute 2.0x against 1.0x.
- That regenerating flagged frames raises score: +535.2 (+12.3%), [-285.4, +1355.8] (saver_atari/RESULT_g1.md).
- Any inference-time use of the check tested so far (table in Part 4 (d)).

**Exploratory, after the read** (cannot change the result above)
- Score over each run's last 11 checkpoints: d_G skip 6756.6, averaged 5819.3, random skip 4792.1, DIAMOND 4471.0; d_G minus DIAMOND
  +2285.5 [+228.1, +4343.0]; d_G minus averaged +937.3 [-1180.8, +3055.4] (saver_atari/RESULT_a4_last11.md).
- Averaged model minus reproduced DIAMOND +1660.2 (+38.0%), [+607.9, +2712.6]; baseline from October, not interleaved
  (saver_atari/RESULT_a4_explain.md).

**Still running:** Krull (three arms), the same-compute DIAMOND arm on Qbert (labels 80-84), the 26-game check analysis. Queued, not started: four extra games (docs/queue.txt; Part 4 (f)).

## What changed from the inference-time idea

Prof. Shen's idea (first written 14 Sep, Part 0): a check and a repair that run when the world model generates, on a frozen model.

| | Idea until 9 Nov | What runs since mid-November |
|---|---|---|
| Check | At world-model inference | The same. No extra network; the world model is never retrained |
| Fix | The world model regenerates flagged frames (inference) | The agent leaves flagged steps out of its actor-critic loss (agent training) |
| Base | Plain DIAMOND | The weight-averaged copy; 2.0x denoiser calls |

Why: the regeneration version gave +12.3% on Qbert, not shown (9 Nov). What Prof. Shen was told is in Part 3: the 29 Nov email and the
7 Dec draft say flagged steps are left out of learning ("left out of learning"; "leaves out of its learning"); the only plain statement that this is no longer an inference-time repair is
the 20 Nov meeting script, and the files do not record whether it was said. On 7 Dec we went back to inference-time uses and tested
them on trained models (Part 4 (d)); none showed a gain.

---

# SAVER project history, Part 0: before the Heist rework (19 Jun to 3 Oct 2026)

Written 7 Dec 2026 from files only. Every number is followed by its source. Part 1 starts on 4 Oct.

Source keys (B = `/nfs-stor/zhiqiang.shen/khaled_backup/data/`, a copy of the old /l folder):
- TW = B/`Tiny World Model/tinyworlds-large/` (handoff, FIXES.md, RESULTS.md)
- H-AUG = B/HANDOVER.md (14 Aug), H-GPT = B/HANDOVER_CHATGPT.md (28 Aug)
- HB1, HB2, HB3, HB4 = B/HANDOVER_BENCH.md, _V2, _V3, _V4 (7 to 10 Sep)
- NOTES11 = B/bench/v4/reports/2026-09-11/presentation_results_first_20260911/PRESENTER_NOTES.md
- SV = B/research/self_verification_20260914/, S24 = B/research/saver_20260924/
- RV, PW, SOL, MAT, D02 = B/research/saver_repair_value_20261002, saver_pairwise_20261003, saver_solver_20261003, saver_maturity_20261003, saver_direct_comparison_20261003
- MEM = memory files under `~/claude-khaled-rc/projects/.../memory/`

Scales, explained once:
- PSNR: pixel match in dB, higher is better. SSIM: 0 to 1, higher is better. LPIPS: 0 = identical, lower is better.
- Delta control: PSNR with the true action minus PSNR with a random action, in dB. Above 0 means the action matters.
- Motion ratio: predicted frame-to-frame change divided by real change. 1.0 is correct.
- E+U: share of predicted steps where the agent's move is wrong or unreadable. Lower is better.
- AUROC: 0.5 = guessing, 1 = perfect.
- Copy-last: a baseline that repeats the last real frame.

The self-verification idea starts on 11 Sep. The twelve weeks before it are a different project (TinyWorlds). They explain where the "no added parameters" rule and DIAMOND came from.

## Phase A. TinyWorlds on Zelda (19 Jun to 2 Aug 2026)

**What we wanted.** Reproduce Genie with the small TinyWorlds code on Zelda video, 64x64, no action labels. The first plan was a Mamba backbone and pruning (TW handoff, file date 21 Jun). The professor's rule from the start: better quality without more parameters (TW handoff).

**What we did.** Twelve fixes, about 150 lines, zero added inference parameters (TW/FIXES.md, 27 Jun).

**What we got.**
- Dynamics learning rate 0.001 to 0.0002: rollout PSNR 14.6 to 28.9 dB (TW handoff).
- Delta control: about 0 to +2.0 dB average over 10 frames, high-motion clips, guidance scale 6 (TW/RESULTS.md).
- Tokenizer reconstruction: 31.45 to about 40 dB (TW/RESULTS.md).
- Run B, the chosen model: 143.84 M parameters (H-AUG).

**Decision, 17 Jul meeting.** Prof. Shen ruled out scaling ("no novelty") and the Mamba swap ("novelty is still too small"). He named causal and hierarchical world models as interesting (H-AUG, quoting the meeting).

**Mistake.** The runs trained on all frames, then were tested on the last 10% of the same video. The June numbers are in-sample. Khaled chose not to present this (H-AUG section 4).

## Phase B. Looking for an idea in papers: LPWM, GenieRedux, BD3-LM (7 to 28 Aug)

**What we did.** Reviewed 71 papers (H-AUG), later 892 (H-GPT). Ran LPWM (object-centric, ICLR 2026) on Zelda. Started a GenieRedux tokenizer fine-tune.

**What we got.**
- LPWM: 103.45 M parameters, 28% smaller than Run B (H-AUG). Held-out validation: best LPIPS 0.255 (epoch 16); final epoch PSNR 26.44 (H-GPT).
- First LPWM vs Run B comparison, 64 held-out clips. Each model wins at the frame spacing it was trained on: LPWM 27.05 dB vs 25.62 at stride 1, Run B 24.31 vs 23.08 at stride 4 (H-GPT section 7).
- Proposal of 28 Aug: block diffusion (BD3-LM) with one block per frame. Not run by 28 Aug (H-GPT section 10). I found no later result.

**Mistakes.** A hand-written LPWM config collapsed (12 of 18 settings differed from the published one). Khaled's rule after that: published code runs unchanged (H-GPT). The two models were trained at different frame spacing, found only while building the test (H-GPT).

## Phase C. The benchmark and three paper transfers (2 to 11 Sep)

**Why.** The professor asked, in effect, how we know the results are good and where the benchmark is (HB1).

**What we got.**
- 798 held-out clips. Copy-last beat LPWM: PSNR 27.13 vs 23.22, LPIPS 0.316 vs 0.443 (HB1).
- Corrected re-run, 9 Sep: Run B 25.66 dB / LPIPS 0.287, LPWM 24.06 / 0.423, copy-last 27.13 / 0.316. Correct action codes gave no clear benefit over random ones (HB2).
- 9 Sep: Khaled restated the goal: adapt ideas from 2026 main-conference papers into TinyWorlds (B/research/2026_papers/RESEARCH_OBJECTIVE.md). 10 Sep: 2D games only: MiniGrid, CoinRun, Heist (HB3).
- CreditDecoding: Zelda LPIPS 0.3080 to 0.2994 at 4 calls; not repeated on MiniGrid (NOTES11).
- RAE-style decoder noise: worse. LPIPS 0.2865 untouched, 0.3005 clean fine-tune, 0.3044 noisy (NOTES11).
- SVI-style replay: 0.2893 vs 0.2895 clean, not shown (NOTES11).
- On 11 Sep, 13 of 51 method batches were done, all MiniGrid. The study was never finished (README.md next to NOTES11).

**Mistakes.** The LPIPS scorer gave every clip the batch mean, so per-group LPIPS and intervals were meaningless (HB1). Action labels were shifted by one frame (HB2). One PSNR was copied wrongly, 25.7 for 24.80 (HB2). Healthy jobs were killed because the progress bar did not show in grep (HB1). Fresh TinyWorlds on MiniGrid predicted one constant image until the learning rate was cut to 0.00002 (HB4).

**Why it ended.** At the 11 Sep meeting the professor gave Khaled a new topic.

## Phase D. Self-verification, first build (11 to 18 Sep), folder self_verification_20260914

**The request.** 11 Sep meeting, read from the transcript: check whether predicted rollouts agree with actions, consequences and game rules, then revise. Read papers, design the framework, get first results. TinyWorlds is optional (SV/RESEARCH_PLAN.md section 1).

**Earliest written statement** (SV/TOMORROW_DISCUSSION_BRIEF.md, 14 Sep): "Can an action-aware verifier improve event correctness in RGB game rollouts through selective correction, at the same total inference budget as simpler sampling strategies?" The pipeline was a frozen generator plus a verifier that accepts or asks for bounded resampling. So check-and-repair at inference time on a frozen model is there from day one.

**But the first version did add a network.** The same brief plans "a small visual encoder with a temporal/action head", trained on generator failures. It also lists close prior work: WMReward, World Action Verifier, World-Coherent Decoding, WorldCycle.

**Why DIAMOND.** Chosen 14 Sep as a practical base: 64x64, stochastic sampling, released checkpoints. Its superiority on our games was "untested" (same brief).

**What we did.** Built on MiniGrid FourRooms, 2 context frames, 10 predicted. A rule-based action checker, a 3-network image verifier, a wall check, three repair modes (MEM project-self-verifying-world-model.md). Three Heist DIAMOND models trained to 24,000 updates (SV/CURRENT_STATUS.md).

**What we got.**
- 16 Sep: learned localized repair gave no gain over native. Both 12.113% E+U, difference 0. Recorded as a negative result (SV/FINAL_SCIENTIFIC_DECISION_20260916_v2.md).
- 18 Sep, reserved test, 392 windows: E+U 8.967% original, 3.763% with the action checker, 6.805% with the image verifier added. LPIPS 0.004723 / 0.004415 / 0.004765 (SV/CURRENT_STATUS.md). The image verifier was not shown to help: E+U was higher with it (6.805%) than with the action checker alone (3.763%).
- Heist learned checker: top pick right 22.79% vs 26.13% for uniform choice, not shown (SV/CURRENT_STATUS.md).

**Why it was left.** 23 Sep: Khaled rejected it as too complex for a simple request (MEM feedback-keep-frameworks-simple.md).

## Phase E. SAVER v1 (23 to 30 Sep), folder saver_20260924

**The idea.** 24 Sep, Khaled first rejected a one-trick, training-free proposal, then accepted SAVER (MEM feedback-keep-frameworks-simple.md). Proposal: "After each rollout, frozen DIAMOND checks every frame it predicted: which action best explains this frame (causality), and did the parts of the scene the action cannot touch stay the same? Frames that fail are repaired locally" (S24/docs/SAVER_PROPOSAL.md).

**First "no extra network" statement.** 25 Sep: "It adds no newly trained network: it only reuses DIAMOND's own denoiser, sibling DIAMOND models (same recipe, different seeds) and a short fine-tuned continuation" (S24/SAVER_RESULTS.md). Note the limit: the repair used other trained models, so it was not free of training.

**What we got** (S24/SAVER_RESULTS.md; Heist from S24/HANDOFF.md):

| Test | Plain DIAMOND | SAVER | Verdict |
|---|---|---|---|
| MiniGrid TEST-2, 402 windows, E+U, no game rules | 7.91% | 3.67% | -4.23 pp [-6.83, -1.22]; beats random pick by -3.07 pp [-4.51, -1.72] |
| MiniGrid, with rule judge | 7.91% | 0.96% | -6.94 pp [-9.71, -3.89] |
| Zelda, 546 windows, LPIPS | 0.4154 | 0.3665 | -0.0489 [-0.0781, -0.0235]; ties pixel median; copy-last better at 0.3196 |
| Heist, action error vs random pick | | | -0.25 pp [-0.58, +0.03]: failed, 28 Sep |

- The model's own check: AUROC 0.88 to 0.93 on MiniGrid (S24/SAVER_RESULTS.md), 0.58 on Heist (S24/HANDOFF.md).
- Cost: 9 to 17 times the model calls of plain DIAMOND (S24/SAVER_RESULTS.md).
- With the rule judge, removing the self-check changed nothing (same file, criterion S4).
- 28 Sep, decisive: a MiniGrid base trained to 100k updates had E+U 0.44% against 8.06% before, with 0 wrong steps. SAVER flagged 0 of 20 windows. On retrained Zelda, SAVER tied plain (S24/chief/PHASE_A_REVIEW.md).

**Conclusion.** "SAVER improves a strong world model" was not supported. The question became "when does self-verification pay off" (S24/chief/PHASE_A_REVIEW.md).

**Mistakes.** The snap-back step was chosen after its planned check failed, and it carries most of the LPIPS gain (S24/SAVER_RESULTS.md). The Zelda action codes carried no control information (same file). Two grep commands touched sealed test folders, 28 and 30 Sep; no content shown (S24/HANDOFF.md). The login node froze on 24 Sep (S24/HANDOFF.md).

## Phase F. Five short studies (2 to 3 Oct)

Each asked for a "baseline vs modified" package for the professor. None showed a gain.

| Folder | Idea | Result | Source |
|---|---|---|---|
| RV, 2 Oct | Learned heads decide when to buy a repair | Pose failure 7.924% to 7.840% (3k models), 3.465% to 3.359% (10k), 0% to 0% (100k); about 49% slower; not better than equal-cost controls | RV/START_HERE.txt |
| PW, 3 Oct | Checker learns error(A) minus error(B) | +0.011 pp [-0.018, +0.040] and -0.026 pp [-0.106, +0.037]: not shown | PW/START_HERE.txt |
| SOL, 3 Oct | Router between solver and diversity | Worse: +0.285 pp [+0.044, +0.570] | SOL/HANDOVER_FINAL_20261003.txt |
| MAT, 3 Oct | Train Heist 24k to 48k updates | LPIPS 0.008052 to 0.007769, [-0.00101, +0.00043]; gate failed; one model 40.7% worse | MAT/HANDOVER_FINAL_20261003.txt |
| D02, 3 Oct | Pick best of 3 samples by a trace score, fresh Heist, 400 windows | 0.0093556 to 0.0093361 (-0.21%), [-0.000098, +0.000056]: not shown; 3 times the calls | D02/HANDOVER_FINAL_20261003.txt |

These studies again used trained heads on simulator labels, so they left the "no extra network" line (RV/START_HERE.txt).

**Why the work moved on.** 4 Oct: Khaled said the professor comparison was "an intermediate result, not the end of framework development". The diagnosis: the score ranks scenes, not candidates within a scene, and the best possible pick was worth only about 3% LPIPS (B/research/saver_rework_20261004/PLAN.txt). Part 1 starts there.

## What carried forward

- The parameter rule of June became "no extra network" in September.
- DIAMOND, MiniGrid and Heist all date from 10 to 14 Sep.
- The Heist models of this period had 24k updates. That is the weak baseline the professor questioned on 18/19 Oct (Part 1).
- A stronger base left nothing to repair on MiniGrid. This was known on 28 Sep.

## What has no record

1. Nothing before 19 Jun 2026. The oldest files carry that date. If work began earlier, I found no trace.
2. June dates are file dates of a backup copy. The TinyWorlds handoff has no date inside it.
3. 17 Jul and 11 Sep meetings: only quotes and summaries in handovers. I did not open the transcript (`B/meetings/UGRIP Weekly Meeting (Tiny World Model).docx`, a binary file).
4. 15 to 24 Aug and 19 to 22 Sep: I found no dated notes.
5. Whether BD3-LM was ever trained. A `bd3lms` folder exists; I found no result.
6. How the 51-batch paper study ended after 11 Sep.
7. Who ran the 2 to 3 Oct studies (which assistant). The files I read do not say.
8. GPU-hours: in the files I read, only MAT (2.24 h) and D02 (1.49 h) state them.
9. Folders I listed but did not read: EVATok, alitok, cjepa, swm, jepa (cloned code), bench/v3 and v4 internals, SV/implementation.
10. I read handovers and result files, not raw JSON. Numbers are as those files report them.
# SAVER project history, Part 1: Heist to the first Atari tests (early Oct to 5 Nov 2026)

Written 7 Dec 2026 from files only. Every number is followed by its source.

Source keys:
- OLD = `/nfs-stor/zhiqiang.shen/khaled_backup/data/research/saver_rework_20261004/` (backup copy of the Heist project; the original on /l is no longer readable)
- OLD-H = OLD/HANDOVER_CLAUDE_20261007.md, OLD-R = OLD/docs/SAVER_V2_RESULTS.md, OLD-P = OLD/docs/HANDOVER_CHATGPT_20261018.md, OLD-Q = OLD/docs/QA_SUNDAY_20261018.md, OLD-D = OLD/DECISIONS.txt, OLD-T = OLD/docs/TODO.md
- MEM = memory files under `~/claude-khaled-rc/projects/.../memory/`
- Live folder files are named directly (PLAN.md, RESULT.md, docs/RUNS.md, saver_atari/...).

Scales used throughout:
- LPIPS: distance between predicted and real frame, 0 = identical, lower is better. Changes are relative (%), with 95% bootstrap intervals.
- AUROC: chance that the check ranks a bad window above a good one. 0.5 = guessing, 1 = perfect.
- Calls/step: denoiser calls per predicted frame. Plain DIAMOND = 1.0.
- final_return_mean: mean game score of the last 100 test episodes of one training run.

## Phase 0. The idea (11 Sep to 4 Oct 2026)

**What we wanted.** Prof. Shen asked on 11 Sep for a world model that checks its own prediction against the actions and the game, and revises the rollout when the check fails (OLD-R). After the 18/19 Oct meeting he named it a "test-time self-verifying and repairing world model", with +90% inference cost as the stated trade-off (MEM prof-shen-priority-reproduce-diamond.md). So the check and the repair run when the world model predicts. Nothing is retrained and no extra network is added (OLD-R, M1 row: "No extra network"; OLD-P section 3).

Earlier folders exist in the backup (`self_verification_20260914`, `saver_20260924`). I did not read them. Part 1 starts at the Heist rework of 4 Oct.

## Phase 1. Heist world-model work (4 to 18 Oct 2026)

**What we did.** DIAMOND on Procgen Heist, 2 context frames, 3 Euler steps, 10-frame windows (OLD-P section 2). 36 numbered revisions, each with rules written before results (OLD, REVISION*.txt). Compute cap was 8, then 9, then 10 A100-hours; 9.70 used by 15 Oct; uncapped from 16 Oct (OLD-H; MEM world-model-research-handover.md).

**What we got, in order.**
1. Revisions 1 to 14 failed their own rules: selection, distillation, loss reweighting, paired training, recovery training, verify-and-repair with a separate verifier, wall check, learned checker (OLD-H).
2. Known tricks gave the big gain. Weight averaging plus in-loop anchoring: LPIPS 0.00936 to 0.00495 (-47%) on development data (OLD-D item 16). Khaled objected on 7 Oct that this is not self-verification (MEM stay-on-self-verification.md).
3. Diagnosis T1: at the first failing frame the model is right 84.8% from real context and 5.6% from its own context (OLD-D item 24). Errors start small and snowball.
4. A 9-model committee looked like a win (-10.4% LPIPS), but plain averaging beat the vote (vote +6.0% [+3.9, +8.2] worse), and one model trained 9 times longer matched the committee (OLD-H updates 8, 14, 16 Oct). The committee gain was training compute.
5. The free check M1: how much the clean-frame estimate changes between Euler steps 1 and 2. Zero extra calls. AUROC 0.84 [0.80, 0.87] for wrong agent position, equal to 3-model disagreement at 0.83 (OLD-P section 4).

**Final Heist table** (800 unused layouts, 1600 windows, run once; OLD-P section 5):

| Method | LPIPS | Agent position wrong | Calls/step |
|---|---|---|---|
| DIAMOND (24k updates) | 0.00845 | 4.00% | 1 |
| Base (DIAMOND, 180k updates) | 0.00332 | 1.50% | 1 |
| Random 30% repair | 0.00327 | 1.45% | 1.9 |
| SAVER (check, repair from own snapshots) | 0.00321 | 1.39% | 1.9 |

- SAVER vs base: LPIPS -3.0% [-4.7, -1.5]. Agent error -0.11 pp [-0.24, +0.02]: not shown (OLD-P).
- SAVER vs random repair at equal compute: LPIPS -1.8% [-3.0, -0.7]. Agent error -0.06 pp [-0.16, +0.03]: not shown (OLD-P).
- The -62.0% vs DIAMOND is mostly longer training: the base alone gives -60.8% (OLD-Q item 3).
- Other games: CoinRun -1.2% vs random at equal compute (passes), MiniGrid -5.6% [-11.5, +0.6] not shown, Zelda -0.1% not shown (OLD-D item 131).
- A model repairing itself with no second source was not shown to help: resample-and-select vs base -0.10% [-0.65, +0.39] LPIPS (OLD-D item 124).

**Mistakes and corrections.**
- 17 Oct: a literature check found the check is prior art: "flow instability", Hansen & Wang, arXiv 2606.27326 (OLD-T; OLD-Q item 1). The deck was fixed before the meeting.
- 17 Oct: Khaled judged the results "not good" (OLD-D item 133).
- 18 Oct: I ran an unrequested novelty check and deck rewrite after "u continue" (MEM stay-on-self-verification.md).

**Why it was left.** At the 18/19 Oct meeting Prof. Shen doubted the baseline: our Heist DIAMOND had only 24k updates. He asked us to first reproduce DIAMOND's published numbers on a benchmark the paper used (MEM prof-shen-priority-reproduce-diamond.md). Heist also had no agent score, DIAMOND's own headline metric (OLD-R, limits).

## Phase 2. DIAMOND reproduction (19 to 30 Oct 2026)

**What we wanted.** Show that our training matches the paper before any new SAVER claim (PLAN.md).

**What we did.**
- Official code, commit 5bcd159, unchanged config. 100k environment steps, then 100 test episodes. One A100 per run (PLAN.md).
- Rule fixed on 19 Oct before any run: REPRODUCED if our mean lies inside the paper's run range and the Welch 95% interval of (ours minus paper) includes 0 (PLAN.md).
- Boxing with 3 runs, raised to 5 on 20 Oct (A2). Qbert added 22 Oct (A3). Krull, CrazyClimber, Assault added 23 Oct (A7). All before their scores were seen (PLAN.md).
- A run needs about 4 days and jobs have a 3-day limit, so runs resume from per-epoch checkpoints (PLAN.md A4).

**What we got** (final_return_mean; paper values from code/results/data/DIAMOND.json):

| Game | Ours, 5 runs: mean (SD) | Paper mean (SD) | Ours minus paper [95%] | Verdict | Source |
|---|---|---|---|---|---|
| Boxing | 93.9 (4.9) | 86.9 (11.6) | +7.0 (+8%) [-7.2, +21.2] | Reproduced, 25 Oct | RESULT.md |
| Qbert | 4367.7 (376.3) | 4499.3 (427.2) | -131.6 (-3%) [-720.4, +457.2] | Reproduced, 28 Oct | RESULT_qbert.md |
| Krull | 8344.8 (846.6) | 8610.1 (897.9) | -265.3 (-3%) [-1538.7, +1008.1] | Reproduced, 30 Oct | RESULT_krull.md |

"Reproduced" means no difference was shown. With 5 runs per side the test only rules out gaps above about 15% (RESULT_qbert.md, RESULT_krull.md). CrazyClimber and Assault were not finished on 5 Nov (docs/TODO.md line 16; docs/RUNS.md line 131).

**Mistakes and corrections** (all operational, no score seen):
- The official code ignores the seed setting. "Seed 0 to 4" are labels only (PLAN.md A1.1).
- Job 327227 ran on the wrong GPU and was cancelled after 45 min (PLAN.md A1.2).
- Paper numbers came from commit a1311e9, ours from 5bcd159. One training-side difference, disclosed (PLAN.md A1.4).
- A 3-GPU pack job ran about 9 times slower and was cancelled (PLAN.md A5).
- A login-node reboot on 22 Oct killed helper scripts. About 14 h of wall time lost, no training lost (PLAN.md A6). After that, all recovery lives inside Slurm jobs: worker jobs pull docs/queue.txt (PLAN.md A8).
- Bad nodes excluded: gpu-47, gpu-13, gpu-34 (PLAN.md A4, A8; docs/RUNS.md 23 Oct).

## Phase 3. First SAVER tests on the reproduced models (25 Oct to 5 Nov 2026)

**What we wanted.** Does the free check find bad windows on Atari, and does repair of the flagged 30% improve predictions of held-out real play? Pre-registered 25 Oct in saver_atari/PLAN.md. Nothing retrained.

**Setup.** Per game: 5 reproduced runs, 200 held-out windows each (1000 total), 4 real context frames, 15 predicted frames. Repair source changed after a 100-window smoke test: other runs' models were much worse (LPIPS 0.052 vs 0.022), so repair uses the run's own checkpoints 960, 980, 1000 (saver_atari/PLAN.md A1, disclosed).

**Boxing, first result, 25 Oct** (saver_atari/RESULT_boxing.md, jobs 341767, 341802):

| Arm | Mean LPIPS | Calls/step |
|---|---|---|
| DIAMOND | 0.02606 | 1.0 |
| DIAMOND, 6 steps everywhere | 0.02633 | 2.0 |
| Random 30% repair | 0.02587 | 1.9 |
| SAVER (check, repair flagged 30%) | 0.02525 | 1.9 |

- Check AUROC 0.816 [0.786, 0.844]: pass.
- SAVER vs DIAMOND -3.1% [-5.6, -0.5], vs random repair -2.4% [-4.3, -0.5], vs 6 steps -4.1% [-6.9, -1.2]: all pass with the registered bootstrap.
- Correction 8 Nov: with a stricter bootstrap over runs, SAVER vs DIAMOND is [-6.2, +0.6]: not shown at the run level. The line "selection beats repairing all windows" was never tested and was withdrawn (RESULT_boxing.md).

**Repair ideas tried on Boxing, 26 to 29 Oct.** Boxing was the development game; each idea then met fresh episodes.

| Idea (amendment) | Fresh-block result | Verdict | Source |
|---|---|---|---|
| Pick best of 3 checkpoints by own check (A3, A4) | vs old repair -0.9% [-3.5, +1.9] | Not shown | RESULT_boxing_select.md |
| Held-out checkpoint as judge (A5) | rank correlation 0.188, bar 0.25 | Killed on DEV | RESULT_boxing_judge.md |
| Wider flag budget 45% (A5) | -2.10% [-5.46, +0.99] | Not shown | RESULT_boxing_judge.md |
| Weight average of own late checkpoints, "soup" WE, used everywhere (A6) | vs DIAMOND -5.58% [-9.49, -1.59] at 1.0 call | Beats DIAMOND | RESULT_boxing_soup.md |
| SAVER on top of the soup (A7, test H7) | vs soup -1.72% [-4.54, +0.76] | Not shown | RESULT_boxing_soup.md |
| 10 denoising steps on flagged windows (A8) | vs soup +1.21% [-1.00, +3.77] | Killed on DEV | RESULT_boxing_steps.md |

Correction 8 Nov: the soup's registered test was against best-of-3 selection, not DIAMOND. Against that, -1.41%: not shown on Boxing (RESULT_boxing_soup.md).

**Qbert and Krull, configs frozen on Boxing** (saver_atari/RESULT_qbert.md, job 349566, 28 Oct; saver_atari/RESULT_krull.md, eval 30 Oct):

| Test | Qbert | Krull |
|---|---|---|
| Check AUROC | 0.76 [0.73, 0.79] | 0.536 [0.494, 0.576], fail |
| SAVER vs DIAMOND, stricter bootstrap | -22.2% [-45.2, +6.6], not shown | -2.4% [-3.7, -1.1] |
| Soup vs DIAMOND | -25.2% [-42.0, -6.7] | -4.5% [-6.4, -2.6] |
| H7: SAVER on soup vs soup | -0.2% [-19.6, +13.3], not shown | +1.6% [+0.8, +2.9], worse |

Plain reading: the soup, a known technique at no extra cost, was the best cheap arm on all three games. Check-and-repair on top of it (H7) was not shown on Boxing and Qbert and was worse on Krull. On Krull the check was near chance. On Qbert one run (run 4) carries most of every gain (RESULT_qbert.md).

**Decisions.**
- 25 Oct: agent-score test pre-registered on Qbert (saver_atari/PLAN_AGENT.md). 5 SAVER agent runs started from 26 Oct, about 5.6 days each. Their scores are outside this part.
- 29 Oct: Khaled chose a new repair over dropping repair. He asked "so you removed self-verification?" and the answer recorded is that nothing was removed (docs/HANDOFF_20261029.md).
- 4 Nov: Khaled set the target to a main-track conference and kept the check, flag, repair frame (docs/TODO.md lines 50, 54).

**Literature, 4 Nov** (docs/LITERATURE_20261104.md):
- Hansen & Wang's flow instability is the same idea as M1. They do no repair and no agent training in imagination. M1 cannot be claimed as new.
- "Events, Not Pixels" (arXiv 2610.29435): fixing reward-event steps removes a median 70% of imagined-return error; fixing worst-LPIPS steps removes 15%. So LPIPS was the wrong target.

**Tests after the literature check, 4 to 5 Nov.**

| Test | Result | Verdict | Source |
|---|---|---|---|
| A9 motion-normalised check | Krull AUROC 0.536 to 0.525 | Failed | RESULT_a9.md |
| A9 frame-level repair | vs soup +1.2% [-1.2, +3.9] | Killed on DEV | RESULT_a9.md |
| A10 check h (reward-head entropy) for imagined reward error, fresh data | AUROC Qbert 0.951 [0.930, 0.971], Krull 0.719 [0.691, 0.745] | Passed | RESULT_a10.md |
| A10 repair by averaged checkpoints | worse than soup by +2.4% on DEV | Did not advance | RESULT_a10.md |
| A11 repair the reward read-out | Qbert -1.6% [-3.2, +2.2], Krull +0.7% [-0.2, +1.8] | Not shown | RESULT_a11.md |
| A12 cut the imagined return at flagged steps | +3.1% [-9.8, +17.1] | Killed on DEV | RESULT_a12.md |

Caveat on A10: part of the 0.95 is built in. On windows with a real reward event the check scores 0.917 on Qbert and 0.606 on Krull (RESULT_a10.md, post-hoc). Mistake: my stated reason for A11 (reward sampling causes the error) was wrong (RESULT_a11.md).

**State on 5 Nov.** The check finds imagined reward error on fresh data in two games. Three repairs of it failed. The averaged model was closer to the truth than plain DIAMOND in all three blocks, but that was reported, not tested (RESULT_a12.md).

## Cluster and storage events

- 7 Oct: /nfs-stor was wiped (OLD-H).
- 2 to 4 Nov: jobs froze. HPC said /l (Lustre) gets a full rebuild and reformat (MEM l-rebuild-nov-2026.md).
- 4 Nov: `khaled/` copied off /l (jobs 368536, 368652). Live work tree built at `/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019`. All 15 unfinished runs moved, state files identical (job 368721). gpu-24 excluded. A resume-only safety copy runs on /home (docs/TODO.md lines 63 to 71).
- 5 Nov: /nfs-stor lost about 10 TB in 8 hours, not from us (docs/RUNS.md line 129). 8 workers froze at 17:28 and were restarted on 6 Nov (docs/RUNS.md line 131).

## Open questions I could not source

1. Date the prior art was found. MEM check-is-prior-art.md says 4 Nov. OLD-T and OLD-Q show it was found on 17 Oct and put in the deck. saver_atari/PLAN.md A2 (25 Oct) already cites the paper. I used 17 Oct as first found, 4 Nov as the full read.
2. Total GPU-hours of the reproduction. No file gives a sum. Only "about 4 days per run" (PLAN.md A4).
3. The professor's exact words. Only summaries exist (OLD-R, MEM). No meeting transcript was found.
4. Per-revision Heist numbers come from handover and decision files. I did not open reports/*.json to recheck them.
5. The folders before 4 Oct (`self_verification_20260914`, `saver_20260924`) were not read.
# Part 2: SAVER as first designed, its offline tests, and the first agent gate (5 Nov to 15 Nov 2026)

Written 7 Dec 2026 from the project files only. Every number is followed by its source file. Paths are relative to the project folder. Short keys: PL = saver_atari/PLAN.md, PA = saver_atari/PLAN_AGENT.md, MP = docs/plan_20261106/MASTER_PLAN.md, RC = docs/ROOT_CAUSE_IDEAS_20261108.md, CC = docs/ceiling_cards_20261108.md, R = docs/RUNS.md, LIT = docs/LITERATURE_20261104.md. "Not shown" means the 95% interval includes 0. It never means "no effect".

**Summary of the period.** The check h passed its pre-registered offline test on Qbert and Krull (A10); M1 failed on Krull. No repair was shown to beat a plain weight average of checkpoints (A15's three were worse). The first agent gate (G1) was not shown. On 9 Nov the project moved from "regenerate flagged frames" to "skip flagged steps in the loss" (dG mask, Part 3).

## Scales, explained once

- **LPIPS**: frame error of a 15-step imagined rollout against the real frames. 0 = identical, lower is better.
- **E**: return error per window, in sign-clipped reward points (each reward is -1, 0 or +1). Lower is better. A10 and A11 use the discounted reward sum; A12 onward use the lambda-return the agent learns from. **E_real** is the same head on real frames, the floor.
- **AUROC**: how often the check scores a bad window above a good one. 0.5 = guessing, 1.0 = perfect.
- **Change (%)**: sum of the arm / sum of the comparator - 1, with a 95% bootstrap interval. Negative = less error.
- **Calls**: denoiser calls per imagined frame. Plain DIAMOND = 3.0 = 1.0x; SAVER = 5.81 = 1.94x (RC, Scales).
- **Game score**: final_return_mean, mean return of the last 100-episode test, raw game points, higher is better.

## Phase 0. What SAVER was on 5 Nov

**The method.** While the agent trains inside the world model, each imagined frame is made by plain DIAMOND (3 Euler steps). A free check z (M1) is the mean squared change of the clean-frame estimate between the first two denoising steps. In each batch of 32 imagined frames, the 10 with the highest z are regenerated from the same noise with the average of 3 denoisers: the current one and the two newest saved checkpoints (PA, "What changes" and A1; A3.1). Smoke test: 60,000 of 192,000 frames regenerated (31%); training at 1.03 it/s against about 1.75 for DIAMOND, about 5.6 days per run (PA A1).

**Two checks.** M1 (above) is what the agents use. h is the entropy of the reward head on the imagined frame, added in A10 (PL A10). h is not used by SAVER agents (MP Section 1).

**What is prior art.** M1 is the same idea as "flow instability" in Hansen & Wang, arXiv 2606.27326 (25 Jun 2026). They use it for detection and curiosity in a latent model. They do not repair, and they do not train an actor-critic in imagination (LIT, "Finding" and "What they do not do"). So M1 cannot be claimed as new. h is a known idea too (MP Section 2, "Do not claim"). The claim left open was: regenerate flagged frames inside a pixel diffusion model while the agent learns, judged by game score (MP Section 2).

**State of the offline evidence** (run in late October, corrected in this period): see the amendment table at the end, rows A1 to A8.

## Phase 1. 4 to 5 Nov: "Events, not pixels" and three failed repairs (A9 to A12)

**What we wanted.** A8 had been killed, and the check failed on Krull (M1 AUROC 0.536 [0.494, 0.576], saver_atari/RESULT_krull.md). We wanted a stronger check and a repair that helps the agent's target.

**The outside finding.** The preprint Events, Not Pixels (arXiv 2610.29435, 21 Oct 2026, full text read) replaces imagined transitions with real ones. Fixing reward-event steps removes a median 70% of imagined-return error; fixing the worst-LPIPS frames removes 15% (LIT, "Tavily pass"). Consequence: LPIPS was the wrong target for our tests (LIT).

**Our own data agrees.** Reward-event steps hold most of the reward error (saver_atari/RESULT_a10.md; RESULT_a14_krull.md):

| Game | Event steps (with neighbours) | Share of reward error on them |
|---|---|---|
| Qbert | 19.4% of steps | 63.2% |
| Krull | 56.9% of steps | 83.2% |
| Boxing (A13 data, event steps only 17.6%) | - | 77.3% |

**What we did.** Four amendments, each written before its data (PL A9 to A12). A9 ran 4 Nov (job 368653). A10, A11 and A12 ran on one GPU within about 2.5 hours on 5 Nov: jobs 369282 (52 min), 371793 (36 min), 371968 (12 min) (RESULT_a10.md, RESULT_a11.md, RESULT_a12.md). Each block is 5 finished runs x 600 windows = 3000 windows.

**What we got.**

*The check passed.* On fresh data, base WE (RESULT_a10.md):

| Check, label = worst 30% of windows by E | Qbert | Krull |
|---|---|---|
| h, all windows (H10a, Holm pass) | 0.951 [0.930, 0.971] | 0.719 [0.691, 0.745] |
| h minus motion control (H10b, pass) | +0.310 [0.272, 0.351] | +0.075 [0.026, 0.124] |
| h, event windows only (post-hoc, honest number) | 0.917 | 0.606 |
| M1, event windows only (what agents use) | 0.750 | 0.586 |

The headline 0.951 is partly built in: in windows with no event, E is just the imagined reward. Quote the event-window values (RESULT_a10.md, post-hoc section).

*The repairs failed.*

| Amendment | Repair | Result | Verdict |
|---|---|---|---|
| A9.1 | Divide M1 by scene motion | Krull AUROC 0.536 to 0.525, gain -0.011 [-0.024, +0.001] | failed (RESULT_a9.md) |
| A9.2 | Repair single frames on base WE | FR10 vs WE +1.2% [-1.2, +3.9] LPIPS | killed on DEV (RESULT_a9.md) |
| A10.2 | Averaged checkpoints on flagged windows | +2.4% vs WE on DEV (worse) | did not advance (RESULT_a10.md) |
| A11 | Replace sampled reward by a damped expected reward on flagged steps | Qbert -1.6% [-3.2, +2.2]; Krull +0.7% [-0.2, +1.8] | not shown, fresh (RESULT_a11.md) |
| A12 | Cut the imagined return at the first flagged step | CUT10 vs plain +3.1% [-9.8, +17.1] | killed on DEV (RESULT_a12.md) |

**One effect repeated without any check.** The averaged model WE (one denoiser whose weights are a recency-weighted mean of checkpoints 950 to 1000; 1.0x calls; saver_atari/RESULT_boxing_soup.md) had lower E than plain DIAMOND (A) in every block: Qbert 0.175 vs 0.378 (A10), 0.249 vs 0.389 (A11), 0.562 vs 0.686 (A12) (RESULT_a12.md). Qbert run 4 drives much of it.

**Mistakes and corrections.** The stated reason for A11 was wrong: sampling the reward is not the problem (expected vs sampled reward +0.6% [-0.8, +2.2] on Qbert; RESULT_a11.md). "The repair does nothing" in A10 was too strong: against plain DIAMOND, repair of all windows lowered mean E (Qbert 0.378 to 0.192), but not below WE (correction of 8 Nov in RESULT_a10.md). "Imagining is better than not imagining" in A12 is not shown (+14.0% [-0.4, +29.5]; correction in RESULT_a12.md).

## Phase 2. 5 to 6 Nov: first agent score, master plan, and the 30-run design (PA A2, A3)

**What happened.** SAVER agent run 0 finished on 5 Nov with 6046.0, against a reproduced DIAMOND mean of 4367.7 (R, 5 Nov 14:00; saver_atari/RESULT_g1.md). One run only. Khaled made proving the method on Qbert the top priority (PA A2).

**What we did.** A master plan with two review rounds, 8 agents (MP header). Its honest state: no proof yet; workshop level today; main track needs G1, G2, G3 on Qbert and on a second game. The plan's own odds, a judgment without data: G1 about 45%, all three about 15% (MP Section 1).

**The pre-registered design (PA A3.2, filed 6 Nov 19:23, R).**

| Arm | Labels | Runs | Calls |
|---|---|---|---|
| SAVER | 0-9 | 10 | ~1.9x |
| Random flags (same repair, random frames) | 10-19 | 10 | ~1.9x |
| DIAMOND 6 steps | 20-29 | 10 | 2.0x |
| DIAMOND 3 steps, reproduced | - | 5 | 1.0x |

Gates, Welch 95%, pass only if the lower bound is above 0: G1 = SAVER 0-4 vs reproduced; G2 = SAVER vs 6 steps; G3 = SAVER vs random flags. "SAVER works on Qbert" needs all three (PA A3.3). The design is unconditional: no score starts, stops or adds a run (PA A3.2). Added arms on Qbert, 5 runs each: Averaged model (30-34, 1.0x), More imagination (80-84), SAVER with h (60-64), Retry (70-74), LucidWM-form (50-54), Truncate (40-44), baseline alarm (90-94) (PA A3.7). Second-game order: CrazyClimber, Assault, Krull (PA A3.6). Last read date 10 Jan 2027 (PA A3.8).

**Why this shape.** A review found A2's 5 runs per arm too weak for G3 and that A2 had no dead-run rule (PA A3 header). Budget: the 30 runs need 154 GPU-days; 12 GPUs at 50% speed give 264 to 21 Dec. Full gate expected 12 Dec at 50% speed, 18 Dec at the measured 43% (MP Section 5).

**Disclosed weaknesses (PA A3.0, A3.1).** Run 0 was known when A2 and A3 were written, so G2 and G3 are also reported without it. A review agent's grep showed it 4 lines of interim returns of one running SAVER run; it stopped and used none. Run labels do not set the random seed (trainer.py:48), so runs are not pairs. A2's reading of failed gates ("as good", "no harm") was withdrawn.

**Also fixed that day.** code_saver/ frozen with sha256 per file; git started; check.sh no longer prints scores for gate labels; all 7 arm smokes passed (job 376407) (R, 6 to 7 Nov).

## Phase 3. 6 to 8 Nov: testing the agent's own unit offline (A13, A14, A15) and correcting old results

**What we wanted.** The old offline tests repaired whole windows. The agent repairs single frames (top 10 of 32) and keeps them in the context. That unit had never been tested (MP Section 1).

**A13** (report-only, PA A3.10; job 376379; 5 runs x 640 windows per game). Flagged repair FL10 against plain DIAMOND (saver_atari/RESULT_a13_offline.md):

| Test | Boxing | Qbert | Krull |
|---|---|---|---|
| E, FL10 vs A | -8.3% [-14.1, -3.6] | -12.7% [-32.2, +7.3] not shown | -2.3% [-5.2, +1.0] not shown |
| E, FL10 vs random flags | -5.1% [-10.4, -1.1] | -9.2% [-25.8, +7.0] not shown | -1.1% [-3.9, +1.8] not shown |
| E, repair on top of WE vs WE | +1.5% [-3.6, +6.8] | +5.1% [-2.6, +14.6] | +0.8% [-1.8, +3.3] |

WE alone had the lowest or near-lowest E in all three games at 1.0x.

**A14** (exploratory, job 377756, no new rollouts). Why the check is weak on Krull: M1 hardly relates to anything there. Rank correlation with frame error 0.14 (Qbert 0.57), with reward error 0.16 (Qbert 0.49) (saver_atari/RESULT_a14_krull.md). The cause is still open.

**A15** (PL A15 + A15.1, filed 8 Nov before submission; job 378821, 67 min). Three new repairs against WE on Qbert DEV (saver_atari/RESULT_a15.md):

| Arm | Calls | Qbert mean E | vs WE |
|---|---|---|---|
| A, plain DIAMOND | 1.0x | 0.624 | - |
| **WE, averaged model (the bar)** | 1.0x | **0.475** | WE vs A: -24.0% [-36.9, -10.2] |
| FL10, SAVER repair | 1.94x | 0.520 | - |
| SC3, medoid of 3 new-noise samples | 1.94x | 0.632 | +33.0% [+13.0, +60.3] |
| BZ3, lowest z of the same 3 | 1.94x | 0.621 | +30.7% [+12.2, +55.7] |
| HWE, h flags + WE repair | 1.31x | 0.531 | +11.8% [+4.7, +26.6] |
| E_real (floor) | - | 0.029 | - |

Verdict: killed by its own rule. All three are worse than WE. The check does carry signal (FL10 vs random flags -15.3% [-28.1, -3.0] on Qbert; event-window AUROC h 0.907, M1 0.768). On Boxing, WE vs A is -6.7% [-17.0, +2.4], not shown.

**WE in plain words.** It is the strongest single change found, at no extra compute. Limits: final checkpoints only, and about half of its Qbert gain comes from run 4 (48.1% [32.2, 63.9]; saver_atari/RESULT_sf2.md).

**Corrections made on 8 Nov (MP S9).**
- C1 (SAVER repair vs DIAMOND, LPIPS) recomputed with runs resampled (job 379685): Qbert -22.2% [-45.2, +6.6] not shown; Boxing -3.1% [-6.2, +0.6] not shown; Krull -2.4% [-3.7, -1.1] holds (RESULT_qbert.md, RESULT_boxing.md, RESULT_krull.md in saver_atari/).
- "Soup passed Holm" was against DIAMOND. The registered comparator was SEL30: Boxing -1.41% not shown, Qbert -8.6% not shown, Krull -3.9% [-6.0, -2.2] holds (same files).
- "The check's selection beats repairing all windows" on Boxing is not shown (RESULT_boxing.md).
- RESULT_krull.md did not exist until 8 Nov, although its numbers had gone to Prof. Shen (RESULT_krull.md header).

## Phase 4. 8 Nov: root-cause study, ceiling cards, SF-2

**What we wanted.** To know why about 20 repair variants had failed, and to stop building losers.

**What we did.** A read-only workflow: 10 agents, 1.12M tokens (R, 8 Nov 18:43). Report in RC, notes in docs/rootcause_20261108/.

**Science causes (RC Section 1).**
1. The repairs remove the same checkpoint weight noise that WE removes on every frame for free. FL10 gets 70% of WE's gain at 1.94x (derived in RC).
2. Most error is left after WE. WE removes 25% / 6.7% / 5.3% of the removable error on Qbert / Boxing / Krull (derived in RC). It sits at reward events, and new noise does not touch it.
3. The check ranks windows, not candidates. Within-window Spearman of M1: 0.103 Qbert, -0.003 Krull (RC S-3).
4. Repairing a share of frames buys little return error: 10.4% of WE's E gain for 44.1% of its LPIPS gain on Qbert (RC S-4, one DEV block).

**Process causes.** No ceiling check before building; evidence against each idea was already on disk; "two strikes" was applied to sibling ideas, never to the parent hypothesis; A15.1 was filed six minutes after A15 and removed the averaging that gave FL10 its gain (RC P-1, P-2).

**Decisions (Khaled "ok", R 8 Nov 18:47).** Every idea needs a 6-line ceiling card first (bar, ceiling, nearest prior result, minimum detectable effect, odds, compute vs 1.94x). The parent hypothesis "a same-model subset repair beats WE" is parked. The check stays the core, but the shape may go beyond flag-and-regenerate. No GPU build before G1.

**SF-2** (CPU job 380175, exploratory). A per-window oracle over the 9 saved arms closes 27.8% [18.6, 39.7] of the gap from WE to the floor on Qbert, 50.5% [45.9, 54.5] on Boxing. So pickers are not ruled out on paper. Part is luck: the best of 3 noise draws gives -7.6% vs A on Qbert (saver_atari/RESULT_sf2.md).

**Ceiling cards (CC; units: points of % change against WE, Qbert / Boxing).**

| Card | Ceiling minus bar | MDE | Verdict |
|---|---|---|---|
| 1. Check-prioritised replay | 1.8 / 17.5 | 15.7 / 10.7 | killed on paper |
| 2. Check-prioritised self-forcing | 39.0 / 30.8 | 15.7 / 10.7 | passes on paper; changes world-model training |
| 3. h as exploration bonus | 1.8 / 17.5 | 15.7 / 10.7 | killed on paper |
| 4. Check-triggered restart | 6.5 / 19.1 | 17.0 / 9.7 | killed (job 381111) |
| 5. Flag-and-mask with h | 10.1 / 10.5 | 17.0 / 9.7 | killed (job 381111) |
| 6. dG mask (9 Nov, after A16) | 50.9 (Qbert fresh) | 17.0 | passes |

Supporting measurement (job 380184): on Qbert the event error right after a real frame is 4.4% [-1.6, 13.2] of the error at steps 8-14. The error builds up by drift, and WE drifts as fast as plain DIAMOND (CC, shared input).

## Phase 5. 9 Nov: gate G1 and what followed

**G1** (job 380451, saver_atari/RESULT_g1.md). Game score on Qbert, 5 runs per side:

| | SAVER labels 0-4 | Reproduced DIAMOND |
|---|---|---|
| Runs | 6046.0, 4529.5, 4904.2, 4533.8, 4501.0 | 4538.5, 4935.0, 4271.5, 4038.5, 4055.0 |
| Mean (SD) | 4902.9 (660.3) | 4367.7 (376.3) |

Difference +535.2 (+12.3% of the reproduced mean), Welch 95% [-285.4, +1355.8], p 0.1637. Without run 0: +249.4 (+5.7%), [-221.7, +720.6]. **G1: not shown, outcome 5** (PA A3.9). SAVER also costs about 1.94x, so the point estimate is not an equal-compute win (docs/deck_20261113_draft.md, slide 5).

**What followed, by the pre-registered rules.** No new SAVER arms; CrazyClimber SAVER arms skipped; labels 5-29 still finish and are reported (R, 9 Nov 11:42). The registered claim "SAVER works on Qbert" can no longer be reached in this design (deck slide 5).

**What followed, new.** The same day, A16 was filed before its run (PL A16): can any label-free signal find the bad imagined step? Pick on DEV: dG, the gap between the return imagined by the current denoiser and by WE. Masking the top 31% of steps by dG cut per-target critic error by 50.9% [37.2, 66.3] against WE on fresh Qbert data, and beat random and step-index masks (R, 9 Nov 15:06; saver_atari/RESULT_a16.md). This is an offline proxy, not agent score. Agent amendment A4 was filed and built the same day: dG mask labels 100-104 (2.0x), random mask 105-109 (1.0x), gates G5 and G6 (PA A4). On 15 Nov, A4.5 moved these 15 runs ahead of barely started 0-29 labels; the first A4 runs started about 20:00 (PA A4.5; R, 15 Nov 21:56). Part 3 covers them.

**A point to state plainly.** Card 6 says "no code until Prof. Shen approves" (CC), but A4 was built on 9 Nov under the chief's delegation (R, 9 Nov 15:18). A message asking Prof. Shen was drafted (docs/drafts/msg_prof_20261109.md).

## Phase 6. The 13 Nov deck for Prof. Shen

A 12-slide content draft, written 9 Nov (docs/deck_20261113_draft.md). It leads with G1 not shown, then corrects the 30 Oct deck: offline C1 holds at the run level only on Krull; the soup's "Holm pass" was against the wrong comparator; agents use M1 (0.750 on Qbert events), not h (0.917); "test-time" is wrong because the cost falls on agent training, about 5.9 vs 4.0 days per run (est). It proposes card 2 (self-forcing), the name DreamCheck (SAVER is taken at least 10 times; MP Section 2), and asks what the paper should claim after G1. "Dropped test-time on 13 Nov" was only a deck proposal (docs/HANDOFF_20261120.md).

## Cluster events, 5 to 15 Nov (all from R)

| Date | Event | Fix |
|---|---|---|
| 5 Nov | /nfs-stor lost about 10 TB in 8 h; not our writes | none needed |
| 5 Nov 17:28 to 6 Nov 16:38 | 8 workers frozen, cause unknown | requeued on Khaled's "restart" |
| 6 Nov | 3 CSCC workers gone with no log | 4 resubmitted |
| 8 Nov | Workers converted to 2 GPUs; long GPUs 9 to 11 of the 12 cap; 11-12 lanes | job_convert2g.sh |
| 8 to 12 Nov | CSCC lanes Priority-held (labels 14, 20 idle) | limit raised to 2 days; cancelled after about 28 h pending on 12 Nov, resubmitted |
| 9 Nov 14:45 | CSCC worker on gpu-01 had no usable GPU: 76 false strikes, 18 labels dropped | queue restored; exit 3 no longer strikes; gpu-01 excluded |
| 9 Nov evening | Slurm requeued all 4 one-GPU workers | resumed from checkpoints |
| 12 Nov | 2 long slots lent to Aleksandar (shared account) | no_extra switch |
| 13 Nov 02:47 to 15 Nov 16:53 | Chat watch missed; Slurm watch chain dead from 14 Nov 09:42; 3 long workers held after failed relaunch (labels lost about 2 to 26 h, docs/TODO.md) | released, held again, cancelled, fresh workers; launches worked again about 20:00 on 15 Nov |

Lane speed after the conversions was 6.5 to 7.7 epochs/h against 7.1 nominal. Whole-run speed was 37-57% of nominal because of the freezes (MP Section 5; deck slide 9). By 15 Nov, labels 0-4, 10-15 and 20-25 were over (R).

## Every offline amendment, A1 to A15 (LPIPS unless stated)

A1 to A8 ran 25 to 29 Oct (Part 1) and are listed because this period corrected them. A13 and A14 have no PL amendment: A13 is PA A3.10, A14 is MP S25.

| # | Question | Result | Verdict |
|---|---|---|---|
| A1 | Does the check find bad windows, and does flagged repair with own checkpoints beat DIAMOND and random flags (Boxing)? | AUROC 0.816 [0.786, 0.844]; C1 -3.1% [-5.6, -0.5]; C2 -2.4% [-4.3, -0.5] | passed then; C1 at run level [-6.2, +0.6] not shown (RESULT_boxing.md) |
| A2 | Does it beat 6 steps everywhere and other detectors? | C3 -4.1% [-6.9, -1.2]; M1 minus seed variance +0.085 [+0.054, +0.118] | pass (RESULT_boxing.md) |
| A3 | Is picking the best of 3 checkpoints better than averaging? | Boxing DEV E2 -2.8% [-4.9, -0.6]; Qbert E2 +5.2% [-7.0, +20.0]; Krull +1.8% [+1.0, +2.7] | failed on the confirmatory games (RESULT_qbert.md, RESULT_krull.md) |
| A4 | Does A3 hold on fresh Boxing? | E1 -4.3% [-7.4, -1.1]; E2 -0.9% [-3.5, +1.9] | E2 not shown (RESULT_boxing_select.md) |
| A5 | Does a held-out checkpoint judge pick better? Wider budget? | Spearman 0.188 < 0.25 bar; H5 -2.10% [-5.46, +0.99] | killed; not shown (RESULT_boxing_judge.md) |
| A6 | Does a weight average (WE) help everywhere? | vs DIAMOND: Boxing -5.58% [-9.49, -1.59], Qbert -25.2% [-42.0, -6.7], Krull -4.5% [-6.4, -2.6] | beats DIAMOND; registered test vs SEL30 holds on Krull only (RESULT_boxing_soup.md) |
| A7 | Does SAVER add to WE (H7)? | Boxing -1.72% [-4.54, +0.76]; Qbert -0.2% [-19.6, +13.3]; Krull +1.6% [+0.8, +2.9] | failed on 3 games |
| A8 | More denoising steps on flagged windows? | +1.21% [-1.00, +3.77] vs WE | killed on DEV (RESULT_boxing_steps.md) |
| A9 | Motion-normalised check; frame-level repair? | Krull gain -0.011 [-0.024, +0.001]; FR10 +1.2% [-1.2, +3.9] | failed; killed |
| A10 | Does a check find imagined reward error? Does repair lower it? | h AUROC 0.951 / 0.719 (event windows 0.917 / 0.606); repair +2.4% vs WE | check passed; repair did not advance |
| A11 | Repair the reward read-out? | Qbert -1.6% [-3.2, +2.2]; Krull +0.7% [-0.2, +1.8] (E) | not shown |
| A12 | Cut the return at flagged steps? | +3.1% [-9.8, +17.1] (E) | killed on DEV |
| A13 | Does the agent's frame-level repair help offline? | E vs A: Boxing -8.3% [-14.1, -3.6]; Qbert, Krull not shown; nothing on top of WE | report-only |
| A14 | Why is the check weak on Krull? | M1 vs frame error 0.14 (Qbert 0.57) | exploratory; cause open |
| A15 | Do three new repairs beat WE? | +33.0%, +30.7%, +11.8% (E, all worse) | killed on DEV |

## Open questions I could not source

- Whether the 13 Nov meeting with Prof. Shen took place, and his answers to the deck's questions (claim after G1, name, card 2). I found the draft only.
- Whether the 9 Nov message to Prof. Shen about the dG mask was sent, and any reply.
- The cause of the 5-6 Nov freeze and of the 14-15 Nov launch failures (R says "cause unknown").
- The 30 Oct intervals for SAVER vs random repair and vs 6 steps have not been recomputed at the run level (deck slide 3 marks them unverified).
- A9's result file gives no run time, and A14's job partition is not stated, so their compute is not listed.
# Part 3. From regenerating frames to the d_G mask (15 Nov to 6 Dec 2026)

Written 7 Dec 2026 from the project files. Every number is followed by its source file. "Not shown" means the 95% interval includes 0. No agent score of a blinded run appears here; Krull and new-game agent scores are running, unread.

## Metric scales (explained once)

- **Critic-target error**: per imagined step, |imagined return G_k minus real target T_k|, in sign-clipped reward points. Lower is better. "Change vs WE" is the % change against the weight-averaged model (WE) with no mask. It is an offline proxy, not agent score (saver_atari/RESULT_a16.md).
- **AUROC**: how well a signal ranks bad steps above good ones. 0.5 is chance, 1.0 is perfect.
- **Charged error** (A18): as above, but a skipped step is charged |critic value minus T_k| instead of being dropped, and the mean is over all steps (saver_atari/RESULT_a18_audit.md).
- **Game score**: Qbert points, mean return over 100 test episodes (final_return_mean).
- **Compute**: denoiser calls relative to plain DIAMOND (1.0x).

## Phase 0. Starting point (9 to 15 Nov)

**What we wanted.** An agent-score gain from SAVER (regenerate the flagged frames).

**What we got.** Gate G1, 5 runs vs 5 runs on Qbert: SAVER 4902.9 vs reproduced DIAMOND 4367.7, difference +535.2 (+12.3%), Welch 95% [-285.4, +1355.8]: not shown (saver_atari/RESULT_g1.md).

**What we decided.** G1 not shown closes the SAVER method claim; G2 and G3 became report-only (saver_atari/PLAN_AGENT.md A4.11.5). The main bet moved to a new method, the d_G mask, filed as Amendment A4 on 9 Nov before any A4 code or run existed (PLAN_AGENT.md A4).

## Phase 1. What d_G is, and the offline tests (9 Nov to 6 Dec)

**What d_G is.** Imagine the same future twice: once with the weight-averaged denoiser (WE), once with the current denoiser, same start and same actions. Compute the lambda-return of each from its expected reward and its own critic values. d_G is the absolute gap between the two returns at each step. No labels, no extra trained network, one extra rollout: 2.0x (RESULT_a16.md; PLAN_AGENT.md A4.1). The mask skips the top 31% of steps by d_G.

**A16 (9 Nov).** d_G was picked on Qbert DEV data from 11 signals, 4 rates and 2 uses (17 cells were eligible, so the DEV number is optimistic), then frozen and confirmed on a fresh block. Holm rejected all three tests (vs WE, vs random 31%, vs step index 31%) (RESULT_a16.md).

**A16n (16 Nov), a mistake and its check.** A noise check (job 408401) showed the live runs do not give the two rollouts the same diffusion noise under torch.compile, so the live signal differs from the A16 one (docs/RUNS.md 16 Nov 00:37). A16n re-scored the live form: -41.6% [-55.8, -28.7] on DEV, verdict "on spec", labels 100-104 kept. The noise gap costs about 2.5-2.8 points; rank correlation with the A16 signal is 0.93 (saver_atari/RESULT_a16n.md). A16n is a re-score of used blocks, not a new confirmation.

**A16t (16 Nov).** The mask picks reward steps at 1.7x their base rate and holds about 55% of the learning signal (credit share 1.78 x 0.31). So a mask that removes wrong targets also removes informative ones (RESULT_a16n.md).

**A16k (20 Nov).** The frozen pick on Krull, two never-used blocks. Shown on K2 and replicated on K1 (saver_atari/RESULT_a16k.md).

### Offline d_G results per game (mask top 31%, 5 runs x 640 windows x 15 steps per block)

| Block | WE error, raw | d_G mask, kept steps: change vs WE | vs random 31% | within-k AUROC | error share on flagged 31% | charged error, raw (change vs WE) |
|---|---|---|---|---|---|---|
| Qbert DEV | 0.6290 | -44.1% [-59.2, -30.6] | -44.5% [-59.6, -30.7] | 0.752 | 0.614 | 0.7157 (+13.8% [+7.2, +25.3]) |
| Qbert fresh | 0.6956 | -50.9% [-66.3, -37.2] | -49.8% [-65.3, -36.0] | 0.772 | 0.661 | 0.7676 (+10.4% [+1.0, +18.0]) |
| Qbert fresh, live form | 0.6956 | -48.1% [-62.3, -35.0] | -48.4% [-62.1, -35.9] | not read | 0.642 | 0.7694 (+10.6% [+0.8, +18.2]) |
| Boxing fresh | 0.8278 | -25.3% [-54.6, -11.5] | Holm rejects | 0.748 | 0.485 | 0.7514 (-9.2% [-12.7, -6.0]) |
| Krull K1 | 2.4879 | -25.0% [-29.6, -20.6] | -25.1% [-29.8, -20.4] | 0.656 | 0.483 | 2.3652 (-4.9% [-7.3, -2.6]) |
| Krull K2 | 2.4602 | -28.5% [-36.9, -20.6] | -28.9% [-37.0, -20.6] | 0.683 | 0.507 | 2.3641 (-3.9% [-6.4, -1.2]) |

Sources: RESULT_a16.md, RESULT_a16n.md, RESULT_a16k.md, RESULT_cheapflags.md (raw bars, AUROC), RESULT_a18_audit.md (charged column).

**A17, cheap flags (6 Dec).** Question: does d_G beat a 1.0x flag such as "largest imagined return" (absG) or "predicted reward event" (pr)? Exploratory, nothing picked (saver_atari/RESULT_cheapflags.md).

| Signal, card 5 at 31%, change vs WE | Qbert fresh | Boxing fresh | Krull K2 |
|---|---|---|---|
| d_G (2.0x) | -50.9% [-66.3, -37.2] | -25.3% [-54.6, -11.5] | -28.5% [-36.9, -20.6] |
| absG (1.0x) | -38.3% [-50.4, -24.5] | +28.6% [+22.4, +36.5] | +24.7% [+20.6, +28.8] |
| pr (1.0x) | -19.5% [-40.8, -4.6] | -4.4% [-6.4, -3.0] | +6.5% [+2.4, +10.1] |

On Qbert fresh the gap absG minus d_G is +12.6 points [-0.1, +28.7]: not shown. On Boxing and Krull absG makes the error worse. Only d_G lowers the kept-step error on all three games (RESULT_cheapflags.md); this is the kept-step metric, not the charged one (A18 below).

**A18, audit (6 Dec night).** Seven open audit items on stored arrays, exploratory (saver_atari/RESULT_a18_audit.md).

- **Lost-data charge (main finding).** On Qbert the gain disappears: d_G mask +10.4% [+1.0, +18.0] on fresh, worse than no mask. Random minus d_G is -3.8 points [-9.0, +2.2] (not shown) on fresh and -6.3 [-14.6, -1.2] on DEV (random better). On Boxing and Krull the charged error still falls a little (table above).
- **Noise alone.** Same model, two noises (dN): -36.5% [-52.7, -20.0] on Qbert fresh vs d_G -50.9%. Most of the signal comes from denoising noise.
- **Ranking.** Average precision 0.600 [0.516, 0.669] Qbert fresh, 0.539 [0.501, 0.577] Krull K2; chance 0.31.
- **Target without the critic (R10).** d_G still cuts error: -59.3% [-75.4, -40.8] Qbert fresh.
- **Run-level tests (R3).** All 5 runs improve in every block; sign test one-sided p 1/32; paired t one-sided p 0.0015 on Qbert fresh.
- **d_G-form rivals (R11).** Truncate-d_G minus random truncate: -3.5 points [-5.4, -1.1] Qbert fresh; +0.2 [-1.1, +1.5] Krull K2 (not shown).

**What we decided.** The offline evidence shows where the errors are (localisation). It does not show that skipping helps. That claim rests on agent score only (docs/plan_20261127/PUBLICATION_AUDIT.md, update 6 Dec).

**Mistake.** These cheap tests had been listed since 27 Nov and ran only on 6 Dec after Khaled asked "why didn't you do that test earlier?". New rule: cheap audit items run within 48 h (docs/TODO.md, 6 Dec late).

## Phase 2. The agent design: amendments A4.1 to A4.21

**What we wanted.** One pre-registered, blinded Qbert test: does the d_G mask beat (G5) the Averaged model and (G6) a random mask of the same size, with Holm across both.

| Amendment | Date | What it fixed (PLAN_AGENT.md) |
|---|---|---|
| A4.1 | 9 Nov | Arms: d_G mask 100-104 (2.0x), random mask 105-109 (1.0x); 149 of 480 steps get no actor or critic loss |
| A4.2 | 9 Nov | Gates G5 (vs Averaged 30-34) and G6 (vs random), Welch 95%, Holm; Qbert-only claim |
| A4.3 | 9 Nov | The 15 runs interleaved so the arms train in the same weeks |
| A4.4 | 9 Nov | Read when all 15 are over; 31% is the only rate |
| A4.5 | 15 Nov | A4 runs moved ahead of barely started 0-29 labels (G1 not shown) |
| A4.6' | 16 Nov | Branch from A16n: live d_G on spec; "same noise" wording corrected |
| A4.7 | 16 Nov | More power: 15 d_G, 15 Averaged, 10 random planned; one read; start cut 1 Dec; blinding of labels 30-49, 100-134 |
| A4.8 | 27 Nov | Rivals Truncate 40-44 and LucidWM-form 50-54 earlier in the queue |
| A4.9 | 27 Nov | Decision tree frozen (outcomes O1-O5, checks E1-E4) |
| A4.10 | 27 Nov | Krull as second game: 5 runs per arm, gates K5 and K6 |
| A4.11 | 27 Nov | Audit fixes: queue reorder so both arms reach 10; cut may move to 4 Dec; power stated; O2/O3 and "matched compute" withdrawn; Krull is the only replication game |
| A4.12 | 27 Nov | More imagination 80-84 (about 1.9x) as equal-compute control; estimate G7; GPU cap 11 |
| A4.13 | 27 Nov | G8: d_G mask minus 6-step DIAMOND (20-29, 2.0x), report-only |
| A4.14 | 29 Nov | Krull ahead of unstarted Qbert A4 labels |
| A4.15 | 29 Nov | Four games by an outside rule (Atari-10 x Atari 100k): Amidar, BattleZone, Frostbite, KungFuMaster; 3 d_G runs each |
| A4.16 | 29 Nov | Started set frozen: Averaged 30-39, d_G 100-104 and 110-114, random 105-109, 120, 121; each gate read once |
| A4.17 | 29 Nov | Averaged baseline (30-32) on the four games; last start 3 Jan, cut 10 Jan |
| A4.18 | 29 Nov | SAVER-with-h and Retry withdrawn; baseline alarm 90-94 moved up |
| A4.19 | 29 Nov | Idea P pilot, exploratory, kill rules fixed before any run |
| A4.20 | 29 Nov | Minimum final scores per arm (8, 8, 6); Holm family stays size 2 |
| A4.21 | 6 Dec | Open reading rules; paper text for O1, O4, O5 fixed before the read |

**Power statement.** At 5 v 5 the test could detect only +21-26%. At 15 v 15, about 10-12% (A4.6'+A4.7). At the 10 v 10 that really started, 80% power needs about 1.48 SD, which is 13-22% of the reproduced Qbert mean; G6 at 10 v 7 needs about 1.67 SD (A4.11.4).

**Started-set shortfall.** 40 runs were planned (15 + 15 + 10). 27 started before the cut (10 + 10 + 7). On 1 Dec 00:00 the cut job removed 13 unstarted labels (docs/RUNS.md 1 Dec; docs/a4_started_set.txt). Causes: fewer GPUs, outages, and the 29 Nov choice to give free lanes to Krull (A4.14).

**Decision tree** (docs/plan_20261127/DECISION_TREE.md). O1: G5 and G6 pass, method paper. O4: one passes, no method claim, mechanism paper. O5: none passes, study of why offline gains did not transfer. O2 and O3 were withdrawn by A4.11.5. On 27 Nov Khaled set the venue to ICML 2027 main track for every outcome.

**Mistakes and corrections.**
- The decision tree first said "at matched compute". Wrong: d_G mask is 2.0x, its controls 1.0x. Withdrawn (A4.11.5).
- "Started" was first judged by a file time that is rewritten every epoch. Replaced by "the file exists" (A4.16.1).
- One blinding gap: a non-finite log value of label 30 was inspected on 20 Nov; whether nearby lines were shown cannot be verified. Disclosed (A4.11.7).

**After this part's window.** G5 and G6 were read once on 7 Dec 05:27: both not shown, outcome O5 (saver_atari/RESULT_a4.md; RUNS.md 7 Dec). Part 4 covers it.

## How the method moved away from inference time

The original framing, agreed with Prof. Shen, was a check and repair that run at world-model inference, with no retraining. Three facts changed what that means.

1. **Already true for SAVER (6 Nov).** MASTER_PLAN states that SAVER runs only while the agent trains; when the agent plays the real game it never calls the world model. Its risk table says: "It is not really test-time | Correct. The title drops it. Cost falls on agent training" (docs/plan_20261106/MASTER_PLAN.md l.104, l.152, l.635).
2. **The d_G mask goes one step further (9 Nov).** The check still runs when the world model imagines. But the action is inside agent training: it decides which imagined steps enter the actor-critic loss. The main imagination uses the averaged model, not the current one (PLAN_AGENT.md A4.1). The world model is never retrained. Cost: about 2x world-model compute during agent training, nothing at play time (docs/ANALYSIS_20261129.md step 3).
3. **It was a chief decision.** The 20 Nov handoff notes: "chief decision 9 Nov, Prof may not know. Khaled should tell Prof today" (docs/HANDOFF_20261120.md l.20-21).

**What Prof. Shen was told, and when.**

| Date | Document | On inference time |
|---|---|---|
| 20 Nov | meeting_prof_20261120.md, paragraph "About inference time" (spoken script) | Says it plainly: check and repair run only when the world model generates frames; agent score needs agent training; "the new mask goes one step further than SAVER, because it also tells the agent which imagined steps to skip while learning". Offers a pure inference-time test (planning at play time) and asks if he wants it |
| 28 Nov | prof_msg_20261128.md (draft) | "The method's idea has not changed"; the fix is "the agent skips the flagged steps when it learns". The words "inference time" do not appear |
| 29 Nov | prof_sent_20261129_actual.md (what he really received, an early version, about v8-9, not v14) | "The method is now simpler"; disagreeing steps "are left out of learning". He was NOT told: run counts 10/10/7, the inference-time pilot, the 3 Jan / 10 Jan run limits, the reciprocal-reviewer request |
| 29 Nov | prof_followup_20261129.md (draft) | Four more games, audit, new ICML rules, reviewer request. Nothing on inference time |
| 7 Dec | prof_teams_20261207.md (draft) | "The method is unchanged"; skipping happens "out of its learning"; one sentence that planning at play time lowered the score; corrects the 50% line with the lost-data charge; states 27 of 40 runs |

So the only place that says in plain words "this is no longer purely inference time" is the 20 Nov spoken script. The written messages describe the skip as part of learning but never name the change. The working rule for paper text is: keep the self-verification framing, and state plainly that the d_G score gain needs agent training (docs/TODO.md l.283).

## The one inference-time agent test: Idea P (20 Nov to 1 Dec)

**What we wanted.** A pure inference-time result: the trained agent plans with the frozen world model at each real step, and the check drops unreliable plans. No retraining (docs/ceiling_card_ideaP_20261120.md; PLAN_AGENT.md A4.19).

**Before building.** Ceiling card: prior odds about 30% that plain planning beats no planning, about 15% that planning with the check beats its equal-compute twin. Novelty 6/10; closest is LucidWM, which needs a training loss (docs/ceiling_card_ideaP_20261120.md; docs/novelty/NOVELTY_IDEA_P_20261120.md).

**What we got** (5 reproduced Qbert agents x 4 seeds per arm, paired; Qbert points; saver_atari/RESULT_ideap_smoke.md):

| Arm | Mean of 20 episodes | vs no plan (points, %) | Paired 95% |
|---|---|---|---|
| N, no plan | 4312.5 | - | - |
| P, plan | 2182.5 | -2130.0 (-49.4%) | [-3231, -1049] |
| PD, plan + d_G drop | 2546.2 | -1766.3 (-41.0%) | [-3036, -526] |
| T, matched twin | 2937.5 | -1375.0 (-31.9%) | [-2720, -119] |
| R, random drop | 1273.8 | -3038.7 (-70.5%) | [-3778, -2082] |

PD minus T: -391 [-2179, +1020], not shown. PD minus R: +1273 [-176, +2614], not shown. Cost: 15.1 to 36.7 GPU-h per arm at 100 episodes per agent, above the 12 GPU-h limit.

**What we decided.** Killed by both pre-set rules. Branch D of the decision tree closed (RESULT_ideap_smoke.md; DECISION_TREE.md note 1 Dec). The smoke ended 30 Nov 07:51; the read came 1.5 days late (RUNS.md 1 Dec 19:34).

## Publication audit and ICML plan (27 Nov to 6 Dec)

- **27 Nov audit.** Two fresh reviewers with no project context: "reject as drafted" (docs/plan_20261127/PUBLICATION_AUDIT.md). Fixed by A4.11. Open items R1-R14 listed, among them the offline metric (R2), the code confound (R6), and framing (R8: skipping is not repair; d_G uses the agent's critic).
- **29 Nov game count.** No accepted world-model paper was found whose main result rests on 2 Atari games. This led to A4.15 (PUBLICATION_AUDIT.md).
- **Stage plan, 28 Nov.** Seven stages; full draft to Prof. Shen 20 Dec (docs/plan_20261128/ICML_STAGE_PLAN.md).
- **Tight plan, 1 Dec.** Every result read the day its last run ends, paper updated the next day. 4 Dec correction: nothing planned for 1-6 Dec had been written, because no chat ran 1-4 Dec. 6 Dec: full draft moved to 10 Dec (docs/plan_20261201/TIGHT_PLAN.md).
- **Analysis report, 29 Nov.** Plain-words summary of the whole project (docs/ANALYSIS_20261129.md).

## Novelty and literature

Novelty check of the d_G mask, 20 Nov: proceed, 6/10; no opened paper contains the method (docs/novelty/NOVELTY_REPORT_A4_20261120.md). Closest work (docs/LITERATURE_20261104.md):

- **M2AC** (NeurIPS 2020): masks model samples by ensemble uncertainty. The A4 mask rule is M2AC's.
- **LP-DreamerV3** (TMLR 2026): zeroes the critic loss on flagged imagined steps on Atari 100k, with a learned linear map. So step-level skipping is not new.
- **LucidWM** (arXiv 2609.37156): trust-weighted returns; its trust signal needs a training loss.
- **TARL** (arXiv 2603.29501) and **RAW-Dream** (arXiv 2605.12334): found 27 Nov. Online vs lagged network agreement; dual-noise verification of rollouts.

What is left as new: the signal (return gap against the model's own weight average, nothing trained) in a pixel diffusion world model, with a random-mask control. Main risk named: the live d_G mixes weight gap and seed variance. A18 later measured this (noise alone -36.5% vs -50.9%).

## Code equivalence R6 (6 to 7 Dec)

Question: do the arm code trees train like the official code when every arm is off? Verdict: equivalent. Over 3 CPU epochs, 0 of 377 logged values differ and the full trainer state is bit-identical for all three trees. The Averaged arm is also bit-identical on both code_saver2 builds, so G5 and G6 are not confounded by code. Not covered: GPU and the compiled path. Finding: code_saver2_changes/ had never been committed; fixed 7 Dec (saver_atari/RESULT_r6_equivalence.md; RUNS.md 7 Dec 00:14).

## Paper draft

- 20 Nov: first ICML 2027 draft built, paper/overleaf/main.tex, blinded arms marked pending; rebuilt that evening with two figures (RUNS.md 20 Nov 17:20; TODO.md l.216).
- 28 Nov: main.tex unchanged since 20 Nov (TODO.md l.267). 29 Nov: audited and updated (TODO.md l.291).
- 1-4 Dec: no writing (TIGHT_PLAN.md).
- 6 Dec: four writers started result-independent sections in paper/sections_draft/; outcome texts committed before the read (A4.21.5).

## Cluster and GPU history (docs/RUNS.md)

- **13-15 Nov.** Watches missed about 2.5 days; three workers held twice, cancelled and replaced.
- **15 Nov.** First d_G run: 1.44 s per step vs 0.6 s for Averaged (2.4x), about 5 epochs per hour.
- **20-21 Nov.** Repeated launch failures; labels 34 and 104 idle from 19:55. gpu-62 was blamed, later judged likely wrong (22 Nov).
- **21 Nov.** One lane hit CUDA out-of-memory after a requeue and bounced five labels; fixed 22 Nov.
- **24-25 Nov.** A broken GPU on gpu-12 failed all 71 queued labels in 31 minutes; nobody acted for about 16 h. No run data lost.
- **1 Dec.** Compute nodes lost /nfs-stor from 01:53 to 16:54. All runs stopped; an automatic storage watch restarted them.
- **3-4 Dec.** 5 Krull runs (30, 106, 105, 101, 31) stopped from 3 Dec 10:59 to 4 Dec 22:08. Cause: the script that returns borrowed GPUs waited for sacct, which was down. Fixed.
- **GPU cap.** 11 with 5 left to a group member (21 Nov); 7 (Khaled, 23 Nov); 11 while the member is idle (27 Nov); 7 when he has jobs, 11 when none, borrowed workers yield (1 Dec); 5 while he has jobs (6 Dec).

## Knowledge graph

Built 20 Nov from 69 markdown files; logs, wandb and runs are excluded so no blinded score can enter (RUNS.md 20 Nov 14:30; kg/README.md). Since 22-23 Nov hooks grow it automatically when a decision or result file changes; since 29 Nov each question also gets a live file search. It is a map: every number is confirmed in the source file.

## Open questions I could not source

1. Whether the 20 Nov "About inference time" paragraph was actually spoken, and what Prof. Shen answered. The files hold only the script and "Khaled ok".
2. Whether prof_followup_20261129.md and prof_teams_20261207.md were sent. Only the 29 Nov received text is recorded.
3. The stage table in the 29 Nov message was an image and is not in the paste.
4. Within-k AUROC of the live d_G form: not in the files I read.
5. Cause of the 20-21 Nov launch failures: never confirmed (sacct was down).
# Part 4: 7 December 2026 and the current state

Written 7 Dec 2026, 22:40. Sources are named in brackets after each number. Paths are relative to the project folder.

Rules used in this part:
- "Not shown" means the 95% interval includes 0. It never means "no effect".
- Everything done on 7 Dec after the one Qbert read is **exploratory**. It cannot change the read.
- No Krull or new-game agent score appears here. Those runs are still going and are unread.

Scales, said once:
- **Qbert game score**: points in the real game, mean of 100 test episodes. Percent values are of the reproduced DIAMOND mean, 4367.7 points (saver_atari/RESULT_a4.md).
- **Critic-target error**: |imagined return minus true return| per imagined step, in sign-clipped reward points (each step's reward is -1, 0 or +1). Lower is better. It is an offline proxy, not agent score (saver_atari/RESULT_a20_ceiling.md).
- **Spearman**: rank correlation, from -1 to 1; 0 means no relation.
- **Compute**: the dG mask uses 2.0x denoiser calls; Averaged, Random mask and DIAMOND use 1.0x (saver_atari/RESULT_a4.md).

---

## (a) The one pre-registered read of the Qbert agent test

The read ran once, by itself, at 05:27 on 7 Dec (job 462986, script gate_a4.py; docs/RUNS.md line 413). All started runs finished: 10 dG mask, 10 Averaged, 7 Random mask. No run was dropped (saver_atari/RESULT_a4.md).

| Arm | Runs | Mean score (% of DIAMOND) | SD across runs |
|---|---|---|---|
| DIAMOND 3 steps, reproduced | 5 | 4367.7 (100.0%) | 376.3 |
| dG mask (skip top 31% by dG) | 10 | 6350.2 (145.4%) | 3400.0 |
| Averaged model, no skip | 10 | 6027.9 (138.0%) | 1419.0 |
| Random mask (skip random 31%) | 7 | 4757.0 (108.9%) | 988.6 |

Means and SDs from saver_atari/RESULT_a4.md; the % column is mean / 4367.7, my arithmetic.

The two gates (saver_atari/RESULT_a4.md):

| Gate | Comparison | Difference | Welch 95% interval | One-sided p | Verdict |
|---|---|---|---|---|---|
| G5 (primary) | dG mask minus Averaged | +322.3 (+7.4%) | [-2215.1 (-50.7%), +2859.7 (+65.5%)] | 0.3934 | **not shown** |
| G6 | dG mask minus Random mask | +1593.2 (+36.5%) | [-910.3 (-20.8%), +4096.8 (+93.8%)] | 0.0945 | **not shown** |

Report-only rows, not gates (saver_atari/RESULT_a4.md):
- dG mask minus reproduced DIAMOND: +1982.6 (+45.4%), 95% [-462.1, +4427.2]. Not shown.
- Random mask minus Averaged: -1270.9 (-29.1%), 95% [-2515.6, -26.3]. The interval is below 0. Report-only, no correction for multiple tests.
- Sensitivity: exact permutation p 0.3958 (G5) and 0.1247 (G6).

The dG arm is very spread out. Its ten runs range from 587.0 (label 103) to 13009.8 (label 104) (saver_atari/RESULT_a4.md).

**Outcome: O5.** No gate passed, so there is no method claim (docs/plan_20261127/DECISION_TREE.md line 19; docs/RUNS.md line 419).

### The four explanation checks E1-E4 (exploratory)

These were fixed on 27 Nov, before the read (saver_atari/RESULT_a4_explain.md, job 463459).

- **E1. Does the averaged model alone raise score?** Averaged minus reproduced DIAMOND: +1660.2 (+38.0%), 95% [+607.9, +2712.6], p 0.0052. The interval is above 0. Caveat: the 5 DIAMOND runs were read on 28 Oct and were not interleaved with the A4 arms. Not a gate.
- **E2. Is the gain from choosing steps or from removing data?** Neither shown nor excluded. G6 includes 0 and no equivalence margin was pre-registered.
- **E3. How large could a hidden effect be?** Gains above 65.5% (G5) and 93.8% (G6) of the DIAMOND mean are unlikely at 95%. Smaller gains are not excluded.
- **E4. Does the offline effect follow reward frequency?** No trend claimed. Qbert (9.6% of steps have a reward event) -50.9%; Boxing (17.6%) -25.3%; Krull (48.5%) -28.5%. Three games only.

---

## (b) Same-day offline follow-ups (exploratory)

Both re-score stored arrays. Nothing new was generated. Both plans were filed before their numbers existed (docs/RUNS.md lines 415-416).

### A20: the best possible skip, with skipped steps charged

Background. On 6 Dec the audit (A18) introduced a "lost-data charge": a skipped step gives the critic no target, so it is charged the critic's own error instead of being dropped. Under that charge the "oracle" mask (skip the 31% of steps with the largest error) changed the error on fresh Qbert by only -0.6% [-9.9, +8.0]. That read as "even a perfect skip cannot help on Qbert."

Correction. That oracle was not the best mask under the charged metric. The best mask skips the steps where the imagined error exceeds the critic's own error by the most (saver_atari/PLAN.md A20). Results (saver_atari/RESULT_a20_ceiling.md):

| Block | Error, no mask | dG mask, charged | Random 31%, charged | Old oracle (top error), charged | Best possible 31% skip, charged |
|---|---|---|---|---|---|
| Qbert fresh | 0.6956 | 0.7676 (+10.4% [+1.0, +18.0]) | 0.7409 (+6.5% [+3.0, +9.3]) | 0.6915 (-0.6% [-9.9, +8.0]) | 0.5674 (-18.4% [-26.3, -11.7]) |
| Boxing fresh | 0.8278 | 0.7514 (-9.2% [-12.7, -6.0]) | 0.8024 (-3.1% [-6.5, +0.3]) | 0.6297 (-23.9% [-30.0, -15.8]) | 0.5384 (-35.0% [-39.5, -29.1]) |
| Krull K2 | 2.4602 | 2.3641 (-3.9% [-6.4, -1.2]) | 2.4084 (-2.1% [-3.0, -1.1]) | 2.1094 (-14.3% [-16.8, -11.7]) | 1.8606 (-24.4% [-26.4, -22.4]) |

Pre-registered reading: the best skip on fresh Qbert is -18.4%, past the -15% line, so "skip masks are capped on Qbert" is **not supported**. Room exists. But the dG mask itself made the charged error on Qbert worse (+10.4%), and worse than a random skip's +6.5%.

Second finding: the claim "flagged steps carry about 55% of the learning signal" had no baseline. On fresh Qbert the dG mask's share is 0.578 against 0.542 expected from its share of reward events alone; the excess is +3.6 points [-1.0, +8.8], not shown (saver_atari/RESULT_a20_ceiling.md).

### A21: the skip on the plain-DIAMOND base, and an admitted design error

The plan of 6 Nov says: "The base stays DIAMOND. The averaged model is a baseline, not the base" (docs/plan_20261106/MASTER_PLAN.md line 99). The agent test did the opposite. In PLAN_AGENT.md A4.1 the dG arm imagines "exactly as Averaged", so the agent learned inside the averaged model, and every offline dG result also scored the averaged rollout. The A21 plan states this openly (saver_atari/PLAN.md A21, lines 518-522).

A21 tested the intended design offline: plain DIAMOND imagines, the averaged copy only serves the check (saver_atari/RESULT_a21_diamondbase.md).

| Block | Error, no skip | dG skip, kept steps only | dG skip, charged | Random skip, charged | Best possible, charged |
|---|---|---|---|---|---|
| Qbert fresh | 0.8224 | 0.3522 (-57.2% [-67.7, -49.1]) | 0.8143 (-1.0% [-10.3, +8.9]) | 0.8394 (+2.1% [-1.6, +5.9]) | 0.6607 (-19.7% [-27.1, -11.9]) |
| Boxing fresh | 0.9263 | 0.6264 (-32.4% [-60.9, -18.1]) | 0.7941 (-14.3% [-21.8, -7.8]) | 0.8819 (-4.8% [-9.2, +0.1]) | 0.5954 (-35.7% [-42.7, -29.4]) |
| Krull K2 | 2.6026 | 1.7987 (-30.9% [-37.6, -24.0]) | 2.4044 (-7.6% [-10.3, -4.5]) | 2.5230 (-3.1% [-4.1, -1.9]) | 1.9374 (-25.6% [-28.0, -23.1]) |

Pre-registered decision line: charged dG skip on fresh Qbert, -1.0% [-10.3, +8.9]. **Not shown.** No agent arm is built from it. On Boxing and Krull the charged interval is below 0, but the line was set on Qbert.

---

## (c) Forensic check of the Qbert runs and the last-11 re-score (exploratory)

### Forensic check

Two jobs read the already-unblinded Qbert logs to ask why the dG arm is so spread.

- Final score is a one-epoch snapshot. Label 103 scored about 4394-4606 in every 4-episode evaluation from epoch 900 to 990, then 575 at epoch 1000; its final test was 587.0 with all 100 episodes below 1000 points (logs/forensic_a4_463535.out; logs/forensic_a4_463544.out). PLAN_AGENT.md A4.22 gives 4350-4900 for the same epochs; the two sources disagree and the log does not show where 4900 comes from.
- Label 104 is a real high scorer, not a lucky test: 97 of its 100 final episodes are above 10000 (logs/forensic_a4_463544.out).
- Restarts do not explain the drops. In the dG arm the score change over a 10-epoch gap with a restart inside (34 gaps) had mean +70 and 9% drops over 1000 points; without a restart (956 gaps) mean +58 and 11% (logs/forensic_a4_463544.out). Averaged and Random mask show the same pattern.
- Averaging the end of training shrinks the dG spread: final SD 3400.0, last-5 evaluations SD 2910.3, last-10 SD 2773.0 (logs/forensic_a4_463535.out, arm summary).
- The second job stopped with a TypeError after printing these lines, because label 113's final line was not parsed (logs/forensic_a4_463544.out).

This led to amendment A4.22: a "last-11 score", the mean over the 11 kept checkpoints (epochs 950 to 1000, every 5), each played for 100 real episodes. For Qbert it is post hoc and report-only. For Krull and the new games it was filed as a pre-registered secondary summary before any of their scores is read; their primary stays the final score (saver_atari/PLAN_AGENT.md A4.22).

### Last-11 re-score

352 checkpoints, 35200 episodes, 190.0 process-hours on CPU, no GPU (saver_atari/RESULT_a4_last11.md, job 463626). Percent values here are of the DIAMOND last-11 mean, 4471.0.

| Arm | Runs | Last-11 mean | SD across runs | Mean within-run SD of the 11 checkpoints | Episodes above 10000 |
|---|---|---|---|---|---|
| DIAMOND 3 steps, reproduced | 5 | 4471.0 (100.0%) | 573.3 | 372.5 | 0.00% |
| dG mask | 10 | 6756.6 (151.1%) | 2820.7 | 879.5 | 15.55% |
| Averaged | 10 | 5819.3 (130.2%) | 1250.1 | 379.9 | 0.01% |
| Random mask | 7 | 4792.1 (107.2%) | 783.7 | 362.2 | 0.00% |

| Difference (last-11 score) | Value | Welch 95% interval | Reading |
|---|---|---|---|
| dG mask minus Averaged | +937.3 (+21.0%) | [-1180.8, +3055.4] | not shown |
| dG mask minus Random mask | +1964.5 (+43.9%) | [-106.6, +4035.6] | not shown |
| dG mask minus DIAMOND | +2285.5 (+51.1%) | [+228.1, +4343.0] | interval above 0; exploratory, 2.0x vs 1.0x compute |
| Random mask minus Averaged | -1027.2 (-23.0%) | [-2080.7, +26.3] | not shown |

Points to keep:
- The two gate analogues still include 0. The read stands.
- The dG policy is less stable inside a run: within-run SD 879.5 against 362-380 for the other arms.
- Three collapsed checkpoints, all in the dG arm: label 103 at epoch 1000 (660), label 101 at epoch 965 (610), label 113 at epoch 995 (420).
- The evaluation itself checks out: 24 of 27 labels have their epoch-1000 re-score within 2 standard errors of the 7 Dec final score.

---

## (d) Back to inference-time uses of the check (all exploratory)

Khaled, 7 Dec afternoon: "go back to inference time ... brainstorm" (docs/TODO.md line 323). Five cheap tests followed, each with a kill line written before its numbers.

| Inference-time use | Result | Verdict |
|---|---|---|
| Play-time planning with the check (1 Dec, saver_atari/RESULT_ideap_smoke.md) | Planning scored 2182.5 against 4312.5 without planning: -2130.0 (-49.4%), paired 95% [-3231, -1049]. Planning plus dG drop minus planning: +364 [-1029, +1618], not shown. Cost 15.1 to 36.7 GPU-hours per planning arm (18.7 plain planning, 36.7 with the dG drop; projected at 100 episodes per agent) against 0.1 without planning. | **Killed** (both rules fired) |
| Signed bias and calibration of imagined returns (saver_atari/RESULT_a22_inference.md a, b) | Errors mostly cancel in sign. Fresh Qbert, averaged copy: signed/absolute ratio +0.20 over all steps, +0.04 on event steps. Calibration maps moved from the other Qbert block made the error worse: return map +23.9% [+11.5, +39.1]; reward map +1.8% [-0.2, +3.9]. | **Dead**: the kill line (ratio under 0.2) fired in some cells on each game, and no map lowered the Qbert error (docs/TODO.md line 325) |
| Output ensemble: average the returns of the two copies (same file, c) | Fresh Qbert: +4.7% [-5.7, +17.2] against the averaged copy alone. Krull K2: -0.7% [-3.1, +1.7]. | **Dead** (interval not below 0) |
| Abstention: drop the most suspicious event windows (same file, d) | Charged area against the cheap largest-return flag: dG -0.9% [-4.5, +1.5] on fresh Qbert, -4.2% [-7.4, -1.0] on Krull K2. It had to win on both blocks. | **No-go**; not taken to 26 games |
| Checkpoint selection, oracle ceiling (saver_atari/RESULT_a424_ceiling.md) | Best of 11 checkpoints minus the final one, picked with 50 real episodes each: +696.5 (+15.9%) [+356.1, +1061.2] pooled over 32 runs; +578.7 (+13.2%) without the three collapsed checkpoints. Rollback oracle: +74.9 (+1.7%) [-250.1, +414.1], not shown. | Kill line **not fired** (bar 436.8 points): room exists, but this is a ceiling using real episodes |
| World model as judge of 32 trained policies (saver_atari/RESULT_a423_judge.md) | See the table below. Verified minus plain: +0.06 [-0.15, +0.26], not shown. | **Direction dropped** (kill line fired) |

### The judge test in detail

Question: does a policy's imagined return inside a frozen DIAMOND world model predict its real score, and does the dG check improve that? 32 policies, 5 world models as judges, 512 start windows each (saver_atari/RESULT_a423_judge.md, job 463979).

| Score | Denoiser calls per policy per judge | 5-judge mean Spearman vs final score [95%] | vs last-11 score [95%] | Top-1 regret, points |
|---|---|---|---|---|
| (i) plain, 15 steps | 23,040 | -0.04 [-0.24, +0.17] | -0.06 [-0.25, +0.15] | 7690 (176.1%) |
| (ii) plain, 50 steps | 76,800 | +0.18 [-0.03, +0.38] | +0.14 [-0.06, +0.33] | 8642 (197.9%) |
| (iii) verified, 50 steps, cut at dG flag | 153,600 | +0.24 [+0.01, +0.45] | +0.17 [-0.07, +0.36] | 8046 (184.2%) |
| (iv) verified, shared critic | 153,600 | +0.18 [-0.05, +0.38] | +0.15 [-0.07, +0.35] | 8705 (199.3%) |
| (v) control: policy's own critic value | 0 | +0.20 [-0.15, +0.53] | +0.29 [-0.03, +0.55] | 8774 (200.9%) |
| (vi) control: random cut | 76,800 | -0.06 [-0.32, +0.20] | -0.15 [-0.36, +0.06] | 8642 (197.9%) |
| (vii) control: cut at largest return | 76,800 | -0.01 [-0.35, +0.34] | -0.04 [-0.35, +0.28] | 10052 (230.1%) |
| (viii) control: return in the training buffer | 0 | +0.66 [+0.35, +0.88] | +0.83 [+0.61, +0.93] | 0 (0.0%) |
| random pick | 0 | 0 | 0 | 7419 (169.9%) |

Regret is the best real score minus the picked policy's score; lower is better.

Attribution family, four paired differences with Holm at 0.05 (against the final score):
- Verified minus plain: +0.06 [-0.15, +0.26], p 0.5990. Not shown.
- Verified minus random cut: +0.30 [+0.12, +0.48], p 0.0005. Rejected; the check beats a random cut.
- Verified minus largest-return cut: +0.25 [-0.05, +0.54]. Not shown.
- Verified minus own critic value: +0.04 [-0.44, +0.54]. Not shown.

Credit for the check needed the first two both rejected. It did not get it. The bar was a Spearman of 0.3; verified reached +0.24 and plain +0.18. The free control, the mean return already sitting in the training buffer, reached +0.66 (+0.83 against the last-11 score) and picked the best policy outright. An imagined judge costing 153,600 denoiser calls per policy lost to a number that costs nothing.

---

## (e) The paper

File paper/overleaf/main.tex, last changed 7 Dec 15:00. It has **not been compiled** (docs/TODO.md line 324).

**Title**: "Self-Verifying Diffusion World Models: Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL". Title and SAVER framing were kept unchanged after the read (docs/TODO.md line 324).

**Abstract as it reads now** (main.tex lines 70-90, LaTeX marks removed):

> Model-based reinforcement learning (RL) agents such as DIAMOND learn their policy inside a learned world model, so errors in the imagined trajectories become errors in what the agent learns. Existing remedies estimate the reliability of imagined rollouts with ensembles of extra trained models or with a trust signal learned through an extra loss. We ask whether a pixel diffusion world model can flag its own unreliable imagined steps without either. While the world model generates, a label-free check scores every imagined step, the most suspicious steps are flagged, and a repair either regenerates the flagged frame or skips the flagged step in the agent update; the world model's own training is unchanged. Among the checks we tried, the one with the largest drop in error on the kept steps is the gap between the imagined returns of two copies of the same world model: its current weights and an average of its own recent checkpoints, each scored by the agent's critic, at 2.0x the denoiser calls. On fresh windows of the same trained agents, the gap localises error: the steps kept after skipping the 31% with the largest gap carry 50.9% (Qbert), 28.5% (Krull) and 25.3% (Boxing) less critic-target error than under the averaged model, and 49.8% and 28.9% less than after an equal-size random skip (Qbert, Krull). Once skipped steps are charged for their lost targets, the skip is not shown to beat a random one on Qbert and on the second Krull block, although the best possible skip would cut this error by 18.4% (Qbert) to 35.0% (Boxing). In a pre-registered, blinded test on Qbert with 10, 10 and 7 runs, a score gain from the skip was not shown over the averaged model (+322.3 points, 95% interval [-2215.1, +2859.7]) or over a random skip of the same size (+1593.2 points, [-910.3, +4096.8]); gains above 65.5% and 93.8% of the DIAMOND mean are unlikely at the 95% level, and smaller gains are not excluded. Exploratory analyses suggest a cost of removing learning targets and find that the averaged model alone scored 38.0% above reproduced DIAMOND (not interleaved). Krull is still running.

**The five contributions** (main.tex lines 115-128):
1. A self-verification framework (check, flag, repair) that adds no network and no loss.
2. A label-free step-level check, the two-copy return gap dG.
3. Offline evidence on three games that dG localises critic-target error, with the charged result stated beside it.
4. A pre-registered, blinded Qbert test in which a score gain was not shown, at 2.0x compute.
5. Exploratory checks of why the offline reduction did not come with a shown score gain.

**Remaining \pending items**: 15 in main.tex. Grouped:
- Results not in yet: Krull read; four rule-chosen games; SAVER against random flags and 6-step DIAMOND; CrazyClimber and Assault reproductions (may not finish).
- Numbers to add: Qbert last-11 scores; human-normalised score, interquartile mean and learning curves; per-run tables; baselines table with the killed planning pilot.
- Literature: RAW-Dream and TARL with verified citations; full related-work pass; six named papers to cite; the objective-mismatch citation to verify or delete.
- Housekeeping: SAVER name decision; AI use statement; appendix with all skip rates, killed variants and amendment history.

**The two checks of the paper** (docs/TODO.md line 324):
- Fact check: about 250 values match their result files.
- Hostile review: weak reject, 2/5. Its points were applied as text fixes (commit 326ad0e).

The TODO section does not list the reviewer's reasons one by one (see open questions). The follow-up list it does give: LaTeX build in a job; page budget (three wide tables plus one figure in the offline section); related work; Qbert last-11 numbers; Boxing values that are still dashes because they have no RESULT file; add the papers read on 7 Dec to the literature file (docs/TODO.md line 328).

---

## (f) Current runs and dates

Snapshot from squeue at 22:36 on 7 Dec. Our GPU cap is 5 while the group member has jobs (docs/workers/shared_cap; docs/RUNS.md line 398).

| Job | State | What it holds |
|---|---|---|
| dmd_worker_r051935 (459686), 2 GPUs, gpu-33 | running | Krull labels 31 and 107 (docs/workers) |
| dmd_worker_1gl (462510), 1 GPU, gpu-58 | running | Krull label 32 |
| dmd_worker_2gr6 (450416), 2 GPUs | pending (Priority) | Krull label 100 and Qbert label 80; requeued after the gpu-63 freeze |
| a19c_Freeway, a19c_Frostbite | running (CPU) | 26-game analysis A19, two games at a time |
| 14 more a19c game jobs and a19c_score (462790) | pending (dependency) | rest of A19; the score job writes saver_atari/RESULT_a19_26games.md |

**Queued** (docs/queue.txt, 70 entries, in this order):
1. Krull labels 101-106, 108, 109, 33, 34, with Qbert 81-84 ("More imagination": plain DIAMOND with about 1.9x imagination) interleaved.
2. Four extra games (Amidar, BattleZone, Frostbite, KungFuMaster), labels 100-102 and 30-32 each: 24 runs.
3. Qbert SAVER regeneration follow-ups (labels 8, 16, 18, 19, 27, 28, 29) and rivals 50-54, 40-44, 90-94.
4. CrazyClimber and Assault reproductions, 5 runs each.

**Dates**:

| Item | Date | Source |
|---|---|---|
| 26-game analysis A19 | about 9 Dec, plus about 5 h slip | docs/TODO.md line 312; docs/RUNS.md line 417 |
| Decision on what is in hand | 10 Dec; later runs only add | docs/TODO.md line 329 |
| Full draft to Prof. Shen | 10 Dec | docs/plan_20261201/TIGHT_PLAN.md, 6 Dec section |
| Krull (5 runs per arm) and More imagination 80-84 | about 27 Dec on 5 GPUs; about 17 Dec on 11 | docs/drafts/prof_teams_20261207.md |
| Four extra games | on 5 GPUs only 10 of the 24 runs finish by 10 Jan; about 1 Jan on 11 GPUs | docs/drafts/prof_teams_20261207.md |
| Abstract / paper | 14 Jan / 22 Jan 2027 | CLAUDE.md |

Incidents on 7 Dec (docs/RUNS.md lines 412, 417, 418, 426, 427):
- **gpu-63 froze two workers.** Worker 459686 hung at 11:31 and again after a restart; about 3 h lost. Worker 450416 landed on the same node at 21:04 and froze; about 1.5 h lost. Both resumed from checkpoints. gpu-63 is now excluded for all pending workers.
- **CPU slot limit.** The CPU queue allows 3 running jobs per user. The 26 A19 jobs were cut to 2 at a time so the watch and the read keep a slot. Later the last-11 job took the third slot and the watch did not run from 12:42 to 14:19; one A19 job was held to free it.
- The judge job ran one GPU above the cap (6 against 5) for about 3 h, with Khaled's "You do it" (docs/RUNS.md line 424).

---

## (g) Honest scoreboard

Every RESULT file, once. "LPIPS" is frame distance to the true frame (0 = identical, lower is better). Dates are 2026. Files without a pass/fail line are marked "no line".

### DIAMOND reproduction (root folder)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT.md | 25 Oct | Does our Boxing match the paper? | reproduced by the pre-registered rule (no difference shown) |
| RESULT_qbert.md | 28 Oct | Qbert? | reproduced by the pre-registered rule (no difference shown) |
| RESULT_krull.md | 30 Oct | Krull? | reproduced by the pre-registered rule (no difference shown) |

### Frame-level SAVER, October (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_boxing.md | 25 Oct | Does check plus repair lower LPIPS on Boxing? | passed with the registered bootstrap (D, C1, C2); C1 at run level [-6.2, +0.6] not shown (8 Nov correction); selection against repair-all not shown |
| RESULT_boxing_select.md | 26 Oct | Repair by self-chosen checkpoint? | DEV shown; fresh block: E1, E3 shown, E2 not shown |
| RESULT_boxing_judge.md | 27 Oct | Older checkpoint as judge? | killed; H5 not shown |
| RESULT_boxing_soup.md | 27 Oct | Averaged model; SAVER on top of it? | averaging against DIAMOND shown; against the registered comparator SEL30 (-1.41%) not shown; SAVER on top (H7) not shown |
| RESULT_qbert.md | 28 Oct | Same tests on Qbert, frozen settings | repair against DIAMOND passed with the registered bootstrap; at run level [-45.2, +6.6] not shown (8 Nov correction); H7 not shown |
| RESULT_krull.md | 30 Oct | Same on Krull | repair against DIAMOND shown (small) |
| RESULT_boxing_steps.md | 29 Oct | More denoising steps on flagged windows? | killed |

### Reward-level checks and repairs, early November (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_a9.md | 4 Nov | Motion-normalised check; frame repair | not shown; killed |
| RESULT_a10.md | 5 Nov | Does reward-head entropy find reward error? Does repair lower it? | check shown on Qbert and Krull; repair not shown |
| RESULT_a11.md | 5 Nov | Adjusted reward read-out | not shown |
| RESULT_a12.md | 5 Nov | Cut the return at flagged steps | killed |
| RESULT_a13_offline.md | 7 Nov | Frame repair against random repair, three games | no line; on the averaged base not shown |
| RESULT_a14_krull.md | 7 Nov | Why is the check weak on Krull? | no line |
| RESULT_a15.md | 8 Nov | Three new repairs | killed |
| RESULT_sf2.md | 8 Nov | Is there room for any per-window picker? | kill rule not fired (room exists) |
| RESULT_g1.md | 9 Nov | G1: SAVER regeneration raises Qbert score? | not shown: +535.2 [-285.4, +1355.8] |

### The dG step check, offline (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_a16.md | 9 Nov | Does dG find the bad step (kept-step error)? | shown, DEV and fresh Qbert |
| RESULT_a16n.md | 16 Nov | Does the live form of dG still do it? | shown (on spec) |
| RESULT_a16k.md | 20 Nov | Same frozen mask on Krull | shown and replicated |
| RESULT_cheapflags.md | 6 Dec | Do cheap 1.0x flags match dG? | no line |
| RESULT_a18_audit.md | 6 Dec | Audit: ranking, lost-data charge, rivals | no line; charged dG on Qbert worse than no mask |
| RESULT_r6_equivalence.md | 7 Dec | Do the arm code trees train like the official code with arms off? | shown (bit-for-bit) |

### Agent test and 7 Dec (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_ideap_smoke.md | 1 Dec | Play-time planning with the check | killed |
| RESULT_a4.md | 7 Dec | G5, G6: dG skip raises Qbert score? | **not shown, not shown** |
| RESULT_a4_explain.md | 7 Dec | E1-E4 | no line; E1 interval above 0 |
| RESULT_a20_ceiling.md | 7 Dec | Are skip masks capped on Qbert? | cap not supported |
| RESULT_a21_diamondbase.md | 7 Dec | Skip on the plain-DIAMOND base | not shown |
| RESULT_a4_last11.md | 7 Dec | Last-11 re-score | no line; gate analogues include 0 |
| RESULT_a22_inference.md | 7 Dec | Calibration, ensemble, abstention | killed (all three) |
| RESULT_a424_ceiling.md | 7 Dec | Ceiling of checkpoint selection | kill line not fired |
| RESULT_a423_judge.md | 7 Dec | World model as judge | killed (direction dropped) |

### What is established

- DIAMOND reproduces on Boxing, Qbert and Krull by a rule fixed in advance (RESULT.md, RESULT_qbert.md, RESULT_krull.md).
- The dG gap **localises** imagined error. On kept steps: -50.9% [-66.3, -37.2] on fresh Qbert, -28.5% [-36.9, -20.6] on Krull K2, -25.3% [-54.6, -11.5] on fresh Boxing (saver_atari/RESULT_a16.md, RESULT_a16k.md).
- Reward-head entropy finds windows with reward error on fresh data: AUROC 0.951 on Qbert, 0.719 on Krull (saver_atari/RESULT_a10.md). Inside event windows only it is weaker: 0.904 on Qbert, 0.577 on Krull (saver_atari/RESULT_a14_krull.md, plain-DIAMOND base). Parts 1 and 2 quote 0.917 / 0.606 from RESULT_a10.md's own post-hoc section; both files stand, they score different bases.
- Averaging recent checkpoints lowers frame error against plain DIAMOND at 1.0x compute (saver_atari/RESULT_boxing_soup.md, RESULT_qbert.md).
- The arm code equals the official code when the arms are off (saver_atari/RESULT_r6_equivalence.md).

### What is not shown

- Any agent-score gain from the dG skip: G5 and G6 (saver_atari/RESULT_a4.md).
- Any agent-score gain from SAVER regeneration: G1 (saver_atari/RESULT_g1.md).
- That the dG skip helps once lost targets are charged, on Qbert (RESULT_a20_ceiling.md, RESULT_a21_diamondbase.md).
- That check plus repair adds anything on top of the averaged model (H7: not shown on Boxing and Qbert, worse on Krull, +1.6% [+0.8, +2.9]).
- Any inference-time use of the check: planning, calibration, ensemble, abstention, judge.
- Exploratory only, not established: the averaged model alone scoring +38.0% over DIAMOND (E1, runs not interleaved), and dG mask over DIAMOND on the last-11 score.

### What is still running

- Krull K5/K6 (replication of G5/G6), 5 runs per arm. Under O5 it is a second estimate and cannot support a claim alone (PLAN_AGENT.md A4.21.3).
- More imagination 80-84 (gate G7, the equal-compute control).
- 26-game analysis A19.
- Queued, not started: four extra games, regeneration follow-ups, rivals, CrazyClimber and Assault.

---

## (h) Lessons, stated plainly

### Measurement

1. **The kept-step metric rewards a skip for finding error, not for helping.** It drops skipped steps from the error and charges nothing for the lost targets. The headline -50.9% on Qbert became +10.4% (worse than no mask) once skipped steps were charged (saver_atari/RESULT_a20_ceiling.md). This check was listed in our own audit on 27 Nov, sat nine days, and took six CPU-minutes (memory: cheap-audit-items-48h).
2. **The "oracle" was not the optimum.** The top-error mask is not the best mask under the charged metric, so "oracle -0.6%" wrongly suggested a cap. The right ceiling is -18.4% (saver_atari/PLAN.md A20).
3. **Final score is one epoch.** One run fell from about 4400 to 587 in its last epoch. A mean over the last 11 checkpoints is now a pre-registered secondary for Krull and the new games (PLAN_AGENT.md A4.22).
4. **The 55% learning-signal claim had no baseline.** Most of it is explained by the mask picking reward events (saver_atari/RESULT_a20_ceiling.md).

### Design

1. **The power plan assumed the wrong spread.** It assumed an SD of 376-660 points, so a 13-22% gain would be detectable (PLAN_AGENT.md A4.11.4). The dG arm's SD was 3400.0 (saver_atari/RESULT_a4.md). The G5 interval came out about 2537 points wide on each side, 58% of the DIAMOND mean (my arithmetic from the G5 interval), so a 13-22% gain could not have been seen.
2. **The mask was built on the averaged model, against the plan.** The plan said the base stays DIAMOND (MASTER_PLAN.md line 99); A4.1 made the agent imagine with the averaged model. The intended design was first tested, offline, on the day of the read (saver_atari/PLAN.md A21).
3. **Compute was stated, not matched.** dG mask 2.0x against 1.0x controls. The equal-compute control (labels 80-84) is still running.
4. **The DIAMOND baseline was not interleaved** with the A4 arms, which weakens E1 (saver_atari/RESULT_a4_explain.md).
5. **The simplest rival was asked late.** "Does the largest imagined return do as well?" came from Khaled's friend on 6 Dec, not from us at design time (memory: cheap-audit-items-48h).

### Process

1. **Sibling ideas were built without a ceiling check.** Repairs A5 to A15 failed one after another while the data that disproved them was already on disk (memory: ceiling-card-before-ideas; docs/ROOT_CAUSE_IDEAS_20261108.md). Since 8 Nov every idea needs a six-line ceiling card first.
2. **Drift away from inference time.** The project name says self-verifying, but by 6 Nov the plan itself said "do not claim the method is test-time" (MASTER_PLAN.md section 2). All agent tests used the check during training. Inference-time uses were tested only on 1 Dec (planning) and 7 Dec, and none survived.
3. **Drift in framing.** After the read, new paper framings were proposed for the fourth time. Rule now: a failed gate never reopens the title, thesis or method (memory: stay-on-self-verification).
4. **Norm questions answered from memory.** "Are 2 games enough?" got a comfortable answer; research later found no accepted world-model paper resting on 2 Atari games (memory: research-norm-questions, publication-audit-from-start).
5. **Dates were not redone after changes.** The second game slipped past the deadline plan unnoticed (memory: recheck-timeline-after-changes). The writing planned for 1-6 Dec did not start (TIGHT_PLAN.md, 4 Dec correction).

One earlier cost lesson also stands: an arm was once specified at 3.8x compute and waved through (memory: cost-check-before-building).

---

## Open questions I could not source

1. **The hostile review's reasons.** docs/TODO.md "7 Dec afternoon" records only "weak reject, 2/5" and that fixes were applied (commit 326ad0e). The reasons are not written there, and I found no review file under docs/ or paper/.
2. **Label 103's range before the collapse.** PLAN_AGENT.md A4.22 says 4350-4900 at epochs 900-990. The forensic log shows 4394-4606 for the 10-epoch evaluations (logs/forensic_a4_463535.out). The amendment may use every evaluation, which the log does not print.
3. **Stale dates in main.tex.** Its \pending notes say "Krull read about 18 Dec" and "four games about 30 Dec". The 5-GPU estimate is about 27 Dec and "10 of 24 runs by 10 Jan" (docs/drafts/prof_teams_20261207.md). I found no simulation output for the 5-GPU case in docs/RUNS.md, only the draft message.
4. **Which arm each Krull label belongs to** is taken from the Qbert scheme in A4.1 (100s dG mask, 30s Averaged, 105-109 Random mask). I did not open the Krull amendment (A4.10) to confirm it.
5. **The 8 Dec message to Prof. Shen**: the draft exists (docs/drafts/prof_teams_20261207.md) and was written before the read. Whether it was sent, and in what form, is not recorded in the files I read.
