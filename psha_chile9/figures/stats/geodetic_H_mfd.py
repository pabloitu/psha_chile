"""Rule H per interface unit against the seismic fit (topic 43 A; psha9 stats/geodetic.py fig_hybrid, rebuilt from
fits_geodetic.csv of the STATS run of config/fig.yaml). Pablo, 27 Nov: smooth lines instead of 0.1-bin steps, and the
lines of rule H at chi 0.7, 0.8 and 0.9 (the coupling, its epistemic range) with the envelope shaded; the seismic fit keeps
its 95 % bootstrap band. The last panel: the margin against the seven segments summed."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import truncnorm

from fmd_common import fit, units
from stats_common import FG, ST, save

from psha9.stats import geodetic as Q
from psha9.stats import gr as G

CHI = (0.7, 0.8, 0.9)
US = FG.SEGS
U = units()
X = pd.read_csv(ST / "fits_geodetic.csv")
X = X[(X.catalogue == "full") & (X["shape"] == "taper")]


def h_curve(r, x):
    """N(>= x) of rule H from its row: the tapered line to the top of its list, plus the characteristic Gaussian."""
    f = dict(shape="taper", b=r.b, rate=r.rate_mlo, m_lo=r.m_lo, corner=r.corner)
    sd, k = Q.X["mw_area"]["sigma"], Q.X["mw_area"]["cut"]
    top = max(round(r.mmax - Q.DM / 2, 1), round(np.floor((r.cap + k * sd) / Q.DM + 1e-9) * Q.DM, 1)) + Q.DM / 2
    y = Q.cum(f, x) * (x <= top)
    if r.char:
        y = y + r.char * truncnorm.sf(x, -k, k, loc=r.cap, scale=sd)
    return y


xx = np.arange(4.95, 10.0, 0.01)
FG.rc()
fig, ax = plt.subplots(3, 3, figsize=(6.9, 6.0), sharex=True, sharey=True)
tot = {}
ok = lambda z: np.where(z > 0, z, np.nan)
for a, u in zip(ax.ravel(), US):
    f = fit(u)
    lo, hi = FG.band(f, xx + G.DM / 2)
    y = G.n_ge(f, xx + G.DM / 2)
    a.fill_between(xx, ok(lo), ok(hi), color=Q.COL["seismic"], alpha=0.16, lw=0)
    a.plot(xx, ok(y), color=Q.COL["seismic"], lw=0.9)
    tot[(u, "seismic")] = y
    h = {c: X[(X.unit == u) & (X.construction == "H") & (X.bottom == 50) & (X.chi == c)].iloc[0] for c in CHI}
    yh = {c: h_curve(h[c], xx) for c in CHI}
    a.fill_between(xx, ok(np.minimum.reduce(list(yh.values()))), ok(np.maximum.reduce(list(yh.values()))), color=Q.COL["H"], alpha=0.2, lw=0)
    a.plot(xx, ok(yh[0.8]), color=Q.COL["H"], lw=0.9)
    a.plot(xx, ok(yh[0.7]), color=Q.COL["H"], lw=0.6, ls=(0, (1, 1.5)))
    a.plot(xx, ok(yh[0.9]), color=Q.COL["H"], lw=0.6, ls=(0, (4, 1.5)))
    tot[(u, "H")] = yh[0.8]
    r = h[0.8]
    a.axvline(r.cap, color=Q.COL["H"], lw=0.5, ls=(0, (2, 2)))
    use = (f["T"] > 0) & (f["cnt"] > 0)
    cu = np.cumsum(np.where(f["T"] > 0, f["cnt"] / np.where(f["T"] > 0, f["T"], 1), 0.0)[::-1])[::-1]
    a.plot(G.centres()[use] - G.DM / 2, cu[use], "o", ms=2.4, color=FG.color(U[u]), mec="white", mew=0.3, zorder=4)
    nm = U[u]["name"]
    tb = f"characteristic every {1 / r.char:.0f} yr" if r.char else "no characteristic part"
    a.text(0.96, 0.96, f"{nm[0].upper() + nm[1:]}\ncap {r.cap:.2f}, {tb}", transform=a.transAxes, ha="right", va="top", fontsize=5.5)
a = ax.ravel()[-1]
for k in ("seismic", "H"):
    a.plot(xx, ok(tot[("interface", k)]), color=Q.COL[k], lw=0.9)
    a.plot(xx, ok(sum(tot[(u, k)] for u in US if u != "interface")), color=Q.COL[k], lw=0.9, ls=(0, (3, 1.5)))
a.text(0.96, 0.96, "Margin (solid) against\nseven segments summed (dashed)", transform=a.transAxes, ha="right", va="top", fontsize=5.5)
ax[0, 0].set(yscale="log", ylim=(1e-4, 100), xlim=(4.9, 10.0))
for a in ax[:, 0]:
    a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
for a in ax[-1]:
    a.set_xlabel("$M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=Q.COL["seismic"]), plt.Rectangle((0, 0), 1, 1, color=Q.COL["seismic"], alpha=0.16),
     plt.Line2D([], [], color=Q.COL["H"]), plt.Line2D([], [], color=Q.COL["H"], lw=0.6, ls=(0, (1, 1.5))),
     plt.Line2D([], [], color=Q.COL["H"], lw=0.6, ls=(0, (4, 1.5))),
     plt.Line2D([], [], color=Q.COL["H"], lw=0.5, ls=(0, (2, 2))), plt.Line2D([], [], ls="", marker="o", ms=2.6, color=FG.color(U["interface"]), mec="white")]
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.legend(h, [Q.NAMES["seismic"], "95 % bootstrap", Q.NAMES["H"] + ", $\\chi$ 0.8", "$\\chi$ 0.7", "$\\chi$ 0.9", "Cap", "Observed"],
           loc="lower center", ncol=7, frameon=False, fontsize=6)
save(fig, "geodetic_H_mfd_chi08.png")
