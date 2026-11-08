# Process audit: how repair ideas were generated and screened (read-only, 8 Nov 2026)

Root folder P = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019. Memory M = ~/claude-khaled/projects/-home-zhiqiang-shen/memory.
No logs/dmd_qbertsaver_* or wandb opened. No agent score read. Every number below is quoted with its file.

## Verdict (one paragraph)
The ideas did not fail one at a time by bad luck. The process made failure predictable. Since 27 Oct the bar has been WE (the
averaged model used on every frame, 1.0x compute). The rules only allowed ideas shaped as "plain model + flag a share of frames +
repair them". Data already in the project (A6/A7, A8, A9, A13) showed that shape cannot beat WE: a repair applied to 30% of frames
cannot beat a repair at least as good applied to 100% of frames, unless the repair hurts the unflagged frames. WE helps everywhere.
None of the ~20 repair ideas had a written prediction, an oracle ceiling, or a power check against that bar before running. Each one
was screened against WE with a 1-point bar on a noisy metric. Of ~20 ideas, the only lasting win (WE) is the one idea outside the
thesis, and the thesis rules (7 Oct, 18 Oct, 4 Nov) ban adopting it as the method.

## Idea inventory: input, comparator, outcome

| Amendment | Where the idea came from (the "Why") | Diagnosis before proposing | Compared against | Outcome (file) |
|---|---|---|---|---|
| A1 | Smoke test: other runs' models predict much worse (LPIPS 0.052 vs 0.022) | yes, smoke data | A, RND | primary changed to own checkpoints (PLAN.md A1) |
| A2 | Fairness: 6-step baseline, Hansen & Wang detectors | n/a (baselines) | A6, seedvar, snapdis | pass (TODO) |
| A3 SEL | CPU analysis of boxing_v2 by 3 brainstorm agents; oracle best-of-3 -30.5%, best-of-2-noises -6.6% (PLAN.md A3) | **yes: oracle ceiling + error correlations** (the only true pre-diagnosis) | A, SNAP (current best), random | DEV pass; fresh E2 vs old repair FAIL -0.9% [-3.5,+1.9] (RESULT_boxing_select.md) |
| A5 I2/I5 | 15-agent debate wf_18b99f99-66b, 6 role experts, majority vote 4/6 (debate_repair_20261026.json) | yes, partly: within-window Spearman 0.12; I5's own entry predicts fresh -1.6 to -2.9% vs SNAP and "power ... about 26%" | SEL-M1, SNAP (current best) | I2 killed on DEV; I5 H5 -2.10% [-5.46,+0.99] FAIL (RESULT_boxing_judge.md) - exactly the predicted under-powered outcome; it was run anyway |
| A6 W/AG/GRD/local | Same debate slate (I1, I3, I7, I8) | partial (debate evidence) | SEL30 (current best), soup vs A | **WE advanced** (only lasting win); others not (RUNS.md 27 Oct 04:04) |
| A7 SAVER-on-WE | "If WE improves... SAVER should run on WE" (PLAN.md A7) | DEV pick only | WEALL (best) | H7 FAIL on 3 games: Boxing -1.72% [-4.54,+0.76], Qbert -0.2%, Krull +1.64% (MASTER_PLAN S1) |
| A8 more steps | User decision 29 Oct after H7; disclosed DEV look: 6 vs 3 steps -1.2% on flagged, +3.5% unflagged, +1.1% everywhere (PLAN.md A8) | a DEV look, but **no arithmetic against the bar** | WEALL (best) | killed, +1.21% (RESULT_boxing_steps.md) |
| A9 motion-norm + frame repair | Hansen & Wang paper (divide by motion); Heist compounding anecdote 85%/6% (PLAN.md A9) | none on Atari data | WEALL (best) | both failed/killed (RESULT_a9.md) |
| A10 reward target | Events, Not Pixels paper (LITERATURE_20261104.md) | none; error decomposition (event share 63%/83%) done **after**, in post-hoc job 371620 (RESULT_a10.md) | WEALL + RND (best) | check pass, repair +2.4% vs WE fail |
| A11 expected reward | Code reading: DIAMOND samples the reward (world_model_env.py:109) (PLAN.md A11) | **none**; RESULT_a11.md: "Sampling is not the problem... My stated reason for A11 was wrong" | S on base A (**weak baseline**) | fail |
| A12 cut return | Two-strikes switch, inference that the head is not at fault (PLAN.md A12) | none | S on base A (**weak**) | killed +3.1% |
| A13 (report) | MASTER_PLAN S12, agent's unit | report only | A, RND | WE best at 1.0x; WE_FL10 vs WE +5.1% Qbert (RESULT_a13_offline.md) |
| A15 SC3/BZ3/HWE | A13 result: "A repair that uses a check is worth an agent run only if it beats WE" (PLAN.md A15) | **none**; no ceiling, no power, no odds | WE (best), CI upper bound <= -1.0% | killed: +33.0%, +30.7%, +11.8% vs WE (RESULT_a15.md) |

Count: about 20 repair variants (SEL, I2, I5, W3/W11 as repair, AG05, AG10, GRD, local M1, A7 pools, SV6, SV10, FR10, FR30, SNAPALL-for-reward,
M30, SH30, CUT10, CUT30, SC3, BZ3, HWE). Zero beat the current best on fresh data. The one idea that held up, WE, is not a check-based repair.

## Q1. Inputs each idea was built from
Three sources only:
1. The previous failure's "Why" (A7 from A6, A8 from A7, A9 from A8, A11 from A10, A12 from A11, A15 from A13). Each new idea changes one
   part of check/flag/repair and keeps the rest.
2. One paper per idea, read the same day (A9 = Hansen & Wang; A10 = Events, Not Pixels, found 4 Nov, A10 filed 4 Nov).
3. LLM panels: A3 "3 brainstorm agents", A5/A6 the 15-agent debate.
What was never an input: a measured decomposition of where WE's gain comes from (which frames, which runs), a ceiling for flag-based
repair against WE, or any link from the offline metric to agent score.

## Q2. Diagnosis before proposing
- Done once, well: A3 (oracle best-of-3 -30.5%, best-of-2-noises -6.6%, correlation 0.72 vs 0.93; PLAN.md A3). The debate (A5) also
  computed a power figure and a fresh-data prediction.
- Not done for A8-A15. The decomposition in A10 (event steps 19.4% of steps, 63.2% of error on Qbert; flagged 30% hold 77.6% of E;
  RESULT_a10.md) came from a post-hoc job after the repair had failed, and was never turned into a ceiling for the next idea.
- A11 was built on a premise (sampling hurts) that was testable on existing arrays and was wrong (RESULT_a11.md).
- Speed: A10 job 01:04-01:56, A11 job 02:25-03:01, A12 job 03:13-03:25, all 5 Nov (RESULT_a10/a11/a12.md). Three amendments in about
  2.5 hours: 12 minutes from A11's result to A12's job. A15 was filed 02:56, re-filed 03:02, run 03:45-04:52 8 Nov (RUNS.md lines 154-160).
- Predictable from data already on disk:
  - SC3/BZ3 (new noise, same model): A3 already showed best-of-2-noises oracle only -6.6% and fresh-noise rollouts correlate 0.93 with A;
    the debate (I1 evidence) found fresh-noise distance 0.00183 vs checkpoint distance 0.0055; A3 medoid -2.3% "worse than SEL"; A5 picker
    Spearman 0.12; A6 per-frame greedy GRD -2.26 (did not advance). A15.1 then removed the denoiser averaging, which A13 had just identified
    as FL10's source of gain. RESULT_a15.md reading 1 states this after the fact.
  - HWE (h flags, WE repair on 10 of 32, base A): it can at best approach WE applied everywhere. A13: WE_RND10 vs WE = 0.510 vs 0.508 Qbert
    E, so WE is good on frames regardless of flags; RND10_WE 0.609 (A15) shows partial WE keeps most of A's error. A 1-point win over WE
    was out of reach by construction.
  - A8: its own disclosed DEV look gave -1.2% on flagged windows only; even if flagged windows held half the LPIPS mass that is about
    -0.6% overall, below the 1.0-point bar, and it was against base 1000, not WE. Killed at +1.21%.
  - A9 FR and A10 SNAPALL used the 3-checkpoint average as repair on base WE; A7/H7 had already shown repair on top of WE adds nothing.

## Q3. Comparator
- Strong comparator (current best) used: A3 (SNAP), A5 (SEL-M1, SNAP), A6 (SEL30), A7-A10 (WEALL), A15 (WE). Good practice.
- Weak comparator: A11 and A12 compared against S, plain DIAMOND base A, not WE, although WE was by then the best arm
  (A12: WE vs A -18.1% on S, RESULT_a12.md). So two of the "three failed reward repairs" never faced the real bar.
- Mismatch with the deciding test: the agent gates G1-G3 compare SAVER to DIAMOND 3 steps, 6 steps and random flags
  (PLAN_AGENT.md A3, MASTER_PLAN S4 Decision rules); WE enters only as G4, an estimate. So the offline screen kills ideas against WE,
  while the agent test does not require beating WE. The two filters disagree about what success is.
- A6's soup was reported as "Holm pass" against A, not its registered primary SEL30 (correction 8 Nov, RESULT_boxing_soup.md):
  even the one win was graded on the weak comparator first.

## Q4. Anchoring on check-then-regenerate
Yes. Every amendment A3-A15 says "SAVER stays check, flag, repair" (PLAN.md A9, A10, A11, A12, A15 "Why" lines). After H7 failed on
3 games (check+repair adds nothing on WE), the project ran five more variants of check+partial repair (A8, A9, A10, A13, A15).
Two-strikes was applied to sub-lines (A10->A11->A12, "reward repair dropped") but never to the top-level hypothesis
"flag a subset and repair beats the best uniform model", which has failed at least 5 times against WE (H7 x3 games, A8, A9.2, A10.2,
A13 WE_FL10, A15 x3). memory keep-generating-ideas (8 Nov) re-locks it: "The framework (check, flag, repair) stays, but how the repair
works may change."
The data point at a different reading the process never tested: the gain is a property of the model weights (iterate noise, no EMA in
DIAMOND, RESULT_boxing_soup.md reading), not of where you spend compute. The check finds bad frames (h event AUROC 0.907, RESULT_a15.md),
but the repairs on offer are not better than WE on those frames.

## Q5. Predicted odds and calibration
- No per-idea odds were written for A3-A15 (grep for odds/predicted/chance in saver_atari/*.md, docs/*.md: none for repair ideas).
- The only written odds are for the agent gates: "G1 about 45%; all three about 15%" (MASTER_PLAN Section 1, judgment, no data).
- The one quantitative prediction (debate I5: fresh -1.6 to -2.9% vs SNAP, power about 26%) was accurate: H5 came in at -2.10%,
  interval including 0. The prediction said "this will not pass"; the test ran anyway. So calibration is not the problem; acting on
  the prediction is.
- Base rate never written down: about 0 of 20 repair variants beat the current best on fresh data. A next idea of the same shape
  should have carried prior odds of a few percent.

## Q6. Rules that narrowed the space
1. Thesis lock. memory stay-on-self-verification (7 Oct, 18 Oct): do not pivot to "known tricks (weight averaging...)". User decision
   4 Nov (PLAN.md A9): framework stays check, flag, repair. MASTER_PLAN Section 2: "the averaged model is a baseline, not the base";
   Section 6 Fallback B: "Khaled refused this framework change before, so I do not assume it". Effect: the strongest finding is
   the bar to beat but cannot be part of the method. Ideas are forced to beat WE using a weaker-than-WE base.
2. Cost cap 1.94x (memory cost-check-before-building, 8 Nov). Correct as a fairness rule, but in A15.1 it was met by removing the
   3-denoiser average from SC3/BZ3, which turned them into same-model redraws that A3 data had already shown weak. The cap was
   applied to cost, never to the question "what does the idea lose by being made cheaper?".
3. DEV thresholds. A15 needs the 95% upper bound of change vs WE <= -1.0% (PLAN.md A15). Typical Qbert interval width is
   about 25-28 points (WE vs A -24.0% [-36.9, -10.2]; HWE vs RND10_WE -12.8% [-27.2, +1.3], RESULT_a15.md), with run 4 driving much of
   the effect (RESULT_a10.md, RESULT_qbert.md). So only a true gain of roughly 12-15% over WE could pass. No power figure was written
   for A15. A screen this strict can only kill.
4. Proxy drift with no validation. Metric moved LPIPS (A1-A9) -> discounted reward error (A10, A11) -> lambda-return error (A12-A15).
   Every amendment says "A lower E is not a better agent" (PLAN.md A11, A12, A15); no step ever checked whether any offline metric
   predicts agent score. Ideas are killed or advanced on a metric not known to matter.
5. Contradictory idea rules. memory target-top-conference (4 Nov): "No new repair ideas until the agent test reads out." A10-A12 ran
   on 5 Nov anyway. memory keep-generating-ideas (8 Nov): screen new ideas every week. Weekly cadence + "keep experiments running"
   rewards fast ideas over diagnosed ones.
6. Two-strikes at the wrong level: used to hop between sibling variants in hours, never to stop the parent hypothesis.

## Root causes, ranked
1. The comparator (WE) and the allowed idea shape (base A + flag + partial repair) are in structural conflict; the thesis lock keeps
   the conflict in place. Expected outcome of any idea of that shape: lose to WE.
2. No pre-mortem: no oracle ceiling, no power check, no written odds before filing (A3 is the exception, and A3's idea was the one
   that at least passed DEV).
3. Ideas built from "last failure + one paper + LLM panel", at hours-long cadence, not from a decomposition of where error and gain sit.
4. Offline metric never validated against agent score; offline screen and agent gate use different comparators.
5. Two-strikes and the weekly-ideas rule push iteration speed; neither forces a stop on the parent hypothesis.

## Fix (process, not results)
1. Before any new amendment: a written ceiling. Compute, on existing arrays (CPU, no new rollouts), the best possible score of the
   idea's shape against the bar: e.g. oracle flags (true worst 10 of 32 by E) + the proposed repair vs WE. If the oracle does not beat
   WE by the bar, the idea is not filed.
2. Write prior odds and the minimum detectable effect (from the bootstrap width of the last block) in each amendment. If the idea's
   oracle gain is below the detectable effect, do not run it.
3. Lift the shape constraint one level: allow "check on top of the best model" as the method (WE as base, as in A7) and test checks
   that change what the model trains on or where imagination stops, not only frame swaps. This needs Khaled's and Prof. Shen's OK,
   because it touches the 7 Oct / 4 Nov framework decisions.
4. Validate the proxy once: correlate offline E (base A, WE, FL10) with agent score when the 30 Qbert runs and labels 30-34 report
   (gate_qbert.py time). Until then, offline screens are labelled "proxy only".
5. Two-strikes applies to the parent hypothesis too: "subset repair beats WE" has failed 5+ times; park it in TODO with that reason.
