#!/bin/bash
# DIAMOND trained with SAVER imagination (saver_atari/PLAN_AGENT.md), one game+seed per job; code_saver/ overlay.
# Usage: sbatch -J dmd_qbertsaver_s0 --export=ALL,GAME=Qbert,SEED=0 job_saver_agent.sh
#        smoke: add SMOKE=1 (tiny run on existing snapshots; RUN=runs/_smoke_saver_<game>)
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -J dmd_saver
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/logs/%x_%j.out
set -euo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_atari/bin/python
if [ "${SMOKE:-0}" = 1 ]; then RUN=$P/runs/_smoke_saver_${GAME,,}_${SEED:-0}; export SAVER_SNAP_DIR=$P/runs/${GAME,,}_saver_seed0/checkpoints/agent_versions
  EXTRA="collection.train.num_steps_total=5300 training.num_final_epochs=1 denoiser.training.steps_first_epoch=100 rew_end_model.training.steps_first_epoch=100 actor_critic.training.steps_first_epoch=200 actor_critic.training.steps_per_epoch=100 collection.test.num_final_episodes=2"
else RUN=$P/runs/${GAME,,}_saver_seed${SEED}; EXTRA=""; fi
mkdir -p "$RUN" /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache
export WANDB_DIR=$RUN WANDB_MODE=offline PYTHONNOUSERSITE=1 SAVER_IMAGINATION=1
# Arms by seed label (PLAN_AGENT.md A2, A3.7): 0-9 SAVER, 10-19 random flags, 20-29 DIAMOND 6 steps, 30-74 code_saver2 arms (job_arms.sh), 80-89 More imagination, 90-99 Baseline alarm.
case "${SEED:-0}" in ?) ;; 1?) export SAVER_RANDOM_FLAGS=1;; 2?) export SAVER_IMAGINATION=0; EXTRA="$EXTRA world_model_env.diffusion_sampler.num_steps_denoising=6";;
  3[0-9]|4[0-4]|5[0-4]|6[0-9]|7[0-4]|1[0-2][0-9]|13[0-4]) exec bash "$P/job_arms.sh";;   # A4.7 (16 Nov): 35-39, 110-134
  8?) ARM=more_imagination; export SAVER_IMAGINATION=0; EXTRA="${EXTRA// actor_critic.training.steps_per_epoch=100/} actor_critic.training.steps_per_epoch=760";;
  9?) ARM=baseline_alarm; export SAVER_IMAGINATION=0;;
  *) echo "unknown label ${SEED:-}"; exit 2;; esac
if [ "${SMOKE:-0}" = 1 ] && [ -n "${ARM:-}" ]; then RUN=${RUN}_${SLURM_JOB_ID}; mkdir -p "$RUN"; export WANDB_DIR=$RUN; fi   # a repeat smoke of 80-99 must really run
{ echo "$(date -Is) job=${SLURM_JOB_ID} game=${GAME} label=${SEED:-} host=$(hostname) SAVER_IMAGINATION=${SAVER_IMAGINATION} SAVER_RANDOM_FLAGS=${SAVER_RANDOM_FLAGS:-0} EXTRA=${EXTRA}"; git -C "$P" rev-parse HEAD; (cd "$P/code_saver/src" && find . -name "*.py" | sort | xargs sha256sum | sha256sum); nvidia-smi -L; } >> "$P/docs/manifests/${GAME}_${SEED:-0}.txt" 2>&1 || true
[ -z "${ARM:-}" ] || echo "arm=${ARM} code=code_saver" >> "$P/docs/manifests/${GAME}_${SEED:-0}.txt" || true
export TRITON_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/triton TORCHINDUCTOR_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/inductor
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} game=${GAME} seed=${SEED:-} smoke=${SMOKE:-0} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
$PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "$(date -Is) no usable GPU on $(hostname); exiting"; exit 3; }
if [ -f "$RUN/checkpoints/state.pt" ]; then
  echo "resume from $RUN"; cd "$RUN"
  [ -f checkpoints/state.bk ] && { echo "interrupted save: restoring state.bk"; mv checkpoints/state.bk checkpoints/state.pt; }
  $PY src/main.py common.resume=True common.devices=all hydra.output_subdir=null hydra.run.dir=. &
  PID=$!; wait $PID || wait $PID
else
  echo "fresh start -> $RUN"; cd "$P/code_saver"
  $PY src/main.py env.train.id=${GAME}NoFrameskip-v4 common.devices=all common.seed=${SEED:-0} hydra.run.dir="$RUN" wandb.mode=offline $EXTRA &
  PID=$!; wait $PID || wait $PID
fi
