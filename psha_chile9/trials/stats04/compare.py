"""Trial, not used: stats-05 against stats-03 (fits, declustered nearest neighbour) and stats-04 (planes, depth),
per unit; the old four segments against the sums of the new seven over the same band."""
import sys

import numpy as np
import pandas as pd

from psha9.stats.gr import ROOT

new = ROOT / "runs/stats" / (sys.argv[1] if len(sys.argv) > 1 else "stats-05")
old, oldp = ROOT / "runs/stats/stats-03", ROOT / "runs/stats/stats-04"
HERE = ROOT / "trials/stats04"
# old segment -> new segments on the same band (seg7 reaches 15.5 S, the old seg4 ended at 17.1 S)
MAP = {"interface": ["interface"], "seg1": ["seg1"], "seg2": ["seg2"], "seg3": ["seg3", "seg4"], "seg4": ["seg5", "seg6", "seg7"]}


def table(f, meth=None):
    x = pd.read_csv(f)
    if meth:
        x = x[x.method == meth]
    return x[x["shape"] == "taper"].set_index("unit")


rows = []
for kind, fo, fn, meth in (("full", old / "fits.csv", new / "fits.csv", None), ("nn", old / "fits_declustered.csv", new / "fits_declustered.csv", "nn")):
    if not fn.exists():
        continue
    a, b = table(fo, meth), table(fn, meth)
    for u in a.index:
        us = MAP.get(u, [u])
        if not all(v in b.index for v in us):
            continue
        q = b.loc[us]
        o = dict(kind=kind, unit=u, new=" + ".join(us), events_old=a.loc[u, "events"], events=q.events.sum(), mmax_old=a.loc[u, "mmax"],
                 mmax=q.mmax.max(), b_old=a.loc[u, "b"], b=q.b.iloc[0] if len(q) == 1 else np.nan, b_new=" / ".join(f"{v:.3f}" for v in q.b),
                 b_sd=q.b_sd.iloc[0] if len(q) == 1 else np.nan)
        for k in ("N5", "N7"):
            o[f"{k}_old"], o[k] = a.loc[u, k], q[k].sum()
            o[f"r_{k}"] = o[k] / o[f"{k}_old"]
            if len(q) == 1:
                o[f"{k}_out"] = not q[f"{k}_lo"].iloc[0] <= o[f"{k}_old"] <= q[f"{k}_hi"].iloc[0]
        for M in (7, 8):
            o[f"chk{M}_old"] = f"{a.loc[u, f'exp{M}']:.1f}/{a.loc[u, f'obs{M}']:.1f}{'' if a.loc[u, f'ok{M}'] else ' fail'}"
            o[f"chk{M}"] = " ; ".join(f"{r[f'exp{M}']:.1f}/{r[f'obs{M}']:.1f}{'' if r[f'ok{M}'] else ' fail'}" for _, r in q.iterrows())
        o["db_out"] = bool(len(q) == 1 and abs(o["b"] - o["b_old"]) > 1.645 * o["b_sd"])
        o["steps_old"], o["steps"] = a.loc[u, "steps"], " ; ".join(q.steps)
        rows.append(o)
c = pd.DataFrame(rows)
c.round(4).to_csv(HERE / "compare_fits.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 40)
print(c.drop(columns=["steps_old", "steps"]).round(3).to_string(index=False))

if (new / "npd.csv").exists():
    a, b = pd.read_csv(oldp / "npd.csv"), pd.read_csv(new / "npd.csv")
    p = a.merge(b, on=["cls", "kind"], how="outer", suffixes=("_old", ""))
    p.to_csv(HERE / "compare_npd.csv", index=False)
    print(p.to_string(index=False))
    f = pd.concat([pd.read_csv(oldp / "depth_fractions.csv").assign(run="stats-04"), pd.read_csv(new / "depth_fractions.csv").assign(run=new.name)])
    f.to_csv(HERE / "compare_depth.csv", index=False)
    print(f.to_string(index=False))
