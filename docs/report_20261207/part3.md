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

On Qbert fresh the gap absG minus d_G is +12.6 points [-0.1, +28.7]: not shown. On Boxing and Krull absG makes the error worse. Only d_G helps on all three games (RESULT_cheapflags.md).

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
