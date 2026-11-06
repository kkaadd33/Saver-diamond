# A8 (more denoising steps on flagged windows): KILLED on DEV, Boxing, 29 Oct 2026

Rule (saver_atari/PLAN.md A8, written before any 10-step rollout): advance only if SV10 beats WEALL by >= 1.0 point on
DEV and arms A/WE equal boxing_v5. Result: SV10 vs WEALL = +1.21% (worse), so A8 is killed; no fresh block generated.

Run record: job 352271 (saver_a8, gpu-37, 29 Oct 15:19-15:27 GST), saver_atari/job_a8.sh, eval_saver.py phases run + a8
with ARMS=A,S960,S980,WE,WE6,WE10 NOJUDGE=1 OUTSUB=_a8dev, seed 20261026 + 1000 p (same 1000 windows as boxing_v5;
check A_WE_equal_boxing_v5 = true). Models: runs/boxing_seed{0..4}, epochs 950-1000. No git repo; code as of this date.
Files: out/boxing_a8dev/report_a8.json, a8_config.json, run{0..4}.npz. Log: logs/saver_a8_352271.out.

Relative LPIPS (lower is better), pooled over 5 runs x 200 windows; 95% hierarchical bootstrap, 4000 draws:
| comparison | value | 95% CI | per run |
|---|---|---|---|
| H8a SV10 vs WEALL (soup) | +1.21% | [-1.00, +3.77] | +1.0 +0.2 +0.6 +3.5 +3.8 |
| H8b SV10 vs RND10 (random flags, same compute) | -0.47% | [-2.30, +1.72] | -1.0 -1.5 -0.8 +1.9 +2.0 |
| H8c SV10 vs WE6ALL (6 steps everywhere) | -2.70% | [-4.90, -0.14] | -3.4 -1.8 -4.1 +1.7 -1.7 |
| WE10ALL vs WEALL | +5.61% | [+3.13, +8.18] | |
| SV6 vs WEALL | +0.45% | [-2.75, +3.53] | |
| SV10 vs A (plain DIAMOND) | -4.59% | [-9.26, +0.40] | |
WE10 vs WE by window group: flagged +2.29%, unflagged +9.34%.

Reading: on the soup, more Euler steps make predictions worse everywhere (DIAMOND's 3-step sampler is already its
best setting here). The self-check does point at the windows where extra steps hurt least (flagged +2.3% vs unflagged
+9.3%), but "hurt least" is still worse than not repairing. DEV-only, Boxing only; Holm tests reported for completeness.
