#!/bin/bash
# A4.15 "b" (Khaled 29 Nov: "allow borrowing"). Called by job_watch.sh every 30 min. If any group-member job (a job on the shared login
# that is not ours) is PENDING, cancel our borrowed workers (named dmd_worker_bor*) and put the labels they held back at the queue head,
# so the group member gets the GPUs back within 30 min. Runs resume from their checkpoints later.
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers
OURS='^(dmd_|kg_|krull|a4|saver|pushfront|restore|checks|syncheck|requeue)'
others_pending=$(squeue -h -u "$USER" -t PD -o %j | grep -vcE "$OURS")
[ "$others_pending" -gt 0 ] || exit 0
for j in $(squeue -h -u "$USER" -o '%i %j' | awk '$2 ~ /^dmd_worker_bor/ {print $1}'); do
  scancel "$j" || continue
  (
    flock 9
    for c in "$W"/${j}_*.cur; do
      [ -f "$c" ] || continue
      it=$(cat "$c"); grep -qx "$it" "$Q" || { { echo "$it"; cat "$Q"; } > "$Q.new" && mv -f "$Q.new" "$Q"; }
      rm -f "$c"
    done
  ) 9>"$P/docs/queue.lock"
  echo "$(date -Is) yield_borrow: group-member job pending, borrowed worker $j cancelled, its labels back at queue head" >> "$P/docs/RUNS.md"
done
exit 0
