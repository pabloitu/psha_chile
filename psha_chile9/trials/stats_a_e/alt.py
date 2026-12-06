"""Trial, not used by the pipeline: the alternatives behind the decisions a, b and d of brief STATS_01, on the
completeness steps and clusters of a STATS run.

a (Q-48): the completeness table of each unit: as the run (segments their own series, the rest the margin), the
   margin table for every unit, or every event counted by the table of its own latitude band (a fit with one b and
   one rate per band).
b (D-STA-05): the in-slab units from 1964, from 1905 and on the whole table; Mw >= 7 fitted and observed per period.
d (Q-52): the tapered likelihood with and without the bins above Mmax; the large-event check with 5-95 % and
   2.5-97.5 % bands, Poisson and with the cluster dispersion.

Usage: python trials/stats_a_e/alt.py runs/stats/stats-01
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize

from psha9.stats import gr as G
from psha9.stats import run as R

HERE = Path(__file__).resolve().parent
F = R.F


def setup(run):
    import yaml
    cat, dat = (R.ROOT / yaml.safe_load((run / "run.yaml").read_text())["reads"][k] for k in ("catalog", "data"))
    lim, area = R.geometry(dat)
    U = R.units(lim)
    d = R.load(cat, lim, area, U)
    te = float(d.t.max()) + 1 / 366
    st = pd.read_csv(run / "completeness_steps.csv")
    T = {k: [(a, int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in st.groupby("series")}
    c = pd.read_csv(run / "declustered_nn.csv").set_index("event_id").cluster
    d["cl"] = pd.factorize(d.event_id.map(c).fillna(d.event_id))[0]
    return d, U, te, T, lim


def by_band(d, u, s, te, T, bands, shape, done=None):
    """One b and one rate per latitude band, every event counted by the table of its band; the rate of the unit is
    the sum. Returns b, the rate at and above the floor edge, Mmax edge and corner."""
    m, t, w0, sig, lat = (d[c].to_numpy(float) for c in ("mw", "t", "W_" + u, "mw_sigma", "lat"))
    top = R.top(d, u)
    c, k = G.centres(), G.kbin(m)
    parts = []
    for ser, a, b in bands:
        yr, Tk = G.table_years(R.table_of(dict(s, series=ser), T), te, top=top)
        ok = (lat >= a) & (lat < b) & (w0 > 0) & (t < te)
        ok[ok] = t[ok] >= yr[k[ok]]
        parts.append((ok, Tk))
    m_lo = F["floor"] - G.DM / 2

    def one(shp, corner, bfix):
        f = dict(shape=shp, m_lo=m_lo, mmax=top - G.DM / 2, corner=corner)
        prob = lambda b: G.surv(dict(f, b=b), c - G.DM / 2) - G.surv(dict(f, b=b), c + G.DM / 2)
        b = bfix or 1.0
        for _ in range(6):
            ww = w0 * G.magw(sig, b)
            ns = [np.bincount(k[ok], ww[ok], minlength=c.size) for ok, _ in parts]

            def nll(x):
                p = prob(x)
                return sum(-(n[Tk > 0] * np.log(p[Tk > 0] * Tk[Tk > 0])).sum() + n.sum() * np.log((p * Tk).sum()) for n, (_, Tk) in zip(ns, parts) if n.sum() > 0)

            b = bfix or optimize.minimize_scalar(nll, bounds=(0.2, 3.0), method="bounded", options=dict(xatol=1e-6)).x
        p = prob(b)
        rs = [n.sum() / (p * Tk).sum() if n.sum() > 0 else 0.0 for n, (_, Tk) in zip(ns, parts)]
        big = c >= 7.0 - 1e-6
        # observed rate per bin: every band's count over its own observation time; Mw >= 7 expected and observed
        return dict(f, b=b, rate=sum(rs), n=sum(n.sum() for n in ns), obs=sum(np.where(Tk > 0, n / np.where(Tk > 0, Tk, 1), 0.0) for n, (_, Tk) in zip(ns, parts)),
                    exp7=sum(r * (p * Tk)[big].sum() for r, (_, Tk) in zip(rs, parts)), obs7=sum(n[big].sum() for n in ns))

    bfix = done[s["b_from"]]["b"] if "b_from" in s else None
    if shape == "trunc":
        return one("trunc", None, bfix)
    b0 = bfix or one("trunc", None, None)["b"]
    return one("taper", round(float(G.kagan_corner(top - G.DM / 2, b0)), 3), bfix)


def tables(d, U, te, T, lim):
    """a: b, N(>= 5) and N(>= 7) of every unit under the three table choices (tapered)."""
    ser = {U[u]["series"]: U[u]["lat"] for u in U if u.startswith("seg")}
    order = sorted(ser, key=lambda q: ser[q][0])
    edges = [-90.0] + [ser[q][1] for q in order[:-1]] + [90.0]
    allb = [(q, a, b) for q, a, b in zip(order, edges, edges[1:])]
    A, B, C = {}, {}, {}
    rows = []
    for u in sorted(U, key=lambda q: "b_from" in U[q]):
        s = U[u]
        A[u] = R.fit(d, u, s, te, T, "taper", A, nboot=0)
        B[u] = R.fit(d, u, dict(s, series="margin"), te, T, "taper", B, nboot=0)
        bands = [q for q in allb if q[0] == s["series"]] if u.startswith("seg") else allb
        C[u] = by_band(d, u, s, te, T, [(q, -90.0, 90.0) for q, _, _ in bands] if u.startswith("seg") else bands, "taper", C)
        o = dict(unit=u, name=s["name"])
        for k, f in (("run", A[u]), ("margin", B[u]), ("band", C[u])):
            o.update({f"b_{k}": f["b"], f"N5_{k}": float(G.n_ge(f, 5.0)), f"N7_{k}": float(G.n_ge(f, 7.0)), f"counted_{k}": f["n"]})
        rows.append(o)
    return pd.DataFrame(rows).set_index("unit").loc[list(U)].reset_index(), A, B, C


def periods(d, f, edges=(1830, 1905, 1964, 1976)):
    """Fitted and observed (weighted, with the magnitude-error weight of the fit) numbers of Mw 7.0-7.4 and >= 7.5 per
    period, whether or not the period is in the table of the fit."""
    m, t, w = d.mw.to_numpy(), d.t.to_numpy(), d["W_" + f["u"]].to_numpy() * G.magw(d.mw_sigma.to_numpy(), f["b"])
    te = f["te"]
    out = {}
    for a, b in zip(edges, edges[1:] + (te,)):
        for lo, hi in ((7.0, 7.5), (7.5, 10.0)):
            e = (G.n_ge(f, lo) - (G.n_ge(f, hi) if hi < 10 else 0)) * (b - a)
            o = w[(t >= a) & (t < b) & (m >= lo - 1e-6) & (m < hi - 1e-6)].sum()
            out[f"{a}–{int(b) - (b == int(b))} Mw {lo:g}{'–' + format(hi - 0.1, 'g') if hi < 10 else '+'}"] = f"{e:.1f} / {o:.1f}"
    return out


def inslab(d, U, te, T):
    """b: the in-slab units from 1964 (the run), from 1905 and on the whole table."""
    rows = []
    for u in R.S["inslab"]["units"]:
        for lab, since in (("from 1964", 1964), ("from 1905", 1905), ("whole table", None)):
            s = dict(U[u], since=since)
            f = R.fit(d, u, s, te, T, "taper", nboot=300)
            e, o, ok = G.check(f, 7.0)
            rows.append(dict(unit=u, name=U[u]["name"], period=lab, steps=R.TB.text(R.table_of(s, T)), events=f["nev"], b=f["b"], b_sd=np.nanstd(f["bb"]),
                             N5=float(G.n_ge(f, 5.0)), N7=float(G.n_ge(f, 7.0)), exp7=e, obs7=o, ok7=ok, **periods(d, dict(f, u=u, te=te))))
    return pd.DataFrame(rows)


def likelihood(d, U, te, T):
    """d: the tapered fit with the bins above Mmax left out (the run) and kept (to the top of the grid); and the
    large-event check under four bands."""
    rows = []
    done, done2 = {}, {}
    for u in sorted(U, key=lambda q: "b_from" in U[q]):
        s = U[u]
        f = done[u] = R.fit(d, u, s, te, T, "taper", done, nboot=0)
        kw = dict(sig=d.mw_sigma.to_numpy(), shape="taper", corner=f["corner"], cl=d.cl.to_numpy())
        if "b_from" in s:
            kw["bfix"] = done2[s["b_from"]]["b"]
        g = done2[u] = G.fit(d.mw.to_numpy(), d.t.to_numpy(), d["W_" + u].to_numpy(), R.table_of(s, T), te, **kw)
        o = dict(unit=u, name=s["name"], mmax=f["mmax"] - 0.05, corner=f["corner"], b_cut=f["b"], b_all=g["b"], N5_cut=float(G.n_ge(f, 5.0)),
                 N5_all=float(G.n_ge(g, 5.0)), N7_cut=float(G.n_ge(f, 7.0)), N7_all=float(G.n_ge(g, 7.0)),
                 above_mmax=float(G.n_ge(f, f["mmax"] + 0.05) * f["T"][f["T"] > 0].max()))
        for M in F["check"]:
            e, ob, _ = G.check(f, M)
            phi = G.dispersion(f, M)
            o.update({f"exp{M:g}": e, f"obs{M:g}": ob, f"phi{M:g}": phi})
            for lab, ph, q in (("nb90", phi, (0.05, 0.95)), ("nb95", phi, (0.025, 0.975)), ("p90", 1.0, (0.05, 0.95)), ("p95", 1.0, (0.025, 0.975))):
                lo, hi = G.band(e, ph, q)
                o[f"{lab}_{M:g}"] = f"{lo:.0f}–{hi:.0f}" + ("" if lo - 0.5 <= ob <= hi + 0.5 else " out")
        rows.append(o)
    return pd.DataFrame(rows).set_index("unit").loc[list(U)].reset_index()


if __name__ == "__main__":
    run = R.ROOT / sys.argv[1]
    d, U, te, T, lim = setup(run)
    pd.set_option("display.width", 320, "display.max_columns", 60, "display.max_colwidth", 70)
    for name, x in (("a_tables", tables(d, U, te, T, lim)[0]), ("b_inslab", inslab(d, U, te, T)), ("d_likelihood", likelihood(d, U, te, T))):
        x.round(4).to_csv(HERE / f"{name}.csv", index=False)
        print(name)
        print(x.round(4).to_string(index=False))
