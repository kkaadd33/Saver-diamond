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
- 18 Sep, reserved test, 392 windows: E+U 8.967% original, 3.763% with the action checker, 6.805% with the image verifier added. LPIPS 0.004723 / 0.004415 / 0.004765 (SV/CURRENT_STATUS.md). The image verifier did not help.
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
