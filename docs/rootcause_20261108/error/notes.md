# Where the imagination error lives: notes from existing reports only (8 Nov 2026)

Read-only work. No new runs. Every number below names the file it comes from. Abbreviations:
- B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
- W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
Derived numbers (ratios I computed from the reported means) are marked "derived" and show the formula.
Note: `B/a10_reports/` does not exist. The A10 reports are in `W/a10_reports/`.

## Two facts about the code that matter for reading the reports (B/eval_saver.py)
- All checkpoint candidates (CANDS 1000, 960, 980, ... 955) are rolled out from the **same noise** (line ~148: one `noise` tensor for every
  arm except `Aseed`). So the spread between candidates is a spread **across weights only**, with the noise held fixed.
- `select()` (lines 265-300) applies ORA/SEL/RND/MED **only on the 30% of windows flagged by A's M1** (`sv = np.where(flag, v, A)`).
  ORAk = the lowest true-frame LPIPS among the first k candidates, picked per whole 15-step window. RNDk = the mean over the k candidates
  (the expected value of a random pick). The bootstrap in report_select.json resamples **episode clusters only, not runs** (`cl = p*1000+episode`).
- ORA has LPIPS only. **No oracle on reward error E exists in any report.** So the ceiling in (a) is a frame ceiling, not a return ceiling.

## (a) Oracle ceiling vs DIAMOND (A) and vs the averaged model WE (LPIPS, lower is better, flagged 30% only for ORA/SEL)

Mean LPIPS are from report_select.json. WE is from report_a6.json `vs_A.WEALL` on the same windows, so WE mean = A x (1 + vs_A) (derived).

| Game, block | A | WE (vs A) | ORA3 vs A | ORA11 vs A | ORA3 vs WE (derived) | ORA11 vs WE (derived) | SEL3 vs WE | SEL11 vs WE |
|---|---|---|---|---|---|---|---|---|
| Qbert B/out/qbert | 0.005124 | 0.003831 (-25.2%) | -35.9% | -52.0% | -14.3% | -35.8% | +9.4% | -5.0% |
| Boxing fresh B/out/boxing_fresh2b | 0.025289 | 0.023878 (-5.6%) | -14.6% | -23.6% | -9.5% | -19.1% | +1.4% | -0.8% |
| Boxing DEV B/out/boxing_v5 | 0.026055 | 0.024562 (-5.7%) | -15.8% | -25.7% | -10.7% | -21.2% | (DEV) | (DEV) |
| Krull B/out/krull | 0.017300 | 0.016521 (-4.5%) | -4.8% | -9.9% | -0.3% | -5.7% | (SEL3 +4.1%) | +4.5% |

Sources: B/out/{qbert,boxing_fresh2b,boxing_v5,krull}/report_select.json `mean_lpips`, `scaling`; report_a6.json `vs_A`.
ORA3 on flagged windows only (Qbert): -51.2% [-63.6, -38.0] (report_select.json `flagged_only.ORASV_vs_A`).
Oracle growth with K, Boxing fresh2b: K2 -10.6, K3 -14.6, K5 -18.9, K7 -20.9, K11 -23.6% (report_select.json `scaling.*.ORA`).

How much of the oracle's head-room a real picker gets: (SEL - RND) / (ORA - RND) (derived from `scaling`):
- Qbert: K3 31% (SEL -18.2, RND -10.4, ORA -35.9); K11 27% (-29.0, -20.6, -52.0).
- Boxing fresh2b: K3 22% (-4.2, -1.4, -14.6); K11 21% (-6.4, -1.9, -23.6). Boxing DEV v3: K3 26%, K11 22%.
- Krull: K3 10% (-0.6, -0.1, -4.8); K11 7% (-0.2, +0.5, -9.9).

Answer (a): yes, on frames a perfect picker among checkpoint candidates is above WE in Qbert and Boxing (ORA3 -10 to -14% vs WE, ORA11
-19 to -36%) and roughly level on Krull (-0.3% at K3). Limits on that ceiling:
1. It is an in-sample minimum over K candidates scored with the test target itself. It grows with K the way a minimum of noisy draws grows,
   so a large part is "pick the luckiest draw", not a property a label-free score can see.
2. It is frames only. No report holds an oracle on reward error E, and A10 showed frame error and reward error separate (Events, not pixels).
3. Real pickers keep 7-31% of the head-room above random. At matched compute the best realisable selection does not beat WE:
   SEL3 vs WE +9.4% (Qbert), +1.4% (Boxing), +4.1% (Krull); A7 SAVER-on-WE vs WE (H7) -0.2% [-19.6, +13.3] Qbert, -1.7% [-4.5, +0.8]
   Boxing, +1.6% [+0.8, +2.9] Krull (B/out/qbert/report_a7.json; W/RESULT_boxing_soup.md; W/RESULT_krull.md).
   SEL11 beats WE on Qbert by -5.0% (derived) but costs 1 + 0.3 x 10 = 4 calls/step and was never tested, and run 4 drives Qbert (see c).
4. The ORA pool does not contain WE. No report has an oracle over a pool that includes WE.

## (b) Noise draws vs weights vs shared bias

Noise (same weights, new noise): about zero.
- A15, reward error E vs A: SC3 +1.1% [-1.0, +4.0], BZ3 -0.6% [-4.0, +3.5] (Qbert); SC3 -0.3% [-3.9, +2.8], BZ3 +0.8% [-2.8, +5.6] (Boxing).
  LPIPS SC3 vs A Qbert +1.0% [-0.5, +2.8], BZ3 +1.9% [-1.2, +5.2]. (B/out/qbert_a15dev/report_a15.json, B/out/boxing_a15dev/report_a15.json)
- A11: sampled vs expected reward read-out: Qbert +0.6% [-0.8, +2.2], Krull +0.2% [-0.4, +1.0] (W/RESULT_a11.md, W/a11_reports/qbert_a11fresh.json `MALL_vs_S`).
- A8: more Euler steps make it worse: WE10ALL vs WEALL +5.6% [+3.1, +8.2] (W/RESULT_boxing_steps.md). Sampler discretisation is not it.

Detection by disagreement (event-free, LPIPS label): across-weights disagreement beats across-noise disagreement in every block
(report.json `A2.auroc_seedvar` vs `A2.auroc_snapdis`):
- Qbert 0.680 vs 0.764; Krull 0.613 vs 0.654; Boxing v2 0.731 vs 0.813, fresh 0.749 vs 0.785, fresh2 0.710 vs 0.766.

Weights (SGD-iterate variance inside one run): real but small, and WE already removes it at 1.0x compute.
- WE vs A on E: Qbert -24.0% [-36.9, -10.2], Boxing -6.7% [-17.0, +2.4] (A15); Krull -4.8% raw (A13, W/RESULT_a13_offline.md).
- WE vs A on LPIPS: Qbert -25.2% [-42.0, -6.7], Boxing fresh -5.6% [-9.5, -1.6], Krull -4.5% [-6.4, -2.6] (report_a6.json).
- Averaging across seeds (other runs' final models, arm ALL) is much worse on Boxing: +106% fresh, +119% fresh2 (B/out/boxing_fresh*/report.json
  `secondary.ALL_vs_A`), +8.4% Krull, -30.5% Qbert. Only checkpoints of the same run average well.

Shared bias (error common to every late checkpoint and every noise draw of a run): the biggest part.
Share of the reducible error that WE removes = (E_A - E_WE) / (E_A - E_real), derived:
- Qbert (A15): (0.624 - 0.475) / (0.624 - 0.029) = 25%. So 75% remains after WE.
- Boxing (A15): (0.714 - 0.666) / (0.714 - 0.001) = 6.7%. 93% remains.
- Krull (A13): (1.958 - 1.864) / (1.958 - 0.171) = 5.3%. 95% remains.
  (B/out/qbert_a15dev/report_a15.json, B/out/boxing_a15dev/report_a15.json, B/out/krull_a13/report_a13.json `mean_E`, `mean_E_real`)
- The error is in the rollout, not the head: real-frame head error / imagined error 0.20-0.26 (Qbert, Krull), 0.00 Boxing (W/RESULT_a14_krull.md);
  inside h-flagged windows E 0.447 vs 0.135 on real frames, Qbert (W/RESULT_a10.md post-hoc).
- It sits at reward events: event steps hold 63-66% of E on Qbert (9-19% of steps), 83-84% on Krull, 77% on Boxing (W/RESULT_a14_krull.md, W/RESULT_a10.md).
- Repairing all windows with averaged snapshots does not go below WE: SNAPALL vs WE on E Qbert +9.8% [-9.7, +44.9], Krull -0.4% [-3.7, +3.0]
  (W/a10_reports/qbert_a10fresh.json, krull_a10fresh.json).

Answer (b): shared bias dominates (75-95% of the reducible reward error remains after WE); weight-iterate variance is the second part
(5-25%, and WE takes it for free); noise-draw variance is about zero.

## (c) Concentration in single runs, run-level vs episode-level intervals

Qbert run 4 (its final checkpoint is poor: A LPIPS 0.0090 vs about 0.0040 in runs 0-3, W/RESULT_qbert.md):
- A's E per run (A11 fresh, sampled): 0.143, 0.153, 0.300, 0.234, 1.114. Run 4 = 57% of the summed error (derived 1.114 / 1.944).
  (W/a11_reports/qbert_a11fresh.json `per_run_E_A.S`)
- A10: run 4 A 1.222 vs WE 0.281; other 4 runs together 0.670 vs 0.594 (W/RESULT_a10.md).
- WE vs A LPIPS per run: -20.4, -2.2, -21.4, -8.2, -47.2% (B/out/qbert/report_a6.json).
- SNAPSV (C1) per run: -13.4, -8.7, -19.4, +17.4, -53.0% (W/RESULT_qbert.md).
- SEL30 vs A per run: -5.0, -6.3, -17.4, +4.3, -40.7% (B/out/qbert/report_judge.json `I5.SELM30_vs_A`).
- SAVER-on-WE vs WE (H7) per run: +5.9, +10.5, +2.5, +12.2, -25.4%: worse than WE in 4 of 5 runs; only run 4 helps (B/out/qbert/report_a7.json).
- A13 E FL10 vs A per run: -0.4, +5.3, -0.6, +4.7, -41.8%: the whole -12.7% mean is run 4 (B/out/qbert_a13/report_a13.json).
- Exception: A15 E WE vs A per run -35, -15, -7, -22, -38%: WE helps reward error in all 5 runs (B/out/qbert_a15dev/report_a15.json).

Interval width, same rows:
- Qbert C1: cluster (episodes) [-34.6, -8.7], width 26 points; hierarchical (runs, then episodes) [-45.2, +6.6], width 52, includes 0.
- Krull C1: cluster [-3.2, -1.6] width 1.6; hierarchical [-3.7, -1.1] width 2.6 (W/RESULT_qbert.md, W/RESULT_krull.md, job 379685).
- All ORA/SEL intervals in report_select.json are episode-level only, so they are too narrow on Qbert by about 2x.

Answer (c): on Qbert, every repair gain except WE-on-E is mostly one run, a bad final checkpoint. At the run level the intervals
double and most Qbert repair claims include 0. Boxing and Krull are spread across runs.

## (d) Detection vs correction

Detection (across windows) is fair to good:
- Event-window AUROC h: Qbert 0.907 [0.874, 0.940] (A15), 0.918 (A13); Boxing 0.763 (A15), 0.746 (A13); Krull 0.599 (A13).
  M1: Qbert 0.768 / 0.788, Boxing 0.725 / 0.736, Krull 0.570.
- Across-window Spearman M1 vs frame error: Qbert 0.57-0.59, Boxing 0.59, Krull 0.14-0.17 (W/RESULT_a14_krull.md).

Correction (ranking candidates for the same window) is weak:
- Within-window Spearman, K = 3 candidates, flagged windows: M1 0.103 Qbert, 0.117 Boxing DEV, 0.134 Boxing fresh, -0.003 Krull.
  Best held-out judge: 0.218 Qbert (1000, s 0.3), 0.193 Boxing fresh, 0.113 Krull. All below the 0.25 bar.
  (B/out/{qbert,boxing_v4,boxing_fresh2,krull}/report_judge.json `rho_M1`, `per_config.*.rho`)
- So the same score that ranks windows at 0.57 ranks candidates inside a window at 0.10.
- Head-room captured: 7-31% (section a).
- With h (the best detector): HWE vs WE +11.8% [+4.7, +26.6] worse; HWE vs random flags with the same WE repair -12.8% [-27.2, +1.3]
  (A15). Flagging on top of WE: WE_FL10 vs WE +5.1% [-2.6, +14.6] Qbert, +1.5% Boxing, +0.8% Krull (A13).

Answer (d): the check finds hard windows, but candidates for a hard window share most of the error, and what differs between them is
almost unpredictable from the model's own signals. Detection is not the bottleneck; there is nothing good to pick.

## Conclusion
Error lives in a bias shared by every late checkpoint and every noise draw of a run (75-95% of the reducible return error is left after WE,
noise redraws change nothing, and candidate ranking inside a window is Spearman 0.10-0.22), so no picker or regenerator over the same
model family can beat WE; a fix that could beat WE has to change what the model knows: training (event and reward-step weighting,
EMA or averaging during training, more data near events) or real information at imagination time (re-anchoring to real frames, shorter
horizons at flagged events), not a cleverer choice among its own samples.

## Gaps (what no existing file answers)
- Oracle on E (reward error) among candidates: not in any report. The npz files (`B/out/*_a13/run*.npz`, `B/out/qbert_a15dev/run*.npz`)
  would allow it with a CPU sbatch job, but this task is read-only.
- Oracle over a pool that contains WE.
- Aseed (new-noise plain DIAMOND) mean LPIPS is saved in run*.npz but not printed in any report.
- Minor: B/eval_a15.py line 24 comment says SC3/BZ3 cost 11.44 calls; the code and report give 5.81 (COST sc3 = NS = 3 = len(REP)).
