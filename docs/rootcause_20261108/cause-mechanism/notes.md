# Mechanism lens: why check-then-regenerate loses to the averaged model WE (8 Nov 2026, read-only)

B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
Numbers re-checked in source files are marked [checked]. Derived ratios show the formula.

## Error model that fits every block
E(window) = shared bias (same for all late checkpoints and all noise draws of a run)
          + iterate noise (differs across checkpoints of one run; removed by weight averaging)
          + sampler noise (differs across noise draws; about zero)

## Cause 1: the repair sources and WE remove the same component (iterate noise), so subset repair is a cheaper copy of WE
- Qbert A15 mean E [checked, B/out/qbert_a15dev/report_a15.json]: A 0.6244, RND10 0.6134, FL10 0.5196, WE 0.4748, WE_RND10 0.4817,
  HWE 0.5309, RND10_WE 0.6089. FL10 recovers (0.6244-0.5196)/(0.6244-0.4748) = 70% of WE's gain (derived) at 5.81 vs 3.0 calls/frame.
- Repair on top of WE adds nothing: Qbert A13 [checked, B/out/qbert_a13/report_a13.json] WE 0.5075, WE_FL10 0.5334, WE_RND10 0.5105;
  Krull A13 [checked, B/out/krull_a13/report_a13.json] WE 1.8641, WE_FL10 1.8790, WE_RND10 1.8568.
- H7 (SAVER on WE vs WE) Qbert per run +5.9, +10.5, +2.5, +12.2, -25.4% [checked, B/out/qbert/report_a7.json].
- SNAPALL vs WE on E: Qbert +9.8% [-9.7,+44.9], Krull -0.4% [checked line 27, W/RESULT_a10.md].
- Krull: repair-all SNAPALL -5.6% beats flagged -2.4% (W/RESULT_krull.md): gain is spread over all windows, not where flags point.
- Arithmetic: if repair source R has the same information as WE, then E(base A + R on k of 32) >= E(WE) unless A beats WE on unflagged
  frames. WE vs A is negative in 5/5 Qbert runs (-35.4, -15.2, -7.2, -21.8, -37.9% [checked, report_a15.json E_WE_vs_A]).
- Not explained: why the check finds windows at all (cause 3), why WE leaves so much (cause 2).

## Cause 2: shared bias dominates; no candidate drawn from one run contains the fix
- Share of reducible E removed by WE = (E_A - E_WE)/(E_A - E_real): Qbert (0.6244-0.4748)/(0.6244-0.0286) = 25% [inputs checked,
  report_a15.json]; Krull (1.9583-1.8641)/(1.9583-0.1713) = 5.3% [inputs checked, krull_a13/report_a13.json]; Boxing 6.7% (error notes,
  boxing_a15dev/report_a15.json). So 75-95% is common to every late checkpoint.
- Sampler noise is about zero: SC3 vs A E +1.1% [-1.0,+4.0], BZ3 -0.6% (report_a15.json via RESULT_a15.md); LP_SC3_vs_A +1.0% [checked];
  A11 MALL vs S +0.6% Qbert, +0.2% Krull (W/RESULT_a11.md); A3 window-LPIPS corr A vs fresh noise 0.93 vs 0.72 for S960, best-of-2-noises
  oracle -6.6% [checked, W/PLAN.md lines 69-70].
- Across-weights disagreement beats across-noise disagreement as a detector: Qbert snapdis 0.764 vs seedvar 0.680, Krull 0.654 vs 0.613
  [checked, B/out/{qbert,krull}/report.json].
- Event steps hold 63-84% of E (W/RESULT_a10.md, W/RESULT_a14_krull.md): the bias sits at reward events, which the model has seen rarely.
- Explains SC3, BZ3, A11, A8, A15.1, and predicts RETRY (second try = new-noise redraw) fails. Does not explain why WE works (cause 1).

## Cause 3: the check measures difficulty (bias size), not fixability; oracle head-room is mostly order-statistic luck
- Across windows: M1 vs frame error Spearman 0.57-0.59 Qbert/Boxing (W/RESULT_a14_krull.md); h event AUROC 0.907 Qbert (RESULT_a15.md).
- Within a window, K=3 candidates: rho_M1 0.103 Qbert, 0.117 Boxing v4, 0.134 Boxing fresh2, -0.003 Krull [checked,
  B/out/*/report_judge.json]; best judge 0.19-0.22.
- Oracle grows with K like a minimum of draws (Boxing fresh2b K2 -10.6 ... K11 -23.6%, report_select.json); pickers capture 7-31%.
- DEV wins that rode this shrank on fresh data: A3 E2 -2.8 -> -0.9%; A5 I5 -3.9 -> -2.1% n.s.; A11 SH30 -2.9% DEV -> -1.6%/+0.7% fresh;
  A7 -3.1 DEV -> -1.7 fresh.
- h flags reward-head events; frame repair does not fix them: HWE vs FL10 +2.2% [-7.9,+14.1] (RESULT_a15.md).
- Explains A3/A4/A5/A6-GRD/A7/A15-BZ3 and why a better detector (h) did not give a better repair. Does not explain HWE loss vs WE (cause 1).

## Cause 4 (amplifier): run-level spread; gains sit on outlier iterates and episode-level CIs are too narrow
- Qbert C1 cluster [-34.6,-8.7] vs hierarchical [-45.2,+6.6] (W/RESULT_qbert.md); report_select.json resamples episodes only.
- A13 E FL10 vs A per run -0.4, +5.3, -0.6, +4.7, -41.8% [checked, qbert_a13/report_a13.json]: whole mean from run 4.
- But A15 (other seed block) E FL10 vs A per run -29.0, -6.3, -5.0, +0.6, -34.1% [checked]: 4/5 runs. So run 4 dominance is
  block-dependent; it is an amplifier of DEV optimism, not the main cause. Boxing/Krull failures are not explained by it.
- Run 4 is itself the iterate-noise story: a bad final checkpoint (A LPIPS 0.0090 vs ~0.0040) that any averaging fixes.

## Cheap tests (one CPU sbatch each, on saved npz; none run here)
1. Oracle on E, base WE: flag the true-worst 10/32 frames by E and repair with REP; compare with WE. If < 1% gain, cause 1 confirmed
   for every subset-repair idea.
2. Oracle on E over pool {A, Aseed, 1000, 995, 990, WE} per window: E_min vs E_WE as share of (E_WE - E_real). If < 10%, cause 2 confirmed.
3. Oracle persistence: best checkpoint chosen on window w (true LPIPS), scored on window w+1 of the same episode. If gain over RND
   vanishes, the oracle head-room is luck (cause 3).
4. Rerun report_select/report_a7 bootstraps hierarchically and leave-run-4-out (cause 4).

## What the mechanism implies for the fix
Only something that changes the shared bias can beat WE: change what the model learns (EMA/averaging during training, loss weight on
reward-event steps, more data near events) or inject real information at events. Picking or regenerating among one run's own
samples is capped at WE. The check's real asset is detection of hard event windows (h 0.91 Qbert); use it to steer training or data,
with WE as base, not to swap frames.
