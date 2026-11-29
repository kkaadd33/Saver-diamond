#!/bin/bash
# Idea P smoke (saver_atari/PLAN_AGENT.md A4.19), run by a worker lane for the queue line "IdeaP:0" (job_atari.sh hands GAME=IdeaP here).
# Exit codes for worker.sh: 3 = no usable GPU (label back to queue head, no strike); 2 = script failure (strike, label to the tail).
# Resumable: per (agent, arm) json files are skipped. On success writes runs/ideap_seed0/.run_is_over (worker marks it finished).
# DRY=1: CPU pipeline check into saver_atari/out/ideap_dry (no GPU check, no marker).
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data
PY=$B/envs/diamond_eval/bin/python; RUN=$P/runs/ideap_seed${SEED:-0}; mkdir -p "$RUN"
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home
echo "== $(date -Is) Idea P host=$(hostname) job=${SLURM_JOB_ID:-} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset} dry=${DRY:-0} commit=$(git -C $P rev-parse --short HEAD 2>/dev/null)"
(cd $P/saver_atari && sha256sum ideap_pilot.py PLAN_AGENT.md)
if [ "${DRY:-0}" != 1 ]; then
  $PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "$(date -Is) no usable GPU on $(hostname); exiting"; exit 3; }
fi
$PY -I $P/saver_atari/ideap_pilot.py 2>&1 | grep -v "^W1\|[Ww]arn"; rc=${PIPESTATUS[0]}
[ $rc = 0 ] || { echo "$(date -Is) ideap_pilot.py exit $rc"; exit 2; }
[ "${DRY:-0}" = 1 ] || touch "$RUN/.run_is_over"
echo "== $(date -Is) Idea P done"
