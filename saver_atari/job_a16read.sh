#!/bin/bash
# A16 confirmation read (saver_atari/PLAN.md A16). Runs only if the DEV pick advanced AND is committed in git.
#SBATCH -J a16_read
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16_read_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
echo "commit $(git -C $P rev-parse --short HEAD) start $(date -Iseconds)"
git -C $P log --oneline -1 -- saver_atari/a16_pick.json | grep -q . || { echo "pick not committed: stop"; exit 1; }
grep -q '"advance": true' $P/saver_atari/a16_pick.json || { echo "A16 DEV did not advance: kill rule, fresh block not read"; exit 0; }
sha256sum $P/saver_atari/a16_steploc.py $P/saver_atari/a16_pick.json
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/a16_steploc.py fresh
echo "exit $?"
