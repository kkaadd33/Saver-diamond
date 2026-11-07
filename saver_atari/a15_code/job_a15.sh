#!/bin/bash
# A15 (saver_atari/A15_DRAFT.md; submit only after it is filed in PLAN.md): offline screen of SC3, BZ3, HWE. Report-only for agent runs.
# From the /nfs-stor backup tree. New output folders only. Resumable: finished run<p>.npz and report_a15.json are skipped, so after a
# pre-emption (--requeue) or a timeout the same script is resubmitted and continues. Order: smoke, DEV (Qbert writes the pick), then the
# fresh block only if out/qbert_a15dev/a15_config.json says advance. Est. 4 h on one GPU (A13 took 29 min per game at ~0.55x these calls).
#SBATCH -J saver_a15
#SBATCH -p cscc-gpu-p
#SBATCH -A cscc-users
#SBATCH --gres=gpu:1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-06:00:00
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --exclude=gpu-13,gpu-47,gpu-34,gpu-24
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_backup/a15_%j.out
B=/nfs-stor/zhiqiang.shen/khaled_backup/data
PY=$B/envs/diamond_eval/bin/python
export PYTHONNOUSERSITE=1 TORCH_HOME=$B/envs/.torch_home NW=640 NEP=40
cd $B/research/diamond_repro_20261019/saver_atari || exit 1
echo "== $(date -Is) A15 host=$(hostname) job=$SLURM_JOB_ID"
pair() { $PY -B eval_a15.py run --game $1 && $PY -B eval_a15.py a15 --game $1; }
# smoke reuses A13's smoke seed, so the shared arms can be checked against out_smoke/qbert_a13 (sanity.lpips_matches_a13_smoke)
[ -f out_smoke/qbert_a15/report_a15.json ] || SMOKE=1 OUTSUB=_a15 SEED0=20265951 pair Qbert || { echo "== A15 smoke failed"; exit 1; }
for g in Qbert Boxing; do   # DEV block; Qbert first, it writes the pick
  [ -f out/${g,,}_a15dev/report_a15.json ] || OUTSUB=_a15dev SEED0=20266301 pair $g || { echo "== A15 DEV $g failed"; exit 1; }
done
grep -q '"advance": true' out/qbert_a15dev/a15_config.json || { echo "== $(date -Is) A15 DEV did not advance: kill rule, no fresh block"; exit 0; }
rc=0
for g in Qbert Boxing; do   # fresh block, never used before, pick frozen from DEV
  [ -f out/${g,,}_a15fresh/report_a15.json ] || OUTSUB=_a15fresh SEED0=20266701 pair $g || { echo "== A15 fresh $g failed"; rc=1; }
done
echo "== $(date -Is) A15 done rc=$rc"
exit $rc
