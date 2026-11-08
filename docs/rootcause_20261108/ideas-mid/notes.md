# Root-cause notes, ideas A9-A12 (+ WE soup as the comparator that worked). Read-only reconstruction, 8 Nov 2026.

Paths: W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
       O = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out
(The task named khaled_backup/.../saver_atari/a10_reports/; it does not exist there. The A10 reports are in W/a10_reports/.)

Timeline (file mtimes, docs/RUNS.md lines 124-127):
- 30 Oct 03:24 Krull eval reports exist (M1 AUROC 0.536). 4 Nov: A9 job 368653, reports 14:49.
- 5 Nov 01:04-01:56 A10 job 369282; a10_reports written 02:00 (incl. post-hoc job 371620).
- 5 Nov 02:25-03:01 A11 job 371793 (smoke crash 371642 before). RESULT_a11.md 03:02.
- 5 Nov 03:13-03:25 A12 job 371968, i.e. A12 was written and submitted within ~12 min of the A11 result.
So A10 -> A11 -> A12 is three amendments in about 1.5 hours at night, each written right after the previous result.

---------------------------------------------------------------------------------------------------------------
## A9.1 Motion-normalised check (zn = z / max(motion, run median))
- Why proposed (PLAN.md A9): A8 killed; Hansen & Wang (arXiv 2606.27326) divide flow instability by scene motion
  (lit notes: AUROC 0.752 raw -> 0.868 normalized, latent Dreamer 4, 8 substeps). LITERATURE_20261104.md: "Might explain
  Krull 0.54 (hypothesis)".
- Had to beat: raw M1 AUROC, gain lower bound > 0 on Boxing DEV AND Krull.
- Outcome (RESULT_a9.md, a9_reports/*.json): Boxing H15 A 0.816 -> 0.826 gain +0.010 [+0.003,+0.017]; WE 0.781 -> 0.797.
  Krull A 0.536 -> 0.525 gain -0.011 [-0.024,+0.001]; WE 0.563 -> 0.556. FAILED (Krull). Krull stays near chance.
- Why: normalisation is a per-frame monotone rescale of the same signal; it cannot add information where M1 has none.
  In Atari, error concentrates at reward events (Events, Not Pixels), which are high-motion frames, so dividing by motion
  suppresses exactly those frames. Later A10 Krull fresh confirms motion itself is MORE predictive than z (m 0.644 vs
  z 0.586, O/krull_a10fresh/report_a10.json), so dividing z by m is the wrong direction on Krull.
- Predictable before? Mostly. Before A9: Krull M1 0.536 [0.494,0.576] while cheaper-to-explain detectors were better:
  seedvar 0.613, snapdis 0.654 (RESULT_krull.md, reports since 30 Oct). Hansen & Wang's gain was latent space, 8 substeps,
  not pixel DIAMOND with 3 steps. Events, Not Pixels (read 4 Nov, same day) already said errors sit at events. The
  stronger move was to use a different signal, not rescale a blind one.

## A9.2 Frame-level repair FR10/FR30 (on base WE, regenerate a frame with avg of own 960/980/1000 when z > tau)
- Why proposed: "compounding" argument imported from the OLD Heist project (correct at onset 85% from real context vs 6%
  from own), so repair a bad frame before it becomes context.
- Had to beat: WEALL (soup everywhere) by >= 1.0 point LPIPS on Boxing DEV; random-frame control RR.
- Outcome (O/boxing_a9dev/report_a9.json): LPIPS A 0.02606, WE 0.02456, FR10 0.02486, FR30 0.02530, RR10 0.02475,
  RR30 0.02477. FR10 vs WE +1.2% [-1.2,+3.9]; vs random +0.5% [-2.5,+3.9]. KILLED. H30 (reported): FR10 vs WE -0.3%
  [-3.9,+3.2]. Note FR30 is worse than random RR30: the check sends repair to frames where the repair hurts.
- Why: the repair source (per-step average of 960/980/1000 = SNAP) is on average WORSE than WE, so swapping WE frames for
  SNAP frames cannot win unless SNAP is specifically better on flagged frames, and nothing showed that.
- Predictable before? Yes, strongly. (1) A6 already tested per-frame greedy repair GRDSV on Boxing DEV: -2.3% vs A, against
  WEALL -5.7% (O/boxing_v5/report_a6.json vs_A); it did not advance. (2) A6: SNAP30 -3.1% vs A vs WEALL -5.7% (same file).
  (3) A7 H7 "repair on top of WE adds nothing" failed in 3 games before A9: Boxing -1.7% p 0.08, Qbert -0.2% p 0.57,
  Krull +1.6% [+0.8,+2.9] worse in all 5 runs (RESULT_boxing_soup.md, RESULT_qbert.md, RESULT_krull.md).
  (4) A8: flagged windows are where extra compute hurts least, still worse than nothing (RESULT_boxing_steps.md: WE10
  vs WE flagged +2.29%, unflagged +9.34%). The Heist 85/6% number is from another model and domain.

## A9.3 Horizon H30 / moving pixels: reported only, no decision (boxing_a9long FR10 vs WE -0.3% [-3.9,+3.2]).

---------------------------------------------------------------------------------------------------------------
## A10.1 Check aimed at imagined reward error: h = entropy of the reward head (also d, z, motion control)
- Why proposed (PLAN.md A10): A9 failed; Events, Not Pixels (arXiv 2610.29435): worst-LPIPS patches fix 15% of
  imagined-return error vs event patches 70% (median, oracle real frames). Retarget label from LPIPS to reward error E.
- Had to beat: AUROC lower bound > 0.5 and >= 0.02 over motion m (DEV Qbert); fresh Qbert + Krull, Holm.
- Outcome (RESULT_a10.md, a10_reports/): DEV pick h, AUROC 0.937 [0.907,0.965], +0.331 over motion. Fresh base WE:
  Qbert 0.951 [0.930,0.971], Krull 0.719 [0.691,0.745]; h - motion +0.310 / +0.075 [0.026,0.124]. PASSED both games.
  Post-hoc (job 371620, a10_posthoc.json, not pre-registered): event-window-only AUROC h 0.917 / 0.606 (Krull weak);
  no-event windows are partly tautological (imagined-reward magnitude alone gets 0.9999 / 0.9991); h also tracks the head's
  own weakness on real frames (0.896 / 0.757).
- Why it "worked": h is computed by the same head that produces the error, and E = |imagined - true| reward; where no
  reward happens, any imagined reward is error, and h is high exactly where the head imagines a non-zero reward with
  doubt. Real but partly built-in. Krull's honest event-window number (0.606) is close to M1 (0.586).
- Predictable before? The direction yes (the paper said error is at events; reward head uncertainty is a known idea).
  This is the one success in the slice, but it is a detection diagnostic, not an agent-score gain.

## A10.2 Repair: SV = WE with top-30% h windows replaced by SNAPALL (avg own 960/980/1000)
- Why proposed: same SAVER template (check, flag, repair) with the old repair source.
- Had to beat: WEALL by >= 1.0 point of total E and RND (0.7 E_WE + 0.3 E_SNAPALL) by >= 2.0 points (DEV Qbert).
- Outcome (O/qbert_a10dev/report_a10.json): SV_vs_WE h +2.4%, SV_vs_RND +0.9% -> did not advance. Mean E DEV: A 0.355,
  WE 0.221, SNAPALL 0.232, A6 0.329, real-frames floor 0.045. SNAPALL vs WE +5.1% [-5.7,+19.0].
  Fresh (reported): Qbert mean E A 0.378, WE 0.175, SNAPALL 0.192, A6 0.320, real 0.055; SNAPALL vs WE +9.8% [-9.7,+44.9].
  Krull A 1.075, WE 1.007, SNAPALL 1.003, A6 1.084, real 0.205; SNAPALL vs WE -0.4% [-3.7,+3.0].
  Exploratory side note: on Krull fresh SV(h) vs WE -1.4% and vs RND -1.3% (point values only, no interval,
  O/krull_a10fresh/report_a10.json). Decision was Qbert-DEV only, correctly.
- Why: same as A9.2. The repair source holds no information WE lacks; WE is a weight soup of 950..1000, SNAPALL an output
  average of 3 of those checkpoints. Also 2x sampler compute (A6 arm) is worse than WE (fresh Qbert 0.320 vs 0.175).
- Predictable before? Yes. Every prior on-top-of-WE repair from own checkpoints had failed (A7 H7 in 3 games, A9.2 FR10).
  RESULT_a10.md 8 Nov correction narrows the claim: repair-all beats A but not WE.

---------------------------------------------------------------------------------------------------------------
## A11 Repair the reward read-out (M30: expected reward on flagged steps; SH30: shrink by c = 1 - h/ln3)
- Why proposed (PLAN.md A11): "DIAMOND's imagination SAMPLES the reward (world_model_env.py line 109,
  Categorical(logits_rew).sample()). When the head is unsure, the agent is handed a coin flip."
- Had to beat: S (sampled) by >= 1.0% total E and RND by >= 2.0% on DEV; fresh Qbert + Krull, Holm.
- Outcome (RESULT_a11.md, O/qbert_a11dev, a11_reports/): DEV pick SH30 -2.9% vs S [-4.7,+1.1], -2.0% vs RND [-3.3,+0.8]
  -> advanced on point values. Fresh: H11a Qbert -1.6% [-3.2,+2.2] p 0.146, Krull +0.7% [-0.2,+1.8] p 0.930; H11b Qbert
  -1.4% [-2.5,+1.7], Krull +0.5% [-0.2,+1.4]. FAILED both games. Expected-everywhere MALL vs S: Qbert +0.6% [-0.8,+2.2],
  Krull +0.2% [-0.4,+1.0]. M30 = MALL to 6 digits. RESULT_a11.md: "My stated reason for A11 was wrong."
  DEV pass then fresh fail = regression to the mean of a DEV point estimate with interval spanning 0.
- Why: the error is in the expected reward itself (the rollout frames are wrong), not in the sampling noise; on unflagged
  steps sampled = expected; on flagged steps switching sampled -> expected only removes variance around a wrong mean.
- Predictable before? Yes, from A10's OWN measurement. eval_a10.py line 51 defines imagined r = mean_reward = p(+1)-p(-1),
  i.e. A10's E was already the EXPECTED-reward error: Qbert fresh A 0.378 vs real-frames floor 0.055, Krull 1.075 vs 0.205
  (O/qbert_a10fresh, O/krull_a10fresh). A10 post-hoc (written 02:00, before A11 ran 02:25): inside h-flagged windows E 0.447
  / 1.622 vs 0.135 / 0.353 on real frames, "most of that error comes from the rollout". A11's premise was contradicted
  by data on disk 25 min before it ran. A cheap CPU check of "how much of E is sampling variance" would have killed it.

## A12 Stop trusting flagged steps: cut the imagined lambda-return at the first flagged step, G_k = V_k (critic)
- Why proposed (PLAN.md A12): two-strikes rule fired on reward repairs; "head has a tenth to a sixth of the error on real
  frames, so the fault is in what the rollout draws"; if it can't be fixed cheaply, stop believing it and bootstrap.
- Had to beat: S (plain lambda-return, sampled rewards) by >= 1.0% and shuffled-cut RND by >= 2.0% (DEV Qbert).
- Outcome (RESULT_a12.md, O/qbert_a12dev/report_a12.json): base A mean E S 0.686, CUT10 0.707, RND10 0.717, CUT30 0.749,
  RND30 0.771, V0 (critic alone) 0.782, real 0.029. CUT10 vs S +3.1% [-9.8,+17.1]; vs RND10 -1.3% [-11.5,+10.9]. KILLED.
  V0 vs S +14.0% [-0.4,+29.5] (8 Nov correction: not shown either way). Base WE: S 0.562, CUT10 0.682 (WE_pick_vs_S +21.4%
  [+7.7,+38.9], cutting clearly hurts on the good model). Per run (base A): CUT10 helps only run 4 (1.022 -> 0.846), hurts
  runs 0-3 (0.508->0.592, 0.589->0.676, 0.876->0.954, 0.436->0.468).
- Why: h flags reward-event steps (63% of Qbert error sits at event steps, A10 report "event"), so cutting there hands
  the event reward to the critic, which is a worse estimator than 15 imagined steps (V0 0.782 > S 0.686). Cutting only
  helps when the world model is broken (run 4); with a good model (WE) it throws away correct imagination.
- Predictable before? Largely. Lit notes 4 Nov (docs/LITERATURE_20261104.md): Probabilistic Dreaming "pruning by learned
  value performed poorly"; IDM reweighting "basically similar to Dreamer". DIAMOND trains on lambda-returns over H 15
  precisely because the bootstrap alone is weaker. The run-4 pattern (one broken checkpoint carries Qbert effects) was
  known since RESULT_qbert.md (28 Oct). No V0 number existed before A12, but V0 needed no new GPU rollout logic beyond the
  critic pass and could have been screened first.

---------------------------------------------------------------------------------------------------------------
## WE (recency-weighted weight soup of own checkpoints 950..1000) - the idea that worked; comparator for all of A9-A12
- Proposed A6 (27 Oct, debate I1, "post-hoc SWA/EMA; DIAMOND has no EMA"), with A3 evidence that single checkpoints make
  different errors (window-LPIPS corr A vs S960 0.72 on flagged windows).
- Outcome: Boxing fresh -5.58% [-9.49,-1.59] LPIPS vs A (RESULT_boxing_soup.md); Qbert -25.2% [-42.0,-6.7], all 5 runs;
  Krull -4.5% [-6.4,-2.6]. Against its registered primary SEL30: not shown on Boxing (-1.41%) and Qbert (-8.6%), holds on
  Krull -3.9% [-6.0,-2.2] (8 Nov corrections). In A10-A12 WE also lowers reward/return error vs A with no check:
  Qbert 0.175 vs 0.378 (A10 fresh), A11 WE vs A -36.1% [-57.7,+5.0], A12 lambda-return 0.562 vs 0.686, -18.1%
  [-35.6,+1.4]; Krull 1.007 vs 1.075, A10 A vs WE +6.8% [+1.0,+12.1]. Qbert run 4 drives much of it.
- Why it worked: it removes SGD-iterate noise globally at 1.0 call; it is standard practice (EMA/SWA), not a check-based
  repair. Predictable: yes (standard technique, plus A3 decorrelated-checkpoint data).

---------------------------------------------------------------------------------------------------------------
## Cross-cutting root causes in this slice
1. Repair source with no new information. A9.2 and A10.2 repaired WE with the average of 3 own checkpoints that WE already
   dominates; the result was fixed before running (A6 GRDSV, A6 SNAP30 vs WEALL, A7 H7 x3 games). A11 changed the read-out
   of an already-wrong expectation; A12 replaced imagination with a weaker critic. A check can only help if some available
   repair is better on flagged cases; no amendment first measured "is the repair better on flagged windows than base?" (an
   oracle-on-flagged screen on existing arrays).
2. Detection was mistaken for repairability. The check got better (A10 h 0.95 Qbert) but the error it finds is the rollout
   drawing the wrong frame at a reward event; Events, Not Pixels' 70% comes from swapping in REAL frames (lit notes: "oracle
   patches need real frames"), which no label-free internal repair can supply.
3. Rationales imported, not checked against local data: Heist 85/6% (A9.2), Dreamer-4 latent normalisation (A9.1), oracle
   real-frame patches (A10.2), code reading of .sample() (A11, contradicted by A10's own E definition and post-hoc).
4. Pace: A11 and A12 were written within ~25 and ~12 minutes of the previous result, at night, each as a single GPU shot
   with a kill gate. No "does existing data already refute this?" step; the falsifying numbers were on disk each time.
5. Qbert is effectively a one-run game (run 4's broken final checkpoint): WE's gain, SNAPALL's gain vs A, and CUT10's only
   gain are all run 4. Ideas generated on Qbert DEV chase a checkpoint defect that WE already fixes.
6. DEV gates on point estimates with wide intervals (A12 CI [-9.8,+17.1]; A11 DEV pass then fresh fail): "advanced" or
   "killed" often means "not shown"; the kill rule protected against false claims but did not filter bad ideas early.
