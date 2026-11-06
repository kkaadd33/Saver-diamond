#!/bin/bash
# Worker job for the DIAMOND reproduction. Runs queued runs (docs/queue.txt, one "Game:seed" per line) one after
# another on each of its GPUs ("lanes"). Survives the 3-day limit (requeues itself, then resumes the run each lane held:
# docs/workers/<jobid>_<lane>.cur). While work is queued it fills free job slots (cap: 8 submitted jobs per user) with
# more workers, so nothing depends on a login node or a chat session.
# Usage: sbatch -J dmd_worker worker.sh                     (1 GPU)
#        sbatch -J dmd_worker --gres=gpu:2 -c 16 --mem=128G worker.sh   (2 lanes)
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH --exclude=gpu-13,gpu-47,gpu-34
#SBATCH -o /l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019/logs/%x_%j.out
set -uo pipefail
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
Q=$P/docs/queue.txt; LK=$P/docs/queue.lock; W=$P/docs/workers; FAILED=$P/docs/failed_runs.txt; mkdir -p "$W"
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
IFS=, read -ra G <<< "$CUDA_VISIBLE_DEVICES"; NL=${#G[@]}
NT=$(( ${SLURM_CPUS_ON_NODE:-8} / NL )); [ $NT -lt 1 ] && NT=1
echo "== $(date -Is) worker job=$SLURM_JOB_ID host=$(hostname) gpus=$CUDA_VISIBLE_DEVICES lanes=$NL threads/lane=$NT"

pop() { ( flock 9; l=$(head -1 "$Q" 2>/dev/null || true); [ -n "$l" ] && sed -i 1d "$Q"; echo "$l" ) 9>"$LK"; }
push_back() { ( flock 9; echo "$1" >> "$Q" ) 9>"$LK"; }

lane() {
  local i=$1 cur=$W/${SLURM_JOB_ID}_$1.cur item g s short script run
  while :; do
    item=$(cat "$cur" 2>/dev/null || true)
    if [ -z "$item" ]; then item=$(pop); [ -z "$item" ] && break; echo "$item" > "$cur"; fi
    IFS=: read -r g s <<< "$item"
    if [ "$g" = Boxing ]; then short=box; script=job_boxing.sh; run=$P/runs/boxing_seed$s
    else short=${g,,}; script=job_atari.sh; run=$P/runs/${g,,}_seed$s; fi
    echo "$(date -Is) lane $i: $g seed $s"
    OMP_NUM_THREADS=$NT MKL_NUM_THREADS=$NT CUDA_VISIBLE_DEVICES=${G[$i]} GAME=$g SEED=$s \
      bash "$P/$script" >> "$P/logs/dmd_${short}_s${s}_${SLURM_JOB_ID}.out" 2>&1
    if [ -f "$run/.run_is_over" ]; then echo "$(date -Is) lane $i: $g seed $s finished"; rm -f "$cur"; continue; fi
    # Not finished and not requeued: count a strike; two strikes -> record and drop (two-strikes rule).
    n=$(grep -c "^$item\$" "$FAILED" 2>/dev/null || true); echo "$item" >> "$FAILED"; rm -f "$cur"
    echo "$(date -Is) lane $i: $g seed $s stopped without finishing (strike $((n + 1)))"
    [ "${n:-0}" -lt 1 ] && push_back "$item"
    sleep 120
  done
  echo "$(date -Is) lane $i: queue empty"
}

filler() {
  while :; do
    sleep 900
    [ -s "$Q" ] || continue
    ( flock 9; n=$(squeue -u "$USER" -h | wc -l)
      if [ "$n" -lt 8 ] && [ -s "$Q" ]; then sbatch -J dmd_worker "$P/worker.sh" && echo "$(date -Is) filler: started a worker ($n jobs before)"; fi
    ) 9>"$LK.fill"
  done
}

filler & FP=$!
LP=(); for i in $(seq 0 $((NL - 1))); do lane "$i" & LP+=($!); done
for p in "${LP[@]}"; do wait "$p" || wait "$p"; done
kill "$FP" 2>/dev/null
echo "$(date -Is) worker done"
