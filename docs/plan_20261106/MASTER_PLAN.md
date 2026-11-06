# SAVER master plan: Qbert proof, then ICML 2027

Status: corrected plan for Khaled and Prof. Shen, with two review rounds applied (Section 11). Facts as of Fri 6 Nov 2026, 17:50 GST; Slurm estimates re-read about 18:15. No live file was changed for this plan.
Live folder: `/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019` (paths below are relative to it).
Amendment text: `docs/plan_20261106/A3_DRAFT.md` once S0 has run. Until then the only copies are in this session's scratchpad: `/tmp/claude-2443/-home-zhiqiang-shen/b3e238bf-1633-4825-b923-d92bed01c36f/scratchpad/wf/final/A3_DRAFT.md`, with `MASTER_PLAN.md` beside it.

**Verdict: do the Qbert test as a fixed 30-run design, file Amendment A3 by Sat 7 Nov 18:00, and expect the full gate around 12-18 Dec (50% and the measured 43% capacity), not 16 Nov. There is no proof yet that the method works: 1 of 5 SAVER runs has a score, and none of the comparison runs has finished.**

**Tools: files installed today.** Project `CLAUDE.md`, the `paper-lookup` skill and the import line in the global `CLAUDE.md` exist (17:46, checked with `ls` and `grep`). Nothing shows yet that a session loads them; S8 tests that. Git for the project is Khaled's call (A3 filing step 6).

**Name: propose, Prof. Shen decides on 13 Nov.** Section 2.

**Reports.** The reviewer and 7 worker agents ran and returned text. Their report-file writes were refused, so the reports reached no one until this round. All 8 were read for this version. Section 11 lists what was applied and what was rejected.

**Source keys.** R `docs/RUNS.md`. T `docs/TODO.md`. PP `docs/PAPER_PLAN_ICML27.md`. PA `saver_atari/PLAN_AGENT.md`. PL `saver_atari/PLAN.md`. LIT `docs/LITERATURE_20261104.md`. Q `RESULT_qbert.md`. K `RESULT_krull.md`. SQ `saver_atari/RESULT_qbert.md`. A8 `saver_atari/RESULT_boxing_steps.md`. A9-A12 `saver_atari/RESULT_a9.md` to `RESULT_a12.md`. DP DIAMOND paper Table 1 and step table. LIVE `squeue`, `ls`, `stat`, 6 Nov 17:50. Reports in `wf/r2/` in the session scratchpad, `docs/plan_20261106/r2/` after S0: RV `reviewer.txt`, CS `code_stats.txt`, RI `rivals.txt`, NC `name_clash.txt`, PB `published.txt`, TL `tools.txt`, AA `audit_a.txt`, AB `audit_b.txt`. CH this plan's own hand arithmetic. **est = an estimate, not a measurement.**

---

## 1. Honest state

### Shown (run records exist)
| What | Result | Source |
|---|---|---|
| DIAMOND reproduced, Boxing | 93.9 vs paper 86.9, Welch 95% [-7.2, +21.2] | T |
| DIAMOND reproduced, Qbert | 4367.7 vs paper 4499.3, [-720.4, +457.2] | Q |
| DIAMOND reproduced, Krull | 8344.8 vs paper 8610.1, [-1538.7, +1008.1] | K |
| Random-flag arm runs end to end | 60,000 of 192,000 frames regenerated, no traceback | R 6 Nov 17:15 |

"Reproduced" means no difference found. With 5 runs per side that test cannot see gaps under about 15% (AB).

### The check, in the order that matters
SAVER uses M1. h is not used by SAVER.

| Check | Target | Qbert | Krull | Boxing | Source |
|---|---|---|---|---|---|
| **M1**, event windows, the number to quote | Imagined reward error | 0.750 | 0.586 | n/a | A10 (post-hoc, no interval) |
| M1, all windows, fresh | Imagined reward error | 0.728 | 0.586 | n/a | A10 |
| M1, worst LPIPS windows | Frame error | 0.761 [0.725, 0.792] | **0.536 [0.494, 0.576], failed** | 0.816 [0.786, 0.844] | AB, reports |
| h, event windows | Imagined reward error | 0.917 | 0.606 | n/a | A10 (post-hoc, no interval) |
| h, all windows, fresh | Imagined reward error | 0.951, passed Holm | 0.719, passed Holm | n/a | A10 |

All of these are window-level, on final checkpoints (RV H4). The A10 rows are on base WE, not the agent's base: the agent checks plain DIAMOND rollouts (S12 adds base A values). None tests in-batch frame ranking while the model is still training. M1 is prior art, and h is a known idea.

### Offline repair: not the method the agent runs
| SAVER repair vs DIAMOND, LPIPS | Qbert | Krull | Boxing |
|---|---|---|---|
| Result, written bootstrap | -22.2% [-34.5, -9.0] | -2.4% [-3.2, -1.6] | -3.1% [-5.6, -0.5] |
| Stricter bootstrap | [-44.9, +6.1] | | |

Three caveats (RV H4, AB 5.3):
- **Unit.** This repair swapped whole windows, the top 30%. The agent repairs single frames, top 10 of 32, and the repaired frame stays in the context.
- **Checkpoints.** Offline used epochs 960, 980, 1000 at the end of training. The agent uses the current model plus the latest epoch plus the last multiple of 5, while training.
- **One run.** Qbert run 4 gives about 84% of the pooled gain (hand est, AB; needs a job before use).

The nearest test of the agent's unit went the other way: on Boxing DEV, frame-level FR30 scored 0.02530 vs random RR30 0.02477, about 2% worse (A9). S12 adds a report-only job for this gap.

One signal might explain an agent gain: repair against plain DIAMOND lowered mean reward error (Qbert 0.378 to 0.192, run 4 drives it; Krull 1.075 to 1.003). It has no interval and repairs all windows, not flagged ones (AB 5.6).

### Failed offline (reported; do not repeat offline)
| What | Result | Source |
|---|---|---|
| SAVER on top of the averaged model (H7) | **Failed on 3 games.** Boxing -1.72% [-4.54, +0.76]; Qbert -0.2% [-19.6, +13.3]; Krull +1.64% [+0.75, +2.85], worse | AB |
| Selected repair vs old repair (E2) | Failed on 3 games | AB |
| More steps on flagged windows | Killed on DEV, +1.2% vs averaged model | T, A8 |
| Motion-normalised check; frame-level repair | Both failed or killed | A9 |
| Regeneration vs averaged model, reward error | +2.4% on DEV, did not advance | A10 |
| Adjusted reward read-out | Qbert -1.6%, Krull +0.7%, fresh, both failed | A11 |
| Cut the return at flagged steps | Killed on DEV, +3.1% | A12 |

These are offline. Truncate in Section 4 is a different test: an agent trained with the cut, kept as a rival because reviewers will ask (RI). A12's "imagining beats not imagining" has an interval that includes 0 (AB 5.8), so it does not settle this.

### Untested (this decides the paper)
| What | State | Source |
|---|---|---|
| **Agent score, SAVER** | 1 of 5: run 0 = 6046.0 vs baseline mean 4367.7 (+38.4%). Runs 1-4 at epochs 789, 678, 695, 602 | R, Q, LIVE |
| **Equal compute, DIAMOND 6 steps** | 0 of 10. Smoke 375964 pending | LIVE |
| **Does the check matter, random flags** | 0 of 10. Label 10 started 17:39 | LIVE |
| The check on a model still in training | No data; the agent uses it from epoch 7 | AB, CS |
| Repair as the agent actually runs it | Never tested offline | AB 5.3 |
| Averaged model, h, Retry, return weighting, Truncate in the agent | No code | PP |
| Real overhead (wall time, GPU memory) | Smoke figures only: 1.03 vs ~1.75 it/s | PA |
| CrazyClimber and Assault reproduction | CrazyClimber 646, 791, 769, 291, 301; Assault 229, 258, 0, 0, 0 | LIVE |
| Restoring from the /home safety copy | Never tested | AA |

Do not compare run 0 with baseline run 0 (4538.5). Labels do not set the random state (`code_saver/src/trainer.py:48`), so those two runs are not a pair.

**Where the work stands (LIVE).** 5 of 8 long workers running: SAVER runs 1, 2, 3, 4 and random label 10. Workers for labels 13, 11, 12 are due 7 Nov 04:39, 04:48, 05:34. CSCC workers c1-c3 are due 7 Nov 09:29, 13:59, 16:12. Smoke 375964 is due 6 Nov 21:09. These Slurm estimates move by hours (RV H3), so read `squeue --start` before relying on one. No DIAMOND 6-step run has started.

**Is this a paper today?** Workshop level. Main track needs G1, G2 and G3 to pass on Qbert and on a second game.

**My read of the odds (judgment, est, no data):** G1 about 45%; all three about 15%. G3 is the likely failure: A9's frame-level result above, A10 found regeneration no better than the averaged model or random on reward error, and the other repairs in A11 and A12 failed too. One run at +38.4% does not outweigh that. Section 6 plans for every outcome.

---

## 2. Claim, novelty, name

**Claim to test (unchanged from PP):** a label-free check plus regeneration inside a pixel diffusion world model raises agent score, with no extra trained network, at equal compute.

**Framework: check, flag, repair stays.** Every arm below is either that framework or a baseline or rival to it. The base stays DIAMOND. The averaged model is a baseline, not the base (AA).

**Do not claim:**
- That the check is new. M1 matches Hansen & Wang's flow instability (LIT). h is a known idea.
- That we are first to use a check while the agent learns. Density-Guided Bootstrap Boundaries already does this for truncation (RI).
- That the method is test-time. SAVER runs only while the agent trains. When the agent plays the real game, it never calls the world model. The world model's own training is unchanged, but the actor-critic trains on repaired frames, and a run takes about 5.9 vs 4.0 days (est). So the cost falls on agent training, not on playing.
- That the code is "regenerate until it passes". It flags a fixed 10 of 32 once and never re-checks (`code_saver/src/saver_sampler.py`).
- "New best on Atari 100k". EDELINE and EASimulus already sit above DIAMOND (PB). The comparison that counts is against our reproduced DIAMOND.

**What is new, if the runs support it:** spending extra compute to regenerate flagged imagined frames inside a pixel diffusion model, while the agent learns, with no extra trained network, judged by game score at matched compute. Nothing found does this. The gap is narrower than first thought and is not cleared: the only regeneration query so far returned mostly noise (RI), and today's sharper query found nothing but was one query. It is new only if G3 passes (RV M4).

### Rivals
Depth: F full text, P part, A abstract, S snippet.

| Paper | What it does | Gap we keep | Read |
|---|---|---|---|
| Hansen & Wang, arXiv 2606.27326 | Same signal, for detection and curiosity; Dreamer 4 latent, CEM planning | No repair, no actor-critic in imagination | F, LIT |
| **LucidWM, arXiv 2609.37156** | Trust inside the lambda return, compounding, with a bias bound. Crafter 15.6% vs 9.0% on DreamerV3 (RV) | Categorical latent, no regeneration, no Atari, DIAMOND or diffusion by term search | P |
| **Density-Guided Bootstrap Boundaries, arXiv 2610.41022**, 29 Oct 2026 | Score-based proxy stops or softly gates imagined returns in DreamerV3. Cheetah 653.1 to 815.6 | Two extra networks, latent, truncates and does not regenerate. Those networks alone beat vanilla | P, RI |
| CRLA, Qian et al., openreview cYksYKbf6K | Truncates when rare actions are likely, Atari100k on DreamerV3 | Signal about actions, latent | S |
| Events, Not Pixels, arXiv 2610.29435 | Return error sits at events; real-frame patches | Diagnostic. It attacks our mechanism if M1 flags pixel change, not events | F, LIT |
| WorldCache, arXiv 2603.06331, ICML 2026 | Curvature score to cache easy tokens in diffusion world models, at inference | Spends less on easy parts. Whether the score comes from the denoising path is unconfirmed | Page title, S |
| Diffusion Rejection Sampling, arXiv 2405.17880, ICML 2024 | Scores samples at each step and refines with varying effort | Not world models, no agent | A, RV |
| M2AC, arXiv 2010.04893, NeurIPS 2020 | Uses a model prediction only when uncertainty allows | Masks and does not regenerate | A, RV |
| Horizon Imagination, arXiv 2602.08032, ICLR 2026 | Diffusion WM on Atari 100K keeps control with half the steps | No check; warns that steps may not buy score | A |
| EAWM, arXiv 2601.19336, ICLR 2026 | Event prediction during training | Changes training | LIT |
| IDM, NeurIPS 2021 | Learned discriminator weights imagined steps. Evaluator plus decoding constraint +26.6%, full IDM +41.6% on Walker-Walk | Trained evaluator; no Atari or diffusion | F, RI (corrects our "similar to Dreamer" note) |
| Probabilistic Dreaming, arXiv 2603.04715 | Particle filter and pruning; full version failed | Toy domain; supports our case | F, RI |
| WAV 2604.01985; C3 2512.05927; GIRL 2604.07426; TIF 2611.04873; EV-WM 2606.13053; arXiv 2512.05809 | Learned parts, real execution feedback, or a test-time verifier study where random scoring often does equally well | The last is the same warning as G3 | A or page |
| COPlanner, ICLR 2024 | Conservative rollouts, ensemble shown for MBPO | Latent, ensemble | S |

**Scoop risk is real:** LucidWM, Events Not Pixels, TIF and Density-Guided appeared in the last 6 weeks.

**Still not searched (RI):** diffusion self-consistency at inference; averaging in world models; 2025-2026 work citing DIAMOND; test-time scaling and test-time adaptation (Prof. Shen asked, AA); "Diffusion Models as Intrinsic Distribution Estimators for Self-Verifying" (openreview BxKtDd0pY8, S; the fetch failed today). S26 covers these.

### Name: propose to Prof. Shen, he decides on 13 Nov
**Yes, other papers are called SAVER, at least 10 ML titles.** The closest is SAVeR at ACL 2026. It sounds identical, and it has the same self-check, locate, repair pattern. A search for self-verification returned it first at 0.87, next result 0.52 (NC).

| Paper | Why it matters | Depth |
|---|---|---|
| **SAVeR, Verify Before You Commit, arXiv 2604.08401, ACL 2026 Main** | Highest. LLM agent audits its reasoning, locates violations, repairs | Read, NC |
| SAVER, Selective Auditing of Verbal Evidence for Error Recovery, arXiv 2608.22857 | Check, then redo | Record read, RV |
| SAVER, Style-Aware Visual Early Revision, arXiv 2508.03177, AAAI 2026 | Mitigates hallucinations by revising output | Record read, RV |
| SAVER, Less from More, arXiv 2610.10893, Oct 2026 | Exact capitals, RL post-training on video | Snippet, NC |
| SaVeR, arXiv 2406.02165, ICML 2024 | RL, and our target venue | Read, NC |
| SAVER, Safe Voltage Regulator, arXiv 2111.15152, IEEE PES GM 2022 | RL with a safety layer | Snippet, NC |
| SAVER toolbox, arXiv 2412.02940 | Neural network verification | Earlier read only |
| SAVER multimodal IE 2605.20713; low-dose CT 2607.03761; SAVeR² 2611.07482 | Name noise | Earlier read only |
| Quantile Regression RL with State... (ETH page); robotic stretcher, Ren et al. 2020 | Unresolved, title cut off | Snippet, NC |

No SAVER turned up in world models, model-based RL or diffusion sampling, from 3 searches. So this is a naming problem, not a scooping one.

**Proposal for 13 Nov.**
1. Title without "Test-Time", for example "Self-Verifying and Repairing Diffusion World Models". He should have this fact in hand: the cost falls on agent training, not on playing. "Test-Time" and "it's just the inference" do not fit the agent claim (RV M5).
2. Paper name: **DreamCheck if a full clash check clears it, otherwise SAVER-WM.** A sound-alike of SAVeR stays a sound-alike, which is why SAVER-WM is second. Inside the project nothing changes: `code_saver/`, `saver_atari/` and `Qbert+SAVER` labels stay.
3. Cite SAVeR as related work.

**Unchecked names.** DreamCheck: one search today, no ML paper in the top 5; a Spanish company has the name. SAVER-WM: one search today, no exact hit. Loupe and Redraft: not checked. VeriDream and ReDream: not verified. Memory leads, never verified, do not cite: SAVE (one letter away, check first), single-cell SAVER, memory-repair SAVER, `tf.train.Saver`. Run NC's full list in S26 before 13 Nov if Tavily allows.

---

## 3. Every step in order

Owners: **Main** = main Claude session, **New chat** = a session Khaled starts that has not opened `logs/dmd_qbertsaver_*`, **Khaled**, **Prof. Shen**.

**Dates.** A3 target 7 Nov 18:00. G1 from 9 Nov (nominal), 11 Nov (base). Full Qbert gate: earliest 22 Nov, **base 12 Dec at 50%, 18 Dec at the measured 43%** (Section 5). Experiments stop **Mon 21 Dec 2026** (6 Nov + 1.5 months): no new run starts after that, except the cases in A3.8. Runs already started on priority items 1-6, and reruns of dead runs, may finish. **Last read date Sun 10 Jan 2027.** Abstract 16 Jan and paper 22 Jan 2027 are tracker projections; icml.cc read today: "will be posted here soon".

**GPU side jobs (S5, S6b, S12, S15, S16, S25).** All 8 `long` job slots are held by workers, and c1 and c2 will fill both CSCC running slots, so a side job has no slot of its own. It borrows one: Khaled pastes `scancel` for one worker just after its run ends, and a new `job_side_then_worker.sh` runs the side job, then `exec worker.sh` (method as 28 Oct, R). Do not reuse `saver_atari/job_eval_then_worker.sh` as it stands, because it still sets its path to /l. The new job waits in the queue, so expect hours. Group side jobs so one borrow covers several.

### Phase A: protect the test (now to 9 Nov)

**S0. Save the plan tonight.** Owner: Main. A CPU job, `job_plan_copy.sh`, copies `MASTER_PLAN.md`, `A3_DRAFT.md` and `wf/r2/*` from the session scratchpad to `docs/plan_20261106/`. Today they exist only in `/tmp`. Write every step of this plan into `docs/TODO.md` and point line 82 at this plan, so a new chat stops following the old instructions. Test: `ls docs/plan_20261106/`; `grep S32 docs/TODO.md`. Kill: none, S1 needs it. GPU-days 0. Latest 6 Nov 23:00.

**S1. Approve A3 and this plan.** Owner: Khaled. Read the text in `docs/plan_20261106/A3_DRAFT.md`, not a summary. His choices, all design and not plain corrections:
- (a) Second game at 5 runs per arm.
- (b) CrazyClimber arms may start before the gate is read, if G1 passed.
- (c) Last read date Sun 10 Jan 2027, with the A3.8 exceptions to the 21 Dec start limit.
- (d) Git.
- (e) Retry barred from the rescue. The other way is a 9-step DIAMOND arm (3.0x) for it to compete against, at more GPU-days; A3 would then need both labels 70-79 and a Holm rule back.
- (f) More imagination and Assault reproduction sit above CrazyClimber arms. Cost: those arms end about 1 Jan at 50%, not 24 Dec.
- (g) Dead-run minimums in A3.5: 8 scores per 10-run arm, 4 for G1.
- (h) The averaged-model arm (TODO line 76): his yes or no here, then Prof. Shen's in S10.
- (i) OK on this plan (TODO line 79). `CLAUDE.md` calls the paper plan a draft until both of them approve.
Test: a written OK. Main reminds him at 12:00 on Sat 7 Nov. Kill: if the first `.run_is_over` on labels 1-4 comes before his OK, take the A2-only branch in S2. GPU-days 0. Target 7 Nov 17:00. Hard stop: that first `.run_is_over`, est 7 Nov 23:30 or later.

**S2. File A3 before any of runs 1-4 reports.** Owner: New chat, because Main's transcript and its run-watch cron have opened `logs/dmd_qbertsaver_*`. It reads only `docs/plan_20261106/A3_DRAFT.md` and `ls .run_is_over`. Khaled pastes one line to start it: `Follow filing steps 2-5 in docs/plan_20261106/A3_DRAFT.md. Do not open logs/dmd_qbertsaver_*.`
File: append to `saver_atari/PLAN_AGENT.md`. A1 and A2 stay as written. sha256, copies and any `git init` run in `file_a3.sh`, a CPU job on `cscc-cpu-p`. Test: filing steps 2-5 in A3_DRAFT; sha256 and time in R. Also rerun the power table and the Section 5 dates in a CPU job, `saver_atari/job_power.sh`, because all figures here are hand calculations; this changes the plan's text, not A3's rules. GPU-days 0. Target **7 Nov 18:00**. Hard stop as S1.
- **A2-only branch, if a score lands first.** File with the extra line in filing step 2. Exploratory: labels 5-9, 15-19, 25-29, A3.6, A3.7 and the lane rule. A2's gates stand at 5 vs 5, read when labels 10-14 and 20-24 end, about 23 Nov at 50% (est, CH). A2's "other games only after this gate" stands, so CrazyClimber arms wait for it. Queue: 20, 14, 21, 22, 23, 24, then the reproduction lines as today.

**S3. Six-step smoke passes.** Owner: Main; the run-watch session holds it overnight. Job 375964, `logs/smk_six_375964.out`. Test: no traceback; `grep num_steps_denoising runs/_smoke_saver_qbert_20/config/trainer.yaml` shows 6 (this file drives resume, CS); no `[saver]` lines. Kill: two failures, stop and ask Khaled. **If 375964 has not started by 7 Nov 06:00,** label 20 becomes the test: it goes to the queue head, the next pop runs it, and the same checks apply to its config and first hour of log. GPU-days 0.1. Earliest 6 Nov 21:09 (Slurm est), latest 7 Nov 09:00.

**S4. Fill the queue, arms interleaved.** Owner: Main. File: `docs/queue.txt`, changed only by `queue_edit.sh`, a CPU job that holds `flock docs/queue.lock`. `worker.sh` pops under that lock, and the login node allows no `flock`. A line must read `Qbert+SAVER:20`; `Qbert:20` silently runs 3 steps in another folder (CS). Labels 10-13 are already held by workers. 14 is at the head today and has not started.
- After S3: `Qbert+SAVER:20` goes to the head, then 14, then 21, 22, 23, 24, ahead of every other line. 6 steps has no run yet, so it goes first.
- After A3 is filed, final order: 20, 14, 21, 5, 22, 23, CrazyClimber:1, CrazyClimber:2, CrazyClimber:0, 15, 24, 6, 16, 25, 7, 17, 26, 8, 18, 27, 9, 19, 28, 29, CrazyClimber:4, CrazyClimber:3, Assault lines.
- Interleaving spreads the arms in time, because all gates compare batches (CS). The three nearly finished CrazyClimber runs keep the baselines moving for about 3 GPU-days (CH).
- When their turn comes, S20 and S23 go in ahead of the Assault lines, S21 after them, and S24 last (Section 5 order).
Test: `cat docs/queue.txt`. GPU-days 0. Latest: before the next queue pop for the first part, so read `squeue --start` first (c1 at 7 Nov 09:29 at the last read); right after S2 for the second.

**S5. Freeze `code_saver/`.** Owner: Main. Files: new `code_saver2/`, plus a `CODE` variable in `job_saver_agent.sh`, replaced as a new file and never edited in place. Why: fresh runs copy `code_saver/src` at start. Also:
- A CPU job records the sha256 of every `*.py` under `code_saver/src/` in R, before label 14 starts (c1, 7 Nov 09:29 at the last read). A whole-folder hash cannot hold, because fresh starts write `tmp*wandb-*` folders into `code_saver/`.
- Add case lines for `3?|4?|5?|6?|7?|8?|9?` first: an unknown label falls through to full SAVER with no error.
- Print arm and flags in the job header (CS 3).
- Review A2's code with ponytail-review (AA).
Test: the hash list in R; a smoke of one new label shows the right arm. Kill: no new-arm code before this is done. GPU-days 0. Latest 8 Nov, by a borrowed slot.

**S6. Fix the watch.** Owner: Main. Files: `check.sh`, a new `worker.sh` (replaced as a new file, never edited in place), a CPU chain `job_watch.sh` modelled on `safe_copy.sh`, `docs/run_watch_prompt.md`, `~/khaled_safe/safe_copy.sh`.
- `check.sh` loops over `runs/*_seed*`, not a fixed list. It loops 0-4 today and has no `crazyclimbersaver` entry, so most arms are invisible.
- `check.sh` prints `RUN OVER` only. It prints no return lines and no `final_return_mean` for gate labels, finished or not. Only S13's and S17's scripts read scores.
- A stale log over 60 min writes `Problem:` to `docs/WATCH.txt` from inside Slurm, and the same line reaches Khaled as a push alert with a paste-ready `scancel` or requeue command. He acts at his next waking check.
- New `worker.sh`: a stale log over 60 min makes the job requeue itself, as its time-limit trap does. This takes no strike. The header of `worker.sh` says the submit filter rejects wait or poll loops, so test one sbatch first.
- `push_back` in the new `worker.sh` puts a first-strike `Qbert+SAVER:` rerun at the queue head (A3.5).
- A non-empty `docs/failed_runs.txt` writes `Problem:`, because `worker.sh` drops a run after two strikes and moves on. Free space on /nfs-stor is logged in the same pass (Section 10).
- `job_watch.sh` writes epochs for all labels to `docs/progress.tsv` from now on; its last row is 30 Oct 06:47. The Friday capacity number uses `stat` times of `checkpoints/agent_versions`, which also give the 6 Nov baseline.
- Backup: copy gate labels first, and neither a mismatched checkpoint nor hitting MAX may end the chain (AA: "fix the backup" was only resubmitted; `safe_copy.sh` goes in name order, so `qbert_saver_*` would be left out).
Test: a test `Problem:` line appears in `docs/WATCH.txt` from a job and reaches Khaled; `./check.sh` lists every running label. Kill: if the submit filter rejects the chain, keep the 2-hour session watch and say so; if it rejects the in-job restart, a night freeze still costs hours, and the plan says so. GPU-days 0. Latest 8 Nov.

**S6a. Ask HPC about the freezes.** Owner: Khaled. Ask about both freezes (2-4 Nov, 5-6 Nov) and the `sacct` outage. His "no need" on 4 Nov covered /l only. Test: the reply is in R. Kill: no reply by 13 Nov, record it and go on. GPU-days 0. Latest 9 Nov.

**S6b. Test one restore.** Owner: Main. Side job: restore `_smoke_saver_qbert_10` from `~/khaled_safe` into a new folder and run one epoch. Test: `state.pt` loads and one more epoch lands. Kill: 2 failures, stop and ask Khaled. GPU-days 0.1 est. Latest 13 Nov.

**S6c. Renew the session watch.** Owner: Main. It expires 7 days after it was made. Test: the new cron is listed. Kill: drop it when S6's chain has run clean for a week. GPU-days 0. Latest 12 Nov.

**S6d. Second copy of checkpoints.** Owner: Khaled, Main. `/l` is mounted (6 Nov, `ls` works), but what survived is unchecked (AA). A CPU job lists what survived; then Khaled picks where the second copy goes. Test: the list is in R and the first copy has ended fail=0. Kill: if /l is still unsafe, record that one copy remains. GPU-days 0. Latest 13 Nov.

**S7. Raise lanes to 13 or more.** Owner: Main; Khaled pastes any `scancel`. Why: at 12 lanes or fewer, the 25th new run falls into a third wave and costs about 8 days at base capacity (Section 5).
1. Record the real limits: R 26 Oct says `long` 8 jobs, 12 GPUs; `cscc-gpu-qos` 2 running jobs, 4 GPUs. If that holds, today's 8 + 3 workers give 10 lanes running at once, not 11.
2. Convert workers to `--gres=gpu:2`, one at a time, when a run ends: save, `scancel`, item back at the queue head (method as 26-29 Oct). Each conversion requeues a lane; today's requeue wait was about 12 h (LIVE), so count it.
3. Goal 12 on long plus 2-4 on CSCC, up to 16. New CSCC workers use `--time=2-00:00:00`: R 26 Oct records a 2-day wall, and the 1-day limit is our own setting.
Test: `squeue` shows the GPUs held; each 2-GPU lane holds about 7.1 ep/h. Tested fine on 26 Oct (R), so the 6 Nov remark that it was never tested was wrong (AA). Kill: a 2-GPU lane under about 3 ep/h for hours goes back to 1 GPU. One slowed to 2.7 ep/h on 29 Oct, then recovered (T). GPU-days 0. Earliest 7 Nov, latest 16 Nov.

**S8. Finish the tool install.** Owner: Main. Update three lines in project `CLAUDE.md`: "Five seeds per arm" becomes the A3 design in runs, add "never print return lines for gate labels", and point the start-of-session read list at this plan. Test: `grep`, and a new session quotes one project rule, which is the first proof that the file loads. GPU-days 0. Latest 8 Nov.

**S9. Bring the records up to date.** Owner: Main. Test: `grep` finds each new line, and T has no line left open without a reason. GPU-days 0. Latest 12 Nov.
- `saver_atari/RESULT_krull.md` from `out/krull` reports in the backup tree. It has been missing since 30 Oct, and numbers from it went to Prof. Shen (AB 5.1).
- `RESULT_qbert.md` in `saver_atari/`: append E2, E3, H5, J1, J2 and the stricter C1 interval (AB 5.4).
- Append corrections to the soup "Holm pass" wording, RESULT_boxing "selection beats all", RESULT_a10 "repair does nothing" and RESULT_a12 "imagining is better" (AB 5.2, 5.5, 5.6, 5.8).
- Add R lines for the holds, A2, 375952, 375964. R's 17:15 line already covers the freeze, the restart and 375963.
- Clear stale T lines (AA section 6), plus lines 32, 33 and 36, which AA does not list.
- `docs/PAPER_PLAN_ICML27.md`: fix the 55-day budget, the loose gate wording and "Krull check 0.606", which is h and not M1 (AA section 6). Every session reads this file, so point it at this plan.
- Khaled opens the links in `docs/related_work.xlsx`, which nobody has checked in Excel (AA).
- Add a new handoff. `HANDOFF_20261029.md` still shows /l paths.

**S10. Tell Prof. Shen.** Owner: Khaled, with a humanized draft from Main. Message:
- M1 equals flow instability.
- The running agents use M1, not h. The 6 Nov update said otherwise (AA).
- The base stays DIAMOND, and the averaged model is a baseline (AA).
- The framework stays. The deciding test is running.
- Cost falls on agent training, not on playing.
- Title and name proposal; the venue needs his confirmation (T).
- Averaged-model arm (TODO line 76) and approval of this plan.
Test: raised on 13 Nov. Open since 4 Nov. Latest 13 Nov.

**S11. Deck for 13 Nov.** Owner: Main, Khaled. Raw value + (%), each metric's scale, no repeats. Include the capacity number, G1 if ready, the name proposal, and the standard framework figure he asked for (S28 first version). Test: every number has an R or RESULT line. Latest 12 Nov.

**S12. Offline report-only job.** Owner: Main. New job on Qbert, Krull, Boxing in the backup tree (`runs/*_seed*/checkpoints/agent_versions` hold 950..1000). Scores frame-level top 10 of 32 per step, repaired frame kept in the context, checkpoints 1000, 995, 990, the nearest kept to the agent's pair, vs DIAMOND and random 10 of 32. Reports LPIPS and reward error with intervals, plus event-window intervals for h and M1, on base A as well as base WE. It reads no gate. Limit: no mid-training checkpoints kept on finished runs, so it does not test a model in training. Test: a report line in `saver_atari/RESULT_a13_offline.md`. Kill: 2 failed fixes, report as not run. GPU-days 0.5 est. Earliest 8 Nov, latest 20 Nov.

**S13. Log SAVER runs 1-4, read G1.** Owner: Main. File: R. Finish at 7.1 ep/h: run 1 7 Nov 23:30, run 3 8 Nov 12:50, run 2 8 Nov 15:15, run 4 9 Nov 01:50 (CH). At 50%: 9 to 11 Nov. Test: `final_return_mean` lines of labels 1-4 only; G1 by `saver_atari/gate_g1.py`, a CPU sbatch written by 8 Nov, which reads labels 0-4 and the reproduced runs and prints nothing about other arms. Kill: G1 sets the lane rule and nothing else; no tuning and no verdict on the method. GPU-days 7.3. Earliest 9 Nov, base 11 Nov.

### Phase B: Qbert gate (7 Nov to 12-18 Dec base)

**S14. The 25 new Qbert runs.** Owner: Main, via `worker.sh`. Random 10-19 (58.7 GPU-days), 6 steps 20-29 (58.7), SAVER 5-9 (29.4). Test: each run has `.run_is_over` and a 100-episode `final_return_mean`, which `gate_qbert.py` reads and nobody reads before S17; R says `RUN OVER` until then. Arm from the S5 job header, because 31% of frames repaired is the same on top-k and random and proves nothing (CS). `num_steps_denoising` 6 in every 6-step config. Dead-run rule from A3. Kill: two strikes on one run, stop and ask; then A3.5 decides. Earliest 22 Nov, base 12-18 Dec.

**S15. Measure overhead.** Owner: Main. New `saver_atari/job_overhead.sh`, a side job of 6 h, one arm at a time. CS found only A100-SXM4-40GB in the records. Test: every row in Section 4 filled from a job id. GPU-days 1. Earliest 9 Nov, latest 20 Nov.

**S16. Code the added arms, smoke each.** Owner: Main, ponytail-review. File: `code_saver2/`. Order: case lines for 80-84 and 90-94 (config only), Averaged, h, Retry, LucidWM-form, Truncate. Definitions in A3.7. Do this now though lanes come later, so nothing waits. Test: smoke per arm, as S3. For arm 80, confirm `steps_per_epoch` 760 in the run's `config/trainer.yaml` and 760 x 480 = 364,800 imagined frames per epoch. Kill: an arm that cannot run after two fixes is dropped, and the paper says so. GPU-days 2 est. Earliest 9 Nov, latest 27 Nov.

**S17. Run the gate.** Owner: Main, then Khaled and Prof. Shen. New `saver_atari/gate_qbert.py` as a CPU sbatch (`scipy.stats.ttest_ind(equal_var=False)`, as in Q), output `saver_atari/RESULT_agent_qbert.md`. Prints G1, G2, G3, every run, the same without run 0, an exact permutation test, and the "what G1 needs" sum. Test: as written in A3. Kill: the rule decides, no post-hoc rescue. GPU-days 0. Earliest 22 Nov, base 12-18 Dec, latest 10 Jan.

**S18. Second opinion on the gate.** Owner: Main, as a separate agent with no sight of the plan's hopes. Input: raw `final_return_mean` and A3. Test: recomputes the same intervals. Kill: any mismatch blocks reporting. Same dates as S17.

### Phase C: spend by priority (Section 5 gives the order; Section 6 overrides it on outcome)

**S19. Finish reproduction.** Owner: Main. Queue items CrazyClimber:0-4, Assault:0-4. Output `RESULT_crazyclimber.md`, `RESULT_assault.md`. The offline SAVER evaluation in `job_atari.sh` (line 52 on) still fires in the job that ends a game's 5th run, on the same GPU, about 25 min on Qbert (R). Keep it, report-only (A3.10); T lines 18 and 23 stay open for it. Test: the rule in the root `PLAN.md` A7, as for Krull. Kill: outside the rule means skip that game for the claim and write why before any arm score. GPU-days 8.7 + 17.9. CrazyClimber latest 12 Dec. Assault base before 21 Dec (est); it is excepted from the start limit if it slips.

**S20. Averaged model, 5 runs.** Owner: Main. Labels 30-34. Test: as S14. G4 read per A3. GPU-days 25 est. Starts when Qbert labels are all started (base 30 Nov), if Khaled and Prof. Shen said yes in S1 and S10.

**S21. CrazyClimber arms, 5 per arm.** Owner: Main. Labels 0-4, 10-14, 20-24, `CrazyClimber+SAVER:`. Starts only if G1 passed, after items 3-5 have lanes; analysed only after the Qbert gate passes. Test: as S14. Kill: A3.8 removes unstarted labels on outcomes 2-6. GPU-days 88. Base about 6 Dec to 1 Jan (est).

**S22. Second-game gate.** Owner: Main, then Prof. Shen. Test: G1, G2 and G3 all pass on that game. Kill: not all three means a Qbert-only result; Assault and Krull cannot rescue it. GPU-days 0. Earliest 5 Dec (est), base 1 Jan (est), latest 10 Jan.

**S23. More imagination, 5 runs.** Owner: Main. Labels 80-84. Exploratory. Test: as S14, plus its interval against SAVER labels 0-9 (A3.7). Kill: cut only from the bottom of the list. GPU-days 32 est (549 s per epoch, about 6.4 days per run, CH). Starts with S20 (base 30 Nov), ends about 13 Dec (est).

**S24. Rivals on Qbert, estimates only.** Owner: Main. Labels in priority order: 60-64 h (30), 70-74 Retry (39), 50-54 LucidWM-form (25), 40-44 Truncate (25), all est. Cut from the bottom. Test: interval against SAVER labels 0-9, cost stated. Latest start: can end by 21 Dec, except h under outcome 2: start by 27 Dec, end by 10 Jan (A3.8).

**S25. Explain Krull.** Owner: Main. Analysis job on `a10_reports/` and `krull_a10fresh`. Hypothesis: events are dense (56.9% of steps, A10), so a rare-event check has less to find; the reward head is weak on real frames (0.205 vs 0.055, A10); and frame quality may not limit score, since n = 1 beats n = 3 there (DP). Test: a numbers-backed reason appended to `saver_atari/RESULT_krull.md`. Kill: 2 attempts, then report as unexplained. GPU-days 0.5 est. Earliest 16 Nov, latest 11 Dec.

**S26. Rival and name re-search.** Owner: Main with paper-lookup. File: `docs/LITERATURE_20261104.md`. On 10 Nov for names and the searches in Section 2. On 1 Dec and 8 Jan again. Read DiffRS, M2AC, CRLA and WorldCache in full, and add test-time scaling. Correct the DreamLedger line in that file: RI found it is not a rival. Test: read or snippet recorded per paper. Kill: 2 Tavily 429s, stop and say so.

**S27. Stop experiments.** Owner: Main. No new run after 21 Dec, except the A3.8 cases. Test: R has a line for every run, and every label without a final score on 10 Jan is listed as a drop. On 21 Dec, and again on 10 Jan.

### Phase D: paper (from 14 Nov, full time from 22 Dec)

**S28. Figure 1 and the method text.** Khaled, Main. Section 9. First figure draft 12 Nov for S11. Test: Prof. Shen can say what changed from one figure. Latest 27 Nov.

**S29. Paper tools.** Owner: Main. Install `ml-paper-writing` as a plain pinned copy with TL's overrides, through a job; today's rules forbid `curl` here. Test: a new session lists the skill. Earliest 16 Dec. Parked until then.

**S30. Final table job.** Owner: Main. One sbatch job builds every table from `final_return_mean`. Test: all numbers trace to R. Latest 11 Jan, after the last read date.

**S31. Draft, review, submit.** Owner: Khaled, Main. Dates in Section 9. Test: Prof. Shen's OK on 15 Jan. Latest 22 Jan 2027 AoE.

**S32. Confirm the deadline.** Owner: Main. Read `icml.cc/Conferences/2027/CallForPapers` every Friday. If dates move earlier, cut from the bottom of Section 5. Test: a dated line in T each Friday.

---

## 4. Experiments matrix

### Benchmark
Atari 100k, paper protocol: 100k real steps, 1000 epochs, final test of 100 episodes, epsilon 0 (PA). Games fixed before results, 23 Oct, no score seen (RV): Qbert, CrazyClimber, Assault, Krull. Boxing is out of agent score because it sits near its ceiling, and stays for the offline check (PP). All 26 games would cost about 780 GPU-days per arm (PP), so state the limit in the paper.

**Say runs, not seeds.** `common.seed` is ignored; the trainer calls `set_seed(torch.seed() % 10 ** 9)` (`trainer.py:48`). The official code does the same. Baseline and arms share GPU type, torch build and git hash, and no bias mechanism was found, but baseline resumes differ (CS).

**Repair checkpoints.** The two newest files in `agent_versions`: latest epoch plus last multiple of 5, ages 1 and 2-6 epochs. Repair starts at epoch 7 (`utils.py:222-230`, `saver_sampler.py:33`, CS). "Saved every 5 epochs" in PA and PP is wrong for this pair.

### Arms (Qbert unless stated; 5.9 d SAVER class, 4.0 d 3 steps, est, from R, T rates)
| Prio | Arm | Labels | Denoiser calls | Code | Nominal GPU-days |
|---|---|---|---|---|---|
| 1 | **SAVER** | 0-9 | ~1.94x (CS) | exists | 7.3 + 29.4 |
| 1 | **Random flags** | 10-19 | ~1.94x | exists | 58.7 |
| 1 | **DIAMOND 6 steps** | 20-29 | 2.0x | exists, config | 58.7 |
| ref | DIAMOND 3 steps | reproduced | 1.0x | exists | done on Qbert, Krull |
| 2 | CrazyClimber reproduction | 0-4 | 1.0x | exists | 8.7 |
| 3 | Averaged model (no check) | 30-34 | 1.0x | new | 25 est |
| 4 | **More imagination**: 3 steps, 1.9x frames | 80-84 | 1.9x | config only | 32 est |
| 5 | Assault reproduction | 0-4 | 1.0x | exists | 17.9 |
| 6 | CrazyClimber, 3 arms | 0-4, 10-14, 20-24 | as above | exists | 88 |
| 7 | SAVER with h | 60-64 | ~1.9x | new, small | 30 est |
| 8 | Retry | 70-74 | about 2.9x | new | 39 est |
| 9 | LucidWM-form return weighting | 50-54 | 1.0x | new, small | 25 est |
| 10 | Truncate | 40-44 | 1.0x | new, small | 25 est |
| 11 | Baseline alarm: 3 steps from `code_saver/` | 90-94 | 1.0x | config only | 20 est |
| 12 | Averaged on other games; Assault, Krull arms | | | | 40-90 per game, est |

**More imagination, keys confirmed in code.** `actor_critic.training.steps_per_epoch` sets actor-critic steps (`trainer.py:334`). Each step imagines `backup_every` 15 frames (`actor_critic.py:77`) for 32 trajectories, so 400 x 480 = 192,000 per epoch, matching the smoke's count. Setting 760 gives 1.9x frames and 1.9x updates, and the first epoch stays at 5000. It needs only a `8?)` case line with `SAVER_IMAGINATION=0`. `batch_size` is the other route, but it holds updates fixed and raises memory, so it is not used.

**Why it exists.** G2 tests one way to spend the compute, and the project's own data says it is a poor way (Boxing +1.1% [-1.0, +3.1], RESULT_boxing.md; A8 "worse than 3 everywhere", though Qbert improved, A10). So G2 alone does not answer "SAVER beat a strawman" (RV H6). The arm sits above CrazyClimber arms so that it exists at base capacity. If its interval lies above SAVER, "at equal compute" narrows to "against extra denoising steps" (A3.7).

**Retry (Khaled's version, fixed per RV M6).** A second try from the same noise returns the same frame, because `_rep` is deterministic, so try 2 uses new noise. A fixed DEV threshold cannot hold while the model trains (PL A9), so the threshold is the 70th percentile of z in the current batch, recomputed each batch. z for the re-check is read from the current denoiser's own estimates inside `_rep`, at no extra call; this needs a code change. Static shapes pay both tries: 1 + 2 x 3 x 10/32 = about 2.9x, 7.8 days per run (est). No arm matches that compute, and the paper says so. So Retry stays an estimate and cannot enter the rescue: its comparators cost about 1.94x and 2.0x, so a win there would be at about 1.45x their compute (S1 choice e). It answers Prof. Shen's "how can you make sure your new generation is better?", which nothing else in the method does (AA).

**LucidWM-form.** `lambda_t = lambda x tau_t`, compounding, with `tau_t = min(1, median z in batch / z_t)`. It has no setting to tune. PP's out-of-scope sentence covers IDM only, so the old "(PP)" citation is removed. LucidWM's trust head cannot port to DIAMOND.

**Truncate.** With a fixed 10 of 32 flagged per step, the first flag lands around step 3 of 15 if flags are independent (est, CH), so expect short returns. Definition stays as PP.

**"SAVER with h" is our own arm, not a paper** (RV L5).

### Decision rules
In A3, in full. In short:
- **G1** SAVER 0-4 vs 5 reproduced, registered 25 Oct. **G2** 0-9 vs 20-29. **G3** 0-9 vs 10-19. Welch 95%, lower bound > 0, all three needed. No correction on this route (CS). Joint false-positive about 0.2-0.3% if all arms are equal, with correlation 0.5 for all pairs (CS). G1 shares only labels 0-4 with G2 and G3, so its correlation is about 0.35 and the rate about 0.1-0.2% (hand est, S2 rechecks). Realistic worst case about 2.5%, where only G3 protects the claim, and up to about twice that if scores are two-humped (CS).
- **No more runs.** Report without run 0 as a sensitivity check. "Passes only with run 0" is never reported without that caveat. Primary stays Welch 95%, with no bootstrap gate on one game (CS).
- **Dead run:** rerun the same label, never exclude on score, list every drop. Strike-1 Qbert reruns go to the queue head. After two strikes, one restart from zero, then a listed drop. Minimum 8 scores per 10-run arm, 4 for G1.
- **Second game:** CrazyClimber, Assault, Krull. One named game, G1-G3, no correction.
- **G4:** estimate, "no difference shown" is a win for neither side.
- **Rivals:** estimates with intervals. No Holm.
- **Rescue:** only in outcome 2. h only, vs random flags, 6 steps and 3 steps, one-sided 0.025 each, all three needed. It stays exploratory until h passes the second game. G3 and the rescue together give up to about 5% worst case on Qbert alone (est).

### Power (hand calculations, good to 2-3%; S2 reruns them)
| Comparison | SD | Observed gap to pass | True gain for 80% power | Source |
|---|---|---|---|---|
| G1, 5 vs 5 | 376 | +549 (+12.6%) | +760 | RV, CS |
| G1, SAVER SD 550 | 550 / 376 | about +705 | about +970 | CS |
| **G2, G3, 10 vs 10** | 376 | +354 | +499 | CS |
| **G2, G3, 10 vs 10** | 550 | +517 | +729 | CS |
| All three at 80%, G1 5 vs 5, G2 and G3 10 vs 10 | 376 / 550 | | about +780 / +1010 | CH; S2 rechecks |
| CrazyClimber, 5 vs 5, one test | 12564 | +18300 (+18%) | about +25100 (+25%) | RV |
| CrazyClimber, 5 vs 5, all three | 12564 | | about +29900 (+30%) | CH, scaled from CS |
| Assault, 5 vs 5, one test | 208 | +304 (+20%) | about +420 (+27%) | RV |
| Assault, 5 vs 5, all three | 208 | | about +495 (+32%) | CH, scaled from CS |
| Krull, 5 vs 5, one test | 847 | +1235 (+15%) | about +1700 (+20%) | RV |
| Krull, 5 vs 5, all three | 847 | | about +2020 (+24%) | CH, scaled from CS |

The Qbert "all three" row assumes the same gain against all three comparators. CS's +586 / +856 assumed G1 at 10 vs 10; G1 is fixed at 5 vs 5, and alone it has about 56% / 69% power at those gains (hand est). The second-game rows scale CS's joint 896 at SD 376, about 2.38 SD. Three tests at 80% each give about 61% jointly (CS). SD 550 is a rough guess; 165 is the floor from run 0's own noise. More test episodes will not help, since that noise is about 6% of the variance between runs (CS).

**What G1 needs.** With SD 376 the mean must exceed about 4917; with SD about 800, about 5352 (RV). Run 0 is 6046, so runs 1-4 must average about 4900 to 5180. The floor is about 4830 if they agree exactly (RV M10, CS).

### Overhead table (paper must report)
| Row | Value now | Status |
|---|---|---|
| Denoiser calls vs DIAMOND | 5.81 vs 3 per frame, 1.94x | CS |
| Imagination speed | 1.03 vs ~1.75 it/s | Smoke only, PA |
| Extra denoiser calls for the check | 0 | `saver_sampler.py` |
| Time of the check itself | measure | S15 |
| Wall time, 1000 epochs | ~5.9 vs ~4.0 days | From ep/h, est; replace in S15 |
| GPU memory | measure | 2 extra denoisers |
| Extra trained networks | 0 | By design |
| Code added | 75-line sampler + 8 diff lines | `wc`, `diff -r` |
| Disk per run | measure | 11 kept every 5 epochs, plus latest epoch |

### Published context (no runs, not matched compute)
From PB, mean return at 100k. "Own" = read in the method's own paper.

| Method | Assault | CrazyClimber | Krull | Qbert | Runs | Source |
|---|---|---|---|---|---|---|
| Random (DP) | 222.4 | 10780.5 | 1598.0 | 163.9 | | DP |
| Human (DP) | 742.0 | 35829.4 | 2665.5 | 13455.0 | | DP |
| DIAMOND | 1526.4 | 99167.8 | 8610.1 | 4499.3 | 5 | Own |
| SimPLe | 527.2 | 62583.6 | 2204.8 | 1288.8 | 5 | Via DP |
| TWM | 682.6 | 71820.4 | 6349.2 | 3330.8 | 5 | Via DP |
| IRIS | 1524.4 | 59324.2 | 6616.4 | 745.7 | 5 | Own |
| STORM | 801 | 66776 | 8413 | 4522 | 5 | Own |
| DreamerV3, current arXiv (use this set) | 683 | 86225 | 8171 | 2921 | 5 | Own |
| DreamerV3, v1 (DP uses this) | 706 | 97190 | 7782 | 3405 | | Own |
| EADream (EAWM, own citation) | 883.4 | 89038.6 | 8729.6 | 1664.4 | 5 | Own |
| EASimulus (EAWM) | 2112.7 | 79274.4 | 9065.0 | 3649.2 | 5 | Own |
| Simulus | 1822.8 | 93433.2 | 6677.3 | 2425.6 | 5 | Own |
| EDELINE | 1225.8 | 101781.0 | 9748.8 | 6776.2 | **3** | Own |
| TWISTER | 721 | 81880 | 8839 | 3197 | 5 | Own |
| BBF (model-free) | 2098.5 | 58431.8 | 8223.4 | 4447.1 | 50, snippet | Via DP Table 6 |

PB's full table of 26 rows is in `wf/r2/published.txt`; S0 copies it to `docs/plan_20261106/r2/`.

Caveats: DreamerV3 has three score sets. Re-runs of the same method move 8-17% (PB). EAWM tuned on 6 games including Assault and Krull. Evaluation differs: STORM 20 episodes; IRIS and Simulus 100; DreamerV3 reports none separately. Compute differs (DIAMOND 13M parameters, 2.9 days; IRIS 30M, 4.1 days; DreamerV3 18M, under 1 day; PB).

DP's step table: n = 1 beats n = 3 on Asterix, Krull (9105.1 vs 8610.1) and Pong; CrazyClimber and Assault lose when steps drop (99167.8 to 87233.0; 1526.4 to 782.5). So frame quality seems to matter more on those two, which sets the second-game order (RV H5). Qbert is not in it, and nothing there covers 6 steps.

---

## 5. Capacity, dates, cuts

**Planning case 50% of nominal, with the measured 43% shown beside it, re-measured every Friday from 13 Nov (S6).** 50% assumes the freezes stop. 43% is the mean of the five whole-run shares below.

**Measured (RV H3, checked against R).**

| Run | Share of 7.1 ep/h, whole run so far |
|---|---|
| Run 0 | 57% |
| Run 1 | 43% |
| Runs 2, 3 | 37-38% |
| Run 4 | 38% |
| All 4 lanes, 29 Oct 22:28 to 6 Nov | 19-28% |
| 27-29 Oct | near 100% |

Loss comes in bursts: freezes, and some self-inflicted pauses. The last freeze has no known cause, so nothing shows it will stop.

**Budget to 21 Dec (44 days), nominal GPU-days.**

| GPUs | 100% | 85% | 50% | 43% | 40% |
|---|---|---|---|---|---|
| 10 | 440 | 374 | 220 | 189 | 176 |
| 12 | 528 | 449 | **264** | 227 | 211 |
| 16 | 704 | 598 | 352 | 303 | 282 |

These count the GPUs from 6 Nov. 5 lanes run now and 10 is the cap until S7 ends. With 10 GPUs to 16 Nov (S7's latest) and 12 after, the budget is 254 at 50% and 218 at 43% (CH).

**What fits, in priority order.**

| Through item | If G1 passed, running total | If not, running total (no CrazyClimber arms) |
|---|---|---|
| 1 Qbert, 30 runs | 154 | 154 |
| 2 CrazyClimber reproduction | 163 | 163 |
| 3 Averaged model | 188 | 188 |
| 4 More imagination | 220 | 220 |
| 5 Assault reproduction | 238 | 238 |
| 6 CrazyClimber arms | 326 | skipped |
| 7 SAVER with h | 356 | 268 |
| 8 Retry | 395 | 307 |
| 9 LucidWM-form | 420 | 332 |
| 10 Truncate | 445 | 357 |
| 11 Baseline alarm | 465 | 377 |

Add about 5 for S12, S15, S16. Plain reading:
- **Base, 12 GPUs at 50% (264), G1 passed:** the Qbert gate, the averaged model, More imagination and both reproductions by 21 Dec. CrazyClimber arms all start by then and end about 1 Jan, 11 days past the stop. No rival fits.
- **Base, G1 not passed:** through Assault reproduction, and most of h.
- **12 GPUs at 43% (227):** through More imagination either way. If G1 passed, CrazyClimber arms end about 9 Jan, one day inside the last read date.
- **10 GPUs at 50% (220):** the Qbert gate, CrazyClimber reproduction, the averaged model and most of More imagination.
- **16 GPUs at 50% (352):** G1 passed, through CrazyClimber arms and most of h. Not passed, most of Truncate.
- **12 GPUs at 85% (449):** G1 passed, just short of item 10. Not passed, everything.

**Full gate date (hand-stepped per lane, est; CH).** A run takes 5.87 days / share. The fixed design has 25 new runs. 12 lanes clear 24 in two waves, so the 25th waits for a third.

| Lanes | 100% | 85% | 60% | **50%** | 43% | 40% | 25% |
|---|---|---|---|---|---|---|---|
| 10-12 | 25 Nov | 28 Nov | 6 Dec | **12 Dec** | 18 Dec | 20 Dec | 10 Jan, with drops |
| 13-16 | 22 Nov | 25 Nov | | 4-8 Dec | about 9 Dec | 11 Dec | about 26 Dec |

The 10-12 row counts 12 lanes. With 10 lanes through S4's order the 50% date is about 14 Dec (est), and each S7 conversion adds its requeue wait.

**At 25%,** inside the recent 19-28%, a run takes 23.5 days. The third wave would start about 23 Dec and end about 16 Jan, past the last read date. Those labels (1 at 12 lanes, 5 at 10 lanes) become listed drops under A3.5, and the gate is read on 10 Jan. At 28% the third wave starts about 19 Dec and ends about 9 Jan, which still fits. That is why the last read date is 10 Jan.

So **16 Nov is gone.** The old date assumed 5 runs per arm at nominal speed. At 50%, the gate is about 8 days earlier with 13 lanes than with 12. That is why S7 aims past 12.

**CrazyClimber arms** at 12 lanes: 50% ends about 1 Jan, 60% about 23 Dec, 16 lanes at 50% about 22 Dec (est). They cannot wait for the gate at base capacity: starting after 12 Dec with items 3-5 ahead of them, they would miss the last read date. Hence A3's lane rule: when no Qbert label is left to start, lanes take the list above, and CrazyClimber arms start only if G1 passed. This replaces A2's "other games only after this gate". Starting them cannot affect any Qbert result, because no Qbert run depends on it.

**Cut order: from the bottom of the list above, never by score. This is the A3.8 order.**
1. Item 12, then 11.
2. Truncate.
3. LucidWM-form.
4. Retry.
5. h.
6. CrazyClimber arms (skipped anyway if G1 failed). If they are cut there is no second game, so the result stays Qbert-only.
7. More imagination.
8. Averaged model.
Items 1, 2 and 5 are never cut. Assault reproduction stays because it was Prof. Shen's first priority and it is the fallback second game.

**If outcome 2 fires,** h labels go to the queue head. Unstarted CrazyClimber SAVER labels are removed, and unstarted random-flag and 6-step labels stay behind h (A3.8). The rescue's Qbert runs start by 27 Dec and end by 10 Jan. From a 12 Dec gate at 50% they end about 24 Dec, and the second game can just end by 10 Jan. From an 18 Dec gate at 43% it cannot, so at measured capacity the rescue stays exploratory (est, CH).

**On outcomes 3-6,** unstarted CrazyClimber arm labels are removed. If the deadline moves earlier, cut the same way.

**Limits on record.** `long` 8 jobs, 12 GPUs; `cscc-gpu-qos` 2 running jobs, 4 GPUs, as of 26 Oct (R). Unconfirmed now. Khaled's GPU rule is unlimited, so ask for more if the scheduler allows it. Three CSCC workers vanished once with no log (R).

---

## 6. Every Qbert gate outcome

Rule for all: do not widen a failed claim (PP). "No" means not shown. Each gate is Welch 95%, one-sided 0.025. All 30 runs finish whatever happens, and only the last read date can cut one off. Lanes never sit idle.

| # | G1 | G2 | G3 | Means | Do | Cost | Paper |
|---|---|---|---|---|---|---|---|
| 1 | yes | yes | yes | SAVER works on Qbert | Second-game gate. Finish priority list | CrazyClimber 88 | Main track if the second game passes |
| 2 | yes | yes | no | SAVER ahead of 3 and 6 steps; not shown vs random flags | Rescue: h only, vs random flags, 6 steps and 3 steps, one-sided 0.025 each. Exploratory until h also passes a second game. No new SAVER game. Does not stop the project | 30, plus 30 est for the second game | Main track only if h passes all of it, second game included; at 43% capacity that cannot end by 10 Jan. Else Fallback A |
| 3 | yes | no | yes | Ahead of random and 3 steps, not shown vs plain steps | Report with Averaged and More imagination. Lower budget (3 of 32) exploratory only, with no route to a claim; 1.3x has no matching step count | 57 | Fallback A; venue is Prof. Shen's call |
| 4 | yes | no | no | SAVER ahead of 3 steps; not shown vs 6 steps or random flags | No new SAVER arms. Averaged and More imagination | 57 | Fallback A or B |
| 5 | lower <= 0, upper >= 0 | any | any | Not shown vs DIAMOND 3 steps | No new SAVER arms. Report plainly | 0 extra | Fallback A or B |
| 6 | upper < 0 | any | any | SAVER hurts the agent | As 5, and find out why; that is a result | 0 extra | Fallback A |

| Further outcome | Do | Paper |
|---|---|---|
| **G2 or G3 upper bound < 0** | Worded "shown behind" 6 steps or random flags, in any row. On outcome 2, a G3 upper bound below 0 cancels the rescue | Says so plainly |
| **More imagination's interval above SAVER** | "At equal compute" narrows to "against extra denoising steps" | Claim narrows |
| **A gate passes only with run 0** | Worded "passes only with run 0", never plain "SAVER works" | Caveat stays with the claim |
| **G4 lower bound > 0** | SAVER shown ahead of Averaged | Claim stands |
| **G4 upper bound < 0** | Averaged shown ahead at half the compute. Do not call regeneration the cause. Bring to Prof. Shen | Claim narrows |
| **G4 includes 0** | "No difference shown", a win for neither side, costs stated | His question "the base model also uses 3 checkpoints" stands open |
| **Second game not all three** | Qbert-only effect. Assault and Krull are evidence, never rescue | Honest narrower paper; venue is Prof. Shen's call |

**Fallback A, check-first paper.** "What a free self-check finds in diffusion world models, and why repairing frames does not raise reward accuracy." Evidence exists: A10 AUROC with M1 first, event windows, A9-A12 failures, Events Not Pixels, plus the agent runs as an honest equal-compute test. It must say neither check is new. Workshop level today. Keeps check, flag, repair as the object studied. **If the gate fails, the agent runs are not wasted.**

**Fallback B, averaged-model paper.** Only if Averaged beats DIAMOND 3 steps (lower bound > 0) on Qbert and then on a second game. It costs 1.0x compute and is the strongest lead across A10, A11, A12, with the caveat that Qbert run 4 drives much of it. **It drops the check from the method, so it is Khaled's and Prof. Shen's decision, never automatic.** Khaled refused this framework change before, so I do not assume it.

---

## 7. Everything the owner asked, and where it lands

Coverage: AA read all 3 compaction summaries and every human message; `shen_lines.txt` holds Prof. Shen's lines only.

| Ask | Answer or step |
|---|---|
| Rank the 4 tools, install, start using, before planning | Section 8. Installed today, used for this plan |
| "Is there another paper called SAVER?" | Yes, 10+ ML titles; SAVeR ACL 2026 is the close one. Section 2 |
| Plan every step, everything told and done, as chief professor | This file |
| Prove the method on Qbert first | S13-S18 |
| 1.5 months of experiments, then write | Stop 21 Dec, S27 |
| Keep meaningful experiments running, on the baselines too | Queue in S4 keeps CrazyClimber moving; Section 5 list |
| "Did you include other baselines?" | Section 4: 7 baseline or rival arms beyond the gate, plus PB's table |
| Benchmarks, methods, overhead, submit end of January | Section 4, S15, S31 |
| "Do we have actual proof?" | Not yet. Section 1 |
| "Why were the runs stopped?" | Frozen 5 Nov 17:28 to 6 Nov 16:38, cause unknown (R). S6 |
| "How many lines of code?" | 75 + 8 diff lines |
| Regenerate until it passes, LLM-style | Retry arm; promised T:3989, forgotten, now restored (AA) |
| "SAVER with h" | Our own arm, not a paper. Rival 1 |
| 3-5 relevant papers | `docs/related_work.xlsx`; add new rivals in S26 |
| "Can't I use more than 8 GPUs?" | Yes. S7 with the real limits |
| "Is this enough for a paper?" | Workshop today |
| "Is my method trash?" | Not decided; the gate decides. Averaging's lead is on offline frame and reward error, not agent score |
| Framework stays as told to the professor | Section 2; Fallback B never automatic |
| Big-conference main track | ICML 2027; Prof. Shen confirms the venue, S10 |
| Never run on the login node; no srun or ssh | All steps are sbatch |
| Runs must survive disconnects | S6 alert and in-job restart; S6a asks why they froze; S6c until S6 is proven |
| Prof: reproduce DIAMOND first | 3 games done, S19; Assault now sits above CrazyClimber arms |
| Prof: standard framework figure | S11, S28; not done yet (AA) |
| Prof: one sentence per component; "components", not "steps" | Section 9 |
| Prof: coherent story, why the score, how it is used | Section 9 outline |
| Prof: how do you know regeneration is better? | G3, G4, Retry's re-check. Not answered yet (AA) |
| Prof: "the base model also uses 3 checkpoints" | Averaged arm, G4 |
| Prof: test-time scaling; cost is the clear drawback | S26 literature, Section 2 wording, overhead table |
| Prof: why call it SAVER? | Name proposal, 13 Nov |
| Humanize messages to Prof. Shen | S10, S31 |
| Slides: raw value + (%), metric scales | S11, Section 9 tables |
| Krull explanation and write-up (T) | S9, S25 |
| Finish 5 games (T) | S19 |
| Averaged-model decision (T) | Asked in S1 and S10, then S16, S20 |
| Rival search (T) | Section 2, S26 |
| Tell Prof. Shen M1 equals flow instability (T) | S10 |
| Aleksandar's Boxing numbers (T, optional) | Parked: Boxing already reproduced, adds nothing to the gate |
| Extra test of the check while the agent learns (T) | Parked by Khaled 4 Nov; random flags cover part of it. S12 does not, because it tests no model in training |
| Message HPC about /l | Parked: Khaled said no need. The freezes are a separate ask, S6a |
| Second copy of checkpoints beyond /home (T:2563) | S6d |
| Plan approval (T line 79) | S1, S10 |
| Budget multi-agent jobs with a token estimate | Missing from this workflow (AA); add next time |

---

## 8. Tool decisions

**Done today.** Three things, at 17:46:
- `CLAUDE.md` in the project.
- `~/claude-khaled/skills/paper-lookup/SKILL.md`, listed as a skill in this session.
- The `@...CLAUDE.md` import on line 56 of the global file.

Sessions start in `/home/zhiqiang.shen`, so the import is what makes the project file load (TL). The file and line 56 exist, but no session has shown it loaded; S8 tests that. `CLAUDE.md` is guidance, not a lock.

| Item | Verdict | Why | Source |
|---|---|---|---|
| Project-level `CLAUDE.md` | **Do, done** | No cost. Locks the rules that protect this test. S8 updates 2 lines | TL |
| Literature search | **Do, done as our own `paper-lookup`** | arXiv API, full text and BibTeX through Tavily with no new key. Rate limits apply. One arXiv API query failed today; search and page reads worked | TL, today |
| AI-Research-SKILLs bundle | **Drop the bundle. Install 1 of 98: `ml-paper-writing`, later** | Bundle frameworks are unused here. The skill is plain text. Needs local overrides, and `curl` is barred here, so S29 does it by job | TL |
| Autoresearch loops | **Drop as a loop, keep 2 ideas** | Keep/discard on agent score breaks pre-registration, and one trial costs about 30 GPU-days. Keep: lock protocol first; label confirmatory or exploratory | TL |
| yorkeccak/scientific-skills | **Drop** | Needs a Valyu key and Node, sends queries out, mostly biomedical | TL |
| Git for the project | **Khaled's call** | Only `code/` has `.git`. File times alone cannot prove the amendment came first (AB section 6, TL) | A3 step 6 |

**Also keep using:** `superpowers:verification-before-completion`, `systematic-debugging`, `ponytail`, `ponytail-review`, `humanizer`.

---

## 9. Writing plan

**Dates.** Skeleton 27 Nov. Results-free draft of Sections 1-3 by 18 Dec. Full draft 4 Jan. Prof. Shen reads it, rival re-check 8 Jan. Any gate still open goes in after the last read date, 10 Jan. His OK on near-final text 15 Jan. Abstract 16 Jan. Submit 22 Jan 2027 AoE. If the real deadline is 28 Jan (one tracker), use the week for review, not new runs. Meetings: 13, 20, 27 Nov; 4, 11, 18 Dec; 8, 15 Jan.

**Outline, one story.** World models imagine; some imagined frames are wrong; a free signal already inside the sampler points at them (M1, not h); regenerate only those; does the agent score higher at equal compute; what it costs during training; when it fails.
1. Introduction: the gap and 3 contributions.
2. Background: DIAMOND, Hansen & Wang cited up front.
3. Method: **Check** scores a frame from how much the clean estimate moves between denoising steps. **Flag** picks the worst frames in a batch. **Repair** regenerates them from the same noise with the current model and its two newest checkpoints averaged. These are components, never "steps".
4. Experiments: protocol, then G1-G3, then rivals as estimates.
5. Why it works, or does not: event windows, Krull.
6. Overhead.
7. Related work: flow instability, rejection sampling, masking, truncation, return weighting, SAVeR.
8. Limits: games, runs, Qbert run 4, batch differences, no exact repeatability.

**Figures.** 1 framework figure in standard paper style, DIAMOND loop with added parts marked. 2 scores per game and arm, every run shown. 3 M1 AUROC, event windows, fresh data, h labelled "not used by SAVER". 4 gain against compute per arm. 5 Qbert learning curves per arm.

**Tables.** 1 raw score + (%) + human-normalised score per arm and game. 2 overhead. 3 published scores, marked not matched. 4 offline repairs that failed, reported on purpose. 5 pre-registered decisions and outcomes. Say each metric's scale. With 3 or more games, add mean and IQM with stratified bootstrap 95% intervals, report-only.

**Reviewer objections.**
| Objection | Answer |
|---|---|
| The check is already published | Yes, cited. Our claim is its use in agent training |
| More compute wins anyway | G2 and the more-imagination arm test two uses of the same compute. Only G2 is a gate, but if more imagination's interval lies above SAVER, the claim narrows to "against extra denoising steps" |
| You moved Krull last after its check failed | A3.0 and A3.6 say so, with the step-table reason. Krull arms are reported if they run |
| Random flags would do as well | G3 tests that, 10 vs 10 |
| Averaging explains it | G4 estimates that, stated as an interval |
| Isn't this rejection sampling, or masking? | DiffRS has no agent; M2AC masks. Ours regenerates inside imagination and is judged by score; new only if G3 passes |
| Why not truncate? | Truncate arm, estimated; compute stated |
| 4 games is cherry-picked | Fixed 23 Oct with no score seen; cost stated; Boxing's exclusion explained |
| Too few runs | Per-game inference is weak at 5, as Agarwal et al. warn. So 10 vs 10 on Qbert; intervals shown; "not shown" never read as "no effect" |
| You added runs after seeing one score | A3 says so. The runs are unconditional, written before 1-4 reported, and results are also given without run 0 |
| Interim returns existed | A3 says so, and says who saw what |
| Your offline repairs failed, so why would this work? | Table 4 reports it; explanation from data, or stated as open |
| Your offline proof tested a different method | Yes, stated; S12 tests the agent's unit, report-only |
| It is not really test-time | Correct. The title drops it. Cost falls on agent training |
| A 0.95 AUROC is built in | Quote M1 event windows first |
| Why not IDM or LucidWM? | Return-weighting arm in LucidWM's form; their learned heads do not port, stated |

---

## 10. Risks

| Risk | Evidence | Do |
|---|---|---|
| **Gate data contaminated by code edits** | Labels 14, 20-29, 5-9, 15-19 copy `code_saver/src` at start | S5 |
| **New label silently runs full SAVER** | `case` handles only `1?`, `2?` | S5 before any new label |
| **Wrong queue line runs 3 steps** | `Qbert:20` vs `Qbert+SAVER:20` (CS) | S4 |
| **Arms invisible to the watch** | `check.sh` loops 0-4 | S6 |
| **Interim returns seen** | Plain text in logs; one agent saw 4 lines (RV) | S6; disclosed in A3 |
| **Capacity stays below 50%** | 19-28% over the last 8 days | Friday number, Section 5 cuts |
| **Silent freeze** | 23 h unnoticed, cause unknown, 2 freezes (R, AA) | S6 alert and in-job restart; S6a asks HPC for the cause |
| **Watch dies with the chat** | Session-only, 7-day expiry | S6c; S6 removes the dependency |
| **Gate label dropped silently** | After two strikes `worker.sh` writes `docs/failed_runs.txt` and moves on; TODO line 51 records a false drop | S6 |
| **Storage full** | /nfs-stor about 10 TB free, 99% full (LIVE); fell 10 TB in 8 h, not from us (R); was wiped 7 Oct | Check `docs/failed_runs.txt`, re-add dropped runs. Watch free space in S6 |
| Half-written agent file | No guard in `saver_sampler.py:39`; a kill during save crashes each restart, then 2 strikes. Not seen so far (CS) | Manual rule: remove the bad file, rerun same label. No code change for gate arms |
| Backup chain | One unmatched checkpoint ended it on 5 Nov. 375953 passed, 376047 pending | S6 fix; check 376047 ends fail=0 |
| **Restore never tested** | Safety copy excludes `agent_versions`, so restored SAVER runs have no snapshots and no repair for up to 10 epochs | S6b |
| Only one copy off /nfs-stor | /home room 20-25 GB, 16 runs in it. /l is mounted, its state unchecked | S6 copies gate labels first and stops the limit ending the chain. Second copy: S6d |
| CSCC 1-day `--time` | Our own setting; the wall is 2 days (R 26 Oct). Workers vanished once with no log; each requeue waits | S7 uses 2 days. If a label waits over 6 h twice, move it to the first free long lane |
| Job cap blocks workers | `QOSMaxSubmitJobPerUserLimit` in worker logs | Side jobs go through the borrowed slot at the top of Section 3, not as extra sbatch |
| Accounting down | `sacct` refused | Keep run records in R |
| Permission block on scancel | Refused 5 Nov | Khaled pastes the command; never work around it |
| Records incomplete | Real random state unlogged; no git; earlier evals overwritten (AB) | A3 corrections; A3.11; git decision |
| Baseline from another batch | All gates compare batches; +100 shift would double a gate's false-positive rate (CS) | Interleave for G2 and G3. G1's baseline is fixed, so G1 has no batch control. The baseline alarm does not run at base, and 5 runs cannot see a gap under about 550 (CS) |
| Scooped | 4 close papers in 6 weeks | S26; arXiv early if the gate passes, Prof. Shen's call |
| Deadline moves | Call not posted | S32 |

---

## 11. Integration record

**Corrected from the previous version.** Its "no reviewer ran" and "worker reports were never produced" were false. The agents ran and returned text; the Write tool refused their report files, and the text reached no one. All were read here.

**Chief decisions applied.**

| # | Decision | Where |
|---|---|---|
| 1 | Fixed design, no stage 2, dead-run rule, without-run-0 report | A3.2-A3.5, Section 4 |
| 2 | Second game needs G1-G3; order named | A3.6, S22 |
| 3 | 50% planning case with 43% beside it, Friday re-measure, cut order, honest date | Section 5 |
| 4 | Offline -22.2% moved out of Proven, three games, H7 on 3 games, report-only job | Section 1, S12 |
| 5 | More-imagination arm; keys confirmed in code | Section 4, S16, S23 |
| 6 | Rivals are estimates, priority fixed, Truncate stays | A3.7, S24 |
| 7 | Findings below | This section |
| 8 | Runs, not seeds; repair pair corrected | A3.1, Section 4 |
| 9 | Title and name as a proposal; SAVeR and full list; unchecked names | Section 2 |
| 10 | Tools recorded; git in A3 steps | Section 8, A3 step 6 |

**Findings applied.**

| Finding | Fix |
|---|---|
| RV H1 G3 dropped on second game | A3.6 |
| RV H2 two answers | Stage 2 gone; one table, Section 6, A3.9 |
| RV H3 capacity, no GPU step, CSCC limit | Section 5, S7 |
| RV H4, M3 offline numbers, AB 5.1-5.3 | Section 1, S9, S12 |
| RV H5 power; game order; G4 reading | Section 4, A3.6, A3.7 |
| RV H6 | More-imagination arm, Section 9 answer |
| RV H7 tools first | Done today, top of plan |
| RV M1 not blind | A3.0, S6, S2 |
| RV M2 | Stage 2 dropped |
| RV M4 | Rival rows, objection, S26 |
| RV M5 title | Section 2, S10 |
| RV M6, AA promise 1 Retry | Section 4, A3.7 |
| RV M7 LucidWM | Section 4, "(PP)" removed |
| RV M8 rescues | A3.7 rescue rule; 3 of 32 exploratory; "beat" defined; h and Retry kept as rivals (round 2 bars Retry from the rescue) |
| RV M9 M1 vs h, AA 8 | Section 1 order, Figure 3, S10, Fallback A |
| RV M10 | Section 4, S17 |
| RV M11 A3 contents; show text | A3, S1 |
| RV L1-L9 | Applied throughout: run-0 pairing, arm count, averaging wording, S4 dates, "h is ours", venue, deck, "propose", Truncate note |
| CS 1 failed gate read as no effect | A3.1 |
| CS 2 repair pair | A3.1, Section 4 |
| CS 3 records | S5, A3.11, partly rejected below |
| CS 4 check.sh | S6 |
| CS 5 half-written file | Risk row |
| CS 6 queue, gate date | S4, Section 5 |
| CS dead-run rule, queue caution, sensitivity, IQM | A3, S4 |
| RI Truncate, novelty wording, IDM correction | Sections 2, 4 |
| NC | Section 2 |
| PB | Section 4; EAWM needs its own citation; "new best" dropped |
| TL | Section 8, S29 |
| AA 1-12, promises, stale records | Sections 2, 7, S6, S9, S10, S11, Section 10 |
| AB 5.4-5.13, section 6 | S9, A3, git decision |

**Rejected or limited, with reasons.**

| Finding | Decision | Reason |
|---|---|---|
| AA: "both seed 0 configs show seed 0, so 'same seed' stands" | Rejected | `trainer.py:48` overrides it; `common.seed` is never read. RV, CS and AB agree |
| CS 3: print the real seed in `code_saver` | Limited to `code_saver2/` | S5 freezes the gate code. The seed is redrawn on each resume and GPU runs are not exact, so printing cannot make a run repeatable. Arm and flags go in the job header |
| AB 5.3: older repair checkpoint "1 to 5 epochs old" | Rejected, use 2-6 | `utils.py:225-230`: at a multiple of 5 the pair is that epoch and the one 5 before it, ages 1 and 6 |
| CS: interleave 10, 20, 11, 21 | Limited | Labels 10-13 are already bound to workers (`docs/workers/*.cur`), so interleaving starts at label 14 |
| CS: fallback of 5 runs with an interim look | Rejected | Chief decision 1 |
| RV H5: cut rivals to two | Replaced | Chief decision 6 keeps 4 in priority order; capacity cuts from the bottom |
| RV M8: Holm over h and Retry in general | Limited to the rescue | Chief decision 6: rivals are estimates. Round 2 leaves one rescue candidate, so no Holm remains |
| Old plan: Holm across Krull and CrazyClimber | Removed | A named order gives one test, so no correction applies (RV H1 allows either) |
| RV H5, CS: IQM | Limited | Report-only, and only with 3 or more games. CS: bootstrap is weak at small n |
| RV H6: labels 80-84, "about 30 GPU-days" | Cost changed to 32 est | Actor-critic work also scales, not only denoising (CH) |
| TL: install `ml-paper-writing` now | Parked, S29 | `curl` barred under today's rules, not needed before writing |

### Review round 2, 6 Nov evening

Two reviews, 58 defects, each checked against the source files. Numbering: R1 = review 1 (H, M, L), R2 = review 2 (1-27). Overlaps were fixed once: R1 M3 and R2 11; R1 M14 and R2 4; R1 L6 and R2 9; R1 L9 and R2 14; R1 M1 and R2 10.

| Finding | Fix | Where |
|---|---|---|
| R1 H1 power row | Relabelled, +780 / +1010, equal-gain assumption stated | Section 4 |
| R1 H2, H3, H4, H5, M11 rescue | h only, three comparisons, exploratory until a second game, explicit dates | A3.3, A3.7, A3.8, Sections 4-6 |
| R1 H6 unfinished labels | Last read date 10 Jan; no final score means a listed drop; 25% row | A3.5, A3.8, Section 5 |
| R1 H7, M2, M3, R2 11 priority | More imagination and Assault above CrazyClimber arms; one cut order | A3.7, A3.8, Section 5 |
| R1 H8, R2 12 Krull and citations | Krull history stated; full paths; order given as a replacement | A3.0, A3.6, A3.12 |
| R1 M1, R2 10 capacity | 43% and 10-GPU readings beside 50% | Section 5, top of plan |
| R1 M4 Averaged arm | All kept checkpoints with A6 weights | A3.7 |
| R1 M5, M6, M7, M8, M9, M10 wording | Fixed in place | A3.0-A3.4, A3.9, Section 6 |
| R1 M12, M13, M14 | Dead-run minimums; all-three power; hard stop and A2-only branch | A3.5, Section 4, S1, S2 |
| R1 L1-L9 | Applied | Sections 1, 3, 4, 10, A3 |
| R2 1, 18 | S0 | S0 |
| R2 2, 5, 6, 7 | New chat owns S2; 06:00 rule; CPU jobs for queue and filing; new estimates | S2, S3, S4, A3 steps |
| R2 3, 13, 14, 15 | Alert, in-job restart, failed-runs check, all labels, capacity source | S6, S6a |
| R2 8 | Borrowed-slot rule | Top of Section 3 |
| R2 9 | `gate_g1.py` by 8 Nov | S13 |
| R2 16, 17 | Offline evaluation kept in writing; decisions and approval added | S19, A3.10, S1, S9, S10 |
| R2 19, 20 | Fields filled; S6b, S6c, S6d added | Section 3, Section 10 |
| R2 21-25, 27 | Applied, with R2 22 limited below | S4, S5, S9, Section 5, Section 7, S8 |

### Rejected

| Finding | Decision | Reason |
|---|---|---|
| R2 26: DreamLedger needs a row or an S26 entry as a rival | Rejected | RI read part of the PDF and found it is a robot deployment gate, not a rival (`rivals.txt`). Only the stale "Not read" line in the literature file changes, S26 |
| R2 8: name `job_eval_then_worker.sh` as the borrow method | Rejected as written | The file sets its path to `/l/users/...`, and no new jobs may run on /l. S5 and later use a new `job_side_then_worker.sh` |
| R2 8: reserve a CSCC slot by replacing c3 | Rejected | `cscc-gpu-qos` allows 2 running jobs and c1, c2 fill them, so removing a pending c3 frees nothing |
| R2 22: hash `src/*.py` only | Limited | Code also sits in subfolders of `code_saver/src/`, such as `envs/` and `models/`. Hash every `*.py` under `src/` |
| R1 H4: 9-step DIAMOND arm for Retry | Not taken | Retry is barred from the rescue, which needs no new runs. Khaled can reverse this, S1 choice e |
| R1 M11: Holm on each candidate's larger p | Not needed | Only one candidate remains. If S1 choice e restores Retry, this rule comes back |
| R1 M6: make the primary test labels 1-9 | Not taken | It would change the 10 vs 10 design for a wording risk. The wording rule in A3.4 covers it |
| R1 M1: replace 50% with 43% as the base | Limited | Shown beside 50%, which the fix allowed. The Friday number replaces both from 13 Nov |

**Checked here against source.** Trainer seed line; `utils.py` checkpoint rule; `saver_sampler.py` flags and refresh; `trainer.py:334`, `actor_critic.py:77` keys; `job_saver_agent.sh` `case`; `worker.sh` queue syntax; `check.sh` loop; worker `.cur` map; checkpoint epochs; A9 FR30, RR30; A10 M1, h; K SD 846.6; PL "A claim needs both games"; RUNS 26 Oct CSCC limits; 3 tools present.

**Left open.**
1. All statistics and all dates in Section 5 are hand calculations. Python is not allowed here. S2 reruns the power table; rerun the dates in the same job.
2. Run-4 share of the gain is a hand estimate (AB).
3. Web, today: 6 searches and page reads, no 429; one arXiv API query and the openreview page failed. The regeneration search is still thin. CRLA, WorldCache's mechanism and Agarwal details are not fully read. Rival rows from RI's 4 Nov notes were not re-read.
4. ICML 2027 dates are tracker-only; the call page is unchanged today.
5. Causes of both freezes and of the 5 Nov backup failure are unknown.
6. "Resume drives from config/trainer.yaml" rests on code reading (CS). S3 tests only the file, not a resume.
7. RV's Qbert SD basis: 376 is ours; the paper's is 427.2, so the bars are a little higher against the paper's SD.
8. Whether the Teams message and the 6 Nov update were actually sent is not in the files (AA).
9. Login rule slip while writing this plan: `df` and `awk` were used once, read-only. Agents earlier used `sed` (PB, AA) and one wrote temp files in the scratchpad (AA). No project file changed. Review 1 of round 2 used `sed`, `cut`, `date` and shell loops, also read-only.
10. The joint power (+780 / +1010), the second-game joint gains, the 43% dates, the 10-lane date and the rescue dates are hand estimates. S2's job reruns them.
11. The in-job freeze restart in S6 is untested, and the submit filter may reject it. If so, a night freeze still costs hours.
12. The rescue cannot reach a claim at the measured 43%. That is stated, not solved.
13. Who runs S3's 06:00 rule if the run-watch session is down is not settled; Khaled is the fallback.

**Next: Main runs S0 tonight, then Khaled reads `docs/plan_20261106/A3_DRAFT.md` and says yes or no by Sat 7 Nov 17:00.**
