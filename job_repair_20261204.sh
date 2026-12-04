#!/bin/bash
# 4 Dec 2026 repair, under the queue lock. DRY=1 prints only.
# (1) Labels of cancelled borrowed workers never came back (yield_borrow.sh waited for sacct, which is down): requeue them behind Qbert 111, 110.
# (2) Queued runs whose checkpoints/ folder is completely empty (starts killed on 24 Nov) crash on every restart: move the folder aside (A3.5).
# Qbert+SAVER:80 has two strikes and is not touched: A3.5 says ask first.
#SBATCH -J repair1204
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/repair1204_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=docs/queue.txt; W=docs/workers; TS=$(date +%s)
FIRST="Qbert+SAVER:111 Qbert+SAVER:110"
(
  flock 9
  live=$(squeue -h -u "$USER" -o %A) || { echo "squeue failed: stop"; exit 1; }
  [ -n "$live" ] || { echo "squeue returned nothing: stop"; exit 1; }
  for l in $FIRST; do grep -qxF "$l" $Q || { echo "$l not queued any more: stop"; exit 1; }; done
  # (1) labels held only by jobs that no longer exist
  S=""; C=""
  for c in $W/*.cur; do
    j=$(basename "$c"); j=${j%%_*}; grep -qx "$j" <<< "$live" && continue
    it=$(cat "$c"); [ -n "$it" ] || continue
    grep -qxF "$it" $Q || S="$S $it"; C="$C $c"
  done
  echo "stranded:$S"
  { printf '%s\n' $FIRST $S; grep -vxF -f <(printf '%s\n' $FIRST) $Q; } > $Q.new
  n0=$(wc -l < $Q); n1=$(wc -l < $Q.new); ns=$(echo $S | wc -w)
  [ "$n1" -eq $((n0 + ns)) ] && [ "$(sort $Q.new | uniq -d | wc -l)" -eq 0 ] || { echo "count $n0 -> $n1 (+$ns expected) or duplicates: stop"; rm -f $Q.new; exit 1; }
  echo "queue head: $(head -9 $Q.new | tr '\n' ' ')"
  # (2) queued runs with a completely empty checkpoints folder
  M=""
  while read -r it; do
    g=${it%%:*}; s=${it##*:}; if [[ $g == *+SAVER ]]; then g=${g%+SAVER}; d=runs/${g,,}_saver_seed$s; else d=runs/${g,,}_seed$s; fi
    [ -d "$d/checkpoints" ] && [ -z "$(ls -A "$d/checkpoints")" ] && M="$M $d"
  done < $Q.new
  echo "to move aside ($(echo $M | wc -w)):$M"
  if [ "${DRY:-0}" = 1 ]; then rm -f $Q.new; echo "dry run: nothing changed"; exit 0; fi
  for d in $M; do mv "$d" "$d.aborted.$TS" || { echo "mv $d failed: stop"; rm -f $Q.new; exit 1; }; done
  mv -f $Q.new $Q; rm -f $C $W/yield_*
  echo "$(date -Is) repair (job $SLURM_JOB_ID): requeued behind Qbert 111 110:$S (stopped since 3 Dec 10:59, yield_borrow.sh waited for sacct, which is down). Never-trained start folders moved aside to *.aborted.$TS (A3.5; empty checkpoints since 24 Nov):$M" >> docs/RUNS.md
  echo done
) 9>$P/docs/queue.lock
