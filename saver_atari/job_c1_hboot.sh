#!/bin/bash
# Report-only: C1 with hierarchical bootstrap for Qbert, Krull, Boxing (MASTER_PLAN S9, AB 5.4).
#SBATCH -J saver_c1h
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/c1_hboot_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
echo "commit $(git -C $P rev-parse --short HEAD)"
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/c1_hboot.py qbert krull boxing
