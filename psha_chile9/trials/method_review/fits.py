"""Trial, not used: fits (as trials/calibration/refit.py) for the chosen setting and the two refinements."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[1] / "calibration"))
import refit as F  # noqa: E402

K, C, g, c = F.K, F.C, F.g, F.c
X = pd.read_csv(K.ROOT / "trials/method_review/depth_error_by_source.csv").set_index(["src", "off"])
key = list(zip(c.depth_src.to_numpy(), c.offshore.to_numpy()))
sgs = np.array([X.sig.get(q, np.nan) for q in key])
gs = g.copy()
gs["sig"] = np.where(g.known, np.fmax(g.sig, sgs), np.nan)
rows = []
for nm, gg, kw in (("chosen", g, {}), ("no rounding", g, dict(hard=None)), ("sigma by source + no rounding", gs, dict(hard=None))):
    o = C.classify(gg, **kw)[0]
    o = pd.concat([o, C.subs(gg, o)], axis=1)
    cat = c.join(o[C.COLS + ["sub_interface", "sub_inslab", "sub_crustal"]])
    d = F.load(cat)
    A = {}
    for u in sorted(F.U, key=lambda q: "b_from" in F.U[q]):
        f = A[u] = F.R.fit(d, u, F.U[u], F.te, F.T, "taper", A, nboot=0)
        rows.append({"setting": nm, "unit": u, "b": f["b"], "N5": float(F.G.n_ge(f, 5.0)), "N7": float(F.G.n_ge(f, 7.0))})
T = pd.DataFrame(rows).pivot(index="unit", columns="setting", values=["N5", "N7", "b"]).round(3)
T.to_csv(K.ROOT / "trials/method_review/fits.csv")
print(T.loc[["interface", "intraslab_shallow", "intraslab_intermediate", "forearc", "crustal", "arc", "backarc"]].to_string())
