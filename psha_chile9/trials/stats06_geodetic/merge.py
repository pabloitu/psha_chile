"""Trial, not used: each pair of neighbouring interface segments merged into one unit, fitted (tapered, pad 0.2, full
catalogue, cluster bootstrap) and built under rule H at chi 0.7-0.9 (edge-50 surface area), with the record check of
the six-unit geometry each merge gives; and a map of the segments. Writes merge.csv, merge_geometry.csv, segments_map.png."""
from multiprocessing import Pool
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import poisson

from psha9.stats import figs as FG
from psha9.stats import geodetic as Q
from psha9.stats import run as R

OUT = Path(__file__).parent
Q.setup(Q.ROOT / "runs" / "stats" / Q.X["base"])
dat = Q.ROOT / "runs" / "data" / "data-08"
A = Q.area(dat)[0]
NAMES = {"seg7": "S Peru–Arica", "seg6": "N Chile (1877)", "seg5": "Antofagasta", "seg4": "Atacama", "seg3": "Illapel",
         "seg2": "", "seg1": ""}
PAIRS = [("seg7", "seg6"), ("seg6", "seg5"), ("seg5", "seg4"), ("seg4", "seg3"), ("seg3", "seg2"), ("seg2", "seg1")]


def since(t, m):
    return min([y for f, y in t if f <= m + 1e-6] or [np.inf])


def merged(a, b):
    """Unit, completeness series and area of two neighbouring segments: weights added, each magnitude complete from the
    later of the two years (the segments' own series), area the sum."""
    k = f"{a}+{b}"
    ta, tb = Q.TT[Q.U[a]["series"]], Q.TT[Q.U[b]["series"]]
    ms = sorted({f for f, _ in ta + tb})
    t = []
    for m in ms:
        y = max(since(ta, m), since(tb, m))
        if np.isfinite(y) and (not t or y < t[-1][1]):
            t.append((m, y))
    la = sorted(Q.U[a]["lat"] + Q.U[b]["lat"])
    u = dict(Q.U[a], lat=(la[0], la[-1]), series=k, name=f"interface, {NAMES[a]} + {NAMES[b]}")
    return k, u, t, A[(a, 50.0)] + A[(b, 50.0)]


def job(a):
    k, alone = a
    d = Q.D.copy()
    if alone:
        d = d.assign(cl=np.arange(len(d)))
    f = R.fit(d, k, Q.U[k], Q.TE, Q.TT, "taper", {}, nboot=Q.F["nboot"], tops={k: R.top(d, k, Q.F["pad"])})
    return a, {x: v for x, v in f.items() if x not in ("w", "k", "cl")}


M = {}
for a, b in PAIRS:
    k, u, t, ar = merged(a, b)
    Q.D["W_" + k] = Q.D["W_" + a] + Q.D["W_" + b]
    Q.U[k], Q.TT[k], A[(k, 50.0)] = u, t, ar
    M[k] = (a, b)

if __name__ == "__main__" and "map" not in __import__("sys").argv:
    with Pool(12) as p:
        r = dict(p.map(job, [(k, s) for k in M for s in (False, True)]))
    fx = {k: r[(k, False)] for k in M}
    ev = {k: r[(k, True)] for k in M}
    x = Q.geodetic(fx, ev, A, "full", bottoms=[50.0], kinds=("H",))[0]
    x.round(6).to_csv(OUT / "merge.csv", index=False)
    old = pd.read_csv(Q.ROOT / "runs/stats/stats-08/fits_geodetic.csv")
    old = old[(old["shape"] == "taper") & ((old.construction == "seismic") | ((old.construction == "H") & (old.bottom == 50)))]
    segs = [f"seg{i}" for i in range(1, 8)]
    rows = []
    for k, (a, b) in [("none", (None, None))] + list(M.items()):
        units = [k] + [s for s in segs if s not in (a, b)] if k != "none" else segs
        src = pd.concat([x[x.unit == k], old[old.unit.isin([s for s in units if s != k])]])
        for c in ("seismic", 0.7, 0.8, 0.9):
            q = src[src.construction == "seismic"] if c == "seismic" else src[(src.construction == "H") & (src.chi == c)]
            o, e = q.n85_obs.sum(), q.n85_exp.sum()
            rows.append(dict(merge=k, branch=c, units=len(q), n85_obs=o, n85_exp=e, p_fewer=poisson.cdf(round(o), e)))
    g = pd.DataFrame(rows)
    g.round(4).to_csv(OUT / "merge_geometry.csv", index=False)
    pd.set_option("display.width", 250)
    print(x[x.chi.isna() | (x.chi == 0.8)][["unit", "construction", "b", "corner", "mmax", "m_fill", "cap", "box", "T_box", "N8", "T9", "n85_obs", "n85_exp",
                                           "LR", "phi", "p_cluster"]].round(3).to_string(index=False))
    print(g.round(3).to_string(index=False))

if __name__ == "__main__":
    segs = [f"seg{i}" for i in range(1, 8)]
    FG.rc()
    fp = gpd.read_file(dat / "interface_footprints.geojson")
    fp = fp[(fp.bottom == 50) & (fp.segment != "margin")]
    co = gpd.read_file(Q.ROOT / "data/raw/outlines/coastline_2026-11-22.shp")
    ci = pd.read_csv(dat / "sites_cities.csv")
    big = Q.D[(Q.D["W_interface"] >= 0.5) & (Q.D.mw >= 8.5) & (Q.D.t >= 1550)]
    fig, ax = plt.subplots(figsize=(3.6, 7.0))
    cm = plt.get_cmap("tab10")
    for i, s in enumerate(segs):
        z = fp[fp.segment == s]
        z.plot(ax=ax, color=cm(i), alpha=0.35, edgecolor=cm(i), lw=0.6)
        c = z.geometry.iloc[0].representative_point()
        lo, hi = Q.U[s]["lat"]
        ax.text(-79.2, (lo + hi) / 2, f"{s}  {NAMES[s]}\n{-hi:g}–{-lo:g}° S", fontsize=5.5, va="center", ha="left", color=cm(i))
    co.plot(ax=ax, color="0.3", lw=0.4)
    ci = ci[~ci.name.str.contains("Peñalolén")]
    ax.plot(ci.lon, ci.lat, "s", ms=2, color="k")
    for n in ci.itertuples():
        if n.lat > -46 and "Peñalolén" not in n.name:
            ax.text(n.lon + 0.25, n.lat, n.name, fontsize=4.5, va="center")
    ax.scatter(big.lon, big.lat, s=(big.mw - 8.2) * 40, facecolor="none", edgecolor="#c44e52", lw=0.7, zorder=5, label="Interface $M_\\mathrm{w} \\geq 8.5$ since 1550")
    for e in big.itertuples():
        ax.text(e.lon - 0.3, e.lat, f"{int(e.t)} ({e.mw:.1f})", fontsize=4.2, ha="right", va="center", color="#c44e52")
    for la in sorted({v for s in segs for v in Q.U[s]["lat"]}):
        ax.axhline(la, color="0.5", lw=0.3, ls=(0, (2, 2)))
    ax.set(xlim=(-80, -66), ylim=(-46.5, -14.5), aspect=1 / np.cos(np.radians(30)))
    ax.legend(frameon=False, fontsize=5, loc="lower right")
    fig.tight_layout()
    FG.save(fig, OUT / "segments_map.png")
