"""Trial, not used (CAT_04 tasks 1, 2): mechanisms withheld, and the mechanism factor with the present band.

1. Events with a measured depth, a mechanism and a slab top within the band's reach are classified without their
   mechanism; the interface weight is scored against what the mechanism says (interface-like, misfit <= 1): Brier,
   log score, summed weight over the count, reliability; the setting chosen on six segments and scored on the seventh.
2. Mechanism factor: share of interface-like mechanisms near the slab top over their share outside the band
   (psha_chile8: within 5 km against beyond 15 km, best depths), with a bootstrap range.
"""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

C = K.C
c, g = K.load()
lim = K.limits()
nb = len(lim) - 1
lab = [f"{-lim[i + 1]:g}–{-lim[i]:g}° S" for i in range(nb)]
k = ((g.mw >= 4.45) & g.known & (c.depth_kind == "measured").to_numpy() & g.em.notna() & (g.top <= C.SI["top"] + 5)
     & ~g.sea & ~g.an & ~g.nonquake).to_numpy()
y = (g.em[k] <= 1).to_numpy(float)
blk = K.blocks(g.lat[k].to_numpy(), lim)
P = {}
for nm, s in K.SET.items():
    o, _ = C.classify(g, w=s["w"], fade=s["fade"], mech=False)
    P[nm] = o.a_interface.to_numpy()[k]
P["constant"] = np.full(k.sum(), y.mean())

rows = [{"setting": nm, "block": "all", "n": len(y), "thrusts": int(y.sum()), **K.scores(p, y)} for nm, p in P.items()]
for i in range(nb):
    t = blk == i
    rows += [{"setting": nm, "block": lab[i], "n": int(t.sum()), "thrusts": int(y[t].sum()), **K.scores(p[t], y[t])} for nm, p in P.items()]
T = pd.DataFrame(rows)
T.round(4).to_csv(K.OUT / "withheld_scores.csv", index=False)
cv = []
names = list(K.SET)
for i in range(nb):
    te, tr = blk == i, (blk != i) & (blk >= 0)
    j = names[int(np.argmin([np.mean((P[q][tr] - y[tr]) ** 2) for q in names]))]
    cv.append({"held_out": lab[i], "n": int(te.sum()), "chosen": j, "brier_chosen": np.mean((P[j][te] - y[te]) ** 2),
               "brier_w15": np.mean((P[K.REF][te] - y[te]) ** 2), "brier_constant": np.mean((y[tr].mean() - y[te]) ** 2)})
CV = pd.DataFrame(cv)
CV.round(4).to_csv(K.OUT / "withheld_cv.csv", index=False)

# reliability
e = np.r_[0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.0001]
rel = []
for nm in ("w10", "w12.5", "w15", "w15 fade"):
    p = P[nm]
    q = np.digitize(p, e) - 1
    for j in range(len(e) - 1):
        t = q == j
        if t.sum():
            rel.append({"setting": nm, "bin": f"{e[j]:g}–{min(e[j + 1], 1):g}", "n": int(t.sum()), "mean_weight": p[t].mean(), "observed": y[t].mean()})
R = pd.DataFrame(rel)
R.round(3).to_csv(K.OUT / "withheld_reliability.csv", index=False)

# mechanism factor
best = g.depth_src.isin(K.BEST).to_numpy()
d, top, em = g.d.to_numpy(), g.top.to_numpy(), g.em.to_numpy()
base = ((g.mw >= 4.45) & g.known & g.em.notna() & (g.top <= C.SI["top"]) & ~g.sea & ~g.an & ~g.nonquake).to_numpy()
rng = np.random.default_rng(1)


def factor(a, b):
    s_in, s_out = (em[a] <= 1).mean(), (em[b] <= 1).mean()
    bs = [(rng.choice(em[a], a.sum()) <= 1).mean() / max((rng.choice(em[b], b.sum()) <= 1).mean(), 1e-9) for _ in range(2000)]
    return s_in, s_out, s_in / s_out, *np.percentile(bs, [5, 95])


fr = []
for depths, q in (("best (GCCEL, EHB L1)", base & best), ("all measured", base & (c.depth_kind == "measured").to_numpy())):
    for core, w in ((5, 15), (5, 12.5), (5, 10), (15, 15)):
        a, b = q & (np.abs(d) <= core), q & (np.abs(d) > w)
        si, so, f, lo, hi = factor(a, b)
        fr.append({"depths": depths, "near": f"|d| <= {core}", "far": f"|d| > {w:g}", "n_near": int(a.sum()), "n_far": int(b.sum()),
                   "share_near": si, "share_far": so, "factor": f, "p05": lo, "p95": hi})
    for i in range(nb):
        t = K.blocks(g.lat.to_numpy(), lim) == i
        a, b = q & t & (np.abs(d) <= 5), q & t & (np.abs(d) > 15)
        if a.sum() >= 10 and b.sum() >= 10:
            si, so, f, lo, hi = factor(a, b)
            fr.append({"depths": depths, "near": "|d| <= 5", "far": "|d| > 15", "segment": lab[i], "n_near": int(a.sum()), "n_far": int(b.sum()),
                       "share_near": si, "share_far": so, "factor": f, "p05": lo, "p95": hi})
F = pd.DataFrame(fr)
F.round(3).to_csv(K.OUT / "mech_factor.csv", index=False)

# figure
fig, ax = plt.subplots(1, 3, figsize=(9.6, 2.9))
xs = [10, 12.5, 15]
for fd, ls in ((0.0, "-"), (5.0, "--")):
    v = [T[(T.block == "all") & (T.setting == (f"w{x:g}" + (" fade" if fd else "")))].brier.iloc[0] for x in xs]
    ax[0].plot(xs, v, "k", ls=ls, marker="o", ms=3, lw=1.5, label="all, " + ("short fade 55–65 km" if fd else "sharp end at 60 km"))
for i in range(nb):
    v = [T[(T.block == lab[i]) & (T.setting == f"w{x:g}")].brier.iloc[0] for x in xs]
    ax[0].plot(xs, v, lw=0.7, marker="o", ms=2, label=f"{lab[i]} ({int((blk == i).sum())})")
ax[0].axhline(T[(T.block == "all") & (T.setting == "constant")].brier.iloc[0], color="k", lw=0.7, ls=":", label="one constant weight")
ax[0].set(xlabel="band half-width (km)", ylabel="Brier score (lower is better)", xticks=xs)
ax[0].legend(frameon=False, fontsize=5, ncol=2)
for nm, col in (("w10", "#4682b4"), ("w12.5", "#2e8b57"), ("w15", "#c0141c"), ("w15 fade", "#999999")):
    r = R[R.setting == nm]
    ax[1].plot(r.mean_weight, r.observed, marker="o", ms=3, color=col, label=nm.replace("w", "± ").replace(" fade", " km, fade") + ("" if "fade" in nm else " km"))
ax[1].plot([0, 1], [0, 1], "k:", lw=0.7)
ax[1].set(xlabel="interface weight, mechanism withheld", ylabel="share interface-like mechanisms", xlim=(0, 1), ylim=(0, 1))
ax[1].legend(frameon=False, fontsize=6)
v = [T[(T.block == "all") & (T.setting == f"w{x:g}")].sum_ratio.iloc[0] for x in xs]
ax[2].plot(xs, v, "k", marker="o", ms=3)
ax[2].axhline(1, color="k", lw=0.7, ls=":")
ax[2].set(xlabel="band half-width (km)", ylabel="summed interface weight / thrust count", xticks=xs)
fig.tight_layout()
fig.savefig(K.OUT / "withheld.png", dpi=200, bbox_inches="tight")
pd.set_option("display.width", 250, "display.max_columns", 20)
print(T[T.block == "all"].round(3).to_string(index=False))
print(CV.round(3).to_string(index=False))
print(R.round(2).to_string(index=False))
print(F.round(2).to_string(index=False))
