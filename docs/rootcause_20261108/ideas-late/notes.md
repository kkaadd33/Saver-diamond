# Root-cause notes, slice "late ideas": A13-A15.1 and the agent arms (PLAN_AGENT A1-A3)
Written 8 Nov 2026, read-only pass. No logs/dmd_qbertsaver_* or wandb opened. Paths:
P = saver_atari/PLAN.md, PA = saver_atari/PLAN_AGENT.md, MP = docs/plan_20261106/MASTER_PLAN.md,
R13 = saver_atari/RESULT_a13_offline.md, R14 = RESULT_a14_krull.md, R15 = RESULT_a15.md,
J15 = khaled_backup/.../saver_atari/out/qbert_a15dev/report_a15.json and a15_config.json,
SOUP = RESULT_boxing_soup.md, SEL = RESULT_boxing_select.md, JUDGE = RESULT_boxing_judge.md, R10/R11/R12 = RESULT_a10..a12.md.
(project root /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; backup tree /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019)

## Headline (root cause in this slice)
1. **Framework lock against the evidence.** Since 27 Oct (SOUP, A6/A7) the one effect that keeps repeating is the
   weight-averaged model WE at 1.0x compute. Check+repair on top of WE was not shown on 3 games (H7: Boxing -1.72%
   [-4.54, +0.76], Qbert -0.2% [-19.6, +13.3], Krull +1.64% [+0.75, +2.85], MP Section 1). The base was nevertheless
   kept as plain DIAMOND ("The averaged model is a baseline, not the base", MP Section 2; Khaled refused the framework
   change, MP Fallback B). Every later repair is therefore "apply something as-good-or-weaker than WE to 31% of frames
   of a worse base, at >= 1.31x compute". Against WE-everywhere at 1.0x that is nearly a guaranteed loss, and A15 made
   exactly that comparison its pick rule (P A15: eligible only if E vs WE upper bound <= -1.0%).
2. **Ideas re-tested mechanisms already measured as weak** (new-noise redraws, own-M1 picker, medoid), with no
   cheap pre-screen on the saved npz arrays (A14 shows such a CPU pass takes 4 minutes, job 377756).
3. **Cost fix stripped the active ingredient.** A15.1 (6 minutes after filing A15) made SC3/BZ3 sample from epoch
   1000 only. That removed denoiser averaging, the only part of FL10 known to help; R15 point 1 says so after the fact.
4. **Detection is not the bottleneck; repairability is.** h is the best detector (Qbert event AUROC 0.907, J15) but
   the WE/REP repair does not fix the reward-head error that h detects (R10: SNAPALL vs WE +9.8% [-9.7, +44.9]).
   So HWE (h flags) was no better than FL10 (M1 flags): +2.2% [-7.9, +14.1] (J15 E_HWE_vs_FL10).
5. **Proxy chain + one run.** All offline tests use final checkpoints; Qbert gains lean on run 4 (R13 limits, R10).
   The agent arms (the real test) are blind and unread except label 0 = 6046.0.

## Per idea

### A13 (PA A3.10 / MP S12): offline test of the agent's unit (frame-level top 10/32, repaired frame in context)
- What: arms A, FL10 (M1 flags, REP = average of 1000/995/990), RND10, WE, WE_FL10, WE_RND10; LPIPS and lambda-return
  error E; Qbert, Krull, Boxing; job 376379.
- Why: review found offline proof tested a different unit (whole-window swap, -22.2% Qbert LPIPS, 84% from run 4) and
  the nearest agent-unit test (A9 FR30 vs RR30, base WE) went the other way (+2%) (MP Section 1).
- Had to beat: A and RND10 (report-only, no gate).
- Outcome (R13): E FL10 vs A Boxing -8.3% [-14.1, -3.6], Qbert -12.7% [-32.2, +7.3], Krull -2.3% [-5.2, +1.0];
  E FL10 vs RND10 Boxing -5.1% [-10.4, -1.1], others include 0. WE raw E lowest/near-lowest: Qbert 0.508 vs FL10 0.546
  vs A 0.626; E WE_FL10 vs WE +1.5% / +5.1% / +0.8% (all include 0).
- Status: worked as a measurement (informative); as a method, FL10 loses to WE at half the compute.
- Predictable before: yes for the WE part (SOUP H7 failed on 3 games; R10 SV vs WEALL +2.4%).

### A14 (MP S25): why M1 is weak on Krull (exploratory, job 377756)
- Outcome (R14): Spearman M1 vs frame error Krull 0.14-0.17 vs Qbert 0.57-0.59; M1 event AUROC 0.570-0.584 Krull.
  Dense events (48% steps) and weak head both ruled out; cause still open.
- Predictable before: yes, M1 on Krull worst-LPIPS AUROC 0.536 [0.494, 0.576] and 0.586 on reward error were known
  (MP Section 1, R10). A14 explains nothing new about *why*; it confirms "M1 does not track Krull errors".

### A15 SC3: medoid of 3 new-noise samples (current denoiser only after A15.1), M1 flags, 1.94x
- Why (P A15): "three ideas, each changing one part" after A13 said a repair must beat WE; SC3 = self-consistency
  (MP lists "diffusion self-consistency at inference" as not yet searched).
- Had to beat: WE by >= 1.0% on Qbert DEV E (upper bound <= -1.0%).
- Outcome (R15, J15): mean E 0.632 vs WE 0.475; +33.0% [+13.0, +60.3]; vs A +1.1% [-1.0, +4.0]. Per run vs WE all
  positive (+60.6, +21.6, +7.8, +30.9, +59.6%). Boxing +6.9% vs WE (includes 0).
- Failure: redraws of the same model are near copies, and the candidate set even drops A's own frame, so SC3 ~ A.
- Predictable before: YES. SEL (A3 rationale, P A3): window-LPIPS correlation A vs fresh noise 0.93 (vs 0.72 for
  another checkpoint); oracle best of 2 noises only -6.6% vs best of checkpoints -30.5%; medoid selection -2.3%,
  worse than SEL -5.8% (SEL). And WE already beat FL10 (R13).

### A15 BZ3: same 3 samples, keep lowest own z, 1.94x
- Outcome (R15): E 0.621, +30.7% [+12.2, +55.7] vs WE; vs A -0.6% [-4.0, +3.5].
- Failure: own-M1 cannot rank candidates of the same frame; and candidates are same-model redraws.
- Predictable before: YES. JUDGE: within-window Spearman(own M1, LPIPS) 0.117; best judge 0.188, all below the 0.25
  kill bar (A5, 27 Oct). Plus the 0.93 noise correlation above.

### A15 HWE: h flags (reward-head entropy), WE repair, 1.31x
- Why: h was the strongest detector (R10 0.951 fresh, A13 event 0.918); WE the strongest model.
- Outcome (J15): E 0.531, +11.8% [+4.7, +26.6] vs WE; vs RND10_WE -12.8% [-27.2, +1.3]; vs FL10 +2.2% [-7.9, +14.1].
- Failure: base A, WE on only 31% of frames; WE alone at 1.0x is strictly better unless A beats WE on unflagged
  frames, which it does not (WE vs A -24.0% [-36.9, -10.2], all 5 runs negative, J15). And h flags errors that a
  frame repair does not fix (R10 SNAPALL vs WE +9.8%; R11 the error is in the sampled reward).
- Predictable before: YES, by arithmetic from A13 (WE < FL10 < A; WE_RND10 ~ WE, 0.510 vs 0.508) and R10/R11.

### A15.1: SC3/BZ3 sample with epoch 1000 only (cost 11.44 -> 5.81 calls, 3.8x -> 1.94x)
- Why: cost rule ("every new arm states its cost against SAVER's 1.94x", HANDOFF_20261108).
- Effect: removed denoiser averaging, the only ingredient with known gain. Filed 03:02, 6 min after A15 (RUNS.md 155).
- Predictable: yes; R15 point 1 states it after the run.
- Note: eval_a15.py line 24 comment still says SC3/BZ3 11.44; the code (COST sc3 = NS = 3) and report give 5.8125.

## Agent-side arms (PA A1-A3, MP Section 4). Outcomes: only label 0 known (6046.0 vs reproduced 4367.7, +38.4%,
## one run; PA A3.0). Everything else is blind or not started; I did not read any score.
| Arm | Why proposed (at the time) | Must beat | Offline data before it that bears on it |
|---|---|---|---|
| SAVER (E1/G1, labels 0-9) | offline window repair (Boxing C1 -3.1%; Qbert -22.2% LPIPS, run 4 84%) | 5 reproduced DIAMOND | agent unit untested until A13; WE beat it in A13/A15 |
| Random flags (G3, 10-19) | does the check matter | SAVER | mixed: A9 FR30 worse than RR30 (Boxing, base WE); A15 FL10 vs RND10 Qbert E -15.3% [-28.1, -3.0] supports G3 |
| 6 steps (G2, 20-29) | equal compute | SAVER | 6 steps offline +1.1% worse everywhere Boxing (P A8; MP calls it a near-strawman) |
| Averaged model (30-34, G4) | strongest offline effect, Prof. Shen's 3-checkpoint question | estimate vs SAVER | WE lowest E in every offline block (R10, R13, R15): predicts G4 risk for SAVER at half its compute |
| More imagination (80-84) | G2 alone is a strawman | estimate | none |
| SAVER with h (60-64, rescue) | h best detector | estimate / rescue | A15: HWE not better than FL10 (+2.2%), predicts no gain from swapping M1 for h |
| Retry (70-74, 2.9x) | Khaled's "regenerate until it passes"; Prof. Shen's question | estimate | A3 noise corr 0.93; A15 SC3/BZ3 = new-noise redraw adds nothing (vs A +1.1%, -0.6%) -> predicts 2nd try useless |
| LucidWM-form (50-54) | rival paper LucidWM | estimate | A12: cutting at flags worse than plain (CUT10 0.707 vs S 0.686), critic alone worst 0.782 -> predicts down-weighting hurts |
| Truncate (40-44) | rival (Density-Guided, CRLA), reviewers | estimate | A12 killed on DEV (+3.1%); MP expects first flag around step 3 |
| Baseline alarm (90-94) | drift check | report only | n/a |

## Verdict for the fix (my read)
- Fix: before proposing any idea, (a) write the bound it must beat using saved arrays (e.g. "HWE <= mix of A and WE
  frames"), (b) list the prior result on the same mechanism (noise redraw, own-M1 picker, medoid, truncation), and
  (c) run a CPU pre-screen on existing npz files. Ideas that fail (a)-(c) are not filed.
- Fix: let a repair idea use WE as its base (an amendment), or drop the claim that a check-based repair on DIAMOND
  beats averaging; otherwise every idea in this family is pre-doomed by the A15 pick rule.
- Fix: a cost-matching change must restate the predicted effect; A15.1 should have triggered "this is now SC3 on one
  model, prior A3 data says no gain".
