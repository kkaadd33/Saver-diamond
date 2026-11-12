#!/bin/bash
# One-off (12 Nov): free 2 long job slots for a labmate (Aleksandar) on the shared account. Workers 368694 (label 20) and
# 368717 (label 11) were cancelled; put their labels back at the queue head (resume from checkpoint on the next free lane).
#SBATCH -J freeslots
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/freeslots_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers
HEAD="Qbert+SAVER:11 Qbert+SAVER:20"
(
  flock 9
  for l in $HEAD; do grep -qx "$l" $Q && { echo "$l already queued: stop"; exit 1; }; done
  for w in $W/*.cur; do case $(basename $w) in 368694_0.cur|368717_0.cur) continue;; esac; for l in $HEAD; do grep -qx "$l" $w && { echo "$l held by $w: stop"; exit 1; }; done; done
  { for l in $HEAD; do echo "$l"; done; cat $Q; } > $Q.new && mv -f $Q.new $Q
  rm -f $W/368694_0.cur $W/368717_0.cur
  echo "$(date -Is) freed 2 long job slots for Aleksandar (shared account): workers 368694 (label 20) and 368717 (label 11, epoch ~972) cancelled; labels 11, 20 at queue head ($(wc -l < $Q) queued). Label 10 finished (.run_is_over) before this." >> $P/docs/RUNS.md
) 9>$P/docs/queue.lock
