#!/bin/bash
# G1 read (MASTER_PLAN S13): waits, by re-submitting itself every hour, until Qbert+SAVER labels 0-4 all have
# .run_is_over, then runs gate_g1.py once. Output saver_atari/RESULT_g1.md. Self-test: --export=ALL,G1_SELFTEST=1
#SBATCH -J saver_g1
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 0-00:20:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/g1_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1
if [ -z "${G1_SELFTEST:-}" ]; then
  for k in 0 1 2 3 4; do
    [ -f $P/runs/qbert_saver_seed$k/.run_is_over ] || { sbatch --begin=now+1hour $P/saver_atari/job_g1.sh; exit 0; }
  done
fi
cd $P && $PY -I saver_atari/gate_g1.py && [ -z "${G1_SELFTEST:-}" ] && echo "$(date -Is) G1 read by job $SLURM_JOB_ID: saver_atari/RESULT_g1.md" >> $P/docs/RUNS.md
