# SAVER project history, Part 1: Heist to the first Atari tests (early Oct to 5 Nov 2026)

Written 7 Dec 2026 from files only. Every number is followed by its source.

Source keys:
- OLD = `/nfs-stor/zhiqiang.shen/khaled_backup/data/research/saver_rework_20261004/` (backup copy of the Heist project; the original on /l is no longer readable)
- OLD-H = OLD/HANDOVER_CLAUDE_20261007.md, OLD-R = OLD/docs/SAVER_V2_RESULTS.md, OLD-P = OLD/docs/HANDOVER_CHATGPT_20261018.md, OLD-Q = OLD/docs/QA_SUNDAY_20261018.md, OLD-D = OLD/DECISIONS.txt, OLD-T = OLD/docs/TODO.md
- MEM = memory files under `~/claude-khaled-rc/projects/.../memory/`
- Live folder files are named directly (PLAN.md, RESULT.md, docs/RUNS.md, saver_atari/...).

Scales used throughout:
- LPIPS: distance between predicted and real frame, 0 = identical, lower is better. Changes are relative (%), with 95% bootstrap intervals.
- AUROC: chance that the check ranks a bad window above a good one. 0.5 = guessing, 1 = perfect.
- Calls/step: denoiser calls per predicted frame. Plain DIAMOND = 1.0.
- final_return_mean: mean game score of the last 100 test episodes of one training run.

## Phase 0. The idea (11 Sep to 4 Oct 2026)

**What we wanted.** Prof. Shen asked on 11 Sep for a world model that checks its own prediction against the actions and the game, and revises the rollout when the check fails (OLD-R). After the 18/19 Oct meeting he named it a "test-time self-verifying and repairing world model", with +90% inference cost as the stated trade-off (MEM prof-shen-priority-reproduce-diamond.md). So the check and the repair run when the world model predicts. Nothing is retrained and no extra network is added (OLD-R, M1 row: "No extra network"; OLD-P section 3).

Earlier folders exist in the backup (`self_verification_20260914`, `saver_20260924`). I did not read them. Part 1 starts at the Heist rework of 4 Oct.

## Phase 1. Heist world-model work (4 to 18 Oct 2026)

**What we did.** DIAMOND on Procgen Heist, 2 context frames, 3 Euler steps, 10-frame windows (OLD-P section 2). 36 numbered revisions, each with rules written before results (OLD, REVISION*.txt). Compute cap was 8, then 9, then 10 A100-hours; 9.70 used by 15 Oct; uncapped from 16 Oct (OLD-H; MEM world-model-research-handover.md).

**What we got, in order.**
1. Revisions 1 to 14 failed their own rules: selection, distillation, loss reweighting, paired training, recovery training, verify-and-repair with a separate verifier, wall check, learned checker (OLD-H).
2. Known tricks gave the big gain. Weight averaging plus in-loop anchoring: LPIPS 0.00936 to 0.00495 (-47%) on development data (OLD-D item 16). Khaled objected on 7 Oct that this is not self-verification (MEM stay-on-self-verification.md).
3. Diagnosis T1: at the first failing frame the model is right 84.8% from real context and 5.6% from its own context (OLD-D item 24). Errors start small and snowball.
4. A 9-model committee looked like a win (-10.4% LPIPS), but plain averaging beat the vote (vote +6.0% [+3.9, +8.2] worse), and one model trained 9 times longer matched the committee (OLD-H updates 8, 14, 16 Oct). The committee gain was training compute.
5. The free check M1: how much the clean-frame estimate changes between Euler steps 1 and 2. Zero extra calls. AUROC 0.84 [0.80, 0.87] for wrong agent position, equal to 3-model disagreement at 0.83 (OLD-P section 4).

**Final Heist table** (800 unused layouts, 1600 windows, run once; OLD-P section 5):

| Method | LPIPS | Agent position wrong | Calls/step |
|---|---|---|---|
| DIAMOND (24k updates) | 0.00845 | 4.00% | 1 |
| Base (DIAMOND, 180k updates) | 0.00332 | 1.50% | 1 |
| Random 30% repair | 0.00327 | 1.45% | 1.9 |
| SAVER (check, repair from own snapshots) | 0.00321 | 1.39% | 1.9 |

- SAVER vs base: LPIPS -3.0% [-4.7, -1.5]. Agent error -0.11 pp [-0.24, +0.02]: not shown (OLD-P).
- SAVER vs random repair at equal compute: LPIPS -1.8% [-3.0, -0.7]. Agent error -0.06 pp [-0.16, +0.03]: not shown (OLD-P).
- The -62.0% vs DIAMOND is mostly longer training: the base alone gives -60.8% (OLD-Q item 3).
- Other games: CoinRun -1.2% vs random at equal compute (passes), MiniGrid -5.6% [-11.5, +0.6] not shown, Zelda -0.1% not shown (OLD-D item 131).
- A model repairing itself with no second source did not help (OLD-D item 124).

**Mistakes and corrections.**
- 17 Oct: a literature check found the check is prior art: "flow instability", Hansen & Wang, arXiv 2606.27326 (OLD-T; OLD-Q item 1). The deck was fixed before the meeting.
- 17 Oct: Khaled judged the results "not good" (OLD-D item 133).
- 18 Oct: I ran an unrequested novelty check and deck rewrite after "u continue" (MEM stay-on-self-verification.md).

**Why it was left.** At the 18/19 Oct meeting Prof. Shen doubted the baseline: our Heist DIAMOND had only 24k updates. He asked us to first reproduce DIAMOND's published numbers on a benchmark the paper used (MEM prof-shen-priority-reproduce-diamond.md). Heist also had no agent score, DIAMOND's own headline metric (OLD-R, limits).

## Phase 2. DIAMOND reproduction (19 to 30 Oct 2026)

**What we wanted.** Show that our training matches the paper before any new SAVER claim (PLAN.md).

**What we did.**
- Official code, commit 5bcd159, unchanged config. 100k environment steps, then 100 test episodes. One A100 per run (PLAN.md).
- Rule fixed on 19 Oct before any run: REPRODUCED if our mean lies inside the paper's run range and the Welch 95% interval of (ours minus paper) includes 0 (PLAN.md).
- Boxing with 3 runs, raised to 5 on 20 Oct (A2). Qbert added 22 Oct (A3). Krull, CrazyClimber, Assault added 23 Oct (A7). All before their scores were seen (PLAN.md).
- A run needs about 4 days and jobs have a 3-day limit, so runs resume from per-epoch checkpoints (PLAN.md A4).

**What we got** (final_return_mean; paper values from code/results/data/DIAMOND.json):

| Game | Ours, 5 runs: mean (SD) | Paper mean (SD) | Ours minus paper [95%] | Verdict | Source |
|---|---|---|---|---|---|
| Boxing | 93.9 (4.9) | 86.9 (11.6) | +7.0 (+8%) [-7.2, +21.2] | Reproduced, 25 Oct | RESULT.md |
| Qbert | 4367.7 (376.3) | 4499.3 (427.2) | -131.6 (-3%) [-720.4, +457.2] | Reproduced, 28 Oct | RESULT_qbert.md |
| Krull | 8344.8 (846.6) | 8610.1 (897.9) | -265.3 (-3%) [-1538.7, +1008.1] | Reproduced, 30 Oct | RESULT_krull.md |

"Reproduced" means no difference was shown. With 5 runs per side the test only rules out gaps above about 15% (RESULT_qbert.md, RESULT_krull.md). CrazyClimber and Assault were not finished on 5 Nov (docs/TODO.md line 16; docs/RUNS.md line 131).

**Mistakes and corrections** (all operational, no score seen):
- The official code ignores the seed setting. "Seed 0 to 4" are labels only (PLAN.md A1.1).
- Job 327227 ran on the wrong GPU and was cancelled after 45 min (PLAN.md A1.2).
- Paper numbers came from commit a1311e9, ours from 5bcd159. One training-side difference, disclosed (PLAN.md A1.4).
- A 3-GPU pack job ran about 9 times slower and was cancelled (PLAN.md A5).
- A login-node reboot on 22 Oct killed helper scripts. About 14 h of wall time lost, no training lost (PLAN.md A6). After that, all recovery lives inside Slurm jobs: worker jobs pull docs/queue.txt (PLAN.md A8).
- Bad nodes excluded: gpu-47, gpu-13, gpu-34 (PLAN.md A4, A8; docs/RUNS.md 23 Oct).

## Phase 3. First SAVER tests on the reproduced models (25 Oct to 5 Nov 2026)

**What we wanted.** Does the free check find bad windows on Atari, and does repair of the flagged 30% improve predictions of held-out real play? Pre-registered 25 Oct in saver_atari/PLAN.md. Nothing retrained.

**Setup.** Per game: 5 reproduced runs, 200 held-out windows each (1000 total), 4 real context frames, 15 predicted frames. Repair source changed after a 100-window smoke test: other runs' models were much worse (LPIPS 0.052 vs 0.022), so repair uses the run's own checkpoints 960, 980, 1000 (saver_atari/PLAN.md A1, disclosed).

**Boxing, first result, 25 Oct** (saver_atari/RESULT_boxing.md, jobs 341767, 341802):

| Arm | Mean LPIPS | Calls/step |
|---|---|---|
| DIAMOND | 0.02606 | 1.0 |
| DIAMOND, 6 steps everywhere | 0.02633 | 2.0 |
| Random 30% repair | 0.02587 | 1.9 |
| SAVER (check, repair flagged 30%) | 0.02525 | 1.9 |

- Check AUROC 0.816 [0.786, 0.844]: pass.
- SAVER vs DIAMOND -3.1% [-5.6, -0.5], vs random repair -2.4% [-4.3, -0.5], vs 6 steps -4.1% [-6.9, -1.2]: all pass with the registered bootstrap.
- Correction 8 Nov: with a stricter bootstrap over runs, SAVER vs DIAMOND is [-6.2, +0.6]: not shown at the run level. The line "selection beats repairing all windows" was never tested and was withdrawn (RESULT_boxing.md).

**Repair ideas tried on Boxing, 26 to 29 Oct.** Boxing was the development game; each idea then met fresh episodes.

| Idea (amendment) | Fresh-block result | Verdict | Source |
|---|---|---|---|
| Pick best of 3 checkpoints by own check (A3, A4) | vs old repair -0.9% [-3.5, +1.9] | Not shown | RESULT_boxing_select.md |
| Held-out checkpoint as judge (A5) | rank correlation 0.188, bar 0.25 | Killed on DEV | RESULT_boxing_judge.md |
| Wider flag budget 45% (A5) | -2.10% [-5.46, +0.99] | Not shown | RESULT_boxing_judge.md |
| Weight average of own late checkpoints, "soup" WE, used everywhere (A6) | vs DIAMOND -5.58% [-9.49, -1.59] at 1.0 call | Beats DIAMOND | RESULT_boxing_soup.md |
| SAVER on top of the soup (A7, test H7) | vs soup -1.72% [-4.54, +0.76] | Not shown | RESULT_boxing_soup.md |
| 10 denoising steps on flagged windows (A8) | vs soup +1.21% [-1.00, +3.77] | Killed on DEV | RESULT_boxing_steps.md |

Correction 8 Nov: the soup's registered test was against best-of-3 selection, not DIAMOND. Against that, -1.41%: not shown on Boxing (RESULT_boxing_soup.md).

**Qbert and Krull, configs frozen on Boxing** (saver_atari/RESULT_qbert.md, job 349566, 28 Oct; saver_atari/RESULT_krull.md, eval 30 Oct):

| Test | Qbert | Krull |
|---|---|---|
| Check AUROC | 0.76 [0.73, 0.79] | 0.536 [0.494, 0.576], fail |
| SAVER vs DIAMOND, stricter bootstrap | -22.2% [-45.2, +6.6], not shown | -2.4% [-3.7, -1.1] |
| Soup vs DIAMOND | -25.2% [-42.0, -6.7] | -4.5% [-6.4, -2.6] |
| H7: SAVER on soup vs soup | -0.2% [-19.6, +13.3], not shown | +1.6% [+0.8, +2.9], worse |

Plain reading: the soup, a known technique at no extra cost, was the best cheap arm on all three games. Check-and-repair added nothing on top of it on any game. On Krull the check was near chance. On Qbert one run (run 4) carries most of every gain (RESULT_qbert.md).

**Decisions.**
- 25 Oct: agent-score test pre-registered on Qbert (saver_atari/PLAN_AGENT.md). 5 SAVER agent runs started from 26 Oct, about 5.6 days each. Their scores are outside this part.
- 29 Oct: Khaled chose a new repair over dropping repair. He asked "so you removed self-verification?" and the answer recorded is that nothing was removed (docs/HANDOFF_20261029.md).
- 4 Nov: Khaled set the target to a main-track conference and kept the check, flag, repair frame (docs/TODO.md lines 50, 54).

**Literature, 4 Nov** (docs/LITERATURE_20261104.md):
- Hansen & Wang's flow instability is the same idea as M1. They do no repair and no agent training in imagination. M1 cannot be claimed as new.
- "Events, Not Pixels" (arXiv 2610.29435): fixing reward-event steps removes a median 70% of imagined-return error; fixing worst-LPIPS steps removes 15%. So LPIPS was the wrong target.

**Tests after the literature check, 4 to 5 Nov.**

| Test | Result | Verdict | Source |
|---|---|---|---|
| A9 motion-normalised check | Krull AUROC 0.536 to 0.525 | Failed | RESULT_a9.md |
| A9 frame-level repair | vs soup +1.2% [-1.2, +3.9] | Killed on DEV | RESULT_a9.md |
| A10 check h (reward-head entropy) for imagined reward error, fresh data | AUROC Qbert 0.951 [0.930, 0.971], Krull 0.719 [0.691, 0.745] | Passed | RESULT_a10.md |
| A10 repair by averaged checkpoints | worse than soup by +2.4% on DEV | Did not advance | RESULT_a10.md |
| A11 repair the reward read-out | Qbert -1.6% [-3.2, +2.2], Krull +0.7% [-0.2, +1.8] | Not shown | RESULT_a11.md |
| A12 cut the imagined return at flagged steps | +3.1% [-9.8, +17.1] | Killed on DEV | RESULT_a12.md |

Caveat on A10: part of the 0.95 is built in. On windows with a real reward event the check scores 0.917 on Qbert and 0.606 on Krull (RESULT_a10.md, post-hoc). Mistake: my stated reason for A11 (reward sampling causes the error) was wrong (RESULT_a11.md).

**State on 5 Nov.** The check finds imagined reward error on fresh data in two games. Three repairs of it failed. The averaged model was closer to the truth than plain DIAMOND in all three blocks, but that was reported, not tested (RESULT_a12.md).

## Cluster and storage events

- 7 Oct: /nfs-stor was wiped (OLD-H).
- 2 to 4 Nov: jobs froze. HPC said /l (Lustre) gets a full rebuild and reformat (MEM l-rebuild-nov-2026.md).
- 4 Nov: `khaled/` copied off /l (jobs 368536, 368652). Live work tree built at `/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019`. All 15 unfinished runs moved, state files identical (job 368721). gpu-24 excluded. A resume-only safety copy runs on /home (docs/TODO.md lines 63 to 71).
- 5 Nov: /nfs-stor lost about 10 TB in 8 hours, not from us (docs/RUNS.md line 129). 8 workers froze at 17:28 and were restarted on 6 Nov (docs/RUNS.md line 131).

## Open questions I could not source

1. Date the prior art was found. MEM check-is-prior-art.md says 4 Nov. OLD-T and OLD-Q show it was found on 17 Oct and put in the deck. saver_atari/PLAN.md A2 (25 Oct) already cites the paper. I used 17 Oct as first found, 4 Nov as the full read.
2. Total GPU-hours of the reproduction. No file gives a sum. Only "about 4 days per run" (PLAN.md A4).
3. The professor's exact words. Only summaries exist (OLD-R, MEM). No meeting transcript was found.
4. Per-revision Heist numbers come from handover and decision files. I did not open reports/*.json to recheck them.
5. The folders before 4 Oct (`self_verification_20260914`, `saver_20260924`) were not read.
