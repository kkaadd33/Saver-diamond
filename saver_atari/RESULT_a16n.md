# RESULT A16n + A16t: the live A4 dG signal (independent noise) still localises bad steps; mechanism checks (report-only, offline)
**Verdict A16n: ON SPEC. Labels 100-104 stay the A4 dG arm (FINAL_PLAN step 1). Offline proxy only; not an agent-score claim.**
Plan: saver_atari/PLAN.md A16n and A16t (filed 16 Nov 12:05 / ~12:08 GST, committed cb696ae before any data; a16t.py in 5a76798).
Job 410908 (gpu-20, log joblogs/a16n_410908.out; a16n_data.py b36d2657, a16n_score.py dc2ccc01), job 410909 (a16t.py 3ec2777f, log
joblogs/a16t_410909.out). Reports: out/qbert_a16n_report.json, out/qbert_a16t_report.json (backup tree saver_atari/out).
Unit as RESULT_a16.md: per-step critic-target error vs WE (lower is better), card 5 = mask the top 31% of steps, hierarchical bootstrap 95%,
4000 draws. MDE 17.0 points. Qbert only, 5 runs x 640 windows x 15 steps per block.

## Checks
- Rebuild is exact: every run repeated the stored episodes, windows and rewards, and the shared-noise A rollout to 0.0 (max abs difference
  in V, p(-1), p(+1)), DEV and fresh. dGs repeats RESULT_a16.md to 0.1 point (DEV -44.1%, fresh -50.9%).

## A16n: card 5 at 31% (change in per-target error)
| Qbert | signal | vs WE | vs random 31% | vs step index 31% | error share top 31% | Spearman with dGs |
|---|---|---|---|---|---|---|
| DEV | dGs (A16, shared noise) | -44.1% [-59.2, -30.6] | -44.7% [-59.2, -32.0] | -40.3% [-56.1, -25.9] | 0.614 | 1.000 |
| DEV | **dGi (live form, independent noise)** | **-41.6% [-55.8, -28.7]** | -42.2% [-56.0, -29.9] | -37.6% [-52.5, -23.8] | 0.597 | 0.928 |
| fresh | dGs | -50.9% [-66.3, -37.2] | -51.2% [-66.1, -37.6] | -48.4% [-64.6, -33.7] | 0.661 | 1.000 |
| fresh | dGi | -48.1% [-62.3, -35.0] | -48.4% [-62.1, -35.9] | -45.5% [-60.3, -31.8] | 0.642 | 0.927 |
dGi per run, DEV vs WE: -31.8 -56.2 -29.1 -38.1 -50.3; fresh: -49.0 -62.7 -45.4 -62.5 -29.2 (all 10 below 0). Holm rejects all three on both blocks.
Reading: the noise gap costs about 2.5-2.8 points of the offline effect; the live signal ranks steps almost as the A16 signal does (rho 0.93).
The A4 runs test a signal that passes the A16 rule on DEV and on the fresh block. Paper wording: describe the live form (two rollouts with
independent diffusion noise), cite the deviation (docs/RUNS.md 16 Nov 00:37).
Full-code noise check: v1 (in job 410908) showed max |main - shadow| 1.98 on step 0 with equal weights and inputs under compile
(mean 8.1e-4), then crashed on a stub data loader before the same-noise baseline. v2 (job 410930) failed in Inductor compilation (gcc, cache
written into code_saver2/src by the tempfile cwd fallback; removed by a cleanup job, all files were from these two jobs). Two strikes: the
full-code check is dropped (report-only, decides nothing). The deviation rests on the toy test 408401 (max diff 1.2, 6e-8 with
fallback_random), the code path (AveragedSampler draws x0 inside the compiled predict_next_obs) and the v1 step-0 gap.

## A16t: mechanism checks (descriptive, choose nothing)
| Qbert | signal | events in mask / base rate | events + 3 steps before / base | credit share (|T - V_real|) / 0.31 |
|---|---|---|---|---|
| DEV (event rate 0.090) | dGs | 1.73 [1.56, 1.92] | 1.26 [1.11, 1.42] | 1.78 [1.54, 2.07] |
| DEV | dGi | 1.70 [1.52, 1.88] | 1.23 [1.09, 1.38] | 1.75 [1.52, 2.04] |
| fresh (0.090) | dGs | 1.75 [1.58, 1.95] | 1.23 [1.07, 1.42] | 1.87 [1.71, 2.09] |
| fresh | dGi | 1.74 [1.56, 1.93] | 1.23 [1.07, 1.42] | 1.82 [1.68, 2.02] |
- T1: the mask over-selects reward steps (about 1.7x their base rate, so ~16% of masked steps are events vs 9% overall) but only ~1.23x
  events-plus-lead-in, under the 1.3 rule of board_mechanism.md: by that rule it does not starve the actor of reward steps. It does hold
  ~55% of the credit (1.78 x 0.31): the masked steps are where the true target is far from the value, i.e. much of the learning signal.
  That is the A4 risk in one number: a mask that removes wrong targets also removes informative ones. Only the agent runs can say which wins.
- T2: mean signed G^WE - T at events DEV -0.028 [-0.848, +1.017], fresh +0.072 [-0.635, +1.124] (reward-point scale): no direction.
  Imagined returns are not systematically too high at events, so a pessimism penalty (plan P, MOPO-style) has no support here.

## Limits
Offline proxy (critic-target error of the epoch-1000 agent, 31% of targets dropped and not charged). The DEV and fresh blocks were both used
before (A16), so A16n is a re-score of known blocks with one new rollout, not a new confirmation. Lower target error is not a better agent.
