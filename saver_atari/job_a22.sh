#!/bin/bash
# A22 (saver_atari/PLAN.md A22): cheap ceilings and kill tests for inference-time uses of the self-check (signed bias, calibration,
# output-space ensemble, event-window abstention) on the six A18 blocks. CPU, numpy/scipy only. Exploratory, report-only, nothing picked.
# a22_inference.py and this file are committed before submission (checked here); the result file is committed after it is read back.
#SBATCH -J a22
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-03:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a22_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; export PYTHONNOUSERSITE=1
F="saver_atari/a22_inference.py saver_atari/job_a22.sh"
echo "== $(date -Is) A22 host=$(hostname) job=$SLURM_JOB_ID"
cd $P || exit 1
export A22_PLAN="$(git log -1 --grep='PLAN.md A22' --format='commit %h, %cI' -- saver_atari/PLAN.md)"; [ -n "$A22_PLAN" ] || { echo "A22 not filed: stop"; exit 1; }
git ls-files --error-unmatch $F >/dev/null && git diff --quiet HEAD -- $F || { echo "script not committed as run: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD); echo "commit $COMMIT; plan $A22_PLAN"
sha256sum $F saver_atari/a21_diamondbase.py saver_atari/a18_audit.py saver_atari/a16_steploc.py
$B/envs/diamond_eval/bin/python -I -B $P/saver_atari/a22_inference.py; rc=$?
echo "== $(date -Is) A22 exit $rc"; exit $rc
