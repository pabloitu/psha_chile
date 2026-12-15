"""Figures added on 9 Dec (sixth round), replotted from existing tables, caches and residual files (nothing is run).

Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/round6.py [tornado|subduction|dsz|single|bias|dist]
"""
import pickle
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from psha9.common import plots as P
from psha9.common.plots import FAMILY_COLOR, INK, apply, darkgrid, maps as M

OUT = Path(__file__).resolve().parents[1] / "figures"
ROOT = M.ROOT
P.CFG["runs"].update(classes="runs/catalog/cat-27", stats="runs/stats/stats-13", inslab="runs/inslab/is-06")
for d in ("", "stats", "inslab", "crustal"):
    sys.path.insert(0, str(ROOT / "figures" / d))

# plain names of the sensitivity levels and of their branches
FAM = {"interface": "Interface", "inslab": "In-slab", "crustal": "Crust"}
GSET = {"GMM-PROPOSED": "our GMM", "GMM-CSN_NGA": "CSN GMM", "GMM-GEM": "GEM GMM", "GMM-FIT": "best-fit GMM"}
AX = {("interface", "geometry"): "segments", ("interface", "rate model"): "plate budget",
      ("interface", "coupling χ"): "coupling", ("interface", "(a, b)"): "rate and b",
      ("interface", "(a, b) uncertainty"): "fit uncertainty", ("interface", "rate convention"): "declustering",
      ("interface", "Mmax pad"): "largest magnitude", ("interface", "source bottom"): "bottom depth",
      ("interface", "catalogue"): "catalog variants", ("interface", "rule H upper end"): "upper end of the budget fit",
      ("interface", "budget area"): "area of the plate budget", ("interface", "MFD shape"): "shape of the distribution",
      ("inslab", "(a, b) percentile"): "rate and b", ("inslab", "rate convention"): "declustering, rates",
      ("inslab", "spatial pattern"): "declustering, pattern", ("inslab", "uncertainty of the fits"): "fit uncertainty",
      ("inslab", "depth of the in-slab sources"): "under the interface", ("inslab", "hypocentres"): "depth slices",
      ("inslab", "lower zone limit"): "lower limit of the zone", ("inslab", "Mmax pad"): "largest magnitude",
      ("inslab", "catalogue"): "catalog variants", ("inslab", "MFD shape"): "shape of the distribution"}
BR = {"geo08": "plate budget", "master_own": "six segments", "z60_geo08": "60 km, plate budget", "mags": "earlier magnitudes",
      "ab_set": "three fits", "nb_p05": "5th", "nb_p95": "95th",
      "crop_from50": "not modeled", "layers_one": "one slice"}
REF = {"seismic": "seismicity", "full": "none", "ML": "best fit",
       "whole sequences": "", "three layers": "three slices", "all depths": "modeled"}


def tornado(site="La Serena", name="haz_tornado_plain", keep=2.0, ncol=10, size=15):
    """Sensitivity of the PGA at 475 yr at one site: the reduced tornado of psha9.hazard.figs (agreed style) on
    haz-08/tables/tornado.csv, with plain names for the levels and branches; the CSN's ground-motion sets in bold.
    Of the four ground-motion sets of the table, ours and the CSN's are drawn (the GEM and best-fit sets are left out)."""
    from psha9.hazard import figs as F
    d = pd.read_csv(ROOT / "runs/hazard/haz-08/tables/tornado.csv")
    d = d[(d.imt == "PGA") & (d.poe > 0.002) & (d.site == site)].copy()
    d["label"] = [BR.get(r) or (F.short(v) if k == "model" else F.SHORT.get(r, v)) for k, r, v in zip(d.kind, d.row, d.value)]
    d = d.rename(columns={"level": "axis", "total_pct": "combined_pct"})
    b = F.bars(d)
    b = b[~b.axis.isin(["GMM-GEM", "GMM-FIT"])]
    b = b[b.amax >= keep].sort_values("amax", ascending=False).head(ncol).reset_index(drop=True)
    lim = min(100.0, np.nanmax(np.abs(b[["lo", "hi"]].to_numpy())) * 1.25 + 3)
    clip = lambda v: float(np.clip(v, -lim, lim)) if np.isfinite(v) else 0.0
    apply(size=size)
    n = len(b)
    fig, ax = plt.subplots(figsize=(1.18 * n + 1.6, 6.0))
    for i, r in b.iterrows():
        c = F.COL[r.family]
        ax.plot([i, i], [clip(r.flo), clip(r.fhi)], color=c, lw=3, alpha=0.35, solid_capstyle="butt")
        ax.plot([i, i], [clip(r.lo), clip(r.hi)], color=c, lw=10, solid_capstyle="butt")
        q = d[(d.family == r.family) & (d.axis == r.axis)]
        m, st = q[q.kind != "set"], q[q.kind == "set"]
        ax.plot([i] * len(m), [clip(v) for v in m.combined_pct], "o", ms=4.5, color="k", zorder=5)
        ax.plot([i] * len(st), [clip(v) for v in st.combined_pct], "D", ms=7.5, mfc="none", mec="0.1", mew=1.0, zorder=6)
        ref = F.REF.get((r.family, r.axis))
        ref = REF.get(ref, ref)
        pts = [(clip(v), l) for v, l in zip(m.combined_pct, m.label)]
        if ref is not None:
            ax.plot(i, 0, "o", ms=4.5, color="k", zorder=5)
            pts += [(0.0, ref)] if ref else []
        pts.sort(key=lambda x: x[0])
        gap, p = 2 * lim / 24, []
        for y, _ in pts:
            p.append(y if not p else max(y, p[-1] + gap))
        for (y, l), py in zip(pts, p):
            ax.annotate(l, (i, y), xytext=(i + 0.2, py), textcoords="data", ha="left", va="center", fontsize=size - 4,
                        color="0.15", arrowprops=dict(arrowstyle="-", color="0.45", lw=0.6, shrinkA=0, shrinkB=2))
    ax.axhline(0, color="k", lw=0.8)
    ax.axhspan(-5, 5, color="0.5", alpha=0.15, lw=0)
    ax.set(ylim=(-lim, lim), xlim=(-0.6, n - 0.1))
    ax.set_xticks(range(n))
    lab = [f"{FAM[f]}\n{GSET.get(a) or AX.get((f, a), a)}" for f, a in zip(b.family, b.axis)]
    ax.set_xticklabels(lab, rotation=25, ha="right", rotation_mode="anchor", fontsize=size - 0.5, linespacing=1.1)
    for t, a in zip(ax.get_xticklabels(), b.axis):
        t.set_fontweight("bold" if a == "GMM-CSN_NGA" else "normal")
    ax.set_ylabel("Change of the PGA at 475 yr (%)")
    darkgrid(ax)
    ax.grid(False, axis="x")
    ax.text(0.99, 0.98, site, transform=ax.transAxes, ha="right", va="top", fontsize=size + 4)
    hs = [Line2D([], [], color=F.COL[f], lw=8, label=FAM[f]) for f in ("interface", "inslab")] + [
        Line2D([], [], color="0.4", lw=3, alpha=0.35, label="Within its own source type"),
        Line2D([], [], marker="o", color="k", ls="", ms=4.5, label="Each alternative"),
        Line2D([], [], marker="D", mfc="none", mec="0.1", mew=1.0, ls="", ms=7, label="Average of the alternatives")]
    fig.legend(handles=hs, loc="lower center", ncol=5, frameon=False, fontsize=size - 2.5, columnspacing=1.6)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.985, bottom=0.27)
    fig.savefig(OUT / f"{name}.png", dpi=220, facecolor="white")
    plt.close(fig)
    print(site, len(F.bars(d)), "levels in the table,", n, "shown")
    print(b[["family", "axis", "lo", "hi", "amax"]].round(1).to_string())


def subduction(size=12):
    """The two subduction sources as two map figures of the same extent: the interface surface of the full margin
    (data-09 footprint, trench to 50 km; src_interface.png) and the in-slab smoothed seismicity, all classes summed
    (is-06 pattern, the last panel of registry figure 58; src_inslab.png)."""
    import geopandas as gpd
    from is_common import EXT, rates, mesh
    lim = (-5.5, -1.0)
    p, n5 = rates()
    apply(size=size)
    w, h = M.panel_size(EXT, 2.25)
    W, H, x0 = w + 0.6, h + 0.95, 0.5
    fp = gpd.read_file(P.run("data") / "interface_footprints.geojson")
    fp = fp[(fp.segment == "margin") & (fp.bottom == 50)].geometry
    col = FAMILY_COLOR["interface"]
    for i, (name, t) in enumerate([("src_interface", "Interface\none surface, the full margin"),
                                   ("src_inslab", "In-slab\nsmoothed seismicity, all classes")]):
        fig = plt.figure(figsize=(W, H))
        ax = M.domain_map(fig, ([x0 / W, 0.72 / H, w / W, h / H],), EXT, labels="left", fs=size - 2, trench=True)
        if i == 0:
            ax.add_geometries(fp, M.PC, fc=col, ec=col, lw=0.8, alpha=0.6, zorder=3)
            fig.text((x0 + w / 2) / W, 0.34 / H, "Trench to 50 km depth", ha="center", va="center", fontsize=size - 2, color=INK)
        else:
            v = n5["all"].to_numpy()
            k = v > 0
            mesh(ax, p.lon.to_numpy()[k], p.lat.to_numpy()[k], np.log10(v[k]), M.PC, fade=(0.15, 0.95), cmap="magma",
                 vmin=lim[0], vmax=lim[1], zorder=3, rasterized=True)
            cax = fig.add_axes([(x0 + 0.1) / W, 0.3 / H, (w - 0.2) / W, 0.08 / H])
            cb = fig.colorbar(plt.cm.ScalarMappable(mc.Normalize(*lim), "magma"), cax=cax, orientation="horizontal")
            cb.set_label("log$_{10}$ N($M_\\mathrm{w}$ ≥ 5) per cell and year", fontsize=size - 2)
            cb.ax.tick_params(labelsize=size - 2.5, length=0)
            cb.outline.set_visible(False)
        ax.text(0.04, 0.985, t, transform=ax.transAxes, va="top", fontsize=size - 0.5, zorder=7, linespacing=1.3,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=2))
        fig.savefig(OUT / f"{name}.png", dpi=300, facecolor="white")
        plt.close(fig)


def dsz(lats=(-20.5, -22.5), half=10.0, xl=(-30.0, 345.0), zmax=165.0, size=13):
    """The double seismic zone in the in-slab sources: trench-normal sections with the projection, slab and relief of
    registry figure 37 (figures/stats/inslab_sections.py), from the trench, a swath of ±half km (at ±50 km the two
    bands merge). In-slab events of the depth set (stats-13) faded by weight; interface events of cat-27 and the
    interface surface (slab top down to 50 km); the three depth slices of the is-06 cells, the line width the weight."""
    import geopandas as gpd
    import rasterio
    import shapely
    import inslab_sections as IS
    from psha9.stats.run import S
    ev = pd.read_csv(IS.ST / "depth_events.csv", low_memory=False)
    ev = ev[(ev.source == S["depth"]["set"]) & (ev.w >= 0.05)].sort_values("w")
    ct = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False, usecols=["lon", "lat", "depth", "w_interface"])
    ct = ct[ct.w_interface >= 0.5]
    cells = pd.read_csv(P.run("inslab") / "tables" / "depth_cells.csv")
    _, ftop = IS.slab("dep")
    tr = gpd.read_file(ROOT / P.CFG["outlines"]["trench"]).geometry
    line = shapely.line_merge(shapely.union_all(tr))
    line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
    topo = rasterio.open(IS.TOPO)
    red, blue = FAMILY_COLOR["in-slab"], FAMILY_COLOR["interface"]
    yb = -8 * IS.EXAG - 4
    apply(size=size)
    fig, axs = plt.subplots(1, len(lats), figsize=(11.6, 3.75), sharey=True)
    for ax, lat in zip(axs, lats):
        pr = IS.profile(line, lat)
        darkgrid(ax, minor=False)
        s = np.arange(xl[0], xl[1] + 1, 2.5)
        lo, la = IS.unproject(s, s * 0, pr)
        zt = ftop(np.c_[la, lo])
        r = np.array([q[0] for q in topo.sample(zip(lo, la))], float) / 1e3
        d = -np.where(r > 0, r * IS.EXAG, r)
        ax.fill_between(s, 0, d, where=d > 0, color="#a9cce3", lw=0, zorder=1)
        ax.fill_between(s, d, 0, where=d < 0, color="0.55", lw=0, zorder=1)
        ax.plot(s, d, color="0.3", lw=0.5, zorder=2)
        coast = s[np.argmax((r > 0) & (s > 0))]
        u, v = IS.project(ev.lon.to_numpy(), ev.lat.to_numpy(), pr)
        k = np.abs(v) <= half
        rgba = mc.to_rgba_array([red] * int(k.sum()))
        rgba[:, 3] = 0.15 + 0.55 * ev.w.to_numpy()[k]
        ax.scatter(u[k], ev.z.to_numpy()[k], s=5, c=rgba, lw=0, zorder=2.8, rasterized=True)
        u, v = IS.project(ct.lon.to_numpy(), ct.lat.to_numpy(), pr)
        k = np.abs(v) <= half
        ax.scatter(u[k], ct.depth.to_numpy()[k], s=9, color=blue, alpha=0.7, lw=0, zorder=2.9)
        ax.plot(s, zt, color="k", lw=1.2, zorder=3)
        m = (s >= 0) & (zt <= 50)
        ax.plot(s[m], zt[m], color=blue, lw=4.5, solid_capstyle="butt", zorder=3.5)
        cu, cv = IS.project(cells.lon.to_numpy(), cells.lat.to_numpy(), pr)
        k = (np.abs(cv) <= IS.CELL_STRIP) & (cu >= xl[0]) & (cu <= xl[1] + 20)
        j = np.argsort(cu[k])
        x, c = cu[k][j], cells[k].iloc[j]
        ax.fill_between(x, c.usd, c.lsd, color=IS.ZONE, alpha=0.2, lw=0, zorder=2.5)
        for l in range(3):
            w, hh = c[f"w{l + 1}"].to_numpy(), c[f"h{l + 1}"].to_numpy()
            for q in range(len(x) - 1):
                ax.plot(x[q:q + 2], hh[q:q + 2], color=IS.LAYER[l], lw=0.5 + 5 * w[q:q + 2].mean(), solid_capstyle="butt", zorder=4)
        for xx, t in ((0, "trench"), (coast, "coast")):
            ax.axvline(xx, color="0.3", lw=0.6, zorder=3)
            ax.text(xx + 3, yb + 3, t, fontsize=size - 3.5, va="top", color="0.2")
        ax.set(xlim=xl, ylim=(zmax, yb), xlabel="Distance from the trench (km)")
        ax.set_yticks([0, 50, 100, 150])
        ax.set_aspect(1)
        ax.text(0.985, 0.06, f"{-lat:g}° S", transform=ax.transAxes, ha="right", va="bottom", fontsize=size + 1)
        mm = (c.top > 70) & (c.top < 130)
        print(lat, "coast at", coast, "km; weights", c.loc[mm, ["w1", "w2", "w3"]].mean().round(2).tolist(), "slices below the top (km)",
              [round(float((c.loc[mm, f"h{l}"] - c.loc[mm, "top"]).mean()), 1) for l in (1, 2, 3)])
    axs[0].set_ylabel("Depth (km)")
    hs = [Line2D([], [], ls="", marker="o", ms=4, color=red, label="In-slab events"),
          Line2D([], [], color=blue, lw=4.5, marker="o", ms=4, label="Interface: source and events"), Line2D([], [], color="k", lw=1.2, label="Slab2 top"),
          *[Line2D([], [], color=IS.LAYER[l], lw=3, label=f"Slice {l + 1}") for l in range(3)]]
    fig.legend(handles=hs, loc="lower center", ncol=6, frameon=False, fontsize=size - 2, columnspacing=1.3)
    fig.subplots_adjust(left=0.06, right=0.995, top=0.99, bottom=0.25, wspace=0.03)
    fig.savefig(OUT / "is_dsz_slices.png", dpi=300, facecolor="white")
    plt.close(fig)


def dsz_cats(half=10.0, xl=(140.0, 340.0), zl=(55.0, 165.0), size=12):
    """The double seismic zone in two catalogs, one figure per latitude (20.5 and 22.5° S): the sections of dsz zoomed
    on the slab, rows the Potin depths of our catalog and the Riedel-Hornig catalog (depth set of stats-13, in-slab
    weight >= 0.05), columns all events, Mw >= 4 and Mw >= 4.5 (magnitudes of the run's table; most small Potin events
    have none and appear only in the first column). Slab2 top and the three slices of is-06 for reference."""
    import geopandas as gpd
    import shapely
    import inslab_sections as IS
    ev = pd.read_csv(IS.ST / "depth_events.csv", low_memory=False)
    ev = ev[ev.w >= 0.05]
    cells = pd.read_csv(P.run("inslab") / "tables" / "depth_cells.csv")
    _, ftop = IS.slab("dep")
    tr = gpd.read_file(ROOT / P.CFG["outlines"]["trench"]).geometry
    line = shapely.line_merge(shapely.union_all(tr))
    line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
    rows = [("Potin et al., in our catalog", ev[(ev.source == "catalogue") & (ev.depth_src == "potin")], "#e0641e"),
            ("Riedel-Hornig et al.", ev[ev.source == "rh"], "#2166ac")]
    cuts = [("all events", None), ("$M_\\mathrm{w}$ ≥ 4", 3.95), ("$M_\\mathrm{w}$ ≥ 4.5", 4.45)]
    apply(size=size)
    for lat in (-20.5, -22.5):
        pr = IS.profile(line, lat)
        s = np.arange(xl[0] - 10, xl[1] + 11, 2.5)
        lo, la = IS.unproject(s, s * 0, pr)
        zt = ftop(np.c_[la, lo])
        cu, cv = IS.project(cells.lon.to_numpy(), cells.lat.to_numpy(), pr)
        k = (np.abs(cv) <= IS.CELL_STRIP) & (cu >= xl[0] - 20) & (cu <= xl[1] + 20)
        j = np.argsort(cu[k])
        cx, c = cu[k][j], cells[k].iloc[j]
        fig, axs = plt.subplots(2, 3, figsize=(11.6, 4.9), sharex=True, sharey=True)
        for i, (name, e, col) in enumerate(rows):
            u, v = IS.project(e.lon.to_numpy(), e.lat.to_numpy(), pr)
            near = (np.abs(v) <= half) & (u >= xl[0]) & (u <= xl[1])
            for jx, (tag, m0) in enumerate(cuts):
                ax = axs[i, jx]
                darkgrid(ax, minor=False)
                kk = near & ((e.mw.to_numpy() >= m0) if m0 else True)
                ax.scatter(u[kk], e.z.to_numpy()[kk], s=6 if m0 is None else 16, color=col, alpha=0.45 if m0 is None else 0.8, lw=0, zorder=3,
                           rasterized=True)
                ax.plot(s, zt, color="k", lw=1.2, zorder=2.5)
                for l in range(3):
                    ax.plot(cx, c[f"h{l + 1}"], color=IS.LAYER[l], lw=0.9, zorder=2.6)
                ax.set(xlim=xl, ylim=zl[::-1])
                ax.set_aspect(1)
                ax.set_yticks([75, 100, 125, 150])
                ax.text(0.03, 0.06, f"{int(kk.sum())} events", transform=ax.transAxes, fontsize=size - 2.5, color="0.2")
                if i == 0:
                    ax.set_title(tag, fontsize=size)
                if jx == 0:
                    ax.set_ylabel("Depth (km)")
                    ax.text(0.97, 0.94, name, transform=ax.transAxes, ha="right", va="top", fontsize=size - 1.5, color=col, fontweight="bold")
                if i == 1:
                    ax.set_xlabel("Distance from the trench (km)")
                print(lat, name, tag, int(kk.sum()))
        hs = [Line2D([], [], color="k", lw=1.2, label="Slab2 top"), *[Line2D([], [], color=IS.LAYER[l], lw=1.5, label=f"Slice {l + 1} of the sources") for l in range(3)]]
        fig.legend(handles=hs, loc="lower center", ncol=4, frameon=False, fontsize=size - 2, columnspacing=1.6)
        fig.subplots_adjust(left=0.06, right=0.995, top=0.94, bottom=0.17, wspace=0.03, hspace=0.06)
        fig.savefig(OUT / f"is_dsz_cats_{-lat:g}S.png".replace(".5S", "5S"), dpi=250, facecolor="white")
        plt.close(fig)


def single(size=13):
    """Liquiñe–Ofqui region: the single faults of the two fault databases against the seismicity, on one axes. From the
    caches of registry figure 56 BN (figures/crustal/lofs_single.py, cr-21): per database the branches without Mmax
    margin of one shape, the truncated Gutenberg-Richter of each fault (al2 of psha9.crustal.faults.shape), the line
    the seismic share of the slip 0.8 and the band 0.6 to 1. The longest single fault of each database and its Mmax
    are read from psha9.crustal.faults.load; the slip it would need for Mw 7.7 is printed (m0 / (mu L W))."""
    import cr_common as K
    F, J = K.F, K.J
    Mc, cum, cumf, pos = K.M, K.cum, K.cumf, K.pos
    L = K.lofs()
    fit, obs, te, ev = L["fit"], L["obs"], L["te"], L["events"]
    B = pickle.load(open(K.CACHE.with_name(f"single_{K.RUN.name}.pkl"), "rb"))
    psi = np.array([p for p, z, k in F.BR])
    tg = np.array([k == "al2" for p, z, k in F.BR])
    mf = Mc >= 5.95
    arc = K.ARC
    look = {"A": ("#e0641e", "SARA database"), "B": ("#2166ac", "CSN database")}
    cm = lambda v, m: float(cum(v)[np.argmin(np.abs(Mc - m))])
    apply(size=size)
    fig, ax = plt.subplots(figsize=(6.0, 4.9))
    hs = []
    for i, (db, (col, lab)) in enumerate(look.items()):
        al = B[(db, 0.0)][tg]
        ps = np.array([cumf(v) for v in al])
        ax.fill_between(Mc[mf], np.fmax(ps.min(0), 1e-7)[mf], pos(ps.max(0))[mf], color=col, alpha=0.3, lw=0, zorder=3)
        ax.plot(Mc[mf], pos(cumf(al[psi[tg] == 0.8][0]))[mf], color=col, lw=2.4, zorder=6)
        hs += [(plt.Rectangle((0, 0), 1, 1, fc=col, alpha=0.3, ec=col, lw=2.4), f"{lab}, single faults")]
        q, _ = F.load(db, pad=0.0)
        q = q[J.unit_masks(q)["lofs"]]
        j = q.L.idxmax()
        mm = float(q.mmax20.max())
        ax.axvline(mm, ymax=0.58, color=col, lw=1.2, ls=(0, (4, 2)), zorder=4)
        ax.text(8.25, 1.3 / 3.2 ** i, f"{lab.split()[0]}: longest fault {q.L.max():.0f} km, $M_\\mathrm{{w}}$ {mm:.1f}", color=col,
                ha="right", va="center", fontsize=size - 2.5, zorder=9)
        W = 20.0
        need = lambda m, L_: float(F.m0(m) / (F.MU * L_ * 1e3 * W * 1e3))
        print(db, "slip for Mw 7.7 on the longest fault", round(need(7.7, q.L.max()), 2), "m; for its own Mmax", round(need(mm, q.L.max()), 2),
              "m; last filled bin", Mc[(al > 0).any(0)].max())
        print(db, "N(>=6) at 0.8", round(cm(al[psi[tg] == 0.8][0], 6.0), 3), "over the seismic shares", [round(cm(v, 6.0), 3) for v in al],
              "| faults in the region", len(q), "longest", round(q.L.max(), 1), "km with Mmax", q.mmax20[j], "| largest Mmax", mm, "on L",
              round(q.L[q.mmax20.idxmax()], 1), "| faults longer than 100 km", int((q.L > 100).sum()), "median L", round(q.L.median(), 1))
    ax.plot(Mc, pos(cum(fit)), ":", color=arc, lw=1.8, zorder=5)
    k = obs > 0
    ax.plot(Mc[k], cum(obs)[k], "o", ms=5.5, color=arc, mec="white", mew=0.5, zorder=8)
    ax.annotate("$M_\\mathrm{w}$ 7.7 in the record", (7.7, cum(obs)[k][-1]), xytext=(7.55, 0.06), fontsize=size - 2.5, color=INK,
                ha="center", arrowprops=dict(arrowstyle="-", color="0.3", lw=0.8, shrinkB=4), zorder=9)
    darkgrid(ax)
    ax.set(yscale="log", ylim=(1e-5, 3), xlim=(4.9, 8.3), xlabel=r"$M_\mathrm{w}$", ylabel=r"Events per year, $\geq M_\mathrm{w}$")
    hs += [(Line2D([], [], color=arc, ls=":", lw=1.8), "Catalog fit"), (Line2D([], [], ls="", marker="o", ms=5.5, color=arc, mec="white"), "Observed")]
    fig.legend([h for h, _ in hs], [t for _, t in hs], loc="lower center", ncol=2, fontsize=size - 2.5, frameon=False, columnspacing=1.6)
    fig.subplots_adjust(left=0.15, right=0.98, top=0.98, bottom=0.27)
    fig.savefig(OUT / "flt_single_mfd.png", dpi=300, facecolor="white")
    plt.close(fig)
    print("fit N(>=6)", round(cm(fit, 6.0), 3), "N(>=7)", round(cm(fit, 7.0), 4), "largest observed bin", Mc[k].max())


NAME = {"P20_SA": "Parker 2020", "AG20_SAM": "Abrahamson & Gülerce 2020", "Z16": "Zhao 2016", "K20_SAM": "Kuehn 2020",
        "M17": "Montalva 2017", "Y97": "Youngs 1997", "I17": "Idini 2017"}
GM = ROOT / "runs/gmm/gmm-03"


def bias(size=13):
    """Bias on the large events per model as in figs/other.py gmm_bias, with the mean residual of every event behind
    each marker as a transparent cloud (gmm-03 residuals, stats.csv; p_best of trials/gmm_sets/screened_boot.csv)."""
    apply(size=size)
    s = pd.read_csv(GM / "stats.csv")
    b = pd.read_csv(ROOT / "trials/gmm_sets/screened_boot.csv")
    mw = pd.read_csv(GM / "records.csv", usecols=["event_id", "mw"]).drop_duplicates("event_id").set_index("event_id").mw
    sets = {"interface": ("m65", 6.5, "Interface, $M_\\mathrm{w} \\geq 6.5$", ["P20_SA", "AG20_SAM", "Z16"]),
            "inslab": ("m60", 6.0, "In-slab, $M_\\mathrm{w} \\geq 6.0$", ["P20_SA", "Z16"])}
    fam = {"interface": FAMILY_COLOR["interface"], "inslab": FAMILY_COLOR["in-slab"]}
    mk = {"PGA": "o", "SA(0.2)": "s", "SA(1.0)": "^"}
    rng = np.random.default_rng(0)
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 4.6), sharex=True)
    for ax, (cls, (sub, m0, tag, keep)) in zip(axs, sets.items()):
        r = pd.read_csv(GM / f"residuals_{cls}.csv.gz", usecols=["event_id", "gmm", "imt", "r"])
        r = r[r.gmm.isin(NAME) & r.imt.isin(mk) & (r.event_id.map(mw) >= m0 - 1e-6)]
        e = r.groupby(["gmm", "imt", "event_id"]).r.mean()
        pb = b[(b.cls == cls) & (b.subset == sub)].set_index("gmm").p_best
        ks = keep + sorted([k for k in NAME if k not in keep], key=lambda k: -pb[k])
        n = int(b[(b.cls == cls) & (b.subset == sub)].n_ev.iloc[0])
        print(cls, "events in the cloud", e.loc[(keep[0], "PGA")].size, "stats n_ev", n)
        for i, k in enumerate(ks):
            y = len(ks) - 1 - i
            c = fam[cls] if k in keep else "0.5"
            for j, (imt, m) in enumerate(mk.items()):
                yy = y + 0.24 * (1 - j)
                x = e.loc[(k, imt)].to_numpy()
                ax.scatter(x, yy + rng.uniform(-0.07, 0.07, x.size), s=10, marker=m, color=c, alpha=0.24, lw=0, zorder=2)
                q = s[(s.cls == cls) & (s.subset == sub) & (s.gmm == k) & (s.imt == imt)].iloc[0]
                ax.errorbar(q.bias, yy, xerr=1.645 * q.bias_se, color=c, marker=m, ms=6.5, lw=1.6, capsize=0, mec="white",
                            mew=0.7, zorder=4)
            ax.text(1.02, y, f"{pb[k]:.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=size - 2,
                    color=INK if k in keep else "0.45")
        ax.text(1.02, len(ks) - 0.35, "$p_\\mathrm{best}$", transform=ax.get_yaxis_transform(), va="center", fontsize=size - 2)
        ax.axvline(0, color=INK, lw=0.9)
        ax.set_yticks(range(len(ks)), [NAME[k] for k in ks[::-1]])
        ax.set(xlim=(-1.9, 1.9), ylim=(-1.4, len(ks) - 0.1))
        ax.set_xlabel("ln(observed / predicted)")
        ax.tick_params(axis="y", length=0)
        ax.text(0.03, 0.035, f"{tag}, {n} events", transform=ax.transAxes, fontsize=size - 1.5)
        darkgrid(ax, minor=False)
        ax.grid(False, axis="y")
    hs = [Line2D([], [], ls="", marker=m, ms=6.5, color="0.3", label=k.replace(")", " s)")) for k, m in mk.items()]
    hs += [Line2D([], [], color="0.3", lw=1.6, marker="o", ms=6.5, mec="white", label="Bias, 90 % interval (positive: model too low)"),
           Line2D([], [], ls="", marker="o", ms=4, color="0.3", alpha=0.3, label="Each event")]
    fig.legend(handles=hs, loc="lower center", ncol=5, fontsize=size - 2, columnspacing=1.5, handletextpad=0.3)
    fig.subplots_adjust(left=0.215, right=0.95, top=0.98, bottom=0.25, wspace=0.9)
    fig.savefig(OUT / "gm_bias_large.png", dpi=300)
    plt.close(fig)


def dist(cls="inslab", models=("M17", "P20_SA", "Z16"), size=13):
    """PGA residuals of every record against distance, one panel per model: the records as a transparent cloud, the
    bias per distance bin with its 90 % interval on top (gmm-03 residuals; bins of figs/other.py m17). In-slab:
    hypocentral distance; interface: rupture distance."""
    from psha9.gmm import residuals as R
    apply(size=size)
    xk = "rhypo" if cls == "inslab" else "rrup"
    d = pd.read_csv(GM / "records.csv", usecols=["record_id", xk])
    r = pd.read_csv(GM / f"residuals_{cls}.csv.gz", usecols=["record_id", "event_id", "gmm", "imt", "r"])
    r = r[(r.imt == "PGA") & r.gmm.isin(models)].merge(d, on="record_id")
    s = pd.read_csv(GM / "stats.csv")
    s = s[(s.cls == cls) & (s.imt == "PGA")].set_index(["gmm", "subset"])
    edges = [30, 60, 80, 100, 150, 200, 300]
    c = FAMILY_COLOR["in-slab" if cls == "inslab" else "interface"]
    big = "m60" if cls == "inslab" else "m65"
    fig, axs = plt.subplots(1, len(models), figsize=(4.1 * len(models) + 0.6, 4.3), sharey=True)
    for ax, k in zip(axs, models):
        f = r[r.gmm == k]
        ax.scatter(f[xk], f.r, s=4, color="0.25", alpha=0.11, lw=0, zorder=2, rasterized=True)
        xs, ys, es = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            g = f[(f[xk] >= lo) & (f[xk] < hi)]
            bb, se = R.bias(g.r.to_numpy(), g.event_id.to_numpy())[:2]
            xs.append(np.sqrt(lo * hi))
            ys.append(bb)
            es.append(1.645 * se)
        ax.errorbar(xs, ys, es, color=c, marker="o", ms=8, lw=2.6, capsize=0, mec="white", mew=0.8, zorder=5)
        ax.axhline(0, color=INK, lw=1.0, zorder=3)
        ax.set(xscale="log", xlim=(29, 320), ylim=(-2.6, 2.6))
        ax.set_xticks([30, 50, 100, 200, 300], ["30", "50", "100", "200", "300"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel("Hypocentral distance (km)" if cls == "inslab" else "Rupture distance (km)")
        darkgrid(ax)
        ax.text(0.04, 0.96, NAME[k], transform=ax.transAxes, va="top", fontsize=size + 1, fontweight="bold")
        ax.text(0.04, 0.045, f"all events {s.bias[(k, 'all')]:+.2f}, large events {s.bias[(k, big)]:+.2f}",
                transform=ax.transAxes, fontsize=size - 2.5, color="0.2", bbox=dict(fc="white", ec="none", alpha=0.75, pad=1.5))
        print(cls, k, "bias per bin", np.round(ys, 2), "all", round(s.bias[(k, "all")], 2), big, round(s.bias[(k, big)], 2),
              "records", len(f), "events", f.event_id.nunique())
    axs[0].set_ylabel("ln(observed / predicted), PGA")
    hs = [Line2D([], [], ls="", marker="o", ms=4, color="0.25", alpha=0.35, label="Each record"),
          Line2D([], [], color=c, lw=2.6, marker="o", ms=8, mec="white", label="Bias per distance bin, 90 % interval")]
    fig.legend(handles=hs, loc="lower center", ncol=2, fontsize=size - 2, frameon=False)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.98, bottom=0.26, wspace=0.05)
    fig.savefig(OUT / f"gm_dist_{cls}.png", dpi=250)
    plt.close(fig)


if __name__ == "__main__":
    import matplotlib.ticker  # noqa: F401
    for f in (sys.argv[1:] or ["tornado", "subduction", "dsz", "single", "bias", "dist"]):
        if f == "tornado":
            tornado()
            tornado("Concepción", "haz_tornado_concepcion")
        elif f == "dist":
            dist()
            dist("interface", ("M17", "P20_SA", "AG20_SAM", "Z16"))
        else:
            globals()[f]()
