#!/bin/bash
# A4 (PLAN_AGENT.md): smoke dG mask (label 100) and random mask (105); runs tests/test_arms.py first (job_arms.sh). Only if both smokes
# pass, queue the 15 A4 runs after Qbert 29 (A4.3: 30,100,105,31,101,106,...), under the queue lock. Then nothing else.
#SBATCH -J smoke_a4
#SBATCH -p cscc-gpu-p
#SBATCH -A cscc-users
#SBATCH --qos=cscc-gpu-qos
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-04:00:00
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24,gpu-01
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/smoke_a4_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt
cd "$P" || exit 1
for l in 100 105; do
  echo "== $(date -Is) smoke label $l"
  GAME=Qbert SEED=$l SMOKE=1 bash "$P/job_saver_agent.sh"; echo "== label $l exit $?"
done
[ -e code_saver2.ok_dgmask ] && [ -e code_saver2.ok_rndmask ] || { echo "== $(date -Is) smoke FAILED: A4 runs not queued"; echo "$(date -Is) Problem: A4 smoke $SLURM_JOB_ID failed, runs not queued" >> $P/docs/WATCH.txt; exit 1; }
(
  flock 9
  grep -qx "Qbert+SAVER:100" $Q && { echo "already queued"; exit 0; }
  for l in 30 31 32 33 34; do grep -qx "Qbert+SAVER:$l" $Q || { echo "label $l not in queue: stop, queue unchanged"; exit 1; }; done
  ins=""; for i in 0 1 2 3 4; do ins="$ins Qbert+SAVER:3$i Qbert+SAVER:10$i Qbert+SAVER:10$((i + 5))"; done
  # insert before the first line that is not a Qbert 0-29 label (robust to labels popped while this job waited); drop 30-34 elsewhere
  awk -v ins="$ins" 'BEGIN{n=split(ins,a," ")} !done && !/^Qbert\+SAVER:([0-9]|[12][0-9])$/ {for(i=1;i<=n;i++) print a[i]; done=1} /^Qbert\+SAVER:3[0-4]$/ {next} {print} END{if(!done) for(i=1;i<=n;i++) print a[i]}' $Q > $Q.new
  [ $(wc -l < $Q.new) = $(( $(wc -l < $Q) + 10 )) ] || { echo "count check failed: queue unchanged"; rm -f $Q.new; exit 1; }
  mv -f $Q.new $Q; echo "$(date -Is) A4 queued (smoke $SLURM_JOB_ID): $(wc -l < $Q) labels" >> $P/docs/RUNS.md
) 9>$P/docs/queue.lock
