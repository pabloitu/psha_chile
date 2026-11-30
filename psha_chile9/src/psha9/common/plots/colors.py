"""House colours and look of the figures (docs/FIGURE_STYLE.md), ported from psha_chile8 `palette.py` and
`plots/colors.py` (D-FIG-01).

`palettes.json` is copied from pituPLOTS (`src/pituplots/style/palettes.json`, 17 Nov 2026), with the source of every
map; pituPLOTS is not a dependency. Colour maps are registered with matplotlib as `pp.<name>` and `pp.<name>_r`.
Sequential and point maps run light (low values) to dark (high values), except `hawaii`.
"""
import json
import logging
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, to_hex, to_rgb

# classes: display name and colour (Pablo, 17 Nov): interface steel blue, in-slab dark red (shades by sub-class),
# crustal forearc yellow, arc olive, backarc yellow-green, Patagonia brown, outer rise violet; "split" is an event whose
# weights are shared between classes
CLASS = {"interface": ("interface", "#4682b4"), "antarctic_interface": ("Antarctic interface", "#9dc3e0"),
         "intraslab_shallow": ("in-slab, shallow", "#b23a3a"), "intraslab_intermediate": ("in-slab, intermediate depth", "#7f1d1d"),
         "jujuy_nest": ("Jujuy nest", "#4a0f0f"), "deep_focus": ("in-slab, deep focus", "#8c7b75"),
         "forearc": ("crustal, forearc", "#e8c21c"), "arc": ("crustal, arc", "#5e7a2a"), "backarc": ("crustal, backarc", "#a3b81f"),
         "patagonia": ("crustal, Patagonia", "#6b4423"), "outside": ("crustal, outside the area", "#c8cdbf"),
         "outer_rise": ("outer rise", "#85638e"), "split": ("shared between classes", "#9e9e9e"),
         "non_earthquake": ("non-earthquake", "#111111")}
CLASS_NAME = {k: v[0] for k, v in CLASS.items()}
CLASS_COLOR = {k: v[1] for k, v in CLASS.items()}
# one colour per family, for figures that mix families (crustal: the arc olive, which reads on white and gray)
FAMILY = {"interface": "#4682b4", "in-slab": "#7f1d1d", "crustal": "#5e7a2a", "outer rise": "#85638e"}
FAMILY_COLOR = FAMILY
# magnitude bands, light to dark; M >= 7 red
BAND = {"M < 4": "#d9d9d9", "4–5": "#9ecae1", "5–6": "#4292c6", "6–7": "#08519c", "M ≥ 7": "#c0141c", "no magnitude": "#9a9a9a"}
# other series (sources, magnitude types)
SERIES = ["#2166ac", "#e0641e", "#2e8b57", "#a50f15", "#c9a227", "#6a3d9a", "#4393c3", "#8c510a", "#f0505a", "#7f7f7f",
          "#1b9e77", "#e7298a"]
INK = "0.15"
NODATA = "#9a9a9a"
# depth classes (km): crust, interface, intermediate depth and deep (pituPLOTS edges, with a last bin to 700 km)
DEPTH_EDGES = (0, 20, 40, 70, 120, 200, 300, 700)

RC = {"font.family": ["Ubuntu", "DejaVu Sans"], "axes.titlelocation": "left", "axes.titleweight": "medium",
      "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.direction": "out",
      "ytick.direction": "out", "legend.frameon": False, "legend.handletextpad": 0.5, "legend.labelspacing": 0.4,
      "figure.dpi": 100, "savefig.facecolor": "white", "axes.edgecolor": "0.25", "xtick.color": "0.25",
      "ytick.color": "0.25", "axes.labelcolor": INK, "text.color": INK, "mathtext.fontset": "custom",
      "mathtext.rm": "Ubuntu", "mathtext.it": "Ubuntu:italic", "mathtext.bf": "Ubuntu:bold"}


def apply(size=7):
    """Set the house rcParams: Ubuntu font at size pt (7 for the page, 16 for a slide), ticks and lines to match."""
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    matplotlib.rcdefaults()
    k = size / 7
    rc = dict(RC)
    rc.update({"font.size": size, "axes.titlesize": size + 1, "axes.labelsize": size, "legend.fontsize": size - 0.5,
               "xtick.labelsize": size - 0.5, "ytick.labelsize": size - 0.5, "xtick.major.size": 2 * k,
               "ytick.major.size": 2 * k, "xtick.minor.size": k, "ytick.minor.size": k, "xtick.major.width": 0.5 * k,
               "ytick.major.width": 0.5 * k, "lines.linewidth": 1.0 * k, "lines.markersize": 3 * k})
    matplotlib.rcParams.update(rc)


def darkgrid(ax, minor=True):
    """Grey background, white grid, no spines (pituPLOTS `darkgrid`, sized by the current font)."""
    k = matplotlib.rcParams["font.size"] / 7
    for a in np.ravel(ax):
        a.set_facecolor("0.9")
        a.set_axisbelow(True)
        for s in a.spines.values():
            s.set_visible(False)
        a.grid(True, which="major", color="white", linewidth=0.8 * k)
        if minor:
            a.grid(True, which="minor", color="white", linewidth=0.3 * k)
        a.tick_params(which="both", color="0.5")
    return ax


def tones(c):
    """Cumulative (darker) and incremental (lighter) tone of a colour (FMD panels)."""
    c = np.array(to_rgb(c))
    return tuple(c * 0.72), tuple(c + (1 - c) * 0.38)


DATA = json.loads(Path(__file__).with_name("palettes.json").read_text())
GROUPS = ("sequential", "points", "diverging", "rainbow")
for g in GROUPS:
    for k, v in DATA[g].items():
        cm = LinearSegmentedColormap.from_list(f"pp.{k}", v["colors"], N=256).with_extremes(bad=(0, 0, 0, 0))
        for c in (cm, cm.reversed()):
            if c.name not in matplotlib.colormaps:
                matplotlib.colormaps.register(c)


def palette(name, n=None):
    """Hex colours of a categorical palette; more than it holds raises, since repeated colours break the legend."""
    c = list(DATA["categorical"][name]["colors"])
    if n is not None and n > len(c):
        raise ValueError(f"{name} has {len(c)} colours, {n} requested")
    return c[:n]


def source(name):
    """Where a colour map or palette comes from, for captions."""
    k = name.removeprefix("pp.").removesuffix("_r")
    return next(DATA[g][k]["source"] for g in (*GROUPS, "categorical") if k in DATA[g])


def depth_colors(cmap="pp.pt_sea", edges=DEPTH_EDGES):
    """One hex colour per depth class, sampled from the colour map at the class centres."""
    n = len(edges) - 1
    return [to_hex(c) for c in matplotlib.colormaps[cmap]((np.arange(n) + 0.5) / n)]


def depth_color(z, cmap="pp.pt_sea", edges=DEPTH_EDGES):
    """Hex colour of each depth (km); NODATA where the depth is unknown."""
    z = np.asarray(z, float)
    c = np.array(depth_colors(cmap, edges))
    k = np.clip(np.digitize(z, edges[1:-1]), 0, len(c) - 1)
    return np.where(np.isnan(z), NODATA, c[k])


def depth_norm(cmap="pp.pt_sea", edges=DEPTH_EDGES):
    """Discrete colour map and norm of the depth classes, for colour bars."""
    return matplotlib.colormaps[cmap].resampled(len(edges) - 1), BoundaryNorm(edges, len(edges) - 1)
