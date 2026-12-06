"""One-off (DATA_03, choice d): draft of the arc on the main cordillera at 15.5-27.5° S, for Pablo to redraw.

Volcanic front: the westernmost mainland GVP Holocene volcano in each `bin` of latitude (trials/data_qgis/volcanoes), linear
between bins, smoothed over `sm` degrees. The arc is the band from `west` km west to `east` km east of the front; from
`j0` to `j1` it blends linearly into the arc as it is, which is kept south of `j1`. Writes <out>/crustal_classes.geojson
(only the arc changes); tidy_classes.py then rebuilds the other classes.
Usage: python arc_north.py <out folder>
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import LineString, Polygon, box

from psha9.data_processing import build as B

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
north, j0, j1, bin_, sm, west, east, dy = -15.5, -26.5, -27.5, 0.5, 1.0, 25.0, 45.0, 0.02
c = gpd.read_file(B.ROOT / "data/raw/shapes/crustal_classes.geojson")
arc = c.set_index("cls").geometry["arc"]
v = gpd.read_file(B.ROOT / "trials/data_qgis/volcanoes/volcanoes_gvp.shp")
v = v[v.lat.between(j1 - 1, north + 1) & (v.lon > -75)]
v["b"] = np.floor(v.lat / bin_) * bin_ + bin_ / 2
f = v.loc[v.groupby("b").lon.idxmin(), ["b", "lon", "lat"]].sort_values("lat")
y = np.linspace(north + 0.1, j1, int(round((north + 0.1 - j1) / dy)) + 1)
x = np.interp(y, f.lat, f.lon)
x = pd.Series(x).rolling(int(sm / dy), center=True, min_periods=1).mean().to_numpy()
k = 111.2 * np.cos(np.radians(y))
w, e = x - west / k, x + east / k
t = np.clip((j0 - y) / (j0 - j1), 0, 1)
for i, yy in enumerate(y):
    if t[i] > 0:
        a, _, b, _ = arc.intersection(LineString([(-90, yy), (-55, yy)])).bounds
        w[i], e[i] = (1 - t[i]) * w[i] + t[i] * a, (1 - t[i]) * e[i] + t[i] * b
band = Polygon(np.vstack([np.c_[w, y], np.c_[e, y][::-1]]))
new = shapely.union(arc.intersection(box(-180, -90, 0, j1 + dy)), band).buffer(1e-9).buffer(-1e-9)
cea = "+proj=cea +lat_ts=-33"
km2 = lambda g: round(gpd.GeoSeries([g], crs=B.CRS).to_crs(cea).area.iloc[0] / 1e6)
print("front bins", len(f), "arc km2", km2(arc), "->", km2(new), new.geom_type)
c["geometry"] = [new if n == "arc" else g for n, g in zip(c.cls, c.geometry)]
c.to_file(out / "crustal_classes.geojson", driver="GeoJSON")
gpd.GeoDataFrame({"lat": y, "geometry": gpd.points_from_xy(x, y)}, crs=B.CRS).to_file(out / "volcanic_front.geojson",
                                                                                       driver="GeoJSON")
