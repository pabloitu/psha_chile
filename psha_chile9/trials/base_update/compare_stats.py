"""Trial, not used by the pipeline (STATS_09, 6 Dec). The statistics of the base update against the previous runs:
per unit (full catalogue, tapered) b, N(>= 5, 7, 8), Mmax and corner, flagged where the old value lies outside the new
run's bootstrap spread (b by 1.645 sd, the rates by their 5-95 % band, Mmax any change); the Mw >= 7 and >= 8 checks of
D-STA-16 on the margin, the master units and the segments; every large-event check that fails in the fit, declustered
and pad tables; the moment-constrained margin; the Antarctic rows; the (a, b) branches; nodal planes and depth model.

Writes trials/base_update/compare_<new>_<old>.csv and checks_<run>.csv. Usage: python trials/base_update/compare_stats.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.stats import gr as G

TD = Path(__file__).resolve().parent
RS = TD.parents[1] / "runs" / "stats"
PAIRS = (("stats-13", "stats-11"), ("stats-14", "stats-12"), ("stats-14", "stats-13"), ("stats-15", "stats-13"))
IF = ["interface"] + [f"master{i}" for i in range(1, 7)] + [f"seg{i}" for i in range(1, 8)]


def fits(r, f="fits.csv", shape="taper"):
    x = pd.read_csv(RS / r / f)
    return x[x["shape"] == shape].set_index("unit")


def against(new, old):
    a, b = fits(new), fits(old)
    u = [k for k in a.index if k in b.index]
    a, b = a.loc[u], b.loc[u]
    o = pd.DataFrame(dict(b_old=b.b, b=a.b, db=a.b - b.b, b_sd=a.b_sd, mmax_old=b.mmax, mmax=a.mmax, corner_old=b.corner, corner=a.corner), index=u)
    bad = {"b": (o.db.abs() > 1.645 * a.b_sd), "Mmax": a.mmax != b.mmax}
    for M in (5, 7, 8):
        o[f"N{M}_old"], o[f"N{M}"] = b[f"N{M}"], a[f"N{M}"]
        o[f"r_N{M}"] = np.where(b[f"N{M}"] > 0, a[f"N{M}"] / b[f"N{M}"].where(b[f"N{M}"] > 0, 1), np.nan)
        bad[f"N{M}"] = ~((a[f"N{M}_lo"] - 1e-12 <= b[f"N{M}"]) & (b[f"N{M}"] <= a[f"N{M}_hi"] + 1e-12))
    o["beyond"] = [", ".join(k for k, v in bad.items() if v[i]) for i in u]
    return o


def checks(r):
    a = fits(r).loc[[u for u in IF if u in fits(r).index]]
    o = a[["events", "exp7", "obs7", "ok7", "exp8", "obs8", "ok8"]].copy()
    for M in (7, 8):
        lo, hi = zip(*[G.band(e, p) for e, p in zip(a[f"exp{M}"], a[f"phi{M}"])])
        o[f"lo{M}"], o[f"hi{M}"] = lo, hi
    return o


def failing(r):
    rows = []
    for f, key in (("fits.csv", None), ("fits_declustered.csv", "method"), ("fits_pad.csv", "pad")):
        x = pd.read_csv(RS / r / f)
        for M in (7, 8):
            q = x[~x[f"ok{M}"].astype(bool)]
            rows += [dict(table=f, unit=v.unit, shape=v.shape, M=M, which=getattr(v, key) if key else "", exp=getattr(v, f"exp{M}"), obs=getattr(v, f"obs{M}"))
                     for v in q.itertuples()]
    return pd.DataFrame(rows)


def geodetic(r):
    x = pd.read_csv(RS / r / "fits_geodetic.csv")
    h = x[(x.unit == "interface") & (x.construction == "H") & (x.chi == 0.8) & (x.bottom == 50) & (x["shape"] == "taper")].iloc[0]
    an = x[(x.unit == "antarctic") & (x.construction == "seismic") & (x["shape"] == "taper")].iloc[0]
    return h, an


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 200)
    for new, old in PAIRS:
        if not (RS / new / "npd.csv").exists():
            print(new, "not finished")
            continue
        o = against(new, old)
        o.to_csv(TD / f"compare_{new}_{old}.csv", float_format="%.5g")
        print(f"\n{new} against {old}")
        print(o[["b_old", "b", "db", "b_sd", "r_N5", "r_N7", "r_N8", "mmax_old", "mmax", "corner_old", "corner", "beyond"]].round(4).to_string())
        h1, a1 = geodetic(new)
        h0, a0 = geodetic(old)
        print("moment-constrained margin (chi 0.8): cap", round(h0.cap, 3), "->", round(h1.cap, 3), "| char /yr", round(h0.char, 6), "->", round(h1.char, 6),
              "| N8", round(h0.N8, 5), "->", round(h1.N8, 5), "| Mw>=7.5 obs/exp", round(h1.n75_obs, 1), round(h1.n75_exp, 1), "| 8.5", round(h1.n85_obs, 1), round(h1.n85_exp, 1))
        print("Antarctic (chi 0.5):", {k: (round(float(a0[k]), 5) if k in a0 and pd.notna(a0[k]) else None, round(float(a1[k]), 5)) for k in
                                       ("area_km2", "budget", "b", "N5", "N6", "N7", "N8", "vn_pb2002") + tuple(c for c in a1.index if c.startswith(("obs", "events")))})
        f0 = pd.read_csv(RS / old / "depth_fractions.csv")
        f1 = pd.read_csv(RS / new / "depth_fractions.csv")
        print("depth model:", f0[["set", "fraction", "one_layer"]].to_dict("records"), "->", f1[["set", "fraction", "one_layer"]].to_dict("records"))
        n0, n1 = (pd.read_csv(RS / q / "npd.csv").groupby(["cls", "kind"]).weight.sum().round(3) for q in (old, new))
        d = pd.concat([n0, n1], axis=1, keys=["old", "new"])
        print("nodal-plane weights that move:", d[(d.old - d.new).abs() > 0.005].to_dict("index") or "none")
    for r in ("stats-11", "stats-12", "stats-13", "stats-14", "stats-15"):
        if (RS / r / "npd.csv").exists():
            c = checks(r)
            c.to_csv(TD / f"checks_{r}.csv", float_format="%.4g")
            fl = failing(r)
            fl.to_csv(TD / f"failing_{r}.csv", index=False, float_format="%.4g")
            print(f"\nchecks {r}")
            print(c.round(2).to_string())
            print("failing:", fl.round(2).to_string(index=False) if len(fl) else "none")
            t = fits(r)
            q = t.loc[[u for u in IF if u in t.index]]
            print("(a, b) branches, N(>= ab_M) 95th / 5th:", (q.Nctrl_p95 / q.Nctrl_p05).round(2).to_dict())
