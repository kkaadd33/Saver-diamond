# SAVER on DIAMOND (ICML 2027 target)
Read at the start of every session: docs/TODO.md, then saver_atari/PLAN_AGENT.md (binding pre-registration), then
docs/plan_20261106/MASTER_PLAN.md (approved by Khaled 6 Nov; replaces docs/PAPER_PLAN_ICML27.md).

## Claim under test
A label-free check plus regeneration inside a pixel diffusion world model raises agent score, with no extra trained
network, at equal compute. The deciding test is gates G1, G2, G3 in PLAN_AGENT.md amendments A2 and later.

## Frozen, never change
- code/ is the official commit 5bcd159. Never edit it. Changes go in code_saver/.
- PLAN.md, saver_atari/PLAN.md, saver_atari/PLAN_AGENT.md are append-only. A new arm, game, gate or test is a dated
  amendment, written before any of its runs report.
- No extra seeds after looking, unless an amendment written before those runs report says so. No change of games, episodes or steps after looking.
- Never pick a method, threshold or setting by final_return_mean. Tuning uses DEV data only, then one fresh block.
- Running runs use their own src copies. Do not touch them.

## Running work
- Login node: ls, cat, grep, squeue, sinfo, sacct only. Everything else goes through sbatch. No srun, no ssh to nodes.
- A run takes days. No keep/discard loop on agent score, and no recovery that depends on a chat staying open.
- Queue: docs/queue.txt and docs/workers. Health: ./check.sh.
- Every run gets a line in docs/RUNS.md: job id, seed label, config, code folder and commit, status, final_return_mean.
- /l is being rebuilt: no new jobs there. Big files stay out of the home quota.

## Reporting
- Confirmatory means named in a pre-registered amendment. Everything else is labelled exploratory.
- Qbert design (PLAN_AGENT.md A3): 10 runs per arm (SAVER 0-9, random flags 10-19, 6 steps 20-29) vs 5 reproduced runs; 5 per arm on the second game. An interval that includes 0 means not shown, not no effect.
- Never print or read return lines for gate labels (logs/dmd_qbertsaver_*, wandb): use epochs, file times, .run_is_over. Only saver_atari/gate_g1.py and gate_qbert.py read their scores.
- Tables show raw value plus (%). Say each metric's scale.
- Check results: quote event-window AUROC, not the headline value alone.
- No number without its RUNS.md or RESULT_*.md line. No citation from memory: use the paper-lookup skill.

## Where things live
docs/TODO.md tasks. docs/RUNS.md run records. docs/LITERATURE_20261104.md papers read. RESULT*.md and
saver_atari/RESULT*.md results. job_*.sh and worker.sh Slurm jobs.
