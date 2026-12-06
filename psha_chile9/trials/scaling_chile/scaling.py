"""Trial, not used by the pipeline. The interface rupture-scaling relations of our tree (Strasser 2010, Thingbaijam
2017, Allen and Hayes 2017; D-IF-05) and Leonard 2014 against Chilean megathrust ruptures (Q8).

Rupture size the way Allen and Hayes (2017, p. 1241) measure it: subfaults with slip below 0.15 Dmax trimmed; per
along-strike column the down-dip extent of what is left, the width W its 75th percentile over the columns; per row the
along-strike extent, the length L its 75th percentile; S = L W; segments stacked down-dip joined into one block,
blocks along strike added. Also the plain trimmed area (the sum of the kept subfaults).
- USGS finite-fault models (complete_inversion.fsp, Hayes, NEIC) for 1995, 2007, 2010, 2014, 2015 (usgs_ffm/);
- the slip grids we hold for 1960 (Moreno et al. 2009), 1985 (Bravo et al. 2019) and 2010 (Moreno et al. 2012), in map
  view: area on the fault from the map area and the Slab2 dip; L and W on 10 km bins along and across strike.
Dmax for the trimming: the model's peak slip.

Writes trials/scaling_chile/scaling.csv and scaling.png.

Usage: python trials/scaling_chile/scaling.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
GRIDS = ROOT.parent / "data" / "slip_major_earthquakes"
DIP = ROOT / "data" / "raw" / "slab2" / "sam_slab2_dip_02.23.18_2026-11-15.xyz"
XI = 0.15
MU = 3.0e10
# Mw of our catalogue (cat-23) for each event
EVENTS = {"usp000714t": ("Antofagasta 1995", 8.0), "usp000fshy": ("Tocopilla 2007", 7.7),
          "official20100227063411530_30": ("Maule 2010", 8.8), "usc000nzvd": ("Iquique 2014", 8.1),
          "us20003k7a": ("Illapel 2015", 8.3)}
GRID = {"slip_valdivia1960_moreno09.grd": ("Valdivia 1960", 9.5, "Moreno et al. 2009"),
        "slip_valparaiso1985_bravo19.tif": ("Valparaíso 1985", 7.9, "Bravo et al. 2019"),
        "slip_constitucion2010_moreno12.grd": ("Maule 2010", 8.8, "Moreno et al. 2012")}
REL = {"Strasser 2010": (lambda m: -3.476 + 0.952 * m, 0.304),
       "Thingbaijam 2017": (lambda m: -3.292 + 0.949 * m, 0.150),
       "Allen–Hayes 2017": (lambda m: np.where(m <= 8.63, -5.62 + 1.22 * m, 2.23 + 0.31 * m), 0.256),
       "Leonard 2014": (lambda m: m - 4.00, None)}


def ah(slip, dx, dz, dlim):
    """Allen and Hayes L and W of one block: slip (rows down dip, columns along strike), dx per column, dz per row."""
    keep = slip >= dlim
    zt = np.concatenate([[0], np.cumsum(dz)])
    xt = np.concatenate([[0], np.cumsum(dx)])
    W = [zt[np.nonzero(c)[0].max() + 1] - zt[np.nonzero(c)[0].min()] for c in keep.T if c.any()]
    L = [xt[np.nonzero(r)[0].max() + 1] - xt[np.nonzero(r)[0].min()] for r in keep if r.any()]
    return float(np.percentile(L, 75)), float(np.percentile(W, 75)), float((keep * np.outer(dz, dx)).sum())


def fsp(p):
    """Segments of a USGS file: strike, dip, top depth, top-centre, slip matrix (rows down dip), dx, dz."""
    t = p.read_text()
    dx0, dz0 = (float(x) for x in re.search(r"Dx = ([\d.]+) km\s+Dz = ([\d.]+) km", t).groups())
    mw = float(re.search(r"Mw = ([\d.]+)", t)[1])
    parts = re.split(r"% SEGMENT #", t)
    segs = []
    if len(parts) == 1:
        L, W = (float(x) for x in re.search(r"LEN = ([\d.]+) km\s+WID = ([\d.]+) km", t).groups())
        heads = [dict(strike=float(re.search(r"STRK = ([\d.]+)", t)[1]), dip=float(re.search(r"DIP = ([\d.]+)", t)[1]),
                      len=L, wid=W, ztop=0.0, lat=0.0, lon=0.0, body=t)]
    else:
        heads = []
        for s in parts[1:]:
            g = lambda k: float(re.search(k, s)[1])
            heads.append(dict(strike=g(r"STRIKE = ([\d.]+)"), dip=g(r"DIP = ([\d.]+)"), len=g(r"LEN = ([\d.]+) km"),
                              wid=g(r"WID = ([\d.]+) km"), ztop=g(r"Z2top = ([\d.]+)"), lat=g(r"LAT = (-?[\d.]+)"),
                              lon=g(r"LON = (-?[\d.]+)"), body=s))
    for h in heads:
        rows = [l.split() for l in h["body"].splitlines() if l.strip() and not l.lstrip().startswith("%")]
        a = np.array([[float(v) for v in r[:10]] for r in rows if len(r) >= 10])
        nx = int(round(h["len"] / dx0))
        nz = len(a) // nx
        if nx * nz != len(a):
            raise ValueError(f"{p}: {len(a)} subfaults not {nx} x {nz}")
        if not np.allclose(a[:nx, 4], a[0, 4], atol=0.05):
            raise ValueError(f"{p}: rows are not along strike")
        segs.append(dict(h, slip=a[:, 5].reshape(nz, nx), moment=a[:, 9].sum(), dx=h["len"] / nx, dz=h["wid"] / nz))
    return segs, mw


def usgs(eid):
    segs, mw = fsp(TD / "usgs_ffm" / eid / "complete_inversion.fsp")
    dmax = max(s["slip"].max() for s in segs)
    blocks = {}
    for s in segs:
        blocks.setdefault((round(s["strike"], 1), s["len"]), []).append(s)
    L = S = A = 0.0
    for b in blocks.values():
        b = sorted(b, key=lambda s: s["ztop"])
        if len({s["slip"].shape[1] for s in b}) != 1:
            raise ValueError(f"{eid}: stacked segments differ along strike")
        slip = np.vstack([s["slip"] for s in b])
        dz = np.concatenate([[s["dz"]] * s["slip"].shape[0] for s in b])
        dx = np.full(slip.shape[1], b[0]["dx"])
        l, w, a = ah(slip, dx, dz, XI * dmax)
        L, S, A = L + l, S + l * w, A + a
    m0 = sum(s["moment"] for s in segs)
    return dict(model="USGS (Hayes, NEIC)", L=L, W=S / L, S=S, A_kept=A, dmax=dmax, mw_model=mw,
                mw_mu30=(np.log10(m0) - 9.05) / 1.5, segments=len(segs))


def grid(f):
    p = GRIDS / f
    if p.suffix == ".grd":
        from scipy.io import netcdf_file
        n = netcdf_file(str(p), mmap=False)
        x, y, z = (np.array(n.variables[k][:], float) for k in ("x", "y", "z"))
    else:
        import rasterio
        with rasterio.open(p) as r:
            z = r.read(1, masked=True).filled(np.nan).astype(float)
            tr = r.transform
            x = tr.c + tr.a * (np.arange(r.width) + 0.5)
            y = tr.f + tr.e * (np.arange(r.height) + 0.5)
    X, Y = np.meshgrid(x, y)
    z = np.where(np.isfinite(z), z, 0.0)
    dmax = float(z.max())
    d = np.loadtxt(DIP, delimiter=",")
    d = d[np.isfinite(d[:, 2])]
    d[:, 0] = np.where(d[:, 0] > 180, d[:, 0] - 360, d[:, 0])
    from scipy.spatial import cKDTree
    _, i = cKDTree(d[:, :2]).query(np.c_[X.ravel(), Y.ravel()])
    dip = d[i, 2].reshape(X.shape)
    dxk = np.abs(np.gradient(x)).mean() * 111.32 * np.cos(np.radians(Y))
    dyk = np.abs(np.gradient(y)).mean() * 111.32
    amap = dxk * dyk
    afault = amap / np.cos(np.radians(dip))
    keep = z >= XI * dmax
    A = float(afault[keep].sum())
    m0 = float((MU * z * afault * 1e6).sum())
    # along strike (s) and across strike (h) in km, strike 10° east of north
    th = np.radians(10.0)
    e, nn = (X - X.mean()) * 111.32 * np.cos(np.radians(Y)), (Y - Y.mean()) * 111.32
    s, h = nn * np.cos(th) + e * np.sin(th), e * np.cos(th) - nn * np.sin(th)
    cd = np.cos(np.radians(np.where(keep, dip, np.nan)))
    W, L = [], []
    sb, hb = np.floor(s[keep] / 10), np.floor(h[keep] / 10)
    hk, sk, ck = h[keep], s[keep], cd[keep]
    for b in np.unique(sb):
        q = sb == b
        W.append((hk[q].max() - hk[q].min() + 10) / np.nanmean(ck[q]))
    for b in np.unique(hb):
        q = hb == b
        L.append(sk[q].max() - sk[q].min() + 10)
    L, W = float(np.percentile(L, 75)), float(np.percentile(W, 75))
    return dict(L=L, W=W, S=L * W, A_kept=A, dmax=dmax, mw_model=np.nan, mw_mu30=(np.log10(m0) - 9.05) / 1.5,
                segments=0)


def main():
    rows = []
    for eid, (name, mw) in EVENTS.items():
        rows.append(dict(event=name, mw_cat=mw, **usgs(eid)))
    for f, (name, mw, src) in GRID.items():
        rows.append(dict(event=name, mw_cat=mw, model=src, **grid(f)))
    d = pd.DataFrame(rows)
    for k, (fn, sd) in REL.items():
        d[f"S_{k}"] = 10 ** fn(d.mw_cat.to_numpy())
        d[f"z_{k}"] = (np.log10(d.S) - fn(d.mw_cat.to_numpy())) / sd if sd else np.nan
        d[f"zkept_{k}"] = (np.log10(d.A_kept) - fn(d.mw_cat.to_numpy())) / sd if sd else np.nan
        d[f"r_{k}"] = np.log10(d.S) - fn(d.mw_cat.to_numpy())
    d.to_csv(TD / "scaling.csv", index=False, float_format="%.4g")
    figure(d)
    return d


def figure(d):
    apply(size=8)
    fig, ax = plt.subplots(figsize=(6.4, 4.4), layout="constrained")
    m = np.linspace(7.4, 9.7, 100)
    for k, c in zip(REL, (SERIES[0], SERIES[1], SERIES[3], "0.45")):
        fn, sd = REL[k]
        ax.plot(m, 10 ** fn(m), color=c, lw=1.6, label=k + ("" if sd else " (crustal)"), ls="-" if sd else "--")
        if sd:
            ax.fill_between(m, 10 ** (fn(m) - sd), 10 ** (fn(m) + sd), color=c, alpha=0.08, lw=0)
    u = d[d.model.str.startswith("USGS")]
    g = d[~d.model.str.startswith("USGS")]
    ax.plot(u.mw_cat, u.S, "o", color=INK, ms=6, label="USGS finite-fault, trimmed (Allen–Hayes)")
    ax.plot(g.mw_cat, g.S, "s", mfc="none", mec=INK, ms=7, label="published slip grids, same trimming")
    for _, r in d.iterrows():
        ax.annotate(r.event.split()[0] + ("*" if not r.model.startswith("USGS") else ""), (r.mw_cat, r.S),
                    xytext=(5, -3), textcoords="offset points", fontsize=7)
    ax.set_yscale("log")
    ax.set_xlabel("Mw (our catalogue)")
    ax.set_ylabel("rupture area S = L W (km²)")
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")
    darkgrid(ax)
    fig.savefig(TD / "scaling.png", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    d = main()
    c = ["event", "model", "mw_cat", "mw_model", "mw_mu30", "dmax", "L", "W", "S", "A_kept"]
    print(d[c].round(2).to_string(index=False))
    print(d[["event", "model"] + [f"z_{k}" for k in REL if REL[k][1]] + [f"zkept_{k}" for k in REL if REL[k][1]]].round(2).to_string(index=False))
    for k in REL:
        if REL[k][1]:
            print(f"{k}: mean z {d[f'z_{k}'].mean():+.2f} (USGS only {d[d.model.str.startswith('USGS')][f'z_{k}'].mean():+.2f}), "
                  f"mean log10 residual {d[f'r_{k}'].mean():+.3f}")


# every model as a cloud of subfaults (SRCMOD, Caltech and USGS files alike)
MODELS = TD / "models"
INDEP = {"s1985CENTRA01MEND": ("Valparaíso 1985", "Mendoza et al. 1994", 7.9),
         "s2007TOCOPI01BEJA": ("Tocopilla 2007", "Béjar-Pizarro et al. 2010 (1)", 7.7),
         "s2007TOCOPI02BEJA": ("Tocopilla 2007", "Béjar-Pizarro et al. 2010 (2)", 7.7),
         "s2007TOCOPI03BEJA": ("Tocopilla 2007", "Béjar-Pizarro et al. 2010 (3)", 7.7),
         "s2007TOCOPI01MOTA": ("Tocopilla 2007", "Motagh et al. 2010", 7.7),
         "s2007TOCOPI01SLAD": ("Tocopilla 2007", "Sladen (Caltech)", 7.7),
         "s2007TOCOPI01ZENG": ("Tocopilla 2007", "Zeng et al. 2007 (USGS online)", 7.7),
         "s2010MAULEC01DELO": ("Maule 2010", "Delouis et al. 2010", 8.8),
         "s2010MAULEC01LORI": ("Maule 2010", "Lorito et al. 2011 (1)", 8.8),
         "s2010MAULEC02LORI": ("Maule 2010", "Lorito et al. 2011 (2)", 8.8),
         "s2010MAULEC01LUTT": ("Maule 2010", "Luttrell et al. 2011", 8.8),
         "s2010MAULEC01POLL": ("Maule 2010", "Pollitz et al. 2011", 8.8),
         "s2010MAULEC01SHAO": ("Maule 2010", "Shao et al. (UCSB)", 8.8),
         "s2010MAULEC01SLAD": ("Maule 2010", "Sladen (Caltech)", 8.8),
         "wei_iquique2014": ("Iquique 2014", "Wei (Caltech, preliminary)", 8.1),
         "s2015ILLAPE01OKUW": ("Illapel 2015", "Okuwaki et al. 2016", 8.3)}


def cloud_read(p):
    """Subfaults of any FSP file: lat, lon, depth, slip, subfault area (km²), and the mean strike and dip."""
    t = p.read_text(errors="ignore")
    g = re.search(r"Dx\s*=\s*([\d.]+)\s*km\s+Dz\s*=\s*([\d.]+)\s*km", t)
    dx0, dz0 = float(g[1]), float(g[2])
    segs = re.split(r"%\s*SEGMENT\s*#", t)
    out, st, dp = [], [], []
    for s in (segs[1:] if len(segs) > 1 else [t]):
        g = re.search(r"Dx\s*=\s*([\d.]+)\s*km\s+Dz\s*=\s*([\d.]+)\s*km", s)
        dx, dz = (float(g[1]), float(g[2])) if g and len(segs) > 1 else (dx0, dz0)
        k = re.search(r"STRI?KE?\s*=\s*(-?[\d.]+)", s) or re.search(r"STRK\s*=\s*(-?[\d.]+)", t)
        d = re.search(r"DIP\s*=\s*([\d.]+)", s) or re.search(r"DIP\s*=\s*([\d.]+)", t)
        rows = []
        for l in s.splitlines():
            r = l.split()
            if len(r) >= 6 and not l.lstrip().startswith("%"):
                try:
                    rows.append([float(v) for v in r[:6]])
                except ValueError:
                    continue
        a = np.array(rows)
        if len(a):
            out.append(np.c_[a[:, 0], a[:, 1], a[:, 4], a[:, 5], np.full(len(a), dx * dz), np.full(len(a), dx),
                             np.full(len(a), dz)])
            st += [float(k[1])] * len(a)
            dp += [float(d[1])] * len(a)
    a = np.vstack(out)
    stv = np.radians(np.array(st))
    return a, float(np.degrees(np.arctan2(np.sin(stv).mean(), np.cos(stv).mean()))), float(np.mean(dp))


def cloud(p):
    """Allen-Hayes trimming on a cloud of subfaults: kept where slip >= 0.15 Dmax; along strike s and along dip d on
    the mean plane; per column (bin of s, the subfault length) the down-dip extent, W its 75th percentile; per row
    (bin of d, the subfault width) the along-strike extent, L its 75th percentile; S = L W."""
    a, strike, dip = cloud_read(p)
    lat, lon, z, slip, ar, dx, dz = a.T
    keep = slip >= XI * slip.max()
    th = np.radians(strike)
    e = (lon - lon.mean()) * 111.32 * np.cos(np.radians(lat.mean()))
    n = (lat - lat.mean()) * 111.32
    s = e * np.sin(th) + n * np.cos(th)
    h = e * np.cos(th) - n * np.sin(th)
    dr = np.radians(dip)
    d = h * np.cos(dr) + z * np.sin(dr)
    sk, dk, xk, zk = s[keep], d[keep], dx[keep], dz[keep]
    W = [dk[q].max() - dk[q].min() + zk[q].mean() for b in np.unique(np.floor(sk / xk.mean()))
         for q in [np.floor(sk / xk.mean()) == b]]
    L = [sk[q].max() - sk[q].min() + xk[q].mean() for b in np.unique(np.floor(dk / zk.mean()))
         for q in [np.floor(dk / zk.mean()) == b]]
    L, W = float(np.percentile(L, 75)), float(np.percentile(W, 75))
    m0 = float((MU * slip * ar * 1e6).sum())
    return dict(L=L, W=W, S=L * W, A_kept=float(ar[keep].sum()), dmax=float(slip.max()),
                mw_mu30=(np.log10(m0) - 9.05) / 1.5, strike=strike, dip=dip)


def main2():
    rows = []
    for eid, (name, mw) in EVENTS.items():
        u = usgs(eid)
        c = cloud(TD / "usgs_ffm" / eid / "complete_inversion.fsp")
        rows.append(dict(event=name, mw_cat=mw, model="USGS (Hayes, NEIC)", kind="USGS", S_struct=u["S"],
                         **{k: c[k] for k in ("L", "W", "S", "A_kept", "dmax", "mw_mu30")}))
    for tag, (name, src, mw) in INDEP.items():
        p = next(MODELS.glob(f"*/{tag}.fsp"))
        c = cloud(p)
        rows.append(dict(event=name, mw_cat=mw, model=src, kind="independent",
                         **{k: c[k] for k in ("L", "W", "S", "A_kept", "dmax", "mw_mu30")}))
    for f, (name, mw, src) in GRID.items():
        g = grid(f)
        rows.append(dict(event=name, mw_cat=mw, model=src, kind="independent",
                         **{k: g[k] for k in ("L", "W", "S", "A_kept", "dmax", "mw_mu30")}))
    d = pd.DataFrame(rows)
    d.to_csv(TD / "models.csv", index=False, float_format="%.4g")
    return d


def events(d):
    """Per event the median log S over its independent papers (a paper's several models first reduced to their
    median), and each relation's z at the catalogue Mw; Antofagasta 1995 from the USGS model alone."""
    q = d[d.kind == "independent"].copy()
    q["paper"] = q.model.str.replace(r" \(\d\)$", "", regex=True)
    q["logS"] = np.log10(q.S)
    p = q.groupby(["event", "paper"]).agg(logS=("logS", "median"), mw=("mw_cat", "first")).reset_index()
    e = p.groupby("event").agg(logS=("logS", "median"), lo=("logS", "min"), hi=("logS", "max"), n=("paper", "size"),
                               mw=("mw", "first")).reset_index()
    a = d[(d.kind == "USGS") & (d.event == "Antofagasta 1995")]
    e = pd.concat([e, pd.DataFrame([dict(event="Antofagasta 1995 (USGS only)", logS=np.log10(a.S.iloc[0]),
                                         lo=np.nan, hi=np.nan, n=0, mw=a.mw_cat.iloc[0])])], ignore_index=True)
    for k, (fn, sd) in REL.items():
        if sd:
            e[f"z_{k}"] = (e.logS - fn(e.mw.to_numpy())) / sd
    e = e.sort_values("mw").reset_index(drop=True)
    e.to_csv(TD / "events.csv", index=False, float_format="%.4g")
    return e


def figure2(d, e):
    apply(size=8)
    fig, ax = plt.subplots(figsize=(6.6, 4.6), layout="constrained")
    m = np.linspace(7.4, 9.7, 100)
    for k, c in zip(REL, (SERIES[0], SERIES[1], SERIES[3], "0.45")):
        fn, sd = REL[k]
        ax.plot(m, 10 ** fn(m), color=c, lw=1.6, ls="-" if sd else "--", label=k + ("" if sd else " (crustal)"))
        if sd:
            ax.fill_between(m, 10 ** (fn(m) - sd), 10 ** (fn(m) + sd), color=c, alpha=0.08, lw=0)
    i, u = d[d.kind == "independent"], d[d.kind == "USGS"]
    jit = lambda x: x + np.random.default_rng(1).uniform(-0.03, 0.03, len(x))
    ax.plot(jit(i.mw_cat.to_numpy()), i.S, "o", mfc="none", mec="0.35", ms=4, label="independent slip models")
    ax.plot(u.mw_cat, u.S, "x", color="0.35", ms=5, label="USGS (Hayes) models")
    ax.plot(e.mw, 10 ** e.logS, "D", color=INK, ms=6, label="event median (independent papers)")
    for _, r in e.iterrows():
        ax.annotate(r.event.split()[0], (r.mw, 10 ** r.logS), xytext=(6, -2), textcoords="offset points", fontsize=7)
    ax.set_yscale("log")
    ax.set_xlabel("Mw (our catalogue)")
    ax.set_ylabel("rupture area S = L W, Allen–Hayes trimming (km²)")
    ax.legend(fontsize=6.3, frameon=False, loc="upper left")
    darkgrid(ax)
    fig.savefig(TD / "scaling_independent.png", dpi=200, facecolor="white")
    plt.close(fig)
