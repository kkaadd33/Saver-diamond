# R6: do the arm code trees train exactly like the official DIAMOND code when every arm is off?

Audit item R6 (docs/plan_20261127/PUBLICATION_AUDIT.md). Written 7 Dec 2026. Code check only: no agent score was read or produced
(the runs below are 3-epoch CPU runs of an untrained agent). Not a pre-registered test; it checks the code, not the method.

- Jobs (all cscc-cpu-p, account cscc-users, no GPU): 462514 and 462556 diff audit and tree copies (job_r6_diff.sh; 462556 is the
  final version and adds the 06 Nov build); 462527 dry run, failed (harness bug, below); 462534 and 462557 dry runs, passed;
  **462568 the real run** (cn-03, AMD EPYC 7742, 4 torch threads, 8 variants, 40 min); commit job in docs/RUNS.md.
- Official code: `code/` at commit 5bcd1599755b4f2fae8e5e079e02f0728e174965, no tracked changes (`git status`, job 462556).
- Arm code (not git commits; identified by the src hash that docs/manifests records at every job start):
  - `code_saver2.20261109161851` = ok_dgmask = ok_averaged = ok_rndmask, src hash 4f5f167953a27f34 (matches docs/code_saver2_sha256.txt);
  - `code_saver2.20261106230022`, src hash a87e62af3c71e19b;
  - `code_saver/` (project commit df4b9ab, 6 Nov), src hash 0050f61a8b2558e8.
  Both code_saver2 builds are `code_saver/` plus `code_saver2_changes/`. The full content of every tree relative to 5bcd159 is in
  saver_atari/r6_equiv/diff_official_vs_*.txt (committed with this file).
- Script sha256 (as run in 462568): r6_run.py 563176840f714140fcdcacf53e28cd88d682177fb20b73d764d77f097525e2bf,
  r6_compare.py 1d3ddaec72cbf56b312e0001211130711eecc5cb557b8247dd4b71f653c99e95,
  job_r6_equiv.sh 59774af1af5195d95e88e6bb27bb90f11b32f08817522ad397178b0c2c04b5c5,
  job_r6_diff.sh f4ff76654ba1cfd143c2e1f21f229518e611adffee2bf13391fdd1163888f936 (job_r6_commit.sh: printed in its own job log).
- Environment: torch 2.4.1+cu121, gymnasium 0.29.1, ale_py 0.9.0, hydra 1.3.0, numpy 1.26.0; the same interpreter
  (khaled_backup/data/envs/diamond_atari) that job_atari.sh (baseline) and job_arms.sh / job_saver_agent.sh (arms) use. Its newest
  package directory is dated 19 Oct 2026, so no package was installed after the baseline runs started.

**Verdict: equivalent.** With every arm off, all three arm trees train bit-for-bit like the official code: no difference in any logged loss, parameter, optimiser state, LR schedule, collected episode or evaluation episode over 3 epochs. The Averaged arm also trains bit-for-bit the same on both code_saver2 builds.

## 1. Which code each run used (docs/manifests, no run folder opened)

| Runs | Code at fresh start | src hash (every start and resume line) |
|---|---|---|
| Reproduced DIAMOND (job_atari.sh) | `code/` 5bcd159 | not in manifests; `code/` unchanged since 19 Oct (git clean) |
| Qbert Averaged 30-38, 130-134 | code_saver2.20261106230022 | a87e62af (54 lines) |
| Qbert Averaged 39, Krull Averaged 30-32, all dG mask and random mask labels (Qbert, Krull, new games) | code_saver2.20261109161851 | 4f5f1679 (145 lines) |
| SAVER 0-9, random flags 10-19, 6 steps 20-29, More imagination 80-84 | code_saver/ | 0050f61a (190 lines, Qbert 5-29 and 80-84; 0-4 have no manifest; job_saver_agent.sh hashes code_saver/src at each start, not the run's copy) |

199 hash lines across 53 Averaged/dG/random-mask manifests give only these two code_saver2 hashes. Each run's own src copy (resume
lines) has the hash of the build it started from. Qbert 39 had two early starts on the 06 Nov build that died before their first save.
Its real start (27 Nov) is on the 09 Nov build.

## 2. Diff audit: every change vs 5bcd159, and what it does with arms off

Arms off means SAVER_ARM unset, SAVER_IMAGINATION=0 and SAVER_RANDOM_FLAGS unset. There are no changes in config/, scripts/, data/,
models/diffusion/, models/rew_end_model.py, agent.py, utils.py, main.py or coroutines/collector.py. So config defaults, seeding (both
trees ignore common.seed and call set_seed(torch.seed())), data sampling, the denoiser and reward/termination losses, the optimisers,
the LR schedules, checkpointing and evaluation (collect_test, final_return_mean) are the same code.

| File (tree) | Change | With arms off | Can it affect training? |
|---|---|---|---|
| envs/world_model_env.py (all 3) | sampler chosen from env vars; 09 Nov also adds a shadow sampler for dgmask, an `info` line moved, a `tau` passthrough and the arm-h entropy method | plain `DiffusionSampler`, `shadow = None`, no `tau` key; the same calls in the same order | No. No extra RNG draw or tensor op on the main path |
| models/actor_critic.py (both code_saver2) | `infos` kept; `compute_lambda_returns(..., tau=None, clip=True)`; `loss_mask` (09 Nov) | `tau=None` and `clip=True` give the original formula; `loss_mask` returns `(None, {})`, so the original `.mean()` / `mse_loss` losses apply | No |
| coroutines/env_loop.py (09 Nov) | shadow critic state for dgmask | 3 lines run: `getattr(env, "shadow", None)`, `zeros_like` and `ones`. No RNG draw | No. On the real Atari env, gymnasium 0.29.1 prints a deprecation warning for `env.shadow` (log noise only) |
| trainer.py (both code_saver2) | stores `self._rl_env` (private, so not saved in the checkpoint); calls `sampler.refresh()` before the actor-critic phase for averaged (06 Nov) or averaged/dgmask/rndmask (09 Nov) | refresh not called | No |
| saver_sampler.py (new), tests/test_arms.py (new), .built | SAVER, Averaged and mask samplers; unit tests; build stamp | not imported (checked: `saver_sampler` absent from sys.modules) | No |

The 06 Nov to 09 Nov changes (diff_saver2_1106_vs_saver2.txt) only add the dgmask/rndmask paths. For SAVER_ARM=averaged, both builds
build AveragedSampler, call refresh at the same point, and use the unmasked loss.

## 3. Numerical check (job 462568)

Each variant runs its tree's own `src/main.py` and Trainer, with no change to the training code, in its own process on the same node
and thread count. The harness (r6_equiv/r6_run.py) only fixes the seed (torch.seed() returns 1234) and records data. Config: Qbert,
CPU, batch 8 for all three models, initial collection of 200 steps, then 2 collection epochs + 1 final epoch (3 epochs). Updates per
model: 4 in epoch 1, then 2 per epoch, so 8 updates each for the denoiser, the reward/termination model and the actor-critic.
Evaluation and a 1-episode test collection run every epoch, and a final 1-episode collection at the end. compile_wm=False,
num_batches_to_preload=16, a checkpoint every epoch, PYTHONHASHSEED=0. The comparison covers 79 log rows (377 values: every loss,
grad norm, LR, collection and test metric) and a digest of the full trainer state after epoch 0, 1, 2 and 3 (all weights, Adam
moments, LR schedules, counters, dataset index). It also covers full-precision max |diff| of the saved weights per epoch and of the
final state.pt, and every collected train and test episode (obs, act, rew, end, trunc).

| Variant | Compared with | Result |
|---|---|---|
| official_b (code/ again) | official_a | bitwise identical (determinism control) |
| saver2_off (09 Nov build, arms off) | official_a | **bitwise identical**: 0 of 377 values differ, 0 state entries differ, max abs diff 0.0 in all components, 6 train + 1 test episodes identical |
| saver2_1106_off (06 Nov build, arms off) | official_a | **bitwise identical** (same counts) |
| saver1_off (code_saver/, SAVER_IMAGINATION=0) | official_a | **bitwise identical** (same counts) |
| saver2_1106_averaged | saver2_averaged (both SAVER_ARM=averaged; the average used real epoch snapshots) | **bitwise identical** |
| saver2_rndmask (positive control) | official_a | differs, as it must. The first difference is the actor-critic weights after epoch 1 (max abs 7.7e-6). After epoch 1, the denoiser and reward/termination weights and optimiser states are still bit-identical. Later epochs differ everywhere, because the changed policy collects different data |

The positive control shows that the check sees a real arm, and that the arm first acts where it should (the actor-critic loss).
Tolerance for "equivalent within tolerance" was atol 1e-6 + rtol 1e-5. It was not needed: every arms-off result is exact.

Debugging note: the first dry run (462527) failed because the harness imported main.py as a module, which makes Hydra look for
`config` as a Python package. It was fixed by running main.py as `__main__` (runpy), as `python src/main.py` does. The training code
did not change.

## 4. What this does not cover

- GPU arithmetic and the compiled world model (compile_wm=True on GPU) were not run. With arms off, the compiled functions
  (`predict_next_obs`, `predict_rew_end`) and the sampler class they call are the same in both trees, so this does not depend on the code.
- 3 short epochs at batch 8. Every line that differs between the trees ran in this check (sampler choice, env loop, loss, trainer
  hook). A path that runs only later in a long run would have to sit in unchanged code.
- R6 is about the code, and the code is now cleared. Two other confounds remain open, unchanged: mixed GPU types (R13), and baseline
  runs made in October vs arm runs in November-December on a shared cluster.

## 5. Two things to fix or reword

1. `code_saver2_changes/` was never committed. The top-level .gitignore pattern `code_saver2*` also matches it. The method code is
   pinned today only by docs/code_saver2_sha256.txt, the manifests and the diff files committed with this result. Fix: add
   `!code_saver2_changes/` to .gitignore and commit the folder (5 files) before the paper's code release.
2. docs/TODO.md (R6 line) says "all three arms on the same code". That is not literally true: Qbert Averaged 30-38 and 130-134 ran on
   the 06 Nov build, and dG mask and random mask ran on the 09 Nov build. The check above shows that this does not matter: the Averaged
   arm trains bit-identically on both builds. So G5 and G6 are not confounded by code. Suggested wording: "all three arms train
   bit-identically on both code_saver2 builds (RESULT_r6_equivalence.md)".
