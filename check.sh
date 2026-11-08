#!/bin/bash
# Status of the DIAMOND reproduction runs (Boxing, Qbert): state, epoch, rate/ETA (from checkpoint times, last ~20 epochs), last progress, NaN, final score if done.
P=/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019
squeue -u $USER -o "%.10i %.15j %.8T %.10M %R" | grep -E "JOBID|dmd_"
for spec in box:boxing: qbert:qbert:q krull:krull:k crazyclimber:crazyclimber:c assault:assault:a qbertsaver:qbert_saver:qs; do
  IFS=: read -r job game tag <<< "$spec"
  for s in $(seq 0 99); do
    L=$(ls -t $P/logs/dmd_${job}_s${s}_*.out 2>/dev/null | head -1); R=$P/runs/${game}_seed$s; K=${tag}$s
    [ -z "$L" ] && continue
    echo "== $game seed $s  log=$(basename "$L")"
    E=$(grep -a -o "Epoch [0-9]* / [0-9]*" "$L" | tail -1 | awk '{print $2}'); echo "Epoch $E / 1000"
    [ -n "$E" ] && echo -e "$(date +%s)\t$(date -Is)\t$K\t$E" >> $P/docs/progress.tsv
    C=$(ls $R/checkpoints/agent_versions/agent_epoch_*.pt 2>/dev/null | tail -21 | sed -n '1p;$p'); [ $(echo "$C" | wc -l) = 2 ] && stat -c '%Y %n' $C | sed -E 's/agent_epoch_0*([0-9]+)\.pt/ \1/' | awk '{t[NR]=$1; e[NR]=$3} END{if(e[2]>e[1]){r=(e[2]-e[1])/((t[2]-t[1])/3600); printf "  rate %.1f epochs/h (last %d epochs), ETA %s\n", r, e[2]-e[1], strftime("%a %d %b %H:%M", t[2]+(1000-e[2])/r*3600)}}'
    tr '\r' '\n' < "$L" | grep -a -E "it/s|steps/s" | tail -1 | cut -c1-140
    grep -a -c -i -E "nan|Traceback|Error" "$L" | sed 's/^/nan|error lines: /'
    [ -f $R/.run_is_over ] && { echo "RUN OVER"; [ "$job" = qbertsaver ] || grep -a "final_return_mean" "$L" | tail -1; }   # A3: no scores for gate labels
  done
done
