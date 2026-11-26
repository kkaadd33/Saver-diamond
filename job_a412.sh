#!/bin/bash
# A4.12 (27 Nov): commit, then reorder: A4 Qbert labels | Krull (A4.10 order) with More imagination 80-84 after every 3rd Krull |
# Qbert 0-29 | rivals 40-54 | rest (original order). Under the queue lock; label set must not change.
#SBATCH -J a412
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a412_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1; Q=$P/docs/queue.txt
git log --oneline -1 --grep "A4.12 amendment" | grep -q . || { git add saver_atari/PLAN_AGENT.md job_a412.sh && git commit -q -m "A4.12 amendment: Krull + More imagination ahead of report-only work; G7 estimate; cap 11; F3 run window to 10 Jan

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed: stop"; exit 1; }; }
c=$(git rev-parse --short HEAD); echo "commit $c"
(
  flock 9
  A4='^Qbert\+SAVER:(3[0-9]|1[0-2][0-9]|13[0-4])$'; MI='^Qbert\+SAVER:8[0-4]$'; Q0='^Qbert\+SAVER:([0-9]|[12][0-9])$'; RV='^Qbert\+SAVER:(4[0-4]|5[0-4])$'
  grep -E "$A4" $Q > $Q.a4; grep -E '^Krull\+SAVER:' $Q > $Q.k; grep -E "$MI" $Q > $Q.mi; grep -E "$Q0" $Q > $Q.q0; grep -E "$RV" $Q > $Q.rv
  grep -vE "$A4|$MI|$Q0|$RV|^Krull\+SAVER:" $Q > $Q.rest
  { cat $Q.a4; awk 'NR==FNR{m[++n]=$0; next} {print; if (FNR%3==0 && j<n) print m[++j]} END{while (j<n) print m[++j]}' $Q.mi $Q.k; cat $Q.q0 $Q.rv $Q.rest; } > $Q.new
  [ "$(sort $Q)" = "$(sort $Q.new)" ] || { echo "label set changed: stop"; \rm -f $Q.new $Q.a4 $Q.k $Q.mi $Q.q0 $Q.rv $Q.rest; exit 1; }
  mv -f $Q.new $Q; \rm -f $Q.a4 $Q.k $Q.mi $Q.q0 $Q.rv $Q.rest
  echo "$(date -Is) A4.12 filed (commit $c): queue = A4 Qbert | Krull ($(grep -c '^Krull' $Q)) with More imagination 80-84 interleaved | Qbert 0-29 | rivals | rest; $(wc -l < $Q) queued" >> docs/RUNS.md
  cat -n $Q | sed -n 1,40p | tr '\n' ' ' | sed 's/Qbert+SAVER://g; s/Krull+SAVER:/K/g'
) 9>$P/docs/queue.lock
