"""Trial, not used: rough interface hazard of a backbone on Parker 2020 SA (SA_S) at coastal sites, from the per-model
curves of the trial job jobs/if (haz-07 reference sources, both scaling branches). A median scaled by f gives the curve
H(x / f) exactly (same σ, truncation in σ). Three branches at f = exp(-1.645 σμ), 1, exp(+1.645 σμ), weights
0.185 / 0.63 / 0.185; σμ 0.15, 0.25, 0.43 (0.43: Parker's Cascadia interface PGA spread, parker_2020 pp. 81-82)."""
import json

import numpy as np
import psha9.gmm.gsims  # noqa: F401
from openquake.commonlib import datastore

ds = datastore.read(int(open("trials/gmm_sets/jobs/if/calc_id.txt").read()))
g = [str(r.gsim_rlz.value[0]) for r in ds["full_lt"].get_realizations()]
ids = lambda c, reg=None: [i for i, s in enumerate(g) if s.startswith(f"[{c}]") and (reg is None or f'region = "{reg}"' in s)]
M = {"P": ids("ParkerEtAl2020SInter", "SA"), "A": ids("AbrahamsonGulerce2020SInter", "SAM"), "Z": ids("ZhaoEtAl2016SInter")}
hc = ds["hcurves-rlzs"][:, :, 0]
lv = np.asarray(ds["oqparam"].imtls["PGA"])
N = json.load(open("runs/hazard/haz-07/jobs/row_if_gmm_csn/build.json"))["site_names"]
x = np.exp(np.linspace(np.log(0.01), np.log(5), 400))
curve = lambda p, f: np.exp(np.interp(np.log(x / f), np.log(lv), np.log(p + 1e-30)))
lev = lambda h: np.exp(np.interp(np.log(0.002105), np.log(h[::-1]), np.log(x[::-1])))
print(f"{'site':17s} {'set':>5s} {'Parker':>7s} " + " ".join(f"bb{s:.2f}" for s in (0.15, 0.25, 0.43)))
for s in ["Huasco coast", "Fray Jorge coast", "Mejillones", "Valparaíso", "Concepción", "Calama"]:
    i = N.index(s)
    st = np.mean([curve(hc[i, k], 1) for m in "PAZ" for k in M[m]], 0)
    pk = [hc[i, k] for k in M["P"]]
    bb = [np.mean([sum(w * curve(p, np.exp(z * 1.645 * sm)) for w, z in ((0.185, -1), (0.63, 0), (0.185, 1))) for p in pk], 0)
          for sm in (0.15, 0.25, 0.43)]
    print(f"{s:17s} {lev(st):5.2f} {lev(np.mean([curve(p, 1) for p in pk], 0)):7.2f} " + " ".join(f"{lev(b):6.2f}" for b in bb))
