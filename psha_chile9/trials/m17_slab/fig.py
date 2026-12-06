"""Trial, not used: Montalva 2017 in-slab at the coast, one figure (bias against distance, where the coast's hazard
comes from, PGA 475 yr per model)."""
import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.gmm import residuals as R
from psha9.gmm.figs import RC, SET_GMM

T = "trials/m17_slab"
NM = {"M17": "Montalva 2017", "P20_SA": "Parker 2020 SA", "AG20_SAM": "AG20 SAM", "Z16": "Zhao 2016",
      "Y97": "Youngs 1997", "I17": "Idini 2017", "K20_SAM": "Kuehn 2020 SAM", "A15": "Abrahamson 2015",
      "fit": "fit set"}
P.apply(12)
plt.rcParams.update(RC)
fig, ax = plt.subplots(1, 3, figsize=(17, 5.4), gridspec_kw=dict(width_ratios=[1.25, 1, 1]))

# a: bias against Rhypo
d = pd.read_csv("runs/gmm/gmm-02/records.csv")
r = pd.read_csv("runs/gmm/gmm-02/residuals_inslab.csv.gz").merge(d[["record_id", "rhypo"]], on="record_id")
r = r[r.imt == "PGA"]
edges = [30, 60, 80, 100, 150, 200, 300]
a = ax[0]
a.axvspan(30, 50, color=P.INK, alpha=0.08, lw=0)
a.text(31, 1.55, "Rhypo < 50 km:\n59–89 % of\nMontalva's coastal\nhazard", fontsize=9, va="top", color=P.INK)
for j, k in enumerate(["M17", "Y97", "Z16", "I17", "AG20_SAM", "P20_SA"]):
    f = r[r.gmm == k]
    xs, ys, es = [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        g = f[(f.rhypo >= lo) & (f.rhypo < hi)]
        c, se = R.bias(g.r.to_numpy(), g.event_id.to_numpy())[:2]
        xs.append(np.sqrt(lo * hi) * (1 + 0.025 * (j - 2.5)))
        ys.append(c)
        es.append(1.645 * se)
    a.errorbar(xs, ys, es, color=SET_GMM[k], marker="o", ms=6 if k == "M17" else 4.5, lw=2.4 if k == "M17" else 1.2,
               capsize=2, label=NM[k], zorder=5 if k == "M17" else 3)
n = [r[(r.gmm == "M17") & (r.rhypo >= lo) & (r.rhypo < hi)].event_id.nunique() for lo, hi in zip(edges[:-1], edges[1:])]
for lo, hi, k in zip(edges[:-1], edges[1:], n):
    a.text(np.sqrt(lo * hi), -1.25, f"{k} ev", ha="center", fontsize=8.5, color=P.INK)
a.axhline(0, color=P.INK, lw=0.8)
a.set(xscale="log", xlim=(28, 320), ylim=(-1.35, 1.65), xlabel="Rhypo (km)",
      ylabel="bias ln(obs / pred)   (< 0: predicts too high)",
      title="a  In-slab records, PGA: bias per distance bin (90 %)")
a.set_xticks([30, 50, 100, 200, 300], ["30", "50", "100", "200", "300"])
a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
a.legend(loc="upper right", ncol=2, fontsize=9)
P.darkgrid(a)

# b: where the hazard comes from, Fray Jorge coast
b = ax[1]
t = pd.read_csv(f"{T}/disagg_rb.csv").set_index(["site", "gmm"]).loc["Fray Jorge coast"]
ks = ["M17", "Y97", "Z16", "AG20_SAM", "P20_SA", "fit"]
cols = t.columns
lab = ["< 50", "50–70", "70–100", "100–150", "≥ 150"]
shade = plt.cm.Greys(np.linspace(0.85, 0.25, len(cols)))
left = np.zeros(len(ks))
for i, c in enumerate(cols):
    v = t.loc[ks, c].to_numpy()
    b.barh(range(len(ks)), v, left=left, color=shade[i], edgecolor="white", label=lab[i] + " km")
    for y, (l, w) in enumerate(zip(left, v)):
        if w > 0.08:
            b.text(l + w / 2, y, f"{w:.0%}", ha="center", va="center", fontsize=9,
                   color="white" if i < 2 else P.INK)
    left += v
b.set_yticks(range(len(ks)), [NM[k] for k in ks])
b.invert_yaxis()
b.set(xlim=(0, 1), xlabel="share of in-slab PGA 475 yr", title="b  Fray Jorge coast: hazard by Rhypo")
b.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), ncol=5, fontsize=8.5, frameon=False)

# c: PGA 475 yr per model at four coastal sites
c = ax[2]
p = pd.read_csv(f"{T}/pga475.csv").pivot(index="gmm", columns="site", values="pga475")
sites = ["Fray Jorge coast", "Huasco coast", "Valparaíso", "Mejillones"]
order = p["Fray Jorge coast"].sort_values().index
for y, k in enumerate(order):
    col = SET_GMM.get(k, P.INK)
    c.plot(p.loc[k, sites], [y] * 4, color=col, lw=0.8, alpha=0.5)
    for s, m in zip(sites, ["o", "s", "D", "^"]):
        c.scatter(p.loc[k, s], y, marker=m, s=60 if k == "M17" else 35, color=col, edgecolor="white", lw=0.5,
                  zorder=4, label=s if k == order[0] else None)
c.set_yticks(range(len(order)), [NM[k] for k in order])
c.set(xlabel="in-slab PGA 475 yr (g), Vs30 800", title="c  Per model, point-source trial")
c.legend(loc="lower right", fontsize=9)
P.darkgrid(c)
fig.tight_layout()
fig.savefig(f"{T}/m17_slab_coast.png", dpi=170, bbox_inches="tight", pad_inches=0.2)
