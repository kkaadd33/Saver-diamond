#!/bin/bash
# A19 on CPU (7 Dec, chief): same script, seeds and settings as job_a19.sh, but on cscc-cpu-p because our GPU share is full.
# Deviation from the A19 note (GPU -> CPU) is recorded in docs/RUNS.md; it changes speed, not the analysis.
# Per game: sbatch --export=ALL,GAMES=<Game> saver_atari/job_a19_cpu.sh  (data only, no git writes, so 26 can run at once).
# Then one run without GAMES: fills any missing block, scores all 26, commits saver_atari/RESULT_a19_26games.md.
#SBATCH -J a19c
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-12:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a19c_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; PY=$B/envs/diamond_eval/bin/python
F="saver_atari/a19_26games.py saver_atari/job_a19_cpu.sh"; R=saver_atari/RESULT_a19_26games.md
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A19 cpu host=$(hostname) job=$SLURM_JOB_ID games=${GAMES:-all} restarts=${SLURM_RESTART_COUNT:-0}"
cd $P || exit 1
git log -1 --grep='Amendment A19' --format=%h | grep -q . || { echo "A19 not filed: stop"; exit 1; }
git diff --quiet HEAD -- $F || { echo "scripts differ from the committed version: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD) A19_PLAN="$(git log -1 --grep='Amendment A19' --format='commit %h, %cI')"
echo "commit $COMMIT; plan $A19_PLAN"; sha256sum $F saver_atari/a18_audit.py saver_atari/a16_steploc.py
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK NW=640 NEP=40 A19_MAXSTEPS=50000
$PY -I -B $P/saver_atari/a19_26games.py data || { echo "== $(date -Is) data failed"; exit 1; }
[ -n "$GAMES" ] && { echo "== $(date -Is) data done for $GAMES"; exit 0; }
$PY -I -B $P/saver_atari/a19_26games.py score; rc=$?
echo "== $(date -Is) A19 exit $rc"
[ $rc = 0 ] && [ -f $R ] || exit 1
git add $R && git commit -q -m "A19 result (CPU, job $SLURM_JOB_ID): RESULT_a19_26games.md, 26 games on released DIAMOND models, exploratory, report-only, nothing picked

$TR" -- $R && echo "result committed $(git rev-parse --short HEAD)"
