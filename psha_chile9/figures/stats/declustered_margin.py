"""Whole-margin interface fit on every catalogue of the STATS run of config/fig.yaml, one panel each, in the style of
the class FMDs (topic 29 AD: psha_chile8 fits/figs_declustered.py fig_margin, redrawn on stats-11 from the run's
tables: fits_declustered.csv, the per-bin counts of fmd_counts.csv and the bootstrap of fits_boot.npz for each
catalogue), with N(M >= 7) and N(M >= 8) fitted / observed inside the table."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fmd_common import BOOT, COUNTS, events, table, units
from stats_common import FG, ST, save

from psha9.stats import gr as G

CAT = {"full": "All events", "gk": "Gardner–Knopoff", "gk_gruenthal": "GK, Grünthal window", "gk_uhrhammer": "GK, Uhrhammer window",
       "nn": "Nearest neighbour"}
F = pd.read_csv(ST / "fits_declustered.csv")


def fit(u, cat):
    r = F[(F.method == cat) & (F.unit == u) & (F["shape"] == "taper")].iloc[0]
    c = G.centres()
    q = COUNTS[(COUNTS.catalogue == cat) & (COUNTS["shape"] == "taper") & (COUNTS.unit == u)]
    cnt, T = np.zeros(c.size), np.zeros(c.size)
    k = G.kbin(q.mw.to_numpy())
    cnt[k], T[k] = q["count"].to_numpy(), q.years.to_numpy()
    return dict(shape="taper", b=float(r.b), rate=float(r.rate_mlo), corner=float(r.corner), m_lo=float(r.m_lo), mmax=float(r.mmax) + G.DM / 2,
                cnt=cnt, T=T, bb=BOOT[f"{cat}|taper|{u}|b"], rr=BOOT[f"{cat}|taper|{u}|rate"]), r


U = units()
d = events()
FG.rc()
fig, ax = plt.subplots(2, 3, figsize=(6.9, 4.6), sharex=True, sharey=True)
for a, (k, nm) in zip(ax.ravel(), CAT.items()):
    f, r = fit("interface", k)
    FG.fmd(a, d, "interface", U["interface"], f, table("interface"), (4.9, 9.85), name=nm)
    a.text(0.96, 0.80, f"$N(M \\geq 7)$ {r.exp7:.0f} / {r.obs7:.0f}\n$N(M \\geq 8)$ {r.exp8:.1f} / {r.obs8:.1f}", transform=a.transAxes, ha="right",
           va="top", fontsize=6, color="0.25", linespacing=1.4)
    a.set(ylim=FG.SEG_YLIM, xlim=(4.9, 9.85), xticks=[5, 6, 7, 8, 9])
    print(k, f"b {r.b:.3f} N7 {r.N7:.3f} exp7 {r.exp7:.1f} obs7 {r.obs7:.1f}")
for a in ax[:, 0]:
    a.set_ylabel("Annual rate", fontsize=7)
for a in list(ax[-1, :2]) + [ax[0, 2]]:
    a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
ax[0, 2].tick_params(labelbottom=True)
ax[1, 2].axis("off")
h, l, kw = FG.handles(U["interface"])
ax[1, 2].legend(h + [plt.Line2D([], [], ls="")], l + ["$N$: fitted / observed"], loc="center", fontsize=6.5, frameon=False, handlelength=2.8, **kw)
fig.tight_layout(pad=0.4, h_pad=0.5, w_pad=0.5)
save(fig, "declustered_margin.png")
