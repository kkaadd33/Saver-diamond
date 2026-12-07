#!/bin/bash
# A4.24 (saver_atari/PLAN_AGENT.md): free ceiling for checkpoint selection on Qbert from the stored last-11 episodes. CPU, numpy only.
# Exploratory, post hoc, report-only, does not change G5/G6. One job: sbatch saver_atari/job_a424.sh
# Stops unless A4.24 is filed and the scripts are committed as run. Writes and commits saver_atari/RESULT_a424_ceiling.md, adds a docs/RUNS.md line.
#SBATCH -J a424_ceiling
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 0-00:20:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a424_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
F="saver_atari/a424_ceiling.py saver_atari/job_a424.sh"; S=$P/saver_atari/a424_ceiling.py; R=saver_atari/RESULT_a424_ceiling.md
export PYTHONNOUSERSITE=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
echo "== $(date -Is) A4.24 host=$(hostname) job=$SLURM_JOB_ID"
cd $P || exit 1
git log -1 --grep='PLAN_AGENT.md A4.24' --format='plan commit %h, %cI' -- saver_atari/PLAN_AGENT.md | grep . || { echo "A4.24 not filed: stop"; exit 1; }
git ls-files --error-unmatch $F >/dev/null && git diff --quiet HEAD -- $F || { echo "script not committed as run: stop"; exit 1; }
echo "commit $(git rev-parse --short HEAD)"; sha256sum $F
$PY -I -B $S; rc=$?; echo "== $(date -Is) exit $rc"; [ $rc = 0 ] || exit $rc
c() { git add $R && git commit -q -m "A4.24 result (job $SLURM_JOB_ID): RESULT_a424_ceiling.md, free ceiling for checkpoint selection on Qbert, exploratory, post hoc, report-only

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $R; }
c || { echo "commit retry"; sleep 20; c; } && echo "result committed $(git rev-parse --short HEAD)"
echo "$(date -Is) A4.24 (exploratory, post hoc on Qbert, report-only, does not change G5/G6, nothing picked): free ceiling for checkpoint selection from the stored last-11 episodes (saver_atari/out/a4_last11, no new episode); job $SLURM_JOB_ID ($(hostname), cscc-cpu-p, 4 cores), plan commit $(git log -1 --grep='PLAN_AGENT.md A4.24' --format=%h -- saver_atari/PLAN_AGENT.md), script commit $(git log -1 --format=%h -- $F), a424_ceiling.py sha256 $(sha256sum $S | head -c 8); $R (commit $(git log -1 --format=%h -- $R)); $(grep -m1 -o 'Kill line.*\*\*' $R); $(grep -m1 '^Pooled (a)' $R)" >> docs/RUNS.md
echo "== $(date -Is) A4.24 done"
