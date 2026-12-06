#!/bin/bash
# R6: commit the equivalence scripts, diffs, comparison summaries and saver_atari/RESULT_r6_equivalence.md (only these files), then append
# one line to docs/RUNS.md. Usage: sbatch --export=ALL,RJOB=<job_r6_equiv.sh job id>,DJOB=<job_r6_diff.sh job id> saver_atari/r6_equiv/job_r6_commit.sh
#SBATCH -J r6_commit
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/r6_commit_%j.out
set -euo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; D=saver_atari/r6_equiv; cd $P
: "${RJOB:?}" "${DJOB:?}"
cp /nfs-stor/zhiqiang.shen/khaled_work/joblogs/r6_equiv_${RJOB}.out $D/r6_equiv_${RJOB}.log
cp /nfs-stor/zhiqiang.shen/khaled_work/joblogs/r6_diff_${DJOB}.out $D/r6_diff_${DJOB}.log
cp $D/work/${RJOB}/compare_vs_*.json $D/
F="$D/.gitignore $D/job_r6_diff.sh $D/job_r6_equiv.sh $D/job_r6_commit.sh $D/r6_run.py $D/r6_compare.py $D/diff_*.txt $D/saver2_sha256.txt
   $D/r6_equiv_${RJOB}.log $D/r6_diff_${DJOB}.log $D/compare_vs_*.json saver_atari/RESULT_r6_equivalence.md"
sha256sum $F
git add -- $F
git commit -q -m "R6 code-equivalence check (jobs $DJOB, $RJOB): arm trees with arms off vs official code/ 5bcd159, CPU

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- $F
c=$(git rev-parse --short HEAD); echo "commit $c"; git show --stat --format='%h %s' HEAD | head -30
V=$(grep -m1 '^\*\*Verdict' saver_atari/RESULT_r6_equivalence.md | sed 's/\*//g')
echo "$(date -Is) R6 code-equivalence check (PUBLICATION_AUDIT.md R6): CPU jobs $DJOB (diff audit) and $RJOB (cscc-cpu-p, seed 1234, tiny Qbert config, 8 variants); official code/ 5bcd159 vs builds code_saver2.20261109161851 (src 4f5f1679), code_saver2.20261106230022 (src a87e62af), code_saver (src 0050f61a). $V saver_atari/RESULT_r6_equivalence.md (commit $c). No agent score involved." >> docs/RUNS.md
tail -1 docs/RUNS.md
