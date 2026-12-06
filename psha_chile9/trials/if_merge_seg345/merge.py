"""Trial, not used (Pablo 30 Nov, "just as a learning"): seg3-seg5 (32-23.3 deg S) merged into one unit, against the
three segments apart. The merged unit is built as STATS builds a segment: the class weights of the three summed, its
own Mc(t) from the events inside the three footprints, the historical steps, the tapered fit (stats-11 settings).
Rule H at chi 0.8 with the cut of if-04 (+ 0.5 sigma): the budget and the surface are the sums of the three, the cap
the larger of the fitted corner and Strasser's magnitude of that surface. Record check as if-04.

Usage: python trials/if_merge_seg345/merge.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from scipy.stats import poisson

from psha9.common.plots import INK, SERIES, apply, darkgrid
from psha9.interface import build as B
from psha9.interface import mfd as F
from psha9.stats import extend as E
from psha9.stats import geodetic as GD
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

ROOT = B.ROOT
OUT = ROOT / "trials" / "if_merge_seg345"
SEGS = ["seg3", "seg4", "seg5"]
CHI, UP, LO = 0.8, B.C["rule_h"]["upper"], B.C["rule_h"]["lower"]
X = GD.X

st = ROOT / B.C["stats"]
info, cat, dat, U, d, te, T, dec = E.setup(st)
lim, area = R.geometry(dat)

# the merged unit
d["W_m"] = d[[f"W_{u}" for u in SEGS]].sum(1)
e = d[d.in_area]
q = shapely.contains_xy(shapely.union_all([area[u] for u in SEGS]), e.lon.to_numpy(), e.lat.to_numpy())
T["m"] = TB.steps(TB.mc_series(e.mw.to_numpy()[q], e.t.to_numpy()[q]), te)
U["m"] = dict(cls="interface", family="interface", lat=(U["seg3"]["lat"][0], U["seg5"]["lat"][1]), series="m", name="seg3-seg5")
print("merged table:", TB.text(R.table_of(U["m"], T)))
for u in SEGS:
    print(u, TB.text(R.table_of(U[u], T)))

# seismic fits and rule H
g = pd.read_csv(st / "fits_geodetic.csv").query("catalogue == 'full' and construction == 'H' and shape == 'taper' and chi == @CHI and bottom == 50")
g = g.set_index("unit")
k = 1e6 * CHI * X["mu"] * X["v"]
fx, fh = {}, {}
for u in SEGS + ["m"]:
    f = R.fit(d, u, U[u], te, T, "taper", {}, nboot=0)
    fx[u] = f
    if u == "m":
        bud = g.loc[SEGS, "budget"].sum()
        fill = X["mw_area"]["a"] + X["mw_area"]["b"] * np.log10(bud / k)
        r = pd.Series(dict(b=f["b"], rate_mlo=f["rate"], m_lo=f["m_lo"], mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"],
                           cap=max(fill, f["corner"]), char=np.nan, budget=bud))
    else:
        r = g.loc[u]
    fh[u] = F.rule_h(r, UP, LO)

span = te - 1550
rows = []
for u in SEGS + ["m"]:
    f, h = fx[u], fh[u]
    x = pd.DataFrame(dict(mw=G.centres().round(1), count=f["cnt"], years=f["T"]))
    cs, ns = F.bins(f, 5.0)
    ch, nh = F.bins(h, 5.0)
    rs, rh = F.record(cs, ns, x, span), F.record(ch, nh, x, span)
    rows.append(dict(unit=u, b=f["b"], mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], N7=F.n_ge(cs, ns, 6.95), N8=F.n_ge(cs, ns, 7.95),
                     area_km2=h["budget"] / k, budget=h["budget"], seis_moment=F.moment(cs, ns), cap=h["cap_m"], end=h["top"],
                     T_char=1 / h["char"] if h["char"] else np.inf, H_N7=F.n_ge(ch, nh, 6.95), H_N8=F.n_ge(ch, nh, 7.95),
                     obs75=rs["n75_obs"], obs85=rs["n85_obs"], seis75=rs["n75_exp"], seis85=rs["n85_exp"], H75=rh["n75_exp"], H85=rh["n85_exp"]))
t = pd.DataFrame(rows)
s = t[t.unit.isin(SEGS)][["N7", "N8", "area_km2", "budget", "seis_moment", "H_N7", "H_N8", "obs75", "obs85", "seis75", "seis85", "H75", "H85"]].sum()
t = pd.concat([t, pd.DataFrame([dict(s, unit="apart")])], ignore_index=True)
for m in ("75", "85"):
    for c in ("seis", "H"):
        t[f"P_{c}{m}"] = np.where(t[f"obs{m}"] < t[f"{c}{m}"], poisson.cdf(t[f"obs{m}"].round(), t[f"{c}{m}"]),
                                  poisson.sf(t[f"obs{m}"].round() - 1, t[f"{c}{m}"]))
t["chi_seis"] = t.seis_moment / (t.budget / CHI)
t.round(5).to_csv(OUT / "merge.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 40)
print(t.round(3).to_string(index=False))

# the seven segments summed with the three merged (if-04 record for the other four)
rc = pd.read_csv(ROOT / "runs" / "interface" / B.C["run"] / "tables" / "record.csv").query("variant == 'rule_h'").set_index("unit")
o4 = rc.loc[["seg1", "seg2", "seg6", "seg7"]]
mm = t.set_index("unit").loc["m"]
for m in ("75", "85"):
    ex, ob = o4[f"n{m}_exp"].sum() + mm[f"H{m}"], o4[f"n{m}_obs"].sum() + mm[f"obs{m}"]
    print(f"segmented rule H, seg3-seg5 merged: Mw >= {int(m) / 10}: {ex:.1f} expected / {ob:.1f} observed, P {poisson.cdf(round(ob), ex):.3f} "
          f"(apart: {rc.loc['segments', f'n{m}_exp']:.1f}, P {rc.loc['segments', f'p{m}_fewer']:.3f})")

# figure
apply()
grid = np.round(np.arange(5.0, 9.6, G.DM), 1) - G.DM / 2
cum = lambda c, n: np.array([n[c > m].sum() for m in grid])
nan = lambda y: np.where(y > 0, y, np.nan)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
mo, ro = GD.observed(fx["m"])
tt = t.set_index("unit")
for a, key, title, ex in ((ax[0], fx, "Seismic fit", "seis75"), (ax[1], fh, f"Rule H, χ {CHI:g}, Gaussian to cap + {UP:g} σ", "H75")):
    ap = sum(cum(*F.bins(key[u], 5.0)) for u in SEGS)
    a.plot(grid, nan(ap), color=SERIES[0], lw=1.6, label=f"three segments apart: {tt.loc['apart', ex]:.1f} of Mw ≥ 7.5 since 1830")
    a.plot(grid, nan(cum(*F.bins(key["m"], 5.0))), color=SERIES[1], lw=1.6, label=f"merged: {tt.loc['m', ex]:.1f}")
    a.plot(mo - G.DM / 2, ro, ls="none", marker="o", ms=4.5, mfc="white", mec=INK, mew=0.8, label=f"observed: {tt.loc['m', 'obs75']:.1f}")
    a.set_yscale("log")
    a.set_xlim(5.0, 9.2)
    a.set_ylim(1e-4, 20)
    a.set_title(title, fontsize=10.5)
    a.set_xlabel("Mw")
    a.legend(fontsize=8, loc="lower left", frameon=False)
    darkgrid(a)
ax[0].set_ylabel("N(≥ M) per year, 32–23.3° S")
fig.suptitle("Trial, not used: seg3–seg5 apart and merged", fontsize=11, x=0.01, ha="left")
fig.tight_layout()
fig.savefig(OUT / "merge.png", dpi=200)
print(OUT / "merge.png")
