#!/bin/bash
# One-off (12 Nov): CSCC workers c1 (376012, label 20) and c2 (381550, label 6) were preempted 11 Nov and sat Priority-pending ~28 h.
# Both were cancelled while pending. Put labels 20 and 6 at the queue head (first free long lane resumes them from checkpoint),
# drop the two .cur files, then submit two fresh CSCC workers. Under the queue lock; checks the state first.
#SBATCH -J moveback
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/moveback_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; W=$P/docs/workers
HEAD="Qbert+SAVER:20 Qbert+SAVER:6"
(
  flock 9
  for l in $HEAD; do grep -qx "$l" $Q && { echo "$l already queued: stop"; exit 1; }; done
  for w in $W/*.cur; do case $(basename $w) in 376012_0.cur|381550_0.cur) continue;; esac; for l in $HEAD; do grep -qx "$l" $w && { echo "$l held by $w: stop"; exit 1; }; done; done
  { for l in $HEAD; do echo "$l"; done; cat $Q; } > $Q.new && mv -f $Q.new $Q
  rm -f $W/376012_0.cur $W/381550_0.cur
  echo "$(date -Is) CSCC c1 376012 (label 20) and c2 381550 (label 6) cancelled after ~28 h Priority-pending; labels 20, 6 put at queue head ($(wc -l < $Q) queued, head $(head -3 $Q | tr '\n' ' '))" >> $P/docs/RUNS.md
) 9>$P/docs/queue.lock || exit 1
for c in c1 c2; do J=$(sbatch --parsable -p cscc-gpu-p --qos=cscc-gpu-qos --account=cscc-users --time=2-00:00:00 --exclude=gpu-01 -J dmd_worker_$c $P/worker.sh) && echo "$(date -Is) fresh CSCC worker $c submitted as $J" >> $P/docs/RUNS.md; done
