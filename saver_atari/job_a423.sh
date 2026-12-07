#!/bin/bash
# A4.23 (saver_atari/PLAN_AGENT.md): the world model as a judge of trained policies. Exploratory, post hoc on Qbert, report-only.
# Full: sbatch saver_atari/job_a423.sh   (1 GPU; per-pair arrays, then the report, then one commit of the result file only)
# Dry:  sbatch -p cscc-cpu-p -A cscc-users --gres=none -c 16 --mem=32G -t 0-01:00:00 --export=ALL,DRY=1 saver_atari/job_a423.sh
#       (2 policies, 1 judge, 8 windows, H 15, own folder, CPU is enough; nothing committed)
# Resumable: finished (judge, policy) pairs are skipped, so a requeue or a resubmission continues. Stops unless A4.23 is filed and the
# scripts are committed as run. GPU cap: submit only when our running GPUs stay within docs/workers/shared_cap.
#SBATCH -J a423_judge
#SBATCH -p long
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-10:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01,gpu-63
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a423_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; B=/nfs-stor/zhiqiang.shen/khaled_backup/data; PY=$B/envs/diamond_eval/bin/python
F="saver_atari/a423_judge.py saver_atari/job_a423.sh"; S=$P/saver_atari/a423_judge.py; R=saver_atari/RESULT_a423_judge.md
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
echo "== $(date -Is) A4.23 host=$(hostname) job=$SLURM_JOB_ID dry=${DRY:-0} gpu=${CUDA_VISIBLE_DEVICES:-none} restarts=${SLURM_RESTART_COUNT:-0}"
cd $P || exit 1
git log -1 --grep='PLAN_AGENT.md A4.23' --format='plan commit %h, %cI' -- saver_atari/PLAN_AGENT.md | grep . || { echo "A4.23 not filed: stop"; exit 1; }
git ls-files --error-unmatch $F >/dev/null && git diff --quiet HEAD -- $F || { echo "script not committed as run: stop"; exit 1; }
echo "commit $(git rev-parse --short HEAD)"; sha256sum $F saver_atari/eval_saver.py saver_atari/eval_a12.py
if [ "${DRY:-0}" = 1 ]; then rm -rf saver_atari/out/a423_dry
else $PY -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 3)" || { echo "no usable GPU on $(hostname): stop"; exit 3; }; fi
$PY -I -B $S run 2>&1 | grep -v "^W1\|[Ww]arn"; rc=${PIPESTATUS[0]}; echo "== $(date -Is) run exit $rc"; [ $rc = 0 ] || exit $rc
$PY -I -B $S report > /dev/null; rc=$?; echo "== $(date -Is) report exit $rc"   # numbers go to the result file, not the job log
[ $rc = 0 ] || exit $rc; [ "${DRY:-0}" = 1 ] && { echo "dry report: $(grep -c . saver_atari/out/a423_dry/RESULT_dry.md) lines"; exit 0; }
c() { git add $R && git commit -q -m "A4.23 result (job $SLURM_JOB_ID): RESULT_a423_judge.md, world model as judge of trained policies, exploratory, report-only

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $R; }
c || { echo "commit retry"; c; } && echo "result committed $(git rev-parse --short HEAD)"
echo "$(date -Is) A4.23 (exploratory, post hoc on Qbert, report-only, nothing picked by real score): job $SLURM_JOB_ID ($(hostname)), plan commit c720ad7, script commit $(git log -1 --format=%h -- $F), a423_judge.py sha256 $(sha256sum $S | head -c 8); 32 policies x 5 judges x 512 windows, H 15/50; $R (commit $(git log -1 --format=%h -- $R)); arrays saver_atari/out/a423_judge; $(grep -m1 -o 'Kill lines.*\*\*' $R)" >> docs/RUNS.md
echo "== $(date -Is) A4.23 done"
