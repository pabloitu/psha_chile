"""Trial, not used: figure of the note to Sergio Ruiz. (a) NonLinLoc depth sigma (pass p4) of the Potin events,
by period; (b) median depth misfit of Potin against GCCEL and Sippl 2018 for bins of NonLinLoc sigma and of the table
sigma: a useful sigma sorts good from bad depths."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
plt.rcParams.update({"font.family": "Ubuntu", "font.size": 7, "axes.facecolor": "#eaeaf2", "axes.edgecolor": "none",
                     "axes.grid": True, "grid.color": "white", "axes.axisbelow": True})
S = pd.read_csv(H / "sigmas.csv").set_index("i")
M = pd.read_csv(H / "compare_matched.csv")
p = pd.read_csv(H / "nll/potin_events.csv").set_index("i")
M["a"] = (p.z.reindex(M.i).to_numpy() - M.zr).__abs__()
yr = pd.to_datetime(p.t0).dt.year
fig, ax = plt.subplots(1, 2, figsize=(17.5 / 2.54, 7 / 2.54))
b = np.arange(0, 40.5, 1)
for (lo, hi), col in zip([(1982, 1995), (1996, 2005), (2006, 2012), (2013, 2020)], ["#c0c0c0", "#8fb3d1", "#4682b4", "#1d3f66"]):
    s = S["NonLinLoc p4"][(yr >= lo) & (yr <= hi)].dropna()
    ax[0].hist(s.clip(upper=40), bins=b, histtype="step", lw=1.3, color=col, density=True, label=f"{lo}–{hi} (median {s.median():.1f} km)")
ax[0].set(xlabel="NonLinLoc depth σ (km; last bin ≥ 40)", ylabel="Share of events per km", xlim=(0, 40))
ax[0].legend(frameon=False, fontsize=6)
q = [0, 3, 5, 7, 10, 15, 25, 1e3]
for ref, mk in (("GCCEL", "o"), ("Sippl 2018 (no error)", "s")):
    m = M[M.ref == ref]
    for k, col in (("NonLinLoc p4", "#2a78b5"), ("table (cat-08)", "#e0a030")):
        s = S[k].reindex(m.i).to_numpy()
        d = pd.DataFrame({"a": m.a.to_numpy(), "s": s, "b": pd.cut(s, q)})
        g = d.groupby("b", observed=True).agg(a=("a", "median"), s=("s", "median"), n=("a", "size"))
        g = g[g.n >= 15]
        ax[1].plot(g.s, g.a, marker=mk, ms=3.5, color=col, lw=1, mec="w", mew=0.4,
                   label=f"{'NonLinLoc' if k.startswith('Non') else 'table'}, vs {ref.split(' (')[0]}")
ax[1].plot([0, 40], [0, 40 * 0.6745], color="#555555", lw=0.8, ls="--", label="expected for a right σ (0.67 σ)")
ax[1].set(xlabel="Median σ of the bin (km)", ylabel="Median |Potin − reference depth| (km)", xlim=(0, 40), ylim=(0, 20))
ax[1].legend(frameon=False, fontsize=6, loc="lower right")
for a, t in zip(ax, "ab"):
    a.text(0.02, 0.97, t, transform=a.transAxes, fontsize=9, fontweight="bold", va="top")
    a.tick_params(length=0)
fig.tight_layout()
fig.savefig(H / "fig_note.png", dpi=300)
