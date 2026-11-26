#!/bin/bash
# A4.11 (27 Nov): commit the amendment and put the queue head in A4.11.1 order (114 39 121 36 112). Under the queue lock; checks first.
#SBATCH -J a411
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a411_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt; W=$P/docs/workers
git log --oneline -1 --grep "A4.11 amendment" | grep -q . || { git add saver_atari/PLAN_AGENT.md job_a411.sh job_krull_smoke.sh && git commit -q -m "A4.11 amendment: pre-read fixes from two independent audits (start order, cut rule, gate rules, decision-tree erratum, Krull rules)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed: stop"; exit 1; }; }
c=$(git rev-parse --short HEAD); echo "commit $c"; sha256sum saver_atari/PLAN_AGENT.md
H="36 112 121 114 39"; N="114 39 121 36 112"
(
  flock 9
  [ "$(head -5 $Q | tr '\n' ' ')" = "$(for s in $H; do echo -n "Qbert+SAVER:$s "; done)" ] || { echo "queue head changed: stop"; head -5 $Q; exit 1; }
  { for s in $N; do echo "Qbert+SAVER:$s"; done; tail -n +6 $Q; } > $Q.new
  [ "$(sort $Q)" = "$(sort $Q.new)" ] || { echo "label set changed: stop"; \rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q
  echo "$(date -Is) A4.11 filed (commit $c): queue head now 114 39 121 36 112 so dG and Averaged can reach 10 started before the cut; cut rule, gate rules, decision-tree erratum (O2/O3 withdrawn, no 'matched compute'), Krull rules (only replication game, start-limit exception, min 4 per arm)" >> docs/RUNS.md
  head -6 $Q
) 9>$P/docs/queue.lock
