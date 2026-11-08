#!/bin/bash
# Exploratory, report-only: SF-2 window-level E oracle and WE-gain split on A15 DEV npz (docs/ROOT_CAUSE_IDEAS_20261108.md SF-2).
#SBATCH -J saver_sf2
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/sf2_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
D=/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out
echo "commit $(git -C $P rev-parse --short HEAD)"
sha256sum $P/saver_atari/sf2_oracle.py $P/saver_atari/job_sf2.sh
sha256sum $D/qbert_a15dev/run*.npz $D/boxing_a15dev/run*.npz
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/sf2_oracle.py $D $P/saver_atari/sf2_reports qbert boxing
echo "exit $?"
