"""Trial, not used: the converted-mb bias at Mw 5.0-5.5 (i, test 4), its effect on rates, and Cabello et al. (2025)
and Candia and Macedo (2026) on the same events."""
import numpy as np
import pandas as pd

from psha9.catalog import figs, magnitude as G
from psha9.catalog.match import ROOT, near, tsec, year

r = ROOT / "runs/catalog/cat-02"
c = pd.read_csv(r / "catalog.csv", low_memory=False)
c["nonquake"] = c.nonquake.fillna("")
c["t"], c["yr"] = tsec(c.time), year(tsec(c.time))
M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float))
W = M[M.scale.isin(["GUC Mwr", "CSN web Mw", "NEIC Mwr"])].pivot(index="event_id", columns="scale", values="mag")
reg = pd.Series(G.first([(k, W[k].to_numpy()) for k in W])[0], index=W.index)

# other catalogues on our events: one-to-one nearest within 10 s and 50 km, from 1976
cab = pd.read_csv(ROOT / "data/raw/catalog/cabello_2026-11-10_events.csv", low_memory=False, dtype={"src_id": str})
cm = pd.read_csv(ROOT / "data/raw/catalog/cabello_2026-11-10_mags.csv", low_memory=False, dtype={"src_id": str})
cab["mw"] = cab.src_id.map(cm[cm.mag_type == "magnitude"].set_index("src_id").mag)
cnd = pd.read_csv(ROOT / "../psha_chile8/catalog/cache/candia_macedo.csv", low_memory=False)
cnd = cnd[cnd.group == 1] if "group" in cnd else cnd
q = c[(c.yr >= 1976) & c.in_domain_17g].reset_index(drop=True)
for nm, o in (("cabello", cab), ("candia", cnd)):
    o = o.assign(t=tsec(o.time.astype(str).str.rstrip("Z")))
    o = o[np.isfinite(o.t) & np.isfinite(o.lat)]
    i, j, dt, dd = near(q.t.to_numpy(), q.lat.to_numpy(), q.lon.to_numpy(), o.t.to_numpy(), o.lat.to_numpy(), o.lon.to_numpy(), 10, 50)
    k = pd.DataFrame({"i": i, "j": j, "c": np.abs(dt) / 10 + dd / 50}).sort_values("c").drop_duplicates("i").drop_duplicates("j")
    q[nm] = np.nan
    q.loc[k.i.to_numpy(), nm] = o.mw.to_numpy(float)[k.j.to_numpy()]

# 1. same events: ours converted from mb, with a regional Mw
mb = q.relation_id.astype(str).str.startswith(("ISC mb", "NEIC mb"))
x = q.assign(reg=q.event_id.map(reg))
rows = []
for lo in (4.5, 4.75, 5.0, 5.25):
    k = x.reg.between(lo, lo + 0.25 - 1e-9)
    row = {"regional Mw": f"{lo}–{lo + 0.25}"}
    for nm, v in (("ours, converted mb (held as measured: not used)", None),):
        pass
    a = x[k & x.mw_kind.eq("direct")]
    # our mb conversion on events that have a regional Mw (their own Mw is the measured one)
    p = M[M.scale.isin(["ISC mb", "NEIC mb"]) & M.event_id.isin(a.event_id)].sort_values("scale").drop_duplicates("event_id")
    p = p.join(a.set_index("event_id")[["depth", "yr", "reg"]], on="event_id")
    F = __import__("json").load(open(r / "relations.json"))
    y = np.concatenate([G.convert(F[s], g.mag.to_numpy(float), g.depth.to_numpy(float), g.yr.to_numpy(float))[0] - g.reg.to_numpy()
                        for s, g in p.groupby("scale")]) if len(p) else np.array([])
    row["ours (mb converted)"] = round(float(np.median(y)), 2)
    row["n"] = len(y)
    for nm in ("cabello", "candia"):
        d = (a[nm] - a.reg).dropna()
        row[f"{nm} − regional"] = round(float(np.median(d)), 2) if len(d) >= 20 else np.nan
        row[f"n {nm}"] = len(d)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))

# 2. effect on declustered rates: mb-converted events moved down by the measured bias per bin
bias = {5.0: 0.09, 5.25: 0.07}
d = c[c.in_domain_17g & c.nonquake.eq("")].copy()
cmb = d.relation_id.astype(str).str.startswith(("ISC mb", "NEIC mb"))
corr = d.mw.copy()
for lo, b in bias.items():
    k = cmb & d.mw.between(lo - 0.05, lo + 0.25 - 0.05 - 1e-9)
    corr[k] = (d.mw[k] - b).round(1)
for lab, m in (("as is", d.mw), ("mb corrected", corr)):
    T, *_ , rate, big, hb, H = figs.acceptance(d.assign(mw=m))
    r5 = rate[5.0][0]
    print(lab, "declustered M>=5 rate per yr by period:", np.round(r5, 1), "departure", round(float(np.abs(r5 / r5.mean() - 1).max()), 3),
          "| b 1976 on (full, floor 5.0):", T[T.test == 3].iloc[0].subset.split("b ")[-1])
