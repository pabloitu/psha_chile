"""Trial, not used by the pipeline. Our interface by branch (full margin or segments, seismic or moment-constrained)
against the CSN interface as distributed, both with the fit GMMs, PGA 475 yr. Ours from haz-03 (21 sites) and haz-05
(grid points); theirs from runs/compare/csn-01 (summary_pga.csv, grid.csv). Each branch is our tree with that
geometry and rate model only, the other levels at their weights.

Writes trials/interface_drivers/sites.csv

Usage: python trials/interface_drivers/drivers.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.hazard import jobs as J
from psha9.hazard import post as P

OUT = Path(__file__).parent
CMP = J.ROOT / "runs" / "compare" / "csn-01" / "tables"
POE = J.CFG["poes"][0]
GRID = {"Fray Jorge coast": (-71.74, -30.63), "28.88 S coast": (-71.54, -28.88)}
BR = {"margin, seismic": ("margin", "seis"), "margin, moment": ("margin", "geo08"),
      "segments, seismic": ("seg", "seis"), "segments, moment": ("seg", "geo08")}


def branches(r, i):
    """Interface PGA at POE for the tree and each branch of BR at site index i."""
    lv = r["imtls"]["PGA"]
    src = r["src"]
    out = {"ours tree": P.iml(P.mean(r)[i, 0], lv, POE)}
    for k, (g, m) in BR.items():
        w = r["w"] * np.array([s.startswith(g + "_") and f"_{m}_" in s for s in src])
        out[k] = P.iml(np.einsum("r,rl->l", w / w.sum(), r["curves"][i, :, 0]), lv, POE)
    return out


def main():
    rows = []
    r = P.gset(P.load("tree_if", "haz-03"), "fit")
    th = pd.read_csv(CMP / "summary_pga.csv").set_index("site")
    for i, s in enumerate(r["names"]):
        rows.append({"site": s, "theirs": th.loc[s, "if_theirs_fit_475"], **branches(r, i)})
    g = pd.read_csv(CMP / "grid.csv")
    for s, (lo, la) in GRID.items():
        c = next(c for c in range(J.CFG["grid"]["chunks"])
                 if (((x := J.sites(chunk=c)).lon - lo) ** 2 + (x.lat - la) ** 2).min() < 1e-3)
        x = J.sites(chunk=c)
        i = int(np.argmin((x.lon - lo) ** 2 + (x.lat - la) ** 2))
        k = int(np.argmin((g.lon - lo) ** 2 + (g.lat - la) ** 2))
        rows.append({"site": s, "theirs": g.theirs_fit_interface_475[k],
                     **branches(P.gset(P.family("interface", chunk=c), "fit"), i)})
    d = pd.DataFrame(rows)
    d.round(4).to_csv(OUT / "sites.csv", index=False)
    return d


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    d = main()
    q = d.set_index("site")
    print(q.round(2).to_string())
    print((q.drop(columns="theirs").div(q.theirs, axis=0)).round(2).to_string())
