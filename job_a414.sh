#!/bin/bash
# A4.14 (29 Nov): commit, then queue = 36 112 | Krull + More imagination (current relative order) | unstarted A4 Qbert | rest. Under the lock.
#SBATCH -J a414
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a414_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt
git log --oneline -1 --grep "A4.14 amendment" | grep -q . || { git add saver_atari/PLAN_AGENT.md job_a414.sh && git commit -q -m "A4.14 amendment: Krull + More imagination ahead of unstarted A4 Qbert labels (second game before the 20 Dec draft); includes A4.13 text

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed: stop"; exit 1; }; }
c=$(git rev-parse --short HEAD); echo "commit $c"
(
  flock 9
  H='^Qbert\+SAVER:(36|112)$'; K='^(Krull\+SAVER:[0-9]+|Qbert\+SAVER:8[0-4])$'; A4='^Qbert\+SAVER:(3[0-9]|1[0-2][0-9]|13[0-4])$'
  { grep -E "$H" $Q; grep -E "$K" $Q; grep -E "$A4" $Q | grep -vE "$H"; grep -vE "$H|$K|$A4" $Q; } > $Q.new
  [ "$(sort $Q)" = "$(sort $Q.new)" ] || { echo "label set changed: stop"; \rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  echo "$(date -Is) A4.14 filed (commit $c): queue = 36 112 | Krull + More imagination | unstarted A4 Qbert | rest; $(wc -l < $Q) queued" >> docs/RUNS.md
  head -26 $Q | tr '\n' ' '
) 9>$P/docs/queue.lock
