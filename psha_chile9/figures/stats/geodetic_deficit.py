"""A time-dependent moment-deficit model per interface unit, against the stationary branch.
Deficit D(t) = chi mu A v (t - t0) - sum of the moments released since t0 (all interface events of the unit, weighted),
t0 the first great event (Mw >= Mc - 0.5) of the unit since 1550 (D = 0 just after it). Clock tau = D / (chi mu A v), years of stored
loading. Renewal of the characteristic event (Mc = cap of rule H: the larger of strasser_etal_2010 p. 944 Mw(A) and the
fitted corner) with mean T = M0(Mc) / (chi mu A v) and Brownian passage time, aperiodicity alpha. Retrospective test:
log-likelihood of the great-event times on the load clock (BPT) against Poisson with the same mean, since t0.
Topic 42 C (set aside as a model; kept as analysis): trials/stats06_geodetic/deficit.py on stats-08 / data-08, redrawn on the STATS run
of config/fig.yaml and its DATA run, darkgrid; the trial's tables are not written."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import invgauss

from stats_common import DAT, ST

from psha9.common import plots as P
from psha9.stats import figs as FG
from psha9.stats import geodetic as Q
from psha9.stats import gr as G

Q.setup(ST)
A = Q.area(DAT)[0]
x = pd.read_csv(ST / "fits_geodetic.csv")
D = Q.D
units = ["interface"] + [f"seg{i}" for i in range(7, 0, -1)]
TE, DT = Q.TE, 0.05


def bpt(T, a):
    return invgauss(a ** 2, scale=T / a ** 2)


def run(u, chi=0.8, a=0.5):
    rate = Q.budget(A[(u, 50.0)], chi)
    s = x[(x.unit == u) & (x.construction == "seismic") & (x["shape"] == "taper")].iloc[0]
    mc = max(4.441 + 0.846 * np.log10(A[(u, 50.0)]), s.corner)
    T = G.moment(mc) / rate
    e = D[(D["W_" + u] > 0) & (D.t >= 1550)].sort_values("t")
    g = e[(e["W_" + u] >= 0.5) & (e.mw >= mc - 0.5 - 1e-6)]
    t0 = g.t.iloc[0]
    e = e[e.t > t0 + 1e-6]
    tt = np.arange(t0, TE + DT, DT)
    rel = np.zeros(tt.size)
    np.add.at(rel, np.searchsorted(tt, e.t), (G.moment(e.mw) * e["W_" + u]).to_numpy())
    Dt = rate * (tt - t0) - np.cumsum(rel)
    tau = Dt / rate
    # likelihood of the great events after t0 on the load clock
    F = bpt(T, a)
    h = np.where(tau > 0, F.pdf(np.clip(tau, 1e-9, None)) / np.clip(F.sf(np.clip(tau, 1e-9, None)), 1e-300, None), 0.0)
    ev = np.searchsorted(tt, g.t.iloc[1:]) - 1
    lb = np.log(np.clip(h[ev], 1e-300, None)).sum() - h.sum() * DT
    lp = len(ev) * np.log(1 / T) - (TE - t0) / T
    # time-predictable check: the deficit just before each later great event against its moment
    tp = [(int(t), m, Dt[i] / G.moment(m)) for t, m, i in zip(g.t.iloc[1:], g.mw.iloc[1:], ev)]
    p50 = (F.cdf(max(tau[-1], 0) + 50) - F.cdf(max(tau[-1], 0))) / F.sf(max(tau[-1], 0))
    mD = (np.log10(Dt[-1]) - 9.05) / 1.5 if Dt[-1] > 0 else np.nan
    return dict(unit=u, chi=chi, alpha=a, t0=int(t0), mc=mc, T=T, n_great=len(ev), D_now=Dt[-1], mw_deficit=mD, tau_now=tau[-1],
                tau_over_T=tau[-1] / T, p50_bpt=p50, p50_poisson=1 - np.exp(-50 / T), gain=p50 / (1 - np.exp(-50 / T)),
                lnL_bpt=lb, lnL_poisson=lp, dlnL=lb - lp, tp=tp), (tt, Dt, g)


if __name__ == "__main__":
    rows, keep = [], {}
    for u in units:
        for chi in (0.7, 0.8, 0.9):
            for a in (0.3, 0.5, 0.7):
                r, k = run(u, chi, a)
                rows.append(r)
                if chi == 0.8 and a == 0.5:
                    keep[u] = (k, r)
    z = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    q = z[(z.chi == 0.8) & (z.alpha == 0.5)]
    print(q[["unit", "t0", "mc", "T", "n_great", "mw_deficit", "tau_now", "tau_over_T", "p50_bpt", "p50_poisson", "gain", "dlnL"]].round(3).to_string(index=False))
    for r in q.itertuples():
        print(r.unit, "deficit before each later great event / its moment:", [(t, round(m, 1), round(f, 2)) for t, m, f in r.tp])
    t = z.groupby(["chi", "alpha"]).apply(lambda w: pd.Series(dict(dlnL_segments=w[w.unit != "interface"].dlnL.sum(), dlnL_margin=w[w.unit == "interface"].dlnL.iloc[0])))
    print(t.round(2).to_string())
    FG.rc()
    fig, ax = plt.subplots(4, 2, figsize=(6.9, 7.2), sharex=True)
    for a, u in zip(ax.ravel(), units):
        (tt, Dt, g), r = keep[u]
        mw = lambda d: (np.log10(np.clip(d, 1, None)) - 9.05) / 1.5
        a.plot(tt, Dt / G.moment(r["mc"]), color=Q.COL["H"], lw=0.8)
        a.axhline(1, color="0.4", lw=0.5, ls=(0, (3, 2)))
        a.axhline(0, color="0.6", lw=0.4)
        for t_, m_ in zip(g.t, g.mw):
            a.axvline(t_, color="#c44e52", lw=0.5, alpha=0.7)
            a.text(t_, 1.02, f"{int(t_)}\n{m_:.1f}", transform=a.get_xaxis_transform(), fontsize=4.5, ha="center", va="bottom", color="#c44e52")
        nm = Q.U[u]["name"]
        a.text(0.02, 0.95, f"{nm[0].upper() + nm[1:]}\n$M_c$ {r['mc']:.2f}, T {r['T']:.0f} yr; {'now $M_w$ ' + format(r['mw_deficit'], '.1f') if r['mw_deficit'] == r['mw_deficit'] else 'no deficit now'}, 50-yr P {r['p50_bpt']:.2f} (Poisson {r['p50_poisson']:.2f})",
               transform=a.transAxes, fontsize=5, va="top")
        a.set_ylim(-1.5, 2.5)
    for a in ax[:, 0]:
        a.set_ylabel("Deficit / $M_0(M_c)$")
    ax[-1, 0].set_xlim(1500, 2030)
    fig.tight_layout(h_pad=1.6)
    for a_ in fig.axes:
        P.darkgrid(a_)
    P.save(fig, "stats", "geodetic_deficit")
