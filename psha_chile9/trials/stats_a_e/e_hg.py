"""Trial, not used by the pipeline: decision e of brief STATS_01 (Q-49). Hakimhashemi and Grünthal (2012) with the
magnitude lowered step by step: the year it returns for the class Mw >= m and for the band [m, m + 0.5), on the
catalogue (events inside the areas) and on synthetic catalogues with the table of the fits as the truth.

Synthetic: Poisson times from 1500, exponential magnitudes (b and rate of Mw >= 7 below), every event before the step
of its magnitude kept with probability KEEP.

Usage: python trials/stats_a_e/e_hg.py runs/stats/stats-01
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import alt
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

MS = np.round(np.arange(7.0, 8.51, 0.1), 1)
B, N7, KEEP, NSIM = 1.0, 0.7, 0.15, 200
TABLE = sorted(tuple(q) for q in R.S["completeness"]["historical"])


def years(m, t):
    return [(TB.hg2012(t[m >= q - 1e-6]), TB.hg2012(t[(m >= q - 1e-6) & (m < q + 0.5 - 1e-6)]), int((m >= q - 1e-6).sum())) for q in MS]


def synthetic(rng, te):
    n = rng.poisson(N7 * (te - 1500))
    m, t = np.round(7.0 + np.floor(rng.exponential(1 / (B * G.LN10), n) / 0.1) * 0.1, 1), rng.uniform(1500, te, n)
    y = np.full(n, np.inf)
    for mf, yy in TABLE:
        y[m >= mf - 1e-6] = yy
    k = (t >= y) | (rng.uniform(size=n) < KEEP)
    return m[k], t[k]


if __name__ == "__main__":
    run = R.ROOT / sys.argv[1]
    d, U, te, T, lim = alt.setup(run)
    e = d[d.in_area & (d.mw >= 6.95)]
    cat = np.array(years(e.mw.to_numpy(), e.t.to_numpy()), float)
    sim = np.array([years(*synthetic(np.random.default_rng(s), te)) for s in range(NSIM)], float)
    x = pd.DataFrame(dict(mw_from=MS, events=cat[:, 2].astype(int), class_year=cat[:, 0].round(0), band_year=cat[:, 1].round(0),
                          synth_class_median=np.nanmedian(sim[:, :, 0], 0).round(0), synth_class_p10=np.nanpercentile(sim[:, :, 0], 10, 0).round(0),
                          synth_class_p90=np.nanpercentile(sim[:, :, 0], 90, 0).round(0), synth_class_returns=np.isfinite(sim[:, :, 0]).mean(0).round(2),
                          synth_band_median=np.nanmedian(sim[:, :, 1], 0).round(0), synth_band_returns=np.isfinite(sim[:, :, 1]).mean(0).round(2),
                          true_year=[min(y for mf, y in TABLE if mf <= q + 1e-6) for q in MS]))
    x.to_csv(alt.HERE / "e_hg.csv", index=False)
    print(x.to_string(index=False))
    FG.rc()
    fig, ax = plt.subplots(1, 2, figsize=(6.9, 2.9), sharey=True)
    st = lambda a: a.step([q[0] - 0.05 for q in TABLE] + [8.6], [q[1] for q in TABLE] + [TABLE[-1][1]], where="post", color="0.15", lw=0.9, label="Table of the fits")
    st(ax[0])
    ax[0].plot(MS, cat[:, 0], "o-", ms=3, lw=0.6, color="#2166ac", label=r"Class $M_\mathrm{w} \geq m$")
    ax[0].plot(MS, cat[:, 1], "s", ms=3, mfc="white", color="#e0641e", label=r"Band $m$ to $m + 0.4$")
    for q, y, n in zip(MS, cat[:, 0], cat[:, 2]):
        if np.isfinite(y):
            ax[0].text(q, y + 12, f"{int(n)}", fontsize=4.5, ha="center", color="0.35")
    ax[0].text(0.04, 0.05, "Catalogue (numbers: events in the class)", transform=ax[0].transAxes, fontsize=6)
    st(ax[1])
    ax[1].fill_between(MS, np.nanpercentile(sim[:, :, 0], 10, 0), np.nanpercentile(sim[:, :, 0], 90, 0), color="#2166ac", alpha=0.2, lw=0)
    ax[1].plot(MS, np.nanmedian(sim[:, :, 0], 0), "o-", ms=3, lw=0.6, color="#2166ac")
    ax[1].plot(MS, np.nanmedian(sim[:, :, 1], 0), "s", ms=3, mfc="white", color="#e0641e")
    ax[1].text(0.04, 0.05, f"{NSIM} synthetic catalogues, the table as the truth (band: 10–90 %)", transform=ax[1].transAxes, fontsize=6)
    for a in ax:
        a.set(xlabel=r"Lowest magnitude $m$", ylim=(1480, 2030))
        a.tick_params(labelsize=6)
    ax[0].set_ylabel("Year returned")
    fig.tight_layout(rect=(0, 0.08, 1, 1), pad=0.4)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=6, frameon=False)
    FG.save(fig, alt.HERE / "e_hg.png")
