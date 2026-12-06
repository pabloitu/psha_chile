"""Trial, not used (Q-57): the reference in-slab pattern (nearest neighbour, shallow + intermediate, N(>= 5) per cell
and year from the fits) built with kernel n = 3, 4 and 5, and the ratios to n = 5 (the is-01 pattern)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psha9.inslab import build as B, common as C, smooth as S  # noqa: E402
from psha9.common.plots import apply  # noqa: E402

sys.path.insert(0, C.CFG["figs"]["pituplots"])
from pituplots.maps import dress_map  # noqa: E402

NS = [3, 4, 5]
R = C.runs()
d = B.events(R)
g = pd.read_csv(R["stats"] / "depth_cells.csv")
F = {}
for n in NS:
    tot = np.zeros(len(g))
    for c in ("intraslab_shallow", "intraslab_intermediate"):
        e = B.sel(d, c, "nn", until=d.attrs["te"])
        f = S.field(e.lon, e.lat, e.w, S.bandwidth(e.lon, e.lat, n), g.lon, g.lat)
        tot += f / f.sum() * C.fit(R, c)["rate"]
    F[n] = tot
pd.DataFrame({"lon": g.lon, "lat": g.lat, **{f"n{n}": F[n] for n in NS}}).to_csv(H / "q57_fields.csv", index=False, float_format="%.6e")
cities = C.cities()
rows = []
for name, (lo, la) in cities.items():
    near = S.hav(lo, la, g.lon.to_numpy(), g.lat.to_numpy()) <= 100.0
    rows.append(dict(city=name, **{f"N5_100km_n{n}": F[n][near].sum() for n in NS},
                     **{f"n{n}_over_n5": F[n][near].sum() / F[5][near].sum() for n in (3, 4)}))
x = pd.DataFrame(rows)
x.round(4).to_csv(H / "q57_cities.csv", index=False)
print(x.round(3).to_string(index=False))
q = pd.DataFrame({f"n{n}": F[n] for n in NS})
print("cells holding half the rate:", {n: int((np.sort(F[n])[::-1].cumsum() < 0.5 * F[n].sum()).sum()) for n in NS})
print("ratio to n5, 5-95 %:", {n: np.round(np.percentile(F[n] / F[5], [5, 50, 95]), 2).tolist() for n in (3, 4)})
apply(9)
pc = ccrs.PlateCarree()
base = ROOT / C.CFG["figs"]["basemap"]
fig = plt.figure(figsize=(17, 9.5), layout="constrained")
panels = [(F[3], "n = 3"), (F[4], "n = 4"), (F[5], "n = 5 (is-01)"), (F[3] / F[5], "n = 3 / n = 5"), (F[4] / F[5], "n = 4 / n = 5")]
for j, (v, t) in enumerate(panels):
    ax = fig.add_subplot(1, 5, j + 1, projection=pc)
    dress_map(ax, [-76.0, -63.0, -44.0, -15.0], basemap=str(base), gridlines=j == 0)
    r = "/" in t
    s = ax.scatter(g.lon, g.lat, c=v if r else np.log10(v), s=3.2, marker="s", lw=0, transform=pc, rasterized=True, zorder=3,
                   cmap="RdBu_r" if r else "magma_r", norm=matplotlib.colors.LogNorm(0.5, 2.0) if r else matplotlib.colors.Normalize(-5.5, -2.0))
    for lo, la in cities.values():
        ax.plot(lo, la, "k^", ms=3, transform=pc, zorder=4)
    fig.colorbar(s, ax=ax, orientation="horizontal", shrink=0.85, pad=0.02,
                 label="ratio" if r else "log₁₀ N(≥ 5) per cell and year")
    ax.set_title(t, fontsize=12)
fig.suptitle("Q-57: in-slab pattern (shallow + intermediate, nearest neighbour) with kernel n = 3, 4, 5", x=0.01, ha="left")
fig.savefig(H / "q57_fields.png", dpi=150)
