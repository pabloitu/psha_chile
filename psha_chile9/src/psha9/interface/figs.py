"""IF check figures: geometry map, MFDs per source over the observed series, moment closure, N(>= 8) per branch.

Ported from psha_chile8 model/interface/if_figs.py with paths only: the psha_chile8 palette and the pituPLOTS darkgrid
and fmd style replaced by psha9.common.plots (pituPLOTS is not a dependency; the fmd style values copied), the outline
and trenches from data/raw, the observed rates from the STATS fmd_counts.csv; the content is the full margin, the six
master units of the row master_own, their limit lines and rule H.
"""
import json

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from . import geom as GE
from . import mfd as F
from .build import C, REF, ROOT
from ..common.plots import CLASS_COLOR, INK, SERIES, apply, darkgrid

# pituPLOTS style "fmd" (pituplots.style.defaults.resolve("fmd"), 27 Nov)
ST = dict(colors=["steelblue", "darkred", "darkgreen", "darkorange", "purple", "saddlebrown", "teal", "olive"], ms=4.5, mew=0.4,
          alpha=0.75, fit_color="black", fit_lw=1.6, mc_lw=1, mc_ls=":")
CONV = {"full": "full catalogue", "gk": "declustered, Gardner–Knopoff", "gk_gruenthal": "declustered, Grünthal windows",
        "gk_uhrhammer": "declustered, Uhrhammer windows", "nn": "declustered, nearest neighbour"}
SEIS, MEAN, OFF = SERIES[0], INK, "0.8"
FIG = None


def names():
    import yaml
    lim = sorted(x["properties"]["lat"] for x in json.loads((ROOT / C["data"] / "interface_segment_limits.geojson").read_text())["features"])
    cut = sorted(yaml.safe_load((ROOT / C["stats"] / "run.yaml").read_text())["settings"]["interface"]["master"]["limits"])
    e = [lim[0], *cut, lim[-1]]
    n = {"interface": "full margin", "antarctic": "Antarctic interface"}
    n.update({u: f"{-a:g}–{-b:g}° S" for u, a, b in zip(C["units"][1:], e, e[1:])})
    return n


def geometry_map(g, lines):
    import shapefile
    NAME = names()
    f, ax = plt.subplots(figsize=(6.2, 10))
    for s in shapefile.Reader(str(ROOT / "data/raw/outlines/chile_outline_ne10m_2026-11-22.shp")).shapes():
        for a, b in zip(s.parts, list(s.parts[1:]) + [len(s.points)]):
            xy = np.array(s.points[a:b])
            ax.fill(xy[:, 0], xy[:, 1], color="0.93", ec="0.6", lw=0.5)
    for k, lab in (("nazca", "trench"), ("antarctic", None)):
        for s in shapefile.Reader(str(ROOT / f"data/raw/trenches/{k}_trench_2026-11-21.shp")).shapes():
            xy = np.array(s.points)
            ax.plot(xy[:, 0], xy[:, 1], color=INK, lw=1.0, label=lab)
            lab = None
    for k, c in (("interface", CLASS_COLOR["interface"]), ("antarctic", CLASS_COLOR["antarctic_interface"])):
        e = g[k]
        ax.fill(np.r_[e[0][:, 0], e[-1][::-1, 0]], np.r_[e[0][:, 1], e[-1][::-1, 1]], color=c, alpha=0.25, lw=0)
        ax.plot(e[0][:, 0], e[0][:, 1], color=c, lw=1.2, label=None if k == "antarctic" else "western edge")
        ax.plot(e[-1][:, 0], e[-1][:, 1], color=c, lw=1.2, ls="--", label=None if k == "antarctic" else "50 km")
    for x in lines:
        ax.plot(*np.array(x.coords).T, color=INK, lw=0.7, ls=":")
    for k in [*C["units"][1:], "antarctic"]:
        e = g[k]
        p = np.vstack(e)
        ax.text(e[-1][:, 0].max() + 0.4, p[:, 1].mean(), f"{NAME[k]}\n{GE.area(e) / 1e3:.0f} 000 km²", fontsize=8, va="center")
    ax.set_xlim(-80, -64)
    ax.set_ylim(-53, -14)
    ax.set_aspect(1 / np.cos(np.radians(35)))
    ax.set_xlabel("longitude")
    ax.set_ylabel("latitude")
    ax.legend(loc="lower right")
    ax.set_title("Interface sources, Slab2 top, western edge to 50 km; master units (row master_own)")
    f.tight_layout()
    f.savefig(FIG / "geometry.png", dpi=200)
    plt.close(f)


def observed(st, u):
    """Observed N(>= M) of unit u as the fit counts it (STATS fmd_counts.csv: full catalogue, tapered line), at the
    lower bin edges."""
    x = pd.read_csv(st / "fmd_counts.csv")
    x = x[(x.catalogue == "full") & (x["shape"] == "taper") & (x.unit == u) & (x["count"] > 0)]
    return x.mw.to_numpy() - F.DM / 2, x.cum_rate.to_numpy()


def mfds(br, mf, fx, st, units):
    """Row 1: seismic fit of the full catalogue (own b, tapered, (a, b) range, cut line) on the observed rates. Row 2:
    the rate branch sets of the tree as weighted means, and the tree mean."""
    NAME = names()
    obs = dict(ls="none", marker="o", ms=ST["ms"] + 0.5, mec="black", mew=ST["mew"], alpha=ST["alpha"], zorder=3)
    grid = np.round(np.arange(5.5, 10.5 + 1e-9, F.DM), 2) - F.DM / 2
    w = br.weight
    cum = {}
    for b in br.itertuples():
        for v, c, n, _ in mf[b.id]:
            cum[b.id, v] = np.array([n[c > m].sum() for m in grid])

    def mean(sel, u):
        return sum(wi * cum[i, u] for i, wi in zip(br[sel].id, w[sel])) / w[sel].sum()

    nan = lambda y: np.where(y > 0, y, np.nan)
    sets = [("full", "seismic", "-"), ("gk", "seismic, declustered GK", "--"), ("nn", "seismic, declustered NN", ":")]
    f, axs = plt.subplots(2, len(units), figsize=(3.8 * len(units), 8.6), sharex=True)
    plain = ((br.convention == "full") & (br.rate == "seis") & (br.b_option == "own") & (br.uncertainty == "seq") & (br.catalogue == "ref")
             & (br.pad == REF["pad"]) & (br.bottom == REF["bottom"]) & (br.aspect == REF["aspect"]))
    for j, u in enumerate(units):
        geo = br.geometry == ("margin" if u == "interface" else "master")
        tr = geo & br.tree
        r = fx[("full", "own", u, "taper")]
        tb = [(float(a), int(y)) for a, y in (q.split(" from ") for q in r["steps"].split(", "))]
        m, o = observed(st, u)
        k = geo & plain & (br["shape"] == "taper")
        y = {a: cum[br[k & (br.ab == a)].id.iloc[0], u] for a in ("p05", "ml", "p95") if (k & (br.ab == a)).any()}
        top = 3 * max(o.max(), float(np.nanmax(nan(mean(tr, u) if tr.any() else y["ml"]))))
        ax = axs[0, j]
        if "p05" in y:
            ax.fill_between(grid, nan(np.minimum(y["p05"], y["p95"])), nan(np.maximum(y["p05"], y["p95"])), color="black", alpha=0.15, lw=0,
                            label="(a, b) range")
        ax.plot(grid, nan(y["ml"]), color=ST["fit_color"], lw=ST["fit_lw"], label="tapered")
        t = geo & plain & (br["shape"] == "trunc") & (br.ab == "ml")
        if t.any():
            ax.plot(grid, nan(cum[br[t].id.iloc[0], u]), color=ST["fit_color"], lw=1.0, ls="--", label="cut at Mmax")
        ax.plot(m, o, color=ST["colors"][0], label="observed", **obs)
        for mf_, yy in tb:
            ax.axvline(mf_ - 0.05, color="0.6", lw=ST["mc_lw"], ls=ST["mc_ls"], zorder=1)
            ax.text(mf_ - 0.02, 0.985, str(yy), transform=ax.get_xaxis_transform(), fontsize=7.5, color="0.4", va="top", rotation=90)
        ax.set_title(f"{NAME[u]}\nb {r['b']:.2f} ± {r['b_sd']:.2f}, Mmax {r['mmax']:.1f}", fontsize=10.5)
        ax.set_ylim(1e-5, top)
        ax = axs[1, j]
        if not tr.any():
            ax.axis("off")
            continue
        for conv, lab, ls in sets:
            if not (tr & (br.convention == conv)).any():
                continue
            ax.plot(grid, nan(mean(tr & (br.rate == "seis") & (br.convention == conv), u)), color=ST["colors"][0], lw=1.3, ls=ls, label=lab)
        if (tr & br.rate.str.startswith("geo")).any():
            ys = [mean(tr & (br.rate == g), u) * np.ones_like(grid) for g in ("geo07", "geo08", "geo09")]
            ax.fill_between(grid, nan(ys[0]), nan(ys[2]), color=ST["colors"][3], alpha=0.35, lw=0)
            ax.plot(grid, nan(ys[1]), color=ST["colors"][3], lw=1.3, label="moment-constrained")
        ax.plot(grid, nan(mean(tr, u)), color=ST["fit_color"], lw=ST["fit_lw"] + 0.4, label="mean")
        ax.plot(m, o, color="0.6", label="observed", **obs)
        ax.set_ylim(1e-5, top)
        ax.set_xlabel("Mw")
    for a in axs.flat:
        a.set_yscale("log")
        darkgrid(a)
    axs[0, 0].set_xlim(5.0, 10.0)
    for a in axs[:, 0]:
        a.set_ylabel("N(≥ M) per year")
    axs[0, 0].legend(fontsize=8.5, loc="lower left")
    axs[1, 0].legend(fontsize=8.5, loc="lower left")
    f.text(0.005, 0.99, "Interface MFDs: seismic fit (top) and the rate branches of the tree (bottom)", fontsize=12, va="top")
    f.tight_layout(rect=(0, 0, 1, 0.97))
    f.savefig(FIG / "mfds.png", dpi=200)
    plt.close(f)


def closure(cl):
    NAME = names()
    f, ax = plt.subplots(figsize=(11, 4.8))
    us = [u for u in C["units"] if u in set(cl.source)]
    x = np.arange(len(us))
    for i, (k, lab) in enumerate(CONV.items()):
        v = cl[cl.convention == k].set_index("source").loc[us, "chi_seismic"]
        bw = 0.8 / len(CONV)
        ax.bar(x + (i - (len(CONV) - 1) / 2) * bw, v, bw * 0.92, color=SERIES[i], label=lab)
    for c in (0.7, 0.8, 0.9):
        ax.axhline(c, color=INK, lw=0.7, ls="--" if c == 0.8 else ":")
    ax.text(len(us) - 0.45, 0.8, "χ 0.7 / 0.8 / 0.9", va="bottom", ha="right", fontsize=9)
    ax.set_xticks(x, [NAME[u] for u in us])
    ax.set_ylabel("seismic moment rate / μ A v")
    ax.set_title("Moment closure, tapered maximum-likelihood fits")
    ax.legend(loc="upper left")
    f.tight_layout()
    f.savefig(FIG / "closure.png", dpi=200)
    plt.close(f)


def n8(rt):
    t = rt[rt.source != "antarctic"].groupby(["id", "geometry", "convention", "catalogue", "shape", "ab", "rate", "tree"],
                                             as_index=False).N8.sum()
    fac = [("geometry", {"margin": "full margin", "master": "six master units"}),
           ("convention", CONV), ("rate", {"seis": "seismic", "geo07": "moment-constrained χ 0.7", "geo08": "moment-constrained χ 0.8",
                                           "geo09": "moment-constrained χ 0.9"}),
           ("ab", {"p05": "(a, b) 5th percentile", "ml": "(a, b) maximum likelihood", "p95": "(a, b) 95th percentile"}),
           ("shape", {"taper": "tapered", "trunc": "cut at Mmax"}),
           ("catalogue", {"ref": "reference catalogue", **{k: v["name"] for k, v in C["catalogues"].items()}})]
    rows = [(k, v, lab) for k, d in fac for v, lab in d.items()]
    f, ax = plt.subplots(figsize=(9, 8.5))
    rng = np.random.default_rng(0)
    for i, (k, v, lab) in enumerate(rows):
        s = t[t[k] == v]
        ax.scatter(s.N8, i + rng.uniform(-0.25, 0.25, len(s)), s=6, color=np.where(s.tree, SEIS, OFF), lw=0, zorder=2)
        ax.plot(s.N8.median(), i, "|", color=MEAN, ms=14, mew=2, zorder=3)
    ax.set_yticks(range(len(rows)), [r[2] for r in rows])
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlabel("N(Mw ≥ 8) per year, Nazca interface")
    ax.set_title("N(≥ 8) of every branch, by factor (bar: median)")
    ax.grid(axis="x", alpha=0.3, lw=0.5)
    f.tight_layout()
    f.savefig(FIG / "n8_branches.png", dpi=200)
    plt.close(f)


def run(out, geo, br, mf, rt, cl, T, st, lines):
    global FIG
    apply()
    FIG = out
    FIG.mkdir(exist_ok=True)
    fx = T["ref"][0]
    geometry_map(geo[50.0], lines)
    mfds(br, mf, fx, st, C["units"])
    closure(cl)
    n8(rt)
