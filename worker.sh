#!/bin/bash
# Worker job for the DIAMOND reproduction. Runs queued runs (docs/queue.txt, one "Game:seed" per line) one after
# another on each of its GPUs ("lanes"). Survives the 3-day limit (requeues itself, then resumes the run each lane held:
# docs/workers/<jobid>_<lane>.cur). A worker keeps its job slot busy across runs, so queued runs never need a free slot
# (cap: 8 submitted jobs per user). No wait/poll loops: the cluster's submit filter rejects them.
# Started either directly (sbatch -J dmd_worker worker.sh) or by a finishing job that reads a "WORKER:<n>" line from
# docs/next_runs.txt (job_atari.sh execs this file when GAME=WORKER).
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/logs/%x_%j.out
set -uo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
Q=$P/docs/queue.txt; LK=$P/docs/queue.lock; W=$P/docs/workers; FAILED=$P/docs/failed_runs.txt; mkdir -p "$W"
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
IFS=, read -ra G <<< "$CUDA_VISIBLE_DEVICES"; NL=${#G[@]}
NT=$(( ${SLURM_CPUS_ON_NODE:-8} / NL )); [ $NT -lt 1 ] && NT=1
echo "== $(date -Is) worker job=$SLURM_JOB_ID host=$(hostname) gpus=$CUDA_VISIBLE_DEVICES lanes=$NL threads/lane=$NT"
# Fill a free job slot (e.g. one left by a finished job without a chain step): runs still queued -> submit one more
# worker; sbatch is refused at the 8-job cap, which ends the cascade.
[ -s "$Q" ] && [ ! -e "$W/no_extra" ] && sbatch -J dmd_worker_f$SLURM_JOB_ID "$P/worker.sh" 2>&1 | sed 's/^/extra worker: /'
# 12 Nov, 23 Nov: while docs/workers/no_extra exists no extra worker may run (GPU cap 7, Khaled 23 Nov). Requeued old workers run
# their stored script and still submit an extra worker; that extra runs this file and exits here before taking a label.
if [ -e "$W/no_extra" ] && [[ $SLURM_JOB_NAME == dmd_worker_f* ]]; then echo "$(date -Is) no_extra: surplus extra worker $SLURM_JOB_ID exits"; exit 0; fi

pop() { ( flock 9; sed -i "/^[[:space:]]*$/d" "$Q" 2>/dev/null; l=$(head -1 "$Q" 2>/dev/null || true); [ -n "$l" ] && sed -i 1d "$Q"; echo "$l" ) 9>"$LK"; }
push_back() { ( flock 9; echo "$1" >> "$Q" ) 9>"$LK"; }
push_front() { ( flock 9; { echo "$1"; cat "$Q" 2>/dev/null; } > "$Q.new" && mv "$Q.new" "$Q" ) 9>"$LK"; }

lane() {
  local i=$1 cur=$W/${SLURM_JOB_ID}_$1.cur item g s short script run n
  while :; do
    item=$(cat "$cur" 2>/dev/null || true)
    if [ -z "$item" ]; then item=$(pop); [ -z "$item" ] && break; echo "$item" > "$cur"; fi
    IFS=: read -r g s <<< "$item"
    if [[ $g == *+SAVER ]]; then g=${g%+SAVER}; short=${g,,}saver; script=job_saver_agent.sh; run=$P/runs/${g,,}_saver_seed$s   # PLAN_AGENT.md
    elif [ "$g" = Boxing ]; then short=box; script=job_boxing.sh; run=$P/runs/boxing_seed$s
    else short=${g,,}; script=job_atari.sh; run=$P/runs/${g,,}_seed$s; fi
    echo "$(date -Is) lane $i: $g seed $s"; t0=$(date +%s)
    # 4 Dec: a start killed before its first save leaves an empty checkpoints/, and every restart then crashes on it. Move it aside (A3.5).
    if [ -d "$run/checkpoints" ] && [ -z "$(ls -A "$run/checkpoints")" ]; then mv "$run" "$run.aborted.$t0" && echo "$(date -Is) $item: never-trained start folder moved aside to $run.aborted.$t0" >> "$P/docs/RUNS.md"; fi
    OMP_NUM_THREADS=$NT MKL_NUM_THREADS=$NT CUDA_VISIBLE_DEVICES=${G[$i]} GAME=$g SEED=$s \
      bash "$P/$script" >> "$P/logs/dmd_${short}_s${s}_${SLURM_JOB_ID}.out" 2>&1; rc=$?
    if [ -f "$run/.run_is_over" ]; then echo "$(date -Is) lane $i: $g seed $s finished"; rm -f "$cur"; continue; fi
    # Exit 3 = no usable GPU on this node (9 Nov: gpu-01 struck the whole queue in 2 min). Not the run's fault: no strike, label back to
    # the queue head, this lane stops so the bad node cannot eat the queue.
    # 25 Nov: a broken GPU slot on gpu-12 ("CUDA device busy or unavailable") passed the exit-3 check, then failed every label in
    # ~12 s and drained all 71 queued runs. A run dying within 2 min is the lane's fault: treat it like exit 3.
    # 4 Dec: only the first time. If the same run already died this fast on another node, the run is at fault: count a strike, lane goes on.
    if [ $rc -ne 2 ] && [ $rc -ne 3 ] && [ $(( $(date +%s) - t0 )) -lt 120 ]; then
      grep -F "$item " "$P/docs/fastfail.txt" 2>/dev/null | grep -qv " $(hostname)\$" || rc=3
      echo "$item $(hostname)" >> "$P/docs/fastfail.txt"
    fi
    if [ $rc = 3 ]; then echo "$(date -Is) lane $i: no usable GPU on $(hostname): $item back to queue head, lane stops (no strike)"; push_front "$item"; rm -f "$cur"; echo "$(date -Is) Problem: worker $SLURM_JOB_ID lane $i no usable GPU on $(hostname)" >> "$P/docs/WATCH.txt"; break; fi
    # Not finished and not requeued: count a strike; two strikes -> record and drop (two-strikes rule).
    n=$(grep -c "^$item\$" "$FAILED" 2>/dev/null || true); echo "$item" >> "$FAILED"; rm -f "$cur"
    echo "$(date -Is) lane $i: $g seed $s stopped without finishing (strike $((${n:-0} + 1)))"
    # 29 Nov (A3.5: a struck label reruns at the queue head): gate, Krull and new-game labels go to the head, report-only ones to the tail.
    if [ "${n:-0}" -lt 1 ]; then if [[ $item =~ ^(Krull|Qbert|Amidar|BattleZone|Frostbite|KungFuMaster)\+SAVER: ]]; then push_front "$item"; else push_back "$item"; fi; fi
  done
  echo "$(date -Is) lane $i: queue empty"
}

LP=(); for i in $(seq 0 $((NL - 1))); do lane "$i" & LP+=($!); done
for p in "${LP[@]}"; do wait "$p" || wait "$p"; done
echo "$(date -Is) worker done"
