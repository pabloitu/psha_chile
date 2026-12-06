# Question 9 (CR_01 Part 2): the Patagonia Mw >= 6 events against the mapped faults, under the cut at Mw 6 (cr-04).
# Trial, not used by the pipeline. Reads runs/crustal/cr-04 and the Fagnano SHERIFS rates of cr-05.
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, faults as F, join as J
from psha9.crustal.figs import Run, old_events, pos, darkgrid

OUT = Path(__file__).parent
R = Run(C.ROOT / "runs/crustal/cr-04")
e = J.near_events(R.d, R.srcs)
e["region"] = C.region_of(e.cls.to_numpy(object), e.lon.to_numpy(), e.lat.to_numpy())
e = e[e.region == "patagonia"].sort_values("year")
k = C.cells()
k = k[k.cls == "patagonia"]
m = C.CENTRES
fit = R.ft[("patagonia", "taper")]
obs = J.observed(R.d, "patagonia", R.b["patagonia"], R.T)[0]
old = old_events(R, "patagonia", R.b["patagonia"], m)
fm = R.fc["A"]["patagonia"][0]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.6), layout="constrained", width_ratios=(1, 1.2))
a1.scatter(k.lon, k.lat, s=4, color="0.9", zorder=1)
for db, col in (("A", "tab:red"), ("B", "tab:blue")):
    s = R.srcs[db]
    s = s[s.cls == "patagonia"]
    for t in s.trace:
        t = np.asarray(t)
        a1.plot(t[:, 0], t[:, 1], color=col, lw=1.4, zorder=3)
    a1.plot([], [], color=col, lw=1.4, label=f"database {db}, Patagonia faults")
sc = a1.scatter(e.lon, e.lat, s=30 * (e.mw - 5.5) ** 2, c=e.w_crustal, cmap="Greys", vmin=0, vmax=1, edgecolor="k", zorder=5)
off = {1879: (-70, 10), 1950: (-78, -14), 1959: (8, 6), 1960: (8, -12), 1970: (-80, -4), 1972: (8, 2)}
for r in e.itertuples():
    o = off.get(r.year, (8, 4) if r.mw > 7.65 else (8, -12))
    a1.annotate(f"{r.year} Mw {r.mw:.1f}, {r.km_A:.0f} km", (r.lon, r.lat), xytext=o, textcoords="offset points", fontsize=7.5)
a1.set_xlim(k.lon.min() - 0.5, k.lon.max() + 0.5)
a1.set_ylim(k.lat.min() - 0.3, k.lat.max() + 0.3)
a1.set_aspect(1 / np.cos(np.radians(52)))
a1.set_title("Patagonia crustal Mw ≥ 6 (label: km to the nearest database-A trace)", fontsize=10)
a1.legend(fontsize=8, loc="lower left")
darkgrid(a1)

a2.plot(m, pos(fit), color="0.55", lw=3, label="Patagonia fit (class b, own rate)", zorder=3)
a2.plot(m, pos(fm), color="tab:red", lw=1.4, ls=":", label="faults A (Fagnano system), tree mean", zorder=4)
a2.plot(m, pos(fm + J.model_bg(fit, fm, "patagonia")), color="tab:red", lw=1.8, label="files of cr-04: faults + fit cut at 6", zorder=5)
a2.plot(m, pos(J.background(fit, fm) + fm), color="tab:green", lw=1.2, ls="--", label="the join (check): faults + fit above 6 where faults are below", zorder=5)
z5 = np.load(C.ROOT / "runs/crustal/cr-05/tables/mf_rates.npz", allow_pickle=True)
fag = J.on_centres(z5["FAG_z15_psi0.8_Le2010"].sum(axis=0))
a2.plot(m, pos(fag + J.model_bg(fit, fag, "patagonia")), color="tab:purple", lw=1.8, label="cr-05 multi-fault: Fagnano sections + linked ruptures (SHERIFS, psi 0.8, Le2010) + fit cut at 6", zorder=6)
a2.plot(m, pos(J.on_centres(z5["FAG_z15_psi0.8_Le2010"][7:].sum(axis=0))), color="tab:purple", lw=1, ls=":", label="of which the linked ruptures", zorder=6)
a2.plot(m, pos(obs), "o", ms=5, color="steelblue", mec="black", mew=0.4, zorder=7, label="observed, inside the table")
a2.plot(m, pos(old), "D", ms=5, mfc="white", mec="darkred", mew=1.2, zorder=7, label="Mw ≥ 7 since 1905 (≥ 7.5 since 1830)")
a2.set_yscale("log"); a2.set_xlim(5, 8.3); a2.set_ylim(1e-4, 3)
a2.set_xlabel("Mw"); a2.set_ylabel("cumulative rate / yr")
a2.set_title("Patagonia MFD: cr-04 (joined Fagnano source) and cr-05 (linked by SHERIFS)", fontsize=10)
a2.legend(fontsize=7.5, loc="upper right")
darkgrid(a2)
fig.savefig(OUT / "patagonia.png", dpi=150)
e[["event_id", "year", "mw", "w_crustal", "lon", "lat", "fault_A", "km_A", "fault_B", "km_B"]].round(2).to_csv(OUT / "patagonia.csv", index=False)
print(e[["year", "mw", "w_crustal", "km_A", "km_B"]].round(1).to_string(index=False))
print("fit N6 %.4f  faults N6 %.4f  files N6 %.4f  join N6 %.4f" % (J.nge(fit, 6), J.nge(fm, 6), J.nge(fm + J.model_bg(fit, fm, 'patagonia'), 6), J.nge(fm + J.background(fit, fm), 6)))
