"""Run the jobs of a HAZ run on one machine of config/hosts.yaml (D-HAZ-08), one OpenQuake job at a time: check,
push, run, status, pull, stop. A remote machine holds this repo's layout under its `dir`: push copies the job folders,
the source files they read and the local ground-motion models (src/psha9/gmm/), run starts the queue there under
nohup, pull copies the logs and the datastores of finished jobs into runs/hazard/<run>/calcs/<host>/ and writes calc
id, host and run time into each job's build.json.
The queue stops at the first failed job. Host `local` runs here and leaves the datastores in ~/oqdata. Ported from
psha_chile8 hazard/remote.sh and run_all.sh.

Usage: python -m psha9.hazard.remote <check|push|run|status|pull|stop> [--host <host>] [--run <run>] [job ...]
(host, run: default `host`, `run` of config/hazard.yaml; jobs: default every job of the run)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

from . import jobs as J

HOSTS = yaml.safe_load((J.ROOT / "config" / "hosts.yaml").read_text())
QUEUE = """#!/usr/bin/env bash
# HAZ queue: the jobs one after another, each once no other OpenQuake job is executing; stops at a failed job; a job
# whose sites are beyond the integration distance of every source is zero hazard ("none" in calc.txt), not a failure;
# a job with Contreras & Boroschek (2015) runs through psha9.gmm.oqrun from the repo's src (D-GMM-03); before each
# job it waits while other users load the machine with more than 8 cores (D-HAZ-08); no job starts after the time
# in the file stop_at (seconds since 1970), if there is one
cd "$(dirname "$0")"
R=$PWD; while [ ! -f "$R/config/openquake_remote.cfg" ] && [ "$R" != / ]; do R=$(dirname "$R"); done
busy() { ps -eo user:32,pcpu --no-headers | awk -v me="$USER" '$1!=me && $1!="root" {c+=$2} END {print int(c)}'; }
for j in "$@"; do
    while oq engine --lhc 2>/dev/null | grep -q executing; do sleep 60; done
    while [ "$(busy)" -gt 800 ]; do echo "   other users at $(busy) % cpu, waiting $(date '+%T')"; sleep 300; done
    if [ -f stop_at ] && [ "$(date +%s)" -ge "$(cat stop_at)" ]; then
        echo "deadline $(date '+%F %T'): $j and the rest not started"; exit 0
    fi
    echo "== $j $(date '+%F %T')"; t0=$(date +%s)
    if grep -q ContrerasBoroschek jobs/$j/gmm_lt.xml; then
        (cd jobs/$j && PYTHONPATH="$R/src" python -m psha9.gmm.oqrun job.ini > oq.log 2>&1)
    else
        (cd jobs/$j && oq engine --run job.ini > oq.log 2>&1)
    fi
    id=$(grep -oE "#[0-9]+ " jobs/$j/oq.log | tail -1 | tr -d "# ")
    if grep -q "far from all seismic sources" jobs/$j/oq.log; then
        echo "none $(( $(date +%s) - t0 ))" > jobs/$j/calc.txt
        echo "   no source within the integration distance: zero hazard"; continue
    fi
    if [ -z "$id" ] || grep -q "Traceback\\|\\[ERROR\\]\\|CRITICAL" jobs/$j/oq.log; then
        echo "   FAILED, see jobs/$j/oq.log"; echo "queue stopped $(date '+%F %T')"; exit 1
    fi
    echo "$id $(( $(date +%s) - t0 ))" > jobs/$j/calc.txt
    echo "   calc $id, $(( $(date +%s) - t0 )) s"
done
echo "queue done $(date '+%F %T')"
"""


HOST = J.CFG["host"]


def host():
    return HOST, HOSTS[HOST]


def sh(cmd, capture=False):
    """Run cmd on the host, in its environment, from its copy of the repo."""
    k, h = host()
    n = f"export OQ_NUM_CORES={h['cores']}; " if h.get("cores") else ""
    c = f"{n}{h['env']} >/dev/null 2>&1; cd {h['dir']} && {cmd}"
    a = ["ssh", h["ssh"], c] if h.get("ssh") else ["bash", "-c", c]
    r = subprocess.run(a, capture_output=capture, text=True)
    return r.stdout if capture else r.returncode


def rel():
    return J.run_dir().relative_to(J.ROOT)


def names(js):
    return js or list(J.specs())


def check():
    k, h = host()
    print(f"{k}:", flush=True)
    sh("hostname; which oq; nproc; echo OQ_NUM_CORES=$OQ_NUM_CORES; uptime; free -g | sed -n 2p; df -h . | tail -1; oq --version; "
       "echo 'jobs executing:'; oq engine --lhc 2>/dev/null | grep executing || echo '  none'")
    print("local oq:", subprocess.run(["oq", "--version"], capture_output=True, text=True).stdout.strip())


def push(js):
    k, h = host()
    info = J.main(js)
    rd = J.run_dir()
    (rd / "queue.sh").write_text(QUEUE)
    if not h.get("ssh"):
        return
    fs = [str((rd / "queue.sh").relative_to(J.ROOT)), "config/openquake_remote.cfg", "src/psha9/__init__.py"]
    fs += [str(f.relative_to(J.ROOT)) for f in sorted((J.ROOT / "src" / "psha9" / "gmm").glob("*.py"))]
    for n, i in info.items():
        fs += [str(rel() / "jobs" / n / f) for f in ("job.ini", "source_lt.xml", "gmm_lt.xml", "sites.csv",
                                                       "site_model.csv") if (rd / "jobs" / n / f).exists()]
        fs += i["files"]
    lst = rd / f"push_{k}.txt"
    lst.write_text("\n".join(sorted(set(fs))) + "\n")
    subprocess.run(["ssh", h["ssh"], f"mkdir -p {h['dir']}"], check=True)
    subprocess.run(["rsync", "-a", "--info=stats1", f"--files-from={lst}", f"{J.ROOT}/", f"{h['ssh']}:{h['dir']}/"],
                   check=True)
    print(f"pushed to {k}: {', '.join(info)}")


def run(js):
    k, _ = host()
    js = names(js)
    sh(f"cd {rel()}; nohup setsid bash queue.sh {' '.join(js)} >> queue_{k}.log 2>&1 < /dev/null & "
       "echo started on $(hostname)")
    print(f"log: {rel()}/queue_{k}.log on {k}; follow with: python -m psha9.hazard.remote status")


def status(js):
    k, _ = host()
    js = names(js)
    sh(f"cd {rel()} && tail -4 queue_{k}.log; for j in {' '.join(js)}; do [ -f jobs/$j/oq.log ] && "
       "echo \"$j: $(grep -E 'INFO|WARNING' jobs/$j/oq.log | tail -1 | cut -c1-120)\"; done; uptime")


def pull(js):
    k, h = host()
    rd = J.run_dir()
    for n in names(js):
        jd = rd / "jobs" / n
        t = sh(f"cat {rel()}/jobs/{n}/calc.txt 2>/dev/null || (grep -q 'far from all seismic sources' "
               f"{rel()}/jobs/{n}/oq.log 2>/dev/null && echo none 0)", capture=True).split()
        if not t:
            print(f"{n}: not finished")
            continue
        if t[0] == "none":
            lv = J.CFG["levels"]
            b = json.loads((jd / "build.json").read_text())
            b |= dict(host=k, run_time_s=int(t[1]), datastore=None, no_sources=True,
                      imtls={m: np.geomspace(lv["min"], lv["max"], lv["n"]).tolist() for m in J.CFG["imts"]})
            (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))
            print(f"{n}: no source within the integration distance on {k}, zero hazard")
            continue
        cid, sec = int(t[0]), int(t[1])
        if h.get("ssh"):
            (rd / "calcs" / k).mkdir(parents=True, exist_ok=True)
            subprocess.run(["rsync", "-a", f"{h['ssh']}:{h['dir']}/{rel()}/jobs/{n}/oq.log", str(jd / f"oq_{k}.log")])
            dst = rd / "calcs" / k / f"calc_{cid}.hdf5"
            if subprocess.run(["rsync", "-a", f"{h['ssh']}:{h['oqdata']}/calc_{cid}.hdf5", str(dst)]).returncode:
                print(f"{n}: datastore of calc {cid} not copied")
                continue
            ds = os.path.relpath(dst, jd)
        else:
            ds = str(Path(h["oqdata"]).expanduser() / f"calc_{cid}.hdf5")
        b = json.loads((jd / "build.json").read_text())
        b |= dict(calc_id=cid, host=k, run_time_s=sec, datastore=ds)
        (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))
        print(f"{n}: calc {cid} on {k}, {sec} s")


def stop(js):
    sh("pkill -f '[b]ash queue.sh'; for id in $(oq engine --lhc | grep executing | grep 'psha9 ' | cut -d'|' -f1); "
       "do oq abort $id; done")


if __name__ == "__main__":
    cmd, js = sys.argv[1], sys.argv[2:]
    while js[:1] == ["--host"] or js[:1] == ["--run"]:
        if js[0] == "--host":
            HOST = js[1]
        else:
            J.CFG["run"] = js[1]
        js = js[2:]
    {"check": lambda _: check(), "push": push, "run": run, "status": status, "pull": pull, "stop": stop}[cmd](js)
