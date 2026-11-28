#!/bin/bash
# A4.15 (29 Nov): PHASE=pre commits the amendment; PHASE=queue (after smoke job SMOKE_JOB) queues 3 dG labels per game whose smoke
# passed, after the last Krull or More-imagination label (A4.15.4: 80-84 keep their place). Under the queue lock; counts checked.
#SBATCH -J a415
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a415_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt
if [ "${PHASE:-pre}" = pre ]; then
  git log --oneline -1 --grep "A4.15 amendment" | grep -q . || { git add saver_atari/PLAN_AGENT.md job_a415.sh job_newgames_smoke.sh && git commit -q -m "A4.15 amendment: Amidar, BattleZone, Frostbite, KungFuMaster (Atari-10 n Atari 100k), dG 3 runs each vs published DIAMOND

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed"; exit 1; }; }
  echo "$(date -Is) A4.15 filed (commit $(git rev-parse --short HEAD)): 4 rule-chosen games, smokes next" >> docs/RUNS.md; exit 0
fi
: "${SMOKE_JOB:?SMOKE_JOB not set}"
NEW=""; for g in Amidar BattleZone Frostbite KungFuMaster; do
  if [ -f $P/runs/_smoke_saver_${g,,}_100_${SMOKE_JOB}/.run_is_over ]; then NEW="$NEW $g"; echo "smoke $g PASSED"
  else echo "smoke $g FAILED: not queued"; echo "$(date -Is) A4.15 smoke for $g (job $SMOKE_JOB) did not pass: not queued; rerun the smoke once before dropping the game (29 Nov audit)" >> docs/RUNS.md; fi; done
(
  flock 9
  items=""; for s in 100 101 102; do for g in $NEW; do items="$items $g+SAVER:$s"; done; done
  for it in $items; do
    grep -qx "$it" $Q && { echo "$it already queued: stop"; exit 1; }
    grep -qxF "$it" $P/docs/workers/*.cur 2>/dev/null && { echo "$it held by a lane: stop"; exit 1; }
    g=${it%%+*}; s=${it##*:}; [ -e $P/runs/${g,,}_saver_seed$s ] && { echo "$it run folder exists: stop"; exit 1; }
  done
  MI='^Qbert\+SAVER:8[0-4]$'
  k=$(grep -nE "^Krull\+SAVER:|$MI" $Q | tail -1 | cut -d: -f1); [ -n "$k" ] || k=$(grep -nx "Qbert+SAVER:112" $Q | cut -d: -f1); k=${k:-0}
  { head -n $k $Q; for it in $items; do echo $it; done; tail -n +$((k+1)) $Q; } > $Q.new
  n0=$(wc -l < $Q); n1=$(wc -l < $Q.new); n=$(echo $items | wc -w); [ $n1 -eq $((n0 + n)) ] || { echo "count $n0 -> $n1 (+$n expected): stop"; rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  echo "$(date -Is) A4.15 smokes (job $SMOKE_JOB) passed for:$NEW; $n new-game labels queued after the last Krull/More-imagination label (A4.15.4); $n1 queued" >> docs/RUNS.md
  head -40 $Q | tr '\n' ' '
) 9>$P/docs/queue.lock
