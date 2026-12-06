"""Trial, not used: PGA 475 yr of the references at the psha_chile8 cities, psha_chile8 (GMM 1R) against psha_chile9
haz-02 with the fitted set, with 1R in interface and in-slab (crustal: the same four models in both) and with the
CSN set in every family (crustal: Arteta et al. 2023 alone)."""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.common.plots import CLASS_COLOR, apply, darkgrid
from psha9.hazard import combine as K, jobs as J, post as P

OUT = J.ROOT / "trials" / "haz_psha8"
P8 = J.ROOT.parent / "psha_chile8" / "hazard" / "out" / "ref_pga475.csv"
POE = J.CFG["poes"][0]
COL = {"interface": CLASS_COLOR["interface"], "in-slab": CLASS_COLOR["intraslab_intermediate"],
       "crustal": CLASS_COLOR["forearc"], "all three": "0.15"}

r = {k: P.load(k, "haz-02") for k in ["row_if_ref", "row_is_reference", "row_cr_reference", "row_if_gmm_1r",
                                       "row_is_gmm_1r", "row_if_gmm_csn", "row_is_gmm_csn", "row_cr_gmm_csn"]}
c = {k: P.mean(v)[:, 0] for k, v in r.items()}
lv = r["row_if_ref"]["imtls"]["PGA"]
names = r["row_if_ref"]["names"]
tot = lambda *ks: 1 - np.exp(-sum(K.rate(c[k]) for k in ks))
fit = {"interface": c["row_if_ref"], "in-slab": c["row_is_reference"], "crustal": c["row_cr_reference"],
       "all three": tot("row_if_ref", "row_is_reference", "row_cr_reference")}
one = {"interface": c["row_if_gmm_1r"], "in-slab": c["row_is_gmm_1r"], "crustal": c["row_cr_reference"],
       "all three": tot("row_if_gmm_1r", "row_is_gmm_1r", "row_cr_reference")}
csn = {"interface": c["row_if_gmm_csn"], "in-slab": c["row_is_gmm_csn"], "crustal": c["row_cr_gmm_csn"],
       "all three": tot("row_if_gmm_csn", "row_is_gmm_csn", "row_cr_gmm_csn")}
p8 = pd.read_csv(P8).set_index("site")
rows = []
for s in p8.index:
    i = names.index(s)
    for f in COL:
        rows.append(dict(site=s, family=f, psha8=p8.loc[s, f], fit=P.iml(fit[f][i], lv, POE),
                         r1=P.iml(one[f][i], lv, POE), csn=P.iml(csn[f][i], lv, POE)))
d = pd.DataFrame(rows)
d["fit_pct"] = 100 * (d.fit / d.psha8 - 1)
d["r1_pct"] = 100 * (d.r1 / d.psha8 - 1)
d["csn_pct"] = 100 * (d.csn / d.psha8 - 1)
d.to_csv(OUT / "compare.csv", index=False, float_format="%.3f")

apply(size=9)
sites = list(p8.index)
fig, axs = plt.subplots(1, 4, figsize=(13, 5.2), sharey=True, layout="constrained")
for ax, f in zip(axs, COL):
    q = d[d.family == f].set_index("site").loc[sites]
    y = np.arange(len(sites))
    ax.plot(q.psha8, y, "o", mfc="none", mec="0.2", ms=7, mew=1.2, label="psha8 (GMM 1R)")
    ax.plot(q.fit, y, "o", color=COL[f], ms=6, label="psha9, fitted GMMs")
    if f != "crustal":
        ax.plot(q.r1, y, "D", mfc="none", mec=COL[f], ms=6, mew=1.2, label="psha9, GMM 1R")
    ax.plot(q.csn, y, "s", mfc="none", mec=COL[f], ms=6, mew=1.2, label="psha9, GMM CSN")
    ax.set_xscale("log")
    ax.set_title(f)
    ax.set_xlabel("PGA 475 yr $[g]$")
    ax.set_xticks([x for x in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0) if q[["psha8", "fit", "r1", "csn"]].min().min() / 1.5 < x
                   < q[["psha8", "fit", "r1", "csn"]].max().max() * 1.5])
    ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    darkgrid(ax)
axs[0].set_yticks(y)
axs[0].set_yticklabels(sites)
axs[0].set_ylim(len(sites) - 0.5, -0.5)
h = [plt.Line2D([], [], marker="o", mfc="none", mec="0.2", ls="", ms=7, mew=1.2, label="psha8 (GMM 1R)"),
     plt.Line2D([], [], marker="o", color="0.35", ls="", ms=6, label="psha9, fitted GMMs"),
     plt.Line2D([], [], marker="D", mfc="none", mec="0.35", ls="", ms=6, mew=1.2, label="psha9, GMM 1R"),
     plt.Line2D([], [], marker="s", mfc="none", mec="0.35", ls="", ms=6, mew=1.2, label="psha9, GMM CSN")]
fig.legend(handles=h, loc="outside lower center", ncol=4, frameon=False)
fig.savefig(OUT / "compare.png", dpi=170)
pd.set_option("display.width", 200)
print(d[d.family.isin(["all three"])].round(3).to_string(index=False))
print(d.groupby("family")[["fit_pct", "r1_pct", "csn_pct"]].median().round(1))
