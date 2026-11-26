#!/bin/bash
# A4.8 (27 Nov): commit the amendment, then move rivals 50-54 / 40-44 (interleaved) to right after the last Qbert label 0-29 in the
# queue, ahead of CrazyClimber reproduction. Under the queue lock; checks first; no label added or lost.
#SBATCH -J a48_reorder
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a48_reorder_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers; F=saver_atari/PLAN_AGENT.md
git -C $P log --oneline -1 --grep "A4.8 amendment" | grep -q . || { git -C $P add $F job_a48_reorder.sh && git -C $P commit -q -m "A4.8 amendment (filed 2026-11-27T00:30+04:00): rivals 50-54/40-44 earlier in the queue; written before any of them starts

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed: stop"; exit 1; }; }
echo "commit $(git -C $P rev-parse --short HEAD)"; (cd $P && sha256sum $F)
R="50 40 51 41 52 42 53 43 54 44"
(
  flock 9
  for s in $R; do grep -qx "Qbert+SAVER:$s" $Q || { echo "label $s not queued: stop"; exit 1; }; grep -qx "Qbert+SAVER:$s" $W/*.cur && { echo "label $s held by a worker: stop"; exit 1; }; done
  n0=$(wc -l < $Q)
  last=$(grep -nxE 'Qbert\+SAVER:([0-9]|[12][0-9])' $Q | tail -1 | cut -d: -f1); [ -n "$last" ] || last=$(grep -nE '^CrazyClimber:' $Q | head -1 | cut -d: -f1 | awk '{print $1-1}')
  grep -vxE 'Qbert\+SAVER:(4[0-4]|5[0-4])' $Q > $Q.rest
  k=$(head -n "$last" $Q | grep -vcxE 'Qbert\+SAVER:(4[0-4]|5[0-4])')
  { head -n "$k" $Q.rest; for s in $R; do echo "Qbert+SAVER:$s"; done; tail -n +"$((k + 1))" $Q.rest; } > $Q.new
  n1=$(wc -l < $Q.new); [ $n1 -eq $n0 ] || { echo "count $n0 -> $n1: stop"; \rm -f $Q.new $Q.rest; exit 1; }
  [ "$(sort $Q)" = "$(sort $Q.new)" ] || { echo "label set changed: stop"; \rm -f $Q.new $Q.rest; exit 1; }
  mv -f $Q.new $Q; \rm -f $Q.rest
  echo "$(date -Is) A4.8 reorder: rivals $R placed after queue line $k (last Qbert 0-29 label), ahead of CrazyClimber reproduction; $n1 queued; commit $(git -C $P rev-parse --short HEAD)" >> $P/docs/RUNS.md
  cat -n $Q | sed -n "$((k - 2)),$((k + 12))p"
) 9>$P/docs/queue.lock
