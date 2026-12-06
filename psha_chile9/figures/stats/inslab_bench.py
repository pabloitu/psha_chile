"""Depths of the sources against Riedel-Hornig et al. (2026) on matched events of 2017-2021 (topic 37 H: psha_chile8
model/inslab/bench.py fig_bench, redrawn on the catalogue build of config/fig.yaml): top, depth minus Riedel-Hornig
against the Riedel-Hornig depth, per source, inside and outside the flat slab (27-33° S), dots and the median per
20 km; bottom, for Riedel-Hornig depths of 70 km or more, against the distance east of the Chile border, Potin / CSN
web and ISC-EHB L1 / ISC, coloured by latitude, with the medians north of 27° S and in the flat slab. Matching as the
depth model's (config/stats.yaml depth.rh: dt, dd; psha9.stats.depth.match), every Riedel-Hornig event (no Ml or
error cut, as bench.py). Source depths: the measured, not fixed, depth of the record each event links to in the
build (links.csv; the source tables psha9.catalog.match.table reads); ISC prime only from agency ISC; ISC-EHB L1 and L2
by depth quality. Titles as panel tags; legends without counts; page width on the darkgrid (Pablo, 1 Dec: our figure style)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.catalog import match as MT
from psha9.common import plots as P
from psha9.stats import depth as D

T0, T1 = "2017-01-01", "2022-01-01"
FLAT = (-33.0, -27.0)
REFS = {"Potin / CSN web": ("potin", "csn"), "GCCEL": ("gccel",), "ISC-EHB L1": ("ehb1",), "ISC-EHB L2": ("ehb2",), "ISC": ("isc",)}
R = D.Z["rh"]

r = pd.read_csv(P.ROOT / R["file"])
r["t"] = MT.tsec(r.Date + "T" + r.Time)
r = r.dropna(subset=["t"]).sort_values("t").reset_index(drop=True)
r["z"] = -r.Dep
cd = P.run("build")
c = pd.read_csv(cd / "catalog.csv", low_memory=False)
c["t"] = MT.tsec(c.time)
a, b = MT.tsec([T0, T1])
x = c[(c.t >= a - 60) & (c.t < b + 60)].reset_index(drop=True)
ia, ib = D.match(x.t.to_numpy(), x.lat.to_numpy(), x.lon.to_numpy(), r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), R["dt"], R["dd"])
m = x.iloc[ia][["event_id", "lon", "lat"]].reset_index(drop=True)
q = r.iloc[ib].reset_index(drop=True)
m["r_z"], m["r_lat"], m["r_lon"] = q.z.to_numpy(), q.Lat.to_numpy(), q.Lon.to_numpy()
l = pd.read_csv(cd / "links.csv", usecols=["event_id", "src", "src_id", "origin_id"], low_memory=False)
l = l[l.event_id.isin(m.event_id)].astype({"src_id": str, "origin_id": str})
for s in ("potin", "csn", "gccel", "iscehb", "isc"):
    e = pd.read_csv(MT.table(s, "events"), low_memory=False, dtype={"src_id": str, "origin_id": str})
    y = l[l.src == s].merge(e[["src_id", "origin_id", "depth", "depth_fixed", "depth_quality", "agency"]], on=["src_id", "origin_id"])
    y = y[y.depth.notna() & (y.depth_fixed != True)]  # noqa: E712
    if s == "isc":
        y = y[y.agency == "ISC"]
    if s == "iscehb":
        for k in ("L1", "L2"):
            m["ehb" + k[1]] = m.event_id.map(y[y.depth_quality == k].groupby("event_id").depth.first())
        continue
    m[s] = m.event_id.map(y.groupby("event_id").depth.first())
m["east"] = D.east_km(m.r_lon, m.r_lat)
m["flat"] = (m.r_lat >= FLAT[0]) & (m.r_lat <= FLAT[1])
print(len(m), "matched;", {k: int(m[list(v)].notna().any(axis=1).sum()) for k, v in REFS.items()})

P.apply()
fig, axs = plt.subplots(2, 2, figsize=(6.9, 5.4), layout="constrained")
for ax in axs.flat:
    P.darkgrid(ax)
cols = dict(zip(REFS, P.SERIES))
for ax, (tag, sel) in zip(axs[0], (("Flat slab, 27–33° S", m.flat), ("Outside the flat slab", ~m.flat))):
    for name, keys in REFS.items():
        dz = m[list(keys)].bfill(axis=1).iloc[:, 0] - m.r_z
        k = sel & dz.notna()
        if k.sum() < 20:
            continue
        ax.scatter(m.r_z[k], dz[k], s=1.2, color=cols[name], alpha=0.25, lw=0, rasterized=True)
        zb = np.arange(0, 301, 20)
        med = [np.median(dz[k & (m.r_z >= a) & (m.r_z < a + 20)]) if (k & (m.r_z >= a) & (m.r_z < a + 20)).sum() >= 10 else np.nan for a in zb]
        ax.plot(zb + 10, med, color=cols[name], lw=1.4, label=name)
    ax.axhline(0, color="0.3", lw=0.6)
    ax.set(xlim=(0, 300), ylim=(-80, 60), xlabel="Riedel-Hornig depth (km)", ylabel="Depth − Riedel-Hornig (km)")
    ax.text(0.02, 0.98, tag, transform=ax.transAxes, va="top", fontsize=6.5)
    ax.legend(loc="lower left", fontsize=5.5, frameon=False, handlelength=1.6)
for ax, keys, name in zip(axs[1], (("potin", "csn"), ("ehb1", "isc")), ("Potin / CSN web", "ISC-EHB L1, ISC")):
    dz = m[list(keys)].bfill(axis=1).iloc[:, 0] - m.r_z
    k = dz.notna() & (m.r_z >= 70)
    sc = ax.scatter(m.east[k], dz[k], c=m.r_lat[k], s=1.5, cmap="viridis", alpha=0.5, lw=0, rasterized=True)
    xb = np.arange(-200, 301, 25)
    for lab, sel, ls in (("north of 27° S", m.r_lat > FLAT[1], "--"), ("27–33° S", m.flat, "-")):
        med = [np.median(dz[k & sel & (m.east >= a) & (m.east < a + 25)]) if (k & sel & (m.east >= a) & (m.east < a + 25)).sum() >= 10 else np.nan for a in xb]
        ax.plot(xb + 12.5, med, color="k", ls=ls, lw=1.2, label=f"Median, {lab}")
    ax.axvline(0, color="0.4", lw=0.8, ls=":")
    ax.axhline(0, color="0.3", lw=0.6)
    ax.set(xlim=(-200, 300), ylim=(-80, 60), xlabel="Distance east of the Chile border (km)", ylabel="Depth − Riedel-Hornig (km)")
    ax.text(0.02, 0.98, f"{name}, Riedel-Hornig depth ≥ 70 km", transform=ax.transAxes, va="top", fontsize=6.5)
    ax.legend(loc="lower left", fontsize=5.5, frameon=False, handlelength=1.6)
    cb = fig.colorbar(sc, ax=ax, label="Latitude (°)", shrink=0.8)
    cb.outline.set_visible(False)
P.save(fig, "stats", "inslab_bench")
