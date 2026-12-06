"""Interface MFDs per source (topic 59 I: psha9 interface/figs.py mfds, the IF run's check figure, at page width in the
house style): for the full margin and the seven segments north to south, the seismic fit of the full catalogue on the
observed rates (tapered, maximum likelihood, the (a, b) 5-95 % range, the line cut at Mmax where the run has it, the
completeness steps), and below it the rate branches of the tree as weighted means: seismic, moment-constrained (chi
0.8; the chi 0.7-0.9 range where the run keeps those lists as tornado rows) and the tree mean. Rates from the run's
NRML files; observed rates from the STATS run. Two blues: full margin and segments (Pablo, 30 Nov)."""
import matplotlib.pyplot as plt
import numpy as np

from if_common import BLUE, GEO, UNITS, branches, cum, fit, mfd, names, observed

from psha9.common import plots as P

br = branches()
MF = {f: mfd(f) for f in br.file}
E = np.round(np.arange(5.0, 10.5 + 1e-9, 0.1), 2) - 0.05
NAME = names()
nan = lambda y: np.where(y > 0, y, np.nan)


def curve(b, u):
    c, n = MF[b.file][u]
    return cum(c, n, E)


def mean(sel, u):
    q = br[sel]
    w = q.weight.to_numpy() if q.weight.sum() > 0 else np.ones(len(q))
    return sum(wi * curve(b, u) for wi, b in zip(w, q.itertuples())) / w.sum()


P.apply()
fig, ax = plt.subplots(4, 4, figsize=(6.9, 7.6), sharex=True, layout="constrained")
fig.get_layout_engine().set(h_pad=0.02, w_pad=0.02, hspace=0.02, wspace=0.02)
for j, u in enumerate(UNITS):
    g = "margin" if u == "interface" else "seg"
    col = BLUE[g]
    a, b2 = ax[2 * (j // 4), j % 4], ax[2 * (j // 4) + 1, j % 4]
    geo = br.geometry == g
    tr = geo & br.tree
    r = fit(u)
    m, o = observed(u)
    top = 3 * o.max()
    k = tr & (br.convention == "full") & (br.rate == "seis") & (br.b_option == "own")
    y = {q: curve(br[k & (br.ab == q)].iloc[0], u) for q in ("p05", "ml", "p95")}
    P.darkgrid(a)
    a.fill_between(E, nan(np.minimum(y["p05"], y["p95"])), nan(np.maximum(y["p05"], y["p95"])), color="0.3", alpha=0.18, lw=0)
    a.plot(E, nan(y["ml"]), color="k", lw=1.0)
    t = geo & (br["shape"] == "trunc") & (br.b_option == "own") & (br.convention == "full") & (br.rate == "seis") & (br.ab == "ml")
    if t.any():
        a.plot(E, nan(curve(br[t].iloc[0], u)), color="k", lw=0.7, ls=(0, (3, 2)))
    a.plot(m, o, "o", ms=2.2, color=col, mec="white", mew=0.3, zorder=3)
    for q in r.steps.split(", "):
        mf_, yy = q.split(" from ")
        a.axvline(float(mf_) - 0.05, color="0.45", lw=0.4, ls=(0, (2, 2)), zorder=1)
        a.text(float(mf_) - 0.02, 0.985, yy, transform=a.get_xaxis_transform(), fontsize=4.5, color="0.35", va="top", rotation=90)
    a.text(0.04, 0.04, f"{NAME[u]}\n$b$ = {r.b:.2f} ± {r.b_sd:.2f}, $M_\\mathrm{{max}}$ {r.mmax:.1f}", transform=a.transAxes, ha="left", va="bottom", fontsize=5.5)
    P.darkgrid(b2)
    b2.plot(E, nan(mean(tr & (br.rate == "seis"), u)), color=col, lw=1.0)
    ys = {q: mean(geo & (br.rate == q) & (br.convention == "full") & (br.b_option == "own"), u) for q in ("geo07", "geo08", "geo09") if (geo & (br.rate == q)).any()}
    if "geo07" in ys and "geo09" in ys:
        b2.fill_between(E, nan(ys["geo07"]), nan(ys["geo09"]), color=GEO, alpha=0.3, lw=0)
    b2.plot(E, nan(ys["geo08"]), color=GEO, lw=1.0)
    b2.plot(E, nan(mean(tr, u)), color="k", lw=1.3)
    b2.plot(m, o, "o", ms=2.2, color="0.55", mec="white", mew=0.3, zorder=3)
    for q in (a, b2):
        q.set(yscale="log", ylim=(1e-5, top), xlim=(5.0, 10.0), xticks=[5, 6, 7, 8, 9, 10])
        q.tick_params(labelsize=5.5, length=0)
for q in ax[:, 0]:
    q.set_ylabel("Annual rate", fontsize=6.5)
for q in ax[-1]:
    q.set_xlabel(r"$M_\mathrm{w}$", fontsize=6.5)
for i, t in ((0, "Seismic fit"), (1, "Rate branches"), (2, "Seismic fit"), (3, "Rate branches")):
    ax[i, 0].text(-0.36, 0.5, t, transform=ax[i, 0].transAxes, rotation=90, ha="center", va="center", fontsize=6.5)
h = [plt.Line2D([], [], ls="", marker="o", ms=3.2, color=BLUE["margin"], mec="white", label="Observed, full margin"),
     plt.Line2D([], [], ls="", marker="o", ms=3.2, color=BLUE["seg"], mec="white", label="Observed, segments"),
     plt.Line2D([], [], color="k", lw=1.0, label="Tapered fit"), plt.Rectangle((0, 0), 1, 1, color="0.3", alpha=0.18, label="(a, b) 5–95 %"),
     plt.Line2D([], [], color="k", lw=0.7, ls=(0, (3, 2)), label="Cut at $M_\\mathrm{max}$"),
     plt.Line2D([], [], color=BLUE["margin"], lw=1.0, label="Seismic branches, full margin"), plt.Line2D([], [], color=BLUE["seg"], lw=1.0, label="Seismic branches, segments"), plt.Line2D([], [], color=GEO, lw=1.0, label="Moment-constrained, χ 0.8"),
     plt.Rectangle((0, 0), 1, 1, color=GEO, alpha=0.3, label="χ 0.7–0.9"), plt.Line2D([], [], color="k", lw=1.3, label="Tree mean"),
     plt.Line2D([], [], color="0.45", lw=0.4, ls=(0, (2, 2)), label="Completeness year")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=5.5, frameon=False, handlelength=1.8, columnspacing=1.0)
P.save(fig, "interface", "if_mfds")
print({u: f"{fit(u).b:.2f}" for u in UNITS})
