"""Trial, not used (IS_05): rate Mw >= 5 per in-slab class in cells within 30 km of Fray Jorge (30.65 S, 71.65 W),
together (each class its own pattern x its fitted rate) and pooled (one pattern x the summed rate), both kernel rules,
and the observed declustered complete events there. Usage: python trials/pattern_large/frayjorge.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
LO, LA, RAD = -71.65, -30.65, 30.0
RULES = {"present n 3, power 1.5, floor 5": (3, 1.5, 5.0), "candidate n 10, power 2.5, floor 2.5": (10, 2.5, 2.5)}
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d["W_slab"] = d[f"W_{SH}"] + d[f"W_{IM}"]
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], 1964.0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk]) & d.event_id.isin(C.mainshocks(R, "nn")).to_numpy()
ok &= (d.t.to_numpy() >= 1964) & (d.mw.to_numpy() >= 4.95)

g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
gl, ga, top = g.lon[dom].to_numpy(), g.lat[dom].to_numpy(), g.top[dom].to_numpy()
inr = S.hav(gl, ga, LO, LA) <= RAD
print(f"{inr.sum()} cells within {RAD:g} km; Slab2 depth {top[inr].min():.0f}-{top[inr].max():.0f} km")
print(f"fitted rates Mw >= 5 over the whole in-slab area: shallow {N[SH]:.2f}, intermediate {N[IM]:.2f} per year")


def pattern(c, n, p, fl):
    w = d[f"W_{c}"].to_numpy()
    i = np.flatnonzero(ok & (w > 0))
    lo, la, r = d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (te - d.yc.to_numpy()[i])
    h = S.bandwidth(lo, la, n, fl)
    D = S.hav(lo[:, None], la[:, None], gl[None, :], ga[None, :])
    K = 1.0 / (D ** 2 + h[:, None] ** 2) ** p
    K[D > S.D_MAX] = 0.0
    K /= K.sum(1, keepdims=True)
    m = (r[:, None] * K).sum(0)
    return m / m.sum()


for lab, (n, p, fl) in RULES.items():
    a, b, s = N[SH] * pattern(SH, n, p, fl)[inr].sum(), N[IM] * pattern(IM, n, p, fl)[inr].sum(), pattern("slab", n, p, fl)[inr].sum()
    print(f"\n{lab} (rate Mw >= 5 per year in the region)")
    print(f"  together: shallow {a:.4f} + intermediate {b:.4f} = {a + b:.4f}")
    print(f"  pooled:   {(N[SH] + N[IM]) * s:.4f}  (as shares: shallow {N[SH] / (N[SH] + N[IM]) * (N[SH] + N[IM]) * s:.4f}...)" if False else
          f"  pooled:   {(N[SH] + N[IM]) * s:.4f}")

e = d[ok & (S.hav(d.lon.to_numpy(), d.lat.to_numpy(), LO, LA) <= RAD)]
print(f"\nobserved, declustered complete Mw >= 5 from 1964 within {RAD:g} km: shallow {e[f'W_{SH}'].sum():.2f}, "
      f"intermediate {e[f'W_{IM}'].sum():.2f} events (in-slab weights)")
print(e[["time", "mw", "depth", f"W_{SH}", f"W_{IM}"]].round(2).to_string(index=False))
