#!/bin/bash
# A19 (S1, saver_atari/PLAN.md; exploratory, report-only, nothing picked): 26 Atari 100k games on DIAMOND's released models. Data on one GPU
# (resumable: finished out/a19_<game>/run<p>.npz are skipped, so a requeue continues), then the CPU score -> saver_atari/RESULT_a19_26games.md,
# committed when written. Needs the models from job_a19_prep.sh and a passed dry run (job_a19_dry.sh). To split over GPUs, submit with
# --export=ALL,GAMES=G1,G2,... (data only); then one run without GAMES scores all 26 (estimate 5-11 h on one A100 for everything).
#SBATCH -J a19
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 1-00:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01,gpu-23,gpu-56
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a19_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; PY=$B/envs/diamond_eval/bin/python
F="saver_atari/a19_26games.py saver_atari/job_a19.sh"; R=saver_atari/RESULT_a19_26games.md
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A19 host=$(hostname) job=$SLURM_JOB_ID restarts=${SLURM_RESTART_COUNT:-0}"
cd $P || exit 1
git log -1 --grep='Amendment A19' --format=%h | grep -q . || { echo "A19 not filed: stop"; exit 1; }
git add $F && { git diff --cached --quiet -- $F || git commit -q -m "A19 scripts, committed before the A19 GPU run

$TR" -- $F; } || { echo "script commit failed: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD) A19_PLAN="$(git log -1 --grep='Amendment A19' --format='commit %h, %cI')"
echo "commit $COMMIT; plan $A19_PLAN"; sha256sum $F saver_atari/a18_audit.py saver_atari/a16_steploc.py
export OMP_NUM_THREADS=8 NW=640 NEP=40 A19_MAXSTEPS=50000
$PY -I -B $P/saver_atari/a19_26games.py data || { echo "== $(date -Is) data failed"; exit 1; }
[ -n "$GAMES" ] && { echo "== $(date -Is) data done for $GAMES; score only in a run without GAMES (all 26; finished blocks are skipped)"; exit 0; }
$PY -I -B $P/saver_atari/a19_26games.py score; rc=$?
echo "== $(date -Is) A19 exit $rc"
[ $rc = 0 ] && [ -f $R ] || exit 1
git add $R && git commit -q -m "A19 result (job $SLURM_JOB_ID): RESULT_a19_26games.md, 26 games on released DIAMOND models, exploratory, report-only, nothing picked

$TR" -- $R && echo "result committed $(git rev-parse --short HEAD)"
