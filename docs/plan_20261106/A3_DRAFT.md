# Amendment A3: draft ready to paste

Target file: `saver_atari/PLAN_AGENT.md`. Append only; A1 and A2 stay as written.
Deadline: **Sat 7 Nov 2026 18:00 GST**. Run 1 can finish from about 7 Nov 23:30 (211 epochs left at 7.1 ep/h).

## Filing steps (do not paste this part)

1. **Khaled reads the text below, not a summary, and says yes.** Target 7 Nov 17:00. The hard stop is the first `.run_is_over` on labels 1-4 (step 2). His open choices are listed in MASTER_PLAN.md S1.
2. **Check no run has reported.** `ls runs/qbert_saver_seed{1,2,3,4}/.run_is_over` must find none. Do not grep their logs. If one exists, read nothing from it, and add this line under the A3 heading: "Filed after a run ended. Exploratory: labels 5-9, 15-19, 25-29, A3.6, A3.7 and the lane rule in A3.8. A2's gates stand at 5 vs 5." Then follow the A2-only branch in MASTER_PLAN.md S2.
3. **The session that pastes must not have opened `logs/dmd_qbertsaver_*`.** The main session has, so this is a new chat Khaled starts (MASTER_PLAN.md S2). It reads only this file and `ls .run_is_over`.
4. **Paste** everything between the two marker lines at the end of `saver_atari/PLAN_AGENT.md`. Save nothing else in that edit.
5. **Record it.** Through `file_a3.sh`, a CPU job, because the login node allows no sha256 or `cp`. It puts the file's sha256 and the time in `docs/RUNS.md`, and copies the file to `docs/PLAN_AGENT_A3_<date>.md` and to `~/khaled_safe/`.
6. **Decision for Khaled: git for the project.** File times alone cannot prove that A3 came first.
   - Yes: `git init` in the project through the same CPU job, ignore `runs/`, `logs/`, `envs/` and big outputs, commit the plans and code, then commit A3 alone. Push to a private remote, because a local commit date can be faked.
   - No: send the sha256 to Prof. Shen in a dated message, so that someone else holds the time. Record in `docs/RUNS.md` that there is no git.
   - Only Khaled can ask for commits. Nothing here has been committed.
7. **Only after step 5:** add labels 5-9, 15-19 and 25-29 to `docs/queue.txt`, through `queue_edit.sh` (MASTER_PLAN.md S4).

---MARK: PASTE FROM HERE---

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

---MARK: PASTE TO HERE---
