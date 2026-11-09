# RESULT A16: can a label-free signal find the bad imagined step? (exploratory, report-only)
**Verdict: PASS on DEV and on the fresh block (Qbert H16a-c, Holm). Offline proxy only; not an agent-score claim.**
Plan: saver_atari/PLAN.md A16 (commit 5ae6d5b, filed before any run). DEV job 381249 (commit f5fa560, a16_steploc.py 82d52a77),
log joblogs/a16_dev_381249.out. Pick committed d8a8e70 before the fresh block exists. Fresh block: data job 381251, read job 381253 (done, PASS).
Unit: per-step critic-target error |G_k - T_k| on the A15 DEV npz, base WE, sign-clipped reward points, lower is better. Change vs WE in %
(negative = less error); hierarchical bootstrap 95%, 4000 draws. MDE 17.0 points Qbert, 9.7 Boxing. Critic-target error is not agent score.

## DEV (Qbert, 5 runs x 640 windows, 15 steps)
Sanity PASS: HWE vs WE +11.8% [+4.7, +26.6] (Qbert), +3.5% (Boxing) repeat report_a15.json; h card lines repeat job 381111.

| Signal (cost) | within-k AUROC (0.5 = chance) | error share on top 31% of steps (random 0.305) | card 5 mask 31%: error vs WE |
|---|---|---|---|
| h, current check (1.0x) | 0.561 | 0.379 | -10.1% [-25.4, +2.3] |
| z, M1 (1.0x) | 0.643 | 0.498 | -27.3% [-45.5, -11.8] |
| zfut, z summed forward (1.0x) | 0.683 | 0.483 | -25.1% [-36.1, -14.4] |
| dV, two-model value gap (2.0x) | 0.721 | 0.569 | -37.6% [-50.1, -28.1] |
| **dG, two-model return gap (2.0x)** | **0.752** | **0.614** | **-44.1% [-59.2, -30.6]** |
| step index (reference) | 0.492 | 0.346 | n/a |
| oracle (reference) | 1.000 | 0.915 | n/a |

- Pick (rule in A16): dG at 31%, card 5 (flag-and-mask). Vs random at 31%: -44.5% [-59.6, -30.7]; vs step index: -41.0% [-56.8, -26.8].
  All 5 runs below 0 (-36.7, -59.2, -30.6, -37.5, -54.0). 17 (signal, rate, card) cells were eligible; best-of-many on DEV is optimistic.
- dG = |G^A_k - G^WE_k|: lambda-returns of a second plain rollout with the current denoiser (A) vs the weight-averaged one (WE), same context
  and noise, expected rewards, each on its own critic values. No labels, no extra trained network; one extra rollout (2.0x vs SAVER 1.94x).
- Boxing DEV (decides nothing): dG card 5 at 31% -27.6% [-57.1, -14.0]; within-k AUROC 0.767.
- Reading: h finds bad windows but not bad steps (0.561), as cards 4-5 said. Step-level error is findable without labels: where two cheap
  model variants disagree on the return. Even z (M1, 1.0x) localises better than h.

## Limits
Card 5 drops 31% of critic targets and does not charge for the lost data. Epoch-1000 agent only, no training feedback. Lower target error
is not a better agent. Prior art (docs/LITERATURE_20261104.md, 9 Nov): partially covered, not scooped; mask shape = M2AC (NeurIPS 2020),
signal close to STEVE; the delta is the free second model (weight average of the same model), in pixel diffusion imagination.

## Fresh block (confirmation, pick frozen in d8a8e70): PASS
Data job 381251 (eval_a15.py `run` unchanged, seed 20266701, out/{qbert,boxing}_a15fresh, done 15:04), read job 381253 (commit 9f31ffa,
a16_steploc.py 82d52a77, a16_pick.json 03a5bfc0), log joblogs/a16_read_381253.out. Bar: WE per-target error 0.696 Qbert, 0.828 Boxing.

| Qbert fresh, dG mask 31% (card 5) | change in per-target error | per run (5) | one-sided p |
|---|---|---|---|
| H16a vs WE | -50.9% [-66.3, -37.2] | -47.8 -67.3 -47.8 -67.9 -31.2 | < 0.00025 |
| H16b vs random 31% | -49.8% [-65.3, -36.0] | -45.8 -65.8 -46.1 -68.3 -30.5 | < 0.00025 |
| H16c vs step index 31% | -48.2% [-64.5, -33.7] | -45.7 -64.4 -44.8 -67.0 -27.5 | < 0.00025 |

Holm rejects all three: **PASS**. dG within-k AUROC 0.772, within-window 0.707 [0.681, 0.729]; error share on the top 31% 0.661 (DEV 0.614).
Other rates (reported): mask 10% -31.8% [-48.1, -19.3], 5% -23.0%, 2% -12.6%. Card 4 (restart) at 31%: -45.3% [-59.8, -32.1], DIAMOND loop -41.0%.
Boxing fresh (decides nothing): mask 31% -25.3% [-54.6, -11.5]; Holm also rejects all three.
Reading: the DEV effect replicates on never-used data and is larger, not smaller. It is still an offline proxy: critic-target error of the
epoch-1000 agent, with 31% of targets dropped and not charged. Whether it raises agent score needs agent runs (new amendment, Prof. Shen first).
