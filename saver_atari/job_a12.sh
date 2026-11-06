#!/bin/bash
# PLAN.md A12, from the /nfs-stor backup tree (finished Qbert and Krull runs live there). New output folders only.
#SBATCH -J saver_a12
#SBATCH -p cscc-gpu-p
#SBATCH -A cscc-users
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-06:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_backup/a12_%j.out
B=/nfs-stor/zhiqiang.shen/khaled_backup/data
PY=$B/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=600 NEP=40
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
echo "== $(date -Is) A12 host=$(hostname) job=$SLURM_JOB_ID"
step() { local g=$1 sub=$2 seed=$3; [ -f out/${g,,}$sub/report_a12.json ] && return 0
  OUTSUB=$sub SEED0=$seed $PY -B eval_a12.py run --game $g && OUTSUB=$sub SEED0=$seed $PY -B eval_a12.py a12 --game $g; }
SMOKE=1 OUTSUB=_a12 SEED0=20264901 $PY -B eval_a12.py run --game Qbert && SMOKE=1 OUTSUB=_a12 $PY -B eval_a12.py a12 --game Qbert &&
step Qbert _a12dev 20264001 || { echo "== A12 failed before DEV finished"; exit 1; }
if grep -q '"advance": true' out/qbert_a12dev/a12_config.json; then
  step Qbert _a12fresh 20264501 && step Krull _a12fresh 20264501
else echo "== A12 DEV did not advance: no fresh block"; fi
echo "== $(date -Is) A12 done"
