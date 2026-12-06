"""Trial, not used: the final catalogue cat-22 / cat-23 against cat-18 / cat-20, change by change.
t1 = the code changes (no Moho fade, no Mw >= 8 rule) on cat-18, so the fade is t1 - cat-20 outside the two events
with their own rows (1600-02-28, Aysén 1960)."""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
R = H.parents[1] / "runs/catalog"
W = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise"]
OWN = {"cl16000228200000": "1600-02-28 own row (Mw >= 8 rule removed)", "cl19600606055549": "Aysén 1960 Centennial epicentre"}
rd = lambda p: pd.read_csv(p, low_memory=False).set_index("event_id")
a, t, b = rd(R / "cat-20/catalog.csv"), rd(H / "t1_code_on_cat-18/catalog.csv"), rd(R / "cat-23/catalog.csv")
pa, pb = rd(R / "cat-18/catalog.csv"), rd(R / "cat-22/catalog.csv")
out = []


def tot(c, m):
    return c.loc[c.mw >= m - 0.05, W].sum()


rows = []
for m in (4.5, 5.0, 6.0, 7.0):
    for n, c in (("cat-20", a), ("t1 code only", t), ("cat-23", b)):
        rows.append({"Mw >=": m, "run": n, **tot(c, m).round(1).to_dict()})
T = pd.DataFrame(rows)
out.append("## Class totals\n" + T.to_string(index=False))

# build: what differs between cat-18 and cat-22
cols = ["lat", "lon", "depth", "depth_sigma", "mw", "loc_src", "a6_class_hint", "mech_mw"]
d = {}
for k in cols:
    x, y = pa[k].reindex(pb.index), pb[k]
    num = pd.api.types.is_numeric_dtype(y)
    ch = ~((x == y) | (x.isna() & y.isna())) if not num else ~(np.isclose(x, y, equal_nan=True))
    d[k] = ch
    out.append(f"build {k}: {int(ch.sum())} events changed" + (f" ({', '.join(pb.index[ch][:5])})" if 0 < ch.sum() <= 5 else ""))
mm = (pb.mech_mw - pa.mech_mw.reindex(pb.index)).dropna()
out.append(f"mech_mw: median change {mm.median():+.3f}, events {int((mm != 0).sum())}")

# events of Mw >= 6 whose weights changed, with the cause
x = b[W].sub(a[W].reindex(b.index)).abs().sum(1) / 2
k = (b.mw >= 5.95) & (x > 1e-3)
e = b.loc[k, ["time", "mw", "lat", "lon", "depth", "depth_sigma"] + W].copy()
e["moved"] = x[k].round(3)
for i in e.index:
    e.loc[i, "was"] = ", ".join(f"{w[2:]} {a.loc[i, w]:.2f}" for w in W if a.loc[i, w] > 0)
    e.loc[i, "cause"] = OWN.get(i, "Moho fade removed" if np.allclose(t.loc[i, W], b.loc[i, W], atol=1e-3) else "?")
e = e.sort_values("mw", ascending=False)
out.append(f"## Mw >= 6 with changed weights ({len(e)})\n" + e.round(3).to_string())

# per change at Mw >= 4.5
own = list(OWN)
f = (t[W] - a[W].reindex(t.index)).drop(index=own, errors="ignore")
f = f[t.drop(index=own, errors="ignore").mw >= 4.45].sum()
r = [{"change": "Moho fade removed", **f.round(1).to_dict(), "events": int(((t[W] - a[W].reindex(t.index)).abs().sum(1) > 1e-3).drop(index=own, errors="ignore")[t.mw >= 4.45].sum())}]
for i, n in OWN.items():
    r.append({"change": n, **(b.loc[i, W] - a.loc[i, W]).round(2).to_dict(), "events": 1})
rest = (b[W] - t[W].reindex(b.index)).drop(index=own)
rest = rest[b.drop(index=own).mw >= 4.45]
r.append({"change": "shares follow-on (cat-23 - t1, other events)", **rest.sum().round(1).to_dict(), "events": int((rest.abs().sum(1) > 1e-3).sum())})
out.append("## Per change, Mw >= 4.5\n" + pd.DataFrame(r).to_string(index=False))

# Mw >= 7
k = b.mw >= 6.95
m7 = b.loc[k, ["time", "mw", "cls", "basis", "rule"] + W].join(a[["cls"] + W].add_suffix("_was"), how="left")
m7 = m7[(m7[W].values - m7[[w + "_was" for w in W]].values).__abs__().sum(1) > 1e-3]
out.append(f"## Mw >= 7 with a change ({len(m7)} of {int(k.sum())})\n" + m7.round(2).to_string())
s = b.loc[k, ["time", "mw", "lat", "lon", "depth", "cls", "basis", "rule"] + W].sort_values("time")
s.round(2).to_csv(H / "m7_cat-23.csv")
z = b.loc[["cl19600606055549"], ["lat", "lon", "sub_crustal", "cls"]].join(a[["lat", "lon", "sub_crustal"]].add_suffix("_was"))
out.append("## Aysén 1960\n" + z.to_string())
(H / "compare.md").write_text("\n\n".join(out) + "\n")
print("\n\n".join(out))
