# SAVER on the reproduced DIAMOND Atari models (pre-registered 25 Oct 2026, before any SAVER rollout)

Question: on the paper's own setting (Atari 100k, official DIAMOND, our reproduced runs), does SAVER improve the world
model's predictions of held-out real play, and does its free self-check find the bad windows?

## Models
For each reproduced game, its 5 runs (runs/<game>_seed{0..4}), denoiser of the final checkpoint
(checkpoints/agent_versions/agent_epoch_01000.pt). Official sampler: 3 Euler steps, sigma 5.0 -> 2e-3 -> 0, rho 7,
4 context frames, official 8-bit quantization of every clean-frame estimate. Nothing retrained, no official file edited.

## Held-out data (new real play, never used in training)
Per run p: 20 new episodes of the real game played by run p's own final agent (actor-critic, epsilon 0.01 as in the
paper's collection), env as the paper's test env (no life-loss termination). From them, 200 windows: 4 real context
frames + actions, then the real next 15 frames (H = 15 = DIAMOND's imagination horizon) with their real actions.
Window starts are drawn uniformly at random (fixed seed) over valid positions; episodes are clusters for the bootstrap.

## Arms (per run p, same noise for every arm in a window)
- A: plain DIAMOND (model p alone).
- M1 score from A's own sampler: z_t = mean over pixels of (D1 - D0)^2, D_k = clean-frame estimate after Euler step k;
  window score s = max over t of the 3-frame mean of z. Flag = top 30% of windows by s, per run.
- ALL: every window regenerated with the per-step average of K = 3 independently trained models of the same game
  (the next three runs q = p+1, p+2, p+3 mod 5).
- SV (primary SAVER): flagged windows from ALL, the others from A.
- RND (equal compute): random 30% of windows repaired; scored by its exact expectation 0.7 A + 0.3 ALL.
- Secondary (reported, not part of the decision): SNAP = repair with 3 checkpoints of run p itself (epochs 960, 980,
  1000); SV2 = SV with M2 scene anchoring inside the loop (pixels within 12/255 of the last real context frame reset).

## Metrics
LPIPS (AlexNet, inputs in [-1, 1]) between predicted and real frames, mean over the 15 frames; PSNR also reported.
Detection label: the worst 30% of windows by A's LPIPS, per run (same label as reports/detect_games.json).

## Decision rules (per game; 5 runs x 200 windows pooled; 95% cluster bootstrap over (run, episode), 10000 draws)
- D  (detection): AUROC of s for the label, mean over runs, lower bound > 0.5.
- C1 (improves DIAMOND): relative LPIPS of SV vs A, upper bound < 0.
- C2 (primary, selection matters at equal compute): relative LPIPS of SV vs RND, upper bound < 0.
Report every arm and every interval, whatever the outcome. Games are evaluated as each finishes its 5 runs:
Boxing first; Qbert, Krull, CrazyClimber, Assault later with this same file unchanged.

## Amendment A1 (25 Oct 2026 00:3x GST, after the Boxing smoke test, before the full run)
The smoke test (pipeline check: 2 episodes, 20 windows per run, saver_atari/out_smoke/, not part of any result) showed
that on Atari the models of OTHER runs predict a run's play much worse than its own model (mean LPIPS 0.052 vs 0.022;
e.g. run 3: 0.041 vs 0.0025), so averaging three independently trained models is not a sensible repair source here
(each run's model is specialised to its own agent's state distribution). The frozen SAVER system on Heist repairs from
the run's OWN checkpoints. Primary repair source therefore = own checkpoints (epochs 960, 980, 1000):
- C1 (primary): SNAPSV vs A, upper bound < 0.  C2 (primary): SNAPSV vs RNDS (random 30% repaired with the same
  checkpoints, exact expectation), upper bound < 0.  D unchanged.
- The independent-model arms (SV, RND, ALL) and M2 arms stay as reported secondary results.
- The full run uses a fresh seed (20261026 + 1000 p), so no smoke-test episode is reused.
This choice was made with knowledge of 100 smoke windows; it is disclosed as such in every report.

## Amendment A2 (25 Oct 2026, after the Boxing result, before any of these arms was run) - fairer baselines
New arms (same windows, same noise unless stated):
- A6: plain DIAMOND with 6 Euler steps (sigma schedule build_sigmas(6, ...)), 2.0 calls per step >= SAVER's 1.9:
  "spend the same extra compute everywhere". Test C3: SNAPSV vs A6, relative LPIPS upper bound < 0.
- Detection baselines (window score = max over t of the 3-frame mean of the per-frame value, as for M1):
  seedvar = mean squared difference between A and a second A rollout with fresh noise (Hansen & Wang 2026's
  inter-seed variance; costs 1 extra rollout); snapdis = mean per-pixel variance across the rollouts of the three own
  checkpoints 960/980/1000 (costs 2 extra rollouts). Round-trip residual (Hansen & Wang's third predictor) needs a
  separate encoder/decoder, which pixel-space DIAMOND does not have: not applicable.
  Tests D2/D3: AUROC(M1) - AUROC(seedvar) and AUROC(M1) - AUROC(snapdis), lower bound > -0.05 (M1 not worse by more
  than 0.05 while costing 0 extra calls). Differences reported with their intervals either way.
Boxing is re-run with all arms into out/boxing_v2 with the same seed as the full run, so its windows match out/boxing
(checked: arm A's LPIPS must equal the full run's per run). The C1/C2/D results of out/boxing stay the reported ones.
All other games run every arm in one pass.

## Amendment A3 (26 Oct 2026, before any of these arms was run) - repair by self-verified SELECTION
Why: CPU analysis of out/boxing_v2 (3 brainstorm agents + my re-check; disclosed, so Boxing is the DEVELOPMENT game for
this rule and Qbert/Krull are the confirmatory games): the repair averages near-identical checkpoints, yet single
checkpoints make different errors (window-LPIPS correlation A vs S960 0.72 on flagged windows, vs 0.93 for A vs fresh
noise). Oracle best of {A, S960, S980} per flagged window: -30.5% (inflated upper bound); oracle best of 2 noises: -6.6%.
New arms (same windows, same noise as A): single-checkpoint rollouts S950, S955, ..., S995 (A = epoch 1000; S960, S980
exist). Every arm's per-frame M1 z is now saved, plus the per-window mean squared distance between candidate rollouts.
Rule SEL (primary, frozen here): on each flagged window (flag unchanged: top 30% of A's window score), roll out the
candidates {1000, 980, 960} (3 rollouts = the compute of SNAP's 3-denoiser average) and keep the one with the lowest
window score s = max over t of the 3-frame mean of its own z. Unflagged windows keep A.
Tests (cluster bootstrap as before), reported for Boxing (development) and, with the rule frozen, Qbert and Krull:
- E1: SELSV vs A, upper bound < 0.   E2: SELSV vs SNAPSV (current SAVER), upper bound < 0.
- E3: SELSV vs RNDSEL (random candidate on flagged windows, exact expectation = mean of the 3), upper bound < 0.
Secondary (reported, not decision): rank-normalised M1 selection (percentile of s within each checkpoint's 200 windows),
medoid selection (candidate with least total distance to the others), oracle selection, and a test-time scaling curve
for K = 1, 2, 3, 5, 7, 11 candidates in the fixed order 1000, 960, 980, 990, 970, 950, 995, 985, 975, 965, 955.
Boxing is re-run into out/boxing_v3 with the same seed (check: arm A identical to out/boxing per run).

## Amendment A4 (26 Oct 2026, before any of this data exists) - confirmatory Boxing re-test on fresh episodes
The A3 rule was chosen after looking at Boxing windows, so out/boxing_v3 is development data. Confirmation on Boxing:
same 5 reproduced models, NEW held-out play: 20 new episodes per run with seed 20261101 + 1000 p (never used before),
200 new windows each, written to out/boxing_fresh. Everything else frozen exactly as in A3 (flag = top 30% by A's M1;
SEL = lowest own-M1 window score among checkpoints {1000, 980, 960}; tests E1, E2, E3 with the same bootstrap).
The original tests D, C1, C2, C3, D2, D3 are re-reported on the fresh data as well. Whatever the outcome, it is reported.

## Amendment A5 (27 Oct 2026, before any of this data exists) - judge picker (I2) and wider SEL budget (I5)
Source: repair debate workflow wf_18b99f99-66b (saver_atari/debate_repair_20261026.json). Finding: own-M1 ranks the
candidates of one window poorly (within-window Spearman with LPIPS ~0.12 on DEV), so the gap to the oracle picker is the
picker. Two hypotheses, tested on a NEW Boxing block (boxing_fresh is not reused) and later on Qbert/Krull:
I2 judge picker. Pool unchanged {1000, 960, 980} (same noise); for each candidate frame x (in the candidate's own
context, real actions) the score r = mean_px (D_J(x + s*eps, s | ctx, a) - x)^2, eps fixed per window/frame and shared
across candidates (own generator, A's noise unchanged). Judges J in {990, 970 (held out of the pool), 1000 (own)};
s in {0.3, 0.6, 1.0}. Window score = max over t of the 3-frame mean of r; lowest wins; flag = top 30% by A's M1.
DEV step (out/boxing_v4, seed 20261026 = the same windows as boxing_v3): the (J, s) with the best pooled SELJ vs A is
frozen automatically into out/boxing_v4/judge_config.json; the DEV gain is reported by leave-one-run-out (LORO).
Kill criteria on DEV (pre-agreed in the debate): mean within-window Spearman(r, LPIPS) over flagged windows >= 0.25 AND
LORO SELJ vs A at least 1.5 points better than SEL-by-M1 (-5.8%). If killed, I2 is reported as a negative result.
Cost of SELJ: 1 + 0.3 x (2 rollouts + 3 judge calls) = 2.5 calls/step.
Confirmation (new Boxing block out/boxing_fresh2: seed 20261201 + 1000 p, 60 new episodes and 600 windows per run =
3000 windows, about 3x the earlier power; then Qbert/Krull with the Boxing config): primary J1 SELJ vs SEL-by-M1 (30%),
J2 SELJ vs SNAP (30%), Holm over J1, J2 (one-sided bootstrap p). Secondary: SELJ vs A; SELJ vs SEL-by-M1 at 75% flags
(same 2.5 calls).
I5 wider SEL budget: H5 SEL-by-M1 at 45% flags vs SNAP at 30% (both 1.9 calls). Controls reported with it: random
candidate at 45% (RND45) vs SNAP30; SWAP45 (replace A by a random one of {960, 980}, no selection, 1.45 calls) vs A, and
SEL45 vs SWAP45 (isolates regression to the mean on A-flagged windows); SEL45 vs SEL30. Window-level flagging is
non-causal (needs A's full 15-frame rollout) and transductive (per-run quantile); this applies to every arm alike.
Agent-sampler variants are NOT covered by these tests.
Intervals: hierarchical bootstrap (resample runs, then episodes within run), 4000 draws; per-run effects reported.

## Amendment A6 (27 Oct 2026 03:1x, before any of these arms was run) - generation-side repairs (debate I1, I3, I7, I8)
Why: two pickers (own M1, judge) rank same-window candidates weakly (Spearman 0.12-0.19); these ideas change what is
generated instead. All test-time, own checkpoints only. New arms (same windows and noise as A; judge scoring skipped):
- W3 / W11 / WE: one denoiser whose float weights are the mean of own checkpoints {960, 980, 1000} / all 11 (950..1000)
  / recency-weighted (w ~ 0.8^(age/5 epochs)) (I1, post-hoc SWA/EMA; DIAMOND has no EMA). Used everywhere (1.0 call)
  and as the repair source on flagged windows (1 + 0.3 = 1.3 calls).
- AG05 / AG10: autoguidance D = W11 + w (W11 - D_1000), w = 0.5 / 1.0, clamped to [-1, 1] (I3); repair source on
  flagged windows (1 + 0.3 x 2 = 1.6 calls).
- GRD: per-frame greedy selection: at every frame roll one step with each of {1000, 960, 980} (same noise), keep the
  candidate with the lowest own z for that frame and continue from it (I7); on flagged windows 1 + 0.3 x 3 = 1.9 calls.
- Local M1 (I8): zl = max over 8x8 pixel patches of the patch mean of (D1 - D0)^2, saved for every arm; used (a) as
  the flag score (AUROC vs M1) and (b) as the SEL picker.
DEV (out/boxing_v5 = the same 1000 windows as boxing_v3/v4; arm A must be identical): pick at most ONE variant per idea
(W: the best of W3/W11/WE; AG: the better w). Advance rule (pre-set): an idea goes to confirmation only if on DEV it
beats the status quo SEL-by-M1 at 30% (-5.8% vs A) by at least 1.0 point at equal or lower calls/step, or, for the
everywhere soup (1.0 call), beats A by at least 2.0 points. Confirmation: the boxing_fresh2 windows re-generated with the
same seed (60 episodes, 600 windows per run; A identical), each advanced idea vs SEL-by-M1 at 30% (primary) and vs
SNAP at 30%, Holm across advanced ideas, hierarchical bootstrap 4000 draws, per-run effects. Whatever the outcome, it
is reported. Then Qbert/Krull.

## Amendment A7 (27 Oct 2026 04:1x, written before the boxing_fresh2b result is seen) - SAVER on top of the soup
If the recency-weighted soup WE improves DIAMOND everywhere, SAVER should run on WE instead of epoch 1000. Offline only
(every rollout and its own M1 z already exist in boxing_v5 / boxing_fresh2b): base = WE everywhere; flag = top 30% of
WE's own M1 window score; repair = SEL (lowest own-M1 window score) over a pool that always contains WE.
Pools listed in advance: P1 {WE, 1000, 980}, P2 {WE, 1000, 960}, P3 {WE, W11, 1000}, P4 {WE, W3, W11} (each 1 + 0.3 x 2
= 1.6 calls), P5 {WE, 1000, 980, 960, W11} (2.2 calls). DEV (boxing_v5): pick the best pool; advance only if it beats
WEALL by at least 1.0 point. Confirmation on boxing_fresh2b (not used for this choice): primary H7 = SAVER-on-WE vs WEALL
(upper 95% < 0), secondary vs SEL30 (old base) and vs A; hierarchical bootstrap 4000 draws, per-run effects.
Detection on the new base is reported too (AUROC of WE's M1 for WE's worst-30% windows).

## Amendment A8 (29 Oct 2026, written before any 10-step rollout exists) - repair by more denoising steps
Why: the check-and-pick repair added nothing on top of the soup on two games (A7, H7: Boxing fresh2b -1.7%, p 0.08;
Qbert -0.2%, p 0.57), so that repair is dropped (user decision 29 Oct). The self-check stays; the repair changes to
one the soup cannot give: more sampler steps, spent only where the check flags. Disclosed DEV look (boxing_v5 only,
CPU, existing arms A and A6 of base 1000): 6 vs 3 Euler steps is -1.2% LPIPS on flagged windows, +3.5% on unflagged
windows, +1.1% everywhere. No Qbert, Krull or fresh2b data was looked at for this choice.
Arms (same windows; every frame starts from the same noise as A; base = the A6 recency-weighted soup WE; official Euler
sampler with sigma schedule build_sigmas(n, 2e-3, 5.0, 7), 8-bit quantization unchanged). Cost in 3-step calls:
- WEALL: WE, 3 steps everywhere (1.0). WE6ALL: 6 steps everywhere (2.0). WE10ALL: 10 steps everywhere (3.3).
- SV10 (SAVER-B, primary): flag = top 30% of WE's own M1 window score (as A7); flagged windows are rolled out again by
  WE with 10 steps from the same noise (all 15 frames), the others keep WEALL. Cost 1 + 0.3 x 10/3 = 2.0.
- RND10: random 30% at 10 steps, scored by its exact expectation 0.7 WEALL + 0.3 WE10ALL (2.0).
- Secondary: SV6 (flagged windows at 6 steps, 1.6); A and SEL30 (S960, S980) for comparison with the earlier arms.
- Reported per window group: WE10ALL vs WEALL on flagged and on unflagged windows (does the check find where steps help).
DEV (out/boxing_a8dev, seed 20261026 = the boxing_v3-v5 windows; check: arms A and WE equal boxing_v5 per run):
advance only if SV10 beats WEALL by at least 1.0 point (relative LPIPS <= -0.010) and the A/WE check holds. Otherwise A8 is killed, reported as
a negative result, and no confirmation block is generated.
Confirmation (out/boxing_fresh3: seed 20261401 + 1000 p, never used; 60 new episodes, 600 windows per run):
primary H8a SV10 vs WEALL, H8b SV10 vs RND10 (equal compute, same repair, random flags: does the check matter) and
H8c SV10 vs WE6ALL (equal compute spent everywhere), each upper 95% < 0, Holm over the three (one-sided alpha 0.025);
hierarchical bootstrap 4000 draws, per-run effects. Secondary: SV10 vs SEL30, vs A;
WE10ALL vs WEALL; SV6 vs WEALL. Then Qbert and Krull with the rule frozen. Whatever the outcome, it is reported.
Review fixes (29 Oct, before any A8 rollout; read-only review workflow wf_4cb05efe-44d): H8b changed from WE6ALL to
RND10 and WE6ALL kept as H8c (Holm over 3); SV6 cost corrected 1.3 -> 1.6; DEV gate also needs the A/WE check.

## Amendment A9 (4 Nov 2026, written before any of this data exists) - stronger check, earlier repair, where the gain shows
Why: A8 was killed on DEV (RESULT_boxing_steps.md). The SAVER framework stays check, flag, repair (user decision 4 Nov). Three
changes inside it. Prior art: Hansen & Wang, arXiv 2606.27326, define the same check as flow instability, and divide it by scene
motion (docs/LITERATURE_20261104.md). Compounding: on Heist the model was correct at failure onset 85% from real context and 6%
from its own, so a bad frame should be repaired before it becomes context.
1. Motion-normalised check. m_t = mean_px (x_t - x_(t-1))^2 of the rollout itself, x_0 = last real context frame. zn_t = z_t /
   max(m_t, median of m over the run). Window score as before. Test D9: AUROC(zn) - AUROC(z), bases A and WE, lower bound > 0.
   Run on Boxing DEV and on Krull (the Krull windows of out/krull, arm A must equal out/krull).
2. Frame-level repair. Base WE. During the rollout, if a frame's z exceeds tau, that frame is regenerated at once from the same
   noise and context by the per-step average of own checkpoints {960, 980, 1000}; the repaired frame enters the context. tau =
   q-quantile of WE's per-frame z in the same run: FR10 q 0.90, FR30 q 0.70 (transductive per-run quantile, as for the window flag;
   a running estimate would be needed in agent training). Nominal cost 1 + f x 3 = 1.3 and 1.9; the realised frame share is reported.
   Controls RR10, RR30: the same share of frames chosen at random, same repair.
   DEV (out/boxing_a9dev, seed 20261026, H 15, the boxing_v3-v5 windows; check: arms A and WE equal boxing_v5 per run): pick the
   better of FR10, FR30 by LPIPS vs WEALL; advance only if it beats WEALL by at least 1.0 point. Otherwise A9.2 is killed, reported as
   a negative result, and no fresh block is generated.
   Confirmation (out/boxing_fresh4: seed 20261501 + 1000 p, never used; 60 episodes, 600 windows per run): primary H9a pick vs
   WEALL, H9b pick vs its random control, Holm over the two (one-sided alpha 0.025); hierarchical bootstrap 4000 draws, per-run effects.
3. Reported, not decision: horizon (out/boxing_a9long: H 30, seed 20261026; frames 1-15 and 1-30); moving pixels (mean squared
   error on pixels that differ from the last real context frame by more than 12/255).
Agent score (PLAN_AGENT.md E1) stays the deciding evidence; nothing here replaces it. Whatever the outcome, it is reported.

## Amendment A10 (4 Nov 2026, written before any of this data exists) - aim the check at the imagined reward
Why: A9 failed, and Events, Not Pixels (arXiv 2610.29435) reports that worst-LPIPS frames fix no more imagined-return error than random
frames, while steps with a reward fix a median 70%. SAVER stays check, flag, repair. Only the target changes: imagined reward error, not LPIPS.
Measure. Per window, H 15, gamma 0.985 (DIAMOND's). G = sum gamma^k r_k. True r_k = sign of the real reward, real episodes, recorded actions.
Imagined r_k = p(+1) - p(-1) from the run's own final reward head on the rollout, burnt in on the real context. Error E = |G_imag - G_true|.
E_real = the same head on real frames (floor, reported). Termination is not scored (paper: replacing it removes a median 0.7%).
Arms: A, WE, SNAPALL (own 960, 980, 1000 averaged, the repair), A6 (2x compute baseline). Same noise for all arms.
Checks, all free of extra denoiser calls, window score = max over t of the 3-frame mean, as before:
z = M1. h = entropy of the reward head on the final frame. d = |E r(D0 frame) - E r(final frame)|, the reward head on the first rough estimate
against the finished frame. Control m = scene motion of the rollout (the check must beat it, because reward windows also move more).
DEV: out/qbert_a10dev, seed 20262001 + 1000 p, 40 episodes, 600 windows per run. Label = worst 30% of windows by E within a run, base WE.
A10.1 check: pick = highest AUROC of z, h, d. Advance if AUROC lower bound > 0.5 and AUROC(pick) - AUROC(m) >= 0.02 with lower bound > 0.
A10.2 repair: SV = WE, with the top 30% of windows by pick replaced by SNAPALL. RND = 0.7 E_WE + 0.3 E_SNAPALL, the expected random flag.
Advance if SV beats WEALL by at least 1.0 point of total E and RND by at least 2.0 points. Sanity gate for both: mean E_real < mean E of A.
Confirmation, fresh and never used: out/qbert_a10fresh and out/krull_a10fresh, seed 20262501 + 1000 p, same size, config frozen from DEV.
If A10.1 advanced: H10a AUROC(pick) > 0.5, H10b AUROC(pick) > AUROC(m). If A10.2 advanced: H10c SV beats WEALL, H10d SV beats RND.
Holm within each pair, per game, one-sided alpha 0.025, hierarchical bootstrap 4000 draws. A claim needs both games. Neither advanced: no fresh block, reported.
Reported, not decision: AUROC of LPIPS for the same label, event share of the error, A and SNAPALL and A6 mean E, 0.5 bar of the same AUROCs on base A.
Agent score (PLAN_AGENT.md E1) stays the deciding evidence. Whatever the outcome, it is reported.

## Amendment A11 (5 Nov 2026, written before any of this data exists) - repair the reward, not the frame
Why: A10's check h found imagined reward error, but averaged checkpoints did not lower it (SNAPALL vs WE: Qbert +9.8% [-9.7, +44.9], Krull -0.4%
[-3.7, +3.0]). DIAMOND's imagination SAMPLES the reward: code_saver/src/envs/world_model_env.py line 109, Categorical(logits_rew).sample(). When
the head is unsure, the agent is handed a coin flip as if it were real. SAVER stays check, flag, repair. The check is h from A10. Only the repair changes.
Base arm: A, the denoiser the agent really imagines with. WE is reported beside it. Same windows, measure, H 15 and gamma 0.985 as A10.
S = the sampled reward, one fixed draw per step (uniforms stored, seed = run seed). Per run, flag = top 30% of steps by h. c = 1 - h / ln 3.
Repairs, no extra denoiser calls: M30 = flagged steps use expected reward p(+1) - p(-1), other steps keep S. SH30 = flagged steps use c x expected reward.
Controls: RND = the same repair on a random 30% of steps. MALL = expected reward on every step, no check (reported).
DEV: out/qbert_a11dev, seed 20263001 + 1000 p, 40 episodes, 600 windows per run. Pick = M30 or SH30, lower total E.
A11.1 advance if pick beats S by at least 1.0% of total E and its RND by at least 2.0%. Sanity: mean E_real < mean E of S. Kill rule: else no fresh block, reported.
Confirmation, fresh and never used: out/qbert_a11fresh and out/krull_a11fresh, seed 20263501 + 1000 p, same size, pick frozen from DEV.
H11a pick beats S, H11b pick beats RND. Holm within the pair, per game, one-sided alpha 0.025, hierarchical bootstrap 4000 draws. A claim needs both games.
Reported, not decision: pick vs MALL (if MALL is as good, the check is not needed for this repair), same table on WE, E_real.
A lower E is not a better agent. Agent score (PLAN_AGENT.md E1) stays the deciding evidence. Whatever the outcome, it is reported.

## Amendment A12 (5 Nov 2026, written before any of this data exists) - stop trusting flagged steps
Why: two repairs of imagined reward failed (A10 averaged checkpoints, A11 adjusted reward). Two-strikes rule: that line is dropped, reason in RESULT_a11.md.
The head has about a tenth to a sixth of the error on real frames, so the fault is in what the rollout draws. If a step cannot be fixed cheaply, the agent can
stop believing it: use its own critic there instead of imagining on. SAVER stays check, flag, repair. Check is h. Repair = cut the imagined return at the first flagged step.
Measure: the target the agent really learns from. lambda-return, gamma 0.985, lambda 0.95, H 15 (trainer.yaml), G_k = r_k + gamma((1-lambda) V_k+1 + lambda G_k+1), G_H = V_H.
V = the run's own epoch-1000 critic, its LSTM burnt in on the 4 real context frames, then fed the frames of that rollout. Termination not scored, as in A10.
Truth T = the same formula on the real frames with true sign rewards and V on real frames. E = |G_0 - T| per window. Same window protocol, recorded actions. Base arm A, WE reported.
S = plain imagined return with sampled reward, one fixed draw per step. Flag = top B of steps by h, per run. CUT<B> = S, but at the first flagged step k, G_k = V_k.
RND<B> = the same cut with cut steps shuffled across windows within a run, so cut lengths match. V0 = critic alone, no imagination (reported).
DEV: out/qbert_a12dev, seed 20264001 + 1000 p, 40 episodes, 600 windows per run. Pick = CUT10 or CUT30, lower total E.
A12.1 advance if pick beats S by at least 1.0% of total E and its RND by at least 2.0%. Sanity: mean E_real < mean E of S. Kill rule: else no fresh block, reported.
Confirmation, fresh and never used: out/qbert_a12fresh and out/krull_a12fresh, seed 20264501 + 1000 p, same size, pick frozen from DEV.
H12a pick beats S, H12b pick beats RND. Holm within the pair, per game, one-sided alpha 0.025, hierarchical bootstrap 4000 draws. A claim needs both games.
Reported, not decision: V0 vs S, pick vs V0, same on WE, mean cut step. E uses the critic on both sides, so this is about the learning target, not true return.
A lower E is not a better agent. Agent score (PLAN_AGENT.md E1) stays the deciding evidence. Whatever the outcome, it is reported.

## Amendment A15 (filed 8 Nov 2026, written before any of this data exists) - three repairs on the agent's unit, screened offline
Status: draft. It binds only once appended to saver_atari/PLAN.md, with filing time and sha256 of this text, eval_a15.py and job_a15.sh
in docs/RUNS.md, before job_a15.sh is submitted. Code: backup tree saver_atari/eval_a15.py and job_a15.sh. Nothing has been run.

Why: A13 (RESULT_a13_offline.md, report-only) tested the agent's unit. FL10 beat plain DIAMOND on Boxing E, but the averaged model WE
alone, at 1.0x compute, had the lowest or near-lowest E in all three games, and flags on top of WE added nothing. A repair that uses a
check is worth an agent run only if it beats WE. SAVER stays check, flag, repair. Three ideas, each changing one part.

Unit, as A13. 5 finished runs per game, final checkpoints. New real play by each run's own final agent (epsilon 0.01), 40 episodes, 640
windows per run, cut to whole batches of 32, shuffled so batches mix episodes. H 15, recorded actions, 3 Euler steps. Per imagined step the
top 10 of 32 frames in the batch are flagged and remade; the repaired frame stays in the context. REP = per-step average of own denoisers
1000, 995, 990. WE = one denoiser whose weights are the mean of own CANDS (1000, 995, ..., 950), w proportional to 0.8^((1000 - e) / 5), as A6/A12.
Shared by all arms in a window: windows, batches, base noise, the random-flag uniforms, the reward-draw uniforms u. SC3 and BZ3 share
their 3 new noises.

Arms (denoiser calls per imagined frame, mean; 3 = plain DIAMOND):
| Arm | Base | Flag (10 of 32) | Repair | Calls |
|---|---|---|---|---|
| A | A | none | none | 3.00 |
| WE | WE | none | none | 3.00 |
| FL10 (current SAVER repair) | A | z (M1) | REP, same noise | 5.81 |
| RND10 | A | random | REP, same noise | 5.81 |
| WE_RND10 (as A13) | WE | random | REP, same noise | 5.81 |
| SC3 | A | z (M1) | 3 samples by REP, each from new noise; keep the medoid (least summed pixel L2 distance to the other two) | 11.44 |
| BZ3 | A | z (M1) | the same 3 samples; keep the lowest z, from REP's own estimates inside its sampling loop | 11.44 |
| HWE | A | h on the plain frame | WE, same noise | 3.94 |
| RND10_WE (reported only) | A | random | WE, same noise | 3.94 |
z = M1, mean squared difference of the first two clean-frame estimates of the frame's own sampling. h = entropy of the run's own
reward head on the plain base frame; this read does not move the head's memory. RND10_WE is HWE's matched random control.

Metrics, as A13. E = |G_0 - T| per window, lower is better, in sign-clipped reward points. G = lambda-return (gamma 0.985, lambda 0.95,
H 15, G_H = V_H) with the sampled reward of the run's epoch-1000 head on the arm's frames (one shared uniform u per step: -1 if
u < p(-1), +1 if u > 1 - p(+1), else 0), and V = the run's epoch-1000 critic burnt in on the 4 real context frames, then fed the arm's
frames. T = the same formula on the real frames with true sign rewards. E_real = the head on real frames (floor). Relative change of
x vs y = sum E_x / sum E_y - 1, in %. LPIPS (AlexNet) to the true frame, mean over steps (0 = identical). Event-window AUROC of h and M1
on bases A and WE: label = top 30% of the discounted imagined reward error per run, window score = max of the 3-step moving average,
event windows only, mean over runs. Intervals: hierarchical bootstrap (runs, then episodes), 4000 draws, 95%; one-sided p = share of
draws with change >= 0.

DEV: out/qbert_a15dev and out/boxing_a15dev, seed 20266301 + 1000 p. Pick rule (Qbert DEV only): eligible = ideas among SC3, BZ3, HWE
whose E improvement vs WE has a 95% lower bound of at least 1.0% (upper end of the interval of the relative change <= -1.0%).
Pick = the eligible idea with the lowest mean E on Qbert DEV. Sanity: mean E_real < mean E of A. Kill rule: no eligible idea or sanity
false -> stop, no fresh block, reported as a negative result. Boxing DEV is reported and decides nothing.
Confirmation, fresh and never used: out/qbert_a15fresh and out/boxing_a15fresh, seed 20266701 + 1000 p, same size, pick frozen from DEV.
H15a pick beats WE on E, H15b pick beats WE_RND10 on E. Holm across the two, per game, one-sided alpha 0.025. A pass needs both tests
in both Qbert and Boxing.
Reported, not decision: every other comparison in report_a15.json (each idea vs WE, WE_RND10, FL10, A, on E and LPIPS; HWE vs RND10_WE;
FL10 vs A and RND10; WE vs A), per-run effects, event-window AUROC of h and M1, calls per frame, Boxing DEV.

Report-only for agent runs. Nothing here changes a gate (G1-G4), a label, the queue or the A3.7 rescue rule of PLAN_AGENT.md. A pass
only earns a new PLAN_AGENT.md amendment with new agent runs, written before any of them reports. A lower E is not a better agent.
Limits, stated in the report: only final checkpoints, so this does not test a model still in training. SC3 and BZ3 cost 3.8x plain
DIAMOND and have no matched-compute or random-flag twin here, so a pass by either says nothing about whether its flags matter; HWE's
twin is RND10_WE. Whatever the outcome, it is reported.
Filed 2026-11-08T02:56:16+04:00, before job_a15.sh was submitted.

## Amendment A15.1 (filed 2026-11-08T03:02:15+04:00, before any A15 job ran; job 378816 was cancelled while pending)
SC3 and BZ3 draw their 3 new samples with the current denoiser (epoch 1000) only, not the 3-denoiser average. Reason: cost. With the average they used 11.44 denoiser calls per frame (3.8x plain DIAMOND); now 5.81 (1.94x), the same as SAVER (FL10). Everything else in A15 stands. HWE stays at 3.94 (1.31x).

## Amendment A16 (9 Nov 2026, written before any of this analysis runs and before the fresh block exists) - can any label-free signal find the bad imagined STEP?
Why: A15 DEV (job 381111, docs/ceiling_cards_20261108.md cards 4-5) showed h finds bad windows but not bad steps: h-masked steps hold
37.9% of target error at 31% of steps vs 30.4% for random. Cards 4 (restart) and 5 (flag-and-mask) were killed on that. A16 asks
whether another label-free per-step signal, built only from quantities a training run already has (or one extra rollout), localises
per-step error well enough to re-open card 5 or card 4. Exploratory, report-only. Nothing here changes a gate (G1-G4), a label, the
queue or a rescue rule. A pass only re-opens a ceiling card; any agent run needs a new PLAN_AGENT.md amendment and Prof. Shen's approval.

Data. DEV: out/qbert_a15dev, out/boxing_a15dev (A15 DEV npz, base WE). Fresh: out/qbert_a15fresh, out/boxing_a15fresh, made by
eval_a15.py `run` unchanged (sha256 in docs/RUNS.md), seed 20266701 + 1000 p, never generated before (A15 was killed on DEV, so its
fresh block was never made or used). Units, metrics and bootstrap exactly as job 381111 (docs/ceiling_cards_20261109_c45.py): per-step
target error e_k = |G_k - T_k|, hierarchical bootstrap (runs, then episodes) 4000 draws seed 20261108; MDE 17.0 points Qbert, 9.7 Boxing.

Signals (label-free; per run, per imagined step k of the WE rollout). Cost: 1.0x unless stated.
 h (reward-head entropy, the current check), dh (h_k - h_{k-1}, 0 at k 0), hcum (sum of h up to k), hfut (sum_{j>=k} (gamma lambda)^{j-k} h_j,
 the lambda-return's own error path), z (M1), zfut, pr (p(+1)+p(-1), reward-event probability), prfut; and 2.0x, one extra plain
 rollout of base A (current denoiser) from the same context and noise: dr = |rhat_A - rhat_WE| (rhat = p(+1)-p(-1)), dV = |V_A - V_WE| at
 frame k, dG = |G^A_k - G^WE_k| (lambda-returns with rhat, each on its own critic values). References, not candidates: random, step index
 k, window h (max h of the window on every step), oracle (true target error).

Read per signal: within-window AUROC (label: top 3 of 15 steps by e_k in the window; mean over windows, bootstrap interval), within-k
AUROC (label: top 10% of e_k among the run's windows at the same k; mean over runs and k), share of target error on the flagged steps,
and the card 5 and card 4 ceilings at flag rates 31%, 10%, 5%, 2% per run, each vs WE, plus paired vs random and vs step index at the same rate.

DEV pick rule (Qbert DEV only). A (signal, rate, card) is eligible if (i) its improvement vs WE is at least the MDE (17.0 points) with the
95% upper end of the relative change below 0; (ii) its paired change vs random and vs step index at the same rate both have upper end
below 0; (iii) card 4 only: the DIAMOND-loop simulation (seg-sim) is also at least 17.0 points better than WE. Pick = the eligible one with
the largest improvement. Kill rule: none eligible -> stop, the fresh block is not read for A16, cards 4-5 stay killed, reported as a negative.
The pick is written to out/qbert_a15dev/a16_pick.json and committed before any fresh-block line is computed.
Confirmation (fresh block, pick frozen): H16a pick beats WE, H16b pick beats random at the same rate, H16c pick beats step index at the same
rate, each one-sided 0.025 by bootstrap (upper end of the 95% interval of the relative change below 0), Holm across the three. Pass = all
three on Qbert fresh. Boxing DEV and fresh are reported and decide nothing.
Limits, stated in the report: picking the best of 11 signals x 4 rates x 2 cards on DEV is optimistic; the fresh block corrects that.
Critic-target error stands in for agent score, with the epoch-1000 agent only (no training feedback). A lower target error is not a better agent.
Filed before job_a16.sh and job_a16fresh.sh are submitted; time and sha256 in docs/RUNS.md.

## Amendment A16n (filed 2026-11-16T12:05+04:00, chief under Khaled's delegation; written before any of this data exists) - A16 card 5 with the noise the live A4 runs use
Why: docs/RUNS.md DEVIATION 16 Nov 00:37 (job 408401). The live dG labels 100-104 make the main (Averaged = WE) frame in a compiled
sampler and the shadow (current denoiser = A) frame eagerly after restoring the CUDA RNG state; under torch.compile the two draws differ,
so the live signal is dGi = |G^A(noise 2) - G^WE(noise 1)|, not the shared-noise dG that A16 measured. This amendment scores that live form.
Data (job_a16n.sh, one GPU): rebuild the A15 Qbert DEV block (SEED0 20266301) and fresh block (SEED0 20266701) with eval_a15.py's own
inputs (same agent, episodes, windows, NW 640, NEP 40, batches) and roll out base A twice: (1) with the A15 noise (determinism check against
the stored npz) and (2) with independent noise (torch.Generator seeded seed + 7919, same shape). WE arrays (frames' rewards, values) and
the target-error unit e_k come from the stored npz unchanged. Nothing else is rolled out. Boxing is not run.
Signals: dGs = A16's dG from the stored arrays (sanity: must repeat RESULT_a16.md card 5 at 31%, -44.1% DEV and -50.9% fresh, to 0.1 point);
dGr = dG from the rebuilt shared-noise A (determinism: within 2.0 points of dGs on card 5 vs WE, else "determinism FAIL", no decision);
dGi = the live form. Unit, bootstrap (hboot, 4000 draws, seed 20261108), card 5 at 31%, random and step-index controls exactly as A16.
Decision (FINAL_PLAN step 1, Qbert DEV only): dGi is "on spec" if it meets the A16 DEV rule: card 5 at 31% change vs WE <= -17.0% with the
95% upper end below 0, and paired vs random 31% and vs step index 31% both with upper ends below 0. On spec -> labels 100-104 stay the A4
dG arm (the deviation note stands; the paper describes the live form). Not on spec -> labels 100-104 are reported off-spec (exploratory),
and a corrected shared-noise dG arm (torch._inductor.config.fallback_random=True, new labels) becomes the G5/G6 dG arm in the step-2
amendment (A4.6'/A4.7). Fresh block: H16a-c for dGi (Holm, one-sided 0.025) reported; it does not change the decision.
Also reported: error share on the top 31%, Spearman correlation of dGi with dGs, and a full-code noise check (code_saver2 WorldModelEnv,
arm dgmask, averaged copy equal to the current weights, compile as the trainer): max |main - shadow| frame difference with and without
fallback_random. Critic-target error is an offline proxy, not agent score; no agent log is read.

## Amendment A16t (2026-11-16T12:03+04:00, chief; written before this analysis runs) - two mechanism checks on the A16 arrays (report-only, FINAL_PLAN step 4)
Data: stored A15 Qbert DEV and fresh npz (and, when present, the A16n rebuilt independent-noise A arrays). No new rollouts, no agent logs.
T1 (does the 31% dG mask remove reward-bearing steps?): over all imagined steps, event = true reward nonzero at that step; pre-event = event
or one of the 3 steps before an event in the same window. For dGs (and dGi), report the share of masked steps that are events and pre-events,
divided by the base rate of all steps (random 31% = 1.0), and the share of |T_k - V_real_k| (true target minus true value: credit) on masked
steps divided by 0.31. Hierarchical bootstrap 95% interval (hboot, 4000 draws, seed 20261108). Reading rule (board_mechanism.md): ratio <= 1.3
on events + pre-events = the mask does not starve the actor of reward steps.
T2 (direction of the imagined return error at events): mean signed G^WE_k - T_k over event steps (G^WE with expected reward p(+1) - p(-1)
and the WE critic, A16 lambda-return), with the same bootstrap. Positive = imagined reward or value too high at events; negative = too low.
Both are descriptive; they choose nothing and change no run, gate or arm.

## Amendment A16k (filed 2026-11-20T13:45+04:00, chief under Khaled's delegation; written before any Krull A16 data exists) - the frozen A16 mask on Krull, report-only
Why: the offline step-mask evidence is one deciding game (Qbert DEV + fresh) plus Boxing fresh (reported, -25.3% [-54.6, -11.5],
RESULT_a16.md). The paper needs more games. Krull is the third reproduced game (RESULT_krull.md) and a hard case: the check h barely tracks
frame or reward error there (RESULT_a14_krull.md). Nothing here changes a gate (G1-G6), a label, the queue or an agent run.
Pick, frozen: saver_atari/a16_pick.json (signal dG, rate 0.31, card 5), shared-noise dG exactly as A16. The live-form dGi (A16n) is not
rebuilt here (cost); limit stated in the report (A16n: dGi -41.6% vs dGs -44.1% on Qbert DEV).
Data: eval_a15.py `run` unchanged (sha256 3f2876aae351785e...), the 5 reproduced Krull runs, epoch-1000 agent, NW 640, NEP 40. Two blocks,
never generated before: K1 SEED0 20267101 -> out/krull_a16k1; K2 SEED0 20267501 -> out/krull_a16k2. Job saver_atari/job_a16k.sh.
Score: saver_atari/a16k.py runs a16_steploc.py's load and analyse unchanged (unit e_k, hboot 4000 draws seed 20261108, random and
step-index controls, all rates and both cards printed), signal dG only. No Krull MDE exists for this unit: intervals are reported.
Tests per block: H16a dG 31% card 5 vs WE, H16b vs random 31%, H16c vs step index 31%; one-sided 0.025 by bootstrap, Holm across the three.
Reading rule (written now): K2 decides. "Shown on Krull" = Holm rejects all three on K2. "Replicated" = also all three on K1. Anything else =
"not shown on Krull" (an interval including 0 means not shown, not no effect). Either outcome goes to saver_atari/RESULT_a16k.md and the
paper's offline table. Critic-target error is an offline proxy, not agent score; no agent log is read.

## Amendment A17 (filed 2026-12-06 evening, commit time in docs/RUNS.md; chief, Khaled 6 Dec "run it"; written before any of these numbers exist) - cheap 1.0x flags vs dG, exploratory, report-only
Why: a reader asked whether dG beats simply flagging steps near a predicted reward event, or the steps with the largest imagined
return (PUBLICATION_AUDIT.md R2 listed this as a missing baseline). Only pr and prfut were scored before, on Qbert and Boxing DEV.
Signals (1.0x, from the stored A16/A16k/A16n arrays, WE rollout, nothing new generated): absG = |G^WE_k| (size of the imagined
lambda-return), Gpos = G^WE_k (largest imagined return), pr = p(+1)+p(-1) (predicted reward event), prfut (pr summed forward with
gamma*lambda), and the references dG, random and step index exactly as A16.
Blocks: Qbert DEV and fresh (A16), Boxing fresh (A16), Krull K1 and K2 (A16k), Qbert fresh with the live dG form (A16n).
Read per signal and block, as A16: share of critic-target error on the top 31% of steps, within-window and within-k AUROC, card 5 change
vs WE at 31% (10, 5, 2% printed) with the same hierarchical bootstrap, and each signal minus dG at 31%. Nothing is picked; no claim; the
paper reports the table as a baseline comparison, labelled exploratory. Output: saver_atari/RESULT_cheapflags.md.

## Amendment A18 (filed 2026-12-06 night, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any of these numbers exist) - open audit items on the stored arrays (R2, R3, R5 part, R10, R11, P5 part, P9), exploratory, report-only
Why: docs/plan_20261127/PUBLICATION_AUDIT.md lists offline gaps a reviewer will raise. This amendment covers the ones that need no new
generation and no GPU. Nothing is picked, nothing changes a gate, label, arm, queue or rescue rule, and nothing here is a claim.
Data: the stored arrays of the six A17 blocks only: Qbert DEV, Qbert fresh, Boxing fresh (A16), Krull K1, Krull K2 (A16k), Qbert fresh
with the live form (A16n, dGi replaces dG as the reference in that block); plus out/qbert_a16n_a15{dev,fresh} for the noise-only signal.
No agent log, wandb or runs/ file is read.
Unit and machinery as A16/A17: e_k = |G_k - T_k| (WE rollout, sampled sign reward, WE critic; T = lambda-return of the true sign rewards
on V_real), gamma 0.985, lambda 0.95, H 15; flags = top 31% of a signal per run. A16 flags (rng 20261109) for dG, h, pr, prfut, random,
step index, oracle; A17 flags (rng 20261206) for absG, Gpos, dGi; every new signal and draw below from rng 20261207. Hierarchical bootstrap
(runs, then episodes), 4000 draws, seed 20261108, 95% intervals; "minus" = difference on the same draws, in points.
Sanity first (exit before any A18 number): dG card 5 at 31% vs WE repeats -44.1 (Qbert DEV), -50.9 (Qbert fresh), -25.3 (Boxing fresh),
-25.0 (Krull K1), -28.5 (Krull K2), dGi -48.1 (live block), and A17 absG -38.3 (Qbert fresh), each to 0.1 point.
Signals: dG (dGi in the live block), absG, Gpos, pr, prfut (as A17); h (reward-head entropy, P5 free readout); dGinv = -dG (P5 inverted);
dG0 = dG with both critics' values set to 0 (reward channel of the return gap; R5 "dG shares the critic with the target"); dN =
|G^A(A15 noise) - G^A(independent noise)|, same current denoiser, noise only (R5; Qbert DEV and fresh, the only blocks with a second A
rollout); dGthr = dG above one fixed threshold, the 69th percentile of dG pooled over Qbert DEV, applied unchanged to every block except
the live one (P5 threshold vs rank; flag share reported); references random, step index, oracle (top 31% of e_k per run).
(a) R2, per signal and block. AP = average precision of the signal's ranking of a run's steps against the oracle label (top 31% of e_k in
that run), mean over runs (bootstrap: the same draws, window weights, run AP weighted by drawn windows); chance = 0.31. Precision at 31% =
share of flagged steps inside the oracle top 31% (= recall, same count). Lost-data charge: a flagged step keeps no target; skipping it
leaves the critic at its own value (zero TD error, no gradient), so its charged error is |V^WE_k - T_k|, kept steps keep e_k; mean over
ALL steps, change vs WE (no mask) in % with raw value, and each signal minus dG. Card 5 on e_k (A16 unit) printed beside it.
(b) P9: per run, deciles of dG (dGi in the live block); mean e_k per decile pooled over runs (raw, bootstrap) and its ratio to the block
mean; Spearman rho(dG, e_k) per run, the mean of the 5, and pooled over the block.
(c) R10: T0_k = sum_{j=k..14} gamma^(j-k) r_true_j (true sign rewards over the window, no critic); G0_k the same sum on the WE sampled
rewards; e0_k = |G0_k - T0_k|. Card 5 at 31% vs WE on e0 for every signal; for dG also paired vs random and vs step index at 31%.
Full-episode returns are not stored, so the target is truncated at the window end.
(d) R11, dG-form rivals as the live code forms of arms 40-44 and 50-54 with dG in place of z, nothing dropped, error |G'_k - T_k| over
ALL steps vs WE, raw and %: Truncate-dG: lambda_k = 0 at dG-flagged steps (top 31%), lambda elsewhere, in the A16 lambda-return (each
step's return stops at the next flagged step, which keeps r_k + gamma V_{k+1}); control: the same with the A16 random 31% flags.
LucidWM-dG: tau_k = min(1, median of dG over the 32 windows of its batch at step k / dG_k), lambda_k = lambda tau_k, compounding;
control: the same tau values shuffled at random within each run. Each minus its control in points; the dG mask's charged error from (a)
is printed beside them. A16 card 4 (cut at the first flag, later steps dropped) is quoted from RESULT_a16/a16k, not recomputed.
R3, per block: dG (dGi live) card 5 at 31% vs WE per run: paired t-test (df 4) on the per-run mean error, masked vs WE, two-sided and
one-sided (less), and exact sign test (5 runs: minimum two-sided p 1/16, one-sided 1/32), beside the bootstrap interval. The per-run signs
are already in RESULT_a16, a16k and a16n; these restate known per-run values as run-level tests.
Not computable from stored data (the result states each with its GPU cost): disagreement of two independently trained runs and a 3-5
checkpoint snapshot ensemble (P5), dG against a single old checkpoint (R5), a full-episode return target (R10), the live estimator and
mid-training checkpoints (R4). Output: saver_atari/RESULT_a18_audit.md, script saver_atari/a18_audit.py, job saver_atari/job_a18.sh.

## Amendment A19 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any of these numbers exist) - S1: 26-game offline analysis on DIAMOND's released models, exploratory, report-only, nothing picked
Why: docs/TODO.md S1 and PUBLICATION_AUDIT.md (29 Nov, game count): Atari-centred world-model papers report all 26 Atari 100k games; our
offline step evidence covers 3 games with our reproduced runs. A19 asks, on all 26 games with the authors' released models, (1) how much of
the imagined-return error sits at reward-event steps and (2) how well single-model label-free signals rank the high-error steps. There is
one released checkpoint per game and no weight average, so dG cannot be computed; dN (A18, R5) is the closest single-model form. Nothing
here changes a gate, label, arm, queue or rescue rule; nothing is picked; nothing here is a claim. No agent log, wandb or runs/ file is read.
Models: HF eloialonso/diamond, atari_100k/models/<Game>.pt, revision pinned and sha256 per file recorded at download (docs/RUNS.md), for
the 26 games of code/src/utils.py ATARI_100K_GAMES: Alien, Amidar, Assault, Asterix, BankHeist, BattleZone, Boxing, Breakout,
ChopperCommand, CrazyClimber, DemonAttack, Freeway, Frostbite, Gopher, Hero, Jamesbond, Kangaroo, Krull, KungFuMaster, MsPacman, Pong,
PrivateEye, Qbert, RoadRunner, Seaquest, UpNDown. Agent built from the official config (code/config agent/default.yaml, env/atari.yaml; the
run stops if the HF atari_100k/config copies differ), env <Game>NoFrameskip-v4 with the test settings (no end on life loss; ALE ends an
episode at 108,000 frames = 27,000 agent steps); weights loaded strict with torch.load(weights_only=True).
Data per game (saver_atari/a19_26games.py, job saver_atari/job_a19.sh, one GPU; out/a19_<game>/run<p>.npz): 5 collection blocks p = 0-4,
seed 20268101 + 1000 p (never used before). Per block the released agent plays (epsilon 0.01, the eval_a12.collect loop) up to 40 episodes
and stops at 50,000 agent steps (the episode in progress is cut there and kept). Windows exactly as A16: eval_saver.windows with NW 640,
context L 4, horizon H 15, batches of 32, eval_a15 window order and reward draws u (rng [seed, 13]). Two plain rollouts of the released
denoiser (eval_a15.rollout, no flag, 3 Euler steps) from the same context and actions: noise 1 = torch.Generator(seed) first draw (as A15),
noise 2 = torch.Generator(seed + 7919) (as A16n). Critic values on the real frames and on each rollout (eval_a12.values). Nothing else.
Unit as A16 with the released model A in place of WE: e_k = |G_k - T_k|, G = lambda-return of rollout 1 with the sampled sign reward and
its own critic values, T = lambda-return of the true sign rewards on V_real; gamma 0.985, lambda 0.95. Hierarchical bootstrap (blocks, then
episodes), 4000 draws, seed 20261108, 95% intervals; the blocks are collection seeds of one model, not training seeds.
(1) Events, per game: event step = true reward nonzero; pre-event = event or one of the 3 steps before an event in the same window (A16t).
Share of all e_k on event steps, share of steps that are events, and their ratio (1.0 = no concentration); the same for pre-event.
(2) Signals, per game: dN = |G^A(noise 1) - G^A(noise 2)| (expected reward p(+1)-p(-1), each rollout on its own critic values; 2.0x);
h = reward-head entropy on rollout 1 (1.0x); references random, step index k, oracle. Flags = top 31% of a signal per block (A16 top(),
rng 20261109 for the random values and tie-breaks). Read per signal: AP against the oracle label (top 31% of e_k per block; chance 0.31),
precision at 31%, share of e_k on the flagged steps (random about 0.31), card 5 at 31% (mean e_k over kept steps) vs no mask and paired
vs random 31% and vs step index 31% (a18_audit.py tools run unchanged), and the event-window AUROC (A15 definition: windows with a true
reward event, label = top 30% of the block's windows by |discounted predicted reward sum - true|, score = max 3-step mean of the signal;
mean over blocks). AP tie-breaks from rng 20261208.
Across games (descriptive): per signal, the count of games whose card 5 vs random 31% has its 95% interval below 0 and above 0, and the
median over games of AP and of error share minus random's; for (1), the count of games whose event ratio has its lower end above 1. Games
whose windows hold no event step are listed and left out of the event count.
Pipeline check before the GPU run: one game (Qbert) on CPU, 3 episodes, 1,500 steps and 64 windows per block, into out_smoke; it checks
the code path and timing only, and its numbers are not reported.
Limits, stated in the result: one released checkpoint per game (no variance across trained models); the released models are not our
reproduced runs; dN is not dG; offline proxy (critic-target error of the final agent), not agent score; the step cap shortens long-episode
games. Output: saver_atari/RESULT_a19_26games.md.

## Amendment A20 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any of these numbers exist) - charged ceiling of a 31% skip mask and a reward-share null for the learning-signal share, exploratory, report-only, nothing picked
Why: RESULT_a18_audit.md reports the oracle skip mask (top 31% of e_k) under the A18 lost-data charge: Qbert fresh -0.6% [-9.9, +8.0],
Qbert DEV +5.9%, Krull K1/K2 -14.4/-14.3%, Boxing fresh -23.9% (change vs no mask). A reviewer noted that this is not the best mask under
the charged metric: per step the charged error is |V^WE_k - T_k| if skipped and e_k if kept, so at a fixed 31% skip rate the charged
optimum skips the top 31% of g_k = e_k - |V^WE_k - T_k|, and with no fixed rate the optimum is mean(min(e_k, |V^WE_k - T_k|)). Separately,
"the flagged steps carry about 55% of the learning signal" (A16t; paper/sections_draft/offline.tex) has no null: the dG mask over-selects
true reward events (about 1.7x their base rate, A16t), and at an event the true reward alone makes |T_k - V_k| large. Nothing here changes a
gate, label, arm, queue or rescue rule; nothing is picked; nothing here is a claim. No agent log, wandb or runs/ file is read.
Data and machinery: the six A18 blocks (Qbert DEV, Qbert fresh, Boxing fresh, Krull K1, Krull K2, Qbert fresh with the live dGi form),
built by a18_audit.py block() and tools() with a16_steploc.py load/retall/top, run unchanged from their committed source (sha256 fd198b74,
82d52a77); V_real read from the same run*.npz. Unit as A16/A18: e_k = |G^WE_k - T_k|, T = lambda-return of the true sign rewards on V_real,
gamma 0.985, lambda 0.95, H 15. Hierarchical bootstrap (runs, then episodes), 4000 draws, seed 20261108, 95% intervals; "minus" and
"excess" = differences on the same draws, in points. Flags: A16 (rng 20261109) for dG, random and the top-e_k oracle; A17 (rng 20261206)
for dGi; the charged-optimal 31% flags (per run, the same step count as every A16 flag) and their tie-breaks from rng 20261209.
Sanity first (exit 2 before any A20 number is printed or written): the top-e_k oracle's charged change repeats A18 (+5.9 Qbert DEV, -0.6
Qbert fresh, -23.9 Boxing fresh, -14.4 Krull K1, -14.3 Krull K2, -0.6 live block) to 0.1 point; the dG share of |T_k - V_real_k| over 0.31
repeats A16t (1.78 Qbert DEV, 1.87 Qbert fresh; dGi 1.82 live block) to 0.01; T from r_true and V_real repeats the A16 T. By construction,
per run the charged-optimal 31% total is at most the top-e_k oracle's, dG's and random's, and the unconstrained optimum at most that; a
failure stops the run as a code error.
(a) Per block, charged error over ALL steps, raw and change vs WE (no mask), as A18: the dG mask (dGi live) and the top-e_k oracle (both
repeat A18), random 31%, the charged-optimal 31% mask, charged-optimal minus top-e_k oracle (points), and the unconstrained charged
optimum mean(min(e_k, |V^WE_k - T_k|)) with the share of steps it skips (|V^WE_k - T_k| < e_k).
(b) Per block, for the masks dG (dGi live), top-e_k oracle, charged-optimal 31% and random 31%: learning-signal share = share of the
block's sum of |T_k - V_real_k| (the A16t and offline.tex definition) on the flagged steps; its null, the reward share = share of the sum of
|r_true_k| (true sign rewards, so the share of event steps) on the same flagged steps; excess = learning-signal share minus reward share.
The same three numbers for the imagined form |G^WE_k - V^WE_k| (the size of the agent's own target-minus-value in imagination, G^WE as in
e_k), with the sampled imagined reward |r^WE_k| as its null. Reading (descriptive): an excess whose interval includes 0 means the share is
what the mask's share of reward events gives; a positive excess means learning signal beyond the reward.
Interpretation line, fixed now: if the charged-optimal 31% mask's point change on Qbert fresh is -15.0% or lower, "skip masks are capped on
Qbert" is not supported on this proxy, and the result says so; above -15.0%, the result says that no 31% skip mask, even one built from
the true target, lowers the charged error on Qbert fresh by 15% or more on this proxy. Either way an interval that includes 0 means not shown.
(c) Later, as a separate job that starts only after the A19 score job (462790) succeeds: the same (a) and (b) quantities per game on the
A19 26-game arrays (out/a19_<game>/run0-4.npz), with the released model A in place of WE (e_k and T as A19, charge |V^A_k - T_k|,
learning signal |T_k - V_real_k| and |G^A_k - V^A_k|) and dN in place of dG (A19 has no dG: one released checkpoint per game, no weight
average). dN, random and top-e_k oracle flags rebuilt exactly as a19_26games.py score (rng 20261109, its draw order); charged-optimal flags
from rng 20261209; bootstrap over blocks then episodes. Sanity: mean e_k per game repeats RESULT_a19_26games.md to 4 decimals. Across
games (descriptive): median of each charged change, the count of games whose charged-optimal 31% interval lies below 0 and above 0, and the
median excess per mask. Limits stated there: no dG; blocks are collection seeds of one model, not training seeds; T is a window-truncated
lambda-return on V_real (critic bootstrap at the window end); the released models are not our runs. A code-path check on the A19 dry-run
arrays (out_smoke/a19dry_462695, Qbert, 64 windows per block) runs first; its numbers are not reported.
Limits (all parts): offline proxy (critic-target error of a fixed final agent), not agent score; the charge assumes a skipped step leaves
the critic at its own value and does not model the actor; the charged-optimal masks use the true target, so they are ceilings, not usable
signals; every A18 block was read before (A16, A16k, A16n, A17, A18). Output: saver_atari/RESULT_a20_ceiling.md (a, b) and
saver_atari/RESULT_a20_ceiling_a19.md (c); script saver_atari/a20_ceiling.py, job saver_atari/job_a20.sh.

## Amendment A21 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any of these numbers exist) - SAVER's 31% skip when the agent imagines with plain DIAMOND (current weights A) and WE is only the check copy, exploratory, report-only, nothing picked
Why: every offline dG result so far (A16, A16k, A16n, A17, A18, A20) scores the error of the WE rollout, and the live dG-mask arm
(PLAN_AGENT.md A4.1) also imagines with WE. docs/plan_20261106/MASTER_PLAN.md line 99 (6 Nov): the base stays DIAMOND, the averaged model is
a baseline, not the base. Untested so far: does skipping the dG-flagged 31% lower the error when the main rollout is A (the current
denoiser, plain DIAMOND) and WE serves only as the second copy for the check? Nothing here changes a gate, label, arm, queue or rescue rule;
nothing is picked; nothing here is a claim. No agent log, wandb or runs/ file is read.
Data and machinery: the six A18 blocks (Qbert DEV, Qbert fresh, Boxing fresh, Krull K1, Krull K2, Qbert fresh with the live dGi form), built
by a18_audit.py block() and tools() with a16_steploc.py load/retall/top/hboot_counts, run unchanged from their committed source (sha256
fd198b74, 82d52a77); the A rollout arrays read from the same run*.npz. Nothing new is generated.
Main rollout = A, the epoch-1000 current denoiser rolled out from the same context, actions and noise as WE (stored pp_A, pm_A, V_A).
r^A_k = sampled sign reward of A's reward head with the shared draws u (-1 if u < p(-1), +1 if u > 1 - p(+1), else 0; as eval_a13.err and
A19); G^A_k = lambda-return of r^A on V^A (a16_steploc.retall; gamma 0.985, lambda 0.95, H 15); e^A_k = |G^A_k - T_k|.
T exactly as A16/A18: T_k = lambda-return of the true sign rewards r_true on V_real, where V_real is the agent's one critic (epoch 1000) run
along the real frames (eval_a12.values). T uses neither V_A nor V_WE: A and WE differ only in the denoiser, both rollouts are valued by the
same critic, and at k = 0 all three value arrays are that critic on the last real context frame. No WE quantity enters T, so no rebuilt T is
needed; the result prints max |V^A_0 - V_real_0| as a check.
Masks, 31% per 32-window batch as the live code (code_saver2/src/models/actor_critic.py loss_mask; A4.1): a batch = 32 consecutive windows
of a run in stored order (the batches eval_a15.py rolled out); per batch the top round(0.31 x 480) = 149 steps are skipped. (i) dG =
|G^A_k - G^WE_k| (expected reward p(+1) - p(-1), each rollout on its own critic values), the A18 dG values unchanged (the number is the same
whichever copy is the main one); in the live block dGi = |G^A(independent noise) - G^WE| as A18. (ii) random: one uniform value per step.
(iii) charged-optimal oracle as A20: per batch, the top 31% of g_k = e^A_k - |V^A_k - T_k| (uses the true target: a ceiling, not a signal).
Random values and all tie-breaks from rng 20261210, drawn in a fixed order.
Live block, two readings: (a) main A as stored, flags dGi (with A as main, the A part of dGi is the second-noise A rollout, not the main
one); (b) main = Ai, the A16n second-noise A rollout (pp_Ai, pm_Ai, V_Ai; same windows, u and T), flags dGi: the live form with the roles
swapped (main A under its own noise, WE copy under the other noise), the closest stored match to a DIAMOND-base live arm.
Metrics per block and mask, raw value and % change vs no skip on A (mean e^A over all steps): plain kept-step error = mean e^A over kept
steps (A16 card 5 on e^A); charged error = the A18 lost-data charge, mean over ALL steps of e^A_k on kept steps and |V^A_k - T_k| on skipped
steps. Also dG (dGi) minus random on the charged change, in points on the same draws. Hierarchical bootstrap (runs, then episodes), 4000
draws, seed 20261108, 95% intervals (a18_audit.py tools() unchanged).
Sanity first (exit 2 before any A21 number is printed or written): (1) the only A-rollout error already printed: Qbert DEV step-0 mean e^A_0
repeats out/qbert_a15dev/report_a15.json mean_E.A (RESULT_a15.md line 29, "A (plain DIAMOND) 0.624") to 1e-6; RESULT_a18_audit.md has no A
row; (2) the WE per-target error per block repeats RESULT_a18_audit.md (0.6290, 0.6956, 0.8278, 2.4879, 2.4602, 0.6956) to 1e-4; (3) T from
r_true and V_real repeats the A18 T to 1e-6; (4) every batch holds 32 windows of one run and every mask skips 149 steps per batch; by
construction the charged-optimal total per batch is at most dG's and random's (a failure is a code error).
Decision line, fixed now: if the charged dG-skip change on Qbert fresh (main A, shared-noise dG) has a 95% interval that does not lie below
0, "SAVER skip on plain DIAMOND" is not supported offline on Qbert and no agent arm is built from this. If the interval lies below 0, the
result says only that this offline proxy is consistent with it; any agent arm would still need its own PLAN_AGENT.md amendment, cost check
and ceiling card. An interval that includes 0 means not shown.
Limits: offline proxy (critic-target error of a fixed final agent), not agent score; the charge assumes a skipped step leaves the critic at
its own value and does not model what the actor loses; one fixed critic, no training feedback; every block was read before (A16, A16k,
A16n, A17, A18, A20): a re-score, not a new confirmation. Output: saver_atari/RESULT_a21_diamondbase.md; script
saver_atari/a21_diamondbase.py, job saver_atari/job_a21.sh.

## Amendment A22 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any of these numbers exist) - cheap ceilings and kill tests for inference-time uses of the self-check (no retraining), exploratory, report-only, nothing picked
Why: every use of the check so far changes training (skip mask, truncation, tau). Four uses need no retraining and can be bounded on the
stored arrays in one CPU job: (a) is the imagined-return error a bias a fixed map could remove, (b) how much a 1-D calibration removes,
(c) whether averaging the two copies' returns beats either copy, (d) whether the check can decide which event windows to drop. Nothing here
changes a gate, label, arm, queue or rescue rule; nothing is picked; nothing here is a claim. No agent log, wandb or runs/ file is read.
Data and machinery: the six A18 blocks (Qbert DEV, Qbert fresh, Boxing fresh, Krull K1, Krull K2, Qbert fresh with the live dGi form), built
by a18_audit.py block() and tools() and a16_steploc.py load/retall/top/hboot_counts, run unchanged from their committed source through the
a21_diamondbase.py header (sha256 c6fa313b, fd198b74, 82d52a77); a21's amain() is the cross-check for the A rollout. Nothing new is generated.
T_k = lambda-return of the true sign rewards on V_real (A16/A18 T). For a copy m in {A = plain DIAMOND, the epoch-1000 current denoiser;
WE = its weight average}: G^m_k = lambda-return of m's sampled sign reward (shared draws u) on its own critic values V^m, e^m_k = |G^m_k -
T_k| (e^WE is the A18 unit, e^A the A21 unit); gamma 0.985, lambda 0.95, H 15. Hierarchical bootstrap (runs, then episodes), 4000 draws, seed
20261108, 95% intervals; paired = on the same draws. New random values and tie-breaks: rng 20261211. Bar everywhere = WE with no change.
In the live block A, WE and T are the Qbert fresh arrays, so (a)-(c) are not repeated there; it differs only in (d), where dGi replaces dG.
Run p of Qbert DEV and Qbert fresh (and of Krull K1 and K2) is the same trained agent p on different episodes.
Sanity first (exit 2 before any A22 number is printed or written): (1) mean e^WE per block repeats RESULT_a18_audit.md (0.6290, 0.6956,
0.8278, 2.4879, 2.4602, 0.6956) to 1e-4 and the rebuilt |G^WE - T| equals the A18 e_k; (2) the dG AP against the oracle top 31% repeats
RESULT_a18_audit.md on Qbert fresh (0.600) and Krull K2 (0.539) to 0.001; (3) mean e^A per block repeats RESULT_a21_diamondbase.md (0.7974,
0.8224, 0.9263, 2.6360, 2.6026, 0.8224) to 1e-4 and equals a21 amain(); (4) the window score and event-window mask of (d) repeat
out/qbert_a15dev/report_a15.json: event_windows 0.508125 and event_auroc.WE.h 0.9072397 (A15 label) to 1e-6.

(a) Signed bias. d^m_k = G^m_k - T_k. Per block, copy (A, WE) and step class: event step = true sign reward nonzero at step k (the A19
definition), non-event = every other step, plus all steps. Reported: share of steps, mean d (signed, raw), mean |d| (raw), and the ratio
sum d / sum |d| pooled over the 15 horizon steps, each with its interval; per horizon step k = 0..14 the mean signed d and the ratio as
point values (no interval), and the count of the 15 steps with |ratio| < 0.2.
Kill line, fixed now: in a cell (block, copy, class) whose pooled |ratio| point value is below 0.2, calibration is dead (the error there is
mostly spread, not bias, and no fixed shift can remove it). Read on Qbert fresh and Krull K2; the other blocks are printed beside them.
Card: bar WE no change (e^WE 0.6956 Qbert fresh, 2.4602 Krull K2, RESULT_a18_audit.md) | oracle ceiling: a pure shift removes at most
|ratio| of the mean error, so ratio 1 is the ceiling and 0.2 allows at most a 20% cut | prior result: none signed; A is worse than WE in
absolute error (0.8224 vs 0.6956 Qbert fresh, 2.6026 vs 2.4602 K2, RESULT_a21_diamondbase.md) | detectable effect: 17 points on Qbert (A16
MDE 0.170), none set for Krull (A16k: intervals only) | odds (guess): 35% that any Qbert fresh WE cell reaches 0.2 | cost: this CPU job, 0 GPU.

(b) Calibration ceiling. Maps are fitted per trained agent (run p) and per horizon step k, on 640 windows. Return map f: G^m_k -> T_k, then
e' = |f(G^m_k) - T_k|. Reward map g: expected imagined reward rhat^m_k = p(+1) - p(-1) -> true sign reward at step k, then G' = lambda-return
of g(rhat^m) on V^m and e' = |G' - T|; the identity reward map (expected reward, no calibration) is printed so that the step from sampled to
expected reward is not counted as calibration. Two families: affine (least squares; a constant if the input is constant) and isotonic
(increasing, least squares, pool-adjacent-violators, linear interpolation between knots, flat outside the fitted range). Transfer: fitted on
Qbert DEV, tested on Qbert fresh; fitted on Krull K1, tested on Krull K2. Oracle (ceiling): fitted on the test block itself, for all five
blocks (in-sample, so optimistic, more so for the isotonic map). Reported for A and WE: raw mean e' over all steps and the paired change vs
the same copy with no calibration, and vs WE with no calibration (the bar). The maps need true rewards and V_real on real windows of the
same agent, so they are not label-free; this bounds what a calibration could give. No kill line: an interval that includes 0 means not shown.
Card: bar WE no change | oracle ceiling: the in-sample fits above (unknown before the run) | prior result: none for calibration; A18 (b) P9
only showed that e_k rises with dG | detectable effect: 17 points Qbert, none set for Krull | odds (guess): 30% that a transferred map has its
interval below 0 for WE on Qbert fresh, 10% that it reaches 17 points | cost: this CPU job; a deployed map costs 1.0x denoiser calls plus
labelled real windows.

(c) Output-space ensemble. G^ens_k = (G^A_k + G^WE_k) / 2 (both copies as above, same context, actions, noise and reward draws),
e^ens_k = |G^ens_k - T_k|; raw mean and paired change vs WE alone and vs A alone, over all steps, per block; A vs WE printed beside them.
Kill line, fixed now: the ensemble is dead unless its change vs WE on Qbert fresh has a 95% interval below 0.
Card: bar WE alone | oracle ceiling: |mean of two errors| <= mean of the two absolute errors, so without sign cancellation the ensemble
sits at (0.8224 + 0.6956) / 2 = 0.7590 on Qbert fresh (+9.1% vs WE) and (2.6026 + 2.4602) / 2 = 2.5314 on K2 (+2.9%); it beats WE only if
opposite-sign errors cancel more than that | prior result: A20/A21 means only; no ensemble row exists | detectable effect: 17 points Qbert,
none set for Krull | odds (guess): 15% below 0 on Qbert fresh | cost: this CPU job; deployed it is 2.0x denoiser calls, as the dG mask.

(d) Abstention on event windows. Event window = a window with at least one true nonzero reward in its 15 steps (RESULT_a10.md "event
windows only", a10_posthoc.py and eval_a15.py: (r_true != 0).any(1)); all other windows are left out of (d). Window error E_w = mean over
the 15 steps of e^WE_k; abstained windows are charged C_w = mean over the 15 steps of |V^WE_k - T_k| (the A18 lost-data charge: the critic
keeps its own value). Window score = the largest 3-step mean of the per-step signal (the A15 window score) for h (reward-head entropy of
WE, 1.0x), dN (|G^A - G^A(second noise)|, 2.0x; stored for Qbert DEV and fresh only), dG (dGi in the live block; 2.0x) and |G| (A17
absG = |G^WE_k| on expected rewards, 1.0x); random = one uniform value per window; oracle = E_w for the uncharged curve and E_w - C_w for
the charged curve (the charged optimum at every rate). Per run, the event windows are ranked by score (ties broken at random) and at
abstention rate a the top round(a x n) are dropped; rates 5%, 10%, ..., 95% (coverage = 1 - a). Uncharged risk = mean E_w over kept windows;
charged risk = mean over ALL event windows of E_w (kept) and C_w (abstained). Reported per block and score: both risks at coverage 90, 80,
70, 50 and 30% (raw), the area under each curve (mean over the 19 rates) as raw value and change vs no abstention, and the charged area
paired against |G| and against random (change in %, same draws). Array check, stated in the result: h is stored in all six blocks; dN only
in the two Qbert blocks (skipped elsewhere, not approximated).
Go/no-go line, fixed now: "beats |G|" = the paired change of the charged area vs |G| has a 95% interval below 0. Abstention goes to the
26-game arrays (which hold h and dN, no dG) only if one check, dG or h, beats |G| on both Qbert fresh and Krull K2; the result names which.
A go through dG alone is flagged, because the 26-game arrays could only test dN in its place. Otherwise no 26-game abstention analysis.
Card: bar WE with no abstention, and |G| as the 1.0x rival | oracle ceiling: the charged-optimal curve above; at the step level a 31% skip
gave at best -18.4% Qbert fresh and -24.4% K2 (RESULT_a20_ceiling.md) | prior result: step-level charged change at 31% (RESULT_a18_audit.md):
dG +10.4% Qbert fresh and -3.9% K2, |G| +11.0% and +0.3%, h +7.5% and -2.2%, random +6.5% and -2.1%; event-window AUROC of h 0.917 Qbert and
0.606 Krull on a different label (RESULT_a10.md) | detectable effect: 17 points Qbert, none set for Krull | odds (guess): 25% that dG beats
|G| on both blocks, 15% that h does | cost: this CPU job; deployed, h and |G| cost 1.0x and dG 2.0x denoiser calls.

Limits (all parts): offline proxy (critic-target error of a fixed final agent), not agent score; T is a window-truncated lambda-return on
V_real; the charge does not model what the actor loses; every block was read before (A16, A16k, A16n, A17, A18, A20, A21): a re-score, not a
new confirmation; the calibration maps use labels. Output: saver_atari/RESULT_a22_inference.md; script saver_atari/a22_inference.py, job
saver_atari/job_a22.sh, log joblogs/a22_<job>.out.
