#!/bin/bash
# A4.9 (27 Nov): commit the frozen decision tree and its PLAN_AGENT pointer before any blinded score is read.
#SBATCH -J a49_commit
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=1G
#SBATCH -t 0-00:05:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/a49_commit_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1
F="docs/plan_20261127/DECISION_TREE.md saver_atari/PLAN_AGENT.md job_a49_commit.sh"
git log --oneline -1 --grep "A4.9 amendment" | grep -q . || git add $F && git commit -q -m "A4.9 amendment (filed 2026-11-27T01:00+04:00): decision tree frozen before the December read

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || { echo "commit failed"; exit 1; }
c=$(git rev-parse --short HEAD); echo "commit $c"; sha256sum docs/plan_20261127/DECISION_TREE.md saver_atari/PLAN_AGENT.md
echo "$(date -Is) A4.9 filed: decision tree docs/plan_20261127/DECISION_TREE.md frozen before the A4.7.4 read (outcomes O1-O5, checks E1-E4); commit $c; sha256 $(sha256sum docs/plan_20261127/DECISION_TREE.md | cut -c1-16)" >> docs/RUNS.md
