"""The four geodetic rules A, B, C and H at chi 0.8 per interface unit against the seismic fit (topic 43 B: the STATS
run's check figure geodetic_mfd_chi08, psha9 stats/geodetic.py fig_mfd, rebuilt from fits_geodetic.csv of the run of
config/fig.yaml as smooth lines, as 43 A; the seismic fit keeps its 95 % bootstrap band, the rules are drawn from
their fitted parameters without bands, the run writing only their N(>= M) percentiles). Edge-50 areas, tapered."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import truncnorm

from fmd_common import fit, units
from stats_common import FG, ST

from psha9.common import plots as P
from psha9.stats import geodetic as Q
from psha9.stats import gr as G

U = units()
X = pd.read_csv(ST / "fits_geodetic.csv")
X = X[(X.catalogue == "full") & (X["shape"] == "taper") & ((X.bottom == 50) | X.bottom.isna()) & ((X.chi == 0.8) | X.chi.isna())]


def curve(r, k, x):
    f = dict(shape="taper", b=r.b, rate=r.rate_mlo, m_lo=r.m_lo, corner=r.corner, mmax=r.mmax)
    if k == "H":
        sd, c = Q.X["mw_area"]["sigma"], Q.X["mw_area"]["cut"]
        top = max(round(r.mmax - Q.DM / 2, 1), round(np.floor((r.cap + c * sd) / Q.DM + 1e-9) * Q.DM, 1)) + Q.DM / 2
        y = Q.cum(f, x) * (x <= top)
        return y + (r.char * truncnorm.sf(x, -c, c, loc=r.cap, scale=sd) if r.char else 0)
    return Q.cum(f, x) * (x <= (Q.X["list_end"] if k == "B" else r.mmax + Q.DM / 2) + 1e-9)


xx = np.arange(4.95, 10.6, 0.01)
ok = lambda z: np.where(z > 0, z, np.nan)
FG.rc()
fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9), sharex=True, sharey=True)
for a, u in zip(ax.ravel(), FG.SEGS):
    P.darkgrid(a)
    f = fit(u)
    lo, hi = FG.band(f, xx + G.DM / 2)
    a.fill_between(xx, ok(lo), ok(hi), color=Q.COL["seismic"], alpha=0.16, lw=0)
    a.plot(xx, ok(G.n_ge(f, xx + G.DM / 2)), color=Q.COL["seismic"], lw=0.9, zorder=3)
    for k in ("A", "B", "C", "H"):
        q = X[(X.unit == u) & (X.construction == k)]
        if len(q) and np.isfinite(q.iloc[0].b):
            a.plot(xx, ok(curve(q.iloc[0], k, xx)), color=Q.COL[k], lw=0.8, ls=(0, (4, 2)) if k == "A" else "-", zorder=3)
    use = (f["T"] > 0) & (f["cnt"] > 0)
    cu = np.cumsum(np.where(f["T"] > 0, f["cnt"] / np.where(f["T"] > 0, f["T"], 1), 0.0)[::-1])[::-1]
    a.plot(G.centres()[use] - G.DM / 2, cu[use], "o", ms=2.4, color=FG.color(U[u]), mec="white", mew=0.3, zorder=4)
    nm = U[u]["name"]
    a.text(0.96, 0.96, nm[0].upper() + nm[1:], transform=a.transAxes, ha="right", va="top", fontsize=6)
ax[0, 0].set(yscale="log", ylim=(1e-5, 100), xlim=(4.9, 10.6))
for a in ax[:, 0]:
    a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
for a in ax[-1]:
    a.set_xlabel("$M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=Q.COL[k], ls=(0, (4, 2)) if k == "A" else "-") for k in Q.COL] + [plt.Rectangle((0, 0), 1, 1, color=Q.COL["seismic"], alpha=0.16),
     plt.Line2D([], [], ls="", marker="o", ms=2.6, color=FG.color(U["interface"]), mec="white")]
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.legend(h, [Q.NAMES[k] + (", $\\chi$ 0.8" if k != "seismic" else "") for k in Q.COL] + ["95 % bootstrap", "Observed"], loc="lower center", ncol=4,
           frameon=False, fontsize=6)
P.save(fig, "stats", "geodetic_rules")
