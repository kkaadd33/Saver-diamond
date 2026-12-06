#!/bin/bash
# A17 (saver_atari/PLAN.md, commit 24b00d6): cheap 1.0x flags vs dG on the stored A16/A16k/A16n arrays. CPU, numpy only. Exploratory,
# report-only. Commits a17_cheapflags.py and this file first (if changed), scores, then commits RESULT_cheapflags.md only if the sanity passed.
#SBATCH -J a17_cheap
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a17_cheapflags_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
F="saver_atari/a17_cheapflags.py saver_atari/job_a17.sh"; R=saver_atari/RESULT_cheapflags.md
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A17 host=$(hostname) job=$SLURM_JOB_ID"
git -C $P add $F && { git -C $P diff --cached --quiet -- $F || git -C $P commit -q -m "A17 script: cheap 1.0x flags vs dG (a17_cheapflags.py, job_a17.sh), committed before its job reads any number

$TR" -- $F; } || { echo "script commit failed: stop"; exit 1; }
export COMMIT=$(git -C $P rev-parse --short HEAD); echo "commit $COMMIT"; (cd $P && sha256sum $F saver_atari/a16_steploc.py)
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/a17_cheapflags.py; rc=$?
echo "== $(date -Is) A17 exit $rc"
[ $rc = 0 ] && [ -f $P/$R ] || exit 1
git -C $P add $R && git -C $P commit -q -m "A17 result (job $SLURM_JOB_ID): RESULT_cheapflags.md, cheap 1.0x flags vs dG, exploratory, report-only, no pick

$TR" -- $R && echo "result committed $(git -C $P rev-parse --short HEAD)"
