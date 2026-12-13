#!/bin/bash
#SBATCH -J deck
#SBATCH -p cscc-cpu-p
#SBATCH -A cscc-users
#SBATCH -c 2
#SBATCH --mem=4G
#SBATCH -t 0-00:10:00
#SBATCH -o /nfs-stor/zhiqiang.shen/khaled_work/joblogs/deck_%j.out
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019; cd $P || exit 1
PY=/nfs-stor/zhiqiang.shen/khaled_backup/data/envs/diamond_eval/bin/python; LIB=/nfs-stor/zhiqiang.shen/khaled_work/tools/pylib_pptx
export PYTHONPATH=$LIB
$PY -c "import pptx" 2>/dev/null || $PY -m pip install -q --target $LIB python-pptx 2>&1 | tail -n 3
$PY -c "import pptx" 2>/dev/null || /home/zhiqiang.shen/.local/bin/uv pip install -q --python $PY --target $LIB python-pptx 2>&1 | tail -n 3
$PY docs/slides_20261211/make_deck_v3.py
