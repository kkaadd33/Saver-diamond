# SAVER on DIAMOND (ICML 2027 target)
Read at the start of every session: docs/TODO.md, then saver_atari/PLAN_AGENT.md (binding pre-registration), then
docs/plan_20261106/MASTER_PLAN.md (approved by Khaled 6 Nov; replaces docs/PAPER_PLAN_ICML27.md).

## Claim under test (updated 27 Nov, A4.11)
A label-free disagreement signal (dG: imagined return of the current denoiser vs its own weight average) finds unreliable
imagined steps, and skipping the top 31% of them in the actor-critic loss raises agent score. Compute is stated, not matched:
dG mask 2.0x denoiser calls vs 1.0x controls. The only method-claim route is G5 and G6 on Qbert (Holm; PLAN_AGENT.md A4,
A4.7, A4.11) with K5/K6 on Krull as its replication (A4.10, A4.11.6). SAVER regeneration: G1 not shown, so G2/G3 are
report-only (A4.11.5). Venue: ICML 2027 only (abstract 14 Jan, paper 22 Jan 2027 AoE). Gaps: docs/plan_20261127/PUBLICATION_AUDIT.md.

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
- Text for a real reader (Prof. Shen, the group, the paper): every claim comes from a row of docs/CLAIMS.md (plain sentence, number with its base, source file:line, status, caveat). A new claim gets its row first, read from the source line, never from memory or a chat summary. After a check the text is frozen: any changed or added sentence is re-checked by a fresh agent before Khaled sees it, and every text shown is labelled "checked" or "N sentences unchecked" (Khaled 9 Dec).

## Where things live
docs/TODO.md tasks. docs/RUNS.md run records. docs/LITERATURE_20261104.md papers read. RESULT*.md and
saver_atari/RESULT*.md results. job_*.sh and worker.sh Slurm jobs.

## Knowledge graph (kg/, since 20 Nov)
kg/graphify-out/ maps decisions, amendments, gates, results, runs, ideas and papers from the markdown docs. New chats get its map
at start (SessionStart hook). Before answering "what did we decide / when / who agreed / which result": grep kg/graphify-out/wiki/
and graph.json, then confirm in the source file (a UserPromptSubmit hook, kg/prompt_hook.sh, lists the matching articles). Since 22 Nov
it grows itself: a Stop hook (kg/stop_hook.sh) blocks the end of a turn when a decision/result file changed (or daily for RUNS/TODO);
then grow it right away without asking: touch kg/.growing, kg/README.md "Grow it" (prep job, extraction agents on changed files
only, build job, which clears .growing). Login node: cat/grep only.
Since 29 Nov (Khaled: "continuously... use it always, also for your own thinking"): every question gets graph articles plus a live search of the current files (kg/prompt_hook.sh, zero lag); the graph regrows every 15 min of a chat when any file changed (stop_hook). Use both before every answer, decision, plan, amendment and agent brief, and name the source of each fact; put the relevant graph/live facts into every sub-agent brief.
