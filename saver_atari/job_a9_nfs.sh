#!/bin/bash
# job_a9.sh run from the /nfs-stor copy, so it needs nothing on /l. New output folders only; existing files are not changed.
# Unlike job_a9.sh it does not become a worker afterwards: worker.sh and the queue still point at /l.
#SBATCH -J saver_a9
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_backup/a9_%j.out
B=/nfs-stor/zhiqiang.shen/khaled_backup/data
P=$B/research/diamond_repro_20261019
PY=$B/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NOJUDGE=1
cd $P/saver_atari || exit 1
echo "== $(date -Is) A9 host=$(hostname) job=$SLURM_JOB_ID CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
$PY -B -c "import sys, torch; print('python', sys.executable); print('torch', torch.__file__, torch.cuda.is_available()); print('on /l:', [p for p in sys.path if p.startswith('/l/')])" || exit 1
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
rc=$?
if grep -q '"advanced": true' out/boxing_a9dev/a9_config.json 2>/dev/null; then
  step boxing_fresh4 Boxing OUTSUB=_fresh4 ARMS=$AB SEED0=20261501 NW=600 NEP=60
fi
echo "== $(date -Is) A9 done rc=$rc"
exit $rc
