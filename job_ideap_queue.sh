#!/bin/bash
# A4.19.3: commit the reviewed pilot fixes (GPU noise generator, per-real-step timing), dry-run them on CPU through the worker's dispatch
# path, and only if all 5 arms write their json put "IdeaP:0" at the head of docs/queue.txt (under the queue lock). No queue change on failure.
#SBATCH -J ideapq
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 4
#SBATCH --mem=24G
#SBATCH -t 0-01:30:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/ideapq_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=${QF:-$P/docs/queue.txt}
F="saver_atari/ideap_pilot.py job_ideap_queue.sh"
git add $F && git commit -q -m "Idea P pilot: review fixes (noise on a GPU generator, seconds per real step and per episode); before any Idea P GPU run

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F; echo "commit $(git rev-parse --short HEAD)"; sha256sum $F
rm -rf saver_atari/out/ideap_dry; t0=$(date +%s)
GAME=IdeaP SEED=0 DRY=1 OMP_NUM_THREADS=4 bash job_atari.sh; rc=$?; echo "dry-run exit $rc in $(( $(date +%s) - t0 ))s"
n=$(ls saver_atari/out/ideap_dry/agent0_*.json 2>/dev/null | wc -l)
for f in saver_atari/out/ideap_dry/*.json; do echo "$f: $(grep -o '"lengths": [^]]*]\|"planned_steps": [0-9]*\|"sec_per_real_step": [0-9.]*' $f | tr '\n' ' ')"; done
[ $rc = 0 ] && [ $n = 5 ] || { echo "dry-run failed ($rc, $n of 5 arms): queue not changed"; exit 1; }
(
  flock 9
  grep -qx 'IdeaP:0' $Q && { echo "IdeaP:0 already queued"; exit 0; }
  { echo 'IdeaP:0'; cat $Q; } > $Q.new && mv -f $Q.new $Q
  echo "$(date -Is) A4.19.3: IdeaP:0 (Idea P smoke, 1 lane, est. 3-6 h) put at the queue head after a CPU dry-run of all 5 arms (job $SLURM_JOB_ID, commit $(git rev-parse --short HEAD)); a first strike sends it to the queue tail (worker.sh rule for non-design labels, accepted). Also: A4.20 filed with gate_a4.py in commit c8e70eb" >> docs/RUNS.md
  head -3 $Q | tr '\n' ' '; echo
) 9>$P/docs/queue.lock
