# RESULT: Idea P smoke (inference-time planning with the check), A4.19, exploratory. Verdict: KILL by A4.19.4 (both rules)
Read once on 1 Dec 2026 (job 450552, saver_atari/read_ideap_smoke.py sha256 7641faa9...), smoke run 29-30 Nov (log logs/dmd_ideap_s0_438699.out,
outputs saver_atari/out/ideap_smoke/, 5 reproduced DIAMOND Qbert agents x 4 env seeds per arm, paired). Ran while every A4 score was blinded.
| Arm | Qbert game score, mean of 20 episodes | vs N (points, % of N) | paired 95% (cluster bootstrap) | s/episode | projected 100 ep/agent |
|---|---|---|---|---|---|
| N no plan | 4312.5 | - | - | 1 | 0.1 GPU-h |
| P plan (6 rollouts) | 2182.5 | -2130.0 (-49.4%) | [-3231, -1049] | 135 | 18.7 GPU-h |
| PD plan + dG drop | 2546.2 | -1766.3 (-41.0%) | [-3036, -526] | 264 | 36.7 GPU-h |
| T matched twin | 2937.5 | -1375.0 (-31.9%) | [-2720, -119] | 183 | 25.4 GPU-h |
| R random drop | 1273.8 | -3038.7 (-70.5%) | [-3778, -2082] | 109 | 15.1 GPU-h |
Exploratory contrasts: PD-T -391 [-2179, +1020]; PD-R +1273 [-176, +2614]; PD-P +364 [-1029, +1618].
Rule (a) P-N < -10% of N: yes. Rule (b) any arm > 12 GPU-h: yes. Idea P is killed; branch D of DECISION_TREE.md is closed.
Reading: one-step look-ahead on imagined returns picks actions the agent's own policy would not, and the imagined returns it maximises are
unreliable (optimiser's curse, as the ceiling card warned). The check ranks plans slightly better than random dropping, not enough to help.
