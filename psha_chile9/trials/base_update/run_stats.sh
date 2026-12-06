#!/bin/bash
# STATS_09 (6 Dec): the STATS chain on cat-27 (stats-13), then the twins on cat-29 (stats-14) and cat-30 (stats-15),
# one after the other (the twins read the completeness of stats-13). Trial folder, the runs go to runs/stats/.
export PATH=/data/miniforge3/envs/psha9/bin:$PATH OMP_NUM_THREADS=1
cd "$(dirname "$0")/../.."
for p in "stats-13:" "stats-14:stats_nll.yaml" "stats-15:stats_band20.yaml"; do
  id=${p%%:*}; alt=${p#*:}
  (
    date
    for st in run extend geodetic uncertainty planes; do
      echo "== stage $st $(date +%T)"
      PSHA9_STATS_ALT=$alt python -m psha9.stats.$st || exit 1
    done
    echo "== done $(date +%T)"
  ) > runs/stats/$id.log 2>&1 || { echo "$id failed"; exit 1; }
  echo "$id done $(date +%T)"
done
