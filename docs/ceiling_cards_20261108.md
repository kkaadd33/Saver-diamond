# Ceiling cards (rule PF-1, docs/ROOT_CAUSE_IDEAS_20261108.md l139-150; memory ceiling-card-before-ideas), 8 Nov 2026

## Card 1: SF-3 (check-prioritised world-model replay; docs/ROOT_CAUSE_IDEAS_20261108.md l188-205). Exploratory.

1. **Bar:** WE (averaged model, 1.0x), Qbert A15 DEV mean E **0.475** (lambda-return error, sign-clipped reward points, lower is better; saver_atari/RESULT_a15.md l30), which is -24.0% [-36.9, -10.2] vs plain DIAMOND (RESULT_a15.md l44). Boxing WE 0.666 (same file l30).
2. **CPU ceiling (job 380158, joblogs/sf3_ceiling_380158.out, script docs/ceiling_cards_20261108_sf3.py sha256 4f5b6d667d0bd0cf, commit 9d72452; A15 DEV npz, base WE, top 30% windows per run):** if the h-flagged windows fell to real-frame error and nothing else moved, E vs WE = **-40.8% [-53.1, -28.8]** on Qbert (log l51-55; per run -25.5% to -53.6%, l57-62) and -48.3% [-66.4, -39.3] on Boxing (l176-180). Flagging with M1 instead holds more: -52.3% [-62.2, -42.4] (l81-85). Flagging by the true E (oracle priority) holds -86.4% [-90.8, -80.2] (l111-115). This is an accounting bound on where WE's error sits, not a reachable gain. It assumes training removes all rollout error in the flagged windows and leaves the other 70% unchanged. It does not measure whether replaying real segments near those states lowers E at all. The real ceiling (an oracle-priority fine-tune arm) needs GPU. The 77.6% in ROOT_CAUSE l203 is a different unit: A10's 15-step discounted reward error, fresh block (RESULT_a10.md l7, l38). On the A15 unit the h-flagged share is 45.7% [34.0, 57.2] raw (log l37-41), so 77.6% overstates the room.
3. **Nearest prior result:** no project run has changed what the world model trains on. The only model-side change on disk is WE (weight averaging, no new data): -24.0% vs A (RESULT_a15.md l44). Every output re-mix since lost to WE (ROOT_CAUSE l45-58). Outside the project: EAWM (event prediction during world-model training) reports +13% on Atari 100K (docs/LITERATURE_20261104.md l33, read depth "LIT"). Prioritised replay for world-model training is probably prior art, but no rival search has been done yet (paper-lookup needed before approval). Nothing on disk shows this mechanism at about zero, so the line-3 kill does not fire.
4. **MDE:** about 15.7 points of E change vs WE on Qbert and about 10.7 on Boxing (80% power, one-sided alpha 0.025, i.e. the 95% two-sided bound the pick rule uses: 1.43 = (1.96 + 0.84) / 1.96; label corrected 9 Nov. With the pick rule's extra 1.0-point margin (95% upper bound <= -1.0%) it is about 16.7 / 11.7, derived; no verdict changes). These are 1.43 x the half-width of the A15 DEV HWE-vs-WE interval: Qbert [+4.7, +26.6] (RESULT_a15.md l21), Boxing [-3.9, +11.0] (B/out/boxing_a15dev/report_a15.json l415-420). Derivation: docs/ROOT_CAUSE_IDEAS_20261108.md l121-124. Caveat: those arms share one model and the same noise. Fine-tuned arms are different models, so the pilot's MDE is likely larger (unmeasured).
5. **Prior odds (judgement, no data):** about 20% that check vs uniform replay reaches a 95% upper bound <= -1.0% on Qbert DEV. About 10% that it then holds on a fresh block and beats random-priority replay. Why not lower: this is a new family. The base rate of 0 of about 20 (ROOT_CAUSE l146) counts same-model re-mixes, and error is left after WE and sits at events (S-2). Why not higher: h captures under half of the oracle's share (40.8% vs 86.4%). h partly tracks the reward head's own weakness (RESULT_a10.md l37). Real-frame error is 2.7x higher in h-flagged windows (0.077 vs 0.029, log l66 and l7). Prioritising takes training away from the other 70% of windows. Offline E has never been checked against agent score (ROOT_CAUSE l127-128).
6. **Compute vs SAVER 1.94x:** imagination stays at 3.0 calls per frame, which is 1.0x, against SAVER's 5.81 = 1.94x (B/out/qbert_a15dev/report_a15.json l20-29). World-model training is estimated at up to about +10% for scoring replay segments with imagined rollouts (ROOT_CAUSE l189-190, unmeasured; a smoke must measure it). For a fair comparison, the uniform twin should get that +10% as extra updates, not just "the same number of updates". A cost cut means scoring fewer segments or refreshing priorities less often, so priorities go stale against the current model. At zero cost it becomes the uniform twin.

**Verdict (revised 9 Nov after review): kill on the card. Replaying real teacher-forced segments is a data-side change, so card 3's per-step argument applies: it can only fix the per-step part of the error, not drift built up inside imagination (job 380184 below). Per-step part of the h-flagged bound: Qbert about 40.8 x 0.044 = 1.8 points (most generous ends 53.1 x 0.132 = 7.0) < MDE 15.7; Boxing about 48.3 x 0.362 = 17.5 > 10.7, but 39.3 x 0.278 = 10.9 at the lower ends (derived, rough; same split and unit caveat as card 3).** Boxing alone is not enough: Qbert is the bar game (same rule as card 3). The first draft passed it on the raw bound 40.8 > 15.7 (Qbert) and 48.3 > 10.7 (Boxing), which counts drift that replay does not target. Other issues stay on record: it changes "regeneration" in the claim (MASTER_PLAN l97), and a WE base conflicts with "the base stays DIAMOND" (MASTER_PLAN l99; PF-4). Log in TODO as a CPU kill, no GPU.

## Shared input for cards 2 and 3: where the remaining error sits along the rollout (exploratory)

Job 380184 (cscc-cpu-p, exit 0, 8 Nov 23:59 GST; log joblogs/cc_drift_380184.out; script docs/ceiling_cards_20261108_drift.py
sha256 9d3e20c3..., job docs/ceiling_cards_20261108_drift.sh sha256 c60b1668..., commit 9d72452 plus these uncommitted files; A15 DEV
npz, 3200 windows per game, hierarchical bootstrap 4000 draws, seed 20261110). Event steps are spread evenly over the imagined step
index k (Qbert 268-309 per k, log l7-22), so differences along k come from imagination depth. "Drift excess" = expected-reward
error of the imagined frames at true reward steps minus the same head's error on the real frames (reward points, lower is better).
Early = k 0-2, late = k 8-14. Base WE:
- Qbert: LPIPS late/early 6.77x [5.47, 8.28] (log l147-152). Drift excess early 0.005 [-0.002, 0.014] vs late 0.112 [0.070, 0.158]
  (l154-167); early is 4.4% [-1.6, 13.2] of late (l175-181). At events right after a real anchor the model is about as good as on
  real frames; the event error is built up by its own drift.
- Boxing: LPIPS late/early 4.64x [3.80, 5.53] (l326-331). Drift excess early 0.095 [0.042, 0.172] vs late 0.262 [0.126, 0.463]
  (l333-346); early is 36.2% [27.8, 44.3] of late (l354-360). About a third is there from the first steps.
- WE drifts as fast as A (Qbert LPIPS late/early 6.77 vs 6.64, l147-152 and l76-81). Averaging does not touch compounding.
Rough split used below (derived; unit caveat: a per-event-step ratio applied to card 1's window-level E share): compounding part of
the h-flagged bound = bound x (1 - early/late), per-step part = bound x early/late.

## Card 2: check-prioritised self-forcing (train the world model on its own rollouts where h flags). Exploratory.

Idea: score replay segments with h on a short imagined rollout (as SF-3). On flagged segments, train the denoiser with
autoregressive steps, so it learns from contexts made of its own outputs instead of real frames. The official trainer already has
the knob: `num_autoregressive_steps: 1` (code/config/trainer.yaml l84); the loss loop feeds each denoised frame back as context
(code/src/models/diffusion/denoiser.py l100-119). It changes what the model learns, not a re-mix of outputs, so it is not the parked
shape. The check decides where the extra training goes; no extra network.

1. **Bar:** WE (1.0x), Qbert A15 DEV mean E **0.475** (saver_atari/RESULT_a15.md l30), Boxing 0.666 (same line).
2. **CPU ceiling:** needs GPU for the real number (no saved model was trained on its own rollouts). Accounting bound: h-flagged 30% of
   windows fall to real-frame error, -40.8% [-53.1, -28.8] of WE's E on Qbert and -48.3% [-66.4, -39.3] on Boxing (job 380158, log
   l51-55, l176-180). Compounding part (the only part self-forcing targets): Qbert about 40.8 x 0.956 = **39.0** (interval ends
   nearest 0: 28.8 x 0.868 = 25.0); Boxing about 48.3 x 0.638 = **30.8** (39.3 x 0.557 = 21.9) (job 380184 l175-181, l354-360;
   derived). Same caveat as card 1: a bound on where error sits, not a reachable gain.
3. **Nearest prior result:** no project run has changed `num_autoregressive_steps`. Plain DIAMOND already trains on 1 own one-step-denoised frame per segment (steps=1 means 2 loop passes, code/src/models/diffusion/denoiser.py l95, l100, l118-119); no run has trained on longer own rollouts. The repair family
   removes weight noise, not drift: WE -24.0% vs A (RESULT_a15.md l44) but the same drift rate as A (job 380184 above). New noise
   draws change nothing (RESULT_a15.md l48-49). Self-forcing / scheduled sampling for diffusion world models is probably prior art,
   and the DIAMOND authors may have tried values above 1; no rival search yet (paper-lookup needed before approval). Nothing on disk
   shows this mechanism at about zero: the line-3 kill does not fire.
4. **MDE:** about 15.7 points (Qbert) and 10.7 (Boxing) of E change vs WE, 80% power, one-sided alpha 0.025 (95% two-sided bound; about 16.7 / 11.7 with the pick rule's 1.0-point margin, derived, as card 1 line 4): 1.43 x the half-width of the A15
   HWE-vs-WE interval, Qbert [+4.7, +26.6] (RESULT_a15.md l21), Boxing [-3.9, +11.0] (B/out/boxing_a15dev/report_a15.json
   l415-420); derivation docs/ROOT_CAUSE_IDEAS_20261108.md l121-124. Fine-tuned arms are different models, so the real MDE is
   likely larger (unmeasured).
5. **Prior odds (judgement, no data):** about 35% that self-forcing at all (uniform) lowers E vs WE beyond the MDE on Qbert DEV;
   about 10% that check-prioritised beats uniform self-forcing at the same budget (upper bound <= -1.0%), which is what the claim
   needs. Why not lower: on Qbert the event error is almost all drift (early 4.4% of late), which is exactly what this trains
   against, and WE leaves it untouched. Why not higher: the official loop feeds back a one-step denoised frame at a random noise
   level (denoiser.py l108-119), which is close to the real frame at low noise, so it may be too weak; a full 3-step sampled
   context costs more. The check may not matter: uniform self-forcing may capture all of it. Offline E has never been checked
   against agent score (ROOT_CAUSE l127-128).
6. **Compute vs SAVER 1.94x:** imagination stays at 3.0 calls per frame = 1.0x, against SAVER's 5.81 = 1.94x
   (B/out/qbert_a15dev/report_a15.json l20-29). Denoiser training grows with the autoregressive steps (code/src/trainer.py l156:
   segment length = conditioning + 1 + steps; denoiser.py l95, l100: 1 + steps loss passes, so plain DIAMOND at 1 step runs 2 and 4 steps run 5). Estimate: 4 steps on 30% of segments = about 0.7 + 0.3 x 5/2 = 1.45x denoiser training
   compute per update (est; the number of optimizer updates does not change, corrected 9 Nov from 1.9x), plus about +10% for h scoring (as card 1, unmeasured; a smoke must measure both). The uniform twin gets the same total
   autoregressive steps. A cost cut means fewer steps or fewer segments; at 1 step it is plain DIAMOND training.

**Verdict: passes the card on paper (compounding-only ceiling minus bar 39.0 > MDE 15.7 on Qbert, 30.8 > 10.7 on Boxing; the
interval ends nearest 0, 25.0 and 21.9, also clear). Build only after G1 and after Khaled + Prof. Shen approve.** Same claim issue as
card 1 (changes "regeneration", MASTER_PLAN l97; WE base, PF-4). The drift profile favours this card over card 1 on Qbert. Before any
GPU: rival search, and check whether DIAMOND reports results with more autoregressive steps. Pilot arms: check-prioritised,
uniform at matched steps, random-priority, all on base WE.

## Card 3: check-steered data collection (h as an exploration bonus in imagination). Exploratory.

Idea: add a bonus proportional to h to the imagined reward, so the actor learns to visit states where the model's own check says
its reward imagination is unsure. More real data lands there, and the world model learns what it lacks. Label-free, no extra network
(ensembles such as M2AC need extra networks, docs/LITERATURE_20261104.md l70). It changes the data, not a re-mix of outputs.

1. **Bar:** WE (1.0x), Qbert A15 DEV mean E **0.475** (RESULT_a15.md l30), Boxing 0.666.
2. **CPU ceiling:** needs GPU for the real number (no saved model was trained on other data). New data can only fix error the model
   makes even next to a real anchor (the per-step part); drift built up inside imagination stays. Per-step part of the h-flagged
   bound: Qbert about 40.8 x 0.044 = **1.8** points (most generous ends: 53.1 x 0.132 = 7.0); Boxing about 48.3 x 0.362 = **17.5**
   (39.3 x 0.278 = 10.9 at the lower ends) (jobs 380158 l51-55, l176-180 and 380184 l175-181, l354-360; derived, rough).
3. **Nearest prior result:** no project run changed data collection. Outside: Hansen & Wang already use the same flow-instability
   check as curiosity for online data collection (docs/LITERATURE_20261104.md l14, full text read 4 Nov). So the mechanism is
   published for M1, though not with h, DIAMOND or Atari score.
4. **MDE:** 15.7 (Qbert) and 10.7 (Boxing) points of E vs WE (sources as card 2 line 4). This idea can only be tested by full agent
   training runs, whose E and score both vary more across seeds, so the real MDE is larger (unmeasured).
5. **Prior odds (judgement, no data):** about 5% that it lowers Qbert E vs WE beyond the MDE, and lower still for agent score. Why:
   on Qbert the model is already near real-frame accuracy at events next to a real anchor (line 2), so more data has little to fix.
   The bonus pulls the agent off reward-seeking inside a fixed 100K-step budget, which can cost score directly. Novelty is weak
   (line 3). Boxing has room on paper, but Qbert is the bar game.
6. **Compute vs SAVER 1.94x:** about 1.0x. h comes from reward-head logits the imagination already computes, so there are no extra
   denoiser calls (3.0 per frame vs SAVER's 5.81, report_a15.json l20-29); env steps stay at 100K. The real cost is time: no offline
   pilot is possible, each arm needs full agent runs of days (at least 5 seeds per arm). A cost cut (bonus on fewer steps) only
   shrinks the effect toward plain DIAMOND.

**Verdict: kill on the card. Qbert ceiling minus bar is about 1.8 points (at most 7.0 at the generous ends) < MDE 15.7.** Boxing
alone (17.5 > 10.7, but 10.9 at the lower ends) is not enough: Qbert is the bar game, the mechanism is published (line 3) and it
needs full agent runs. Log in TODO as a CPU kill, no GPU.

## Summary (exploratory; units: points of % change in WE's E, Qbert / Boxing)

| Idea | Ceiling minus bar | MDE | Verdict |
|---|---|---|---|
| 1. SF-3 check-prioritised replay | 1.8 / 17.5 per-step part of the 40.8 / 48.3 bound (Qbert at most 7.0; Boxing 10.9 at lower ends) | 15.7 / 10.7 | Kill on the card (revised 9 Nov): replay data fixes only the per-step part (card 3 rule; job 380184), Qbert below MDE |
| 2. Check-prioritised self-forcing | 39.0 / 30.8 compounding part (25.0 / 21.9 at interval ends) | 15.7 / 10.7 | Passes on paper; build only after G1 and Khaled + Prof. Shen approve. Rival search first |
| 3. h exploration bonus (data collection) | 1.8 / 17.5 per-step part (Qbert at most 7.0) | 15.7 / 10.7 | Kill on the card (Qbert below MDE; mechanism published; needs full agent runs) |

Pickers over the saved arms: SF-2 does not kill them (oracle share 27.8% Qbert, 50.5% Boxing, above the ~10% rule;
saver_atari/RESULT_sf2.md l41), but they re-mix one run's own outputs (parked, PF-2), and the luck oracle {A, SC3, BZ3} already
gives -7.6% / -20.2% vs A (RESULT_sf2.md l44). No picker card is written.

## Chief note, 2026-11-09T00:25:27+04:00
Card 1 kill and card 2 ceiling both rest on one untested assumption: replaying real data lowers only the per-step part of the error, and self-forcing lowers only the compounding part. A better one-step model also slows drift, so card 1 may be under-rated. Treat card 1 as killed for the 13 Nov ask (card 2 is the proposal), and revive it only if a card-2 pilot shows the split is wrong.


## Lever audit (9 Nov 2026, exploratory; written before cards 4-5)

Inference-time levers against imagination error (no world-model training change), and what is tested or queued on each:
1. **Which weights generate.** Tested: WE offline -24.0% [-36.9, -10.2] E vs A on Qbert (saver_atari/RESULT_a15.md l44); every
   same-model subset re-mix on top of WE lost (docs/ROOT_CAUSE_IDEAS_20261108.md S-1, l45-59; parked by PF-2). SAVER itself regenerates
   with a 3-denoiser average: G1 not shown (saver_atari/RESULT_g1.md l20, l23). Queued: Averaged model, labels 30-34
   (saver_atari/PLAN_AGENT.md l111-112).
2. **Compute per frame.** Tested: A8 (10 Euler steps on flagged frames) killed on Boxing DEV, SV10 vs WEALL +1.21% [-1.00, +3.77]
   (saver_atari/RESULT_boxing_steps.md l3-4, l14); new-noise redraws SC3 +1.1%, BZ3 -0.6% vs A (RESULT_a15.md l48-49). Queued: DIAMOND
   6 steps, labels 20-29 (PLAN_AGENT.md l41, l73, G2 l84); More imagination, labels 80-84 (PLAN_AGENT.md l113).
3. **How the agent uses imagined steps.** Tested offline: A11 expected vs sampled reward, no change (saver_atari/RESULT_a11.md l21);
   A12 cut return, CUT10 vs S +3.1% [-9.8, +17.1], on base WE 0.682 vs 0.562 (saver_atari/RESULT_a12.md l13, l15). Queued: Truncate,
   labels 40-44 (PLAN_AGENT.md l117; code_saver2/src/saver_sampler.py l79-80 sets lambda_t = 0 on the top 10 of 32 by z), LucidWM-form
   weighting, labels 50-54 (PLAN_AGENT.md l116; saver_sampler.py l81-82, code_saver2/src/models/actor_critic.py l135-143).
4. **What the rollout is conditioned on** (context, re-anchoring to real frames). Untested: no amendment, result or queued arm (grep for
   re-anchor/restart over docs/*.md and saver_atari/*.md finds none on this mechanism). Card 4 is the lever-4 card.

Shared input for cards 4 and 5: job 381111 (cscc-cpu-p, cn-11, start 9 Nov 12:07:09 GST, exit 0; log joblogs/cc_c45_381111.out;
script docs/ceiling_cards_20261109_c45.py sha256 a8c32f97bd61da2a, job docs/ceiling_cards_20261109_c45.sh sha256 6cfc2cd0a2d30c90; commit
7d9ac20 plus these uncommitted files; A15 DEV npz, 3200 windows per game, base WE, hierarchical bootstrap 4000 draws, seed 20261108).
Job 381109 ran the same script with the accounting bound at the pooled early level instead of each run's own; it is superseded, every
other line is identical. **Unit:** the critic's training targets, the lambda-return G_k at every imagined step k (sampled reward,
critic on the imagined frames, as eval_a13.err), error |G_k - T_k| against the same return on real frames and true rewards; sign-clipped
reward points, lower is better. Sanity: step-0 E of WE 0.4748 and HWE vs WE +11.8% [+4.7, +26.6] repeat report_a15.json (log l5-6);
the segment simulation with no flags equals the bar (l9, l39). **Bar (all-target unit):** WE 0.629 per frame on Qbert, rising from 0.475
at k 0 to 0.717 at k 14 (l7); Boxing 0.856 (l37). **MDE in this unit** (1.43 x half-width of HWE vs WE, as card 1 line 4): **17.0**
points Qbert (l8), **9.7** Boxing (l38). The step-0 unit gives 15.6 / 10.6 (l6, l36), the 15.7 / 10.7 used in cards 1-3 up to rounding.
Flag rates per imagined step 31% (10 of 32, the A3.7 budget), 10%, 5%, 2%, per run. Picking the best rate on the same DEV data makes
every ceiling below optimistic.

## Card 4: check-triggered restart (lever 4). Exploratory.

Idea: when h flags imagined step t, end that branch after step t (bootstrap with the critic on frame t) and start a new branch from a
fresh real replay context in the same batch slot, so the same imagined frames go to early, accurate steps. In DIAMOND this is one
line: WorldModelEnv already resets truncated rows from fresh real contexts (code/src/envs/world_model_env.py l72-85) and the lambda
return already bootstraps at trunc (code/src/models/actor_critic.py l117-143), so restart = trunc OR flag. It differs from A12 CUT,
which discarded the frames after the cut; restart re-spends them.

**Metric (why not per-target error):** A12 showed that cut targets carry critic error, and per-target error alone hides that cost.
The card uses the **error mass over all training targets at equal imagined frames**: summed |G_k - T_k| over every target the
critic trains on, divided by imagined frames. Restart keeps one target per frame, so mass per frame counts the bootstrapped targets
at the cut, the shorter branches and the new early steps together.

1. **Bar:** WE at 1.0x, 0.629 per frame on Qbert, 0.856 on Boxing (job 381111 l7, l37); step-0 E 0.475 (RESULT_a15.md l30).
2. **CPU ceiling (job 381111):** renewal accounting, each branch a fresh window, targets to its own cut. h flags, mass vs WE on Qbert:
   +9.5% [-24.9, +42.9] at 31%, -3.0% [-23.3, +15.8] at 10%, -5.4% [-20.4, +8.6] at 5%, **-6.5% [-15.2, +0.6] at 2%** (l10-13).
   With DIAMOND's real loop (branches run back to back, the actor-critic bootstraps at every 15-step segment end, backup_every 15,
   code/config/trainer.yaml l136), the restarted branches no longer line up with segments and get extra bootstraps: h restart is
   **worse than WE at every rate, +0.9% to +12.0%** (seg-sim, l10-13). The cut costs critic error: the target at the cut step has error
   0.78-1.26 against WE's 0.53-1.13 at the same steps (l10-13). Oracle flags (true imagined reward error) reach -19.2% [-25.7, -13.2]
   (l17), -11.9% in the loop. Random restart is worse than WE on Qbert at every rate (+2.3% to +10.4%, l18-21). The brief's literal bound
   (post-flag targets set to the run's own k 0-2 level, no cut cost, no horizon loss) is -16.9% [-31.9, -3.3] at 31% (l10). Boxing: h
   -19.1% [-35.2, -11.2] at 10% (l41), loop -19.6%; random restart already gives -9.0% to -16.6% (l48-49), so on Boxing a large part is
   shorter branches, not the check. **Assumes:** fresh contexts drawn like the A15 windows; one restart per slot needs no extra
   denoiser calls; the critic and actor are the epoch-1000 ones (no training feedback); critic-target error stands in for agent score.
3. **Nearest prior result:** A12 cut the return at the first flag and threw the frames away: CUT10 vs S +3.1% [-9.8, +17.1] on base A,
   and on base WE 0.682 vs 0.562 (+21%, derived) (saver_atari/RESULT_a12.md l13, l15). Line 2 repeats that sign on Qbert: re-spending the
   frames does not pay for the bootstrap at the cut. Prior art: DIAMOND already truncates and resets at a fixed horizon; check-triggered
   early termination of model rollouts is close to MBPO-style short rollouts and to LP-DreamerV3's rejection (docs/LITERATURE_20261104.md
   l105); no rival search done.
4. **MDE:** 17.0 points Qbert, 9.7 Boxing, all-target unit (job 381111 l8, l38; derivation as card 1 line 4). Agent runs vary more,
   so the real MDE is larger (unmeasured).
5. **Prior odds (judgement, no data):** about 3% that it beats WE by the MDE on Qbert DEV. Why: the best h rate on Qbert is 6.5 points
   with no loop cost and turns positive (worse) in DIAMOND's loop; the oracle is only 19.2; A12 already lost on the same cut.
6. **Compute vs SAVER 1.94x:** 1.0x denoiser calls (3.0 per frame against 5.81, B/out/qbert_a15dev/report_a15.json l20-29); h comes
   from the reward-head logits DIAMOND already computes; resets already burn in the reward and actor-critic LSTMs. No cost cut needed.

**Verdict: kill on the card. Qbert ceiling minus bar 6.5 points (best of 4 h rates, renewal accounting) < MDE 17.0, and below 0 in
DIAMOND's loop at every rate. Even the literal no-cost bound, 16.9, is under 17.0.** Boxing passes (19.1 > 9.7) but random restart
gets about half of it, and Qbert is the bar game (rule of cards 1 and 3). Lever 4 stays open only for a version that keeps the
horizon, i.e. re-anchors the same branch to a real state; that needs real frames near imagined ones and has no CPU ceiling on disk.
Log in TODO as a CPU kill, no GPU.

## Card 5: flag-and-mask (port of LP-DreamerV3, lever 3). Exploratory.

Idea (docs/LITERATURE_20261104.md l105): zero the critic loss (optionally the actor loss) on h-flagged imagined steps; targets and
frames unchanged, 1.0x.

**Duplicate check, plainly:** not a code duplicate of a queued arm, but the same lever and the same flag-then-act family.
- Truncate (labels 40-44, PLAN_AGENT.md l117) sets lambda_t = 0 at every step in the top 10 of 32 by z (code_saver2/src/saver_sampler.py
  l79-80): the flagged step's target becomes one-step TD, earlier targets stop reading past it, and every step is still trained.
- LucidWM-form (labels 50-54, PLAN_AGENT.md l116) shrinks lambda_t smoothly by z (saver_sampler.py l81-82).
- Flag-and-mask keeps every target as it is and drops the loss on flagged steps. Signal h instead of z is not a new mechanism (Rival 1
  swaps z for h in SAVER, PLAN_AGENT.md l114).
So it is not killed as a duplicate. It is killed on its ceiling (below). If a reviewer asks for LP-DreamerV3's form, Truncate is the
closest queued answer.

**Metric:** mean error per trained target. Error mass per frame would credit masking for discarding data: a random 31% mask would
"remove" 30% of the mass with no information.

1. **Bar:** WE 0.629 per target on Qbert, 0.856 on Boxing (job 381111 l7, l37).
2. **CPU ceiling (job 381111):** h mask on Qbert: -10.1% [-25.4, +2.3] at 31% masked, -6.2% at 10%, -5.1% at 5%, -3.7% at 2% (l22-25).
   h-flagged steps hold only 37.9% of the target error at 31% of steps (l22); random holds 30.4% (l30). The error sits in earlier
   targets that read the bad step through lambda, and masking leaves those. Oracle mask (true target error): -87.7% at 31% (l26), so
   the room is real, but h does not find per-step target error. Boxing h: -10.5% [-19.5, -6.2] at 31% (l52). **Assumes:** masking only
   drops those targets' own error from what the critic fits; it ignores that the critic generalises to masked states and that LP-DreamerV3
   used under 10% masked (docs/LITERATURE_20261104.md l105), where h gives -3.7% to -6.2%.
3. **Nearest prior result:** no project run masked the loss. Same lever: A12 cut was not shown to help (RESULT_a12.md l15). Published:
   LP-DreamerV3 +9% human-normalised mean on Atari100k (DreamerV3 latents, a learned linear prior, z > 1.645; LITERATURE l105).
4. **MDE:** 17.0 Qbert, 9.7 Boxing points (job 381111 l8, l38).
5. **Prior odds (judgement, no data):** about 3% on Qbert DEV beyond the MDE. Why: best h ceiling 10.1 points, at a 31% mask that
   throws away a third of the critic's data, which line 2 does not charge for.
6. **Compute vs SAVER 1.94x:** 1.0x denoiser calls (report_a15.json l20-29); masking costs nothing; fewer value updates (31% fewer at
   the A3.7 budget).

**Verdict: kill on the card. Qbert ceiling minus bar 10.1 points (best of 4 h rates, generous metric) < MDE 17.0.** Boxing (10.5 >
9.7, lower end 6.2) is not enough: Qbert is the bar game. Not a duplicate of Truncate or LucidWM-form, but it adds no reach on lever 3
beyond them. Log in TODO as a CPU kill, no GPU.

Card 6 dropped by the chief, 9 Nov (no free-form idea).

## Summary after cards 4-5 (exploratory; points of % change vs WE; cards 1-3 in E at step 0, cards 4-5 in all-target units)

| Idea | Lever | Ceiling minus bar, Qbert / Boxing | MDE | Verdict |
|---|---|---|---|---|
| 1. SF-3 check-prioritised replay | training | 1.8 / 17.5 per-step part | 15.7 / 10.7 | Kill on the card |
| 2. Check-prioritised self-forcing | training | 39.0 / 30.8 compounding part | 15.7 / 10.7 | Passes on paper; after G1 and approval |
| 3. h exploration bonus | data | 1.8 / 17.5 per-step part | 15.7 / 10.7 | Kill on the card |
| 4. Check-triggered restart | 4, conditioning | 6.5 / 19.1 mass at equal frames (Qbert below 0 in DIAMOND's loop; random restart 9.0-16.6 on Boxing) | 17.0 / 9.7 | Kill on the card (job 381111) |
| 5. Flag-and-mask | 3, use of steps | 10.1 / 10.5 per trained target, 31% masked | 17.0 / 9.7 | Kill on the card; not a duplicate of Truncate / LucidWM-form (job 381111) |

No inference-time card passes on Qbert. The only passing card (2) changes world-model training, which Khaled wants kept out.

## Card 6: disagreement-masked imagination (dG mask, lever 3). Exploratory. 9 Nov 2026, after A16 (saver_atari/RESULT_a16.md).
Idea: each actor-critic batch imagines with the live averaged model (as Averaged, labels 30-34) and, from the same context and noise, with the
current denoiser. Per imagined step, dG = |G^cur - G^avg| (lambda-returns from each rollout's own reward head and critic values). Drop the
critic and actor loss on the top 31% of steps by dG. Label-free, no new network, inference-time for the world model.
1. **Bar:** WE (Averaged) 1.0x: per-target error 0.696 Qbert fresh (job 381253).
2. **CPU ceiling:** fresh Qbert -50.9% [-66.3, -37.2] vs WE, -49.8% vs random mask, -48.2% vs step index, all 5 runs (A16 Holm PASS, job 381253);
   DEV -44.1%. Oracle mask -87.7% (job 381111). Assumes: the critic's per-target error is what matters; dropped targets cost nothing.
3. **Nearest prior result:** none in this project masked a loss. Published: LP-DreamerV3 zeroes critic loss on flagged latent steps, +9% mean
   on Atari100k (LITERATURE l105); M2AC keeps the most-confident model samples with a trained ensemble (NeurIPS 2020).
4. **MDE:** offline 17.0 points (passes by 33.9). Agent score, 5 vs 5 Welch: SE about 342 points from G1 (half-width 820.6 at df 6.4), so about
   1130 points (26% of 4367.7) at 80% power (est). Agent noise is the binding constraint, not the offline ceiling.
5. **Prior odds (judgement):** about 25% that agent score beats Averaged by a shown margin on 5 runs. For: large, replicated, beats random and
   step controls; LP-DreamerV3 saw +9% with a weaker signal. Against: lower target error has never been shown to raise agent score here
   (Averaged 30-34 is that test); a 31% mask drops data; 5 runs detect only about 26%.
6. **Compute vs SAVER 1.94x:** 2.0x denoiser calls (two plain 3-step rollouts per batch; dG reuses reward-head and critic passes already run).
   Matched-compute comparators already queued: 6 steps (20-29, 2.0x), More imagination (80-84, 1.9x), SAVER (1.94x).
**Verdict: passes the card. Ceiling minus bar 50.9 > MDE 17.0 offline.** New shape: goes to Prof. Shen before any build (A4 draft:
docs/drafts/A4_DRAFT_dgmask.md). No code until he approves.
