"""CAT_08 trial (not used): the three trial planes (geojson, surface, area), the events whose class weights change,
class totals south of 45° S, what enters the crustal fits, and the Antarctic budget and Mmax per case.

Usage: python trials/antarctic_rule/analyse.py   (after classify_cases.py off and on)
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from shapely.geometry import LineString, Polygon

from psha9.data_processing.build import plane, trench

D = Path(__file__).parent
ROOT = D.parents[1]
CASES = {"a4555": -45.55, "b4620": -46.2, "c4700": -47.0}
DIP, Z0, BOT = 15.0, 5.0, 50.0
W = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise"]
ST = yaml.safe_load((ROOT / "config/stats.yaml").read_text())
AN = ST["geodetic"]["antarctic"]
MU = ST["geodetic"]["mu"]
pb = json.load(open(ROOT / "data/raw/trenches/pb2002_antarctic_trench_2026-11-15.geojson"))


def area(e):
    xyz = lambda q: np.c_[(6371 - q[:, 2]) * np.cos(np.radians(q[:, 1])) * np.cos(np.radians(q[:, 0])),
                          (6371 - q[:, 2]) * np.cos(np.radians(q[:, 1])) * np.sin(np.radians(q[:, 0])), (6371 - q[:, 2]) * np.sin(np.radians(q[:, 1]))]
    P = [xyz(q) for q in e]
    s = 0.0
    for p, q in zip(P, P[1:]):
        for i in range(len(p) - 1):
            s += np.linalg.norm(np.cross(p[i + 1] - p[i], q[i] - p[i])) / 2 + np.linalg.norm(np.cross(q[i + 1] - q[i], p[i + 1] - q[i])) / 2
    return s


# planes
rows, feats = [], []
for k, la, dp in [("current", -45.55, 30.0)] + [(k, la, DIP) for k, la in CASES.items()]:
    e = plane(trench(pb, "AN\\SA", la, 10.0), dp, Z0, Z0, BOT, 9)
    A = area(e)
    g = AN["chi"] * MU * A * 1e6 * AN["v"]
    rows.append(dict(case=k, lat_north=la, dip=dp, width_downdip_km=(BOT - Z0) / np.sin(np.radians(dp)),
                     width_map_km=(BOT - Z0) / np.tan(np.radians(dp)), trench_km=float(np.hypot(*np.diff(e[0, :, :2], axis=0).T).sum()),
                     area_km2=A, budget_Nm_yr=g, mmax_strasser=4.441 + 0.846 * np.log10(A)))
    if k != "current":
        pd.DataFrame([dict(edge=i, lon=p[0], lat=p[1], depth=p[2]) for i, ed in enumerate(e) for p in ed]).round(4).to_csv(D / f"plane_{k}_edges.csv", index=False)
    feats += [dict(case=k, kind="footprint", geometry=Polygon(np.vstack([e[0, :, :2], e[-1, ::-1, :2]]))),
              dict(case=k, kind="contour_50km", geometry=LineString(e[-1, :, :2]))]
pl = pd.DataFrame(rows)
pl["area_vs_current"] = pl.area_km2 / pl.area_km2.iloc[0]
pl.round(3).to_csv(D / "planes.csv", index=False)
gpd.GeoDataFrame(feats, crs="EPSG:4326").to_file(D / "planes.geojson", driver="GeoJSON")
print(pl.round(2).to_string(index=False))

# events
c = pd.read_csv(ROOT / "runs/catalog/cat-22/catalog.csv", low_memory=False,
                usecols=["event_id", "time", "lon", "lat", "depth", "depth_sigma", "depth_kind", "strike1", "dip1", "rake1", "mw", "nonquake"])
c["yr"] = c.time.str[:4].astype(int)
O = {k: pd.read_csv(D / f"classes_{k}.csv", low_memory=False).set_index("event_id") for k in ["off", *CASES]}
G = {k: pd.read_csv(D / f"geometry_{k}.csv", low_memory=False).set_index("event_id") for k in ["off", *CASES]}
c = c.set_index("event_id")
m45 = (c.mw >= 4.45) & c.nonquake.isna()
ch = pd.Series(False, index=c.index)
for k in CASES:
    ch |= (O[k][W] - O["off"][W]).abs().sum(axis=1) > 1e-6
north = ch & m45 & (c.lat >= -45.0)
dn = pd.concat([(O[k][W] - O["off"][W])[north].abs().max().rename(k) for k in CASES], axis=1)
print("north of 45 S, Mw >= 4.5, weights changed:", int(north.sum()), "largest change per class:\n", dn.round(4).to_string())

comp = pd.read_csv(ROOT / "runs/stats/stats-11/completeness.csv")


def tc(unit, m):
    t = comp[comp.unit == unit].sort_values("mw_from")
    t = t[t.mw_from <= m + 1e-9]
    return t.complete_since.iloc[-1] if len(t) else np.inf


def label(o):
    w = o[W].to_numpy()
    i = w.argmax(1)
    s = np.array(["interface", "in-slab", "crustal", "outer rise"])[i]
    return np.where(w.max(1) >= 0.8 - 1e-9, s, "split")


k = ch & m45 & (c.lat < -45.0)
t = c[k].copy()
t["date"] = t.time.str[:10]
t["d_trench_km"] = G["off"].d_an[k]
for q in CASES:
    t[f"plane_{q}"] = G[q].top[k].where(G[q].top[k].notna() & (c.lat[k] < -45.55))
t["old"] = [" / ".join(f"{v:.2f}" for v in r) for r in O["off"][W][k].to_numpy()]
t["old_rule"] = O["off"].rule[k]
for q in CASES:
    t[f"new_{q}"] = [" / ".join(f"{v:.2f}" for v in r) for r in O[q][W][k].to_numpy()]
    t[f"rule_{q}"] = O[q].rule[k]
t["mech"] = np.where(t.rake1.notna(), t.strike1.round(0).astype("Int64").astype(str) + "/" + t.dip1.round(0).astype("Int64").astype(str) + "/"
                     + t.rake1.round(0).astype("Int64").astype(str), "")
t["crustal_sub"] = c.lat[k].map(lambda _: "")
for q in CASES:
    t["crustal_sub"] = np.where((O[q].w_crustal[k] > 0) & (t.crustal_sub == ""), O[q].sub_crustal[k].fillna(""), t.crustal_sub)
z = G["off"].zone[k]
t["crustal_fit"] = [m >= 4.95 and z0 in ("forearc", "arc", "backarc", "patagonia") and y >= tc(z0, m) for m, y, z0 in zip(t.mw, t.yr, z)]
t["inslab_window"] = (t.mw >= 4.95) & (t.yr >= 1964)
t["crustal_pattern"] = [m >= 4.95 and y >= tc("interface", m) for m, y in zip(t.mw, t.yr)]
cols = ["date", "mw", "lat", "lon", "depth", "depth_sigma", "depth_kind", "d_trench_km", *[f"plane_{q}" for q in CASES], "old", "old_rule",
        *[x for q in CASES for x in (f"new_{q}", f"rule_{q}")], "mech", "crustal_sub", "crustal_fit", "crustal_pattern", "inslab_window"]
t = t.sort_values("time")[cols]
t.round(2).to_csv(D / "events_changed.csv")
print("south of 45 S, Mw >= 4.5, weights changed:", len(t))

# totals south of 45 S and the crustal fits
s45 = m45 & (c.lat < -45.0)
tot = pd.DataFrame({q: O[q][W][s45].sum() for q in ["off", *CASES]}).T
tot["antarctic_interface"] = [O[q].w_interface[s45 & (c.lat < -45.55)].sum() for q in tot.index]
tot.round(2).to_csv(D / "totals_south45.csv")
print(tot.round(2).to_string())
fit = []
for q in ["off", *CASES]:
    o = O[q][s45]
    z = o.sub_crustal.fillna("")
    for u in ("forearc", "arc", "backarc", "patagonia"):
        x = (z == u) & (o.w_crustal > 0)
        y = c[s45][x]
        ok = np.array([m >= 4.95 and yr >= tc(u, m) for m, yr in zip(y.mw, y.yr)], bool)
        fit.append(dict(case=q, unit=u, weighted=float(o.w_crustal[x].sum()), weighted_in_fit=float(o.w_crustal[x][ok].sum()),
                        events_in_fit=int(ok.sum())))
fit = pd.DataFrame(fit).pivot(index="unit", columns="case")
fit.round(2).to_csv(D / "crustal_fit_south45.csv")
print(fit.round(2).to_string())
