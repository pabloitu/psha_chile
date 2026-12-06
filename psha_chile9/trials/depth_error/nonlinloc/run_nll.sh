#!/bin/bash
# Trial, not used: one NLLoc pass over every window, split in chunks of 3000 events, 8 processes.
# usage: run_nll.sh <pass name> <variant: default|pick|ls2022> [delays: yes|no]
set -e
H=$(cd "$(dirname "$0")" && pwd)
P=$1; V=$2; D=${3:-no}
PY=/data/miniforge3/envs/psha9/bin/python
B=$H/nll_src/src/bin
O=$H/nll/pass_$P
mkdir -p $O
: > $O/jobs.txt
for w in 18_26 22_30 26_34 30_38 34_42 38_46; do
  mkdir -p $O/$w/chunks $O/$w/loc
  awk -v d=$O/$w/chunks 'BEGIN{RS="";ORS="\n\n"} {f=sprintf("%s/c%03d.obs", d, int((NR-1)/3000)); print > f}' $H/nll/$w/picks.obs
  for c in $O/$w/chunks/c*.obs; do
    n=$(basename $c .obs)
    $PY $H/nlloc_in.py $w $c $O/$w/loc/$n $V $O/$w/$n.in
    [ "$D" = yes ] && grep "^LOCDELAY" $H/nll/delays_$w.txt >> $O/$w/$n.in
    echo "$O/$w/$n.in" >> $O/jobs.txt
  done
done
cat $O/jobs.txt | OMP_NUM_THREADS=1 xargs -P 8 -I{} sh -c "$B/NLLoc {} > {}.log 2>&1 || echo fail {}"
find $O -name "*.grid0.loc.hdr" ! -name "*.sum.*" -delete
echo done $(date)
