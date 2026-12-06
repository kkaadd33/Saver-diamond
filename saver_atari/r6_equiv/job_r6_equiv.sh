#!/bin/bash
# R6 (docs/plan_20261127/PUBLICATION_AUDIT.md): does the arm tree with every arm off train exactly like the official code/?
# CPU only. Runs each tree's own main.py/Trainer (copies in trees/, made by job_r6_diff.sh) with the same seed and a tiny Qbert config,
# one process per variant on the same node and thread count, then compares every logged loss, the full trainer state after every
# epoch, the saved parameters and the collected episodes against the official run.
# Variants: official_a/official_b (code/ twice: determinism control), saver2_off (09 Nov build = code_saver2.ok_dgmask = ok_averaged =
# ok_rndmask, SAVER_ARM unset, SAVER_IMAGINATION=0), saver2_1106_off (06 Nov build, which ran Qbert Averaged 30-38 and 130-134), saver1_off
# (code_saver/, SAVER_IMAGINATION=0: labels 20-29, 80-89), saver2_rndmask (positive control: an arm that must differ, and only from the
# first actor-critic update on). Second comparison: saver2_1106_averaged vs saver2_averaged (the Averaged arm on the two builds, G5's comparator).
# Usage: sbatch saver_atari/r6_equiv/job_r6_equiv.sh          dry run first: sbatch --export=ALL,DRY=1 saver_atari/r6_equiv/job_r6_equiv.sh
#SBATCH -J r6_equiv
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 6
#SBATCH --mem=24G
#SBATCH -t 0-03:00:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/r6_equiv_%j.out
set -euo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; D=$P/saver_atari/r6_equiv
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_atari/bin/python
export PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 WANDB_MODE=disabled OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 CUDA_VISIBLE_DEVICES=
if [ "${DRY:-0}" = 1 ]; then WORK=$D/dryrun/${SLURM_JOB_ID}; VARIANTS=${DRY_VARIANTS:-"official_a saver2_off"}; S1=1; S=1; TOTAL=300
else WORK=$D/work/${SLURM_JOB_ID}; VARIANTS="official_a official_b saver2_off saver2_1106_off saver1_off saver2_rndmask saver2_averaged saver2_1106_averaged"; S1=4; S=2; TOTAL=400; fi
mkdir -p "$WORK"
echo "== $(date -Is) job=${SLURM_JOB_ID} host=$(hostname) cpus=${SLURM_CPUS_ON_NODE:-?} dry=${DRY:-0} work=$WORK"
echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
sha256sum $D/r6_run.py $D/r6_compare.py $D/job_r6_equiv.sh $D/job_r6_diff.sh
for t in official saver2 saver2_1106 saver1; do echo "tree $t: $(cd $D/trees/$t && find src config -type f -not -path '*__pycache__*' | sort | xargs sha256sum | sha256sum | cut -c1-16)  src hash as in docs/manifests: $(cd $D/trees/$t/src && find . -name "*.py" | sort | xargs sha256sum | sha256sum | cut -c1-16)"; done
echo "project HEAD $(git -C $P rev-parse HEAD); code/ HEAD $(git -C $P/code rev-parse HEAD)"
$PY -c "import torch, gymnasium, ale_py, hydra, numpy; print('torch', torch.__version__, 'threads', torch.get_num_threads(), 'gymnasium', gymnasium.__version__, 'ale_py', ale_py.__version__, 'hydra', hydra.__version__, 'numpy', numpy.__version__)"

OV="env.train.id=QbertNoFrameskip-v4 common.devices=cpu wandb.mode=disabled training.compile_wm=False training.num_final_epochs=1
 collection.train.num_steps_total=$TOTAL collection.train.first_epoch.min=200 collection.train.first_epoch.max=200 collection.train.first_epoch.threshold_rew=0
 collection.test.num_episodes=1 collection.test.num_final_episodes=1 evaluation.every=1 checkpointing.save_agent_every=1 world_model_env.num_batches_to_preload=16
 denoiser.training.batch_size=8 denoiser.training.steps_first_epoch=$S1 denoiser.training.steps_per_epoch=$S
 rew_end_model.training.batch_size=8 rew_end_model.training.steps_first_epoch=$S1 rew_end_model.training.steps_per_epoch=$S
 actor_critic.training.batch_size=8 actor_critic.training.steps_first_epoch=$S1 actor_critic.training.steps_per_epoch=$S"
echo "overrides: $(echo $OV)"

for v in $VARIANTS; do
  case $v in
    official_*) tree=official; envs="-u SAVER_ARM -u SAVER_IMAGINATION -u SAVER_RANDOM_FLAGS -u SAVER_SNAP_DIR";;
    *_off) tree=${v%_off}; envs="-u SAVER_ARM -u SAVER_RANDOM_FLAGS -u SAVER_SNAP_DIR SAVER_IMAGINATION=0";;
    *_rndmask|*_averaged) tree=${v%_*}; envs="-u SAVER_RANDOM_FLAGS -u SAVER_SNAP_DIR SAVER_ARM=${v##*_} SAVER_IMAGINATION=0";;   # as job_arms.sh
  esac
  echo "== $(date -Is) variant $v: tree $tree, env $envs"
  t0=$(date +%s)
  env $envs $PY $D/r6_run.py $D/trees/$tree $WORK/$v.json $OV hydra.run.dir=$WORK/run_$v > $WORK/$v.log 2>&1 || { echo "variant $v FAILED:"; tail -30 $WORK/$v.log; exit 1; }
  echo "   done in $(( $(date +%s) - t0 )) s: $(tail -1 $WORK/$v.log)"
done
echo "== $(date -Is) compare"
$PY $D/r6_compare.py $WORK official_a $(echo $VARIANTS | tr ' ' '\n' | grep -v -e '^official_a$' -e '_averaged$' | tr '\n' ' ')
[ -f $WORK/saver2_1106_averaged.json ] && $PY $D/r6_compare.py $WORK saver2_averaged saver2_1106_averaged
echo "== $(date -Is) done"
