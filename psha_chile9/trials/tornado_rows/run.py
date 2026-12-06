"""Trial, not used by the pipeline. The prepared rows of rows.csv as OpenQuake jobs at the sites of the current HAZ run
(config/hazard.yaml `run`, haz-07), with its settings and its queue, measured as tables.tornado measures the run's own
rows: alone (family_pct) and in the total with the other two families' references (total_pct). mags, hg, csn_mags
against row_if_ref; seg_area, seg3rec against row_if_seg; from50 against row_is_reference. Jobs in
trials/tornado_rows/jobs/, datastores in calcs/<host>/.

Usage: python trials/tornado_rows/run.py <build|push|run|status|pull|table> [--host <host>]
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P
from psha9.hazard import remote as R

TD = Path(__file__).resolve().parent
IS = TD.parent / "inslab_coast" / "sources"
RUN = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
HAZ = J.CFG["run"]
ROWS = {"mags": ("interface", "ref"), "hg": ("interface", "ref"), "csn_mags": ("interface", "ref"),
        "seg_area": ("interface", "seg"), "seg3rec": ("interface", "seg"), "from50": ("inslab", "reference")}
NAMES = {f"row_{J.FAM[f]['short']}_{k}": (k, f, a) for k, (f, a) in ROWS.items()}


def paths(k, f):
    if f == "inslab":
        return [("cut50", [IS / "slab_cut50.xml", IS / "nest_cut50.xml"], 1.0)]
    return [(f"{k}__{m}", [TD / "sources" / f"{k}_{m}.xml"], 0.5) for m in ("strasser", "allenhayes")]


def build(js=None):
    out = {}
    for n, (k, f, a) in NAMES.items():
        job = dict(fam=f, kind="row", row=k, against=f"row_{J.FAM[f]['short']}_{a}", gmm=None,
                   mmin=J.CFG["tornado_mmin"][f], part=1.0, paths=paths(k, f))
        out[n] = J.build(n, job, TD / "jobs" / n)
    return out


# the HAZ runner on this folder
J.run_dir = lambda run=None, f=J.run_dir: f(run or RUN)
J.main = build
R.names = lambda js: js or list(NAMES)


def table():
    s = J.FAM
    ref = {f: P.load(f"row_{v['short']}_{J.reference(f)}", HAZ) for f, v in s.items()}
    rt = {f: K.rate(P.mean(r)) for f, r in ref.items()}
    out = []
    for n, (k, f, a) in NAMES.items():
        r, b = P.load(n, RUN), P.load(f"row_{s[f]['short']}_{a}", HAZ)
        assert r["names"] == b["names"] == ref[f]["names"]
        c, cb = P.mean(r), P.mean(b)
        oth = sum(rt[g] for g in s if g != f)
        for i, st in enumerate(r["names"]):
            for m, (imt, lv) in enumerate(r["imtls"].items()):
                for poe in J.CFG["poes"]:
                    x, x0 = P.iml(c[i, m], lv, poe), P.iml(cb[i, m], lv, poe)
                    y, y0 = (P.iml(1 - np.exp(-(K.rate(v[i, m]) + oth[i, m])), lv, poe) for v in (c, cb))
                    out.append(dict(family=f, row=k, against=f"row_{s[f]['short']}_{a}", site=st, imt=imt, poe=poe,
                                    row_g=x, base_g=x0, family_pct=100 * (x / x0 - 1), total_g=y, total_base_g=y0,
                                    total_pct=100 * (y / y0 - 1)))
    d = pd.DataFrame(out)
    d.to_csv(TD / "tornado_trial.csv", index=False, float_format="%.4g")
    q = d[(d.imt == "PGA") & (d.poe == J.CFG["poes"][0])]
    return q.pivot(index="site", columns="row", values="total_pct").reindex(r["names"])


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    cmd, js = sys.argv[1], sys.argv[2:]
    if js[:1] == ["--host"]:
        R.HOST, js = js[1], js[2:]
    x = {"build": build, "push": R.push, "run": R.run, "status": R.status, "pull": R.pull,
         "table": lambda _: table()}[cmd](js)
    if isinstance(x, pd.DataFrame):
        print(x.round(1).to_string())
