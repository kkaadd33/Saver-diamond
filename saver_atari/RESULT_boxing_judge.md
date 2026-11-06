# A5 judge picker (I2) on Boxing DEV: KILLED by the pre-agreed criteria (27 Oct 2026)
Job 346547 (smoke then DEV), out/boxing_v4 (same windows as boxing_v3: arm A identical per run, max diff 0.0),
report out/boxing_v4/report_judge.json, frozen config out/boxing_v4/judge_config.json (judge 970, sigma 0.6).
- Within-window Spearman(score, LPIPS) on flagged windows, K=3: own M1 0.117; best judge 0.188 (970, s 0.6); all 9
  configs 0.04-0.19 -> below the 0.25 bar (kill_rho_ok false).
- SELJ vs A: in-sample best -6.60%; leave-one-run-out -5.99%, vs SEL-by-M1 -5.78% -> not 1.5 points better (kill_gain_ok false).
- Own model as judge (1000) is worst (-2.2 to -3.7%); held-out judges 970/990 at s 0.6-1.0 are -5.7 to -6.6%.
- Descriptive (hierarchical bootstrap): SELJ vs SEL-M1 -0.87% [-4.78, +2.73]; vs SNAP -3.61% [-6.77, -0.42].
Verdict: a held-out checkpoint's denoising likelihood is a slightly better picker than M1, not enough to matter, at
2.5 vs 1.6 calls/step. Reported as a negative result. The fresh block (out/boxing_fresh2) still runs for I5.

## Confirmation block out/boxing_fresh2 (PLAN.md A5; job 346547; seed 20261201 + 1000 p, 300 new episodes, 3000 windows)
Hierarchical bootstrap (runs, then episodes), 4000 draws; per-run effects in report_judge.json.
- I5 H5 SEL-M1 at 45% vs SNAP at 30% (1.9 vs 1.9 calls): -2.10% [-5.46, +0.99], p 0.094 -> FAILS.
- Controls: RND45 vs SNAP30 +1.95% [+0.21, +4.73] (random pick is worse); SWAP45 vs A -2.07% [-5.54, +2.26];
  SEL45 vs SWAP45 -3.29% [-7.95, -0.77] (the M1 picker does beat a plain checkpoint swap); SEL45 vs SEL30 -1.11%
  [-2.06, -0.06] (more budget helps a little). SEL30 vs A -4.23% [-7.83, -0.37]; SNAP30 vs A -3.26% [-5.99, -0.60].
- I2 (already killed on DEV) also fails here: J1 vs SEL-M1 -0.77% [-2.62, +2.68]; J2 vs SNAP -1.76% [-3.85, +0.95].
- SEL scaling vs A: K=2 -3.8%, 3 -4.2%, 5 -5.5%, 7 -5.6%, 11 -6.4%.
- Original SAVER tests replicate a third time: D AUROC 0.793, C1 -3.26%, all six pass.
