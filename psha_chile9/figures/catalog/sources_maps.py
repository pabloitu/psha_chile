"""The source catalogues on the collection box: the preferred epicentre of every event of each of the 12 sources,
coloured by the largest magnitude the source gives and sized by area growing 2.5 times per magnitude unit (Mercator).
Ported from psha_chile8 catalog/sources_figs.py (maps). Audit note (5 C, Pablo 24 Nov): bigger fonts, less vertical pad
between the two rows."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.common.plots import maps as M

RUN = ["comcat", "isc", "csn_isc", "csn", "potin", "iscehb", "iscgem", "centennial", "gccel", "gcmt", "cabello", "rm2018"]
NAME = {"comcat": "ComCat", "isc": "ISC Bulletin", "csn_isc": "CSN in ISC", "csn": "CSN (sismologia.cl)", "iscehb": "ISC-EHB",
        "iscgem": "ISC-GEM", "gcmt": "GCMT", "centennial": "Centennial", "gccel": "GCCEL", "potin": "Potin et al. (2024)",
        "cabello": "Cabello et al. (2025)", "rm2018": "Ruiz and Madariaga (2018)"}
LEG = [("M 5", 5.0), ("6", 6.0), ("7", 7.0), ("8", 8.0), ("9", 9.0)]
SRC = P.ROOT / "data/raw/catalog"


def band(m):
    b = pd.cut(m, [-9, 4, 5, 6, 7, 99], right=False, labels=list(P.BAND)[:5]).astype(object)
    return b.where(m.notna(), "no magnitude")


def size(m):
    """Marker area in pt², 0.3 at M 3 and 2.5 times larger per magnitude unit; no magnitude drawn as M 3."""
    return 0.3 * 2.5 ** (np.clip(np.nan_to_num(m, nan=3.0), 3, 9.5) - 3)


def load():
    d = {}
    for s in RUN:
        ev = pd.read_csv(sorted(SRC.glob(f"{s}_2026-11-1?_events.csv"))[0], low_memory=False)
        mg = pd.read_csv(sorted(SRC.glob(f"{s}_2026-11-1?_mags.csv"))[0], low_memory=False)
        ev = ev[ev.prime.astype(str) == "True"].copy()
        ev["m"] = ev.src_id.map(mg.groupby("src_id").mag.max())
        ev["year"] = pd.to_numeric(ev.time.astype(str).str[:4], errors="coerce")
        ev["b"] = band(ev.m)
        d[s] = ev.sort_values("m", na_position="first")
    return d


def handles():
    return [plt.scatter([], [], s=size(m), c=P.BAND[band(pd.Series([m])).iloc[0]], edgecolors="none", label=k) for k, m in LEG]


if __name__ == "__main__":
    P.apply()
    d = load()
    ext = [M.BOX["lon"][0], M.EXTENT[1], *M.BOX["lat"]]
    t = np.linspace(0, 1, 60)
    lo, la = ext[0] + (ext[1] - ext[0]) * t, ext[2] + (ext[3] - ext[2]) * t
    ll = np.r_[np.c_[lo, np.full(60, ext[2])], np.c_[np.full(60, ext[1]), la], np.c_[lo[::-1], np.full(60, ext[3])], np.c_[np.full(60, ext[0]), la[::-1]]]
    w, h = M.panel_size(ext, 1.1)
    fig = plt.figure(figsize=(6 * w + 0.2, 2 * (h + 0.45) + 0.4), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.0, hspace=0.03)
    for i, s in enumerate(RUN):
        ev = d[s]
        ax = fig.add_subplot(2, 6, i + 1, projection=M.PROJ)
        ax.set_extent(M.box(ext), crs=M.PROJ)
        M.basemap(ax, ext, px=500)
        ax.scatter(ev.lon, ev.lat, s=size(ev.m), c=ev.b.map(P.BAND), alpha=M.ALPHA, edgecolors="none", transform=M.PC, zorder=3, rasterized=True)
        n = (ev.lon.between(*M.BOX["lon"]) & ev.lat.between(*M.BOX["lat"])).sum()
        ax.text(0.5, 1.01, f"{NAME[s]}\n{n:,} of {len(ev):,}\n{int(ev.year.min())}–{int(ev.year.max())}", transform=ax.transAxes,
                ha="center", va="bottom", fontsize=6.5, linespacing=1.1)
    fig.legend(handles=handles(), loc="outside lower center", ncol=5, columnspacing=1.0, fontsize=7, title_fontsize=7,
               title="largest magnitude the source gives; M < 5 as dots")
    P.save(fig, "catalog", "sources_maps")
