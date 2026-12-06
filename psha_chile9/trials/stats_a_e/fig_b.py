"""Trial, not used by the pipeline: figure for decision b of brief STATS_01 (the in-slab period, D-STA-05).
Top: observed cumulative rates and tapered fits of the in-slab units from 1964 and from 1905. Bottom: Mw 7.0-7.4 and
Mw >= 7.5 per period, the number the fit from 1964 expects (Poisson 5-95 %) and the weighted number observed.

Usage: python trials/stats_a_e/fig_b.py runs/stats/stats-01
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import alt
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

OPT = [("From 1964 (as now)", 1964, "#2166ac"), ("From 1905", 1905, "#e0641e")]
PER = [(1905, 1964), (1964, 1976), (1976, None)]
BANDS = [(7.0, 7.5, "7.0–7.4"), (7.5, 10.0, "≥ 7.5")]

if __name__ == "__main__":
    run = R.ROOT / sys.argv[1]
    d, U, te, T, lim = alt.setup(run)
    FG.rc()
    us = R.S["inslab"]["units"]
    c = G.centres()
    m, t = d.mw.to_numpy(), d.t.to_numpy()
    fig, ax = plt.subplots(2, 3, figsize=(6.9, 4.6))
    rows = []
    for j, u in enumerate(us):
        a = ax[0, j]
        xx = np.arange(5.0, 8.4, 0.01)
        fs = {}
        for i, (lab, since, col) in enumerate(OPT):
            f = fs[since] = R.fit(d, u, dict(U[u], since=since), te, T, "taper", nboot=0)
            r = np.where(f["T"] > 0, f["cnt"] / np.where(f["T"] > 0, f["T"], 1), 0.0)
            s = r > 0
            a.plot(c[s], np.cumsum(r[::-1])[::-1][s], "o", ms=2.4, color=col, mec="white", mew=0.25)
            a.plot(xx, G.n_ge(f, xx), color=col, lw=0.8, label=lab)
            e, o, ok = G.check(f, 7.0)
            a.text(0.04, 0.11 - 0.07 * i, f"$b$ {f['b']:.2f}, $M_\\mathrm{{w}} \\geq 7$: {e:.1f} fitted, {o:.1f} observed{'' if ok else ', outside'}",
                   transform=a.transAxes, fontsize=5.2, color=col)
        nm = U[u]["name"]
        a.text(0.96, 0.97, nm[0].upper() + nm[1:], transform=a.transAxes, ha="right", va="top", fontsize=6.5)
        a.set(yscale="log", xlim=(4.9, 8.4), ylim=(2e-4, 100))
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
        a.tick_params(labelsize=6)
        # per period, with the fit from 1964
        f = fs[1964]
        w = d["W_" + u].to_numpy() * G.magw(d.mw_sigma.to_numpy(), f["b"])
        a = ax[1, j]
        x0, lab = 0, []
        for lo, hi, bl in BANDS:
            for y0, y1 in PER:
                y1 = y1 or te
                e = float(G.n_ge(f, lo) - (G.n_ge(f, hi) if hi < 10 else 0)) * (y1 - y0)
                k = (t >= y0) & (t < y1) & (m >= lo - 1e-6) & (m < hi - 1e-6)
                o = w[k].sum()
                qlo, qhi = stats.poisson.ppf([0.05, 0.95], e)
                a.bar(x0, qhi - qlo, bottom=qlo, width=0.6, color="0.55", alpha=0.35, lw=0)
                a.plot([x0 - 0.3, x0 + 0.3], [e, e], color="0.15", lw=1)
                a.plot(x0, o, "o", ms=4, color=FG.color(U[u]), mec="k" if not qlo - 0.5 <= o <= qhi + 0.5 else "none", mew=0.9)
                lab.append(f"{y0}–\n{int(y1) - (y1 == int(y1))}")
                rows.append(dict(unit=u, band=bl, period=f"{y0}–{int(y1) - (y1 == int(y1))}", fitted=e, observed=o, events=int((k & (d['W_' + u].to_numpy() > 0)).sum())))
                x0 += 1
            a.text(x0 - 2, 0.97, f"$M_\\mathrm{{w}}$ {bl}", transform=a.get_xaxis_transform(), ha="center", va="top", fontsize=6)
            x0 += 0.5
        a.set_xticks([0, 1, 2, 3.5, 4.5, 5.5], lab, fontsize=5.5)
        a.set_ylim(top=a.get_ylim()[1] * 1.15)
        a.tick_params(axis="y", labelsize=6)
        a.grid(axis="x", visible=False)
    ax[0, 0].set_ylabel("Annual rate", fontsize=7)
    ax[1, 0].set_ylabel("Number of events", fontsize=7)
    fig.tight_layout(rect=(0, 0.05, 1, 1), pad=0.4)
    h = [plt.Line2D([], [], color=col, lw=0.8, marker="o", ms=2.4) for _, _, col in OPT] + [plt.Line2D([], [], color="0.15", lw=1),
         plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.35, lw=0), plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4),
         plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4, mec="k", mew=0.9)]
    fig.legend(h, [q[0] for q in OPT] + ["Fitted (from 1964)", "Poisson 5–95 %", "Observed", "Observed, outside"], loc="lower center", ncol=6, fontsize=6, frameon=False)
    FG.save(fig, alt.HERE / "b_inslab.png")
    x = pd.DataFrame(rows)
    x.round(2).to_csv(alt.HERE / "b_periods.csv", index=False)
    print(x.round(1).to_string(index=False))
    # the old intermediate events of Mw 7.0-7.4
    e = d[(d["W_intraslab_intermediate"] > 0) & (d.t >= 1905) & (d.t < 1964) & (d.mw >= 6.95)]
    print(e.assign(w=e["W_intraslab_intermediate"].round(2))[["time", "lat", "mw", "mw_sigma", "mw_kind", "mw_type", "depth", "depth_kind", "basis", "w"]].to_string(index=False))
    print(e.groupby("mw_kind")["W_intraslab_intermediate"].agg(["size", "sum"]).round(1), e.groupby("basis")["W_intraslab_intermediate"].agg(["size", "sum"]).round(1))
