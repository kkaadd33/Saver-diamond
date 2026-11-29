#!/bin/bash
# A4.19 filing + Idea P dry-run. Commits the amendment and the pilot scripts first (before any Idea P run), then runs the CPU
# dry-run twice through the worker's dispatch path (job_atari.sh GAME=IdeaP DRY=1): run 1 = pipeline, run 2 = resume (all skipped).
# Does not touch docs/queue.txt (the IdeaP:0 line is added by a later job after review).
#SBATCH -J a419
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 4
#SBATCH --mem=24G
#SBATCH -t 0-01:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a419_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1
F="saver_atari/PLAN_AGENT.md saver_atari/ideap_pilot.py job_ideap.sh job_atari.sh job_a419.sh"
git log --oneline -1 --grep "A4.19" | grep -q . || { git add $F && git commit -q -m "A4.19: inference-time pilot (Idea P) amendment and scripts, committed before any Idea P run

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F || { echo "commit failed"; exit 1; }
  echo "$(date -Is) A4.19 filed (commit $(git rev-parse --short HEAD)): Idea P smoke (5 reproduced Qbert agents, arms N/P/PD/T/R, 20 episodes per arm), exploratory; not queued yet" >> docs/RUNS.md; }
echo "commit $(git rev-parse --short HEAD)"; sha256sum $F
rm -rf saver_atari/out/ideap_dry
for i in 1 2; do
  echo "== dry-run $i $(date -Is)"; t0=$(date +%s)
  GAME=IdeaP SEED=0 DRY=1 OMP_NUM_THREADS=4 bash job_atari.sh; echo "dry-run $i exit $? in $(( $(date +%s) - t0 ))s"
done
ls -l saver_atari/out/ideap_dry; ls runs/ideap_seed0 -a
for f in saver_atari/out/ideap_dry/*.json; do echo "$f: $(grep -o '"lengths": [^]]*]\|"planned_steps": [0-9]*\|"capped": [^]]*]' $f | tr '\n' ' ')"; done
