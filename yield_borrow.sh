#!/bin/bash
# A4.15 "b" (Khaled 29 Nov: "allow borrowing"). Called by job_watch.sh every 30 min, in two phases so a run folder is never used by two
# processes (audit 29 Nov): phase 1 cancels borrowed workers (dmd_worker_bor*) when a group-member job is pending and leaves a marker;
# phase 2 (a later watch cycle) puts their labels back at the queue head only once squeue no longer lists the cancelled job.
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers
OURS='^(dmd_|kg_|krull|a4|saver|pushfront|restore|checks|syncheck|requeue|simfinish)'
# Phase 2: requeue labels of cancelled borrowed workers that are gone.
for m in "$W"/yield_*; do
  [ -f "$m" ] || continue; j=${m##*/yield_}
  # 4 Dec: gone = squeue answers and no longer lists the job. The old test also needed sacct, which is down: 5 Krull runs stood still 35 h.
  live=$(squeue -h -u "$USER" -o %A 2>/dev/null) || continue
  grep -qx "$j" <<< "$live" && continue
  (
    flock 9
    for c in "$W"/${j}_*.cur; do
      [ -f "$c" ] || continue
      it=$(cat "$c"); [ -n "$it" ] || { rm -f "$c"; continue; }
      # behind any Qbert main-test label still waiting (30-39, 100-134), ahead of the rest
      k=$(grep -cE '^Qbert\+SAVER:(3[0-9]|1[0-3][0-9])$' "$Q")
      grep -qxF "$it" "$Q" || { { head -n "$k" "$Q"; echo "$it"; tail -n +$((k + 1)) "$Q"; } > "$Q.new" && mv -f "$Q.new" "$Q"; }
      rm -f "$c"
    done
  ) 9>"$P/docs/queue.lock"
  rm -f "$m"; echo "$(date -Is) yield_borrow: borrowed worker $j gone, its labels back at queue head" >> "$P/docs/RUNS.md"
done
# Phase 1: cancel borrowed workers while a group-member job waits.
[ "$(squeue -h -u "$USER" -t PD -p long -o '%j %r' | grep -vE "$OURS" | grep -cE 'Resources|Priority|QOSMaxGRES')" -gt 0 ] || exit 0
for j in $(squeue -h -u "$USER" -o '%i %j' | awk '$2 ~ /^dmd_worker_bor/ {print $1}'); do
  scancel "$j" && touch "$W/yield_$j" && echo "$(date -Is) yield_borrow: group-member job pending, borrowed worker $j cancelled (labels requeued next cycle)" >> "$P/docs/RUNS.md"
done
exit 0
