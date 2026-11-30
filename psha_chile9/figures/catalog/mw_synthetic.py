"""Synthetic test of the regression methods: bias of the converted Mw on a Gutenberg-Richter population (b = 1) with
native = a + b m + N(0, sx) and reference = m + N(0, sy); every event paired, pairs above a floor on the measured
reference Mw, or on the true size. Bias = converted Mw minus (native - a) / b, mean over the populations. Ported from
psha_chile8 catalog/magnitude_check.py (synthetic, fig_synthetic)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from psha9.catalog import magnitude as G
from psha9.common import plots as P

SYN = {"a": 0.5, "b": 0.9, "sx": 0.20, "sy": 0.08, "floor": 5.3, "width": 0.1, "n": 200000, "rep": 20, "m0": 3.5}
X = np.round(np.arange(3.5, 6.51, 0.25), 2)
KREF = G.C["kref"]


def fit_fwd(x, y, sx, sy):
    """Mw on native, straight line, chi-square (Deming) regression with error ratio η = sy² / sx², stored in the form
    of fit_inv (psha_chile8 catalog/magnitude.py)."""
    eta = sy ** 2 / sx ** 2
    sxx, syy, sxy = np.var(x), np.var(y), np.cov(x, y, bias=True)[0, 1]
    b = (syy - eta * sxx + np.sqrt((syy - eta * sxx) ** 2 + 4 * eta * sxy ** 2)) / (2 * sxy)
    a = y.mean() - b * x.mean()
    return {"p": ((KREF - a) / b, 1 / b, 1 / b, KREF), "s": float(np.std(x - (KREF - a) / b - (y - KREF) / b)), "sy": float(sy)}


def synthetic(seed=0):
    a, b, sx, sy = SYN["a"], SYN["b"], SYN["sx"], SYN["sy"]
    eta = sy ** 2 / sx ** 2
    fw = lambda x, y, e: fit_fwd(x, y, 1.0, np.sqrt(e))
    meth = {"forward least squares": lambda x, y: fit_fwd(x, y, 1.0, 1e3),
            "forward orthogonal (η = 1)": lambda x, y: fw(x, y, 1.0),
            "forward chi-square, correct η": lambda x, y: fw(x, y, eta),
            "forward chi-square, η × 2": lambda x, y: fw(x, y, 2 * eta),
            "forward chi-square, η / 2": lambda x, y: fw(x, y, eta / 2),
            "inverse, plain": lambda x, y: G.fit_inv(y, x, 0.0),
            "inverse, slope corrected (ours)": lambda x, y: G.fit_inv(y, x, sy)}
    g = np.random.default_rng(seed)
    acc = {}
    for _ in range(SYN["rep"]):
        m = SYN["m0"] + g.exponential(1 / np.log(10), SYN["n"])
        x, y = a + b * m + g.normal(0, sx, len(m)), m + g.normal(0, sy, len(m))
        u = g.random(len(m))
        sel = {"every event paired": np.ones(len(m), bool),
               f"reference above Mw {SYN['floor']} (measured)": u < 1 / (1 + np.exp(-(y - SYN["floor"]) / SYN["width"])),
               f"reference above Mw {SYN['floor']} (true size)": u < 1 / (1 + np.exp(-(m - SYN["floor"]) / SYN["width"]))}
        for case, k in sel.items():
            for nm, f in meth.items():
                acc.setdefault(case, {}).setdefault(nm, []).append(G.conv(f(x[k], y[k]), X)[0] - (X - a) / b)
    return {c: {nm: np.mean(v, axis=0) for nm, v in d.items()} for c, d in acc.items()}


P.apply()
S = synthetic()
col = P.palette("tol_muted")
fig, ax = plt.subplots(1, len(S), figsize=(6.9, 2.3), sharey=True, layout="constrained")
for a, (case, d) in zip(ax, S.items()):
    for i, (nm, v) in enumerate(d.items()):
        a.plot(X, v, color=col[i], lw=1.6 if "inverse" in nm else 1.0, ls="--" if "η ×" in nm or "η /" in nm else "-", label=nm)
    a.axhline(0, color="0.3", lw=0.6)
    a.text(0.04, 0.96, case, transform=a.transAxes, va="top")
    a.set(xlabel="native magnitude", ylim=(-0.3, 0.6))
    print(case, {nm: round(float(np.abs(v[(X >= 4.5) & (X <= 6.0)]).max()), 3) for nm, v in d.items()})
ax[0].set_ylabel("converted Mw − true relation")
P.darkgrid(ax, minor=False)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4)
P.save(fig, "catalog", "mw_synthetic")
