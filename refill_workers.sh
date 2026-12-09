#!/bin/bash
# 1 Dec (Khaled: "if his GPUs are not fully used, you can use them"). Called by job_watch.sh every 30 min; DRY=1 only prints.
# Group member has GPU jobs (running or waiting) on long: our cap is 7. He has none: our cap is 11 (GPU cap rule, 27 Nov).
# GPUs above 7 are borrowed workers (dmd_worker_bor*), which yield_borrow.sh cancels when one of his jobs waits for GPUs.
# One worker per call, only when runs are queued; the long partition holds at most 12 GPUs for the shared login.
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
gp() { awk '{n=$NF; gsub(/.*gpu[:=]?/,"",n); gsub(/[^0-9].*/,"",n); s+=(n==""?1:n)} END{print s+0}'; }
[ -s "$P/docs/queue.txt" ] || exit 0
others=$(squeue -h -u "$USER" -p long -o '%j %b' | grep -vE '^(dmd_|checks_)' | grep gpu | gp)
ours=$(squeue -h -u "$USER" -o '%j %b' | grep -E '^dmd_worker' | gp)
long=$(squeue -h -u "$USER" -p long -t R,PD -o '%j %b' | grep gpu | gp)
cap=11; [ "$others" -gt 0 ] && cap=$(cat "$P/docs/workers/shared_cap" 2>/dev/null || echo 7)   # 6 Dec (Khaled: spare GPUs for his friend): file sets it
room=$(( 12 - long )); want=$(( cap - ours ))
msg="refill: others $others, ours $ours, long used $long, cap $cap"
if [ $want -le 0 ] || [ $room -le 0 ]; then [ "${DRY:-0}" = 1 ] && echo "$msg: nothing to add"; exit 0; fi
n=2; [ $want -lt 2 ] || [ $room -lt 2 ] && n=1
name=dmd_worker_r$(date +%d%H%M); [ $(( ours + n )) -gt 7 ] && name=dmd_worker_bor$(date +%d%H%M)
if [ "${DRY:-0}" = 1 ]; then echo "$msg: would submit $name with $n GPU(s)"; exit 0; fi
if [ $n -eq 2 ]; then sbatch --exclude='gpu-[01,05,12-13,21,24,34,38,43,47,56]' -J $name --gres=gpu:2 -c 16 --mem=128G "$P/worker.sh" >/dev/null; else sbatch --exclude='gpu-[01,05,12-13,21,24,34,38,43,47,56]' -J $name --gres=gpu:1 "$P/worker.sh" >/dev/null; fi \
  && echo "$(date -Is) $msg: submitted $name with $n GPU(s)" >> "$P/docs/WATCH.txt"
exit 0
