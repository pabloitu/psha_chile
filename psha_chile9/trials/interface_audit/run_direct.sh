#!/usr/bin/env bash
# One HAZ job outside the engine's queue: the engine lists a stale "executing" job of another trial (calc 744, no
# process) and makes every `oq engine --run` wait for it; openquake_trial.cfg lifts the wait. Same bookkeeping as queue.sh.
cd "$(dirname "$0")"
j=$1
echo "== $j $(date '+%F %T') (no wait: a stale job in the engine list)"; t0=$(date +%s)
(cd jobs/$j && OQ_CONFIG_FILE="$(cd ../.. && pwd)/openquake_trial.cfg" oq engine --run job.ini > oq.log 2>&1)
id=$(grep -oE "#[0-9]+ " jobs/$j/oq.log | tail -1 | tr -d "# ")
if [ -z "$id" ] || grep -q "Traceback\|\[ERROR\]\|CRITICAL" jobs/$j/oq.log; then
    echo "   FAILED, see jobs/$j/oq.log"; exit 1
fi
echo "$id $(( $(date +%s) - t0 ))" > jobs/$j/calc.txt
echo "   calc $id, $(( $(date +%s) - t0 )) s"
echo "queue done $(date '+%F %T')"
