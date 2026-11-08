# SAVER on the reproduced DIAMOND Boxing models: ALL 3 PRE-REGISTERED TESTS PASS (25 Oct 2026)
Plan: saver_atari/PLAN.md (+ A1: primary repair = run's own checkpoints 960/980/1000, chosen after a 100-window smoke
test, disclosed). Job 341767; data: 5 reproduced runs x 200 held-out windows (20 new episodes per run, seed 20261026+1000p),
4 real context frames -> 15 predicted frames; report saver_atari/out/boxing/report.json; per-run data out/boxing/run<p>.npz.

| Arm | Mean LPIPS (lower = better) |
|---|---|
| A: reproduced DIAMOND | 0.02606 |
| Random 30% repair, same compute (RNDS) | 0.02587 |
| SAVER: free check -> repair flagged 30% with own checkpoints (SNAPSV) | 0.02525 |
| Repair every window with own checkpoints (SNAPALL) | 0.02543 |

- D  detection AUROC 0.816 [0.786, 0.844] > 0.5: PASS
- C1 SAVER vs DIAMOND: -3.1% LPIPS [-5.6, -0.5]: PASS
- C2 SAVER vs random repair at equal compute: -2.4% [-4.3, -0.5]: PASS
- Repairing everything: -2.4% [-5.9, +1.2] (n.s.), so the check's selection beats repairing all windows.
Secondary: repair with 3 OTHER runs' models hurts (+17.8% for flagged windows, +118% for all windows): each run's
model is specialised to its own agent's play. M2 anchoring has no effect on Boxing (+0.2% [-1.4, +1.9]).
Cost: 1 + 0.3 x 3 = 1.9 denoiser calls per step vs 1.

## Fairer baselines (PLAN.md A2; job 341802, out/boxing_v2; same windows as above: arm A identical per run)
| Arm | Mean LPIPS | Cost (calls/step) |
|---|---|---|
| DIAMOND, 3 Euler steps (A) | 0.02606 | 1 |
| DIAMOND, 6 Euler steps everywhere (A6) | 0.02633 | 2.0 |
| SAVER (SNAPSV) | 0.02525 | 1.9 |
- C3 SAVER vs 6-step DIAMOND (same or more compute): -4.1% [-6.9, -1.2]: PASS. More steps alone does not help (+1.1% [-1.0, +3.1]).
- Detection AUROC: free check M1 0.816 [0.786, 0.844] (0 extra calls); inter-seed variance 0.731 [0.695, 0.765]
  (1 extra rollout); checkpoint disagreement 0.813 [0.785, 0.841] (2 extra rollouts).
- D2 M1 - seedvar: +0.085 [+0.054, +0.118]: PASS (M1 better). D3 M1 - snapdis: +0.003 [-0.031, +0.036]: PASS (equal, at 0 cost).

## Correction 8 Nov 2026 (MASTER_PLAN S9, AB 5.5)
"The check's selection beats repairing all windows" is not shown. Repair-all was -2.4% [-5.9, +1.2] vs DIAMOND and the
flagged repair -3.1% [-5.6, -0.5]; no test compared the two directly, and the intervals overlap. Read it as: flagged repair
passed against DIAMOND, repair-all did not; which of the two is better is open (on Krull repair-all was better, -5.6% vs -2.4%).

## C1 recomputed 8 Nov 2026
Hierarchical bootstrap of C1 (SNAPSV vs DIAMOND, LPIPS), job 379685, saver_atari/c1_hboot.py (commit b01f407), 4000 draws, resample runs then episodes; report-only. The same rows reproduce the written value. Boxing: -3.1%, cluster [-5.6, -0.4], **hierarchical [-6.2, +0.6]: includes 0, so C1 on Boxing is not shown at the run level.** Per run -3.3, -0.9, -5.7, -6.1, +0.7%.
