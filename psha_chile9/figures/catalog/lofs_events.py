"""The Liquiñe–Ofqui event maps (topic 22 of the audit, C: whole system Mw >= 4, D: southern end Mw >= 3), ported
from psha_chile8/explore/A9/a9_lofs.py to the final catalogue (cat-23, Aysén 1960 Mw 7.7 at its Centennial epicentre
on the western master fault) and the house basemap. Intra-arc events in one transparent blue, the other classes grey,
labelled events with their mechanism (or a circle) and a caption of date and Mw, no depth or weight coding, legend
circles a little larger than the events. Writes figures/out/catalog/lofs_full.png and lofs_south.png (and PDF).
Run from the repository root with PYTHONPATH=src: python figures/catalog/lofs_events.py [lofs_full lofs_south]."""
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import rasterio.windows
import shapely
from matplotlib.lines import Line2D
from matplotlib.patches import ConnectionPatch

from psha9.common import plots as P
from psha9.common.plots import maps as M

FAULTS = P.ROOT / "data/raw/faults/faults_A_2026-11-22.shp"
BASE = P.ROOT / P.CFG["basemap_gray"]
MAPS = {"lofs_south": dict(box=(-76.0, -71.0, -48.2, -43.6), mmin=3.0, size_in=(16.0, 13.0), lab=(5.5, 5.0), k=1.0),
        "lofs_full": dict(box=(-76.0, -70.3, -48.2, -37.8), mmin=4.0, size_in=(16.0, 22.0), lab=(5.7, 5.2), k=0.7)}
LEG = 1.25
NEAR = 50.0
BLUE, EDGE, RED = "#2166ac", "#0b3d6b", "#7a1f1f"
FS = 13
AYSEN = "cl19600606055549"
W = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise"]


def size(mw, k=1.0):
    return k * 4 * 10 ** (0.5 * (np.asarray(mw, float) - 3))


def utm(lon, lat):
    q = M.UTM.transform_points(M.PC, np.asarray(lon, float), np.asarray(lat, float))
    return q[:, 0], q[:, 1]


def lofs():
    g = gpd.read_file(FAULTS)
    on = g.system.astype(str).str.contains("Liqui")
    return list(g.geometry[on]), list(g.geometry[~on])


def events(box, mmin, lab):
    c = P.events(mmin)
    c = c[c.lon.between(box[0] - 0.5, box[1] + 0.5) & c.lat.between(box[2] - 0.3, box[3] + 0.3)].copy()
    lf = shapely.transform(shapely.union_all(lofs()[0]), lambda a: np.c_[utm(a[:, 0], a[:, 1])])
    c["dl"] = shapely.distance(shapely.points(*utm(c.lon.to_numpy(), c.lat.to_numpy())), lf) / 1e3
    c["arc"] = (c.w_crustal > 0) & (c.sub_crustal == "arc")
    mech = c.strike1.notna()
    c["lab"] = c.arc & (c.dl <= NEAR) & ((c.mw >= lab[0]) | (mech & (c.mw >= lab[1]))) & \
        c.lon.between(*box[:2]) & c.lat.between(*box[2:])
    return c.sort_values("mw")


def caption(r):
    return f"{r.time[:10]}  Mw {r.mw:.1f}"


def draw(name, box, mmin, size_in, lab, k=1.0):
    P.apply(15)
    fs = FS if k == 1.0 else FS - 1
    c = events(box, mmin, lab)
    fig, ax = plt.subplots(figsize=size_in)
    with rasterio.open(BASE) as src:
        win = rasterio.windows.from_bounds(box[0], box[2], box[1], box[3], src.transform)
        img = src.read(window=win, boundless=True)
    ax.imshow(np.moveaxis(img, 0, -1), extent=(box[0], box[1], box[2], box[3]), interpolation="bilinear", zorder=0)
    ins, out = lofs()
    for gs, col, lw, z in ((out, "0.35", 0.9, 1), (ins, RED, 1.8, 2)):
        for g in gs:
            for p in shapely.get_parts(g):
                ax.plot(*np.asarray(p.coords).T, color=col, lw=lw, zorder=z, solid_capstyle="round")
    o = c[~c.arc]
    ax.scatter(o.lon, o.lat, s=size(o.mw, k), c="0.45", edgecolors="0.15", linewidths=0.4, alpha=0.4, zorder=3)
    a = c[c.arc]
    ax.scatter(a.lon, a.lat, s=size(a.mw, k), c=BLUE, edgecolors=EDGE, linewidths=0.6, alpha=0.55, zorder=4)
    lab = c[c.lab].copy()
    pts = sorted((p[1], p[0]) for g in ins for q in shapely.get_parts(g) for p in q.coords)
    lab["side"] = np.where(lab.lon < np.interp(lab.lat, *zip(*pts)) - 0.05, 0, 1)
    ax.set_xlim(box[:2])
    ax.set_ylim(box[2:])
    ax.set_aspect(1 / np.cos(np.radians(np.mean(box[2:]))))
    fig.canvas.draw()
    pos = ax.get_position()
    Wi, Hi = fig.get_size_inches()
    bh = 0.55 / (Hi * pos.height)
    bw = bh * Hi * pos.height / (Wi * pos.width)
    for side, y in lab.groupby("side"):
        y = y.sort_values("lat", ascending=False)
        ys = np.linspace(0.97, 0.03, len(y)) if len(y) > 1 else [(y.lat.iloc[0] - box[2]) / (box[3] - box[2])]
        xb = -0.13 if side == 0 else 1.04
        for r, yb in zip(y.itertuples(), ys):
            ax.add_artist(ConnectionPatch((r.lon, r.lat), (xb + (bw if side == 0 else 0), yb), "data", ax.transAxes,
                                          color="k", lw=0.7, shrinkA=np.sqrt(size(r.mw, k)) / 2 + 1, zorder=8))
            ia = ax.inset_axes([xb, yb - bh / 2, bw, bh])
            ia.set_axis_off()
            ia.set_xlim(-1.05, 1.05)
            ia.set_ylim(-1.05, 1.05)
            ia.set_aspect("equal")
            if np.isfinite(r.strike1):
                M.beach(ia, 0, 0, 2.0, (r.strike1, r.dip1, r.rake1), RED, alpha=1.0, ec="k", lw=0.8)
            else:
                ia.scatter(0, 0, s=60, facecolor=BLUE, edgecolor=EDGE, lw=0.7, alpha=0.7)
            tx = xb - 0.01 if side == 0 else xb + bw + 0.01
            ax.text(tx, yb, caption(r), transform=ax.transAxes, ha="right" if side == 0 else "left", va="center",
                    fontsize=fs, linespacing=1.15, clip_on=False)
    ax.xaxis.set_major_formatter(lambda v, _: f"{-v:.0f}° W")
    ax.yaxis.set_major_formatter(lambda v, _: f"{-v:.0f}° S")
    ax.tick_params(top=True, right=True, labeltop=True, labelleft=False, labelbottom=True)
    for s in ax.spines.values():
        s.set_visible(True)
    ax.set_title(f"Intra-arc events along the Liquiñe–Ofqui fault system, Mw ≥ {mmin:.0f}", pad=30)
    for v in ax.get_yticks():
        if box[2] < v < box[3]:
            ax.text(0.01, (v - box[2]) / (box[3] - box[2]), f"{-v:.0f}° S", transform=ax.transAxes, fontsize=13,
                    va="center", color="0.15", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7), zorder=11)
    hs = [Line2D([], [], color=RED, lw=2, label="LOFS traces"),
          Line2D([], [], ls="", marker="o", ms=11, mfc=BLUE, mec=EDGE, alpha=0.6, label="intra-arc events"),
          Line2D([], [], ls="", marker="o", ms=11, mfc="0.45", mec="0.15", alpha=0.6, label="other classes")]
    hs += [Line2D([], [], ls="", marker="o", ms=LEG * np.sqrt(size(m, k)), mfc="none", mec="k", label=f"Mw {m}") for m in (5, 6, 7)]
    leg = ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.045), bbox_transform=ax.transAxes, ncol=6,
                    fontsize=12.5, frameon=False, columnspacing=1.2, handletextpad=0.4, labelspacing=0.5 + 0.9 * k)
    leg.set_zorder(20)
    P.save(fig, "catalog", name)
    print(len(lab), "labelled;", c[c.event_id == AYSEN][["event_id", "lon", "lat", "dl"]].to_string(index=False))


if __name__ == "__main__":
    for name in sys.argv[1:] or MAPS:
        draw(name, **MAPS[name])
