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
