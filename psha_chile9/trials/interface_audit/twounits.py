"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The segmentation that the record of large events
supports best (segmentations.py): two units, Valdivia (seg1, 37-45.55 deg S) and the rest of the margin (seg2-seg7,
15.5-37 deg S), each fitted as stats fits a unit (tapered ML from Mw 5.0, whole-sequence bootstrap; the pooled unit complete
where all its members are). For the margin and both units: the fit, stats' large-event check at Mw >= 7, 7.5, 8 and 8.5,
the seismic moment against the plate budget, and rule H at chi 0.8 with the cut of if-06 (the budgets and surfaces of
stats-11 fits_geodetic.csv summed; the cap the larger of the fitted corner and Strasser's magnitude of the surface) with
its record check as if-06. Source files for the hazard job: the pooled unit's surface is the segments' edges of the
if-06 file joined end to end.

Writes trials/interface_audit/twounits.csv, twounits_record.csv, twounits_boot.npz and sources/two_<rate>_<msr>.xml.

Usage: python trials/interface_audit/twounits.py [nboot]
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import poisson

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD))
import audit as AU

from psha9.interface import build as B
from psha9.interface import mfd as F
from psha9.stats import extend as E
from psha9.stats import geodetic as GD
from psha9.stats import gr as G
from psha9.stats import run as R

ROOT = B.ROOT
IF6 = ROOT / "runs" / "interface" / "if-06" / "nrml"
REST = [2, 3, 4, 5, 6, 7]
CHI, UP, LO = 0.8, B.C["rule_h"]["upper"], B.C["rule_h"]["lower"]
X = GD.X
MSR = ("strasser", "allenhayes")
KEYS = ("shape", "b", "rate", "m_lo", "mmax", "corner")


def joined(t, units, msr, tag):
    """One complexFaultSource from the sources `units` of a segment file: the edges joined end to end, south to north."""
    src = []
    for u in units:
        a = t.index(f'<complexFaultSource id="{u}_')
        src.append(t[a:t.index("</complexFaultSource>", a)])
    edges = [re.findall(r"<gml:posList>(.*?)</gml:posList>", s, flags=re.S) for s in src]
    out = []
    for k in range(len(edges[0])):
        pts = []
        for e in edges:
            v = e[k].split()
            p = [tuple(v[i:i + 3]) for i in range(0, len(v), 3)]
            pts += p[1:] if pts and pts[-1] == p[0] else p
        out.append(" ".join(" ".join(p) for p in pts))
    s = src[0]
    it = iter(out)
    s = re.sub(r"<gml:posList>.*?</gml:posList>", lambda m: f"<gml:posList>{next(it)}</gml:posList>", s, flags=re.S)
    return re.sub(r'id="[^"]*" name="[^"]*"', f'id="rest_{tag}_{msr}" name="rest"', s, count=1)


def with_mfd(s, c, n):
    k = n > 0
    mfd = (f'<incrementalMFD minMag="{c[k][0]:.2f}" binWidth="0.10">\n                <occurRates>'
           + " ".join(f"{x:.8e}" for x in n[k]) + "</occurRates>\n            </incrementalMFD>")
    return re.sub(r"<incrementalMFD.*?</incrementalMFD>", mfd, s, flags=re.S)


def source(t, u):
    a = t.index(f'<complexFaultSource id="{u}_')
    return t[a:t.index("</complexFaultSource>", a)]


def main(nboot):
    st = ROOT / B.C["stats"]
    info, cat, dat, U, d, te, T, dec = E.setup(st)
    k = AU.pooled(d, U, T, REST)
    U[k]["name"] = "interface, 37-15.5 deg S"
    fits = {u: R.fit(d, u, dict(U[u]), te, T, "taper", {}, nboot=nboot) for u in ("interface", "seg1", k)}
    g = pd.read_csv(st / "fits_geodetic.csv").query("catalogue == 'full' and construction == 'H' and shape == 'taper' and chi == @CHI and bottom == 50")
    g = g.set_index("unit")
    kk = 1e6 * CHI * X["mu"] * X["v"]
    span = te - 1550
    rows, rec, lists = [], [], {}
    for u, f in fits.items():
        if u == k:
            bud = g.loc[[f"seg{i}" for i in REST], "budget"].sum()
            fill = X["mw_area"]["a"] + X["mw_area"]["b"] * np.log10(bud / kk)
            r = pd.Series(dict(b=f["b"], rate_mlo=f["rate"], m_lo=f["m_lo"], mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"],
                               cap=max(fill, f["corner"]), char=np.nan, budget=bud))
        else:
            r = g.loc[u]
        h = F.rule_h(r, UP, LO)
        x = pd.DataFrame(dict(mw=G.centres().round(1), count=f["cnt"], years=f["T"]))
        cs, ns = F.bins({q: f[q] for q in KEYS}, 5.0)
        ch, nh = F.bins(h, 5.0)
        lists[u] = dict(seis=(np.round(cs, 2), np.asarray(ns)), geo08=(np.round(ch, 2), np.asarray(nh)))
        rs, rh = F.record(cs, ns, x, span), F.record(ch, nh, x, span)
        rows.append(dict(unit=u, name=U[u]["name"], events=f["nev"], table=R.TB.text(R.table_of(U[u], T)), b=f["b"],
                         b_sd=float(np.nanstd(f["bb"])) if nboot else np.nan, mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"],
                         N5=F.n_ge(cs, ns, 4.95), N7=F.n_ge(cs, ns, 6.95), N8=F.n_ge(cs, ns, 7.95), N85=F.n_ge(cs, ns, 8.45),
                         area_km2=h["budget"] / kk, budget=h["budget"], seis_moment=F.moment(cs, ns), chi_seis=F.moment(cs, ns) / (h["budget"] / CHI),
                         cap=h.get("cap_m", np.nan), list_end=h.get("top", np.nan), T_char=1 / h["char"] if h.get("char") else np.inf,
                         H_N7=F.n_ge(ch, nh, 6.95), H_N8=F.n_ge(ch, nh, 7.95), H_N85=F.n_ge(ch, nh, 8.45),
                         **{f"{q}{m}_{w}": v[f"n{m}_{w}"] for q, v in (("seis", rs), ("H", rh)) for m in ("75", "85") for w in ("obs", "exp")}))
        for M in (7.0, 7.5, 8.0, 8.5):
            e, o, ok = G.check(f, M)
            lo, hi = G.band(e, G.dispersion(f, M))
            rec.append(dict(unit=u, M=M, exp=e, obs=o, lo=lo, hi=hi, ok=ok, phi=G.dispersion(f, M), p_fewer=poisson.cdf(round(o), e),
                            p_more=poisson.sf(round(o) - 1, e)))
    t = pd.DataFrame(rows)
    t.to_csv(TD / "twounits.csv", index=False, float_format="%.5g")
    rc = pd.DataFrame(rec)
    rc.to_csv(TD / "twounits_record.csv", index=False, float_format="%.5g")
    if nboot:
        np.savez(TD / "twounits_boot.npz", **{f"{u}|{q}": fits[u][q] for u in fits for q in ("bb", "rr", "cnt", "T")},
                 **{f"{u}|fit": np.array([fits[u]["b"], fits[u]["rate"], fits[u]["corner"], fits[u]["m_lo"], fits[u]["mmax"]]) for u in fits})
    (TD / "sources").mkdir(exist_ok=True)
    for msr in MSR:
        for rate, tag in (("seis", "seis"), ("geo08", "geo08")):
            ft = (IF6 / f"if_seg_full_own_taper_ml_{tag}_{msr}.xml").read_text()
            head = ft[:ft.index("<complexFaultSource")]
            s1 = with_mfd(source(ft, "seg1"), *lists["seg1"][rate]).replace('id="seg1_', f'id="two_seg1_', 1)
            s2 = with_mfd(joined(ft, [f"seg{i}" for i in REST], msr, f"two_{rate}"), *lists[k][rate])
            an = source(ft, "antarctic").replace('id="antarctic_', 'id="two_antarctic_', 1)
            (TD / "sources" / f"two_{rate}_{msr}.xml").write_text(head + "</complexFaultSource>\n        ".join([s1, s2, an]) + "</complexFaultSource>\n    </sourceModel>\n</nrml>\n")
    return t, rc


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 60)
    t, rc = main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    print(t.drop(columns=["table", "name"]).round(4).T.to_string())
    print(rc.round(3).to_string(index=False))
