"""Trial, not used by the pipeline (Brief IF_09, Pablo 5 Dec: "the exact geodetic approach we used for the full margin
... on the lastly defined segments"). The moment-constrained model of the full margin (rule H, D-IF-01, D-IF-02,
D-IF-13) on the six master units with the limit at 25.5 deg S: the unit's own seismic fit on the margin's
completeness table (ownfits.py, fixed) is kept below the largest events; the cap is the larger of its corner and
Strasser's magnitude of the unit's surface; the rest of the plate budget (chi 0.8, mu 30 GPa, 6.6 cm/yr, the surface to
50 km) goes into a Gaussian on the cap, sigma 0.286, cut at - 2 sigma and + 0.5 sigma (interface.mfd.rule_h, as
trials/interface_audit/twounits.py builds it for a pooled unit). Budgets of stats-11 fits_geodetic.csv summed over the
segments of a unit; seg5's budget shared by footprint area across 25.5 deg S. No hazard.

Judged as the other models: expected against observed Mw >= 7, 7.5, 8 and 8.5 inside the completeness windows, per
unit and summed, and the five scores of the audit. For reference the same rule on the full margin (the tree's
moment-constrained branch) and on the seven segments (the tornado row seg_geo08).

Writes geo_units.csv, geo_record.csv, geo_scores.csv, geo_lists.npz. Usage: python trials/master_segments/geofits.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
import ownfits as O

from psha9.interface import build as B
from psha9.interface import mfd as F
from psha9.stats import geodetic as GD

MA, CP, AU, R, G = O.MA, O.CP, O.AU, O.R, O.G
SEGS, C, MS, A = O.SEGS, O.C, O.MS, O.A
CHI, UP, LO = 0.8, B.C["rule_h"]["upper"], B.C["rule_h"]["lower"]
X = GD.X
KK = 1e6 * CHI * X["mu"] * X["v"]
BUD = pd.read_csv(CP.ST / "fits_geodetic.csv").query("catalogue == 'full' and construction == 'H' and shape == 'taper' and chi == @CHI and bottom == 50")
BUD = BUD.set_index("unit").budget


def rule_h(f, bud):
    """Rule H on a fit of stats.run.fit and a budget (N m / yr): the fit dict of the list and its rates on the stats grid."""
    fill = X["mw_area"]["a"] + X["mw_area"]["b"] * np.log10(bud / KK)
    r = pd.Series(dict(b=f["b"], rate_mlo=f["rate"], m_lo=f["m_lo"], mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"],
                       cap=max(fill, f["corner"]), char=np.nan, budget=bud))
    h = F.rule_h(r, UP, LO)
    c, n = F.bins(h, 5.0)
    out = np.zeros(C.size)
    out[G.kbin(c)] = n
    return dict(h, m_area=fill), out


def master(d, U, T, te, sh):
    """The six units: own fit on the margin's table, its list by rule H; rates per 0.1 bin on the seven segments."""
    lay = MA.layout(d, U, T, "m255", sh)
    _, _, fits, Uv = O.fit_all(d, U, T, te, "margin", sh)
    out, rows, keep = {u: 0.0 for u in SEGS}, [], {}
    for k, mem in lay.items():
        a, bud = sum(A[q] * w for q, w in mem.items()), sum(BUD[q] * w for q, w in mem.items())
        f = fits[k][0]
        h, r = rule_h(f, bud)
        for q, w in mem.items():
            out[q] = out[q] + r * w * A[q] / a
        keep[k] = (f, h, r)
        s = G.rates(f)
        mo = lambda x: float((x * G.moment(C)).sum())
        rows.append(dict(unit=k, limits=MA.LIM[k], surface_km2=bud / KK, budget=bud, seis_moment=mo(s), seis_over_budget=mo(s) / bud, b=f["b"],
                         corner_fit=f["corner"], m_area=h["m_area"], cap=h["cap_m"], corner=h["corner"], list_end=h["top"], char=h.get("char", 0.0),
                         T_char=1 / h["char"] if h.get("char") else np.inf, char_moment_share=1 - GD.mdot({q: v for q, v in h.items() if q != "char"}, h["top"]) / bud,
                         **{f"N{M:g}_seis": float(s[C >= M - 1e-6].sum()) for M in (7.0, 7.5, 8.0, 8.5)}, **{f"N{M:g}": float(r[C >= M - 1e-6].sum()) for M in (5.0, 7.0, 7.5, 8.0, 8.5)}))
    return out, pd.DataFrame(rows), keep, Uv


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    sh = MA.strip()
    O.series(d, U, T, te, sh)
    base = AU.models
    ref = {}

    def models(d_, U_, T_, te_, floor=R.F["floor"]):
        out, own, units, fm = base(d_, U_, T_, te_, floor)
        out["master_geo"] = master(d_, U_, T_, te_, sh)[0]
        out["master_own"] = O.fit_all(d_, U_, T_, te_, "margin", sh)[0]
        hm, rm = rule_h(fm, BUD["interface"])
        out["margin_geo"] = {u: rm * A[u] / A["interface"] for u in SEGS}
        out["seg7_geo"] = {u: rule_h(own[u], BUD[u])[1] for u in SEGS}
        ref[te_] = (fm, hm, rm)
        return out, own, units, fm

    AU.models = models
    out, own, _, fm = models(d, U, T, te)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    seq = AU.sequences(d, fm, own)
    pr = AU.prospective(d, U, T, te)
    _, units, keep, Uv = master(d, U, T, te, sh)
    rows = MA.record(d, Uv, T, te, keep, "master_geo")
    # the same rule on the full margin and on the seven segments
    _, hm, rm = ref[te]
    rows += [q for q in MA.record(d, U, T, te, {"interface": (fm, hm, rm)}, "margin_geo") if q["unit"] != "summed"]
    rows += MA.record(d, U, T, te, {u: (own[u], None, rule_h(own[u], BUD[u])[1]) for u in SEGS}, "seg7_geo")
    rc = pd.DataFrame(rows)
    units.to_csv(TD / "geo_units.csv", index=False, float_format="%.5g")
    rc.to_csv(TD / "geo_record.csv", index=False, float_format="%.5g")
    np.savez_compressed(TD / "geo_lists.npz", C=C, interface=rm, margin=np.array([hm["cap_m"], hm["char"]]), **{k: r for k, (_, _, r) in keep.items()})
    sc = []
    for q in ("own7", "seg7_geo", "master_own", "master_geo", "margin", "margin_geo"):
        nb, ls, _ = AU.classes(out[q], own, Tf, seq)
        h = pr[(pr.model == q) & (pr.unit == "segments")].iloc[0]
        sc.append(dict(model=q, loglik=AU.loglik(out[q], own, Tf), loglik_nb=nb, loglik_seq=ls, pro_loglik=h.loglik, pro_loglik_seq=h.loglik_seq))
    sc = pd.DataFrame(sc).set_index("model")
    sc = (sc - sc.loc["own7"]).assign(mean=lambda x: x.mean(axis=1))
    sc.to_csv(TD / "geo_scores.csv", float_format="%.4g")
    return units, rc, sc, hm


if __name__ == "__main__":
    pd.set_option("display.width", 280, "display.max_columns", 60)
    units, rc, sc, hm = main()
    print(units.round(4).T.to_string())
    print("margin list:", {k: (round(float(v), 4) if isinstance(v, (int, float, np.floating)) else v) for k, v in hm.items()})
    for v in ("margin_geo", "master_geo", "seg7_geo"):
        print(v)
        print(rc[rc.variant == v].drop(columns="variant").round(2).to_string(index=False))
    print(sc.round(2).to_string())
