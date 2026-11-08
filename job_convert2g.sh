#!/bin/bash
# MASTER_PLAN S7: turn a 1-GPU long worker into a 2-GPU worker once the run it holds is over. Re-submits itself every
# 20 min until runs/qbert_saver_seed$LABEL/.run_is_over exists and the worker has popped its next item; then scancel the
# worker, put that item back at the queue head (it resumes from its checkpoint), and submit a 2-GPU worker.
# Usage: sbatch --export=ALL,WORKER=368751,LABEL=3 job_convert2g.sh
#SBATCH -J dmd_conv2g
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/conv2g_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; Q=$P/docs/queue.txt; CUR=$P/docs/workers/${WORKER}_0.cur
again() { sbatch --begin=now+20minutes --export=ALL,WORKER=$WORKER,LABEL=$LABEL $P/job_convert2g.sh; exit 0; }
squeue -h -j "$WORKER" -o %T | grep -q RUNNING || { echo "worker $WORKER not running: nothing done"; exit 1; }
[ -f $P/runs/qbert_saver_seed$LABEL/.run_is_over ] || again
item=$(cat "$CUR" 2>/dev/null); [ -z "$item" ] || [ "$item" = "Qbert+SAVER:$LABEL" ] && again
scancel "$WORKER"
( flock 9; if [ -s "$Q" ]; then sed -i "1i $item" "$Q"; else echo "$item" > "$Q"; fi ) 9>>$P/docs/queue.lock
rm -f "$CUR"
J=$(sbatch --parsable -J dmd_worker_2g$LABEL --gres=gpu:2 -c 16 --mem=128G $P/worker.sh)
echo "$(date -Is) S7: label $LABEL over; worker $WORKER cancelled while on $item (back at queue head); 2-GPU worker $J submitted" | tee -a $P/docs/RUNS.md
