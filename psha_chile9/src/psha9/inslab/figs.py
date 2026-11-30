"""Check figures of an IS run, ported from psha_chile8 model/inslab/figs_s2.py as it was (with the pieces of
figs.py it uses): pattern maps per declustering option, depth sections through the sources, MFDs of the summed sources
over the observed series per completeness period, and the kernel calibration. Only the paths and the names of the
inputs changed (the psha9 runs, the palette of psha9.common.plots, pituPLOTS from config/inslab.yaml).
Writes runs/inslab/<id>/figs/*.png.

Usage: python -m psha9.inslab.figs [run_dir]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import common as C
from ..common.plots import CLASS_COLOR, CLASS_NAME, SERIES, apply

FG = C.CFG["figs"]
sys.path.insert(0, FG["pituplots"])
PAT = C.CFG["pattern"]["patterns"]
SHORT = C.CLASSES
R = C.runs()
OUT = C.out_dir()
FIG = OUT / "figs"
BASEMAP = C.ROOT / FG["basemap"]
TRENCH = C.ROOT / FG["trench"]
SLAB = {k: C.ROOT / FG["slab"].format(k=k) for k in ("dep", "thk")}
EXTENT = [-76.0, -63.0, -44.0, -15.0]
STRIP, XLIM, ZMAX = 50.0, (-60.0, 400.0), 260.0
LAYER = ["#2166ac", "#7f7f7f", "#a50f15"]
DH = 0.1
SECT = [-20.0, -23.0, -30.0, -33.0, -38.0]
NEST_EXT = [-68.6, -65.2, -25.6, -22.4]
DECL_NAME = {"gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer", "nn": "nearest neighbour"}
PERIOD_COLOR = SERIES[:5]
CAND = C.CFG["pattern"]["calibration"]["cands"]
N_MIN = C.CFG["pattern"]["calibration"]["n_min"]


def plt_():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    apply()
    return plt


def save(fig, name, dpi=150):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=dpi)
    fig.clf()


def geoms(f):
    import cartopy.io.shapereader as shp
    import shapely
    return shapely.union_all(list(shp.Reader(str(f)).geometries()))


def fits():
    return {(c, sh): C.fit(R, c, sh) for c in SHORT for sh in ("taper", "trunc")}


def maps(pat, F):
    import cartopy.crs as ccrs
    from pituplots import plot_grid
    from pituplots.io.containers import Grid
    from pituplots.maps import dress_map
    plt = plt_()
    pc = ccrs.PlateCarree()
    tr = __import__("shapely").get_coordinates(geoms(TRENCH))
    for k in PAT:
        n5 = {s: pat[f"{k}_{c}"] * F[(c, "taper")]["rate"] for c, s in SHORT.items()}
        n5["all"] = sum(n5.values())
        fig = plt.figure(figsize=(17, 9.5), layout="constrained")
        for j, (q, t) in enumerate([("shallow", "in-slab, shallow"), ("intermediate", "in-slab, intermediate depth"),
                                    ("nest", "Jujuy nest"), ("all", "all in-slab classes")]):
            ax = fig.add_subplot(1, 4, j + 1, projection=pc)
            ext = NEST_EXT if q == "nest" else EXTENT
            dress_map(ax, ext, basemap=str(BASEMAP) if BASEMAP.exists() else None, gridlines=j in (0, 2))
            ax.plot(tr[:, 0], tr[:, 1], color="0.35", lw=0.8, transform=pc)
            v = n5[q].to_numpy()
            on = v > 0
            grid = Grid.from_points(pat.lon[on], pat.lat[on], v[on], dh=DH)
            # pituplots grid style: magma with its alpha ramp, so low rates let the relief through
            plot_grid(grid, ax=ax, log=True, colorbar=False, vmin=-5.5 if q != "nest" else -3.5,
                      vmax=-2.0 if q != "nest" else -1.3, rasterized=True, zorder=3)
            fig.colorbar(ax.collections[-1], ax=ax, orientation="horizontal", shrink=0.85, pad=0.02, label="log₁₀ N(≥ 5) per cell and year")
            ax.set_title(t, fontsize=12)
        fig.suptitle(f"In-slab rate pattern, {DECL_NAME[k]} declustering", x=0.01, ha="left")
        save(fig, f"pattern_{k}")


def sections(pat, F, g):
    import shapely.ops
    from pituplots.io import read_slab2
    from pituplots.sections import add_slab, profiles_from_line, project
    plt = plt_()
    top, thk = (read_slab2(SLAB[q]) for q in ("dep", "thk"))
    t = geoms(TRENCH)
    t = shapely.ops.linemerge(t) if t.geom_type != "LineString" else t
    line = max(t.geoms, key=lambda q: q.length) if t.geom_type != "LineString" else t
    prof = profiles_from_line(line, SECT, width=2 * STRIP, side=(-60, -30), length=XLIM)
    k0 = C.CFG["pattern"]["reference"]
    n5 = sum(pat[f"{k0}_{c}"] * F[(c, "taper")]["rate"] for c in SHORT)
    cat = C.catalogue(R, 4.45)
    cat = cat[(cat.w_inslab >= 0.5) & (cat.depth_kind == "measured")].sort_values("mw")
    fig, axs = plt.subplots(len(SECT), 1, figsize=(12, 3.3 * len(SECT)), layout="constrained")
    for ax, p, lat in zip(axs, prof, SECT):
        u, v = project(cat.lon.to_numpy(), cat.lat.to_numpy(), p)
        k = (np.abs(v) <= STRIP) & (u >= XLIM[0]) & (u <= XLIM[1])
        ax.scatter(u[k], cat.depth.to_numpy()[k], s=3, color="0.6", lw=0, alpha=0.5, rasterized=True, label="in-slab events, Mw ≥ 4.5")
        big = k & (cat.mw.to_numpy() >= 7)
        ax.scatter(u[big], cat.depth.to_numpy()[big], s=90, marker="*", color=SERIES[3], edgecolor="k", lw=0.4, zorder=8,
                   label="Mw ≥ 7")
        for x, z, m, tm in zip(u[big], cat.depth.to_numpy()[big], cat.mw.to_numpy()[big], cat.time.to_numpy()[big]):
            ax.annotate(f"{tm[:4]} {m:.1f}", (x, z), xytext=(4, -6), textcoords="offset points", fontsize=8, zorder=9)
        add_slab(ax, p, top, thk)
        cu, cv = project(g.lon.to_numpy(), g.lat.to_numpy(), p)
        c = np.flatnonzero((np.abs(cv) <= 5.0) & (cu >= XLIM[0]) & (cu <= XLIM[1]))
        c = c[np.argsort(cu[c])]
        ax.fill_between(cu[c], g.usd.to_numpy()[c], g.lsd.to_numpy()[c], color=SERIES[0], alpha=0.12, lw=0,
                        label="seismogenic zone of the sources")
        r = n5.to_numpy()[c] / n5.max()
        for l in range(3):
            ax.scatter(cu[c], g[f"h{l + 1}"].to_numpy()[c], s=150 * g[f"w{l + 1}"].to_numpy()[c] * np.sqrt(r) + 1,
                       color=LAYER[l], edgecolor="white", lw=0.3, zorder=5, label=f"hypocentre {l + 1} (size: weight × rate)")
        ax.plot(cu[c], g.h_one.to_numpy()[c], color="k", lw=1.0, ls=":", zorder=6, label="one-layer hypocentre")
        ax.set_xlim(*XLIM)
        ax.set_ylim(ZMAX, -5)
        ax.set_aspect(1)
        ax.set_ylabel("depth [km]")
        ax.set_title(f"{-lat:.0f}° S", fontsize=12)
    axs[0].legend(loc="lower left", ncol=4, fontsize=8, markerscale=1.2)
    axs[-1].set_xlabel("distance from the trench [km]")
    fig.suptitle("In-slab point sources: zone and hypocentres (cells within 5 km), events within 50 km", x=0.01, ha="left")
    save(fig, "sections_sources", dpi=130)


def mfds(F):
    """Summed sources against the observed rates, in the pituplots FMD style: the whole catalogue as cumulative steps
    (each 0.1 bin over its own completeness period), the completeness periods as dots, the source lines on top."""
    from pituplots.stats.catalogs import plot_mfd
    from pituplots.style.axes import darkgrid
    from pituplots.style.defaults import resolve
    from ..stats import gr as G
    st = resolve("fmd")
    plt = plt_()
    d = C.catalogue(R, 4.45)
    te = d.attrs["te"]
    s = F[(next(iter(SHORT)), "taper")]["row0"].steps
    tb = sorted([(float(m), int(y)) for m, y in (x.split(" from ") for x in s.split(", "))], key=lambda q: -q[1])
    per = [(m, y, te if i == 0 else tb[i - 1][1]) for i, (m, y) in enumerate(tb)]
    mw, t = d.mw.to_numpy(), d.t.to_numpy()
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.5), layout="constrained")
    for ax, c in zip(axs, SHORT):
        w = d["W_" + c].to_numpy() * G.magw(d.mw_sigma.fillna(0).to_numpy(), F[(c, "taper")]["b"])
        mb = np.round(np.arange(5.0, mw[w > 0].max() + 0.05, 0.1), 1)
        yc = np.array([min(y for m, y in tb if x >= m - 1e-6) for x in mb])
        kb = np.rint((mw - 5.0) / 0.1).astype(int)
        r = np.array([w[(kb == i) & (t >= y)].sum() / (te - y) for i, y in enumerate(yc)])
        cum = np.cumsum(r[::-1])[::-1]
        ax.step(mb, np.where(cum > 0, cum, np.nan), where="mid", color="0.45", lw=1.4, label="catalogue", zorder=4)
        for i, (mc, y0, y1) in enumerate(per):
            k = (t >= y0) & (t < y1) & (mw >= mc - 1e-6) & (w > 0)
            if not k.any():
                continue
            m = np.round(np.arange(mc, mw[k].max() + 0.05, 0.1), 1)
            n = np.array([w[k][mw[k] >= x - 1e-6].sum() for x in m]) / (y1 - y0)
            ax.plot(m, n, "o", ms=st["ms"], color=st["colors"][i], mec="black", mew=st["mew"], alpha=st["alpha"], zorder=3,
                    label=f"{y0:.0f}–{min(y1, 2026):.0f}")
        cc = C.mfd(F[(c, "taper")])[0]
        lo, hi = (np.cumsum(C.mfd(C.ab_variant(F[(c, "taper")], ab))[1][::-1])[::-1] for ab in ("p05", "p95"))
        ax.fill_between(cc - C.DM / 2, lo, hi, color="0.55", alpha=0.3, lw=0, label="(a, b) 5–95 %", zorder=2)
        for sh, ls, lab in (("taper", "-", "tapered"), ("trunc", "--", "cut")):
            cc, nn = C.mfd(F[(c, sh)])
            plot_mfd(cc - C.DM / 2, nn, ax=ax, label=lab, color="black", ls=ls, lw=st["fit_lw"], legend=False, zorder=5)
        darkgrid(ax)
        q = F[(c, "taper")]
        ax.set_title(f"{CLASS_NAME.get(c, c)}, b {q['b']:.2f}, Mmax {q['mmax_bin']:.1f}", fontsize=12)
        ax.set_xlabel("Mw")
        ax.set_ylabel("")
        ax.set_ylim(1e-5, 60)
        ax.set_xlim(4.9, 9.1)
    axs[0].set_ylabel("N(≥ Mw) per year")
    axs[0].legend(fontsize=9, loc="lower left", frameon=False)
    fig.suptitle("In-slab sources against the catalogue", x=0.01, ha="left")
    save(fig, "mfd_sources")


def kernel_ll(tab):
    """Test log-likelihood against the kernel n, per class and declustering option, relative to the best n."""
    plt = plt_()
    cal = pd.read_csv(tab / "calibration.csv").rename(columns={"option": "decl", "dloglik": "dll", "test": "n_test"})
    used = pd.read_csv(tab / "kernel_n.csv").set_index(["option", "unit"]).n
    fixed = C.CFG["pattern"]["calibration"].get("n_fixed")
    fig, axs = plt.subplots(1, len(PAT), figsize=(6 * len(PAT), 4.8), sharey=True, layout="constrained")
    for ax, k in zip(axs, PAT):
        for c in list(SHORT) + ["family"]:
            q = cal[(cal.decl == k) & (cal.unit == c)].sort_values("n")
            name, col = (CLASS_NAME[c], CLASS_COLOR[c]) if c in SHORT else ("all in-slab", "0.4")
            ls = "--" if c == "family" else "-"
            ax.plot(q.n, q.dll, ls, marker="o", ms=4, color=col, label=f"{name} ({q.n_test.iloc[0]:.0f} test events)")
            b = q[q.n == used[(k, c)]]
            ax.plot(b.n, b.dll, "o", ms=9, mfc="none", mec=col, mew=1.5)
        if not fixed:
            ax.axvspan(0.85, N_MIN * 0.9, color="0.93", zorder=0, lw=0)
        ax.set_xscale("log")
        ax.set_xlim(0.85, 118)
        ax.set_xticks(CAND, [str(n) for n in CAND])
        ax.minorticks_off()
        ax.set_ylim(-40, 3)
        ax.axhline(-2, color="0.6", lw=0.8, ls=":")
        ax.set_xlabel("kernel n (neighbour of the bandwidth)")
        ax.set_title(f"{DECL_NAME[k]} declustering")
        ax.legend(fontsize=9, loc="lower left", frameon=False)
    axs[0].set_ylabel("test log-likelihood − best")
    note = f"circled: n used, fixed at {fixed} (Q-57)" if fixed else "circled: chosen n; shaded: scored, not chosen"
    fig.suptitle(f"Kernel calibration: events before 2010 against 2010–2026 ({note})", x=0.01, ha="left")
    save(fig, "kernel_loglik")


def run(out=None):
    global OUT, FIG
    if out:
        OUT = Path(out)
        FIG = OUT / "figs"
    tab = OUT / "tables"
    pat = pd.read_csv(tab / "pattern.csv")
    g = pd.read_csv(tab / "depth_cells.csv")
    F = fits()
    maps(pat, F)
    sections(pat, F, g)
    mfds(F)
    kernel_ll(tab)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else None)
