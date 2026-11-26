#!/bin/bash
# A4.10 (27 Nov), CPU only. PHASE=pre: commit the amendment and stop if code_saver2 is stale (a smoke would rebuild it under running
# Qbert arms). The 3 smokes then run as their own job_arms.sh jobs (SMOKE=1, one GPU at a time). PHASE=queue: if all 3 smokes passed
# (SMOKES="<job id for 30> <for 100> <for 105>"), insert the 15 Krull labels after the last Qbert 0-29 label, before the A4.8 rivals.
#SBATCH -J krull_a410
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/krull_a410_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt
if [ "${PHASE:-pre}" = pre ]; then
  git log --oneline -1 --grep "A4.10 amendment" | grep -q . || { git add saver_atari/PLAN_AGENT.md job_krull_a410.sh job_arms.sh && git commit -q -m "A4.10 amendment: Krull as second game for A4, smoke then queue; job_arms.sh smoke snapshot dir overridable

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed: stop"; exit 1; }; }
  c=$(git rev-parse --short HEAD); echo "commit $c"; sha256sum saver_atari/PLAN_AGENT.md
  CODE=$P/code_saver2; CH=$P/code_saver2_changes
  [ -f "$CODE/.built" ] || { echo "code_saver2 not built: stop"; exit 1; }
  for f in $(cd "$CH" && find src tests -name "*.py"); do cmp -s "$CH/$f" "$CODE/$f" || { echo "code_saver2 stale ($f): stop"; exit 1; }; done
  echo "$(date -Is) A4.10 filed: Krull second game for A4 (dG 100-104, Averaged 30-34, random mask 105-109), commit $c; code_saver2 not stale; smokes next" >> docs/RUNS.md
  exit 0
fi
set -- $SMOKES; ok=1; i=1
for s in 30 100 105; do
  j=$(eval echo \${$i}); r=$P/runs/_smoke_saver_krull_${s}_${j}
  if [ -f $r/.run_is_over ]; then echo "smoke $s (job $j) PASSED"; else echo "smoke $s (job $j) FAILED"; ok=0; fi; i=$((i + 1))
done
[ $ok = 1 ] || { echo "$(date -Is) A4.10 smokes ($SMOKES): at least one FAILED; Krull labels NOT queued" >> docs/RUNS.md; exit 1; }
L="100 30 105 101 31 106 102 32 107 103 33 108 104 34 109"
(
  flock 9
  for s in $L; do grep -qx "Krull+SAVER:$s" $Q && { echo "Krull $s already queued: stop"; exit 1; }; done
  n0=$(wc -l < $Q)
  k=$(grep -nxE 'Qbert\+SAVER:([0-9]|[12][0-9])' $Q | tail -1 | cut -d: -f1)
  [ -n "$k" ] || k=$(( $(grep -nxE 'Qbert\+SAVER:(4[0-4]|5[0-4])' $Q | head -1 | cut -d: -f1) - 1 ))
  { head -n "$k" $Q; for s in $L; do echo "Krull+SAVER:$s"; done; tail -n +"$((k + 1))" $Q; } > $Q.new
  n1=$(wc -l < $Q.new); [ $n1 -eq $((n0 + 15)) ] || { echo "count $n0 -> $n1: stop"; \rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  echo "$(date -Is) A4.10: 3 Krull smokes passed (jobs $SMOKES); 15 Krull labels queued after line $k; $n1 queued" >> $P/docs/RUNS.md
  cat -n $Q | sed -n "$((k - 1)),$((k + 17))p"
) 9>$P/docs/queue.lock
