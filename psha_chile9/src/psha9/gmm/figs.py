"""G1 check figures, as psha_chile8 gmm/gm1_figs.py (GMM_01 task 6; only the paths and the house style helpers
changed): data, one model's residuals, residual trends and z histograms of the set models, scores of all candidates,
τ and φ."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

from ..common import plots as P
from .records import CFG

FIG = None
CLS = {"interface": ("interface", P.CLASS_COLOR["interface"]),
       "inslab": ("in-slab", P.CLASS_COLOR["intraslab_intermediate"])}
IMTS = list(CFG["imts"])
IMT_C = dict(zip(IMTS, [P.SERIES[0], P.SERIES[1], P.SERIES[2]]))
IMT_M = dict(zip(IMTS, ["o", "s", "D"]))
XLAB = {"mw": "Mw", "hypo_depth": "hypocentral depth (km)", "rrup": "Rrup (km)", "vs30": "Vs30 (m/s)"}
# the models of the sets, one colour each in every figure
SET_GMM = dict(zip(CFG["figs"]["models"], [P.SERIES[i] for i in (0, 1, 2, 3, 4, 5, 7, 6)]))
EXAMPLE = tuple(CFG["figs"]["example"])
NAME = {k: v["name"] for c in ("interface", "inslab") for k, v in CFG[c]["gmms"].items()}
TREE = set(CFG["figs"]["tree"])
RC = {"axes.titlelocation": "left", "axes.titlesize": 13, "axes.labelsize": 12, "xtick.labelsize": 11,
      "ytick.labelsize": 11, "legend.fontsize": 10}


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


def gname(k):
    return NAME[k] + (" *" if k in TREE else "")


TICKS = {"rrup": [10, 20, 50, 100, 200], "vs30": [200, 400, 800, 1500]}


def dark(ax):
    return P.darkgrid(ax)


def logx(ax, x):
    ax.set_xscale("log")
    ax.set_xticks(TICKS[x], [str(t) for t in TICKS[x]])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())


def data(d):
    fig, ax = plt.subplots(2, 2, figsize=(14, 10.5), layout="constrained")
    for a, (k, (lab, col)) in zip(ax[0], CLS.items()):
        g = d[d.cls == k]
        m = g.vs30measured
        a.scatter(g.rrup[~m], g.mw[~m], s=12, facecolor="none", edgecolor=col, lw=0.6, alpha=0.6, label="Vs30 inferred")
        a.scatter(g.rrup[m], g.mw[m], s=12, color=col, alpha=0.75, lw=0, label="Vs30 measured")
        a.set(xscale="log", xlim=(5, 320), xlabel="Rrup (km)", ylabel="Mw",
              title=f"{lab}: {g.event_id.nunique()} events, {len(g)} records")
        dark(a)
        a.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="none", markerscale=1.5)
    ev = d.drop_duplicates("event_id")
    for k, (lab, col) in CLS.items():
        ax[1, 0].hist(ev[ev.cls == k].hypo_depth, bins=np.arange(0, 200, 5), color=col, alpha=0.7, label=lab)
    ax[1, 0].set(xlabel="hypocentral depth (km)", ylabel="events", title="Event depths")
    ax[1, 0].legend(frameon=True, facecolor="white", edgecolor="none")
    st = d.drop_duplicates("station")
    ax[1, 1].hist([st.vs30[st.vs30measured], st.vs30[~st.vs30measured]], bins=np.arange(100, 2000, 50), stacked=True,
                  color=["0.25", "0.65"], label=["measured", "inferred"])
    ax[1, 1].set(xlabel="Vs30 (m/s)", ylabel="stations", title=f"Vs30 of the {len(st)} stations")
    ax[1, 1].legend(frameon=True, facecolor="white", edgecolor="none")
    for a in ax[1]:
        dark(a)
    fig.suptitle("Strong-motion records of Bastías et al. (2026) matched to the catalogue", x=0.01, ha="left", fontsize=15)
    save(fig, "data")


def terms(f, rec):
    """Event terms per event and within-event residuals per record of one model and measure, with the record data.
    Total-σ models (no τ, φ) get the event mean of r and r instead."""
    g = f.join(rec[["mw", "hypo_depth", "rrup", "vs30"]], on="record_id")
    sp = g.db.notna().all()
    ev = g.groupby("event_id").agg(mw=("mw", "first"), hypo_depth=("hypo_depth", "first"),
                                  y=("db", "first") if sp else ("r", "mean"))
    return g, ev, (g.dw if sp else g.r)


def example(res, d, bins):
    """Introduction: the residuals of one model at one measure, both classes. Top: event terms against Mw and depth;
    bottom: within-event residuals against Rrup and Vs30. Grey dots data, line binned means ± one standard error."""
    k, imt = EXAMPLE
    rec = d.set_index("record_id")
    fig, ax = plt.subplots(2, 4, figsize=(18, 8.5), layout="constrained", sharey=True)
    for i, (cls, (lab, col)) in enumerate(CLS.items()):
        f = res[cls]
        g, ev, w = terms(f[(f.gmm == k) & (f.imt == imt)], rec)
        for j, (x, xs, ys) in enumerate([("mw", ev.mw, ev.y), ("hypo_depth", ev.hypo_depth, ev.y),
                                         ("rrup", g.rrup, w), ("vs30", g.vs30, w)]):
            a = ax[i, j]
            a.scatter(xs, ys, s=10 if j < 2 else 3, color="0.45", lw=0, alpha=0.5 if j < 2 else 0.25, rasterized=True)
            b = bins[(bins.cls == cls) & (bins.gmm == k) & (bins.imt == imt) & (bins["var"] == x)]
            a.errorbar(b.x, b["mean"], yerr=b.se, fmt="o-", ms=6, lw=2, color=col, mec="k", mew=0.4, zorder=5)
            a.axhline(0, color=P.INK, lw=1)
            if x in ("rrup", "vs30"):
                logx(a, x)
            dark(a)
            a.set_xlabel(XLAB[x])
            a.set_title(f"{lab}: " + ("event term δB" if j < 2 else "within-event δW"), fontsize=12)
        ax[i, 0].set_ylabel("residual, ln(observed / predicted)")
    ax[0, 0].set_ylim(-3, 3)
    fig.suptitle(f"Residuals of {NAME[k]}, {imt}", x=0.01, ha="left", fontsize=15)
    save(fig, "resid_example")


def trends(cls, bins):
    """Binned means of the event terms and within-event residuals of the set models, rows the three measures."""
    lab, _ = CLS[cls]
    fig, ax = plt.subplots(3, 4, figsize=(18, 12.5), layout="constrained", sharey=True, sharex="col")
    for i, imt in enumerate(IMTS):
        for j, x in enumerate(XLAB):
            a = ax[i, j]
            for k, col in SET_GMM.items():
                b = bins[(bins.gmm == k) & (bins.imt == imt) & (bins["var"] == x)]
                a.plot(b.x, b["mean"], "o-", ms=4.5, lw=1.8, color=col, mec="k", mew=0.3, label=gname(k), zorder=4)
            a.axhline(0, color=P.INK, lw=1)
            if x in ("rrup", "vs30"):
                logx(a, x)
            dark(a)
            if i == 0:
                a.set_title(("event term vs " if j < 2 else "within-event vs ") + XLAB[x].split(" (")[0], fontsize=12)
            if i == 2:
                a.set_xlabel(XLAB[x])
        ax[i, 0].set_ylabel(f"{imt}\nmean residual (ln)")
    ax[0, 0].set_ylim(-1.6, 1.6)
    h, l = ax[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=4, frameon=False, fontsize=11)
    fig.suptitle(f"Residual trends, {lab}", x=0.01, ha="left", fontsize=15)
    save(fig, f"trends_{cls}")


def zhist(res, cls, models):
    """Normalised residuals z = r / σ of every candidate (best mean rank first), the three measures as outlines,
    against N(0, 1)."""
    lab, _ = CLS[cls]
    x = np.linspace(-5, 5, 200)
    e = np.arange(-5, 5.01, 0.25)
    nr = int(np.ceil(len(models) / 4))
    fig, ax = plt.subplots(nr, 4, figsize=(18, 4.2 * nr), layout="constrained", sharex=True, sharey=True)
    for a, k in zip(ax.flat, models):
        a.fill_between(x, norm.pdf(x), color="0.75", lw=0, label="N(0, 1)", zorder=2)
        txt = []
        for imt in IMTS:
            z = res[(res.gmm == k) & (res.imt == imt)].z
            a.hist(z, bins=e, density=True, histtype="step", lw=1.8, color=IMT_C[imt], label=imt, zorder=3)
            txt.append(f"{imt}: {z.mean():+.2f} / {z.std():.2f}")
        a.text(0.03, 0.96, "mean / sd\n" + "\n".join(txt), transform=a.transAxes, va="top", fontsize=9.5)
        dark(a)
        a.set_title(gname(k), fontsize=12)
    for a in ax[-1]:
        a.set_xlabel("z = residual / σ of the model")
    ax[0, -1].legend(loc="upper right", frameon=True, facecolor="white", edgecolor="none", fontsize=9)
    fig.suptitle(f"Normalised residuals, {lab}", x=0.01, ha="left", fontsize=15)
    save(fig, f"z_{cls}")


def scores(sc, mr):
    """LLH and EDR of the 14 models with the 16–84 % range of the event bootstrap, best mean rank at the top."""
    sc = sc[sc.subset == "all"]
    mr = mr[mr.subset == "all"]
    fig, ax = plt.subplots(2, 2, figsize=(17, 13), layout="constrained")
    for j, cls in enumerate(CLS):
        s = sc[sc.cls == cls]
        gm = list(dict.fromkeys(s.gmm))
        if mr is not None:
            gm = [k for k in mr[mr.cls == cls].sort_values("mean_rank").gmm if k in gm]
        y = np.arange(len(gm))
        for i, (v, lab, hi) in enumerate([("llh", "LLH (bits)", 4.0), ("edr", "EDR (ln units)", 2.4)]):
            a = ax[i, j]
            for m, imt in enumerate(IMTS):
                t = s[s.imt == imt].set_index("gmm").loc[gm]
                yy = y + (m - 1) * 0.25
                a.errorbar(np.minimum(t[v], hi), yy, xerr=[t[v] - t[f"{v}_16"], t[f"{v}_84"] - t[v]], fmt=IMT_M[imt],
                           ms=6, color=IMT_C[imt], mec="k", mew=0.3, lw=1.2, label=imt, zorder=4)
                for x_, y_ in zip(t[v], yy):
                    if x_ > hi:
                        a.annotate(f"{x_:.1f} →", (hi, y_), xytext=(-8, 0), textcoords="offset points", ha="right",
                                   va="center", fontsize=9, color=IMT_C[imt])
            a.set_xlim(right=hi)
            a.set_yticks(y, [gname(k) for k in gm], fontsize=10.5)
            a.set_ylim(len(gm) - 0.5, -0.5)
            dark(a)
            a.set_xlabel(lab)
            a.set_title(f"{CLS[cls][0]}: {'LLH' if v == 'llh' else 'EDR'}")
            if v == "llh":
                a.axvline(np.log2(np.sqrt(2 * np.pi * np.e)), color=P.INK, lw=1, ls=":")
    ax[1, 1].legend(loc="center right", frameon=True, facecolor="white", edgecolor="none")
    fig.suptitle("LLH and EDR scores", x=0.01, ha="left", fontsize=15)
    save(fig, "scores")


def tauphi(sm):
    """τ and φ of each model against the values fitted to the data with the model's mean (random intercept per event)."""
    s = sm[sm.tau_model.notna()]
    fig, ax = plt.subplots(1, 2, figsize=(15, 7.3), layout="constrained")
    for a, v, lab, what in [(ax[0], "tau", "τ", "between events"), (ax[1], "phi", "φ", "within events")]:
        a.plot([0.2, 1.0], [0.2, 1.0], color=P.INK, lw=1, zorder=2)
        for cls, (cl, col) in CLS.items():
            for imt in IMTS:
                t = s[(s.cls == cls) & (s.imt == imt)]
                a.scatter(t[f"{v}_model"], t[f"{v}_data"], marker=IMT_M[imt], color=col, s=55, alpha=0.85,
                          edgecolor="k", lw=0.3, zorder=4, label=f"{cl}, {imt}")
        a.set(xlim=(0.2, 1.0), ylim=(0.2, 1.0), xlabel=f"{lab} of the model (ln units)",
              ylabel=f"{lab} of the data (ln units)", title=f"{lab}, {what}")
        a.set_aspect("equal")
        dark(a)
    ax[1].legend(fontsize=9.5, loc="center right", frameon=True, facecolor="white", edgecolor="none")
    fig.suptitle("Between-event and within-event variability", x=0.01, ha="left", fontsize=15)
    save(fig, "tau_phi")


def residuals(f, d, cls, k, bins):
    """All residuals of one model: event terms against Mw and depth, within-event residuals against Rrup and Vs30,
    rows the three measures; grey dots data, line binned means ± one standard error."""
    lab, col = CLS[cls]
    rec = d.set_index("record_id")
    fig, ax = plt.subplots(3, 4, figsize=(18, 12), layout="constrained", sharey=True, sharex="col")
    for i, imt in enumerate(IMTS):
        g, ev, w = terms(f[f.imt == imt], rec)
        for j, (x, xs, ys) in enumerate([("mw", ev.mw, ev.y), ("hypo_depth", ev.hypo_depth, ev.y),
                                         ("rrup", g.rrup, w), ("vs30", g.vs30, w)]):
            a = ax[i, j]
            a.scatter(xs, ys, s=10 if j < 2 else 3, color="0.45", lw=0, alpha=0.5 if j < 2 else 0.2, rasterized=True)
            b = bins[(bins.gmm == k) & (bins.imt == imt) & (bins["var"] == x)]
            a.errorbar(b.x, b["mean"], yerr=b.se, fmt="o-", ms=6, lw=2, color=col, mec="k", mew=0.4, zorder=5)
            a.axhline(0, color=P.INK, lw=1)
            if x in ("rrup", "vs30"):
                logx(a, x)
            dark(a)
            if i == 0:
                a.set_title("event term δB" if j < 2 else "within-event δW", fontsize=12)
            if i == 2:
                a.set_xlabel(XLAB[x])
        ax[i, 0].set_ylabel(f"{imt}\nresidual (ln)")
    ax[0, 0].set_ylim(-3, 3)
    fig.suptitle(f"Residuals of {NAME[k]}, {lab}", x=0.01, ha="left", fontsize=15)
    save(fig, f"residuals/{cls}_{k}")


def bias(t):
    """Bias of every model (random-intercept mean of ln(observed / predicted)) with its 90 % interval, all events and
    Mw ≥ 6.5, best mean rank (all events) at the top."""
    fig, ax = plt.subplots(2, 2, figsize=(17, 13), layout="constrained", sharex=True)
    for j, cls in enumerate(CLS):
        gm = list(t[(t.cls == cls) & (t.subset == "all")].sort_values("mean_rank").gmm.unique())
        y = np.arange(len(gm))
        for i, (sk, lab) in enumerate([("all", "all events"), ("m65", "Mw ≥ 6.5")]):
            a = ax[i, j]
            s = t[(t.cls == cls) & (t.subset == sk)]
            for m, imt in enumerate(IMTS):
                q = s[s.imt == imt].set_index("gmm").reindex(gm)
                a.errorbar(q.bias, y + (m - 1) * 0.25, xerr=1.645 * q.bias_se, fmt=IMT_M[imt], ms=6, color=IMT_C[imt],
                           mec="k", mew=0.3, lw=1.2, label=imt, zorder=4)
            a.axvline(0, color=P.INK, lw=1)
            a.set_yticks(y, [gname(k) for k in gm], fontsize=10.5)
            a.set_ylim(len(gm) - 0.5, -0.5)
            a.set_xlim(-1.5, 1.5)
            dark(a)
            a.set_title(f"{CLS[cls][0]}, {lab}: {int(s.n_ev.max())} events")
            if i == 1:
                a.set_xlabel("bias, ln(observed / predicted)")
    ax[0, 1].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none")
    fig.suptitle("Bias of the models", x=0.01, ha="left", fontsize=15)
    save(fig, "bias")


SLOPE = {"mw": ("δB vs Mw", "per unit Mw", 1.0), "hypo_depth": ("δB vs depth", "per 100 km", 100.0),
         "rrup": ("δW vs Rrup", "per 100 km", 100.0), "vs30": ("δW vs Vs30", "per 1000 m/s", 1000.0)}


def slopes(tr, mr, cls):
    """Straight-line slopes of the residual trends of every model with their 90 % interval, best mean rank at the top.
    A model without a trend sits on zero in every panel."""
    s = tr[tr.cls == cls]
    gm = list(mr[(mr.cls == cls) & (mr.subset == "all")].sort_values("mean_rank").gmm)
    y = np.arange(len(gm))
    fig, ax = plt.subplots(1, 4, figsize=(20, 8.5), layout="constrained", sharey=True)
    for a, (x, (lab, unit, f)) in zip(ax, SLOPE.items()):
        for m, imt in enumerate(IMTS):
            q = s[(s.imt == imt) & (s.x == x)].set_index("gmm").reindex(gm)
            a.errorbar(q.slope * f, y + (m - 1) * 0.25, xerr=1.645 * q.slope_se * f, fmt=IMT_M[imt], ms=6,
                       color=IMT_C[imt], mec="k", mew=0.3, lw=1.2, label=imt, zorder=4)
        a.axvline(0, color=P.INK, lw=1)
        a.set_yticks(y, [gname(k) for k in gm], fontsize=10.5)
        a.set_ylim(len(gm) - 0.5, -0.5)
        dark(a)
        a.set_title(lab, fontsize=12)
        a.set_xlabel(f"slope (ln {unit})")
    ax[-1].legend(loc="lower right", frameon=True, facecolor="white", edgecolor="none")
    fig.suptitle(f"Residual trends, slopes, {CLS[cls][0]}", x=0.01, ha="left", fontsize=15)
    save(fig, f"slopes_{cls}")


def main(out, cfg=CFG):
    global FIG
    from .run import common
    FIG = out / "figs"
    FIG.mkdir(exist_ok=True)
    d = pd.read_csv(out / "records.csv")
    allres = {c: pd.read_csv(out / f"residuals_{c}.csv.gz") for c in CLS}
    bins = pd.read_csv(out / "trends_bins.csv")
    com = {c: common(r) for c, r in allres.items()}
    P.apply(12)
    plt.rcParams.update(RC)
    data(d)
    example(com, d, bins)
    mr = pd.read_csv(out / "mean_rank.csv")
    tr = pd.read_csv(out / "trends.csv")
    (FIG / "residuals").mkdir(exist_ok=True)
    for cls, r in com.items():
        gm = list(mr[(mr.cls == cls) & (mr.subset == "all")].sort_values("mean_rank").gmm)
        zhist(r, cls, gm)
        trends(cls, bins[bins.cls == cls])
        slopes(tr, mr, cls)
        for k in gm:
            residuals(r[r.gmm == k], d, cls, k, bins[bins.cls == cls])
    scores(pd.read_csv(out / "scores.csv"), mr)
    bias(pd.read_csv(out / "model_table.csv"))
    tauphi(pd.read_csv(out / "residuals_summary.csv"))
