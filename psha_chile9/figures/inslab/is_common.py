"""Inputs of the in-slab figures, read from the IS run of config/fig.yaml (tables/pattern.csv, depth_cells.csv,
calibration.csv, kernel_n.csv) and, through psha9.inslab.common (read only), the STATS fits and the catalogue the run
read; cells drawn as a mesh of 0.1° (FIGURE_STYLE)."""
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.inslab import common as C

IS = P.run("inslab")
R = C.runs()
SUB = {"intraslab_shallow": "In-slab shallow", "intraslab_intermediate": "In-slab intermediate", "jujuy_nest": "Jujuy nest"}
REF = C.CFG["pattern"]["reference"]
EXT = [-76.5, -65.0, -44.8, -15.0]
NEST = [-68.6, -65.2, -25.6, -22.4]
DH = 0.1


def table(n):
    return pd.read_csv(IS / "tables" / f"{n}.csv")


def rates(k=REF):
    """N(Mw >= 5) per cell and year of each sub-class and of all: pattern weight times the class rate of the fit."""
    p = table("pattern")
    out = {c: p[f"{k}_{c}"] * C.fit(R, c)["rate"] for c in SUB}
    out["all"] = sum(out.values())
    return p, out


def mesh(ax, lon, lat, v, PC, fade=None, **kw):
    """Cells of DH degrees as a mesh: v on the regular grid spanned by lon, lat; empty cells left out. fade = (a0, a1):
    the opacity of each cell rises with its value from a0 at vmin to a1 at vmax, so low values let the relief through."""
    x = np.round(np.arange(lon.min(), lon.max() + DH / 2, DH), 2)
    y = np.round(np.arange(lat.min(), lat.max() + DH / 2, DH), 2)
    z = np.full((y.size, x.size), np.nan)
    i, j = np.rint((lat - y[0]) / DH).astype(int), np.rint((lon - x[0]) / DH).astype(int)
    z[i, j] = v
    if fade:
        q = np.clip((z - kw["vmin"]) / (kw["vmax"] - kw["vmin"]), 0, 1)
        kw["alpha"] = np.where(np.isfinite(z), fade[0] + (fade[1] - fade[0]) * q, 0.0)
    return ax.pcolormesh(np.r_[x - DH / 2, x[-1] + DH / 2], np.r_[y - DH / 2, y[-1] + DH / 2], z, transform=PC, **kw)
