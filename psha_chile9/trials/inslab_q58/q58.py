"""Trial, not used (Q-58): the in-slab reference pattern (nearest neighbour, n of is-02) with and without
the historical events (complete only by the historical steps, before 1964), and at each city the share of the
largest single event in the in-slab rate N(>= 5) of the cells within 100 km (and of the city's own cell)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psha9.inslab import build as B, common as C, smooth as S  # noqa: E402
from psha9.common.plots import apply  # noqa: E402

RAD, Y0 = 100.0, 1964.0
R = C.runs()
d = B.events(R)
te = d.attrs["te"]
g = pd.read_csv(R["stats"] / "depth_cells.csv")
pick = pd.read_csv(ROOT / "runs/inslab/is-02/tables/kernel_n.csv")
cities = C.cities()


def contrib(c, hist=True):
    """Per-event contribution to every cell (events x cells) of sub-class c, scaled to the class rate N(>= 5)."""
    s = d.complete & d["keep_nn"] & (d[f"W_{c}"] > 0)
    e = B.sel(d, c, "nn", until=te).assign(t=d.t[s].to_numpy(), yc=d.yc[s].to_numpy(), ev=d.event_id[s].to_numpy(), mw=d.mw[s].to_numpy())
    if not hist:
        e = e[e.t >= Y0].copy()
        e["w"] = e.w * (te - e.yc) / (te - np.maximum(e.yc, Y0))
    n = int(pick[(pick.option == "nn") & (pick.unit == c)].n.iloc[0])
    dom = C.domain(g, c)
    h = S.bandwidth(e.lon, e.lat, n)
    r = S.hav(e.lon.to_numpy()[:, None], e.lat.to_numpy()[:, None], g.lon.to_numpy()[dom][None, :], g.lat.to_numpy()[dom][None, :])
    k = np.where(r <= S.D_MAX, 1.0 / (r ** 2 + h[:, None] ** 2) ** S.POWER, 0.0)
    k = k / k.sum(1, keepdims=True) * e.w.to_numpy()[:, None]
    full = np.zeros((len(e), len(g)))
    full[:, dom] = k
    return e.reset_index(drop=True), full / full.sum() * C.fit(R, c)["rate"]


rows, maps = [], {}
for hist in (True, False):
    parts = {c: contrib(c, hist) for c in ("intraslab_shallow", "intraslab_intermediate")}
    maps[hist] = sum(p.sum(0) for _, p in parts.values())
    for name, (lo, la) in cities.items():
        near = S.hav(lo, la, g.lon.to_numpy(), g.lat.to_numpy())
        disk, cell = near <= RAD, np.argmin(near)
        ev = pd.concat([e.assign(c=p[:, disk].sum(1), c1=p[:, cell]) for c, (e, p) in parts.items()], ignore_index=True)
        ev = ev.groupby("ev").agg(c=("c", "sum"), c1=("c1", "sum"), t=("t", "first"), mw=("mw", "first")).reset_index()
        top = ev.loc[ev.c.idxmax()]
        rows.append(dict(city=name, historical=hist, N5_100km=ev.c.sum(), largest_share=ev.c.max() / ev.c.sum(),
                         largest=f"{int(top.t)} Mw {top.mw:.1f}",
                         cell_share=ev.c1.max() / ev.c1.sum(), n_events_50pct=int((ev.c.sort_values(ascending=False).cumsum() < 0.5 * ev.c.sum()).sum() + 1)))
x = pd.DataFrame(rows)
x.round(4).to_csv(H / "q58_cities.csv", index=False)
w = x.pivot(index="city", columns="historical", values=["N5_100km", "largest_share", "largest"])
print(w.to_string())
apply(9)
fig, axs = plt.subplots(1, 3, figsize=(13, 7.5), layout="constrained")
for ax, (v, t) in zip(axs, [(maps[True], "with historical events"), (maps[False], "without (from 1964)"),
                            (maps[True] / np.where(maps[False] > 0, maps[False], np.nan), "ratio with / without")]):
    s = ax.scatter(g.lon, g.lat, c=np.log10(v) if "ratio" not in t else v, s=4.0, marker="s", lw=0,
                   cmap="magma_r" if "ratio" not in t else "RdBu_r", vmin=None if "ratio" not in t else 0.5,
                   vmax=None if "ratio" not in t else 1.5, rasterized=True)
    for n, (lo, la) in cities.items():
        ax.plot(lo, la, "k^", ms=4)
    ax.set_xlim(-76, -64)
    ax.set_ylim(-46, -15.5)
    ax.set_aspect(1 / np.cos(np.radians(30)))
    ax.set_title(t)
    fig.colorbar(s, ax=ax, shrink=0.6, label="log10 N(≥ 5) per cell and year" if "ratio" not in t else "ratio")
fig.suptitle("Q-58: in-slab pattern (shallow + intermediate, nearest neighbour) with and without the historical events", x=0.01, ha="left")
fig.savefig(H / "q58_pattern.png", dpi=150)
