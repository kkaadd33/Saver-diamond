#!/bin/bash
# Qbert gate read (MASTER_PLAN S17), submitted by hand once every label 0-29 is over or a listed drop (A3.5), or on 10 Jan.
# Usage: sbatch [--export=ALL,DROPS=7,23] saver_atari/job_gate_qbert.sh    Self-test: --export=ALL,G_SELFTEST=1
#SBATCH -J saver_gate
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/gate_qbert_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
export PYTHONNOUSERSITE=1
cd $P && /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I saver_atari/gate_qbert.py \
  && [ -z "${G_SELFTEST:-}" ] && echo "$(date -Is) Qbert gate read by job $SLURM_JOB_ID: saver_atari/RESULT_agent_qbert.md" >> $P/docs/RUNS.md
