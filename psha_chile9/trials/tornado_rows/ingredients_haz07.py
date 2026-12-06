"""Trial, not used by the pipeline. What holds the coast's hazard up (Pablo, 4 Dec: "keep extra clarity on what will be
the ingredient combination that is kicking hazard so high"). PGA 475 yr of the three families together at the coastal
sites of the HAZ run (haz-07, Vs30 800): the model (GMM set fit), each candidate ingredient alone, and the ingredients
added one after another, against the CSN's published total (Vs30 900, nearest point).

Ingredients, each a change of one family's mean curve:
- from50: in-slab without hypocentres above 50 km, the rate ratio row_is_from50 / row_is_reference on the in-slab tree;
- seg3rec: seg3 at its own Mw >= 7 record, row_if_seg3rec / row_if_seg on the segment half of the interface tree;
- csn_mags: the CSN Mw on our matched events, row_if_csn_mags / row_if_ref on the margin half;
- no_montalva_is: in-slab without Montalva 2017, the other three models of the set fit, from the tree;
- gmm_csn: the CSN GMM set in the three families, from the trees.
The rows run from Mw 5.5 and the trees from 5.0; a ratio is taken on the models the row shares with the set it is
applied to (the CSN set: Montalva 2017, Youngs 1997, Zhao 2016 of the fit rows; Idini 2017 not in them).

Writes trials/tornado_rows/ingredients.csv, ingredients.png.

Kept as the record of haz-07 (config run haz-07 and the if-06 interface tree with its segment half); haz-08 on:
ingredients.py.

Usage: python trials/tornado_rows/ingredients_haz07.py (with config/hazard.yaml run: haz-07)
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
RUN = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
HAZ = J.CFG["run"]
POE = 0.002105
SITES = ["Arica", "Iquique", "Mejillones", "Antofagasta", "Chañaral", "Copiapó", "Huasco coast", "La Serena",
         "Fray Jorge coast", "Fray Jorge 24 km E", "Ovalle", "Los Vilos", "Valparaíso", "Santiago centro", "Talca",
         "Concepción", "Valdivia"]
STEPS = ["from50", "seg3rec", "csn_mags", "gmm_csn"]
LAB = {"model": "model (GMM set fit)", "from50": "in-slab from 50 km", "seg3rec": "seg3 at its record",
       "csn_mags": "CSN magnitudes (margin)", "no_montalva_is": "in-slab without Montalva 2017",
       "gmm_csn": "CSN GMM set"}


def sub(r, s, drop=()):
    """Realizations of the models of set s that job r ran, less the models in drop."""
    trt = r["info"]["trt"]
    f = next(k for k, v in G.TRT.items() if v == trt)
    txt = {k: "".join(g.split()) for k, g in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt])}
    want = {"".join(G.gsim(m).split()) for m in G.members(s, f)} - {"".join(G.gsim(m).split()) for m in drop}
    return P.pick(r, [k for k, v in txt.items() if v in want])


def half(r, h):
    i = np.array([x.startswith(h) for x in r["src"]])
    return np.einsum("r,srml->sml", r["w"][i] / r["w"][i].sum(), r["curves"][:, i]), r["w"][i].sum()


def ratio(row, base, s):
    a, b = (K.rate(P.mean(sub(P.load(n, run), s))) for n, run in ((row, RUN), (base, HAZ)))
    return np.where(b > 0, a / np.where(b > 0, b, 1), 1.0)


def curves(s, on, tr):
    """Mean PoE of the three families for GMM set s with the ingredients in on."""
    ri, rs = sub(tr["interface"], s), sub(tr["inslab"], s, ["MontalvaEtAl2017SSlab"] if "no_montalva_is" in on else ())
    cr = P.mean(sub(tr["crustal"], s))
    (pm, wm), (ps, ws) = half(ri, "margin"), half(ri, "seg")
    rm, rsg, ris = K.rate(pm), K.rate(ps), K.rate(P.mean(rs))
    if "csn_mags" in on:
        rm = rm * ratio("row_if_csn_mags", "row_if_ref", s)
    if "seg3rec" in on:
        rsg = rsg * ratio("row_if_seg3rec", "row_if_seg", s)
    if "from50" in on:
        ris = ris * ratio("row_is_from50", "row_is_reference", s)
    pi = wm * (1 - np.exp(-rm)) + ws * (1 - np.exp(-rsg))
    return dict(total=1 - np.exp(-(K.rate(pi) + ris + K.rate(cr))), interface=pi, inslab=1 - np.exp(-ris),
                crustal=cr)


def main():
    tr = {f: P.family(f, HAZ) for f in J.FAM}
    names, lv = tr["interface"]["names"], tr["interface"]["imtls"]["PGA"]
    d, _ = CS.published()
    st = J.sites().set_index("name").loc[SITES]
    j, km = CS.nearest(d, st.lon.to_numpy(), st.lat.to_numpy())
    csn = dict(zip(SITES, d["PGA-0.1"].to_numpy()[j]))
    runs = {"model": ("alone", "fit", [])}
    runs |= {k: ("alone", "csn" if k == "gmm_csn" else "fit", [k]) for k in STEPS + ["no_montalva_is"]}
    runs |= {"+".join(STEPS[:i + 1]): ("cumulative", "csn" if "gmm_csn" in STEPS[:i + 1] else "fit", STEPS[:i + 1])
             for i in range(1, len(STEPS))}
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
    x.to_csv(TD / "ingredients.csv", index=False, float_format="%.4g")
    apply()
    fig, ax = plt.subplots(figsize=(8, 7), layout="constrained")
    y = np.arange(len(SITES))
    cum = ["model"] + ["+".join(STEPS[:i + 1]) for i in range(len(STEPS))]
    g = x.pivot(index="site", columns="step", values="total").loc[SITES]
    g["csn"] = pd.Series(csn)
    ax.hlines(y, g[cum + ["csn"]].min(axis=1), g[cum + ["csn"]].max(axis=1), color="0.85", lw=0.8, zorder=0)
    for j, (c, col) in enumerate(zip(cum, [INK] + SERIES[:4])):
        ax.plot(g[c], y + 0.09 * (j - 2), "o", ms=5, color=col, mfc=col if c == "model" else "white",
                label=LAB["model"] if c == "model" else "+ " + LAB[c.split("+")[-1]])
    ax.plot(pd.Series(csn)[SITES], y, "s", ms=6, color=INK, mfc="none", label="CSN published (Vs30 900)")
    ax.set_yticks(y, SITES)
    ax.set_ylim(len(SITES) - 0.5, -0.5)
    ax.set_xlabel("PGA 475 yr (g), three families, Vs30 800")
    ax.set_title("ingredients added one after another (trial)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="lower right")
    fig.savefig(TD / "ingredients.png", dpi=200)
    return x


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    x = main()
    print(x.pivot(index="site", columns="step", values="total").loc[SITES].round(2).to_string())
    print(x.pivot(index="site", columns="step", values="pct").loc[SITES].round(1).to_string())
