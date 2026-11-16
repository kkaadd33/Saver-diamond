#!/bin/bash
# One-off (16 Nov, PLAN_AGENT.md A4.6'+A4.7): commit the amendment, RESULT_a16n.md and the label lines; then insert the 25 new A4 labels
# right after the last queued A4.5 label (109), every other line kept in order. Under the queue lock.
#SBATCH -J a47queue
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a47queue_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt
NEW="110 35 111 36 120 112 37 113 38 121 114 39 115 130 122 116 131 117 132 123 118 133 119 134 124"
F="saver_atari/PLAN_AGENT.md saver_atari/RESULT_a16n.md job_arms.sh job_saver_agent.sh job_a47_queue.sh"
git -C $P add $F && git -C $P commit -q -m "A4.6'+A4.7: A4 to 15 dG v 15 Averaged v 10 random mask, one read, start cut 1 Dec; A16n result (on spec)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F && echo "commit $(git -C $P rev-parse --short HEAD)"
(
  flock 9
  n0=$(wc -l < $Q)
  for s in $NEW; do grep -qx "Qbert+SAVER:$s" $Q && { echo "Qbert+SAVER:$s already queued: stop"; exit 1; }; done
  grep -qx "Qbert+SAVER:109" $Q || { echo "109 not queued: stop"; exit 1; }
  awk -v ins="$NEW" '{print} $0=="Qbert+SAVER:109" {n=split(ins,a," "); for(i=1;i<=n;i++) print "Qbert+SAVER:" a[i]}' $Q > $Q.new
  [ "$(wc -l < $Q.new)" = "$((n0 + 25))" ] || { echo "line count wrong: stop"; \rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  echo "$(date -Is) queue (A4.7): 25 new A4 labels inserted after 109 ($NEW); $n0 -> $(wc -l < $Q) queued, head $(head -12 $Q | sed 's/Qbert+SAVER://' | tr '\n' ' ')" >> $P/docs/RUNS.md
) 9>$P/docs/queue.lock
