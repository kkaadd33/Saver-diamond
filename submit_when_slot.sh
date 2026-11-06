#!/bin/bash
# Light login-node loop: submit queued single-GPU runs as soon as the per-user cap of 8 submitted jobs allows.
# Usage: nohup setsid ./submit_when_slot.sh "Qbert:3 Qbert:4" >> logs/submit_when_slot.log 2>&1 < /dev/null &
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019; cd $P
read -ra Q <<< "$1"
while [ ${#Q[@]} -gt 0 ]; do
  n=$(squeue -u "$USER" -h | wc -l)
  if [ "$n" -lt 8 ]; then
    IFS=: read -r game seed <<< "${Q[0]}"
    if sbatch -J dmd_${game,,}_s$seed --exclude=gpu-47 --export=ALL,GAME=$game,SEED=$seed job_atari.sh; then
      echo "$(date -Is) submitted $game seed $seed (jobs before: $n)"; Q=("${Q[@]:1}")
    fi
  fi
  sleep 300
done
echo "$(date -Is) queue empty, exit"
