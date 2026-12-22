"""Ground-motion figures of the 261218 deck, gm_*.png, from the stored files of gmm-08 (records, terms, residuals and
tables; the run folder is only read). Shown per class: the models the rule keeps on Mw >= 6.5 (tables/sets.csv) and one
model not kept: interface the last of that ranking (tables/select_boot.csv), in-slab Montalva et al. 2017 (Pablo,
18 Dec); the ranking itself shows the ten screened models, the crustal check all seven candidates. Computed here from the stored residuals: the bias per distance bin (residuals.bias), the bias of the
model's sets (select.set_bias) and the medians of the scaling figure (residuals.evaluate).

13.33 in wide, 200 dpi, no text below 18 pt. Run from the deck folder with the psha9 environment:
    python figs/gm_figs.py [data rank bias bw llh trends dist sigma z set scaling crustal]
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from scipy.stats import norm

HERE = Path(__file__).resolve().parents[1]
P9 = HERE.parents[1] / "psha_chile9"
sys.path.insert(0, str(P9 / "src"))
from psha9.common.plots import FAMILY_COLOR, INK, apply, darkgrid
from psha9.gmm import residuals as R
from psha9.gmm import select as C
from psha9.gmm.records import CFG
from psha9.gmm.run import common, model_keys

G = P9 / "runs/gmm/gmm-08"
OUT = HERE / "figures"
W, SZ, FS, Z90, BIG = 13.33, 19, 18, 1.645, 6.5 - 1e-6
SUB = ("interface", "inslab")
TAG = {"interface": "Interface", "inslab": "In-slab", "crustal": "Crustal"}
FAM = {"interface": FAMILY_COLOR["interface"], "inslab": FAMILY_COLOR["in-slab"], "crustal": FAMILY_COLOR["crustal"]}
NAME = {"P20_SA": "Parker 2020", "AG20_SAM": "Abrahamson & Gülerce 2020", "Z16": "Zhao 2016", "K20_SAM": "Kuehn 2020",
        "M17": "Montalva 2017", "I17": "Idini 2017", "Y97": "Youngs 1997", "S20": "Si 2020", "A21": "Arteta 2021",
        "AB03": "Atkinson & Boore 2003", "ASK14": "Abrahamson 2014", "BSSA14": "Boore 2014",
        "CB14": "Campbell & Bozorgnia 2014", "CY14": "Chiou & Youngs 2014", "A23": "Arteta 2023", "AK14": "Akkar 2014",
        "B14": "Bindi 2014"}
COL = {"P20_SA": "#2166ac", "AG20_SAM": "#2e8b57", "Z16": "#e0641e", "K20_SAM": "#6a3d9a"}
MK = {"P20_SA": "o", "AG20_SAM": "s", "Z16": "D", "K20_SAM": "^"}
IMT = {"PGA": ("o", "#2166ac"), "SA(0.2)": ("s", "#e0641e"), "SA(1.0)": ("^", "#2e8b57")}
FOOT = "name in colour: in the model      * kept by the rule, sensitivity only      grey: not kept"

d = pd.read_csv(G / "records.csv")
m = pd.read_csv(G / "model_table.csv")
rk = pd.read_csv(G / "tables/select_boot.csv")
rk = rk[rk.subset == "m65"].sort_values("mean_rank")
ch = pd.read_csv(G / "tables/sets.csv").query("role == 'choice'").set_index("cls")
MODEL = {c: ch.model_set[c].split() for c in SUB}
KEPT = {c: ch.kept_r2[c].split() for c in SUB}
BAD = {c: rk[rk.cls == c].gmm.iloc[-1] for c in SUB} | {"inslab": "M17"}
SHOW = {c: KEPT[c] + [BAD[c]] for c in SUB}
MODEL["crustal"] = KEPT["crustal"] = model_keys("crustal")
SHOW["crustal"] = MODEL["crustal"] + [k for k in CFG["crustal"]["gmms"] if k not in MODEL["crustal"]]
T = {}


def terms(cls):
    if cls not in T:
        T[cls] = pd.read_csv(G / f"terms_{cls}.csv.gz").merge(d[["record_id", "mw", "rrup", "rhypo", "vs30"]], on="record_id")
    return T[cls]


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)
    print("saved", name, flush=True)


def panels(h, lab, tail, bot=1.0, top=0.6):
    """Panels side by side, each with lab inches for the model names on its left and tail inches on its right."""
    fig = plt.figure(figsize=(W, h))
    w = (W - sum(lab) - sum(tail)) / len(lab)
    x, axs = 0.0, []
    for a, b in zip(lab, tail):
        axs.append(fig.add_axes([(x + a) / W, bot / h, w / W, (h - bot - top) / h]))
        axs[-1].lab = (a - 0.3) / w
        x += a + w + b
    return fig, axs


def names(ax, ks, cls, y):
    ax.set_yticks(y, [NAME[k] + (" *" if k in KEPT[cls] and k not in MODEL[cls] else "") for k in ks])
    for t, k in zip(ax.get_yticklabels(), ks):
        t.set_color(ink(k, cls))
    ax.tick_params(axis="y", length=0)


def ink(k, cls):
    return FAM[cls] if k in MODEL[cls] else INK if k in KEPT[cls] else "0.4"


def head(ax, s):
    ax.text(-ax.lab, 1.03, s, transform=ax.transAxes, fontsize=SZ + 1, va="bottom")


def ihandles():
    return [Line2D([], [], ls="", marker=mk, ms=11, color="0.3", label=k.replace(")", " s)")) for k, (mk, _) in IMT.items()]


def data():
    fig, axs = plt.subplots(1, 3, figsize=(W, 5.4), sharey=True)
    for ax, cls in zip(axs, TAG):
        g = d[d.cls == cls]
        b = g[g.mw >= BIG]
        ax.scatter(g.rrup, g.mw, s=16, color=FAM[cls], alpha=0.45, lw=0, rasterized=True)
        ax.axhline(6.5, color=INK, lw=1.2, ls="--")
        ax.text(0.04, 0.96, f"{g.event_id.nunique()} events\n{len(g)} records", transform=ax.transAxes, va="top",
                fontsize=FS)
        ax.text(0.04, 6.56, f"Mw ≥ 6.5: {b.event_id.nunique()} events, {len(b)} records", transform=ax.get_yaxis_transform(),
                fontsize=FS, va="bottom", bbox=dict(fc="white", ec="none", alpha=0.75, pad=1.5))
        ax.set(xscale="log", xlim=(8, 330), ylim=(4.9, 9.1), xlabel="Rupture distance (km)")
        ax.set_xticks([10, 30, 100, 300], ["10", "30", "100", "300"])
        ax.xaxis.set_minor_formatter(mt.NullFormatter())
        ax.set_title(TAG[cls])
        darkgrid(ax)
    axs[0].set_ylabel("Mw")
    fig.subplots_adjust(left=0.065, right=0.99, top=0.91, bottom=0.17, wspace=0.06)
    save(fig, "gm_data")


def rank():
    fig, axs = panels(6.6, (3.55, 3.55), (0.9, 0.9), bot=1.55)
    for ax, cls in zip(axs, SUB):
        f = rk[rk.cls == cls].reset_index(drop=True)
        y = np.arange(len(f))[::-1]
        col = [FAM[cls] if k in KEPT[cls] else "0.55" for k in f.gmm]
        ax.hlines(y, f.mean_rank_5, f.mean_rank_95, color=col, lw=4.5)
        ax.scatter(f.mean_rank, y, s=130, color=col, edgecolor="white", lw=1.2, zorder=3)
        for yy, k, pb in zip(y, f.gmm, f.p_best):
            ax.text(1.05, yy, f"{pb:.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=FS,
                    color=INK if k in KEPT[cls] else "0.45")
        ax.text(1.05, len(f) - 0.1, "$p_\\mathrm{best}$", transform=ax.get_yaxis_transform(), va="center", fontsize=FS)
        names(ax, list(f.gmm), cls, y)
        ax.set(xlim=(0.5, 10.5), ylim=(-0.6, len(f) - 0.4), xlabel="mean rank")
        ax.set_xticks([1, 4, 7, 10])
        head(ax, f"{TAG[cls]}, Mw ≥ 6.5: {int(f.n_ev.iloc[0])} events")
        darkgrid(ax, minor=False)
        ax.grid(False, axis="y")
    fig.text(0.5, 0.035, "bar: 90 % of the bootstrap      " + FOOT, ha="center", fontsize=FS)
    save(fig, "gm_rank")


def strips(name, classes, sub, col, lo, hi, xlab, what, xlim, h, lab, tail, cloud=False, pbest=False, zero=True, ticks=None):
    """Rows the models, three periods per row: value with its interval from model_table.csv; optional cloud of the
    mean residual of every event and p_best column."""
    fig, axs = panels(h, lab, tail, bot=2.05)
    rng = np.random.default_rng(0)
    for ax, cls in zip(axs, classes):
        ks = SHOW[cls]
        s = m[(m.cls == cls) & (m.subset == sub)].set_index(["gmm", "imt"])
        if cloud:
            t = terms(cls)
            t = t[t.gmm.isin(ks) & t.imt.isin(IMT) & ((t.mw >= BIG) | (sub == "all"))]
            e = t.groupby(["gmm", "imt", "event_id"]).r.mean()
        y = np.arange(len(ks))[::-1]
        for yk, k in zip(y, ks):
            c = FAM[cls] if k in KEPT[cls] else "0.5"
            for j, (imt, (mk, _)) in enumerate(IMT.items()):
                yy = yk + 0.26 * (1 - j)
                q = s.loc[(k, imt)]
                if cloud:
                    x = e.loc[(k, imt)].to_numpy()
                    ax.scatter(x, yy + rng.uniform(-0.07, 0.07, x.size), s=26, marker=mk, color=c, alpha=0.24, lw=0,
                               zorder=2)
                ax.errorbar(q[col], yy, xerr=[[lo(q)], [hi(q)]], color=c, marker=mk, ms=11, lw=2.6, mec="white", mew=1.0,
                            zorder=4)
            if pbest:
                ax.text(1.05, yk, f"{rk[(rk.cls == cls) & (rk.gmm == k)].p_best.iloc[0]:.2f}", va="center", fontsize=FS,
                        transform=ax.get_yaxis_transform(), color=INK if k in KEPT[cls] else "0.45")
        if pbest:
            ax.text(1.05, len(ks) - 0.25, "$p_\\mathrm{best}$", transform=ax.get_yaxis_transform(), va="center", fontsize=FS)
        if zero:
            ax.axvline(0, color=INK, lw=1.2)
        names(ax, ks, cls, y)
        ax.set(xlim=xlim, ylim=(-0.6, len(ks) - 0.4), xlabel=xlab)
        if ticks:
            ax.set_xticks(ticks)
        n = int(s.n_ev.max())
        head(ax, f"{TAG[cls]}, {'Mw ≥ 6.5' if sub == 'm65' else 'all events'}: {n} events")
        darkgrid(ax, minor=False)
        ax.grid(False, axis="y")
    hs = ihandles() + [Line2D([], [], color="0.3", lw=2.6, marker="o", ms=11, mec="white", label=what)]
    if cloud:
        hs.append(Line2D([], [], ls="", marker="o", ms=7, color="0.3", alpha=0.35, label="each event"))
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 0.085), ncol=len(hs), columnspacing=1.4,
               handletextpad=0.3)
    fig.text(0.5, 0.03, FOOT if len(classes) > 1 else "name in colour: in the model      no ranking for the crust",
             ha="center", fontsize=FS)
    save(fig, name)


def bias():
    se = lambda q: Z90 * q.bias_se
    strips("gm_bias", SUB, "m65", "bias", se, se, "ln(observed / predicted)", "bias, 90 % interval", (-1.9, 1.9), 6.4,
           (3.55, 3.0), (0.9, 0.9), cloud=True, pbest=True, ticks=[-1, 0, 1])


def bw(imt="PGA"):
    """Summary per model of the between-event and within-event residuals at one period: the mean residual of every
    event (number and diamond: the bias of model_table.csv) and the residual of every record minus its event mean
    (number: its standard deviation); 5–95 % line, quartile box, median; upper bar all events, lower bar Mw >= 6.5."""
    fig, axs = panels(7.6, (3.6, 0.3), (2.25, 2.25), bot=2.25, top=0.95)
    rows, y = [], 0.0
    for c in SUB:
        for k in SHOW[c]:
            rows.append((c, k, y))
            y -= 1
        y -= 0.45
    for c, k, y in rows:
        t = terms(c)
        t = t[(t.gmm == k) & (t.imt == imt)]
        t = t.assign(e=t.groupby("event_id").r.transform("mean"))
        s = m[(m.cls == c) & (m.gmm == k) & (m.imt == imt)].set_index("subset").bias
        for g, sk, yy, col, al, x in ((t, "all", y + 0.2, FAM[c] if k in KEPT[c] else "0.5", 0.6, 1.04),
                                      (t[t.mw >= BIG], "m65", y - 0.2, INK, 0.9, 1.42)):
            for ax, u in ((axs[0], g.drop_duplicates("event_id").e), (axs[1], g.r - g.e)):
                q = np.percentile(u, [5, 25, 50, 75, 95])
                ax.hlines(yy, q[0], q[4], color=col, lw=2.4, alpha=al)
                ax.add_patch(Rectangle((q[1], yy - 0.15), q[3] - q[1], 0.3, fc=col, ec="none", alpha=al, zorder=3))
                ax.vlines(q[2], yy - 0.15, yy + 0.15, color="white", lw=2.2, zorder=4)
            axs[0].plot(s[sk], yy, "D", ms=10, mfc="white", mec=INK, mew=1.8, zorder=5)
            axs[0].text(x, y, sgn(s[sk]), transform=axs[0].get_yaxis_transform(), va="center", fontsize=FS, color=col)
            axs[1].text(x, y, f"{(g.r - g.e).std():.2f}", transform=axs[1].get_yaxis_transform(), va="center",
                        fontsize=FS, color=col)
    for ax, ttl, num in zip(axs, ("between events", "within event"), ("bias", "sd")):
        ax.axvline(0, color=INK, lw=1.2, zorder=2)
        ax.set(xlim=(-2.1, 2.1), ylim=(rows[-1][2] - 0.6, 0.6), xlabel=f"ln(obs / pred), {imt}")
        ax.set_xticks([-2, -1, 0, 1, 2])
        ax.set_title(ttl)
        ax.text(1.04, 1.02, "all", transform=ax.transAxes, fontsize=FS, va="bottom")
        ax.text(1.42, 1.02, "Mw ≥ 6.5", transform=ax.transAxes, fontsize=FS, va="bottom")
        ax.text(1.04, 1.115, num, transform=ax.transAxes, fontsize=FS, va="bottom")
        darkgrid(ax, minor=False)
        ax.grid(False, axis="y")
        ax.set_yticks([])
    axs[0].set_yticks([y for _, _, y in rows], [NAME[k] + (" *" if k in KEPT[c] and k not in MODEL[c] else "") for c, k, _ in rows])
    for tl, (c, k, _) in zip(axs[0].get_yticklabels(), rows):
        tl.set_color(ink(k, c))
    axs[0].tick_params(axis="y", length=0)
    hs = [Patch(fc="0.45", alpha=0.6, label="all events"), Patch(fc=INK, alpha=0.9, label="Mw ≥ 6.5"),
          Line2D([], [], color="0.45", lw=2.4, label="5–95 %, box: quartiles"),
          Line2D([], [], ls="", marker="D", ms=10, mfc="white", mec=INK, mew=1.8, label="bias")]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 0.075), ncol=4, columnspacing=1.4, handletextpad=0.5)
    fig.text(0.5, 0.025, "blue: interface, red: in-slab      " + FOOT.split("      ", 1)[1], ha="center", fontsize=FS)
    save(fig, "gm_between_within")


def bwt(imt="PGA"):
    """The two residual trends per class in one figure (trends_bins.csv): the bias per Mw band (c + δB) and the
    within-event residual δWS against distance on Mw >= 6.5 (Rrup interface, Rhypo in-slab)."""
    tb = pd.read_csv(G / "trends_bins.csv")
    tb = tb[tb.imt == imt]
    fig, axs = plt.subplots(2, 3, figsize=(W, 7.2), sharey=True, gridspec_kw=dict(width_ratios=[1, 1, 1.02]))
    for i, c in enumerate(SUB):
        xk = "rhypo" if c == "inslab" else "rrup"
        for ax, (v, b) in zip(axs[i], (("mw", "all"), (xk, "6.5–9.5"))):
            for k in SHOW[c]:
                f = tb[(tb.cls == c) & (tb.gmm == k) & (tb["var"] == v) & (tb.band == b)]
                ax.errorbar(f.x, f["mean"], Z90 * f.se, ms=9, lw=2.4, elinewidth=1.4, mec="white", mew=0.8,
                            label=NAME[k] + (" *" if k in KEPT[c] and k not in MODEL[c] else ""), **style(k, c))
            ax.axhline(0, color=INK, lw=1.2, zorder=1)
            darkgrid(ax)
        axs[i, 1].set_xscale("log")
        tk = [50, 100, 200] if c == "inslab" else [30, 100, 250]
        axs[i, 1].set_xticks(tk, [str(t) for t in tk])
        axs[i, 1].xaxis.set_minor_formatter(mt.NullFormatter())
        axs[i, 0].set_xlabel("Mw")
        axs[i, 1].set_xlabel("Hypocentral distance (km)" if c == "inslab" else "Rupture distance (km)")
        axs[i, 0].set_ylabel("ln(obs / pred)")
        axs[i, 2].axis("off")
        axs[i, 2].legend(*axs[i, 0].get_legend_handles_labels(), loc="center left", bbox_to_anchor=(-0.1, 0.5),
                         title=f"{TAG[c]}, {imt}", title_fontsize=SZ, alignment="left", handlelength=1.8)
    axs[0, 0].set(ylim=(-1.1, 1.1))
    axs[0, 0].set_yticks([-1, -0.5, 0, 0.5, 1])
    axs[0, 0].set_title("between events, per Mw band", fontsize=FS + 1)
    axs[0, 1].set_title("within event, Mw ≥ 6.5", fontsize=FS + 1)
    fig.subplots_adjust(left=0.085, right=0.995, top=0.94, bottom=0.11, wspace=0.06, hspace=0.42)
    save(fig, "gm_between_within_trends")


def llh():
    strips("gm_llh", SUB, "m65", "llh", lambda q: q.llh - q.llh_16, lambda q: q.llh_84 - q.llh,
           "LLH (lower is better)", "LLH, 16–84 % of the bootstrap", (1.2, 4.0), 6.4, (3.55, 3.0), (0.3, 0.3), zero=False)


def crustal():
    se = lambda q: Z90 * q.bias_se
    strips("gm_crustal", ("crustal",), "all", "bias", se, se, "ln(observed / predicted)", "bias, 90 % interval", (-1.9, 1.9),
           6.8, (5.2,), (2.2,), cloud=True, ticks=[-1, 0, 1])


def sigma():
    fig, axs = panels(6.2, (3.55, 3.0), (0.3, 0.3), bot=2.05)
    parts = [("tau", "o", "#2166ac", "τ, between events"), ("phi", "s", "#e0641e", "φ, within event"),
             ("sig", "D", INK, "σ, total")]
    for ax, cls in zip(axs, SUB):
        ks = SHOW[cls]
        s = m[(m.cls == cls) & (m.subset == "all") & (m.imt == "PGA")].set_index("gmm").loc[ks]
        y = np.arange(len(ks))[::-1]
        for k, mk, c, _ in parts:
            ax.scatter(s[k], y + 0.16, marker=mk, s=170, color=c, zorder=3)
            ax.scatter(s[f"{k}_m"], y - 0.16, marker=mk, s=170, facecolor="none", edgecolor=c, lw=2.2, zorder=3)
        names(ax, ks, cls, y)
        ax.set(xlim=(0.2, 1.05), ylim=(-0.6, len(ks) - 0.4), xlabel="PGA, ln units")
        ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0])
        head(ax, f"{TAG[cls]}, all events: {int(s.n_ev.max())} events")
        darkgrid(ax, minor=False)
    hs = [Line2D([], [], ls="", marker=mk, ms=12, color=c, label=lab) for _, mk, c, lab in parts]
    hs += [Line2D([], [], ls="", marker="o", ms=12, color="0.3", label="data"),
           Line2D([], [], ls="", marker="o", ms=12, mfc="none", mec="0.3", mew=2.2, label="model")]
    fig.legend(handles=hs, loc="lower center", bbox_to_anchor=(0.5, 0.085), ncol=5, columnspacing=1.4, handletextpad=0.3)
    fig.text(0.5, 0.03, FOOT, ha="center", fontsize=FS)
    save(fig, "gm_sigma")


def sgn(v):
    return f"{v:+.2f}".replace("-", "−")


def style(k, cls):
    if k == BAD[cls]:
        return dict(color="0.35", marker="X", ls="--")
    return dict(color=COL[k], marker=MK[k], ls="-")


def trends(cls, imt="PGA"):
    tb = pd.read_csv(G / "trends_bins.csv")
    tb = tb[(tb.cls == cls) & (tb.imt == imt)]
    xk = "rhypo" if cls == "inslab" else "rrup"
    V = [("mw", "all", "bias by magnitude", "Mw"), ("hypo_depth", "all", "event term", "depth (km)"),
         (xk, "6.5–9.5", "within event, Mw ≥ 6.5", "Rhypo (km)" if cls == "inslab" else "Rrup (km)"),
         ("site", "", "site term", "Vs30 (m/s)")]
    st = terms(cls)
    st = st[(st.imt == imt) & st.gmm.isin(SHOW[cls])].drop_duplicates(["gmm", "station"]).dropna(subset="ds2s")
    st = st.groupby(["gmm", pd.cut(st.vs30, CFG["trends"]["vs30"])], observed=True).agg(
        x=("vs30", "mean"), mean=("ds2s", "mean"), sd=("ds2s", "std"), n=("ds2s", "size")).query("n >= 3")
    st["se"] = st.sd / np.sqrt(st.n)
    fig, axs = plt.subplots(1, 4, figsize=(W, 6.3), sharey=True)
    for ax, (v, b, ttl, xl) in zip(axs, V):
        for k in SHOW[cls]:
            f = st.loc[k] if v == "site" else tb[(tb.gmm == k) & (tb["var"] == v) & (tb.band == b)]
            ax.errorbar(f.x, f["mean"], Z90 * f.se, ms=9, lw=2.4, elinewidth=1.4, mec="white", mew=0.8,
                        label=NAME[k] + (" *" if k in KEPT[cls] and k not in MODEL[cls] else ""), **style(k, cls))
        ax.axhline(0, color=INK, lw=1.2, zorder=1)
        if v in (xk, "site"):
            ax.set_xscale("log")
            tk = [200, 500, 1500] if v == "site" else [50, 100, 200] if cls == "inslab" else [30, 100]
            ax.set_xticks(tk, [str(t) for t in tk])
            ax.xaxis.set_minor_formatter(mt.NullFormatter())
        ax.set_title(ttl, fontsize=FS + 1)
        ax.set_xlabel(xl)
        darkgrid(ax)
    axs[0].set(ylim=(-1.6, 1.6), ylabel=f"mean residual, ln(obs / pred), {imt}")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=3, columnspacing=1.6, handlelength=2.2)
    fig.subplots_adjust(left=0.085, right=0.99, top=0.92, bottom=0.33 if len(l) > 3 else 0.27, wspace=0.1)
    save(fig, f"gm_trends_{cls}" + ("" if imt == "PGA" else "_sa10"))


def grid(ks, h):
    nr = int(np.ceil(len(ks) / 3))
    fig, axs = plt.subplots(nr, 3, figsize=(W, h[nr - 1]), sharex=True, sharey=True, squeeze=False)
    for i in range(len(ks), nr * 3):
        axs.flat[i].axis("off")
        if i >= 3:
            axs.flat[i - 3].tick_params(labelbottom=True)
    return fig, axs, nr


def dist(cls):
    """PGA total residual of every record against distance, one panel per model, with the bias per distance bin
    (random-intercept mean, residuals.bias) for all events and for Mw >= 6.5; bins with three events or more."""
    ks = SHOW[cls]
    xk, xl = ("rhypo", "Hypocentral distance (km)") if cls == "inslab" else ("rrup", "Rupture distance (km)")
    edges = [30, 60, 80, 100, 150, 200, 300] if cls == "inslab" else [10, 30, 45, 70, 120, 200, 300]
    t = terms(cls)
    t = t[(t.imt == "PGA") & t.gmm.isin(ks)]
    s = m[(m.cls == cls) & (m.imt == "PGA")].set_index(["gmm", "subset"]).bias
    fig, axs, nr = grid(ks, (5.3, 7.2))
    for ax, k in zip(axs.flat, ks):
        f = t[t.gmm == k]
        ax.scatter(f[xk], f.r, s=7, color="0.25", alpha=0.11, lw=0, zorder=2, rasterized=True)
        for g, c, mk, tag in ((f, FAM[cls], "o", "all"), (f[f.mw >= BIG], INK, "s", "m65")):
            xs, ys, es = [], [], []
            for lo, hi in zip(edges[:-1], edges[1:]):
                q = g[(g[xk] >= lo) & (g[xk] < hi)]
                if q.event_id.nunique() >= 3:
                    b, se = R.bias(q.r.to_numpy(), q.event_id.to_numpy())[:2]
                    xs.append(np.sqrt(lo * hi))
                    ys.append(b)
                    es.append(Z90 * se)
            ax.errorbar(xs, ys, es, color=c, marker=mk, ms=11, lw=3, mec="white", mew=1.0, zorder=5 + (tag == "m65"))
            print(cls, k, tag, "bias per bin", dict(zip(np.round(xs).astype(int), np.round(ys, 2))), flush=True)
        ax.axhline(0, color=INK, lw=1.2, zorder=3)
        ax.set(xscale="log", xlim=(edges[0] * 0.95, 320), ylim=(-2.6, 2.6))
        tk = [30, 50, 100, 200] if cls == "inslab" else [10, 30, 100]
        ax.set_xticks(tk, [str(v) for v in tk])
        ax.xaxis.set_minor_formatter(mt.NullFormatter())
        ax.set_yticks([-2, -1, 0, 1, 2])
        darkgrid(ax)
        bx = dict(fc="white", ec="none", alpha=0.8, pad=2)
        ax.text(0.04, 0.95, NAME[k] + (" *" if k in KEPT[cls] and k not in MODEL[cls] else ""), transform=ax.transAxes,
                va="top", fontsize=FS + 1, color=ink(k, cls), bbox=bx)
        ax.text(0.04, 0.05, f"all {sgn(s[(k, 'all')])}", transform=ax.transAxes, fontsize=FS, color=FAM[cls],
                fontweight="bold", bbox=bx)
        ax.text(0.96, 0.05, f"Mw ≥ 6.5 {sgn(s[(k, 'm65')])}", transform=ax.transAxes, fontsize=FS, color=INK, ha="right",
                fontweight="bold", bbox=bx)
    fig.supxlabel(xl, fontsize=SZ, y=0.125 if nr == 1 else 0.01)
    fig.supylabel("ln(observed / predicted), PGA", fontsize=SZ, x=0.005)
    hs = [Line2D([], [], ls="", marker="o", ms=7, color="0.25", alpha=0.4, label="each record"),
          Line2D([], [], color=FAM[cls], lw=3, marker="o", ms=11, mec="white", label="bias per bin, all events"),
          Line2D([], [], color=INK, lw=3, marker="s", ms=11, mec="white", label="bias per bin, Mw ≥ 6.5")]
    if nr == 1:
        fig.legend(handles=hs, loc="lower center", ncol=3, columnspacing=1.6)
        fig.subplots_adjust(left=0.075, right=0.99, top=0.98, bottom=0.31, wspace=0.05)
    else:
        axs.flat[-1].legend(handles=hs + [Line2D([], [], ls="", label="90 % intervals; numbers:\nbias of the model")],
                            loc="center", handlelength=1.6)
        fig.subplots_adjust(left=0.075, right=0.99, top=0.985, bottom=0.125, wspace=0.05, hspace=0.2)
    save(fig, f"gm_dist_{cls}")


def z(cls):
    """Normalised residuals z = r / σ of the model on Mw >= 6.5 against N(0, 1), with the mean and sd per period."""
    ks = SHOW[cls]
    t = terms(cls)
    t = t[(t.mw >= BIG) & t.gmm.isin(ks) & t.imt.isin(IMT)]
    s = m[(m.cls == cls) & (m.subset == "m65")].set_index(["gmm", "imt"])
    x, e = np.linspace(-4, 4, 200), np.arange(-4, 4.01, 0.5)
    fig, axs, nr = grid(ks, (5.0, 7.2))
    for ax, k in zip(axs.flat, ks):
        ax.fill_between(x, norm.pdf(x), color="0.72", lw=0, zorder=2)
        for j, (imt, (_, c)) in enumerate(IMT.items()):
            ax.hist(t[(t.gmm == k) & (t.imt == imt)].z, bins=e, density=True, histtype="step", lw=2.6, color=c, zorder=3)
            q = s.loc[(k, imt)]
            ax.text(0.03, 0.80 - 0.125 * j, f"{imt}  {sgn(q.z_mean)} / {q.z_sd:.2f}", transform=ax.transAxes, va="top",
                    fontsize=FS, color=c, fontweight="bold")
        ax.text(0.03, 0.96, NAME[k] + (" *" if k in KEPT[cls] and k not in MODEL[cls] else ""), transform=ax.transAxes,
                va="top", fontsize=FS + 1, color=ink(k, cls))
        ax.set(xlim=(-4, 4), ylim=(0, 1.25 if nr > 1 else 1.5))
        ax.set_xticks([-3, 0, 3])
        ax.set_yticks([0, 0.4])
        darkgrid(ax, minor=False)
    n = int(s.n_ev.max())
    note = f"{TAG[cls]}, Mw ≥ 6.5, {n} events\ngrey: N(0, 1)\nnumbers: mean / sd of z"
    fig.supxlabel("z = residual / σ of the model", fontsize=SZ, y=0.02 if nr > 1 else 0.13)
    fig.supylabel("density", fontsize=SZ, x=0.005)
    if nr == 1:
        fig.text(0.5, 0.02, note.replace("\n", "      "), ha="center", fontsize=FS)
        fig.subplots_adjust(left=0.075, right=0.99, top=0.98, bottom=0.3, wspace=0.05)
    else:
        axs.flat[-1].text(0.5, 0.5, note, transform=axs.flat[-1].transAxes, ha="center", va="center", fontsize=FS,
                          linespacing=1.6)
        fig.subplots_adjust(left=0.075, right=0.99, top=0.985, bottom=0.125, wspace=0.05, hspace=0.2)
    save(fig, f"gm_z_{cls}")


def setbias():
    """R3 on the model's sets: bias of the equal-weight set per Mw band and period (select.set_bias on the stored
    residuals, as the run does for the rule's sets; the rule's own sets are checked against tables/select_steps.csv)."""
    st = pd.read_csv(G / "tables/select_steps.csv")
    mi = CFG["map_imts"]
    fig, axs = plt.subplots(1, 2, figsize=(W, 5.8), sharey=True)
    for ax, cls, sk in zip(axs, SUB, ("m65", "m60")):
        dc = d[d.cls == cls]
        res = pd.read_csv(G / f"residuals_{cls}.csv.gz")
        sel = common(res[res.gmm.isin(C.screen(cls))])
        lo = CFG["subsets"][sk]["mw_min"]
        rs = sel[sel.record_id.isin(dc[dc.mw >= lo].record_id)]
        bands = [[lo, 99.0]] + [list(x) for x in CFG["select"][cls][sk]["bands"]]
        ref = st[(st.cls == cls) & (st.subset == sk) & (st.step == 0)]
        own = C.set_bias(rs, dc, ref.models.iloc[0].split(), bands, mi)
        print(cls, "rule's set against the stored table, largest difference",
              float(np.abs(own.bias.to_numpy() - ref.bias.to_numpy()).max()), flush=True)
        t = C.set_bias(rs, dc, MODEL[cls], bands, mi)
        print(t.round(3).to_string(), flush=True)
        for j, (imt, (mk, c)) in enumerate(IMT.items()):
            g = t[t.imt == imt]
            ax.errorbar(np.arange(len(bands)) + (j - 1) * 0.17, g.bias, Z90 * g.se, ls="", marker=mk, ms=13, lw=2.8,
                        color=c, mec="white", mew=1.0, label=imt.replace(")", " s)"))
        ax.axhline(0, color=INK, lw=1.2)
        n = t.drop_duplicates(["lo", "hi"]).n_ev
        ax.set_xticks(range(len(bands)), [(f"Mw ≥ {a:g}" if b > 9 else f"Mw {a:g}–{b:g}") + f"\n{e} events"
                                          for (a, b), e in zip(bands, n)])
        ax.set(xlim=(-0.5, len(bands) - 0.5), ylim=(-0.62, 0.62))
        ax.set_title(f"{TAG[cls]}: " + ", ".join(NAME[k].replace("Abrahamson & Gülerce", "A&G") for k in MODEL[cls]),
                     fontsize=FS + 1)
        darkgrid(ax, minor=False)
        ax.grid(False, axis="x")
    axs[0].set_ylabel("bias of the set, ln(obs / pred)")
    axs[0].legend(loc="upper left", ncol=3, columnspacing=1.0, handletextpad=0.1, borderaxespad=0.2)
    fig.subplots_adjust(left=0.085, right=0.99, top=0.91, bottom=0.2, wspace=0.05)
    save(fig, "gm_set")


def scaling():
    """Interface PGA medians against Mw at the scenario of select.scaling (run.scaling for the models shown), with the
    interface records of Mw >= 6.5 nearer than its record distance."""
    sc = CFG["select"]["scaling"]
    M = np.round(np.arange(*sc["mw"]), 2)
    q = pd.DataFrame(dict(event_id=np.arange(len(M)), mw=M, rake=sc["rake"], dip=sc["dip"], ztor=sc["ztor"],
                          width=sc["width"], hypo_depth=sc["hypo_depth"], hypo_lat=0.0, hypo_lon=0.0, rrup=sc["rrup"],
                          rjb=sc["rjb"], rhypo=sc["rhypo"], repi=sc["rhypo"], rx=sc["rx"], ry0=0.0, rvolc=0.0,
                          vs30=sc["vs30"], vs30measured=False, backarc=False, soiltype=1, sta_lon=0.0, sta_lat=0.0))
    rec = d[(d.cls == "interface") & (d.rrup < sc["record_km"]) & (d.mw >= BIG)]
    fig, ax = plt.subplots(figsize=(W, 6.3))
    for k in SHOW["interface"]:
        y = np.exp(R.evaluate(R.gsim(R.text(CFG["interface"]["gmms"][k]["gsim"])), q, ["PGA"])[0][0])
        st = style(k, "interface")
        ax.plot(M, y, lw=3, color=st["color"], ls=st["ls"],
                label=NAME[k] + (" *" if k not in MODEL["interface"] and k in KEPT["interface"] else ""))
        print("scaling", k, "PGA at Mw 7, 8, 9:", np.round(y[np.searchsorted(M, [7, 8, 9])], 2), flush=True)
    p = ax.scatter(rec.mw, rec.PGA, c=rec.rrup, cmap="viridis", s=150, edgecolor=INK, lw=0.8, zorder=5,
                   label=f"records, Rrup < {sc['record_km']:g} km")
    cb = fig.colorbar(p, ax=ax, pad=0.015, fraction=0.035)
    cb.set_label("record Rrup (km)", fontsize=SZ)
    ax.set(yscale="log", xlim=(6.5, 9.55), ylim=(0.03, 3), xlabel="Mw",
           ylabel=f"median PGA (g) at Rrup {sc['rrup']:g} km")
    ax.set_yticks([0.1, 0.3, 1], ["0.1", "0.3", "1"])
    ax.yaxis.set_minor_formatter(mt.NullFormatter())
    darkgrid(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, columnspacing=1.4)
    fig.subplots_adjust(left=0.085, right=0.925, top=0.8, bottom=0.14)
    print("records in the scaling figure", len(rec), "events", rec.event_id.nunique(), flush=True)
    save(fig, "gm_scaling")


FIGS = {"data": [data], "rank": [rank], "bias": [bias], "bw": [bw, bwt], "llh": [llh], "crustal": [crustal], "sigma": [sigma],
        "trends": [lambda c=c, i=i: trends(c, i) for c in SUB for i in ("PGA", "SA(1.0)")],
        "dist": [lambda c=c: dist(c) for c in SUB], "z": [lambda c=c: z(c) for c in SUB], "set": [setbias],
        "scaling": [scaling]}

if __name__ == "__main__":
    apply(SZ)
    print("model", MODEL, "kept", KEPT, "last of the ranking", BAD, flush=True)
    for k in sys.argv[1:] or FIGS:
        for f in FIGS[k]:
            f()
