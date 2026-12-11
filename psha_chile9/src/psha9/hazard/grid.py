"""Final model on the 0.05° grid, ported from psha_chile8 hazard/grid.py. Per chunk (post.family by chunk; the crustal
tree in its two parts; a family with no source within its distance is zero) and per GMM set (post.gset): the three
family trees combined in rate space. Per site and IMT (one row each, column imt): the ground motion of the mean and of
the quantile curves at each return period (quantiles by Monte Carlo over the joint realizations, per IMT in blocks of
sites; config grid draws and block) and each family's mean. Checks: the Monte Carlo noise on one chunk, and the grid
point nearest each site of the cities run against that run. Writes tables/grid_<set>.csv, tables/grid_noise.csv,
tables/grid_check.csv and the check maps figs/grid/<set>_<imt>_475.png/.pdf (mean at 475 yr, three latitude bands side
by side; colours on the 1-2-5 values around the lowest and highest mean of the IMT over the sets).
(haz-05: PGA alone, cities run haz-03; haz-09: PGA, SA(0.2), SA(1.0), cities run haz-08)

Usage: python -m psha9.hazard.grid [table] [noise] [check] [maps] [lin] [classes] [hist]
(lin: the model's PGA map on a linear scale from 0 to LIN g, figs/grid/<set>_PGA_475_lin<LIN>.png/.pdf)
"""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, LogNorm, Normalize

from ..common.plots import apply, darkgrid, maps as M
from . import combine as K
from . import jobs as J
from . import post as P
from .tables import bysets
from ..gmm import sets as G

CITIES = "haz-08"
NOISE_CHUNK, NOISE_SITES = 4, 500
PAD = 0.4
LIN = 1.1
CLASSES = 12
TAG = {"fit": "GMMs fit, all events", "fit65": "GMMs fit, Mw ≥ 6.5",
       "csn": "GMMs CSN\ncrustal: Arteta et al. (2023),\nout of range for long ruptures",
       "proposed": "GMMs of the model", "csn_nga": "GMMs CSN subduction,\ncrustal NGA-West2",
       "csn_exact": "GMMs CSN\ncrustal: Arteta et al. (2023),\nout of range for long ruptures"}


def gm(c, lv, poe):
    """Ground motion at poe for curves (sites, levels), log-log interpolation."""
    return np.array([P.iml(x, lv, poe) for x in c])


def span(x):
    """The 1-2-5 values just below the lowest and just above the highest of x, and the 1-2-5 values between."""
    t = np.array([a * 10.0 ** e for e in range(-3, 2) for a in (1, 2, 5)])
    lo, hi = t[t <= np.nanmin(x)].max(), t[t >= np.nanmax(x)].min()
    return lo, hi, t[(t >= lo) & (t <= hi)]


def classes(x, n):
    """n classes of about equal count over x: edges at its quantiles, two significant digits, from 0 to the highest
    value rounded up."""
    d = 10.0 ** (np.floor(np.log10(x.max())) - 1)
    e = [float(f"{v:.2g}") for v in np.quantile(x, np.linspace(0, 1, n + 1))[1:-1]]
    return np.unique([0.0] + e + [np.ceil(x.max() / d) * d])


def tag(imt):
    return imt.replace("(", "").replace(")", "").replace(".", "")


def rp(poe):
    return int(round(-1 / np.log(1 - poe)))


def chunk(c):
    """The three families of one chunk, each as one set of realizations, and the IMTs with their levels."""
    rs = {f: P.family(f, chunk=c) for f in J.FAM}
    r0 = rs["interface"]
    if any(r["names"] != r0["names"] for r in rs.values()):
        raise RuntimeError(f"chunk {c + 1}: the families hold different sites")
    if any(list(r["imtls"]) != list(r0["imtls"]) for r in rs.values()):
        raise RuntimeError(f"chunk {c + 1}: the families hold different IMTs")
    return rs, r0["imtls"]


def quant(parts, q, seed=0):
    g = J.CFG["grid"]
    n = len(parts[0][0])
    return np.concatenate([K.fractiles([(x[a:a + g["block"]], w) for x, w in parts], q, n=g["draws"], seed=seed)
                           for a in range(0, n, g["block"])], axis=1)


def one(c):
    """The table rows of one chunk, per set."""
    q = J.CFG["quantiles"]
    rs, il = chunk(c)
    xy = np.array(rs["interface"]["info"]["lonlat"])
    out = {}
    for s, ss in bysets(rs).items():
        fm = {f: P.mean(r) for f, r in ss.items()}
        ds = []
        for m, (imt, lv) in enumerate(il.items()):
            parts = [(r["curves"][:, :, [m]], r["w"]) for r in ss.values()]
            mu, qs = K.mean(parts)[:, 0], quant(parts, q)[:, :, 0]
            d = pd.DataFrame({"name": rs["interface"]["names"], "lon": xy[:, 0], "lat": xy[:, 1], "imt": imt})
            for poe in J.CFG["poes"]:
                d[f"mean_{rp(poe)}"] = gm(mu, lv, poe)
                for i, x in enumerate(q):
                    d[f"q{int(round(100 * x)):02d}_{rp(poe)}"] = gm(qs[i], lv, poe)
                for f in ss:
                    d[f"{f}_mean_{rp(poe)}"] = gm(fm[f][:, m], lv, poe)
            ds.append(d)
        d = pd.concat(ds)
        d["calcs"] = " ".join(f"{J.FAM[f]['short']}:{r['calc_id']}@{r['host']}" for f, r in rs.items())
        out[s] = d
    return out


def table():
    """The chunks in a pool of config grid workers (OMP_NUM_THREADS=1), the tables in chunk order."""
    n = J.CFG["grid"]["chunks"]
    (J.run_dir() / "tables").mkdir(exist_ok=True)
    res = {}
    with ProcessPoolExecutor(J.CFG["grid"]["workers"]) as ex:
        fs = {ex.submit(one, c): c for c in range(n)}
        for f in as_completed(fs):
            res[fs[f]] = f.result()
            print(f"chunk {fs[f] + 1} done ({len(res)} of {n})", flush=True)
    for s in res[0]:
        pd.concat([res[c][s] for c in range(n)]).to_csv(J.run_dir() / "tables" / f"grid_{s}.csv", index=False,
                                                        float_format="%.5g")


def noise():
    """Monte Carlo noise of the quantiles: two seeds on the first NOISE_SITES sites of one chunk, per set, IMT and
    return period, the largest and the 95th percentile of the relative difference over the sites."""
    q = J.CFG["quantiles"]
    rs, il = chunk(NOISE_CHUNK)
    out = []
    for s, ss in bysets(rs).items():
        for m, (imt, lv) in enumerate(il.items()):
            parts = [(r["curves"][:NOISE_SITES, :, [m]], r["w"]) for r in ss.values()]
            a, b = quant(parts, q, 0)[:, :, 0], quant(parts, q, 1)[:, :, 0]
            for poe in J.CFG["poes"]:
                for i, x in enumerate(q):
                    d = np.abs(gm(a[i], lv, poe) / gm(b[i], lv, poe) - 1)
                    out.append(dict(gmm=s, imt=imt, rp=rp(poe), quantile=x, max_pct=100 * np.nanmax(d),
                                    p95_pct=100 * np.nanpercentile(d, 95), sites=int(np.isfinite(d).sum())))
    d = pd.DataFrame(out)
    d.to_csv(J.run_dir() / "tables" / "grid_noise.csv", index=False, float_format="%.4g")
    return d


def check():
    """The grid point nearest each site of the cities run against that run (mean and quantiles, each IMT, the three
    families combined), for the sets both runs hold."""
    h = pd.read_csv(J.run_dir(CITIES) / "tables" / "hazard.csv")
    h = h[h.model == "all"]
    st = pd.concat([pd.read_csv(J.ROOT / J.CFG["cities"]), pd.DataFrame(J.CFG["extra_sites"])])
    out = []
    for s in [x for x in J.CFG.get("gmm_union") or [G.CFG["model"]] if x in set(h.gmm)]:
        for imt, g in pd.read_csv(J.run_dir() / "tables" / f"grid_{s}.csv").groupby("imt", sort=False):
            g = g.reset_index(drop=True)
            for _, c in st.iterrows():
                k = np.argmin(np.hypot((g.lon - c.lon) * np.cos(np.radians(c.lat)), g.lat - c.lat))
                km = 111.2 * np.hypot((g.lon[k] - c.lon) * np.cos(np.radians(c.lat)), g.lat[k] - c.lat)
                for poe in J.CFG["poes"]:
                    x = h[(h.gmm == s) & (h.imt == imt) & (h.site == c["name"]) & np.isclose(h.poe, poe)].iloc[0]
                    for st_ in ["mean"] + [f"q{int(round(100 * y)):02d}" for y in J.CFG["quantiles"]]:
                        out.append(dict(gmm=s, imt=imt, site=c["name"], km=km, rp=rp(poe), stat=st_,
                                        cities_g=x[st_], grid_g=g[f"{st_}_{rp(poe)}"][k]))
    d = pd.DataFrame(out)
    d["pct"] = 100 * (d.grid_g / d.cities_g - 1)
    d.to_csv(J.run_dir() / "tables" / "grid_check.csv", index=False, float_format="%.5g")
    return d


def maps(sets=None, top=None, imts=None, n=None):
    """Mean ground motion at 475 yr per set and IMT: Chile in three latitude bands of equal height side by side, each
    cut to the grid's longitudes in its band, the panels filling the width; the grid as a mesh on the colour basemap
    with the trench (D-DAT-05), no fault traces (they cover the hazard); colours on the 1-2-5 values around the lowest
    and highest mean of the IMT over the sets (span), or linear from 0 to top g, values above it in the top colour, or
    n classes of about equal count over the sets (classes, colour map turbo; files *_classes)."""
    fd = J.run_dir() / "figs" / "grid"
    fd.mkdir(parents=True, exist_ok=True)
    apply(size=8)
    poe = J.CFG["poes"][0]
    sets = sets or J.CFG.get("gmm_union") or [G.CFG["model"]]
    tb = {s: pd.read_csv(J.run_dir() / "tables" / f"grid_{s}.csv") for s in sets}
    for s, imt in [(s, m) for m in imts or J.CFG["imts"] for s in sets]:
        g = tb[s][tb[s].imt == imt].reset_index(drop=True)
        v = pd.concat([x[x.imt == imt][f"mean_{rp(poe)}"] for x in tb.values()])
        if n:
            tk = classes(v, n)
            cm, nm = plt.get_cmap("turbo", len(tk) - 1), BoundaryNorm(tk, len(tk) - 1)
        else:
            lo_, hi_, tk = span(v)
            cm, nm = "magma", Normalize(0, top) if top else LogNorm(lo_, hi_)
        lo, la = np.round((g.lon - g.lon.min()) / 0.05).astype(int), np.round((g.lat - g.lat.min()) / 0.05).astype(int)
        xs = g.lon.min() + (np.arange(lo.max() + 2) - 0.5) * 0.05
        ys = g.lat.min() + (np.arange(la.max() + 2) - 0.5) * 0.05
        z = np.full((len(ys) - 1, len(xs) - 1), np.nan)
        z[la, lo] = g[f"mean_{rp(poe)}"]
        es = []
        for b in M.bands(3, [g.lon.min() - PAD, g.lon.max() + PAD, g.lat.min() - PAD, g.lat.max() + PAD]):
            x = g[(g.lat <= b[3]) & (g.lat >= b[2])]
            es.append([x.lon.min() - PAD, x.lon.max() + PAD, b[2], b[3]])
        bx = [M.box(e) for e in es]
        ws, h = [b[1] - b[0] for b in bx], bx[0][3] - bx[0][2]
        W, gap, cb = M.CFG["width"], 0.06, 0.8
        ph = (W - 2 * gap) * h / sum(ws)
        fig = plt.figure(figsize=(W, ph + cb))
        gs = fig.add_gridspec(1, 3, width_ratios=ws, left=0, right=1, top=1, bottom=cb / (ph + cb),
                              wspace=gap / (W / 3))
        for i, e in enumerate(es):
            ax = M.domain_map(fig, (gs[i],), e, labels="inside", trench=True)
            pc = ax.pcolormesh(xs, ys, z, transform=M.PC, cmap=cm, zorder=1.5, shading="flat", norm=nm, alpha=0.85)
        ax.text(0.97, 0.97, f"{imt} {rp(poe)} yr\n{TAG.get(s, s)}", transform=ax.transAxes, ha="right", va="top")
        cax = fig.add_axes([0.2, 0.55 * cb / (ph + cb), 0.6, 0.1 * cb / (ph + cb)])
        c = fig.colorbar(pc, cax=cax, orientation="horizontal", extend="max" if top else "neither")
        tk = np.round(np.arange(0, top + 1e-9, 0.1), 1) if top else tk
        c.set_ticks(tk, labels=[f"{x:g}" for x in tk])
        c.set_label(f"mean {imt} $[g]$, Vs30 800 m/s")
        for ext in ("png", "pdf"):
            k = f"_lin{top:g}" if top else "_classes" if n else ""
            fig.savefig(fd / f"{s}_{tag(imt)}_{rp(poe)}{k}.{ext}", dpi=300, facecolor="white")
        plt.close(fig)
    print(f"wrote {fd}")


def hist():
    """Mean PGA 475 yr at the grid sites per set, log bins, the colour range of the PGA maps shaded."""
    fd = J.run_dir() / "figs" / "grid"
    fd.mkdir(parents=True, exist_ok=True)
    apply(size=9)
    poe = J.CFG["poes"][0]
    fig, ax = plt.subplots(figsize=(M.CFG["width"], 2.8), layout="constrained")
    b = np.geomspace(0.01, 3.0, 61)
    xs = {}
    for s, c in zip(J.CFG.get("gmm_union") or [G.CFG["model"]], ("0.15", "#c0141c", "#4682b4")):
        x = pd.read_csv(J.run_dir() / "tables" / f"grid_{s}.csv")
        xs[s] = x = x[x.imt == "PGA"][f"mean_{rp(poe)}"]
        ax.hist(x, bins=b, histtype="step", lw=1.4, color=c,
                label=f"{TAG.get(s, s)}: {x.min():.3f}–{x.max():.2f} g, median {x.median():.2f} g")
    ax.axvspan(*span(pd.concat(xs.values()))[:2], color="0.5", alpha=0.08, lw=0)
    ax.set_xscale("log")
    ax.set_xticks([0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 3], labels=["0.01", "0.02", "0.05", "0.1", "0.2", "0.5", "1",
                                                                     "2", "3"])
    ax.set_xlabel(f"mean PGA {rp(poe)} yr $[g]$, Vs30 800 m/s")
    ax.set_ylabel("grid sites")
    darkgrid(ax)
    ax.legend(loc="upper left", frameon=False)
    fig.savefig(fd / f"hist_{rp(poe)}.png", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["table", "noise", "check", "maps"]
    pd.set_option("display.width", 200)
    for k in steps:
        r = {"table": table, "noise": noise, "check": check, "maps": maps, "hist": hist,
             "lin": lambda: maps([G.CFG["model"]], LIN, ["PGA"]), "classes": lambda: maps(n=CLASSES)}[k]()
        if isinstance(r, pd.DataFrame):
            print(r.round(2).to_string(index=False) if k == "noise" else
                  r.groupby(["gmm", "imt", "rp", "stat"], sort=False).pct.agg(["min", "median", "max"]).round(1)
                  .to_string())
