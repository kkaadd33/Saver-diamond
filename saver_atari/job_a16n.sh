#!/bin/bash
# A16n (saver_atari/PLAN.md, filed 2026-11-16T12:05+04:00): live-form dG re-score (FINAL_PLAN step 1). Commits the amendment and scripts
# first, then: full-code noise check, rebuilt DEV + fresh Qbert A rollouts (shared and independent noise), CPU score. Resumable (run<p>.npz skipped).
#SBATCH -J a16n
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-03:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01,gpu-23,gpu-56
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16n_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=640 NEP=40
echo "== $(date -Is) A16n host=$(hostname) job=$SLURM_JOB_ID"
F="saver_atari/PLAN.md saver_atari/a16n_data.py saver_atari/a16n_score.py saver_atari/a16n_noise_fullcode.py saver_atari/job_a16n.sh"
git -C $P log --oneline -1 --grep "A16n amendment" | grep -q . || { git -C $P add $F && git -C $P commit -q -m "A16n amendment (filed 2026-11-16T12:05+04:00) and scripts, committed before any A16n data exists

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F; }
echo "commit $(git -C $P rev-parse --short HEAD)"; (cd $P && sha256sum $F)
cd $P/code_saver2/src && $B/envs/diamond_atari/bin/python -I $P/saver_atari/a16n_noise_fullcode.py 2>&1 | grep -v "^W1\|[Ww]arn"
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
for s in "a15dev 20266301" "a15fresh 20266701"; do
  $B/envs/diamond_eval/bin/python -I $P/saver_atari/a16n_data.py $s || { echo "== data $s failed"; exit 1; }
done
$B/envs/diamond_eval/bin/python -I $P/saver_atari/a16n_score.py; echo "== $(date -Is) A16n exit $?"
