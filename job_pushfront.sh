#!/bin/bash
# Put labels back at the queue head after their worker was cancelled. LABELS="Qbert+SAVER:11 ...", CURS="389172_0.cur ...". Under the lock; checks first.
#SBATCH -J pushfront
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/pushfront_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers
(
  flock 9
  for l in $LABELS; do grep -qx "$l" $Q && { echo "$l already queued: stop"; exit 1; }; done
  for w in $W/*.cur; do [[ " $CURS " == *" $(basename $w) "* ]] && continue; for l in $LABELS; do grep -qx "$l" $w && { echo "$l held by $w: stop"; exit 1; }; done; done
  { for l in $LABELS; do echo "$l"; done; cat $Q; } > $Q.new && mv -f $Q.new $Q
  for c in $CURS; do rm -f $W/$c; done
  echo "$(date -Is) pushfront: $LABELS back at queue head after cancel (${WHY:-no reason given}); $(wc -l < $Q) queued" >> $P/docs/RUNS.md
) 9>$P/docs/queue.lock
