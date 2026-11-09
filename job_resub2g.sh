#!/bin/bash
# Resubmit the 2-GPU worker that was cancelled while pending (381082) to free a long-QOS submit slot for the A16 fresh block.
# Runs after the fresh job ends (afterany), on the CPU partition (separate QOS). Retries every 20 min while the long submit limit is hit.
#SBATCH -J resub2g
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/resub2g_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
J=$(sbatch --parsable -J dmd_worker_2g4 --gres=gpu:2 -c 16 --mem=128G $P/worker.sh) && { echo "$(date -Iseconds) 2-GPU worker resubmitted as $J (replaces 381082, cancelled while pending to free a long submit slot for A16 fresh)" >> $P/docs/RUNS.md; exit 0; }
echo "submit failed, retry in 20 min"; sbatch --begin=now+20minutes $P/job_resub2g.sh
