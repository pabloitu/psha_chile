"""Check figures of a GMM run, per class: bias with intervals, bias per Mw band, event terms against depth, within-event
terms against distance per Mw band and against Vs30, data τ φS2S φSS against the models', z against N(0, 1), the
bootstrap ranks."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import norm

from ..common import plots as P
from .records import CFG, CLASSES
from .select import Z90

RC = {"axes.titlelocation": "left", "axes.titlesize": 11, "axes.labelsize": 10, "xtick.labelsize": 9,
      "ytick.labelsize": 9, "legend.fontsize": 9}
SCORE = {"llh": "LLH", "edr": "EDR", "abs_bias": "|bias|"}
SUB = {"all": ("all events", P.INK), "m60": ("Mw ≥ 6.0", P.SERIES[1]), "m65": ("Mw ≥ 6.5", P.SERIES[3])}
NAMES = {"interface": "interface", "inslab": "in-slab", "crustal": "crustal"}


def save(fig, out, name):
    fig.savefig(out / "figs" / f"{name}.png", dpi=150, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


def order(m, cls):
    """Models of a class sorted by the full-sample mean rank on Mw >= 6.5 (all events for the crustal check)."""
    sk = "m65" if cls != "crustal" else "all"
    b = m[(m.cls == cls) & (m.subset == sk)].drop_duplicates("gmm").sort_values("mean_rank")
    return list(b.gmm) + [k for k in dict.fromkeys(m[m.cls == cls].gmm) if k not in set(b.gmm)]


def label(k, fl):
    f = fl.get(k, {})
    return k + (" †" if f.get("successor") else "") + (" ‡" if f.get("congress") else "")


def bias(m, cls, out, fl):
    ks = order(m, cls)
    imts = list(CFG["imts"])
    fig, axs = plt.subplots(1, len(imts), figsize=(2.6 * len(imts), 0.32 * len(ks) + 1.6), sharey=True)
    for a, imt in zip(axs, imts):
        a.axvline(0, color=P.INK, lw=0.8)
        for j, (sk, (lab, col)) in enumerate(SUB.items()):
            f = m[(m.cls == cls) & (m.imt == imt) & (m.subset == sk)].set_index("gmm").reindex(ks)
            y = np.arange(len(ks)) + (j - 1) * 0.22
            a.errorbar(f.bias, y, xerr=Z90 * f.bias_se, fmt="o", ms=3.5, color=col, lw=1, label=lab)
        f = m[(m.cls == cls) & (m.imt == imt) & (m.subset == "all")].set_index("gmm").reindex(ks)
        a.scatter(f.near_bias, np.arange(len(ks)) + 0.4, marker="x", s=18, color=P.SERIES[0], lw=1,
                  label=f"near source (< {CFG['trends']['near_km']} km)")
        a.set_title(imt)
        a.set_xlim(-1.5, 1.5)
        a.set_xlabel("bias ln(obs/pred)")
        P.darkgrid(a)
    axs[0].set_yticks(range(len(ks)), [label(k, fl) for k in ks])
    axs[0].invert_yaxis()
    axs[-1].legend(loc="lower right", fontsize=7.5)
    fig.suptitle(f"{NAMES[cls]}: bias with 90 % interval (< 0: predicts too high); † successor exists, ‡ congress "
                 f"paper; sorted by mean rank", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    save(fig, out, f"bias_{cls}")


def grid(ks, w=3.0, h=2.3):
    n = len(ks)
    c = 4 if n > 8 else min(n, 4)
    r = int(np.ceil(n / c))
    fig, axs = plt.subplots(r, c, figsize=(w * c, h * r), sharex=True, sharey=True, squeeze=False)
    for a in axs.flat[n:]:
        a.set_visible(False)
    return fig, axs.flat


def bins_plot(tb, cls, out, fl, ks, var, term, band, name, xlab, ylim, logx=False, imts=("PGA", "SA(0.2)", "SA(1.0)")):
    fig, axs = grid(ks)
    for a, k in zip(axs, ks):
        a.axhline(0, color=P.INK, lw=0.8)
        for j, imt in enumerate(imts):
            f = tb[(tb.cls == cls) & (tb.gmm == k) & (tb.imt == imt) & (tb["var"] == var) & (tb.term == term)
                   & (tb.band == band)]
            if len(f):
                x = f.x * (1 + 0.03 * (j - 1)) if logx else f.x + (j - 1) * 0.03 * (f.x.max() - f.x.min() + 1e-9)
                a.errorbar(x, f["mean"], Z90 * f.se, fmt="o-", ms=3, lw=1, color=P.SERIES[j], label=imt)
        a.set_title(label(k, fl), fontsize=10)
        a.set_ylim(*ylim)
        if logx:
            a.set_xscale("log")
        P.darkgrid(a)
    axs[0].legend(fontsize=7.5)
    fig.supxlabel(xlab)
    fig.supylabel(term)
    fig.tight_layout()
    save(fig, out, name)


def dist(tb, cls, out, fl, ks, var):
    bands = list(dict.fromkeys(tb[(tb["var"] == var) & (tb.cls == cls)].band))
    fig, axs = grid(ks)
    for a, k in zip(axs, ks):
        a.axhline(0, color=P.INK, lw=0.8)
        a.axvspan(1, CFG["trends"]["near_km"], color=P.INK, alpha=0.07, lw=0)
        for j, b in enumerate(bands):
            f = tb[(tb.cls == cls) & (tb.gmm == k) & (tb.imt == "PGA") & (tb["var"] == var) & (tb.band == b)]
            if len(f):
                a.errorbar(f.x * (1 + 0.03 * (j - 1)), f["mean"], Z90 * f.se, fmt="o-", ms=3, lw=1,
                           color=P.SERIES[j], label=f"Mw {b}")
        a.set_title(label(k, fl), fontsize=10)
        a.set_xscale("log")
        a.set_ylim(-1.0, 1.0)
        P.darkgrid(a)
    axs[0].legend(fontsize=7.5)
    fig.supxlabel(f"{'Rrup' if var == 'rrup' else 'Rhypo'} (km); shaded: near source")
    fig.supylabel("δWS, PGA")
    fig.tight_layout()
    save(fig, out, f"dws_{var}_{cls}")


def sigma(m, cls, out, fl, ks):
    fig, axs = plt.subplots(1, 3, figsize=(13, 0.3 * len(ks) + 1.6), sharey=True)
    f0 = m[(m.cls == cls) & (m.subset == "all")]
    for a, imt in zip(axs, ("PGA", "SA(0.2)", "SA(1.0)")):
        f = f0[f0.imt == imt].set_index("gmm").reindex(ks)
        y = np.arange(len(ks))
        for col, k, mk, lab in [(P.SERIES[0], "tau", "o", "τ data"), (P.SERIES[1], "phi_s2s", "s", "φS2S data"),
                                (P.SERIES[2], "phi_ss", "D", "φSS data"), (P.INK, "sig", "*", "σ data")]:
            a.scatter(f[k], y, marker=mk, color=col, s=22, label=lab, zorder=3)
        a.scatter(f.tau_m, y + 0.25, marker="o", facecolor="none", edgecolor=P.SERIES[0], s=22, label="τ model")
        a.scatter(f.phi_m, y + 0.25, marker="s", facecolor="none", edgecolor=P.SERIES[2], s=22, label="φ model")
        a.scatter(f.sig_m, y + 0.25, marker="*", facecolor="none", edgecolor=P.INK, s=40, label="σ model")
        a.set_title(imt)
        a.set_xlabel("ln units")
        P.darkgrid(a)
    axs[0].set_yticks(range(len(ks)), [label(k, fl) for k in ks])
    axs[0].invert_yaxis()
    axs[-1].legend(fontsize=7.5, loc="lower right")
    fig.suptitle(f"{NAMES[cls]}, all events: the data's τ, φS2S, φSS against the model's (open: model; Youngs 1997, "
                 f"AB03 and CB15 publish σ only)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    save(fig, out, f"sigma_{cls}")


def zqq(t, cls, out, fl, ks):
    fig, axs = grid(ks, 2.4, 2.4)
    p = (np.arange(1, 200) - 0.5) / 199
    for a, k in zip(axs, ks):
        for j, imt in enumerate(("PGA", "SA(1.0)")):
            z = np.sort(t[(t.gmm == k) & (t.imt == imt)].z.to_numpy())
            if len(z):
                a.plot(norm.ppf(p), np.quantile(z, p), lw=1.4, color=P.SERIES[j], label=imt)
        a.plot([-3, 3], [-3, 3], color=P.INK, lw=0.8)
        a.set_title(label(k, fl), fontsize=10)
        a.set(xlim=(-3, 3), ylim=(-4, 4))
        P.darkgrid(a)
    axs[0].legend(fontsize=7.5)
    fig.supxlabel("N(0, 1) quantile")
    fig.supylabel("z = r / σ model quantile")
    fig.tight_layout()
    save(fig, out, f"z_{cls}")


def ranks(m, cls, out, fl):
    subs = [s for s in SUB if len(m[(m.cls == cls) & (m.subset == s)])]
    fig, axs = plt.subplots(1, len(subs), figsize=(4.3 * len(subs), 0.3 * m[m.cls == cls].gmm.nunique() + 1.6))
    axs = np.atleast_1d(axs)
    for a, sk in zip(axs, subs):
        f = m[(m.cls == cls) & (m.subset == sk)].drop_duplicates("gmm").sort_values("mean_rank")
        y = np.arange(len(f))
        a.hlines(y, f.mean_rank_5, f.mean_rank_95, color=SUB[sk][1], lw=2.2)
        a.scatter(f.mean_rank, y, color=P.INK, s=18, zorder=3)
        for yy, pb in zip(y, f.p_best):
            a.text(f.mean_rank_95.max() + 0.4, yy, f"{pb:.2f}", va="center", fontsize=7.5)
        a.set_yticks(y, [label(k, fl) for k in f.gmm])
        a.invert_yaxis()
        a.set_title(f"{SUB[sk][0]} ({int(f.n_ev.iloc[0]) if 'n_ev' in f else ''} events)")
        a.set_xlabel(f"mean rank ({', '.join(SCORE[k] for k in CFG['rank']['scores'])}; PGA, SA 0.2, 1.0 s)")
        P.darkgrid(a)
    fig.suptitle(f"{NAMES[cls]}: mean rank with its 90 % bootstrap interval; right: p_best, the share of resamples "
                 f"where the model ranks at least as well as the best", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    save(fig, out, f"ranks_{cls}")


def main(out, cfg=CFG):
    (out / "figs").mkdir(exist_ok=True)
    P.apply(11)
    plt.rcParams.update(RC)
    m = pd.read_csv(out / "model_table.csv")
    tb = pd.read_csv(out / "trends_bins.csv")
    for cls in CLASSES:
        fl = cfg[cls]["gmms"]
        ks = order(m, cls)
        t = pd.read_csv(out / f"terms_{cls}.csv.gz")
        bias(m, cls, out, fl)
        bins_plot(tb, cls, out, fl, ks, "mw", "bias per band (c + δB)", "all", f"bias_mw_{cls}",
                  "Mw band (mean Mw of the events)", (-1.2, 1.2))
        bins_plot(tb, cls, out, fl, ks, "hypo_depth", "δB", "all", f"db_depth_{cls}", "hypocentral depth (km)",
                  (-1.2, 1.2))
        bins_plot(tb, cls, out, fl, ks, "vs30", "δWS", "all", f"dws_vs30_{cls}", "Vs30 (m/s)", (-1.0, 1.0),
                  logx=True)
        for v in ("rrup", "rhypo"):
            dist(tb, cls, out, fl, ks, v)
        sigma(m, cls, out, fl, ks)
        zqq(t, cls, out, fl, ks)
        ranks(m, cls, out, fl)


def scores(m, cls, out, keys, imts):
    """LLH and |bias| of the screened models on Mw >= 6.5 per period, each rescaled across the models (longest best),
    value and rank at the bar end, in the order of the full-sample mean rank of the rule."""
    f = m[(m.cls == cls) & (m.subset == "m65") & m.gmm.isin(keys)].copy()
    f["abs_bias"] = f.bias.abs()
    ks = f.drop_duplicates("gmm").sort_values("mean_rank").gmm.tolist()
    sc = {"llh": ("LLH (bits)", "#8b0000"), "abs_bias": ("|bias| (ln)", "#008080")}
    fig, axs = plt.subplots(1, len(imts), figsize=(3.8 * len(imts), 0.55 * len(ks) + 1.6), sharey=True)
    for a, imt in zip(axs, imts):
        g = f[f.imt == imt].set_index("gmm").loc[ks]
        for j, (s, (lab, col)) in enumerate(sc.items()):
            v = g[s]
            x = (v.max() - v) / (v.max() - v.min())
            y = np.arange(len(ks)) + (j - 0.5) * 0.36
            a.barh(y, 0.12 + 0.88 * x, height=0.33, color=col, label=lab)
            for yy, xx, vv, rr in zip(y, x, v, v.rank(method="min")):
                a.text(0.13 + 0.88 * xx, yy, f"{vv:.2f} ({rr:.0f})", va="center", fontsize=7, color=col)
        a.set_yticks(range(len(ks)), ks)
        a.set_xlim(0, 1.35)
        a.set_xticks([0.12, 1.0], ["worst", "best"])
        a.set_title(imt)
        P.darkgrid(a)
    axs[0].invert_yaxis()
    axs[0].legend(loc="lower right")
    fig.suptitle(f"{NAMES[cls]}, Mw ≥ 6.5: the two scores of the rule per period, rescaled across the screened models "
                 "(longest best); value (rank); order: mean rank of the rule", x=0.01, ha="left", fontsize=11)
    save(fig, out, f"scores_{cls}")


def set_bias(steps, final, cls, out):
    """R3: bias of the chosen set per Mw band and period with its 90 % interval."""
    fin = final[final.cls == cls]
    fig, axs = plt.subplots(1, len(fin), figsize=(6 * len(fin), 3.8), squeeze=False)
    for a, (_, r) in zip(axs[0], fin.iterrows()):
        t = steps[(steps.cls == cls) & (steps.subset == r.subset) & (steps.step == r.steps)]
        bands = list(dict.fromkeys(zip(t.lo, t.hi)))
        for j, imt in enumerate(dict.fromkeys(t.imt)):
            g = t[t.imt == imt].set_index(["lo", "hi"]).loc[bands]
            a.errorbar(np.arange(len(bands)) + (j - 1) * 0.15, g.bias, Z90 * g.se, fmt="o", color=P.SERIES[j],
                       label=imt)
        a.axhline(0, color=P.INK, lw=0.8)
        a.set_xticks(range(len(bands)), [f"Mw ≥ {lo:g}" if hi > 9 else f"Mw {lo:g}–{hi:g}" for lo, hi in bands])
        a.set_ylabel("set bias ln(obs / pred), 90 %")
        a.set_title(f"{r.subset}: {r.models}")
        P.darkgrid(a)
    axs[0, 0].legend()
    fig.suptitle(f"{NAMES[cls]}: bias of the chosen equal-weight set (R3)", x=0.01, ha="left", fontsize=11)
    save(fig, out, f"set_bias_{cls}")


def near_scaling(d, out, med, sc):
    """Interface PGA medians against Mw at the scenario of select.scaling, with the interface records nearer than
    its record distance."""
    rec = d[(d.cls == "interface") & (d.rrup < sc["record_km"]) & (d.mw >= 6.5)]
    fig, a = plt.subplots(figsize=(8.5, 5.2))
    for j, (k, (M, y)) in enumerate(med.items()):
        a.plot(M, y, color=P.SERIES[j], lw=1.5, label=k)
    s = a.scatter(rec.mw, rec.PGA, c=rec.rrup, cmap="viridis", s=34, edgecolor=P.INK, lw=0.5, zorder=5,
                  label=f"records, Rrup < {sc['record_km']:g} km")
    fig.colorbar(s, ax=a, label="record Rrup (km)")
    a.set_yscale("log")
    a.set_xlabel("Mw")
    a.set_ylabel("PGA (g)")
    a.legend(loc="upper left", fontsize=8)
    P.darkgrid(a)
    fig.suptitle(f"Interface PGA medians at Rrup {sc['rrup']:g} km, Vs30 {sc['vs30']:g} (scenario of select.scaling), "
                 "with the records at their own Vs30", x=0.01, ha="left", fontsize=11)
    save(fig, out, "near_scaling")


def resid_distance(rd, cls, out):
    """δWS (solid) and total residual c + δB + δWS (dashed) per Rrup bin, per model; rows magnitude subsets, columns
    periods; open markers: bins with fewer events than select.distance.min_events."""
    f = rd[rd.cls == cls]
    subs, imts, ks = list(dict.fromkeys(f.subset)), list(dict.fromkeys(f.imt)), list(dict.fromkeys(f.gmm))
    bins = sorted(set(zip(f.lo, f.hi)))
    fig, axs = plt.subplots(len(subs), len(imts), figsize=(4.6 * len(imts), 3.3 * len(subs)), sharex=True,
                            sharey=True, squeeze=False)
    for i, sk in enumerate(subs):
        for j, imt in enumerate(imts):
            a = axs[i, j]
            for c, k in enumerate(ks):
                for term, ls in (("dws", "-"), ("total", "--")):
                    g = f[(f.subset == sk) & (f.imt == imt) & (f.gmm == k) & (f.term == term)]
                    x = np.array([bins.index((lo, hi)) for lo, hi in zip(g.lo, g.hi)]) + (c - 1) * 0.08
                    a.errorbar(x, g["mean"], Z90 * g.se, color=P.SERIES[c], ls=ls, lw=1.1, fmt="none")
                    a.plot(x, g["mean"], ls=ls, color=P.SERIES[c], lw=1.1,
                           label=f"{k}, {'δWS' if term == 'dws' else 'total'}" if i == 0 and j == 0 else None)
                    a.scatter(x, g["mean"], s=22, color=np.where(g.few, "white", P.SERIES[c]), edgecolor=P.SERIES[c],
                              zorder=4)
            a.axhline(0, color=P.INK, lw=0.8)
            a.set_title(f"{sk}, {imt}")
            a.set_xticks(range(len(bins)), [f"{lo:g}–{hi:g}" if hi < 999 else f"> {lo:g}" for lo, hi in bins],
                         fontsize=7.5)
            P.darkgrid(a)
        axs[i, 0].set_ylabel("residual ln(obs / pred), 90 %")
    for a in axs[-1]:
        a.set_xlabel("Rrup bin (km)")
    axs[0, 0].legend(fontsize=7, loc="lower left")
    fig.suptitle(f"{NAMES[cls]}: residuals of the proposed models per distance (solid δWS, dashed c + δB + δWS; "
                 "open: fewer than the minimum events)", x=0.01, ha="left", fontsize=11)
    save(fig, out, f"resid_distance_{cls}")
