"""The source catalogues, one map each: the preferred epicentre of every event of each source in the collection box,
coloured by the largest magnitude the source gives and sized by area growing 2.5 times per magnitude unit.

Pablo, 18 Dec (FIG_C): one CSN panel (Potin et al. 2024 to its last event, 16 Jul 2020, the CSN web catalogue after it);
CSN in ISC left out; Cabello et al. (2025) only before cabello_before, the part the build reads; two rows of five by
role (the instrumental locations in the order of the rules figure, then the Mw reference, the global reviewed and the
historical catalogues). The frame is that of the other map figures: UTM 19 S over the union of config utm_panels
(17-54.4° S); letter, name, count and years above each panel; latitudes and longitudes inside the first panel of each
row; the magnitude legend in the house box in the last panel; the grey basemap averaged to the drawn resolution.
Source files at the dates the build run of config/fig.yaml read."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import yaml
from rasterio.enums import Resampling
from rasterio.windows import from_bounds

from psha9.common import plots as P
from psha9.common.plots import maps as M

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

RUN = ["csn", "isc", "comcat", "iscehb", "gccel", "gcmt", "iscgem", "centennial", "cabello", "rm2018"]
NAME = {"csn": "CSN", "isc": "ISC Bulletin", "comcat": "ComCat", "iscehb": "ISC-EHB", "gccel": "GCCEL", "gcmt": "GCMT",
        "iscgem": "ISC-GEM", "centennial": "Centennial", "cabello": "Cabello et al. (2025)", "rm2018": "Ruiz and Madariaga (2018)"}
LET = "abcdefghij"
LEG = [5.0, 6.0, 7.0, 8.0, 9.0]
SRC = P.ROOT / "data/raw/catalog"
BUILD = P.run("build")
FZ = yaml.safe_load((BUILD / "run.yaml").read_text())["settings"]
CAB = FZ["read"]["cabello_before"]
U =np.array(P.CFG["utm_panels"], float) * 1e3
FRAME = (U[:, 0].min(), U[:, 1].max(), U[:, 2].min(), U[:, 3].max())
LATS, LONS = np.arange(-50, -15, 5), np.arange(-76, -60, 4)
# the basemap's sea grey: the raster is transparent east of the Argentine coast
SEA = (178 / 255,) * 3
HALO = [pe.withStroke(linewidth=1.5, foreground="white", alpha=0.7)]
H, FS = 4.3, 6.0


def files(s):
    """Events and magnitude files of source s with the dates the build run read (frozen, frozen_events)."""
    m = FZ["frozen"].get(s, FZ["frozen"]["default"])
    return SRC / f"{s}_{FZ['frozen_events'].get(s, m)}_events.csv", SRC / f"{s}_{m}_mags.csv"


def band(m):
    b = pd.cut(m, [-9, 4, 5, 6, 7, 99], right=False, labels=list(P.BAND)[:5]).astype(object)
    return b.where(m.notna(), "no magnitude")


def size(m):
    """Marker area in pt², 0.3 at M 3 and 2.5 times larger per magnitude unit; no magnitude drawn as M 3."""
    return 0.3 * 2.5 ** (np.clip(np.nan_to_num(m, nan=3.0), 3, 9.5) - 3)


def read(s):
    fe, fm = files(s)
    ev = pd.read_csv(fe, low_memory=False)
    ev = ev[ev.prime.astype(str) == "True"].copy()
    ev["m"] = ev.src_id.map(pd.read_csv(fm, low_memory=False).groupby("src_id").mag.max())
    ev["t"] = pd.to_datetime(ev.time, errors="coerce", format="ISO8601", utc=True)
    ev["year"] = pd.to_numeric(ev.time.astype(str).str[:4], errors="coerce")
    return ev


def load():
    """Events in the box per panel, smallest magnitude first; the CSN panel is Potin to its last event and the CSN web
    catalogue after it. Returns the panels and the time of the cut."""
    d = {s: read(s) for s in RUN if s != "csn"}
    po, cw = read("potin"), read("csn")
    cut = po.t.max()
    d["csn"] = pd.concat([po.assign(part="potin"), cw[cw.t > cut].assign(part="csn")], ignore_index=True)
    d["cabello"] = d["cabello"][d["cabello"].year < CAB]
    for s in d:
        x = d[s][d[s].lon.between(*M.BOX["lon"]) & d[s].lat.between(*M.BOX["lat"])].copy()
        x["b"] = band(x.m)
        d[s] = x.sort_values("m", na_position="first")
    return d, cut


def handles():
    return [plt.scatter([], [], s=size(m), c=P.BAND[band(pd.Series([m])).iloc[0]], edgecolors="none", label=f"{m:g}") for m in LEG]


def basemap(ax, px):
    """The grey basemap over the frame, averaged to about twice the drawn pixels, warped to UTM."""
    t = np.linspace(0, 1, 50)
    x0, x1, y0, y1 = FRAME
    q = M.PC.transform_points(M.UTM, np.r_[x0 + (x1 - x0) * t, np.full(50, x1), x0 + (x1 - x0) * t, np.full(50, x0)],
                              np.r_[np.full(50, y0), y0 + (y1 - y0) * t, np.full(50, y1), y0 + (y1 - y0) * t])
    lo0, lo1, la0, la1 = q[:, 0].min() - 0.3, q[:, 0].max() + 0.3, q[:, 1].min() - 0.3, q[:, 1].max() + 0.3
    with rasterio.open(P.ROOT / P.CFG["basemap_gray"]) as r:
        w = from_bounds(lo0, la0, lo1, la1, r.transform).round_offsets().round_lengths()
        k = max(1.0, w.height / (2 * px[1]))
        a = r.read(window=w, out_shape=(r.count, int(w.height / k), int(w.width / k)), boundless=True, fill_value=0,
                   resampling=Resampling.average)
        b = r.window_bounds(w)
    ax.imshow(np.moveaxis(a, 0, -1), extent=(b[0], b[2], b[1], b[3]), origin="upper", transform=M.PC, zorder=0,
              interpolation="bilinear", regrid_shape=2 * px[0])


def labels(ax):
    """Latitudes where their grid lines meet the left edge, longitudes where theirs meet the bottom, inside the frame."""
    x0, x1, y0, y1 = FRAME
    kw = dict(fontsize=FS - 0.5, color="0.25", zorder=6, path_effects=HALO)
    for la in LATS:
        q = M.UTM.transform_points(M.PC, np.linspace(-90, -50, 400), np.full(400, la))
        ax.text(x0 + 0.02 * (x1 - x0), np.interp(x0, q[:, 0], q[:, 1]), f"{-la:g}° S", ha="left", va="center", **kw)
    for lo in LONS:
        q = M.UTM.transform_points(M.PC, np.full(400, lo), np.linspace(-70, -10, 400))
        xb = np.interp(y0, q[:, 1], q[:, 0])
        if x0 + 0.1 * (x1 - x0) < xb < x1 - 0.1 * (x1 - x0):
            ax.text(xb, y0 + 0.006 * (y1 - y0), f"{-lo:g}° W", ha="center", va="bottom", **kw)


if __name__ == "__main__":
    style.apply()
    d, cut = load()
    w = H * (FRAME[1] - FRAME[0]) / (FRAME[3] - FRAME[2])
    px = (int(w * P.CFG["dpi"]), int(H * P.CFG["dpi"]))
    fig = plt.figure(figsize=(5 * w + 0.1, 2 * (H + 0.25) + 0.1), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.0, hspace=0.0)
    for i, s in enumerate(RUN):
        ev = d[s]
        ax = fig.add_subplot(2, 5, i + 1, projection=M.UTM)
        ax.set_extent(FRAME, crs=M.UTM)
        ax.set_facecolor(SEA)
        basemap(ax, px)
        ax.gridlines(crs=M.PC, xlocs=LONS, ylocs=LATS, zorder=1, **M.GRID)
        if i % 5 == 0:
            labels(ax)
        ax.scatter(ev.lon, ev.lat, s=size(ev.m), c=ev.b.map(P.BAND), alpha=M.ALPHA, edgecolors="none", transform=M.PC,
                   zorder=3, rasterized=True)
        n, y0, y1 = len(ev), int(ev.year.min()), int(ev.year.max())
        ax.text(0.0, 1.008, LET[i], transform=ax.transAxes, ha="left", va="bottom", fontsize=FS + 3, fontweight="bold")
        ax.text(0.55, 1.008, f"{NAME[s]}\n{n:,}, {y0}–{y1}", transform=ax.transAxes, ha="center", va="bottom", fontsize=FS,
                linespacing=1.15)
        print(f"{BUILD.name} ({'potin + csn' if s == 'csn' else files(s)[0].name}): {LET[i]} {NAME[s].replace(chr(10), ' ')} "
              f"{n:,} prime events in the box, {y0}–{y1}"
              + (f"; Potin to {cut:%Y-%m-%d} ({(ev.part == 'potin').sum():,}), CSN web after ({(ev.part == 'csn').sum():,})" if s == "csn" else ""))
    box(ax.legend(handles=handles(), loc="lower right", bbox_to_anchor=(0.97, 0.03), title="Magnitude", fontsize=FS - 0.5,
                  title_fontsize=FS - 0.5, labelspacing=0.9, handletextpad=0.6, **BOX))
    P.save(fig, "catalog", "sources_maps")
