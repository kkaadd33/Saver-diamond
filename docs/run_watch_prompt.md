Run-watch for the DIAMOND reproduction. Project /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019.
1) Run ./check.sh and squeue -u $USER. For every running run: epoch advanced since last check, 0 NaN/error lines.
   PENDING is fine. A run stuck >2 h or a job gone without runs/<run>/.run_is_over is a problem: read the end of its
   log, find the cause, resume it (workers in docs/workers + docs/queue.txt; job scripts resume from checkpoints).
   Two strikes on the same cause: stop and record it.
2) When a game's 5th run ends: check the SAVER eval started (saver_atari/out/<game>.claimed); if not, run it
   (sbatch -J saver_eval_<game> --export=ALL,GAME=<Game> saver_atari/job_eval_then_worker.sh in a borrowed worker slot).
   Record the 5 final_return_mean values and the result vs the paper (PLAN.md rule) in RESULT_<game>.md.
3) Update docs/RUNS.md (one line) and docs/TODO.md.
Report in plain words, no jargon: first line "All OK" or "Problem: <what>". Then only what changed since the last
check (a run finished, a result, a fix I made). Numbers only when a run finished or something is wrong.
