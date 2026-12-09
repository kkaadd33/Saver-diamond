#!/bin/bash
# Freeze alarm inside Slurm (MASTER_PLAN S6): runs every 30 min, reads file times only, never log contents.
# Log unchanged 90 min on a running worker: write Problem to docs/WATCH.txt and requeue it, once per 6 h per job.
#SBATCH -J dmd_watch
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /dev/null
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; W=$P/docs/WATCH.txt; NOW=$(date +%s); DONE=$P/docs/watch_requeued; mkdir -p "$DONE"
say() { echo "$(date -Is) $*" >> "$W"; }
# 29 Nov audit: resubmit first, so a slow or failing step below cannot end the chain; skip if a watch link is already pending.
if squeue -h -u "$USER" -o %j | grep -q "^dmd_worker"; then k=$(squeue -h -u "$USER" -t PD -n dmd_watch | wc -l); while [ "$k" -lt 2 ]; do k=$((k+1)); sbatch --begin=now+$((30*k))minutes "$P/job_watch.sh" >/dev/null || break; done; fi   # 29 Nov: keep 2 pending links, so one failed sbatch (chain died 08:59-13:56) cannot end the chain
# 29 Nov (A3.5/A4.16.3): running workers use their stored worker.sh, which sends a first strike to the tail; move such design labels to the head here.
Q=$P/docs/queue.txt; ( flock 9; for it in $(sort "$P/docs/failed_runs.txt" 2>/dev/null | uniq -u); do
  [[ $it =~ ^(Krull|Qbert|Amidar|BattleZone|Frostbite|KungFuMaster)\+SAVER: ]] || continue
  m=$DONE/head_${it//[:+]/_}; { [ -f "$m" ] || ! grep -qx "$it" "$Q"; } && continue
  { echo "$it"; grep -vx "$it" "$Q"; } > "$Q.new" && mv -f "$Q.new" "$Q" && touch "$m" && say "first-strike $it moved to queue head (A3.5)"
done ) 9>"$P/docs/queue.lock"
for c in "$P"/docs/workers/*_0.cur; do
  j=$(basename "$c" _0.cur); [ "$(squeue -h -j "$j" -o %t 2>/dev/null)" = R ] || continue
  run=$(squeue -h -j "$j" -o %M); it=$(cat "$c"); s=${it##*:}; g=${it%%:*}; g=${g,,}; g=${g/+saver/saver}
  L=$(ls -t "$P"/logs/dmd_${g}_s${s}_${j}.out 2>/dev/null | head -1); [ -n "$L" ] || continue
  age=$(( (NOW - $(stat -c %Y "$L")) / 60 )); [ $age -ge 90 ] || continue
  say "Problem: frozen job $j $it log unchanged $age min, running $run"
  m=$DONE/$j; if [ ! -f "$m" ] || [ $(( NOW - $(stat -c %Y "$m") )) -gt 21600 ]; then touch "$m"; scontrol requeue "$j" && say "requeued $j"; else say "not requeued $j, done in last 6 h"; fi
done
free=$(df -BG --output=avail /nfs-stor | tail -1 | tr -dc 0-9); [ "$free" -ge 1000 ] || say "Problem: /nfs-stor has ${free}G free"
[ -s "$P/docs/failed_runs.txt" ] && say "Problem: failed_runs.txt not empty: $(tr '\n' ' ' < "$P/docs/failed_runs.txt")"
# 21 Nov: gpu-62 bounces launches (3 launch_failed holds 20-21 Nov). Keep pending workers off it; release a held worker once per 6 h.
for j in $(squeue -h -u "$USER" -t PD -o '%i %j' | awk '$2 ~ /^dmd_worker/ {print $1}'); do
  scontrol show job "$j" | grep -q 'ExcNodeList=.*gpu-21' || { scontrol update jobid="$j" ExcNodeList='gpu-[01,05,12-13,21,24,34,43,47,56]' && say "worker $j: bad nodes excluded (incl. gpu-21, gpu-63)"; }   # 7 Dec: gpu-63 froze 459686 and 450416
  [[ $(squeue -h -j "$j" -o %r) == *held* ]] || continue
  m=$DONE/rel_$j; if [ ! -f "$m" ] || [ $(( NOW - $(stat -c %Y "$m") )) -gt 21600 ]; then touch "$m"; scontrol release "$j" && say "released held worker $j"; else say "Problem: worker $j held again within 6 h"; fi
done
# 29 Nov (A4.15 "b"): give borrowed GPUs back within 30 min when a group-member job is waiting.
bash "$P/yield_borrow.sh"
# 1 Dec (Khaled: "if his GPUs are not fully used, you can use them"): refill to 7, or to 11 when the group member has no GPU jobs.
bash "$P/refill_workers.sh"
say "ok check"
