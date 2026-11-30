"""Acceptance tests of the Mw (D-MAG-12) on the earthquakes of the 17g domain: b over the fit floors (full and
declustered, from 1976 and from 2011), the declustered rate of Mw >= 5.0 and 5.5 per period over its mean, observed
Mw >= 7 and 6.5-7 counts from 1976 against the prediction of a fit on 5.0-6.5 (and 5.3-6.5) with the 95 % Poisson
band, and the events per 0.1 bin (no comb or heap); a second figure, each scale converted minus the regional Mw.
Ported from the CAT check figure (psha9 catalog/figs.py, acceptance and fig_acceptance)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import NAME, build  # noqa: E402

from psha9.catalog.figs import K, acceptance, regional  # noqa: E402
from psha9.common import plots as P  # noqa: E402

P.apply()
c, M, F, R, e = build()
q = c[c.in_domain_17g]
T, show, B, rate, big, hb, H = acceptance(q)
reg = regional(M, F, e)
col = P.palette("tol_muted")
fig, ax = plt.subplots(1, 4, figsize=(6.9, 1.9), layout="constrained")
for i, (k, b) in enumerate(B.items()):
    ax[0].plot(show, b, color=col[i], lw=1.0, ls="--" if "declustered" in k else "-", label=k.replace(" on,", "–,"))
ax[0].axvspan(*K["floors"], color="#f2c14e", alpha=0.3, lw=0, zorder=0)
ax[0].set(xlabel="lowest magnitude fitted", ylabel="b (Aki)")
ax[0].legend(fontsize=4.5, loc="upper left")
P_ = K["periods"]
x = np.arange(len(P_))
for j, (m, (r, n)) in enumerate(rate.items()):
    ax[1].bar(x + 0.38 * j - 0.19, r / r.mean(), 0.36, color=col[j], label=f"Mw ≥ {m}")
ax[1].axhspan(1 - K["rate_tol"], 1 + K["rate_tol"], color="#f2c14e", alpha=0.3, lw=0, zorder=0)
ax[1].set_xticks(x, [f"{a}–{str(b - 1)[2:]}" if b < 2090 else f"{a}–" for a, b in P_], fontsize=4.5)
ax[1].set(ylabel="declustered rate / mean")
ax[1].legend(fontsize=4.5, loc="lower left")
for j, ((lo, k), (obs, pred, a, z)) in enumerate(big.items()):
    ax[2].errorbar(j, obs, yerr=[[obs - a], [z - obs]], fmt="o", color="0.15", ms=2.5, lw=0.8)
    ax[2].plot(j, pred, "D", color="#c0141c", ms=3)
ax[2].set_xticks(range(len(big)), [f"{k.replace('N ', '').replace('>=', '≥')}\nfrom {lo}" for lo, k in big], fontsize=4.5)
ax[2].set(ylabel="events from 1976")
ax[2].plot([], [], "o", color="0.15", ms=2.5, label="observed, 95 %")
ax[2].plot([], [], "D", color="#c0141c", ms=3, label="predicted")
ax[2].legend(fontsize=4.5, loc="upper right")
for i, (k, n) in enumerate(H.items()):
    ax[3].plot(hb, n, marker="o", ms=1.5, lw=0.8, color=col[i], label=k)
ax[3].set_yscale("log")
ax[3].set(xlabel="Mw (0.1 bins)", ylabel="events")
ax[3].legend(fontsize=4.5, loc="lower left")
P.darkgrid(ax, minor=False)
P.save(fig, "catalog", "mw_acceptance")
fig, a = plt.subplots(figsize=(3.3, 2.1), layout="constrained")
for i, (sc, g) in enumerate(reg.groupby("subset", sort=False)):
    a.plot(g.lo + 0.125, g.value, marker="o", ms=2.5, lw=1.0, color=col[i], label=NAME.get(sc, sc))
a.axhspan(-K["reg_tol"], K["reg_tol"], color="#f2c14e", alpha=0.3, lw=0, zorder=0)
a.axhline(0, color="0.3", lw=0.5)
a.set(xlabel="regional Mw", ylabel="converted − regional Mw (median)")
a.legend(fontsize=5, ncol=2)
P.darkgrid(a, minor=False)
P.save(fig, "catalog", "mw_converted_vs_regional")
print(T[T.passed.notna()].groupby("test").passed.agg(["sum", "size"]))
