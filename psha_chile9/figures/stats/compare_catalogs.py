"""Our fits against the catalogues of Cabello et al. (2025) and Candia and Macedo (2026), from the psha_chile8 P1
comparison tables of 16 Nov (explore/P1/tables; psha9 has no fit of the other catalogues, so these rows stay on the
psha_chile8 tables, as 18 D; Pablo, 27 Nov). Three figures of the 16 Nov deck redrawn in the house style:
compare_fmd (31 B: cumulative rates and tapered lines per family), compare_large (32 G: Mw >= 7 inside the table,
fitted over observed, with the Poisson 5-95 % band) and compare_test3 (32 I, slide: Mw 6.5-7 and >= 7 since 1976,
observed over the line fitted on Mw 5-6.5)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from scipy import stats

from stats_common import save

from psha9.common import plots as P
from psha9.stats import gr as G

TAB = P.ROOT.parent / "psha_chile8/explore/P1/tables"
CAT = {"this study": ("This study", "0.12"), "Cabello et al. (2025)": ("Cabello et al. (2025)", P.SERIES[1]), "Candia and Macedo (2026)": ("Candia and Macedo (2026)", P.SERIES[2])}
UNIT = {"interface": "Interface", "seg3": "Interface, 32–26° S", "inslab": "In-slab", "intraslab_intermediate": "In-slab, intermediate", "crustal": "Crustal"}
UNITS = list(UNIT)
LOGX = dict(xscale="log", xlim=(0.2, 5), xticks=[0.25, 0.5, 1, 2, 4], xticklabels=["0.25", "0.5", "1", "2", "4"])


def line(r, xx):
    return G.n_ge(dict(shape="taper", b=r.b, rate=r.N5, m_lo=4.95, corner=r.corner), xx)


def dots(a, units, rows, ms, lw):
    """One row per unit, the three catalogues stacked: the ratio as a dot (open outside the band) on the band."""
    for i, u in enumerate(units):
        y0 = len(units) - 1 - i
        for j, (k, (_, col)) in enumerate(CAT.items()):
            v, lo, hi, ok = rows(u, k)
            y = y0 + 0.24 * (1 - j)
            a.plot([lo, hi], [y, y], color=col, lw=lw, alpha=0.25, solid_capstyle="butt")
            a.plot(v, y, "o", ms=ms, color=col, mfc=col if ok else "white", mew=ms * 0.2)
    a.axvline(1, color="0.3", lw=0.8)
    a.set(**LOGX)
    a.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    a.set_yticks(range(len(units))[::-1], [UNIT[u] for u in units])


def handles(ms, lw):
    h = [plt.Line2D([], [], ls="", marker="o", ms=ms, color=c, label=n) for n, c in CAT.values()]
    return h + [plt.Line2D([], [], ls="", marker="o", ms=ms, color="0.4", mfc="white", mew=ms * 0.2, label="Outside the Poisson 5–95 %"),
                plt.Line2D([], [], color="0.4", lw=lw, alpha=0.25, label="Poisson 5–95 %")]


x = pd.read_csv(TAB / "fits_2026-11-16.csv")
x = x[x.catalogue.isin(CAT)]
o = pd.read_csv(TAB / "fmd_observed_2026-11-16.csv")
t3 = pd.read_csv(TAB / "test3_2026-11-16.csv")

# 31 B: cumulative rates and the tapered lines per family
P.apply(7)
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.5), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, u in zip(ax, ("interface", "inslab", "crustal")):
    P.darkgrid(a)
    for k, (name, col) in CAT.items():
        r = x[(x.catalogue == k) & (x.unit == u)].iloc[0]
        q = o[(o.catalogue == k) & (o.unit == u)]
        xx = np.arange(5.0, r.mmax + 0.051, 0.05)
        y = line(r, xx)
        a.plot(xx[y > 1e-5], y[y > 1e-5], color=col, lw=1.2, zorder=2)
        a.plot(q.mw, q.rate, "o", ms=3 if k == "this study" else 2.6, color=col, mfc=col if k == "this study" else "none", mew=0.7, zorder=3)
    a.set(yscale="log", ylim=(1e-4, 200), xlim=(4.8, 9.9 if u == "interface" else 8.6), xlabel="$M_\\mathrm{w}$")
    a.text(0.96, 0.96, UNIT[u], transform=a.transAxes, ha="right", va="top", fontsize=7.5)
ax[0].set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=c, lw=1.2, marker="o", ms=3, mfc=c if k == "this study" else "none", mec=c, label=n) for k, (n, c) in CAT.items()]
ax[0].legend(handles=h, loc="lower left", fontsize=6, frameon=False)
save(fig, "compare_fmd.png")

# 32 G: Mw >= 7 inside the table, fitted over observed
fig, a = plt.subplots(figsize=(6.9, 2.6))
P.darkgrid(a)


def large(u, k):
    r = x[(x.catalogue == k) & (x.unit == u)].iloc[0]
    lo, hi = stats.poisson.ppf([0.05, 0.95], r.exp7) / r.obs7
    return r.exp7 / r.obs7, lo, hi, bool(r.ok7)


dots(a, UNITS, large, ms=5, lw=3)
a.set_xlabel("$M_\\mathrm{w}$ ≥ 7 inside the table: fitted / observed")
a.legend(handles=handles(5, 3), loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=6, frameon=False)
fig.subplots_adjust(left=0.2, right=0.72, bottom=0.17, top=0.97)
save(fig, "compare_large.png")

# 32 I (slide): Mw 6.5-7 and >= 7 since 1976, observed over the line fitted on Mw 5-6.5
P.apply(14)
fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, bn in zip(ax, ("6.5-7", ">= 7")):
    P.darkgrid(a)

    def t3rows(u, k, bn=bn):
        r = t3[(t3.catalogue == k) & (t3.unit == u) & (t3.bin == bn)].iloc[0]
        return r.observed / r.predicted, r.lo / r.predicted, r.hi / r.predicted, bool(r.ok)

    dots(a, UNITS, t3rows, ms=8, lw=5)
    a.set_xlabel(f"$M_\\mathrm{{w}}$ {bn.replace('-', '–').replace('>= ', '≥ ')} since 1976: observed / predicted")
ax[1].legend(handles=handles(8, 5), loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=11, frameon=False)
fig.subplots_adjust(left=0.13, right=0.78, bottom=0.17, top=0.97)
P.save(fig, "stats", "compare_test3", pdf=False, slide=True)
