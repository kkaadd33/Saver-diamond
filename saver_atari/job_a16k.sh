#!/bin/bash
# A16k (saver_atari/PLAN.md, filed 2026-11-20T13:45+04:00): frozen A16 mask on Krull. Commits the amendment and scripts first, then makes
# blocks K1, K2 with eval_a15.py unchanged (resumable: finished run<p>.npz are skipped), then scores on CPU.
#SBATCH -J a16k
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-03:30:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01,gpu-23,gpu-56
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16k_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=640 NEP=40
echo "== $(date -Is) A16k host=$(hostname) job=$SLURM_JOB_ID"
F="saver_atari/PLAN.md saver_atari/a16k.py saver_atari/job_a16k.sh"
git -C $P log --oneline -1 --grep "A16k amendment" | grep -q . || { git -C $P add $F && git -C $P commit -q -m "A16k amendment (filed 2026-11-20T13:45+04:00) and scripts, committed before any Krull A16 data exists

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F; }
echo "commit $(git -C $P rev-parse --short HEAD)"; (cd $P && sha256sum $F)
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
sha256sum eval_a15.py | grep -q ^3f2876aae351785e || { echo "eval_a15.py changed: stop"; exit 1; }
for s in "_a16k1 20267101" "_a16k2 20267501"; do set -- $s
  OUTSUB=$1 SEED0=$2 $B/envs/diamond_eval/bin/python -B eval_a15.py run --game Krull || { echo "== data $1 failed"; exit 1; }
done
$B/envs/diamond_eval/bin/python -I $P/saver_atari/a16k.py; echo "== $(date -Is) A16k exit $?"
