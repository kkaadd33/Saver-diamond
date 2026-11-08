# SAVER on reproduced DIAMOND: Qbert (28 Oct 2026, confirmatory, configs frozen on Boxing)

Job 349566 (long, gpu-20), eval_saver.py run+analyze --game Qbert, 5 reproduced runs x 200 windows = 1000 windows
(100 episode clusters), seed 20261026+1000*run. Configs frozen before any Qbert eval: boxing_v4/judge_config.json,
boxing_v5/a6_config.json, boxing_v5/a7_config.json. Metric: LPIPS of 15-step imagined rollouts; relative change vs
arm A (= DIAMOND, final checkpoint); cluster bootstrap 95% CI. Reports: out/qbert/report*.json.

| Arm | vs DIAMOND [95% CI] | per run | calls/step |
|---|---|---|---|
| Old SAVER, average repair (SNAPSV, primary C1) | -22.2% [-34.5, -9.0] | | 1.9 |
| Old SAVER, best-of-3 (SEL30, A3 E1) | -18.2% [-31.1, -4.8] | | 1.6 |
| Soup everywhere (WEALL, A6) | -25.2% [-42.0, -6.7], Holm pass | -20, -2, -21, -8, -47 | 1.0 |
| SAVER on soup (A7 pool P2) | -25.4% [-50.1, +2.0] | -16, +8, -19, +3, -61 | 1.6 |

- Check (M1) finds bad windows: AUROC 0.76 [0.73, 0.79]. C1, C2 (beats random flagging, -16.4%), C3, D2, D3 pass.
- H7 (SAVER on soup vs soup alone): -0.2% [-19.6, +13.3], p 0.57 -> FAIL (second game; Boxing -1.7%, p 0.08).
- Soup vs old average repair (SNAP30): -3.9% n.s.; soup vs SEL30: -8.6% n.s.
- Caveat: run 4's final checkpoint is unusually poor (A LPIPS 0.0090 vs ~0.0040 in runs 0-3), so run 4 carries much of
  every gain. The soup still beats DIAMOND in all 5 runs.

## Added 8 Nov 2026 (MASTER_PLAN S9, AB 5.4): tests from the same job 349566 not shown above
From backup tree `saver_atari/out/qbert/report_select.json` and `report_judge.json` (LPIPS change vs the named arm, 95% CI).
- A3 selection: E1 SEL30 vs DIAMOND pass (above); **E2 SEL30 vs old average repair +5.2% [-7.0, +20.0], FAIL**;
  E3 SEL30 vs random selection -8.7% [-18.7, -0.2], pass.
- A5 judge picker (I2): killed by its frozen rules (rank and gain checks false). J1 judge vs M1 selection +1.0% [-4.5, +6.0],
  J2 judge vs old average repair +6.2% [-11.1, +30.4]; Holm: both FAIL.
- A5 wider budget (I5): H5 SEL45 vs old average repair +5.5% [-8.7, +25.4], FAIL.
- **C1 with a stricter bootstrap: [-44.9, +6.1]**, which includes 0 (the written interval above is [-34.5, -9.0]). Source: review
  AB 5.4, quoted in docs/plan_20261106/MASTER_PLAN.md Section 2; that review's job record is not in this project, so treat the
  stricter interval as unverified until recomputed. Either way C1 on Qbert rests mostly on run 4 (caveat above).

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.2)
"Holm pass" for the soup (WEALL) is against DIAMOND (arm A). PLAN.md A6 named the confirmation test as each advanced idea vs SEL-by-M1 at 30% (primary) and vs SNAP at 30%, Holm across advanced ideas; the report code used A as the soup's comparator. Against the registered primary: Qbert soup vs SEL30 -8.6%, not significant (table above), so the soup's A6 primary is **not shown** on Qbert. The
"Holm pass" in the table means only "beats DIAMOND".

## C1 recomputed 8 Nov 2026 (replaces "unverified" above)
Hierarchical bootstrap of C1 (SNAPSV vs DIAMOND, LPIPS), job 379685, saver_atari/c1_hboot.py (commit b01f407), 4000 draws, resample runs then episodes; report-only. The same rows reproduce the written value. Qbert: -22.2%, written cluster interval [-34.6, -8.7], **hierarchical [-45.2, +6.6]: includes 0, so C1 on Qbert is not shown at the run level.** Per run -13.4, -8.7, -19.4, +17.4, -53.0%: run 3 is worse, run 4 carries the mean.
