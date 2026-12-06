#!/bin/bash
# A19 (S1) pipeline check before the GPU run (PLAN.md A19): one game on CPU, 3 episodes, 1,500 steps and 64 windows per block, into a fresh
# out_smoke folder, then the score phase on it. Code path and timing only; its numbers are not reported. Commits the A19 scripts first.
#SBATCH -J a19_dry
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 8
#SBATCH --mem=32G
#SBATCH -t 0-04:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a19_dry_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; PY=$B/envs/diamond_eval/bin/python
F="saver_atari/a19_26games.py saver_atari/job_a19.sh saver_atari/job_a19_prep.sh saver_atari/job_a19_dry.sh"
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A19 dry run host=$(hostname) job=$SLURM_JOB_ID cpus=$SLURM_CPUS_PER_TASK"
cd $P || exit 1
git log -1 --grep='Amendment A19' --format=%h | grep -q . || { echo "A19 not filed: stop"; exit 1; }
git add $F && { git diff --cached --quiet -- $F || git commit -q -m "A19 scripts (a19_26games.py, job_a19*.sh), committed before the A19 dry run

$TR" -- $F; } || { echo "script commit failed: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD) A19_PLAN="$(git log -1 --grep='Amendment A19' --format='commit %h, %cI')"
echo "commit $COMMIT; plan $A19_PLAN"; sha256sum $F saver_atari/a18_audit.py saver_atari/a16_steploc.py
diff -rq -x __pycache__ $P/code/src $B/research/diamond_repro_20261019/code/src && echo "imported code/src copy = official code/src"
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK NW=64 NEP=3 A19_MAXSTEPS=1500 A19_DRY=1 GAMES=${GAMES:-Qbert}
export A19_OUT=$B/research/diamond_repro_20261019/saver_atari/out_smoke/a19dry_$SLURM_JOB_ID
t=$(date +%s); $PY -I -B $P/saver_atari/a19_26games.py data || { echo "== data failed"; exit 1; }
echo "== data $(( $(date +%s) - t )) s"; t=$(date +%s)
$PY -I -B $P/saver_atari/a19_26games.py score || { echo "== score failed"; exit 1; }
echo "== score $(( $(date +%s) - t )) s"; ls -la $A19_OUT $A19_OUT/*; echo "== $(date -Is) A19 dry run done"
