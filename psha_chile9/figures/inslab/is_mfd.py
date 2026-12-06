"""In-slab sources against the catalogue (topic 58 W: psha9 inslab/figs.py mfds, the IS run's check figure, at page width
in the house style): per sub-class the catalogue as cumulative rates per 0.1 bin (each bin over its own completeness
period, magnitude-error weights), the rates of each completeness period as dots, and the source lists of the run
(tapered and cut at Mmax, the (a, b) 5-95 % range), through psha9.inslab.common (read only) on the runs the IS run of
config/fig.yaml read."""
import matplotlib.pyplot as plt
import numpy as np

from is_common import SUB, C, R

from psha9.common import plots as P
from psha9.stats import gr as G

F = {(c, sh): C.fit(R, c, sh) for c in SUB for sh in ("taper", "trunc")}
d = C.catalogue(R, 4.45)
te = d.attrs["te"]
s = F[(next(iter(SUB)), "taper")]["row0"].steps
tb = sorted([(float(m), int(y)) for m, y in (x.split(" from ") for x in s.split(", "))], key=lambda q: -q[1])
per = [(m, y, te if i == 0 else tb[i - 1][1]) for i, (m, y) in enumerate(tb)]
mw, t = d.mw.to_numpy(), d.t.to_numpy()
PC = P.SERIES[:5]
P.apply()
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.7), sharey=True, layout="constrained")
for ax, c in zip(axs, SUB):
    P.darkgrid(ax)
    w = d["W_" + c].to_numpy() * G.magw(d.mw_sigma.fillna(0).to_numpy(), F[(c, "taper")]["b"])
    mb = np.round(np.arange(5.0, mw[w > 0].max() + 0.05, 0.1), 1)
    yc = np.array([min(y for m, y in tb if x >= m - 1e-6) for x in mb])
    kb = np.rint((mw - 5.0) / 0.1).astype(int)
    r = np.array([w[(kb == i) & (t >= y)].sum() / (te - y) for i, y in enumerate(yc)])
    cum = np.cumsum(r[::-1])[::-1]
    ax.step(mb, np.where(cum > 0, cum, np.nan), where="mid", color="0.35", lw=1.0, zorder=4)
    for i, (mc, y0, y1) in enumerate(per):
        k = (t >= y0) & (t < y1) & (mw >= mc - 1e-6) & (w > 0)
        if not k.any():
            continue
        m = np.round(np.arange(mc, mw[k].max() + 0.05, 0.1), 1)
        n = np.array([w[k][mw[k] >= x - 1e-6].sum() for x in m]) / (y1 - y0)
        ax.plot(m, n, "o", ms=2.2, color=PC[i % 5], mec="white", mew=0.25, zorder=3)
    cc = C.mfd(F[(c, "taper")])[0]
    lo, hi = (np.cumsum(C.mfd(C.ab_variant(F[(c, "taper")], ab))[1][::-1])[::-1] for ab in ("p05", "p95"))
    ax.fill_between(cc - C.DM / 2, lo, hi, color="0.4", alpha=0.25, lw=0, zorder=2)
    for sh, ls in (("taper", "-"), ("trunc", (0, (3, 2)))):
        cc, nn = C.mfd(F[(c, sh)])
        y = np.cumsum(nn[::-1])[::-1]
        ax.plot(cc - C.DM / 2, y, color="k", lw=1.0, ls=ls, zorder=5)
    q = F[(c, "taper")]
    ax.text(0.96, 0.96, f"{SUB[c]}\n$b$ = {q['b']:.2f}, $M_\\mathrm{{max}}$ {q['mmax_bin']:.1f}", transform=ax.transAxes, ha="right", va="top", fontsize=6)
    ax.set(yscale="log", ylim=(1e-5, 60), xlim=(4.9, 9.1))
    ax.set_xlabel(r"$M_\mathrm{w}$")
axs[0].set_ylabel("Annual rate")
h = [plt.Line2D([], [], color="0.35", lw=1.0, label="Catalogue")] + [plt.Line2D([], [], ls="", marker="o", ms=3, color=PC[i % 5], label=f"{y0:.0f}–{min(y1, 2026):.0f}")
                                                                    for i, (mc, y0, y1) in enumerate(per)]
h += [plt.Line2D([], [], color="k", lw=1.0, label="Tapered"), plt.Line2D([], [], color="k", lw=1.0, ls=(0, (3, 2)), label="Cut at $M_\\mathrm{max}$"),
      plt.Rectangle((0, 0), 1, 1, color="0.4", alpha=0.25, label="(a, b) 5–95 %")]
fig.legend(handles=h, loc="outside lower center", ncol=6, fontsize=6, frameon=False, handlelength=1.6)
P.save(fig, "inslab", "is_mfd")
