# N(>=8) and N(>=9) per year: sum of the four segments against the full margin, from the interface build (seismic branch)
import numpy as np
import pandas as pd

from common import O6, ROOT

B = O6 / "interface" / "mmin_haz-5.5" / "rates" / "branches.csv"
d = pd.read_csv(B)
d = d[d["rate"].eq("seismic")]
MMIN, CORNER = 5.5, 9.6


def m0(m):
    return 10 ** (1.5 * m + 9.05)


def n(row, m):
    """Cumulative annual rate at m: truncated or tapered GR with lam = N(>=5.5)."""
    b, mmax, lam = row["b"], row["mmax"], row["lam"]
    if m >= mmax:
        return 0.0
    if row["form"] == "tgr":
        return lam * (10 ** (-b * (m - MMIN)) - 10 ** (-b * (mmax - MMIN))) / (1 - 10 ** (-b * (mmax - MMIN)))
    beta = 2 * b / 3
    return lam * (m0(MMIN) / m0(m)) ** beta * np.exp((m0(MMIN) - m0(m)) / m0(CORNER))


out = []
for form in ("tgr", "tapered"):
    t = d[d["form"].eq(form)]
    seg = t[t["geom"].eq("segmented")]
    full = t[t["geom"].eq("non_segmented")].iloc[0]
    for m in (7.0, 8.0, 8.5, 9.0):
        out.append({"form": form, "M": m, "segments_sum": sum(n(r, m) for _, r in seg.iterrows()), "full_margin": n(full, m),
                    **{r["seg"]: n(r, m) for _, r in seg.iterrows()}})
o = pd.DataFrame(out)
print(o.to_string())
print("\ncheck against the N7.0 / N8.0 columns of branches.csv (tapered, seismic):")
print(d[d["form"].eq("tapered")][["geom", "seg", "b", "mmax", "lam", "N7.0", "N8.0"]].to_string())
o.to_csv(ROOT / "presentations" / "261104_catalog_review" / "figs" / "seg_rates.csv", index=False)
