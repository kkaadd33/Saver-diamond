#!/bin/bash
# 6 Dec: the one G5/G6 read (A4.16.2), run by itself as soon as every label of docs/a4_started_set.txt is over. Until then it checks
# every 30 min (a chain of short jobs). gate_a4.py refuses if saver_atari/RESULT_a4.md exists, so it can only read once.
#SBATCH -J a4_read
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 0-00:15:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a4_read_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; export PYTHONNOUSERSITE=1
[ -e saver_atari/RESULT_a4.md ] && { echo "RESULT_a4.md exists: read already done, chain ends"; exit 0; }
open=""; for l in $(cat docs/a4_started_set.txt); do [ -e runs/qbert_saver_seed$l/.run_is_over ] || open="$open $l"; done
if [ -n "$open" ]; then echo "$(date -Is) still open:$open; next check in 30 min"; sbatch --begin=now+30minutes $P/job_read_a4.sh >/dev/null; exit 0; fi
sha256sum saver_atari/gate_a4.py
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I saver_atari/gate_a4.py > /dev/null 2>&1; rc=$?
[ -e saver_atari/RESULT_a4.md ] && echo "$(date -Is) G5/G6 read once (A4.16.2, job $SLURM_JOB_ID, gate_a4.py $(sha256sum saver_atari/gate_a4.py | cut -c1-16)): saver_atari/RESULT_a4.md written" >> docs/RUNS.md \
  || echo "$(date -Is) Problem: G5/G6 read job $SLURM_JOB_ID ended (rc $rc) without RESULT_a4.md; see joblogs/a4_read_$SLURM_JOB_ID.out" >> docs/WATCH.txt
