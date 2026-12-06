"""STATS_07 trial, not used: how long an aftershock sequence lasts, to choose the window of the negative binomial from
counts. For every mainshock of Mw >= 7.7 since 1964, the events after it within one rupture length of its epicentre
(strasser_etal_2010 p. 944, interface or in-slab) and above the margin's completeness (5.1 before 1990, 5.0 from 1990)
are fitted with an Omori-Utsu rate on a constant background, mu + K / (t + c)^p, by maximum likelihood (Ogata 1983,
not read). The window ends at the next such mainshock within the same distance, at the catalogue's end or after 20 yr.
T90: the time by which 90 % of the Omori part has happened (finite only for p > 1). Tbg: the time at which the Omori
rate falls to the background. Each sequence is fitted alone, and all together with one c and p.

Usage: python trials/stats07_uncertainty/omori.py
"""
import numpy as np
import pandas as pd
from scipy import optimize

import methods as M
from psha9.stats import extend as X

MMIN, T0, HMAX, DAY = 7.7, 1964.0, 20.0, 365.25
LEN = {"interface": (-2.477, 0.585), "in-slab": (-2.350, 0.562)}


def dist(lat, lon, la, lo):
    p, q = np.radians(lat), np.radians(la)
    a = np.sin((q - p) / 2) ** 2 + np.cos(p) * np.cos(q) * np.sin(np.radians(lo - lon) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def sequences(d, te):
    g = d.loc[d.groupby("cl").mw.idxmax()]
    ms = g[(g.mw >= MMIN) & (g.t >= T0)].sort_values("t")
    out = []
    for _, r in ms.iterrows():
        a, b = LEN.get(r.cls, LEN["interface"])
        L = 10 ** (a + b * r.mw)
        near = ms[(ms.t > r.t) & (dist(r.lat, r.lon, ms.lat, ms.lon) <= L)]
        end = min([te, r.t + HMAX] + list(near.t))
        mc = 5.1 if r.t < 1990 else 5.0
        x = d[(d.t > r.t) & (d.t < end) & (d.mw >= mc - 1e-6) & (dist(r.lat, r.lon, d.lat, d.lon) <= L)]
        out.append(dict(name=f"{int(r.t)} Mw {r.mw:.1f}", t0=r.t, mw=r.mw, cls=r.cls, L=L, mc=mc,
                        T=(end - r.t) * DAY, s=np.sort((x.t.to_numpy() - r.t) * DAY)))
    return out


def nll(mu, K, c, p, s, T):
    i = K * (np.log((T + c) / c) if abs(p - 1) < 1e-9 else ((T + c) ** (1 - p) - c ** (1 - p)) / (1 - p))
    return mu * T + i - np.log(mu + K * (s + c) ** -p).sum()


def fit_one(s, T):
    f = lambda v: nll(np.exp(v[0]), np.exp(v[1]), np.exp(v[2]), v[3], s, T)
    best = None
    for c0 in (0.01, 0.1, 1.0):
        for p0 in (0.9, 1.1, 1.3):
            r = optimize.minimize(f, [np.log(s.size / T / 10), np.log(s.size / 5), np.log(c0), p0], method="L-BFGS-B",
                                  bounds=[(-20, 5), (-10, 15), (np.log(1e-4), np.log(30)), (0.5, 2.5)])
            best = r if best is None or r.fun < best.fun else best
    mu, K, c = np.exp(best.x[:3])
    return dict(mu=mu, K=K, c=c, p=best.x[3], nll=best.fun)


def fit_joint(S):
    n = len(S)

    def f(v):
        c, p = np.exp(v[0]), v[1]
        return sum(nll(np.exp(v[2 + 2 * i]), np.exp(v[3 + 2 * i]), c, p, q["s"], q["T"]) for i, q in enumerate(S))

    v0 = [np.log(0.1), 1.1] + [x for q in S for x in (np.log(max(q["s"].size, 1) / q["T"] / 10), np.log(max(q["s"].size, 1) / 5))]
    bd = [(np.log(1e-4), np.log(30)), (0.5, 2.5)] + [(-20, 5), (-10, 15)] * n
    r = optimize.minimize(f, v0, method="L-BFGS-B", bounds=bd)
    c, p = np.exp(r.x[0]), r.x[1]
    return c, p, [dict(mu=np.exp(r.x[2 + 2 * i]), K=np.exp(r.x[3 + 2 * i]), c=c, p=p) for i in range(n)]


def durations(e):
    """T90 of the whole Omori part, Tbg, and T90 of the Omori part before Tbg (the sequence above the background)."""
    c, p = e["c"], e["p"]
    t90 = c * (10 ** (1 / (p - 1)) - 1) if p > 1 else np.inf
    tbg = max((e["K"] / e["mu"]) ** (1 / p) - c, 0.0)
    G = (lambda t: np.log((t + c) / c)) if abs(p - 1) < 1e-9 else (lambda t: ((t + c) ** (1 - p) - c ** (1 - p)) / (1 - p))
    t90b = optimize.brentq(lambda t: G(t) - 0.9 * G(tbg), 0, tbg) if tbg > 0 else 0.0
    return t90 / DAY, tbg / DAY, t90b / DAY


def main():
    _, _, _, _, d, te, _, _ = X.setup(M.BASE)
    S = sequences(d, te)
    c, p, J = fit_joint(S)
    rows = []
    for q, j in zip(S, J):
        e = fit_one(q["s"], q["T"]) if q["s"].size >= 15 else None
        t90, tbg, t90b = durations(e) if e else (np.nan, np.nan, np.nan)
        jt90, jtbg, jt90b = durations(j)
        rows.append(dict(seq=q["name"], cls=q["cls"], L_km=round(q["L"]), mc=q["mc"], years=round(q["T"] / DAY, 1), n=q["s"].size,
                         p=e["p"] if e else np.nan, c_day=e["c"] if e else np.nan, T90_yr=t90, Tbg_yr=tbg, T90bg_yr=t90b,
                         joint_T90_yr=jt90, joint_Tbg_yr=jtbg, joint_T90bg_yr=jt90b, mu_joint=j["mu"], K_joint=j["K"]))
    x = pd.DataFrame(rows).assign(c_joint=c, p_joint=p)
    x.to_csv(M.OUT / "omori.csv", index=False)
    np.savez(M.OUT / "omori_seq.npz", **{f"s{i}": q["s"] for i, q in enumerate(S)})
    pd.set_option("display.width", 250)
    print(f"joint: c {c:.3g} day, p {p:.3f}")
    print(x.round(3).to_string())
    return S, x, (c, p)


if __name__ == "__main__":
    main()
