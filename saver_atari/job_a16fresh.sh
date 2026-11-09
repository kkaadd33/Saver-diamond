#!/bin/bash
# A16 fresh block (saver_atari/PLAN.md A16): eval_a15.py `run` unchanged (sha256 3f2876aa...), seed 20266701, new folders _a15fresh.
# Makes npz only; nothing is read here. Resumable: finished run<p>.npz are skipped, so a requeue continues.
#SBATCH -J a16_fresh
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-05:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16_fresh_%j.out
B=/nfs-stor/zhiqiang.shen/khaled_backup/data
PY=$B/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=640 NEP=40
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
echo "== $(date -Is) A16 fresh host=$(hostname) job=$SLURM_JOB_ID"
sha256sum eval_a15.py | grep -q ^3f2876aae351785e || { echo "eval_a15.py changed: stop"; exit 1; }
for g in Qbert Boxing; do OUTSUB=_a15fresh SEED0=20266701 $PY -B eval_a15.py run --game $g || { echo "== fresh $g failed"; exit 1; }; done
echo "== $(date -Is) A16 fresh data done"
