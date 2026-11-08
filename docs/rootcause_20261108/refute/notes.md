# Hostile review of 12 candidate root causes (8 Nov 2026, read-only)

B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
No logs/dmd_qbertsaver_*, no wandb opened. No python run. Derived numbers show the formula.

## Numbers re-checked in source (all match the candidates unless noted)
- B/out/qbert_a15dev/report_a15.json mean_E: A 0.6244, WE 0.4748, FL10 0.5196, RND10 0.6134, WE_RND10 0.4817, RND10_WE 0.6089,
  SC3 0.6315, BZ3 0.6207, HWE 0.5309, E_real 0.0286. Per run E_SC3_vs_WE +60.6/+21.6/+7.8/+30.9/+59.6; E_HWE_vs_WE
  +42.3/+9.0/+6.5/+11.1/+5.9; E_FL10_vs_A -29.0/-6.3/-5.0/+0.6/-34.1; E_FL10_vs_RND10 -25.1/-7.3/-2.7/-5.0/-30.9;
  E_WE_vs_A -35.4/-15.2/-7.2/-21.8/-37.9. All as quoted.
- B/out/boxing_a15dev/report_a15.json: A 0.7140, WE 0.6660, FL10 0.6914, RND10 0.7126, RND10_WE 0.7029, HWE 0.6894, E_real 0.0010.
  FL10 vs A -3.2% [-9.5,+3.4], FL10 vs RND10 -3.0% [-8.5,+3.0], WE vs A -6.7% [-17.0,+2.4]: nothing shown on Boxing A15.
- B/out/{qbert,krull,boxing}_a13/report_a13.json: Qbert WE 0.5075, WE_FL10 0.5334, WE_RND10 0.5105; Krull 1.8641/1.8790/1.8568.
  WE_FL10 vs WE per run: Qbert +13.8/-4.2/+6.5/+14.6/-2.0; Boxing -3.5/+0.9/+6.9/+2.3/+0.8; Krull +1.6/+3.2/+0.7/-2.7/+1.7.
  WE_FL10 vs WE_RND10: Qbert +4.5%, Boxing +0.9%, Krull +1.2% (flagged REP repair on WE is worse than random REP repair).
  Boxing A13 FL10 vs A per run all 5 negative; Qbert A13 FL10 vs A -0.4/+5.3/-0.6/+4.7/-41.8.
- B/out/qbert/report_a7.json H7_vs_WEALL -0.24% [-19.6,+13.3], per run +5.9/+10.5/+2.5/+12.2/-25.4.
- report_judge.json rho_M1: Qbert 0.103, Boxing v4 0.117, fresh2 0.134, Krull -0.003. report.json seedvar/snapdis Qbert 0.680/0.764,
  Krull 0.613/0.654. report_select qbert K3: SEL -18.2, RND -10.4, ORA -35.9 (vs A); report_a6 WEALL vs A -25.2%.
- W/PLAN.md l69-70, l148-150, l171/194/215/230/249, l225/241/293, l283: as quoted. A15 l243-297 has no ceiling, power or odds.
  A15 filed 02:56:16, A15.1 filed 03:02:15.
- W/RESULT_boxing_soup.md l14 (H7 -1.72%), l24 (soup vs SEL30 -1.41% n.s.); W/RESULT_qbert.md l16, l27 (H5 Qbert +5.5%), l33
  (soup vs SEL30 -8.6% n.s.), l37 (C1 hierarchical [-45.2,+6.6]); W/RESULT_krull.md l18/22 (-2.4% vs -5.6%), l32 (H5 +1.5%), l34 (H7 +1.6%);
  W/RESULT_boxing_judge.md l14 (H5 -2.10% p 0.094); W/RESULT_a11.md l17, l21; W/RESULT_a10.md l27; W/RESULT_a12.md l17;
  W/RESULT_boxing_select.md l10/l23 (E2 -2.8 -> -0.9). Debate power "about 25%" in debate_repair_20261026.json. Memory quotes verified.
- W/PLAN_AGENT.md l39, l43, l54, l112: as quoted.

## Code facts that change readings
1. REP is not WE. eval_a13.py l13, l72: REP = per-step output average of denoisers 1000/995/990 (3 calls); WE = one weight soup of the
   11 CANDS 1000..950 (eval_saver.py l20), w 0.8^((1000-e)/5) (1 call). WE is a wider, cheaper, stronger version of REP's idea.
2. Bootstraps: hboot (runs then episodes, eval_saver.py l303) is used by judge/a6/a7/a8/a9 (l354-543), eval_a13 (l116) and
   eval_a15 (l132). Episode-only resampling only in analyze (A1/A2 report.json, l236-237) and select (A3 report_select, l288-289).
3. Saved arrays: A13/A15 npz hold per-arm z, h, pm, pp, V, lp per step for the listed arms only. eval_saver npz hold LPIPS/psnr/z/m
   for candidates S*, Aseed, but no reward or value. So:
   - "oracle flags = true-worst 10/32 frames by E, then repair" (tests in causes 1, 5, 10) is NOT a CPU job: E is per window, and a
     repaired frame stays in context, so oracle-flag rollouts need new GPU runs. A window-level oracle over the saved arms is CPU-feasible.
   - cause 2's E-oracle over {A, Aseed, 1000, 995, 990, WE} is NOT on disk (no E for single checkpoints or Aseed): needs GPU.
4. Reward head is an LSTM over the imagined trajectory (code/src/models/rew_end_model.py l34), and the critic is burnt in then fed the
   arm's frames (PLAN.md A15 metrics). E is a trajectory-level quantity.

## Missed cause A: per-frame partial repair is sub-proportional on E (trajectory memory)
- RND10_WE swaps 10/32 = 31% of frames to WE. Share of WE's gain it gets (derived from report_a15.json):
  Qbert E (0.6244-0.6089)/(0.6244-0.4748) = 10.4%; Qbert LPIPS (0.004698-0.004215)/(0.004698-0.003603) = 44.1%.
  Boxing E (0.7140-0.7029)/(0.7140-0.6660) = 23.1%; Boxing LPIPS 30.0%.
- So a random third of WE frames buys 44% of the frame gain but only 10% of the return-error gain on Qbert: WE's E gain needs a
  consistent trajectory (LSTM reward head, critic), and mixed A/WE contexts lose most of it. Best flags (h, HWE) reach 62.5% Qbert,
  51.4% Boxing. Under the agent unit (top-10 of 32 per step), any subset repair pays this penalty. Exploratory, one block.

## Missed cause B: the repair source is weaker than the comparator, and on WE the flags point at frames where it hurts
- WE_FL10 vs WE_RND10 +4.5% Qbert, +0.9% Boxing, +1.2% Krull (A13): flagged frames on base WE are exactly where REP is worse than WE.
  Every "flag + REP" vs WE test swapped WE frames for a weaker 3-checkpoint output average. Only HWE used WE as repair, and it was on base A.

## Verdicts in brief
1 survives (corrected: empirical, not logical; REP != WE; test needs GPU). 2 survives narrowed (noise part solid; "shared by all
checkpoints" not shown; LPIPS ORA3 beats WE by 14% derived). 3 survives ("luck" not shown, only "unseeable"). 4 refuted as stated
(hboot since A5). 5 refuted as stated (WE-base variants ran and lost). 6 survives (strongest process cause). 7 survives. 8 refuted
as root cause (A15 losses large, same sign). 9 refuted as root cause (SC3/BZ3 lose to A too; WE is a legit matched-compute baseline;
FL10 vs A/random shown in 2 of 5 game-blocks only). 10 survives (corrected: not every run in A13/H7). 11 survives as minor labels
issue. 12 survives as open risk. Missed A and B added.
