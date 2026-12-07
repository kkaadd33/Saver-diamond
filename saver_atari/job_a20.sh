#!/bin/bash
# A20 (saver_atari/PLAN.md A20): charged ceiling of a 31% skip mask and a reward-share null for the learning-signal share. CPU, numpy only.
# Exploratory, report-only. Modes (first argument):
#   file  commit the A20 amendment alone (PLAN.md must only have text appended to the committed version)
#   dry   code-path check of mode a19 on the A19 dry-run arrays (Qbert, out_smoke/a19dry_462695); no commit, numbers not reported
#   a18   six A18 blocks -> saver_atari/RESULT_a20_ceiling.md
#   a19   26 A19 games -> saver_atari/RESULT_a20_ceiling_a19.md (submit with --dependency=afterok:462790, the A19 score job)
# a18/a19 commit a20_ceiling.py and this file first (if changed), score, then commit the result file only if the run passed its sanity.
#SBATCH -J a20
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-03:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a20_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; M=$1; export PYTHONNOUSERSITE=1
PY="$B/envs/diamond_eval/bin/python -I -B"; PL=saver_atari/PLAN.md; F="saver_atari/a20_ceiling.py saver_atari/job_a20.sh"
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A20 $M host=$(hostname) job=$SLURM_JOB_ID"
cd $P || exit 1
if [ "$M" = file ]; then
  n=$(git cat-file -s HEAD:$PL); [ $(stat -c %s $PL) -gt $n ] || { echo "nothing appended to $PL: stop"; exit 1; }
  cmp -s -n $n <(git show HEAD:$PL) $PL || { echo "$PL change is not append-only: stop"; exit 1; }
  git commit -q -m "PLAN.md A20: charged ceiling of a 31% skip mask and a reward-share null for the learning-signal share (A18 blocks now, A19 arrays later), exploratory, report-only, filed before any A20 number exists

$TR" -- $PL || { echo "commit failed"; exit 1; }
  echo "filed $(git log -1 --format='%h %cI')"; sha256sum $PL; exit 0
fi
export A20_PLAN="$(git log -1 --grep='PLAN.md A20' --format='commit %h, %cI' -- $PL)"; [ -n "$A20_PLAN" ] || { echo "A20 not filed: stop"; exit 1; }
if [ "$M" = dry ]; then
  A19_OUT=$B/research/diamond_repro_20261019/saver_atari/out_smoke/a19dry_462695 GAMES=Qbert $PY $P/saver_atari/a20_ceiling.py a19; rc=$?; echo "== $(date -Is) dry exit $rc"; exit $rc
fi
case $M in a18) R=saver_atari/RESULT_a20_ceiling.md;; a19) R=saver_atari/RESULT_a20_ceiling_a19.md;; *) echo "mode: file | dry | a18 | a19"; exit 1;; esac
git add $F && { git diff --cached --quiet -- $F || git commit -q -m "A20 script (a20_ceiling.py, job_a20.sh), committed before its $M job reads any number

$TR" -- $F; } || { echo "script commit failed: stop"; exit 1; }
export COMMIT=$(git rev-parse --short HEAD); echo "commit $COMMIT; plan $A20_PLAN"; sha256sum $F saver_atari/a18_audit.py saver_atari/a16_steploc.py
$PY $P/saver_atari/a20_ceiling.py $M; rc=$?
echo "== $(date -Is) A20 $M exit $rc"
[ $rc = 0 ] && [ -f $R ] || exit 1
git add $R && git commit -q -m "A20 result ($M, job $SLURM_JOB_ID): $(basename $R), exploratory, report-only, nothing picked

$TR" -- $R && echo "result committed $(git rev-parse --short HEAD)"
