#!/bin/bash
# 4 Dec: tests worker.sh and yield_borrow.sh on a throwaway project tree (their own copies with P pointed at it). No GPU, no real queue.
#SBATCH -J test_worker
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/test_worker_%j.out
R=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; T=/nfs-stor/zhiqiang.shen/khaled_work/joblogs/test_worker_$SLURM_JOB_ID
mkdir -p $T/docs/workers $T/logs $T/runs; touch $T/docs/workers/no_extra
for f in worker.sh yield_borrow.sh; do sed "s#^P=$R#P=$T#" $R/$f > $T/$f; grep -q "^P=$T" $T/$f || { echo "FAIL: $f not redirected"; exit 1; }; done
printf '#!/bin/bash\nexit 1\n' > $T/job_saver_agent.sh
export CUDA_VISIBLE_DEVICES=0 SLURM_JOB_NAME=test_worker
ok() { [ "$2" = "$3" ] && echo "ok   $1" || echo "FAIL $1: got '$2', want '$3'"; }
q() { tr '\n' ' ' < $T/docs/queue.txt; }

# A: first fast crash blames the node: label back at the head, lane stops, no strike. Empty start folder is moved aside.
printf 'Qbert+SAVER:81\nQbert+SAVER:82\n' > $T/docs/queue.txt; mkdir -p $T/runs/qbert_saver_seed81/checkpoints
bash $T/worker.sh > $T/a.log 2>&1
ok "A queue" "$(q)" "Qbert+SAVER:81 Qbert+SAVER:82 "; ok "A strikes" "$(cat $T/docs/failed_runs.txt 2>/dev/null | wc -l)" 0
ok "A folder aside" "$(ls -d $T/runs/qbert_saver_seed81.aborted.* 2>/dev/null | wc -l)" 1

# B: the same run already crashed on another node: two strikes drop it, and the next run still gets its first-time treatment.
echo "Qbert+SAVER:81 other-node" > $T/docs/fastfail.txt
bash $T/worker.sh > $T/b.log 2>&1
ok "B strikes" "$(grep -c '^Qbert+SAVER:81$' $T/docs/failed_runs.txt)" 2; ok "B queue" "$(q)" "Qbert+SAVER:82 "

# C: a folder with a checkpoint is never moved.
printf 'Qbert+SAVER:83\n' > $T/docs/queue.txt; mkdir -p $T/runs/qbert_saver_seed83/checkpoints; echo x > $T/runs/qbert_saver_seed83/checkpoints/state.pt
bash $T/worker.sh > $T/c.log 2>&1
ok "C checkpoint kept" "$(cat $T/runs/qbert_saver_seed83/checkpoints/state.pt)" x

# D: a cancelled borrowed worker's label returns without sacct, behind waiting Qbert main-test labels.
rm -f $T/docs/workers/*.cur; printf 'Qbert+SAVER:111\nQbert+SAVER:110\nQbert+SAVER:81\n' > $T/docs/queue.txt
echo 'Krull+SAVER:30' > $T/docs/workers/999999999_0.cur; touch $T/docs/workers/yield_999999999
sed -i 's/^# Phase 1: .*/exit 0/' $T/yield_borrow.sh   # phase 1 can cancel real workers: never run it in a test
bash $T/yield_borrow.sh
ok "D queue" "$(q)" "Qbert+SAVER:111 Qbert+SAVER:110 Krull+SAVER:30 Qbert+SAVER:81 "; ok "D marker gone" "$(ls $T/docs/workers/yield_* 2>/dev/null | wc -l)" 0

# E: a job that still exists (this one) is left alone.
echo 'Krull+SAVER:31' > $T/docs/workers/${SLURM_JOB_ID}_0.cur; touch $T/docs/workers/yield_$SLURM_JOB_ID
bash $T/yield_borrow.sh
ok "E still listed" "$(ls $T/docs/workers/yield_$SLURM_JOB_ID | wc -l)" 1
