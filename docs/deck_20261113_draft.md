# Deck draft for Prof. Shen, Fri 13 Nov 2026 (S11, MASTER_PLAN.md l251)

Status: CONTENT DRAFT, not a slide file. Written Mon 9 Nov 2026 about 00:30 GST by a sub-agent of workflow wf_43ce85fa-ad5.
Revised 9 Nov after review: slide 3 A (which intervals the 30 Oct deck showed), slide 7 luck wording, slide 8 switched from
SF-3 (killed on its card) to card 2, small source fixes on slides 3, 4, 6, 9, 10, 12.
Slide 5 (G1) is a placeholder until `saver_atari/RESULT_g1.md` exists (G1 chain job, expected Mon 9 Nov about 03:00).
Everything marked "exploratory" decides nothing. No agent score of labels 1-29 appears here; run progress is in epochs only.

Source tags: `[file l<line>]` or `[job <id>]`. Paths are relative to the project folder unless absolute.
Short keys: MP = docs/plan_20261106/MASTER_PLAN.md, R = docs/RUNS.md, PA = saver_atari/PLAN_AGENT.md,
LIT = docs/LITERATURE_20261104.md, RC = docs/ROOT_CAUSE_IDEAS_20261108.md, CC = docs/ceiling_cards_20261108.md,
PG = docs/progress.tsv, "derived" = hand arithmetic on the cited numbers (formula given).
Last deck = /home/zhiqiang.shen/SAVER_meeting_30Oct2026.pptx (text read through CPU job 380190,
/nfs-stor/zhiqiang.shen/khaled_work/joblogs/deck_pptx_380190.out). Repeats of that deck are marked with the reason.

Scales used on the slides:
- Game score = `final_return_mean`, mean return over the last 100-episode test, raw game points, higher is better.
- LPIPS = frame error of 15-step imagined rollouts against the real frames, 0 = identical, lower is better.
- E = |imagined lambda-return - real lambda-return| per window, sign-clipped reward points, lower is better. E_real
  (reward head on real frames) is the floor.
- AUROC = how often the check scores a bad window above a good one. 0.5 = guessing, 1.0 = perfect.
- % change = sum of arm / sum of comparator - 1, 95% interval in brackets (hierarchical bootstrap, runs then episodes,
  unless stated).

---

## Slide 1. Title and the week in three lines

**Title:** Self-verifying and repairing diffusion world models: weekly meeting, 13 Nov 2026
(working title without "Test-Time", MP l152; name proposal on slide 10)

**On slide:**
- Khaled Almansoori. Supervisor: Prof. Zhiqiang Shen.
- This week:
  1. The first agent gate, G1, is not shown: SAVER +12.3% over DIAMOND on Qbert, Welch 95% [-285.4, +1355.8] points (slide 5). The other 25 Qbert runs keep going.
  2. I correct two claims from the 30 Oct deck (slide 3).
  3. I found why the offline repair ideas kept failing, and I propose one new direction for your approval (slides 6-8).

**Speaker notes:**
Last time I showed the reproduction and the offline SAVER numbers. This week has less new data and more housekeeping.

The first agent gate read on Monday and did not pass, so the registered claim on Qbert is out of reach. I will show it plainly and then ask what the paper should claim now. Before that I need to correct two things I told you on 30 Oct. One of them changes how strong the offline result looks.

At the end I have five questions for you, starting with the name.

---

## Slide 2. Reproduction: 3 of 5 games reproduced, 2 waiting

Repeat of 30 Oct slide 3, kept as one status table because you asked for reproduction first; the new part is the
last two rows.

**On slide:** Game score (raw game points, mean of 5 runs). Rule fixed before any score: our mean inside the paper's
run range and the Welch 95% interval of (ours - paper) includes 0.

| Game | Paper | Ours | Ours - paper (% of paper), Welch 95% | Verdict | Source |
|---|---|---|---|---|---|
| Boxing | 86.9 | 93.9 | +7.0 (+8.1%), [-7.2, +21.2] | REPRODUCED | [RESULT.md l8-11] |
| Qbert | 4499.3 | 4367.7 | -131.6 (-2.9%), [-720.4, +457.2] | REPRODUCED | [RESULT_qbert.md l8-11] |
| Krull | 8610.1 | 8344.8 | -265.3 (-3.1%), [-1538.7, +1008.1] | REPRODUCED | [RESULT_krull.md l8-11] |
| CrazyClimber | | runs 0-2 at epochs 647, 792, 770 of 1000 | | waiting | [PG l1047-1049] |
| Assault | | run 1 at epoch 259 of 1000 | | waiting | [PG l1050] |

(%) column derived: difference / paper mean. With 5 runs per side the test only sees gaps of about 15%
[RESULT_qbert.md l13-14, RESULT_krull.md l13-14].
CrazyClimber and Assault wait in the queue behind the 30 Qbert runs, by the pre-registered order [R l147].

**Speaker notes:**
Nothing changed on the three finished games, so this is one line each. All three still pass the rule I wrote before seeing any score.

The two other games are paused on purpose. The Qbert agent test has the lanes first, and these runs resume from their checkpoints when lanes free up.

One limit stays: five runs per side can only catch gaps of about 15 percent. So "reproduced" means no difference found, at that resolution.

---

## Slide 3. Corrections to what I told you on 30 Oct

Reason to show 30 Oct numbers again: they are corrected here.

**On slide:**

A. "SAVER lowers prediction error on all 3 games ... All 95% intervals are below 0" (30 Oct slide 5). The intervals on
that slide were SAVER vs random repair and SAVER vs DIAMOND 6 steps [job 380190 output l24]; they have not been recomputed
with runs resampled, so they are unverified (open). What was recomputed is SAVER vs plain DIAMOND (C1), and at the run level
it holds only on Krull. LPIPS of the offline SAVER repair (C1, SAVER vs DIAMOND):

| Game | DIAMOND LPIPS | SAVER LPIPS (%) | Episode-only interval (C1, RESULT_*.md) | Run-level interval (job 379685) | Verdict |
|---|---|---|---|---|---|
| Qbert | 0.00512 [saver_atari/RESULT_krull.md l14] | 0.00399 (-22.2%) | [-34.6, -8.7] | [-45.2, +6.6] | not shown |
| Krull | 0.01730 [saver_atari/RESULT_krull.md l14] | 0.01689 (-2.4%) [saver_atari/RESULT_krull.md l18] | [-3.2, -1.6] | [-3.7, -1.1] | holds |
| Boxing | 0.02606 [saver_atari/RESULT_boxing.md l8] | 0.02525 (-3.1%) [same file l10] | [-5.6, -0.4] | [-6.2, +0.6] | not shown |

Sources: episode-only and run-level intervals [R l177; saver_atari/RESULT_qbert.md l37, RESULT_krull.md l49,
RESULT_boxing.md l38]. Qbert SAVER LPIPS 0.00399 from the 30 Oct deck slide 5 [job 380190 output l24]. Qbert per run:
-13.4, -8.7, -19.4, +17.4, -53.0%; run 4 carries the mean [saver_atari/RESULT_qbert.md l37].
Shown 30 Oct, not yet recomputed at the run level (unverified) [job 380190 output l24]: SAVER vs random repair Boxing -2.4%
[-4.3, -0.5], Qbert -16.4% [-26.7, -6.1], Krull -0.7% [-1.4, -0.0]; SAVER vs DIAMOND 6 steps Boxing -4.1% [-6.9, -1.2],
Qbert -21.6% [-32.1, -9.6], Krull -2.5% [-3.7, -1.4].

B. "The averaged model passed Holm." That test was against plain DIAMOND. The registered primary was against the
best-of-3 repair (SEL30). LPIPS change, averaged model vs SEL30: Boxing -1.41%, not shown
[saver_atari/RESULT_boxing_soup.md l24]; Qbert -8.6%, not shown [saver_atari/RESULT_qbert.md l33]; Krull -3.9%
[-6.0, -2.2], holds [saver_atari/RESULT_krull.md l45]. (Only % change is on file for these, no raw values.)

C. The running agents flag frames with M1, the denoising-path check, not with the reward-head check h
[code_saver/src/saver_sampler.py l2, l49, l72]. Event-window AUROC on imagined reward error: M1 0.750 Qbert, 0.586 Krull;
h 0.917, 0.606 [saver_atari/RESULT_a10.md l35; post-hoc, no interval]. Quote 0.750, not 0.917, for the method the agents run.

D. Not "test-time": the agent never calls the world model while it plays. The extra cost falls on agent training, about
5.9 vs 4.0 days per run (est) [MP l104].

E. Run labels do not set the random seed, so SAVER run 0 and reproduced run 0 are not a pair [MP l85].

**Speaker notes:**
I have to correct the main result I showed you on 30 Oct. That slide said all intervals were below zero. Those intervals compared SAVER with random repair and with six denoising steps, and I have not yet recomputed them with runs resampled, so for now they are unverified.

What I did recompute is SAVER against plain DIAMOND. Resampling runs as well as episodes is the stricter test, and with it the Qbert and Boxing intervals include zero. So on those two games the offline gain over DIAMOND is not shown. It holds on Krull. On Qbert most of the gain comes from one run.

The averaged model also looked stronger than it is. Its "Holm pass" was against plain DIAMOND. Against the comparison I had registered, it holds only on Krull.

The agents use M1 to pick frames. On the test that matters, reward error at events, M1 scores 0.75 on Qbert and 0.59 on Krull. The 0.92 I mentioned belongs to a different check that the agents do not use.

I am also dropping "test-time" from the title. The cost is paid while the agent trains, not while it plays.

---

## Slide 4. The deciding test: 30 Qbert agent runs, fixed in advance

Not in the 30 Oct deck (filed 6 Nov as amendment A3).

**On slide:**
Design, fixed 6 Nov before runs 1-4 reported [PA l68-76; R l139]. Score = game score of the trained agent.

| Arm | Labels | Runs | Denoiser calls per frame | Started | Over | Epochs done (% of arm total) |
|---|---|---|---|---|---|---|
| SAVER (check, flag, repair) | 0-9 | 10 | ~1.94x [MP l315] | 0-5 | 0-3 | 5027 (50.3%) |
| Random flags (same repair, random frames) | 10-19 | 10 | ~1.94x | 10-15 | none | 1682 (16.8%) |
| DIAMOND, 6 denoising steps | 20-29 | 10 | 2.0x | 20-24 | none | 523 (5.2%) |
| DIAMOND, 3 steps (reproduced) | - | 5 | 1.0x | done | done | 5000 of 5000 (100%) |

Epochs from [PG l1051-1067], snapshot Sat 8 Nov 22:47 GST; sums and % derived. "Over" from the `.run_is_over` file
times: label 0 5 Nov 12:52, label 1 8 Nov 00:15, label 3 8 Nov 13:16, label 2 8 Nov 14:28. Label 4 at epoch 976, ETA
Mon about 02:15 [R l184]. All 30 runs: 7232 of 30,000 epochs (24.1%, derived).

Gates (Welch 95%, pass only if the lower bound is above 0) [PA l82-85]:
- G1: SAVER 0-4 vs reproduced DIAMOND. Read Mon 9 Nov. Used only to decide whether CrazyClimber arms get lanes.
- G2: SAVER 0-9 vs DIAMOND 6 steps (same compute spent on more steps).
- G3: SAVER 0-9 vs random flags (does the check matter).
"SAVER works on Qbert" only if all three pass. Full gate expected about 12-18 Dec [MP l7]; last read date 10 Jan 2027
[PA l145].

**Speaker notes:**
This is the test that decides the paper. Ten SAVER runs, ten with random flags, ten with DIAMOND at six denoising steps, against our five reproduced runs. I wrote it down on 6 Nov, before runs 1 to 4 reported, and no score can add or stop a run.

G2 and G3 are the two fair baselines at the same compute. If random flags do as well as the check, the check adds nothing, and I will say so.

About a quarter of the training is done. SAVER is half done because it started first. The six-step runs started last.

I don't look at any of these scores before the gate. The tools show only epochs and "run over".

---

## Slide 5. G1 result: not shown

Filled 9 Nov from `saver_atari/RESULT_g1.md` (job 380451, written 03:15), numbers copied exactly; (%) is of the
reproduced mean, as the script prints it. No other arm.

**On slide:**
G1 on Qbert (PA A3.3 = E1, registered 25 Oct), job 380451, commit a2bcb47.
Score = final_return_mean, mean return over the last 100-episode test (raw game points, higher is better; paper DIAMOND Qbert 4499.3).

| Run | SAVER (labels 0-4) | DIAMOND reproduced |
|---|---|---|
| 0 | 6046.0 | 4538.5 |
| 1 | 4529.5 | 4935.0 |
| 2 | 4904.2 | 4271.5 |
| 3 | 4533.8 | 4038.5 |
| 4 | 4501.0 | 4055.0 |
| Mean (SD) | 4902.9 (660.3) | 4367.7 (376.3) |

Sources: each score's log line is listed in RESULT_g1.md l7-16. Run labels do not pair runs (slide 3).
- G1: difference +535.2 (+12.3%), Welch 95% [-285.4, +1355.8], df 6.4, p 0.1637; exact permutation p 0.1429 over 252 splits.
- Without run 0 (A3.4, sensitivity only): +249.4 (+5.7%), Welch 95% [-221.7, +720.6], p 0.2442; permutation p 0.2698.

**G1: not shown (interval includes 0), outcome 5 in PA A3.9.**
- Lane rule A3.8: CrazyClimber SAVER arms are skipped (none were queued, so nothing was removed).
- Outcome 5 holds whatever G2 and G3 show, so the registered claim "SAVER works on Qbert" cannot be reached in this design.
- Labels 5-29 and the A3.7 arms still run to the end (design is unconditional), and G2, G3, G4 are reported plainly.

**Speaker notes:**
The first gate did not pass. SAVER's five runs average 4902.9 against 4367.7 for plain DIAMOND, 12% higher, but the interval runs from -285 to +1356, so the gain is not shown.

Without run 0, whose score I knew before fixing the design, the gap falls to about 6%.

Not shown is not the same as no effect. Five runs per side can only see large gaps.

Under the plan we registered, this outcome means no new SAVER arms and no second game for SAVER. All 30 Qbert runs still finish, so G2, G3 and the averaged-model comparison will still be reported.

SAVER also costs about 1.94 times the denoiser calls, so even the point estimate is not an equal-compute win.

---

## Slide 6. Why the offline repair ideas kept failing (exploratory)

New since 30 Oct.

**On slide:**
Last offline screen, A15, killed on Qbert DEV by its own rule [saver_atari/RESULT_a15.md l3]. E (reward points, lower is
better):

| Arm | Calls (x DIAMOND) | Qbert E | vs averaged model (WE) |
|---|---|---|---|
| Plain DIAMOND (A) | 1.0x | 0.624 | +31.5% (derived) |
| Averaged model (WE), the bar | 1.0x | 0.475 | (bar) |
| SAVER repair (FL10) | 1.94x | 0.520 | +9.4% (derived) |
| New noise, medoid of 3 (SC3) | 1.94x | 0.632 | +33.0% [+13.0, +60.3] |
| New noise, lowest z of 3 (BZ3) | 1.94x | 0.621 | +30.7% [+12.2, +55.7] |
| h flags, WE repair (HWE) | 1.31x | 0.531 | +11.8% [+4.7, +26.6] |

Raw E [RESULT_a15.md l29-37]; intervals [same file l19-21]; derived % = E_arm / E_WE - 1 on the unrounded means (A 0.62439, FL10 0.51960, WE 0.47485; saver_atari/sf2_reports/sf2_qbert.json mean_E, equal to report_a15.json), no interval.

Root causes [RC l45-89]:
1. The repairs remove the same weight noise the averaged model removes on every frame at 1.0x. FL10 gets 70% of WE's gain
   at 1.94x (derived in RC l48).
2. Most error is left after WE: WE removes 25% / 6.7% / 5.3% of the removable error on Qbert / Boxing / Krull [RC l61].
3. The check ranks windows but not candidates: within-window Spearman of M1 is 0.103 on Qbert, -0.003 on Krull [RC l77].
4. Process: nothing checked an idea's ceiling before building it. Base rate 0 of about 20 variants [RC l146].

New rule, agreed by Khaled 8 Nov [R l180]: every idea gets a 6-line ceiling card first (bar, ceiling, nearest prior
result, minimum detectable effect, odds, compute vs SAVER's 1.94x). Kill on paper if ceiling minus bar is below the MDE
[RC l139-150].

**Speaker notes:**
I ran one more offline screen this week, and all three new repairs lost to the averaged model. That made me stop and look at why every idea since late October has failed.

The answer is in the data we already had. Each idea took the model's own outputs and swapped them in on some frames. The averaged model already removes that same error on every frame, for free. So these ideas had a low ceiling before I built them.

Most of the error is still there after averaging, and it sits at reward events. Redrawing noise does not touch it.

The fix on my side is a written ceiling check before anything gets built. A five-minute CPU job now kills an idea before it costs GPU days.

None of this touches the running agent test. That test asks a different question, about game score.

---

## Slide 7. SF-2: how much room is left above the averaged model (exploratory)

New since 30 Oct. One CPU job, DEV data only [job 380175; saver_atari/RESULT_sf2.md l16].

**On slide:**
Per-window oracle: pick the arm with the lowest E in each window (reads the true return, so not a method). Share = how
much of the gap from WE to the real-frame floor the oracle closes (0% = no better than WE, 100% = floor).

| Oracle set | Qbert mean E | Qbert share | Qbert vs A | Boxing mean E | Boxing share | Boxing vs A |
|---|---|---|---|---|---|---|
| WE alone (reference) | 0.475 | 0% | -24.0% | 0.666 | 0% | -6.7% |
| All 9 saved arms | 0.351 | 27.8% [18.6, 39.7] | -43.8% [-59.1, -27.7] | 0.330 | 50.5% [45.9, 54.5] | -53.7% [-58.2, -48.1] |
| Luck control: best of 3 noise draws {A, SC3, BZ3} (SC3 and BZ3 share their new noise, so a lower bound on luck) | 0.577 | -22.8% [-45.3, -6.4] | -7.6% [-11.6, -3.9] | 0.570 | 14.5% [4.7, 21.7] | -20.2% [-23.0, -17.6] |

Source [RESULT_sf2.md l40-44]. Floor E_real: Qbert 0.029, Boxing 0.001 [l47].

Where WE's gain comes from (Qbert): event windows 51.2% [19.9, 95.9] of the gain on 50.8% of windows, so event-driven vs
even is not shown either way; run 4 alone 48.1% [32.2, 63.9] [RESULT_sf2.md l64, l70].
Luck alone gives about 17% (Qbert) and 38% (Boxing) of the all-arm oracle's gain over A (derived 7.6/43.8, 20.2/53.7); on
Qbert it does not reach WE.

**Speaker notes:**
I wanted to know if any picking rule could still beat the averaged model. The oracle says there is room: picking the best arm per window would close about 28 percent of the remaining gap on Qbert and half on Boxing.

Part of that is luck. Just picking the best of three noise draws from the same model gives 7.6 percent over plain DIAMOND on Qbert, about a sixth of the oracle's gain, and 20 percent on Boxing, about two fifths. On Qbert that luck line does not even reach the averaged model. Two of those draws share their noise, so the real luck share may be larger.

Pickers that only re-mix one model's own outputs are parked for good, so the room on paper does not reopen them, and I am not running GPU oracles for them.

Averaging also helps very unevenly. One Qbert run gives almost half its gain. That makes me careful about what the averaged-model agent runs will show.

---

## Slide 8. One new direction for your approval: check-prioritised training (exploratory)

New since 30 Oct. Needs your OK because it changes "regeneration" in the claim [MP l97] and uses the averaged model as the
base [MP l99].

**On slide:**
Idea (card 2, check-prioritised self-forcing): keep the label-free check, but use it to choose where the world model
trains on its own rollouts. Score replay segments with h on a short imagined rollout; on flagged segments, train the
denoiser with more autoregressive steps, so it learns from contexts made of its own outputs. No regeneration, no extra
network. Imagination stays at 1.0x calls [CC l33-37, l61]. Plain DIAMOND already feeds back one own one-step-denoised
frame per segment (num_autoregressive_steps 1) [code/config/trainer.yaml l84; code/src/models/diffusion/denoiser.py
l95-119].

Ceiling cards (units: points of % change in WE's E, Qbert / Boxing) [CC l104-108]:

| Card | Ceiling minus bar | Minimum detectable effect | Verdict |
|---|---|---|---|
| 1. SF-3, check-prioritised replay of real segments | 1.8 / 17.5 (per-step part of the 40.8 / 48.3 bound; Qbert at most 7.0) | 15.7 / 10.7 | killed on the card |
| 2. Check-prioritised self-forcing | 39.0 / 30.8 (compounding part; 25.0 / 21.9 at interval ends) | 15.7 / 10.7 | passes on paper |
| 3. h as an exploration bonus | 1.8 / 17.5 (per-step part) | 15.7 / 10.7 | killed on the card |

MDE: 80% power, one-sided alpha 0.025 (95% two-sided bound); with the pick rule's 1.0-point margin about 16.7 / 11.7
(derived); no verdict changes [CC l8].
Why the split [CC l14-29; job 380184]: on Qbert, event error in excess of the real-frame error, right after a real frame,
is only 4.4% [-1.6, 13.2] of that excess at steps 8-14. Most Qbert error builds up by drift, and WE drifts as fast as plain
DIAMOND. Data-side ideas (cards 1 and 3) only reach the per-step part; card 2 targets the drift [CC l12, l40-44].
Card 2 in short [CC l39-65]: bar WE E 0.475 on Qbert; odds about 35% that self-forcing at all beats WE by more than the
MDE on Qbert DEV, about 10% that check-prioritised beats uniform self-forcing (judgement, no data). Compute: imagination
1.0x; denoiser training about 1.45x compute per update with 4 steps on 30% of segments (est), plus about +10% for h
scoring (unmeasured).
Plan if approved: rival search first (self-forcing for diffusion world models; does DIAMOND report more autoregressive
steps), build nothing before G1, pilot arms check-prioritised, uniform at matched steps and random-priority, all on base
WE [CC l67-71].

**Speaker notes:**
Two ideas passed their ceiling card at first. Applying the same rule to both leaves one, so I want your view on it before I spend anything.

The check stays at the centre. What changes is what it is used for. Instead of regenerating frames, it tells the world model where to practise on its own rollouts. On Qbert the remaining reward error builds up as the model drifts away from the last real frame, and averaging does nothing about that. Training on its own outputs targets that drift directly.

The first variant, replaying more real data where the check flags, only fixes the per-step part of the error. On Qbert that part is small, so its ceiling falls below what we can detect, and I dropped it on paper.

The ceiling is a loose accounting bound, not an expected gain. My honest odds are about one in three that self-forcing helps at all, and about one in ten that the check-guided version beats plain self-forcing, which is what the claim needs. I would test it offline, and only after G1.

---

## Slide 9. Capacity and dates

New: lane count after this week's 2-GPU conversions.

**On slide:**
| Item | Now | Source |
|---|---|---|
| Long partition | 8 workers, 11 GPUs, 11 lanes running | [R l178, l183] |
| Long partition cap | 8 jobs, 12 GPUs per user | [R l87] |
| CSCC partition | 2 lanes held, idle on Slurm "Priority" since 8 Nov (labels 14, 20 wait) | [R l162, l176, l184] |
| Recent lane speed | 6.5-7.7 epochs/h measured vs 7.1 nominal (92-108%, derived) | measured [R l162, l178]; nominal [MP l420] |
| Whole-run speed so far | 37-57% of nominal per run; 19-28% on 29 Oct to 6 Nov | [MP l422-426] |
| Full Qbert gate | about 12 Dec at 50% speed, 18 Dec at 43% (10-12 lanes) | [MP l469] |
| Budget to 21 Dec | 254 GPU-days at 50%; the 30 Qbert runs need 154 | [MP l439, l445] |

**Speaker notes:**
We now run eleven lanes on the long partition. That uses all 8 jobs the per-user cap allows, and 11 of its 12 GPUs. The two CSCC lanes are allocated but have been waiting on priority since Saturday.

Speed has been normal since the conversions, close to 7 epochs an hour per lane. Over whole runs it was much lower because of the freezes on 5 and 6 Nov, whose cause we still don't know.

At half speed the full Qbert answer comes around 12 December. More GPUs would bring that forward and would let the second game finish before the January deadline.

---

## Slide 10. Rivals and the name

New: the 8-9 Nov re-search [LIT l43-100]. Exploratory, one pass.

**On slide:**
No paper found does a label-free check plus regeneration inside a pixel diffusion world model to raise RL agent score
[LIT l84]. Closest, highest risk first [LIT l85]:

| Paper | What it does | Gap we keep | Read depth |
|---|---|---|---|
| LP-DreamerV3, TMLR 2026 (openreview VLIzLK3CfR) | Flags anomalies in the world model, rejects some value updates; Atari100k human-normalised mean +9%, median +6% over DreamerV3 | Latent model; rejects, does not regenerate | snippet [LIT l72] |
| Proprio, arXiv 2605.28230 | Video generator scores its own outputs from the flow residual, refines by best-of-N, no extra network | No actions, no agent, no game score | abstract [LIT l67] |
| WorldCache, arXiv 2603.06331 | Same denoising-path signal, used to save compute (up to 3.7x faster) | Spends less where we spend more; no agent | full text [LIT l68] |
| arXiv 2609.13257 | Selectors fail to capture sampling headroom in video world models | A warning; G3 tests it | abstract [LIT l73] |

Not on the slide until read: openreview BxKtDd0pY8 (self-verifying diffusion, images), no page fetched [LIT l66].

Name: "SAVER" is taken at least 10 times; SAVeR (ACL 2026) has the same check-and-repair pattern [MP l135].
Proposal: **DreamCheck** (0 arXiv titles; a Spanish company uses the name), backups SAVER-WM, VeriDream. Dropped:
Redraft, Loupe, SAVE [LIT l93-99]. Code and run labels keep "saver" inside the project [MP l153].

**Speaker notes:**
I searched again for anyone who has done this. Nobody has done exactly this, but the neighbours are close.

The paper to worry about is LP-DreamerV3. It flags bad imagined states and improves Atari 100k score. It rejects instead of regenerating, in a latent model. I have only read a snippet, so I will read it in full before we submit anything.

Proprio already scores a video model's own outputs from its flow residual with no extra network, and WorldCache uses the same denoising-path signal. So we should not claim the check or "no extra network" as new. What is left is the agent score at matched compute, which is what G1 to G3 test.

For the name I suggest DreamCheck. It is clear in ML. SAVER sounds like SAVeR at ACL, which does almost the same thing for language agents.

---

## Slide 11. Framework figure, first sketch (you asked for a standard figure)

New. First version for S28 [MP l615]; text description for drawing. Components are Check, Flag, Repair, never "steps"
[MP l608].

**On slide (figure spec, boxes and arrows):**
Left to right, the standard DIAMOND loop in grey, our parts in one colour:
1. Box "Atari environment (100k real steps)". Arrow "policy acts" in, arrow "frames, actions, rewards" out to:
2. Box "Replay buffer". Arrow "sampled segments" to:
3. Box "World model training": inner boxes "Denoiser D (diffusion, conditioned on the last 4 frames and actions)"
   [code/config/agent/default.yaml l10] and "Reward/termination model (LSTM)". Arrow "saved checkpoints" down to:
4. Box "Checkpoint store (2 newest)" [code_saver/src/saver_sampler.py l33; MP l310].
5. Large box "Imagination: 32 rollouts x 15 steps from real start frames" [PA l113]. Inside, per imagined step:
   - grey: "3 denoising steps from noise x0" [code/config/trainer.yaml l72]
   - coloured "Check": z = mean squared change of the clean-frame estimate between denoising steps 1 and 2, already
     computed, no extra call [saver_sampler.py l2, l49]
   - coloured "Flag": top 10 of 32 frames by z [saver_sampler.py l17, l70-72]
   - coloured "Repair": rerun the 3 steps from the same x0 with the per-step average of the current D and the 2 checkpoints
     [saver_sampler.py l51-56, l73]; dashed arrow from box 4 into Repair
   - arrow "repaired frame goes back into the context and to the reward model" [saver_sampler.py l73-75]
6. Box "Actor-critic update" fed by box 5. Arrow "updated policy" back to box 1.
Footnote on the figure: "Check, Flag, Repair run only during agent training (from epoch 7). The agent never calls the
world model when it plays." [MP l104, l310]

**Speaker notes:**
This is the first sketch of the figure you asked for. It is the DIAMOND loop as in their paper, with our three parts drawn in one colour inside the imagination box.

One sentence per component. Check scores a frame from how much the clean estimate moves between denoising steps. Flag picks the worst ten of the 32 frames. Repair redraws those frames from the same noise, using the current model averaged with its two newest checkpoints.

If you can tell what changed from DIAMOND by looking at this one figure, the figure works. Please tell me if it does not.

---

## Slide 12. What I need from you

**On slide:**
0. After G1 (slide 5): what should the paper claim? Options to discuss: (a) report the 30-run test plainly as a careful
   negative or small-effect result with the check's offline evidence; (b) move the check to training (slide 8, needs a
   new pre-registered test); (c) both. A new arm on these games needs a dated amendment written before its runs.
1. Name and title: DreamCheck (backup SAVER-WM) and "Self-Verifying and Repairing Diffusion World Models", without
   "Test-Time" [LIT l100; MP l152].
2. Venue and plan: ICML 2027 main track, deadline estimated 22 Jan 2027 AoE, and the master plan of 6 Nov [MP l603].
3. Check-prioritised self-forcing (slide 8): may I run an offline pilot after G1? It moves the check from "regenerate" to "train where the check
   flags".
4. Averaged-model agent arm (labels 30-34, 1.0x compute) as a matched-compute baseline beside SAVER [MP l273; PA l111-112].
5. GPUs: any way to get more lanes or CSCC priority? Every extra lane brings the Qbert answer forward (slide 9).

**Speaker notes:**
The first question matters most now. G1 did not pass, so "SAVER raises agent score on Qbert" cannot be the headline. I want your view on which story the paper should tell before I spend more GPU time.

The name also matters this week, because the paper skeleton starts on 27 November.

On the third one: the check stays the core of the work. I only want your OK to test using it for training instead of regeneration, offline first, and only after Monday's gate.

The averaged model is the strongest offline result we have, at no extra compute. Running it as an agent baseline answers your question from last time, whether the three checkpoints are the real source of the gain.
