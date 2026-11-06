#!/bin/bash
# Several independent single-GPU runs of one game in ONE Slurm job (the cluster caps submitted jobs per user at 8).
# Each run gets its own GPU and its own log logs/dmd_<tag>_s<seed>_<jobid>.out; each resumes on its own (job_atari.sh).
# Usage: sbatch -J dmd_qbert_pack --gres=gpu:3 --export=ALL,GAME=Qbert,TAG=qbert,SEEDS="2 3 4" job_atari_pack.sh
#SBATCH -p long
#SBATCH -c 24
#SBATCH --mem=192G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@600
#SBATCH -o /l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019/logs/%x_%j.out
set -uo pipefail
P=/l/users/zhiqiang.shen/khaled/research/diamond_repro_20261019
IFS=, read -ra G <<< "$CUDA_VISIBLE_DEVICES"
read -ra S <<< "$SEEDS"
[ ${#G[@]} -ge ${#S[@]} ] || { echo "need ${#S[@]} GPUs, got ${CUDA_VISIBLE_DEVICES}"; exit 1; }
trap 'echo "$(date -Is) time limit near: scontrol requeue $SLURM_JOB_ID"; scontrol requeue $SLURM_JOB_ID' USR1
echo "== $(date -Is) host=$(hostname) job=${SLURM_JOB_ID} game=${GAME} seeds=${SEEDS} gpus=${CUDA_VISIBLE_DEVICES}"
# One fair share of CPU threads per run (without this every run starts one thread per CPU of the job -> heavy
# oversubscription; job 331608 ran ~9x slower).
NT=$(( ${SLURM_CPUS_ON_NODE:-8} / ${#S[@]} )); [ $NT -lt 1 ] && NT=1
echo "threads per run: $NT"
for i in "${!S[@]}"; do
  OMP_NUM_THREADS=$NT MKL_NUM_THREADS=$NT CUDA_VISIBLE_DEVICES=${G[$i]} SEED=${S[$i]} bash $P/job_atari.sh >> $P/logs/dmd_${TAG}_s${S[$i]}_${SLURM_JOB_ID}.out 2>&1 &
done
wait || wait
