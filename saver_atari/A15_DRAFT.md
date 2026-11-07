## Amendment A15 (DRAFT 8 Nov 2026, written before any of this data exists) - three repairs on the agent's unit, screened offline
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
