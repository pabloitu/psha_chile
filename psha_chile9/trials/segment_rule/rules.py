"""Trial, not used by the pipeline (Brief IF_05): one rule for the rates of the seven interface segments, judged on
the large events. Every rule from the floor Mw 5.0 (D-IF-12), with each segment's own Mmax and corner, on cat-23 and
the stats-11 completeness tables (stats.run.fit, tapered ML):
- own: each segment's own fit (the tree now);
- area: the full margin's fit shared out by fault area, b of the margin (the tornado row seg_area);
- switch: the own fit below Mw 7.0 and the area-shared rates from Mw 7.0 up, the incremental rates switching at the
  7.0 bin: the USGS 2023 Alaska form, gridded seismicity for M5-7 and the fault model for M7+ (petersen_2024 p. 30);
- gem_max: the larger of the own and the area-shared rate in every bin, GEM's join of its GR and characteristic parts
  (pagani_etal_2021 p. 230); scored only;
- seismicity: the full margin's fit shared out by each segment's share of the declustered (nearest-neighbour) Mw >= 5.1
  since 1964, the smoothed-seismicity rule of GEM's GR part and the USGS grids (pagani_etal_2021 p. 230;
  petersen_2024 p. 30) and of our in-slab and crustal spatial pattern (D-LT-08).
The record check is stats' (expected against observed Mw >= 7, 7.5 and 8 inside each segment's table, 5-95 % band with
the cluster dispersion); the likelihood is Poisson on the 0.1 bins from Mw 7.0 inside the tables. The prospective
check fits every rule on the catalogue before 1990 (steps dated 1990 or later left out of the tables) and scores the
Mw >= 7 events of 1990 to the end of the catalogue.

Writes trials/segment_rule/rules.csv, record.csv, prospective.csv, scores.csv, mfds.csv and sources/<rule>_<msr>.xml.

Usage: python trials/segment_rule/rules.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln
from scipy.stats import poisson

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

from psha9.interface import mfd as MF
from psha9.stats import gr as G
from psha9.stats import run as R

SEGS = [f"seg{i}" for i in range(1, 8)]
RULES = ["own", "area", "switch", "gem_max", "seismicity"]
MS = (7.0, 7.5, 8.0)
MX, T0 = 7.0, 1990.0
C = np.round(G.centres(), 2)
IF6 = CP.ROOT / "runs" / "interface" / "if-06" / "nrml"
MSR = ("strasser", "allenhayes")
KEYS = ("shape", "b", "rate", "m_lo", "mmax", "corner")


def build(d, U, T, te, main):
    """Per segment the own fit and, per rule, the rates per 0.1 bin of the stats grid and the source list from Mw 5.0."""
    A = pd.read_csv(CP.ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    k5 = ((d.mw >= 5.1 - 1e-6) & (d.t >= 1964) & main).to_numpy()
    w0 = d.W_interface.to_numpy()[k5].sum()
    out = {}
    for u in SEGS:
        f = R.fit(d, u, dict(U[u]), te, T, "taper", done={}, nboot=0)
        fs = R.fit(d, u, dict(U[u], b_from="interface"), te, T, "taper", done={"interface": fm}, nboot=0)
        k = G.n_ge(fm, 5.0) / G.n_ge(fs, 5.0)
        sh = dict(area=A[u] / A["interface"], seismicity=d["W_" + u].to_numpy()[k5].sum() / w0)
        fx = {"own": f, "area": dict(fs, rate=fs["rate"] * sh["area"] * k), "seismicity": dict(fs, rate=fs["rate"] * sh["seismicity"] * k)}
        r = {q: G.rates(x) for q, x in fx.items()}
        b = {q: MF.bins({z: x[z] for z in KEYS}, 5.0) for q, x in fx.items()}
        assert np.allclose(b["own"][0], b["area"][0])
        c = np.round(b["own"][0], 2)
        r["switch"] = np.where(C < MX - 1e-6, r["own"], r["area"])
        r["gem_max"] = np.maximum(r["own"], r["area"])
        n = {q: np.asarray(v[1]) for q, v in b.items()}
        n["switch"] = np.where(c < MX - 1e-6, n["own"], n["area"])
        n["gem_max"] = np.maximum(n["own"], n["area"])
        out[u] = dict(f=f, fx=fx, r=r, c=c, n=n, share=sh)
    return fm, out


def record(fs):
    """Expected and observed Mw >= M inside each segment's table per rule, the band, and the summed segments."""
    rows = []
    for q in RULES:
        for M in MS:
            s = C >= M - 1e-6
            es, os_, vs = 0.0, 0.0, 0.0
            for u in SEGS:
                f, r = fs[u]["f"], fs[u]["r"][q]
                e, o, ph = float((r * f["T"])[s].sum()), float(f["cnt"][s].sum()), G.dispersion(f, M)
                lo, hi = G.band(e, ph)
                rows.append(dict(rule=q, unit=u, M=M, exp=e, obs=o, lo=lo, hi=hi, ok=bool(lo - 0.5 <= o <= hi + 0.5), phi=ph))
                es, os_, vs = es + e, os_ + o, vs + ph * e
            lo, hi = G.band(es, vs / es)
            rows.append(dict(rule=q, unit="segments", M=M, exp=es, obs=os_, lo=lo, hi=hi, ok=bool(lo - 0.5 <= os_ <= hi + 0.5), phi=vs / es))
    x = pd.DataFrame(rows)
    x["ln_e_o"] = np.log(x.exp / x.obs.where(x.obs > 0))
    x["p_fewer"] = poisson.cdf(x.obs.round(), x.exp)
    x["p_more"] = poisson.sf(x.obs.round() - 1, x.exp)
    return x


def loglik(fs, q, M=MX):
    """Poisson log-likelihood of the weighted counts in the 0.1 bins from M up inside the tables, summed over segments."""
    s = C >= M - 1e-6
    out = 0.0
    for u in SEGS:
        f = fs[u]["f"]
        lam, n = (fs[u]["r"][q] * f["T"])[s], f["cnt"][s]
        ok = f["T"][s] > 0
        out += float((n[ok] * np.log(np.maximum(lam[ok], 1e-300)) - lam[ok] - gammaln(n[ok] + 1)).sum())
    return out


def prospective(d, U, T, te, main):
    """Every rule fitted before 1990, scored on the Mw >= 7 events from 1990 on (complete since 1905)."""
    dp = d[d.t < T0].copy()
    Tp = {k: [(m, y) for m, y in v if y < T0] for k, v in T.items()}
    _, fs = build(dp, U, Tp, T0, main[d.t < T0])
    rows = []
    for q in RULES:
        for M in MS:
            s = C >= M - 1e-6
            es, os_, ll = 0.0, 0.0, 0.0
            for u in SEGS:
                e = float(fs[u]["r"][q][s].sum() * (te - T0))
                w = d["W_" + u].to_numpy()
                o = float(w[(d.t >= T0).to_numpy() & (d.mw >= M - 1e-6).to_numpy()].sum())
                rows.append(dict(rule=q, unit=u, M=M, exp=e, obs=o))
                es, os_ = es + e, os_ + o
            rows.append(dict(rule=q, unit="segments", M=M, exp=es, obs=os_))
    x = pd.DataFrame(rows)
    x["ln_e_o"] = np.log(x.exp / x.obs.where(x.obs > 0))
    x["p_fewer"] = poisson.cdf(x.obs.round(), x.exp)
    x["p_more"] = poisson.sf(x.obs.round() - 1, x.exp)
    # Poisson log-likelihood of the counts per segment in [7, 7.5), [7.5, 8), [8, inf)
    for q in RULES:
        ll = 0.0
        for u in SEGS:
            v = x[(x.rule == q) & (x.unit == u)].set_index("M")
            e = np.array([v.exp[7.0] - v.exp[7.5], v.exp[7.5] - v.exp[8.0], v.exp[8.0]])
            o = np.array([v.obs[7.0] - v.obs[7.5], v.obs[7.5] - v.obs[8.0], v.obs[8.0]])
            ll += float((o * np.log(e) - e - gammaln(o + 1)).sum())
        x.loc[x.rule == q, "loglik"] = ll
    return x, fs


def segfile(name, fs, q, msr):
    """The if-06 segment file of the tree's reference segment path with the MFDs of rule q, ids prefixed."""
    t = (IF6 / f"if_seg_full_own_taper_ml_seis_{msr}.xml").read_text()
    for u in SEGS:
        a = t.index(f'id="{u}_seg_full_own_taper_ml_seis_{msr}"')
        e = t.index("</complexFaultSource>", a)
        c, n = fs[u]["c"], fs[u]["n"][q]
        k = n > 0
        mfd = (f'<incrementalMFD minMag="{c[k][0]:.2f}" binWidth="0.10">\n                <occurRates>'
               + " ".join(f"{x:.8e}" for x in n[k]) + "</occurRates>\n            </incrementalMFD>")
        t = t[:a] + re.sub(r"<incrementalMFD.*?</incrementalMFD>", mfd, t[a:e], flags=re.S) + t[e:]
    return re.sub(r'(<complexFaultSource\s+id=")', rf"\1{name}_", t)


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    mn = d.event_id.map(dict(zip(nn.event_id, nn.mainshock))).fillna(True).astype(bool)
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    fm, fs = build(d, U, T, te, mn)
    # the own lists must be the if-06 lists of the tree's segment path
    t = (IF6 / "if_seg_full_own_taper_ml_seis_strasser.xml").read_text()
    for u in SEGS:
        a = t.index(f'id="{u}_seg_full_own_taper_ml_seis_strasser"')
        r0 = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", t[a:])[1].split(), float)
        assert np.allclose(r0, fs[u]["n"]["own"][fs[u]["n"]["own"] > 0], rtol=1e-4), u
    rows, mf = [], []
    for u in SEGS:
        for q in RULES:
            r, n, c = fs[u]["r"][q], fs[u]["n"][q], fs[u]["c"]
            x = fs[u]["fx"].get(q, fs[u]["f"])
            rows.append(dict(unit=u, rule=q, area_share=fs[u]["share"]["area"], mw5_share_nn=fs[u]["share"]["seismicity"],
                             b=x["b"] if q in fs[u]["fx"] else np.nan, mmax=round(fs[u]["f"]["mmax"] - G.DM / 2, 1),
                             corner=fs[u]["f"]["corner"], **{f"N{m:g}": float(n[c > m - 0.051].sum()) for m in (5, 6, 7, 7.5, 8, 8.5)}))
            mf += [dict(unit=u, rule=q, mw=cc, rate=nn_) for cc, nn_ in zip(c, n)]
    x = pd.DataFrame(rows)
    x.to_csv(TD / "rules.csv", index=False, float_format="%.5g")
    pd.DataFrame(mf).to_csv(TD / "mfds.csv", index=False, float_format="%.6g")
    rc = record(fs)
    rc.to_csv(TD / "record.csv", index=False, float_format="%.5g")
    pr, _ = prospective(d, U, T, te, mn)
    pr.to_csv(TD / "prospective.csv", index=False, float_format="%.5g")
    sc = []
    for q in RULES:
        y = rc[(rc.rule == q) & (rc.unit != "segments")]
        z = pr[(pr.rule == q) & (pr.unit != "segments")]
        s = dict(rule=q, loglik=loglik(fs, q), pro_loglik=float(pr.loc[pr.rule == q, "loglik"].iloc[0]),
                 in_band=f"{int(y.ok.sum())}/{len(y)}")
        for M in MS:
            v = y[y.M == M]
            s[f"mlnr{M:g}"] = float(v.ln_e_o.abs().mean())
            g = rc[(rc.rule == q) & (rc.unit == "segments") & (rc.M == M)].iloc[0]
            s[f"sum{M:g}"] = f"{g.exp:.1f}/{g.obs:.1f}"
            h = pr[(pr.rule == q) & (pr.unit == "segments") & (pr.M == M)].iloc[0]
            s[f"pro{M:g}"] = f"{h.exp:.1f}/{h.obs:.1f}"
            s[f"pro_mlnr{M:g}"] = float(z[z.M == M].ln_e_o.abs().mean())
        s["mlnr"] = float(y.ln_e_o.abs().mean())
        sc.append(s)
    sc = pd.DataFrame(sc)
    sc["dloglik"] = sc.loglik - sc.loglik[sc.rule == "own"].iloc[0]
    sc["pro_dloglik"] = sc.pro_loglik - sc.pro_loglik[sc.rule == "own"].iloc[0]
    sc.to_csv(TD / "scores.csv", index=False, float_format="%.4g")
    (TD / "sources").mkdir(exist_ok=True)
    for q in ("switch", "gem_max", "seismicity"):
        for msr in MSR:
            (TD / "sources" / f"{q}_{msr}.xml").write_text(segfile(q, fs, q, msr))
    return x, rc, pr, sc


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    x, rc, pr, sc = main()
    print(x.round(4).to_string(index=False))
    print(rc[rc.unit == "segments"].round(3).to_string(index=False))
    print(rc[rc.M == 7.0].pivot(index="unit", columns="rule", values="ln_e_o").round(2).to_string())
    print(pr[pr.unit == "segments"].round(3).to_string(index=False))
    print(sc.round(3).to_string(index=False))
