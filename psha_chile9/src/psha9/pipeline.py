"""The model in one chain, from data/raw/ to the hazard tables: every stage in order, each with its own config (an
overlay for the twins of the catalogue and STATS and for the other hazard runs), one log per step in the folder
`log` of config/pipeline.yaml, stopping at the first error. The hazard jobs go to the machines of config/hosts.yaml
(hazard.remote start, wait). Before a step starts, its line gives the time it took in the last chain or an estimate
(`minutes` of config/pipeline.yaml).

A real start needs no change in tracked files, no file in src/ or config/ outside git and a tag on HEAD;
`git describe --tags` goes into the run.yaml of every run (key `tag`). A step whose run exists stops: a run is never
edited.

The chain is in two parts (briefs FINAL_03, FINAL_04): a start ends after the step STOP, the hazard at the 25 sites
with the tornado, whatever --to says; the grid, the disaggregation and the grid without faults start with
--from haz_grid_start, after Pablo has read the tornado. The three share rs1 and rs28 (Pablo, 16 Dec: no rs80) and
a machine runs one job at a time, so they go one after another: the grid; when its jobs are in, the disaggregation
is sent (it takes its ground motions from the 25 sites, not from the grid) and the grid's tables and maps are made
here meanwhile; the grid without faults last (two queues on a machine would take turns job by job, hazard.remote,
and every result would come late).

Usage: python -m psha9.pipeline [--dry] [--no-tag] [--from <step>[:<n>]] [--to <step>]
(--no-tag: start without the git check; run.yaml then holds `git describe --tags --dirty`)
(--from <step>:<n>: from the n-th command of the step, after a stop inside it)
--dry runs nothing and prints the chain, both parts: per step its commands, the runs it writes, the runs its config
names (with the step that makes each) and every input path of the config, marked when it is not on disk.
"""
import datetime
import glob
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CHAIN = yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text())
LOG = ROOT / CHAIN["log"]
ALT = {"catalog": "PSHA9_CATALOG_ALT", "stats": "PSHA9_STATS_ALT", "hazard": "PSHA9_HAZARD_ALT"}
ROWS = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["crustal"]["tornado"]["cat"]
CAT = ["catalog.build", "catalog.classify", "catalog.figs runs/catalog/{run}",
       "catalog.class_figs runs/catalog/{classify[run]}"]
STATS = ["stats.run", "stats.extend", "stats.geodetic", "stats.uncertainty", "stats.planes"]
QUEUE = ["hazard.remote start", "hazard.remote wait"]
# step, config, overlay, the keys of the runs it writes, commands (python -m psha9.<command>; "!": a shell line)
STEPS = [
    ("data", "data", None, ["run"], ["data_processing.build"]),
    ("cat", "catalog", None, ["run", "classify.run"], CAT),
    ("data_figs", "data", None, [], ["data_processing.figs runs/data/{run}"]),
    ("cat_nll", "catalog", "catalog_nll", ["run", "classify.run"], CAT),
    ("cat_band20", "catalog", "catalog_band20", ["classify.run"], ["catalog.classify"]),
    ("cat_band125", "catalog", "catalog_band125", ["classify.run"], ["catalog.classify"]),
    ("stats", "stats", None, ["run"], STATS),
    ("stats_nll", "stats", "stats_nll", ["run"], STATS),
    ("stats_band20", "stats", "stats_band20", ["run"], STATS),
    ("stats_band125", "stats", "stats_band125", ["run"], STATS),
    ("stats_hg", "stats", "stats_hg", ["run"], STATS),
    ("interface", "interface", None, ["run"], ["interface.build", "interface.oqcheck"]),
    ("inslab", "inslab", None, ["run"], ["inslab.build", "inslab.figs", "inslab.oqcheck"]),
    ("crustal", "crustal", None, ["run"], [f"crustal.build --cat {r}" for r in ROWS] + [
        "crustal.build", "crustal.oqcheck", "crustal.figs", "!cd runs/crustal/{run}/oqcheck && oq engine --run job.ini",
        "!python -m pytest -q tests/test_crustal.py"]),
    ("gmm", "gmm", None, ["run"], ["gmm.run"]),
    ("haz_sites", "hazard", None, ["run"], QUEUE + ["hazard.tables", "hazard.figs", "hazard.curves", "hazard.verdicts"]),
    ("haz_grid_start", "hazard", "hazard_grid", ["run"], ["hazard.remote start"]),
    ("haz_grid", "hazard", "hazard_grid", [], ["hazard.remote wait"]),
    ("haz_disagg_start", "hazard", "hazard_disagg", ["run"], ["hazard.disagg targets", "hazard.remote start"]),
    ("haz_grid_tables", "hazard", "hazard_grid", [], ["hazard.grid table check maps"]),
    ("haz_disagg", "hazard", "hazard_disagg", [], ["hazard.remote wait", "hazard.disagg table figs"]),
    ("haz_nofaults_start", "hazard", "hazard_nofaults", ["run"], ["hazard.remote start"]),
    ("haz_nofaults", "hazard", "hazard_nofaults", [], ["hazard.remote wait"]),
]
STOP = "haz_sites"
ID = re.compile(r"^(?:runs/\w+/)?((?:data|cat|stats|if|is|cr|gmm|haz)-\d+)(?:/.*)?$")
PATH = re.compile(r"^(data/|\.\./|/)\S+$")


def config(cfg, alt=None):
    """A stage config with its overlay, merged as the stages do (dictionaries one level deep)."""
    c = yaml.safe_load((ROOT / "config" / f"{cfg}.yaml").read_text())
    for k, v in (yaml.safe_load((ROOT / "config" / f"{alt}.yaml").read_text()) if alt else {}).items():
        c[k] = {**c[k], **v} if isinstance(v, dict) and isinstance(c.get(k), dict) else v
    return c


def get(c, key):
    for k in key.split("."):
        c = c[k]
    return c


def leaves(c):
    """Every string of a config."""
    if isinstance(c, (dict, list)):
        return [x for v in (c.values() if isinstance(c, dict) else c) for x in leaves(v)]
    return [c] if isinstance(c, str) else []


def inputs(txt):
    """The input paths among the strings of a config, each with a mark when nothing on disk matches it."""
    return [f"{p}" + ("" if glob.glob(re.sub(r"\{.*?\}", "*", str(ROOT / p))) else "  MISSING")
            for p in dict.fromkeys(x for x in txt if PATH.match(x))]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def state():
    """`git describe --tags`, and why a real start is refused (empty: it is not)."""
    why = [w for w, bad in (("tracked files changed", git("status", "--porcelain", "--untracked-files=no")),
                            ("files in src/ or config/ that git does not hold", "??" in git("status", "--porcelain", "src", "config")),
                            ("HEAD has no tag", not git("describe", "--tags", "--exact-match"))) if bad]
    return git("describe", "--tags"), ", ".join(why)


def dry(steps):
    made = {get(config(c, a), k): s for s, c, a, keys, _ in STEPS for k in keys}
    old = set()
    print("every step: config/model.yaml; the check figures: config/fig.yaml (basemaps, outlines)")
    for p in inputs(leaves({k: v for k, v in config("fig").items() if k != "runs"})):
        print(f"     input   {p}")
    for i, (s, cfg, alt, keys, cmds) in enumerate(STEPS):
        if s not in steps:
            continue
        c = config(cfg, alt)
        own = [get(c, k) for k in keys]
        txt = leaves(c)
        reads = list(dict.fromkeys(m.group(1) for m in map(ID.match, txt) if m and m.group(1) not in own))
        old |= {r for r in reads if r not in made}
        print(f"\n{i + 1:2d} {s}: config/{cfg}.yaml" + (f" + config/{alt}.yaml" if alt else "")
              + f"  (about {CHAIN['minutes'][s]:g} min)")
        for r in own:
            print(f"     writes  runs/{cfg}/{r}"
                  + ("  EXISTS, the id is not free" if (ROOT / "runs" / cfg / r).exists() else ""))
        for r in reads:
            print(f"     reads   {r}  ({'step ' + made[r] if r in made else 'NOT MADE BY THE CHAIN'})")
        for p in inputs(txt):
            print(f"     input   {p}")
        for x in cmds:
            x = x.format(**c)
            print("     run     " + (x[1:] if x[0] == "!" else f"python -m psha9.{x}"))
        if s == STOP and i + 1 < len(STEPS):
            print(f"\n   STOP: a start ends here; the steps below start with --from {STEPS[i + 1][0]}")
    print("\nruns named by a config that the chain does not make:", sorted(old) or "none")


def run(i, s, cfg, alt, keys, cmds, tag, skip=0):
    c = config(cfg, alt)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), OMP_NUM_THREADS="1",
               PATH=f"{Path(sys.executable).parent}:{os.environ['PATH']}",
               **({ALT[cfg]: f"{alt}.yaml"} if alt else {}))
    t0 = time.time()
    print(f"{i + 1:2d} {s}: starts, about {CHAIN['minutes'][s]:g} min ({datetime.datetime.now():%F %T})", flush=True)
    with open(LOG / f"{i + 1:02d}_{s}.log", "a") as lg:
        for x in cmds[skip:]:
            x = x.format(**c)
            x = x[1:] if x[0] == "!" else f"python -m psha9.{x}"
            lg.write(f"== {x}  ({datetime.datetime.now():%F %T})\n")
            lg.flush()
            if subprocess.run(x, shell=True, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT).returncode:
                raise SystemExit(f"{s}: `{x}` failed, see {lg.name}")
    for k in keys:
        f = ROOT / "runs" / cfg / get(c, k) / "run.yaml"
        if "\ntag: " not in f.read_text():
            with open(f, "a") as o:
                o.write(f"tag: {tag}\n")
    print(f"{i + 1:2d} {s}: done in {(time.time() - t0) / 60:.1f} min ({datetime.datetime.now():%F %T})", flush=True)


def span(a):
    """First and last step of a call and the command to start from: --from and --to as given; a real start from STOP
    or before it ends at STOP at the latest."""
    names = [s[0] for s in STEPS]
    s0, _, n0 = (a[a.index("--from") + 1] if "--from" in a else names[0]).partition(":")
    i0, i1 = names.index(s0), names.index(a[a.index("--to") + 1]) if "--to" in a else len(names) - 1
    if "--dry" not in a and i0 <= names.index(STOP):
        i1 = min(i1, names.index(STOP))
    return i0, i1, int(n0 or 1) - 1


def main(a):
    names = [s[0] for s in STEPS]
    i0, i1, n0 = span(a)
    tag, why = state()
    print(f"git describe --tags: {tag or 'no tag'}" + (f"; a real start is refused: {why}" if why else ""))
    if "--dry" in a:
        return dry(names[i0:i1 + 1])
    if "--no-tag" in a:
        tag = git("describe", "--tags", "--dirty")
    elif why:
        raise SystemExit("commit and tag first")
    LOG.mkdir(parents=True, exist_ok=True)
    for i in range(i0, i1 + 1):
        run(i, *STEPS[i], tag, n0 if i == i0 else 0)
    if names[i1] == STOP and i1 + 1 < len(names):
        print(f"stopped after {STOP}: the rest starts with --from {names[i1 + 1]}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
