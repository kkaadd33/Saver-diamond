#!/bin/bash
# PLAN.md A8 (more denoising steps on flagged windows) in a long-partition slot borrowed from a worker, then the same
# job becomes a worker again (8-job cap). Smoke, then DEV (boxing_a8dev); the fresh block (boxing_fresh3) only if DEV
# advanced. Requeue-safe: finished run<p>.npz files and reports are skipped.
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
PY=/l/users/zhiqiang.shen/khaled/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=/l/users/zhiqiang.shen/khaled/envs/.torch_home ARMS=A,S960,S980,WE,WE6,WE10 NOJUDGE=1
cd $P/saver_atari
echo "== $(date -Is) A8 host=$(hostname) job=$SLURM_JOB_ID CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
O=out/boxing_a8dev
[ -f $O/report_a8.json ] || { SMOKE=1 OUTSUB=_a8 $PY -B eval_saver.py run --game Boxing &&
  OUTSUB=_a8dev $PY -B eval_saver.py run --game Boxing && OUTSUB=_a8dev $PY -B eval_saver.py a8 --game Boxing; }
if grep -q '"advanced": true' $O/a8_config.json 2>/dev/null && [ ! -f out/boxing_fresh3/report_a8.json ]; then
  OUTSUB=_fresh3 SEED0=20261401 NW=600 NEP=60 $PY -B eval_saver.py run --game Boxing &&
    OUTSUB=_fresh3 $PY -B eval_saver.py a8 --game Boxing
fi
echo "== $(date -Is) A8 done, becoming a worker"
unset ARMS NOJUDGE
exec bash $P/worker.sh
