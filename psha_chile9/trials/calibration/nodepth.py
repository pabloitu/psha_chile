"""Trial, not used (CAT_04 task 5, Q-60): events with good depths, the depth withheld, classified (a) by the shares
of D-CLS-06 and (b) with a default depth and a large sigma; scored against their weights from the real depth."""
import numpy as np
import pandas as pd

import common as K

C = K.C
c, g = K.load()
ref = C.classify(g)[0][["w_interface", "w_inslab", "w_crustal"]].to_numpy()
good = (g.known & (c.depth_kind == "measured").to_numpy() & (g.sig <= 10) & g.top.notna() & ~g.sea & ~g.an & ~g.nonquake
        & g.in_box & (g.mw >= 4.45) & (g.yr >= 1976)).to_numpy() & (c.a6_class_hint.isna().to_numpy())
idx = np.flatnonzero(good)
rng = np.random.default_rng(3)
fold = rng.integers(0, 5, idx.size)
DEF = {"default 33 ± 25 km": (33.0, 25.0), "default 10 ± 25 km": (10.0, 25.0)}
P = {k: np.zeros((idx.size, 3)) for k in ["shares", *DEF]}
for f in range(5):
    j = idx[fold == f]
    h = g.copy()
    h.loc[h.index[j], ["z", "sig", "d"]] = np.nan
    h.loc[h.index[j], "known"], h.loc[h.index[j], "nrej"] = False, 0
    P["shares"][fold == f] = C.classify(h)[0][["w_interface", "w_inslab", "w_crustal"]].to_numpy()[j]
    for k, (z, s) in DEF.items():
        h = g.copy()
        h.loc[h.index[j], "z"], h.loc[h.index[j], "sig"] = z, s
        h["d"] = h.z - h.top
        P[k][fold == f] = C.classify(h)[0][["w_interface", "w_inslab", "w_crustal"]].to_numpy()[j]
Y = ref[idx]
shallow = g.top.to_numpy()[idx] <= C.SI["top"]
rows = []
for part, m in (("all", np.ones(idx.size, bool)), ("slab top <= 60 km", shallow), ("slab top > 60 km", ~shallow)):
    for k, p in P.items():
        rows.append({"events": part, "method": k, "n": int(m.sum()), "brier_3class": np.mean(((p[m] - Y[m]) ** 2).sum(1)),
                     **{f"sum_{q}": p[m, i].sum() for i, q in enumerate(["interface", "inslab", "crustal"])},
                     **{f"true_{q}": Y[m, i].sum() for i, q in enumerate(["interface", "inslab", "crustal"])}})
T = pd.DataFrame(rows)
T.round(3).to_csv(K.OUT / "nodepth_trial.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 20)
print(T.round(3).to_string(index=False))
