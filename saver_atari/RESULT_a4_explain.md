# RESULT A4 explain: checks E1-E4 after the one Qbert read (exploratory, report-only, no claim)

Script saver_atari/explain_a4.py sha256 284021d21a734fa44d930d1261128d8c1e1c8d174d4afccac4949b0db4bf27ff, job 463459, commit f86d954922e1f73b5e76e9a7369c51f0b9d9751c; welch() imported unchanged from saver_atari/gate_a4.py (sha256 1e666c80262b36122c7e49f90024a2654dc661f30d2ad12ddcf882c04830fa97).
Rules: docs/plan_20261127/DECISION_TREE.md section 2 (E1-E4, frozen 27 Nov); saver_atari/PLAN_AGENT.md A4.21.2 (E1), A4.21.4 (E3 wording).
Inputs, sha256 first 16 hex: saver_atari/RESULT_a4.md 14170bdf186a660e, RESULT_qbert.md 4956fff43df5bc4f, docs/a4_started_set.txt 33fd2bd042639eb9, saver_atari/RESULT_a15.md e736e3010f5e9dc9, saver_atari/RESULT_a16.md 465b453e5a9a9b6c, saver_atari/RESULT_a16k.md 9a526b6dfab820cb, saver_atari/RESULT_a14_krull.md 19dfbd1421329841.
No file under logs/, wandb/ or runs/ is read: A4 scores are the per-run values printed in saver_atari/RESULT_a4.md (read job 462986, to 0.1 points).
Scale: Qbert game score points (final_return_mean, 100 test episodes per run); % are of the reproduced DIAMOND mean 4367.7 (5 runs), as in RESULT_a4.md.
Every line below is exploratory, report-only, no claim. The pre-registered verdicts are those of RESULT_a4.md: G5 not shown, G6 not shown.

## E1. Does lower imagination error buy score at all? (A4.21.2)
- E1, Averaged (labels 30-39) minus reproduced DIAMOND 3 steps (10 vs 5), 1.0x vs 1.0x denoiser calls: +1660.2 (+38.0%), Welch 95% [+607.9 (+13.9%), +2712.6 (+62.1%)], df 11.2, two-sided p 0.0052 (exploratory, report-only, no claim)
- E1 sensitivity: exact permutation two-sided p 0.0300 (all 3003 relabelings of the 15 runs; |difference of means| >= observed; assumes the runs exchangeable under no difference, while the SDs differ, 1419.0 vs 376.3) (exploratory, report-only, no claim)
- E1 context (decision tree E1): offline imagined-return error E of the averaged model vs plain DIAMOND on Qbert -24.0% [-36.9, -10.2] (saver_atari/RESULT_a15.md l44, DEV block, lower is better) (exploratory, report-only, no claim)
- E1 caveat: the 5 reproduced runs were read 28 Oct (RESULT_qbert.md), before and apart from the A4 arms, which were interleaved only with each other (PLAN_AGENT.md A4.3); dates, nodes and resume counts are not matched. Not a gate; no multiplicity correction (exploratory, report-only, no claim)
- E1 inputs: Averaged 30 7040.2, 31 7834.8, 32 6079.2, 33 7872.5, 34 6647.0, 35 4413.5, 36 5569.0, 37 4124.0, 38 4191.8, 39 6507.5 (saver_atari/RESULT_a4.md l37-l46); reproduced 4538.5, 4935.0, 4271.5, 4038.5, 4055.0 (RESULT_qbert.md l9) (exploratory, report-only, no claim)

## E2. Is the gain from choosing steps or from removing data?
Decision tree: "G6 (dG skip minus random skip) read beside G5; if both skip arms sit together, data removal offsets the cleaning."

| line | comparison (denoiser calls) | runs | difference | Welch 95% | df | one-sided p | read | status |
|---|---|---|---|---|---|---|---|---|
| G5 | dG mask minus Averaged (2.0x vs 1.0x) | 10 vs 10 | +322.3 (+7.4%) | [-2215.1 (-50.7%), +2859.7 (+65.5%)] | 12.0 | 0.3934 | not shown (gate, saver_atari/RESULT_a4.md l14) | restated; E2 reading exploratory, report-only, no claim |
| G6 | dG mask minus Random mask (2.0x vs 1.0x) | 10 vs 7 | +1593.2 (+36.5%) | [-910.3 (-20.8%), +4096.8 (+93.8%)] | 11.1 | 0.0945 | not shown (gate, saver_atari/RESULT_a4.md l15) | restated; E2 reading exploratory, report-only, no claim |
| report-only | Random mask minus Averaged (1.0x vs 1.0x) | 7 vs 10 | -1270.9 (-29.1%) | [-2515.6 (-57.6%), -26.3 (-0.6%)] | 15.0 | n/a | interval below 0, report-only (A4.2, saver_atari/RESULT_a4.md l19) | exploratory, report-only, no claim |

- E2 check: G5, G6 and the report-only line recomputed with welch() from the per-run table repeat RESULT_a4.md within 0.0 points (scores printed to 0.1) (exploratory, report-only, no claim)
- E2 reading: dG skip minus random skip +1593.2 (+36.5%) (interval includes 0); dG skip minus Averaged +322.3 (+7.4%) (interval includes 0); random skip minus Averaged -1270.9 (-29.1%) (interval below 0, report-only, no multiplicity correction). Whether both skip arms sit together, the decision-tree case for "data removal offsets the cleaning", is neither shown nor excluded: the G6 interval includes 0, and no equivalence margin was pre-registered (A4.11.4) (exploratory, report-only, no claim)

## E3. How large could a hidden effect be? (A4.21.4 wording; % of the reproduced DIAMOND mean 4367.7)
- G5, dG mask minus Averaged: "gains larger than 65.5% are unlikely at 95%; smaller gains are not excluded" (upper end of the Welch 95% interval, +2859.7 points; saver_atari/RESULT_a4.md l14) (exploratory, report-only, no claim)
- G6, dG mask minus Random mask: "gains larger than 93.8% are unlikely at 95%; smaller gains are not excluded" (upper end of the Welch 95% interval, +4096.8 points; saver_atari/RESULT_a4.md l15) (exploratory, report-only, no claim)
- A gate that is not shown is never read as a small effect (A4.11.4) (exploratory, report-only, no claim)

## E4. Does the offline effect track reward frequency? (descriptive only, 3 games)
Offline unit: per-step critic-target error |G_k - T_k| (sign-clipped reward points), change of the frozen A16 pick (dG, mask top 31%, card 5) vs WE, hierarchical bootstrap 95%, negative = less error. Event share: steps with a reward event, base A (A13; A10 in brackets).

| game | offline dG skip change vs WE, 95% | source | steps with a reward event, A13 (A10) | source | status |
|---|---|---|---|---|---|
| Qbert | -50.9% [-66.3, -37.2] (fresh block, H16a) | saver_atari/RESULT_a16.md l40 | 9.6% (9.1%) | saver_atari/RESULT_a14_krull.md l9 | exploratory, report-only, no claim |
| Krull | -28.5% [-36.9, -20.6] (K2 block, decides; K1 -25.0% [-29.6, -20.6]) | saver_atari/RESULT_a16k.md l14 | 48.5% (47.9%) | saver_atari/RESULT_a14_krull.md l9 | exploratory, report-only, no claim |
| Boxing | -25.3% [-54.6, -11.5] (fresh block) | saver_atari/RESULT_a16.md l46 | 17.6% (n/a) | saver_atari/RESULT_a14_krull.md l9 | exploratory, report-only, no claim |

- E4 reading: by reward-event share (A13) Qbert 9.6% -> -50.9%; Boxing 17.6% -> -25.3%; Krull 48.5% -> -28.5%. The offline reduction does not fall monotonically as event share rises. The two columns come from different data blocks (dG: A16/A16k fresh blocks; event share: A13); 3 games, no trend claimed (exploratory, report-only, no claim)
