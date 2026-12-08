# Part 2: SAVER as first designed, its offline tests, and the first agent gate (5 Nov to 15 Nov 2026)

Written 7 Dec 2026 from the project files only. Every number is followed by its source file. Paths are relative to the project folder. Short keys: PL = saver_atari/PLAN.md, PA = saver_atari/PLAN_AGENT.md, MP = docs/plan_20261106/MASTER_PLAN.md, RC = docs/ROOT_CAUSE_IDEAS_20261108.md, CC = docs/ceiling_cards_20261108.md, R = docs/RUNS.md, LIT = docs/LITERATURE_20261104.md. "Not shown" means the 95% interval includes 0. It never means "no effect".

**Summary of the period.** The check works offline. The repair does not beat a plain weight average of checkpoints. The first agent gate (G1) was not shown. On 9 Nov the project moved from "regenerate flagged frames" to "skip flagged steps in the loss" (dG mask, Part 3).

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
