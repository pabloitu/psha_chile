"""Ways of fitting the magnitude distribution, each against the tapered fit of the STATS run of config/fig.yaml (topic
53 T: psha_chile8 fits/figs.py fig_methods on 17g, rerun on stats-11; Pablo, 2 Dec: the simpler form, the grid under
the data). Per unit, b minus the tapered b and the rates of Mw >= 5 and >= 7 over the tapered fit's, the tapered fit's
90 % range as a grey band around 0 or 1. Methods: the line cut at Mmax and the open line (Weichert 1980, psha9.stats.gr
fit, the run's tables and weights); Aki-Utsu on Mw >= 5.0 from 1976 (Aki 1965, Utsu 1965); the joint fit of b and the
detection of small events from Mw 3.5 since 1976 (Ogata and Katsura 1993; one detection curve per Mc(t) window of the
unit's series); least squares through the cumulative rates (for contrast: biased); b pooled over the units of the
family (DerSimonian and Laird 1986 shrinkage of the own-b cut fits), the rate refitted. The last four copied from
psha_chile8 fits/gr.py (aki_utsu, ogata_katsura, least_squares, shrink); the units taking the family b get only the
Weichert lines, as in psha_chile8."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize
from scipy.special import ndtr

from stats_common import ST

from psha9.common import plots as P
from psha9.stats import extend as E
from psha9.stats import gr as G
from psha9.stats import run as R

DM = G.DM
US = ["interface"] + [f"seg{i}" for i in range(7, 0, -1)] + ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "crustal", "forearc", "arc",
                                                            "backarc", "patagonia"]
FAMS = {"seg": [f"seg{i}" for i in range(1, 8)], "inslab": ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest"],
        "crustal": ["forearc", "arc", "backarc", "patagonia"]}
METH = [("Line cut at Mmax", P.SERIES[0]), ("Open line", P.SERIES[1]), ("Aki–Utsu, from 1976", P.SERIES[2]),
        ("Joint Mc–b (Ogata–Katsura)", P.SERIES[3]), ("Pooled b", P.SERIES[4]), ("Least squares", P.SERIES[5])]


def aki_utsu(m, t, w, sig, te, mc=5.0, since=1976):
    s = (m >= mc - 1e-6) & (t >= since) & (w > 0)
    ww = w[s]
    for _ in range(6):
        b = np.log10(np.e) / ((m[s] * ww).sum() / ww.sum() - (mc - DM / 2))
        ww = w[s] * G.magw(sig[s], b)
    return dict(shape="gr", b=b, rate=ww.sum() / (te - since), m_lo=mc - DM / 2, corner=None, mmax=None)


def ogata_katsura(m, t, w, sig, win, te, mlow=3.5):
    sel = (m >= mlow - 1e-6) & (t >= win[0][0]) & (t < te) & (w > 0)
    k = np.rint((m[sel] - mlow) / DM).astype(int)
    j = np.searchsorted([a for a, _ in win], t[sel], side="right") - 1
    K, nb = len(win), k.max() + 1
    c = mlow + DM * np.arange(nb)
    lo = mlow - DM / 2
    T = np.array([e - a for a, e in win])[:, None]
    lam = lambda p: T * (10 ** (-p[0] * (c - DM / 2 - lo)) - 10 ** (-p[0] * (c + DM / 2 - lo))) * ndtr((c - p[1:K + 1, None]) / np.exp(p[K + 1:, None]))

    def run(ww):
        n = np.zeros((K, nb))
        np.add.at(n, (j, k), ww)
        nll = lambda p: -(n * np.log(np.maximum(lam(p), 1e-300))).sum() + n.sum() * np.log(np.maximum(lam(p), 1e-300).sum())
        r = optimize.minimize(nll, np.r_[1.0, np.full(K, 4.5), np.full(K, np.log(0.3))], method="L-BFGS-B",
                              bounds=[(0.3, 3.0)] + [(2.0, 7.0)] * K + [(np.log(0.03), np.log(1.5))] * K)
        return r.x, n.sum() / lam(r.x).sum()

    p, r = run(w[sel])
    for _ in range(4):
        p, r = run(w[sel] * G.magw(sig[sel], p[0]))
    return dict(shape="gr", b=p[0], rate=r, m_lo=lo, corner=None, mmax=None)


def least_squares(f, floor=5.0):
    c, u = G.centres(), f["T"] > 0
    rate = np.where(u, f["cnt"] / np.where(u, f["T"], 1), 0.0)
    cum = np.cumsum(rate[::-1])[::-1]
    s = u & (cum > 0) & (c >= floor - 1e-6) & (f["cnt"] > 0)
    sl, ic = np.polyfit(c[s] - DM / 2, np.log10(cum[s]), 1)
    lo = c[s][0] - DM / 2
    return dict(shape="gr", b=-sl, rate=10 ** (ic + sl * lo), m_lo=lo, corner=None, mmax=None)


def shrink(b, s):
    b, s = np.asarray(b, float), np.asarray(s, float)
    w = 1 / s ** 2
    mu = (w * b).sum() / w.sum()
    tau2 = max(0.0, ((w * (b - mu) ** 2).sum() - (b.size - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (s ** 2 + tau2)
    mu = (ws * b).sum() / ws.sum()
    return mu + tau2 / (tau2 + s ** 2) * (b - mu)


info, cat, dat, U, d, te, T, dec = E.setup(ST)
m, t, sig = d.mw.to_numpy(), d.t.to_numpy(), d.mw_sigma.to_numpy()
fx = pd.read_csv(ST / "fits.csv").set_index(["unit", "shape"])
own = {}
for us in FAMS.values():
    for u in us:
        s = {k: v for k, v in U[u].items() if k != "b_from"}
        own[u] = R.fit(d, u, s, te, T, "trunc", nboot=200)
pool = {}
for us in FAMS.values():
    for u, b in zip(us, shrink([own[u]["b"] for u in us], [np.nanstd(own[u]["bb"]) for u in us])):
        pool[u] = b
rows = []
for u in US:
    s = U[u]
    tp = fx.loc[(u, "taper")]
    w = d[f"W_{u}"].to_numpy()
    tbl = R.table_of(s, T)
    top = R.top(d, u)
    cut = R.fit(d, u, s, te, T, "trunc", done={k: own.get(k) for k in own} | {"crustal": R.fit(d, "crustal", U["crustal"], te, T, "trunc", nboot=0)}, nboot=0)
    res = {"Line cut at Mmax": cut,
           "Open line": G.fit(m, t, w, tbl, te, sig=sig, shape="gr", top=top, bfix=cut["b"] if "b_from" in s else None)}
    if "b_from" not in s:
        res["Aki–Utsu, from 1976"] = aki_utsu(m, t, w, sig, te)
        st = sorted(y for _, y in T[s["series"]] if y >= 1976)
        bd = sorted(set([1976.0] + [float(y) for y in st]))
        res["Joint Mc–b (Ogata–Katsura)"] = ogata_katsura(m, t, w, sig, list(zip(bd, bd[1:] + [te])), te)
        res["Least squares"] = least_squares(cut)
        if u in pool:
            res["Pooled b"] = G.fit(m, t, w, tbl, te, sig=sig, shape="trunc", top=top, bfix=pool[u])
    for k, f in res.items():
        rows.append(dict(unit=u, method=k, db=f["b"] - tp.b, r5=float(G.n_ge(f, 5.0)) / tp.N5, r7=float(G.n_ge(f, 7.0)) / tp.N7))
    rows.append(dict(unit=u, method="band", db=1.645 * tp.b_sd, r5lo=tp.N5_lo / tp.N5, r5hi=tp.N5_hi / tp.N5, r7lo=tp.N7_lo / tp.N7, r7hi=tp.N7_hi / tp.N7))
x = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(x[x.method != "band"].pivot(index="unit", columns="method", values="db").reindex(US).round(2).to_string())
P.apply()
fig, ax = plt.subplots(1, 3, figsize=(6.9, 4.2), sharey=True, layout="constrained")
yy = {u: i for i, u in enumerate(US[::-1])}
bnd = x[x.method == "band"].set_index("unit")
for a in ax:
    P.darkgrid(a)
for u, i in yy.items():
    q = bnd.loc[u]
    ax[0].fill_betweenx([i - 0.38, i + 0.38], -q.db, q.db, color="0.55", alpha=0.3, lw=0, zorder=1)
    ax[1].fill_betweenx([i - 0.38, i + 0.38], q.r5lo, q.r5hi, color="0.55", alpha=0.3, lw=0, zorder=1)
    ax[2].fill_betweenx([i - 0.38, i + 0.38], q.r7lo, q.r7hi, color="0.55", alpha=0.3, lw=0, zorder=1)
for j, (k, col) in enumerate(METH):
    q = x[x.method == k]
    y = q.unit.map(yy).to_numpy() + (j - (len(METH) - 1) / 2) * 0.12
    for a, c in zip(ax, ("db", "r5", "r7")):
        a.plot(q[c], y, "o", ms=3, color=col, zorder=3, label=k if a is ax[0] else None)
ax[0].axvline(0, color="k", lw=0.8, zorder=2)
for a in ax[1:]:
    a.axvline(1, color="k", lw=0.8, zorder=2)
    a.set_xscale("log")
ax[0].set(xlabel="b − tapered b", xlim=(-0.4, 1.0))
ax[1].set(xlabel="N($M_\\mathrm{w}$ ≥ 5) / tapered", xlim=(0.45, 3.0))
ax[2].set(xlabel="N($M_\\mathrm{w}$ ≥ 7) / tapered", xlim=(0.2, 5))
for a, tk in ((ax[1], [0.5, 0.7, 1, 1.5, 2, 3]), (ax[2], [0.3, 0.5, 1, 2, 4])):
    a.set_xticks(tk, [f"{v:g}" for v in tk])
    a.xaxis.set_minor_formatter(plt.NullFormatter())
nm = lambda u: (U[u]["name"][0].upper() + U[u]["name"][1:]).replace("Interface, ", "")
ax[0].set_yticks(list(yy.values()), [("Interface, full margin" if u == "interface" else nm(u)) for u in yy], fontsize=5.8)
for a in ax:
    a.tick_params(length=0)
h, l = ax[0].get_legend_handles_labels()
h.append(plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.4))
l.append("Tapered fit, in use: 90 % range")
fig.legend(h, l, loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "stats", "fit_methods")
