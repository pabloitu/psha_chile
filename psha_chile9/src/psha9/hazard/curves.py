"""Check figures of the full trees of a HAZ run, from the psha_chile8 code as it is (hazard/curves_city.py and
shares_bar.py; paths and names only). Curves: PGA per site, the mean of each family (colour) and of the three combined
in rate space (black), the band 5 to 95 % of each family's tree and of the combined tree (psha_chile8: the envelope of
the tornado branches). Shares: at the combined PGA 475 yr, each family's rate of exceedance over the total, one stacked
bar per site, north to south. One set of figures per GMM set of the run (the trees run their union; the legend
names the set; CSN carries the flag of D-GMM-03). Reads the tree jobs and tables/shares.csv; writes
figs/curves/<set>/<site>.png, all.png and figs/shares/contribution_<set>.png/.pdf.

Usage: python -m psha9.hazard.curves
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from ..common.plots import apply, darkgrid
from . import combine as K
from . import jobs as J
from . import post as P
from . import tables as T
from .figs import COL, NAME

POE = J.CFG["poes"][0]
XLIM, YLIM = (0.005, 3.0), (1e-5, 0.2)
SHOW = 6.0
SET = {"proposed": "GMMs of the model", "csn_exact": "GMMs of the CSN model",
       "csn_nga": "GMMs of the CSN, crustal NGA-West2", "fit": "GMMs fitted on all events"}
FLAG = {"csn_exact": "crustal: Arteta et al. (2023), out of range for long ruptures"}


def style(ax):
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    darkgrid(ax)
    ax.grid(True, which="minor", lw=0.4)
    ax.axhline(POE, color="k", lw=0.8, ls="--")
    ax.text(XLIM[0] * 1.15, POE * 1.15, "10% in 50 yr", fontsize=10, color="0.15")


def panel(ax, s, ref, band, tot, tband, lv, name, fs=1.0):
    style(ax)
    for f in J.FAM:
        if np.nanmax(ref[f][s]) <= 0:
            continue
        ax.fill_between(lv, band[f][0][s], band[f][1][s], color=COL[f], alpha=0.3, lw=0)
        ax.plot(lv, ref[f][s], color=COL[f], lw=2)
    ax.fill_between(lv, tband[0][s], tband[1][s], color="0.3", alpha=0.18, lw=0)
    ax.plot(lv, tot[s], color="k", lw=2.4)
    x = P.iml(tot[s], lv, POE)
    if np.isfinite(x):
        ax.plot(x, POE, "o", ms=5, color="0.1", zorder=5)
        ax.annotate(f"{x:.2f} g", (x, POE), xytext=(9, -20), textcoords="offset points", fontsize=10 * fs,
                    color="0.1", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax.set_title(name, fontsize=15 * fs, loc="left")


def curves(rs, out, g):
    out.mkdir(parents=True, exist_ok=True)
    r0 = next(iter(rs.values()))
    m = list(r0["imtls"]).index("PGA")
    lv = r0["imtls"]["PGA"]
    ps = {f: [(r["curves"], r["w"])] for f, r in rs.items()}
    ref = {f: K.mean(p)[:, m] for f, p in ps.items()}
    band = {f: tuple(K.quantiles(p, (0.05, 0.95))[:, :, m]) for f, p in ps.items()}
    al = [(r["curves"], r["w"]) for r in rs.values()]
    tot = K.mean(al)[:, m]
    tband = tuple(K.quantiles(al, (0.05, 0.95))[:, :, m])
    hnd = [Line2D([], [], color=COL[f], lw=2, label=NAME[f]) for f in J.FAM] + [
        Line2D([], [], color="k", lw=2.4, label="all tectonic settings"),
        Patch(facecolor="0.6", edgecolor="none", alpha=0.5, label="5 to 95 % of the logic tree")]
    tl = SET.get(g, g) + (f"\n{FLAG[g]}" if g in FLAG else "")
    names = r0["names"]
    for s, c in enumerate(names):
        fig, ax = plt.subplots(figsize=(12, 6.75), layout="constrained")
        panel(ax, s, ref, band, tot, tband, lv, c, fs=1.6)
        ax.set_xlabel("PGA $[g]$", fontsize=18)
        ax.set_ylabel("Probability of exceedance - 1 year", fontsize=18)
        ax.tick_params(labelsize=15)
        ax.texts[0].set_fontsize(14)
        ax.legend(handles=hnd, loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=True, facecolor="white",
                  edgecolor="none", fontsize=15, title=tl, title_fontsize=12)
        fig.savefig(out / f"{c.replace(' ', '_')}.png", dpi=170, facecolor="white")
        plt.close(fig)
    nr = -(-(len(names) + 1) // 4)
    fig, axs = plt.subplots(nr, 4, figsize=(16, 3.5 * nr), sharex=True, sharey=True, layout="constrained")
    for k, ax in enumerate(axs.flat):
        if k >= len(names):
            ax.axis("off")
            continue
        panel(ax, k, ref, band, tot, tband, lv, names[k])
        if k % 4 == 0:
            ax.set_ylabel("Probability of exceedance - 1 year")
        if k >= len(names) - 4:
            ax.set_xlabel("PGA $[g]$")
            ax.xaxis.set_tick_params(labelbottom=True)
    fig.legend(handles=hnd, loc="center", frameon=True, facecolor="white", edgecolor="none", fontsize=14,
               bbox_to_anchor=(0.75, 0.5 / nr), title=tl, title_fontsize=12)
    fig.savefig(out / "all.png", dpi=150, facecolor="white")
    plt.close(fig)


def shares(d, out, g):
    out.mkdir(parents=True, exist_ok=True)
    d = d[(d.gmm == g) & (d.imt == "PGA") & np.isclose(d.poe, POE)].reset_index(drop=True)
    n = len(d)
    fig, ax = plt.subplots(figsize=(10.5, 0.5 * n + 1.6), layout="constrained")
    for i, r in d.iterrows():
        left = 0.0
        for f in J.FAM:
            v = r[f]
            ax.barh(i, v, left=left, height=0.62, color=COL[f], edgecolor="0.9", lw=1.5)
            if v >= SHOW:
                ax.text(left + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=11,
                        color="0.1" if f == "crustal" else "white")
            left += v
        x = f"{r.all_g:.2f} g" if np.isfinite(r.all_g) else "–"
        ax.text(102.5, i, x, ha="left", va="center", fontsize=12, color="0.15")
    ax.set_yticks(np.arange(n))
    ax.set_yticklabels(d.site, fontsize=13, color="0.15")
    ax.set_ylim(n - 0.4, -1.4)
    ax.set_xlim(0, 113)
    darkgrid(ax)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0", "25", "50", "75", "100 %"], fontsize=11, color="0.35")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", which="minor", visible=False)
    ax.tick_params(length=0, pad=6)
    x = 0
    for f in J.FAM:
        ax.text(x, -1.05, "■", color=COL[f], fontsize=15, va="center", ha="left")
        ax.text(x + 3.2, -1.05, NAME[f], color="0.15", fontsize=13, va="center", ha="left")
        x += 17
    ax.text(100, -1.05, "share of the 475-yr hazard (%)", color="0.45", fontsize=11, va="center", ha="right")
    ax.text(102.5, -1.05, "PGA 475 yr", color="0.45", fontsize=11, va="center", ha="left")
    ax.set_title(SET.get(g, g) + (f" ({FLAG[g]})" if g in FLAG else ""), fontsize=11, color="0.45", loc="left")
    for ext in ("png", "pdf"):
        fig.savefig(out / f"contribution_{g}.{ext}", dpi=170, facecolor="white")
    plt.close(fig)


def main():
    fd = J.run_dir() / "figs"
    rs = T.trees()
    if len(rs) < 3:
        raise SystemExit("the three trees are not all done")
    sh = pd.read_csv(J.run_dir() / "tables" / "shares.csv")
    for g, r in T.bysets(rs).items():
        apply(size=12)
        curves(r, fd / "curves" / g, g)
        apply(size=13)
        shares(sh, fd / "shares", g)
    print(f"wrote {fd / 'curves'} and {fd / 'shares'}")


if __name__ == "__main__":
    main()
