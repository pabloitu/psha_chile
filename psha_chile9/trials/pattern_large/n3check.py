"""Trial, not used (IS_05): at power 1.5, n 3 against the best n of each panel (paired difference of the information
gain per earthquake, 95 % from resampling the targets). Usage: python trials/pattern_large/n3check.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}
rng = np.random.default_rng(5)
s = pd.concat([pd.read_csv(H / f"calib2_{x}.csv.gz") for x in ("prospective", "loo")], ignore_index=True)
s = s[s.power == 1.5]
s["T"] = s["T"].fillna(0)
x = s.pivot_table(index=["design", "T", "event_id", "mw", "w_sh", "w_im", "u", "n"], columns="cls", values="p").reset_index()
x["together"] = (N[SH] * x[SH] + N[IM] * x[IM]) / (N[SH] + N[IM])
rows = []
for g, (col, wc) in {"together": ("together", None), "shallow": (SH, "w_sh"), "intermediate": (IM, "w_im")}.items():
    for (design, T), xd in x.groupby(["design", "T"]):
        for mm in (5.5, 6.0, 6.5):
            q = xd[xd.mw >= mm - 0.05]
            q = q.assign(w=q[wc] if wc else q.w_sh + q.w_im, ig=np.log(q[col]) - np.log(q.u))
            q = q[q.w > 0]
            tab = q.pivot_table(index="event_id", columns="n", values="ig")
            wt = q.drop_duplicates("event_id").set_index("event_id").w.loc[tab.index].to_numpy()
            ig = (tab.to_numpy() * wt[:, None]).sum(0) / wt.sum()
            b = int(np.argmax(ig))
            dz = tab[3].to_numpy() - tab.to_numpy()[:, b]
            c = rng.multinomial(len(wt), np.full(len(wt), 1 / len(wt)), 2000)
            m = (c * wt * dz).sum(1) / (c * wt).sum(1)
            lo, hi = np.percentile(m, [2.5, 97.5])
            rows.append(dict(group=g, design=design, T=int(T), mmin=mm, targets=len(wt), best_n=tab.columns[b],
                             ig_best=ig[b], ig_n3=ig[list(tab.columns).index(3)], diff=ig[list(tab.columns).index(3)] - ig[b],
                             lo=lo, hi=hi, inside=hi >= 0))
D = pd.DataFrame(rows)
D.to_csv(H / "n3check.csv", index=False, float_format="%.4g")
print(D.round(3).to_string(index=False))
