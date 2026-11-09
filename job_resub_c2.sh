#!/bin/bash
# Resubmit CSCC worker c2 after the A4 smoke (it was cancelled while pending to free the CSCC slot).
#SBATCH -J resub_c2
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/resub_c2_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
J=$(sbatch --parsable -p cscc-gpu-p --qos=cscc-gpu-qos --account=cscc-users --time=2-00:00:00 -J dmd_worker_c2 $P/worker.sh) && echo "$(date -Is) CSCC worker c2 resubmitted as $J after A4 smoke" >> $P/docs/RUNS.md
