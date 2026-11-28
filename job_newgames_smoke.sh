#!/bin/bash
# A4.15 smokes: dG arm (label 100) on each new game, on this job's GPU, through job_arms.sh (SMOKE=1, real snapshot path).
#SBATCH -J dmd_newgames_smoke
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-08:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/newgames_smoke_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
export SAVER_SNAP_DIR=checkpoints/agent_versions
for g in Amidar BattleZone Frostbite KungFuMaster; do
  GAME=$g SEED=100 SMOKE=1 bash $P/job_arms.sh
  echo "smoke $g rc $? over=$([ -f $P/runs/_smoke_saver_${g,,}_100_${SLURM_JOB_ID}/.run_is_over ] && echo yes || echo no)"
done
