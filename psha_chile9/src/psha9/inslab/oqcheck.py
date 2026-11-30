"""OpenQuake parse check of an IS run: every NRML file read by OpenQuake's converter (in parallel), its sources,
N(>= 5.5), N(>= 7), first magnitude, hypocentre weights not summing to 1 and hypocentres outside the zone, against
tables/rates.csv. Ported from psha_chile8 model/inslab/oqcheck.py (read_one, read_all).

Usage: python -m psha9.inslab.oqcheck [run_dir]
"""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OQ_DISTRIBUTE", "no")

import numpy as np
import pandas as pd

from . import common as C


def read_one(f):
    from openquake.hazardlib import nrml, sourceconverter
    conv = sourceconverter.SourceConverter(investigation_time=1.0, rupture_mesh_spacing=5.0, width_of_mfd_bin=0.1)
    n, n55, n7, m0, bad_w, bad_h = 0, 0.0, 0.0, 99.0, 0, 0
    for grp in nrml.to_python(str(f), conv):
        for s in grp:
            m, r = np.array(s.get_annual_occurrence_rates()).T
            h = np.array(s.hypocenter_distribution.data)
            n, n55, n7, m0 = n + 1, n55 + r[m > 5.45].sum(), n7 + r[m > 6.95].sum(), min(m0, m.min())
            bad_w += abs(h[:, 0].sum() - 1) > 1e-9
            bad_h += int(((h[:, 1] < s.upper_seismogenic_depth) | (h[:, 1] > s.lower_seismogenic_depth)).sum())
    return f.name, n, n55, n7, m0, bad_w, bad_h


def main(out=None):
    out = Path(out) if out else C.out_dir()
    fs = sorted((out / "nrml").glob("is_*.xml"))
    with Pool(C.CFG["procs"]) as p:
        q = p.map(read_one, fs)
    x = pd.DataFrame(q, columns=["file", "sources", "N55_oq", "N7_oq", "m_first", "weights_not_1", "hypo_outside"])
    x["group"] = x.file.str.split("_").str[1]
    x["branch"] = x.file.str.split("_", n=2).str[2].str[:-4]
    rt = pd.read_csv(out / "tables" / "rates.csv")
    grp = {c: q for q, cl in C.CFG["groups"].items() for c in cl}
    rt["group"] = rt.cls.map(grp)
    s = rt.groupby(["branch", "group"])[["N5.5", "N7"]].sum().reset_index()
    x = x.merge(s, on=["branch", "group"], how="left")
    x["dN55"], x["dN7"] = x.N55_oq / x["N5.5"] - 1, x.N7_oq / x.N7 - 1
    x.to_csv(out / "tables" / "oqcheck.csv", index=False)
    print(f"{len(x)} files, max |dN55| {x.dN55.abs().max():.2e}, max |dN7| {x.dN7.abs().max():.2e}, "
          f"weights not 1: {int(x.weights_not_1.sum())}, hypocentres outside: {int(x.hypo_outside.sum())}, "
          f"first magnitude {x.m_first.min():.2f}-{x.m_first.max():.2f}")
    return x


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
