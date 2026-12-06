"""Trial, not used (CAT_04 task 6): classify with a setting and refit with the STATS code: tapered fits on the full
catalogue, no bootstrap, the completeness tables, end year and clusters of stats-03, the units and areas of data-07
(as stats-03); the in-slab depth fractions as stats-04 (catalogue depths).

Usage: python refit.py <setting> [<setting> ...]   (names of common.SET)
"""
import sys
import time

import numpy as np
import pandas as pd
import shapely
import yaml

import common as K
from psha9.stats import depth as DP
from psha9.stats import gr as G
from psha9.stats import run as R

C = K.C
ST = K.ROOT / "runs/stats/stats-03"
DAT = K.ROOT / "runs/data/data-07"
c, g = K.load()
lim, area = R.geometry(DAT)
U = R.units(lim)
te = yaml.safe_load((ST / "run.yaml").read_text())["found"]["end"]
cs = pd.read_csv(ST / "completeness_steps.csv")
T = {k: [(float(a), int(b)) for a, b in zip(q.mw_from, q.complete_since)] for k, q in cs.groupby("series")}
cl = pd.read_csv(ST / f"declustered_{R.S['decluster']['cluster']}.csv").set_index("event_id").cluster


def load(cat):
    d = cat[cat.mw >= G.M0 - 1e-9].copy()
    d["mw"], d["t"] = d.mw.round(1), R.decyear(d.time.to_numpy())
    lon, lat = d.lon.to_numpy(), d.lat.to_numpy()
    ins = {k: shapely.contains_xy(a, lon, lat) for k, a in area.items()}
    for u, s in U.items():
        if s["family"] == "interface":
            w = d.w_interface * (d.sub_interface == R.S["interface"]["sub"]) * ((lat >= s["lat"][0]) & (lat < s["lat"][1]))
        elif s["family"] == "in-slab":
            w = d.w_inslab * (d.sub_inslab == u) * ins["inslab"]
        else:
            w = d.w_crustal * d.sub_crustal.isin(s.get("classes", [u])) * ins["crustal"]
        d["W_" + u] = w.to_numpy(float)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    d["cl"] = pd.factorize(d.event_id.map(cl).fillna(d.event_id))[0]
    return d


def one(nm):
    s = K.SET[nm]
    t0 = time.time()
    C.SC["diff"] = s.get("diff", [-20.0, 20.0])
    o, _ = C.classify(g, w=s["w"], fade=s["fade"], near=s.get("near", 0.0))
    o = pd.concat([o, C.subs(g, o)], axis=1)
    o["top"], o["thk"] = g.top, g.thk
    cat = c.join(o[C.COLS + ["sub_interface", "sub_inslab", "sub_crustal", "top", "thk"]])
    d = load(cat)
    A, rows = {}, []
    for u in sorted(U, key=lambda q: "b_from" in U[q]):
        f = A[u] = R.fit(d, u, U[u], te, T, "taper", A, nboot=0)
        rows.append({"setting": nm, "unit": u, "weight": d["W_" + u].sum(), "mmax": round(f["mmax"] - G.DM / 2, 1), "b": f["b"],
                     "N5": float(G.n_ge(f, 5.0)), "N7": float(G.n_ge(f, 7.0))})
    # in-slab depth fractions (D-IS-04)
    C.SI["w"], C.SI["fade"] = s["w"], s["fade"]
    ev = DP.pick(DP.events(cat, R.decyear(cat.time.to_numpy()))[0], "catalogue")
    r = (ev.d / ev.thk).to_numpy()
    dep = {"setting": nm, "events": len(ev), "weight": ev.w.sum(), "fraction": float(DP.wquant(r, ev.w.to_numpy(), DP.Z["q_low"])),
           "one_layer": float(DP.wquant(r, ev.w.to_numpy(), 50))}
    C.SI["w"], C.SI["fade"], C.SC["diff"] = 15.0, 0.0, [-20.0, 20.0]
    print(f"{nm}: {time.time() - t0:.0f} s")
    return pd.DataFrame(rows), dep


if __name__ == "__main__":
    for nm in sys.argv[1:]:
        f, dep = one(nm)
        tag = nm.replace(" ", "_")
        f.to_csv(K.OUT / f"refit_{tag}.csv", index=False)
        pd.DataFrame([dep]).to_csv(K.OUT / f"refit_depth_{tag}.csv", index=False)
        print(f.round(3).to_string(index=False), dep)
