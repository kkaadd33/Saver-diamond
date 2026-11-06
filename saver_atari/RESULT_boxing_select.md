# Repair by self-verified selection (PLAN.md A3) on Boxing: E1, E2, E3 PASS (26 Oct 2026). Boxing = development game.
Job 346156 (smoke 346155), out/boxing_v3/report_select.json, per-run data out/boxing_v3/run<p>.npz; same 1000 held-out
windows and noise as out/boxing (arm A LPIPS identical per run, max diff 0.0). Cluster bootstrap 10000 draws.
Rule SEL: flagged 30% windows (A's M1) -> roll out own checkpoints {1000, 980, 960} separately, keep lowest own M1 window score.
Cost: 1 + 0.3 x 2 = 1.6 denoiser calls/step (A's rollout is reused), vs 1.9 for the old SAVER repair (SNAP average).

| Test | Relative LPIPS [95% CI] | Pass |
|---|---|---|
| E1 SEL vs DIAMOND | -5.8% [-8.4, -3.1] | yes |
| E2 SEL vs old SAVER repair (SNAPSV, -3.1%) | -2.8% [-4.9, -0.6] | yes |
| E3 SEL vs random candidate, same compute | -3.5% [-5.5, -1.6] | yes |
Flagged windows only: SEL -11.2% [-16.0, -6.1]; old repair -6.0%; oracle best-of-3 -30.5% (upper bound).
Secondary: rank-normalised M1 -4.8% [-7.6, -1.8]; medoid -2.3% [-4.6, -0.1] (worse than SEL).
Test-time scaling (all windows vs DIAMOND; K candidates in the fixed order 1000, 960, 980, 990, 970, 950, ...):
K=2 -3.7%, K=3 -5.8%, K=5 -6.1%, K=7 -7.1%, K=11 -7.9% [-10.6, -5.0]; random candidate stays near -2 to -3%; oracle -11% to -26%.
Caveat: the rule was chosen after looking at Boxing (oracle analysis of out/boxing_v2); confirm on Qbert/Krull with it frozen.

## Confirmatory re-test on fresh Boxing episodes (PLAN.md A4; job 346268, out/boxing_fresh, seed 20261101 + 1000 p)
Rule frozen as A3; 1000 new windows from 100 new episodes. E2 FAILS; E1 and E3 pass.
| Test | Relative LPIPS [95% CI] | Pass |
|---|---|---|
| E1 SEL vs DIAMOND | -4.3% [-7.4, -1.1] | yes |
| E2 SEL vs old SAVER repair | -0.9% [-3.5, +1.9] | NO |
| E3 SEL vs random candidate | -2.4% [-4.7, -0.2] | yes |
Flagged only: SEL -8.5% [-14.5, -2.2], old repair -6.9% [-11.8, -1.8]. Development gain (-5.8%, E2 -2.8%) shrank, as
expected after choosing the rule on that data. Scaling (vs DIAMOND): K=2 -4.9%, 3 -4.3%, 5 -6.1%, 7 -6.2%, 11 -7.2%.
Original SAVER tests replicate on the fresh data: D AUROC 0.803 [0.773, 0.834]; C1 -3.5% [-6.0, -1.0]; C2 -2.4%
[-4.2, -0.7]; C3 vs 6 steps -4.6% [-7.5, -1.7]; seedvar 0.749, snapdis 0.785; D2 +0.054 [+0.025, +0.084];
D3 +0.018 [-0.021, +0.052]; all pass.
Verdict: selection is at least as good as averaging at lower cost (1.6 vs 1.9 calls), but it is NOT shown to be better.
