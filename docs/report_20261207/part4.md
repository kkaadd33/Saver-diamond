# Part 4: 7 December 2026 and the current state

Written 7 Dec 2026, 22:40. Sources are named in brackets after each number. Paths are relative to the project folder.

Rules used in this part:
- "Not shown" means the 95% interval includes 0. It never means "no effect".
- Everything done on 7 Dec after the one Qbert read is **exploratory**. It cannot change the read.
- No Krull or new-game agent score appears here. Those runs are still going and are unread.

Scales, said once:
- **Qbert game score**: points in the real game, mean of 100 test episodes. Percent values are of the reproduced DIAMOND mean, 4367.7 points (saver_atari/RESULT_a4.md).
- **Critic-target error**: |imagined return minus true return| per imagined step, in sign-clipped reward points (each step's reward is -1, 0 or +1). Lower is better. It is an offline proxy, not agent score (saver_atari/RESULT_a20_ceiling.md).
- **Spearman**: rank correlation, from -1 to 1; 0 means no relation.
- **Compute**: the dG mask uses 2.0x denoiser calls; Averaged, Random mask and DIAMOND use 1.0x (saver_atari/RESULT_a4.md).

---

## (a) The one pre-registered read of the Qbert agent test

The read ran once, by itself, at 05:27 on 7 Dec (job 462986, script gate_a4.py; docs/RUNS.md line 413). All started runs finished: 10 dG mask, 10 Averaged, 7 Random mask. No run was dropped (saver_atari/RESULT_a4.md).

| Arm | Runs | Mean score (% of DIAMOND) | SD across runs |
|---|---|---|---|
| DIAMOND 3 steps, reproduced | 5 | 4367.7 (100.0%) | 376.3 |
| dG mask (skip top 31% by dG) | 10 | 6350.2 (145.4%) | 3400.0 |
| Averaged model, no skip | 10 | 6027.9 (138.0%) | 1419.0 |
| Random mask (skip random 31%) | 7 | 4757.0 (108.9%) | 988.6 |

Means and SDs from saver_atari/RESULT_a4.md; the % column is mean / 4367.7, my arithmetic.

The two gates (saver_atari/RESULT_a4.md):

| Gate | Comparison | Difference | Welch 95% interval | One-sided p | Verdict |
|---|---|---|---|---|---|
| G5 (primary) | dG mask minus Averaged | +322.3 (+7.4%) | [-2215.1 (-50.7%), +2859.7 (+65.5%)] | 0.3934 | **not shown** |
| G6 | dG mask minus Random mask | +1593.2 (+36.5%) | [-910.3 (-20.8%), +4096.8 (+93.8%)] | 0.0945 | **not shown** |

Report-only rows, not gates (saver_atari/RESULT_a4.md):
- dG mask minus reproduced DIAMOND: +1982.6 (+45.4%), 95% [-462.1, +4427.2]. Not shown.
- Random mask minus Averaged: -1270.9 (-29.1%), 95% [-2515.6, -26.3]. The interval is below 0. Report-only, no correction for multiple tests.
- Sensitivity: exact permutation p 0.3958 (G5) and 0.1247 (G6).

The dG arm is very spread out. Its ten runs range from 587.0 (label 103) to 13009.8 (label 104) (saver_atari/RESULT_a4.md).

**Outcome: O5.** No gate passed, so there is no method claim (docs/plan_20261127/DECISION_TREE.md line 19; docs/RUNS.md line 419).

### The four explanation checks E1-E4 (exploratory)

These were fixed on 27 Nov, before the read (saver_atari/RESULT_a4_explain.md, job 463459).

- **E1. Does the averaged model alone raise score?** Averaged minus reproduced DIAMOND: +1660.2 (+38.0%), 95% [+607.9, +2712.6], p 0.0052. The interval is above 0. Caveat: the 5 DIAMOND runs were read on 28 Oct and were not interleaved with the A4 arms. Not a gate.
- **E2. Is the gain from choosing steps or from removing data?** Neither shown nor excluded. G6 includes 0 and no equivalence margin was pre-registered.
- **E3. How large could a hidden effect be?** Gains above 65.5% (G5) and 93.8% (G6) of the DIAMOND mean are unlikely at 95%. Smaller gains are not excluded.
- **E4. Does the offline effect follow reward frequency?** No trend claimed. Qbert (9.6% of steps have a reward event) -50.9%; Boxing (17.6%) -25.3%; Krull (48.5%) -28.5%. Three games only.

---

## (b) Same-day offline follow-ups (exploratory)

Both re-score stored arrays. Nothing new was generated. Both plans were filed before their numbers existed (docs/RUNS.md lines 415-416).

### A20: the best possible skip, with skipped steps charged

Background. On 6 Dec the audit (A18) introduced a "lost-data charge": a skipped step gives the critic no target, so it is charged the critic's own error instead of being dropped. Under that charge the "oracle" mask (skip the 31% of steps with the largest error) changed the error on fresh Qbert by only -0.6% [-9.9, +8.0]. That read as "even a perfect skip cannot help on Qbert."

Correction. That oracle was not the best mask under the charged metric. The best mask skips the steps where the imagined error exceeds the critic's own error by the most (saver_atari/PLAN.md A20). Results (saver_atari/RESULT_a20_ceiling.md):

| Block | Error, no mask | dG mask, charged | Random 31%, charged | Old oracle (top error), charged | Best possible 31% skip, charged |
|---|---|---|---|---|---|
| Qbert fresh | 0.6956 | 0.7676 (+10.4% [+1.0, +18.0]) | 0.7409 (+6.5% [+3.0, +9.3]) | 0.6915 (-0.6% [-9.9, +8.0]) | 0.5674 (-18.4% [-26.3, -11.7]) |
| Boxing fresh | 0.8278 | 0.7514 (-9.2% [-12.7, -6.0]) | 0.8024 (-3.1% [-6.5, +0.3]) | 0.6297 (-23.9% [-30.0, -15.8]) | 0.5384 (-35.0% [-39.5, -29.1]) |
| Krull K2 | 2.4602 | 2.3641 (-3.9% [-6.4, -1.2]) | 2.4084 (-2.1% [-3.0, -1.1]) | 2.1094 (-14.3% [-16.8, -11.7]) | 1.8606 (-24.4% [-26.4, -22.4]) |

Pre-registered reading: the best skip on fresh Qbert is -18.4%, past the -15% line, so "skip masks are capped on Qbert" is **not supported**. Room exists. But the dG mask itself made the charged error on Qbert worse (+10.4%), and worse than a random skip's +6.5%.

Second finding: the claim "flagged steps carry about 55% of the learning signal" had no baseline. On fresh Qbert the dG mask's share is 0.578 against 0.542 expected from its share of reward events alone; the excess is +3.6 points [-1.0, +8.8], not shown (saver_atari/RESULT_a20_ceiling.md).

### A21: the skip on the plain-DIAMOND base, and an admitted design error

The plan of 6 Nov says: "The base stays DIAMOND. The averaged model is a baseline, not the base" (docs/plan_20261106/MASTER_PLAN.md line 99). The agent test did the opposite. In PLAN_AGENT.md A4.1 the dG arm imagines "exactly as Averaged", so the agent learned inside the averaged model, and every offline dG result also scored the averaged rollout. The A21 plan states this openly (saver_atari/PLAN.md A21, lines 518-522).

A21 tested the intended design offline: plain DIAMOND imagines, the averaged copy only serves the check (saver_atari/RESULT_a21_diamondbase.md).

| Block | Error, no skip | dG skip, kept steps only | dG skip, charged | Random skip, charged | Best possible, charged |
|---|---|---|---|---|---|
| Qbert fresh | 0.8224 | 0.3522 (-57.2% [-67.7, -49.1]) | 0.8143 (-1.0% [-10.3, +8.9]) | 0.8394 (+2.1% [-1.6, +5.9]) | 0.6607 (-19.7% [-27.1, -11.9]) |
| Boxing fresh | 0.9263 | 0.6264 (-32.4% [-60.9, -18.1]) | 0.7941 (-14.3% [-21.8, -7.8]) | 0.8819 (-4.8% [-9.2, +0.1]) | 0.5954 (-35.7% [-42.7, -29.4]) |
| Krull K2 | 2.6026 | 1.7987 (-30.9% [-37.6, -24.0]) | 2.4044 (-7.6% [-10.3, -4.5]) | 2.5230 (-3.1% [-4.1, -1.9]) | 1.9374 (-25.6% [-28.0, -23.1]) |

Pre-registered decision line: charged dG skip on fresh Qbert, -1.0% [-10.3, +8.9]. **Not shown.** No agent arm is built from it. On Boxing and Krull the charged interval is below 0, but the line was set on Qbert.

---

## (c) Forensic check of the Qbert runs and the last-11 re-score (exploratory)

### Forensic check

Two jobs read the already-unblinded Qbert logs to ask why the dG arm is so spread.

- Final score is a one-epoch snapshot. Label 103 scored about 4394-4606 in every 4-episode evaluation from epoch 900 to 990, then 575 at epoch 1000; its final test was 587.0 with all 100 episodes below 1000 points (logs/forensic_a4_463535.out; logs/forensic_a4_463544.out).
- Label 104 is a real high scorer, not a lucky test: 97 of its 100 final episodes are above 10000 (logs/forensic_a4_463544.out).
- Restarts do not explain the drops. In the dG arm the score change over a 10-epoch gap with a restart inside (34 gaps) had mean +70 and 9% drops over 1000 points; without a restart (956 gaps) mean +58 and 11% (logs/forensic_a4_463544.out). Averaged and Random mask show the same pattern.
- Averaging the end of training shrinks the dG spread: final SD 3400.0, last-5 evaluations SD 2910.3, last-10 SD 2773.0 (logs/forensic_a4_463535.out, arm summary).
- The second job stopped with a TypeError after printing these lines, because label 113's final line was not parsed (logs/forensic_a4_463544.out).

This led to amendment A4.22: a "last-11 score", the mean over the 11 kept checkpoints (epochs 950 to 1000, every 5), each played for 100 real episodes. For Qbert it is post hoc and report-only. For Krull and the new games it was filed as a pre-registered secondary summary before any of their scores is read; their primary stays the final score (saver_atari/PLAN_AGENT.md A4.22).

### Last-11 re-score

352 checkpoints, 35200 episodes, 190.0 process-hours on CPU, no GPU (saver_atari/RESULT_a4_last11.md, job 463626). Percent values here are of the DIAMOND last-11 mean, 4471.0.

| Arm | Runs | Last-11 mean | SD across runs | Mean within-run SD of the 11 checkpoints | Episodes above 10000 |
|---|---|---|---|---|---|
| DIAMOND 3 steps, reproduced | 5 | 4471.0 (100.0%) | 573.3 | 372.5 | 0.00% |
| dG mask | 10 | 6756.6 (151.1%) | 2820.7 | 879.5 | 15.55% |
| Averaged | 10 | 5819.3 (130.2%) | 1250.1 | 379.9 | 0.01% |
| Random mask | 7 | 4792.1 (107.2%) | 783.7 | 362.2 | 0.00% |

| Difference (last-11 score) | Value | Welch 95% interval | Reading |
|---|---|---|---|
| dG mask minus Averaged | +937.3 (+21.0%) | [-1180.8, +3055.4] | not shown |
| dG mask minus Random mask | +1964.5 (+43.9%) | [-106.6, +4035.6] | not shown |
| dG mask minus DIAMOND | +2285.5 (+51.1%) | [+228.1, +4343.0] | interval above 0; exploratory, 2.0x vs 1.0x compute |
| Random mask minus Averaged | -1027.2 (-23.0%) | [-2080.7, +26.3] | not shown |

Points to keep:
- The two gate analogues still include 0. The read stands.
- The dG policy is less stable inside a run: within-run SD 879.5 against 362-380 for the other arms.
- Three collapsed checkpoints, all in the dG arm: label 103 at epoch 1000 (660), label 101 at epoch 965 (610), label 113 at epoch 995 (420).
- The evaluation itself checks out: 24 of 27 labels have their epoch-1000 re-score within 2 standard errors of the 7 Dec final score.

---

## (d) Back to inference-time uses of the check (all exploratory)

Khaled, 7 Dec afternoon: "go back to inference time ... brainstorm" (docs/TODO.md line 323). Five cheap tests followed, each with a kill line written before its numbers.

| Inference-time use | Result | Verdict |
|---|---|---|
| Play-time planning with the check (1 Dec, saver_atari/RESULT_ideap_smoke.md) | Planning scored 2182.5 against 4312.5 without planning: -2130.0 (-49.4%), paired 95% [-3231, -1049]. Planning plus dG drop minus planning: +364 [-1029, +1618], not shown. Cost 18.7 to 36.7 GPU-hours per agent against 0.1. | **Killed** (both rules fired) |
| Signed bias and calibration of imagined returns (saver_atari/RESULT_a22_inference.md a, b) | Errors mostly cancel in sign. Fresh Qbert, averaged copy: signed/absolute ratio +0.20 over all steps, +0.04 on event steps. Calibration maps moved from the other Qbert block made the error worse: return map +23.9% [+11.5, +39.1]; reward map +1.8% [-0.2, +3.9]. | **Dead**: the kill line (ratio under 0.2) fired in some cells on each game, and no map lowered the Qbert error (docs/TODO.md line 325) |
| Output ensemble: average the returns of the two copies (same file, c) | Fresh Qbert: +4.7% [-5.7, +17.2] against the averaged copy alone. Krull K2: -0.7% [-3.1, +1.7]. | **Dead** (interval not below 0) |
| Abstention: drop the most suspicious event windows (same file, d) | Charged area against the cheap largest-return flag: dG -0.9% [-4.5, +1.5] on fresh Qbert, -4.2% [-7.4, -1.0] on Krull K2. It had to win on both blocks. | **No-go**; not taken to 26 games |
| Checkpoint selection, oracle ceiling (saver_atari/RESULT_a424_ceiling.md) | Best of 11 checkpoints minus the final one, picked with 50 real episodes each: +696.5 (+15.9%) [+356.1, +1061.2] pooled over 32 runs; +578.7 (+13.2%) without the three collapsed checkpoints. Rollback oracle: +74.9 (+1.7%) [-250.1, +414.1], not shown. | Kill line **not fired** (bar 436.8 points): room exists, but this is a ceiling using real episodes |
| World model as judge of 32 trained policies (saver_atari/RESULT_a423_judge.md) | See the table below. Verified minus plain: +0.06 [-0.15, +0.26], not shown. | **Direction dropped** (kill line fired) |

### The judge test in detail

Question: does a policy's imagined return inside a frozen DIAMOND world model predict its real score, and does the dG check improve that? 32 policies, 5 world models as judges, 512 start windows each (saver_atari/RESULT_a423_judge.md, job 463979).

| Score | Denoiser calls per policy per judge | 5-judge mean Spearman vs final score [95%] | vs last-11 score [95%] | Top-1 regret, points |
|---|---|---|---|---|
| (i) plain, 15 steps | 23,040 | -0.04 [-0.24, +0.17] | -0.06 [-0.25, +0.15] | 7690 (176.1%) |
| (ii) plain, 50 steps | 76,800 | +0.18 [-0.03, +0.38] | +0.14 [-0.06, +0.33] | 8642 (197.9%) |
| (iii) verified, 50 steps, cut at dG flag | 153,600 | +0.24 [+0.01, +0.45] | +0.17 [-0.07, +0.36] | 8046 (184.2%) |
| (iv) verified, shared critic | 153,600 | +0.18 [-0.05, +0.38] | +0.15 [-0.07, +0.35] | 8705 (199.3%) |
| (v) control: policy's own critic value | 0 | +0.20 [-0.15, +0.53] | +0.29 [-0.03, +0.55] | 8774 (200.9%) |
| (vi) control: random cut | 76,800 | -0.06 [-0.32, +0.20] | -0.15 [-0.36, +0.06] | 8642 (197.9%) |
| (vii) control: cut at largest return | 76,800 | -0.01 [-0.35, +0.34] | -0.04 [-0.35, +0.28] | 10052 (230.1%) |
| (viii) control: return in the training buffer | 0 | +0.66 [+0.35, +0.88] | +0.83 [+0.61, +0.93] | 0 (0.0%) |
| random pick | 0 | 0 | 0 | 7419 (169.9%) |

Regret is the best real score minus the picked policy's score; lower is better.

Attribution family, four paired differences with Holm at 0.05 (against the final score):
- Verified minus plain: +0.06 [-0.15, +0.26], p 0.5990. Not shown.
- Verified minus random cut: +0.30 [+0.12, +0.48], p 0.0005. Rejected; the check beats a random cut.
- Verified minus largest-return cut: +0.25 [-0.05, +0.54]. Not shown.
- Verified minus own critic value: +0.04 [-0.44, +0.54]. Not shown.

Credit for the check needed the first two both rejected. It did not get it. The bar was a Spearman of 0.3; verified reached +0.24 and plain +0.18. The free control, the mean return already sitting in the training buffer, reached +0.66 (+0.83 against the last-11 score) and picked the best policy outright. An imagined judge costing 153,600 denoiser calls per policy lost to a number that costs nothing.

---

## (e) The paper

File paper/overleaf/main.tex, last changed 7 Dec 15:00. It has **not been compiled** (docs/TODO.md line 324).

**Title**: "Self-Verifying Diffusion World Models: Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL". Title and SAVER framing were kept unchanged after the read (docs/TODO.md line 324).

**Abstract as it reads now** (main.tex lines 70-90, LaTeX marks removed):

> Model-based reinforcement learning (RL) agents such as DIAMOND learn their policy inside a learned world model, so errors in the imagined trajectories become errors in what the agent learns. Existing remedies estimate the reliability of imagined rollouts with ensembles of extra trained models or with a trust signal learned through an extra loss. We ask whether a pixel diffusion world model can flag its own unreliable imagined steps without either. While the world model generates, a label-free check scores every imagined step, the most suspicious steps are flagged, and a repair either regenerates the flagged frame or skips the flagged step in the agent update; the world model's own training is unchanged. Among the checks we tried, the one with the largest drop in error on the kept steps is the gap between the imagined returns of two copies of the same world model: its current weights and an average of its own recent checkpoints, each scored by the agent's critic, at 2.0x the denoiser calls. On fresh windows of the same trained agents, the gap localises error: the steps kept after skipping the 31% with the largest gap carry 50.9% (Qbert), 28.5% (Krull) and 25.3% (Boxing) less critic-target error than under the averaged model, and 49.8% and 28.9% less than after an equal-size random skip (Qbert, Krull). Once skipped steps are charged for their lost targets, the skip is not shown to beat a random one on Qbert and on the second Krull block, although the best possible skip would cut this error by 18.4% (Qbert) to 35.0% (Boxing). In a pre-registered, blinded test on Qbert with 10, 10 and 7 runs, a score gain from the skip was not shown over the averaged model (+322.3 points, 95% interval [-2215.1, +2859.7]) or over a random skip of the same size (+1593.2 points, [-910.3, +4096.8]); gains above 65.5% and 93.8% of the DIAMOND mean are unlikely at the 95% level, and smaller gains are not excluded. Exploratory analyses suggest a cost of removing learning targets and find that the averaged model alone scored 38.0% above reproduced DIAMOND (not interleaved). Krull is still running.

**The five contributions** (main.tex lines 115-128):
1. A self-verification framework (check, flag, repair) that adds no network and no loss.
2. A label-free step-level check, the two-copy return gap dG.
3. Offline evidence on three games that dG localises critic-target error, with the charged result stated beside it.
4. A pre-registered, blinded Qbert test in which a score gain was not shown, at 2.0x compute.
5. Exploratory checks of why the offline reduction did not come with a shown score gain.

**Remaining \pending items**: 15 in main.tex. Grouped:
- Results not in yet: Krull read; four rule-chosen games; SAVER against random flags and 6-step DIAMOND; CrazyClimber and Assault reproductions (may not finish).
- Numbers to add: Qbert last-11 scores; human-normalised score, interquartile mean and learning curves; per-run tables; baselines table with the killed planning pilot.
- Literature: RAW-Dream and TARL with verified citations; full related-work pass; six named papers to cite; the objective-mismatch citation to verify or delete.
- Housekeeping: SAVER name decision; AI use statement; appendix with all skip rates, killed variants and amendment history.

**The two checks of the paper** (docs/TODO.md line 324):
- Fact check: about 250 values match their result files.
- Hostile review: weak reject, 2/5. Its points were applied as text fixes (commit 326ad0e).

The TODO section does not list the reviewer's reasons one by one (see open questions). The follow-up list it does give: LaTeX build in a job; page budget (three wide tables plus one figure in the offline section); related work; Qbert last-11 numbers; Boxing values that are still dashes because they have no RESULT file; add the papers read on 7 Dec to the literature file (docs/TODO.md line 328).

---

## (f) Current runs and dates

Snapshot from squeue at 22:36 on 7 Dec. Our GPU cap is 5 while the group member has jobs (docs/workers/shared_cap; docs/RUNS.md line 398).

| Job | State | What it holds |
|---|---|---|
| dmd_worker_r051935 (459686), 2 GPUs, gpu-33 | running | Krull labels 31 and 107 (docs/workers) |
| dmd_worker_1gl (462510), 1 GPU, gpu-58 | running | Krull label 32 |
| dmd_worker_2gr6 (450416), 2 GPUs | pending (Priority) | Krull label 100 and Qbert label 80; requeued after the gpu-63 freeze |
| a19c_Freeway, a19c_Frostbite | running (CPU) | 26-game analysis A19, two games at a time |
| 14 more a19c game jobs and a19c_score (462790) | pending (dependency) | rest of A19; the score job writes saver_atari/RESULT_a19_26games.md |

**Queued** (docs/queue.txt, 70 entries, in this order):
1. Krull labels 101-106, 108, 109, 33, 34, with Qbert 81-84 ("More imagination": plain DIAMOND with about 1.9x imagination) interleaved.
2. Four extra games (Amidar, BattleZone, Frostbite, KungFuMaster), labels 100-102 and 30-32 each: 24 runs.
3. Qbert SAVER regeneration follow-ups (labels 8, 16, 18, 19, 27, 28, 29) and rivals 50-54, 40-44, 90-94.
4. CrazyClimber and Assault reproductions, 5 runs each.

**Dates**:

| Item | Date | Source |
|---|---|---|
| 26-game analysis A19 | about 9 Dec, plus about 5 h slip | docs/TODO.md line 312; docs/RUNS.md line 417 |
| Decision on what is in hand | 10 Dec; later runs only add | docs/TODO.md line 329 |
| Full draft to Prof. Shen | 10 Dec | docs/plan_20261201/TIGHT_PLAN.md, 6 Dec section |
| Krull (5 runs per arm) and More imagination 80-84 | about 27 Dec on 5 GPUs; about 17 Dec on 11 | docs/drafts/prof_teams_20261207.md |
| Four extra games | on 5 GPUs only 10 of the 24 runs finish by 10 Jan; about 1 Jan on 11 GPUs | docs/drafts/prof_teams_20261207.md |
| Abstract / paper | 14 Jan / 22 Jan 2027 | CLAUDE.md |

Incidents on 7 Dec (docs/RUNS.md lines 412, 417, 418, 426, 427):
- **gpu-63 froze two workers.** Worker 459686 hung at 11:31 and again after a restart; about 3 h lost. Worker 450416 landed on the same node at 21:04 and froze; about 1.5 h lost. Both resumed from checkpoints. gpu-63 is now excluded for all pending workers.
- **CPU slot limit.** The CPU queue allows 3 running jobs per user. The 26 A19 jobs were cut to 2 at a time so the watch and the read keep a slot. Later the last-11 job took the third slot and the watch did not run from 12:42 to 14:19; one A19 job was held to free it.
- The judge job ran one GPU above the cap (6 against 5) for about 3 h, with Khaled's "You do it" (docs/RUNS.md line 424).

---

## (g) Honest scoreboard

Every RESULT file, once. "LPIPS" is frame distance to the true frame (0 = identical, lower is better). Dates are 2026. Files without a pass/fail line are marked "no line".

### DIAMOND reproduction (root folder)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT.md | 25 Oct | Does our Boxing match the paper? | shown (reproduced) |
| RESULT_qbert.md | 28 Oct | Qbert? | shown (reproduced) |
| RESULT_krull.md | 30 Oct | Krull? | shown (reproduced) |

### Frame-level SAVER, October (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_boxing.md | 25 Oct | Does check plus repair lower LPIPS on Boxing? | shown (D, C1, C2); selection against repair-all not shown |
| RESULT_boxing_select.md | 26 Oct | Repair by self-chosen checkpoint? | DEV shown; fresh block: E1, E3 shown, E2 not shown |
| RESULT_boxing_judge.md | 27 Oct | Older checkpoint as judge? | killed; H5 not shown |
| RESULT_boxing_soup.md | 27 Oct | Averaged model; SAVER on top of it? | averaging against DIAMOND shown; SAVER on top (H7) not shown |
| RESULT_qbert.md | 28 Oct | Same tests on Qbert, frozen settings | repair against DIAMOND shown; H7 not shown |
| RESULT_krull.md | 30 Oct | Same on Krull | repair against DIAMOND shown (small) |
| RESULT_boxing_steps.md | 29 Oct | More denoising steps on flagged windows? | killed |

### Reward-level checks and repairs, early November (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_a9.md | 4 Nov | Motion-normalised check; frame repair | not shown; killed |
| RESULT_a10.md | 5 Nov | Does reward-head entropy find reward error? Does repair lower it? | check shown on Qbert and Krull; repair not shown |
| RESULT_a11.md | 5 Nov | Adjusted reward read-out | not shown |
| RESULT_a12.md | 5 Nov | Cut the return at flagged steps | killed |
| RESULT_a13_offline.md | 7 Nov | Frame repair against random repair, three games | no line; on the averaged base not shown |
| RESULT_a14_krull.md | 7 Nov | Why is the check weak on Krull? | no line |
| RESULT_a15.md | 8 Nov | Three new repairs | killed |
| RESULT_sf2.md | 8 Nov | Is there room for any per-window picker? | kill rule not fired (room exists) |
| RESULT_g1.md | 9 Nov | G1: SAVER regeneration raises Qbert score? | not shown: +535.2 [-285.4, +1355.8] |

### The dG step check, offline (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_a16.md | 9 Nov | Does dG find the bad step (kept-step error)? | shown, DEV and fresh Qbert |
| RESULT_a16n.md | 16 Nov | Does the live form of dG still do it? | shown (on spec) |
| RESULT_a16k.md | 20 Nov | Same frozen mask on Krull | shown and replicated |
| RESULT_cheapflags.md | 6 Dec | Do cheap 1.0x flags match dG? | no line |
| RESULT_a18_audit.md | 6 Dec | Audit: ranking, lost-data charge, rivals | no line; charged dG on Qbert worse than no mask |
| RESULT_r6_equivalence.md | 7 Dec | Do the arm code trees train like the official code with arms off? | shown (bit-for-bit) |

### Agent test and 7 Dec (saver_atari/)

| File | Date | Question | Verdict |
|---|---|---|---|
| RESULT_ideap_smoke.md | 1 Dec | Play-time planning with the check | killed |
| RESULT_a4.md | 7 Dec | G5, G6: dG skip raises Qbert score? | **not shown, not shown** |
| RESULT_a4_explain.md | 7 Dec | E1-E4 | no line; E1 interval above 0 |
| RESULT_a20_ceiling.md | 7 Dec | Are skip masks capped on Qbert? | cap not supported |
| RESULT_a21_diamondbase.md | 7 Dec | Skip on the plain-DIAMOND base | not shown |
| RESULT_a4_last11.md | 7 Dec | Last-11 re-score | no line; gate analogues include 0 |
| RESULT_a22_inference.md | 7 Dec | Calibration, ensemble, abstention | killed (all three) |
| RESULT_a424_ceiling.md | 7 Dec | Ceiling of checkpoint selection | kill line not fired |
| RESULT_a423_judge.md | 7 Dec | World model as judge | killed (direction dropped) |

### What is established

- DIAMOND reproduces on Boxing, Qbert and Krull by a rule fixed in advance (RESULT.md, RESULT_qbert.md, RESULT_krull.md).
- The dG gap **localises** imagined error. On kept steps: -50.9% [-66.3, -37.2] on fresh Qbert, -28.5% [-36.9, -20.6] on Krull K2, -25.3% [-54.6, -11.5] on fresh Boxing (saver_atari/RESULT_a16.md, RESULT_a16k.md).
- Reward-head entropy finds windows with reward error on fresh data: AUROC 0.951 on Qbert, 0.719 on Krull (saver_atari/RESULT_a10.md). Inside event windows only it is weaker: 0.904 on Qbert, 0.577 on Krull (saver_atari/RESULT_a14_krull.md, plain-DIAMOND base).
- Averaging recent checkpoints lowers frame error against plain DIAMOND at 1.0x compute (saver_atari/RESULT_boxing_soup.md, RESULT_qbert.md).
- The arm code equals the official code when the arms are off (saver_atari/RESULT_r6_equivalence.md).

### What is not shown

- Any agent-score gain from the dG skip: G5 and G6 (saver_atari/RESULT_a4.md).
- Any agent-score gain from SAVER regeneration: G1 (saver_atari/RESULT_g1.md).
- That the dG skip helps once lost targets are charged, on Qbert (RESULT_a20_ceiling.md, RESULT_a21_diamondbase.md).
- That check plus repair adds anything on top of the averaged model (H7, two games).
- Any inference-time use of the check: planning, calibration, ensemble, abstention, judge.
- Exploratory only, not established: the averaged model alone scoring +38.0% over DIAMOND (E1, runs not interleaved), and dG mask over DIAMOND on the last-11 score.

### What is still running

- Krull K5/K6 (replication of G5/G6), 5 runs per arm. Under O5 it is a second estimate and cannot support a claim alone (PLAN_AGENT.md A4.21.3).
- More imagination 80-84 (gate G7, the equal-compute control).
- 26-game analysis A19.
- Queued, not started: four extra games, regeneration follow-ups, rivals, CrazyClimber and Assault.

---

## (h) Lessons, stated plainly

### Measurement

1. **The kept-step metric rewards a skip for finding error, not for helping.** It drops skipped steps from the error and charges nothing for the lost targets. The headline -50.9% on Qbert became +10.4% (worse than no mask) once skipped steps were charged (saver_atari/RESULT_a20_ceiling.md). This check was listed in our own audit on 27 Nov, sat nine days, and took six CPU-minutes (memory: cheap-audit-items-48h).
2. **The "oracle" was not the optimum.** The top-error mask is not the best mask under the charged metric, so "oracle -0.6%" wrongly suggested a cap. The right ceiling is -18.4% (saver_atari/PLAN.md A20).
3. **Final score is one epoch.** One run fell from about 4400 to 587 in its last epoch. A mean over the last 11 checkpoints is now a pre-registered secondary for Krull and the new games (PLAN_AGENT.md A4.22).
4. **The 55% learning-signal claim had no baseline.** Most of it is explained by the mask picking reward events (saver_atari/RESULT_a20_ceiling.md).

### Design

1. **The power plan assumed the wrong spread.** It assumed an SD of 376-660 points, so a 13-22% gain would be detectable (PLAN_AGENT.md A4.11.4). The dG arm's SD was 3400.0 (saver_atari/RESULT_a4.md). The G5 interval came out about 2537 points wide on each side, 58% of the DIAMOND mean (my arithmetic from the G5 interval), so a 13-22% gain could not have been seen.
2. **The mask was built on the averaged model, against the plan.** The plan said the base stays DIAMOND (MASTER_PLAN.md line 99); A4.1 made the agent imagine with the averaged model. The intended design was first tested, offline, on the day of the read (saver_atari/PLAN.md A21).
3. **Compute was stated, not matched.** dG mask 2.0x against 1.0x controls. The equal-compute control (labels 80-84) is still running.
4. **The DIAMOND baseline was not interleaved** with the A4 arms, which weakens E1 (saver_atari/RESULT_a4_explain.md).
5. **The simplest rival was asked late.** "Does the largest imagined return do as well?" came from Khaled's friend on 6 Dec, not from us at design time (memory: cheap-audit-items-48h).

### Process

1. **Sibling ideas were built without a ceiling check.** Repairs A5 to A15 failed one after another while the data that disproved them was already on disk (memory: ceiling-card-before-ideas; docs/ROOT_CAUSE_IDEAS_20261108.md). Since 8 Nov every idea needs a six-line ceiling card first.
2. **Drift away from inference time.** The project name says self-verifying, but by 6 Nov the plan itself said "do not claim the method is test-time" (MASTER_PLAN.md section 2). All agent tests used the check during training. Inference-time uses were tested only on 1 Dec (planning) and 7 Dec, and none survived.
3. **Drift in framing.** After the read, new paper framings were proposed for the fourth time. Rule now: a failed gate never reopens the title, thesis or method (memory: stay-on-self-verification).
4. **Norm questions answered from memory.** "Are 2 games enough?" got a comfortable answer; research later found no accepted world-model paper resting on 2 Atari games (memory: research-norm-questions, publication-audit-from-start).
5. **Dates were not redone after changes.** The second game slipped past the deadline plan unnoticed (memory: recheck-timeline-after-changes). The writing planned for 1-6 Dec did not start (TIGHT_PLAN.md, 4 Dec correction).

One earlier cost lesson also stands: an arm was once specified at 3.8x compute and waved through (memory: cost-check-before-building).

---

## Open questions I could not source

1. **The hostile review's reasons.** docs/TODO.md "7 Dec afternoon" records only "weak reject, 2/5" and that fixes were applied (commit 326ad0e). The reasons are not written there, and I found no review file under docs/ or paper/.
2. **Label 103's range before the collapse.** PLAN_AGENT.md A4.22 says 4350-4900 at epochs 900-990. The forensic log shows 4394-4606 for the 10-epoch evaluations (logs/forensic_a4_463535.out). The amendment may use every evaluation, which the log does not print.
3. **Stale dates in main.tex.** Its \pending notes say "Krull read about 18 Dec" and "four games about 30 Dec". The 5-GPU estimate is about 27 Dec and "10 of 24 runs by 10 Jan" (docs/drafts/prof_teams_20261207.md). I found no simulation output for the 5-GPU case in docs/RUNS.md, only the draft message.
4. **Which arm each Krull label belongs to** is taken from the Qbert scheme in A4.1 (100s dG mask, 30s Averaged, 105-109 Random mask). I did not open the Krull amendment (A4.10) to confirm it.
5. **The 8 Dec message to Prof. Shen**: the draft exists (docs/drafts/prof_teams_20261207.md) and was written before the read. Whether it was sent, and in what form, is not recorded in the files I read.
