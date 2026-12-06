"""Trial, not used by the pipeline (Brief IF_08, Pablo 5 Dec: "try both fits"). The master segments (limit at
25.5 deg S, master.py) with their own seismic fit: own b and rate, tapered, maximum likelihood from Mw 5.0
(stats.run.fit), Mmax as in master.py (the larger of the largest observed + 0.2 and the magnitude that fills the unit).
Two completeness tables:
- margin: the table of the whole margin for every unit (stats-11: the measured steps of the margin series and the
  historical steps of D-STA-03);
- auto: a table per unit made by the rules of stats/table.py, unchanged, on the events inside the unit's footprint:
  the instrumental steps measured from Mc(t) (D-STA-02) and the historical steps of the automatic rule (5-year blocks
  against the unit's instrumental line, BIC). The two published checks of stats (Hakimhashemi and Gruenthal 2012,
  Albarello et al. 2001) are written beside it.
Judged as master.py: expected against observed Mw >= 7, 7.5, 8 and 8.5 inside each fit's own windows, per unit and
summed, and the five scores of the audit on the seven-segment partition.

Writes own_tables.csv, own_mc_series.csv, own_checks.csv, own_units.csv, own_record.csv, own_scores.csv,
own_boot.npz and sources/own_<table>_<msr>.xml. Usage: python trials/master_segments/ownfits.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import yaml

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
import master as MA

from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

CP, AU, A, AC, SEGS, C, MS = MA.CP, MA.AU, MA.A, MA.AC, MA.SEGS, MA.C, MA.MS
TAB = ("margin", "auto")
UN = ["seg7", "seg6", "n255", "s255", "m23", "seg1"]
OWN = set()
BASE = R.table_of


def table_of(s, T, floor=R.F["floor"]):
    """stats.run.table_of, except for a series that already holds its historical steps."""
    return TB.cut(T[s["series"]], floor) if s["series"] in OWN else BASE(s, T, floor)


R.table_of = table_of


def footprints():
    y = yaml.safe_load((CP.ST / "run.yaml").read_text())["reads"]
    fp = R.geometry(CP.ROOT / y["data"])[1]
    south = shapely.box(-85, -30.5, -60, MA.LAT)
    return {"seg7": fp["seg7"], "seg6": fp["seg6"], "n255": fp["seg5"].difference(south),
            "s255": shapely.union_all([fp["seg4"], fp["seg5"].intersection(south)]), "m23": shapely.union_all([fp["seg2"], fp["seg3"]]), "seg1": fp["seg1"]}


def auto(d, te):
    """The automatic table of every unit: measured instrumental steps and the automatic historical steps of the events
    in its footprint (all classes, as stats reads completeness); the two published checks beside them."""
    e = d[d.in_area]
    m, t, lon, lat = (e[c].to_numpy() for c in ("mw", "t", "lon", "lat"))
    tb, mcs, ck = {}, [], []
    for u, g in footprints().items():
        q = shapely.contains_xy(g, lon, lat)
        x = TB.mc_series(m[q], t[q])
        inst = TB.cut(TB.steps(x, te), R.F["floor"])
        k5 = q & (m >= R.F["floor"] - 1e-6)
        hist = TB.historical(m[k5], t[k5], np.ones(int(k5.sum())), te, inst)
        tb[u] = sorted(inst + hist)
        mcs.append(x.assign(unit=u))
        c = TB.checks(m[q], t[q], te)
        since = lambda b: min((y for mf, y in tb[u] if mf <= b + 1e-6), default=np.nan)
        ck.append(c.assign(unit=u, automatic=[since(b) for b in c.mw_from], events=[int((m[q] >= b - 1e-6).sum()) for b in c.mw_from],
                           before_1964=[int(((m[q] >= b - 1e-6) & (t[q] < TB.HIST_FROM)).sum()) for b in c.mw_from]))
    return tb, pd.concat(mcs), pd.concat(ck)


def series(d, U, T, te, sh):
    """Adds the units of the layout and, per table, a series for each: `margin` reads the margin's steps and the
    historical steps of D-STA-03; `auto_<unit>` holds the unit's whole automatic table."""
    MA.layout(d, U, T, "m255", sh)
    f = TD / "own_tables.csv"
    if f.exists():
        x = pd.read_csv(f)
        tb = {u: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for u, g in x.groupby("unit", sort=False)}
    else:
        tb, mcs, ck = auto(d, te)
        pd.DataFrame([dict(unit=u, mw_from=a, complete_since=b) for u, v in tb.items() for a, b in v]).to_csv(f, index=False)
        mcs.round(4).to_csv(TD / "own_mc_series.csv", index=False)
        ck.to_csv(TD / "own_checks.csv", index=False)
    for u in UN:
        T[f"auto_{u}"] = tb[u]
        OWN.add(f"auto_{u}")
    return {"margin": {u: "margin" for u in UN}, "auto": {u: f"auto_{u}" for u in UN}}


def fit_all(d, U, T, te, tb, sh, nboot=0):
    """Own fits of the units under the table `tb`: rates per 0.1 bin on the seven segments, the table of the units, the
    fits (as master.master returns them) and the units with the table's series."""
    lay = MA.layout(d, U, T, "m255", sh)
    out, rows, fits, Uv = {u: 0.0 for u in SEGS}, [], {}, dict(U)
    for k, mem in lay.items():
        s = Uv[k] = dict(U[k], series="margin" if tb == "margin" else f"auto_{k}")
        a, ac = sum(A[q] * w for q, w in mem.items()), sum(AC[q] * w for q, w in mem.items())
        f0 = R.fit(d, k, s, te, T, "taper", done={}, nboot=0)
        f = R.fit(d, k, s, te, T, "taper", done={}, nboot=nboot, tops={k: round(max(f0["mmax"] + G.DM / 2, MA.fill(ac) + G.DM), 1)})
        r = G.rates(f)
        for q, w in mem.items():
            out[q] = out[q] + r * w * A[q] / a
        fits[k] = (f, f, r)
        rows.append(dict(table=tb, unit=k, limits=MA.LIM[k], events=f["nev"], b=f["b"], b_sd=float(np.nanstd(f["bb"])) if nboot else np.nan,
                         mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], **{f"N{M:g}": float(G.n_ge(f, M)) for M in (5.0, 6.0, 7.0, 7.5, 8.0, 8.5)},
                         completeness=TB.text(R.table_of(s, T))))
    return out, pd.DataFrame(rows), fits, Uv


def main(nboot=R.F["nboot"]):
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    sh = MA.strip()
    series(d, U, T, te, sh)
    base = AU.models

    def models(d_, U_, T_, te_, floor=R.F["floor"]):
        out, own, units, fm = base(d_, U_, T_, te_, floor)
        for tb in TAB:
            out["own_" + tb] = fit_all(d_, U_, T_, te_, tb, sh)[0]
        return out, own, units, fm

    AU.models = models
    out, own, _, fm = models(d, U, T, te)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    seq = AU.sequences(d, fm, own)
    pr = AU.prospective(d, U, T, te)
    units, rows, boot = [], [], {}
    for tb in TAB:
        _, x, fits, Uv = fit_all(d, U, T, te, tb, sh, nboot)
        units.append(x)
        rows += MA.record(d, Uv, T, te, fits, tb)
        MA.sources("own_" + tb, fits)
        for k, (f, _, _) in fits.items():
            boot |= {f"{tb}|{k}|fit": np.array([f["b"], f["rate"], f["corner"], f["m_lo"], f["mmax"]]), f"{tb}|{k}|cnt": f["cnt"], f"{tb}|{k}|T": f["T"],
                     f"{tb}|{k}|bb": f["bb"], f"{tb}|{k}|rr": f["rr"]}
    for M in MS:
        e, o, ok = G.check(fm, M)
        lo, hi = G.band(e, G.dispersion(fm, M))
        rows.append(dict(variant="full margin", unit="interface", M=M, exp=e, obs=o, lo=lo, hi=hi, phi=G.dispersion(fm, M), ok=ok))
    units, rc = pd.concat(units), pd.DataFrame(rows)
    units.to_csv(TD / "own_units.csv", index=False, float_format="%.5g")
    rc.to_csv(TD / "own_record.csv", index=False, float_format="%.5g")
    np.savez_compressed(TD / "own_boot.npz", **boot)
    sc = []
    for q in ("own7", "margin", "G6b", "G2", "own_margin", "own_auto"):
        nb, ls, _ = AU.classes(out[q], own, Tf, seq)
        h = pr[(pr.model == q) & (pr.unit == "segments")].iloc[0]
        sc.append(dict(model=q, loglik=AU.loglik(out[q], own, Tf), loglik_nb=nb, loglik_seq=ls, pro_loglik=h.loglik, pro_loglik_seq=h.loglik_seq))
    sc = pd.DataFrame(sc).set_index("model")
    sc = (sc - sc.loc["own7"]).assign(mean=lambda x: x.mean(1))
    sc.to_csv(TD / "own_scores.csv", float_format="%.4g")
    return units, rc, sc


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    units, rc, sc = main()
    print(units.drop(columns="completeness").round(4).to_string(index=False))
    print(units[["table", "limits", "completeness"]].to_string(index=False))
    for v in ("full margin", *TAB):
        print(v)
        print(rc[rc.variant == v].drop(columns="variant").round(2).to_string(index=False))
    print(sc.round(2).to_string())
