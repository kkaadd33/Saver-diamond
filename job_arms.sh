#!/bin/bash
# New-code arms of saver_atari/PLAN_AGENT.md A3.7, one game+label per job. Reached from job_saver_agent.sh by exec, so worker.sh
# and the queue entry (Qbert+SAVER:30) stay as they are. Runs from code_saver2/ = code_saver/ + code_saver2_changes/.
# Usage: sbatch -J dmd_qbertarm_s30 --export=ALL,GAME=Qbert,SEED=30 job_arms.sh
#        smoke: add SMOKE=1 (tiny run on saved snapshots, own folder per job; runs tests/test_arms.py first)
# Only a smoke builds code_saver2/. A passed smoke links code_saver2.ok_<arm> to its tree, and a real fresh start runs that tree.
# So: smoke the arm first, then queue its labels. A later edit or rebuild reaches real starts only after that arm's next smoke passes.
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -J dmd_arms
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/logs/%x_%j.out
set -euo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_atari/bin/python
CODE=$P/code_saver2; CH=$P/code_saver2_changes
# Arms by label (PLAN_AGENT.md A3.7). 65-69 are the h rescue labels. Any other label stops here.
case "${SEED:-}" in
  3[0-9]|13[0-4]) ARM=averaged; export SAVER_IMAGINATION=0;;   # A4.7 adds 35-39, 130-134
  4[0-4]) ARM=truncate; export SAVER_IMAGINATION=1;;
  5[0-4]) ARM=lucid;    export SAVER_IMAGINATION=1;;
  6[0-9]) ARM=h;        export SAVER_IMAGINATION=1;;
  7[0-4]) ARM=retry;    export SAVER_IMAGINATION=1;;
  10[0-4]|11[0-9]) ARM=dgmask; export SAVER_IMAGINATION=0;;   # A4 dG mask (PLAN_AGENT.md A4); A4.7 adds 110-119
  10[5-9]|12[0-4]) ARM=rndmask; export SAVER_IMAGINATION=0;;  # A4 random mask; A4.7 adds 120-124
  *) echo "unknown label ${SEED:-}"; exit 2;;
esac
export SAVER_ARM=$ARM; unset SAVER_RANDOM_FLAGS
OK=$P/code_saver2.ok_$ARM
if [ "${SMOKE:-0}" = 1 ]; then RUN=$P/runs/_smoke_saver_${GAME,,}_${SEED}_${SLURM_JOB_ID}; export SAVER_SNAP_DIR=${SAVER_SNAP_DIR:-$P/runs/${GAME,,}_saver_seed0/checkpoints/agent_versions}
  EXTRA="collection.train.num_steps_total=5300 training.num_final_epochs=1 denoiser.training.steps_first_epoch=100 rew_end_model.training.steps_first_epoch=100 actor_critic.training.steps_first_epoch=200 actor_critic.training.steps_per_epoch=100 collection.test.num_final_episodes=2"
else RUN=$P/runs/${GAME,,}_saver_seed${SEED}; EXTRA=""; fi
mkdir -p "$RUN" /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache
export WANDB_DIR=$RUN WANDB_MODE=offline PYTHONNOUSERSITE=1

stale() {   # true when $CODE is not built or differs from code_saver2_changes/
  local f
  [ -f "$CODE/.built" ] || return 0
  for f in $(cd "$CH" && find src tests -name "*.py"); do cmp -s "$CH/$f" "$CODE/$f" || return 0; done
  return 1
}
build() {   # a new tree each time, swapped in by symlink, so a job that pinned the old one keeps it. code_saver/ is only read here
  stale || return 0
  local v=$CODE.$(date +%Y%m%d%H%M%S)
  rsync -a --exclude=__pycache__ --exclude='tmp*wandb-*' "$P/code_saver/" "$v/"
  rsync -a --exclude=__pycache__ "$CH/" "$v/"
  (cd "$v/src" && find . -name "*.py" | sort | xargs sha256sum) > "$P/docs/code_saver2_sha256.txt"
  date -Is > "$v/.built"
  ln -sfn "$v" "$CODE.tmp"; mv -T "$CODE.tmp" "$CODE"
  echo "$(date -Is) built $v"
}
SRC=$RUN/src
[ -f "$RUN/checkpoints/state.bk" ] && { echo "interrupted save: restoring state.bk"; mv -f "$RUN/checkpoints/state.bk" "$RUN/checkpoints/state.pt"; }
# Died before its first save: a retry would hit mkdir(exist_ok=False). agent_versions/ means it got further, so that case fails loudly instead.
if [ -d "$RUN/checkpoints" ] && [ ! -f "$RUN/checkpoints/state.pt" ] && [ ! -d "$RUN/checkpoints/agent_versions" ]; then
  echo "$(date -Is) fresh start died before its first save: moving it aside"; mv "$RUN" "$RUN.aborted.$(date +%s)"; mkdir -p "$RUN"
fi
if [ ! -f "$RUN/checkpoints/state.pt" ]; then
  if [ "${SMOKE:-0}" = 1 ]; then ( flock 9; build ) 9>"$P/docs/code_saver2.lock"
  else
    [ -e "$OK" ] || { echo "no passed smoke for arm $ARM: $OK missing"; exit 2; }
    CODE=$OK
    stale && echo "WARNING: $OK differs from code_saver2_changes/, running the smoked tree"
  fi
  CODE=$(readlink -f "$CODE"); SRC=$CODE/src
fi

{ echo "$(date -Is) job=${SLURM_JOB_ID} game=${GAME} label=${SEED} host=$(hostname) arm=${ARM} code=${SRC} SAVER_ARM=${SAVER_ARM} SAVER_IMAGINATION=${SAVER_IMAGINATION} SAVER_SNAP_DIR=${SAVER_SNAP_DIR:-default} EXTRA=${EXTRA}"; git -C "$P" rev-parse HEAD; (cd "$SRC" && find . -name "*.py" | sort | xargs sha256sum | sha256sum); nvidia-smi -L; } >> "$P/docs/manifests/${GAME}_${SEED}.txt" 2>&1 || true
export TRITON_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/triton TORCHINDUCTOR_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/inductor
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} game=${GAME} seed=${SEED} arm=${ARM} smoke=${SMOKE:-0} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
$PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "$(date -Is) no usable GPU on $(hostname); exiting"; exit 3; }
if [ "${SMOKE:-0}" = 1 ] && [ "$SRC" = "$CODE/src" ]; then (cd "$CODE" && PYTHONPATH=src $PY tests/test_arms.py); fi
if [ -f "$RUN/checkpoints/state.pt" ]; then
  echo "resume from $RUN"; cd "$RUN"
  f=$(ls checkpoints/agent_versions/agent_epoch_*.pt 2>/dev/null | tail -1 || true)   # a kill can leave the newest copy partial; the samplers would crash on it at every resume
  [ -z "$f" ] || $PY -c "import torch,sys; torch.load(sys.argv[1],map_location='cpu')" "$f" || { echo "partial $f set aside"; mv "$f" "$f.partial"; }
  $PY src/main.py common.resume=True common.devices=all hydra.output_subdir=null hydra.run.dir=. &
  PID=$!; wait $PID || wait $PID
else
  echo "fresh start -> $RUN"; cd "$CODE"
  $PY src/main.py env.train.id=${GAME}NoFrameskip-v4 common.devices=all common.seed=${SEED} hydra.run.dir="$RUN" wandb.mode=offline $EXTRA &
  PID=$!; wait $PID || wait $PID
fi
if [ "${SMOKE:-0}" = 1 ] && [ -f "$RUN/.run_is_over" ] && [ "$SRC" = "$CODE/src" ]; then
  ln -sfn "$CODE" "$OK.tmp"; mv -T "$OK.tmp" "$OK"; echo "$(date -Is) smoke passed: $OK -> $CODE"
fi
