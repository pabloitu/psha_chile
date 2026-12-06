"""Trial, not used by the pipeline (Brief IF_05). The hazard of each segment rule of rules.py: the segment path of the
tree (seismic, ML, Strasser and Allen-Hayes 0.5 / 0.5) under each rule, as a HAZ row job on this machine at the 25 sites
of haz-07 (its settings: GMM set fit, Mw >= 5.5, 600 km). The own path is run again here as the anchor; the area rule is
the tornado trial's row (trials/tornado_rows, calc on rs1) measured against haz-07's row_if_seg. The interface tree of
each rule: haz-07's tree_if (fit set) with its segment half scaled, level by level, by the rate ratio of the rule's
path to the own path (the method of trials/seg_fits/hazard.py); the total adds haz-07's in-slab and crustal trees.

Usage: python trials/segment_rule/hazard.py <build|run|pull|table>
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
NAME = "row_if_segrules"
IF6 = J.ROOT / "runs" / "interface" / "if-06" / "nrml"
NEW = ("switch", "gem_max", "seismicity")
MSR = ("strasser", "allenhayes")
SITES = ["Fray Jorge coast", "Huasco coast", "Los Vilos", "La Serena", "Valparaíso", "Valdivia", "Puerto Montt"]
POE = 0.002105


def build():
    import rules as RU
    paths = [(f"own__{m}", [IF6 / f"if_seg_full_own_taper_ml_seis_{m}.xml"], 0.5 / (1 + len(NEW))) for m in MSR]
    paths += [(f"{q}__{m}", [TD / "sources" / f"{q}_{m}.xml"], 0.5 / (1 + len(NEW))) for q in NEW for m in MSR]
    for q in NEW:
        for m in MSR:
            assert (TD / "sources" / f"{q}_{m}.xml").exists(), (q, m)
    job = dict(fam="interface", kind="row", row="segrules", against="row_if_seg", gmm=None,
               mmin=J.CFG["tornado_mmin"]["interface"], part=1.0, paths=paths)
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


def curves(r, keys):
    q = P.gset(r, "fit")
    src = np.array([s.split("__")[0] for s in q["src"]])
    return {k: np.einsum("r,srml->sml", q["w"][src == k] / q["w"][src == k].sum(), q["curves"][:, src == k]) for k in keys}


def table():
    r = P.load(NAME, RUN)
    c = curves(r, ("own", *NEW))
    ra = P.load("row_if_seg_area", os.path.relpath(TD.parent / "tornado_rows", J.ROOT / "runs" / "hazard"))
    rs = P.load("row_if_seg", HAZ)
    ca, cs = P.mean(ra), P.mean(rs)
    t = P.load("tree_if", HAZ)
    assert r["names"] == ra["names"] == rs["names"] == t["names"]
    m, lv = list(r["imtls"]).index("PGA"), r["imtls"]["PGA"]
    ratio = lambda a, b: np.where(K.rate(b) > 0, K.rate(a) / np.where(K.rate(b) > 0, K.rate(b), 1.0), 1.0)
    rat = {"own": np.ones_like(c["own"]), "area": ratio(ca, cs)} | {q: ratio(c[q], c["own"]) for q in NEW}
    path = {"own": c["own"], "area": ca} | {q: c[q] for q in NEW}
    base = {"own": c["own"], "area": cs} | {q: c["own"] for q in NEW}
    tw = dict(t["info"]["paths"])
    half = {g: PR.fam(t, {k: (v if k.startswith("seg") == (g == "seg") else 0.0) for k, v in tw.items()}) for g in ("seg", "margin")}
    oth = K.rate(PR.fam(P.load("tree_is", HAZ))) + sum(K.rate(x["info"]["part"] * PR.fam(x)) for x in
                                                         [P.load(n, HAZ) for n in ("tree_cr_A_t15", "tree_cr_A_t15_u3")])
    rows = []
    for q in ("own", "area", *NEW):
        ifr = 0.5 * K.rate(half["margin"]) + 0.5 * K.rate(half["seg"]) * rat[q]
        for i, n in enumerate(r["names"]):
            rows.append(dict(rule=q, site=n, seg_path=P.iml(path[q][i, m], lv, POE), seg_path_base=P.iml(base[q][i, m], lv, POE),
                             interface=P.iml(1 - np.exp(-ifr[i, m]), lv, POE), total=P.iml(1 - np.exp(-(ifr + oth)[i, m]), lv, POE)))
    d = pd.DataFrame(rows)
    d["seg_path_pct"] = 100 * (d.seg_path / d.seg_path_base - 1)
    for k in ("interface", "total"):
        d[f"{k}_pct"] = 100 * (d[k] / d.site.map(d[d.rule == "own"].set_index("site")[k]) - 1)
    d.to_csv(TD / "hazard.csv", index=False, float_format="%.4g")
    chk = {n: P.iml(cs[i, m], lv, POE) / P.iml(c["own"][i, m], lv, POE) - 1 for i, n in enumerate(r["names"])}
    print("own path here against haz-07 row_if_seg: max |diff|", max(abs(v) for v in chk.values()))
    return d[d.site.isin(SITES)]


if __name__ == "__main__":
    sys.path.insert(0, str(TD))
    pd.set_option("display.width", 220)
    x = {"build": build, "run": run, "pull": pull, "table": table}[sys.argv[1]]()
    if isinstance(x, pd.DataFrame):
        print(x.round(3).to_string(index=False))
