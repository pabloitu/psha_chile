"""Trial, not used by the pipeline (Pablo 5 Dec: "Nothing else we can try to have a segmented geodetic?"). What a
moment budget released inside each of the six master units can and cannot give (geofits.py, the fixed own fits):
- floor: the fewest great events a unit can have at chi 0.8, with all the moment its own fit leaves put into the
  largest magnitude of its list;
- the other constructions of stats.geodetic.construct on the same budgets (A the rate scaled, B the corner raised,
  C the b lowered);
- the coupling chi at which rule H passes: the summed check at Mw >= 8, and per unit the chi that makes the expected
  count of Mw >= 8 equal the observed one.

With `variants`: the record per unit and the scores of rule H at chi 0.7 and of the remainder in the largest magnitude.

Writes geo_limits.csv, geo_chi.csv, geo_chi_scan.csv; geo_variants_record.csv, geo_variants_scores.csv, geo_variants_units.csv.
Usage: python trials/master_segments/geo_limits.py [variants]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
import geofits as GF

O, MA, CP, AU, R, G, F, GD = GF.O, GF.MA, GF.CP, GF.AU, GF.R, GF.G, GF.F, GF.GD
C, X = GF.C, GF.X
MS = (7.5, 8.0, 8.5)


def lst(f, bud, chi=GF.CHI):
    """Rule H list on the stats grid for the budget of chi 0.8 scaled to chi (the surface magnitude unchanged)."""
    fill = X["mw_area"]["a"] + X["mw_area"]["b"] * np.log10(bud / GF.KK)
    r = pd.Series(dict(b=f["b"], rate_mlo=f["rate"], m_lo=f["m_lo"], mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], cap=max(fill, f["corner"]),
                       char=np.nan, budget=bud * chi / GF.CHI))
    try:
        c, n = F.bins(F.rule_h(r, GF.UP, GF.LO), 5.0)
    except ValueError:
        return None
    out = np.zeros(C.size)
    out[G.kbin(c)] = n
    return out


def match(eq, grid=np.round(np.arange(0.10, 1.2001, 0.005), 3)):
    """The chi where eq changes sign, on a grid of 0.005; nan if it does not."""
    v = [eq(x) for x in grid]
    for x0, x1, a, b in zip(grid, grid[1:], v, v[1:]):
        if a is not None and b is not None and a <= 0 < b:
            return float(x0 + (x1 - x0) * (-a) / (b - a))
    return np.nan


def grid(c, n):
    out = np.zeros(C.size)
    k = G.kbin(c)
    np.add.at(out, np.minimum(k, C.size - 1), n)
    return out


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    sh = MA.strip()
    O.series(d, U, T, te, sh)
    lay = MA.layout(d, U, T, "m255", sh)
    _, _, fits, Uv = O.fit_all(d, U, T, te, "margin", sh)
    rows, exp, obs, phi, chi = [], {}, {}, {}, []
    for k, mem in lay.items():
        f = fits[k][0]
        bud = sum(GF.BUD[q] * w for q, w in mem.items())
        Tw = G.table_years(R.table_of(Uv[k], T), te, R.F["floor"])[1]
        e = lambda r, M: float((r * Tw)[C >= M - 1e-6].sum())
        o = {M: float(f["cnt"][C >= M - 1e-6].sum()) for M in MS}
        rh = lst(f, bud)
        # floor: the own fit as it is, the rest of the budget in the last bin of the list
        top = round(max(np.flatnonzero(rh > 0)) * G.DM + G.M0, 1)
        own = G.rates(f)
        left = bud - float((own * G.moment(C)).sum())
        fl = own.copy()
        fl[G.kbin(top)] += left / G.moment(top)
        alt = {"H": rh, "floor": fl}
        g = {q: f[q] for q in ("shape", "b", "rate", "m_lo", "mmax", "corner")}
        for kind in "ABC":
            q = GD.construct(g, bud, kind)
            alt[kind] = grid(*GD.mlist(q, GD.top_of(q, kind))) if q is not None else None
        for name, r in alt.items():
            rows.append(dict(unit=k, limits=MA.LIM[k], construction=name, top=top, **({f"exp{M:g}": e(r, M) for M in MS} if r is not None else {}),
                             **{f"obs{M:g}": o[M] for M in MS}, T_top=1 / (left / G.moment(top)) if name == "floor" else np.nan))
        exp[k], obs[k] = (lambda x, f=f, bud=bud, e=e: {M: e(lst(f, bud, x), M) if lst(f, bud, x) is not None else np.nan for M in MS}), o
        eq = lambda x, f=f, bud=bud, e=e, o=o: None if lst(f, bud, x) is None else e(lst(f, bud, x), 8.0) - o[8.0]
        own8 = e(own, 8.0)
        chi.append(dict(unit=k, limits=MA.LIM[k], chi_own=float((own * G.moment(C)).sum()) / bud * GF.CHI, exp8_own=own8, obs8=o[8.0],
                        chi_match8=match(eq)))
    x = pd.DataFrame(rows)
    s = x.groupby("construction")[[f"exp{M:g}" for M in MS] + [f"obs{M:g}" for M in MS]].sum(min_count=6).reset_index().assign(unit="summed", limits="six units")
    x = pd.concat([x, s])
    x.to_csv(TD / "geo_limits.csv", index=False, float_format="%.4g")
    ch = pd.DataFrame(chi)
    scan = []
    for c in np.round(np.arange(0.30, 0.91, 0.05), 2):
        t = {M: sum(exp[k](c)[M] for k in lay) for M in MS}
        ob = {M: sum(obs[k][M] for k in lay) for M in MS}
        lo, hi = G.band(t[8.0]) if np.isfinite(t[8.0]) else (np.nan, np.nan)
        scan.append(dict(chi=c, **{f"exp{M:g}": t[M] for M in MS}, **{f"obs{M:g}": ob[M] for M in MS}, lo8=lo, hi8=hi, ok8=bool(lo - 0.5 <= ob[8.0] <= hi + 0.5)))
    sc = pd.DataFrame(scan)
    ch.to_csv(TD / "geo_chi.csv", index=False, float_format="%.4g")
    sc.to_csv(TD / "geo_chi_scan.csv", index=False, float_format="%.4g")
    return x, ch, sc


def variants():
    """Record and scores of two variants on the six units: rule H at chi 0.7, and at chi 0.8 the whole remainder in the
    unit's largest magnitude (`top`: the fewest great events a budget released inside the unit can give)."""
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    sh = MA.strip()
    O.series(d, U, T, te, sh)
    base, SEGS, A = AU.models, GF.SEGS, GF.A

    def units(d_, U_, T_, te_):
        lay = MA.layout(d_, U_, T_, "m255", sh)
        _, _, fits, Uv = O.fit_all(d_, U_, T_, te_, "margin", sh)
        out = {q: {u: 0.0 for u in SEGS} for q in ("geo_top", "geo_chi07", "geo_h")}
        keep, info = {q: {} for q in out}, []
        for k, mem in lay.items():
            f = fits[k][0]
            a, bud = sum(A[q] * w for q, w in mem.items()), sum(GF.BUD[q] * w for q, w in mem.items())
            rh, own = lst(f, bud), G.rates(f)
            top = round(max(np.flatnonzero(rh > 0)) * G.DM + G.M0, 1)
            rt = own.copy()
            n = (bud - float((own * G.moment(C)).sum())) / G.moment(top)
            rt[G.kbin(top)] += n
            info.append(dict(unit=k, limits=MA.LIM[k], top=top, T_top=1 / n))
            for name, r in (("geo_top", rt), ("geo_chi07", lst(f, bud, 0.7)), ("geo_h", rh)):
                for q, w in mem.items():
                    out[name][q] = out[name][q] + r * w * A[q] / a
                keep[name][k] = (f, None, r)
        return out, keep, Uv, pd.DataFrame(info)

    def models(d_, U_, T_, te_, floor=R.F["floor"]):
        out, own, un, fm = base(d_, U_, T_, te_, floor)
        out.update(units(d_, U_, T_, te_)[0])
        return out, own, un, fm

    AU.models = models
    out, own, _, fm = models(d, U, T, te)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    seq = AU.sequences(d, fm, own)
    pr = AU.prospective(d, U, T, te)
    _, keep, Uv, info = units(d, U, T, te)
    rc = pd.DataFrame([q for name in ("geo_top", "geo_chi07") for q in MA.record(d, Uv, T, te, keep[name], name)])
    sc = []
    for q in ("own7", "geo_h", "geo_chi07", "geo_top", "margin"):
        nb, ls, _ = AU.classes(out[q], own, Tf, seq)
        h = pr[(pr.model == q) & (pr.unit == "segments")].iloc[0]
        sc.append(dict(model=q, loglik=AU.loglik(out[q], own, Tf), loglik_nb=nb, loglik_seq=ls, pro_loglik=h.loglik, pro_loglik_seq=h.loglik_seq))
    sc = pd.DataFrame(sc).set_index("model")
    sc = (sc - sc.loc["own7"]).assign(mean=lambda x: x.mean(axis=1))
    rc.to_csv(TD / "geo_variants_record.csv", index=False, float_format="%.5g")
    sc.to_csv(TD / "geo_variants_scores.csv", float_format="%.4g")
    info.to_csv(TD / "geo_variants_units.csv", index=False, float_format="%.5g")
    return rc, sc, info


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    if len(sys.argv) > 1 and sys.argv[1] == "variants":
        rc, sc, info = variants()
        print(info.round(1).to_string(index=False))
        for v in ("geo_top", "geo_chi07"):
            print(v)
            print(rc[rc.variant == v].drop(columns=["variant", "phi"]).round(2).to_string(index=False))
        print(sc.round(2).to_string())
    else:
        x, ch, sc = main()
        print(x.round(2).to_string(index=False))
        print(ch.round(2).to_string(index=False))
        print(sc.round(2).to_string(index=False))
