# DIAMOND reproduction on Atari 100k Boxing (pre-registered 19 Oct 2026, before any run)

Request: Prof. Shen, meeting 18/19 Oct 2026: before new SAVER work, show that our DIAMOND training reproduces
the paper's reported result on a benchmark the paper used.

## What is run
- Code: official DIAMOND (github.com/eloialonso/diamond), commit 5bcd159, cloned unchanged into code/.
- Config: paper hyperparameters (config/trainer.yaml, config/env/atari.yaml, config/agent/default.yaml), unchanged.
  Only overrides: env.train.id=BoxingNoFrameskip-v4, common.devices=0, common.seed=<seed>, hydra.run.dir=<run dir>,
  wandb.mode=offline (local logging only; no effect on training).
- Environment: envs/diamond_atari, Python 3.10, exact pins of code/requirements.txt (torch 2.4.1, gymnasium 0.29.1, ale-py 0.9.0).
- Seeds: 0, 1, 2. One A100 40GB per seed. Paper: about 2.9 days per run on one RTX 4090.
- Protocol (paper's): 100k environment steps, then final test of 100 episodes; score = final_return_mean.

## Why Boxing
Score not saturated (max 100), moderate seed spread, and a teammate (Aleksandar) also runs DIAMOND on Boxing.
Pong is saturated near 21; Breakout's seed spread (sd 45) makes a match test weak.

## Paper target (code/results/data/DIAMOND.json, 5 seeds)
Boxing: 99.4, 84.0, 97.5, 71.4, 82.2 -> mean 86.9, sd 11.6, range [71.4, 99.4].

## Decision rule (fixed now)
- REPRODUCED if our 3-seed mean lies inside the paper's seed range [71.4, 99.4] AND the Welch 95% interval of
  (ours - paper) includes 0.
- NOT REPRODUCED otherwise; then compare configs, library versions and hardware before any SAVER work.
- Report all seeds, the mean, sd and the interval, whatever the outcome.

## Amendment A1 (19 Oct 2026, after the read-only setup audit, before seeds 1-2; no score seen)
Audit: 4 auditors + verifiers (workflow wf_1f6825bb-278). All paper hyperparameters match code/config; eval = official
code (100 final episodes, epsilon 0, last agent); Atari env matches. Changes and notes:
1. Seeds: the official code at 5bcd159 ignores common.seed (src/trainer.py:47-48 draws set_seed(torch.seed())). Our
   "seed 0/1/2" are run labels; each run uses a random, unlogged seed, as the paper's "5 random seeds" did. Runs are
   independent samples; they cannot be replayed by seed.
2. GPU: common.devices=0 overrode Slurm's assignment (job 327227 was given GPU index 1 but ran on GPU 0). Now
   common.devices=all, which keeps Slurm's CUDA_VISIBLE_DEVICES (one GPU per job). Job 327227 cancelled ~45 min in
   (no checkpoint yet); its folder kept as runs/_aborted_seed0_327227. Seed 0 restarted with the fix.
3. Job script: compile caches on /l; resume restores checkpoints/state.bk after an interrupted save.
4. Code version: DIAMOND.json was produced at a1311e9; we run 5bcd159. Evaluation code identical; one training-side
   difference (denoiser.py:117-118 quantizes the 2nd conditioning frame to 8 bit). Reported as a known difference.
5. Score source: the LAST "final_return_mean" line in logs/dmd_box_s<k>_*.out, after runs/boxing_seed<k>/.run_is_over
   exists; copy the 100 episode returns into the run record. final_return_std is within-run, not used in the test.

## Amendment A2 (20 Oct 2026 23:1x GST; user "go"; no final score seen for any run)
Seeds 3 and 4 added (same job script, same protocol) so we match the paper's 5 runs. Primary analysis = all 5 runs,
same decision rule (our 5-run mean inside [71.4, 99.4] and Welch 95% interval of ours - paper includes 0). An interim
report with the first 3 runs may be shown on Fri 23 Oct; it is labelled interim and does not replace the 5-run result.

## Amendment A3 (22 Oct 2026; user "do it"; no Qbert score seen) - second game: Qbert
Why Qbert: among non-saturated games its 5 paper runs agree most closely (sd / (mean - random) = 0.10; Pong and
Freeway are saturated near their maximum). Same code, env, config and job script (job_atari.sh = job_boxing.sh with
GAME as a variable), 5 runs.
Paper target (code/results/data/DIAMOND.json): 4506.5, 3890.8, 4707.2, 5041.8, 4350.2 -> mean 4499.3, sd 427.2,
range [3890.8, 5041.8].
Rule: REPRODUCED if our 5-run mean lies inside [3890.8, 5041.8] AND the Welch 95% interval of (ours - paper) includes 0.

## Amendment A4 (21 Oct 2026, operations only; no protocol change, no score seen)
The QOS gives every job a 3-day wall limit, but a run needs ~4 days. Runs therefore continue across jobs from their
per-epoch checkpoint (at most one partial epoch is redone). New submissions requeue themselves 10 min before the limit
(--signal=B:USR1@600 + trap -> scontrol requeue). Jobs submitted earlier are requeued ~20 min before their limit by
requeue_watchdog.sh (login node, sleeps 5 min between checks; log logs/watchdog.log); the 2-hourly check is the backup.
The per-user cap of 8 submitted jobs is met by packing Qbert seeds 2-4 into one 3-GPU job (one process per GPU).
Qbert seed 0 job 331594 died after 96 s on gpu-47 with signal 53 before writing a log (node problem); resubmitted
excluding gpu-47.

## Amendment A5 (22 Oct 2026 02:3x GST, operations only; no score seen)
The 3-GPU pack job 331608 ran ~9x slower than single-GPU jobs (denoiser 1.0 vs 8.85 it/s; cause on node gpu-61 not
diagnosable without node access). Cancelled after 2.4 h (all three still in epoch 1; folders kept as
runs/_aborted_qbert_seed{2,3,4}_331608). Qbert seed 2 restarted as a normal single-GPU job (332477). Seeds 3 and 4 are
submitted by submit_when_slot.sh as soon as the 8-job cap allows (expected when Boxing seeds 0-2 end, Fri 23 Oct).

## Amendment A6 (23 Oct 2026 13:4x GST, operations only; no score seen)
The login node rebooted on 22 Oct 09:52 and killed requeue_watchdog.sh and submit_when_slot.sh. Boxing seeds 0-2
(jobs 327231-3) were therefore stopped by the 3-day limit on 22 Oct 23:43 at epochs ~772/786/760 (checkpoints from
23:39-23:41 intact). Resumed on 23 Oct 13:3x (jobs 338567-9). The remaining old-script jobs (328959/60, 331595) were
cancelled and resubmitted with the self-requeue script (338570-2), losing at most one partial epoch each. Queued runs
(Qbert seeds 3-4) are now started by the job scripts themselves from docs/next_runs.txt when a run finishes; no
login-node helper is used any more. ~14 h of wall time lost; no training progress lost.

## Amendment A7 (23 Oct 2026; user "go"; no score seen) - three more games
Krull, CrazyClimber, Assault: non-saturated, tight paper spread, different game styles (Breakout dropped: paper sd 45;
Pong saturated). Same code, env, config, 5 runs each. Paper targets (code/results/data/DIAMOND.json):
- Krull 9137.3, 7246.9, 8139.0, 9341.0, 9186.5 -> mean 8610.1, sd 897.9, range [7246.9, 9341.0]
- CrazyClimber 81227, 99253, 96533, 116221, 102605 -> mean 99167.8, sd 12564.3, range [81227, 116221]
- Assault 1570.9, 1321.8, 1638.1, 1791.5, 1309.5 -> mean 1526.4, sd 208.4, range [1309.5, 1791.5]
Rule per game as for Boxing/Qbert: 5-run mean inside the paper range AND Welch 95% interval of (ours - paper) includes 0.

## Amendment A8 (23 Oct 2026, operations only)
The 8-job cap makes "submit the next run when one finishes" fail (the finishing job still counts). Queued runs are
now served by worker jobs (worker.sh): a worker runs queue entries (docs/queue.txt) one after another in its own slot,
resumes after requeue, and records failures (two strikes -> docs/failed_runs.txt). Workers are started by finishing
jobs via "WORKER:<n>" tokens in docs/next_runs.txt (job_atari.sh execs worker.sh when GAME=WORKER). The cluster's submit
filter rejects scripts with sleep/squeue loops, so workers have none. Packing 2 runs per worker (thread fix) is
prepared but not yet speed-tested; workers use 1 GPU until it is. gpu-34 excluded (job 339122 ran 7 min without
writing its log); Qbert seed 2 resumed at epoch 409 as job 339148.
