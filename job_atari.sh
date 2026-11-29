#!/bin/bash
# DIAMOND Atari 100k reproduction, one game+seed per job (GAME=Qbert etc.). Fresh start, or resume from checkpoints/state.pt after pre-emption.
# Usage: sbatch -J dmd_qbert_s0 --export=ALL,GAME=Qbert,SEED=0 job_atari.sh
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH -J dmd_atari
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/logs/%x_%j.out
set -euo pipefail
# A queue line "WORKER:<n>" (docs/next_runs.txt) turns this job into a worker that serves docs/queue.txt.
[ "${GAME:-}" = WORKER ] && exec bash /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/worker.sh
# A4.19 (29 Nov): queue line "IdeaP:0" is the Idea P smoke, not a training run.
[ "${GAME:-}" = IdeaP ] && exec bash /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/job_ideap.sh
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_atari/bin/python
RUN=$P/runs/${GAME,,}_seed${SEED}
mkdir -p "$RUN" /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache
export WANDB_DIR=$RUN WANDB_MODE=offline PYTHONNOUSERSITE=1
export TRITON_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/triton TORCHINDUCTOR_CACHE_DIR=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.compile_cache/inductor
# 10 min before the 3-day limit Slurm sends USR1 to this shell: requeue the job (resumes from the last epoch).
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} seed=${SEED} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
$PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "$(date -Is) no usable GPU on $(hostname) (CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}); exiting"; exit 3; }
if [ -f "$RUN/checkpoints/state.pt" ]; then
  echo "resume from $RUN"; cd "$RUN"
  [ -f checkpoints/state.bk ] && { echo "interrupted save: restoring state.bk"; mv checkpoints/state.bk checkpoints/state.pt; }
  $PY src/main.py common.resume=True common.devices=all hydra.output_subdir=null hydra.run.dir=. &
  PID=$!; wait $PID || wait $PID
else
  echo "fresh start -> $RUN"; cd "$P/code"
  $PY src/main.py env.train.id=${GAME}NoFrameskip-v4 common.devices=all common.seed=${SEED} hydra.run.dir="$RUN" wandb.mode=offline &
  PID=$!; wait $PID || wait $PID
fi

# Chain: when this run is over, submit the next waiting run from docs/next_runs.txt (lines GAME:SEED), so queued runs
# start without any login-node helper. flock guards concurrent finishers.
if [ -f "$RUN/.run_is_over" ]; then
  Q=$P/docs/next_runs.txt
  ( flock 9; nxt=$(head -1 "$Q" 2>/dev/null || true)
    if [ -n "$nxt" ]; then sed -i 1d "$Q"; cd "$P"
      if [[ $nxt == PACK:* ]]; then IFS=: read -r _ g ss <<< "$nxt"; n=$(wc -w <<< "$ss")   # PACK:Game:seed seed ...
        sbatch -J dmd_${g,,}_pack --gres=gpu:$n -c $((8*n)) --mem=$((64*n))G --exclude=gpu-47,gpu-13,gpu-34 --export=ALL,GAME=$g,TAG=${g,,},SEEDS="$ss" job_atari_pack.sh && echo "$(date -Is) chain-submitted pack $g seeds $ss"
      else IFS=: read -r g s <<< "$nxt"
        sbatch -J dmd_${g,,}_s$s --exclude=gpu-47,gpu-13,gpu-34 --export=ALL,GAME=$g,SEED=$s job_atari.sh && echo "$(date -Is) chain-submitted $g seed $s"; fi
    fi ) 9>"$P/docs/next_runs.lock" || true   # a refused sbatch (job cap) must not end the script before the SAVER eval
fi

# SAVER evaluation (saver_atari/PLAN.md): the job that finishes a game's 5th run evaluates that game on its own GPU.
# mkdir is an atomic claim, so only one job runs it. Boxing was evaluated separately (job 341767).
if [ -f "$RUN/.run_is_over" ] && [ "$GAME" != Boxing ]; then
  G=${GAME,,}; ok=1; for k in 0 1 2 3 4; do [ -f "$P/runs/${G}_seed$k/.run_is_over" ] || ok=0; done
  if [ $ok = 1 ] && mkdir "$P/saver_atari/out/$G.claimed" 2>/dev/null; then
    echo "$(date -Is) all 5 $GAME runs over: SAVER evaluation in this job"
    cd "$P/saver_atari"; EPY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
    TORCH_HOME=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.torch_home $EPY -B eval_saver.py run --game "$GAME" && \
    TORCH_HOME=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/.torch_home $EPY -B eval_saver.py analyze --game "$GAME" || echo "$(date -Is) SAVER evaluation failed"
  fi
fi
