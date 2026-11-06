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
mkdir -p "$RUN" /l/users/zhiqiang.shen/khaled/envs/.compile_cache
export WANDB_DIR=$RUN WANDB_MODE=offline PYTHONNOUSERSITE=1
export TRITON_CACHE_DIR=/l/users/zhiqiang.shen/khaled/envs/.compile_cache/triton TORCHINDUCTOR_CACHE_DIR=/l/users/zhiqiang.shen/khaled/envs/.compile_cache/inductor
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} seed=${SEED} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
if [ -f "$RUN/checkpoints/state.pt" ]; then
  echo "resume from $RUN"; cd "$RUN"
  [ -f checkpoints/state.bk ] && { echo "interrupted save: restoring state.bk"; mv checkpoints/state.bk checkpoints/state.pt; }
  exec $PY src/main.py common.resume=True common.devices=all hydra.output_subdir=null hydra.run.dir=.
else
  echo "fresh start -> $RUN"; cd "$P/code"
  exec $PY src/main.py env.train.id=BoxingNoFrameskip-v4 common.devices=all common.seed=${SEED} hydra.run.dir="$RUN" wandb.mode=offline
fi
