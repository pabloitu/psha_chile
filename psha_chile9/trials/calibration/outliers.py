"""Trial, not used (CAT_04 task 7): events with interface weight > 0 west of the western edge or more than 50 km
outside the interface footprints of data-08, with their basis and location source."""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

import common as K

C = K.C
c, g = K.load()
o = C.classify(g)[0]
fp = gpd.read_file(K.ROOT / C.S["data"] / "interface_footprints.geojson")
print(fp.drop(columns="geometry").head(10).to_string())
ap = gpd.read_file(K.ROOT / C.S["data"] / "antarctic_plane.geojson")
u = C.to_utm(shapely.union_all([fp.union_all(), ap.union_all()]))
dist = shapely.distance(shapely.points(*C.utm(g.lon.to_numpy(), g.lat.to_numpy())), u) / 1e3
k = (o.w_interface > 0).to_numpy() & (g.west.to_numpy() | (dist > 50))
cols = ["event_id", "time", "lon", "lat", "mw", "depth", "depth_sigma", "depth_src", "loc_src", "a6_class_hint"]
x = c.loc[k, cols].copy()
x["w_interface"], x["rule"], x["basis"] = o.w_interface[k], o.rule[k], o.basis[k]
x["west_of_edge"], x["km_outside_footprints"], x["top"] = g.west[k], dist[k].round(1), g.top[k].round(1)
x = x.sort_values("km_outside_footprints", ascending=False)
x.to_csv(K.OUT / "outliers.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
print(len(x), "events; Mw >= 4.5:", int((x.mw >= 4.45).sum()))
print(x[x.mw >= 4.45].to_string(index=False))
print(x.groupby(["rule", "west_of_edge"]).size())
