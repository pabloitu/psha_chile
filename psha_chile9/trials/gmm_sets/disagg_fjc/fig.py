"""Trial, not used: interface disaggregation at Fray Jorge coast, PGA 475 yr (calc in calc_id.txt; haz-08 row_if_ref
sources, the proposed set). Shares by magnitude and Rrup (mean of the six realizations), by distance per GMM, and by
epsilon; table of shares per Rrup bin of the residual figures."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openquake.calculators.extract import extract
from openquake.commonlib import datastore

from psha9.common import plots as P

T = Path(__file__).resolve().parent
ds = datastore.read(int((T / "calc_id.txt").read_text()))
q = "imt=PGA&site_id=0&poe_id=0"
a = extract(ds, f"disagg?kind=Mag_Dist&{q}&spec=stats")
r = extract(ds, f"disagg?kind=Mag_Dist&{q}&spec=rlzs")
e = extract(ds, f"disagg?kind=Mag_Dist_Eps&{q}&spec=stats")
iml = float(ds["hmaps-stats"][0, 0, 0, 0])
names = [str(x.gsim_rlz.value[0]).split("]")[0].strip("[") for x in ds["full_lt"].get_realizations()]
md = a.array[:, :, 0, 0, 0]
md = md / md.sum()
mags, dists = a.mag, a.dist
eps = e.array[..., 0, 0, 0].sum((0, 1))
eps = eps / eps.sum()
EDGES = [0, 30, 60, 100, 150, 200, 300, 600]
dshare = md.sum(0)
tab = pd.Series([dshare[(dists >= lo) & (dists < hi)].sum() for lo, hi in zip(EDGES[:-1], EDGES[1:])],
                index=[f"{lo}–{hi}" for lo, hi in zip(EDGES[:-1], EDGES[1:])])
mtab = pd.Series(md.sum(1), index=mags)
dmean = (dshare * dists).sum() / dshare.sum()
mmean = (md.sum(1) * mags).sum()

P.apply(11)
fig, axs = plt.subplots(1, 4, figsize=(19, 4.8), gridspec_kw={"width_ratios": [1.3, 1, 1, 0.8]})
a0, a1, a2, a3 = axs
dm = dists <= 200
im = a0.pcolormesh(np.r_[dists[dm] - 5, dists[dm][-1] + 5], np.r_[mags - 0.125, mags[-1] + 0.125],
                   100 * md[:, dm], cmap="magma_r", shading="flat")
fig.colorbar(im, ax=a0, label="share (%)")
a0.set_xlabel("Rrup (km)")
a0.set_ylabel("Mw")
a0.set_title(f"magnitude–distance, mean (PGA 475 yr = {iml:.2f} g)", fontsize=10)
a0.set_ylim(6.5, mags[-1] + 0.125)
a1.bar(dists[dm], 100 * dshare[dm], width=9, color=P.SERIES[0])
for k in range(len(names)):
    x = r.array[:, :, 0, 0, k]
    x = x.sum(0) / x.sum()
    a1.step(dists[dm], 100 * x[dm], where="mid", lw=0.8, color=P.INK, alpha=0.5)
a1.set_xlabel("Rrup (km)")
a1.set_ylabel("share (%)")
a1.set_title("by distance (bars: mean; lines: each realization)", fontsize=10)
a2.bar(mags, 100 * mtab, width=0.22, color=P.SERIES[1])
a2.set_xlabel("Mw")
a2.set_title(f"by magnitude (mean Mw {mmean:.2f})", fontsize=10)
a2.set_xlim(6.4, mags[-1] + 0.2)
a3.bar(range(len(eps)), 100 * eps, color=P.SERIES[2])
a3.set_xticks(range(len(eps)), [f"{x:.1f}" for x in e.eps], fontsize=8)
a3.set_xlabel("ε bin centre")
a3.set_title("by epsilon", fontsize=10)
for x in axs:
    P.darkgrid(x)
fig.suptitle("Interface disaggregation at Fray Jorge coast, PGA 475 yr (reference sources of haz-08, proposed set); "
             "trial, not used", x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(T / "disagg_fjc.png", dpi=150, bbox_inches="tight")
print(f"PGA 475 = {iml:.3f} g; mean Rrup {dmean:.1f} km; mean Mw {mmean:.2f}")
print((100 * tab).round(1).to_string())
print((100 * mtab[mtab > 0.005]).round(1).to_string())
print("eps", dict(zip(np.round(e.eps, 2), (100 * eps).round(1))))
for k, n in enumerate(names):
    x = r.array[:, :, 0, 0, k]
    x = x.sum(0) / x.sum()
    print(k, n, "share < 30 km", round(100 * x[dists < 30].sum(), 1), "< 60 km", round(100 * x[dists < 60].sum(), 1))
