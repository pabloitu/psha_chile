"""Maps of the catalogue domain on the house basemap (docs/FIGURE_STYLE.md), ported from psha_chile8 `plots/maps.py`:
the domain in Mercator, north and south panels of equal height, markers sized by magnitude, legends, outlines and beach
balls (drawn here, without obspy)."""
from pathlib import Path

import cartopy.crs as ccrs
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import shapely
import yaml
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle
from rasterio.windows import from_bounds

ROOT = Path(__file__).resolve().parents[4]
CFG = yaml.safe_load((ROOT / "config" / "fig.yaml").read_text())
BOX = yaml.safe_load((ROOT / "config" / "catalog.yaml").read_text())["box"]
MAP = CFG["map"]
EXTENT = list(CFG["extent"])
PC = ccrs.PlateCarree()
PROJ = ccrs.Mercator(central_longitude=sum(BOX["lon"]) / 2)
# UTM 19 S (EPSG:32719) written out: cartopy's EPSG object is limited to the zone
UTM = ccrs.TransverseMercator(central_longitude=-69.0, central_latitude=0.0, false_easting=500000.0,
                              false_northing=10000000.0, scale_factor=0.9996, approx=False)
GRID = {"color": "0.55", "lw": 0.4, "alpha": 0.5}
ALPHA = MAP["alpha"]


def size(m, k=1.0, grow=MAP["grow"]):
    """Marker area (pt²): m0_area at m0, grow times larger per magnitude unit; no magnitude drawn as Mw 3."""
    m = np.clip(np.nan_to_num(np.asarray(m, float), nan=3.0), 3, 9.5)
    return k * MAP["m0_area"] * grow ** (m - MAP["m0"])


def bands(n=2, ext=EXTENT, proj=PROJ):
    """n latitude bands of ext, north first, of equal height in the map projection."""
    y = proj.transform_points(PC, np.full(2, ext[0]), np.array(ext[2:]))[:, 1]
    la = [PC.transform_point(ext[0], v, proj)[1] for v in np.linspace(y[1], y[0], n + 1)]
    la[0], la[-1] = ext[3], ext[2]
    return [[ext[0], ext[1], la[i + 1], la[i]] for i in range(n)]


def halves(ext=EXTENT, proj=PROJ):
    """North and south extents, split at the middle of the height in the map projection."""
    n, s = bands(2, ext, proj)
    return [("north", n), ("south", s)]


def box(ext, proj=PROJ, n=60):
    """Projected bounding box (x0, x1, y0, y1) of the lon/lat box ext, from its densified outline."""
    t = np.linspace(0, 1, n)
    lo = np.r_[ext[0] + (ext[1] - ext[0]) * t, np.full(n, ext[1]), ext[0] + (ext[1] - ext[0]) * t, np.full(n, ext[0])]
    la = np.r_[np.full(n, ext[2]), ext[2] + (ext[3] - ext[2]) * t, np.full(n, ext[3]), ext[2] + (ext[3] - ext[2]) * t]
    q = proj.transform_points(PC, lo, la)[:, :2]
    return q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()


def panel_size(ext, width, proj=PROJ):
    """Width and height (inches) of a map axes on ext, width given."""
    x0, x1, y0, y1 = box(ext, proj)
    return width, width * (y1 - y0) / (x1 - x0)


def basemap(ax, ext, trench=False, px=1600):
    """Draw the window of the house basemap (with or without the trench) that covers ext, read at about px pixels
    along its longer side."""
    f = ROOT / CFG["basemap_trench" if trench else "basemap"]
    with rasterio.open(f) as r:
        w = from_bounds(ext[0] - 0.5, ext[2] - 0.5, ext[1] + 0.5, ext[3] + 0.5, r.transform).round_offsets().round_lengths()
        s = max(w.width, w.height) / px
        a = r.read(window=w, out_shape=(r.count, max(1, int(w.height / s)), max(1, int(w.width / s))), boundless=True, fill_value=0)
        b = r.window_bounds(w)
    ax.imshow(np.moveaxis(a, 0, -1), extent=(b[0], b[2], b[1], b[3]), origin="upper", transform=PC, zorder=0,
              interpolation="lanczos")


def outline(ax, name, **kw):
    """Draw one of the outlines of config/fig.yaml (chile, borders, coast, trench, ...) as lines."""
    g = gpd.read_file(ROOT / CFG["outlines"][name]).geometry
    kw = {"color": "0.2", "lw": 0.5, "zorder": 2} | kw
    for p in shapely.get_parts(g.boundary if g.geom_type.str.contains("Polygon").any() else g):
        x = np.asarray(p.coords)
        if len(x):
            ax.plot(x[:, 0], x[:, 1], transform=PC, **kw)


def domain_map(fig, pos, ext, labels="left", dlat=MAP["dlat"], fs=None, pbox=None, proj=PROJ, trench=True):
    """
    A map axes on ext (lon/lat box) with the basemap and gridlines.

    The axes shows the projected bounding box of ext, or pbox (x0, x1, y0, y1 in proj) when given; ext is then taken
    as the lon/lat range of pbox. labels: "left" or "right" (outside the frame), "inside" (where the grid lines meet
    the left and bottom edges, inside the map), "bottom" (longitudes only) or None.
    """
    ax = fig.add_subplot(*pos, projection=proj)
    if pbox is not None:
        x0, x1, y0, y1 = pbox
        t = np.linspace(0, 1, 60)
        q = PC.transform_points(proj, np.r_[x0 + (x1 - x0) * t, np.full(60, x1), x0 + (x1 - x0) * t, np.full(60, x0)],
                                np.r_[np.full(60, y0), y0 + (y1 - y0) * t, np.full(60, y1), y0 + (y1 - y0) * t])
        ext = [q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()]
    else:
        x0, x1, y0, y1 = box(ext, proj)
    ax.set_extent((x0, x1, y0, y1), crs=proj)
    basemap(ax, [ext[0] - 1.5, ext[1] + 1.5, ext[2] - 0.5, ext[3] + 0.5], trench)
    xs, ys = np.arange(-180, 180, MAP["dlon"]), np.arange(-90, 90, dlat)
    out = labels in ("left", "right", "bottom")
    gl = ax.gridlines(crs=PC, draw_labels=out, zorder=1, xlocs=xs, ylocs=ys, **GRID)
    fs = fs or plt.rcParams["font.size"] - 0.5
    if out:
        gl.top_labels = False
        gl.left_labels, gl.right_labels = labels == "left", labels == "right"
        gl.xlabel_style = gl.ylabel_style = {"size": fs, "color": "0.25"}
    elif labels == "inside":
        kw = dict(fontsize=fs, color="0.25", zorder=6, clip_on=True)
        dx, dy = 0.01 * (x1 - x0), 0.01 * (y1 - y0)
        la, lo = np.linspace(ext[2] - 3, ext[3] + 3, 400), np.linspace(ext[0] - 3, ext[1] + 3, 400)
        for x in xs[(xs > ext[0] - 3) & (xs < ext[1] + 3)]:
            q = proj.transform_points(PC, np.full(400, x), la)
            xb = np.interp(y0, q[:, 1], q[:, 0])
            if x0 + 6 * dx < xb < x1 - 6 * dx:
                ax.text(xb, y0 + dy, f"{abs(x):g}°W", ha="center", va="bottom", **kw)
        for y in ys[(ys > ext[2] - 3) & (ys < ext[3] + 3)]:
            q = proj.transform_points(PC, lo, np.full(400, y))
            yb = np.interp(x0, q[:, 0], q[:, 1])
            if y0 + 6 * dy < yb < y1 - 3 * dy:
                ax.text(x0 + dx, yb, f"{abs(y):g}°S", ha="left", va="center", **kw)
    return ax


def size_handles(ms, k=1.0, color="0.4"):
    """Legend handles of marker sizes, one per magnitude in ms."""
    return [plt.scatter([], [], s=size(m, k), c=color, edgecolors="none", label=f"{m:g}") for m in ms]


def color_handles(colors, labels, ms=5):
    """Legend handles of colours."""
    return [plt.Line2D([], [], ls="", marker="o", ms=ms, mfc=c, mec="none", label=t) for c, t in zip(colors, labels)]


def beach(ax, x, y, d, sdr, color, alpha=0.55, ec="0.15", lw=0.3, z=4.0, n=65):
    """
    Beach ball of one double couple at x, y (axes data units), diameter d: lower hemisphere, equal area, the
    compressional quadrants in color and the dilatational ones white.

    A point v of the focal sphere is compressional where (v·n)(v·s) > 0, n the normal and s the slip of a nodal plane
    (Aki and Richards; x north, y east, z down).
    """
    f, dp, r = np.radians(np.asarray(sdr, float))
    nv = np.array([-np.sin(dp) * np.sin(f), np.sin(dp) * np.cos(f), -np.cos(dp)])
    sv = np.array([np.cos(r) * np.cos(f) + np.cos(dp) * np.sin(r) * np.sin(f),
                   np.cos(r) * np.sin(f) - np.cos(dp) * np.sin(r) * np.cos(f), -np.sin(dp) * np.sin(r)])
    u = np.linspace(-1, 1, n)
    e, nn = np.meshgrid(u, u)
    rr = np.hypot(e, nn)
    th = 2 * np.arcsin(np.clip(rr / np.sqrt(2), 0, 1))
    az = np.arctan2(e, nn)
    v = np.stack([np.sin(th) * np.cos(az), np.sin(th) * np.sin(az), np.cos(th)], -1)
    im = np.ones((n, n, 4))
    im[(v @ nv) * (v @ sv) > 0, :3] = to_rgb(color)
    im[..., 3] = np.where(rr <= 1, alpha, 0.0)
    kw = {"transform": ax.projection} if hasattr(ax, "projection") else {}
    ax.imshow(im, extent=(x - d / 2, x + d / 2, y - d / 2, y + d / 2), origin="lower", zorder=z, interpolation="bilinear", **kw)
    ax.add_patch(Circle((x, y), d / 2, fc="none", ec=ec, lw=lw, zorder=z + 0.01))


def utm_frame(width=CFG["width"], fs=5.5, trench=True):
    """
    Figure with the three UTM 19 S panels of config `utm_panels` side by side, north to south, at one map scale.

    Returns the figure, the axes, the panel boxes (m) and the scale s (inches per metre).
    """
    pb = [tuple(v * 1e3 for v in b) for b in CFG["utm_panels"]]
    dx = [b[1] - b[0] for b in pb]
    s = (width - 0.1) / sum(dx)
    fig = plt.figure(figsize=(width, s * max(b[3] - b[2] for b in pb) + 0.05), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.02, wspace=0.0, hspace=0.0)
    gs = fig.add_gridspec(1, 3, width_ratios=dx)
    axs = []
    for i, b in enumerate(pb):
        ax = domain_map(fig, (gs[i],), None, labels="inside", fs=fs, pbox=b, proj=UTM, trench=trench)
        ax.set_anchor("N")
        axs.append(ax)
    return fig, axs, pb, s
