"""The arc slip rate partitioned across all faults of the Liquiñe–Ofqui region, by orientation (CR_03, trial, not used).

Step 0: faults_orientation.csv (strike, dip, rake, slip rate and their provenance). Step 1: transects every 0.1° from
37° to 47° S through the arc axis (72.5° W) normal to the Nazca trench (data/raw/trenches/nazca_trench_2026-11-21.shp; south of its end at 45.85° S the
strike of its last segment), the margin-parallel rate v of every fault a transect crosses, dextral positive, from the
horizontal slip vector of the hanging wall (traces ordered so the fault dips to their right): u = s (cos λ ŝ − sin λ
cos δ n̂), projected on the margin direction, with the sign of the west block relative to the east; for a vertical
fault this is s cos λ cos θ, for the rest it adds the dip-slip term of the brief with the sign set by the geometry.
Two readings of the database slip rate: net slip (A) and strike-slip component (B, net = s / |cos λ|). Step 2: the
profile. Step 3: the sharing factor min(1, V / Σ v) per transect, a fault takes the mean along its span; V = 3 and
6.5 mm/yr. Step 4 (--run): SHERIFS (reference branch, five runs) on the partitioned rates, and the inversion's implied
coupling.

python trials/slip_partition/partition.py [--run]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapefile
from pyproj import Transformer
from shapely.geometry import LineString, Point

from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import build as B, common as C, faults as F, join as J, multifault as MF, rupset as RS

OUT = Path(__file__).parent
RF, MFC = C.MODEL["reference"], C.CFG["multifault"]
psi, scl, z, jump = RF["psi"], RF["scaling"], MFC["thickness"][0], MFC["jump"]
TO = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform
LATS = np.round(np.arange(-47.0, -36.99, 0.1), 1)
FINE = np.round(np.arange(-47.0, -36.99, 0.01), 2)
TOTALS = {"V3": 3.0, "V6.5": 6.5}
AXIS = -72.5
PUB = [("GPS sliver 6.5 (Wang 2007, not read)", 6.5, None), ("Holocene at Liquiñe 18.8 ± 2 (Astudillo-Sotomayor 2021, not read)", 18.8, -39.7),
       ("South of 45° S 11.6–24.6 (De Pascale 2021, not read)", (11.6, 24.6), -45.5)]


def faults():
    """The 48 traces of the system and the 22 other faults of the region, with the provenance of the raw table."""
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=RF["fault_pad"])
    xi = np.flatnonzero(B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"])
    s, extra = S_["lofs"], sA.iloc[xi]
    fl = pd.concat([s.assign(system=True), extra.assign(system=False)], ignore_index=True)[["fid", "name", "dip", "rake", "sr", "L", "trace", "system"]]
    raw = pd.read_csv(C.ROOT / "data/raw/faults/faults_A_2026-11-22.csv").set_index("fid")
    for c in ("kin", "kin_src", "dip_txt", "dip_src", "sr_kind", "sr_txt", "sr_src"):
        fl[c] = raw.loc[fl.fid, c].to_numpy()
    fl["dip_from"] = np.where(fl.dip_src.str.contains("class", na=False), "class value (>60 -> 72, D-CR-08)", "source text")
    fl["rake_from"] = "kinematic class of the release (dextral 180, dextral-normal -135, sinistral-reverse 45)"
    fl["sr_from"] = np.where(fl.sr_kind == "class", "class value (0.1-1 -> 0.5, 1-5 -> 3.0)", fl.sr_kind)
    g = [LineString(list(zip(*TO(*np.asarray(t).T)))) for t in fl.trace]
    fl["utm"] = g
    fl["strike"] = [(np.degrees(np.arctan2(q.coords[-1][0] - q.coords[0][0], q.coords[-1][1] - q.coords[0][1])) % 360) for q in g]
    return fl, s, extra, sA, xi


def trench():
    r = shapefile.Reader(str(C.ROOT / "data/raw/trenches/nazca_trench_2026-11-21.shp"))
    p = np.array(r.shapes()[0].points)
    p = p[np.argsort(p[:, 1])]
    return p


def transects(p):
    """Per latitude: the trench point, the margin strike (azimuth of the trench segment there, pointing north) and the
    transect line in UTM, 600 km toward the continent."""
    out = {}
    pu = np.array([TO(x, y) for x, y in p])
    for y in FINE:
        i = int(np.clip(np.searchsorted(p[:, 1], y), 1, len(p) - 1))
        a, b = pu[i - 1], pu[i]
        az = ((np.degrees(np.arctan2(b[0] - a[0], b[1] - a[1])) + 90) % 180) - 90
        # the transect through the arc axis (lon AXIS) at latitude y, normal to the trench strike there, 300 km each way
        x0 = np.array(TO(AXIS, y))
        d = np.radians(az + 90)
        u = np.array([np.sin(d), np.cos(d)])
        line = LineString([tuple(x0 - 300e3 * u), tuple(x0 + 300e3 * u)])
        out[y] = dict(strike=az, line=line, note="extrapolated" if y < p[0, 1] else "")
    return out


def crossings(fl, tr):
    """Every (transect, fault) crossing: the fault's local strike there, θ, and v for both readings."""
    rows = []
    for y, q in tr.items():
        m = np.radians(q["strike"])
        mhat = np.array([np.sin(m), np.cos(m)])
        for i, f in fl.iterrows():
            x = f.utm.intersection(q["line"])
            if x.is_empty:
                continue
            pt = x if isinstance(x, Point) else list(x.geoms)[0]
            d = f.utm.project(pt)
            c = np.array(f.utm.coords)
            seg = np.cumsum(np.r_[0, np.hypot(*np.diff(c, axis=0).T)])
            k = int(np.clip(np.searchsorted(seg, d) - 1, 0, len(c) - 2))
            sv = c[k + 1] - c[k]
            shat = sv / np.hypot(*sv)
            nhat = np.array([shat[1], -shat[0]])
            lam, dl = np.radians(f.rake), np.radians(f.dip)
            theta = np.degrees(np.arctan2(shat[0] * mhat[1] - shat[1] * mhat[0], shat @ mhat))
            sign = -1.0 if nhat[0] > 0 else 1.0
            u = np.cos(lam) * shat - np.sin(lam) * np.cos(dl) * nhat
            vA = sign * f.sr * (u @ mhat)
            net = f.sr / max(abs(np.cos(lam)), 0.1)
            vB = sign * net * (u @ mhat)
            rows.append(dict(lat=y, fid=f.fid, system=f.system, sr=f.sr, rake=f.rake, dip=f.dip, strike_local=np.degrees(np.arctan2(*shat)) % 360, theta=theta, vA=vA, vB=vB, net_B=net))
    return pd.DataFrame(rows)


def main(run=False):
    apply(size=10)
    fl, s, extra, sA, xi = faults()
    p = trench()
    tr = transects(p)
    cr = crossings(fl, tr)
    cr.round(4).to_csv(OUT / "crossings.csv", index=False)
    cf = cr
    cr = cr[np.isin(np.round(cr.lat, 2), np.round(LATS, 2))]
    fl0 = fl.drop(columns=["trace", "utm"])
    fl0["crossed_by"] = fl0.fid.map(cr.groupby("fid").size()).fillna(0).astype(int)
    fl0["v_net_mean"] = fl0.fid.map(cr.groupby("fid").vA.mean())
    fl0["v_ss_mean"] = fl0.fid.map(cr.groupby("fid").vB.mean())
    fl0.round(3).to_csv(OUT / "faults_orientation.csv", index=False)
    print(f"{len(fl)} faults ({fl.system.sum()} traces of the system, {(~fl.system).sum()} others); transects {LATS.min()}..{LATS.max()} (profile every 0.1°, factors every 0.01°), trench strike {min(q['strike'] for q in tr.values()):.0f} to {max(q['strike'] for q in tr.values()):.0f}°, extrapolated south of {p[0, 1]:.2f}° S")
    print("provenance:", fl.dip_from.value_counts().to_dict(), fl.sr_from.value_counts().to_dict(), fl.kin.value_counts().to_dict())
    print(f"faults not crossed by a 0.1° transect: {(fl0.crossed_by == 0).sum()}; faults with v < 0 (motion the other way, reading A): {sorted(set(cr[cr.vA < 0].fid))}")
    # the profile
    prof = cr.groupby("lat").agg(vA=("vA", "sum"), vB=("vB", "sum"), n=("fid", "size")).reindex(LATS).fillna(0)
    sy = cr[cr.system].groupby("lat").agg(vA=("vA", "sum"), vB=("vB", "sum")).reindex(LATS).fillna(0)
    plain = cr.groupby("lat").sr.sum().reindex(LATS).fillna(0)
    prof["vA_system"], prof["vB_system"], prof["sum_sr"] = sy.vA, sy.vB, plain
    prof.round(3).to_csv(OUT / "profile.csv")
    on = prof.n > 0
    print(f"profile (reading A, net slip): all faults {prof.vA[on].min():.1f}-{prof.vA[on].max():.1f} median {prof.vA[on].median():.1f} mm/yr; system {prof.vA_system[on].median():.1f}; plain sum of rates {plain[on].median():.1f} (max {plain.max():.1f}); reading B median {prof.vB[on].median():.1f}")
    # the sharing
    # the factors from the fine transects (every 0.01°), so that no trace falls between two transects
    pf = cf.groupby("lat").agg(vA=("vA", "sum"), vB=("vB", "sum"))
    fac = {}
    for k, V in TOTALS.items():
        for rd in ("A", "B"):
            vcol = "vA" if rd == "A" else "vB"
            ft = (V / pf[vcol]).clip(upper=1.0).where(pf[vcol] > 0, 1.0)
            ff = cf.groupby("fid").lat.apply(lambda ls: float(ft.loc[ls].mean()))
            fac[(k, rd)] = fl.fid.map(ff).fillna(1.0).to_numpy()
    print(f"faults never crossed by a fine transect: {int((~fl.fid.isin(cf.fid)).sum())}")
    tab = pd.DataFrame({"fid": fl.fid, "system": fl.system, "sr": fl.sr, **{f"f_{k}_{rd}": v for (k, rd), v in fac.items()}})
    for (k, rd), v in fac.items():
        tab[f"sr_{k}_{rd}"] = fl.sr * v
    tab.round(3).to_csv(OUT / "sharing_factors.csv", index=False)
    print("summed slip rate of the 70 faults before:", f"{fl.sr.sum():.1f} mm/yr (system {fl.sr[fl.system].sum():.1f}, others {fl.sr[~fl.system].sum():.1f}); after:",
          "; ".join(f"{k} {rd}: {(fl.sr * v).sum():.1f} (system {(fl.sr * v)[fl.system].sum():.1f})" for (k, rd), v in fac.items()))

    fig, axs = plt.subplots(1, 2, figsize=(12, 6.5), layout="constrained", sharey=True, width_ratios=[1.4, 1])
    ax = axs[0]
    pfs = cf[cf.system].groupby("lat").vA.sum().reindex(pf.index).fillna(0)
    pln = cf.groupby("lat").sr.sum().reindex(pf.index).fillna(0)
    ax.plot(pln, pf.index, color="0.5", lw=1.2, ls="--", label="Plain sum of the slip rates (the CR_02 rule)")
    ax.plot(pf.vA, pf.index, color=SERIES[1], lw=2, label="Margin-parallel, all faults, net slip (A)")
    ax.plot(pf.vB, pf.index, color=SERIES[1], lw=1.2, ls=":", label="Margin-parallel, all faults, strike-slip reading (B)")
    ax.plot(pfs, pf.index, color=SERIES[3], lw=1.6, label="Margin-parallel, system traces (A)")
    ax.axvline(3.0, color="k", lw=1, ls="--", label="Class rate 3")
    ax.axvline(6.5, color="0.3", lw=1, ls=":", label=PUB[0][0])
    ax.errorbar(18.8, -39.7, xerr=2.0, fmt="D", color="0.3", ms=6, capsize=3, label=PUB[1][0])
    ax.plot([11.6, 24.6], [-45.5, -45.5], color="0.3", lw=3, solid_capstyle="butt", label=PUB[2][0])
    ax.set_xlim(-2, 26); ax.set_xlabel("Slip rate, mm/yr"); ax.set_ylabel("Latitude")
    ax.legend(frameon=False, fontsize=7, loc="upper right"); darkgrid(ax)
    ax = axs[1]
    for (k, rd), col, ls_ in zip(((("V3", "A")), ("V6.5", "A")), (SERIES[1], SERIES[3]), ("-", "-")):
        vcol = "vA"
        ft = (TOTALS[k] / pf[vcol]).clip(upper=1.0).where(pf[vcol] > 0, np.nan)
        ax.plot(ft, pf.index, color=col, lw=1.2, ls=ls_, label=f"Factor, V {TOTALS[k]:g} mm/yr (A)")
    ax.set_xlim(0, 1.05); ax.set_xlabel("Sharing factor per transect")
    ax.legend(frameon=False, fontsize=8, loc="lower left"); darkgrid(ax)
    fig.savefig(OUT / "profile.png", dpi=150)

    if run:
        step4(fl, s, extra, sA, xi, fac)


def step4(fl, s, extra, sA, xi, fac):
    b = C.unit_fit("lofs")["b"]
    fit = J.fits()[("lofs", "taper")]
    chains, _ = MF.scenarios(s, "lofs", jump, True)
    log = OUT / "sherifs.log"
    n = len(s)
    # the inversion's implied coupling: target rows from the first bin two subsections reach (6.1), moment over the budget
    tg = np.where(C.FC >= 6.05, 0.0, 0.0)
    k = np.rint((C.CENTRES - F.MMIN) / F.DM).astype(int)
    ok = (k >= 0) & (k < F.NB)
    inc = np.zeros(F.NB)
    inc[k[ok]] = np.asarray(fit)[ok]
    inc = np.where(C.FC >= 6.05, inc, 0.0)
    inc = np.where(C.FC <= MFC["u3"]["mtop"] + 1e-6, inc, 0.0)
    mo_t = float((inc * F.m0(C.FC)).sum())
    sub = RS.subsections(pd.concat([s, extra], ignore_index=True))
    W = z / np.sin(np.radians(pd.concat([s, extra]).dip.to_numpy()))
    A = sub.L.to_numpy() * W[sub.fault.to_numpy()]
    rows = []
    cases = [("reference", None)] + [(f"{k}_{rd}", v) for (k, rd), v in fac.items()]
    for name, v in cases:
        s2, x2 = s.copy(), extra.copy()
        if v is not None:
            s2["sr"] = s.sr.to_numpy() * v[:n]
            x2["sr"] = extra.sr.to_numpy() * v[n:]
            if "sr_used" in x2:
                x2["sr_used"] = x2.sr
        out = C.ROOT / "runs/crustal/cr-20" if v is None else OUT / name
        r = MF.branch(out, "lofs", s2, chains, z, psi, scl, b, log, jump=jump, coulomb=True, extra=x2)
        tot = J.on_centres(r["fault_rates"].sum(axis=0) + r["scenario_rates"].sum(axis=0) + r["extra_rates"].sum(axis=0))
        bud = np.r_[r["budget"], r["extra_budget"]]
        left = np.r_[r["slip_left"], r["extra_left"]]
        uns = float(np.average(left, weights=bud))
        srall = np.r_[s2.sr.to_numpy(), x2.sr.to_numpy()]
        mo_b = F.MU * (A * 1e6 * psi * srall[sub.fault.to_numpy()] * 1e-3).sum()
        rows.append(dict(case=name, budget_sum=float(bud.sum()), unspent=uns, unspent_system=float(np.average(r["slip_left"], weights=r["budget"])),
                         N6=J.nge(tot, 6), N6_over_fit=J.nge(tot, 6) / J.nge(fit, 6), N7=J.nge(tot, 7), top=float(C.CENTRES[tot > 0].max()),
                         c_sherifs=psi * (1 - uns), c_inversion=mo_t / mo_b, N6_runs=", ".join(f"{q:.4f}" for q in r["n6_runs"])))
        print(rows[-1], flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "step4.csv", index=False, float_format="%.4g")
    print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    main(run="--run" in sys.argv)
