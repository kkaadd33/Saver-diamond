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
