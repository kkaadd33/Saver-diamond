#!/bin/bash
# Light login-node watchdog (sleeps; one squeue/scontrol call per job every 5 min).
# Jobs submitted before the self-requeue trap existed are killed at the 3-day limit. ~20 min before EndTime, requeue
# them (they resume from the last epoch checkpoint). If requeue fails and the job disappears before its run is over,
# resubmit it with the current job script (which resumes and has the trap).
# Usage: nohup setsid ./requeue_watchdog.sh "327231:box:0 327232:box:1 ..." > logs/watchdog.log 2>&1 &
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
read -ra JOBS <<< "$1"
declare -A DONE
while :; do
  left=0
  for spec in "${JOBS[@]}"; do
    IFS=: read -r jid game seed <<< "$spec"; [ -n "${DONE[$jid]:-}" ] && continue; left=1
    run=$P/runs/$([ "$game" = box ] && echo boxing || echo "$game")_seed$seed
    if [ -f "$run/.run_is_over" ]; then DONE[$jid]=over; echo "$(date -Is) $jid run over"; continue; fi
    st=$(squeue -j "$jid" -h -o %T 2>/dev/null)
    if [ -z "$st" ]; then
      echo "$(date -Is) $jid gone, run not over -> resubmit $game seed $seed"; cd $P
      if [ "$game" = box ]; then sbatch -J dmd_box_s$seed --export=ALL,SEED=$seed job_boxing.sh
      else sbatch -J dmd_${game}_s$seed --exclude=gpu-47 --export=ALL,GAME=${game^},SEED=$seed job_atari.sh; fi
      DONE[$jid]=resubmitted; continue
    fi
    if [ "$st" = RUNNING ]; then
      end=$(date -d "$(scontrol show job "$jid" | grep -oP 'EndTime=\K[^ ]+')" +%s); now=$(date +%s)
      if [ $((end - now)) -lt 1200 ]; then
        echo "$(date -Is) $jid ends in $(( (end - now) / 60 )) min -> scontrol requeue"
        scontrol requeue "$jid" && DONE[$jid]=requeued || echo "$(date -Is) $jid requeue FAILED (will resubmit when gone)"
      fi
    fi
  done
  [ $left = 0 ] && { echo "$(date -Is) all handled, exit"; exit 0; }
  sleep 300
done
