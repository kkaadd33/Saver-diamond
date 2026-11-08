# Devil's advocate: did the ideas fail, or was the measurement wrong? (8 Nov 2026, read-only)

W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
No logs/dmd_qbertsaver_* or wandb opened. No python run. Numbers checked in the files named.

## Split: real failure vs bad measurement

### 1. The bar moved (measurement/framing). Against the registered claim, the check-guided repair works offline.
- Registered claim: SAVER beats DIAMOND (G1, mean 4367.7) and random flags (G3) at equal compute (W/PLAN_AGENT.md lines 43, 112;
  WE enters only as G4, an estimate).
- Since A7 the offline screen kills against WE, the chief's own A6 win. "None worked" counts beating DIAMOND as failure.
- Wins vs registered comparators, checked:
  - A15 Qbert DEV E: FL10 vs A -16.8% [-30.4, -2.5], per run -29.0, -6.3, -5.0, +0.6, -34.1%; FL10 vs RND10 -15.3% [-28.1, -3.0],
    per run -25.1, -7.3, -2.7, -5.0, -30.9% (all 5 runs) (B/out/qbert_a15dev/report_a15.json, W/RESULT_a15.md).
  - A13 Boxing E FL10 vs A -8.3% [-14.1, -3.6]; vs RND10 -5.1% [-10.4, -1.1] (W/RESULT_a13_offline.md).
  - WE vs A in 3/3 games (W/RESULT_boxing_soup.md -5.58% [-9.49, -1.59]; A15 Qbert E -24.0% [-36.9, -10.2], all 5 runs).
- So the A13/A15 check-vs-random gain on Qbert is NOT only run 4 (A15: all 5 runs). That corrects the "run 4 carries it" story for A15.
- Does not explain: why ideas built to beat WE lost to WE.

### 2. Real failure (true negatives): every "repair on top of / instead of WE" idea loses, in every run.
- A15 E vs WE per run: SC3 +60.6, +21.6, +7.8, +30.9, +59.6%; HWE +42.3, +9.0, +6.5, +11.1, +5.9% (B/out/qbert_a15dev/report_a15.json).
  Not power, not run 4: the sign is the same in 5/5 runs.
- H7 SAVER-on-WE: Boxing -1.72% [-4.54, +0.76] p 0.081 but Krull +1.64% worse (W/RESULT_boxing_soup.md line 14; MASTER_PLAN S1).
- A13 E WE_FL10 vs WE +1.5 / +5.1 / +0.8% (W/RESULT_a13_offline.md).
- Mechanism: candidates share bias; WE removes 5-25% of reducible E; within-window picker Spearman 0.10-0.22 (error/notes.md).
- Predictable from A3 data (fresh-noise corr 0.93, best-of-2-noise oracle -6.6%, W/PLAN.md line 70).

### 3. Underpowered screens: rescue little.
- Borderline "fails" with favourable point values: H5 -2.10% [-5.46, +0.99] p 0.094 (W/RESULT_boxing_judge.md line 14);
  H7 Boxing -1.72% p 0.081; H11a Qbert -1.6% [-3.2, +2.2] p 0.146 (W/RESULT_a11.md line 17).
- The same screen also fails WE vs its registered primary SEL30: Boxing -1.41% n.s., Qbert -8.6% n.s.
  (W/RESULT_boxing_soup.md line 24, W/RESULT_qbert.md line 33). The screen cannot see a WE-sized gain over SEL30.
- A15 bar: upper bound <= -1.0% vs WE (W/PLAN.md line 283) with Qbert interval widths ~25-28 points: passes only gains of ~13%+.
- BUT: each Boxing borderline flipped sign in another game (H5 Qbert +5.5%, Krull +1.5%; H7 Krull +1.64%; H11a Krull +0.7%).
  So power explains the labels, not the outcomes. Honest verdict: real failure for these, mislabelled as "failed" vs "not shown".

### 4. Unit/proxy never validated against agent score.
- Proxy drift LPIPS -> E -> lambda-return E; PLAN.md lines 225, 241, 293: "A lower E is not a better agent."
- Offline tests use final checkpoints only (W/RESULT_a15.md limit 4); the agent runs a model in training.
- Only agent data point: SAVER label 0 6046.0 vs DIAMOND mean 4367.7 (W/PLAN_AGENT.md lines 39, 43); one seed, not evidence.
- Means offline kills and offline WE wins are both unverified for the deciding test.

## Ranking
1. Bar moved (explains the perception "nothing works").
2. Real negatives vs WE (explains the actual losses; the ideas were the wrong shape).
3. Power/labels (explains the wording, few outcomes).
4. Unvalidated proxy (explains why neither offline wins nor losses settle anything).

## Cheap tests
1. One table, from existing report JSONs: each idea vs A, vs random, vs WE. Count passes per comparator (grep only, 15 min).
2. Count sign of per-run effects vs WE for every WE-bar kill (already 5/5 for A15); if >=4/5 same sign everywhere, the failure is real.
3. For borderline kills, write the MDE (1.4 x CI width / 2 x 2.8/1.96) next to each; if MDE > plausible effect, relabel "not shown".
4. Before labels 0-9 / 30-34 read out, write predicted ranking A < FL10 < WE (agent score) from offline E; check at readout.
