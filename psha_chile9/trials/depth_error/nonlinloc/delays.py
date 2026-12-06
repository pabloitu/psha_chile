"""Trial, not used: station corrections for the next NLLoc pass, the NonLinLoc procedure (LOCDELAY from the
.stat_totcorr of a previous pass): per window, the mean residual of each station and phase over all chunks,
weighted by the number of residuals."""
import glob
import sys
from pathlib import Path

import pandas as pd

H = Path(__file__).parent
p = sys.argv[1]
for w in ("18_26", "22_30", "26_34", "30_38", "34_42", "38_46"):
    r = []
    for f in glob.glob(str(H / f"nll/pass_{p}/{w}/loc/*.sum.grid0.loc.stat_totcorr")):
        for l in open(f):
            if l.startswith("LOCDELAY"):
                a = l.split()
                r.append((a[1], a[2], int(a[3]), float(a[4])))
    d = pd.DataFrame(r, columns=["sta", "ph", "n", "c"])
    g = d.groupby(["sta", "ph"]).apply(lambda q: pd.Series({"n": q.n.sum(), "c": (q.n * q.c).sum() / max(q.n.sum(), 1)}), include_groups=False)
    g = g[g.n > 0].reset_index()
    (H / f"nll/delays_{w}.txt").write_text("".join(f"LOCDELAY {s} {ph} {int(n)} {c:.4f}\n" for s, ph, n, c in g.itertuples(index=False)))
    print(w, len(g), "corrections; median |c| P %.2f s, S %.2f s" % (g[g.ph == "P"].c.abs().median(), g[g.ph == "S"].c.abs().median()))
