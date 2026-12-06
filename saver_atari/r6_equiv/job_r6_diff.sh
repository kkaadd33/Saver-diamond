#!/bin/bash
# R6 (PUBLICATION_AUDIT.md): copy the official tree code/ (commit 5bcd159) and the arm trees into saver_atari/r6_equiv/trees/
# (read-only on the sources), record commits and hashes, and write file-by-file diffs. No python, no GPU.
#SBATCH -J r6_diff
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 1
#SBATCH --mem=2G
#SBATCH -t 0-00:15:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/r6_diff_%j.out
set -euo pipefail
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; D=${R6_DIR:-$P/saver_atari/r6_equiv}
S2=$(readlink -f $P/code_saver2.ok_dgmask)
echo "== $(date -Is) job=${SLURM_JOB_ID:-none} host=$(hostname) out=$D"
for a in averaged dgmask rndmask; do echo "code_saver2.ok_$a -> $(readlink -f $P/code_saver2.ok_$a)"; done
echo "code/ HEAD: $(git -C $P/code rev-parse HEAD)"
echo "code/ tracked changes vs HEAD (empty = none):"; git -C $P/code --no-optional-locks status --porcelain --untracked-files=no
echo "project HEAD: $(git -C $P rev-parse HEAD)"
echo "code_saver/ and code_saver2_changes/ uncommitted changes vs project HEAD (empty = none):"
git -C $P --no-optional-locks status --porcelain -- code_saver/src code_saver/config code_saver2_changes
echo "code_saver2_changes last commit: $(git -C $P log -1 --format='%h %cI' -- code_saver2_changes)"
echo "code_saver last commit: $(git -C $P log -1 --format='%h %cI' -- code_saver/src code_saver/config)"
mkdir -p $D/trees
rsync -a --delete --exclude=.git --exclude=__pycache__ --exclude='tmp*wandb-*' $P/code/ $D/trees/official/
rsync -a --delete --exclude=__pycache__ --exclude='tmp*wandb-*' $S2/ $D/trees/saver2/
rsync -a --delete --exclude=__pycache__ --exclude='tmp*wandb-*' $P/code_saver/ $D/trees/saver1/
S0=$P/code_saver2.20261106230022   # Qbert Averaged 30-38, 130-134 started on this older build (docs/manifests)
rsync -a --delete --exclude=__pycache__ --exclude='tmp*wandb-*' $S0/ $D/trees/saver2_1106/
echo "saver2 copy vs docs/code_saver2_sha256.txt (the hash file of the last build):"
(cd $D/trees/saver2/src && find . -name "*.py" | sort | xargs sha256sum) > $D/saver2_sha256.txt
if cmp -s $D/saver2_sha256.txt $P/docs/code_saver2_sha256.txt; then echo "HASH OK"; else echo "HASH DIFF"; diff $D/saver2_sha256.txt $P/docs/code_saver2_sha256.txt || true; fi
echo "saver2 changes not from code_saver2_changes/ (empty = tree = code_saver + changes):"
for f in $(cd $P/code_saver2_changes && find src tests -name "*.py"); do cmp -s $P/code_saver2_changes/$f $D/trees/saver2/$f || echo "differs: $f"; done
for t in official saver2 saver2_1106 saver1; do echo "tree $t: $(cd $D/trees/$t && find src config -type f | sort | xargs sha256sum | sha256sum | cut -c1-16)  src hash as in docs/manifests: $(cd $D/trees/$t/src && find . -name "*.py" | sort | xargs sha256sum | sha256sum | cut -c1-16)"; done
cd $D/trees
diff -ruN official saver2 > $D/diff_official_vs_saver2.txt || true
diff -ruN official saver1 > $D/diff_official_vs_saver1.txt || true
diff -ruN saver1 saver2 > $D/diff_saver1_vs_saver2.txt || true
diff -ruN official saver2_1106 > $D/diff_official_vs_saver2_1106.txt || true
diff -ruN saver2_1106 saver2 > $D/diff_saver2_1106_vs_saver2.txt || true
for f in official_vs_saver2 official_vs_saver1 saver1_vs_saver2 official_vs_saver2_1106 saver2_1106_vs_saver2; do echo "== diff_$f.txt: $(wc -l < $D/diff_$f.txt) lines; files:"; grep '^diff ' $D/diff_$f.txt | awk '{print $NF}' || true; done
echo "== $(date -Is) done"
