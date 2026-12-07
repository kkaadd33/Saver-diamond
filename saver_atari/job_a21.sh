#!/bin/bash
# A21 (saver_atari/PLAN.md A21): SAVER's 31% skip with plain DIAMOND (current weights A) as the imagining model, WE only as the check copy.
# CPU, numpy only. Exploratory, report-only, nothing picked. a21_diamondbase.py and this file are committed before submission (checked here);
# the result file is committed after it is read back.
#SBATCH -J a21
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-03:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a21_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; export PYTHONNOUSERSITE=1
F="saver_atari/a21_diamondbase.py saver_atari/job_a21.sh"
echo "== $(date -Is) A21 host=$(hostname) job=$SLURM_JOB_ID"
cd $P || exit 1
export A21_PLAN="$(git log -1 --grep='PLAN.md A21' --format='commit %h, %cI' -- saver_atari/PLAN.md)"; [ -n "$A21_PLAN" ] || { echo "A21 not filed: stop"; exit 1; }
git ls-files --error-unmatch $F >/dev/null && git diff --quiet HEAD -- $F || { echo "script not committed as run: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD); echo "commit $COMMIT; plan $A21_PLAN"; sha256sum $F saver_atari/a18_audit.py saver_atari/a16_steploc.py
$B/envs/diamond_eval/bin/python -I -B $P/saver_atari/a21_diamondbase.py; rc=$?
echo "== $(date -Is) A21 exit $rc"; exit $rc
