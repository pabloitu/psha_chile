"""One-off (DATA_03, choice b, Q-79): the arc's eastern edge moved west by `d` km between `s` and `n`, with a linear
taper of `t` degrees at both ends, so the reverse events on the eastern edge at 30-35° S fall in the backarc (Pablo,
20 Nov). Writes the arc into <out>/crustal_classes.geojson; tidy_classes.py then rebuilds the other classes.
Usage: python arc_east_30_35.py <out folder>
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely
from shapely.geometry import Point, Polygon

from psha9.data_processing import build as B

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
n, s, t, d = -29.8, -35.4, 0.4, 20.0
c = gpd.read_file(B.ROOT / "data/raw/shapes/crustal_classes.geojson")
g = c.set_index("cls").geometry
arc = shapely.segmentize(g["arc"], 0.02)
xy = np.array(arc.exterior.coords)
on = np.array([g["backarc"].distance(Point(p)) < 1e-6 for p in xy])
w = np.clip(np.minimum(xy[:, 1] - s, n - xy[:, 1]) / t, 0, 1)
xy[:, 0] -= np.where(on, w * d / (111.2 * np.cos(np.radians(xy[:, 1]))), 0)
new = shapely.make_valid(Polygon(xy))
print("moved nodes", int((on & (w > 0)).sum()), "arc km2 before", round(gpd.GeoSeries([g["arc"]], crs=B.CRS).to_crs(
    "+proj=cea +lat_ts=-33").area.iloc[0] / 1e6), "after", round(gpd.GeoSeries([new], crs=B.CRS).to_crs(
    "+proj=cea +lat_ts=-33").area.iloc[0] / 1e6))
c["geometry"] = [new if k == "arc" else v for k, v in zip(c.cls, c.geometry)]
c.to_file(out / "crustal_classes.geojson", driver="GeoJSON")
