#!/bin/bash
# A4.18: remove Qbert SAVER-h 60-64 and Retry 70-74 from the queue; move alarm 90-94 ahead of the first CrazyClimber line. Commit.
#SBATCH -J a418
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a418_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=${QF:-$P/docs/queue.txt}; R=${RF:-$P/docs/RUNS.md}
(
  flock 9
  n0=$(wc -l < $Q)
  grep -vxE 'Qbert\+SAVER:(6[0-4]|7[0-4]|9[0-4])' $Q > $Q.rest
  k=$(grep -nE '^CrazyClimber' $Q.rest | head -1 | cut -d: -f1); [ -n "$k" ] || { echo "no CrazyClimber line: stop"; rm -f $Q.rest; exit 1; }
  { head -n $((k-1)) $Q.rest; grep -xE 'Qbert\+SAVER:9[0-4]' $Q; tail -n +$k $Q.rest; } > $Q.new; rm -f $Q.rest
  n1=$(wc -l < $Q.new); d=$((n0 - n1))
  mv -f $Q.new $Q
  if [ "${NOCOMMIT:-0}" != 1 ]; then git add saver_atari/PLAN_AGENT.md job_a418.sh && git commit -q -m "A4.18: SAVER-h 60-64 and Retry 70-74 withdrawn (regeneration repair is report-only); alarm 90-94 moved ahead of CrazyClimber/Assault as start-limit exception

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" || { echo "commit failed"; exit 1; }; fi
  echo "$(date -Is) A4.18 filed (commit $(git rev-parse --short HEAD)): SAVER-h 60-64 and Retry 70-74 withdrawn ($d lines removed); alarm 90-94 moved ahead of CrazyClimber; $n1 queued" >> $R
  grep -nE 'Qbert\+SAVER:9[0-4]|^CrazyClimber|^Assault' $Q | tr '\n' ' '
) 9>$P/docs/queue.lock
