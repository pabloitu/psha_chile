"""Trial, not used: b of the four crustal classes (D-STA-12, Q-51, Q-61) on stats-03.

(i) the crustal family b (as now), (ii) own b per class, (iii) penalised maximum likelihood: the class likelihood
plus a normal prior on b centred on the family b, width the scatter of the own b of the four classes (and the EPRI
moderate and strong priors, 0.6 and 0.3, epri_2012_b p. 5-39, for reference). Each fit is checked against the old
large events of the class, outside its table: Mw >= 7 in 1905-1975 and Mw >= 7.5 in 1830-1975.
Then the arc with a step 7.5 from 1905 or 1960 (Aysen 1960 inside the table, Q-51), with each b option.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from psha9.stats import extend as E
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

HERE = Path(__file__).resolve().parent
CR = ["forearc", "arc", "backarc", "patagonia"]
OLD = [(7.0, 1905, 1976), (7.5, 1830, 1976)]
BG = np.arange(0.5, 1.8, 0.002)


def profile(d, u, tb, te, bw):
    """lnL of the line cut at Mmax over a grid of b, the rate refitted; event counts held at the b `bw`."""
    w = d["W_" + u].to_numpy() * G.magw(d.mw_sigma.to_numpy(), bw)
    m, t = d.mw.to_numpy(), d.t.to_numpy()
    return np.array([G.fit(m, t, w, tb, te, shape="trunc", top=R.top(d, u), bfix=b)["lnL"] for b in BG])


def peak(ll):
    """Maximum and the 1-sigma half width (lnL down by 0.5)."""
    i = np.argmax(ll)
    ok = BG[ll >= ll[i] - 0.5]
    return BG[i], (ok.max() - ok.min()) / 2


def refit(d, u, s, te, T, b, tb=None):
    """Tapered fit of a unit with b held, its own rate; the table of the unit unless tb is given."""
    s = dict(s, b_from="x")
    if tb is not None:
        R.table_of = lambda s_, T_, floor=R.F["floor"], _tb=tb: _tb
    try:
        return R.fit(d, u, s, te, T, "taper", {"x": {"b": b}}, nboot=0)
    finally:
        R.table_of = TABLE_OF


def old(d, u, f, b):
    """Expected and observed (class weight times the magnitude-error count) old large events outside the table."""
    out = {}
    for M, y0, y1 in OLD:
        s = (d.mw >= M - 1e-6) & (d.t >= y0) & (d.t < y1)
        o = float((d["W_" + u][s] * G.magw(d.mw_sigma[s], b)).sum())
        e = float(G.n_ge(f, M)) * (y1 - y0)
        lo, hi = stats.poisson.ppf([0.05, 0.95], e)
        out[f"exp{M:g}_old"], out[f"obs{M:g}_old"], out[f"ok{M:g}_old"] = e, o, bool(lo - 0.5 <= o <= hi + 0.5)
    return out


def main():
    base = E.ROOT / "runs" / "stats" / "stats-03"
    info, cat, dat, U, d, te, T, dec = E.setup(base)
    x = pd.read_csv(base / "fits.csv")
    bf = float(x[(x.unit == "crustal") & (x["shape"] == "trunc")].b.iloc[0])
    bf_sd = float(x[(x.unit == "crustal") & (x["shape"] == "taper")].b_sd.iloc[0])
    ll, own = {}, {}
    for u in CR:
        ll[u] = profile(d, u, R.table_of(U[u], T), te, bf)
        own[u] = peak(ll[u])
    sd_scatter = float(np.std([own[u][0] for u in CR], ddof=1))
    priors = {"pen_scatter": sd_scatter, "pen_epri_0.3": 0.3, "pen_epri_0.6": 0.6}
    rows, prof = [], []
    for u in CR:
        tb = R.table_of(U[u], T)
        opts = {"family": (bf, bf_sd), "own": own[u]}
        for k, sg in priors.items():
            opts[k] = peak(ll[u] - (BG - bf) ** 2 / (2 * sg ** 2))
        for k, (b, sd) in opts.items():
            f = refit(d, u, U[u], te, T, b)
            e7, o7, ok7 = G.check(f, 7.0)
            rows.append(dict(unit=u, option=k, table="1976", b=b, b_sd=sd, prior_sd=priors.get(k, np.nan), events=f["nev"], counted=f["n"],
                             N5=f["rate"], N6=float(G.n_ge(f, 6.0)), N7=float(G.n_ge(f, 7.0)), exp7=e7, obs7=o7, ok7=ok7, **old(d, u, f, b)))
        prof.append(pd.DataFrame(dict(unit=u, b=BG, lnL=ll[u] - ll[u].max())))
    # the arc with Aysen 1960 inside the table (Q-51)
    for y in (1960, 1905):
        tb = R.table_of(U["arc"], T) + [(7.5, y)]
        l2 = profile_tb(d, "arc", tb, te, bf)
        opts = {"family": (bf, bf_sd), "own": peak(l2)}
        opts["pen_scatter"] = peak(l2 - (BG - bf) ** 2 / (2 * sd_scatter ** 2))
        for k, (b, sd) in opts.items():
            f = refit(d, "arc", U["arc"], te, T, b, tb)
            e7, o7, ok7 = G.check(f, 7.0)
            rows.append(dict(unit="arc", option=k, table=f"7.5 from {y}", b=b, b_sd=sd, prior_sd=priors.get(k, np.nan), events=f["nev"],
                             counted=f["n"], N5=f["rate"], N6=float(G.n_ge(f, 6.0)), N7=float(G.n_ge(f, 7.0)), exp7=e7, obs7=o7, ok7=ok7,
                             **old(d, "arc", f, b)))
        prof.append(pd.DataFrame(dict(unit=f"arc, 7.5 from {y}", b=BG, lnL=l2 - l2.max())))
    r = pd.DataFrame(rows)
    r.round(4).to_csv(HERE / "crustal_b.csv", index=False)
    p = pd.concat(prof)
    p.round(4).to_csv(HERE / "profiles.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(f"family b {bf:.3f} ± {bf_sd:.3f}; scatter of own b {sd_scatter:.3f}")
    print(r.round(3).to_string(index=False))
    fig_b(r, p, bf, bf_sd, sd_scatter, U)


TABLE_OF = R.table_of


def profile_tb(d, u, tb, te, bw):
    return profile(d, u, tb, te, bw)


def fig_b(r, p, bf, bf_sd, sd, U):
    """Left: profile likelihood of b per class with the family b and the prior. Right: N(>= 6) per option."""
    FG.rc()
    col = {u: FG.color(U[u]) for u in CR}
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    a = ax[0]
    for u in CR:
        q = p[p.unit == u]
        a.plot(q.b, q.lnL, color=col[u], lw=1.2, label=U[u]["name"])
    for y, ls in ((1960, "--"), (1905, ":")):
        q = p[p.unit == f"arc, 7.5 from {y}"]
        a.plot(q.b, q.lnL, color=col["arc"], lw=1.0, ls=ls, label=f"arc, 7.5 from {y}")
    a.axvspan(bf - bf_sd, bf + bf_sd, color="0.6", alpha=0.3, lw=0)
    a.axvline(bf, color="0.3", lw=0.8)
    bb = np.linspace(0.5, 1.6, 200)
    a.plot(bb, -(bb - bf) ** 2 / (2 * sd ** 2), color="0.3", lw=0.8, ls="-.", label=f"prior, sd {sd:.2f}")
    a.set(ylim=(-6, 0.3), xlim=(0.5, 1.6), xlabel="b", ylabel="log-likelihood, relative to its maximum")
    a.legend(fontsize=6, frameon=False, loc="lower center", ncol=2)
    a = ax[1]
    q = r[r.table == "1976"]
    opts = ["family", "own", "pen_scatter", "pen_epri_0.6"]
    lab = {"family": "family b (now)", "own": "own b", "pen_scatter": "penalised, prior sd = scatter", "pen_epri_0.6": "penalised, EPRI moderate"}
    for j, k in enumerate(opts):
        z = q[q.option == k].set_index("unit").loc[CR]
        a.plot(z.b, np.arange(4)[::-1] + (j - 1.5) * 0.15, "o", ms=4, label=lab[k])
        a.errorbar(z.b, np.arange(4)[::-1] + (j - 1.5) * 0.15, xerr=z.b_sd, fmt="none", ecolor="0.5", lw=0.6)
    a.set_yticks(np.arange(4)[::-1], [U[u]["name"] for u in CR])
    a.set_xlabel("b (± 1 sd)")
    a.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    FG.save(fig, HERE / "crustal_b.png")


if __name__ == "__main__":
    main()
