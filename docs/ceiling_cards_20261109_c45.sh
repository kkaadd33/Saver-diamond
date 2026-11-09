#!/bin/bash
# Exploratory, report-only: ceiling cards 4 (restart) and 5 (flag-and-mask) on A15 DEV npz (docs/ceiling_cards_20261108.md). CPU, numpy only.
#SBATCH -J cc_c45
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 0-00:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/cc_c45_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
echo "commit $(git -C $P rev-parse --short HEAD) start $(date -Iseconds)"
sha256sum $P/docs/ceiling_cards_20261109_c45.py $P/docs/ceiling_cards_20261109_c45.sh
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/docs/ceiling_cards_20261109_c45.py
echo "exit $?"
