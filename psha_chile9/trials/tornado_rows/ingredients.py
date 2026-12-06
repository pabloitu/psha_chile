"""Trial, not used by the pipeline. What holds the coast's hazard up, on the decided model (haz-08; brief HAZ_03 task 4;
Pablo, 4 Dec: "keep extra clarity on what will be the ingredient combination that is kicking hazard so high"). PGA
475 yr of the three families together at the coastal sites (Vs30 800): the model (GMM set proposed), each candidate
ingredient alone, and the ingredients added one after another, against the CSN's published total (Vs30 900, nearest
point). The haz-07 version, on the if-06 tree with its segment half, is ingredients_haz07.py.

Ingredients, each a change of one family's mean curve:
- from50: the in-slab from 50 km down (D-IS-13), the rate ratio row_is_crop_from50 / row_is_reference on the tree;
- csn_mags: the CSN Mw on our matched events, row_if_csn_mags / row_if_ref of haz-07 (trial row on the if-06 margin,
  which if-07 matches within 1-2 % at Mw >= 8) on the interface tree;
- gmm_csn: the CSN's subduction models with their weights and our NGA-West2 crustal (set csn_nga, D-GMM-03), from the
  trees;
- gmm_csn_exact: the CSN's set exactly, crustal Arteta 2023 (flagged in the south, D-GMM-03), from the trees, alone.
The rows run from Mw 5.5 and the trees from 5.0; a ratio is taken on the models the row shares with the set it is
applied to, at equal weights, or on all the row's models when it shares none (from50 under the CSN's in-slab set).

Writes trials/tornado_rows/ingredients_<run>.csv, ingredients_<run>.png.

Usage: python trials/tornado_rows/ingredients.py
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.common.plots import INK, SERIES, apply
from psha9.compare import csn as CS
from psha9.gmm import sets as G
from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P

TD = Path(__file__).resolve().parent
TRIAL = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
HAZ = J.CFG["run"]
MODEL = G.CFG["model"]
POE = 0.002105
SITES = ["Arica", "Iquique", "Mejillones", "Antofagasta", "Chañaral", "Copiapó", "Huasco coast", "La Serena",
         "Fray Jorge coast", "Fray Jorge 24 km E", "Ovalle", "Los Vilos", "Valparaíso", "Santiago centro", "Talca",
         "Concepción", "Valdivia"]
STEPS = ["from50", "csn_mags", "gmm_csn"]
LAB = {"model": f"model (GMM set {MODEL})", "from50": "in-slab from 50 km", "csn_mags": "CSN magnitudes",
       "gmm_csn": "CSN subduction GMMs, NGA-West2 crustal", "gmm_csn_exact": "CSN GMM set exact (Arteta crustal)"}
SET = {"gmm_csn": "csn_nga", "gmm_csn_exact": "csn_exact"}
RATIO = {"from50": ("inslab", "row_is_crop_from50", HAZ, "row_is_reference", HAZ),
         "csn_mags": ("interface", "row_if_csn_mags", TRIAL, "row_if_ref", "haz-07")}


def sub(r, s):
    """Realizations of the models of set s that job r ran, at equal weights; every model of the job when it ran none
    of the set's (the from50 row, run with proposed, under the CSN's in-slab set)."""
    trt = r["info"]["trt"]
    f = next(k for k, v in G.TRT.items() if v == trt)
    txt = {k: "".join(g.split()) for k, g in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt])}
    want = {"".join(G.gsim(m).split()) for m in G.members(s, f)}
    return P.pick(r, [k for k, v in txt.items() if v in want] or list(txt))


def ratio(k, s):
    _, row, rr, base, rb = RATIO[k]
    a, b = (K.rate(P.mean(sub(P.load(n, run), s))) for n, run in ((row, rr), (base, rb)))
    return np.where(b > 0, a / np.where(b > 0, b, 1), 1.0)


def curves(s, on, tr):
    """Mean PoE of the three families for GMM set s with the ingredients in on."""
    rt = {f: K.rate(P.mean(P.gset(r, s))) for f, r in tr.items()}
    for k in on:
        if k in RATIO:
            rt[RATIO[k][0]] = rt[RATIO[k][0]] * ratio(k, s)
    out = {f: 1 - np.exp(-v) for f, v in rt.items()}
    return out | dict(total=1 - np.exp(-sum(rt.values())))


def main():
    tr = {f: P.family(f, HAZ) for f in J.FAM}
    names, lv = tr["interface"]["names"], tr["interface"]["imtls"]["PGA"]
    d, _ = CS.published()
    st = J.sites().set_index("name").loc[SITES]
    j, km = CS.nearest(d, st.lon.to_numpy(), st.lat.to_numpy())
    csn = dict(zip(SITES, d["PGA-0.1"].to_numpy()[j]))
    runs = {"model": ("alone", MODEL, [])}
    runs |= {k: ("alone", SET.get(k, MODEL), [k]) for k in STEPS + ["gmm_csn_exact"]}
    runs |= {"+".join(STEPS[:i + 1]): ("cumulative", SET["gmm_csn"] if "gmm_csn" in STEPS[:i + 1] else MODEL,
                                       STEPS[:i + 1]) for i in range(1, len(STEPS))}
    out = []
    for k, (kind, s, on) in runs.items():
        c = curves(s, on, tr)
        for n in SITES:
            i = names.index(n)
            out.append(dict(site=n, step=k, kind=kind, gmm=s, **{f: P.iml(c[f][i, 0], lv, POE) for f in c},
                            csn_published=csn[n]))
    x = pd.DataFrame(out)
    b = x[x.step == "model"].set_index("site").total
    x["pct"] = 100 * (x.total / x.site.map(b) - 1)
    x["over_csn"] = x.total / x.csn_published
    x.to_csv(TD / f"ingredients_{HAZ}.csv", index=False, float_format="%.4g")
    apply()
    fig, ax = plt.subplots(figsize=(8, 7), layout="constrained")
    y = np.arange(len(SITES))
    cum = ["model"] + ["+".join(STEPS[:i + 1]) for i in range(len(STEPS))]
    g = x.pivot(index="site", columns="step", values="total").loc[SITES]
    g["csn"] = pd.Series(csn)
    ax.hlines(y, g[cum + ["csn"]].min(axis=1), g[cum + ["csn"]].max(axis=1), color="0.85", lw=0.8, zorder=0)
    for j, (c, col) in enumerate(zip(cum, [INK] + SERIES[:3])):
        ax.plot(g[c], y + 0.09 * (j - 1.5), "o", ms=5, color=col, mfc=col if c == "model" else "white",
                label=LAB["model"] if c == "model" else "+ " + LAB[c.split("+")[-1]])
    ax.plot(g["gmm_csn_exact"], y, "x", ms=5, color=SERIES[3], label=LAB["gmm_csn_exact"] + ", alone")
    ax.plot(pd.Series(csn)[SITES], y, "s", ms=6, color=INK, mfc="none", label="CSN published (Vs30 900)")
    ax.set_yticks(y, SITES)
    ax.set_ylim(len(SITES) - 0.5, -0.5)
    ax.set_xlabel("PGA 475 yr (g), three families, Vs30 800")
    ax.set_title(f"{HAZ}: ingredients added one after another (trial)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="lower right")
    fig.savefig(TD / f"ingredients_{HAZ}.png", dpi=200)
    return x


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    x = main()
    print(x.pivot(index="site", columns="step", values="total").loc[SITES].round(2).to_string())
    print(x.pivot(index="site", columns="step", values="pct").loc[SITES].round(1).to_string())
