"""The house look of every figure (docs/FIGURE_STYLE.md, D-FIG-01): colours and fonts (`colors`), maps (`maps`), and
where the FIG scripts read and write (`config/fig.yaml`)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .colors import (BAND, CLASS, CLASS_COLOR, CLASS_NAME, DEPTH_EDGES, FAMILY, FAMILY_COLOR, INK, NODATA, SERIES, apply,
                     darkgrid, depth_color, depth_colors, depth_norm, palette, source, tones)
from .maps import CFG, PC, PROJ, ROOT, UTM


def run(k):
    """Folder of a frozen run named in config/fig.yaml (data, build, classes, stats, geodetic)."""
    return ROOT / CFG["runs"][k]


def save(fig, topic, name, pdf=True, slide=False):
    """Write figures/out/<topic>/<name>.png (and .pdf), close the figure, return the PNG path."""
    d = ROOT / CFG["out"] / topic
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{name}.png"
    fig.savefig(f, dpi=CFG["dpi_slide" if slide else "dpi"], bbox_inches="tight", pad_inches=0.04)
    if pdf:
        fig.savefig(f.with_suffix(".pdf"), dpi=CFG["dpi"], bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f.relative_to(ROOT))
    return f


def show(c):
    """One label per event: the sub-class of the class with weight 1, else split (non-earthquakes on their own)."""
    return np.select([c.cls == "interface", c.cls == "in-slab", c.cls == "crustal", c.cls == "outer rise", c.cls == "non-earthquake"],
                     [c.sub_interface, c.sub_inslab, c.sub_crustal, "outer_rise", "non_earthquake"], "split")


def events(mmin=4.5):
    """Earthquakes of the classified catalogue from mmin, with `show` (the label of show()) and `yr`, smallest first."""
    c = pd.read_csv(run("classes") / "catalog.csv", low_memory=False)
    c = c[(c.mw >= mmin - 0.05) & c.nonquake.isna()].copy()
    c["show"] = show(c)
    c["yr"] = c.time.str[:4].astype(int)
    return c.sort_values("mw").reset_index(drop=True)
