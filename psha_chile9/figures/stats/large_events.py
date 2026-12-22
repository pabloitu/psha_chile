"""Three checks of the large events and the completeness tables on the STATS run of config/fig.yaml, from psha_chile8
explore/B9/b9_7_figs.py, in the house style (page width, darkgrid, short tags, one legend below):
- topic 24 A, fig_large: cumulative weighted count of the events at or above each historical step of the run
  (config/stats.yaml completeness.historical: 7.0, 7.5, 8.5) against time, the year from which the unit's adopted table
  holds each magnitude marked in its colour (B9 drew 7.0 / 7.5 / 8.0 with its candidate years 1730, 1820, 1900); interface, its
  seven segments, in-slab shallow and intermediate, crustal;
- topic 26 G, fig_mt: magnitude against time (stretched after 1900) with the adopted table of each class
  (completeness.csv) and the Mc(t) steps of its series (completeness_steps.csv), where B9 drew its candidate tables;
- topic 32 F, fig_era: rate of Mw >= 6.5, 7 and 7.5 per era with the Poisson 5-95 % band.
Events weighted by the run's unit weights (psha9.stats.extend.setup)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from stats_common import ST

from psha9.common import plots as P
from psha9.stats import extend as E
from psha9.stats.run import S

info, cat, dat, U, d, te, T, dec = E.setup(ST)
t, m = d.t.to_numpy(), d.mw.to_numpy()
W = {u: d[f"W_{u}"].to_numpy() for u in U}
HIST = sorted(tuple(x) for x in S["completeness"]["historical"])
C3 = P.SERIES[:3]
tab = pd.read_csv(ST / "completeness.csv")
stp = pd.read_csv(ST / "completeness_steps.csv")


def name(u):
    n = U[u]["name"]
    return (f"Interface, {u}" if u.startswith("seg") else n[0].upper() + n[1:]).replace("Crustal, all classes", "Crustal, all")


def tag(a, txt):
    a.text(0.03, 0.96, txt, transform=a.transAxes, va="top", fontsize=6.5, zorder=6, bbox=dict(fc="0.9", ec="none", alpha=0.8, pad=1.2))


P.apply()
ks = ["interface"] + [f"seg{i}" for i in range(1, 8)] + ["intraslab_shallow", "intraslab_intermediate", "crustal"]
fig, ax = plt.subplots(3, 4, figsize=(6.9, 4.6), sharex=True, layout="constrained")
for a, u in zip(ax.flat, ks):
    P.darkgrid(a)
    for i, (mf, y) in enumerate(HIST):
        s = (m >= mf - 1e-6) & (W[u] > 0)
        o = np.argsort(t[s])
        a.step(np.r_[1500, t[s][o], te], np.r_[0, np.cumsum(W[u][s][o]), W[u][s].sum()], where="post", color=C3[i], lw=1.0)
        q = tab[(tab.unit == u) & (tab.mw_from <= mf + 1e-6)]
        if len(q):
            a.axvline(q.complete_since.min(), color=C3[i], lw=0.6, ls=(0, (3, 2)), zorder=1)
    a.set_xlim(1500, 2027)
    a.set_ylim(bottom=0)
    tag(a, name(u))
ax.flat[-1].remove()
for a in ax[:, 0]:
    a.set_ylabel("Cumulative count")
h = [plt.Line2D([], [], color=C3[i], lw=1.2, label=f"Mw ≥ {mf:g}") for i, (mf, y) in enumerate(HIST)]
h += [plt.Line2D([], [], color="0.4", lw=0.6, ls=(0, (3, 2)), label="Complete from (adopted table)")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "stats", "large_cumulative")


def tx(x):
    x = np.asarray(x, float)
    return np.where(x < 1900, (x - 1500) / 400 * 0.3, 0.3 + (x - 1900) / 127 * 0.7)


def stairs(tb, top=9.6):
    tb = sorted(tb)
    xs, ys = [tx(te)], [tb[0][0] - 0.05]
    for i, (mf, y) in enumerate(tb):
        hi = tb[i + 1][0] if i + 1 < len(tb) else top
        xs += [tx(y), tx(y)]
        ys += [mf - 0.05, hi - 0.05]
    return xs, ys


ks = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "patagonia"]
fig, ax = plt.subplots(4, 2, figsize=(6.9, 7.4), sharex=True, sharey=True, layout="constrained")
for a, u in zip(ax.flat, ks):
    P.darkgrid(a)
    w = W[u]
    s = w > 0
    o = np.argsort(m[s])
    col = P.CLASS_COLOR.get(u, P.FAMILY_COLOR.get("crustal"))
    a.scatter(tx(t[s][o]), m[s][o], s=np.clip(m[s][o] - 4, 0.3, 6) ** 2 * 0.35, color=col, alpha=np.clip(0.15 + 0.6 * w[s][o], 0, 0.8), lw=0, rasterized=True)
    q = stp[stp.series == U[u]["series"]]
    a.plot(*stairs(list(zip(q.mw_from, q.complete_since)) + HIST), color=P.SERIES[2], lw=0.9, ls=(0, (4, 2)), zorder=3)
    q = tab[tab.unit == u]
    a.plot(*stairs(list(zip(q.mw_from, q.complete_since))), color="k", lw=1.0, zorder=4)
    a.axvline(0.3, color="0.6", lw=0.5)
    a.set_xticks(tx([1500, 1600, 1700, 1800, 1900, 1930, 1964, 1990, 2010]), [1500, 1600, 1700, 1800, 1900, 1930, 1964, 1990, 2010])
    a.tick_params(axis="x", labelsize=5.5)
    a.set_xlim(0, 1)
    a.set_ylim(3.4, 9.7)
    tag(a, name(u))
for a in ax[:, 0]:
    a.set_ylabel(r"$M_\mathrm{w}$")
h = [plt.Line2D([], [], color="k", lw=1.0, label="Adopted table"), plt.Line2D([], [], color=P.SERIES[2], lw=0.9, ls=(0, (4, 2)), label="Mc(t) steps of the series, then the historical steps")]
fig.legend(handles=h, loc="outside lower center", ncol=2, fontsize=6, frameon=False)
P.save(fig, "stats", "mag_time_tables")

eras = [(1900, 1930), (1930, 1964), (1964, 1976), (1976, 2000), (2000, te)]
ks = ["interface", "intraslab_shallow", "intraslab_intermediate", "crustal"]
fig, ax = plt.subplots(1, 4, figsize=(6.9, 2.2), sharey=True, layout="constrained")
for a, u in zip(ax, ks):
    P.darkgrid(a)
    for i, M in enumerate((6.5, 7.0, 7.5)):
        n = np.array([W[u][(m >= M - 1e-6) & (t >= y0) & (t < y1)].sum() for y0, y1 in eras])
        Tn = np.array([y1 - y0 for y0, y1 in eras])
        lo, hi = stats.chi2.ppf(0.05, 2 * np.maximum(n, 1e-9)) / 2, stats.chi2.ppf(0.95, 2 * (n + 1)) / 2
        x = np.arange(len(eras)) + (i - 1) * 0.22
        a.errorbar(x, np.maximum(n / Tn, 2e-3), yerr=[np.clip(n - lo, 0, None) / Tn, (hi - n) / Tn], fmt="o", color=C3[i], ms=2.8, lw=0.8)
    a.set_yscale("log")
    a.set_ylim(1.5e-3, 3)
    a.set_xticks(range(len(eras)), ["1900–29", "1930–63", "1964–75", "1976–99", "2000–26"], fontsize=5.5, rotation=30)
    tag(a, name(u))
ax[0].set_ylabel("Annual rate")
h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=C3[i], label=f"Mw ≥ {M:g}") for i, M in enumerate((6.5, 7.0, 7.5))]
h.append(plt.Line2D([], [], color="0.4", lw=0.8, label="Poisson 5–95 %"))
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "stats", "large_per_era")
for u, g in tab.groupby("unit", sort=False):
    print(f"{ST.name}: completeness table {u}: " + ", ".join(f"Mw {a:g} from {b}" for a, b in zip(g.mw_from, g.complete_since)))
