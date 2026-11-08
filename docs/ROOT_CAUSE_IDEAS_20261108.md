# Why the repair ideas keep failing, and the fix (8 Nov 2026)

**Verdict: FIX.** The ideas did not fail by bad luck. Since 27 Oct every idea had one shape: take the model's own
outputs, swap them in on a share of frames, and hope to beat the averaged model WE. The data on disk said beforehand
that this shape loses. Nobody computed that before building. The fix has two parts:
1. a mandatory ceiling gate before anything is built;
2. a switch in what we try: aim at the error WE leaves behind, not the error WE already removes.

Read-only work. No python, no jobs, no agent logs opened. Paths:
- W = /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/saver_atari
- B = /nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari
- M = ~/claude-khaled/projects/-home-zhiqiang-shen/memory

"Derived" means I computed it from the numbers in that file, and the formula is shown. Every source number below was
re-read in its file today.

Scales:
- **E** is the return error per window, in sign-clipped reward points. Lower is better.
- **LPIPS** is frame error. 0 means identical to the real frame.
- **Change** is sum E_x / sum E_y - 1, in %, with a 95% hierarchical bootstrap (runs, then episodes).
- **Calls** are denoiser calls per imagined frame. Plain DIAMOND = 3.0 = 1.0x, and SAVER (FL10) = 5.81 = 1.94x
  (B/out/qbert_a15dev/report_a15.json `calls_per_frame`).

---

## 0. One thing that did work (so "nothing works" is too strong)

The existing SAVER repair (FL10) beats plain DIAMOND and random flags offline in two of five game-blocks. That is the
registered G1/G3 claim, and the running 30-run Qbert agent test decides it:
- Qbert A15: FL10 vs A **-16.8% [-30.4, -2.5]**. FL10 vs RND10 **-15.3% [-28.1, -3.0]**, negative in all 5 runs
  (B/out/qbert_a15dev/report_a15.json, W/RESULT_a15.md l45-46).
- Boxing A13: FL10 vs A -8.3% [-14.1, -3.6]. FL10 vs RND10 -5.1% [-10.4, -1.1] (B/out/boxing_a13/report_a13.json).
- Not shown in the other three blocks: Boxing A15 -3.2% [-9.5, +3.4], Qbert A13 -12.7% [-32.2, +7.3], Krull A13
  -2.3% [-5.2, +1.0] (same files).

The one result that held up everywhere is WE, the averaged model, filed in A6 on 27 Oct. Qbert E vs A is -24.0%
[-36.9, -10.2] at 1.0x (W/RESULT_a15.md l44). Every idea since then was judged against WE and lost.

---

## 1. Root causes, ranked

### Science causes (why the ideas could not win)

**S-1. The repairs remove the same error WE removes, and WE removes it on every frame for free.**
- The repair source (REP, an average of the 3 final denoisers) and WE (a weight average of 11 checkpoints, 1000 to 950)
  both cancel checkpoint-to-checkpoint weight noise.
- On base A, FL10 gets (0.6244 - 0.5196) / (0.6244 - 0.4748) = **70% of WE's gain at 1.94x vs WE's 1.0x** (derived,
  Qbert A15 `mean_E`).
- Adding the repair on top of WE adds nothing in any game:
  - A13 WE_FL10 vs WE: +5.1% [-2.6, +14.6] Qbert, +1.5% Boxing, +0.8% Krull (B/out/*_a13/report_a13.json).
  - H7 (A7) failed on 3 games: Boxing -1.72% [-4.54, +0.76] (W/RESULT_boxing_soup.md l14), Qbert -0.2% [-19.6, +13.3]
    (W/RESULT_qbert.md l16), Krull +1.6% [+0.8, +2.9] (W/RESULT_krull.md l34).
- REP is weaker than WE, and on base WE the flags point at exactly the frames where REP hurts. WE_FL10 vs WE_RND10 is
  +4.5% Qbert, +0.9% Boxing, +1.2% Krull (report_a13.json).
- Limit: this is an empirical bound for the repair sources we tried, not a law. On LPIPS, a perfect per-window pick
  among checkpoints would beat WE: Qbert ORA3 -35.9% vs A (B/out/qbert/report_select.json `scaling.3.ORA`) against WE
  -25.2% (B/out/qbert/report_a6.json). No label-free picker reaches it (S-3).

**S-2. Most of the error is what WE leaves behind. It sits at reward events, and redrawing noise does not touch it.**
- WE removes only **25% / 6.7% / 5.3%** of the error that could be removed (E_A - E_real), on Qbert / Boxing / Krull.
  Derived:
  - Qbert (0.6244 - 0.4748) / (0.6244 - 0.0286), from B/out/qbert_a15dev/report_a15.json.
  - Boxing (0.7140 - 0.6660) / (0.7140 - 0.0010), from B/out/boxing_a15dev/report_a15.json.
  - Krull (1.9583 - 1.8641) / (1.9583 - 0.1713), from B/out/krull_a13/report_a13.json.
- So 75-95% of the error remains after WE. Event steps hold most of it: 63.2% of error on 19.4% of steps on Qbert,
  83.2% on Krull (W/RESULT_a10.md l29), and 77.3% on Boxing (W/RESULT_a14_krull.md l10).
- New noise from the same model changes nothing. SC3 vs A +1.1% [-1.0, +4.0] and BZ3 vs A -0.6% [-4.0, +3.5]
  (W/RESULT_a15.md l48-49).
- A3 had already measured this on 26 Oct: a fresh-noise rollout correlates 0.93 with A, and the oracle best of 2
  noises is only -6.6% (W/PLAN.md l69-70).
- Limit: "shared by every checkpoint" is not shown. What is shown is "left after WE" and "same across noise draws".

**S-3. The check finds hard windows but cannot tell which candidate is better.**
- Across windows it works: h has event-window AUROC 0.907 [0.874, 0.940] on Qbert (W/RESULT_a15.md l53).
- Inside one window it does not: the Spearman of M1 among K=3 candidates is **0.103 Qbert, 0.117 Boxing v4, 0.134
  Boxing fresh2, -0.003 Krull** (B/out/{qbert,boxing_v4,boxing_fresh2,krull}/report_judge.json `rho_M1`).
- So a better detector does not give a better repair: HWE vs FL10 is +2.2% [-7.9, +14.1] (report_a15.json
  `E_HWE_vs_FL10`).
- Limit: whether the oracle headroom is luck or real but invisible is not settled.

**S-4. Repairing a share of frames buys much less return error than frame error.**
- RND10_WE swaps 10 of 32 frames (31%) to WE.
  - On Qbert this gets (0.6244 - 0.6089) / (0.6244 - 0.4748) = **10.4% of WE's E gain**, but (0.004698 - 0.004215) /
    (0.004698 - 0.003603) = **44.1% of its LPIPS gain** (derived, report_a15.json).
  - On Boxing: 23.1% of the E gain and 30.0% of the LPIPS gain (derived, B/out/boxing_a15dev/report_a15.json).
- The reward head is an LSTM over the whole imagined trajectory (code/src/models/rew_end_model.py l34). A mix of A and
  WE frames loses most of WE's return benefit.
- So any per-frame subset repair pays a penalty in the agent's unit. This is exploratory: one DEV block.

### Process causes (why we built them anyway)

**P-1. No pre-mortem gate. The evidence against each idea was on disk before it was built, and nobody used it.**
- A15 lists arms, a pick rule and a kill rule, but no ceiling, no power figure and no odds (W/PLAN.md l243-297).
- What was known before each idea:

| Idea | What was on disk before | Outcome |
|---|---|---|
| SC3 / BZ3 (new noise) | Noise correlation 0.93 and best-of-2-noises -6.6% (W/PLAN.md l69-70) | +33.0% / +30.7% vs WE (W/RESULT_a15.md l19-20) |
| A15.1 cost cut | Filed 03:02:15, six minutes after A15 at 02:56:16 (docs/RUNS.md l154-156). It removed the denoiser averaging that RESULT_a15.md l58-59 later named as FL10's source of gain | as above |
| I5 | The debate said "the power is about 25%" (B/debate_repair_20261026.json) | -2.10% [-5.46, +0.99], FAIL (W/RESULT_boxing_judge.md l14) |
| A8 | Its own DEV look gave +1.1% everywhere against a 1.0-point bar (W/PLAN.md l148-150) | killed |
| A11 | Its premise could be tested on disk | "My stated reason for A11 was wrong" (W/RESULT_a11.md l21) |

**P-2. Ideas came one sibling at a time, and "two strikes" was never applied to the parent hypothesis.**
- Each idea was the last failure's "Why" with one part changed, plus a paper read that day or an LLM panel.
- A10, A11 and A12 all ran within about 2.5 hours on 5 Nov (W/RESULT_a10.md, a11.md, a12.md line 3).
- The parent hypothesis, "a same-model subset repair beats WE", lost 5+ times and was never parked: H7 x3, A10
  SNAPALL vs WE +9.8% [-9.7, +44.9] (W/RESULT_a10.md l27), A13 WE_FL10, and A15 x3.
- A11 and A12 were scored against plain DIAMOND although WE vs A was already -18.1% [-35.6, +1.4] (W/RESULT_a12.md
  l17). So they never faced the real bar.

**P-3. The rules contradict each other and keep the losing shape in place.**
- "No new repair ideas until the agent test reads out" (M/target-top-conference.md l12) versus a weekly ideas screen
  where "The framework (check, flag, repair) stays" (M/keep-generating-ideas.md l12).
- "The base stays DIAMOND. The averaged model is a baseline, not the base" (docs/plan_20261106/MASTER_PLAN.md l99).
- Effect: the only lasting win is filed as the bar, and new ideas must beat it with a weaker base.
- Correction: allowing WE as the base alone is not the fix. WE-base check+repair was already tested and lost (S-1).

### Minor or open, not root causes
- **Low power** changes the labels, not the results. On Qbert DEV, the MDE (minimum detectable effect, 80% power,
  one-sided alpha 0.025, i.e. a 95% two-sided bound; label corrected 9 Nov) against WE is about 1.43 x 10.95 = **15.7 points**. That comes from the HWE vs WE interval [+4.7, +26.6]
  (derived, W/RESULT_a15.md l21). On Boxing it is about 10.7 points ([-3.9, +11.0], report_a15.json). The A15 ideas
  lost by large margins with the same sign in 5 of 5 runs, so more power would not have saved them.
- **Episode-only intervals** affected A1-A3 only. Qbert C1 was [-34.6, -8.7] with episode resampling and [-45.2, +6.6]
  hierarchical (W/RESULT_qbert.md l37). The hierarchical bootstrap has been used since A5.
- **Unvalidated proxy:** "A lower E is not a better agent" (W/PLAN.md A11, A12, A15). No offline metric has been
  checked against agent score. This stays an open risk until labels 0-9 and 30-34 read out.

---

## 2. Fixes

None of these touches the running 30-run Qbert agent test, gates G1-G3, the PLAN files' append-only rule, or
code/. Every new arm still states its compute against SAVER's 1.94x.

### Process fixes

**PF-1. A ceiling card before any amendment is filed (mandatory). Cost: about 1 h of writing per idea, plus one CPU job
of about 5 min on saved arrays. The A14 job of that kind ran 16:53-16:57 (W/RESULT_a14_krull.md l3). No GPU. Owner:
Claude, checked by one reviewer sub-agent.** The card has 6 lines:
1. The bar: WE at 1.0x on E, Qbert DEV, and the bar's number.
2. The ceiling for the idea's shape, computed on saved npz (window-level oracle), or "needs GPU" with the reason.
3. The nearest earlier result on the same mechanism, with its number and file.
4. The MDE from the last block's hierarchical width: Qbert about 15.7, Boxing about 10.7 points.
5. Prior odds, written down. The base rate so far is 0 of about 20 variants beating the current best on fresh data.
6. Compute against SAVER's 1.94x, and what the idea loses if it is made cheaper. A15.1 would have failed this line.

Kill before building if the ceiling minus the bar is below the MDE. Kill if line 3 already shows the mechanism at about
zero. A killed card is logged in TODO as a result, at no GPU cost.

**PF-2. Two strikes applies to the parent hypothesis. Cost: 5 min. Owner: Claude.**
- Park "a same-model subset repair (snapshots, checkpoint swap, REP, WE on a subset, new-noise redraws) beats WE" in
  docs/TODO.md, with the losses listed in P-2.
- An idea that only re-mixes one run's own outputs is not filed again.

**PF-3. Cooldown and decomposition before the next idea. Cost: one CPU job of about 5 min. Owner: Claude.**
- No new amendment within 24 h of the last result.
- The next idea must name which part of the remaining 75-95% error it targets: event steps vs non-event steps, and run
  4 vs the others. That split comes from a decomposition of WE's gain on the A13/A15 npz.
- A cost change to a filed idea must restate its predicted effect.

**PF-4. Settle the rule conflict. Cost: one message. Owner: Khaled.**
- Keep the weekly screen, but make "ceiling card only, nothing built" a valid weekly outcome.
- Retire "no new repair ideas until the agent test reads out", or keep it and drop the weekly screen. Not both.

**PF-5. Validate the proxy before the readout. Cost: 15 min. Owner: Claude.**
- Before labels 0-9 and 30-34 read out, write in TODO the agent ranking that offline E predicts: A < FL10 (SAVER) < WE,
  and the predicted sign of G4.
- At readout, check whether the order agrees. If offline E ranks the arms wrongly, replace the screen before any new
  idea.

### Science fixes

**SF-1. Stop repairs that re-mix one run's own outputs against WE. Keep FL10 as the agent arm. Cost: none. Owner:
Claude.** S-1, S-2 and S-4 show this family is capped near WE. FL10's registered test (G1-G3 against DIAMOND, 6 steps
and random flags) is unaffected and keeps running.

**SF-2. Two decisive CPU measurements before any new design. Cost: one CPU sbatch job, about 5-10 min, 0 GPU. Owner:
Claude.**
- (a) A window-level E oracle over the saved arms {A, WE, FL10, RND10, WE_RND10, SC3, BZ3, HWE, RND10_WE} on Qbert and
  Boxing A15. Report (E_WE - E_oracle) / (E_WE - E_real). If it is under about 10%, no picker among these can matter.
- (b) Where WE's gain comes from: event vs non-event steps, and per run.
- Note: an oracle on per-frame flags, and an oracle over single checkpoints or Aseed, are NOT on disk. The A13/A15 npz
  hold only the listed arms, and the eval_saver npz hold no reward or value. Those would need GPU rollouts. Run them only
  if (a) leaves room.

**SF-3. Point the check at the remaining error through training: check-prioritised world-model replay. A new
direction, exploratory, needs approval. Cost: imagination stays at 1.0x calls (no regeneration). Est. up to about +10%
world-model training cost for scoring replay segments, to be measured in a smoke. That is below SAVER's 1.94x. Owner:
Claude to write the card; Khaled and Prof. Shen to approve, because it changes "regeneration" in the claim.**
- The idea: the label-free check (h or M1) on imagined rollouts finds the event windows where the model is wrong. Use
  that score to sample more real replay segments near those states when training the world model.
- Why it fits the data: the error is mostly left after WE and sits at events (S-2), and h finds those windows well
  (AUROC 0.907). It changes what the model learns, the only lever S-1 to S-4 leave open. It is still self-verification:
  the model's own check, no extra trained network.
- Offline pilot (GPU, after the ceiling card): fine-tune each Qbert run's epoch-1000 world model for a fixed number of
  updates.
  - Arms: check-prioritised replay vs uniform replay (same number of updates, which is the matched-compute twin), and
    vs random-priority replay (the check-matters twin).
  - WE is applied to all arms, since it is free.
  - Score E on fresh windows. Pass needs the 95% upper bound of check vs uniform <= -1.0%, on DEV, then one fresh block.
- Ceiling for its card: h-flagged 30% of windows hold 77.6% of Qbert E (W/RESULT_a10.md l38). That is the most it could
  reach.

**SF-4. Use WE honestly. Cost: none. Owner: Claude.** The averaged-model agent arm (labels 30-34, 1.0x, G4 estimate,
W/PLAN_AGENT.md A3.7) is already queued. Report it as a matched-compute baseline beside SAVER, as filed. Any later
check idea uses WE-on-every-frame as its base and its bar, by a dated amendment.

---

## 3. How we will know it worked (2-4 weeks, by about 6 Dec)

1. **No wasted builds.** 100% of amendments filed after today carry the 6-line ceiling card, checked by grep in PLAN.md.
   0 GPU-hours go to an idea whose card showed ceiling minus bar below the MDE.
2. **Calibration.** For every idea that passes the card and runs, the DEV result falls inside the range its card
   predicted. Target: at least 2 of 3. Logged in TODO beside each idea.
3. **One clear science answer.**
   - SF-2 reports the window-oracle share and the gain split, with a run record.
   - SF-3 is either approved and given a DEV result against uniform replay with its interval, or declined by Khaled and
     Prof. Shen in writing.
   - A real win means the check vs uniform upper bound <= -1.0% on Qbert DEV, then on fresh data.
4. **The proxy is checked.** The predicted A < FL10 < WE order is in TODO before labels 30-34 report, and its rank
   agreement is reported at readout.

Success is measured by (1) and (2). A screen that kills an idea on CPU for 5 minutes counts as the process working, not
as another failed idea.

## 4. The next weekly screen (about 15 Nov)

1. **Mon 10 Nov:** PF-2 parks the parent hypothesis in TODO (5 min). PF-5 writes the predicted agent ranking
   (15 min).
2. **Tue 11 Nov:** one CPU sbatch job for SF-2 (window E oracle plus WE-gain split, Qbert and Boxing A15, about
   10 min).
3. **Wed 12 Nov:** a ceiling card for each candidate idea, SF-3 first, at most 3 cards. The reviewer sub-agent checks
   every number against its file.
4. **Thu 13 Nov:** send Khaled and Prof. Shen the SF-3 card and the PF-4 rule question. Nothing is filed without their
   OK on SF-3.
5. **Sat 15 Nov:** the screen. Ideas that pass their card get a dated amendment, written before any data, with DEV
   then one fresh block. Ideas that fail are logged as CPU kills.
   - Expected outcome: 0 or 1 build. 0 builds with logged cards counts as a valid screen.
