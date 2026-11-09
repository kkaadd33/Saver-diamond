#!/bin/bash
# A16 DEV screen (saver_atari/PLAN.md A16): step localisation on A15 DEV npz. CPU, numpy only. Writes the pick and commits a copy.
#SBATCH -J a16_dev
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-01:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16_dev_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
OUT=/nfs-stor/zhiqiang.shen/khaled_backup/data/research/diamond_repro_20261019/saver_atari/out
echo "commit $(git -C $P rev-parse --short HEAD) start $(date -Iseconds) host $(hostname)"
sha256sum $P/saver_atari/a16_steploc.py $P/saver_atari/job_a16.sh
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/a16_steploc.py dev; rc=$?
echo "exit $rc"
[ $rc = 0 ] && [ -f $OUT/qbert_a15dev/a16_pick.json ] || exit 1
cp $OUT/qbert_a15dev/a16_pick.json $P/saver_atari/a16_pick.json && sha256sum $P/saver_atari/a16_pick.json
git -C $P add saver_atari/a16_pick.json && git -C $P commit -q -m "A16 DEV pick (job $SLURM_JOB_ID), frozen before the fresh block is read

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUajz17tqbdypb3kj2N1" -- saver_atari/a16_pick.json && echo "pick committed $(git -C $P rev-parse --short HEAD)"
