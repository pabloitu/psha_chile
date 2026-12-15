"""Fault maps of the deck on the gray basemap: GEM against CHAF, database A against B, Magallanes-Fagnano.
Same inputs and colours as model/faults/figs.py and figs_b.py; one row of panels, the main map as tall as the insets."""
import sys

import numpy as np
import geopandas as gpd

import figs as F

FLT = F.P8 / "model/faults"
sys.path.insert(0, str(FLT))
import db as D  # noqa: E402
import geo  # noqa: E402
from chaf import CITIES  # noqa: E402

P = F.P
plt = F.plt
DATE = "2026-11-15"
A = F.P8 / f"data/faults/faults_gem_extra_{DATE}.shp"
B = F.P8 / f"data/faults/faults_B_{DATE}.gpkg"
GEM = F.P8 / f"data/faults/faults_{DATE}.gpkg"
ACT = {"Proved": "#a50f15", "Probable": "#e0641e", "Possible": "#c9a227"}
GEM_C, MATCH_C = "#111111", "#2b8cbe"
A_C, B_C, BOTH_C = "#2166ac", "#e0641e", "0.35"
MAIN = (-77.0, -64.6, -56.0, -17.0)
NORTH = ("Northern Chile", (-71.0, -68.4, -24.6, -18.8))
SCL = ("Santiago–Valparaíso", (-72.0, -69.8, -34.6, -32.4))
SCL_Z = ("Santiago–Valparaíso", (-71.9, -70.35, -34.05, -32.5))
CON = ("Concepción–Arauco", (-74.2, -72.2, -38.6, -36.4))
LOFS = ("Liquiñe–Ofqui", (-75.6, -71.0, -47.2, -38.0))
SHORT = {"Santiago centro": "Santiago"}


def lines(ax, geoms, **kw):
    import cartopy.crs as ccrs
    for g in geoms:
        for p in (g.geoms if g.geom_type == "MultiLineString" else [g]):
            x, y = p.xy
            ax.plot(x, y, transform=ccrs.PlateCarree(), solid_capstyle="round", **kw)


def layout(small):
    """Main map, northern Chile, Liquine-Ofqui, and a column with the small insets; all one height."""
    import cartopy.crs as ccrs
    from pituplots.maps import dress_map
    pc = ccrs.PlateCarree()
    fig = plt.figure(figsize=(13, 7.4))
    gs = fig.add_gridspec(len(small), 4, width_ratios=[0.33, 0.47, 0.52, 0.62], wspace=0.06, hspace=0.12)
    axs = [fig.add_subplot(gs[:, 0], projection=pc), fig.add_subplot(gs[:, 1], projection=pc),
           fig.add_subplot(gs[:, 2], projection=pc)] + [fig.add_subplot(gs[i, 3], projection=pc) for i in range(len(small))]
    panels = [("", MAIN), NORTH, LOFS] + small
    for j, (ax, (t, e)) in enumerate(zip(axs, panels)):
        dress_map(ax, e, basemap=str(F.BASEMAP), coastline=False, gridlines=False)
        if t:
            ax.set_title(t, fontsize=11, loc="left", pad=4)
    for t, e in panels[1:]:
        axs[0].plot([e[0], e[1], e[1], e[0], e[0]], [e[2], e[2], e[3], e[3], e[2]], color="0.2", lw=0.7, ls="--",
                    transform=pc, zorder=6)
    return fig, axs, panels


def cities(ax, e, main):
    import cartopy.crs as ccrs
    for n, (x, y) in CITIES.items():
        if e[0] < x < e[1] and e[2] < y < e[3]:
            ax.plot(x, y, "o", ms=3.5 if main else 5.5, mfc="white", mec=P.INK, mew=0.9, transform=ccrs.PlateCarree(), zorder=7)
            if not main and n != "Santiago Peñalolén":
                ax.text(x + 0.05, y + 0.05, SHORT.get(n, n), fontsize=8.5, transform=ccrs.PlateCarree(), zorder=7,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.6))


def fig_gem_chaf():
    from matplotlib.lines import Line2D
    gem = gpd.read_file(GEM, layer="faults")
    ch = D.read(D.CHAF)
    ch["seg2"] = D.match(ch, gem, d=2.0).seg
    um = ch[ch.seg2 < 0]
    import matplotlib.patheffects as pe
    fig, axs, panels = layout([SCL_Z])
    for j, (ax, (_, e)) in enumerate(zip(axs, panels)):
        lw = 0.7 if j == 0 else 1.3
        lines(ax, ch[ch.seg2 >= 0].geometry, color=MATCH_C, lw=lw * 2.6, alpha=0.5, zorder=3)
        for a in ("Possible", "Probable", "Proved"):
            lines(ax, um[um.activity == a].geometry, color=ACT[a], lw=lw, zorder=4)
        halo = [pe.Stroke(linewidth=lw * 0.8 + 1.2, foreground="white"), pe.Normal()] if j else None
        lines(ax, gem.geometry, color=GEM_C, lw=lw * 0.8, zorder=5, path_effects=halo)
        cities(ax, e, j == 0)
    h = [Line2D([], [], color=GEM_C, lw=1.2, label="GEM"),
         Line2D([], [], color=MATCH_C, lw=3, alpha=0.6, label="CHAF on a GEM trace (2 km)")]
    h += [Line2D([], [], color=ACT[a], lw=2, label=f"CHAF only: {a.lower()}") for a in ACT]
    h += [Line2D([], [], ls="", marker="o", mfc="white", mec=P.INK, label="city")]
    axs[3].legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, -0.08), fontsize=9.5, frameon=False)
    F.save(fig, "flt_gem_chaf")


def fig_ab():
    from matplotlib.lines import Line2D
    a = gpd.read_file(A).to_crs("EPSG:4326")
    b = gpd.read_file(B, layer="faults")
    ta, tb = geo.tree(a.geometry.union_all()), geo.tree(b.geometry.union_all())
    a["in_other"] = [geo.near(g, tb, 5.0) for g in a.geometry]
    b["in_other"] = [geo.near(g, ta, 5.0) for g in b.geometry]
    ao, bo, both = a[a.in_other <= 0.5], b[b.in_other <= 0.5], b[b.in_other > 0.5]
    fig, axs, panels = layout([SCL, CON])
    for j, (ax, (_, e)) in enumerate(zip(axs, panels)):
        lw = 0.8 if j == 0 else 1.5
        lines(ax, both.geometry, color=BOTH_C, lw=lw, zorder=3)
        lines(ax, ao.geometry, color=A_C, lw=lw, zorder=4)
        lines(ax, bo.geometry, color=B_C, lw=lw, zorder=5)
        cities(ax, e, j == 0)
    h = [Line2D([], [], color=BOTH_C, lw=2, label="in A and B (within 5 km)"),
         Line2D([], [], color=A_C, lw=2, label="only in A (GEM)"),
         Line2D([], [], color=B_C, lw=2, label="only in B (CSN)"),
         Line2D([], [], ls="", marker="o", mfc="white", mec=P.INK, label="city")]
    fig.legend(handles=h, loc="lower center", ncol=4, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 0.02))
    F.save(fig, "flt_A_B")


def fig_fagnano():
    import cartopy.crs as ccrs
    from matplotlib.lines import Line2D
    from pituplots.maps import dress_map
    pc = ccrs.PlateCarree()
    g = gpd.read_file(GEM, layer="faults")
    s = g[g.system == "Magallanes–Fagnano"].reset_index(drop=True)
    sara = D.read(D.SARA).set_index("id_seg")
    full = sara.geometry.loc[s.gem_id].values
    a = gpd.read_file(A).to_crs("EPSG:4326")
    keep = a[a.system == "Magallanes–Fagnano"]
    fig = plt.figure(figsize=(13, 4.6))
    ax = fig.add_subplot(projection=pc)
    dress_map(ax, (-75.0, -65.0, -55.6, -52.4), basemap=str(F.BASEMAP), coastline=False, gridlines=True)
    col = {"CL": "#2166ac", "AR": "#e0641e"}
    for f, geom in zip(s.fid, full):
        lines(ax, [geom], color=col[f[:2]], lw=0.9, ls=(0, (3, 2)), zorder=4)
    for r in keep.itertuples():
        lines(ax, [r.geometry], color=col[r.fid[:2]], lw=2.6, zorder=5)
    ax.plot([D.BORDER, D.BORDER], [-55.3, -52.6], color="0.3", lw=0.8, ls=":", transform=pc)
    x, y = CITIES["Puerto Williams"]
    ax.plot(x, y, "o", ms=6, mfc="white", mec=P.INK, transform=pc, zorder=6)
    ax.text(x + 0.06, y - 0.15, "Puerto Williams", fontsize=9, transform=pc)
    h = [Line2D([], [], color=col["CL"], lw=2.6, label="Chilean segments, model"),
         Line2D([], [], color=col["AR"], lw=2.6, label="Argentine segments, model"),
         Line2D([], [], color="0.3", lw=0.9, ls=(0, (3, 2)), label="all GEM traces"),
         Line2D([], [], color="0.3", lw=0.8, ls=":", label="border")]
    ax.legend(handles=h, loc="upper right", fontsize=9.5, frameon=True, framealpha=0.85)
    F.save(fig, "flt_fagnano")


def run():
    F.style()
    gpd.options.io_engine = "pyogrio"
    fig_gem_chaf()
    fig_ab()
    fig_fagnano()


if __name__ == "__main__":
    run()
