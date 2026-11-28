#!/bin/bash
# A4.11.2 cut, 1 Dec 2026 00:00 GST. "Started" = runs/qbert_saver_seed<l>/checkpoints/info_for_import_script.json exists with a file
# time before the cut. Records the started set; removes every unstarted A4 Qbert label (30-39, 100-134) from the queue under the lock
# (Krull uses the same numbers, so the Qbert+ anchor matters); flags any lane holding an unstarted A4 Qbert label. Moved-cut clause:
# if dG or Averaged had < 10 started the amendment moves the cut, so this job then stops and records it.
#SBATCH -J a4_cut
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH --begin=2026-12-01T00:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a4_cut_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt; W=$P/docs/workers
CUT=$(date -d '2026-12-01 00:00:00 +0400' +%s)
started() { f=$P/runs/qbert_saver_seed$1/checkpoints/info_for_import_script.json; [ -f "$f" ] && [ "$(date -r "$f" +%s)" -lt "$CUT" ]; }
S=""; nA=0; nD=0; nR=0
for l in $(seq 30 39) $(seq 100 134); do
  started $l || continue; S="$S $l"
  if [ $l -le 39 ] || [ $l -ge 130 ]; then nA=$((nA+1)); elif [ $l -le 104 ] || { [ $l -ge 110 ] && [ $l -le 119 ]; }; then nD=$((nD+1)); else nR=$((nR+1)); fi
done
echo "started at cut:$S | Averaged $nA, dG $nD, random $nR"
if [ $nA -lt 10 ] || [ $nD -lt 10 ]; then echo "$(date -Is) A4 cut: dG or Averaged below 10 started (A $nA, dG $nD): cut moves per A4.11.2 (latest 4 Dec); queue untouched" >> docs/RUNS.md; exit 0; fi
(
  flock 9
  rm_list=""; for l in $(seq 30 39) $(seq 100 134); do started $l || rm_list="$rm_list|$l"; done
  rx="^Qbert\+SAVER:(${rm_list#|})$"
  n0=$(wc -l < $Q); grep -vE "$rx" $Q > $Q.new; n1=$(wc -l < $Q.new); mv -f $Q.new $Q
  echo "$(date -Is) A4 cut (A4.11.2): started set Averaged $nA, dG $nD, random $nR (labels:$S); removed $((n0 - n1)) unstarted A4 Qbert labels from the queue ($n1 left)" >> docs/RUNS.md
) 9>$P/docs/queue.lock
for c in $W/*.cur; do it=$(cat "$c" 2>/dev/null); [[ $it =~ ^Qbert\+SAVER:([0-9]+)$ ]] || continue; l=${BASH_REMATCH[1]}
  { [ $l -ge 30 ] && [ $l -le 39 ]; } || { [ $l -ge 100 ] && [ $l -le 134 ]; } || continue
  started $l || echo "$(date -Is) Problem: lane $(basename $c) holds A4 label $l that had not started by the cut (not run per A4.11.2): stop that lane by hand" >> docs/WATCH.txt
done
