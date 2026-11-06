#!/bin/bash
# PLAN.md A9 (motion-normalised check, frame-level repair) in one long-partition slot, then the same job becomes a worker
# again. Smoke, Boxing DEV, Boxing H 30, Krull check; the fresh block (boxing_fresh4) only if DEV advanced. Requeue-safe:
# finished run<p>.npz files and reports are skipped.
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
export PYTHONNOUSERSITE=1 TORCH_HOME=/l/users/zhiqiang.shen/khaled/envs/.torch_home NOJUDGE=1
cd $P/saver_atari
echo "== $(date -Is) A9 host=$(hostname) job=$SLURM_JOB_ID CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
AB=A,WE,FR10,FR30,RR10,RR30
step() {   # step <report dir under out/> <game> [ENV=VALUE ...]: run then analyse, unless its report exists
  local d=$1 g=$2; shift 2
  [ -f out/$d/report_a9.json ] && return 0
  env "$@" $PY -B eval_saver.py run --game $g && env "$@" $PY -B eval_saver.py a9 --game $g
}
SMOKE=1 OUTSUB=_a9 ARMS=$AB $PY -B eval_saver.py run --game Boxing &&
  step boxing_a9dev Boxing OUTSUB=_a9dev ARMS=$AB &&
  step boxing_a9long Boxing OUTSUB=_a9long ARMS=$AB H=30 &&
  step krull_a9 Krull OUTSUB=_a9 ARMS=A,WE
if grep -q '"advanced": true' out/boxing_a9dev/a9_config.json 2>/dev/null; then
  step boxing_fresh4 Boxing OUTSUB=_fresh4 ARMS=$AB SEED0=20261501 NW=600 NEP=60
fi
echo "== $(date -Is) A9 done, becoming a worker"
unset NOJUDGE
exec bash $P/worker.sh
