# Weight soup and SAVER-on-soup (PLAN.md A6, A7) on Boxing: soup CONFIRMED; SAVER-on-soup beats old SAVER (27 Oct 2026)
DEV out/boxing_v5 (job 346611; same 1000 windows as boxing_v3, arm A identical). Confirmation out/boxing_fresh2b
(same job; seed 20261201 + 1000 p, 300 new episodes, 3000 windows; arm A identical to boxing_fresh2). Hierarchical
bootstrap (runs, then episodes), 4000 draws. Reports: report_a6.json, report_a7.json, a6_config.json, a7_config.json.
WE = one denoiser whose weights are the recency-weighted mean (w ~ 0.8^(age/5 epochs)) of the run's own checkpoints
950..1000. No retraining; 1.0 denoiser call per step (same as DIAMOND).

| Arm (fresh, 3000 windows) | vs DIAMOND [95% CI] | per run | calls/step |
|---|---|---|---|
| WE soup everywhere (A6, Holm pass) | -5.58% [-9.49, -1.59] | -3.6 -2.5 -10.3 -6.4 -3.3 | 1.0 |
| SAVER on WE, pool {WE, 1000, 960} (A7) | -7.20% [-11.56, -2.51] | -6.5 -1.0 -11.9 -10.4 -8.3 | 1.6 |
| old SAVER SEL30 (base epoch 1000) | -4.23% | | 1.6 |
| old SAVER SNAP30 | -3.26% | | 1.9 |
- A7 primary H7, SAVER-on-WE vs WE alone: -1.72% [-4.54, +0.76], p 0.081 -> FAILS (the check+select gain on top of
  the soup is not shown). Secondary: SAVER-on-WE vs old SAVER SEL30 -3.10% [-5.67, -0.08] (passes).
- WE soup vs old SAVER SNAP30: -2.39% [-5.68, +1.99] (n.s.) at half the compute; vs SEL30 -1.41% (n.s.).
- Detection on the soup base still works: AUROC of WE's own M1 0.771 (DEV 0.781).
- Did not advance on DEV (A6): soup as repair source only, autoguidance, per-frame greedy, patch-level M1.
Reading: averaging the run's own late checkpoints removes SGD-iterate noise that DIAMOND (no EMA) keeps; it is the
largest single gain found so far and costs nothing. Whether SAVER's check+select adds significantly on top of it needs
more data: Qbert/Krull evaluations now run A6/A7 automatically with the Boxing-frozen configs.

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.2)
"Holm pass" for the soup (WEALL) is against DIAMOND (arm A). PLAN.md A6 named the confirmation test as each advanced idea vs SEL-by-M1 at 30% (primary) and vs SNAP at 30%, Holm across advanced ideas; the report code used A as the soup's comparator. Against the registered primary: Boxing fresh soup vs SEL30 -1.41%, not significant, so the soup's A6 confirmation is **not shown** on Boxing.
"Soup CONFIRMED" in the title means only "beats DIAMOND". Soup vs SNAP30 -2.39% [-5.68, +1.99], also not shown.
