# Agent score with SAVER imagination (pre-registered 25 Oct 2026, before any SAVER-agent run)

Question: does an agent trained inside a SAVER world model play the real game better than one trained inside plain
DIAMOND, under the paper's Atari 100k protocol?

## Game and baseline
Qbert (headroom: paper mean 4499.3 = 0.33 human-normalised; Boxing is near its 100-point ceiling, our runs average
93.9). Baseline = our 5 reproduced Qbert runs (runs/qbert_seed0..4), compared once they are all over.

## What changes (code_saver/ = official commit 5bcd159 + one sampler; official code/ untouched)
Only the diffusion sampler used for imagination while the agent trains (WorldModelEnv). Per imagined frame:
1. Plain DIAMOND step (3 Euler steps). Free check z = mean over pixels of (D1 - D0)^2 from its own estimates.
2. Within the imagination batch (32 trajectories), the 30% of frames with the highest z are regenerated from the same
   noise with the per-step average of 3 denoisers: the current one and the two most recent saved checkpoints of the
   same run (checkpoints/agent_versions, saved every 5 epochs). Until two checkpoints exist, no repair.
Everything else is the paper's config: 100k real steps, 1000 epochs, final test of 100 episodes, epsilon 0.
One speed-only difference: torch.compile of the world-model step is off (dynamic repair subset); math unchanged.

## Runs and decision rule
5 runs (labels 0-4, random seeds as in the official code). Score = final_return_mean of the last 100-episode test.
- E1 (primary): Welch 95% interval of (SAVER-agent mean - reproduced DIAMOND mean) on Qbert. "SAVER helps the agent"
  only if the lower bound > 0; "no harm" if the interval includes 0; "hurts" if the upper bound < 0.
- Report all runs, means, SDs and the paper's numbers.
Known limitation stated up front: SAVER imagination uses ~1.9x the denoiser calls of DIAMOND during agent training;
an equal-compute agent baseline (DIAMOND with 6 Euler steps in imagination) is a follow-up if E1 is positive.

## Amendment A1 (25 Oct 2026, after two smoke runs on Boxing snapshots, before any real run)
Smoke 2 (job 341884) confirmed the repair runs (60,001 of 192,000 imagined frames = 31%) but imagination training ran
2.7 s/it vs ~0.6 s/it for DIAMOND, because torch.compile was off. Changes (speed only, same method):
- Flag = the top 10 of the 32 frames in each imagination batch by z (round(0.3 x 32); fixed size, no ties), instead of
  the batch 70th-percentile threshold.
- The plain and the repair Euler loops are compiled (reduce-overhead, static shapes); snapshot weights are copied in
  place on refresh. The official torch.compile of the reward/termination model stays on, as in DIAMOND.
Smoke 3 (job 341933, compiled, top-k): repair 60,000 of 192,000 imagined frames (31%); imagination training 1.03 it/s
vs ~1.75 it/s for DIAMOND (1.7x slower, consistent with ~1.9x denoiser calls) -> ~5.6 days per 1000-epoch run.
Approved for the 5 real runs (queue entries Qbert+SAVER:0-4).

## Amendment A2 (6 Nov 2026, Khaled: proving the method is top priority; written before seeds 1-4 report)
Seed 0 is known (6046.0). Seeds 1-4 are not. Two arms added on Qbert, 5 runs each, same protocol, new seeds:
- Random flags (labels 10-14): same regeneration and same compute as SAVER, but the 10 of 32 frames are random. Tests whether the check matters.
- DIAMOND 6 steps (labels 20-24): no SAVER, 6 Euler steps in imagination. Equal compute (2x vs SAVER ~1.9x denoiser calls).
Decision, Welch 95% interval on final_return_mean, no extra seeds added after looking:
- G1: SAVER minus DIAMOND 3 steps (reproduced, mean 4367.7), lower bound > 0. This is E1, unchanged.
- G2: SAVER minus DIAMOND 6 steps, lower bound > 0.
- G3: SAVER minus random flags, lower bound > 0.
"SAVER works on Qbert" only if G1, G2 and G3 all pass. If G1 and G2 pass and G3 fails, the gain comes from regeneration, not the check. If G2 fails, spending the compute on steps is as good. Five seeds per arm has low power: an interval that includes 0 means not shown, not no effect. Other games only after this gate. Arms run from code_saver/; seed 0 and the four running SAVER runs use their own src copies and do not change.


## Amendment A3 (drafted 6 Nov 2026 17:50 GST; filing time and sha256 in docs/RUNS.md)

Reason: Khaled, 6 Nov: proving the method on Qbert is top priority, with 1.5 months for experiments. A review found that A2 leaves G3 too weak at 5 runs, has no rule for a dead run or a second game, and does not name the added arms. Only this text binds. Numbers marked est are hand estimates.

### A3.0 What was known when this was written
- Run 0 is known: 6046.0, 100 episodes. It was known when A2 was written and when this text was written. Its direction therefore shaped these choices. G1 is safe, because it was registered on 25 Oct (E1), before any SAVER agent run. G2, G3 and this amendment came after run 0, so every G2 and G3 result is also reported without run 0.
- Runs 1-4 have no final score at filing.
- **Interim returns exist.** Runs 1-4 and the other running labels write test returns (4 episodes, every 10 epochs) to `logs/dmd_qbertsaver_*` and to offline wandb. **The author of this text did not open those logs.** So this text is blind only in that narrow sense:
  - A review agent's grep showed it 4 lines of one running SAVER run's episode returns. It stopped, did not repeat the values, and used them in no finding.
  - Other agents read those logs for checkpoint names and step counts, and report that they read no interim test score.
  - Watch sessions read those logs for epoch and NaN lines. This author cannot vouch for what those lines showed. No record says that anyone looked at returns.
- **The second-game order was written with offline results known.** The check had already failed on Krull (M1 on worst-LPIPS windows, 0.536 [0.494, 0.576]) and reached only 0.586 on imagined reward error (A10). The four games were fixed on 23 Oct with no score seen. No offline check result exists for CrazyClimber or Assault, so the order does not rest on one. The reason given is in A3.6.
- From now on no watch, script or session prints return lines for any gate label, and final scores are read only as A3.2 allows.

### A3.1 Corrections to earlier text
- **Say runs, not seeds.** `common.seed` is ignored: `trainer.py:48` calls `set_seed(torch.seed() % 10 ** 9)`. Labels 0-29 name runs and do not set the random state. No run can be repeated exactly. Runs that share a label number across arms are not pairs. This replaces "random seeds as in the official code".
- **"Saved every 5 epochs" is wrong for the repair checkpoints.** The two repair checkpoints are the two newest files in `agent_versions`: the latest epoch plus the last multiple of 5. Their ages are 1 epoch and 2-6 epochs. Repair starts at epoch 7. The code stays as it is, so this is the method as run.
- **Replaces A2's reading of a failed gate.** "If G1 and G2 pass and G3 fails, the gain comes from regeneration, not the check." and "If G2 fails, spending the compute on steps is as good." are withdrawn. E1's "no harm" if the interval includes 0 is withdrawn too. A gate that is not passed means **not shown**. It never means no effect, and it never means "as good". "As good" would need a margin fixed in advance, and none is fixed.

### A3.2 Fixed Qbert design
| Arm | Labels | Runs | State |
|---|---|---|---|
| SAVER | 0-9 | 10 | 0 done, 1-4 running, 5-9 new |
| Random flags | 10-19 | 10 | 10-14 per A2, 15-19 new |
| DIAMOND 6 steps | 20-29 | 10 | 20-24 per A2, 25-29 new |
| DIAMOND 3 steps | reproduced | 5 | done, mean 4367.7 |

- The design is unconditional. All 30 runs finish whatever any run shows, and only the last read date in A3.8 can cut one off. No score starts, stops or adds a Qbert run.
- **No more runs on these arms after this.** This replaces A2's "no extra seeds added after looking". Labels 5-9, 15-19 and 25-29 were added after run 0 was known and before runs 1-4 reported, and they run whatever runs 1-4 show.
- No stage 2 and no sequential rule. There is one allowed look: G1, when labels 0-4 finish, used only for the lane rule in A3.8. Final scores of labels 5-29 stay unread until each of them has a final score or is a listed drop. Until then tools show only `RUN OVER` for them.
- Labels 5-29 run from frozen `code_saver/`. Labels 0-4 keep their own src copies. Their sampler lacks the random-flag lines, which do nothing when the flag is unset.

### A3.3 Gates (primary test unchanged)
Score = `final_return_mean` of the last 100-episode test. Test = Welch 95% interval. A gate passes only if its lower bound is above 0.
- **G1:** SAVER labels 0-4 minus the 5 reproduced runs. This is E1, as registered on 25 Oct. Labels 5-9 are not in G1.
- **G2:** SAVER labels 0-9 minus DIAMOND 6 steps labels 20-29, 10 vs 10.
- **G3:** SAVER labels 0-9 minus random flags labels 10-19, 10 vs 10.
"SAVER works on Qbert" only if all three pass. That claim has one route, so no multiple-test correction applies to it. If regeneration helps and the check does not, only G3 protects the claim: about 2.5% false positives, and up to about twice that if scores are two-humped (est). The rescue in A3.7 is a second route to a check-based method, so it stays exploratory until it passes its own second game. G1 may be computed when labels 0-4 finish. Its only use before the other arms finish is the lane rule in A3.8.

### A3.4 Sensitivity and reporting (none of this can pass or fail a gate)
- All gates again without run 0, and an exact permutation test.
- A gate that passes with run 0 and fails without it is worded "passes only with run 0, a score known before this design was fixed". It is never reported as "SAVER works" without that caveat.
- Every run shown, with means, SDs and paper numbers.
- Report-only: SAVER labels 0-9 vs the 5 reproduced runs.
- Multi-game table: raw values per game. With 3 or more games, also mean and IQM of human-normalised score, with stratified bootstrap 95% intervals. No pass or fail on these.

### A3.5 Dead-run rule
A run that dies is rerun under the same label: resume from its last good checkpoint, or start again if none is usable, moving the old folder aside. **Never exclude a run on its score.** Every drop, restart from zero or lost checkpoint is listed in `docs/RUNS.md` and in the paper.
- A first-strike rerun of a Qbert label goes to the queue head.
- If a label cannot finish after two strikes, stop and ask about the cause, then restart it from zero once under the same label. If that also fails, it is a listed drop. No new label ever replaces it.
- Gates are read when every label has a final score or a listed drop, and no later than the last read date in A3.8. A label with no final score on that date is a listed drop, and no score decides which labels those are. A score that lands after that date is reported and used by no gate.
- A gate is read only with at least 8 final scores per 10-run arm, and at least 4 of labels 0-4 for G1. Below that the gate is reported as not shown.

### A3.6 Second game
- New rule for agent score: a claim needs Qbert and one second game. This is by analogy with `saver_atari/PLAN.md` A10-A12, where "both games" meant Qbert and Krull in offline tests. `saver_atari/PLAN.md` A3 named those two as the confirmatory games.
- **Order: CrazyClimber, Assault, Krull.** This replaces Krull as the second game. Reason: in DIAMOND's step table CrazyClimber and Assault lose score when steps drop (99167.8 to 87233.0; 1526.4 to 782.5), and Krull gains (9105.1 vs 8610.1), so frame quality seems to limit Krull less. Krull's offline failure was known when this was written (A3.0). The second game is the first in this order whose DIAMOND reproduction passes the rule in the root `PLAN.md` A7 and whose arms can run. A game may be skipped only for a reason that does not depend on its SAVER score: reproduction failed, or no capacity. The skip is written down before any of its arm scores exists. If Krull arms run, they are reported.
- The second game must pass **G1, G2 and G3**, same test, 5 runs per arm: SAVER labels 0-4, random flags 10-14, 6 steps 20-24, against its 5 reproduced runs. 5 vs 5 is low power (est: on CrazyClimber one test needs an observed gap of about +18%, and passing all three at 80% power needs a true gain of about +30%).
- Only that one game counts for the claim, so no correction applies. A later game is extra evidence and cannot rescue a failed second game.

### A3.7 Added arms, all on Qbert, 5 runs, new runs, from `code_saver2/` unless stated
Every new label needs its own `case` line first, because an unknown label silently runs full SAVER. Each arm has a smoke before its runs. Rivals are estimates: a two-sided 95% Welch interval against SAVER labels 0-9, with no Holm test and no pass or fail. If a rival's interval lies above SAVER, that is reported as it is, and the method changes only by a new amendment with new runs.

- **Averaged model, labels 30-34 (1.0x denoiser calls).** No check. At the start of each actor-critic phase, imagination uses one denoiser whose weights are the recency-weighted mean of the current model and every file then in `agent_versions` (up to 12: the last 11 multiples of 5 plus the latest epoch; w proportional to 0.8^(age / 5 epochs), as in `saver_atari/PLAN.md` A6). Training weights do not change. Offline WE averaged epochs 950..1000 of a finished run. This arm spans the same 50 epochs, but it moves with training.
- **G4 (estimate, separate from the gate):** SAVER labels 0-9 minus Averaged model. Lower bound above 0: SAVER is shown ahead. Upper bound below 0: Averaged is shown ahead. Interval includes 0: "no difference shown", worded as a win for neither side. SAVER costs ~1.9x and Averaged 1.0x, and both costs are stated beside the result.
- **More imagination, labels 80-84 (exploratory, not a gate).** Runs from `code_saver/`, config only: DIAMOND 3 steps with `actor_critic.training.steps_per_epoch=760` (400 by default; first epoch unchanged). Each actor-critic step imagines 32 x 15 frames, so this gives about 1.9x imagined frames and 1.9x actor-critic updates. No SAVER. Reported as a second way to spend the same compute, with the same interval against SAVER as the rivals. If that interval lies above SAVER, "at equal compute" in the claim narrows to "against extra denoising steps", and the paper says so.
- **Rival 1, SAVER with h, labels 60-64 (~1.9x).** Same regeneration, flags top 10 of 32 by reward-head entropy on the imagined frame. Reading h must not advance the reward model's hidden state.
- **Rival 2, Retry, labels 70-74 (about 2.9x, stated as it is).** Flag the top 10 of 32 by z and regenerate them with the current 3-denoiser average. The threshold is the 70th percentile of z in the current batch, recomputed every batch, so it follows the model as it trains and needs no DEV data. Any regenerated frame still above the threshold gets a second try with **new noise**. At most 2 tries; keep the try with lower z. z for a regenerated frame comes from the current denoiser's own estimates inside the repair loop, so the scale matches and no extra call is made. Shapes stay static, so both tries are always paid. No arm matches this compute, and the paper says so. For that reason Retry stays an estimate and cannot enter the rescue.
- **Rival 3, LucidWM-form return weighting, labels 50-54 (1.0x).** No regeneration. Trust tau_t = min(1, median(z in batch) / z_t). lambda_t = lambda x tau_t inside the lambda return, compounding along the rollout. Fixed now, with no setting to tune. LucidWM's trust head cannot port to DIAMOND, so this is the same form with our signal, and the paper says so.
- **Rival 4, Truncate, labels 40-44 (1.0x).** Stop the lambda return at the first flagged step (top 10 of 32 by z). Unequal compute is stated beside the result.
- **Baseline alarm, labels 90-94 (1.0x, last priority).** DIAMOND 3 steps from `code_saver/`, run in the same weeks as the arms, to alarm on any shift against the reproduced batch. Report-only.

**Rescue rule, used only by outcome 2 in A3.9.** SAVER with h is the only candidate. It uses labels 60-64 if none of those runs has reported before the Qbert gate is read, otherwise new labels 65-69. It is compared with random flags labels 10-19, DIAMOND 6 steps labels 20-29 and the 5 reproduced DIAMOND 3-step runs, each by one-sided Welch at 0.025. All three must pass.
A pass is exploratory and carries no claim. G3 and this rule each spend 0.025, so the Qbert-only false-positive rate for "a check-based method works" is up to about 5% (est). h becomes a claim only if it also passes the A3.6 gate on the second game: 5 new h runs, labels 60-64 of that game, against that game's random flags, 6 steps and reproduced runs.

### A3.8 Capacity, lanes and cuts
- Capacity = epochs done by all lanes in the last 7 days divided by nominal epochs for the GPUs held (7.1 ep/h SAVER class, 10.5 ep/h 3 steps). It is re-measured each Friday. Dates are given at 50% and at 43%, the whole-run mean of SAVER runs 0-4 at filing (est).
- No Qbert label waits for anything except its turn in `docs/queue.txt`.
- **Priority, top first. Capacity cuts from the bottom, never by score. Items 1, 2 and 5 are never cut:**
  1. The 30 Qbert runs.
  2. CrazyClimber reproduction.
  3. Averaged model.
  4. More imagination.
  5. Assault reproduction.
  6. CrazyClimber arms.
  7. SAVER with h.
  8. Retry.
  9. LucidWM-form.
  10. Truncate.
  11. Baseline alarm.
  12. Anything else, including Assault and Krull arms and Averaged on other games.
- **Lane rule.** This replaces A2's "Other games only after this gate". When no Qbert label is left to start, free lanes take items in this order, before the gate is read. CrazyClimber arms start only if G1 has passed; otherwise they are skipped. They are analysed only after the Qbert gate passes. If it does not pass, they are reported and carry no claim.
- **Outcome 2.** h labels go to the queue head. Unstarted CrazyClimber SAVER labels 0-4 are removed, because outcome 2 allows no new game for SAVER. Unstarted CrazyClimber random-flag and 6-step labels stay behind h, for the rescue's second game. Running labels finish.
- **Outcomes 3-6.** Unstarted CrazyClimber arm labels are removed. Running labels finish.
- Assault and Krull arms start only if every item above them is finished or running and they can end by 21 Dec.
- **Start limit.** No new run starts after 21 Dec 2026, with these exceptions: Qbert labels 0-29; CrazyClimber and Assault reproduction; CrazyClimber arm labels if G1 passed; rescue labels under outcome 2, whose Qbert labels must start by 27 Dec. An excepted run starts only if it can end by the last read date at the latest Friday capacity.
- **Overrun.** Runs already started on items 1-6, and reruns of dead runs, may finish by the last read date.
- **Last read date: Sun 10 Jan 2027.** All gates are read by then (A3.5). At 50% capacity the rescue, second game included, can just end by then. At 43% it cannot, so it stays exploratory (est).

### A3.9 Outcomes: one action for each result
Each gate is Welch 95%, one-sided 0.025. "No" means not shown.

| # | G1 | G2 | G3 | Reading | Action |
|---|---|---|---|---|---|
| 1 | yes | yes | yes | SAVER works on Qbert | Second game, A3.6 |
| 2 | yes | yes | no | SAVER is ahead of 3 and 6 steps; not shown against random flags | No new game for SAVER. Rescue rule, A3.7. A G3 miss alone does not stop the project |
| 3 | yes | no | yes | Ahead of random flags and of 3 steps; not shown against plain steps | No new game. Report with Averaged and More imagination. A lower budget such as 3 of 32 is exploratory only, with no route to a claim |
| 4 | yes | no | no | SAVER is ahead of 3 steps; not shown against 6 steps or random flags | No new SAVER arms. Report with Averaged and More imagination |
| 5 | lower bound <= 0 and upper bound >= 0 | any | any | Not shown vs DIAMOND 3 steps | No new SAVER arms. Labels 0-29 still finish. Report plainly |
| 6 | upper bound < 0 | any | any | SAVER hurts the agent | As 5, and find out why |

G2 or G3 with an upper bound below 0 is worded "shown behind" 6 steps or random flags, in any row. On outcome 2, a G3 upper bound below 0 also cancels the rescue.

No failed gate is rescued by a new setting, a new subset or more runs. A second game that does not pass all three leaves a Qbert-only result.

### A3.10 Offline job, report-only
One short job, read by no gate: on finished Qbert, Krull and Boxing runs, score frame-level top 10 of 32 per imagined step, with the repaired frame kept in the context and recent checkpoints (1000, 995, 990, the nearest kept to the agent's pair), against DIAMOND and against random 10 of 32. Report LPIPS and reward error with intervals. Only final checkpoints are kept, so this does not test a model still in training, and the report says so. The automatic offline SAVER evaluation in `job_atari.sh`, which runs in the job that finishes a game's 5th run, stays on for CrazyClimber and Assault. It is report-only and cannot change the A3.6 order.

### A3.11 Code rules
`code_saver/` is frozen before any new-arm code is written. The record is the sha256 of every `*.py` under `code_saver/src/`, taken before label 14 starts and kept in `docs/RUNS.md`. Fresh starts write temp folders beside `src/`, so a whole-folder hash cannot hold. New code goes in `code_saver2/`. Each run's record names its arm, flags, code folder and sha256, plus its GPU type. Job scripts change only by replacing the file, never in place.

### A3.12 Unchanged
A1 and A2 otherwise stand. Protocol, games named in the root `PLAN.md` A7, 100k real steps, 1000 epochs and the 100-episode final test do not change. Runs 1-4 keep their own src copies.


## Amendment A4 (9 Nov 2026, chief decision under Khaled's full delegation; written before any A4 code or run exists) - disagreement-masked imagination
Why: A16 (saver_atari/PLAN.md, RESULT_a16.md) passed offline on DEV and on a fresh block: masking the 31% of imagined steps where two
versions of the same world model disagree most on the return cut critic-target error by 50.9% [37.2, 66.3] vs the averaged model, and
beat random and step-index masks (Holm). G1 is not shown (A3.9 outcome 5), so this is a new method, tested here against its own controls.
Nothing in A3 changes: G1-G4, labels 0-94 and their reads stand.

A4.1 Arms, Qbert, 5 runs each, new labels, code_saver2/ (arm smoke first, own `case` lines):
- **dG mask, labels 100-104 (2.0x denoiser calls).** Imagination exactly as Averaged (labels 30-34). A second, shadow rollout with the
  current denoiser from the same start, the same actions and the same diffusion noise (CUDA RNG state restored), with its own reward-model
  and critic LSTM states (reset and burnt in like the main ones). Per step dG = |G^shadow - G^main|: lambda-returns (gamma, lambda, end,
  trunc and bootstraps as the trained return) from each rollout's expected reward p(+1) - p(-1) and its own critic values. In each
  actor-critic batch (32 x 15 steps), the top 31% of steps by dG (round(0.31 x 480) = 149) get no actor and no critic loss. The entropy
  term and everything else are unchanged.
- **Random mask, labels 105-109 (1.0x).** As dG mask, but the 149 masked steps are drawn at random and there is no shadow rollout.

A4.2 Tests, each Welch 95% two-sided interval, one-sided alpha 0.025, Holm across G5 and G6; an interval that includes 0 is "not shown":
- **G5 (primary):** dG mask (100-104) minus Averaged (30-34).
- **G6:** dG mask minus random mask (105-109).
- Reported, no gate: dG mask vs reproduced DIAMOND 3 steps (5 runs), vs 6 steps (20-29, about equal compute), vs More imagination (80-84),
  vs SAVER (0-9); random mask vs Averaged. Costs stated beside each.
- A G5 and G6 pass is a Qbert claim: "masking imagined steps where the model and its own average disagree raises agent score". It extends
  to another game only through 5 + 5 + 5 new runs there under a later amendment.

A4.3 Priority (replaces A3.8 items 2-3; everything else keeps its order): after the 30 Qbert labels 0-29, the next lanes take Averaged
30-34, dG mask 100-104 and random mask 105-109 interleaved (30, 100, 105, 31, 101, 106, ...) so the three arms train in the same weeks;
then CrazyClimber reproduction, then the A3.8 list from item 4. A3.8 cuts never apply to these 15 runs.

A4.4 Read when all 15 are over (est. 1-3 Dec 2026); method and results lock Fri 4 Dec 2026 (docs/TODO.md). Same dead-run rule as A3.5.
Masking rate 31% is the A16 pick; no other rate is run. Prior art cited in the paper: M2AC, STEVE, LP-DreamerV3 (docs/LITERATURE_20261104.md).

## Amendment A4.5 (15 Nov 2026 18:20 GST, chief decision under Khaled's delegation; written before any of labels 30-34, 100-109 starts)
Priority only; arms, labels, code, gates and reads are unchanged. G1 read outcome 5 (RESULT_g1.md), so labels 0-29 are report-only
(A3.9 row 5: they still finish). The 15 A4 runs now go ahead of the 0-29 labels that have barely started: queue order becomes
15, 5 (both >97% done), then 30, 100, 105, 31, 101, 106, 32, 102, 107, 33, 103, 108, 34, 104, 109 (A4.3 interleave kept), then
18, 28, 8, 27, 19, 29 (each <11% done), then the rest unchanged. Labels already training keep their lanes. Reason: the A4 read is the
deciding test for the paper and moves from mid-Dec (est) to early Dec (est); all of 0-29 still end before the 21 Dec stop (est).
No run is cut and nothing is chosen by score. Applied by job_reorder_20261115.sh under the queue lock.

## Amendment A4.6'+A4.7 (filed 2026-11-16T12:38 GST, chief under Khaled's delegation, FINAL_PLAN step 2; written before any of labels 30-34 or 100-109 reports, and before any label named here starts) - more power for A4, one read
Why: A4 at 5 v 5 with Holm can only detect a gain of about +21-26% over Averaged (docs/plan_20261116/board_stats.md, section 2; P(pass)
~10%, guess). At 15 v 15 the MDE is about 10-12% (SD 400-500). No A4 score exists; nothing here is chosen by score.
A4.6'.0 Branch from A16n (saver_atari/RESULT_a16n.md): A16n is ON SPEC (job 410908): the live dG with independent shadow noise passes the A16 DEV rule (-41.6% [-55.8, -28.7] vs WE on DEV, -48.1% fresh). So labels 100-104 stay the A4 dG arm as run, and the new dG labels run the same code (code_saver2 as for 100-104, compile on, independent shadow noise) so all 15 are one arm. A4.1's words "the same diffusion noise" are corrected to the live form; the deviation stays logged (docs/RUNS.md 16 Nov 00:37).
A4.7.1 Arms and labels (Qbert; arm code as A4.1 unless stated; job_arms.sh gets the new case lines before any of them starts):
- dG mask: 100-104 and 110-119 -> 15 runs.
- Averaged: 30-34, 35-39, 130-134 -> 15 runs.
- Random mask: 105-109, 120-124 -> 10 runs.
A4.7.2 Tests: G5 = dG mask minus Averaged, G6 = dG mask minus random mask, Welch 95% two-sided, one-sided alpha 0.025, Holm across G5
and G6, exactly as A4.2 but on all runs of each arm that are over. A pass is still a Qbert-only claim. The 5 v 5 read of A4.4 is replaced:
there is no read at 5 v 5, and the 5 v 5 numbers are never computed on their own.
A4.7.3 Start order and cut (by date, never by score): the queue head becomes the remaining A4 labels in this fixed order:
32 102 107 33 103 108 34 104 109 (as now), then 110 35 111 36 120 112 37 113 38 121 114 39 115 130 122 116 131 117 132 123 118 133 119 134 124 (dG and Averaged in pairs, a random-mask label after every second pair), then the rest of the queue unchanged (18 28 8 27 19 29, CrazyClimber, ...). Any label not started by Tue 1 Dec 2026 00:00 GST is not run and is listed as "not started (date cut)".
Each gate then uses whatever started (minimum 10 per arm for G5; G6 is read with what started). If an arm has fewer than 10 started,
G5 is reported as "underpowered, not shown" whatever its interval.
A4.7.4 One read, when every started A4 label (dG, Averaged, random) is over (est. 9-15 Dec): gate_qbert.py extended by a dated script
change committed before the read. G4 (SAVER minus Averaged, A3) moves to the same read and uses all Averaged runs that are over.
A4.7.5 Blinding until that read: for labels 30-49 and 100-134 RUNS.md, watches and reports show only RUN OVER; no final_return_mean,
no return line, no wandb value is opened or quoted anywhere (job scripts, chats, decks). Same dead-run rule as A3.5.
A4.7.6 Report-only labels 0-29, 40-94 and the CrazyClimber/Assault reproductions keep their queue places after the A4 labels and may
end after 21 Dec (A3.8 exception, PLAN_AGENT.md:143-145). Running runs are not paused (CLAUDE.md: running runs are not touched); the date
cut absorbs any shortfall. GPU type per run is logged in docs/manifests (A3.7).
A4.7.7 No confirmatory A5. A z-mask (plan B) may run only as an exploratory, report-only arm if lanes sit idle after 1 Dec, under its own
dated amendment with a passed fresh offline block. Compute: dG mask 2.0x denoiser calls vs SAVER 1.94x; Averaged and random mask 1.0x.

## Amendment A4.8 (filed 2026-11-27T00:30 GST, chief under Khaled's delegation; written before any of labels 40-44 or 50-54 starts or reports) - rivals earlier in the queue
Why: the paper's novelty rests on the signal, not the action. The closest prior forms are step skipping/truncation (LP-DreamerV3,
M2AC) and trust-weighted returns (LucidWM) (docs/novelty/NOVELTY_REPORT_A4_20261120.md, docs/LITERATURE_20261104.md 20 Nov). The
pre-registered rivals that answer "how is this different from X" are Truncate (labels 40-44) and LucidWM-form (labels 50-54), A3.8
items 10 and 9, which under the 7-GPU cap (Khaled 23 Nov) would likely not start before late December. Nothing here is chosen by score:
no rival, SAVER-h, Retry, More-imagination or reproduction label has started, and no score beyond G1 (labels 0-4) has been read.
A4.8.1 Queue order (replaces A3.8 items 2 and 4-10 for start order only; A4.7.3 and the A4 date cut are unchanged): after the A4 labels
and the remaining Qbert labels 0-29, lanes take LucidWM-form and Truncate interleaved 50 40 51 41 52 42 53 43 54 44, then the rest of
the queue unchanged (CrazyClimber reproduction, More imagination, Assault reproduction, SAVER with h, Retry, Baseline alarm).
A4.8.2 Nothing else changes: arms, code (job_arms.sh cases 4[0-4], 5[0-4], smokes passed 7 Nov, job 376407), tests (two-sided 95% Welch
estimates against SAVER labels 0-9 as in A3, report-only, unequal compute stated), blinding (labels 40-49 show only RUN OVER until the
A4.7.4 read), the A3.8 start limit and its exceptions (A4.7.6). CrazyClimber and Assault reproduction are never cut (A3.8) and may end
after 21 Dec. The rescue rule (outcome 2: h labels 60-64 to the queue head) still applies at the gate read.

## Amendment A4.9 (filed 2026-11-27T01:00 GST, chief under Khaled's delegation; written before any blinded score is read) - decision tree frozen
docs/plan_20261127/DECISION_TREE.md fixes, before the A4.7.4 read, the paper claim, venue and next step for each outcome (O1-O5) and four
exploratory report-only explanation checks run at the read whatever the outcome (E1 Averaged minus reproduced DIAMOND; E2 G6 beside G5;
E3 upper interval bounds for every gate not shown; E4 offline effect vs reward-event share per game). It changes no arm, label, gate,
test, threshold, queue place or blinding rule. sha256 of the file is in the commit job log (joblogs/a49_commit_<id>.out).
A4.9 note (2026-11-27T00:35 GST): filing times in the A4.8 and A4.9 headings were estimates; the true times are the commits, A4.8 58375f9 at 00:26 and A4.9 fbcd5d7 at 00:31 GST (docs/RUNS.md). Both precede any start or read they govern.

## Amendment A4.10 (filed 2026-11-27, see commit time in docs/RUNS.md; chief under Khaled's delegation, Khaled "go" 27 Nov; written before any Krull agent run with these arms exists and while every A4 Qbert score is blinded) - second game for A4 now: Krull
Why: a method shown on one game is the standard reviewer objection, and the A3.8 rule "second game only after Qbert passes" no longer
fits before the ICML 2027 deadline once the A4 read moved to 9-15 Dec (A4.7) and the GPU cap fell to 7 (Khaled 23 Nov). Krull is chosen
because DIAMOND is reproduced there (RESULT_krull.md, 8344.8 vs paper 8610.1) and the frozen dG mask passed offline there (RESULT_a16k.md,
filed and read before this amendment). No Qbert A4 score has been read; nothing here is chosen by an agent score.
A4.10.1 Arms (code exactly as A4.1/A4.7, job_arms.sh cases unchanged, GAME=Krull, run dirs runs/krull_saver_seed<label>): dG mask labels
100-104, Averaged 30-34, random mask 105-109: 5 runs each. Baseline: the 5 reproduced Krull DIAMOND runs (report-only, official code).
A4.10.2 Tests (one read, when all 15 are over): K5 = dG mask minus Averaged, K6 = dG mask minus random mask, Welch 95% two-sided,
one-sided alpha 0.025, Holm across K5 and K6. 5 v 5 detects only large gains (about +-15%): a pass replicates G5/G6 on a second game;
an interval that includes 0 is "not shown on Krull", never "no effect". Report-only: dG mask and Averaged each minus reproduced DIAMOND.
A4.10.3 Queue: after the remaining Qbert labels 0-29 and before the A4.8 rivals, interleaved Krull+SAVER:100 30 105 101 31 106 102 32 107
103 33 108 104 34 109. Smoke first: one smoke per arm on Krull (job_krull_a410.sh, snapshots from the reproduced Krull run 0); the queue
items are added only if all three smokes pass and code_saver2 is not stale (no rebuild, so running Qbert arms keep their tree).
A4.10.4 Blinding as A4.7.5: Krull labels show only RUN OVER until their read. GPU cap 7 unchanged. No other game, arm or label changes.

## Amendment A4.11 (filed 2026-11-27, commit time in docs/RUNS.md; chief under Khaled's delegation; written while every A4, Krull and rival score is blinded) - fixes from two independent pre-read audits
Source: a hostile-reviewer audit and a methodology audit run with no project context on 27 Nov (docs/plan_20261127/PUBLICATION_AUDIT.md).
Nothing here is chosen by score. Started counts on 27 Nov 01:30 (run folder has checkpoints/info_for_import_script.json): Averaged 9
(30-38), dG mask 9 (100-104, 110-113), random mask 6 (105-109, 120). Queue head 36 112 121 114 39: under A4.7.3 only about three new
pops happen before 1 Dec, so dG and Averaged would stay at 9 and G5 would be "underpowered, not shown" by rule.
A4.11.1 Start order: the queue head becomes 114 39 121 36 112, then the rest unchanged (114 and 39 are unstarted; 36 and 112 are already
started and only resume). Done by job_a411.sh under the queue lock.
A4.11.2 Date cut: 1 Dec 2026 00:00 GST as A4.7.3, except: if at that time dG mask or Averaged has fewer than 10 started, the cut moves to
the moment both reach 10, at the latest Fri 4 Dec 00:00 GST. "Started" = checkpoints/info_for_import_script.json exists, judged by its
file time against the cut. Random-mask labels not started by the (possibly moved) cut are not run. At the cut a job removes every
unstarted A4 Qbert label from docs/queue.txt and records the started set in RUNS.md.
A4.11.3 Gate script rules (gate_a4.py to be changed by a dated commit before the read): n for the minimum-10 rule counts started labels
(dead-run drops per A3.5 do not change it); labels started after the cut are excluded; if G5 is underpowered it leaves the Holm family,
no Holm step opens, and G6 is reported alone at one-sided 0.0125 and labelled exploratory. The deciding interval for the first Holm step
is the 97.5% two-sided Welch interval (printed beside the 95%). Sensitivity (report-only, as A3.4): exact permutation test for G5 and G6;
a table of resume count and GPU type per run, and G5/G6 re-estimated with resume count as a covariate.
A4.11.4 Pre-stated power: at 10 v 10 with Holm, 80% power needs a true gain of about 1.48 SD (about 13-22% of the reproduced Qbert mean
for SD 376-660 points); G6 at 10 v 7 about 1.67 SD. An interval that includes 0 is "not shown" and is never read as a small effect.
A4.11.5 Erratum to docs/plan_20261127/DECISION_TREE.md (A4.9): rows O2 and O3 are withdrawn. G1 is not shown (RESULT_g1.md), so under
A3.3/A3.9 no SAVER method claim is possible; G2 and G3 are report-only. The only route to a method claim is O1 (G5 and G6 pass, Holm),
plus K5/K6 as its replication, so the paper-level false-positive rate for "a method works" is 2.5% on Qbert. "At matched compute" is
withdrawn: dG mask costs 2.0x denoiser calls and its controls 1.0x; every result states its compute beside it.
A4.11.6 Krull (A4.10): Krull is the only replication game; its 15 runs finish whatever Qbert shows; no later game can count for the claim;
the paper discloses that Krull was chosen after the offline A16k pass. Krull labels join the A3.8 start-limit exceptions (may start and
end after 21 Dec); the Krull read happens when every started Krull label is over; an arm with fewer than 4 started is "underpowered, not
shown". Restated power: at 5 v 5 with Holm, 80% power needs a true gain of about 20-23% (SD 847 points, RESULT_krull.md).
A4.11.7 Blinding record (M8): label 30's single non-finite log value was identified on 20 Nov as the wandb end-of-run summary value of
denoiser/loss_denoising (RUNS.md:290). The record does not show whether neighbouring summary lines were displayed; this cannot be fully
verified and is disclosed. A4.8, A4.10 and this amendment were written without any final_return_mean of labels 5-49, 100-134 or Krull.

## Amendment A4.12 (filed 2026-11-27, commit time in docs/RUNS.md; chief, Khaled "go" 27 Nov; written while every A4, Krull, More-imagination and rival score is blinded) - priorities for an ICML 2027 submission finished by 20 Dec
Why: the venue is ICML 2027 only (abstract 14 Jan, paper 22 Jan 2027 AoE; Khaled wants the paper done by 20 Dec). Two audit weaknesses need
runs: one trained game (fix: Krull, A4.10) and no compute-matched control for the 2.0x dG mask (fix: More imagination, labels 80-84, A3:
plain DIAMOND from code_saver with actor_critic.training.steps_per_epoch=760, about 1.9x imagination; smoke passed 7 Nov, job 376407).
Report-only work moves behind them. Nothing is chosen by score; no label is removed.
A4.12.1 Queue order after the A4 Qbert labels (which keep A4.7.3/A4.11 order and cut): Krull labels (A4.10 order) with More imagination
interleaved (three Krull, then one of 80-84), then the remaining Qbert labels 0-29 (report-only since A4.11.5), then the A4.8 rivals,
then everything else in its current order (CrazyClimber and Assault reproduction, h 60-64, Retry 70-74, alarm 90-94). Done by
job_a412.sh under the queue lock after the A4.10 queue job.
A4.12.2 New report-only estimate G7 = dG mask (Qbert, all started) minus More imagination (80-84), Welch 95%, game points and (%), read
with A4.7.4; not a gate. More imagination joins the A3.8 start-limit exceptions. GPU cap 11 while the group member does not need more
(Khaled 27 Nov).
A4.12.3 If F3 is used (Khaled 27 Nov: allowed): writing ends 20 Dec; runs already pre-registered and started may finish until 10 Jan 2027;
their tables are filled only by the committed gate scripts, with no change to text claims beyond what the decision tree fixes.

## Amendment A4.13 (filed 2026-11-27, commit time in docs/RUNS.md; chief; written while labels 20-29 and all A4 scores are blinded) - an equal-compute estimate that already runs
DIAMOND with 6 denoising steps (labels 20-29, A3) costs 2.0x denoiser calls, the same as the dG mask. New report-only estimate G8 =
dG mask (Qbert, all started per A4.11) minus 6 steps (labels 20-29 that are over), Welch 95%, game points and (%), read with A4.7.4;
not a gate, no claim on its own. Caveats printed beside it: different code tree (code_saver vs code_saver2), different weeks, 6 steps
spends the extra compute on denoising not on checking. Together with G7 (More imagination, A4.12) it answers "same compute, spent
differently". Labels 27-29, if unstarted, keep their A4.12 place. Source: research-method skill test run, 27 Nov.

## Amendment A4.14 (filed 2026-11-29, commit time in docs/RUNS.md; chief, Khaled 29 Nov "results up to 10 Jan is too late"; written while every A4, Krull and More-imagination score is blinded) - second game before the 20 Dec draft
Why: with A4.7.3 order the free lanes before the 1 Dec cut would start extra A4 Qbert labels (115, 130, ...) and push Krull's last runs
past 20 Dec. G5 already has its minimum (Averaged 10, dG 10 started, RUNS.md 28 Nov); a second game matters more to the paper than two
more Qbert runs per arm. Nothing is chosen by score.
A4.14.1 Queue order: Qbert labels 36 and 112 (started, resume only) stay first; then the Krull labels with More imagination 80-84
(A4.12.1 order); then the unstarted A4 Qbert labels (they keep the A4.11.2 cut: any not started by the cut is not run); rest unchanged.
A4.14.2 Expected: Krull and More-imagination runs start 29 Nov-10 Dec as lanes free; last ones end about 18-20 Dec (estimate from run
speeds ~5 epochs/h dG, ~7 others). The Krull read (A4.11.6) happens when every started Krull label is over.

## Amendment A4.15 (filed 2026-11-29, commit time in docs/RUNS.md; chief, Khaled "a+b" 29 Nov; written before any run of these games exists and while every A4/Krull score is blinded) - four more games chosen by an external rule
Why: a literature check (29 Nov, PUBLICATION_AUDIT.md) found no accepted world-model paper whose main result rests on 2 Atari games; the
smallest accepted subsets are chosen by a stated rule. Games are fixed by an external rule, not by any result of ours: Atari-10
(Aitchison et al., ICML 2023) intersected with Atari 100k = Amidar, BattleZone, Frostbite, KungFuMaster, Qbert; Qbert is already run.
A4.15.1 Arms and labels: dG mask only (code as A4.1/A4.7, job_arms.sh case 10[0-4]), labels 100, 101, 102 per game, run dirs
runs/<game>_saver_seed<label>, GAME in {Amidar, BattleZone, Frostbite, KungFuMaster}. One smoke per game (job_newgames_smoke.sh, real
snapshot path checkpoints/agent_versions); a game whose smoke fails is not queued and is recorded.
A4.15.2 Comparison (report-only, never a gate, no method claim on its own): per game, dG mask (3 runs) minus DIAMOND's published 5 runs
(code/results/data/DIAMOND.json), Welch 95%, raw points and (%), plus human-normalised scores and IQM with stratified-bootstrap CIs across
the 5 rule-chosen games (Qbert uses its A4 dG runs). Caveats printed: our code and hardware vs the authors' (our 3 reproductions matched
the paper), not run at the same time, 3 vs 5 runs.
A4.15.3 Queue order: 36 112 | Krull (A4.10) | the 12 new-game labels interleaved by game | More imagination 80-84 | unstarted A4 Qbert
labels (A4.11.2 cut) | rest. Equal compute stays covered by G8 (6 steps, A4.13) while 80-84 finish later. New-game labels join the A3.8
start-limit exceptions; their read happens when all started ones are over.
A4.15.4 Correction (2026-11-29, before any new-game smoke or run has started): More imagination 80-84 keeps its A4.14 place, interleaved
with Krull; the 12 new-game labels go after the last Krull/More-imagination label. Reason (baselines audit, 29 Nov): G7 is the only
strong equal-compute control (extra denoising steps are a weak use of compute per DIAMOND's step table and Horizon Imagination,
arXiv 2602.08032), so it must land with Krull, not after the new games. A4.15.3's order is replaced by this one.

## Amendment A4.16 (filed 2026-11-29, commit time in docs/RUNS.md; chief; written while every A4 score is blinded) - started set frozen, read timing fixed (fresh audit 29 Nov)
A4.16.1 "Started" (A4.11.2) used the file time of info_for_import_script.json, but that file is rewritten every epoch, so a running
label would look unstarted at the cut. Replaced by: a label is started if the file exists. Under A4.14 no unstarted A4 Qbert label can
start before the cut (Krull and More imagination are ahead of them), so the started set is frozen now in docs/a4_started_set.txt:
Averaged 30-39 (10), dG mask 100-104, 110-114 (10), random mask 105-109, 120, 121 (7). The cut job removes every other A4 Qbert label
from the queue; gate_a4.py takes arm membership from this file (dated commit before the read).
A4.16.2 Read timing (no second look): G5 and G6 are read once, when every label in the started set is over (dead-run rule A3.5).
SAVER labels 0-9 are not needed for that read. G4 and G8 move to the G2/G3 read (when labels 0-29 are all over or listed drops,
A3.2). G7 is read when every started label 80-84 is over. K5/K6 as A4.11.6. Each read is one look.
A4.16.3 A struck label of the Qbert design (0-29, 30-39, 80-84, 100-134), Krull or a new game reruns at the queue head (A3.5).

## Amendment A4.17 (filed 2026-11-29, commit time in docs/RUNS.md; chief, delegated by Khaled 29 Nov "do whatever you want"; written while every A4, Krull and new-game score is blinded and before any new-game run reports)
A4.17.1 Averaged baseline on the four A4.15 games: labels 30, 31, 32 per game (arm averaged, smoke already passed for that arm),
queued right after the dG label of the same seed index (Amidar 100, Amidar 30, BattleZone 100, BattleZone 30, ...), so each pair
finishes close together. Reason (fresh audits 29 Nov): without it a new-game gain cannot be credited to dG, since weight averaging alone may help.
A4.17.2 New-game estimate (report-only, no claim route): per game, mean final_return_mean of dG 100-102 minus Averaged 30-32, with a
95% percentile bootstrap interval (10,000 resamples within arm); across games, IQM of the human-normalised score difference with a
stratified bootstrap (rliable-style), random and human constants from the DIAMOND paper's Atari 100k table. The script is committed
before the first new-game run ends. Published DIAMOND scores stay a reference column only.
A4.17.3 Start limit (A3.8): new-game labels (both arms) and the rivals Truncate 40-44 and LucidWM-form 50-54 are added to the exceptions.
None of them starts after 3 Jan 2027. Any label not over at the 10 Jan read (A4.12 F3) is a listed drop. Order stays: Krull + More
imagination | new-game pairs | Qbert 0-29 tail | rivals | rest. Simulation (docs/plan_20261128/sim_finish_a417.py, 7 GPU lanes + 2 pending, no outages):
new-game pairs end ~30 Dec (27 Dec with the borrowed GPU), Qbert 0-29 tail ~3 Jan, rivals ~5 Jan.

## Amendment A4.18 (filed 2026-11-29, commit time in docs/RUNS.md; chief, delegated by Khaled; no label below has started and no score of them exists)
A4.18.1 Why: SAVER with h (labels 60-64), Retry (70-74) and the Baseline alarm (90-94) sit at the queue end, behind CrazyClimber and
Assault, and are not start-limit exceptions (A3.8, A4.17.3), so as queued they would be dropped by the limit without a decision.
A4.18.2 SAVER with h (60-64) and Retry (70-74) are withdrawn. Both are variants of the regeneration repair, which is report-only
since A4.11.5 (G1 not shown) and is not the method claim; the outcome-2 rescue rule that used 60-64 belongs to withdrawn row O2.
The paper reports them as planned and withdrawn, with this reason. Their queue lines are removed by the A4.18 job.
A4.18.3 The Baseline alarm (90-94, DIAMOND 3 steps, 1.0x, report-only) moves ahead of CrazyClimber and Assault and becomes a
start-limit exception with the same last start (3 Jan 2027) and the same 10 Jan cut as A4.17.3. Reason: it checks that plain DIAMOND
scores on this cluster have not shifted since the October reproduction, which every comparison with the reproduced runs relies on.

## Amendment A4.19 (filed 2026-11-29, commit time in docs/RUNS.md; chief, Khaled 29 Nov "build the inference-time pilot (Idea P): file its dated amendment first"; written before any Idea P code has run and before any Idea P score exists) - inference-time pilot (Idea P), exploratory
A4.19.1 What and status: the trained agent plays real Qbert and, at each real step, plans with its own frozen world model; the check
drops unreliable plans. No training, no new network. Agents: the 5 reproduced DIAMOND Qbert agents at epoch 1000 (runs/qbert_seed0-4 in
khaled_backup; RESULT_qbert.md). Exploratory and report-only: no claim route, outside the Holm family, changes no A4/Krull gate, read or
cut, and only feeds branch D of docs/plan_20261127/DECISION_TREE.md. Background: docs/ceiling_card_ideaP_20261120.md, docs/novelty/NOVELTY_IDEA_P_20261120.md.
A4.19.2 Arms. Planning starts once 4 real frames exist; before that, and always in N, the policy acts as in the official test
(sample from the actor, epsilon 0). Plan rollout: first action fixed, 15 imagined steps with the official Euler sampler (3 steps),
later actions sampled from the agent's own actor; score = lambda-return at step 0 from the expected reward p(+1)-p(-1) of the reward
head and the agent's critic (gamma 0.985, lambda 0.95, ends ignored, as the offline dG of A16).
- N no plan. P plan: one rollout per first action (6), act on the best score.
- PD plan + dG drop: also roll the averaged copy WE (soup of epochs 950-1000 every 5, weights 0.8^((1000-e)/5), saver_atari A6 WE)
  from the same start with the same actions and the same noise; dG = |G_current - G_WE| at step 0; drop the 2 of 6 plans with the
  largest dG (31% of 6, rounded), act on the best of the other 4.
- T matched twin: 2 rollouts per first action with the current denoiser, independent noise, score = their mean, no check.
- R random drop: as P, then drop 2 of 6 plans at random, act on the best of the other 4.
Denoiser calls per real step: N 0, P 270, PD 540, T 540, R 270.
A4.19.3 Smoke (the only run this amendment allows): 20 episodes per arm, 4 per agent, env seeds 20261900 + 100*agent + i (i = 0-3),
the same seeds in every arm (paired by agent and seed). One queue lane (queue line IdeaP:0 at the queue head, inside the 11-GPU cap;
it delays the next Krull start by the smoke's length, estimated 3-6 h). Episode cap 27,000 agent steps (108k frames) in every arm; how
often it binds is reported. Outputs per (agent, arm): episode returns and lengths, seconds per real step; in saver_atari/out/ideap_smoke/.
A4.19.4 Smoke rules, fixed now; the smoke is read once, when IdeaP:0 is over. Kill Idea P if (a) mean(P) - mean(N) < -10% of mean(N)
(paired by agent and seed; the card's upper MDE estimate), or (b) the projected cost of 100 episodes per agent is above 12 GPU-h for any
arm. Otherwise a new amendment, filed before its runs start, sets the 100-episodes-per-agent block on fresh env seeds (never pooled with
the smoke), its estimands (PD - T and PD - R, cluster bootstrap over agents then episodes) and its MDE from the smoke's per-episode SD.
The smoke chooses nothing else: no arm, horizon, drop count or WE recipe is picked by its scores.
A4.19.5 Reporting: Qbert game score points plus (%) of N; labelled exploratory, with this amendment and the fact that it ran while
every A4 score was blinded.

## Amendment A4.20 (filed 2026-11-29, commit time in docs/RUNS.md; chief; written while every A4 score is blinded; from a fresh review of the rewritten gate_a4.py, 29 Nov) - G5/G6 read rules made explicit
A4.20.1 Minimum final scores (A3.5): dG mask and Averaged need at least 8 final scores; random mask (7 started, A4.16.1) needs at least
6 (the same 80% share, rounded up). A gate below its minimum is "not shown" and leaves the Holm family.
A4.20.2 The Holm family keeps size 2: if G6 is out, G5 is still tested at one-sided 0.0125 with the 97.5% interval. If G5 is out
(underpowered or A4.20.1), G6 is read alone at one-sided 0.0125 and labelled exploratory (as A4.11.3).
A4.20.3 A drop counts only for a started label that is not over and whose docs/RUNS.md line contains "listed drop: Qbert label <k>";
gate_a4.py stops otherwise.
A4.20.4 RESULT_a4.md also prints per-arm mean and SD, the A4.2 report-only lines (dG mask minus reproduced DIAMOND, random mask minus
Averaged), the commit and the job id. G4 and G8 are read with G2/G3 (A4.16.2), not by gate_a4.py.

## Amendment A4.21 (filed 2026-12-06 evening, commit time in docs/RUNS.md; chief; written while every A4 score is blinded and before the G5/G6 read, which job_read_a4.sh runs when labels 112 and 114 are over) - reading rules the decision tree left open
A4.21.1 If G5 leaves the Holm family (A4.20.1) and G6 is shown only at the exploratory level, the claim outcome is O5, with one exploratory sentence for G6 (A4.11.3).
A4.21.2 E1 = Averaged (labels 30-39 of docs/a4_started_set.txt) minus the 5 reproduced DIAMOND runs, Welch 95%, raw points and (%); computed by a separate small job after the read. Labels 130-134 never started and are not used.
A4.21.3 Under O4 or O5, Krull K5/K6 is reported as a second estimate that cannot support a claim on its own (A4.11.5).
A4.21.4 E3 wording: "gains larger than X% are unlikely at 95%; smaller gains are not excluded" (A4.11.4: a gate that is not shown is never read as a small effect).
A4.21.5 The paper text for each outcome (O1, O4, O5) is fixed before the read in paper/sections_draft/results_templates.tex and fill_from_result.md, committed with this amendment.

## Amendment A4.22 (filed 2026-12-07 after the G5/G6 read, commit time in docs/RUNS.md; chief; written before any last-11 number exists, before its evaluation script exists, and while every Krull K5/K6 and new-game agent score is blinded) - last-11 score: mean over the 11 kept agent checkpoints
Why, stated openly: this amendment is post hoc for Qbert. The 7 Dec read (saver_atari/RESULT_a4.md: G5 and G6 not shown) stands and is not changed or re-labelled by anything here. A forensic check after the read (logs/forensic_a4_463535.out, logs/forensic_a4_463544.out) found that final_return_mean, 100 test episodes of the epoch-1000 agent only, is a one-epoch snapshot of a policy that moves between score bands from epoch to epoch (dG mask label 103: 4-episode evaluations 4350-4900 at epochs 900-990, final 587).
A4.22.1 Definition, the same for every game and arm. Each run keeps 11 agent checkpoints, epochs 950, 955, ..., 1000 (checkpointing.save_agent_every 5, num_to_keep 11, unchanged from the official code). Checkpoint score = mean return of 100 test episodes of that checkpoint's actor-critic in the real environment, played by the official test path (code/src make_atari_env with the run's env.test settings, make_collector with epsilon 0.0, one environment, reset_every_collect, sampled actions), i.e. the settings of the final test; only the random numbers differ. Last-11 score of a run = mean of its 11 checkpoint scores. A run with a missing or unreadable checkpoint is scored on those present and the count is printed; no checkpoint is chosen, dropped or weighted by its score. Random seed of each evaluation, fixed now: 1000 x L + epoch, with L = the label (A4 and later arms) or 900 + seed for the reproduced DIAMOND runs. Scale: game score points, raw value plus (%) of the reproduced DIAMOND mean of the same game.
A4.22.2 Qbert (a): exploratory, report-only, cannot change the G5/G6 verdict or the claim outcome. Runs: the 27 labels of docs/a4_started_set.txt (dG mask 100-104 and 110-114; Averaged 30-39; random mask 105-109, 120, 121) and the 5 reproduced DIAMOND Qbert runs (qbert_seed0-4) if their 11 checkpoints still exist; if not, that is said. Reported: per-arm mean and SD of the last-11 score; the same Welch differences as gate_a4.py, computed with its welch function (dG mask minus Averaged and dG mask minus random mask with 95% and 97.5% intervals; dG mask minus reproduced DIAMOND and random mask minus Averaged with 95%), with no verdict word and no Holm step; the share of all test episodes above 10000 points per arm; per label the 11 checkpoint scores and, as a check of the evaluation itself, the epoch-1000 checkpoint score beside the run's final_return_mean. Every line of saver_atari/RESULT_a4_last11.md is marked exploratory, report-only, does not change G5/G6. Evaluation check before the full run: the epoch-1000 checkpoint of one already-read label must reproduce that label's final_return_mean within about 2 standard errors of the 100 new episodes; both values are reported, and the full run does not start if it fails.
A4.22.3 Krull K5/K6 and the new games of A4.15/A4.17/A4.18 (b): the last-11 score is added as a pre-registered secondary summary, filed now, before any score of these runs is read. The primary score and every gate, family and decision rule stay on final_return_mean, unchanged. The secondary is computed for every arm of the game with the script fixed for A4.22.2 (commit and sha256 in the result file), after the game's primary read, and is printed beside the primary with the same Welch differences and 95% intervals. It has no Holm slot and cannot turn a primary "not shown" into shown or the reverse; an interval that includes 0 is "not shown", not "no effect". Nothing learned from the Qbert last-11 numbers changes this rule, the checkpoints used or the number of episodes.
A4.22.4 Not allowed under this amendment: evaluating, opening or printing any Krull, new-game or other Qbert label before its own read; picking a checkpoint, arm, method or setting by any of these scores; more seeds or runs.
A4.22.5 Cost: no training and no denoiser calls (actor-critic and emulator only), CPU jobs on cscc-cpu-p; the measured CPU-hours are stated in the result file.

## Amendment A4.23 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation, owner's request "inference-time uses of the self-check, no retraining, tested fast"; written before its script exists and before any imagined-return number of it exists) - the world model as a judge of trained policies (ceiling test for verified checkpoint selection), exploratory
Status, stated openly: exploratory, post hoc on Qbert (every real score used here was read on 28 Oct or 7 Dec), report-only. It cannot change G5/G6, the claim outcome or any gate, read or cut. Nothing is picked by real score: no policy, judge, horizon, threshold, window count or score definition. No real-environment step is used for selection; picking a policy by real test episodes or by in-training evaluations is not allowed under this amendment (score viii below is a reported control only).
A4.23.1 Question: does the imagined return of a trained policy inside a frozen DIAMOND world model predict its real game score, and does the label-free check d_G make that prediction better?
A4.23.2 Policies (32): the epoch-1000 actor-critic of the 27 labels of docs/a4_started_set.txt (dG mask 100-104, 110-114; Averaged 30-39; random mask 105-109, 120, 121; runs/qbert_saver_seed<L>) and of the 5 reproduced DIAMOND Qbert runs (qbert_seed0-4 in khaled_backup). Real score = final_return_mean, Qbert game points: the 27 from saver_atari/RESULT_a4.md, the 5 reproduced from the "Ours" row of RESULT_qbert.md in the project root, in seed order (saver_atari/RESULT_qbert.md, named in the brief, holds no per-run score). No other label, game, log, wandb or runs/ score is opened.
A4.23.3 Judges (5): denoiser and reward/termination model of reproduced run p = 0..4 at epoch 1000, and its averaged copy WE (weight average of its denoiser checkpoints 950, 955, ..., 1000 with weights 0.8^((1000-e)/5); eval_saver.soup over eval_saver.CANDS, the recipe of A6/A15/A16/A4.19). Sampler: official Euler, 3 steps (eval_saver.step).
A4.23.4 Start states: the A16 fresh block of Qbert (seed 20266701 + 1000 p; stored arrays khaled_backup/.../saver_atari/out/qbert_a15fresh/run<p>.npz). Those files hold signals, not frames, so the frames are collected again by the same calls (eval_a12.collect, eval_saver.windows, the same permutation; 40 real episodes of run p's own final agent, never used in training) and compared with the stored episode and step indices; the result file says whether they are identical. If they are not, the windows are still fresh real episodes from the same call and the job goes on. N = 512 windows per judge: the first 512 of the 640 in stored order (4 real frames and 3 real actions each). The same windows, noise and action random numbers (seed 20261207 + 1000 p + batch) for every policy within a judge (paired).
A4.23.5 Rollout per (policy, judge), H = 50 imagined steps: the policy's LSTM is burnt in on the 4 real frames, then it acts (sampled actions, inverse CDF on the shared random numbers) on frames from the judge's current denoiser; WE replays the same actions and noise from the same start. Per step and rollout: expected reward rhat = p(+1) - p(-1) of the judge's reward head (clipped-reward units, not game points), end probability, the policy's own critic and the judge run's own epoch-1000 critic (each burnt in on the real frames, one LSTM stream per rollout). The H = 15 score is the first 15 steps of the same rollout. Step weight S_k = probability that the imagined episode has not ended before step k (product of 1 - p_end).
d_G at step k = |G_k(current) - G_k(WE)|, G = lambda-return from step k to 50 from each rollout's expected reward and critic along its own frames, gamma 0.985, lambda 0.95, ends ignored (the offline definition of A16 and A4.19; the training mask of A4 also uses the main rollout's sampled ends). Threshold per judge = 69th percentile of d_G pooled over all 32 policies, windows and steps of that judge (label-free). Cut step c = first step with d_G above the threshold (50 if none).
Scores, each the mean over the 512 windows; denoiser calls per policy evaluation per judge in brackets:
(i) plain H=15: sum over k < 15 of S_k rhat_k [23,040 = 512 x 15 x 3].
(ii) plain H=50: the same over 50 steps [76,800].
(iii) verified H=50: sum over k < c of S_k rhat_k, d_G with the policy's own critic, no bootstrap value [153,600 as run, 2.0x; the check copy is rolled all 50 steps].
(iv) verified H=50, shared critic: d_G and threshold from the judge's critic only (the policy's critic is not used), score = sum over k < c of gamma^k S_k rhat_k + gamma^c S_c V_judge(state at c) [153,600].
(v) control, critic value: the policy's own critic on the start states [0].
(vi) control, random drop: as (iii) with the cut steps of (iii) permuted across the 512 windows of the same (policy, judge) (same cut-step distribution, unrelated to the window; seed 20261207) [76,800 given the cut-step distribution].
(vii) control, |G| flag: cut at the first step whose |G_k(current)| (policy's own critic) is above the 69th percentile of |G| pooled per judge [76,800, 1.0x].
(viii) control, training return: mean return (game points, one life per episode: env.train done_on_life_loss) of the last 100 completed episodes in the run's own training buffer (dataset/train of the same 32 runs; no log, wandb or test episode is opened); skipped and said so if a buffer cannot be read [0].
Primary verified score, fixed now: (iii). (iv) is reported beside it.
A4.23.6 Statistics. Spearman between score and real score across the 32 policies, per judge and averaged over the 5 judges; 95% percentile interval from 4000 bootstrap draws over policies (seed 20261207; the same draws for every score, so differences are paired). Top-1 and top-3 selection regret in game points (best real score, or mean of the 3 best, minus that of the picked policies; mean over judges) beside the regret of a random pick. The same Spearman within each arm (does a score only separate arms?). Reported per judge: share of steps above the threshold, share of d_G equal to 0, mean cut step, share of windows cut at step 0.
Attribution family (Holm at 0.05 over the two-sided bootstrap p of four paired differences of the 5-judge mean Spearman): (iii) minus (ii); (iii) minus (vi); (iii) minus (vii); (iii) minus (v). The check gets credit only if (iii) minus (ii) and (iii) minus (vi) are both above 0 and both rejected.
A4.23.7 Ceiling card.
- Bar: 5-judge mean Spearman 0.3, and a pick that beats a random pick among the 32 and the free controls (v), (viii).
- Oracle ceiling: picking the best of the 32 by real score gains 13009.8 - 5591.2 = +7418.6 points over the 32-run mean (RESULT_a4.md, RESULT_qbert.md); the real score is itself a noisy one-epoch snapshot, which caps any Spearman below 1.
- Prior result: Idea P (A4.19, RESULT_ideap_smoke.md): acting on imagined returns of these world models lost 49.4% of the score, and the d_G drop did not show a gain (PD - P +364 [-1029, +1618]).
- Detectable effect: with 32 policies a Spearman below about 0.35 cannot be told from 0 at two-sided 5%; paired gains need a similar size.
- Odds: 30% that (iii) or (iv) reaches 0.3 with credit for the check. This is a guess.
- Cost: about 5 GPU-hours on one GPU (160 policy-judge pairs x 512 windows x 50 steps x 6 denoiser calls = 24.6 million calls), no training.
A4.23.8 Kill lines, fixed now. "Verified" = the better of (iii), (iv) by 5-judge mean Spearman; "plain" = (ii) for the paired gain and the better of (i), (ii) for the 0.3 line. If plain is at or above 0.3 the direction "world model as judge" continues, without a claim for the check unless A4.23.6 gives it credit. If plain is below 0.3 the direction is dropped when verified is below 0.3 or the interval of verified minus plain includes 0. An interval that includes 0 is "not shown", not "no effect".
A4.23.9 Caveats. Real final scores are one-epoch snapshots of 100 episodes (forensic finding, A4.22). When saver_atari/RESULT_a4_last11.md exists at report time, every correlation is recomputed against the last-11 score and printed beside the first; the job does not wait for it and the last-11 job's log is not read. The reward head counts clipped rewards, so imagined returns are not game points. Each reproduced run is both a policy and one of the 5 judges. Averaged-arm policies were trained inside an averaged model, the others inside the current one; judges use the current model for the plain scores.
A4.23.10 Run rules. Script saver_atari/a423_judge.py and job saver_atari/job_a423.sh are committed before any run; the job stops unless this amendment is committed and the scripts match the commit. A dry run (2 policies, 1 judge, 8 windows, H = 15; checks shapes, d_G not all 0, flagged share about 31%, same seed gives the same arrays twice, finite scores) comes first; its numbers are not reported. Output saver_atari/RESULT_a423_judge.md, every line marked exploratory, and a line in docs/RUNS.md.

## Amendment A4.24 (filed 2026-12-07, commit time in docs/RUNS.md; chief under Khaled's delegation; written before its script exists and before any number of it exists; the per-checkpoint scores of saver_atari/RESULT_a4_last11.md were already read) - free ceiling for checkpoint selection on Qbert from the stored last-11 episodes, exploratory
Status, stated openly: exploratory, post hoc on Qbert, report-only. It cannot change G5/G6, the claim outcome or any gate, read or cut. Nothing is picked: no checkpoint, run, arm, method or setting is chosen for any later use by these numbers. Every label used is already unblinded (7 Dec read, A4.22). The rules below were written after the 11 checkpoint means per run were seen (RESULT_a4_last11.md), which is why (e) exists.
A4.24.1 Question: how many Qbert points could any checkpoint selection among the 11 kept checkpoints of a run gain at most, when it is as good as 50 real test episodes per checkpoint? This is the ceiling of the A4.23 direction (verified checkpoint selection); a label-free selector can only do worse.
A4.24.2 Data: only saver_atari/out/a4_last11/L<L>_e<epoch>.json (352 files: 32 Qbert runs x 11 checkpoints, epochs 950..1000 step 5, x 100 real test episodes; A4.22). Arms: DIAMOND (reproduced, L 900-904), dG mask (100-104, 110-114), Averaged (30-39), random mask (105-109, 120, 121). No Krull or new-game file, log, wandb or runs/ folder is opened. No new episode is played.
A4.24.3 Split: per run and checkpoint the 100 episodes are split at random into halves A and B of 50; 2000 splits, numpy default_rng([20261207, L]) per run, so every variant of (e) uses the same splits. a_e, b_e = mean return of checkpoint e on A, on B. Selection uses A only, every score is taken on B only. Per run each quantity is the mean over the 2000 splits. "Final" = the last kept checkpoint (epoch 1000).
(a) oracle best-of-11 minus final: b at the checkpoint with the highest a (first one on a tie), minus b_final.
(b) oracle best-of-11 minus the last-11 mean: the same pick, minus the mean of the 11 b_e.
(c) avoid the worst: mean of b over the 10 checkpoints other than the one with the lowest a, minus the mean of the 11 b_e.
(d) rollback oracle: the pick is the final checkpoint unless a_final is more than 2 SE below the mean of the other ten a_e; then the pick is the previous checkpoint (epoch 995). Value = b_pick minus b_final (0 when the rule does not fire). SE = standard error of the difference, from the half-A episodes: sqrt(s_final^2/50 + sum over the other ten of s_e^2/50 / 10^2), s = episode SD (ddof 1). The share of splits in which the rule fires is printed per run.
(f) count of runs, per arm and pooled, with labels, where the final checkpoint's mean over all 100 episodes is more than 2 SE below the mean of the other ten (same SE formula with n = 100; no split).
A4.24.4 Reporting: (a)-(d) per arm (mean over its runs) and pooled (mean over the 32 runs), in Qbert game points and % of 4367.7 (reproduced DIAMOND final_return_mean, RESULT_a4.md). 95% percentile interval from a cluster bootstrap over runs, 4000 draws, default_rng(20261208): runs are drawn with replacement within each arm (arm sizes fixed), each run carrying its per-run values; the pooled draw is the mean over the 32 drawn runs. With 5 or 7 runs in an arm the interval is rough. An interval that includes 0 is "not shown", not "no effect". A per-run table is printed.
(e) Single events: (a)-(d) and (f) again, (e1) with label 104 removed (31 runs), and (e2) with the three collapsed checkpoints removed (label 103 epoch 1000, 101 epoch 965, 113 epoch 995). In (e2) those runs have 10 checkpoints: "final" is the last one left (103: epoch 995), "previous" the one before it, "the other ten" the others left, and the last-11 mean the mean of those left. (e2) is not a selection rule (it removes checkpoints by their real score); it only shows how much of (a)-(d) rests on these three events.
A4.24.5 Sanity, inside the script before anything else: 352 files, 100 episodes each, and the recomputed last-11 mean per arm equal to RESULT_a4_last11.md to one decimal (dG mask 6756.6, Averaged 5819.3, random mask 4792.1, DIAMOND 4471.0); otherwise the script stops.
A4.24.6 Kill line, fixed now: checkpoint selection (the A4.23 direction) is dropped if the pooled point estimate of (a) on all data is under 10% of 4367.7 = 436.8 points. If it is at or above 436.8 on all data but under 436.8 in (e2), the result file says plainly that it passes only because of the collapsed checkpoints. The intervals are reported and do not enter the kill line.
A4.24.7 Ceiling card. Bar: 436.8 points pooled. Ceiling: this number itself. Prior: mean within-run SD of the 11 checkpoint scores 362-880 points per arm (RESULT_a4_last11.md). Odds: about 50% that pooled (a) passes, mostly from labels 103 and 113; a guess. Cost: one CPU job, 4 cores, under 20 minutes, no GPU, no denoiser calls, no training. Caveats: half-B scores of 50 episodes are noisy; the selection halves and the scored halves come from the same 100 episodes of one seed stream per checkpoint; Qbert only.
A4.24.8 Run rules: script saver_atari/a424_ceiling.py and job saver_atari/job_a424.sh are committed before the run; the job stops unless this amendment is committed and the scripts match the commit. Output saver_atari/RESULT_a424_ceiling.md (job id, commit, sha256; every line marked exploratory), never overwritten, and a line in docs/RUNS.md.

## Amendment A4.25 (filed 2026-12-09, commit time in docs/RUNS.md; chief under Khaled's delegation; written before any new-game run has started and while every new-game and Krull agent score is blinded) - new-game queue order: game by game instead of interleaved
A4.25.1 Why: A4.15.3 queues the 24 new-game labels interleaved by game. On the GPUs available now (4-5 running lanes; three faulty nodes, docs/RUNS.md 9 Dec) an estimated 8-12 of the 24 runs can finish by the 10 Jan cut (a guess from the 7 Dec count of 10 on 5 GPUs). Interleaved, that gives every game one or two runs per arm and no game with the 3 runs per arm that A4.15.2 and A4.17 need. Game by game, it gives one or two complete games.
A4.25.2 Change: the 24 labels are queued game by game in the order Amidar, BattleZone, Frostbite, KungFuMaster (alphabetical, the order A4.15 already lists them in; no score of any new game exists, so the order cannot depend on one). Inside a game the order stays 100, 30, 101, 31, 102, 32 (dG mask and Averaged alternate, so both arms of a game finish close together, A4.17).
A4.25.3 Nothing else changes: arms, labels, code, run counts, comparisons (A4.15.2, A4.17), the 3 Jan last start and the 10 Jan cut, blinding, and the place of the new-game block in the queue (after the last Krull / More-imagination label). A game counts as complete only with all 6 of its runs over; incomplete games are listed as such with their run counts, not dropped silently.
A4.25.4 Done by job_reorder_newgames.sh (flock on docs/queue.lock; stops without writing unless exactly the 24 labels are present and unstarted); recorded in docs/RUNS.md.

## Amendment A4.26 (filed 2026-12-09, commit time in docs/RUNS.md; chief under Khaled's delegation; written while every Krull, new-game, More-imagination (80-84) and unread Qbert score is blinded; no score was used) - queue order after the 9 Dec timeline check
A4.26.1 Why: three fresh agents (estimator, challenger, judge; 9 Dec) rebuilt the timeline from the queue, run speeds and the outage record. With the A4.14/A4.15.4 order on the 4-5 lanes available, the four unstarted Krull labels sit behind More-imagination labels, Krull ends about 30 Dec with no margin, and no new game is complete by the 10 Jan cut.
A4.26.2 New order of the unstarted or waiting labels: Krull 108, 104, 34, 109 | Amidar 100, 30, 101, 31, 102, 32 | Qbert 28, 27, 80, 82 | Qbert 29, 83, 84 | BattleZone, Frostbite, KungFuMaster (each 100, 30, 101, 31, 102, 32; A4.25) | every other label in its present order.
A4.26.3 Rule (uses no score): confirmatory before report-only (Krull K5/K6 are the only registered tests left; 80-84 are "not a gate", A4.12.2); then the largest audit gap (games, PUBLICATION_AUDIT row 1); then started report-only runs in A3.8 priority order (Qbert 0-29 above More imagination); then unstarted ones.
A4.26.4 Stated cost at 4-5 lanes (estimate): Qbert 29, 82, 83, 84 are probably not over by 10 Jan and 80 is borderline, so G7 (More imagination) is reported with the runs that are over, and the 6-step arm (G8) with 7 to 9 of 10; BattleZone, Frostbite and KungFuMaster are reported as incomplete with their run counts. Nothing else changes: arms, code, comparisons, gates, the 3 Jan last start (Qbert 0-29 exempt, A3.8), the 10 Jan cut, blinding.
A4.26.5 Expected dates (judge, uptime 0.75): Krull complete 27 Dec at 4.5 lanes (23 Dec at 7), latest 3 Jan; Amidar complete 6 Jan (28 Dec at 7), latest 10 Jan. gate_krull.py and the new-games read script, with selftests, by 14 Dec (A4.17.2).
A4.26.6 Done by job_reorder_a426.sh (flock on docs/queue.lock; stops without writing unless the label set is unchanged); recorded in docs/RUNS.md.
