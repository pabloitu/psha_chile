"""Trial, not used (Q-57): the kernel calibration of IS on other training / test splits, n chosen with and without
the floor n >= 5; the reference (nearest-neighbour) pattern, the three sub-classes and the family."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import build as B, common as C  # noqa: E402
from psha9.common.plots import CLASS_COLOR, CLASS_NAME, apply  # noqa: E402

SPLITS = [2000.0, 2005.0, 2010.0, 2015.0]
CANDS = [1, 2, 3, 4, 5, 7, 10, 15, 25, 50, 100]
OPT = sys.argv[1] if len(sys.argv) > 1 else "nn"
TAG = "" if OPT == "nn" else f"_{OPT}"
R = C.runs()
d = B.events(R)
g = pd.read_csv(R["stats"] / "depth_cells.csv")
t = pd.concat([B.calibration(d, g, split=s, cands=CANDS, patterns=[OPT])[0] for s in SPLITS], ignore_index=True)
t.to_csv(H / f"q57_loglik{TAG}.csv", index=False)
rows = []
for (u, s), q in t.groupby(["unit", "split"]):
    rows.append(dict(unit=u, split=int(s), train=int(q.train.iloc[0]), test=round(q.test.iloc[0], 1),
                     n_floor=int(q[q.best].n.iloc[0]), n_no_floor=int(q[q.best_all].n.iloc[0]),
                     n_max=int(q.loc[q.loglik.idxmax()].n),
                     margin=round(float(np.sort(q.loglik)[-1] - np.sort(q.loglik)[-2]), 2)))
x = pd.DataFrame(rows)
x.to_csv(H / f"q57_n{TAG}.csv", index=False)
print(x.to_string(index=False))
apply(9)
units = list(C.CLASSES) + ["family"]
fig, axs = plt.subplots(1, 4, figsize=(17, 4.2), sharey=True, layout="constrained")
for ax, u in zip(axs, units):
    for s, ls in zip(SPLITS, ["-", "--", "-.", ":"]):
        q = t[(t.unit == u) & (t.split == s)].sort_values("n")
        col = CLASS_COLOR.get(u, "0.3")
        ax.plot(q.n, q.dloglik, ls, marker="o", ms=4, color=col, label=f"test from {s:.0f} ({q.test.iloc[0]:.0f})")
        b = q[q.best_all]
        ax.plot(b.n, b.dloglik, "o", ms=9, mfc="none", mec=col, mew=1.4)
    ax.set_xscale("log")
    ax.set_xticks(CANDS, [str(n) for n in CANDS])
    ax.minorticks_off()
    ax.set_ylim(-30, 2)
    ax.axvspan(0.85, 4.5, color="0.93", lw=0, zorder=0)
    ax.set_title(CLASS_NAME.get(u, "all in-slab (family)"))
    ax.set_xlabel("kernel n")
    ax.legend(fontsize=7, loc="lower right", frameon=False)
axs[0].set_ylabel("test log-likelihood − best")
fig.suptitle(f"Q-57 ({OPT}): kernel calibration on four splits (circled: first maximum without the floor; shaded: below n = 5)", x=0.01, ha="left")
fig.savefig(H / f"q57_splits{TAG}.png", dpi=150)
