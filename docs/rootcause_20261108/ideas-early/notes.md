# Root-cause notes, ideas A1-A8 (Boxing / Qbert / Krull, offline LPIPS), read-only reconstruction 8 Nov 2026

Sources read: saver_atari/PLAN.md (A1-A8 text), RESULT_boxing.md, RESULT_boxing_select.md, RESULT_boxing_judge.md,
RESULT_boxing_soup.md, RESULT_boxing_steps.md, RESULT_qbert.md, RESULT_krull.md, saver_atari/debate_repair_20261026.json
(workflow wf_18b99f99-66b), and backup tree saver_atari/out/{boxing, boxing_v2..v5, boxing_fresh, fresh2, fresh2b,
boxing_a8dev, qbert, krull}/report*.json + *_config.json. B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out.
Metric everywhere: LPIPS (AlexNet) of 15-frame imagined rollouts vs truth, 0 = identical; "x%" = relative change of mean
LPIPS vs the named arm, negative = better. Calls = denoiser calls per step (DIAMOND = 1.0).

## The five root causes in this slice (detail per idea below)
1. The check ranks WINDOWS, not CANDIDATES. M1 says "this window is hard" (across-window AUROC 0.82 Boxing, 0.76 Qbert)
   but barely says which of several rollouts of the SAME window is better: within-window Spearman(M1, LPIPS) 0.117-0.125,
   per frame 0.01-0.07 (debate_repair_20261026.json, I2 evidence, measured on DEV boxing_v3, 26 Oct). Every idea that
   needs a picker (A3 SEL, A4, A5 I2 judge, A5 I5, A6 GRD, A6 local-M1 picker, A7 SAVER-on-soup) inherits this ceiling.
   The debate's own simulation (I2 evidence): a picker needs Spearman ~0.29 for -8.4% vs A; M1 has 0.12.
2. The repair's gain is averaging / swapping away from a noisy iterate, which works without the check. DIAMOND has no EMA;
   checkpoint errors are independent SGD iterate noise (I1 evidence: rollout distance flat in epoch gap, 0.0055 at gap 5
   vs 0.0054 at gap 50). So averaging helps everywhere: SNAPALL (repair all windows) >= flagged repair on Qbert (-23.1% vs
   -22.2%, B/qbert/report.json) and Krull (-5.6% vs -2.4%, B/krull/report.json); the soup WE at 1.0 call beats DIAMOND in
   3/3 games; flags on top of the soup add nothing (A7 H7 fails 3/3). Random swap on A-flagged windows already gives most
   of SEL's gain (RNDSEL vs A -2.3%, B/boxing_v3/report_select.json; SWAP45 vs A -2.07%, RESULT_boxing_judge.md): regression
   to the mean on windows flagged by A's own score.
3. DEV-to-fresh shrinkage and low power. Every DEV-chosen gain shrank on fresh data: SEL vs SNAP -2.8% -> -0.9%
   (RESULT_boxing_select.md); A7 H7 -3.1% -> -1.7% (B/boxing_v5 and boxing_fresh2b report_a7.json). The debate verifier
   predicted the I5 null in writing ("A null is the most likely outcome", power ~25%), and it was run anyway.
4. Boxing-only development did not transfer. Configs frozen on Boxing: M1 is blind on Krull (D AUROC 0.536 [0.494, 0.576]);
   Qbert gains ride on run 4 (C1 per run -13.4, -8.7, -19.4, +17.4, -53.0%, RESULT_qbert.md); the A1 switch away from
   cross-run averaging (from a Boxing smoke test) was reversed on Qbert, where other-run averaging was best (SV -31.6%).
5. Advance bars and comparators. Some ideas could not clear their own bar given numbers already in hand (A8). The soup's
   "Holm pass" was against DIAMOND, not the registered SEL30 comparator (corrections of 8 Nov); on DEV the soup tied SEL30
   (-5.73% vs -5.78% vs A), i.e. it advanced on a lower bar than the gated ideas.

## Per idea

### A0. Original pre-registered repair: average of 3 OTHER runs' models (arms SV, ALL), 25 Oct
- Why: generic ensemble repair, carried over from the plan design.
- Beat: A (C1), random 30% (C2).
- Outcome: Boxing SV vs A +17.8% [+11.6, +25.3], ALL vs A +117.8% (B/boxing/report.json). Qbert SV vs A -31.6%
  [-46.2, -14.6], ALL -30.5% (B/qbert/report.json), better than own-checkpoint SNAPSV (-22.2%). Krull SV +4.2% n.s.,
  ALL +8.4% [+3.1, +16.3] (B/krull/report.json).
- Why: each run's model is specialised to its own agent's state distribution on Boxing; not on Qbert.
- Predictable before: yes for Boxing, from the smoke test (other-run LPIPS 0.052 vs own 0.022, PLAN.md A1) - which is why
  A1 changed the primary. Not for Qbert: no Qbert data existed; the A1 decision was a Boxing-only generalisation.

### A1. SAVER = M1 check -> repair flagged 30% with the per-step average of own checkpoints 960/980/1000 (SNAPSV), 25 Oct
- Why: smoke test showed own models >> other runs' models; frozen Heist SAVER repaired from own checkpoints (PLAN.md A1).
- Beat: A (C1), random 30% same repair RNDS (C2); D: AUROC of M1 > 0.5.
- Outcome: Boxing C1 -3.1% [-5.6, -0.5] cluster, hierarchical [-6.2, +0.6] includes 0 (per run -3.3, -0.9, -5.7, -6.1,
  +0.7); C2 -2.4% [-4.3, -0.5]; D 0.816 (RESULT_boxing.md). Qbert C1 -22.2%, hierarchical [-45.2, +6.6] (run 4 carries it;
  RESULT_qbert.md). Krull C1 -2.4% hierarchical [-3.7, -1.1] (all runs negative), but D FAIL 0.536 and C2 barely
  (-0.7% [-1.4, -0.01]) (RESULT_krull.md). Repair-all SNAPALL: Boxing -2.4% n.s., Qbert -23.1%, Krull -5.6%.
- Verdict: partial success. The repair helps on 3 games; the CHECK only matters on Boxing (C2) and Qbert (C2 -16.4%);
  on Krull repairing everything is better than repairing the flagged 30%.
- Why: averaging iterates removes SGD noise (cause 2); M1 finds hard windows on Boxing/Qbert but not Krull.
- Predictable before: the run-level fragility (5 runs, one dominant) was knowable from per-run A LPIPS (Qbert run 4 A
  0.0090 vs ~0.0040). Krull blindness: no Krull data before; nothing predicted it.

### A2. Fairer baselines: 6 Euler steps everywhere (A6, 2.0 calls); detection baselines seedvar, snapdis, 25 Oct
- Why: matched-compute baseline; Hansen & Wang predictors.
- Outcome: A6 vs A Boxing +1.1% [-1.0, +3.1]; C3 SNAPSV vs A6 -4.1% pass; D2 M1 - seedvar +0.085 pass; D3 +0.003 pass
  (RESULT_boxing.md). Qbert A6 vs A -0.8% n.s., C3/D2/D3 pass. Krull A6 +0.1% n.s.; D2 -0.078, D3 -0.118 FAIL (M1 worse
  than both baselines) (B/qbert, B/krull report.json).
- Verdict: worked as a control. Important by-product: more sampler steps do NOT help DIAMOND (data later ignored in A8).

### A3. SEL: on flagged windows roll out 1000, 980, 960 separately, keep lowest own-M1 window score (1.6 calls), 26 Oct
- Why (as written): single checkpoints make different errors (window-LPIPS corr A vs S960 0.72 vs 0.93 for fresh noise);
  oracle best-of-3 on flagged windows -30.5% ("inflated upper bound"); 3 brainstorm agents on boxing_v2.
- Beat: E1 A, E2 SNAPSV (old SAVER), E3 random candidate.
- Outcome DEV boxing_v3: E1 -5.8% [-8.4, -3.1], E2 -2.8% [-4.9, -0.6], E3 -3.5% (RESULT_boxing_select.md). Random candidate
  vs A already -2.3% (B/boxing_v3/report_select.json RNDSEL_vs_A). Oracle all windows -15.8%, SEL closes ~26% of the
  random-to-oracle gap (debate I2 evidence).
- Fresh (A4) and other games: Boxing fresh E2 -0.9% [-3.5, +1.9] FAIL; Qbert E2 +5.2% [-7.0, +20.0] FAIL; Krull E2 +1.8%
  [+1.0, +2.7] (worse), E1 -0.6% n.s. (RESULT_boxing_select.md, RESULT_qbert.md, RESULT_krull.md).
- Why failed: cause 1 (picker ~ random within a window) + cause 2 (gain vs A is mostly swapping away from the
  A-flagged iterate). Oracle gap was read as headroom, but it says nothing about whether M1 can rank candidates.
- Predictable before: partly. The motivating numbers came from the same DEV windows (rule chosen on DEV, disclosed).
  The 0.72 vs 0.93 correlation says candidates differ, which equally favours averaging. The decisive number (within-window
  rank correlation) was not computed before the rule was frozen; boxing_v2 lacked per-candidate z, so it could not be.
  Shrinkage on fresh data was the expected default after a DEV-selected rule.

### A4. Confirmatory Boxing re-test of A3 on fresh episodes, 26 Oct
- Process idea, worked as intended: caught that E2 does not replicate (-0.9% n.s.); C1, C2, C3, D2, D3 replicate
  (D 0.803, C1 -3.5%). Verdict "selection at least as good as averaging at lower cost, not shown better".

### A5-I2. Judge picker: held-out checkpoint's denoising residual scores candidates (2.5 calls), 27 Oct
- Why: debate wf_18b99f99-66b found the picker is the bottleneck (within-window Spearman own-M1 ~0.12); diffusion
  likelihood as a better verifier (Diffusion Classifier, DDPM-OOD).
- Beat (kill rules on DEV): Spearman >= 0.25 AND LORO gain >= 1.5 points over SEL-by-M1 (-5.8%).
- Outcome: best Spearman 0.188 (judge 970, sigma 0.6); LORO -5.99% vs SEL -5.78% -> KILLED (B/boxing_v4/judge_config.json).
  Fresh2: J1 vs SEL -0.77% [-2.62, +2.68], J2 vs SNAP -1.76% n.s. Qbert J1 +1.0%, Krull J1 -0.4%, killed both.
- Why: the judge is the same model family sharing the same blind spots; best of 9 configs only reached 0.19.
- Predictable before: largely. Debate evidence (same JSON) warned "the closest offline analogue, consensus/medoid, was
  worse (-2.3%), and every positive consensus weight hurt" and "The judge score itself is UNTESTED". Medoid -2.3%
  (B/boxing_v3/report_select.json MEDSV_vs_A) existed before A5. Own-model judge being worst also matches the
  self-bias warning in the proposal.

### A5-I5. Wider SEL budget: flag 45% (1.9 calls) vs SNAP at 30% (1.9), 27 Oct  [debate WINNER, 4/6 votes]
- Why: DEV budget sweep SEL 30% -5.8 -> 45% -6.9 vs A; SEL45 vs SNAP30 -3.9% [-6.5, -1.1] (debate JSON).
- Outcome fresh2 (3000 windows): H5 -2.10% [-5.46, +0.99], p 0.094 FAIL; Qbert +5.5% FAIL; Krull +1.5% [+0.5, +2.7] FAIL.
  SEL45 vs SEL30 -1.11% (budget helps a little); SEL45 vs SWAP45 -3.29% [-7.95, -0.77] (RESULT_boxing_judge.md, RESULT_krull.md).
- Why: 71% of the DEV gain was the SEL-vs-SNAP piece that had already failed on fresh data; the new part (45 vs 30)
  was -1.15% n.s. even on DEV.
- Predictable before: YES, explicitly. Debate verifier (debate_repair_20261026.json verdicts[0]): "Predicted fresh effect
  ... ≈ -1.75% vs SNAP ... one-sided power is about 25% ... A null is the most likely outcome"; hierarchical DEV CI
  already [-8.02, +0.67]; boxing_fresh "can never be confirmatory for I5". Observed -2.10%, n.s. Exactly as predicted.
  The majority vote overrode the verifier's quantitative refutation.

### A6-I1. Weight soup: one denoiser = mean of own checkpoint weights (W3, W11, WE recency-weighted), 27 Oct  [WORKED vs A]
- Why: DIAMOND has no EMA; checkpoint errors = stationary independent iterate noise (corr -0.09 ~ -1/(K-1), distance flat
  in epoch gap); SNAPALL beats its members by -3.35%; SWA / EDM2 post-hoc EMA / model soups. Proposer expected "about
  1 point over SNAP; the sure win is cost".
- Beat: everywhere soup must beat A by >= 2.0 points on DEV; soup-as-repair must beat SEL30 by 1.0 point.
- Outcome DEV boxing_v5: WEALL -5.73% [-9.96, -1.44] vs A (picked); W11ALL -4.3%, W3ALL -3.6%; WESV -5.23% (vs SEL30
  +0.6%, not advanced) (B/boxing_v5/report_a6.json). Fresh2b: WEALL -5.58% [-9.49, -1.59] vs A, per run -3.6 -2.5 -10.3
  -6.4 -3.3; vs SNAP30 -2.39% n.s.; vs SEL30 -1.41% n.s. Qbert WEALL -25.2% (all 5 runs better); Krull -4.5% [-6.4, -2.6],
  vs SEL30 -3.9% [-6.0, -2.2] (RESULT_boxing_soup.md, RESULT_qbert.md, RESULT_krull.md).
- Why it worked: it attacks the actual error source (iterate noise) everywhere at 1.0 call, needs no check and no picker.
- Caveat: vs the REGISTERED primary (SEL30) it is not shown on Boxing or Qbert; shown on Krull. On DEV it tied SEL30.
- Predictable before: YES. The mechanism and direction were in the debate evidence; SNAPALL (output averaging) already
  beat A on Qbert (-23.1%) and Krull (-5.6%, data 30 Oct after, but Boxing SNAPALL -2.4% and member-mean -3.35% before).
  It is also standard (no-EMA model + post-hoc averaging). It was ranked 3rd in the debate (6 points vs I5 16, I2 13).

### A6-I3. Autoguidance D = W11 + w (W11 - D_1000), on flagged windows (1.6 calls), 27 Oct
- Why: Karras et al. 2024 autoguidance, raw iterate as the "bad" model. Proposer "ranks it lowest and expects a null".
- Outcome DEV: AG05SV -4.95% vs A (vs SEL30 +0.9%), AG10SV -2.8%: not advanced. Fresh2b AG05SV -4.8%; Qbert -23.9%;
  Krull AG05SV +4.5%, AG10SV +7.2% (worse than DIAMOND) (report_a6.json per game).
- Why: the raw iterate is noisier, not systematically worse, so W - D_1000 is mostly noise; extrapolating along it hurts.
- Predictable before: YES, stated by its own proposer (debate JSON I3 evidence).

### A6-I7. Per-frame greedy selection by own z among {1000, 960, 980} (1.9 calls), 27 Oct
- Why: window SEL cannot recover from mid-window drift; per-frame oracle -36%.
- Outcome DEV GRDSV -2.26% [-5.15, +1.27] vs A, +0.9% vs SNAP30 (B/boxing_v5/report_a6.json); Krull -0.5%; Qbert -20.9%
  (below SNAP -22.2%). Not advanced.
- Why: per-frame Spearman(z_t, LPIPS_t) 0.03-0.07: picking per frame by M1 is random resampling.
- Predictable before: YES. Debate consensus (JSON I7): "with M1 this is close to random resampling (drop); it is worth
  building only if I2's gate passes". I2's gate failed the same day, and GRD was built with M1 anyway.

### A6-I8. Local M1 (max over 8x8 patches) as flag and picker, 27 Oct
- Why: error lives on 1.8% of pixels (sprites); mean pooling may dilute it.
- Outcome DEV: AUROC 0.801 vs M1 0.816; SELLL30 -4.59% vs SEL30 -5.78% (B/boxing_v5/report_a6.json). Krull AUROC 0.585 vs
  0.536 (a small gain where M1 is blind, still near chance). Not advanced.
- Predictable before: mostly. Debate counter-evidence: pooling the TRUE error map barely changes rank (Spearman 0.971 mean
  vs 0.967 top-2%), so local pooling had little room.

### A7. SAVER on top of the soup: base WE, flag WE's top 30% M1, SEL over pool (P2 = {WE, 1000, 960}), 1.6 calls, 27 Oct
- Why: if WE is the better base, run check+select on it.
- Beat: H7 vs WEALL (soup alone).
- Outcome DEV H7 -3.10% [-6.87, +2.41] (advanced, >1 point); fresh2b H7 -1.72% [-4.54, +0.76] p 0.081 FAIL; Qbert -0.24%
  [-19.6, +13.3] FAIL; Krull +1.64% [+0.75, +2.85], worse in 5/5 runs (report_a7.json per game).
- Why: cause 1 again (picker), plus the soup already removed the iterate noise that swapping exploited (cause 2); DEV
  pool selection over 5 pools gave optimistic -3.1% that halved on fresh.
- Predictable before: YES in direction. A3/A4/A5 had shown 3 times that M1 selection does not beat averaging on fresh data;
  the DEV per-run H7 (-5.8, -0.1, -7.4, +7.8, +1.1) already had 2/5 runs worse.

### A8. More denoising steps (10) only on flagged windows of the soup (SV10, 2.0 calls), 29 Oct
- Why: check-and-pick added nothing on top of the soup on two games; "a repair the soup cannot give". Disclosed DEV look:
  6 vs 3 steps -1.2% on flagged windows, +3.5% unflagged, +1.1% everywhere (base 1000).
- Beat: SV10 vs WEALL by >= 1.0 point on DEV.
- Outcome DEV boxing_a8dev: SV10 vs WEALL +1.21% [-1.00, +3.77] (worse) -> KILLED; WE10ALL vs WEALL +5.61%; flagged
  +2.29%, unflagged +9.34%; SV10 vs RND10 -0.47% n.s. (RESULT_boxing_steps.md, B/boxing_a8dev/report_a8.json).
- Why: DIAMOND's 3-step sampler is its best setting; more steps move off the trained/quantised regime and hurt.
- Predictable before: YES, arithmetically. A2 already showed 6 steps everywhere +1.1% on Boxing (and n.s. on Qbert/Krull).
  The DEV look's best case (-1.2% on flagged windows, base 1000) gives at most 0.3 x 1.2 = ~0.36 points on all windows,
  below the 1.0-point bar, before even extrapolating from 6 to 10 steps with no data. The idea could not pass its own gate.

### Secondary arms: M2 scene anchoring (SV2), A2 second-noise arm
- SV2 vs A Boxing +17.7% (same as SV; anchoring no effect +0.2%); Qbert -31.8%; Krull +9.6% (B/*/report.json). Dropped.

### Debate ideas never run: I4 (SEL over sub-soups; only touched as A7 pools P3/P4: P4 +0.3% vs WEALL on DEV),
I6 (disagreement-gated adaptive K; DEV -1.0% n.s. vs random expansion of the same budget, best of a 12-rule grid),
I9 (soup inside the agent sampler: the agent-score version of I1; outside this slice).

## What could have been known when (scorecard)
| Idea | Result | Predictable from data in hand? |
|---|---|---|
| A0 other-run average | failed Boxing, best on Qbert | Boxing yes (smoke); Qbert no |
| A1 SNAPSV | helps 3 games, check matters 2 of 3 | partly |
| A3 SEL | DEV pass, fresh/Qbert/Krull fail | partly (picker quality not measured) |
| A5 I2 judge | killed | mostly (medoid -2.3% analogue) |
| A5 I5 budget | fail | yes, verifier wrote the null prediction |
| A6 soup WE | works vs A, 3 games | yes, mechanism in debate evidence |
| A6 AG / GRD / local | not advanced | yes (proposer / consensus / counter-evidence) |
| A7 SAVER-on-soup | fail 3 games | yes in direction |
| A8 more steps | killed | yes, arithmetically from A2 + disclosed look |
