"""Trial, not used by the pipeline (Brief IF_07, Pablo 5 Dec). Master segments as rupture limits, one statistics: the
interface is divided only at the limits that the published classification holds as persistent barriers (Philibosian and
Meltzner 2020, as taken up for Chile by Molina et al. 2021) and that the frozen footprints have: 19.1, 23.3, 26, 29.9 and
37 deg S. There is no limit at 32 deg S (seg2 and seg3 are one unit). Every unit takes the full margin's fit shared by
fault area (the margin's b, N(>= 5.0) by area). Its Mmax is the larger of its largest observed event + 0.2 (D-STA-10) and
the magnitude whose median rupture area fills its surface (Strasser, as the if-06 area check and the row area_fill of
trials/interface_audit); the corner follows from that Mmax as in stats. Variant m255: the limit at 26 deg S moved to the
Taltal barrier, 25.5 deg S, cut along the parallel.

Judged as agreed before the run: expected against observed Mw >= 7, 7.5, 8 and 8.5 inside the completeness windows, per
unit and summed (events with the cluster band of stats; whole sequences with a Poisson band), and the five scores of the
audit on the seven-segment partition.

Writes master_units.csv, master_record.csv, master_scores.csv and sources/<variant>_<msr>.xml (surfaces from the edges of
the if-06 segment file). Usage: python trials/master_segments/master.py
"""
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from openquake.hazardlib.scalerel.strasser2010 import StrasserInterface
from scipy.optimize import brentq

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_audit"))
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import audit as AU
import complete as CP
import twounits as TW

from psha9.interface import mfd as F
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

SEGS, C, A = AU.SEGS, AU.C, AU.A
MS = (7.0, 7.5, 8.0, 8.5)
VAR = ("m26", "m255")
LAT = -25.5
LIM = {"seg1": "45.55–37", "m23": "37–29.9", "seg4": "29.9–26", "seg5": "26–23.3", "seg6": "23.3–19.1", "seg7": "19.1–15.5", "s255": "29.9–25.5",
       "n255": "25.5–23.3"}
AC = pd.read_csv(CP.ROOT / "runs/interface/if-06/tables/area_check.csv").query("id == 'seg_full_own_taper_ml_seis' and msr == 'strasser'")
AC = AC.set_index("source").area_km2
MSR = StrasserInterface()


def fill(a):
    """Magnitude whose median rupture area equals the surface a (km2), to 0.1, as the if-06 area check."""
    return round(brentq(lambda x: np.log10(MSR.get_median_area(x, 90.0)) - np.log10(a), 5.0, 11.0), 1)


def strip():
    """Share of seg5's footprint south of LAT."""
    fp = gpd.read_file(CP.ROOT / "data/raw/shapes/interface_footprints.geojson")
    g = fp[(fp.bottom == 50) & (fp.segment == "seg5")].geometry.iloc[0]
    ar = lambda q: shapely.area(q) * np.cos(np.radians(q.centroid.y)) if not q.is_empty else 0.0
    return ar(g.intersection(shapely.box(-85, -30, -60, LAT))) / ar(g)


def layout(d, U, T, variant, sh):
    """Units of a variant as {unit: {segment: share of the segment inside the unit}}; makes the pooled units."""
    if "m23" not in U:
        AU.pooled(d, U, T, [2, 3])
    lay = {"seg1": {"seg1": 1.0}, "m23": {"seg2": 1.0, "seg3": 1.0}, "seg4": {"seg4": 1.0}, "seg5": {"seg5": 1.0}, "seg6": {"seg6": 1.0},
           "seg7": {"seg7": 1.0}}
    if variant == "m26":
        return lay
    south = (d.lat <= LAT).to_numpy()
    d["W_n255"], d["W_s255"] = d.W_seg5 * ~south, d.W_seg4 + d.W_seg5 * south
    t4, t5 = (TB.cut(T[U[u]["series"]], R.F["floor"]) for u in ("seg4", "seg5"))
    year = lambda t, m: min((y for mf, y in t if mf <= m + 1e-6), default=np.inf)
    ms = sorted({mf for t in (t4, t5) for mf, _ in t})
    T["n255"] = t5
    T["s255"] = [(m, max(year(t, m) for t in (t4, t5))) for m in ms if np.isfinite(max(year(t, m) for t in (t4, t5)))]
    for k in ("n255", "s255"):
        U[k] = dict(cls="interface", family="interface", series=k, name=k)
    return {"seg1": lay["seg1"], "m23": lay["m23"], "s255": {"seg4": 1.0, "seg5": sh}, "n255": {"seg5": 1 - sh}, "seg6": lay["seg6"], "seg7": lay["seg7"]}


def master(d, U, T, te, fm, variant, sh):
    """Rates per 0.1 bin of the seven segments under a variant, the table of its units and their fits."""
    fit = lambda u, **kw: R.fit(d, u, dict(U[u], b_from="interface"), te, T, "taper", done={"interface": fm}, nboot=0, **kw)
    out, rows, fits = {u: 0.0 for u in SEGS}, [], {}
    for k, mem in layout(d, U, T, variant, sh).items():
        a, ac = sum(A[s] * w for s, w in mem.items()), sum(AC[s] * w for s, w in mem.items())
        f0 = fit(k)
        f = fit(k, tops={k: round(max(f0["mmax"] + G.DM / 2, fill(ac) + G.DM), 1)})
        g = dict(f, rate=f["rate"] * a / A["interface"] * G.n_ge(fm, 5.0) / G.n_ge(f, 5.0))
        r = G.rates(g)
        for s, w in mem.items():
            out[s] = out[s] + r * w * A[s] / a
        fits[k] = (f, g, r)
        rows.append(dict(variant=variant, unit=k, limits=LIM[k], area_km2=ac, events=f["nev"], mmax_obs=round(f0["mmax"] - G.DM / 2, 1), m_fill=fill(ac),
                         mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], b=g["b"], N5=float(G.n_ge(g, 5.0)), N7=float(G.n_ge(g, 7.0)),
                         N8=float(G.n_ge(g, 8.0)), N85=float(G.n_ge(g, 8.5))))
    return out, pd.DataFrame(rows), fits


def record(d, U, T, te, fits, variant):
    """Expected against observed per unit and summed: events (cluster band) and whole sequences (Poisson band)."""
    rows, tot = [], {M: np.zeros(5) for M in MS}
    row = lambda k, M, e, o, ph, es, osq: dict(
        variant=variant, unit=k, M=M, exp=e, obs=o, lo=G.band(e, ph)[0], hi=G.band(e, ph)[1], phi=ph,
        ok=bool(G.band(e, ph)[0] - 0.5 <= o <= G.band(e, ph)[1] + 0.5), exp_seq=es, obs_seq=osq, lo_seq=G.band(es)[0], hi_seq=G.band(es)[1],
        ok_seq=bool(G.band(es)[0] - 0.5 <= osq <= G.band(es)[1] + 0.5))
    for k, (f, g, r) in fits.items():
        Tw = G.table_years(R.table_of(U[k], T), te, R.F["floor"])[1]
        q = (f["w"] > 0) & (d.mw.to_numpy() >= 7.0 - 1e-6)
        e7 = d[q].assign(w=f["w"][q])
        top = e7.loc[e7.groupby("cl").mw.idxmax()]
        ec = [float((r * Tw)[(C >= a - 1e-6) & (C < b - 1e-6)].sum()) for a, b in AU.CLS]
        for M in MS:
            s = C >= M - 1e-6
            e, o, ph = float((r * Tw)[s].sum()), float(f["cnt"][s].sum()), G.dispersion(f, M)
            es = e * AU.RHO[2] if M > 8 else sum(x * rho for x, rho, (a, _) in zip(ec, AU.RHO, AU.CLS) if a >= M - 1e-6)
            osq = float(top.w[top.mw >= M - 1e-6].sum())
            rows.append(row(k, M, e, o, ph, es, osq))
            tot[M] += [e, o, ph * e, es, osq]
    return rows + [row("summed", M, v[0], v[1], v[2] / v[0], v[3], v[4]) for M, v in tot.items()]


def split(s, lat, ids):
    """Two complexFaultSources from one, cut along the parallel lat: south, then north."""
    parts = ([], [])
    for e in re.findall(r"<gml:posList>(.*?)</gml:posList>", s, flags=re.S):
        v = np.array(e.split(), float).reshape(-1, 3)
        i = np.flatnonzero((v[:-1, 1] - lat) * (v[1:, 1] - lat) < 0)
        assert len(i) == 1, (len(i), v[:, 1])
        i = i[0]
        c = v[i] + (lat - v[i, 1]) / (v[i + 1, 1] - v[i, 1]) * (v[i + 1] - v[i])
        a, b = np.vstack([v[:i + 1], c]), np.vstack([c, v[i + 1:]])
        a, b = (a, b) if a[0, 1] < b[-1, 1] else (b, a)
        for p, q in zip(parts, (a, b)):
            p.append(" ".join(f"{x:.5f} {y:.5f} {z:.4f}" for x, y, z in q))
    out = []
    for p, name in zip(parts, ids):
        it = iter(p)
        q = re.sub(r"<gml:posList>.*?</gml:posList>", lambda m: f"<gml:posList>{next(it)}</gml:posList>", s, flags=re.S)
        out.append(re.sub(r'id="[^"]*" name="[^"]*"', f'id="{name}" name="{name}"', q, count=1))
    return out


def sources(variant, fits):
    (TD / "sources").mkdir(exist_ok=True)
    for msr in TW.MSR:
        ft = (TW.IF6 / f"if_seg_full_own_taper_ml_seis_{msr}.xml").read_text()
        head = ft[:ft.index("<complexFaultSource")]
        cut = split(TW.joined(ft, ["seg4", "seg5"], msr, "x"), LAT, [f"{variant}_s255_{msr}", f"{variant}_n255_{msr}"])
        geo = {"m23": lambda: TW.joined(ft, ["seg2", "seg3"], msr, f"{variant}_m23"), "s255": lambda: cut[0], "n255": lambda: cut[1]}
        src = []
        for k, (f, g, r) in fits.items():
            c, n = F.bins({q: g[q] for q in TW.KEYS}, 5.0)
            s = geo[k]() if k in geo else TW.source(ft, k).replace(f'id="{k}_', f'id="{variant}_{k}_', 1)
            src.append(TW.with_mfd(s, np.round(c, 2), np.asarray(n)))
        src.append(TW.source(ft, "antarctic").replace('id="antarctic_', f'id="{variant}_antarctic_', 1))
        (TD / "sources" / f"{variant}_{msr}.xml").write_text(head + "</complexFaultSource>\n        ".join(src)
                                                               + "</complexFaultSource>\n    </sourceModel>\n</nrml>\n")


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    sh, base, keep = strip(), AU.models, {}

    def models(d_, U_, T_, te_, floor=R.F["floor"]):
        out, own, units, fm = base(d_, U_, T_, te_, floor)
        for v in VAR:
            out[v], tb, fits = master(d_, U_, T_, te_, fm, v, sh)
            keep[(v, te_)] = (tb, fits)
        return out, own, units, fm

    AU.models = models
    out, own, _, fm = models(d, U, T, te)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    seq = AU.sequences(d, fm, own)
    pr = AU.prospective(d, U, T, te)
    units = pd.concat([keep[(v, te)][0] for v in VAR])
    units.to_csv(TD / "master_units.csv", index=False, float_format="%.5g")
    rows = []
    for v in VAR:
        rows += record(d, U, T, te, keep[(v, te)][1], v)
        sources(v, keep[(v, te)][1])
    for M in MS:
        e, o, ok = G.check(fm, M)
        lo, hi = G.band(e, G.dispersion(fm, M))
        rows.append(dict(variant="margin", unit="interface", M=M, exp=e, obs=o, lo=lo, hi=hi, phi=G.dispersion(fm, M), ok=ok))
    rc = pd.DataFrame(rows)
    rc.to_csv(TD / "master_record.csv", index=False, float_format="%.5g")
    sc = []
    for q in ("own7", "margin", "area", "area_fill", "G6b", "G2", *VAR):
        nb, ls, _ = AU.classes(out[q], own, Tf, seq)
        h = pr[(pr.model == q) & (pr.unit == "segments")].iloc[0]
        sc.append(dict(model=q, loglik=AU.loglik(out[q], own, Tf), loglik_nb=nb, loglik_seq=ls, pro_loglik=h.loglik, pro_loglik_seq=h.loglik_seq))
    sc = pd.DataFrame(sc).set_index("model")
    sc = (sc - sc.loc["own7"]).assign(mean=lambda x: x.mean(1))
    sc.to_csv(TD / "master_scores.csv", float_format="%.4g")
    return sh, units, rc, sc


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    sh, units, rc, sc = main()
    print("share of seg5 south of 25.5 S:", round(sh, 3))
    print(units.round(4).to_string(index=False))
    for v in ("margin", *VAR):
        x = rc[rc.variant == v]
        print(v)
        print(x.drop(columns="variant").round(2).to_string(index=False))
    print(sc.round(2).to_string())
