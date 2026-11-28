#!/bin/bash
# A4.11.2 / A4.16.1 cut, 1 Dec 2026 00:00 GST: remove every A4 Qbert label (30-39, 100-134) that is not in the frozen started set
# docs/a4_started_set.txt from the queue, under the lock (Krull uses the same numbers, so the Qbert+ anchor matters). Records it.
#SBATCH -J a4_cut
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH --begin=2026-12-01T00:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a4_cut_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt; S=$P/docs/a4_started_set.txt
[ "$(grep -c . $S)" -eq 27 ] || { echo "started set file not 27 lines: stop"; exit 1; }
(
  flock 9
  n0=$(wc -l < $Q)
  while read -r it; do
    if [[ $it =~ ^Qbert\+SAVER:([0-9]+)$ ]]; then l=${BASH_REMATCH[1]}
      if { [ $l -ge 30 ] && [ $l -le 39 ]; } || { [ $l -ge 100 ] && [ $l -le 134 ]; }; then grep -qx "$l" $S || continue; fi
    fi
    echo "$it"
  done < $Q > $Q.new
  n1=$(wc -l < $Q.new); mv -f $Q.new $Q
  echo "$(date -Is) A4 cut (A4.11.2/A4.16.1): started set frozen in docs/a4_started_set.txt (Averaged 10, dG 10, random 7); removed $((n0 - n1)) unstarted A4 Qbert labels from the queue ($n1 left)" >> docs/RUNS.md
) 9>$P/docs/queue.lock
