"""22D for the slides: the southern LOFS map of psha_chile8/explore/A9/a9_lofs.py on the frozen catalogue, Aysén 1960
Mw 7.7 at its Centennial epicentre (western master fault), short captions, larger fonts, no alternative epicentres.
Run from psha_chile8/catalog with PYTHONPATH=.:.. in the psha_renta environment."""
import sys
from pathlib import Path

import cartopy.io.shapereader as shp
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import rasterio.windows
import shapely
import shapely.ops
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import ConnectionPatch
from obspy.imaging.beachball import beach

import classify as C
import palette as PAL

CAT = C.HERE / "frozen" / "2026-11-16e" / "catalog_2026-11-16e.csv"
BASE = C.REPO / "data" / "basemaps" / "basemap_chile_gray" / "basemap_gray.tif"
FAULTS = C.HERE.parent / "data" / "faults" / "faults_gem_extra_2026-11-15.shp"
OUT = Path(sys.argv[1])
BOX, MMIN, SIZE, LAB, K = (-76.0, -71.0, -48.2, -43.6), 3.0, (16.0, 13.0), (5.5, 5.0), 1.0
# Aysén 1960: the Centennial (EHB) epicentre instead of the ISC-GEM one of the catalogue (override A6)
MOVE = {"cl19600606055549": (-73.502, -45.700)}
SPLIT = "#e66101"
NEAR, ZMAX = 50.0, 60.0
CMAP = plt.get_cmap("viridis_r")
FS = 13


def size(mw, k=1.0):
    return k * 4 * 10 ** (0.5 * (np.asarray(mw, float) - 3))


def lofs():
    r = list(shp.Reader(str(FAULTS)).records())
    return ([q.geometry for q in r if "Liqui" in str(q.attributes["system"])],
            [q.geometry for q in r if "Liqui" not in str(q.attributes["system"])])


def events(box, mmin, lab):
    c = pd.read_csv(CAT, low_memory=False)
    for e, (lo, la) in MOVE.items():
        c.loc[c.event_id == e, ["lon", "lat"]] = lo, la
    c = c[c.lon.between(box[0] - 0.5, box[1] + 0.5) & c.lat.between(box[2] - 0.3, box[3] + 0.3) & (c.mw >= mmin)].copy()
    lf = shapely.ops.transform(lambda a, b: C.utm(np.asarray(a), np.asarray(b)), shapely.union_all(lofs()[0]))
    c["dl"] = shapely.distance(shapely.points(*C.utm(c.lon.to_numpy(), c.lat.to_numpy())), lf) / 1e3
    w = c[C.COLS].to_numpy()
    c["split"] = w.max(1) < 1 - 1e-9
    mech = c.strike1.notna()
    c["arc"] = (c.w_crustal > 0) & (c.sub_crustal == "arc")
    c["lab"] = c.arc & (c.dl <= NEAR) & ((c.mw >= lab[0]) | (mech & (c.mw >= lab[1]))) & \
        c.lon.between(*box[:2]) & c.lat.between(*box[2:])
    return c.sort_values("mw")


def caption(r):
    s = f"{r.time[:10]}  Mw {r.mw:.1f}"
    if np.isfinite(r.depth):
        s += f"\nz {r.depth:.0f} km"
    if r.split:
        s += "\n" + ", ".join(f"{n} {getattr(r, q):.2f}" for n, q in (("IF", "w_interface"), ("IS", "w_inslab"),
                                                                     ("CR", "w_crustal")) if getattr(r, q) > 0)
    return s


def draw(box=BOX, mmin=MMIN, size_in=SIZE, lab=LAB, k=K):
    PAL.apply(15)
    c = events(box, mmin, lab)
    fig, ax = plt.subplots(figsize=size_in)
    with rasterio.open(BASE) as src:
        win = rasterio.windows.from_bounds(box[0], box[2], box[1], box[3], src.transform)
        img = src.read(window=win, boundless=True)
    ax.imshow(np.moveaxis(img, 0, -1), extent=(box[0], box[1], box[2], box[3]), interpolation="bilinear", zorder=0)
    ins, out = lofs()
    for gs, col, lw, z in ((out, "0.35", 0.9, 1), (ins, "#7a1f1f", 1.8, 2)):
        for g in gs:
            for p in shapely.get_parts(g):
                ax.plot(*np.asarray(p.coords).T, color=col, lw=lw, zorder=z, solid_capstyle="round")
    o = c[~c.arc]
    ax.scatter(o.lon, o.lat, s=size(o.mw, k), c="0.45", edgecolors="0.15", linewidths=0.4, alpha=0.4, zorder=3)
    a = c[c.arc]
    z = a.depth.to_numpy(float)
    nd = ~np.isfinite(z)
    col = np.where(nd[:, None], (1.0, 1.0, 1.0, 1.0), CMAP(Normalize(0, ZMAX)(np.nan_to_num(z))))
    ec = np.where(a.split.to_numpy()[:, None], np.array(plt.matplotlib.colors.to_rgba(SPLIT)), (0.05, 0.05, 0.05, 1))
    lw = np.where(a.split | nd, 2.0, 0.6)
    ax.scatter(a.lon, a.lat, s=size(a.mw, k), c=col, edgecolors=ec, linewidths=lw, alpha=0.72, zorder=4)
    col = pd.Series(list(col), index=a.index)
    lab = c[c.lab].copy()
    pts = sorted((p[1], p[0]) for g in ins for q in shapely.get_parts(g) for p in q.coords)
    lab["side"] = np.where(lab.lon < np.interp(lab.lat, *zip(*pts)) - 0.05, 0, 1)
    ax.set_xlim(box[:2])
    ax.set_ylim(box[2:])
    ax.set_aspect(1 / np.cos(np.radians(np.mean(box[2:]))))
    fig.canvas.draw()
    pos = ax.get_position()
    W, H = fig.get_size_inches()
    bh = 0.55 / (H * pos.height)
    bw = bh * H * pos.height / (W * pos.width)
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
                ia.add_collection(beach((r.strike1, r.dip1, r.rake1), xy=(0, 0), width=2, linewidth=0.8,
                                        facecolor="#7a1f1f", edgecolor="k"))
            else:
                ia.scatter(0, 0, s=60, facecolor=col[r.Index], edgecolor=SPLIT if r.split else "k",
                           lw=2.0 if r.split or not np.isfinite(r.depth) else 0.7)
            tx = xb - 0.01 if side == 0 else xb + bw + 0.01
            ax.text(tx, yb, caption(r), transform=ax.transAxes, ha="right" if side == 0 else "left", va="center",
                    fontsize=FS, linespacing=1.15, clip_on=False)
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
    hs = [Line2D([], [], color="#7a1f1f", lw=2, label="LOFS traces"),
          Line2D([], [], color="0.35", lw=1.0, label="other faults"),
          Line2D([], [], ls="", marker="o", ms=11, mfc=CMAP(0.35), mec="k", mew=0.6, label="intra-arc, measured depth"),
          Line2D([], [], ls="", marker="o", ms=11, mfc="white", mec="k", mew=2.0, label="intra-arc, no measured depth"),
          Line2D([], [], ls="", marker="o", ms=11, mfc=CMAP(0.35), mec=SPLIT, mew=2.0, label="intra-arc, weight shared"),
          Line2D([], [], ls="", marker="o", ms=11, mfc="0.45", mec="0.15", alpha=0.6, label="other classes")]
    hs += [Line2D([], [], ls="", marker="o", ms=np.sqrt(size(m, k)), mfc="none", mec="k", label=f"Mw {m}") for m in (5, 6, 7)]
    leg = ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, -0.045), bbox_transform=ax.transAxes, ncol=3,
                    fontsize=12.5, frameon=False, columnspacing=1.2, handletextpad=0.4)
    leg.set_zorder(20)
    sm = plt.cm.ScalarMappable(norm=Normalize(0, ZMAX), cmap=CMAP)
    cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.022, pad=0.15, extend="max", shrink=0.45)
    cb.set_label("reported depth (km)")
    fig.savefig(OUT / "22D_lofs_south_events.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(len(lab), "labelled;", c[c.event_id.isin(MOVE)][["event_id", "lon", "lat", "dl"]].to_string())


if __name__ == "__main__":
    draw()
