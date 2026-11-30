"""Comparison of an IS run with the psha_chile8 in-slab sources (nrml/2026-11-18i and the tables of its build
2026-11-18): rates and b per sub-class, the cells and the northern reach of the pattern, the pattern on the common
cells, the depth weights. Writes tables/compare_psha8.csv and tables/compare_psha8_depth.csv.

Usage: python -m psha9.inslab.compare [run_dir]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from . import common as C

T8 = C.ROOT / C.CFG["compare"] / "../../tables"


def nearest(a, b, suffix):
    """b's columns on a's cells, from b's nearest cell within 0.05 degrees (the psha_chile8 grid is offset)."""
    r, i = cKDTree(b[["lon", "lat"]].to_numpy()).query(a[["lon", "lat"]].to_numpy())
    x = pd.concat([a.reset_index(drop=True), b.drop(columns=["lon", "lat"]).iloc[i].reset_index(drop=True).add_suffix(suffix)], axis=1)
    return x[r <= 0.05]


REF8 = dict(decl="nn", shape="taper", ab="ml")


def main(out=None):
    out = Path(out) if out else C.out_dir()
    tab = out / "tables"
    rt = pd.read_csv(tab / "rates.csv").query("branch == 'ref'").set_index("cls")
    r8 = pd.read_csv(T8 / "rates_2026-11-18.csv")
    r8 = r8[(r8.decl == REF8["decl"]) & (r8["shape"] == REF8["shape"]) & (r8.ab == REF8["ab"])].set_index("cls")
    pat = pd.read_csv(tab / "pattern.csv")
    p8 = pd.read_csv(T8 / "pattern_2026-11-18.csv")
    k = nearest(pat, p8, "")
    rows = []
    for c, s in C.CLASSES.items():
        a, b = k[f"nn_{c}"], k[f"p_{s}_nn"]
        on = (a > 0) | (b > 0)
        rows.append(dict(cls=c, b=rt.loc[c, "b"], b_psha8=r8.loc[c, "b"], mmax=rt.loc[c, "mmax"], m_top_psha8=r8.loc[c, "m_top"] - 0.2,
                         N5_5=rt.loc[c, "N5.5_all"], N5_5_psha8=r8.loc[c, "N5.5"], N7=rt.loc[c, "N7_all"], N7_psha8=r8.loc[c, "N7"],
                         cells=int((pat[f"nn_{c}"] > 0).sum()), cells_psha8=int((p8[f"p_{s}_nn"] > 0).sum()),
                         north_lat=float(pat.lat[pat[f"nn_{c}"] > 0].max()), north_lat_psha8=float(p8.lat[p8[f"p_{s}_nn"] > 0].max()),
                         pattern_corr_log=float(np.corrcoef(np.log10(a[on] + 1e-9), np.log10(b[on] + 1e-9))[0, 1]),
                         common_cells=int(on.sum()), share_north_of_17=float(pat[f"nn_{c}"][pat.lat > -17.0].sum())))
    x = pd.DataFrame(rows)
    x.round(4).to_csv(tab / "compare_psha8.csv", index=False)
    d = pd.read_csv(tab / "depth_cells.csv")
    d8 = pd.read_csv(T8 / "depth_cells_2026-11-18.csv")
    m = nearest(d, d8, "_8")
    y = pd.DataFrame([dict(quantity=q, median_new_minus_psha8=(m[q] - m[q + "_8"]).median(), p05=(m[q] - m[q + "_8"]).quantile(0.05),
                           p95=(m[q] - m[q + "_8"]).quantile(0.95)) for q in ("w1", "w2", "w3", "h1", "h2", "h3", "lsd", "h_one")])
    y.round(3).to_csv(tab / "compare_psha8_depth.csv", index=False)
    print(x.round(3).to_string(index=False))
    print(y.round(3).to_string(index=False))
    return x, y


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
