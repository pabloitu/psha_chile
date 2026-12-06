"""Trial, not used by the pipeline. PGA 475 yr of the three families together at the 17 sites of cut.py, GMM sets fit and csn:
the tree now; with the interface tree pruned (trials/pruned_tree/pruned.py); and pruned with the in-slab cut at 50 km
(cut.py). In-slab from the reference path of cut.py in all three (within 2 % of the in-slab tree at the cities);
interface and crustal from haz-03 at the cities, from the haz-05 grid at its nearest point elsewhere. Against the
CSN's published total (Vs30 900, nearest point).

Writes trials/inslab_coast/total.csv and total.png.

Usage: python trials/inslab_coast/total.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
sys.path.insert(0, str(TD.parent / "pruned_tree"))
import cut as C
import pruned as PR

from psha9.common.plots import INK, SERIES, apply
from psha9.compare import csn as CS
from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P

POE = 0.002105


def curves(s):
    """PGA curves per site for GMM set s: interface now and pruned, crustal."""
    out = {}
    ri = P.load("tree_if", "haz-03")
    tw = dict(ri["info"]["paths"])
    cr = sum(r["info"]["part"] * PR.fam(r, s=s) for r in [P.load(n, "haz-03") for n in ("tree_cr_A_t15", "tree_cr_A_t15_u3")])
    i0, i1 = PR.fam(ri, s=s), PR.fam(ri, PR.pruned(tw), s)
    for n, _, _ in C.SITES:
        if n in ri["names"]:
            k = ri["names"].index(n)
            out[n] = (i0[k, 0], i1[k, 0], cr[k, 0], ri["imtls"]["PGA"])
    tw2 = {k: w for k, _, w in J.paths("interface")}
    for n, lo, la in C.SITES:
        if n in out:
            continue
        c = next(c for c in range(J.CFG["grid"]["chunks"])
                 if (((x := J.sites(chunk=c)).lon - lo) ** 2 + (x.lat - la) ** 2).min() < 2e-3)
        x = J.sites(chunk=c)
        k = int(np.argmin((x.lon - lo) ** 2 + (x.lat - la) ** 2))
        rf = P.family("interface", chunk=c)
        out[n] = (PR.fam(rf, s=s)[k, 0], PR.fam(rf, PR.pruned(tw2), s)[k, 0],
                  PR.fam(P.family("crustal", chunk=c), s=s)[k, 0], rf["imtls"]["PGA"])
    return out


def main():
    r = P.load("inslab", C.RUN)
    lv = r["imtls"]["PGA"]
    d, _ = CS.published()
    j, km = CS.nearest(d, [s[1] for s in C.SITES], [s[2] for s in C.SITES])
    rows = []
    for s in ("fit", "csn"):
        q = P.gset(r, s)
        src = np.array(q["src"])
        isl = {b: np.einsum("r,srml->sml", q["w"][src == b] / q["w"][src == b].sum(), q["curves"][:, src == b])
               for b in ("ref", "cut50")}
        cv = curves(s)
        for k, (n, _, _) in enumerate(C.SITES):
            i0, i1, cr, lvf = cv[n]
            assert np.allclose(lvf, lv)
            tot = lambda a, b: P.iml(1 - np.exp(-(K.rate(a) + K.rate(b) + K.rate(cr))), lv, POE)
            rows.append(dict(gmm=s, site=n, now=tot(i0, isl["ref"][k, 0]), pruned=tot(i1, isl["ref"][k, 0]),
                             pruned_cut50=tot(i1, isl["cut50"][k, 0]), csn=d["PGA-0.1"].to_numpy()[j[k]], csn_km=km[k]))
    t = pd.DataFrame(rows)
    t.to_csv(TD / "total.csv", index=False, float_format="%.3f")
    apply()
    fig, axs = plt.subplots(1, 2, figsize=(9, 5.2), layout="constrained", sharey=True, sharex=True)
    cs = ["now", "pruned", "pruned_cut50", "csn"]
    for ax, (s, g) in zip(axs, t.groupby("gmm", sort=False)):
        y = np.arange(len(g))
        ax.hlines(y, g[cs].min(axis=1), g[cs].max(axis=1), color="0.8", lw=0.8, zorder=0)
        for c, lab, col in (("now", "our tree now", SERIES[0]), ("pruned", "interface tree pruned", SERIES[1]),
                            ("pruned_cut50", "pruned, no in-slab above 50 km", SERIES[2]),
                            ("csn", "CSN published (their GMMs, Vs30 900)", INK)):
            ax.plot(g[c], y, "s" if c == "csn" else "o", ms=5, color=col, mfc="none" if c == "csn" else col, label=lab)
        ax.set_yticks(y, g.site)
        ax.set_ylim(len(g) - 0.5, -0.5)
        ax.set_title(f"ours with GMM set {s}", fontsize=9)
        ax.set_xlabel("PGA 475 yr (g), three families, Vs30 800")
    axs[1].legend(fontsize=7, loc="lower right")
    fig.savefig(TD / "total.png", dpi=200)
    return t


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(main().round(2).to_string(index=False))
