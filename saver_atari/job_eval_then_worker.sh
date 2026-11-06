#!/bin/bash
# SAVER eval of one game in a long-partition slot borrowed from a worker, then the same job becomes a worker again
# (8-job cap: no second sbatch possible). On requeue the eval is skipped once its report exists.
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH --exclude=gpu-13,gpu-47,gpu-34
#SBATCH -o /l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019/logs/%x_%j.out
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
[ -f "$P/saver_atari/out/${GAME,,}/report_a7.json" ] || bash "$P/saver_atari/job_eval.sh"
exec bash "$P/worker.sh"
