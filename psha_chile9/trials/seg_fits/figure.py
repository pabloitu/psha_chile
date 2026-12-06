"""Trial figure for the seg3 question: a) expected / observed Mw >= 7 inside the table per segment and fit (segfits.csv);
b) each segment's share of the margin's Mw >= 5.1 since 1964 (all, declustered) against its share of Mw >= 7 since
1905 (shares.csv); c) Mw >= 5.1 interface weight per year on seg3 and seg2 (years.csv).

Usage: python trials/seg_fits/figure.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

from psha9.common.plots import INK, SERIES, apply

TD = Path(__file__).resolve().parent
SEGS = [f"seg{i}" for i in range(1, 8)]
LAB = {"seg1": "seg1 45.6–37°", "seg2": "seg2 37–32°", "seg3": "seg3 32–29.9°", "seg4": "seg4 29.9–26°",
       "seg5": "seg5 26–23.3°", "seg6": "seg6 23.3–19.1°", "seg7": "seg7 19.1–15.5°"}
FITS = {"own": ("own b (tree)", SERIES[0]), "shared": ("margin b (tree)", SERIES[1]),
        "noseq": ("own b, first aftershock year out", SERIES[2]), "split": ("margin MFD × declustered share", SERIES[3])}


def main():
    x = pd.read_csv(TD / "segfits.csv")
    s = pd.read_csv(TD / "shares.csv").set_index("unit")
    y = pd.read_csv(TD / "years.csv")
    apply()
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.6), layout="constrained", gridspec_kw=dict(width_ratios=[1.1, 1, 1.3]))
    a = ax[0]
    yy = np.arange(len(SEGS))
    for j, (k, (lab, col)) in enumerate(FITS.items()):
        q = x[x.fit == k].set_index("unit").reindex(SEGS)
        ok = q.ok7.astype(bool).to_numpy()
        a.plot(q["exp/obs7"][ok], (yy + (j - 1.5) * 0.16)[ok], "o", ms=5, color=col, label=lab)
        a.plot(q["exp/obs7"][~ok], (yy + (j - 1.5) * 0.16)[~ok], "o", ms=5, color=col, mfc="white")
    a.axvline(1, color=INK, lw=0.8)
    a.set_xscale("log")
    a.set_xticks([0.5, 1, 2], ["0.5", "1", "2"])
    a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a.set_yticks(yy, [LAB[u] for u in SEGS])
    a.set_ylim(len(SEGS) - 0.5, -0.5)
    a.set_xlabel("expected / observed, Mw ≥ 7 inside the table")
    a.set_title("a) record check per segment (open: outside the band)", fontsize=9, loc="left")
    a.legend(fontsize=6.5, loc="lower right")
    b = ax[1]
    for k, (col, lab) in {"share_full": (SERIES[0], "Mw ≥ 5.1 since 1964, all"),
                          "share_nn": (SERIES[3], "Mw ≥ 5.1 since 1964, declustered"),
                          "obs7_share": (INK, "Mw ≥ 7 since 1905")}.items():
        b.plot(100 * s.loc[SEGS, k], yy, "s" if k == "obs7_share" else "o", ms=5, color=col, label=lab,
               mfc="none" if k == "obs7_share" else col)
    b.set_yticks(yy, [])
    b.set_ylim(len(SEGS) - 0.5, -0.5)
    b.set_xlabel("share of the margin (%)")
    b.set_title("b) where the events are", fontsize=9, loc="left")
    b.legend(fontsize=6.5, loc="lower right")
    c = ax[2]
    for u, col in (("seg3", SERIES[0]), ("seg2", SERIES[1])):
        q = y[y.unit == u]
        c.bar(q.year + (0.2 if u == "seg2" else -0.2), q.w5, width=0.4, color=col, label=f"{LAB[u]}, all")
        c.plot(q.year, q.w5_nn, "-", lw=1, color=col, alpha=0.9, label=f"{LAB[u]}, declustered")
    for u, t0, lab in (("seg2", 2010.15, "Maule 2010"), ("seg3", 2015.71, "Illapel 2015")):
        h = y[(y.unit == u) & (y.year == int(t0))].w5.iloc[0]
        c.annotate(lab, (int(t0), h), xytext=(-8 if u == "seg2" else 8, 0), textcoords="offset points", fontsize=7,
                   ha="right" if u == "seg2" else "left", va="center", color=INK)
    c.set_xlabel("year")
    c.set_ylabel("interface weight of Mw ≥ 5.1 per year")
    c.set_title("c) one aftershock year against the rest", fontsize=9, loc="left")
    c.legend(fontsize=6.5, loc="upper left")
    fig.savefig(TD / "segfits.png", dpi=200)


if __name__ == "__main__":
    main()
