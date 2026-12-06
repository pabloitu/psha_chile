# Decision 2 (CR_01 Part 2): the fault rates per psi against the regional fits on cr-07 (the final inputs): the
# segmented system (mean of the six shapes, 20 km, pad 0) and the multi-fault LOFS by SHERIFS and the UCERF3 form.
# Trial, not used by the pipeline.
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, join as J
from psha9.crustal.figs import Run, darkgrid, SERIES

OUT = Path(__file__).parent
R = Run(C.ROOT / "runs/crustal/cr-07")
z = np.load(R.tab / "fault_rates_A_fpad00.npz", allow_pickle=True)
src = pd.read_csv(R.tab / "fault_sources.csv")
src = src[(src.db == "A") & (src.fault_pad == 0.0)].set_index("fid").loc[z["fid"]]
reg = C.region_of(src.cls.to_numpy(object), src.lon.to_numpy(), src.lat.to_numpy())
br = [(float(b.split("_")[0][3:]), float(b.split("_")[1][1:]), b.split("_")[2]) for b in z["branches"]]
psis = sorted({b[0] for b in br})
z0 = max({b[1] for b in br})
t = pd.read_csv(R.tab / "mf_branches.csv")
regions = ["forearc_inland", "arc_north", "lofs", "backarc", "patagonia"]
names = {"forearc_inland": "forearc, inland", "arc_north": "arc north of 38° S", "lofs": "arc south of 38° S (LOFS)", "backarc": "backarc", "patagonia": "Patagonia"}
rows = []
for r in regions:
    fit = J.nge(R.ft[(r, "taper")], 6.0)
    obs = J.nge(J.observed(R.d, r, R.b[r], R.T)[0], 6.0)
    for p in psis:
        j = [i for i, b in enumerate(br) if b[0] == p and b[1] == z0]
        rr = z["rates"][reg == r][:, j].sum(axis=0)
        n6 = rr[:, C.FC >= 5.95].sum(axis=1)
        o = dict(region=r, psi=p, fit=fit, observed=obs, seg=n6.mean(), seg_lo=n6.min(), seg_hi=n6.max())
        if r == "lofs":
            for me, col in (("sherifs", "mf_sherifs"), ("u3", "mf_u3")):
                q = t[(t.method == me) & (t.psi == p) & (t.thickness == 15.0) & (t.jump == 15.0) & t.coulomb]
                o[col] = q.lofs_N6.mean()
        rows.append(o)
d = pd.DataFrame(rows)
d.round(5).to_csv(OUT / "psi.csv", index=False)

fig, axs = plt.subplots(1, len(regions), figsize=(3.2 * len(regions), 4.6), layout="constrained")
for ax, r in zip(axs, regions):
    x = d[d.region == r]
    ax.axhline(x.fit.iloc[0], color="0.5", lw=3, label="regional fit", zorder=1)
    ax.axhline(x.observed.iloc[0], color="steelblue", lw=1.5, ls="--", label="observed (table)", zorder=1)
    ax.bar(np.arange(len(psis)) - (0.18 if r == "lofs" else 0), x.seg, 0.34 if r == "lofs" else 0.6, color=SERIES[1], edgecolor="k", lw=0.5, label="single faults (6 shapes, mean)", zorder=3)
    ax.errorbar(np.arange(len(psis)) - (0.18 if r == "lofs" else 0), x.seg, yerr=[x.seg - x.seg_lo, x.seg_hi - x.seg], fmt="none", ecolor="k", lw=1, capsize=3, zorder=4)
    if r == "lofs":
        ax.bar(np.arange(len(psis)) + 0.18, x.mf_sherifs, 0.34, color=SERIES[0], edgecolor="k", lw=0.5, label="multi-fault, SHERIFS (15 km)", zorder=3)
        ax.plot(np.arange(len(psis)) + 0.18, x.mf_u3, "D", color="k", ms=6, label="multi-fault, UCERF3 form", zorder=5)
    ax.set_xticks(range(len(psis)), [f"ψ {p:g}" for p in psis])
    ax.set_title(names[r], fontsize=10)
    ax.set_ylim(0, max(x.seg_hi.max(), x.fit.iloc[0], x.observed.iloc[0]) * 1.25)
    darkgrid(ax)
axs[0].set_ylabel("N(Mw ≥ 6) per year, faults of database A")
axs[2].legend(fontsize=7.5, loc="upper left")
fig.suptitle("Decision 2: fault rates per ψ on the class slip rates (3.0 / 0.5 mm/yr on the LOFS) against the regional fits, cr-07", x=0.01, ha="left")
fig.savefig(OUT / "psi.png", dpi=150)
print(d.round(4).to_string(index=False))
