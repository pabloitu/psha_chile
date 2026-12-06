"""Trial, not used: the GEM hybrid MFD (pagani_etal_2021 p. 230, 235; oq-mbtk openquake/mbt/tools/mfd.py,
get_dt_gaussian and merge) on our interface units. Per unit: a truncated GR from the catalogue (Weichert, as stats-06;
nearest-neighbour declustered as GEM, and the full catalogue for comparison); a characteristic part, a Gaussian on
Mchar = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1) with sigma 0.286, cut at +-2 sigma, carrying the whole
budget chi mu A v; the two joined at the first bin where the characteristic rate is higher (GR below, characteristic
above); the list cut at Mchar + 0.5 sigma. Writes gem.csv, gem_mfd_chi08.png, gem_record.png."""
from multiprocessing import Pool
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import chi2, poisson, truncnorm

from psha9.stats import figs as FG
from psha9.stats import geodetic as Q
from psha9.stats import gr as G
from psha9.stats import run as R

OUT = Path(__file__).parent
SA, SB, SD = 4.441, 0.846, 0.286
C = np.round(np.arange(5.0, 10.5 + 1e-6, 0.1), 1)
Q.setup(Q.ROOT / "runs" / "stats" / Q.X["base"])
A = Q.area(Q.ROOT / "runs" / "data" / "data-08")[0]


def hybrid(f, g, mc):
    """Rates on C of the GEM hybrid for one scalar truncated GR fit f, budget g and characteristic magnitude mc."""
    gr = np.zeros(C.size)
    c, n = Q.mlist(f)
    gr[np.searchsorted(C, c - 1e-6)] = n
    k = (C >= mc - 2 * SD - 1e-6) & (C <= mc + 2 * SD + 1e-6)
    w = truncnorm.pdf(C[k], -2, 2, loc=mc, scale=SD)
    ch = np.zeros(C.size)
    ch[k] = g * w / (w * G.moment(C[k])).sum()
    i = np.nonzero(k & (ch > gr))[0]
    h = gr.copy()
    if i.size:
        h[i[0]:] = ch[i[0]:]
        mx = C[i[0]]
    else:
        mx = np.nan
    h[C > mc + 0.5 * SD + 1e-6] = 0.0
    return h, gr, ch, mx


def expected(h, f, m, y0):
    """Expected and observed (weighted) counts at and above m in the record: completeness years of the unit's table."""
    T, n = on_c(f["T"]), on_c(f["cnt"])
    T[(T == 0) & (C > 7.0)] = Q.TE - y0
    k = C >= m - 1e-6
    return float(n[k].sum()), float((h[k] * T[k]).sum()), T


def on_c(v):
    """A per-bin array of the fit (on G.centres()) moved onto C."""
    o = np.zeros(C.size)
    gc = np.round(G.centres(), 1)
    for i, c in enumerate(C):
        j = np.nonzero(np.isclose(gc, c))[0]
        if j.size and j[0] < v.size:
            o[i] = v[j[0]]
    return o


def lnl(h, f, y0):
    _, _, T = expected(h, f, 5.0, y0)
    n = on_c(f["cnt"])
    lam = h * T
    u = T > 0
    if np.any((lam[u] <= 0) & (n[u] > 0)):
        return -np.inf
    k = u & (lam > 0)
    return float((n[k] * np.log(lam[k])).sum() - lam[u].sum())


def job(a):
    return a, Q.fit_all(a)[1]


if __name__ == "__main__":
    js = [("nn", Q.F["pad"], "trunc", Q.F["nboot"], False), ("full", Q.F["pad"], "trunc", Q.F["nboot"], False),
          ("nn", Q.F["pad"], "trunc", Q.F["nboot"], True), ("full", Q.F["pad"], "trunc", Q.F["nboot"], True)]
    with Pool(4) as p:
        Fx = {a[:1] + a[-1:]: v for a, v in p.map(job, js)}
    rows, keep = [], {}
    for cat in ("nn", "full"):
        fx, ev = Fx[(cat, False)], Fx[(cat, True)]
        rec = fx
        for u in Q.X["units"]:
            f, s = fx[u], Q.scalar(fx[u])
            reps = Q.replicates(f)
            mb, mbe = np.array([Q.mdot(r) for r in reps]), np.array([Q.mdot(r) for r in Q.replicates(ev[u])])
            phi = max(1.0, np.var(np.log(mb)) / np.var(np.log(mbe)))
            y0 = min(y for _, y in R.table_of(Q.U[u], Q.TT))
            mc = SA + SB * np.log10(A[(u, 50.0)])
            gr0 = hybrid(s, 1.0, mc)[1]
            l0 = lnl(gr0, f, y0)
            for chi in Q.X["chi"]:
                g = Q.budget(A[(u, 50.0)], chi)
                h, gr, ch, mx = hybrid(s, g, mc)
                hb = np.array([hybrid(r, g, mc)[0] for r in reps])
                lr = 2 * (l0 - lnl(h, f, y0))
                o = dict(catalogue=cat, unit=u, chi=chi, b=s["b"], rate_mlo=s["rate"], mmax_gr=round(s["mmax"] - 0.05, 1), mchar=mc,
                         m_join=mx, m_top=C[h > 0].max(), budget=g, mdot=float((h * G.moment(C)).sum()), mdot_gr=Q.mdot(s),
                         LR=lr, phi=phi, p_cluster=chi2.sf(max(lr, 0) / phi, 1))
                o["moment_ratio"] = o["mdot"] / g
                for m in (7.5, 8.0, 8.5, 9.0):
                    o[f"T{m*10:.0f}"] = 1 / h[C >= m - 1e-6].sum() if h[C >= m - 1e-6].sum() > 0 else np.inf
                    q = hb[:, C >= m - 1e-6].sum(1)
                    o[f"T{m*10:.0f}_lo"], o[f"T{m*10:.0f}_hi"] = (1 / np.percentile(q, 95), 1 / np.percentile(q, 5)) if q.max() > 0 else (np.inf, np.inf)
                for m in (7.5, 8.5):
                    ob, ex, _ = expected(h, rec[u], m, y0)
                    _, exg, _ = expected(gr0 * 0 + hybrid(s, g, mc)[1], rec[u], m, y0)
                    o |= {f"n{m*10:.0f}_obs": ob, f"n{m*10:.0f}_hyb": ex, f"n{m*10:.0f}_gr": exg,
                          f"p{m*10:.0f}_fewer": poisson.cdf(round(ob), ex), f"p{m*10:.0f}_more": poisson.sf(round(ob) - 1, ex)}
                rows.append(o)
                if chi == 0.8:
                    keep[(cat, u)] = (h, gr, ch, hb, rec[u])
    x = pd.DataFrame(rows)
    x.round(5).to_csv(OUT / "gem.csv", index=False)
    pd.set_option("display.width", 300, "display.max_columns", 60)
    q = x[x.chi == 0.8]
    print(q[["catalogue", "unit", "b", "mmax_gr", "mchar", "m_join", "m_top", "moment_ratio", "T75", "T85", "T90", "n75_obs", "n75_hyb", "n75_gr",
             "n85_obs", "n85_hyb", "n85_gr", "p85_fewer", "p85_more", "LR", "phi", "p_cluster"]].round(3).to_string(index=False))
    segs = [f"seg{i}" for i in range(1, 8)]
    for cat in ("nn", "full"):
        for chi in Q.X["chi"]:
            z = x[(x.catalogue == cat) & (x.chi == chi) & x.unit.isin(segs)]
            m = x[(x.catalogue == cat) & (x.chi == chi) & (x.unit == "interface")].iloc[0]
            print(cat, chi, "segments summed: n75", round(z.n75_obs.sum(), 1), round(z.n75_hyb.sum(), 1), "P", round(poisson.cdf(round(z.n75_obs.sum()), z.n75_hyb.sum()), 3),
                  "| n85", round(z.n85_obs.sum(), 1), round(z.n85_hyb.sum(), 1), "P", round(poisson.cdf(round(z.n85_obs.sum()), z.n85_hyb.sum()), 3),
                  "| margin n75", round(m.n75_obs, 1), round(m.n75_hyb, 1), "n85", round(m.n85_obs, 1), round(m.n85_hyb, 1), "| moment segs/budget", round(z.mdot.sum() / z.budget.sum(), 2))

    # MFD figure
    FG.rc()
    us = FG.SEGS
    fig, ax = plt.subplots(3, 3, figsize=(6.9, 6.2), sharex=True, sharey=True)
    e = C - 0.05
    cu = lambda r: np.cumsum(r[..., ::-1], -1)[..., ::-1]
    z = lambda v: np.where(v > 0, v, np.nan)
    tot = {}
    for a, u in zip(ax.ravel(), us):
        h, gr, ch, hb, rec = keep[("nn", u)]
        lo, hi = np.percentile(cu(hb), [2.5, 97.5], axis=0)
        a.fill_between(e, z(lo), z(hi), step="post", color=Q.COL["H"], alpha=0.18, lw=0)
        a.step(e, z(cu(gr)), where="post", color="0.15", lw=0.8)
        a.step(e, z(cu(ch)), where="post", color="#dd8452", lw=0.7, ls=(0, (2, 1.5)))
        a.step(e, z(cu(h)), where="post", color=Q.COL["H"], lw=1.0)
        hf = keep[("full", u)][0]
        a.step(e, z(cu(hf)), where="post", color=Q.COL["H"], lw=0.6, ls=(0, (4, 2)))
        mo, ob = Q.observed(rec)
        a.plot(mo - 0.05, ob, "o", ms=2.3, color=FG.color(Q.U[u]), mec="white", mew=0.3, zorder=4)
        r = x[(x.catalogue == "nn") & (x.unit == u) & (x.chi == 0.8)].iloc[0]
        nm = Q.U[u]["name"]
        a.text(0.96, 0.96, f"{nm[0].upper() + nm[1:]}\n$M_\\mathrm{{char}}$ {r.mchar:.2f}, joined at {r.m_join:.1f}", transform=a.transAxes, ha="right", va="top", fontsize=5.3)
        tot[u] = (h, hf)
    a = ax.ravel()[-1]
    a.step(e, z(cu(tot["interface"][0])), where="post", color=Q.COL["H"], lw=1.0)
    a.step(e, z(cu(sum(tot[u][0] for u in us[1:]))), where="post", color=Q.COL["H"], lw=1.0, ls=(0, (3, 1.5)))
    a.text(0.96, 0.96, "Hybrid, nearest neighbour:\nmargin (solid), seven segments summed (dashed)", transform=a.transAxes, ha="right", va="top", fontsize=5.3)
    ax[0, 0].set(yscale="log", ylim=(1e-4, 100), xlim=(4.9, 10.0))
    for a in ax[:, 0]:
        a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
    for a in ax[-1]:
        a.set_xlabel("$M_\\mathrm{w}$")
    hs = [plt.Line2D([], [], color="0.15", lw=0.8), plt.Line2D([], [], color="#dd8452", ls=(0, (2, 1.5))), plt.Line2D([], [], color=Q.COL["H"]),
          plt.Line2D([], [], color=Q.COL["H"], lw=0.6, ls=(0, (4, 2))), plt.Line2D([], [], ls="", marker="o", ms=2.5, color=FG.color(Q.U["interface"]), mec="white")]
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.legend(hs, ["Truncated GR, nearest neighbour", "Characteristic, $\\chi$ 0.8", "GEM hybrid (95 % band)", "GEM hybrid on the full catalogue",
                    "Observed (full catalogue)"], loc="lower center", ncol=3, frameon=False, fontsize=6)
    FG.save(fig, OUT / "gem_mfd_chi08.png")

    # record figure
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 2.5))
    lab = ["Margin" if u == "interface" else u for u in us] + ["Seven\nsummed"]
    for a, m in zip(axs, (7.5, 8.5)):
        q = x[(x.chi == 0.8)]
        ob = [q[(q.catalogue == "nn") & (q.unit == u)].iloc[0][f"n{m*10:.0f}_obs"] for u in us]
        hn = [q[(q.catalogue == "nn") & (q.unit == u)].iloc[0][f"n{m*10:.0f}_hyb"] for u in us]
        hf = [q[(q.catalogue == "full") & (q.unit == u)].iloc[0][f"n{m*10:.0f}_hyb"] for u in us]
        ob, hn, hf = ob + [sum(ob[1:])], hn + [sum(hn[1:])], hf + [sum(hf[1:])]
        i = np.arange(len(lab))
        a.bar(i - 0.27, ob, 0.25, color="0.55", label="Observed")
        a.bar(i, hn, 0.25, color=Q.COL["H"], label="GEM hybrid, nearest neighbour")
        a.bar(i + 0.27, hf, 0.25, color=Q.COL["H"], alpha=0.45, label="GEM hybrid, full catalogue")
        lo, hi = poisson.ppf(0.025, hn), poisson.ppf(0.975, hn)
        a.errorbar(i, hn, yerr=[np.subtract(hn, lo).clip(0), np.subtract(hi, hn)], fmt="none", color="k", lw=0.5)
        a.axvline(len(us) - 0.5, color="0.3", lw=0.5)
        a.set_xticks(i, lab, fontsize=5)
        a.set_title(f"$M_\\mathrm{{w}} \\geq {m}$ since {1830 if m == 7.5 else 1550}, $\\chi$ 0.8 (bars: Poisson 95 %)", fontsize=6)
    axs[0].legend(frameon=False, fontsize=5, loc="upper left")
    fig.tight_layout()
    FG.save(fig, OUT / "gem_record.png")
