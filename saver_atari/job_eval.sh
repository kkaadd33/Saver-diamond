#!/bin/bash
# SAVER evaluation on one reproduced game (saver_atari/PLAN.md). Usage: sbatch -J saver_eval_boxing --export=ALL,GAME=Boxing[,SMOKE=1] job_eval.sh
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34
#SBATCH -o /l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019/logs/%x_%j.out
set -euo pipefail
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
PY=/l/users/zhiqiang.shen/khaled/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=/l/users/zhiqiang.shen/khaled/envs/.torch_home
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} game=${GAME} smoke=${SMOKE:-0} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
$PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "no usable GPU on $(hostname)"; exit 3; }
cd $P/saver_atari
$PY -B eval_saver.py run --game $GAME
$PY -B eval_saver.py analyze --game $GAME
echo "== $(date -Is) done"
