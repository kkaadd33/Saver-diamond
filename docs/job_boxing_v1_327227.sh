#!/bin/bash
# DIAMOND Boxing reproduction, one seed per job. Fresh start, or resume from checkpoints/state.pt after pre-emption.
# Usage: sbatch -J dmd_box_s0 --export=SEED=0 job_boxing.sh
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH -J dmd_box
#SBATCH -o /l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019/logs/%x_%j.out
set -euo pipefail
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
PY=/l/users/zhiqiang.shen/khaled/envs/diamond_atari/bin/python
RUN=$P/runs/boxing_seed${SEED}
mkdir -p "$RUN"; export WANDB_DIR=$RUN WANDB_MODE=offline PYTHONNOUSERSITE=1
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} seed=${SEED} gpu=$(nvidia-smi --query-gpu=name --format=csv,noheader)"
if [ -f "$RUN/checkpoints/state.pt" ]; then
  echo "resume from $RUN"; cd "$RUN"
  exec $PY src/main.py common.resume=True hydra.output_subdir=null hydra.run.dir=.
else
  echo "fresh start -> $RUN"; cd "$P/code"
  exec $PY src/main.py env.train.id=BoxingNoFrameskip-v4 common.devices=0 common.seed=${SEED} hydra.run.dir="$RUN" wandb.mode=offline
fi
