"""The events of the in-slab depth model on trench-normal sections, catalogue and Riedel-Hornig apart (topic 37 AG:
psha_chile8 model/inslab/figs.py sections with the SECT_EVENTS latitudes, on the STATS run of config/fig.yaml), and a
second figure with only the events in both, each drawn at its catalogue and its Riedel-Hornig hypocentre joined by a
line (Pablo, 1 Dec: the same events, to see the difference of location). Pablo, 1 Dec: in the section format of
37 AH/AI (inslab_sections.py, whose projection, slab and relief are imported): a map of the swaths with the trench and
the Slab2 top at 50, 100 and 200 km, and per section on the darkgrid the relief above (land × 3), the Slab2 plate and
the events within ±50 km of the line. Pairs: catalogue events of the depth set against the Riedel-Hornig events of
the set with the depth model's matching (config/stats.yaml depth.rh dt, dd; psha9.stats.depth.match), times from
the classified catalogue and, for Riedel-Hornig, the run's decimal year (exact; the file's ids repeat)."""
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import shapely

from inslab_sections import EXAG, STRIP, SWATH, TOPO, X0, X1, profile, project, slab, unproject
from stats_common import ST

from psha9.catalog import match as MT
from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.stats import depth as D

LATS = [-20.0, -21.5, -23.0, -27.0, -30.0, -33.0, -36.0, -38.0]
ZMAX = 220.0
SRC = {"catalogue": ("Catalogue", P.SERIES[1]), "rh": ("Riedel-Hornig", P.SERIES[0])}


def pairs(ev):
    """Catalogue and Riedel-Hornig hypocentres of the same events: one row per pair, columns c_* and r_*."""
    c = ev[ev.source == "catalogue"].copy()
    r = ev[ev.source == "rh"].copy()
    t = pd.read_csv(P.run("classes") / "catalog.csv", usecols=["event_id", "time"], low_memory=False).set_index("event_id").time
    c["t"] = MT.tsec(c.id.map(t).str[:23])
    r["t"] = (r.yr - 1970) * 365.2425 * 86400 + (pd.Timestamp("1970-01-01") - pd.Timestamp("1900-01-01")).total_seconds()
    c, r = c.dropna(subset=["t"]).sort_values("t").reset_index(drop=True), r.dropna(subset=["t"]).sort_values("t").reset_index(drop=True)
    ia, ib = D.match(c.t.to_numpy(), c.lat.to_numpy(), c.lon.to_numpy(), r.t.to_numpy(), r.lat.to_numpy(), r.lon.to_numpy(), D.Z["rh"]["dt"], D.Z["rh"]["dd"])
    a, b = c.iloc[ia].reset_index(drop=True), r.iloc[ib].reset_index(drop=True)
    return pd.concat([a[["lon", "lat", "z", "mw"]].add_prefix("c_"), b[["lon", "lat", "z"]].add_prefix("r_")], axis=1)


def figure(ev, pr, name):
    _, ftop = slab("dep")
    top, _ = slab("dep")
    _, fthk = slab("thk")
    tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench"]).geometry
    line = shapely.line_merge(shapely.union_all(tr))
    line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
    prof = [profile(line, la) for la in LATS]
    names = "ABCDEFGH"
    P.apply(6.5)
    fig = plt.figure(figsize=(6.9, 5.8), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.02, hspace=0.02)
    gs = fig.add_gridspec(4, 3, width_ratios=[1.5, 1.6, 1.6])
    ext = [-76.5, -65.5, min(LATS) - 1.2, max(LATS) + 1.2]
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
    for i, (p, lat, nm) in enumerate(zip(prof, LATS, names)):
        ax = fig.add_subplot(gs[i // 2, 1 + i % 2])
        P.darkgrid(ax)
        if pr is None:
            for k, (_, col) in SRC.items():
                q = ev[ev.source == k]
                u, v = project(q.lon.to_numpy(), q.lat.to_numpy(), p)
                j = np.abs(v) <= STRIP
                ax.scatter(u[j], q.z.to_numpy()[j], s=0.8 if k == "rh" else 1.2, color=col, alpha=0.35, lw=0, zorder=2.8, rasterized=True)
        else:
            uc, vc = project(pr.c_lon.to_numpy(), pr.c_lat.to_numpy(), p)
            ur, vr = project(pr.r_lon.to_numpy(), pr.r_lat.to_numpy(), p)
            j = (np.abs(vc) <= STRIP) | (np.abs(vr) <= STRIP)
            seg = np.stack([np.c_[uc[j], pr.c_z.to_numpy()[j]], np.c_[ur[j], pr.r_z.to_numpy()[j]]], 1)
            ax.add_collection(matplotlib.collections.LineCollection(seg, colors="0.35", lw=0.25, alpha=0.4, zorder=2.6, rasterized=True))
            ax.scatter(uc[j], pr.c_z.to_numpy()[j], s=1.2, color=SRC["catalogue"][1], alpha=0.6, lw=0, zorder=2.8, rasterized=True)
            ax.scatter(ur[j], pr.r_z.to_numpy()[j], s=1.2, color=SRC["rh"][1], alpha=0.6, lw=0, zorder=2.9, rasterized=True)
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
        ax.axvline(0, color="0.3", lw=0.5, zorder=3)
        ax.set_xlim(X0, X1)
        ax.set_ylim(ZMAX, yb + 2)
        ax.set_aspect(1)
        ax.set_yticks([0, 50, 100, 150, 200])
        ax.text(0.98, 0.06, f"{nm}  {-lat:.1f}° S", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
        ax.tick_params(labelleft=i % 2 == 0, labelbottom=i // 2 == 3, length=0)
        if i % 2 == 0:
            ax.set_ylabel("Depth (km)")
        if i // 2 == 3:
            ax.set_xlabel("Distance from the trench (km)")
    h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=c, label=n + (" hypocentre" if pr is not None else "")) for n, c in SRC.values()]
    if pr is not None:
        h.append(plt.Line2D([], [], color="0.35", lw=0.6, label="Same event"))
    h += [plt.Line2D([], [], color="k", lw=0.9, label="Slab2 top"), plt.Line2D([], [], color="0.4", lw=0.4, label="Slab2 top + thickness")]
    fig.legend(handles=h, loc="outside lower center", ncol=len(h), fontsize=5.5, frameon=False, handlelength=1.8, columnspacing=1.2)
    P.save(fig, "stats", name)


ev = pd.read_csv(ST / "depth_events.csv", low_memory=False).sort_values("mw")
figure(ev, None, "inslab_sections_events")
pr = pairs(ev)
dz = pr.c_z - pr.r_z
dh = D.hav(pr.c_lat, pr.c_lon, pr.r_lat, pr.r_lon)
print(len(pr), "pairs; catalogue − RH depth median", round(dz.median(), 1), "km, nmad", round(1.4826 * (dz - dz.median()).abs().median(), 1),
      "; epicentre distance median", round(dh.median(), 1), "km; dup flags", int(ev.dup.sum()))
figure(ev, pr, "inslab_sections_matched")
