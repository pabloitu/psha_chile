"""Calibration of the classification (topic 19 of the audit), redrawn from the tables of trials/calibration and
trials/method_review (21 Nov, cat-08 setting): the end of the band at 60 km, the mechanism rule, the events without
a depth, the withheld-mechanism test and the method review. Writes figures/out/catalog/calib_*.png. Run from
psha_chile9 with PYTHONPATH=src."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.common.plots.colors import CLASS_COLOR, CLASS_NAME, FAMILY_COLOR, SERIES, apply, darkgrid

CAL = P.ROOT / "trials/calibration"
REV = P.ROOT / "trials/method_review"
UNITS = [("interface", "interface"), ("seg1", "interface 45.6–37° S"), ("seg2", "interface 37–32° S"), ("seg3", "interface 32–26° S"),
         ("seg4", "interface 26–17.6° S"), ("intraslab_shallow", "in-slab, shallow"), ("intraslab_intermediate", "in-slab, intermediate"),
         ("forearc", "crustal, forearc")]
UCOL = {u: CLASS_COLOR["interface" if u.startswith("seg") else u] for u, _ in UNITS}
FAM = [("interface", FAMILY_COLOR["interface"], "interface"), ("inslab", FAMILY_COLOR["in-slab"], "in-slab"),
       ("crustal", FAMILY_COLOR["crustal"], "crustal")]


def refit(s):
    return pd.read_csv(CAL / f"refit_{s}.csv").set_index("unit")


def pair(ax, units, num, den, lo, hi):
    """Per unit, N(>= 5) and N(>= 7) of one setting over another, class colours."""
    x = np.arange(len(units))
    for q, off, al in (("N5", -0.19, 1.0), ("N7", 0.19, 0.45)):
        v = [num.loc[u, q] / den.loc[u, q] for u, _ in units]
        ax.bar(x + off, v, 0.38, color=[UCOL[u] for u, _ in units], alpha=al)
    ax.axhline(1, color="0.15", lw=0.8, ls=":")
    ax.set_xticks(x, [n for _, n in units], rotation=30, ha="right")
    ax.set_ylim(lo, hi)
    h = [plt.Rectangle((0, 0), 1, 1, color="0.35"), plt.Rectangle((0, 0), 1, 1, color="0.35", alpha=0.45)]
    ax.legend(h, ["N(≥ 5)", "N(≥ 7)"], loc="upper right", ncol=2, frameon=False)


def end60(size):
    apply(size)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw=dict(wspace=0.35, width_ratios=[1, 1.3]))
    t = np.linspace(40, 80, 400)
    ax[0].plot(t, (t <= 60).astype(float), color="0.15", lw=2, label="sharp end at 60 km (used)")
    ax[0].plot(t, np.clip((65 - t) / 10, 0, 1), color=SERIES[0], ls="--", lw=2, label="fade 55–65 km")
    ax[0].set_xlabel("slab interface depth at the epicentre (km)")
    ax[0].set_ylabel("factor on the interface weight")
    ax[0].set_ylim(-0.05, 1.1)
    ax[0].legend(frameon=False, loc="center left")
    pair(ax[1], UNITS, refit("w15_fade"), refit("w15"), 0.98, 1.02)
    ax[1].set_ylabel("rate with the fade / rate with the sharp end")
    for a in ax:
        darkgrid(a)
    return P.save(fig, "catalog", "calib_end60", pdf=False, slide=True)


def mech(size):
    apply(size)
    T = pd.read_csv(CAL / "mech_factor_ranges_type.csv")
    T = T[T.depths.str.startswith("best")].reset_index(drop=True)
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw=dict(wspace=0.3, width_ratios=[1.25, 1]))
    a = ax[0]
    lab = ["m ≤ 1", "1 < m ≤ 2,\nreverse", "1 < m ≤ 2,\nother", "m > 2,\nreverse", "m > 2,\nother"]
    col = [SERIES[0], SERIES[0], "0.6", "0.6", "0.6"]
    y, lo, hi = T.ratio.to_numpy(), T.p05.to_numpy(), np.minimum(T.p95.to_numpy(), 12)
    a.bar(range(5), y, color=col, alpha=0.85)
    a.errorbar(range(5), y, yerr=[y - lo, hi - y], fmt="none", ecolor="0.15", lw=1.2, capsize=4)
    a.axhline(1, color="0.15", ls=":", lw=0.8)
    a.set_xticks(range(5), lab, fontsize=size - 2)
    a.set_yscale("log")
    a.set_ylim(0.03, 20)
    a.set_ylabel("share within 5 km of the interface /\nshare beyond the band")
    a.set_xlabel("mechanism, Kagan misfit m to the interface plane")
    pair(ax[1], [u for u in UNITS if not u[0].startswith("seg")], refit("w15_near2"), refit("w15"), 0.7, 1.15)
    ax[1].set_ylabel("rate, near-pass rule / hard cut at m = 1")
    for a in ax:
        darkgrid(a)
    return P.save(fig, "catalog", "calib_mech", pdf=False, slide=True)


def nodepth(size):
    apply(size)
    T = pd.read_csv(CAL / "nodepth_trial.csv")
    rows = [("real depth", None), ("shares of\nneighbours", "shares"), ("default\n33 ± 25 km", "default 33 ± 25 km"), ("default\n10 ± 25 km", "default 10 ± 25 km")]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw=dict(wspace=0.3))
    for a, part, tag in zip(ax, ["slab top <= 60 km", "slab top > 60 km"], ["slab interface ≤ 60 km", "slab interface > 60 km"]):
        q = T[T.events == part].set_index("method")
        x, b = np.arange(len(rows)), np.zeros(len(rows))
        for f, col, lab in FAM:
            v = np.array([q[f"true_{f}"].iloc[0] if m is None else q.loc[m, f"sum_{f}"] for _, m in rows])
            a.bar(x, v, 0.6, bottom=b, color=col, label=lab)
            b += v
        a.set_xticks(x, [r[0] for r in rows])
        a.set_ylabel("summed class weight, Mw ≥ 4.5")
        n = f"{int(q.n.iloc[0]):,}".replace(",", " ")
        a.text(0.02, 0.97, f"{tag}\n{n} events, depth withheld", transform=a.transAxes, va="top")
        a.set_ylim(0, b.max() * 1.25)
        darkgrid(a)
    h, l = ax[1].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.13))
    return P.save(fig, "catalog", "calib_nodepth", pdf=False, slide=True)


def withheld(size):
    apply(size)
    T = pd.read_csv(CAL / "withheld_scores.csv")
    R = pd.read_csv(CAL / "withheld_reliability.csv")
    A = T[T.block == "all"].set_index("setting")
    xs = [10, 12.5, 15]
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.4), gridspec_kw=dict(wspace=0.4))
    a = ax[0]
    a.plot(xs, [A.loc[f"w{x:g}", "brier"] for x in xs], "o-", color="0.15", lw=2, label="sharp end at 60 km (used)")
    a.plot(xs, [A.loc[f"w{x:g} fade", "brier"] for x in xs], "o--", color=SERIES[0], lw=2, label="fade 55–65 km")
    a.axhline(A.loc["constant", "brier"], color="0.15", lw=0.8, ls=":", label="one constant weight")
    a.set_xticks(xs)
    a.set_xlabel("band half-width (km)")
    a.set_ylabel("Brier score, lower is better")
    a.legend(frameon=False, loc="lower right")
    a = ax[1]
    for nm, col in (("w10", SERIES[0]), ("w12.5", SERIES[2]), ("w15", SERIES[3]), ("w15 fade", "0.6")):
        r = R[R.setting == nm]
        a.plot(r.mean_weight, r.observed, "o-", color=col, lw=2, label=nm.replace("w", "± ").replace(" fade", " km, fade") + ("" if "fade" in nm else " km"))
    a.plot([0, 1], [0, 1], color="0.15", ls=":", lw=0.8)
    a.set_xlim(0, 1)
    a.set_ylim(0, 1)
    a.set_xlabel("interface weight without the mechanism")
    a.set_ylabel("share of interface-like mechanisms")
    a.legend(frameon=False, loc="lower right")
    a = ax[2]
    a.plot(xs, [A.loc[f"w{x:g}", "sum_ratio"] for x in xs], "o-", color="0.15", lw=2)
    a.axhline(1, color="0.15", lw=0.8, ls=":")
    a.set_xticks(xs)
    a.set_xlabel("band half-width (km)")
    a.set_ylabel("summed interface weight /\ncount of interface-like mechanisms")
    for a in ax:
        darkgrid(a)
    n = f"{int(A.n.iloc[0]):,}".replace(",", " ")
    fig.text(0.01, 0.99, f"{n} events with a depth and a mechanism, the mechanism withheld", va="top")
    return P.save(fig, "catalog", "calib_withheld", pdf=False, slide=True)


def review(size):
    apply(size)
    B = pd.read_csv(REV / "bootstrap_vs_chosen.csv")
    fig, ax = plt.subplots(1, 2, figsize=(12, 0.38 * len(B) + 1.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    y = np.arange(len(B))[::-1]
    for a, k, name in ((ax[0], "lit", "110 events with a class in the literature"), (ax[1], "mech", "1 490 events, mechanism withheld")):
        d, lo, hi = B[f"{k}_diff"], B[f"{k}_p05"], B[f"{k}_p95"]
        col = np.where(hi < 0, SERIES[2], np.where(lo > 0, SERIES[3], "0.5"))
        a.errorbar(d, y, xerr=[d - lo, hi - d], fmt="none", ecolor=col, lw=1.6)
        a.scatter(d, y, color=col, s=36, zorder=3)
        a.axvline(0, color="0.15", lw=1)
        a.set_xlabel("Brier change against the chosen setting")
        a.set_title(name, loc="left")
        darkgrid(a)
    ax[0].set_yticks(y, B.setting)
    ax[0].set_ylim(-0.7, len(B) - 0.3)
    h = [plt.Line2D([], [], marker="o", ls="", color=c, ms=7) for c in (SERIES[2], "0.5", SERIES[3])]
    fig.legend(h, ["better than the chosen setting", "within noise", "worse"], loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    return P.save(fig, "catalog", "calib_review", pdf=False, slide=True)


def main(size=12):
    return [f(size) for f in (end60, mech, nodepth, withheld, review)]


if __name__ == "__main__":
    print(*main(), sep="\n")
