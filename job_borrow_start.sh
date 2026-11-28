#!/bin/bash
# A4.15 "b": after the new-game smoke job ends (frees a long job slot), submit one borrowed 1-GPU worker on long, unless a group-member
# job is waiting. yield_borrow.sh (via job_watch.sh) cancels it again whenever a group-member job is pending.
#SBATCH -J a415_borrow
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a415_borrow_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
OURS='^(dmd_|kg_|krull|a4|saver|pushfront|restore|checks|syncheck|requeue)'
if [ "$(squeue -h -u "$USER" -t PD -o %j | grep -vcE "$OURS")" -gt 0 ]; then echo "group-member job waiting: no borrow"; exit 0; fi
B=$(sbatch --parsable -J dmd_worker_bor1 --gres=gpu:1 -c 8 --mem=64G --exclude=gpu-01,gpu-05,gpu-12,gpu-13,gpu-23,gpu-24,gpu-34,gpu-43,gpu-47,gpu-56,gpu-62,gpu-63 "$P/worker.sh") || { echo "submit failed"; exit 1; }
echo "$(date -Is) a415_borrow: borrowed 1-GPU worker $B submitted (long)" >> "$P/docs/RUNS.md"; echo "borrow worker $B"
