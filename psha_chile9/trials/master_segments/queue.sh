#!/usr/bin/env bash
# HAZ queue: the jobs one after another, each once no other OpenQuake job is executing; stops at a failed job; a job
# whose sites are beyond the integration distance of every source is zero hazard ("none" in calc.txt), not a failure
cd "$(dirname "$0")"
for j in "$@"; do
    while oq engine --lhc 2>/dev/null | grep -q executing; do sleep 60; done
    echo "== $j $(date '+%F %T')"; t0=$(date +%s)
    (cd jobs/$j && oq engine --run job.ini > oq.log 2>&1)
    id=$(grep -oE "#[0-9]+ " jobs/$j/oq.log | tail -1 | tr -d "# ")
    if grep -q "far from all seismic sources" jobs/$j/oq.log; then
        echo "none $(( $(date +%s) - t0 ))" > jobs/$j/calc.txt
        echo "   no source within the integration distance: zero hazard"; continue
    fi
    if [ -z "$id" ] || grep -q "Traceback\|\[ERROR\]\|CRITICAL" jobs/$j/oq.log; then
        echo "   FAILED, see jobs/$j/oq.log"; echo "queue stopped $(date '+%F %T')"; exit 1
    fi
    echo "$id $(( $(date +%s) - t0 ))" > jobs/$j/calc.txt
    echo "   calc $id, $(( $(date +%s) - t0 )) s"
done
echo "queue done $(date '+%F %T')"
