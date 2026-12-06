"""Trial, not used by the pipeline (Brief IF_07, Pablo 5 Dec). The frequency-magnitude distributions of the master
segments in the format of figure 28 of the paper (figures/stats/fmd_segments.py; the drawing code psha9.stats.figs.fmd
unchanged). Per unit: the observed rates inside its completeness windows against the line the trial gives it, which is
the full margin's fit shared by fault area with the unit's own Mmax and corner (master.py); the band is the margin's
bootstrap (stats-11 fits_boot.npz) carried the same way. The dotted line is the unit's own rate with the margin's b (not
used by the trial). Six units with the limit at 25.5 deg S, north to south, then the two units that the limit at
26 deg S changes.

Writes fmd_master.png and fmd_master.csv. Usage: python trials/master_segments/fmd_master.py
"""
import sys
from pathlib import Path

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parents[1] / "figures" / "stats"))
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

import master as MA
from stats_common import FG

from psha9.common.plots import maps as M
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

CP, AU, A = MA.CP, MA.AU, MA.A
PAN = [("m255", "seg7"), ("m255", "seg6"), ("m255", "n255"), ("m255", "s255"), ("m255", "m23"), ("m255", "seg1"), ("m26", "seg5"), ("m26", "seg4")]
ALT = {"seg5": "\n(limit at 26° S)", "seg4": "\n(limit at 26° S)"}
MAP_EXT = [-77.5, -68.5, -46.5, -15.0]
TONES = ["#9dc3e0", "#5b9bd5"]
OWN = dict(color="0.2", lw=0.7, ls=(0, (1, 1.6)))


def setup():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    sh = MA.strip()
    fits = {v: MA.master(d, U, T, te, fm, v, sh)[2] for v in MA.VAR}
    return d, U, T, fm, sh, fits


def boot(fm, f, g):
    """The margin's bootstrap replicates of b and rate carried to a unit: its b, and N(>= 5) by the unit's area share."""
    B = np.load(CP.ST / "fits_boot.npz")
    bb, rr = B["full|taper|interface|b"], B["full|taper|interface|rate"]
    share = G.n_ge(g, 5.0) / G.n_ge(fm, 5.0)
    n5 = G.n_ge(dict(fm, b=bb, rate=rr), 5.0) * share
    return bb, n5 / G.n_ge(dict(f, b=bb, rate=1.0), 5.0)


def main():
    d, U, T, fm, sh, fits = setup()
    FG.rc()
    fig = plt.figure(figsize=(6.9, 4.2))
    gs = matplotlib.gridspec.GridSpec(2, 5, figure=fig, width_ratios=[1, 1, 1, 1, 0.55], wspace=0.08, hspace=0.12, left=0.065, right=0.995,
                                      top=0.99, bottom=0.11)
    rows = []
    for k, (v, u) in enumerate(PAN):
        f, g, _ = fits[v][u]
        bb, rr = boot(fm, f, g)
        a = fig.add_subplot(gs[k // 4, k % 4])
        xx = np.arange(5.0, g["mmax"] + 0.8, 0.01)
        a.plot(xx, G.n_ge(f, xx), zorder=3.6, **OWN)
        FG.fmd(a, d, u, dict(U[u], b_from="interface"), dict(g, bb=bb, rr=rr), TB.cut(R.table_of(U[u], T), R.F["floor"]), (4.9, 9.85),
               fs=5.8, name=MA.LIM[u] + "° S" + ALT.get(u, ""))
        a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])
        a.tick_params(labelleft=not k % 4, labelbottom=k >= 4)
        if not k % 4:
            a.set_ylabel("Annual rate", fontsize=7)
        if k >= 4:
            a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
        rows.append(dict(variant=v, unit=u, limits=MA.LIM[u], N5_model=float(G.n_ge(g, 5.0)), N5_own=float(G.n_ge(f, 5.0)),
                         own_over_model=float(G.n_ge(f, 5.0) / G.n_ge(g, 5.0)), mmax=g["mmax"] - G.DM / 2, corner=g["corner"]))
    # fifth column: the units with the limit at 25.5 deg S over the legend
    sub = gs[:, 4].subgridspec(2, 1, height_ratios=[1.6, 1], hspace=0.05)
    m = M.domain_map(fig, (sub[0],), MAP_EXT, labels=None, trench=True)
    fp = gpd.read_file(CP.ROOT / "data/raw/shapes/interface_footprints.geojson")
    fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
    box = shapely.box(-85, -30.5, -60, MA.LAT)
    un = [fp["seg7"], fp["seg6"], fp["seg5"].difference(box), shapely.union_all([fp["seg4"], fp["seg5"].intersection(box)]),
          shapely.union_all([fp["seg3"], fp["seg2"]]), fp["seg1"]]
    for i, p in enumerate(un):
        m.add_geometries([p], M.PC, fc=TONES[i % 2], ec=TONES[1], lw=0.4, alpha=0.6, zorder=3)
    for la in (19.1, 23.3, 25.5, 29.9, 37):
        m.text(MAP_EXT[1] + 0.3, -la, f"{la:g}°S", fontsize=5, va="center", ha="left", color="0.3", transform=M.PC, clip_on=False)
    for s in m.spines.values():
        s.set_edgecolor("0.3")
        s.set_linewidth(0.5)
    lg = fig.add_subplot(sub[1])
    lg.axis("off")
    h, l, kw = FG.handles(U["interface"])
    h.append(plt.Line2D([], [], **OWN))
    l.append("Own rate, margin's b\n(not used)")
    lg.legend(h, l, loc="upper left", fontsize=5.6, frameon=False, handlelength=2.6, borderaxespad=0.0, **kw)
    fig.savefig(TD / "fmd_master.png", dpi=300, bbox_inches="tight")
    x = pd.DataFrame(rows)
    x.to_csv(TD / "fmd_master.csv", index=False, float_format="%.4g")
    return x


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    print(main().round(3).to_string(index=False))
    print(TD / "fmd_master.png")
