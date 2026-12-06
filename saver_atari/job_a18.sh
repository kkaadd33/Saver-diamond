#!/bin/bash
# A18 (saver_atari/PLAN.md, commit 3646252): open audit items on the stored A16/A16k/A16n arrays. CPU, numpy/scipy only. Exploratory,
# report-only. Commits a18_audit.py and this file first (if changed), scores, then commits RESULT_a18_audit.md only if the sanity passed.
#SBATCH -J a18_audit
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-02:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a18_audit_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
F="saver_atari/a18_audit.py saver_atari/job_a18.sh"; R=saver_atari/RESULT_a18_audit.md
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A18 host=$(hostname) job=$SLURM_JOB_ID"
git -C $P add $F && { git -C $P diff --cached --quiet -- $F || git -C $P commit -q -m "A18 script: open audit items on stored arrays (a18_audit.py, job_a18.sh), committed before its job reads any number

$TR" -- $F; } || { echo "script commit failed: stop"; exit 1; }
export COMMIT=$(git -C $P rev-parse --short HEAD); echo "commit $COMMIT"; (cd $P && sha256sum $F saver_atari/a16_steploc.py)
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/a18_audit.py; rc=$?
echo "== $(date -Is) A18 exit $rc"
[ $rc = 0 ] && [ -f $P/$R ] || exit 1
git -C $P add $R && git -C $P commit -q -m "A18 result (job $SLURM_JOB_ID): RESULT_a18_audit.md, open audit items on stored arrays, exploratory, report-only, no pick

$TR" -- $R && echo "result committed $(git -C $P rev-parse --short HEAD)"
