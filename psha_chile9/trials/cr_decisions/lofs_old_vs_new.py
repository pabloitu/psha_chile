"""Trial, not used: the LOFS region of cr-13 drawn as the psha_chile8 presentation figures (overnight/figs_present.py):
cumulative rates, observed with Poisson 68 % bounds, one panel per method, the model total (faults + background)
per psi as the median over the scaling laws with the min-max band. Beside them, grey, the run-14 cells of
psha_chile8 (15 km, f 1.0 / 1.2; LOFS alone, SHERIFS background share BG_1 / BG_2) and the old regional fit."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, figs as G, join as J, multifault as MF  # noqa: E402

RUN = C.ROOT / "runs/crustal/cr-13"
OLD = Path("/data/PyCharmProjects/psha_chile/psha_chile8/drafts/crustal/overnight")
OUT = Path(__file__).with_suffix(".png")
G.apply(size=10)
plt, darkgrid, SERIES = G.plt, G.darkgrid, G.SERIES
cum = lambda v: np.cumsum(np.asarray(v)[::-1])[::-1]
m = C.CENTRES
R = G.Run(RUN)
t = pd.read_csv(R.tab / "mf_branches.csv")
z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
fit = R.ft[("lofs", "taper")]
obs, T, cnt = J.observed(R.d, "lofs", R.b["lofs"], R.T)
sA = R.srcs["A"]
inreg = J.unit_masks(sA)["lofs"] & ~sA.fid.isin(set(z["lofs_fid"])).to_numpy()
bgc = J.model_bg(fit, None, "lofs")
MF_ = C.CFG["multifault"]
ref = (t.thickness == MF_["thickness"][0]) & (t.jump == MF_["jump"]) & t.coulomb

# observed cumulative with Poisson 68 % bounds (as the old figure: counts and their durations)
cm = cum(obs)
var = cum(np.where(T > 0, cnt / np.where(T > 0, T, 1) ** 2, 0))
ok = (m >= 4.95) & (m <= 6.25) & (cm > 0)
n = cm[ok] ** 2 / var[ok]
olo = cm[ok] / n * stats.chi2.ppf(0.16, 2 * n) / 2
ohi = cm[ok] / n * stats.chi2.ppf(0.84, 2 * n + 2) / 2


def total(name, psi):
    j = [i for i, (p, zz, k) in enumerate(G.F.BR) if p == psi]
    oth = J.on_centres(R.rates["A"][inreg][:, j].mean(axis=1).sum(axis=0))
    return J.on_centres(z[name].sum(axis=0)) + oth + bgc


# the old study: run 14 (no class cap), the regional fit recovered from the csv ratios (truncated GR)
so = pd.read_csv(OLD / "run14_nocap_sherifs.csv")
sz = np.load(OLD / "run14_nocap_sherifs.npz")
uo = pd.read_csv(OLD / "run14_nocap_u3.csv")
uz = np.load(OLD / "run14_nocap_u3.npz")
mags = np.round(6.0 + C.DM * np.arange(40), 2)
old = lambda v: J.on_centres(MF.on_fault_grid(mags, np.asarray(v, float)))
r = so.iloc[0]
c0 = cum(sz[f"{r.z}|{r.f}|{r.set}|{r.scl}|{r.bg}"].sum(1))
pts = {6.0: c0[0] / r.r6, 7.0: c0[10] / r.r7, 7.5: c0[15] / r.n75r, 7.7: c0[17] / r.n77r}
nge = lambda p, M: p[0] * (10 ** (-p[1] * (M - 6)) - 10 ** (-p[1] * (p[2] - 6))) / (1 - 10 ** (-p[1] * (p[2] - 6)))
p = least_squares(lambda p: [np.log(nge(p, M) / v) for M, v in pts.items()], [0.08, 1.0, 8.0]).x
inc_old = np.array([nge(p, x - 0.05) - nge(p, x + 0.05) if x + 0.05 <= p[2] else 0.0 for x in mags])
fon = np.interp(mags, [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 10], list(C.CFG["multifault"]["sherifs"]["bg_shares"]) + [1.0])
fit_old = np.array([nge(p, x - 0.05) if x - 0.05 < p[2] else 0.0 for x in m])


def old_cells(method):
    out = {}
    for f in (1.0, 1.2):
        if method == "sherifs":
            d = so[(so.z == 15.0) & (so.f == f)]
            cs = [old(sz[f"{q.z}|{q.f}|{q.set}|{q.scl}|{q.bg}"].sum(1)) for q in d.itertuples()]
        else:
            d = uo[(uo.z == 15.0) & (uo.f == f) & (uo.bg == "BG_1")]
            cs = [old(uz[f"UCERF3 Coulomb|{q.z}|{q.f}|{q.msr}|nan|{q.bg}"] + inc_old * (1 - fon)) for q in d.itertuples()]
        out[f] = np.median([cum(v) for v in cs], axis=0)
    return out


fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.2), layout="constrained", sharey=True)
for ax, me, title in zip(axs, ("sherifs", "u3"), ("SHERIFS (original code)", "UCERF3 form")):
    ax.errorbar(m[ok], cm[ok], yerr=[cm[ok] - olo, ohi - cm[ok]], fmt="o", ms=4, mfc="0.2", mec="white", mew=0.5,
                ecolor="0.2", elinewidth=0.8, capsize=0, zorder=6, label="observed, LOFS region (Poisson 68 %)")
    ax.plot(m, cum(fit), color="0.55", lw=2.2, zorder=3, label="regional fit (STATS, cat-23)")
    for col, psi in zip(SERIES, C.FM["psi"]):
        d = t[ref & (t.method == me) & (t.psi == psi)]
        cs = np.array([cum(total(q["name"], psi)) for _, q in d.iterrows()])
        y = np.median(cs, 0)
        k = y > 1e-6
        ax.fill_between(m[k], np.maximum(cs.min(0)[k], 1e-6), cs.max(0)[k], color=col, alpha=0.18, lw=0, zorder=3)
        ax.plot(m[k], y[k], color=col, lw=2, zorder=5, label=f"cr-13, ψ {psi:g}: LOFS + 22 other faults, background cut at 6")
    ax.plot(m[m >= 5.95], fit_old[m >= 5.95], color="0.3", lw=1.0, ls=":", zorder=4, label="psha_chile8 regional fit (south of 37.9° S)")
    for f, ls in zip((1.0, 1.2), ("--", "-.")):
        y = old_cells(me)[f]
        k = (y > 1e-6) & (m >= 5.95)
        ax.plot(m[k], y[k], color="0.3", lw=1.3, ls=ls, zorder=4, label=f"psha_chile8 run 14, 15 km, f {f:g}: LOFS alone + SHERIFS background share")
    for M, yv, lab in ((7.7, 1 / (R.te - 1830), "1960, Mw 7.7"),):
        ax.plot(M, yv, "*", ms=11, color=SERIES[3], mec="white", mew=0.6, zorder=8)
        ax.text(M + 0.05, yv * 1.5, lab, fontsize=7, va="center", color="0.2")
    ax.set_yscale("log")
    ax.set_xlim(4.9, 8.3)
    ax.set_ylim(3e-4, 2)
    darkgrid(ax)
    ax.set_xlabel("Mw")
    ax.set_title(title, fontsize=10, loc="left")
axs[0].set_ylabel("rate of Mw ≥ M (per year)")
axs[0].legend(fontsize=6, frameon=False, loc="lower left")
fig.suptitle("Liquiñe–Ofqui region: cr-13 against the psha_chile8 LOFS study (run 14), both as faults + background", x=0.01, ha="left")
fig.savefig(OUT, dpi=150)
print("old fit: N6 %.4f b %.3f mmax %.2f" % tuple(p))
print(OUT)
