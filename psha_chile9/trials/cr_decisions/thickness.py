# Decision 1 (CR_01 Part 2): 15 km against 20 km on the Liquiñe–Ofqui region, with the measured depths of the
# region's crustal events. Trial, not used by the pipeline. Reads runs/crustal/cr-03.
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, faults as F, join as J
from psha9.crustal.figs import Run, old_events, pos, SERIES, darkgrid

OUT = Path(__file__).parent
R = Run(C.ROOT / "runs/crustal/cr-03")
t = pd.read_csv(R.tab / "mf_branches.csv")
z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
m = C.CENTRES
fit = R.ft[("lofs", "taper")]
obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
old = old_events(R, "lofs", R.b["lofs"], m)
bgc = J.cut(fit, C.RG["lofs_cut"])
sA = R.srcs["A"]
inreg = J.unit_masks(sA)["lofs"] & ~sA.fid.isin(set(z["lofs_fid"])).to_numpy()
j8 = [i for i, (p, zz, k) in enumerate(F.BR) if p == 0.8]
oth = J.on_centres(R.rates["A"][inreg][:, j8].mean(axis=1).sum(axis=0))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), layout="constrained", width_ratios=(1.5, 1))
a1.plot(m, pos(fit), color="0.55", lw=3, label="LOFS region fit (class b)", zorder=3)
rows = []
for col, name, lab in ((SERIES[0], "LOFS_z15_psi0.8_Le2010_j15c", "15 km (trial tree)"), (SERIES[1], "LOFS_z20_psi0.8_Le2010_j15c", "20 km (trial row)")):
    r = t[t.name == name].iloc[0]
    lofs = J.on_centres(z[name].sum(axis=0))
    a1.plot(m, pos(lofs + oth + bgc), color=col, lw=1.8, label=f"{lab}: faults + background cut at 6", zorder=5)
    a1.plot(m, pos(lofs), color=col, lw=1, ls=":", zorder=4)
    rows.append((lab, r.lofs_N6, r.faults_over_fit6, r.top, r.p_test, r.exp6, r.p6, r.slip_left))
a1.plot(m, pos(obs), "o", ms=5, color="steelblue", mec="black", mew=0.4, zorder=7, label="observed, inside the table")
a1.plot(m, pos(old), "D", ms=5, mfc="white", mec="darkred", mew=1.2, zorder=7, label="Mw ≥ 7 since 1905 (≥ 7.5 since 1830)")
a1.axvline(5.95, color="0.6", lw=0.8, ls=":")
darkgrid(a1)
a1.set(yscale="log", ylim=(1e-5, 1), xlim=(4.9, 8.4), xlabel="Mw (0.1 bins)", ylabel="events per year in the bin")
a1.set_title("ψ 0.8, Le2010, jump 15 km with the Coulomb filter; dotted: the LOFS faults alone", fontsize=10)
a1.legend(fontsize=7, loc="lower left", frameon=False)

d = R.d
L = d[(d.lat < C.RG["lofs_lat"]) & (d.W_arc > 0) & (d.depth_kind == "measured")]
zz = L.depth.to_numpy()
a2.hist(zz, bins=np.arange(0, 60, 5), color="0.7", edgecolor="black", lw=0.5)
for v, lab, col in ((12, "seismicity 10–12 km (E15, E16)", "0.3"), (15, "geodesy 15 km (E14, E18)", SERIES[0]), (20, "20 km (row)", SERIES[1])):
    a2.axvline(v, color=col, lw=1.5, ls="--", label=lab)
q = np.percentile(zz, [50, 90])
a2.text(0.98, 0.98, f"{len(L)} measured depths, Mw ≥ 5\nmedian {q[0]:.0f} km, D90 {q[1]:.0f} km\n{(zz <= 15).sum()} of {len(L)} at ≤ 15 km\nσ 5–16 km (ISC / ComCat)", transform=a2.transAxes, ha="right", va="top", fontsize=8)
darkgrid(a2)
a2.set(xlabel="depth (km), cat-17", ylabel="events", title="LOFS region crustal events, measured depths", xlim=(0, 60))
a2.legend(fontsize=7, loc="center right", frameon=False)
fig.suptitle("Decision 1, seismogenic thickness of the Liquiñe–Ofqui system: 15 km against 20 km", x=0.01, ha="left")
fig.savefig(OUT / "thickness.png", dpi=150)
pd.DataFrame(rows, columns=["thickness", "lofs_N6", "faults_over_fit6", "top", "P_7.7_since_1830", "exp_M6_since_1976", "p", "slip_left"]).to_csv(OUT / "thickness.csv", index=False)
print(open(OUT / "thickness.csv").read())
