"""T10: check figures of a STATS run, ported from psha_chile8 fits/figs.py and mc_maps.py (docs/FIGURE_STYLE.md):
frequency-magnitude panels per class and per interface segment, Mc(t), the historical steps, Mc maps, the large-event
check, b against the fit floor, and weight-1 events against all weights (D-STA-15)."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.legend_handler import HandlerTuple
from scipy import stats

from . import gr as G
from . import table as TB
from .run import F, ROOT, S, masters, table_of
from ..common.plots import CLASS, FAMILY

INK = "0.15"
CLASSES = S["inslab"]["units"] + S["crustal"]["units"]
SEGS = ["interface"] + sorted(S["interface"]["series"], key=lambda k: -int(k[3:]))
MASTER = ["interface"] + [f"master{i}" for i in range(len(S["interface"]["master"]["limits"]) + 1, 0, -1)] if "master" in S["interface"] else []
SEG_YLIM, CLASS_LIM = (8e-5, 300), dict(y=(2e-4, 300), x=(4.9, 8.35))


def rc():
    plt.rcParams.update({"font.family": "Ubuntu", "font.size": 7, "axes.facecolor": "#eaeaf2", "axes.edgecolor": "none", "axes.grid": True,
                         "grid.color": "white", "axes.axisbelow": True, "mathtext.fontset": "custom", "mathtext.rm": "Ubuntu",
                         "mathtext.it": "Ubuntu:italic", "mathtext.bf": "Ubuntu:bold", "text.color": INK, "axes.labelcolor": INK,
                         "xtick.major.size": 2, "ytick.major.size": 2, "xtick.minor.size": 1, "ytick.minor.size": 1})


def color(s):
    return CLASS[s["cls"]][1] if s["cls"] in CLASS else FAMILY[s["family"]]


def tones(s):
    """Cumulative (darker) and incremental (lighter) tone of the class colour of a unit."""
    c = np.array(matplotlib.colors.to_rgb(color(s)))
    return tuple(c * 0.72), tuple(c + (1 - c) * 0.38)


def save(fig, f):
    fig.savefig(f, dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def inc(f, x):
    """Fitted rate in a 0.1 bin centred at x; the tapered line goes on decaying above Mmax."""
    if f["shape"] == "taper":
        return G.n_ge(f, x - G.DM / 2) - G.n_ge(f, x + G.DM / 2)
    return G.n_ge(f, x - G.DM / 2) - np.where(x + G.DM / 2 < f["mmax"] + G.DM / 2, G.n_ge(f, x + G.DM / 2), 0.0)


def band(f, x, cum=True, q=(2.5, 97.5)):
    """95 % confidence band of the fit from its bootstrap replicates of b and rate; cumulative, or the rate of a 0.1 bin
    centred at x."""
    ok = np.isfinite(f["bb"]) & np.isfinite(f["rr"])
    g = dict(f, b=f["bb"][ok, None], rate=f["rr"][ok, None])
    return np.percentile(G.n_ge(g, x[None]) if cum else inc(g, x[None]), q, axis=0)


def named(d, u, f, n=3, mmin=6.5):
    """The largest weight-1 events of a unit that are not in its fit (before its first year), with their name."""
    nm = pd.read_csv(ROOT / S["named"]).set_index("event_id").name
    e = d[(d["W_" + u] >= 0.999) & (f["w"] == 0) & (d.mw >= mmin)].nlargest(n, "mw")
    return [(r.mw, nm.get(r.event_id, str(int(r.t)))) for r in e.itertuples()]


def fmd(ax, d, u, s, f, tb, xlim, fs=6.5, name=None, loc="lower left", events=False):
    """One unit: cumulative (filled points, solid line) and incremental (open points, dashed line) in two tones of the
    class colour, each fit with its 95 % confidence band; observed incremental rates with a Poisson 1-sigma interval;
    completeness steps as thin lines with their year. f the tapered fit with its bootstrap."""
    cu, ic = tones(s)
    c = G.centres()
    use = f["T"] > 0
    T = np.where(use, f["T"], 1)
    r = np.where(use, f["cnt"] / T, 0.0)
    cum = np.cumsum(r[::-1])[::-1]
    k = use & (f["cnt"] > 0)
    xe = f["mmax"] + 0.8
    xx = np.arange(5.0, xe + 1e-6, 0.01)
    lo, hi = band(f, xx)
    ax.fill_between(xx, lo, hi, color=cu, alpha=0.18, lw=0)
    ax.plot(xx, G.n_ge(f, xx), color=cu, lw=1.0)
    xi = np.arange(4.95, xe - 0.05 + 1e-6, 0.01)
    lo, hi = band(f, xi, cum=False)
    ax.fill_between(xi, lo, hi, color=ic, alpha=0.2, lw=0)
    ax.plot(xi, inc(f, xi), color=ic, lw=0.8, ls=(0, (4, 2)))
    ax.plot(c[k], cum[k], "o", ms=2.8, color=cu, mec="white", mew=0.35, zorder=4)
    n = f["cnt"][k]
    ax.vlines(c[k], stats.chi2.ppf(0.16, 2 * n) / 2 / T[k], stats.chi2.ppf(0.84, 2 * (n + 1)) / 2 / T[k], color=ic, lw=0.5, alpha=0.6, zorder=3)
    ax.plot(c[k], r[k], "o", ms=2.4, mfc="white", mec=ic, mew=0.6, zorder=4)
    xt = -np.inf
    for mf, y in sorted(tb):
        ax.axvline(mf - 0.05, color="0.45", lw=0.5, ls=(0, (3, 2)), zorder=2.5)
        xt = max(mf - 0.02, xt + 0.03 * (xlim[1] - xlim[0]))
        ax.text(xt, 0.985, str(y), transform=ax.get_xaxis_transform(), fontsize=5, color="0.4", va="top", ha="left", rotation=90)
    for i, (mw, lab) in enumerate(sorted(named(d, u, f)) if events else []):
        y = 0.06 + 0.075 * i
        ax.plot(mw, y, "o", ms=3.5, mfc="white", mec=INK, mew=0.7, transform=ax.get_xaxis_transform(), zorder=5)
        left = mw > 7.3
        ax.text(mw + (-0.1 if left else 0.1), y, lab, transform=ax.get_xaxis_transform(), fontsize=5, color="0.25", va="center",
                ha="right" if left else "left", zorder=5)
    name = name or s["name"][0].upper() + s["name"][1:]
    x, ha = (0.96, "right") if "right" in loc else (0.04, "left")
    y, va = (0.97, "top") if "upper" in loc else (0.04, "bottom")
    ax.text(x, y, f"{name}\n$b = {f['b']:.2f} \\pm {np.nanstd(f['bb']):.2f}${' (family)' if 'b_from' in s else ''}\n"
            f"$M_\\mathrm{{max}} = {f['mmax'] - 0.05:.1f}$", transform=ax.transAxes, ha=ha, va=va, fontsize=fs, linespacing=1.4)
    ax.set(yscale="log", xlim=xlim)
    ax.tick_params(labelsize=fs)


def handles(s, events=False):
    """Legend of fmd: line and marker together per curve."""
    cu, ic = tones(s)
    h = [(plt.Line2D([], [], color=cu, lw=1.0), plt.Line2D([], [], ls="", marker="o", ms=2.8, color=cu, mec="white", mew=0.35)),
         (plt.Line2D([], [], color=ic, lw=0.8, ls=(0, (4, 2))), plt.Line2D([], [], ls="", marker="o", ms=2.4, mfc="white", mec=ic, mew=0.6)),
         plt.Rectangle((0, 0), 1, 1, color="0.5", alpha=0.3, lw=0), plt.Line2D([], [], color="0.4", lw=0.6),
         plt.Line2D([], [], color="0.45", lw=0.5, ls=(0, (3, 2)))]
    l = ["Cumulative", "Incremental", "95 % confidence", r"Poisson $1\sigma$", "Completeness year"]
    if events:
        h.append(plt.Line2D([], [], ls="", marker="o", ms=3.5, mfc="white", mec=INK, mew=0.7))
        l.append("Named event, not in the fit")
    return h, l, dict(handler_map={tuple: HandlerTuple(ndivide=None, pad=0.6)})


def outlines(ax, polys, ext):
    """Polygons (colour, shapely geometry) on a plain map."""
    for col, g in polys:
        for p in getattr(g, "geoms", [g]):
            ax.add_patch(plt.Polygon(np.asarray(p.exterior.coords), closed=True, fc=col, ec="0.3", lw=0.3, alpha=0.9))
    ax.set(xlim=ext[:2], ylim=ext[2:], aspect=1 / np.cos(np.radians(np.mean(ext[2:]))))
    ax.tick_params(labelsize=5, labelbottom=False, labelleft=False, labelright=True, length=0)
    ax.set_yticks(np.arange(-50, -15, 10), [f"{-v}° S" for v in np.arange(-50, -15, 10)])
    ax.set_xticks([])


def shapes(dat, name, key):
    import shapely
    return {f["properties"][key]: shapely.geometry.shape(f["geometry"]) for f in json.loads((dat / f"{name}.geojson").read_text())["features"]
            if f["properties"].get("bottom", 50.0) == 50.0}


def fig_classes(out, d, U, T, A, dat):
    """Frequency-magnitude distributions of the in-slab (top row) and crustal classes, page width."""
    fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9))
    for k, (a, u) in enumerate(zip([*ax[0, :3], *ax[1]], CLASSES)):
        nm = U[u]["name"].replace(", ", "\n")
        fmd(a, d, u, U[u], A[u], table_of(U[u], T), CLASS_LIM["x"], loc="upper right", name=nm[0].upper() + nm[1:], events=True)
        a.set_ylim(*CLASS_LIM["y"])
        a.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
        a.tick_params(labelleft=a in ax[:, 0], labelbottom=k >= 3)
    for a in ax[:, 0]:
        a.set_ylabel("Annual rate", fontsize=7)
    for a in ax[-1]:
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
    fig.subplots_adjust(left=0.065, right=0.995, top=0.99, bottom=0.17, wspace=0.07, hspace=0.07)
    ax[0, 3].set_facecolor("none")
    ax[0, 3].grid(False)
    cl = shapes(dat, "crustal_classes", "cls")
    outlines(ax[0, 3], [(tones(U["intraslab_intermediate"])[1], shapes(dat, "inslab_area", "area")["inslab"])] +
             [(tones(U[c])[1], cl[c]) for c in S["crustal"]["units"]], [-79, -61, -57, -16])
    h, l, kw = handles(U["intraslab_intermediate"], events=True)
    fig.legend(h, l, loc="lower center", ncol=len(h), fontsize=6, frameon=False, handlelength=2.8, bbox_to_anchor=(0.5, 0), **kw)
    save(fig, out / "fmd_classes.png")


def fig_segments(out, d, U, T, A, dat, us=SEGS, file="fmd_interface_segments.png"):
    """Interface margin and its units (north to south: the segments, or the master units) with the map of their
    footprints."""
    nr = -(-(len(us) + 1) // 3)
    cells = set(range(len(us))) | {3 * nr - 1}
    fig = plt.figure(figsize=(6.9, 2.35 * nr + 0.2))
    gs = matplotlib.gridspec.GridSpec(nr, 3, figure=fig, wspace=0.08, hspace=0.12)
    for k, u in enumerate(us):
        a = fig.add_subplot(gs[k // 3, k % 3])
        nm = U[u]["name"].replace("interface master unit, ", "").replace("interface, ", "")
        fmd(a, d, u, U[u], A[u], table_of(U[u], T), (4.9, 9.85), name="Whole margin" if u == "interface" else nm)
        a.set(ylim=SEG_YLIM, xticks=[5, 6, 7, 8, 9])
        a.tick_params(labelleft=not k % 3, labelbottom=k + 3 not in cells)
        if not k % 3:
            a.set_ylabel("Annual rate", fontsize=7)
        if k + 3 not in cells:
            a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
    sub = gs[nr - 1, 2].subgridspec(1, 2, width_ratios=[1.25, 1], wspace=0.05)
    m = fig.add_subplot(sub[1])
    m.set_facecolor("none")
    m.grid(False)
    fp = shapes(dat, "interface_footprints", "segment") if us is SEGS else {u: v["footprint"] for u, v in masters(dat).items()}
    outlines(m, [(["#9dc3e0", "#5b9bd5"][i % 2], fp[u]) for i, u in enumerate(us[1:])], [-77.5, -68.5, -46.5, -15.0])
    for u in us[1:]:
        c = fp[u].representative_point()
        m.text(-68.8, c.y, u.removeprefix("seg").removeprefix("master"), fontsize=5, va="center", ha="right", color="0.25")
    lg = fig.add_subplot(sub[0])
    lg.axis("off")
    h, l, kw = handles(U["interface"])
    lg.legend(h, l, loc="lower left", fontsize=6, frameon=False, handlelength=2.8, borderaxespad=0.0, **kw)
    save(fig, out / file)


def fig_check(out, U, x):
    """Large-event check: fitted and observed numbers of Mw >= 7 and 8 inside the table of each unit."""
    x = x[x["shape"] == "taper"].reset_index(drop=True)
    fig, ax = plt.subplots(1, 2, figsize=(6.9, 0.17 * len(x) + 1.0), sharey=True)
    yy = np.arange(len(x))[::-1]
    for a, M in zip(ax, F["check"]):
        for y, r in zip(yy, x.itertuples()):
            e, o = getattr(r, f"exp{M:g}"), getattr(r, f"obs{M:g}")
            if e < 0.05 and o == 0:
                continue
            lo, hi = G.band(e, getattr(r, f"phi{M:g}"))
            a.plot([lo, hi], [y, y], color="0.6", lw=3, solid_capstyle="butt", alpha=0.6)
            a.plot(e, y, "|", color=INK, ms=7, mew=1)
            a.plot(o, y, "o", color=color(U[r.unit]), ms=4, mec="k" if not getattr(r, f"ok{M:g}") else "none", mew=0.9)
        a.set_xscale("symlog", linthresh=1)
        a.set(xlim=(-0.2, 90), xlabel=f"Events of $M_\\mathrm{{w}} \\geq$ {M:g} inside the completeness table")
        a.set_xticks([0, 1, 3, 10, 30], ["0", "1", "3", "10", "30"])
    ax[0].set_yticks(yy, [n[0].upper() + n[1:] for n in x.name])
    h = [plt.Line2D([], [], ls="", marker="|", color=INK, ms=7, mew=1), plt.Line2D([], [], color="0.6", lw=3, alpha=0.6),
         plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4), plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4, mec="k", mew=0.9)]
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.legend(h, ["Fitted", "5–95 % of the fitted number, clusters drawn whole", "Observed (weighted count)", "Observed, outside the band"],
               loc="lower center", ncol=4, fontsize=6, frameon=False)
    save(fig, out / "large_event_check.png")


def fig_floor(out, U, x, fl):
    """b against the fit floor per unit with its own b (Q-50); the band is the reference fit, b +- one bootstrap sd."""
    us = [u for u in SEGS + [u for u in U if u not in SEGS] if "b_from" not in U[u]]
    nr = -(-len(us) // 5)
    fig, ax = plt.subplots(nr, 5, figsize=(6.9, 1.6 * nr), sharex=True, sharey=True)
    for a, u in zip(ax.ravel(), us):
        r = x[(x.unit == u) & (x["shape"] == "trunc")].iloc[0]
        q = fl[fl.unit == u]
        a.axhspan(r.b - r.b_sd, r.b + r.b_sd, color="0.2", alpha=0.12, lw=0)
        a.errorbar(q.floor, q.b, yerr=q.b_sd, fmt="-o", ms=2.5, lw=0.8, elinewidth=0.5, color=color(U[u]))
        a.axvline(F["floor"], color="0.45", lw=0.5, ls=(0, (3, 2)))
        a.text(0.96, 0.96, U[u]["name"][0].upper() + U[u]["name"][1:], transform=a.transAxes, ha="right", va="top", fontsize=6)
    for a in ax.ravel()[len(us):]:
        a.axis("off")
    ax[0, -1].tick_params(labelbottom=True)
    ax[0, 0].set(ylim=(0.6, 1.6), xticks=[4.5, 5.0, 5.5, 6.0])
    for a in ax[:, 0]:
        a.set_ylabel("b")
    for a in ax[-1]:
        a.set_xlabel("Lowest magnitude fitted")
    fig.tight_layout(pad=0.4)
    save(fig, out / "b_floor.png")


def fig_w1(out, U, x):
    """Fits with the weight-1 events only against all weights (D-STA-15): b, and the rates as a share of the all-weights
    fit."""
    x = x[x["shape"] == "taper"].reset_index(drop=True)
    yy = np.arange(len(x))[::-1]
    col = [color(U[u]) for u in x.unit]
    fig, ax = plt.subplots(1, 3, figsize=(6.9, 0.17 * len(x) + 1.0), sharey=True)
    ax[0].errorbar(x.b, yy, xerr=1.645 * x.b_sd, fmt="none", ecolor="0.3", lw=0.7, capsize=1.5)
    ax[0].scatter(x.b, yy, c=col, s=14, zorder=3)
    ax[0].scatter(x.b_w1, yy, fc="white", ec=col, s=14, lw=0.8, zorder=4)
    ax[0].set_xlabel("b")
    for a, M in zip(ax[1:], (5, 7)):
        a.errorbar(np.ones(len(x)), yy, xerr=[1 - x[f"N{M}_lo"] / x[f"N{M}"], x[f"N{M}_hi"] / x[f"N{M}"] - 1], fmt="none", ecolor="0.3", lw=0.7, capsize=1.5)
        a.scatter(np.ones(len(x)), yy, c=col, s=14, zorder=3)
        a.scatter(x[f"N{M}_w1"] / x[f"N{M}"], yy, fc="white", ec=col, s=14, lw=0.8, zorder=4)
        a.set(xlim=(0, 1.6), xlabel=f"$N(M_\\mathrm{{w}} \\geq {M})$ over the fit with all weights")
    ax[0].set_yticks(yy, [n[0].upper() + n[1:] for n in x.name])
    h = [plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4), plt.Line2D([], [], ls="", marker="o", mfc="white", mec="0.4", ms=4),
         plt.Line2D([], [], color="0.3", lw=0.7)]
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.legend(h, ["All weights", "Weight-1 events only", "5–95 % of the bootstrap"], loc="lower center", ncol=3, fontsize=6, frameon=False)
    save(fig, out / "weight1.png")


def stairs(ax, tb, te, **kw):
    z = sorted(tb, key=lambda v: v[1])
    ax.step([y for _, y in z] + [te], [mf for mf, _ in z] + [z[-1][0]], where="post", **kw)


def fig_mc(out, U, te, T, mcs):
    """Mc(t) of the whole margin and of each segment (bootstrap 16-84 %), the steps measured from each series, and
    the instrumental steps of the fits (from the fit floor)."""
    ser = [("margin", "Whole margin")] + [(U[u]["series"], U[u]["name"].replace("interface, ", "")) for u in SEGS[1:]]
    fig, ax = plt.subplots(2, 4, figsize=(6.9, 4.0), sharey=True, sharex=True)
    cu, ic = tones(U["interface"])
    for a, (k, name) in zip(ax.ravel(), ser):
        q = mcs[k].sort_values("t")
        a.fill_between(q.t, q.lo, q.hi, color=ic, alpha=0.35, lw=0, step="mid")
        a.plot(q.t, q.mc, color=cu, lw=0.5, drawstyle="steps-mid")
        stairs(a, T[k], te, color=INK, lw=0.9)
        stairs(a, TB.cut(T[k], F["floor"]), te, color=INK, lw=0.8, ls=(0, (3, 2)))
        a.text(0.96, 0.96, name, transform=a.transAxes, ha="right", va="top", fontsize=6)
        a.set(xlim=(TB.HIST_FROM, te), xticks=[1970, 1990, 2010])
        a.tick_params(labelsize=6)
    for a in ax[-1]:
        a.set_xlabel("Year", fontsize=7)
    ax[0, 0].set_ylim(3.4, 5.8)
    for a in ax[:, 0]:
        a.set_ylabel(r"$M_\mathrm{c}$", fontsize=7)
    h = [(plt.Rectangle((0, 0), 1, 1, color=ic, alpha=0.35, lw=0), plt.Line2D([], [], color=cu, lw=0.5)), plt.Line2D([], [], color=INK, lw=0.9),
         plt.Line2D([], [], color=INK, lw=0.8, ls=(0, (3, 2)))]
    fig.tight_layout(rect=(0, 0.06, 1, 1), pad=0.4, w_pad=0.3)
    fig.legend(h, [r"$M_\mathrm{c}(t)$, bootstrap 16–84 %", "Measured steps", f"Fits, from $M_\\mathrm{{w}}$ {F['floor']:.1f}"], loc="lower center",
               ncol=3, fontsize=6, frameon=False, handlelength=2.6, handler_map={tuple: HandlerTuple(ndivide=1)})
    save(fig, out / "mc_time.png")


def fig_historical(out, d, U, te):
    """Historical completeness: per step of the table (all events inside the areas, no weights) the cumulative number
    in time, the step, the years of the two published checks and the rate from the step."""
    e = d[d.in_area]
    m, t = e.mw.to_numpy(), e.t.to_numpy()
    st = sorted(tuple(q) for q in S["completeness"]["historical"])
    cls = [(mf, st[i + 1][0] if i + 1 < len(st) else 10.0, y) for i, (mf, y) in enumerate(st)]
    fig, ax = plt.subplots(1, len(cls), figsize=(6.9, 2.5))
    col = tones(U["interface"])[0]
    for a, (lo, hi, y0) in zip(ax, cls):
        tt = np.sort(t[(m >= lo - 0.05) & (m < hi - 0.05)])
        a.step(np.r_[1500, tt, te], np.r_[0, np.arange(1, tt.size + 1), tt.size], where="post", color=col, lw=1.0)
        rate, n0 = (tt >= y0).sum() / (te - y0), (tt < y0).sum()
        a.plot([y0, te], [n0, n0 + rate * (te - y0)], color=INK, lw=0.8, ls=(0, (4, 2)))
        a.axvline(y0, color=INK, lw=0.7)
        hg, al = TB.hg2012(tt), TB.albarello2001(tt, te)
        for v, ls in ((hg, ":"), (al, "-.")):
            if np.isfinite(v):
                a.axvline(v, color="0.45", lw=0.6, ls=ls)
        lab = f"$M_\\mathrm{{w}}$ {lo:.1f}–{hi - 0.1:.1f}" if hi < 10 else f"$M_\\mathrm{{w}} \\geq$ {lo:.1f}"
        a.text(0.04, 0.96, f"{lab}\n{tt.size} events, {rate * 100:.1f} per century from {y0}", transform=a.transAxes, ha="left", va="top",
               fontsize=6, linespacing=1.4)
        a.set_xlim(1500, te)
        a.set_xlabel("Year", fontsize=7)
        a.tick_params(labelsize=6.5)
    ax[0].set_ylabel("Cumulative number", fontsize=7)
    h = [plt.Line2D([], [], color=col, lw=1.0), plt.Line2D([], [], color=INK, lw=0.8, ls=(0, (4, 2))), plt.Line2D([], [], color=INK, lw=0.7),
         plt.Line2D([], [], color="0.45", lw=0.6, ls=":"), plt.Line2D([], [], color="0.45", lw=0.6, ls="-.")]
    l = ["Observed", "Rate from the completeness year", "Completeness year", "Hakimhashemi and Grünthal (2012)", "Albarello et al. (2001)"]
    fig.tight_layout(rect=(0, 0.12, 1, 1), pad=0.4, w_pad=0.6)
    fig.legend(h, l, loc="lower center", ncol=5, fontsize=6, frameon=False, handlelength=2.4)
    save(fig, out / "historical.png")


def fig_maps(out, nodes):
    """Mc per network window on the nodes (events within r_km), drawn as a mesh."""
    from ..catalog.figs import MERC, PC, basemap
    K = S["completeness"]["maps"]
    cmap = plt.get_cmap("viridis_r", 10)
    norm = matplotlib.colors.BoundaryNorm(np.arange(3.5, 5.51, 0.2), cmap.N)
    ext = [-78.0, -62.0, -57.0, -15.0]
    fig = plt.figure(figsize=(6.9, 3.6))
    n = len(K["windows"])
    for i, (a, b) in enumerate(K["windows"]):
        ax = fig.add_axes([0.01 + i * 0.98 / n, 0.14, 0.98 / n - 0.008, 0.85], projection=MERC)
        ax.set_extent(ext, PC)
        basemap(ax, ext, px=500)
        q = nodes[nodes.start == a].pivot(index="lat", columns="lon", values="mc")
        if q.size:
            h = K["step"] / 2
            ax.pcolormesh(np.r_[q.columns - h, q.columns[-1] + h], np.r_[q.index - h, q.index[-1] + h], q.to_numpy(float), cmap=cmap, norm=norm,
                          transform=PC, alpha=0.85, zorder=3)
        ax.text(0.05, 0.02, f"{a}–{b - 1}", transform=ax.transAxes, fontsize=6, va="bottom", zorder=6)
    cax = fig.add_axes([0.3, 0.08, 0.4, 0.02])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm, cmap), cax=cax, orientation="horizontal")
    cb.set_label(f"$M_\\mathrm{{c}}$ (events within {K['r_km']:.0f} km, at least {K['nmin']})", fontsize=6)
    cb.ax.tick_params(labelsize=6)
    save(fig, out / "mc_maps.png")


def run(out, d, U, te, T, mcs, Fs, x, fl, nodes, ck, dat):
    rc()
    A = Fs["taper"][0]
    fig_classes(out, d, U, T, A, dat)
    fig_segments(out, d, U, T, A, dat)
    if MASTER:
        fig_segments(out, d, U, T, A, dat, MASTER, "fmd_interface_master.png")
    fig_check(out, U, x)
    fig_floor(out, U, x, fl)
    fig_w1(out, U, x)
    fig_mc(out, U, te, T, mcs)
    fig_historical(out, d, U, te)
    if len(nodes):
        fig_maps(out, nodes)
