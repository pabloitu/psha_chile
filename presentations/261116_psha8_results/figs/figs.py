"""Figures of the part-1 deck (catalogue, statistics, Cabello and Candia), from the frozen catalogue of 16 Nov, the
fits of 16 Nov and the P1 comparison. Run from PyCharm or `python figs.py`; writes ../figures/*.png."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from scipy import stats

HERE = Path(__file__).resolve().parent
P8 = HERE.parents[2] / "psha_chile8"
OUT = HERE.parent / "figures"
PITU = HERE.parents[3] / "pituPLOTS" / "src"
sys.path[:0] = [str(P8), str(P8 / "fits"), str(P8 / "catalog"), str(PITU)]
import palette as P  # noqa: E402
import gr as G  # noqa: E402
import run as R  # noqa: E402

# settings
FITS = P8 / "fits/tables/fits_2026-11-16f.csv"
BASEMAP = HERE.parents[2] / "data/basemaps/basemap_chile_gray/basemap_gray.tif"
EV = "#2166ac"
MC = "#c0262d"
SHADE = "#f2c14e"
DECL = P8 / "fits/tables/fits_declustered_2026-11-16b.csv"
P1 = P8 / "explore/P1/tables"
MWT = P8 / "catalog/merged/mw_tests_2026-11-16a.csv"
PAIRED = P8 / "explore/B9/tables/magerr_paired.csv"
NBOOT = 200
DPI = 200
CAT = {"this study": "0.12", "Cabello et al. (2025)": "#e0641e", "Candia and Macedo (2026)": "#2e8b57"}
SHORT = {"this study": "this study", "Cabello et al. (2025)": "Cabello et al. (2025)", "Candia and Macedo (2026)": "Candia and Macedo (2026)"}
DECL_C = {"gk_family": ("Gardner–Knopoff", "#c9a227"), "nn_family": ("nearest neighbour", "#6a3d9a")}
CLASSES = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "patagonia"]
UNIT_NAME = {"interface": "interface", "seg3": "interface, 32–26° S", "inslab": "in-slab", "intraslab_intermediate": "in-slab, intermediate",
             "crustal": "crustal", "seg1": "interface, 45.6–37° S", "seg2": "interface, 37–32° S", "seg4": "interface, 26–17.6° S",
             "intraslab_shallow": "in-slab, shallow", "jujuy_nest": "Jujuy nest", "forearc": "crustal, forearc",
             "arc": "crustal, arc", "backarc": "crustal, backarc", "patagonia": "crustal, Patagonia"}


def style():
    import pituplots as pp
    pp.use_theme("slides")
    matplotlib.rcParams.update({"axes.titlesize": 12})


def dg(ax):
    from pituplots.style.axes import darkgrid
    for a in np.ravel(ax):
        darkgrid(a)


def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=DPI, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)


def label(ax, s, color="0.15", loc=(0.03, 0.96)):
    ax.text(*loc, s, transform=ax.transAxes, va="top", ha="left", color=color, fontsize=11)


# catalogue rules
RULES = [("Mw", [("before 1904", [("Ruiz and\nMadariaga 2018", "lit"), ("Cabello\net al. 2025", "hist")]),
                 ("1904–1975", [("Ruiz and\nMadariaga 2018", "lit"), ("Centennial Mw", "best"), ("ISC-GEM\ndirect Mw", "best"),
                                ("Centennial Ms,\nmB converted", "glob"), ("ISC-GEM\nproxy Mw", "glob")]),
                 ("1976–", [("GCMT\n(Mw ≥ 5.4)", "best"), ("W-phase,\nregional Mw", "best"), ("GCMT < 5.4,\nlowered", "best"),
                                 ("Ruiz and\nMadariaga 2018", "lit"), ("Ms, ML, mb\nconverted", "glob")])]),
         ("epicentre", [("before 1904", [("Cabello\net al. 2025", "hist")]),
                        ("1904–1963", [("Centennial,\nrelocated", "best"), ("ISC-GEM", "glob"), ("ISC", "glob")]),
                        ("1964–, outside\nthe network", [("GCCEL", "best"), ("ISC-EHB L1/L2", "best"), ("ISC", "glob"), ("ComCat", "glob")]),
                        ("1982–, inside\nthe network", [("Potin et al.\n2024, CSN", "local"), ("GCCEL", "best"), ("ISC-EHB L1/L2", "best"),
                                                            ("ISC", "glob")])]),
         ("depth", [("before 1904", [("not measured", "hist")]),
                    ("1904–1963", [("Centennial\nfree depth", "best"), ("ISC-GEM\nquality A, B", "best")]),
                    ("1964–, outside the\nnetwork, offshore", [("GCCEL", "best"), ("ISC-EHB L1/L2", "best"), ("ISC", "glob"),
                                                                       ("ComCat", "glob")]),
                    ("1982–, inside\nthe network", [("Potin et al.\n2024, CSN", "local"), ("GCCEL", "best"), ("ISC-EHB L1/L2", "best"),
                                                        ("ISC", "glob")])])]
KIND = {"lit": ("#e3defa", "#6250d6", "review paper"), "best": ("#cfeee2", "#1baf7a", "measured moment or calibrated"),
        "local": ("#fbdccf", "#eb6834", "local network"), "glob": ("#cde2fb", "#2a78d6", "global catalogue or converted"),
        "hist": ("#e6e5df", "#8a897f", "historical")}


def fig_rules():
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.4), gridspec_kw=dict(wspace=0.05, width_ratios=[3, 4, 4]))
    bh, gap = 0.78, 0.2
    for ax, (prop, cols) in zip(axs, RULES):
        n = len(cols)
        ax.set_xlim(0, n)
        ax.set_ylim(-5 * (bh + gap) - 0.2, 1.9)
        ax.axis("off")
        ax.text(0.02, 1.85, prop, fontsize=14, color="0.15", va="top")
        for i, (per, boxes) in enumerate(cols):
            ax.text(i + 0.5, 0.95, per, fontsize=8.8, color="0.4", ha="center", va="center", linespacing=1.1)
            for k, (lab, kind) in enumerate(boxes):
                fc, ec, _ = KIND[kind]
                y = 0.35 - (k + 1) * (bh + gap)
                ax.add_patch(FancyBboxPatch((i + 0.04, y), 0.92, bh, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=1.0))
                ax.text(i + 0.5, y + bh / 2, lab, fontsize=8.0, ha="center", va="center", color="0.15", linespacing=1.05)
    h = [FancyBboxPatch((0, 0), 1, 1, fc=v[0], ec=v[1]) for v in KIND.values()]
    fig.legend(h, [v[2] for v in KIND.values()], loc="lower center", ncol=5, fontsize=10, bbox_to_anchor=(0.5, -0.02))
    save(fig, "fig_rules")


# Mw against theirs
def fig_mw():
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(wspace=0.28))
    a = ax[0]
    a.axhspan(-0.1, 0.1, color=SHADE, alpha=0.35, lw=0)
    a.axhline(0, color="0.15", lw=1.2, label="this study")
    for k, f in (("Cabello et al. (2025)", "cabello"), ("Candia and Macedo (2026)", "candia")):
        x = pd.read_csv(P1 / f"{f}_mw_offsets_2026-11-16.csv")
        x = x[(x.events == "all") & x["mean"].notna()]
        a.plot((x.mw_lo + x.mw_hi) / 2, x["mean"], "o-", color=CAT[k], lw=2, ms=5, label=k)
    a.set_xlabel("Mw (mean of the two values)")
    a.set_ylabel("their Mw − our Mw, same events")
    a.set_ylim(-0.25, 0.4)
    a.legend(loc="upper right", fontsize=9.5)
    t = pd.read_csv(MWT)
    t = t[(t.test.astype(str) == "2") & t.quantity.str.startswith("rate M >= 5.0, 1") | (t.test.astype(str) == "2") & t.quantity.str.startswith("rate M >= 5.0, 2")]
    per = ["1976–1989", "1990–1999", "2000–2010", "2011–today"]
    a = ax[1]
    for k in CAT:
        y = [float(t[(t.catalogue == k) & t.quantity.str.endswith(p)].value.iloc[0]) for p in per]
        a.plot(range(4), y, "o-", color=CAT[k], lw=2, ms=5, label=k)
    a.set_xticks(range(4), ["1976–89", "1990–99", "2000–10", "2011–"])
    a.set_ylim(0, 110)
    a.set_ylabel("events of M ≥ 5.0 per year (declustered)")
    dg(ax)
    save(fig, "fig_mw")


# classes
def fig_classes(c):
    import cartopy.crs as ccrs
    import classify as K
    from pituplots.maps import dress_map
    c = c[c.in_domain & (c.mw >= 4.45)].copy()
    sub = np.where(c.cls == "interface", c.sub_interface, np.where(c.cls == "in-slab", c.sub_inslab,
                   np.where(c.cls == "crustal", c.sub_crustal, np.where(c.cls == "outer rise", "outer_rise",
                   np.where(c.cls == "split", "split", "unclassified")))))
    c["k"] = sub
    c = c.sort_values("mw")
    size = lambda m: np.clip(np.nan_to_num(m, nan=4.5) - 3.5, 0.5, 6) ** 2 * 4
    order = ["split", "unclassified"] + [q for q in P.CLASS_COLOR if q not in ("split", "unclassified")]
    pc = ccrs.PlateCarree()
    fig = plt.figure(figsize=(12.5, 6.8))
    ax = fig.add_axes([0.0, 0.0, 0.36, 1.0], projection=pc)
    dress_map(ax, [-79.0, -65.0, -56.5, -17.0], basemap=str(BASEMAP), coastline=False, gridlines=False)
    for k in order:
        m = (c.k == k).to_numpy()
        if m.any():
            ax.scatter(c.lon[m], c.lat[m], s=size(c.mw[m]) * 0.5, c=P.CLASS_COLOR.get(k, "0.5"), lw=0.2, edgecolor="white",
                       alpha=0.8, transform=pc, zorder=3 + (k != "split"), rasterized=True)
    gl = ax.gridlines(draw_labels=["left", "bottom"], lw=0.3, color="0.6", alpha=0.5, xlocs=[-75, -70, -65], ylocs=range(-55, -15, 10))
    gl.xlabel_style = gl.ylabel_style = dict(size=11, color="0.3")
    ax.plot([-74, -66], [-32, -32], color="0.1", lw=1.3, ls="--", transform=pc, zorder=7)
    a = fig.add_axes([0.45, 0.48, 0.53, 0.47])
    s = c[(c.lat <= -31) & (c.lat >= -33) & c.depth.notna() & (c.depth_kind != "unknown")]
    lon = np.linspace(-74, -66, 200)
    top = K.slab_at(lon, np.full(lon.size, -32.0))[0]
    a.plot(lon, top, color="0.15", lw=1.4, zorder=5)
    for k in order:
        m = (s.k == k).to_numpy()
        a.scatter(s.lon[m], s.depth[m], s=size(s.mw[m]), c=P.CLASS_COLOR.get(k, "0.5"), lw=0.3, edgecolor="white", alpha=0.8,
                  zorder=3 + (k != "split"))
    a.set_xlim(-74, -66)
    a.set_ylim(250, -5)
    a.set_xlabel("longitude (°)")
    a.set_ylabel("depth (km)")
    dg(a)
    keys = ["interface", "antarctic_interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc",
            "patagonia", "outer_rise", "split"]
    h = [plt.Line2D([], [], ls="", marker="o", ms=8, mfc=P.CLASS_COLOR[k], mec="white", mew=0.4) for k in keys]
    fig.legend(h, [P.CLASS_NAME[k] for k in keys], loc="lower left", bbox_to_anchor=(0.43, 0.0), ncol=2, fontsize=12, frameon=False)
    save(fig, "fig_classes")


# completeness
def fig_completeness(c):
    c = c[c.in_domain & (c.mw >= 4.45)].copy()
    t = c.time.str[:4].astype(float) + c.time.str[5:7].astype(float).fillna(1) / 12
    c["t"] = t
    c = c.sort_values("mw")
    fig, ax = plt.subplots(figsize=(11, 4.6))
    sz = 1.5 + 260 * ((c.mw.clip(4.5, 9.5) - 4.5) / 5) ** 3
    ax.scatter(c.t, c.mw, s=sz, c=EV, lw=0.2, edgecolor="white", alpha=0.6)
    tb = sorted(R.TABLE)
    x, y = [2027], [tb[0][0] - 0.05]
    for (m, yr), nxt in zip(tb, tb[1:]):
        x += [yr, yr]
        y += [m - 0.05, nxt[0] - 0.05]
    x += [1500]
    y += [tb[-1][0] - 0.05]
    ax.plot(x, y, color=MC, lw=2.4, drawstyle="default")
    ax.set_xlim(1500, 2027)
    ax.set_ylim(4.4, 9.8)
    ax.set_xlabel("year")
    ax.set_ylabel("Mw")
    dg(ax)
    save(fig, "fig_completeness")


# frequency-magnitude per family, three catalogues
def line(r, xx):
    f = dict(shape="taper", b=r.b, rate=r.N5, m_lo=4.95, corner=r.corner, mmax=None)
    return G.n_ge(f, xx)


def fig_fmd():
    x = pd.read_csv(P1 / "fits_2026-11-16.csv")
    o = pd.read_csv(P1 / "fmd_observed_2026-11-16.csv")
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, u in zip(ax, ("interface", "inslab", "crustal")):
        for k, col in CAT.items():
            r = x[(x.catalogue == k) & (x.unit == u)].iloc[0]
            q = o[(o.catalogue == k) & (o.unit == u)]
            xx = np.arange(5.0, r.mmax + 0.051, 0.05)
            y = line(r, xx)
            a.plot(xx[y > 1e-5], y[y > 1e-5], color=col, lw=1.8, zorder=2)
            if k == "this study":
                a.plot(q.mw, q.rate, "o", ms=4.5, color=col, zorder=3)
            else:
                a.plot(q.mw, q.rate, "o", ms=3.8, mfc="none", mec=col, mew=0.9, zorder=3)
        a.set_yscale("log")
        a.set_ylim(1e-4, 200)
        a.set_xlim(4.8, 9.9 if u == "interface" else 8.6)
        a.set_xlabel("Mw")
        label(a, UNIT_NAME[u], loc=(0.62, 0.96))
    ax[0].set_ylabel("events per year at and above Mw")
    h = [plt.Line2D([], [], color=c, lw=1.8, marker="o", ms=4.5, mfc=c if k == "this study" else "none", mec=c) for k, c in CAT.items()]
    ax[0].legend(h, list(CAT), loc="lower left", fontsize=9.5)
    dg(ax)
    save(fig, "fig_fmd")


# native magnitude to Mw: our relations, the published ones, the calibration pairs
CAB, CAN = "Cabello et al. (2025)", "Candia and Macedo (2026)"
LIN = lambda k, c: (lambda x: k * x + c)
# panel: scale of the pairs, our relations (id, line style), published relations (catalogue, label, function, valid Mw range)
CONV = [("NEIC mb", [("NEIC mb", "-")], [(CAB, "", LIN(1.04, -0.02), (4.5, 6.5)), (CAN, "", LIN(0.994, 0.179), (3.0, 6.5))]),
        ("ISC mb", [("ISC mb | shallow", "-"), ("ISC mb | deep", "--")], [(CAB, "", LIN(0.87, 0.75), (4.5, 6.5))]),
        ("GUC ML", [("GUC ML | shallow", "-"), ("GUC ML | deep", "--")],
         [(CAB, "≤ 50 km", LIN(0.80, 1.15), (4.5, 6.5)), (CAB, "> 50 km", LIN(0.94, 0.30), (4.5, 6.5)), (CAN, "", LIN(0.907, 0.417), (3.0, 6.0))]),
        ("ISC MS", [("ISC MS | shallow", "-")],
         [(CAB, "", lambda x: np.exp(-0.22 + 0.23 * x) + 2.86, (4.5, 9)), (CAN, "", lambda x: np.where(x < 6.2, 0.696 * x + 1.879, x), (3.3, 9))])]
SCALE_NAME = {"NEIC mb": "NEIC mb", "ISC mb": "ISC mb", "GUC ML": "CSN ML", "ISC MS": "ISC MS"}


def ours_rel(r, x):
    return np.where(x <= r.a, r.knot + (x - r.a) / r.b1, r.knot + (x - r.a) / r.b2)


def fig_conv():
    rel = pd.read_csv(P8 / "catalog/frozen/2026-11-16/relations_2026-11-16a.csv").set_index("relation_id")
    pr = pd.read_csv(P1 / "pairs_2026-11-16.csv")
    fig, ax = plt.subplots(1, 4, figsize=(15.5, 4.6), sharey=True, gridspec_kw=dict(wspace=0.07))
    x = np.linspace(3.4, 7.4, 200)
    for a, (sc, mine, pub) in zip(ax, CONV):
        q = pr[pr.scale == sc]
        big = q.mw >= 6
        a.scatter(q.native[~big], q.mw[~big], s=4, color="#6baed6", alpha=0.25, lw=0, rasterized=True)
        a.scatter(q.native[big], q.mw[big], s=14, color="#08519c", alpha=0.7, lw=0)
        nb = np.round(q.native / 0.2) * 0.2
        md = q.groupby(nb).mw.agg(["median", "size"])
        md = md[md["size"] >= 5]
        a.plot(md.index, md["median"], "s", ms=4.5, color="0.2", mfc="white", mew=1.0, zorder=4)
        for rid, ls in mine:
            r = rel.loc[rid]
            k = (x >= r.native_min - 0.2) & (x <= r.native_max + 0.4)
            a.plot(x[k], ours_rel(r, x[k]), color=CAT["this study"], lw=2.2, ls=ls, zorder=5)
        for cat, lab, f, (lo, hi) in pub:
            y = f(x)
            ok = (y >= lo) & (y <= hi)
            a.plot(x, np.where(ok, y, np.nan), color=CAT[cat], lw=2.0, ls="-" if lab != "> 50 km" else "--", zorder=5)
        a.plot([3.4, 7.4], [3.4, 7.4], color="0.45", lw=0.8, ls=":")
        a.set_xlim(3.5, 7.3)
        a.set_ylim(3.5, 8.5)
        a.set_xlabel(f"{SCALE_NAME[sc]}")
        label(a, f"{SCALE_NAME[sc]}, {len(q):,} events".replace(",", " "))
    ax[0].set_ylabel("measured Mw of the same events")
    h = [plt.Line2D([], [], color=CAT["this study"], lw=2.2), plt.Line2D([], [], color=CAT["this study"], lw=2.2, ls="--"),
         plt.Line2D([], [], color=CAT[CAB], lw=2), plt.Line2D([], [], color=CAT[CAN], lw=2),
         plt.Line2D([], [], ls="", marker="s", ms=4.5, color="0.2", mfc="white"), plt.Line2D([], [], ls="", marker="o", ms=4, color="#08519c")]
    fig.legend(h, ["this study, ≤ 50 km or all", "this study, > 50 km (dashed: also Cabello)", CAB, CAN, "median of the pairs per 0.2",
                   "pairs (Mw ≥ 6 darker)"], loc="lower center", ncol=6, fontsize=9.5, bbox_to_anchor=(0.5, -0.07), frameon=False)
    dg(ax)
    save(fig, "fig_conv")


# b against the fit floor and rates per period, three catalogues
def fig_bstab():
    t = pd.read_csv(MWT)
    t = t[t.test.astype(str).isin(["1", "2"])].copy()
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3), gridspec_kw=dict(wspace=0.28))
    for a, sub in zip(ax[:2], ("1976 to today, full", "2011 to today, full")):
        for k, c in CAT.items():
            x = t[(t.catalogue == k) & (t.subset == sub) & t.quantity.str.startswith("b at")]
            a.plot(x.quantity.str[5:].astype(float), x.value.astype(float), "o-", color=c, lw=1.8, ms=3.5, label=k)
        a.axvspan(4.7, 5.8, color=SHADE, alpha=0.35, lw=0, zorder=1)
        a.set_ylim(0.6, 1.8)
        a.set_xlabel("lowest magnitude of the fit")
        label(a, sub.replace(" to today, full", "–today").replace("–today", "–2026"), loc=(0.68, 0.96))
    ax[0].set_ylabel("b")
    ax[0].legend(loc="upper left", fontsize=9.5)
    per = ["1976–1989", "1990–1999", "2000–2010", "2011–today"]
    t2 = t[(t.test.astype(str) == "2") & t.quantity.str.startswith("rate M >= 5.0, ") & ~t.quantity.str.contains("departure")]
    for k, c in CAT.items():
        y = [float(t2[(t2.catalogue == k) & t2.quantity.str.endswith(p)].value.iloc[0]) for p in per]
        ax[2].plot(range(4), y, "o-", color=c, lw=1.8, ms=4)
    ax[2].set_xticks(range(4), ["1976–89", "1990–99", "2000–10", "2011–"])
    ax[2].set_ylim(0, 110)
    ax[2].set_ylabel("M ≥ 5.0 per year (declustered)")
    dg(ax)
    save(fig, "fig_bstab")


# large events: our fits at several thresholds
def fig_large_ours(d, te):
    F = {}
    for u in sorted(R.ORDER, key=lambda q: "b_from" in R.UNITS[q]):
        F[u] = R.fit(d, u, te, "taper", done=F, nboot=0)
    units = ["interface", "seg1", "seg2", "seg3", "seg4", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc",
             "backarc", "patagonia"]
    Ms = np.array([6.5, 7.0, 7.5, 8.0])
    fig, ax = plt.subplots(3, 4, figsize=(14, 8.2), sharex=True, gridspec_kw=dict(wspace=0.25, hspace=0.12))
    rows, out = [], 0
    for a, u in zip(ax.ravel(), units):
        f = F[u]
        c = P.CLASS_COLOR[R.UNITS[u]["cls"]]
        e, o, ok = np.array([G.check(f, M) for M in Ms]).T
        e, o, ok = e.astype(float), o.astype(float), ok.astype(bool)
        lo, hi = stats.poisson.ppf(0.05, e), stats.poisson.ppf(0.95, e)
        k = e >= 0.05
        a.fill_between(Ms[k], lo[k] - 0.5, hi[k] + 0.5, color="0.45", alpha=0.25, lw=0, step=None)
        a.plot(Ms[k], e[k], color="0.15", lw=1.4)
        for M, oi, ki, ei in zip(Ms, o, ok, e):
            if ei < 0.05 and oi == 0:
                continue
            a.plot(M, max(oi, 0.3), "o", ms=6.5, color=c, mfc=c if ki else "white", mew=1.6, zorder=3)
            rows.append(dict(unit=u, M=M, fitted=ei, observed=oi, inside=ki))
        a.set_yscale("log")
        a.set_ylim(0.25, 150)
        a.set_xlim(6.3, 8.2)
        label(a, UNIT_NAME[u], loc=(0.40, 0.96))
    for a in ax[:, 0]:
        a.set_ylabel("events at and above Mw")
    for a in ax[-1]:
        a.set_xlabel("Mw")
        a.set_xticks(Ms)
    dg(ax)
    x = pd.DataFrame(rows)
    x.round(2).to_csv(HERE / "large_ours.csv", index=False)
    save(fig, "fig_large_ours")
    return x


# large events since 1976 from the line on Mw 5.0-6.5, three catalogues
def fig_test3():
    x = pd.read_csv(P1 / "test3_2026-11-16.csv")
    units = ["interface", "seg3", "inslab", "intraslab_intermediate", "crustal"]
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, bn in zip(ax, ("6.5-7", ">= 7")):
        for i, u in enumerate(units):
            y0 = len(units) - 1 - i
            for j, (k, col) in enumerate(CAT.items()):
                r = x[(x.catalogue == k) & (x.unit == u) & (x.bin == bn)].iloc[0]
                y = y0 + 0.22 * (1 - j)
                a.plot([r.lo / r.predicted, r.hi / r.predicted], [y, y], color=col, lw=4, alpha=0.25, solid_capstyle="butt")
                a.plot(r.observed / r.predicted, y, "o", ms=7.5, color=col, mfc=col if r.ok else "white", mew=1.6)
        a.axvline(1, color="0.3", lw=0.9)
        a.set_xscale("log")
        a.set_xlim(0.2, 5)
        a.set_xticks([0.25, 0.5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"])
        a.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        a.set_xlabel(f"Mw {bn.replace('-', '–').replace('>= ', '≥ ')} since 1976: observed / predicted")
    ax[0].set_yticks(range(len(units))[::-1], [UNIT_NAME[u] for u in units])
    h = [plt.Line2D([], [], ls="", marker="o", ms=7.5, color=c) for c in CAT.values()]
    h += [plt.Line2D([], [], ls="", marker="o", ms=7.5, color="0.4", mfc="white", mew=1.6), plt.Line2D([], [], color="0.4", lw=4, alpha=0.25)]
    ax[1].legend(h, list(CAT) + ["outside the Poisson 5–95 %", "Poisson 5–95 %"], loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=9.5)
    dg(ax)
    save(fig, "fig_test3")


# magnitude-error weight
def fig_sigma(d, te):
    rows = []
    for u in CLASSES:
        top = R.top(d, u)
        w = R.weights(d, u)
        f0 = G.fit(d.mw.to_numpy(), d.t.to_numpy(), w, R.TABLE, te, shape="trunc", top=top)
        cor = G.kagan_corner(top - G.DM / 2, f0["b"])
        a = G.fit(d.mw.to_numpy(), d.t.to_numpy(), w, R.TABLE, te, shape="taper", top=top, corner=cor)
        b = G.fit(d.mw.to_numpy(), d.t.to_numpy(), w, R.TABLE, te, sig=d.mw_sigma.to_numpy(), shape="taper", top=top, corner=cor)
        if u == "patagonia":
            continue
        rows.append(dict(unit=u, d5=100 * (G.n_ge(b, 5.0) / G.n_ge(a, 5.0) - 1), d7=100 * (G.n_ge(b, 7.0) / G.n_ge(a, 7.0) - 1)))
    x = pd.DataFrame(rows)
    x.round(2).to_csv(HERE / "sigma_effect.csv", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw=dict(wspace=0.45, width_ratios=[1.1, 1]))
    a = ax[0]
    y = np.arange(len(x))[::-1]
    a.barh(y + 0.18, x.d5, 0.36, color=[P.CLASS_COLOR[u] for u in x.unit], label="N(≥ 5)")
    a.barh(y - 0.18, x.d7, 0.36, color=[P.CLASS_COLOR[u] for u in x.unit], alpha=0.45, label="N(≥ 7)")
    a.axvline(0, color="0.3", lw=0.8)
    a.set_yticks(y, [UNIT_NAME[u] for u in x.unit])
    a.set_xlabel("change of the fitted rate with the weight (%)")
    h = [plt.Rectangle((0, 0), 1, 1, color="0.35"), plt.Rectangle((0, 0), 1, 1, color="0.35", alpha=0.45)]
    a.legend(h, ["N(≥ 5)", "N(≥ 7)"], loc="lower left", fontsize=9.5)
    p = pd.read_csv(PAIRED)
    p = p[p.since == 2000]
    a = ax[1]
    a.fill_between(p.m, p.ratio_lo, p.ratio_hi, color="#2166ac", alpha=0.15, lw=0)
    a.plot(p.m, p.ratio, "o-", color="#2166ac", lw=1.8, ms=4, label="converted / measured, counted 1")
    a.fill_between(p.m, p.weighted_lo, p.weighted_hi, color="#e0641e", alpha=0.15, lw=0)
    a.plot(p.m, p.weighted, "s-", color="#e0641e", lw=1.8, ms=4, label="with the weight")
    a.axhline(1, color="0.3", lw=0.8)
    a.set_xlabel("Mw at and above")
    a.set_ylabel("ratio of the counts, same events")
    a.legend(loc="lower left", fontsize=9.5)
    dg(ax)
    save(fig, "fig_sigma")
    return x


# completeness in space: Mc per 1° cell, whole catalogue from Mw 3.5 (B9 rule, rerun on the frozen catalogue)
def fig_mcmap():
    import cartopy.crs as ccrs
    import cartopy.feature as cf
    import matplotlib.colors as mc
    g = pd.read_csv(HERE / "mc_grid.csv")
    per = [(1976, "1976–1999"), (2000, "2000–2011"), (2012, "2012–2026")]
    cmap = mc.ListedColormap(["#d9ead3", "#93c47d", "#f6b26b", "#cc4125"])
    norm = mc.BoundaryNorm([3.45, 4.05, 4.55, 5.05, 5.55], cmap.N)
    fig = plt.figure(figsize=(11, 6.6))
    for i, (y0, lab) in enumerate(per):
        ax = fig.add_axes([0.02 + 0.29 * i, 0.03, 0.27, 0.88], projection=ccrs.PlateCarree())
        ax.set_extent([-78, -63, -57, -16.5], ccrs.PlateCarree())
        q = g[(g.start == y0) & (g.n >= 20)]
        for _, r in q.iterrows():
            col = cmap(norm(r.mc)) if pd.notna(r.mc) else "0.88"
            ax.add_patch(plt.Rectangle((r.lon - 0.5, r.lat - 0.5), 1, 1, color=col, lw=0, transform=ccrs.PlateCarree()))
        ax.add_feature(cf.COASTLINE.with_scale("50m"), lw=0.6, color="0.25")
        ax.add_feature(cf.BORDERS.with_scale("50m"), lw=0.4, color="0.5")
        gl = ax.gridlines(draw_labels=["bottom"] + (["left"] if i == 0 else []), lw=0.3, color="0.8", xlocs=[-75, -70, -65],
                          ylocs=range(-55, -15, 10))
        gl.xlabel_style = gl.ylabel_style = dict(size=11, color="0.3")
        ax.text(0.5, 1.01, lab, transform=ax.transAxes, va="bottom", ha="center", fontsize=13)
    h = [plt.Rectangle((0, 0), 1, 1, color=cmap(k)) for k in range(4)] + [plt.Rectangle((0, 0), 1, 1, color="0.88")]
    fig.legend(h, ["4.0 or less", "4.1–4.5", "4.6–5.0", "above 5.0", "too few events"], title="Mc", loc="center left", bbox_to_anchor=(0.88, 0.5),
               fontsize=11, title_fontsize=12)
    save(fig, "fig_mcmap")


# depths: where they come from, and how a depth with its error is split between classes
def fig_depth(c):
    from scipy.stats import norm
    c = c[c.in_domain & (c.mw >= 4.45)].copy()
    yr = c.time.str[:4].astype(int)
    c["per"] = np.select([yr < 1904, yr < 1964, yr < 1982], ["before 1904", "1904–1963", "1964–1981"], "1982–2026")
    k = np.select([(c.depth_kind == "measured") & (c.depth_src == c.loc_src), c.depth_kind == "measured", c.depth_kind == "assigned"],
                  ["from the catalogue that locates it", "from another catalogue", "from the class in the literature"], "none")
    c["k"] = k
    t = pd.crosstab(c.per, c.k).reindex(["before 1904", "1904–1963", "1964–1981", "1982–2026"])
    t.to_csv(HERE / "depth_sources.csv")
    fig, ax = plt.subplots(1, 2, figsize=(13.5, 4.6), gridspec_kw=dict(wspace=0.35, width_ratios=[1.25, 1]))
    a = ax[0]
    cols = {"from the catalogue that locates it": "#2166ac", "from another catalogue": "#74add1", "from the class in the literature": "#c9a227",
            "none": "0.82"}
    y, left = np.arange(len(t))[::-1], np.zeros(len(t))
    n = t.sum(1).to_numpy()
    for kk, col in cols.items():
        v = t.get(kk, pd.Series(0, index=t.index)).to_numpy() / n * 100
        a.barh(y, v, left=left, color=col, height=0.6, label=kk)
        left += v
    a.set_yticks(y, [f"{p}\n{int(q):,} events".replace(",", " ") for p, q in zip(t.index, n)])
    a.set_xlim(0, 100)
    a.set_xlabel("share of the events of Mw ≥ 4.5 (%)")
    a.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=9.5, title="depth", title_fontsize=10)
    a = ax[1]
    z = np.linspace(0, 100, 400)
    top, w, z0, sg = 40.0, 15.0, 50.0, 10.0
    pdf = norm.pdf(z, z0, sg)
    reg = [(0, top - w, P.CLASS_COLOR["forearc"], "crustal"), (top - w, top + w, P.CLASS_COLOR["interface"], "interface"),
           (top + w, 100, P.CLASS_COLOR["intraslab_intermediate"], "in-slab")]
    for z1, z2, col, lab in reg:
        a.axhspan(z1, z2, color=col, alpha=0.10, lw=0)
        m = (z >= z1) & (z <= z2)
        a.fill_betweenx(z[m], 0, pdf[m], color=col, alpha=0.8, lw=0)
        wt = norm.cdf(z2, z0, sg) - norm.cdf(z1, z0, sg)
        a.text(0.060, (z1 + z2) / 2 + (6 if lab == "interface" else 0), f"{lab}  {wt:.2f}", va="center", ha="right", fontsize=11, color=col)
    a.plot(pdf, z, color="0.15", lw=1.4)
    a.axhline(top, color="0.15", lw=1.2, ls="--")
    a.text(0.060, top - 1.5, "slab top", va="bottom", ha="right", fontsize=10, color="0.15")
    a.set_ylim(100, 0)
    a.set_xlim(0, 0.062)
    a.set_xticks([])
    a.set_ylabel("depth (km)")
    a.set_xlabel("event depth with its error")
    a.spines["bottom"].set_visible(False)
    save(fig, "fig_depth")
    return t


# declustering
def fig_decluster():
    x = pd.read_csv(DECL)
    x = x[(x["shape"] == "taper") & (x.table == "full") & (x.b_option == "own")]
    units = ["interface", "seg1", "seg2", "seg3", "seg4"] + CLASSES[1:]
    full = x[x.method == "full"].set_index("unit")
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.0), sharey=True, gridspec_kw=dict(wspace=0.08))
    y = np.arange(len(units))[::-1]
    for a, col in zip(ax, ("N5", "N7")):
        for j, (m, (lab, c)) in enumerate(DECL_C.items()):
            s = x[x.method == m].set_index("unit").loc[units]
            a.plot(s[col] / full.loc[units, col], y + (0.15 if j == 0 else -0.15), "o", ms=7, color=c, label=lab)
        a.axvline(1, color="0.3", lw=0.8)
        a.set_xlim(0, 2.0)
        a.set_xlabel(f"N(≥ {col[1]}) declustered / full catalogue")
    ax[0].set_yticks(y, [UNIT_NAME[u] for u in units])
    ax[1].legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=9.5)
    dg(ax)
    save(fig, "fig_decluster")


# backup: the eight classes and the interface segments of our fits
def fmd_panel(a, u, f, r, br=()):
    c = G.centres()
    use = f["T"] > 0
    rate = np.where(use, f["cnt"] / np.where(use, f["T"], 1), 0.0)
    cum = np.cumsum(rate[::-1])[::-1]
    s = use & (f["cnt"] > 0)
    xx = np.arange(5.0, f["mmax"] + 0.05 + 1e-6, 0.05)
    q = G.boot(f)
    lo, hi = (np.nanpercentile(G.n_ge(dict(q, b=q["b"][:, None], rate=q["rate"][:, None], corner=f["corner"]), xx[None, :]), p, axis=0) for p in (5, 95))
    a.fill_between(xx, lo, hi, color="0.45", alpha=0.25, lw=0)
    a.plot(xx, G.n_ge(f, xx), color="0.15", lw=1.4)
    for g, ls in br:
        a.plot(xx, G.n_ge(g, xx), color="0.15", lw=1.0, ls=ls)
    a.plot(c[s], cum[s], "o", ms=3.8, color=P.CLASS_COLOR[R.UNITS[u]["cls"]], zorder=3)
    a.set_yscale("log")
    a.set_ylim(max(1e-4, 0.3 * min(cum[s].min(), lo[-1])), 3 * cum[s].max())
    label(a, f"{UNIT_NAME[u]}\nb {r.b:.2f}, N(≥ 5) {r.N5:.3g}", loc=(0.40, 0.96))


def fig_backup(d, te):
    x = pd.read_csv(FITS)
    x = x[x["shape"] == "taper"].set_index("unit")
    F = {}
    for u in sorted(R.ORDER, key=lambda q: "b_from" in R.UNITS[q]):
        F[u] = R.fit(d, u, te, "taper", done=F, nboot=NBOOT)
    fig, ax = plt.subplots(2, 4, figsize=(15, 7), sharex=True, gridspec_kw=dict(wspace=0.22, hspace=0.12))
    for a, u in zip(ax.ravel(), CLASSES):
        fmd_panel(a, u, F[u], x.loc[u])
        a.set_xlim(4.8, 10)
    for a in ax[:, 0]:
        a.set_ylabel("events per year at and above Mw")
    for a in ax[-1]:
        a.set_xlabel("Mw")
    dg(ax)
    save(fig, "fig_fmd_classes")
    fig, ax = plt.subplots(1, 5, figsize=(17, 4.0), sharex=True, gridspec_kw=dict(wspace=0.22))
    for a, u in zip(ax, ["interface", "seg1", "seg2", "seg3", "seg4"]):
        r, f = x.loc[u], F[u]
        br = [(R.branch(f, r[f"a_p{p:02d}"], r[f"b_p{p:02d}"]), ls) for p, ls in ((5, "--"), (95, ":"))]
        fmd_panel(a, u, f, r, br)
        a.set_xlabel("Mw")
        a.set_xlim(4.8, 10)
    ax[0].set_ylabel("events per year at and above Mw")
    dg(ax)
    save(fig, "fig_segments")


# crustal fits with the large historical events (not in the fit) on the arc and in Patagonia
HIST = ((7.0, 1905), (7.5, 1830))
NAMED = {"arc": "1927, Aysén 1960", "patagonia": "1949 doublet"}


def hist_rate(d, u, te):
    w = R.weights(d, u)
    mw, t = d.mw.to_numpy(), d.t.to_numpy()
    m = np.round(np.arange(7.0, mw[(w > 0) & (mw >= 6.95)].max() + 0.05, 0.1), 1)
    y = np.array([min(yy for M, yy in HIST if x >= M - 1e-6) for x in m])
    n = np.array([w[(mw >= x - 0.05) & (t >= yi)].sum() / (te - yi) for x, yi in zip(m, y)])
    return m, n


def fig_crustal_fits(d, te):
    x = pd.read_csv(FITS)
    x = x[x["shape"] == "taper"].set_index("unit")
    F = {}
    for u in sorted(R.ORDER, key=lambda q: "b_from" in R.UNITS[q]):
        F[u] = R.fit(d, u, te, "taper", done=F, nboot=NBOOT)
    cls = ["forearc", "arc", "backarc", "patagonia"]
    fig, ax = plt.subplots(1, 4, figsize=(16, 4.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    for a, u in zip(ax, cls):
        fmd_panel(a, u, F[u], x.loc[u])
        a.texts[-1].remove()
        label(a, f"{UNIT_NAME[u]}\nb {x.loc[u].b:.2f}, Mmax {x.loc[u].mmax:.1f}", loc=(0.40, 0.96))
        if u in NAMED:
            m, n = hist_rate(d, u, te)
            a.plot(m, n, "D", ms=6, mfc="white", mec="#a50f15", mew=1.6, zorder=6,
                   label="Mw ≥ 7 since 1905, ≥ 7.5 since 1830\n(not in the fit)")
            a.annotate(NAMED[u], (m[0], n[0]), xytext=(-4, 10), textcoords="offset points", ha="left", fontsize=10,
                       color="#a50f15")
        a.set_xlim(4.8, 8.6)
        a.set_ylim(1e-4, 20)
        a.set_xlabel("Mw")
    ax[0].set_ylabel("events per year at and above Mw")
    ax[1].legend(loc="lower left", fontsize=9.5)
    dg(ax)
    save(fig, "fig_crustal_fits")


def run():
    style()
    c = pd.read_csv(G.CAT, low_memory=False, usecols=["event_id", "time", "lon", "lat", "depth", "depth_kind", "depth_src", "loc_src", "mw", "in_domain", "cls",
                                                      "sub_interface", "sub_inslab", "sub_crustal"])
    d = G.load()
    te = G.tend(d)
    fig_rules()
    fig_mw()
    fig_classes(c)
    fig_completeness(c)
    fig_conv()
    fig_bstab()
    fig_fmd()
    print(fig_large_ours(d, te).query("not inside").to_string(index=False))
    fig_test3()
    print(fig_sigma(d, te).round(1).to_string(index=False))
    print(fig_depth(c).to_string())
    fig_decluster()
    fig_backup(d, te)


if __name__ == "__main__":
    run()
