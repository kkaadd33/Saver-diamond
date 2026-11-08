# A14: why the check is weak on Krull, 7 Nov 2026 (MASTER_PLAN S25). Exploratory, not pre-registered, read by no gate.

Run record: job 377756, cn-14, 16:53-16:57. Code saver_atari/a14_krull.py and job_a14.sh in the backup tree; output out/a14_krull.json (means over runs, 95% hierarchical bootstrap intervals, per-run values). Inputs: saved arrays of A10 fresh (Qbert, Krull) and A13 (Qbert, Krull, Boxing), base A. No new rollouts. Label: top 30% of imagined reward error per run, as in a10_posthoc.py.
Sanity: reproduces A10's Krull event coverage 0.569 and error share 0.832, and real-frame head error 0.205 (Krull) and 0.055 (Qbert).
Numbers below are point estimates on base A; intervals are in the json.

| Measure | Qbert A10 | Krull A10 | Qbert A13 | Krull A13 | Boxing A13 |
|---|---|---|---|---|---|
| Steps with a reward event | 9.1% | 47.9% | 9.6% | 48.5% | 17.6% |
| Share of reward error on event steps | 63.2% | 83.2% | 66.3% | 83.9% | 77.3% |
| Real-frame head error / imagined error | 0.26 | 0.20 | 0.21 | 0.22 | 0.00 |
| M1 AUROC, all windows | 0.760 | 0.567 | 0.763 | 0.567 | 0.724 |
| M1 AUROC, event windows | 0.757 | 0.584 | 0.788 | 0.570 | 0.736 |
| Spearman M1 vs frame error | 0.57 | 0.14 | 0.59 | 0.17 | 0.59 |
| Spearman M1 vs reward error | 0.49 | 0.16 | 0.46 | 0.17 | 0.39 |
| Spearman M1 vs imagined motion | 0.53 | 0.15 | n/a | n/a | n/a |
| h AUROC, event windows | 0.904 | 0.577 | 0.918 | 0.600 | 0.746 |

## Reading (exploratory)
- Dense events are real (48% of Krull steps vs 9% on Qbert) but do not explain it: M1 is just as weak inside event windows.
- A weak reward head does not explain it either: its real-frame error is a similar share of the imagined error in both games.
- The main finding: on Krull, M1 hardly relates to anything. Its rank correlation with frame error is 0.14 (Qbert 0.57), with reward error 0.16 (0.49) and with imagined motion 0.15 (0.53). The denoiser's step-to-step change does not follow the model's mistakes in Krull at all.
- This fits A13: on Krull, flagged repair was no better than random flags (LPIPS 0.0%, reward error -1.1%).
- Consequence for the plan: a SAVER gain on Krull is unlikely, which already put Krull last in the A3.6 second-game order. Why M1 is blind on Krull (frame content, denoiser noise level) is still open.
