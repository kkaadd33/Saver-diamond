#!/bin/bash
# One-off (9 Nov): worker c2 (376013) on gpu-01 had no usable GPU; every run exited 3 within 2 s and the worker struck the whole queue.
# Restore the dropped labels to the head in their old order, archive the false strikes. Under the queue lock. Checks the state first.
#SBATCH -J fixqueue
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/fixqueue_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; F=$P/docs/failed_runs.txt
HEAD="Qbert+SAVER:14 Qbert+SAVER:25 Qbert+SAVER:6 Qbert+SAVER:16 Qbert+SAVER:26 Qbert+SAVER:7 Qbert+SAVER:17 Qbert+SAVER:27 Qbert+SAVER:8 Qbert+SAVER:18 Qbert+SAVER:28 Qbert+SAVER:9 Qbert+SAVER:19 Qbert+SAVER:29 CrazyClimber:1 CrazyClimber:2 CrazyClimber:0 CrazyClimber:4"
(
  flock 9
  for l in $HEAD; do grep -qx "$l" $Q && { echo "$l already queued: stop, nothing changed"; exit 1; }; done
  for w in $P/docs/workers/*.cur; do [ "$(basename $w)" = 376013_0.cur ] && continue; for l in $HEAD; do grep -qx "$l" $w && { echo "$l held by $w: stop"; exit 1; }; done; done
  { for l in $HEAD; do echo "$l"; done; cat $Q; } > $Q.new && mv -f $Q.new $Q
  cp $F $P/docs/failed_runs_c2_gpu01_20261109.txt && : > $F
  rm -f $P/docs/workers/376013_0.cur
  echo "$(date -Is) restored: $(wc -l < $Q) queued, head $(head -3 $Q | tr '\n' ' '); failed_runs archived ($(wc -l < $P/docs/failed_runs_c2_gpu01_20261109.txt) false strikes) and emptied"
) 9>$P/docs/queue.lock
