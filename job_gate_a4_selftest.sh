#!/bin/bash
# Synthetic self-test of saver_atari/gate_a4.py (no log read), then commit the script (A4.7.4: committed before the read).
#SBATCH -J gatea4test
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/gatea4test_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
sha256sum $P/saver_atari/gate_a4.py
G_SELFTEST=1 /nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/gate_a4.py && \
git -C $P add saver_atari/gate_a4.py job_gate_a4_selftest.sh && git -C $P commit -q -m "gate_a4.py: A4.7 read (G5, G6 Holm, G4), synthetic self-test passed in job $SLURM_JOB_ID

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- saver_atari/gate_a4.py job_gate_a4_selftest.sh && echo "commit $(git -C $P rev-parse --short HEAD)"
