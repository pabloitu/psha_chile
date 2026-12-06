"""Trial (DATA_03, choice d): the arc as the main range at half its height.

On each parallel of the topography (topo_masked.tif, averaged to `cell` degrees and smoothed with a Gaussian of `sig`
km): the crest is the highest point within `win` degrees of the centre of the arc as it is now (where there is no arc,
of the volcanic front); the base on each side is the lowest land within `base` degrees of the crest; each foot is
where the profile falls below half way between crest and base, going out from the crest. Both feet are smoothed along
latitude over `sm` degrees. Writes <out>/arc_fwhm.geojson (the band) and feet.csv. Trial, not used.
Usage: python arc_fwhm.py <out folder>
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from rasterio.enums import Resampling
from scipy.ndimage import gaussian_filter
from shapely.geometry import LineString, Polygon

from psha9.data_processing import build as B

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
cell, sig, win, base, sm, south = 0.05, 10.0, 1.0, 2.0, 1.0, -46.0
arc = gpd.read_file(B.ROOT / "data/raw/shapes/crustal_classes.geojson").set_index("cls").geometry["arc"]
with rasterio.open(B.ROOT.parent / "data/basemaps/basemap_chile_gray/topo_masked.tif") as r:
    f = int(round(cell / r.res[0]))
    z = r.read(1, out_shape=(r.height // f, r.width // f), resampling=Resampling.average)
    b = r.bounds
z = np.where(z < -1000, 0, z)
z = gaussian_filter(z, sig / (111.2 * cell))
xs = b.left + (np.arange(z.shape[1]) + 0.5) * cell
ys = b.top - (np.arange(z.shape[0]) + 0.5) * cell

rows = []
for i, y in enumerate(ys):
    if y < south:
        break
    s = arc.intersection(LineString([(-90, y), (-55, y)]))
    if s.is_empty:
        continue
    c0 = (s.bounds[0] + s.bounds[2]) / 2
    p = z[i]
    k = np.where(np.abs(xs - c0) <= win)[0]
    j = k[np.argmax(p[k])]
    lw = np.where((xs >= xs[j] - base) & (xs < xs[j]) & (p > 0))[0]
    le = np.where((xs <= xs[j] + base) & (xs > xs[j]))[0]
    hw, he = (p[j] + p[lw].min()) / 2, (p[j] + p[le].min()) / 2
    w = j - np.argmax(p[j::-1] < hw)
    e = j + np.argmax(p[j:] < he)
    rows.append({"lat": y, "crest": xs[j], "z_crest": p[j], "west": xs[w], "east": xs[e], "h_west": hw, "h_east": he})
t = pd.DataFrame(rows)
n = int(sm / cell)
for k in ("west", "east"):
    t[k + "_s"] = t[k].rolling(n, center=True, min_periods=1).mean()
t.round(3).to_csv(out / "feet.csv", index=False)
g = Polygon(np.vstack([t[["west_s", "lat"]].to_numpy(), t[["east_s", "lat"]].to_numpy()[::-1]]))
gpd.GeoDataFrame([{"name": "arc, half height", "geometry": g}], crs=B.CRS).to_file(out / "arc_fwhm.geojson",
                                                                                    driver="GeoJSON")
km = (t.east_s - t.west_s) * 111.2 * np.cos(np.radians(t.lat))
print(t.iloc[::40].round(2).to_string())
print("width km: median", round(km.median()), "range", round(km.min()), round(km.max()))
