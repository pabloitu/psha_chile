"""Trial, not used by the pipeline (Brief IF_08, Pablo 5 Dec). The hazard of the master segments with their own fits
(ownfits.py): the fit on the margin's completeness table and the fit on the automatic table of each unit, seismic ML
path, Strasser and Allen-Hayes 0.5 / 0.5, as a HAZ row job on this machine at the 25 sites of haz-07 (hazard.py, its
settings and its way of putting the trees together in rate space):
- now: the if-06 tree (full margin 0.5, seven segments 0.5);
- margin: the full-margin half alone;
- m255: the full-margin half and the master segments with the margin's b and rate per km2 (hazard.py);
- own_margin, own_auto: the full-margin half and the master segments with their own fits.

Usage: python trials/master_segments/hazard_own.py <build|run|pull|table>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
import hazard as H

K, P, PR = H.K, H.P, H.PR
OLD = H.NAME
H.VAR, H.NAME = ("own_margin", "own_auto"), "row_if_master_own"


def table():
    r = P.gset(P.load(H.NAME, H.RUN), "fit")
    r0 = P.gset(P.load(OLD, H.RUN), "fit")
    ms = {q: K.rate(H.mean(r, lambda s, q=q: s.startswith(q + "__"))) for q in H.VAR}
    ms["m255"] = K.rate(H.mean(r0, lambda s: s.startswith("m255__")))
    t0 = P.load("tree_if", H.HAZ)
    t = P.gset(t0, "fit")
    assert r["names"] == t["names"] == r0["names"]
    sei = K.rate(H.mean(t, lambda s: s.startswith("margin") and "_seis" in s))
    geo = K.rate(H.mean(t, lambda s: s.startswith("margin") and "_geo08" in s))
    ml = K.rate(H.mean(t, lambda s: s.startswith("margin") and "_ml_seis" in s))
    sg = K.rate(H.mean(t, lambda s: s.startswith("seg")))
    kab = np.where(ml > 0, sei / np.where(ml > 0, ml, 1.0), 1.0)
    oth = K.rate(PR.fam(P.load("tree_is", H.HAZ))) + sum(K.rate(x["info"]["part"] * PR.fam(x)) for x in
                                                           [P.load(n, H.HAZ) for n in ("tree_cr_A_t15", "tree_cr_A_t15_u3")])
    half = 0.5 * sei + 0.5 * geo
    trees = {"now": 0.5 * half + 0.5 * sg, "margin": half} | {q: 0.5 * half + 0.5 * v * kab for q, v in ms.items()}
    paths = {"margin_seis_ml": ml, "seg7_tree_half": sg} | {q + "_ml": v for q, v in ms.items()}
    rows = []
    for mi, (imt, lv) in enumerate(t0["imtls"].items()):
        for rp, poe in H.POES.items():
            for i, n in enumerate(r["names"]):
                o = dict(site=n, imt=imt, rp=rp)
                for k, v in trees.items():
                    o[f"if_{k}"] = P.iml(1 - np.exp(-v[i, mi]), lv, poe)
                    o[f"tot_{k}"] = P.iml(1 - np.exp(-(v + oth)[i, mi]), lv, poe)
                for k, v in paths.items():
                    o[f"path_{k}"] = P.iml(1 - np.exp(-v[i, mi]), lv, poe)
                rows.append(o)
    d = pd.DataFrame(rows)
    for q in ms:
        d[f"{q}_vs_margin_pct"] = 100 * (d[f"path_{q}_ml"] / d.path_margin_seis_ml - 1)
    for k in (*ms, "margin"):
        d[f"if_{k}_pct"] = 100 * (d[f"if_{k}"] / d.if_now - 1)
        d[f"tot_{k}_pct"] = 100 * (d[f"tot_{k}"] / d.tot_now - 1)
    d.to_csv(TD / "hazard_own.csv", index=False, float_format="%.4g")
    return d[(d.imt == "PGA") & (d.rp == 475)]


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    x = {"build": H.build, "run": H.run, "pull": H.pull, "table": table}[sys.argv[1]]()
    if isinstance(x, pd.DataFrame):
        print(x.set_index("site")[["tot_now", "tot_margin", "tot_m255", "tot_own_margin", "tot_own_auto", "if_now", "if_margin", "if_m255", "if_own_margin",
                                   "if_own_auto", "path_margin_seis_ml", "path_m255_ml", "path_own_margin_ml", "path_own_auto_ml"]].round(3).to_string())
