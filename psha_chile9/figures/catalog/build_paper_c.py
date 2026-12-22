"""Paper C (the catalogue paper): redraw every figure of FIGS from the runs of config/fig.yaml, copy each to
papers/catalogue/figures/ under its paper file name, and write figures/PROVENANCE.md and notes/caption_numbers.md
there. Run from anywhere in conda psha9:

    python figures/catalog/build_paper_c.py            # every figure
    python figures/catalog/build_paper_c.py 3 7        # only these figures (numbers of FIGS)
    python figures/catalog/build_paper_c.py --copy     # copy the outputs already drawn, no redraw

A script that draws several figures runs once. Every line a script prints that is not a written file goes to
caption_numbers.md under its figure (the scripts name the run id in every such line)."""
import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PAPER = ROOT.parent / "papers" / "catalogue"
CFG = yaml.safe_load((ROOT / "config" / "fig.yaml").read_text())
OUT = ROOT / CFG["out"]

# number, paper file, script, output under figures/out, runs read (keys of fig.yaml)
FIGS = [("1", "sources_maps.png", "catalog/sources_maps.py", "catalog/sources_maps.png", ["build"]),
        ("2", "sources_time.png", "catalog/sources_time.py", "catalog/sources_time.png", ["build"]),
        ("3", "cat_rules.png", "catalog/rules.py", "catalog/catalog_rules.png", ["build"]),
        ("4", "mw_relations.png", "catalog/mw_relations.py", "catalog/mw_relations.png", ["build"]),
        ("S4", "mw_relations_all.png", "catalog/mw_relations.py", "catalog/mw_relations_all.png", ["build"]),
        ("5a", "cat_margin_cartoon.png", "catalog/margin_cartoon.py", "catalog/margin_cartoon.png", ["classes"]),
        ("5b", "cat_depth_sketch.png", "catalog/depth_weight.py", "catalog/depth_weight.png", ["classes"]),
        ("6", "class_band.png", "catalog/class_band.py", "catalog/class_band.png", ["classes"]),
        ("7", "class_map.png", "catalog/class_map.py", "catalog/class_map.png", ["classes"]),
        ("8", "section_20.30S.png", "catalog/class_sections.py", "catalog/figs/sections/section_20.30S.png", ["classes"]),
        ("8", "section_30.30S.png", "catalog/class_sections.py", "catalog/figs/sections/section_30.30S.png", ["classes"]),
        ("8", "section_35.00S.png", "catalog/class_sections.py", "catalog/figs/sections/section_35.00S.png", ["classes"]),
        ("9a", "class_shares.png", "catalog/class_shares.py", "catalog/class_shares.png", ["classes"]),
        ("9b", "class_sensitivity.png", "catalog/class_sensitivity.py", "catalog/class_sensitivity.png", ["build", "classes"]),
        ("S1", "mc_time.png", "stats/mc_time.py", "stats/mc_time.png", ["stats", "data"]),
        ("S2", "large_cumulative.png", "stats/large_events.py", "stats/large_cumulative.png", ["stats", "data"]),
        ("S2", "mag_time_tables.png", "stats/large_events.py", "stats/mag_time_tables.png", ["stats", "data"])]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def tag(k):
    """Run id and the tag line of its run.yaml."""
    r = ROOT / CFG["runs"][k]
    t = yaml.safe_load((r / "run.yaml").read_text()).get("tag", "")
    return f"{r.name} ({t})" if t else r.name


def draw(script):
    """Run one figure script from the repository root; returns the lines it printed that are not written files."""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "OMP_NUM_THREADS": "1"}
    p = subprocess.run([sys.executable, str(ROOT / "figures" / script)], cwd=ROOT, env=env, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"{script} failed:\n{p.stderr[-3000:]}")
    return [l for l in p.stdout.splitlines() if l.strip() and not l.startswith(("figures/out", str(ROOT)))]


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    copy_only = "--copy" in sys.argv
    figs = [f for f in FIGS if not want or f[0] in want]
    (PAPER / "figures").mkdir(exist_ok=True)
    (PAPER / "notes").mkdir(exist_ok=True)
    nums = {}
    for n, _, script, _, _ in figs:
        if copy_only or script in nums:
            continue
        print(f"{n}: {script}", flush=True)
        nums[script] = draw(script)
    commit = git("rev-parse", "--short", "HEAD")
    dirty = git("status", "--porcelain", "--", "src", "config", "figures/catalog", "figures/stats", "figures/style.py")
    sha = commit + (" dirty" if dirty else "")
    prov = PAPER / "figures" / "PROVENANCE.md"
    old = {}
    if prov.exists():
        for l in prov.read_text().splitlines():
            if l.startswith("| `"):
                old[l.split("`")[1]] = l
    today = datetime.date.today().isoformat()
    for n, name, script, out, runs in figs:
        shutil.copy(OUT / out, PAPER / "figures" / name)
        old[name] = f"| `{name}` | {n} | `psha_chile9/figures/{script}` | {sha} | {', '.join(tag(k) for k in runs)} | {today} |"
    order = {name: i for i, (_, name, *_) in enumerate(FIGS)}
    rows = sorted(old.values(), key=lambda l: order.get(l.split("`")[1], 99))
    prov.write_text("# Provenance of the figures of paper C\n\nWritten by `psha_chile9/figures/catalog/build_paper_c.py`; do not "
                    "edit by hand. Runs from `psha_chile9/config/fig.yaml`.\n\n| file | figure | script | psha_chile9 commit | runs "
                    "| drawn |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    if nums:
        cap = PAPER / "notes" / "caption_numbers.md"
        sec = {}
        if cap.exists():
            k = None
            for l in cap.read_text().splitlines():
                if l.startswith("## "):
                    k = l[3:].split(" (")[0]
                    sec[k] = [l]
                elif k:
                    sec[k].append(l)
        for script, lines in nums.items():
            fn = ", ".join(sorted({n for n, _, s, _, _ in FIGS if s == script}))
            sec[script] = [f"## {script} (figure {fn}; {today}, psha_chile9 {sha})", "", "```", *lines, "```", ""]
        keys = sorted(sec, key=lambda s: min([i for i, f in enumerate(FIGS) if f[2] == s] or [99]))
        cap.write_text("# Numbers for the captions of paper C\n\nPrinted by the figure scripts, collected by "
                       "`psha_chile9/figures/catalog/build_paper_c.py`; do not edit by hand.\n\n"
                       + "\n".join(l for k in keys for l in sec[k]) + "\n")
    print(f"{len(figs)} figures copied to {PAPER / 'figures'}; psha_chile9 {sha}")
