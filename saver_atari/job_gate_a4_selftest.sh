#!/bin/bash
# gate_a4.py self-tests, no real log is read: (1) G_SELFTEST=1 synthetic rules; (2) end-to-end on a fake run tree (GATE_ROOT in node /tmp):
# open label -> refuse; finished-label drop -> refuse; full tree -> RESULT_a4.md; second read -> refuse. COMMIT=1: dated commit on PASS.
#SBATCH -J a4selftest
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 0-00:20:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a4selftest_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python
cd $P || exit 1; F="saver_atari/gate_a4.py saver_atari/job_gate_a4_selftest.sh"; sha256sum $F
G_SELFTEST=1 $PY -I saver_atari/gate_a4.py || { echo "synthetic selftest FAIL"; exit 1; }
T=$(mktemp -d); mkdir -p $T/docs/manifests $T/logs $T/saver_atari; cp docs/a4_started_set.txt $T/docs/; : > $T/docs/RUNS.md
for k in $(cat docs/a4_started_set.txt); do
  mkdir -p $T/runs/qbert_saver_seed$k; touch $T/runs/qbert_saver_seed$k/.run_is_over
  base=4400; [ $k -ge 100 ] && [ $k -le 104 ] || { [ $k -ge 110 ] && [ $k -le 119 ]; } && base=5200
  echo "final_return_mean $((base + 37 * (k % 7)))" > $T/logs/dmd_qbertsaver_s${k}_1.out
  printf '2026-11-20T00:00:00+04:00 job=1 game=Qbert label=%s host=gpu-1\nGPU 0: NVIDIA A100-SXM4-40GB (UUID: x)\n' $k > $T/docs/manifests/Qbert_$k.txt
done
for k in 0 1 2 3 4; do echo "final_return_mean $((4300 + 30 * k))" > $T/logs/dmd_qbert_s${k}_1.out; done
run() { GATE_ROOT=$T DROPS=$1 $PY -I saver_atari/gate_a4.py > $T/out.txt 2>&1; echo $?; }
ok=1
rm $T/runs/qbert_saver_seed112/.run_is_over
[ "$(run '')" != 0 ] && grep -q 'neither over nor in DROPS' $T/out.txt || { echo "FAIL: open label not refused"; cat $T/out.txt; ok=0; }
[ "$(run 112)" != 0 ] && grep -q 'listed drop' $T/out.txt || { echo "FAIL: unlisted drop not refused"; cat $T/out.txt; ok=0; }
[ "$(run 110)" != 0 ] || { echo "FAIL: drop of a finished label accepted"; ok=0; }
echo "x listed drop: Qbert label 112 (fake)" >> $T/docs/RUNS.md
[ "$(run 112)" = 0 ] && grep -q 'dG mask 10 / 9' $T/saver_atari/RESULT_a4.md && grep -q 'G5 (9 vs 10 over)' $T/saver_atari/RESULT_a4.md || { echo "FAIL: listed drop read"; cat $T/out.txt; ok=0; }
cat $T/saver_atari/RESULT_a4.md | head -20
[ "$(run 112)" != 0 ] && grep -q 'never overwritten' $T/out.txt || { echo "FAIL: second read not refused"; ok=0; }
rm -rf $T
[ $ok = 1 ] || { echo "fake-tree selftest FAIL"; exit 1; }
echo "fake-tree selftest PASS"
[ "${COMMIT:-0}" = 1 ] && { git add $F && git commit -q -m "gate_a4.py: GATE_ROOT for the fake-run-tree selftest (end-to-end: open label, drops, one read); PASS $(date -Is); every A4 score blinded

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0126EUanw8KmFHhs2BR5hMV3" -- $F && echo "$(date -Is) gate_a4.py fake-run-tree selftest PASS (job $SLURM_JOB_ID), committed $(git rev-parse --short HEAD); no A4 score read" >> docs/RUNS.md; }
exit 0
