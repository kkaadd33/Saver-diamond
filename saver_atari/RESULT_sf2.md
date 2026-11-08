# SF-2 result: window-level E oracle and where WE's gain comes from (exploratory), 8 Nov 2026

**Verdict: the SF-2 kill rule does not fire. A per-window oracle over the saved arms removes 27.8% [18.6, 39.7] of WE's
remaining error on Qbert and 50.5% [45.9, 54.5] on Boxing, well above the ~10% bar. Luck alone (best of A/SC3/BZ3 per window) gives -7.6% vs A on Qbert (about 17% of the all-arm oracle's -43.8%, derived 7.6/43.8) and -20.2% on Boxing (about 38% of -53.7%, derived); on Qbert it does not reach WE (share -22.8% [-45.3, -6.4]). SC3 and BZ3 share their 3 new noises (correlated draws, so a lower bound on luck), and the luck set is built on base A, so it does not measure noise in the room above WE.
A picker idea would have to beat that luck oracle, and pickers over one run's own outputs are parked (PF-2, docs/TODO.md l99).
On Qbert, point estimates put WE's gain evenly across windows (51.2% of the gain on 50.8% of windows), but the interval [19.9, 95.9] cannot separate event-driven from even: not shown either way.
WE's gain is uneven across runs: about half from one run on Qbert (run 4, 48.1% [32.2, 63.9]) and most from one run on Boxing (run 2, 79.5% [51.0, 149.8]), but Boxing's total gain is not shown.**

Exploratory, report-only. Decides nothing, changes no gate, label or queue. DEV data only (A15 DEV npz). Wording of the verdict, note 3, section (b) and "What it means" corrected 9 Nov 2026 after review; no number changed.

Rule from docs/ROOT_CAUSE_IDEAS_20261108.md SF-2 (lines 179-187): if (E_WE - E_oracle) / (E_WE - E_real) is under about
10%, no picker among these arms can matter.

## Run record

- Job 380175 (cscc-cpu-p, finished 8 Nov ~23:50 GST), log `/nfs-stor/zhiqiang.shen/khaled_work/joblogs/sf2_380175.out` (exit 0,
  0 Traceback lines). Git commit 9d72452 (working tree; sf2 files not yet committed).
- Code `saver_atari/sf2_oracle.py` sha256 011029a698887eee5be2369a73f8e0b3282eb10f1538783c0788d503d1e1ca07;
  `saver_atari/job_sf2.sh` sha256 aee9e8186104a5ebbabc887b747510698cf681a83de4bc965b824203205f62d5.
- Earlier job 380157 (script sha256 0267bd4f..., no luck control) gave the same numbers for every shared output.
- Data: `khaled_backup/data/research/diamond_repro_20261019/saver_atari/out/{qbert,boxing}_a15dev/run0-4.npz` (sha256 in the log
  lines 4-13) and `report_a15.json`. 5 runs x 640 windows = 3200 windows per game, H 15.
- Bootstrap: hierarchical (runs, then episodes), 4000 draws, seed 20261108 (as eval_a15). Per-run shares: episodes resampled
  within each run, all 5 runs kept, seed 20261109.
- E, E_real, event label copied from eval_a15.a15 / eval_a13.err / eval_a12.ret. Event window = any nonzero true reward in
  the 15 steps (eval_a15 `ev`).
- Outputs: `saver_atari/sf2_reports/sf2_qbert.json`, `sf2_boxing.json`.

**Sanity: PASS in both games** (log lines 14 and 398). Mean E of all 9 arms, E_real, window count and event share equal
report_a15.json to 1e-9. Qbert A 0.6244 / WE 0.4748 (RESULT_a15: 0.624 / 0.475); Boxing A 0.7140 / WE 0.6660 (0.714 / 0.666).

Scales. **E** = |imagined lambda-return - real lambda-return| per window, sign-clipped reward points, lower is better.
**Share** = (E_WE - E_oracle) / (E_WE - E_real): 0% = oracle no better than WE, 100% = oracle reaches the real-frame floor.
**vs A / vs WE** = sum E_oracle / sum E_arm - 1. 95% intervals in brackets.

## (a) Window-level oracle (lowest E per window)

| Oracle set | Qbert mean E | Qbert share | Qbert vs A | Boxing mean E | Boxing share | Boxing vs A |
|---|---|---|---|---|---|---|
| WE (reference) | 0.475 | 0% | -24.0% | 0.666 | 0% | -6.7% |
| All 9 arms | 0.351 | **27.8% [18.6, 39.7]** | -43.8% [-59.1, -27.7] | 0.330 | **50.5% [45.9, 54.5]** | -53.7% [-58.2, -48.1] |
| Arms at <= 1.94x calls | 0.351 | 27.8% [18.6, 39.7] | same | 0.330 | 50.5% [45.9, 54.5] | same |
| {A, WE} only | 0.398 | 17.3% [9.8, 27.2] | -36.3% [-51.5, -20.1] | 0.484 | 27.4% [23.7, 30.7] | -32.3% [-37.4, -27.5] |
| Luck control {A, SC3, BZ3} | 0.577 | -22.8% [-45.3, -6.4] | -7.6% [-11.6, -3.9] | 0.570 | 14.5% [4.7, 21.7] | -20.2% [-23.0, -17.6] |

Sources: sf2_qbert.json / sf2_boxing.json `oracle.<set>.{mean_E_oracle,share,oracle_vs_A}`; log lines 15-18, 399-402.
WE vs A from RESULT_a15.md. E_real: Qbert 0.029, Boxing 0.001.

Notes.
1. Every saved arm costs at most 1.94x (5.81 calls per frame), so the cost cap changes nothing. The oracle itself is not a
   method: running all 9 arms costs 14.3x, and it reads the true return.
2. No single arm dominates: on Qbert the oracle picks WE in 19.7% of windows, WE_RND10 15.9%, A 12.0%, the rest 6.6-10.3%
   (`oracle.all_arms.pick_freq`).
3. Luck. SC3 and BZ3 are the same denoiser as A with 10 of 32 frames redrawn from new noise; they share the same 3 new noises and differ only in which sample they keep (a15_code/eval_a15.py l9-10, l44-48), so they are correlated draws and the luck oracle is a lower bound on luck. The best of those 3 per window
   gives -7.6% vs A (Qbert, about 17% of the all-arm oracle's -43.8%) and -20.2% (Boxing, about 38% of -53.7%) (derived). Their label-free picks gained nothing (SC3 +1.1%, BZ3 -0.6% vs A, RESULT_a15). On Qbert luck alone does not reach WE (share -22.8% [-45.3, -6.4]).
   So part of every oracle number above is noise in E that no check has found yet. On Boxing the luck point estimate (14.5%) is above the 10% bar, but its interval [4.7, 21.7] spans it.

## (b) Where WE's gain over A comes from

Gain = sum over windows of (E_A - E_WE). Qbert 478.5 (0.150 per window), Boxing 153.8 (0.048 per window). `we_gain` in the JSONs.

| Split | Qbert share of gain | Boxing share of gain |
|---|---|---|
| Event windows (Qbert 50.8% of windows, Boxing 92.4%) | 51.2% [19.9, 95.9] | 97.3% [-5.5, 198.2] |
| Non-event windows | 48.8% [4.1, 80.1] | 2.7% [-98.2, 105.5] |
| Run 0 | 21.1% [7.7, 35.1] | -3.8% [-55.3, 21.0] |
| Run 1 | 11.4% [4.3, 20.5] | -13.4% [-71.4, 13.8] |
| Run 2 | 7.3% [-0.8, 15.9] | **79.5% [51.0, 149.8]** |
| Run 3 | 12.1% [4.2, 21.7] | 8.8% [-5.6, 26.0] |
| Run 4 | **48.1% [32.2, 63.9]** | 28.8% [13.5, 61.6] |

Per-window gain on Qbert: event 0.151 [0.062, 0.270] vs non-event 0.148 [0.009, 0.403]. WE vs A relative change: event
-20.6% [-35.3, -9.1], non-event -28.9% [-48.4, -3.1]; no event/non-event difference interval was computed, so no difference is shown either way. Boxing WE vs A per run: runs 0 and 1 show no gain (+1.1% [-7.3, +10.1], +3.2% [-3.9, +10.8], intervals include 0),
run 2 -18.0% [-23.8, -12.1]. Boxing shares are unstable because the total gain's interval includes 0 (-6.7% [-17.0, +2.4]).

## What it means (exploratory)

1. SF-2 (a) does not rule pickers out: it leaves room on paper. But pickers over one run's own outputs (including the
   per-frame-flag and single-checkpoint GPU oracles) are parked under PF-2 (docs/ROOT_CAUSE_IDEAS_20261108.md l152-155; docs/TODO.md l99), so no GPU oracle is run for them.
2. Any picker card would have to state its gain over the luck oracle, not over A: luck alone is about 17% (Qbert) and 38% (Boxing) of the all-arm oracle's gain over A, a lower bound because SC3 and BZ3 share their noise.
3. On Qbert no event/non-event difference is shown: per-window gain 0.151 [0.062, 0.270] vs 0.148 [0.009, 0.403], event share of gain 51.2% [19.9, 95.9] on 50.8% of windows. WE helps runs
   unevenly (Qbert run 4 48.1% [32.2, 63.9]; Boxing run 2 79.5% [51.0, 149.8], but Boxing's total gain is not shown), so WE's agent effect may vary a lot by seed.
