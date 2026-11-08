# cause-process: process root causes (read-only, 8 Nov 2026)

P = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019, W = P/saver_atari, M = ~/claude-khaled/projects/-home-zhiqiang-shen/memory
B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
Built on process/notes.md; numbers below re-checked in the source files named.

## Verified quotes
- W/RESULT_a15.md l19-21: SC3 0.632 +33.0% [+13.0,+60.3]; BZ3 0.621 +30.7% [+12.2,+55.7]; HWE 0.531 +11.8% [+4.7,+26.6] vs WE. l44 WE vs A -24.0% [-36.9,-10.2].
- W/RESULT_a15.md l58: "they sample from the current denoiser only, so picking among 3 draws of the same model finds no better frame. The gain in FL10 comes..."
- W/RESULT_a13_offline.md l20: Qbert E real 0.027, A 0.626, FL10 0.546, RND10 0.602, WE 0.508, WE_FL10 0.533, WE_RND10 0.510; l31 E WE_FL10 vs WE +1.5/+5.1/+0.8%, all include 0.
- W/RESULT_boxing_soup.md l14: H7 SAVER-on-WE vs WE -1.72% [-4.54,+0.76] p 0.081 FAILS.
- W/PLAN.md A3 (l69-70): window-LPIPS corr A vs S960 0.72, vs fresh noise 0.93; oracle best-of-checkpoints -30.5%, best of 2 noises -6.6%.
- W/PLAN.md A8 (l148-150): disclosed DEV look 6 vs 3 steps -1.2% flagged, +3.5% unflagged, +1.1% everywhere; bar 1.0 point.
- W/PLAN.md A15 (l243-297): no prior odds, no oracle ceiling, no power figure; pick rule = 95% upper bound <= -1.0% vs WE. A15.1 (l299-300): cost-only reason, filed 6 min after A15.
- W/PLAN.md "SAVER stays check, flag, repair": l171 (A9), l194 (A10), l215 (A11), l230 (A12), l249 (A15).
- B/debate_repair_20261026.json: "power is about 25%, and lower after Holm correction and between-run spread. A null is ..." ; W/RESULT_boxing_judge.md l14: H5 -2.10% [-5.46,+0.99] p 0.094 FAILS.
- W/RESULT_a11.md l21: "Sampling is not the problem ... My stated reason for A11 was wrong."  W/RESULT_a12.md l17: WE vs A on S -18.1% [-35.6,+1.4] (A11/A12 judged vs S on base A).
- P/docs/plan_20261106/MASTER_PLAN.md l99: "The base stays DIAMOND. The averaged model is a baseline, not the base"; l91 odds G1 ~45% (only odds on file); l524 Fallback B.
- W/PLAN_AGENT.md l112: G4 is an estimate, separate from the gate.
- M/stay-on-self-verification.md (7 Oct, 18 Oct): drift to "known tricks (weight averaging...)" banned. M/target-top-conference.md: "No new repair ideas until the agent test reads out." M/keep-generating-ideas.md (8 Nov): weekly ideas screen, "The framework (check, flag, repair) stays". M/cost-check-before-building.md (8 Nov): cost rule that triggered A15.1.

## Ranked root causes
1. Structural conflict: the bar is WE (1.0x, every frame), but the only allowed idea shape is base A + flag a subset + repair.
   A subset repair cannot beat a repair at least as good on 100% of frames. Locked in by thesis rules. Shown 5+ times (H7 x3, A8, A9.2, A10.2, A13, A15 x3).
2. No pre-mortem gate: no oracle ceiling, power or prior odds before filing. Where predictions existed they were ignored (debate I5 power 25%; A8 arithmetic;
   A3 noise oracle -6.6% predicts SC3/BZ3; A15.1 stripped the averaging that A13 identified as the gain).
3. Generation loop: each idea = last failure's "Why" + one paper read that day + LLM panel, at hour cadence (A10-A12 in ~2.5 h on 5 Nov),
   two-strikes used to hop siblings, never to stop the parent hypothesis; comparator and proxy drift (A11/A12 vs S; LPIPS -> E -> lambda-return E, never checked vs agent score).
4. Underpowered screen: Qbert intervals ~25-28 points wide, run 4 dominant, bar = upper bound <= -1.0% -> only a ~12-15% true gain passes; DEV passes regress (A3 -2.8 -> -0.9; A11 SH30). Secondary: A15's ideas were clearly worse, not just undetected.

## Cheap tests
1. CPU sbatch on saved A13/A15 arrays: oracle flags (true worst 10/32 by E) + REP on base A, vs WE. If < 1 point better, the shape is dead by construction.
2. Retro-audit: for each of the ~20 ideas, could a ceiling from on-disk data at filing time clear its bar? Count hits (expect ~0).
3. Leave-run-4-out recompute of FL10 vs A and WE vs A on Qbert from report_a15.json per-run values; MDE from bootstrap widths.
