#!/bin/bash
# A4.10 smokes on Krull, run through job_arms.sh (SMOKE=1) one arm after another on this job's GPU. ARMS="30 100 105".
#SBATCH -J dmd_krull_smoke
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-08:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/krull_smoke_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
export SAVER_SNAP_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/runs/krull_seed0/checkpoints/agent_versions
for s in ${ARMS:-30 100 105}; do
  GAME=Krull SEED=$s SMOKE=1 bash $P/job_arms.sh
  echo "smoke $s rc $? over=$([ -f $P/runs/_smoke_saver_krull_${s}_${SLURM_JOB_ID}/.run_is_over ] && echo yes || echo no)"
done
