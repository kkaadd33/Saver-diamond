#!/bin/bash
# A4.17: queue Averaged 30-32 on Amidar, BattleZone, Frostbite, KungFuMaster right after the dG label of the same seed index; commit.
# QF/RF/NOCOMMIT let a dry run work on a copy (fresh-check rule 29 Nov).
#SBATCH -J a417
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a417_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=${QF:-$P/docs/queue.txt}; R=${RF:-$P/docs/RUNS.md}
(
  flock 9
  for g in Amidar BattleZone Frostbite KungFuMaster; do for a in 30 31 32; do it="$g+SAVER:$a"
    grep -qx "$it" $Q && { echo "$it already queued: stop"; exit 1; }
    grep -qxF "$it" $P/docs/workers/*.cur 2>/dev/null && { echo "$it held by a lane: stop"; exit 1; }
    [ -e $P/runs/${g,,}_saver_seed$a ] && { echo "$it run folder exists: stop"; exit 1; }
  done; done
  n0=$(wc -l < $Q); m=0
  while read -r it; do echo "$it"
    if [[ $it =~ ^(Amidar|BattleZone|Frostbite|KungFuMaster)\+SAVER:(10[0-2])$ ]]; then echo "${BASH_REMATCH[1]}+SAVER:$(( BASH_REMATCH[2] - 70 ))"; fi
  done < $Q > $Q.new
  n1=$(wc -l < $Q.new); [ $n1 -eq $((n0 + 12)) ] || { echo "count $n0 -> $n1 (+12 expected): stop"; rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  if [ "${NOCOMMIT:-0}" != 1 ]; then git add saver_atari/PLAN_AGENT.md job_a417.sh docs/plan_20261128/sim_finish_a417.py && git commit -q -m "A4.17: Averaged 30-32 on the 4 new games (paired with dG), report-only estimate fixed, start-limit exceptions for new games and rivals (last start 3 Jan)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" || { echo "commit failed"; exit 1; }; fi
  echo "$(date -Is) A4.17 filed (commit $(git rev-parse --short HEAD)): 12 Averaged labels (30-32 x 4 new games) queued after their dG pairs; new games + rivals exempt from 21 Dec start limit, last start 3 Jan; $n1 queued" >> $R
  grep -nE '^(Amidar|BattleZone|Frostbite|KungFuMaster)\+' $Q | tr '\n' ' '
) 9>$P/docs/queue.lock
