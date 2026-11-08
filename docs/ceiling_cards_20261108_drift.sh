#!/bin/bash
# Exploratory, report-only: ceiling card 2 drift profile on A15 DEV npz (docs/ceiling_cards_20261108.md). CPU, numpy only.
#SBATCH -J cc_drift
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 0-00:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/cc_drift_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
echo "commit $(git -C $P rev-parse --short HEAD) start $(date -Iseconds)"
sha256sum $P/docs/ceiling_cards_20261108_drift.py $P/docs/ceiling_cards_20261108_drift.sh
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/docs/ceiling_cards_20261108_drift.py
echo "exit $?"
