#!/bin/bash
# A4.25: reorder the 24 new-game labels game by game, in place, under the queue lock. Nothing else moves.
#SBATCH -J dmd_reorder
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/reorder_%j.out
set -eu
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt
( flock 9
  pat='^(Amidar|BattleZone|Frostbite|KungFuMaster)\+SAVER:(100|101|102|30|31|32)$'
  [ "$(grep -cE "$pat" "$Q")" -eq 24 ] || { echo "not 24 new-game labels in queue: stop"; exit 1; }
  first=$(grep -nE "$pat" "$Q" | head -1 | cut -d: -f1)
  { head -n $((first-1)) "$Q" | grep -vE "$pat" || true
    for g in Amidar BattleZone Frostbite KungFuMaster; do for l in 100 30 101 31 102 32; do echo "$g+SAVER:$l"; done; done
    tail -n +"$first" "$Q" | grep -vE "$pat" || true; } > "$Q.reorder"
  [ "$(sort "$Q" | md5sum)" = "$(sort "$Q.reorder" | md5sum)" ] || { echo "label set changed: stop"; rm -f "$Q.reorder"; exit 1; }
  cp "$Q" "$Q.bak_a425" && mv "$Q.reorder" "$Q" && echo "reordered at line $first"
) 9>"$P/docs/queue.lock"
head -40 "$Q"
