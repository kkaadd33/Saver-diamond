#!/bin/bash
# 1 Dec: restore the A4.14 order after the storage-outage restart: Qbert A4 labels with the most epochs left first (112, 114), then
# the nearly finished ones (121, 39), then 36 and Krull 105 from the cancelled worker 450206, then the rest unchanged. Under the lock.
#SBATCH -J reorder
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=500M
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/reorder_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=${QF:-$P/docs/queue.txt}; W=$P/docs/workers; R=${RF:-$P/docs/RUNS.md}
HEAD="Qbert+SAVER:112 Qbert+SAVER:114 Qbert+SAVER:121 Qbert+SAVER:39 Qbert+SAVER:36 Krull+SAVER:105"
(
  flock 9
  [ -z "$QF" ] && squeue -h -j 450206 2>/dev/null | grep -q . && { echo "450206 still listed: stop"; exit 1; }
  n0=$(wc -l < $Q)
  for l in $HEAD; do grep -qxF "$l" $W/4*.cur 2>/dev/null && ! ls $W/450206_*.cur 2>/dev/null | xargs grep -qxF "$l" && { echo "$l held by a live lane: stop"; exit 1; }; done
  { for l in $HEAD; do echo "$l"; done; grep -vxF -f <(printf '%s\n' $HEAD) $Q; } > $Q.new
  n1=$(wc -l < $Q.new); [ $n1 -eq $(( n0 + 2 )) ] || { echo "count $n0 -> $n1 (+2 expected): stop"; rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q; [ -z "$QF" ] && rm -f $W/450206_0.cur $W/450206_1.cur
  echo "$(date -Is) queue order restored (A4.14) after the outage restart: worker 450206 (Krull 105 + Qbert 36) cancelled; head now 112 114 121 39 36 Krull105; $n1 queued" >> $R
  head -8 $Q | tr '\n' ' '
) 9>$P/docs/queue.lock
