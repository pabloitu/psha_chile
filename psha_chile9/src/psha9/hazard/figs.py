"""Tornado check figures of a HAZ run, from the psha_chile8 code as it is (hazard/FIGURE_STYLE_tornado.md; paths and
names only): the reduced tornado per site (tornado_prelim.py: vertical bars, the levels with the largest change of the
total PGA 475 yr from the left), the full tornado per site (tornado_full.py: every level, grouped by tectonic
setting) and the matrix of sites by levels (tornado_matrix.py). Thick bar: all tectonic settings; pale bar: within
tectonic setting; dots: branches, the base at 0; hollow diamond: the average of the level (a GMM level: the set). A
level "<level>, under <value>" holds the rows of <level> measured against another base than the reference (tables.py).
In bold, the model: the names of the levels of the logic tree now (the families' tree.json, and the model's GMM set);
on those levels the options that are branches (a row whose source files are those of tree paths, every model of the GMM
set, the base at 0); on the other source levels the option the model fixes (the base at 0, when the level is measured
against the reference or a branch of the tree; not the single-fault rows, measured against the single-fault system).
Bold is drawn with a stroke in the text colour, since matplotlib finds no bold weight of the Ubuntu font here.
Also the figures of the verdict questions: the interface (a, b) percentiles of the three uncertainty methods
(figs/ab_uncertainty.png) and the rows of single levels per site (figs/<LEVELS key>.png). Reads tables/tornado.csv;
writes figs/tornado/, figs/tornado_full/, figs/tornado_matrix.png and those.

Usage: python -m psha9.hazard.figs
"""
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from ..common.plots import CLASS_COLOR, apply, darkgrid
from ..gmm import sets as G
from . import jobs as J
from . import verdicts as V

IMT = "PGA"
MIN, LIM, TOP, NCOL, KEEP = 5.0, 100.0, 18, 18, 1.0
FLIM, ROW_IN = 40.0, 0.52
FS = {"city": 22, "group": 16, "axis": 13, "label": 9.5, "tick": 13, "legend": 13}
VMAX, CELL = 30.0, 0.42
PRE = {"interface": "IF", "inslab": "IS", "crustal": "CR"}
NAME = {"interface": "interface", "inslab": "in-slab", "crustal": "crustal"}
COL = {"interface": CLASS_COLOR["interface"], "inslab": CLASS_COLOR["intraslab_intermediate"],
       "crustal": CLASS_COLOR["forearc"]}
# the base of each source level, written at 0
REF = {("interface", "geometry"): "full margin", ("interface", "rate model"): "seismic",
       ("interface", "coupling χ"): "0.8", ("interface", "(a, b)"): "ML", ("interface", "rate convention"): "full",
       ("interface", "b per segment"): "own b", ("interface", "(a, b) uncertainty"): "whole sequences",
       ("interface", "MFD shape"): "tapered", ("interface", "Mmax pad"): "+0.2", ("interface", "source bottom"): "50 km",
       ("interface", "aspect ratio"): "1", ("interface", "catalogue"): "reference",
       ("interface", "rupture scaling"): "Allen–Hayes",
       ("interface", "completeness"): "reference",
       ("interface", "rule H upper end"): "cap + 0.5 σ", ("interface", "budget area"): "whole surface",
       ("inslab", "(a, b) percentile"): "ML", ("inslab", "rate convention"): "full",
       ("inslab", "uncertainty of the fits"): "whole sequences", ("inslab", "spatial pattern"): "NN",
       ("inslab", "MFD shape"): "tapered", ("inslab", "Mmax pad"): "+0.2", ("inslab", "hypocentres"): "three layers",
       ("inslab", "lower zone limit"): "slab depth model", ("inslab", "rupture scaling"): "Strasser",
       ("inslab", "catalogue"): "reference", ("inslab", "depth of the in-slab sources"): "all depths",
       ("inslab", "rupture aspect ratio"): "1",
       ("crustal", "catalogue"): "reference", ("crustal", "background rates"): "full",
       ("crustal", "spatial pattern"): "NN", ("crustal", "background MFD"): "tapered",
       ("crustal", "class Mmax pad"): "+0.2", ("crustal", "fault linkage"): "multi-fault",
       ("crustal", "aseismic coefficient psi"): "0.8", ("crustal", "scaling law of the linked ruptures"): "Le2010",
       ("crustal", "moment partition of the linked ruptures"): "SHERIFS",
       ("crustal", "inversion without the implied coupling, psi"): "tied to the catalogue",
       ("crustal", "multi-fault thickness (km)"): "15 km", ("crustal", "max. jump distance (km)"): "15 km",
       ("crustal", "Coulomb filter"): "on", ("crustal", "single-fault Mmax pad"): "+0",
       ("crustal", "fault database, single-fault"): "GEM", ("crustal", "with faults"): "yes",
       ("crustal", "hypocentre depth"): "one depth",
       ("crustal", "inversion at the slip rates, catalogue rows up to Mw"): "tied to the catalogue",
       ("crustal", "target shape of the Magallanes–Fagnano (SHERIFS)"): "truncated GR"}
SHORT = {"seg": "seven segments", "geo08": "moment-constrained", "ab_p05": "5th", "ab_p95": "95th", "decl_nn": "NN",
         "decl_gk": "GK74", "decl_gruenthal": "Grünthal", "decl_uhrhammer": "Uhrhammer", "b_shared": "shared b",
         "b_margin": "whole-margin b", "nb_p05": "NB 5th", "nb_p95": "NB 95th", "poisson_p05": "Poisson 5th",
         "poisson_p95": "Poisson 95th", "cut": "truncated", "pad00": "+0", "pad04": "+0.4", "z60": "60 km",
         "z60_geo08": "60 km, moment-constrained", "nll": "NonLinLoc", "h_upper_2s": "cap + 2 σ",
         "budget_10km": "from 10 km", "msr_strasser": "Strasser", "msr_thingbaijam": "Thingbaijam",
         "msr_allenhayes": "Allen–Hayes", "ab_set": "(a, b) set", "rates_declustered": "NN", "rates_gk": "GK74",
         "rates_gk_gruenthal": "Grünthal", "rates_gk_uhrhammer": "Uhrhammer", "unc_nb": "NB", "unc_poisson": "Poisson",
         "pattern_gk": "GK74", "pattern_gk_gruenthal": "Grünthal", "pattern_gk_uhrhammer": "Uhrhammer",
         "shape_trunc": "truncated", "pad_00": "+0", "pad_04": "+0.4", "layers_one": "one layer",
         "msr_AllenHayesIntraslab": "Allen–Hayes", "cat_nll": "NonLinLoc", "fit_cut": "truncated",
         "mmax_pad00": "+0", "mmax_pad04": "+0.4", "segmented": "single-fault", "psi060": "0.6", "psi100": "1.0",
         "scaling_WC1994": "WC1994", "scaling_HB08": "HB08", "method_u3": "U3",
         "fault_pad02": "+0.2", "fault_pad04": "+0.4", "db_B": "CSN", "no_faults": "no",
         "master_own": "six master units", "band20": "± 20 km band", "cat_band20": "± 20 km band",
         "band125": "± 12.5 km band", "cat_band125": "± 12.5 km band",
         "mags": "Mw before D-CAT-26", "crop_from50": "from 50 km", "hg": "Hakimhashemi–Grünthal",
         "depth3": "three depths", "aspect_own": "length / width of the scaling", "kuehn": "Kuehn 2020 alone"}
# labels by level, for rows whose id changes with the run (the multi-fault rows carry the rupture set's key)
KM = lambda v: f"{float(v):g} km"
FMT = {("crustal", "multi-fault thickness (km)"): KM, ("crustal", "max. jump distance (km)"): KM,
       ("crustal", "Coulomb filter"): lambda v: "on" if str(v) == "True" else "off",
       ("crustal", "inversion at the slip rates, catalogue rows up to Mw"): lambda v: f"Mw {float(v):g}"}
GSIM = {"AbrahamsonGulerce2020": "AG20", "ParkerEtAl2020": "Parker", "KuehnEtAl2020": "Kuehn",
        "MontalvaEtAl2017": "Montalva17", "ZhaoEtAl2016": "Zhao16", "YoungsEtAl1997": "Youngs97",
        "IdiniEtAl2017": "Idini17", "AbrahamsonEtAl2015": "BCHydro", "AbrahamsonEtAl2014": "ASK14",
        "BooreEtAl2014": "BSSA14", "CampbellBozorgnia2014": "CB14", "ChiouYoungs2014": "CY14",
        "ArtetaEtAl2023_Vs30": "Arteta23", "ContrerasBoroschek2015": "CB15"}


# display names of the levels whose name in the tables carries a code name
AX = {"rule H upper end": "characteristic Mw upper end"}


def name(a):
    k, _, u = a.partition(", under ")
    return AX.get(k, k) + (f", {u.split(' (')[0]}" if u else "")


def short(g):
    c = g.split("]")[0].strip("[")
    return next((GSIM[k] for k in sorted(GSIM, key=len, reverse=True) if c.startswith(k)), c)


def table():
    """The tornado at PGA 475 yr, one line per branch, level average and GMM set, with display labels."""
    d = pd.read_csv(J.run_dir() / "tables" / "tornado.csv")
    d = d[(d.imt == IMT) & (d.poe == J.CFG["poes"][0])].copy()
    d["label"] = [short(v) if k == "model" else SHORT.get(r) or FMT.get((f, a.split(", under ")[0]), str)(v)
                  if k == "row" else SHORT.get(r, v) for f, a, k, r, v in zip(d.family, d.level, d.kind, d.row, d.value)]
    return d.rename(columns={"level": "axis", "total_pct": "combined_pct"})


def tree():
    """(family, level) of every branch set of the tree now, with more than one option, and the model's GMM set."""
    m = f"GMM-{G.CFG['model'].upper()}"
    return {(f, a) for f in COL for a in [*V.tree(f), m]}


def fixed(d, br):
    """(family, level) outside the tree whose base at 0 is on the model: measured against the reference or a branch of
    a tree level."""
    on = {(f, r) for f, a, r in zip(d.family, d.axis, d.row) if (f, a) in br}
    q = d[(d.kind == "row") & ~pd.Series(list(zip(d.family, d.axis)), index=d.index).isin(br)]
    return {k for k, x in q.groupby(["family", "axis"]).against
            if all(a.endswith(("_ref", "_reference")) or (k[0], a.split("_", 2)[2]) in on for a in x.unique())}


def picked(d, br):
    """Per tornado line, whether it is an option of the model: in a tree level, a row whose every source path has the
    files of a path of the tree; in the model's GMM level, every model."""
    m, ok = f"GMM-{G.CFG['model'].upper()}", {}
    fs = lambda ps: [frozenset(x.name for x in f) for _, f, _ in ps]
    for f in COL:
        t = set(fs(J.paths(f)))
        for r in d[(d.family == f) & (d.kind == "row") & d.axis.map(lambda a: (f, a) in br)].row.unique():
            try:
                ok[(f, r)] = all(x in t for x in fs(J.paths(f, r)))
            except KeyError:
                ok[(f, r)] = False
    return [(k == "model" and a == m) or ok.get((f, r), False) for f, a, k, r in zip(d.family, d.axis, d.kind, d.row)]


def bold(t, w=0.9):
    t.set_path_effects([pe.withStroke(linewidth=w, foreground=t.get_color())])


def mark(fig, hnd, fs):
    hnd = hnd + [Line2D([], [], ls="", label="bold: tree level or model option")]
    lg = fig.legend(handles=hnd, loc="outside lower center", ncol=len(hnd), frameon=False, fontsize=fs)
    bold(lg.get_texts()[-1])


def bars(g):
    out = []
    for (f, a), q in g.groupby(["family", "axis"], sort=False):
        r = q[q.kind != "set"]
        out.append({"family": f, "axis": a, "lo": min(r.combined_pct.min(), 0), "hi": max(r.combined_pct.max(), 0),
                    "flo": min(r.family_pct.min(), 0), "fhi": max(r.family_pct.max(), 0),
                    "amax": np.nanmax(np.abs(q.combined_pct)), "rmax": np.nanmax(np.abs(r.combined_pct))})
    return pd.DataFrame(out)


def reduced(g, city, out, br=(), fx=()):
    b = bars(g)
    b = b[b.amax >= KEEP].sort_values("amax")
    lim = min(LIM, np.nanmax(np.abs(b[["lo", "hi", "flo", "fhi"]].to_numpy())) * 1.1 + 3)
    clip = lambda v: float(np.clip(v, -LIM, LIM)) if np.isfinite(v) else 0.0
    hnd = [Line2D([], [], color=COL[f], lw=8, label=NAME[f]) for f in COL] + [
        Line2D([], [], color="0.4", lw=10, label="all tectonic settings"),
        Line2D([], [], color="0.4", lw=3, alpha=0.35, label="within tectonic setting"),
        Line2D([], [], marker="o", color="k", ls="", ms=5, label="branches"),
        Line2D([], [], marker="D", mfc="none", mec="0.1", mew=1.0, ls="", ms=7, label="average")]
    b2 = b.iloc[::-1].reset_index(drop=True).head(NCOL)
    m2 = len(b2)
    fig, ax = plt.subplots(figsize=(1.15 * m2 + 2.5, 9.5), layout="constrained")
    for i, (_, r) in enumerate(b2.iterrows()):
        c = COL[r.family]
        ax.plot([i, i], [clip(r.flo), clip(r.fhi)], color=c, lw=3, alpha=0.35, solid_capstyle="butt")
        ax.plot([i, i], [clip(r.lo), clip(r.hi)], color=c, lw=10, solid_capstyle="butt")
        q = g[(g.family == r.family) & (g.axis == r.axis)]
        m, st = q[q.kind != "set"], q[q.kind == "set"]
        ax.plot([i] * len(m), [clip(v) for v in m.combined_pct], "o", ms=5, color="k", zorder=5)
        ax.plot([i] * len(st), [clip(v) for v in st.combined_pct], "D", ms=8, mfc="none", mec="0.1", mew=1.0,
                zorder=6)
        ref = REF.get((r.family, r.axis.split(", under ")[0]))
        if ref:
            ax.plot(i, 0, "o", ms=5, color="k", zorder=5)
        if len(m) and i < TOP:
            sel = (r.family, r.axis) in fx or (r.family, r.axis) in br
            pts = [(clip(v), l, k) for v, l, k in zip(m.combined_pct, m.label, m.pick)] + ([(0.0, ref, sel)] if ref else [])
            pts.sort(key=lambda x: x[0])
            gap, p = 2 * lim / 36, []
            for y, *_ in pts:
                p.append(y if not p else max(y, p[-1] + gap))
            for (y, l, k), py in zip(pts, p):
                t = ax.annotate(l, (i, y), xytext=(i + 0.22, py), textcoords="data", ha="left", va="center",
                                fontsize=11, color="0.15",
                                arrowprops=dict(arrowstyle="-", color="0.45", lw=0.6, shrinkA=0, shrinkB=2))
                if k:
                    bold(t, 0.7)
    ax.axhline(0, color="k", lw=0.8)
    ax.axhspan(-MIN, MIN, color="0.5", alpha=0.15, lw=0)
    ax.set_ylim(-lim, lim)
    ax.set_xlim(-0.6, m2 - 0.2)
    ax.set_xticks(range(m2))
    ax.set_xticklabels([f"{PRE[f]} · {name(a)}" for f, a in zip(b2.family, b2.axis)], rotation=50, ha="right",
                       fontsize=16)
    [bold(t) for t, k in zip(ax.get_xticklabels(), zip(b2.family, b2.axis)) if k in br]
    ax.set_ylabel("change of PGA 475 yr (%)", fontsize=18)
    darkgrid(ax)
    ax.text(0.005, 0.99, city, transform=ax.transAxes, ha="left", va="top", fontsize=22)
    mark(fig, hnd, 14)
    fig.savefig(out / f"{city.replace(' ', '_')}.png", dpi=170, facecolor="white")
    plt.close(fig)


def spread(ax, xs, labs, y, lo, hi, bb=None):
    """Branch labels above the bar at y, spread along x so they do not overlap, with leader lines; bb: labels in bold."""
    o = np.argsort(xs)
    bb = bb or [False] * len(labs)
    xs, labs, bb = np.asarray(xs)[o], [labs[i] for i in o], [bb[i] for i in o]
    ch, p = (hi - lo) / 175, []
    for i, l in enumerate(labs):
        p.append(xs[i] if not p else max(xs[i], p[-1] + ch * (len(labs[i - 1]) + len(l)) / 2 + ch * 2))
    over = p[-1] + ch * len(labs[-1]) / 2 - hi
    if over > 0:
        p = [v - over for v in p]
    for x, px, l, k in zip(xs, p, labs, bb):
        t = ax.annotate(l, (x, y), xytext=(px, y - 0.36), textcoords="data", ha="center", va="bottom",
                        fontsize=FS["label"], color="0.15",
                        arrowprops=dict(arrowstyle="-", color="0.5", lw=0.6, shrinkA=0, shrinkB=2))
        if k:
            bold(t, 0.6)


def full(g, city, out, br=(), fx=()):
    b = bars(g).assign(amax=lambda x: x.rmax)
    b["o"] = b.family.map({f: i for i, f in enumerate(COL)})
    b = b.sort_values(["o", "amax"], ascending=[True, False]).reset_index(drop=True)
    cl = lambda v: float(np.clip(v, -FLIM, FLIM)) if np.isfinite(v) else 0.0
    lo = max(-FLIM, min(b.lo.min(), b.flo.min())) - 4
    hi = min(FLIM, max(b.hi.max(), b.fhi.max())) + 4
    y, ys, heads = 0.0, [], []
    for f in COL:
        if (b.family == f).any():
            heads.append((f, y))
            y += 1.0
            for _ in range((b.family == f).sum()):
                ys.append(y)
                y += 1.0
            y += 0.4
    fig, ax = plt.subplots(figsize=(13, ROW_IN * y + 1.6), layout="constrained")
    for (i, r), yy in zip(b.iterrows(), ys):
        c = COL[r.family]
        ax.plot([cl(r.flo), cl(r.fhi)], [yy, yy], color=c, lw=3.5, alpha=0.35, solid_capstyle="butt")
        ax.plot([cl(r.lo), cl(r.hi)], [yy, yy], color=c, lw=11, solid_capstyle="butt")
        for v, sz in ((r.lo, 11), (r.hi, 11), (r.flo, 7), (r.fhi, 7)):
            if abs(v) > FLIM:
                e = np.sign(v) * FLIM
                ax.plot(e, yy, ">" if v > 0 else "<", ms=sz, color=c, alpha=1 if sz == 11 else 0.5, zorder=4)
                ax.text(e - np.sign(v) * 0.8, yy + 0.32, f"{v:+.0f} %" + ("" if sz == 11 else " within"),
                        ha="right" if v > 0 else "left", va="top", fontsize=FS["label"], color="0.15")
        q = g[(g.family == r.family) & (g.axis == r.axis)]
        m, st = q[q.kind != "set"], q[q.kind == "set"]
        ax.plot([cl(v) for v in m.combined_pct], [yy] * len(m), "o", ms=5, color="k", zorder=5)
        ax.plot([cl(v) for v in st.combined_pct], [yy] * len(st), "D", ms=8, mfc="none", mec="0.1", mew=1.0,
                zorder=6)
        ref = REF.get((r.family, r.axis.split(", under ")[0]))
        pts = [(cl(v), l) for v, l in zip(m.combined_pct, m.label)]
        if ref:
            ax.plot(0, yy, "o", ms=5, color="k", zorder=5)
            pts.append((0.0, ref))
        if pts:
            sel = (r.family, r.axis) in fx or (r.family, r.axis) in br
            spread(ax, [p[0] for p in pts], [p[1] for p in pts], yy, lo, hi, list(m.pick) + [sel] * bool(ref))
    for f, yy in heads:
        ax.text(lo + 0.008 * (hi - lo), yy + 0.1, "■", ha="left", va="center", fontsize=FS["group"] + 4,
                color=COL[f])
        ax.text(lo + 0.04 * (hi - lo), yy + 0.1, NAME[f], ha="left", va="center", fontsize=FS["group"],
                color="0.1", fontweight="bold")
    ax.axvline(0, color="k", lw=0.8)
    ax.axvspan(-MIN, MIN, color="0.5", alpha=0.15, lw=0)
    ax.set_xlim(lo, hi)
    ax.set_ylim(y - 0.2, -1.4)
    ax.set_yticks(ys)
    ax.set_yticklabels(b.axis.map(name), fontsize=FS["axis"])
    [bold(t) for t, k in zip(ax.get_yticklabels(), zip(b.family, b.axis)) if k in br]
    ax.tick_params(axis="x", labelsize=FS["tick"])
    ax.set_xlabel("change of PGA 475 yr (%)", fontsize=FS["axis"] + 2)
    darkgrid(ax)
    ax.grid(axis="y", visible=False)
    ax.text(0.99, 0.995, city, transform=ax.transAxes, ha="right", va="top", fontsize=FS["city"])
    hnd = [Line2D([], [], color="0.4", lw=10, label="all tectonic settings"),
           Line2D([], [], color="0.4", lw=3, alpha=0.35, label="within tectonic setting"),
           Line2D([], [], marker="o", color="k", ls="", ms=5, label="branches"),
           Line2D([], [], marker="D", mfc="none", mec="0.1", mew=1.0, ls="", ms=7, label="average")]
    mark(fig, hnd, FS["legend"])
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{city.replace(' ', '_')}.{ext}", dpi=150, facecolor="white")
    plt.close(fig)


def matrix(d, sites, out, br=()):
    g = d[d.kind != "set"]
    t = g.groupby(["site", "family", "axis"], sort=False).combined_pct.apply(lambda x: np.nanmax(np.abs(x)))
    t = t.reset_index()
    t.to_csv(out / "tornado_matrix.csv", index=False, float_format="%.1f")
    o = t.groupby(["family", "axis"], sort=False).combined_pct.mean().reset_index()
    o["k"] = o.family.map({f: i for i, f in enumerate(COL)})
    o = o.sort_values(["k", "combined_pct"], ascending=[True, False])
    cols = list(zip(o.family, o.axis))
    nc, nr = len(cols), len(sites)
    fig, ax = plt.subplots(figsize=(CELL * nc + 3.2, CELL * nr + 3.0), layout="constrained")
    v = t.pivot_table(index="site", columns=["family", "axis"], values="combined_pct").reindex(index=sites,
                                                                                               columns=cols).to_numpy()
    im = ax.imshow(np.clip(v, 0, VMAX), cmap="Reds", vmin=0, vmax=VMAX, aspect="auto")
    for i in range(nr):
        for j in range(nc):
            if np.isfinite(v[i, j]):
                ax.text(j, i, f"{v[i, j]:.0f}", ha="center", va="center", fontsize=8,
                        color="white" if v[i, j] > 0.6 * VMAX else "0.15")
    b = 0
    for f in COL:
        n = sum(x[0] == f for x in cols)
        if not n:
            continue
        ax.axvline(b - 0.5, color="k", lw=1.6)
        ax.add_patch(plt.Rectangle((b - 0.5, -1.25), n, 0.6, color=COL[f], clip_on=False))
        ax.text(b - 0.5 + n / 2, -0.95, NAME[f], ha="center", va="center", fontsize=13, color="white",
                fontweight="bold")
        b += n
    ax.set_xticks(range(nc))
    ax.set_xticklabels([name(a) for _, a in cols], rotation=60, ha="right", fontsize=11)
    [bold(t, 0.7) for t, k in zip(ax.get_xticklabels(), cols) if k in br]
    ax.set_yticks(range(nr))
    ax.set_yticklabels(sites, fontsize=12)
    ax.set_ylim(nr - 0.5, -1.3)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.colorbar(im, ax=[ax], shrink=0.8, label=f"largest |change| of PGA 475 yr (%), scale capped at {VMAX:g}")
    for ext in ("png", "pdf"):
        fig.savefig(out / f"tornado_matrix.{ext}", dpi=150, facecolor="white")
    plt.close(fig)


def ab(d, sites, out):
    """Interface (a, b): the 5th and 95th percentile of each uncertainty method (whole sequences, the tree's;
    negative binomial; Poisson), change of the total PGA 475 yr against ML, per site (Pablo, 30 Nov: for the
    supplement)."""
    p = d[d.family == "interface"].pivot_table(index="site", columns="row", values="combined_pct").loc[sites]
    m = {"whole sequences (tree)": ("ab", "o", True), "negative binomial": ("nb", "D", False),
         "Poisson": ("poisson", "s", False)}
    fig, ax = plt.subplots(figsize=(10, 4.2), layout="constrained")
    x, c = np.arange(len(sites)), COL["interface"]
    for i, (lab, (k, mk, fill)) in enumerate(m.items()):
        for q in ("p05", "p95"):
            ax.plot(x + (i - 1) * 0.22, p[f"{k}_{q}"], mk, ms=6, mec=c, mfc=c if fill else "none", mew=1.2, ls="",
                    label=lab if q == "p05" else None)
    ax.axhline(0, color="k", lw=0.8)
    ax.axhspan(-MIN, MIN, color="0.5", alpha=0.15, lw=0)
    ax.set_xticks(x)
    ax.set_xticklabels(sites, rotation=50, ha="right")
    ax.set_ylabel("change of PGA 475 yr, all settings (%)")
    ax.text(0.005, 0.98, "interface (a, b): 5th and 95th percentile of each method, against ML",
            transform=ax.transAxes, ha="left", va="top")
    darkgrid(ax)
    fig.legend(loc="outside lower center", ncol=3, frameon=False)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"ab_uncertainty.{ext}", dpi=170, facecolor="white")
    plt.close(fig)


PAT = {"pattern_gk": ("GK74", "o"), "pattern_gk_gruenthal": ("Grünthal", "D"), "pattern_gk_uhrhammer": ("Uhrhammer", "s")}
# the verdict questions (Pablo, 30 Nov and 1 Dec): one figure per question, panels (family, title, rows)
LEVELS = {"rate_model": [("interface", "interface rate model and coupling",
                          {"geo08": ("moment-constrained χ 0.8, against seismic", "o"),
                           "geo07": ("χ 0.7, against χ 0.8", "v"), "geo09": ("χ 0.9, against χ 0.8", "^")})],
          "pattern": [(f, f"{NAME[f]} pattern against NN", PAT) for f in ("inslab", "crustal")],
          "rate_convention": [("interface", "interface declustered rates against full",
                               {"decl_nn": ("NN", "o"), "decl_gk": ("GK74", "D"), "decl_gruenthal": ("Grünthal", "s"),
                                "decl_uhrhammer": ("Uhrhammer", "^")}),
                              ("inslab", "in-slab declustered rates against full",
                               {"rates_declustered": ("NN", "o"), "rates_gk": ("GK74", "D"),
                                "rates_gk_gruenthal": ("Grünthal", "s"), "rates_gk_uhrhammer": ("Uhrhammer", "^")})],
          "background_rates": [("crustal", "crustal background rates",
                                {"rates_declustered": ("declustered fits, against full", "o")})],
          "crustal_faults": [("crustal", "crustal faults", {"no_faults": ("no faults, against with faults", "o")}),
                             ("crustal", "crustal fault linkage",
                              {"segmented": ("single-fault, against multi-fault", "o")}),
                             ("crustal", "single-fault system, against single-fault GEM +0",
                              {"db_B": ("database CSN", "D"),
                               "fault_pad02": ("Mmax pad +0.2", "^"), "fault_pad04": ("Mmax pad +0.4", "v")})]}


def level(d, sites, out, name):
    """Rows of one verdict question per site: change of PGA 475 yr, all settings (dark) and within the family
    (pale)."""
    ps = LEVELS[name]
    fig, axs = plt.subplots(len(ps), 1, figsize=(10, 1 + 3.2 * len(ps)), sharex=True, layout="constrained",
                            squeeze=False)
    x = np.arange(len(sites))
    for ax, (f, title, r) in zip(axs[:, 0], ps):
        q, c = d[d.family == f], COL[f]
        for i, (k, (lab, m)) in enumerate(r.items()):
            g = q[q.row == k].set_index("site").reindex(sites)
            dx = (i - (len(r) - 1) / 2) * 0.22
            ax.plot(x + dx, g.family_pct, m, ms=5, color=c, alpha=0.35, ls="")
            ax.plot(x + dx, g.combined_pct, m, ms=7, color=c, ls="", label=lab)
        ax.axhline(0, color="k", lw=0.8)
        ax.axhspan(-MIN, MIN, color="0.5", alpha=0.15, lw=0)
        ax.set_ylabel("change of PGA 475 yr (%)")
        ax.text(0.005, 0.97, f"{title}: all settings (dark), within {NAME[f]} (pale)", transform=ax.transAxes,
                ha="left", va="top")
        darkgrid(ax)
        if len(ps) > 1:
            ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    axs[-1, 0].set_xticks(x)
    axs[-1, 0].set_xticklabels(sites, rotation=50, ha="right")
    if len(ps) == 1:
        fig.legend(loc="outside lower center", ncol=3, frameon=False)
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{name}.{ext}", dpi=170, facecolor="white")
    plt.close(fig)


def main():
    d = table()
    sites = list(dict.fromkeys(d.site))
    fd = J.run_dir() / "figs"
    for k in ("tornado", "tornado_full"):
        (fd / k).mkdir(parents=True, exist_ok=True)
    br = tree()
    fx = fixed(d, br)
    d["pick"] = picked(d, br)
    apply(size=16)
    for c in sites:
        reduced(d[d.site == c], c, fd / "tornado", br, fx)
    apply(size=13)
    for c in sites:
        full(d[d.site == c], c, fd / "tornado_full", br, fx)
    matrix(d, sites, fd, br)
    apply(size=9)
    ab(d, sites, fd)
    for k in LEVELS:
        level(d, sites, fd, k)
    print(f"wrote {fd}")


if __name__ == "__main__":
    main()
