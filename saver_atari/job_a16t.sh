#!/bin/bash
# A16t (saver_atari/PLAN.md): T1/T2 mechanism checks, report-only. Commits the amendment and a16t.py first. CPU. Runs after job a16n.
#SBATCH -J a16t
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 0-01:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a16t_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; export PYTHONNOUSERSITE=1
F="saver_atari/PLAN.md saver_atari/a16t.py saver_atari/job_a16t.sh"
git -C $P log --oneline -1 --grep "A16t amendment" | grep -q . || git -C $P commit -q -m "A16t amendment and a16t.py, committed before the analysis runs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F || { git -C $P add $F && git -C $P commit -q -m "A16t amendment and a16t.py, committed before the analysis runs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F; }
echo "commit $(git -C $P rev-parse --short HEAD) start $(date -Iseconds)"; (cd $P && sha256sum $F)
/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python -I $P/saver_atari/a16t.py; echo "exit $?"
