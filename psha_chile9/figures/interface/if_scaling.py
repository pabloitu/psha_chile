"""Interface rupture scaling against Chilean megathrust ruptures (HAZ_02 Q8, D-IF-05; supplement, topic 59 K). Every
slip model of data/raw/slip_models measured the way of allen_hayes_2017 (p. 1241): subfaults below 0.15 Dmax trimmed;
along strike and along dip on the model's mean plane, per column the down-dip extent and per row the along-strike
extent of what is left, W and L their 75th percentiles, S = L W. The map grids: area on the fault from the Slab2 dip,
bins of 10 km. Each study counted once (its several models reduced to their median), an event the median over its
studies; Antofagasta 1995 has only the USGS model. Mw of the catalogue run of config/fig.yaml.
a: S against Mw with the relations as OpenQuake implements them (median and 1 sigma); b: each event's misfit in units of
each relation's sigma."""
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openquake.hazardlib import valid
from scipy.io import netcdf_file
from scipy.spatial import cKDTree

from psha9.common import plots as P

D = P.ROOT / "data" / "raw" / "slip_models"
DIP = P.ROOT / "data" / "raw" / "slab2" / "sam_slab2_dip_02.23.18_2026-11-15.xyz"
XI, MU = 0.15, 3.0e10
REL = {"StrasserInterface": ("Strasser et al. (2010)", P.SERIES[0], "-"),
       "AllenHayesInterfaceBilinear": ("Allen and Hayes (2017)", P.SERIES[3], "-"),
       "ThingbaijamInterface": ("Thingbaijam et al. (2017), not in the model", P.SERIES[1], "--"),
       "Leonard2014_Interplate": ("Leonard (2014), crustal; the CSN's interface", "0.45", ":")}
EVENTS = {"1960-05-22": "Valdivia 1960", "1985-03-03": "Valparaíso 1985", "1995-07-30": "Antofagasta 1995",
          "2007-11-14": "Tocopilla 2007", "2010-02-27": "Maule 2010", "2014-04-01": "Iquique 2014",
          "2015-09-16": "Illapel 2015"}
STUDY = {"MEND": "Mendoza et al. 1994", "BEJA": "Béjar-Pizarro et al. 2010", "MOTA": "Motagh et al. 2010",
         "SLAD": "Sladen (Caltech)", "ZENG": "Zeng et al. 2007", "DELO": "Delouis et al. 2010", "LORI": "Lorito et al. 2011",
         "LUTT": "Luttrell et al. 2011", "POLL": "Pollitz et al. 2011", "SHAO": "Shao et al. (UCSB)", "OKUW": "Okuwaki et al. 2016"}


def fsp(p):
    """Subfaults of an FSP file (lat, lon, depth, slip, dx, dz) and the mean strike and dip."""
    t = p.read_text(errors="ignore")
    g0 = re.search(r"Dx\s*=\s*([\d.]+)\s*km\s+Dz\s*=\s*([\d.]+)\s*km", t)
    seg = re.split(r"%\s*SEGMENT\s*#", t)
    rows, st, dp = [], [], []
    for s in seg[1:] if len(seg) > 1 else [t]:
        g = re.search(r"Dx\s*=\s*([\d.]+)\s*km\s+Dz\s*=\s*([\d.]+)\s*km", s) if len(seg) > 1 else None
        dx, dz = float((g or g0)[1]), float((g or g0)[2])
        k = float((re.search(r"STRI?KE?\s*=\s*(-?[\d.]+)", s) or re.search(r"STRK\s*=\s*(-?[\d.]+)", t))[1])
        d = float((re.search(r"DIP\s*=\s*([\d.]+)", s) or re.search(r"DIP\s*=\s*([\d.]+)", t))[1])
        for l in s.splitlines():
            r = l.split()
            if len(r) >= 6 and not l.lstrip().startswith("%"):
                try:
                    v = [float(x) for x in r[:6]]
                except ValueError:
                    continue
                rows.append([v[0], v[1], v[4], v[5], dx, dz])
                st.append(k)
                dp.append(d)
    a = np.array(rows)
    s = np.radians(st)
    return a, np.degrees(np.arctan2(np.sin(s).mean(), np.cos(s).mean())), float(np.mean(dp))


def measure(lat, lon, z, slip, ar, bs, bd, strike, dip, cosd=None):
    """L, W, S of the slip kept above 0.15 Dmax; bins bs along strike and bd along dip (km)."""
    k = slip >= XI * slip.max()
    th, dr = np.radians(strike), np.radians(dip)
    e = (lon - lon.mean()) * 111.32 * np.cos(np.radians(lat.mean()))
    n = (lat - lat.mean()) * 111.32
    s = e * np.sin(th) + n * np.cos(th)
    h = e * np.cos(th) - n * np.sin(th)
    d = h * np.cos(dr) + z * np.sin(dr) if cosd is None else h / cosd
    s, d, bs, bd = s[k], d[k], bs[k], bd[k]
    cs, cd = np.floor(s / bs.mean()), np.floor(d / bd.mean())
    W = [d[cs == c].max() - d[cs == c].min() + bd[cs == c].mean() for c in np.unique(cs)]
    L = [s[cd == c].max() - s[cd == c].min() + bs[cd == c].mean() for c in np.unique(cd)]
    L, W = np.percentile(L, 75), np.percentile(W, 75)
    return L, W, L * W, (np.log10((MU * slip * ar * 1e6).sum()) - 9.05) / 1.5


def from_fsp(p):
    a, strike, dip = fsp(p)
    lat, lon, z, slip, dx, dz = a.T
    return measure(lat, lon, z, slip, dx * dz, dx, dz, strike, dip)


def from_grid(p):
    if p.suffix == ".grd":
        n = netcdf_file(str(p), mmap=False)
        x, y, s = (np.array(n.variables[k][:], float) for k in ("x", "y", "z"))
    else:
        import rasterio
        with rasterio.open(p) as r:
            s = r.read(1, masked=True).filled(np.nan).astype(float)
            x = r.transform.c + r.transform.a * (np.arange(r.width) + 0.5)
            y = r.transform.f + r.transform.e * (np.arange(r.height) + 0.5)
    X, Y = np.meshgrid(x, y)
    s = np.where(np.isfinite(s), s, 0.0).ravel()
    q = np.loadtxt(DIP, delimiter=",")
    q = q[np.isfinite(q[:, 2])]
    q[:, 0] = np.where(q[:, 0] > 180, q[:, 0] - 360, q[:, 0])
    cosd = np.cos(np.radians(q[cKDTree(q[:, :2]).query(np.c_[X.ravel(), Y.ravel()])[1], 2]))
    am = np.abs(np.gradient(x)).mean() * 111.32 * np.cos(np.radians(Y.ravel())) * np.abs(np.gradient(y)).mean() * 111.32
    ten = np.full(s.size, 10.0)
    return measure(Y.ravel(), X.ravel(), np.zeros(s.size), s, am / cosd, ten, ten, 10.0, 0.0, cosd)


def models():
    rows = []
    for p in sorted(D.glob("*/*")):
        if p.suffix not in (".fsp", ".grd", ".tif"):
            continue
        n = p.name
        if n.startswith("usgs_"):
            ev, study, kind = n.split("_")[1], "USGS (Hayes, NEIC)", "USGS"
        elif n.startswith("caltech_"):
            ev, study, kind = n.split("_")[2], "Wei (Caltech)", "independent"
        elif n.startswith("slip_"):
            ev, kind = n.split("_")[1], "independent"
            study = {"moreno09": "Moreno et al. 2009", "moreno12": "Moreno et al. 2012", "bravo19": "Bravo et al. 2019"}[n.split("_")[2]]
        else:
            ev, study, kind = n[1:5] + n[5:11].lower(), STUDY[n[13:17]], "independent"
        L, W, S, mw = (from_fsp if p.suffix == ".fsp" else from_grid)(p)
        rows.append(dict(file=n, year=re.search(r"(19|20)\d\d", ev)[0], study=study, kind=kind, L=L, W=W, S=S, mw_moment=mw))
    d = pd.DataFrame(rows)
    d["event"] = d.year.map({k[:4]: v for k, v in EVENTS.items()})
    return d


def catalogue_mw():
    c = pd.read_csv(P.run("classes") / "catalog.csv", usecols=["time", "mw", "w_interface"], low_memory=False)
    c["day"] = c.time.str[:10]
    return {v: float(c[(c.day == k) & (c.w_interface > 0.5)].mw.max()) for k, v in EVENTS.items()}


def events(d, mw):
    q = d[d.kind == "independent"].assign(lg=np.log10(d.S))
    e = q.groupby(["event", "study"]).lg.median().groupby("event").agg(["median", "min", "max", "size"])
    a = d[d.event == "Antofagasta 1995"]
    e.loc["Antofagasta 1995"] = [np.log10(a.S.iloc[0]), np.nan, np.nan, 0]
    e["mw"] = [mw[k] for k in e.index]
    for k in REL:
        m = valid.mag_scale_rel(k)
        sd = m.get_std_dev_area(8.0, 90.0)
        if sd:
            e[k] = [(lg - np.log10(m.get_median_area(w, 90.0))) / sd for lg, w in zip(e["median"], e.mw)]
    return e.sort_values("mw")


d = models()
mw = catalogue_mw()
d["mw"] = d.event.map(mw)
e = events(d, mw)
P.apply()
fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.2), layout="constrained", gridspec_kw=dict(width_ratios=[1.35, 1]))
P.darkgrid(ax)
m = np.linspace(7.4, 9.7, 100)
for k, (lab, c, ls) in REL.items():
    r = valid.mag_scale_rel(k)
    a = np.array([r.get_median_area(x, 90.0) for x in m])
    ax[0].plot(m, a, color=c, ls=ls, lw=1.3, label=lab)
    sd = r.get_std_dev_area(8.0, 90.0)
    if sd and k != "ThingbaijamInterface":
        ax[0].fill_between(m, a / 10 ** sd, a * 10 ** sd, color=c, alpha=0.08, lw=0)
rng = np.random.default_rng(0)
i, u = d[d.kind == "independent"], d[d.kind == "USGS"]
ax[0].scatter(i.mw + rng.uniform(-0.03, 0.03, len(i)), i.S, s=12, facecolors="none", edgecolors="0.35", lw=0.6,
              label="Published slip models", zorder=3)
ax[0].scatter(u.mw, u.S, s=14, marker="x", color="0.35", lw=0.8, label="USGS finite-fault models", zorder=3)
ax[0].scatter(e.mw, 10 ** e["median"], s=26, marker="D", color=P.INK, label="Event, median over studies", zorder=4)
OFF = {"Tocopilla 2007": (-6, -9, "right"), "Valparaíso 1985": (-6, 7, "right"), "Antofagasta 1995": (7, -8, "left"),
       "Iquique 2014": (7, -4, "left"), "Illapel 2015": (7, -6, "left"), "Maule 2010": (7, -3, "left"),
       "Valdivia 1960": (-7, 6, "right")}
for ev, r in e.iterrows():
    dx, dy, ha = OFF[ev]
    ax[0].annotate(ev, (r.mw, 10 ** r["median"]), xytext=(dx, dy), textcoords="offset points", fontsize=5.5, ha=ha)
ax[0].set_yscale("log")
ax[0].set_xlabel("$M_\\mathrm{w}$")
ax[0].set_ylabel("Rupture area $S = LW$ (km²)")
y = np.arange(len(e))
ax[1].axvspan(-1, 1, color="0.5", alpha=0.15, lw=0)
ax[1].axvline(0, color=P.INK, lw=0.6)
for j, k in enumerate([k for k in REL if k in e]):
    ax[1].plot(e[k], y + (j - 1) * 0.18, "o" if k != "ThingbaijamInterface" else "s", ms=3.5, color=REL[k][1], ls="")
ax[1].set_yticks(y, [f"{ev}{'*' if r['size'] == 0 else ''}" for ev, r in e.iterrows()], fontsize=6)
ax[1].set_ylim(-0.6, len(e) - 0.1)
ax[1].set_xlabel("Misfit of the event (σ of the relation)")
for a, t, x in zip(ax, "ab", (0.02, 0.96)):
    a.text(x, 0.97, t, transform=a.transAxes, va="top", ha="left" if t == "a" else "right", fontweight="bold")
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4, fontsize=5.5, frameon=False)
P.save(fig, "interface", "if_scaling")
pd.set_option("display.width", 200)
print(d[["event", "study", "kind", "mw", "mw_moment", "L", "W", "S"]].round(1).to_string(index=False))
print(e.round(2).to_string())
print({k: round(float(e[k].mean()), 2) for k in REL if k in e})
