#!/bin/bash
# A4.26: move the listed labels to the queue head in this order, under the queue lock. Labels not in the queue are skipped; nothing is added or lost.
#SBATCH -J dmd_reorder
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/reorder_%j.out
set -eu
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; T=$(mktemp)
{ for l in 108 104 34 109; do echo "Krull+SAVER:$l"; done
  for l in 100 30 101 31 102 32; do echo "Amidar+SAVER:$l"; done
  for l in 28 27 80 82 29 83 84; do echo "Qbert+SAVER:$l"; done
  for g in BattleZone Frostbite KungFuMaster; do for l in 100 30 101 31 102 32; do echo "$g+SAVER:$l"; done; done; } > "$T"
( flock 9
  { while read -r it; do grep -qxF "$it" "$Q" && echo "$it"; done < "$T"; grep -vxFf "$T" "$Q" || true; } > "$Q.reorder"
  [ "$(sort "$Q" | md5sum)" = "$(sort "$Q.reorder" | md5sum)" ] || { echo "label set changed: stop"; rm -f "$Q.reorder"; exit 1; }
  cp "$Q" "$Q.bak_a426" && mv "$Q.reorder" "$Q" && echo "reordered"
) 9>"$P/docs/queue.lock"
head -24 "$Q"
