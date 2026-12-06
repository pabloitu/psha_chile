"""The smallest OpenQuake jobs that read every interface file (ported from psha_chile8 model/interface/if_oqcheck.py):
one site, PGA, 475 yr, one job per geometry with all its files (each branch once per scaling relation) in the sourceModel level. The
check reads each job's sources through OpenQuake (`readinput`, no engine run) and compares the rates OpenQuake stores
per source with tables/rates.csv.

Usage: python -m psha9.interface.oqcheck (after build)
"""
import numpy as np
import pandas as pd
import yaml

from . import nrml as X
from ..stats.gr import ROOT

C = yaml.safe_load((ROOT / "config" / "interface.yaml").read_text())
K = C["check"]

JOB = """[general]
description = IF interface check, {geo}
calculation_mode = {mode}
random_seed = 23

[geometry]
sites = {lon} {lat}

[logic_tree]
number_of_logic_tree_samples = 0

[erf]
rupture_mesh_spacing = {mesh}
complex_fault_mesh_spacing = {mesh}
width_of_mfd_bin = 0.1

[site_params]
reference_vs30_type = inferred
reference_vs30_value = 800.0
reference_depth_to_1pt0km_per_sec = 40.0
reference_depth_to_2pt5km_per_sec = 0.6

[calculation]
source_model_logic_tree_file = source_lt_{geo}.xml
gsim_logic_tree_file = gmm_lt.xml
investigation_time = 50.0
intensity_measure_types_and_levels = {{"PGA": logscale(0.005, 3.0, 30)}}
truncation_level = 3.0
maximum_distance = {{"Subduction Interface": 600.0}}

[output]
individual_rlzs = false
mean = true
poes = 0.1
"""


def jobs(out, br):
    d = out / "oqcheck"
    d.mkdir(exist_ok=True)
    X.gmm_tree(d / "gmm_lt.xml", C["trt"], K["gsim"], {"region": K["region"]})
    for geo in br.geometry.unique():
        f = [f"{x}_{k}.xml" for x in br[br.geometry == geo].file for k in C["msr"]]
        X.logic_tree(d / f"source_lt_{geo}.xml", [("sourceModel", [(f"b{i:03d}", [f"../nrml/{x}"], 1 / len(f)) for i, x in enumerate(f)])])
        (d / f"job_{geo}.ini").write_text(JOB.format(mode=K["mode"], geo=geo, lon=K["site"][1], lat=K["site"][2], mesh=K["mesh"]))


def compare(job, rates):
    """Rates per source as OpenQuake reads them from a job against the table of the build."""
    from openquake.commonlib import readinput
    oq = readinput.get_oqparam(str(job))
    csm = readinput.get_composite_source_model(oq)
    rt = rates.set_index(["id", "source"])
    out = []
    for g in csm.src_groups:
        for s in g:
            u, bid = s.source_id.split("!")[0].split(";")[0].split("_", 1)
            bid = bid.rsplit("_", 1)[0]
            m, r = np.array(s.get_annual_occurrence_rates()).T
            t = rt.loc[(bid, u)]
            out.append(dict(id=bid, source=u, n_rup=s.num_ruptures, N5_oq=r.sum(), N5=t.N5, N8_oq=r[m > 7.95].sum(), N8=t.N8,
                            m_top_oq=m.max(), m_top=t.m_top))
    x = pd.DataFrame(out).drop_duplicates(["id", "source"])
    x["dN5"] = x.N5_oq / x.N5 - 1
    x["dN8"] = np.where(x.N8 > 0, x.N8_oq / x.N8.where(x.N8 > 0, 1) - 1, 0.0)
    return x


def main():
    out = ROOT / "runs" / "interface" / C["run"]
    rt = pd.read_csv(out / "tables" / "rates.csv")
    rows = []
    for job in sorted((out / "oqcheck").glob("job_*.ini")):
        x = compare(job, rt).assign(job=job.name)
        rows.append(x)
        print(f"{job.name}: {len(x)} sources, max |dN5| {x.dN5.abs().max():.2e}, max |dN8| {x.dN8.abs().max():.2e}, "
              f"m_top equal {bool((x.m_top_oq.round(2) == x.m_top.round(2)).all())}, ruptures {x.n_rup.sum()}")
    pd.concat(rows).to_csv(out / "tables" / "oqcheck.csv", index=False)


if __name__ == "__main__":
    main()
