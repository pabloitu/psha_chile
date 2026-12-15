"""Ground-motion figures of the 261116 deck, from the GM1 tables (psha_chile8/gmm/tables, 2026-11-15)."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image

import figs as F

P = F.P
GM = F.P8 / "gmm/tables"
DATE = "2026-11-15"
FIG = F.HERE.parent / "figures"
OLD = F.HERE / "fr_summary.csv"
MAS = F.HERE / "mascsn26_fig78.png"
IMTS = ["PGA", "SA(0.2)", "SA(1.0)"]
ICOL = {"PGA": "0.15", "SA(0.2)": "#e0641e", "SA(1.0)": "#2e8b57"}
IMK = {"PGA": "o", "SA(0.2)": "s", "SA(1.0)": "D"}
CC = {"interface": P.CLASS_COLOR["interface"], "inslab": P.CLASS_COLOR["intraslab_intermediate"]}
CN = {"interface": "interface", "inslab": "in-slab"}
NAMES = {"A15": "Abrahamson et al. (2015)", "A15H": "Abrahamson et al. (2015), high", "A21": "Arteta et al. (2021)",
         "AB03": "Atkinson & Boore (2003)", "AG20_GLO": "Abrahamson & Gülerce (2020), global",
         "AG20_SAM": "Abrahamson & Gülerce (2020), South America", "I17": "Idini et al. (2017)",
         "K20_GLO": "Kuehn et al. (2020), global", "K20_SAM": "Kuehn et al. (2020), South America",
         "M16": "Montalva et al. (2016)", "M17": "Montalva et al. (2017)", "P20_GLO": "Parker et al. (2020), global",
         "P20_SA": "Parker et al. (2020), South America", "S20": "Si et al. (2020)", "Y97": "Youngs et al. (1997)",
         "Z06": "Zhao et al. (2006)", "Z16": "Zhao et al. (2016)"}
SHORT = {"Abrahamson & Gülerce (2020), South America": "Abrahamson & Gülerce (2020), SA",
         "Parker et al. (2020), South America": "Parker et al. (2020), SA",
         "Kuehn et al. (2020), South America": "Kuehn et al. (2020), SA"}
TREE = ["AG20_SAM", "P20_SA", "K20_SAM", "M17"]
CITIES = {"iquique": "Iquique", "antofagasta": "Antofagasta", "la_serena": "La Serena", "valparaiso": "Valparaíso",
          "santiago_centro": "Santiago", "concepcion": "Concepción", "puerto_montt": "Puerto Montt"}


# our hazard at the cities (psha_chile6 final, Oct 2026)
def fig_haz_ours():
    d = pd.read_csv(OLD)
    d = d[(d.imt == "PGA") & (d.return_period == "475 yr")].set_index("site").loc[list(CITIES)]
    fig, a = plt.subplots(figsize=(5.2, 5.6))
    y = np.arange(len(d))[::-1]
    a.errorbar(d["mean"], y, xerr=[d["mean"] - d.q5, d.q95 - d["mean"]], fmt="o", color="0.15", ms=7, capsize=0, lw=1.6)
    a.set_yticks(y, [CITIES[k] for k in d.index])
    a.set_xlim(0, 2.0)
    a.set_xlabel("PGA, 10 % in 50 yr (g)")
    save(fig, "fig_haz_ours")
    return d[["mean", "q5", "q95"]]


def fig_mascsn():
    im = Image.open(MAS)
    w, h = im.size
    m = im.crop((0, 0, int(w * 0.385), int(h * 0.905)))
    c = im.crop((0, int(h * 0.905), w, h))
    c = c.resize((m.width, int(c.height * m.width / c.width)), Image.LANCZOS)
    g = Image.new("RGB", (m.width, m.height + c.height + 10), "white")
    g.paste(m, (0, 0))
    g.paste(c, (0, m.height + 10))
    g.save(FIG / "fig_mascsn.png")


# records
def fig_gm_data():
    d = pd.read_csv(GM / f"records_{DATE}.csv", usecols=["event_id", "cls", "mw", "rrup", "PGA"])
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.3), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, cls in zip(ax, ("interface", "inslab")):
        q = d[d.cls == cls]
        a.scatter(q.rrup, q.mw, s=5, color=CC[cls], alpha=0.35, lw=0)
        a.set_xscale("log")
        a.set_xlim(8, 320)
        a.set_xlabel("Rrup (km)")
        a.set_title(f"{CN[cls]}: {q.event_id.nunique()} events, {len(q):,} records".replace(",", " "), loc="left",
                    fontsize=12, color=CC[cls])
    ax[0].set_ylabel("Mw")
    ax[0].set_ylim(4.8, 9.0)
    save(fig, "fig_gm_data")


def binned(x, y, edges):
    k = np.digitize(x, edges) - 1
    out = []
    for i in range(len(edges) - 1):
        v = y[k == i]
        if v.size >= 5:
            out.append((np.exp(np.mean(np.log(x[k == i]))) if edges[0] > 0 else x[k == i].mean(), v.mean(), v.std() / np.sqrt(v.size)))
    return np.array(out)


# residuals at PGA: event terms against Mw and depth, within-event against Rrup. M17 and AG20 SA in the tree,
# K20 SA from the old tree (psha_chile6), S20 and A21 not used so far
def fig_gm_resid(gm=("M17", "AG20_SAM", "K20_SAM", "S20", "A21")):
    rec = pd.read_csv(GM / f"records_{DATE}.csv", usecols=["record_id", "event_id", "mw", "hypo_depth", "rrup"])
    col = {"M17": "0.15", "AG20_SAM": "#e0641e", "K20_SAM": "#7b3294", "S20": "#2e8b57", "A21": "#3a78b5"}
    ls = {"K20_SAM": "--", "S20": ":", "A21": ":"}
    fig, ax = plt.subplots(2, 3, figsize=(13, 6.4), sharey=True, gridspec_kw=dict(wspace=0.08, hspace=0.42))
    for i, cls in enumerate(("interface", "inslab")):
        r = pd.read_csv(GM / f"residuals_{cls}_{DATE}.csv.gz", usecols=["record_id", "event_id", "gmm", "imt", "db", "dw"])
        r = r[(r.imt == "PGA") & r.gmm.isin(gm)].merge(rec.drop(columns="event_id"), on="record_id")
        ev = r.groupby(["gmm", "event_id"]).agg(db=("db", "first"), mw=("mw", "first"), z=("hypo_depth", "first")).reset_index()
        zz = (0, 10, 20, 30, 40, 60) if cls == "interface" else (40, 70, 90, 110, 130, 200)
        for g in gm:
            e, w = ev[ev.gmm == g], r[r.gmm == g]
            if g == gm[0]:
                ax[i, 0].scatter(e.mw, e.db, s=6, color="0.75", lw=0)
                ax[i, 1].scatter(e.z, e.db, s=6, color="0.75", lw=0)
                ax[i, 2].scatter(w.rrup, w.dw, s=2, color="0.8", lw=0)
            for a, x, y, ed in ((ax[i, 0], e.mw, e.db, np.arange(5.0, 9.1, 0.5)), (ax[i, 1], e.z, e.db, zz),
                                (ax[i, 2], w.rrup, w.dw, np.geomspace(10, 320, 9))):
                b = binned(np.asarray(x, float), np.asarray(y, float), np.asarray(ed, float))
                a.errorbar(b[:, 0], b[:, 1], yerr=b[:, 2], color=col[g], marker="o", ms=4, lw=1.6, capsize=0,
                           ls=ls.get(g, "-"), elinewidth=0.8, label=SHORT.get(NAMES[g], NAMES[g]))
        ax[i, 0].set_ylabel(f"{CN[cls]}\nresidual, ln(obs / pred)")
        ax[i, 0].set_xlabel("Mw")
        ax[i, 1].set_xlabel("hypocentral depth (km)")
        ax[i, 2].set_xlabel("Rrup (km)")
        ax[i, 2].set_xscale("log")
        ax[i, 2].set_xticks([20, 50, 100, 200], ["20", "50", "100", "200"])
        ax[i, 2].xaxis.set_minor_formatter(plt.NullFormatter())
    for a in ax.flat:
        a.axhline(0, color="0.3", lw=0.8)
        a.set_ylim(-2, 2)
    ax[0, 0].set_title("event term", fontsize=12, loc="left")
    ax[0, 1].set_title("event term", fontsize=12, loc="left")
    ax[0, 2].set_title("within-event", fontsize=12, loc="left")
    h, l = ax[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.94), ncol=3, fontsize=10, frameon=False)
    save(fig, "fig_gm_resid")


# mean residual of the models in the four sets, three periods
def fig_gm_bias():
    s = pd.read_csv(GM / f"gmm_sets_{DATE}.csv")
    s = s[s.cls != "crustal"].drop_duplicates(["cls", "gmm"])
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw=dict(wspace=0.9))
    for a, cls in zip(ax, ("interface", "inslab")):
        q = s[s.cls == cls].sort_values("mean_rank")
        y = np.arange(len(q))[::-1]
        for j, imt in enumerate(IMTS):
            a.scatter(np.exp(q[f"bias_{imt}"]), y + (1 - j) * 0.18, marker=IMK[imt], s=40, color=ICOL[imt], zorder=3,
                      label=imt)
        a.set_yticks(y, [SHORT.get(n, n) for n in q.gmm])
        a.axvline(1, color="0.3", lw=0.8)
        a.set_xscale("log")
        a.set_xlim(0.4, 3.2)
        a.set_xticks([0.5, 1, 2, 3], ["0.5", "1", "2", "3"])
        a.xaxis.set_minor_formatter(plt.NullFormatter())
        a.set_xlabel("observed / predicted")
        a.text(0.0, 1.02, CN[cls], transform=a.transAxes, fontsize=12, color=CC[cls])
    ax[1].legend(loc="upper right", fontsize=10)
    save(fig, "fig_gm_bias")
    return s


# LLH, all records against the Mw >= 6.5 events, mean of the three periods
def fig_gm_llh():
    sc = pd.read_csv(GM / f"scores_{DATE}.csv")
    sc = sc[sc.records == "common"]
    sb = pd.read_csv(GM / f"scores_subsets_{DATE}.csv")
    sb = sb[sb.label == "Mw ≥ 6.5"]
    s = pd.read_csv(GM / f"gmm_sets_{DATE}.csv")
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw=dict(wspace=0.9))
    out = []
    for a, cls in zip(ax, ("interface", "inslab")):
        keep = [k for k, n in NAMES.items() if n in set(s[s.cls == cls].gmm)]
        al = sc[(sc.cls == cls) & sc.gmm.isin(keep)].groupby("gmm").llh.mean()
        lg = sb[(sb.cls == cls) & sb.gmm.isin(keep)].groupby("gmm").llh.mean()
        n = sb[(sb.cls == cls)].n_ev.max()
        q = pd.DataFrame(dict(all=al, large=lg)).dropna().sort_values("all", ascending=False)
        y = np.arange(len(q))
        a.hlines(y, q["all"], q.large, color="0.6", lw=1.4)
        a.scatter(q["all"], y, s=55, facecolor="white", edgecolor="0.15", zorder=3, label="all events")
        a.scatter(q.large, y, s=55, color=CC[cls], edgecolor="0.15", lw=0.5, zorder=3, label=f"Mw ≥ 6.5 ({n} events)")
        a.set_yticks(y, [SHORT.get(NAMES[k], NAMES[k]) + (" *" if k in TREE else "") for k in q.index])
        a.set_xlim(1.4, 2.9)
        a.set_xlabel("LLH (bits), lower is better")
        a.text(0.0, 1.02, CN[cls], transform=a.transAxes, fontsize=12, color=CC[cls])
        a.legend(loc="upper right", fontsize=10)
        out.append(q.assign(cls=cls))
    save(fig, "fig_gm_llh")
    return pd.concat(out)


# the four sets on the scenarios of GM1 (crop of gmm/figures/summary_sets.png: interface and in-slab, PGA)
def fig_gm_sets():
    im = Image.open(F.P8 / "gmm/figures/summary_sets.png")
    w, h = im.size
    a = im.crop((0, int(h * 0.036), int(w * 0.5), int(h * 0.349)))
    b = im.crop((0, int(h * 0.352), int(w * 0.5), int(h * 0.669)))
    g = Image.new("RGB", (a.width * 2 + 40, max(a.height, b.height)), "white")
    g.paste(a, (0, 0))
    g.paste(b, (a.width + 40, 0))
    g.save(FIG / "fig_gm_sets.png")


def save(fig, name):
    F.save(fig, name)


def run():
    F.style()
    fig_mascsn()
    print(fig_haz_ours().round(2).to_string())
    fig_gm_data()
    fig_gm_resid()
    fig_gm_bias()
    print(fig_gm_llh().round(2).to_string())
    fig_gm_sets()


if __name__ == "__main__":
    run()
