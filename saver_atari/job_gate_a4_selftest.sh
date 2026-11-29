#!/bin/bash
# gate_a4.py synthetic self-test (G_SELFTEST=1: no log is read). COMMIT=1: on PASS, dated commit of gate_a4.py + this script.
#SBATCH -J a4selftest
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 0-00:20:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a4selftest_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
cd $P || exit 1; F="saver_atari/gate_a4.py saver_atari/job_gate_a4_selftest.sh saver_atari/PLAN_AGENT.md"; sha256sum $F
$PY -c "import scipy; print('scipy', scipy.__version__)"
G_SELFTEST=1 $PY -I saver_atari/gate_a4.py; rc=$?; echo "selftest exit $rc"
[ $rc = 0 ] && [ "${COMMIT:-0}" = 1 ] && { git add $F && git commit -q -m "A4.20 + gate_a4.py rewritten (A4.16/A4.11.3/A4.20): arms from docs/a4_started_set.txt, read without SAVER 0-9, G4/G8 moved to the G2/G3 read, 97.5% interval, permutation and resume-count sensitivity; selftest PASS; committed $(date -Is) while every A4 score is blinded

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F && echo "$(date -Is) gate_a4.py rewritten and committed ($(git rev-parse --short HEAD)), selftest PASS (job $SLURM_JOB_ID); reads docs/a4_started_set.txt; G4/G8 not in it (A4.16.2); no A4 score read" >> docs/RUNS.md; }
exit $rc
