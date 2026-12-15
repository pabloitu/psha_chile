# Hazard curves of three cities at slide size, read with h5py from the final-run datastores (calc ids in
# psha_chile6/outputs/hazard/rock800_final/c_*_final/build.json). Family mean = weighted mean of the realizations; full
# model = sum of the family rates; envelopes = 2.5-97.5 % over the realizations (families: weighted; full model: 20 000
# Monte Carlo draws over the family realizations, as the exact enumeration of hazard/combine.py but sampled).
import json
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np

from common import O6, PAL, save

JOBS = {"interface": "c_if_final", "intraslab": "c_is_final", "crustal": "c_cr_final"}
CITIES = {"iquique": "Iquique", "santiago_centro": "Santiago Centro", "pucon": "Pucón"}
COL = {"interface": PAL.FAMILY["interface"], "intraslab": PAL.FAMILY["in-slab"], "crustal": PAL.FAMILY["crustal"]}
POES = {"10 % in 50 yr": 0.002105, "2 % in 50 yr": 0.000404}
rng = np.random.default_rng(1)


def load(job):
    info = json.loads((O6 / "hazard" / "rock800_final" / job / "build.json").read_text())
    f = h5py.File(Path.home() / "oqdata" / f"calc_{info['calc_id']}.hdf5", "r")
    p = json.loads(f["oqparam"][()].decode())
    im = p["hazard_imtls"] if "hazard_imtls" in p else p["imtls"]
    imts, lv = list(im), np.array(im["PGA"], float)
    c = f["hcurves-rlzs"][:, :, imts.index("PGA"), :].astype(float)   # sites, rlzs, levels
    return info["site_names"], lv, c, f["weights"][:].astype(float)


def wq(c, w, q):
    i = np.argsort(c, axis=0)
    cs = np.take_along_axis(c, i, 0)
    cw = np.cumsum(w[i] / w.sum(), axis=0)
    return np.array([[cs[min(np.searchsorted(cw[:, j], x), len(w) - 1), j] for j in range(c.shape[1])] for x in q])


fam = {k: load(j) for k, j in JOBS.items()}
names, lv = fam["interface"][0], fam["interface"][1]
PAL.apply(9)
fig, ax = plt.subplots(1, 3, figsize=(6.3, 2.75), sharey=True)
for a, (city, lab) in zip(ax, CITIES.items()):
    s = names.index(city)
    tot, draws = np.zeros(len(lv)), np.zeros((20000, len(lv)))
    for k, (_, _, c, w) in fam.items():
        cs = c[s]
        m = w @ cs / w.sum()
        a.loglog(lv, m, color=COL[k], lw=1.6, label=k)
        q = wq(cs, w, (0.025, 0.975))
        a.fill_between(lv, q[0], q[1], color=COL[k], alpha=0.25, lw=0)
        tot += -np.log1p(-np.clip(m, 0, 1 - 1e-12))
        j = rng.choice(len(w), 20000, p=w / w.sum())
        draws += -np.log1p(-np.clip(cs[j], 0, 1 - 1e-12))
    a.loglog(lv, 1 - np.exp(-tot), color="k", lw=2, label="full model")
    pq = 1 - np.exp(-np.quantile(draws, (0.025, 0.975), axis=0))
    a.fill_between(lv, pq[0], pq[1], color="k", alpha=0.12, lw=0)
    for p, t in POES.items():
        a.axhline(t, ls="--", lw=0.6, color="k")
        a.text(0.0105, t * 1.2, p, fontsize=7, color="0.3")
    a.set(xlim=(0.01, 3), ylim=(1e-5, 1), xlabel="PGA [g]")
    a.set_title(lab, fontsize=9)
    a.grid(True, which="major", lw=0.4, alpha=0.5)
ax[0].set_ylabel("annual probability of exceedance")
ax[2].legend(fontsize=7, loc="lower left")
fig.subplots_adjust(wspace=0.08)
save(fig, "curves3.png")
