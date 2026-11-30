"""OpenQuake parse check of a CR run: every file of branches.json read by OpenQuake's converter, the rates per
source against tables/rates.csv, and a one-site job folder of the reference row (not run). Ported from psha_chile8
model/crustal/oqcheck.py.

Usage: python -m psha9.crustal.oqcheck [run_dir]
"""
import json
import os
import shutil
import sys

os.environ.setdefault("OQ_DISTRIBUTE", "no")

import numpy as np
import pandas as pd

from . import common as C
from . import nrml as X

OQ = C.CFG["oq"]

JOB = """[general]
description = crustal reference, one site
calculation_mode = classical
random_seed = 23

[geometry]
sites = {lon} {lat}

[logic_tree]
number_of_logic_tree_samples = 0

[erf]
rupture_mesh_spacing = {mesh}
width_of_mfd_bin = 0.1
area_source_discretization = 10.0

[site_params]
reference_vs30_type = inferred
reference_vs30_value = 800.0
reference_depth_to_1pt0km_per_sec = -999
reference_depth_to_2pt5km_per_sec = -999

[calculation]
source_model_logic_tree_file = lt_crustal_reference.xml
gsim_logic_tree_file = gmm_lt.xml
investigation_time = {itime}
intensity_measure_types_and_levels = {{"PGA": logscale(0.005, 3.0, 30)}}
truncation_level = 3.0
maximum_distance = {{"{trt}": {maxd}}}
pointsource_distance = 100.0

[output]
individual_rlzs = false
mean = true
poes = 0.002105
"""


def job(nr, d):
    """Job folder with the reference logic tree, its files and a one-branch GMM tree."""
    d.mkdir(parents=True, exist_ok=True)
    tor = json.loads((nr / "tornado.json").read_text())
    fs = {f for r in tor["rows"] if r["id"] == "reference" for b in r["branches"] for f in b["files"]}
    for f in ["lt_crustal_reference.xml"] + sorted(fs):
        shutil.copy(nr / f, d / f)
    X.gmm_tree(d / "gmm_lt.xml", OQ["trt"], OQ["gsim"])
    s = OQ["site"]
    (d / "job.ini").write_text(JOB.format(lon=s["lon"], lat=s["lat"], mesh=OQ["mesh_km"], itime=OQ["itime"], trt=OQ["trt"], maxd=OQ["max_distance_km"]))
    print("job in", d)


def parse(nr, fn, sections, conv):
    """Rates per source of one file as OpenQuake builds them: total rate, top magnitude, ruptures."""
    from openquake.hazardlib import nrml
    sm = nrml.to_python(str(nr / fn), conv)
    secs = None
    if sections:
        conv.fname = str(nr / sections)
        secs = conv.convert_geometryModel(nrml.read(str(nr / sections))[0])
    out = []
    for grp in sm.src_groups:
        for s in grp:
            if type(s).__name__ == "MultiFaultSource":
                import tempfile
                from openquake.hazardlib.source.multi_fault import save_and_split
                with tempfile.TemporaryDirectory() as tmp:
                    save_and_split([s], secs, f"{tmp}/mf.hdf5", split=False)
                    n = int(s.count_ruptures())
                r = -np.log(np.array([p[0] for p in s.probs_occur]))
                out.append(dict(source=s.source_id, N_oq=float(r.sum()), m_top_oq=float(np.max(s.mags)), ruptures=n))
            else:
                mags = [(m, r) for m, r in s.mfd.get_annual_occurrence_rates()]
                out.append(dict(source=s.source_id, N_oq=float(sum(r for _, r in mags)), m_top_oq=float(max(m for m, _ in mags)), ruptures=int(s.count_ruptures())))
    return pd.DataFrame(out)


def main(out=None):
    from openquake.hazardlib.sourceconverter import SourceConverter
    out = out or C.out_dir()
    nr, tab = out / "nrml", out / "tables"
    conv = SourceConverter(investigation_time=OQ["itime"], rupture_mesh_spacing=OQ["mesh_km"], width_of_mfd_bin=0.1, area_source_discretization=10.0)
    br = json.loads((nr / "branches.json").read_text())
    rt = pd.read_csv(tab / "rates.csv")
    res = []
    for f in br["files"]:
        x = parse(nr, f["file"], f.get("sections"), conv)
        y = rt[rt.file == f["file"]].merge(x, on="source", how="outer")
        res.append(y.assign(file=f["file"]))
        print(f["file"], len(x), "sources", "max |dN|", float(np.abs(y.N - y.N_oq).max()), flush=True)
    t = pd.concat(res)
    t.to_csv(tab / "oqcheck.csv", index=False, float_format="%.6e")
    rel = np.abs(t.N - t.N_oq) / t.N
    print("files:", len(br["files"]), "; sources:", len(t), "; missing:", int(t.N.isna().sum() + t.N_oq.isna().sum()),
          "; max relative dN:", float(rel.max()), "; m_top equal:", bool(np.allclose(t.m_top, t.m_top_oq, atol=1e-6)))
    job(nr, out / "oqcheck")


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1] if len(sys.argv) > 1 else None)
