# SAVER on reproduced DIAMOND: Krull (eval 30 Oct 2026, written up 8 Nov 2026; confirmatory, configs frozen on Boxing)

Written 8 Nov from the reports, which have existed since 30 Oct 03:24 (this file was missing; MASTER_PLAN S9). Numbers from
these reports went to Prof. Shen before this file existed.

Run record: auto-eval fired in job 343870 (the job that finished Krull run 4; `out/krull.claimed` 30 Oct 02:53), eval_saver.py
run+analyze --game Krull, 5 reproduced runs x 200 windows = 1000 windows (100 episode clusters), seed 20261026 + 1000 x run.
Configs frozen before any Krull eval: boxing_v4/judge_config.json, boxing_v5/a6_config.json, boxing_v5/a7_config.json.
Reports: backup tree `saver_atari/out/krull/report.json`, `report_select.json`, `report_judge.json`, `report_a6.json`, `report_a7.json`.
Log: backup tree `logs/dmd_krull_s4_343870.out`.

Scale: LPIPS (AlexNet) of 15-step imagined rollouts to the true frames, 0 = identical, lower is better. Change = relative to
arm A (DIAMOND, final checkpoint), cluster bootstrap 95% interval. Calls = denoiser calls per step vs DIAMOND (1.0).
DIAMOND (arm A) mean LPIPS 0.01730 (Qbert 0.00512).

| Arm | Mean LPIPS | vs DIAMOND [95% CI] | Calls |
|---|---|---|---|
| Old SAVER, average repair (SNAPSV, primary C1) | 0.01689 | -2.4% [-3.2, -1.6] | 1.9 |
| Old SAVER, best-of-3 (SEL30, A3 E1) | 0.01719 | -0.6% [-1.5, +0.3] | 1.6 |
| Soup everywhere (WEALL, A6) | - | -4.5% [-6.4, -2.6], Holm pass; per run -1.6, -6.2, -6.3, -4.7, -3.8 | 1.0 |
| SAVER on soup (A7 pool P2) | - | -2.9% [-4.7, -1.0] | 1.6 |
| Average repair on every window (SNAPALL) | 0.01633 | -5.6% [-7.0, -4.4] | not in report |

## Pre-registered tests
- **D (check finds bad windows): FAIL.** M1 AUROC on worst-LPIPS windows 0.536 [0.494, 0.576] (Qbert 0.76, Boxing 0.82).
- **D2, D3 (M1 vs detection baselines): FAIL.** M1 is below inter-seed variance (0.613) by -0.078 [-0.123, -0.033] and below
  snapshot disagreement (0.654) by -0.118 [-0.157, -0.081].
- C1 SNAPSV vs DIAMOND PASS (-2.4%); C2 SNAPSV vs random flags PASS, barely (-0.7% [-1.4, -0.01]); C3 SNAPSV vs DIAMOND 6 steps
  PASS (-2.5% [-3.7, -1.4]).
- A3 selection: E1 -0.6% [-1.5, +0.3], E2 +1.8% [+1.0, +2.7] (worse than average repair), E3 -0.5% [-1.7, +0.4]. All FAIL.
- A5 judge picker (I2): killed by its frozen rules (rank and gain checks false). J1 -0.4% [-1.4, +0.6], J2 +1.4% [+0.4, +2.4].
  I5 (H5, wider budget vs SNAP30) +1.5% [+0.5, +2.7], FAIL.
- A6 soup: WEALL vs DIAMOND -4.5%, Holm pass; vs old average repair (SNAP30) -2.2% [-3.8, -0.7].
- **A7 H7 (SAVER on soup beats soup alone): FAIL**, +1.6% [+0.8, +2.9] (worse in all 5 runs). Third game to fail H7 (Qbert -0.2%
  n.s., Boxing -1.7% n.s.).

## Reading
- Repair helps a little on Krull, but the check is blind here. Repairing every window (-5.6%) beats repairing the flagged 30%
  (-2.4%), and random flags almost match M1's flags. The C passes come from the repair, not from the check.
- The soup at 1.0x compute is the best cheap arm again, as on Qbert and Boxing.
- Why M1 is blind on Krull is still open (RESULT_a14_krull.md: M1 barely tracks frame or reward error there; RESULT_a9.md:
  motion-normalised M1 did not fix it).

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.2, same day)
"Holm pass" for the soup (WEALL) is against DIAMOND (arm A). PLAN.md A6 named the confirmation test as each advanced idea vs SEL-by-M1 at 30% (primary) and vs SNAP at 30%, Holm across advanced ideas; the report code used A as the soup's comparator. Against the registered primary: Krull soup vs SEL30 -3.9% [-6.0, -2.2] (report_a7.json WEALL_vs_SEL30, one-sided p 0.000), so on Krull the
registered primary does hold; "Holm pass" in the table above was computed against DIAMOND, not against SEL30.

## C1 recomputed 8 Nov 2026
Hierarchical bootstrap of C1 (SNAPSV vs DIAMOND, LPIPS), job 379685, saver_atari/c1_hboot.py (commit b01f407), 4000 draws, resample runs then episodes; report-only. The same rows reproduce the written value. Krull: -2.4%, cluster [-3.2, -1.6], **hierarchical [-3.7, -1.1]: still below 0.** Per run -1.0, -2.1, -3.9, -3.4, -1.4%, all negative.
