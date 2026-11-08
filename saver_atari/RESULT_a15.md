# A15 result: three new repairs screened offline (DEV only), 8 Nov 2026

**Verdict: killed on Qbert DEV by the pre-registered rule.** None of SC3, BZ3, HWE beat WE (the averaged model, 1.0x compute); all three
made the return error E worse. No fresh block was run. Report-only for agent runs: nothing changes a gate, label or the queue.

Run record: job 378821 (gpu-02, 03:45-04:52 8 Nov), code `khaled_backup/.../saver_atari/eval_a15.py` (sha256 3f2876ae...) and `job_a15.sh`
(sha256 1d9dc969...), filed in PLAN.md A15 + A15.1 (git 63286ff, 5cea165) before submission. Seed 20266301 + 1000 p. 5 finished runs per
game, final checkpoints (1000, 995, 990), 640 windows per run, H 15. Outputs `out/qbert_a15dev/` and `out/boxing_a15dev/` (report_a15.json,
a15_config.json, run0-4.npz). Log `/nfs-stor/zhiqiang.shen/khaled_backup/a15_378821.out` (0 Traceback/Error lines).

Scales. **E** = |imagined lambda-return - real lambda-return| per window, in sign-clipped reward points, lower is better; E_real (reward
head on real frames) is the floor. **LPIPS** (AlexNet) to the true frame, 0 = identical. **Change** = sum E_x / sum E_y - 1, 95%
hierarchical bootstrap (runs, then episodes, 4000 draws). Calls = denoiser calls per imagined frame (plain DIAMOND 3.0 = 1.0x).

## Pick rule (Qbert DEV): eligible needs E vs WE upper bound <= -1.0%

| Idea | Calls (x DIAMOND) | Mean E | E vs WE, 95% | Eligible |
|---|---|---|---|---|
| SC3 (medoid of 3 new-noise samples) | 5.81 (1.94x) | 0.632 | +33.0% [+13.0, +60.3] | no |
| BZ3 (lowest-z of the same 3) | 5.81 (1.94x) | 0.621 | +30.7% [+12.2, +55.7] | no |
| HWE (h flags, WE repair) | 3.94 (1.31x) | 0.531 | +11.8% [+4.7, +26.6] | no |

Sanity held (E_real 0.029 < E of A 0.624; step-0 z identical across arms). Every idea is worse than WE, with intervals above 0.

## All arms, mean E (raw) and LPIPS

| Arm | Calls | Qbert E | Qbert LPIPS | Boxing E | Boxing LPIPS |
|---|---|---|---|---|---|
| A (plain DIAMOND) | 3.00 | 0.624 | 0.00470 | 0.714 | 0.0250 |
| WE (averaged model) | 3.00 | **0.475** | 0.00360 | **0.666** | 0.0238 |
| FL10 (SAVER repair) | 5.81 | 0.520 | 0.00366 | 0.691 | 0.0245 |
| RND10 | 5.81 | 0.613 | 0.00441 | 0.713 | 0.0248 |
| WE_RND10 | 5.81 | 0.482 | 0.00357 | 0.668 | 0.0239 |
| RND10_WE | 3.94 | 0.609 | 0.00422 | 0.703 | 0.0247 |
| SC3 | 5.81 | 0.632 | 0.00474 | 0.712 | 0.0252 |
| BZ3 | 5.81 | 0.621 | 0.00479 | 0.720 | 0.0252 |
| HWE | 3.94 | 0.531 | 0.00384 | 0.689 | 0.0245 |
| E_real (floor) | - | 0.029 | - | 0.001 | - |

## Reported comparisons on E (decide nothing)

| Comparison | Qbert | Boxing |
|---|---|---|
| WE vs A | -24.0% [-36.9, -10.2] | -6.7% [-17.0, +2.4] |
| FL10 vs A | -16.8% [-30.4, -2.5] | -3.2% [-9.5, +3.4] |
| FL10 vs RND10 (does the check matter?) | -15.3% [-28.1, -3.0] | -3.0% [-8.5, +3.0] |
| HWE vs RND10_WE (h flags vs random, same WE repair) | -12.8% [-27.2, +1.3] | -1.9% [-11.2, +3.8] |
| SC3 vs A | +1.1% [-1.0, +4.0] | - |
| BZ3 vs A | -0.6% [-4.0, +3.5] | - |
| SC3 / BZ3 / HWE vs WE (Boxing) | - | +6.9% / +8.1% / +3.5%, all intervals include 0 |

Event-window AUROC (label = top 30% imagined reward error per run, event windows only; Qbert 50.8% of windows, Boxing 92.4%):
Qbert h 0.907 [0.874, 0.940], M1 0.768 [0.726, 0.804] on base A; Boxing h 0.763 [0.663, 0.849], M1 0.725 [0.674, 0.780].

## What it means (exploratory)

1. **New noise from the same model does not help.** SC3 and BZ3 are no better than plain DIAMOND (SC3 vs A +1.1%, BZ3 -0.6%). With A15.1
   they sample from the current denoiser only, so picking among 3 draws of the same model finds no better frame. The gain in FL10 comes
   from averaging denoisers, not from redrawing.
2. **The averaged model stays the strongest single change**, at 1.0x compute: lowest E in both games, again (as A10-A13).
3. **The check carries signal.** FL10 beats random flags on Qbert (-15.3%, interval below 0), and h is the stronger detector (event
   AUROC 0.907 vs 0.768). But repairing 10 of 32 frames, even with WE, loses to applying WE to every frame.
4. Limit: final checkpoints only, so this does not test a model still in training (the agent runs do).

Consequence: no agent amendment. Supports the open item "agent test of WE" (TODO; Averaged-model labels 30-34 are already queued, A3.7).
