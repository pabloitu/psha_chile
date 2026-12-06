"""Trial, not used by the pipeline. The hazard size of the seg3 question: the segment path of the tree (if-05
if_seg_full_own_taper_ml_seis_strasser.xml) as it is, and with seg3's MFD scaled to its own record of Mw >= 7
(observed / expected inside the table, segfits.csv: 3.80 / 8.73), at the 15 coastal sites of the bridge, GMM set fit.
The change of the pruned interface tree is then read by putting the rate ratio of the two runs on the segment half of
the pruned tree (the bridge's tree job): an upper bound of what seg3 can do.

Usage: python trials/seg_fits/hazard.py <build|run|pull|table>
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
sys.path.insert(0, str(TD.parent / "pruned_tree"))
import bridge as B
import pruned as PR

from psha9.gmm import sets as G
from psha9.hazard import combine as K
from psha9.hazard import jobs as J
from psha9.hazard import post as P
from psha9.hazard import remote as R

RUN = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
SEG = B.OURS / "if_seg_full_own_taper_ml_seis_strasser.xml"
NAME = "segs"


def factor():
    x = pd.read_csv(TD / "segfits.csv").set_index(["unit", "fit"])
    return float(x.loc[("seg3", "own"), "obs7"] / x.loc[("seg3", "own"), "exp7"])


def variant(tag, f3):
    t = SEG.read_text()
    a = t.index('id="seg3_seg_full_own_taper_ml_seis"')
    e = t.index("</complexFaultSource>", a)
    r = re.search(r"<occurRates>([^<]*)</occurRates>", t[a:e])
    t = t[:a] + t[a:e].replace(r[1], " ".join(f"{float(v) * f3:.8e}" for v in r[1].split())) + t[e:]
    t = re.sub(r'<complexFaultSource\s+id="antarctic[^"]*".*?</complexFaultSource>\s*', "", t, flags=re.S)
    return re.sub(r'(<complexFaultSource\s+id=")', rf"\1{tag}_", t)


def build():
    f3 = factor()
    (TD / "sources").mkdir(exist_ok=True)
    fs = {"ref": variant("sref", 1.0), "seg3rec": variant("s3rec", f3)}
    for k, t in fs.items():
        (TD / "sources" / f"{k}.xml").write_text(t)
    hd = TD / "jobs" / NAME
    hd.mkdir(parents=True, exist_ok=True)
    J.source_tree(hd / "source_lt.xml", [(k, [os.path.relpath(TD / "sources" / f"{k}.xml", hd)], 0.5) for k in fs])
    gmm, ids = G.gmms(["fit"], ["interface"]), G.labels(["fit"], ["interface"])
    J.gmm_tree(hd / "gmm_lt.xml", gmm, ids)
    st = pd.DataFrame(B.SITES, columns=["name", "lon", "lat"])
    s = J.CFG["site"]
    (hd / "site_model.csv").write_text("lon,lat,vs30,vs30measured,backarc,soiltype,z1pt0,z2pt5\n" + "".join(
        f"{x},{y},800.0,0,0,{s['soiltype']},{s['z1pt0']},{s['z2pt5']}\n" for x, y in zip(st.lon, st.lat)))
    (hd / "job.ini").write_text(B.ini("psha9 trial seg_fits", dict(trunc=3.0)))
    trt = J.FAM["interface"]["trt"]
    info = dict(name=NAME, description="psha9 trial seg_fits", family="interface", trt=trt, gmm_set=["fit"],
                gmm={trt: [g for g, _ in gmm[trt]]}, gmm_ids=ids, gmm_weights={trt: [w for _, w in gmm[trt]]},
                site_names=list(st.name), lonlat=st[["lon", "lat"]].to_numpy().tolist(),
                paths=[(k, 0.5) for k in fs], seg3_factor=f3)
    (hd / "build.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    print(f"seg3 scaled by {f3:.3f}")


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


def table():
    r = P.load(NAME, RUN)
    q = P.gset(r, "fit")
    src = np.array(q["src"])
    c = {b: np.einsum("r,srml->sml", q["w"][src == b] / q["w"][src == b].sum(), q["curves"][:, src == b])
         for b in ("ref", "seg3rec")}
    ratio = K.rate(c["seg3rec"]) / np.where(K.rate(c["ref"]) > 0, K.rate(c["ref"]), np.inf)
    ratio = np.where(np.isfinite(ratio) & (K.rate(c["ref"]) > 0), ratio, 1.0)
    t = P.load("tree", B.RUN)
    w = PR.pruned(dict(t["info"]["paths"]))
    half = {g: PR.fam(t, {k: (v if k.startswith("seg") == (g == "seg") else 0.0) for k, v in w.items()}) for g in ("seg", "margin")}
    tot = lambda s: 1 - np.exp(-(0.5 * K.rate(half["margin"]) + 0.5 * s))
    lv = r["imtls"]["PGA"]
    assert np.allclose(lv, t["imtls"]["PGA"]) and q["names"] == t["names"]
    rows = []
    for i, n in enumerate(q["names"]):
        x = {k: P.iml(c[k][i, 0], lv, 0.002105) for k in c}
        y0 = P.iml(tot(K.rate(half["seg"]))[i, 0], lv, 0.002105)
        y1 = P.iml(tot(K.rate(half["seg"]) * ratio)[i, 0], lv, 0.002105)
        rows.append(dict(site=n, seg_path_ref=x["ref"], seg_path_seg3rec=x["seg3rec"],
                         seg_path_pct=100 * (x["seg3rec"] / x["ref"] - 1), pruned_if=y0, pruned_if_seg3rec=y1,
                         pruned_pct=100 * (y1 / y0 - 1)))
    d = pd.DataFrame(rows)
    d.to_csv(TD / "hazard.csv", index=False, float_format="%.4g")
    return d


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    x = {"build": build, "run": run, "pull": pull, "table": table}[sys.argv[1]]()
    if isinstance(x, pd.DataFrame):
        print(x.round(3).to_string(index=False))
