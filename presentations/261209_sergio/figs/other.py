"""Source and ground-motion figures of the 9 Dec deck, replotted from existing tables (nothing is computed anew
except the binned bias of the in-slab residuals of gmm-03).

Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/other.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from psha9.common.plots import FAMILY_COLOR, INK, apply, darkgrid, maps as M
from psha9.gmm import residuals as R

OUT = Path(__file__).resolve().parents[1] / "figures"
RUNS = M.ROOT / "runs"
NAME = {"P20_SA": "Parker 2020", "AG20_SAM": "Abrahamson & Gülerce 2020", "Z16": "Zhao 2016", "K20_SAM": "Kuehn 2020",
        "M17": "Montalva 2017", "Y97": "Youngs 1997", "I17": "Idini 2017"}


def moment(size=13):
    """Mw >= 8 since 1830 per master unit: the record against the moment-constrained list at coupling 0.8
    (docs/methods/INTERFACE_SEGMENTATION.md section 4.5, trials/master_segments/geo_units.csv; stats-11)."""
    apply(size=size)
    lab = ["19.1–15.5° S", "23.3–19.1° S", "25.5–23.3° S", "29.9–25.5° S", "37–29.9° S", "45.55–37° S",
           "Six segments,\nsummed", "Full\nmargin"]
    ex = [2.6, 3.3, 3.7, 6.0, 5.2, 2.3, 23.2, 11.9]
    ob = [2.3, 1.9, 1.0, 1.7, 5.0, 2.3, 14.1, 14.0]
    x = np.r_[np.arange(6), 6.6, 7.8]
    c = FAMILY_COLOR["interface"]
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.bar(x - 0.19, ob, 0.36, color="0.45", label="Observed")
    ax.bar(x + 0.19, ex, 0.36, color=c, label="Expected from the plate budget, coupling 0.8")
    for i in (6, 7):
        ax.text(x[i] - 0.24, ob[i] + 0.4, f"{ob[i]:.1f}", ha="center", fontsize=size - 3.5)
        ax.text(x[i] + 0.24, ex[i] + 0.4, f"{ex[i]:.1f}", ha="center", fontsize=size - 3.5)
    ax.axvline(5.8, color="0.4", lw=0.8)
    ax.set_xticks(x, lab, rotation=40, ha="right", rotation_mode="anchor", fontsize=size - 2)
    ax.set(ylabel="$M_\\mathrm{w} \\geq 8$ events since 1830", ylim=(0, 26))
    darkgrid(ax, minor=False)
    ax.grid(False, axis="x")
    ax.legend(loc="upper left", fontsize=size - 2)
    fig.subplots_adjust(left=0.11, right=0.99, top=0.98, bottom=0.27)
    fig.savefig(OUT / "if_moment_units.png", dpi=300)
    plt.close(fig)


def faults(size=13):
    """Change of the total PGA 475 yr when the faults are taken out (tornado row of haz-02, kept in haz-08)."""
    apply(size=size)
    t = pd.read_csv(RUNS / "hazard/haz-08/tables/tornado.csv")
    t = t[(t.row == "no_faults") & (t.imt == "PGA") & (t.poe > 0.002)]
    order = ["Arica", "Iquique", "Antofagasta", "Copiapó", "La Serena", "Valparaíso", "Santiago centro",
             "Santiago Peñalolén", "Concepción", "Pucón", "Valdivia", "Puerto Montt", "Hornopirén", "Puerto Aysén",
             "Punta Arenas", "Puerto Williams"]
    v = t.set_index("site").total_pct[order]
    y = np.arange(len(v))[::-1]
    fig, ax = plt.subplots(figsize=(5.6, 4.9))
    col = [FAMILY_COLOR["crustal"] if abs(a) >= 5 else "0.55" for a in v]
    ax.barh(y, v, 0.68, color=col)
    for yy, a in zip(y, v):
        if abs(a) >= 5:
            ax.text(a - 1.5, yy, f"−{abs(a):.0f} %", ha="right", va="center", fontsize=size - 2.5)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(y, [s.replace("Santiago Peñalolén", "Santiago, San Ramón") for s in order])
    ax.set(xlim=(-118, 8), xlabel="PGA 475 yr without the faults, change (%)", ylim=(-0.7, len(v) - 0.3))
    ax.tick_params(axis="y", length=0)
    darkgrid(ax, minor=False)
    ax.grid(False, axis="y")
    fig.subplots_adjust(left=0.39, right=0.97, top=0.99, bottom=0.14)
    fig.savefig(OUT / "flt_where.png", dpi=300)
    plt.close(fig)
    print(v.round(1).to_dict())


def gmm_bias(size=13):
    """Bias on the large events per model, three periods, 90 % interval; the chosen models in the family colour
    (gmm-03 stats.csv; p_best of the screened ranking, trials/gmm_sets/screened_boot.csv)."""
    apply(size=size)
    s = pd.read_csv(RUNS / "gmm/gmm-03/stats.csv")
    b = pd.read_csv(M.ROOT / "trials/gmm_sets/screened_boot.csv")
    sets = {"interface": ("m65", "Interface, $M_\\mathrm{w} \\geq 6.5$", ["P20_SA", "AG20_SAM", "Z16"]),
            "inslab": ("m60", "In-slab, $M_\\mathrm{w} \\geq 6.0$", ["P20_SA", "Z16"])}
    fam = {"interface": FAMILY_COLOR["interface"], "inslab": FAMILY_COLOR["in-slab"]}
    mk = {"PGA": "o", "SA(0.2)": "s", "SA(1.0)": "^"}
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 4.4), sharex=True)
    for ax, (cls, (sub, tag, keep)) in zip(axs, sets.items()):
        pb = b[(b.cls == cls) & (b.subset == sub)].set_index("gmm").p_best
        ks = keep + sorted([k for k in NAME if k not in keep], key=lambda k: -pb[k])
        n = int(b[(b.cls == cls) & (b.subset == sub)].n_ev.iloc[0])
        for i, k in enumerate(ks):
            y = len(ks) - 1 - i
            c = fam[cls] if k in keep else "0.5"
            for j, (imt, m) in enumerate(mk.items()):
                r = s[(s.cls == cls) & (s.subset == sub) & (s.gmm == k) & (s.imt == imt)].iloc[0]
                ax.errorbar(r.bias, y + 0.22 * (1 - j), xerr=1.645 * r.bias_se, color=c, marker=m, ms=6.5, lw=1.4,
                            capsize=0, mec="white", mew=0.6)
            ax.text(1.02, y, f"{pb[k]:.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=size - 2,
                    color=INK if k in keep else "0.45")
        ax.text(1.02, len(ks) - 0.35, "$p_\\mathrm{best}$", transform=ax.get_yaxis_transform(), va="center",
                fontsize=size - 2)
        ax.axvline(0, color=INK, lw=0.9)
        ax.set_yticks(range(len(ks)), [NAME[k] for k in ks[::-1]])
        ax.set(xlim=(-1.0, 0.75), ylim=(-1.35, len(ks) - 0.1))
        ax.set_xlabel("Bias, ln(observed / predicted)")
        ax.tick_params(axis="y", length=0)
        ax.text(0.03, 0.035, f"{tag}, {n} events", transform=ax.transAxes, fontsize=size - 1.5)
        darkgrid(ax, minor=False)
        ax.grid(False, axis="y")
    hs = [Line2D([], [], ls="", marker=m, ms=6.5, color="0.3", label=k.replace("SA(", "SA(").replace(")", " s)"))
          for k, m in mk.items()]
    hs += [Line2D([], [], color="0.3", lw=1.4, label="90 % interval")]
    fig.legend(handles=hs, loc="lower center", ncol=4, fontsize=size - 2, columnspacing=1.5, handletextpad=0.3)
    fig.subplots_adjust(left=0.215, right=0.95, top=0.98, bottom=0.26, wspace=0.9)
    fig.savefig(OUT / "gm_bias_large.png", dpi=300)
    plt.close(fig)


def m17(size=13):
    """In-slab PGA residuals against hypocentral distance, bias per bin with its 90 % interval (gmm-03 residuals;
    the bins of trials/m17_slab/fig.py)."""
    apply(size=size)
    d = pd.read_csv(RUNS / "gmm/gmm-03/records.csv", usecols=["record_id", "rhypo"])
    r = pd.read_csv(RUNS / "gmm/gmm-03/residuals_inslab.csv.gz")
    r = r[r.imt == "PGA"].merge(d, on="record_id")
    edges = [30, 60, 80, 100, 150, 200, 300]
    look = {"M17": ("#e0641e", 2.8, 8), "P20_SA": (FAMILY_COLOR["in-slab"], 1.3, 5.5), "Z16": ("#2166ac", 1.3, 5.5)}
    fig, ax = plt.subplots(figsize=(6.0, 4.3))
    for j, (k, (c, lw, ms)) in enumerate(look.items()):
        f = r[r.gmm == k]
        xs, ys, es = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            g = f[(f.rhypo >= lo) & (f.rhypo < hi)]
            b, se = R.bias(g.r.to_numpy(), g.event_id.to_numpy())[:2]
            xs.append(np.sqrt(lo * hi) * (1 + 0.03 * (j - 1)))
            ys.append(b)
            es.append(1.645 * se)
        ax.errorbar(xs, ys, es, color=c, marker="o", ms=ms, lw=lw, capsize=0, label=NAME[k], zorder=5 - j,
                    mec="white", mew=0.6)
        if k == "M17":
            print("M17 bias per bin", np.round(ys, 2), np.round(es, 2))
    f = r[r.gmm == "M17"]
    for lo, hi in zip(edges[:-1], edges[1:]):
        n = f[(f.rhypo >= lo) & (f.rhypo < hi)].event_id.nunique()
        ax.text(np.sqrt(lo * hi), -1.2, f"{n}", ha="center", fontsize=size - 3, color="0.35")
    ax.text(31, -1.2, "events", ha="left", fontsize=size - 3, color="0.35")
    ax.axhline(0, color=INK, lw=0.9)
    ax.set(xscale="log", xlim=(29, 320), ylim=(-1.35, 1.35), xlabel="Hypocentral distance (km)",
           ylabel="Bias, ln(observed / predicted)")
    ax.set_xticks([30, 50, 100, 200, 300], ["30", "50", "100", "200", "300"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    darkgrid(ax)
    ax.legend(loc="upper center", ncol=3, fontsize=size - 2.5, columnspacing=1.0, handletextpad=0.4)
    fig.subplots_adjust(left=0.15, right=0.98, top=0.98, bottom=0.16)
    fig.savefig(OUT / "gm_m17_near.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    import matplotlib.ticker  # noqa: F401
    moment()
    faults()
    gmm_bias()
    m17()
