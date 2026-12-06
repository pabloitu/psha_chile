"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The hazard of the two-unit interface (twounits.py):
its seismic (ML) and moment-constrained (chi 0.8) paths, Strasser and Allen-Hayes 0.5 / 0.5, as a HAZ row job on this
machine at the 25 sites of haz-07 with its settings (GMM set fit, Mw >= 5.5, 600 km). The interface trees are then put
together in rate space from haz-07's tree_if (fit set):
- now: the if-06 tree (full margin 0.5: seismic with its (a, b) percentiles 0.5, moment-constrained 0.5; seven segments 0.5);
- two: the full-margin half as it is; the other half the two units, seismic 0.5 (the ML path times the full margin's
  ratio of its (a, b) mean to its ML path) and moment-constrained 0.5;
- two_seis: the same with the two units on their seismic fits alone;
- margin: the full-margin half alone.
The total adds haz-07's in-slab and crustal trees.

Usage: python trials/interface_audit/hazard.py <build|run|pull|table>
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "pruned_tree"))
import pruned as PR

from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P
from psha9.hazard import remote as R

RUN = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
HAZ = "haz-07"
NAME = "row_if_twounits"
RATES = ("seis", "geo08")
MSR = ("strasser", "allenhayes")
POES = {475: 0.002105, 2475: 0.000404}
SHOW = ["Arica", "Iquique", "Antofagasta", "Huasco coast", "La Serena", "Fray Jorge coast", "Los Vilos", "Valparaíso", "Concepción", "Valdivia",
        "Puerto Montt"]


def build():
    paths = [(f"{q}__{m}", [TD / "sources" / f"two_{q}_{m}.xml"], 0.25) for q in RATES for m in MSR]
    job = dict(fam="interface", kind="row", row="twounits", against="row_if_seg", gmm=None, mmin=J.CFG["tornado_mmin"]["interface"],
               part=1.0, paths=paths)
    return J.build(NAME, job, TD / "jobs" / NAME)


def run():
    h = R.HOSTS["local"]
    (TD / "queue.sh").write_text(R.QUEUE)
    subprocess.run(["bash", "-c", f"export OQ_NUM_CORES={h['cores']}; {h['env']}; cd {TD}; "
                    f"nohup setsid bash queue.sh {NAME} >> queue_local.log 2>&1 < /dev/null & echo started"])


def pull():
    jd = TD / "jobs" / NAME
    t = (jd / "calc.txt").read_text().split()
    b = json.loads((jd / "build.json").read_text())
    b |= dict(calc_id=int(t[0]), host="local", run_time_s=int(t[1]),
              datastore=str(Path(R.HOSTS["local"]["oqdata"]).expanduser() / f"calc_{t[0]}.hdf5"))
    (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))


def mean(q, keep):
    k = np.array([keep(s) for s in q["src"]])
    return np.einsum("r,srml->sml", q["w"][k] / q["w"][k].sum(), q["curves"][:, k])


def table():
    r = P.gset(P.load(NAME, RUN), "fit")
    two = {q: K.rate(mean(r, lambda s, q=q: s.startswith(q + "__"))) for q in RATES}
    t0 = P.load("tree_if", HAZ)
    t = P.gset(t0, "fit")
    assert r["names"] == t["names"]
    ms = K.rate(mean(t, lambda s: s.startswith("margin") and "_seis" in s))
    mg = K.rate(mean(t, lambda s: s.startswith("margin") and "_geo08" in s))
    ml = K.rate(mean(t, lambda s: s.startswith("margin") and "_ml_seis" in s))
    sg = K.rate(mean(t, lambda s: s.startswith("seg")))
    kab = np.where(ml > 0, ms / np.where(ml > 0, ml, 1.0), 1.0)
    oth = K.rate(PR.fam(P.load("tree_is", HAZ))) + sum(K.rate(x["info"]["part"] * PR.fam(x)) for x in
                                                         [P.load(n, HAZ) for n in ("tree_cr_A_t15", "tree_cr_A_t15_u3")])
    half = 0.5 * ms + 0.5 * mg
    trees = {"now": 0.5 * half + 0.5 * sg, "two": 0.5 * half + 0.5 * (0.5 * two["seis"] * kab + 0.5 * two["geo08"]),
             "two_seis": 0.5 * half + 0.5 * two["seis"] * kab, "margin": half}
    paths = {"margin_seis_ml": ml, "margin_geo08": mg, "seg7_tree_half": sg, "two_seis_ml": two["seis"], "two_geo08": two["geo08"]}
    rows = []
    for mi, (imt, lv) in enumerate(t0["imtls"].items()):
        for rp, poe in POES.items():
            for i, n in enumerate(r["names"]):
                o = dict(site=n, imt=imt, rp=rp)
                for k, v in trees.items():
                    o[f"if_{k}"] = P.iml(1 - np.exp(-v[i, mi]), lv, poe)
                    o[f"tot_{k}"] = P.iml(1 - np.exp(-(v + oth)[i, mi]), lv, poe)
                for k, v in paths.items():
                    o[f"path_{k}"] = P.iml(1 - np.exp(-v[i, mi]), lv, poe)
                rows.append(o)
    d = pd.DataFrame(rows)
    for k in ("two", "two_seis", "margin"):
        d[f"if_{k}_pct"] = 100 * (d[f"if_{k}"] / d.if_now - 1)
        d[f"tot_{k}_pct"] = 100 * (d[f"tot_{k}"] / d.tot_now - 1)
    d.to_csv(TD / "hazard.csv", index=False, float_format="%.4g")
    return d[(d.imt == "PGA") & d.site.isin(SHOW)]


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    x = {"build": build, "run": run, "pull": pull, "table": table}[sys.argv[1]]()
    if isinstance(x, pd.DataFrame):
        for rp in POES:
            q = x[x.rp == rp].set_index("site").loc[SHOW]
            print(f"PGA {rp} yr"); print(q.drop(columns=["imt", "rp"]).round(3).T.to_string())
