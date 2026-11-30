"""The in-slab depth model on trench-normal sections (topics 37 AH north, AI south: psha_chile8 model/inslab/figs.py
sections_layers on the STATS run, page width; restyled, Pablo 29 Nov): a map of the sections as translucent swaths
with the trench and the Slab2 top at 50, 100 and 200 km, and per section, on the darkgrid with the relief above (land
× 3, sea floor at true depth, from the basemap's merged GEBCO tile, as trials/sections_topo), the catalogue events of
the depth set within ±50 km of the line as dots in the colour of their in-slab sub-class, faded by their in-slab
weight (style A of the 29 Nov trial sheet), the Slab2 plate, the zone (slab top to the lower seismogenic depth of
the run's cells within ±7 km of the line), the three slice hypocentres as lines whose width is the slice weight, the
single layer of the tornado row (top plus the fraction of the thickness, D-IS-05), and above the relief the in-slab
shallow and intermediate bands, split where the slab top passes shallow_top of config/catalog.yaml. Pablo, 29 Nov:
no interface bar (its 60 km end is the classification band, not a source), the zone not red, the slices in a palette
apart from the class reds and the zone, only one one-layer line. The latitudes are the psha_chile8 sets. The
projection is the pituPLOTS one (azimuthal equidistant frame on the trench point, azimuth normal to the trench
smoothed over ±150 km, where pituPLOTS used ±30 km: the 2026-11-21 trench line is coarse and the psha_chile8
sections B-F of the south set converged), written here since psha9 has no section helpers.
Run: python inslab_sections.py [north|south]."""
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
import yaml
from pyproj import CRS, Geod, Transformer
from scipy.interpolate import RegularGridInterpolator
import rasterio

from stats_common import ST, save

from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.stats.run import S

SETS = {"north": [-19.0, -21.0, -23.0, -25.0, -27.0, -29.0, -31.0, -32.5], "south": [-33.5, -34.5, -35.5, -36.5, -37.5, -38.5, -40.0, -42.0]}
STRIP, CELL_STRIP, X0, X1, ZMAX = 50.0, 7.0, -60.0, 400.0, 220.0
LAYER = ["#e6a100", "#1b9e77", "#7570b3"]
ZONE, SWATH = "#5b8fbf", "#d62728"
SUB = {"intraslab_shallow": P.CLASS_COLOR["intraslab_shallow"], "intraslab_intermediate": P.CLASS_COLOR["intraslab_intermediate"],
       "deep_focus": P.CLASS_COLOR["deep_focus"]}
TOPO = P.ROOT / "data/raw/basemaps/basemap_chile_2026-11-21/project/merged.tif"
EXAG = 3.0
CAT = yaml.safe_load((P.ROOT / "config" / "catalog.yaml").read_text())["classify"]
GEOD = Geod(ellps="WGS84")


def slab(k):
    g = pd.read_csv(P.ROOT / CAT["slab"].format(k=k), names=["lon", "lat", "z"])
    g["lon"] = g.lon - 360
    q = g.pivot(index="lat", columns="lon", values="z")
    v = q.to_numpy(float) * (-1 if k == "dep" else 1)
    return q, RegularGridInterpolator((q.index.to_numpy(), q.columns.to_numpy()), v, bounds_error=False, fill_value=np.nan)


def profile(line, lat, smooth=150.0):
    """(lon0, lat0, azimuth) of the trench-normal section at this latitude, azimuth towards the continent."""
    c = np.asarray(line.coords)[:, :2]
    s = np.r_[0, np.cumsum(GEOD.inv(c[:-1, 0], c[:-1, 1], c[1:, 0], c[1:, 1])[2] / 1000)]
    f = np.linspace(0, s[-1], max(int(s[-1] / 2), 50))
    lo, la = np.interp(f, s, c[:, 0]), np.interp(f, s, c[:, 1])
    j = int(np.abs(la - lat).argmin())
    i0, i1 = np.searchsorted(f, [f[j] - smooth, f[j] + smooth])
    i1 = min(i1, f.size - 1)
    az = GEOD.inv(lo[i0], la[i0], lo[i1], la[i1])[0]
    to = GEOD.inv(lo[j], la[j], -60.0, -30.0)[0]
    az += 90 if np.cos(np.deg2rad(to - az - 90)) >= 0 else -90
    return lo[j], la[j], az % 360


def frame(p):
    t = Transformer.from_crs("EPSG:4326", CRS.from_proj4(f"+proj=aeqd +lat_0={p[1]} +lon_0={p[0]} +datum=WGS84 +units=km"), always_xy=True)
    return t, np.sin(np.deg2rad(p[2])), np.cos(np.deg2rad(p[2]))


def project(lon, lat, p):
    t, ux, uy = frame(p)
    e, n = t.transform(np.asarray(lon, float), np.asarray(lat, float))
    return e * ux + n * uy, -e * uy + n * ux


def unproject(x, y, p):
    t, ux, uy = frame(p)
    x, y = np.asarray(x, float), np.asarray(y, float)
    return t.transform(x * ux - y * uy, x * uy + y * ux, direction="INVERSE")


def main(key):
    lats = SETS[key]
    ev = pd.read_csv(ST / "depth_events.csv", low_memory=False)
    ev = ev[(ev.source == S["depth"]["set"]) & (ev.w >= 0.05)]
    sub = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False, usecols=["event_id", "sub_inslab"])
    ev = ev.merge(sub, left_on="id", right_on="event_id", how="left").sort_values("w")
    col = np.array([SUB.get(k, "0.5") for k in ev.sub_inslab])
    cells = pd.read_csv(ST / "depth_cells.csv")
    top, ftop = slab("dep")
    _, fthk = slab("thk")
    tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench"]).geometry
    line = shapely.line_merge(shapely.union_all(tr))
    line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
    prof = [profile(line, la) for la in lats]
    names = "ABCDEFGH"
    sh_top = CAT["inslab"]["shallow_top"]
    P.apply(6.5)
    fig = plt.figure(figsize=(6.9, 5.8), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.02, hspace=0.02)
    gs = fig.add_gridspec(4, 3, width_ratios=[1.5, 1.6, 1.6])
    ext = [-76.5, -65.5, min(lats) - 1.2, max(lats) + 1.2]
    m = M.domain_map(fig, (gs[:, 0],), ext, labels="left", dlat=2.0, fs=5.5, trench=True)
    cs = m.contour(top.columns, top.index, -top.to_numpy(float), levels=[50, 100, 200], colors="0.25", linewidths=[0.7, 0.45, 0.45],
                   linestyles=["-.", ":", ":"], transform=M.PC, zorder=4)
    m.clabel(cs, fmt="%d km", fontsize=4.5)
    s = np.linspace(X0, X1, 40)
    for p, nm in zip(prof, names):
        a, b = (unproject(s, s * 0 + t, p) for t in (STRIP, -STRIP))
        m.fill(np.r_[a[0], b[0][::-1]], np.r_[a[1], b[1][::-1]], color=SWATH, alpha=0.18, lw=0, transform=M.PC, zorder=5)
        lo, la = unproject(s, s * 0, p)
        m.plot(lo, la, color=SWATH, lw=0.7, transform=M.PC, zorder=5)
        lo, la = unproject(X0 - 15, 0, p)
        m.text(lo, la, nm, fontsize=6, ha="right", va="center", transform=M.PC, zorder=6)
    topo = rasterio.open(TOPO)
    yb = -8 * EXAG - 8
    for i, (p, lat, nm) in enumerate(zip(prof, lats, names)):
        ax = fig.add_subplot(gs[i // 2, 1 + i % 2])
        P.darkgrid(ax)
        u, v = project(ev.lon.to_numpy(), ev.lat.to_numpy(), p)
        k = np.abs(v) <= STRIP
        rgba = matplotlib.colors.to_rgba_array(col[k])
        rgba[:, 3] = 0.2 + 0.6 * ev.w.to_numpy()[k]
        ax.scatter(u[k], ev.z.to_numpy()[k], s=1.6, c=rgba, lw=0, zorder=2.8, rasterized=True)
        s = np.arange(X0, X1 + 1, 5.0)
        lo, la = unproject(s, s * 0, p)
        zt = ftop(np.c_[la, lo])
        zb = zt + fthk(np.c_[la, lo])
        ax.fill_between(s, zt, zb, color="0.55", alpha=0.12, lw=0, zorder=1.5)
        ax.plot(s, zb, color="0.4", lw=0.4, zorder=3)
        ax.plot(s, zt, color="k", lw=0.9, zorder=3)
        r = np.array([q[0] for q in topo.sample(zip(lo, la))], float) / 1e3
        r = np.where(r < -15, np.nan, r)
        d = -np.where(r > 0, r * EXAG, r)
        ax.fill_between(s, 0, d, where=d > 0, color="#a9cce3", lw=0, zorder=1)
        ax.fill_between(s, d, 0, where=d < 0, color="0.55", lw=0, zorder=1)
        ax.plot(s, d, color="0.3", lw=0.4, zorder=2)
        cu, cv = project(cells.lon.to_numpy(), cells.lat.to_numpy(), p)
        k = (np.abs(cv) <= CELL_STRIP) & (cu >= X0) & (cu <= X1)
        j = np.argsort(cu[k])
        x, c = cu[k][j], cells[k].iloc[j]
        ax.fill_between(x, c.usd, c.lsd, color=ZONE, alpha=0.25, lw=0, zorder=2.5)
        for l in range(3):
            w, hh = c[f"w{l + 1}"].to_numpy(), c[f"h{l + 1}"].to_numpy()
            for q in range(len(x) - 1):
                ax.plot(x[q:q + 2], hh[q:q + 2], color=LAYER[l], lw=0.3 + 2.5 * w[q:q + 2].mean(), solid_capstyle="butt", zorder=4)
        ax.plot(x, c.h_one, color="k", lw=0.8, ls=(0, (3, 2)), zorder=5)
        # the in-slab sub-class bands above the relief, split where the slab top passes shallow_top
        x_sh = s[np.argmax(zt >= sh_top)] if (zt >= sh_top).any() else X1
        ax.plot([0, x_sh], [yb, yb], color=SUB["intraslab_shallow"], lw=3.5, solid_capstyle="butt", zorder=6)
        ax.plot([x_sh, X1], [yb, yb], color=SUB["intraslab_intermediate"], lw=3.5, solid_capstyle="butt", zorder=6)
        ax.axvline(x_sh, color="0.3", lw=0.5, ls=(0, (4, 2, 1, 2)), zorder=3)
        ax.axvline(0, color="0.3", lw=0.5, zorder=3)
        ax.set_xlim(X0, X1)
        ax.set_ylim(ZMAX, yb - 6)
        ax.set_aspect(1)
        ax.set_yticks([0, 50, 100, 150, 200])
        ax.text(0.98, 0.06, f"{nm}  {-lat:.1f}° S", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
        ax.tick_params(labelleft=i % 2 == 0, labelbottom=i // 2 == 3, length=0)
        if i % 2 == 0:
            ax.set_ylabel("Depth (km)")
        if i // 2 == 3:
            ax.set_xlabel("Distance from the trench (km)")
    h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=SUB["intraslab_shallow"], label="In-slab shallow"),
         plt.Line2D([], [], ls="", marker="o", ms=3.5, color=SUB["intraslab_intermediate"], label="In-slab intermediate"),
         plt.Line2D([], [], color="k", lw=0.9, label="Slab2 top"),
         *[plt.Line2D([], [], color=LAYER[l], lw=2.0, label=f"Slice {l + 1} hypocentre and weight") for l in range(3)],
         plt.Rectangle((0, 0), 1, 1, color=ZONE, alpha=0.3, label="Seismogenic depth"),
         plt.Line2D([], [], color="k", lw=0.8, ls=(0, (3, 2)), label="Single layer"),
         plt.Line2D([], [], color="0.3", lw=0.5, ls=(0, (4, 2, 1, 2)), label=f"Slab top at {sh_top:g} km")]
    fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=5.5, frameon=False, handlelength=1.8, columnspacing=1.2)
    save(fig, f"inslab_sections_{key}.png")


if __name__ == "__main__":
    for k in sys.argv[1:] or SETS:
        main(k)
