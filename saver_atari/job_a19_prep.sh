#!/bin/bash
# A19 (S1) prep, CPU: (1) file Amendment A19 (docs/plan_20261201/A19_note.txt) at the end of saver_atari/PLAN.md and commit it, before any
# A19 number exists; (2) check compute-node internet; (3) if online, download the 26 released DIAMOND Atari models and the 2 HF configs into
# /nfs-stor/zhiqiang.shen/khaled_backup/data/diamond_hf (HF cache also under khaled_backup, never the home quota). Exit 3 = no internet.
#SBATCH -J a19_prep
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -t 0-01:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a19_prep_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data
N=docs/plan_20261201/A19_note.txt; F=saver_atari/PLAN.md
TR="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3"
echo "== $(date -Is) A19 prep host=$(hostname) job=$SLURM_JOB_ID"
cd $P || exit 1
if ! grep -q '^## Amendment A19 ' $F; then
  git diff --quiet HEAD -- $F || { echo "$F has uncommitted changes: stop, nothing filed"; exit 1; }
  printf '\n' >> $F && cat $N >> $F || exit 1
fi
git add $F $N && { git diff --cached --quiet -- $F $N || git commit -q -m "PLAN.md Amendment A19 (S1: 26-game offline analysis on DIAMOND's released models, exploratory, report-only), filed before any A19 number exists

$TR" -- $F $N; } || { echo "filing commit failed: stop"; exit 1; }
echo "filed $(git log -1 --format='%h %cI' -- $N)"; sha256sum $N $F

echo "== internet check from $(hostname)"; env | grep -i '_proxy=' | cut -d= -f1
curl -s -m 30 -o /dev/null -w 'huggingface.co API HTTP %{http_code}\n' https://huggingface.co/api/models/eloialonso/diamond; rc=$?
[ $rc = 0 ] || { echo "NO INTERNET from $(hostname) (curl exit $rc): models not downloaded"; exit 3; }
mkdir -p $B/diamond_hf $B/hf_home; df -h $B | tail -1
export HF_HOME=$B/hf_home HF_HUB_DISABLE_TELEMETRY=1 OMP_NUM_THREADS=2
$B/envs/diamond_eval/bin/python -I -B $P/saver_atari/a19_26games.py get; rc=$?
echo "== $(date -Is) A19 prep exit $rc"; du -sh $B/diamond_hf $B/hf_home; exit $rc
