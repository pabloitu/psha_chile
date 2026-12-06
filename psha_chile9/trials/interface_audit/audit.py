"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec: "the best fits consistent with the observation at the
hazard levels that matter ... a rule must apply to every segment; tiny segments can be re-merged"). Every candidate way of
setting the interface rates, scored on one partition of the record: the seven segments of D-IF-03 and the 0.1 bins from
Mw 7.0 inside their completeness tables (cat-23, stats-11 tables, stats.run.fit tapered ML; nearest-neighbour clusters for
the band, D-STA-08). A model that pools segments spreads its rate inside the pooled unit by fault area.

Models:
- own7: the seven segments, each its own fit from Mw 5.0 (the tree now, if-06);
- own_f55, own_f60: the same from the floor Mw 5.5 and 6.0;
- own_bmargin: each segment's rate refitted with the full margin's b;
- G6a, G6b, G5, G4, G3, G2: coarser segmentations, each unit its own fit from Mw 5.0 (see GROUPS);
- margin: one fit for the whole margin, spread by area (the full-margin branch of the tree; no barriers);
- area: the same rates with each segment's own Mmax and corner (barriers; the tornado row seg_area);
- area_fill: as area, with Mmax the larger of the segment's own and the magnitude of a rupture that fills it (Strasser,
  if-06 area_check.csv, to 0.1);
- record: the margin's b and each segment's own rate fitted on its events of Mw >= 7.0 alone (one free rate per segment).
Scores: Poisson log-likelihood of the weighted counts in the bins from Mw 7.0, expected against observed Mw >= 7, 7.5 and
8 per segment (stats' band) and summed, the chi-square of the Mw >= 7 counts over the seven segments, and the same with
every model fitted before 1990 and scored on 1990 to the end of the catalogue. Two scores that do not count the events of
one sequence as independent: the negative-binomial likelihood of the counts per segment and class ([7, 7.5), [7.5, 8),
8 and above) with the cluster dispersion of each, and the Poisson likelihood of whole sequences (one count per
nearest-neighbour cluster, in the segment and class of its largest event; a model's expected sequences are its expected
events times the margin's ratio of sequences to events in the class).

Writes trials/interface_audit/audit_units.csv, audit_record.csv, audit_scores.csv, audit_prospective.csv.

Usage: python trials/interface_audit/audit.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln
from scipy.stats import chi2, poisson

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

SEGS = [f"seg{i}" for i in range(1, 8)]
C = np.round(G.centres(), 2)
MS = (7.0, 7.5, 8.0)
T0 = 1990.0
CLS = ((7.0, 7.5), (7.5, 8.0), (8.0, 99.0))
RHO = np.ones(3)
# segmentations, south to north; limits of D-IF-03 only
GROUPS = {"G6a": [[1], [2], [3, 4], [5], [6], [7]],           # Illapel with Atacama (26-32)
          "G6b": [[1], [2, 3], [4], [5], [6], [7]],           # Illapel with Central (29.9-37)
          "G5": [[1], [2], [3, 4, 5], [6], [7]],              # 23.3-32 as one
          "G4": [[1], [2, 3], [4, 5], [6, 7]],                # 37 | 29.9 | 23.3
          "G3": [[1], [2, 3, 4], [5, 6, 7]],                  # 37 | 26: the three zones of Martin 1990, Poulos 2019, CSN
          "G2": [[1], [2, 3, 4, 5, 6, 7]]}                    # 37 alone
A = pd.read_csv(CP.ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
FILL = pd.read_csv(CP.ROOT / "runs/interface/if-06/tables/area_check.csv").query("id == 'seg_full_own_taper_ml_seis' and msr == 'strasser'")
FILL = FILL.set_index("source").m_fill.round(1)


def pooled(d, U, T, g):
    """A unit made of the segments g: summed weights, complete where all its members are."""
    k = "m" + "".join(map(str, g))
    d["W_" + k] = d[[f"W_seg{i}" for i in g]].sum(1)
    tb = [TB.cut(T[U[f"seg{i}"]["series"]], R.F["floor"]) for i in g]
    year = lambda t, m: min((y for mf, y in t if mf <= m + 1e-6), default=np.inf)
    ms = sorted({mf for t in tb for mf, _ in t})
    T[k] = [(m, max(year(t, m) for t in tb)) for m in ms if np.isfinite(max(year(t, m) for t in tb))]
    U[k] = dict(cls="interface", family="interface", series=k, name=k)
    return k


def models(d, U, T, te, floor=R.F["floor"]):
    """Rate per 0.1 bin of the stats grid for every segment under every model, and the segments' own fits."""
    fit = lambda u, **kw: R.fit(d, u, dict(U[u], **kw.pop("s", {})), te, T, "taper", nboot=0, **kw)
    fm = fit("interface", done={})
    own = {u: fit(u, done={}) for u in SEGS}
    out = {"own7": {u: G.rates(own[u]) for u in SEGS}, "margin": {u: G.rates(fm) * A[u] / A["interface"] for u in SEGS}}
    for fl in (5.5, 6.0):
        out[f"own_f{round(fl * 10)}"] = {u: G.rates(fit(u, done={}, floor=fl)) for u in SEGS}
    fb = {u: fit(u, s=dict(b_from="interface"), done={"interface": fm}) for u in SEGS}
    out["own_bmargin"] = {u: G.rates(fb[u]) for u in SEGS}
    share = lambda f, u: dict(f, rate=f["rate"] * A[u] / A["interface"] * G.n_ge(fm, 5.0) / G.n_ge(f, 5.0))
    out["area"] = {u: G.rates(share(fb[u], u)) for u in SEGS}
    tops = {u: round(max(fb[u]["mmax"] + G.DM / 2, FILL[u] + G.DM), 1) for u in SEGS}
    out["area_fill"] = {u: G.rates(share(fit(u, s=dict(b_from="interface"), done={"interface": fm}, tops=tops), u)) for u in SEGS}
    rec = {}
    for u in SEGS:
        w = d["W_" + u].to_numpy()
        g = G.fit(d.mw.to_numpy(), d.t.to_numpy(), w, R.table_of(U[u], T), te, sig=d.mw_sigma.to_numpy(), shape="taper",
                  top=fb[u]["mmax"] + G.DM / 2, corner=fb[u]["corner"], bfix=fm["b"], floor=7.0)
        rec[u] = G.rates(g)
    out["record"] = rec
    units = [dict(model="own7", unit=u, b=own[u]["b"], mmax=own[u]["mmax"] - G.DM / 2, corner=own[u]["corner"], N5=float(G.n_ge(own[u], 5.0)),
                  N7=float(G.n_ge(own[u], 7.0)), N8=float(G.n_ge(own[u], 8.0)), events=own[u]["nev"]) for u in SEGS]
    units.append(dict(model="margin", unit="interface", b=fm["b"], mmax=fm["mmax"] - G.DM / 2, corner=fm["corner"], N5=float(G.n_ge(fm, 5.0)),
                      N7=float(G.n_ge(fm, 7.0)), N8=float(G.n_ge(fm, 8.0)), events=fm["nev"]))
    for name, grp in GROUPS.items():
        out[name] = {}
        for g in grp:
            if len(g) == 1:
                f, k = own[f"seg{g[0]}"], f"seg{g[0]}"
            else:
                k = pooled(d, U, T, g)
                f = fit(k, done={})
                units.append(dict(model=name, unit=k, b=f["b"], mmax=f["mmax"] - G.DM / 2, corner=f["corner"], N5=float(G.n_ge(f, 5.0)),
                                  N7=float(G.n_ge(f, 7.0)), N8=float(G.n_ge(f, 8.0)), events=f["nev"], table=TB.text(R.table_of(U[k], T))))
            a = sum(A[f"seg{i}"] for i in g)
            for i in g:
                out[name][f"seg{i}"] = G.rates(f) * A[f"seg{i}"] / a
    return out, own, pd.DataFrame(units), fm


def record(out, own, Tf):
    rows = []
    for q, r in out.items():
        for M in MS:
            s = C >= M - 1e-6
            es, os_, vs = 0.0, 0.0, 0.0
            for u in SEGS:
                f = own[u]
                e, o, ph = float((r[u] * Tf[u])[s].sum()), float(f["cnt"][s].sum()), G.dispersion(f, M)
                lo, hi = G.band(e, ph)
                rows.append(dict(model=q, unit=u, M=M, exp=e, obs=o, lo=lo, hi=hi, ok=bool(lo - 0.5 <= o <= hi + 0.5), phi=ph))
                es, os_, vs = es + e, os_ + o, vs + ph * e
            lo, hi = G.band(es, vs / es)
            rows.append(dict(model=q, unit="segments", M=M, exp=es, obs=os_, lo=lo, hi=hi, ok=bool(lo - 0.5 <= os_ <= hi + 0.5), phi=vs / es))
    x = pd.DataFrame(rows)
    x["ln_e_o"] = np.log(x.exp / x.obs.where(x.obs > 0))
    return x


def loglik(r, own, Tf):
    s = C >= 7.0 - 1e-6
    out = 0.0
    for u in SEGS:
        f = own[u]
        lam, n, ok = (r[u] * Tf[u])[s], f["cnt"][s], Tf[u][s] > 0
        out += float((n[ok] * np.log(np.maximum(lam[ok], 1e-300)) - lam[ok] - gammaln(n[ok] + 1)).sum())
    return out


def sequences(d, fm, own):
    """Observed sequences per segment and class inside the table: one count per cluster, at its largest event; sets RHO,
    the margin's ratio of sequences to events per class."""
    global RHO
    e = d[(fm["w"] > 0) & (d.mw.to_numpy() >= 7.0 - 1e-6)].assign(w=fm["w"][(fm["w"] > 0) & (d.mw.to_numpy() >= 7.0 - 1e-6)])
    top = e.loc[e.groupby("cl").mw.idxmax()]
    x = pd.DataFrame({u: [top.loc[(top.mw >= a - 1e-6) & (top.mw < b - 1e-6) & (top["W_" + u] > 0), "w"].sum() for a, b in CLS] for u in SEGS},
                     index=[f"{a:g}" for a, _ in CLS]).T
    ev = np.array([[own[u]["cnt"][(C >= a - 1e-6) & (C < b - 1e-6)].sum() for a, b in CLS] for u in SEGS])
    RHO = x.to_numpy().sum(0) / ev.sum(0)
    return x


def classes(r, own, Tf, seq):
    """Negative-binomial log-likelihood of the event counts per segment and class with the cluster dispersion, the
    Poisson log-likelihood of the sequences, and the chi-square of the sequences of Mw >= 7 over the segments."""
    nb, ls, eo = 0.0, 0.0, []
    for u in SEGS:
        f = own[u]
        for j, (a, b) in enumerate(CLS):
            s = (C >= a - 1e-6) & (C < b - 1e-6)
            e, o = float((r[u] * Tf[u])[s].sum()), float(f["cnt"][s].sum())
            q = (f["w"] > 0) & (np.clip(f["k"], 0, None) >= G.kbin(a)) & (np.clip(f["k"], 0, None) < G.kbin(b))
            c = np.bincount(np.unique(np.asarray(f["cl"])[q], return_inverse=True)[1], f["w"][q]) if q.any() else np.zeros(1)
            ph = max(1.0, float((c ** 2).sum() / c.sum())) if c.sum() > 0 else 1.0
            if ph > 1 + 1e-6:
                k = e / (ph - 1)
                nb += float(gammaln(o + k) - gammaln(k) - gammaln(o + 1) + k * np.log(k / (k + e)) + o * np.log(e / (k + e)))
            else:
                nb += float(o * np.log(e) - e - gammaln(o + 1))
            es, os_ = e * RHO[j], float(seq.loc[u].iloc[j])
            ls += float(os_ * np.log(es) - es - gammaln(os_ + 1))
            eo.append((u, es, os_))
    t = pd.DataFrame(eo, columns=["u", "e", "o"]).groupby("u").sum()
    return nb, ls, float(((t.o - t.e) ** 2 / t.e).sum())


def prospective(d, U, T, te):
    dp = d[d.t < T0].copy()
    Tp = {k: [(m, y) for m, y in v if y < T0] for k, v in T.items()}
    out, _, _, _ = models(dp, dict(U), Tp, T0)
    after = (d.t >= T0).to_numpy()
    rows = []
    sq = d[after & (d.W_interface > 0) & (d.mw >= 7.0 - 1e-6)].copy()
    sq = sq.loc[sq.groupby("cl").mw.idxmax()]
    oseq = {u: np.array([sq.loc[(sq.mw >= a - 1e-6) & (sq.mw < b - 1e-6), "W_" + u].sum() for a, b in CLS]) for u in SEGS}
    for q, r in out.items():
        ll, lls = 0.0, 0.0
        tot = {M: [0.0, 0.0] for M in MS}
        for u in SEGS:
            w, m = d["W_" + u].to_numpy(), d.mw.to_numpy()
            e = {M: float(r[u][C >= M - 1e-6].sum() * (te - T0)) for M in MS}
            o = {M: float(w[after & (m >= M - 1e-6)].sum()) for M in MS}
            ec = np.array([e[7.0] - e[7.5], e[7.5] - e[8.0], e[8.0]])
            oc = np.array([o[7.0] - o[7.5], o[7.5] - o[8.0], o[8.0]])
            ll += float((oc * np.log(ec) - ec - gammaln(oc + 1)).sum())
            es = ec * RHO
            lls += float((oseq[u] * np.log(es) - es - gammaln(oseq[u] + 1)).sum())
            for M in MS:
                rows.append(dict(model=q, unit=u, M=M, exp=e[M], obs=o[M]))
                tot[M][0] += e[M]
                tot[M][1] += o[M]
        for M in MS:
            rows.append(dict(model=q, unit="segments", M=M, exp=tot[M][0], obs=tot[M][1], loglik=ll, loglik_seq=lls))
    return pd.DataFrame(rows)


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    out, own, units, fm = models(d, U, T, te)
    units.to_csv(TD / "audit_units.csv", index=False, float_format="%.5g")
    # the windows of every bin, also above a segment's own Mmax (a model may expect events there; none were observed)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    rc = record(out, own, Tf)
    rc.to_csv(TD / "audit_record.csv", index=False, float_format="%.5g")
    seq = sequences(d, fm, own)
    seq.to_csv(TD / "audit_sequences.csv", float_format="%.4g")
    pr = prospective(d, U, T, te)
    pr.to_csv(TD / "audit_prospective.csv", index=False, float_format="%.5g")
    npar = {"area_fill": 2, "own7": 14, "own_f55": 14, "own_f60": 14, "own_bmargin": 9, "margin": 2, "area": 2, "record": 9, "G6a": 12, "G6b": 12, "G5": 10,
            "G4": 8, "G3": 6, "G2": 4}
    sc = []
    for q, r in out.items():
        y = rc[(rc.model == q) & (rc.unit != "segments")]
        v7 = y[y.M == 7.0]
        x2 = float(((v7.obs - v7.exp) ** 2 / v7.exp).sum())
        s = dict(model=q, parameters=npar[q], loglik=loglik(r, own, Tf), chi2_7=x2, p_chi2_7=float(chi2.sf(x2, 7)), in_band=f"{int(y.ok.sum())}/{len(y)}")
        for M in MS:
            g = rc[(rc.model == q) & (rc.unit == "segments") & (rc.M == M)].iloc[0]
            s[f"sum{M:g}"] = round(g.exp, 1)
            s[f"mlnr{M:g}"] = float(y[y.M == M].ln_e_o.abs().mean())
            h = pr[(pr.model == q) & (pr.unit == "segments") & (pr.M == M)].iloc[0]
            s[f"pro{M:g}"] = round(h.exp, 1)
        s["pro_loglik"] = float(pr.loc[(pr.model == q) & (pr.unit == "segments"), "loglik"].iloc[0])
        s["pro_loglik_seq"] = float(pr.loc[(pr.model == q) & (pr.unit == "segments"), "loglik_seq"].iloc[0])
        s["loglik_nb"], s["loglik_seq"], s["chi2_seq"] = classes(r, own, Tf, seq)
        sc.append(s)
    sc = pd.DataFrame(sc)
    for k in ("loglik", "pro_loglik", "loglik_nb", "loglik_seq", "pro_loglik_seq"):
        sc["d" + k] = sc[k] - sc[k][sc.model == "own7"].iloc[0]
    sc.to_csv(TD / "audit_scores.csv", index=False, float_format="%.4g")
    return units, rc, pr, sc


if __name__ == "__main__":
    pd.set_option("display.width", 260, "display.max_columns", 40)
    units, rc, pr, sc = main()
    print(units.round(3).to_string(index=False))
    print(rc[rc.M == 7.0].pivot(index="unit", columns="model", values="exp").round(1).assign(obs=rc[(rc.M == 7.0) & (rc.model == "own7")].set_index("unit").obs.round(1)).to_string())
    print(rc[rc.M == 8.0].pivot(index="unit", columns="model", values="exp").round(1).assign(obs=rc[(rc.M == 8.0) & (rc.model == "own7")].set_index("unit").obs.round(1)).to_string())
    print(sc.round(3).to_string(index=False))
    print("sequences / events per class", RHO.round(3))
    print(pd.read_csv(TD / "audit_sequences.csv", index_col=0).round(2).to_string())
    o = pr[(pr.model == "own7")].pivot(index="unit", columns="M", values="obs").round(1)
    print("observed 1990 on"); print(o.to_string())
