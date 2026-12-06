"""Trial, not used (CAT check of 3 Dec): the CSN's MWconv against our mw on the matched interface events of Mw >= 6,
and which swaps move our interface fit.

Usage: python trials/csn_magnitudes/figs.py   (after compare.py and effect.py)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

H = Path(__file__).resolve().parent
x = pd.read_csv(H / "matched.csv", low_memory=False)
m = x[x.matched & (x.w_if > 0)].copy()
e = pd.read_csv(H / "effect.csv")
KIND = {"direct": "measured Mw (GCMT)", "iscgem": "ISC-GEM Mw", "centennial": "Centennial (Ms, untyped)", "proxy": "our conversion (ISC mb, Ms; GUC ML)",
        "rm18": "Ruiz & Madariaga 2018", "cabello": "Cabello 2025 (CERESIS)", "a6": "overrides (A6)"}
COL = dict(zip(KIND, P.SERIES))
GREAT = {"1513": "1513", "1575-12": "1575", "1751": "1751", "1877-05-10 02": "1877", "1960-05-22 18": "1960 foreshock"}

P.apply(9)
fig = plt.figure(figsize=(15, 9.5), layout="constrained")
gs = fig.add_gridspec(2, 2, width_ratios=[1.6, 1])
ax = fig.add_subplot(gs[0, :])
P.darkgrid(ax)
yr = pd.to_datetime(m.datetime, format="mixed").dt.year + pd.to_datetime(m.datetime, format="mixed").dt.day_of_year / 366
for k, lab in KIND.items():
    q = m.o_mw_kind == k
    ax.scatter(np.where(yr[q] < 1900, 1900 - (1900 - yr[q]) / 4, yr[q]), m.dmw[q], s=10 + 40 * (m.MWconv[q] - 5.9), c=COL[k],
               edgecolor="0.2", lw=0.3, alpha=0.85, label=f"{lab} ({int(q.sum())})")
for key, lab in GREAT.items():
    r = m[m.datetime.str.startswith(key)].iloc[0]
    y0 = float(yr[r.name])
    xx = 1900 - (1900 - y0) / 4 if y0 < 1900 else y0
    ax.annotate(f"{lab}: {r.o_mw:.2f} → {r.MWconv:.2f}", (xx, r.dmw), xytext=(6, 4), textcoords="offset points", fontsize=7.5)
ax.axhline(0, color="k", lw=0.8)
ax.axvline(1900, color="0.5", lw=0.6, ls=":")
tk = [1500, 1600, 1700, 1800, 1900, 1925, 1950, 1975, 2000, 2025]
ax.set_xticks([1900 - (1900 - t) / 4 if t < 1900 else t for t in tk], [str(t) for t in tk])
ax.set_xlabel("year (before 1900 compressed four times)")
ax.set_ylabel("ΔMw = CSN MWconv − our mw")
ax.set_title("a) Matched events of Mw ≥ 6 that are interface in ours, coloured by the source of our Mw (size by Mw)")
ax.legend(fontsize=7.5, ncol=2, loc="lower right", frameon=False)

ax = fig.add_subplot(gs[1, 0])
P.darkgrid(ax)
g = m.assign(grp=m.o_mw_kind + " × " + m.mag_agency)
order = g.groupby("grp").w_if.sum().sort_values(ascending=False)
order = order[g.groupby("grp").size()[order.index] >= 3].index
rng = np.random.default_rng(0)
for i, k in enumerate(order):
    q = g[g.grp == k]
    ax.scatter(q.dmw, i + rng.uniform(-0.25, 0.25, len(q)), s=10, c=COL[q.o_mw_kind.iloc[0]], edgecolor="0.2", lw=0.3)
    mu = np.average(q.dmw, weights=q.w_if)
    ax.plot([mu, mu], [i - 0.35, i + 0.35], color="k", lw=1.6)
    ax.text(1.02, i, f"n {len(q)}, mean {mu:+.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=7.5)
ax.set_yticks(range(len(order)), order)
ax.invert_yaxis()
ax.axvline(0, color="k", lw=0.8)
ax.set_xlabel("ΔMw (black bar: mean weighted by interface weight)")
ax.set_title("b) By our source × their agency (groups of 3 or more)")

ax = fig.add_subplot(gs[1, 1])
P.darkgrid(ax)
e = e.iloc[::-1].reset_index(drop=True)
y = np.arange(len(e))
ax.barh(y - 0.2, (e["N8_ratio"] - 1) * 100, height=0.4, color=P.SERIES[0], label="N(Mw ≥ 8)")
ax.barh(y + 0.2, (e["N7_ratio"] - 1) * 100, height=0.4, color=P.SERIES[1], label="N(Mw ≥ 7)")
for i, r in e.iterrows():
    ax.text(1.02, i, f"b {r.b:.3f}", transform=ax.get_yaxis_transform(), va="center", fontsize=7.5)
ax.set_yticks(y, e.swap)
ax.axvline(0, color="k", lw=0.8)
ax.set_xlabel("change of the margin rate against cat-23 (%)")
ax.set_title("c) Our margin fit with the CSN Mw on a subset of matched events")
ax.legend(fontsize=7.5, frameon=False, loc="lower left")
fig.savefig(H / "dmw.png", dpi=170)
print("written")
