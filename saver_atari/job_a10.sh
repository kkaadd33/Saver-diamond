#!/bin/bash
# PLAN.md A10, from the /nfs-stor backup tree (finished Qbert and Krull runs live there). New output folders only.
#SBATCH -J saver_a10
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_backup/a10_%j.out
B=/nfs-stor/zhiqiang.shen/khaled_backup/data
PY=$B/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=600 NEP=40
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
echo "== $(date -Is) A10 host=$(hostname) job=$SLURM_JOB_ID"
step() { local g=$1 sub=$2 seed=$3; [ -f out/${g,,}$sub/report_a10.json ] && return 0
  OUTSUB=$sub SEED0=$seed $PY -B eval_a10.py run --game $g && OUTSUB=$sub SEED0=$seed $PY -B eval_a10.py a10 --game $g; }
SMOKE=1 OUTSUB=_a10 SEED0=20262901 $PY -B eval_a10.py run --game Qbert && SMOKE=1 OUTSUB=_a10 $PY -B eval_a10.py a10 --game Qbert &&
step Qbert _a10dev 20262001 || { echo "== A10 failed before DEV finished"; exit 1; }
if grep -qE '"advance_(check|repair)": true' out/qbert_a10dev/a10_config.json; then
  step Qbert _a10fresh 20262501 && step Krull _a10fresh 20262501
else echo "== A10 DEV did not advance: no fresh block"; fi
echo "== $(date -Is) A10 done"
