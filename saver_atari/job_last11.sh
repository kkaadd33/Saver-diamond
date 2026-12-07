#!/bin/bash
# A4.22 (saver_atari/PLAN_AGENT.md): last-11 score on Qbert, CPU only. Exploratory, report-only, does not change G5/G6.
# Validation: sbatch -c 4 --mem=24G --export=ALL,ONLY="103 1000;104 1000;31 1000" saver_atari/job_last11.sh   (plays these, prints the check)
# Full:       sbatch saver_atari/job_last11.sh   (plays every missing checkpoint of the allowed labels, NP at a time, then writes the report)
# Resumable: finished checkpoints are skipped. Scripts must be committed as run (checked here); the result file is committed after it is read back.
#SBATCH -J last11
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 96
#SBATCH --mem=200G
#SBATCH -t 0-06:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/last11_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
F="saver_atari/eval_last11.py saver_atari/job_last11.sh"; S=$P/saver_atari/eval_last11.py
echo "== $(date -Is) last11 host=$(hostname) job=$SLURM_JOB_ID only=${ONLY:-all} cpus=$SLURM_CPUS_PER_TASK restarts=${SLURM_RESTART_COUNT:-0}"
cd $P || exit 1
git log -1 --grep='PLAN_AGENT.md A4.22' --format='plan commit %h, %cI' -- saver_atari/PLAN_AGENT.md | grep . || { echo "A4.22 not filed: stop"; exit 1; }
git ls-files --error-unmatch $F >/dev/null && git diff --quiet HEAD -- $F || { echo "script not committed as run: stop"; exit 1; }
echo "commit $(git rev-parse --short HEAD)"; sha256sum $F saver_atari/gate_a4.py
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
if [ -n "$ONLY" ]; then echo "$ONLY" | tr ';' '\n'; else $PY -I -B $S todo; fi | xargs -r -P ${NP:-$SLURM_CPUS_PER_TASK} -L 1 $PY -I -B $S play
echo "== $(date -Is) play exit $?"
if [ -n "$ONLY" ]; then $PY -I -B $S check; else $PY -I -B $S report; fi; rc=$?
echo "== $(date -Is) last11 exit $rc"; exit $rc
