# A13 offline frame-level result, 7 Nov 2026 (PLAN_AGENT.md A3.10, MASTER_PLAN S12). Report-only, read by no gate.

Run record: job 376379, gpu-54, 6 Nov 22:03 to 23:29. Code and reports in the backup tree: saver_atari/eval_a13.py, job_a13.sh, out/{boxing,qbert,krull}_a13/report_a13.json. Seed base 20265001, 5 finished runs per game, 640 windows per run, 40 episodes, batch 32, top 10 of 32 per step, repaired frame kept in the context, H 15, hierarchical bootstrap. Sanity flags same_step0_z and E_real_below_A are true in all three games.

Limits: only final checkpoints (1000, 995, 990), so this does not test a model still in training. 12 unadjusted one-sided tests per game family, no correction. RESULT_qbert.md: run 4 carries much of every Qbert gain. eval_a13.py additions for the WE arms were not reviewed before the run.

Arms: A plain DIAMOND. FL10 flags by M1, regenerates with the 3-checkpoint average. RND10 same on random frames. WE averaged model. WE_FL10 and WE_RND10 same repairs on base WE.

## Frame error, mean LPIPS (lower is better; 0 is identical)
| Game | A | FL10 | RND10 | WE | WE_FL10 | WE_RND10 |
|---|---|---|---|---|---|---|
| Boxing | 0.02485 | 0.02432 | 0.02446 | 0.02391 | 0.02387 | 0.02369 |
| Qbert | 0.00544 | 0.00409 | 0.00490 | 0.00404 | 0.00407 | 0.00393 |
| Krull | 0.01796 | 0.01762 | 0.01763 | 0.01723 | 0.01738 | 0.01713 |

## Imagined return error E, mean reward points (lower is better)
| Game | real | A | FL10 | RND10 | WE | WE_FL10 | WE_RND10 |
|---|---|---|---|---|---|---|---|
| Boxing | 0.0002 | 0.741 | 0.679 | 0.716 | 0.662 | 0.672 | 0.666 |
| Qbert | 0.027 | 0.626 | 0.546 | 0.602 | 0.508 | 0.533 | 0.510 |
| Krull | 0.171 | 1.958 | 1.914 | 1.936 | 1.864 | 1.879 | 1.857 |

## Relative change [95% interval]
| Test | Boxing | Qbert | Krull |
|---|---|---|---|
| LPIPS FL10 vs A | -2.2% [-5.4, +1.8] | -24.7% [-42.5, -3.6] | -1.9% [-4.9, +2.2] |
| LPIPS FL10 vs RND10 | -0.6% [-2.6, +1.7] | -16.4% [-32.8, +2.2] | -0.0% [-3.3, +4.3] |
| E FL10 vs A | -8.3% [-14.1, -3.6] | -12.7% [-32.2, +7.3] | -2.3% [-5.2, +1.0] |
| E FL10 vs RND10 | -5.1% [-10.4, -1.1] | -9.2% [-25.8, +7.0] | -1.1% [-3.9, +1.8] |
| LPIPS WE_FL10 vs WE | -0.1% [-3.1, +2.5] | +0.7% [-5.2, +8.2] | +0.9% [-1.5, +4.7] |
| E WE_FL10 vs WE | +1.5% [-3.6, +6.8] | +5.1% [-2.6, +14.6] | +0.8% [-1.8, +3.3] |
| E WE_FL10 vs WE_RND10 | +0.9% [-4.0, +5.8] | +4.5% [-1.3, +11.6] | +1.2% [-0.6, +3.1] |

## Event-window AUROC, base A [95% interval]
| Check | Boxing | Qbert | Krull |
|---|---|---|---|
| M1 (what SAVER uses) | 0.736 [0.697, 0.775] | 0.788 [0.747, 0.826] | 0.570 [0.542, 0.597] |
| h | 0.746 [0.628, 0.838] | 0.918 [0.880, 0.954] | 0.599 [0.560, 0.638] |

## Reading
- First direct test of the agent's unit. Flagged repair beats plain DIAMOND clearly on Qbert frame error and Boxing reward error. The other four comparisons with plain DIAMOND and random flags have intervals that include 0, except E vs RND10 on Boxing.
- Flagging beat random on Boxing reward error (-5.1%), the only comparison with random that excludes 0. This differs from A9 FR30 vs RR30, which had base WE; on base WE here the flags again add nothing.
- The averaged model alone has the lowest or near-lowest error at 1.0x compute in all three games: E -10.7% (Boxing), -18.9% (Qbert), -4.8% (Krull) against A, raw means, no interval computed. SAVER's flags add nothing on top of it.
- This does not decide the agent test. It is why G4 and the averaged-model arm matter.
