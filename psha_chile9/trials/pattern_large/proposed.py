"""Trial, not used (brief IS_05 and its addendum): the final in-slab patterns (all events, as the model) of the present
rule, a proposed one, and the pooled pattern of Part C (shallow and intermediate events smoothed together, with the
sum of the two fits); their maps, the rates at the five sites, the rate over the shallow (slab top <= 50 km) and
intermediate areas, the in-slab N(Mw >= 5) above 50 km under 26-32 S, and the depth model (D-IS-04) smoothed with
the proposed kernel.

Usage: python trials/pattern_large/proposed.py n floor n_pooled floor_pooled
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.common import plots as P  # noqa: E402
from psha9.common.plots import maps as M  # noqa: E402
from psha9.inslab import build as B, common as C, smooth as S  # noqa: E402
from psha9.stats import depth as SD  # noqa: E402

NP, FP, NQ, FQ = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
RULES = {"present": ("two", 3, 5.0), "proposed": ("two", NP, FP), "pooled": ("slab", NQ, FQ)}
SH, IM = "intraslab_shallow", "intraslab_intermediate"
SITES = {"Fray Jorge coast": (-71.736415178, -30.631588208), "Huasco coast": (-71.536415178, -28.881588208),
         "Mejillones": (-70.45, -23.10), "Valparaíso": (-71.6127, -33.0472), "Calama": (-68.9333, -22.4667)}
R = C.runs()
d = B.events(R)
d["W_slab"] = d.W_intraslab_shallow + d.W_intraslab_intermediate
g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = g.top.notna().to_numpy()
gl, ga = g.lon[dom].to_numpy(), g.lat[dom].to_numpy()
N5 = {c: C.fit(R, c)["rate"] for c in (SH, IM)}


def pattern(c, n, f):
    x = B.sel(d, c, "nn", until=d.attrs["te"])
    p = S.field(x.lon, x.lat, x.w, S.bandwidth(x.lon, x.lat, n, f), gl, ga)
    return p / p.sum()


rate = {}
for k, (kind, n, f) in RULES.items():
    rate[k] = {"slab": (N5[SH] + N5[IM]) * pattern("slab", n, f)} if kind == "slab" else {c: N5[c] * pattern(c, n, f) for c in (SH, IM)}
    rate[k]["slab"] = rate[k].get("slab", sum(rate[k].values()))

# sites: the rate of Mw >= 5 in the cell under the site, per 1000 km2, and within 50 km
area = (111.195 * 0.1) ** 2 * np.cos(np.radians(ga))
rows = []
for s, (lo, la) in SITES.items():
    j = S.cell_of([lo], [la], gl, ga)[0]
    r50 = S.hav(lo, la, gl, ga) <= 50
    for k in rate:
        rows.append(dict(site=s, rule=k, cell_per_1000km2=rate[k]["slab"][j] / area[j] * 1e3, within_50km=rate[k]["slab"][r50].sum()))
T = pd.DataFrame(rows).pivot_table(index="site", columns="rule", values=["cell_per_1000km2", "within_50km"])
for v in ("cell_per_1000km2", "within_50km"):
    for k in ("proposed", "pooled"):
        T[(v, f"{k}/present")] = T[(v, k)] / T[(v, "present")]
T = T.reindex(list(SITES))
T.to_csv(H / "sites.csv", float_format="%.5g")
print(T.round(4).to_string())

# the rate over the shallow (slab top <= 50 km) and intermediate areas, whole slab and under 26-32 S
shz = (g.top[dom] <= 50.0).to_numpy()
band = (ga <= -26.0) & (ga >= -32.0)
Z = pd.DataFrame([dict(rule=k, area=a, region=b, N5=float(rate[k]["slab"][m & (bb if b == "26-32 S" else True)].sum()))
                  for k in rate for a, m in (("shallow top <= 50 km", shz), ("intermediate", ~shz)) for b, bb in (("all", None), ("26-32 S", band))])
Z.to_csv(H / "areas.csv", index=False, float_format="%.5g")
print(Z.pivot_table(index=["region", "area"], columns="rule", values="N5").round(3).to_string())

# above 50 km under 26-32 S: share of each cell's hypocentres shallower than 50 km, the depth model of stats-11 (fixed
# 25 neighbours) and smoothed with each rule's kernel (D-IS-04: IS applies its kernel to the depth model)
ev = SD.pick(pd.read_csv(R["stats"] / "depth_events.csv", low_memory=False), SD.Z["set"])
gd = SD.grid(R["data"])
rows = []
for dname, kh in {"stats-11 (25 neighbours)": None, "present kernel (n 3, 5 km)": (3, 5.0),
                        f"proposed kernel (n {NP}, {FP:g} km)": (NP, FP)}.items():
    if kh is None:
        D = g
    else:
        SD.K["nn"], SD.K["hmin"] = kh
        D = SD.model(ev, gd)[0]
    D = D[D.top.notna()].reset_index(drop=True) if "top" in D else D
    hs = D[["h1", "h2", "h3"]].to_numpy()
    ws = D[["w1", "w2", "w3"]].to_numpy()
    sh = ((hs < 50.0) * ws).sum(1) / ws.sum(1)
    assert len(sh) == len(ga)
    for k in rate:
        x = rate[k]["slab"]
        rows.append(dict(depth_model=dname, rule=k, N5_band=float(x[band].sum()), N5_above50=float((x * sh)[band].sum()),
                         share_above50=float((x * sh)[band].sum() / x[band].sum())))
A = pd.DataFrame(rows)
A.to_csv(H / "above50.csv", index=False, float_format="%.5g")
print(A.round(4).to_string(index=False))

# maps
P.apply(8)
ext = [-77.0, -63.0, -45.6, -15.5]
w, h = M.panel_size(ext, 2.6)
fig = plt.figure(figsize=(5 * w + 1.0, h + 0.9))
vmax = np.log10(max(rate[k]["slab"].max() for k in rate) / area.min() * 1e3)
PANELS = (("present", "present: two patterns, n 3, 5 km"), ("proposed", f"proposed: two patterns, n {NP}, {FP:g} km"),
          ("pooled", f"pooled: one pattern, n {NQ}, {FQ:g} km"), ("proposed/present", "proposed / present"),
          ("pooled/present", "pooled / present"))
for i, (k, title) in enumerate(PANELS):
    ax = M.domain_map(fig, ([0.03 + i * 0.194, 0.12, 0.18, 0.8],), ext, labels="left" if i == 0 else None, dlat=5.0, fs=6)
    if "/" in k:
        a, b = k.split("/")
        v = np.log10(rate[a]["slab"] / rate[b]["slab"])
        sc = ax.scatter(gl, ga, c=v, s=1.2, marker="s", cmap="RdBu_r", vmin=-1, vmax=1, transform=M.PC, zorder=3, lw=0)
        lab = "log10 ratio"
    else:
        v = np.log10(rate[k]["slab"] / area * 1e3)
        sc = ax.scatter(gl, ga, c=v, s=1.2, marker="s", cmap="magma_r", vmin=vmax - 3.5, vmax=vmax, transform=M.PC, zorder=3, lw=0)
        lab = "log10 N(Mw ≥ 5) per yr per 1000 km²"
    for s, (lo, la) in SITES.items():
        ax.plot(lo, la, "k^", ms=3, transform=M.PC, zorder=5)
    ax.set_title(title, fontsize=7)
    cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.04)
    cb.set_label(lab, fontsize=6)
fig.savefig(H / f"maps_n{NP}_f{FP:g}_pooled_n{NQ}_f{FQ:g}.png", dpi=200)
print("written")
