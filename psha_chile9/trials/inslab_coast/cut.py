"""Trial, not used by the pipeline. How much of our in-slab hazard on the coast comes from in-slab sources shallower
than 50 km, where the CSN's in-slab does not reach (bravo_2026 pp. 38, 125: zones from 50 to 160 km). On 26-32° S, 90 %
of our in-slab weight above 50 km comes from split events (class weights between 0 and 1).

Two branches of the is-04 reference path (is_slab_ref + is_nest_ref): as built, and with every hypocentre shallower than
50 km removed (each point source's rates times the probability left at 50 km and deeper, its remaining depths
renormalised; sources with nothing left dropped). GMMs: our sets fit and csn in one union run; site as the bridge.

The tornado row (Pablo, 3 Dec: "We can try the IS tornado row"): haz-03's row_is_reference job as it is (21 sites,
GMM set fit, its settings) with the cut sources, measured as haz-03 measures its rows (src/psha9/hazard/tables.py,
tornado): alone and in the total with the interface and crustal references.

Usage: python trials/inslab_coast/cut.py <build|run|pull|table|row|rowrun|rowpull|rowtable>
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "interface_bridge"))
import bridge as B

from psha9.gmm import sets as G
from psha9.hazard import jobs as J
from psha9.hazard import post as P
from psha9.hazard import remote as R

TD = Path(__file__).resolve().parent
RUN = os.path.relpath(TD, J.ROOT / "runs" / "hazard")
IS = J.ROOT / "runs" / "inslab" / "is-04" / "nrml"
CUT = 50.0
SITES = B.SITES + [("Calama", -68.9259, -22.4544), ("Santiago centro", -70.6504, -33.4378)]


def prefix(t, p):
    return re.sub(r'(<pointSource id=")', rf"\1{p}_", t)


def cut(t):
    """The file's point sources without hypocentres shallower than CUT."""
    out, kept, dropped = [], 0.0, 0
    for m in re.finditer(r"<pointSource .*?</pointSource>\n?", t, re.S):
        s = m.group(0)
        h = [(float(p), float(d)) for p, d in re.findall(r'<hypoDepth probability="([\d.]+)" depth="([\d.]+)"', s)]
        keep = [(p, d) for p, d in h if d >= CUT]
        f = sum(p for p, _ in keep)
        if f <= 0:
            dropped += 1
            continue
        r = re.search(r"<occurRates>([^<]*)</occurRates>", s)
        s = s.replace(r.group(1), " ".join(f"{float(x) * f:.5e}" for x in r.group(1).split()))
        hd = "".join(f'<hypoDepth probability="{p / f:.3f}" depth="{d:.2f}"/>' for p, d in keep)
        hd = re.sub(r'probability="([\d.]+)"(?!.*probability)', lambda q: f'probability="{1 - sum(round(p / f, 3) for p, _ in keep[:-1]):.3f}"', hd)
        s = re.sub(r"<hypoDepthDist>.*?</hypoDepthDist>", f"<hypoDepthDist>{hd}</hypoDepthDist>", s, flags=re.S)
        out.append(s)
        kept += f
    head = t[:t.index("<pointSource")]
    tail = t[t.rindex("</pointSource>") + len("</pointSource>"):]
    print(f"cut at {CUT} km: {dropped} sources dropped")
    return head + "".join(out) + tail


def build():
    (TD / "sources").mkdir(parents=True, exist_ok=True)
    slab, nest = (IS / "is_slab_ref.xml").read_text(), (IS / "is_nest_ref.xml").read_text()
    files = {"ref": [prefix(slab, "ref"), prefix(nest, "refn")], "cut50": [prefix(cut(slab), "cut"), prefix(nest, "cutn")]}
    paths = []
    for k, (a, b) in files.items():
        fa, fb = TD / "sources" / f"slab_{k}.xml", TD / "sources" / f"nest_{k}.xml"
        fa.write_text(a)
        fb.write_text(b)
        paths.append((k, [fa, fb]))
    hd = TD / "jobs" / "inslab"
    hd.mkdir(parents=True, exist_ok=True)
    J.source_tree(hd / "source_lt.xml", [(k, [os.path.relpath(f, hd) for f in fs], 0.5) for k, fs in paths])
    trt = J.FAM["inslab"]["trt"]
    gmm, ids = G.gmms(B.GMMS, ["inslab"]), G.labels(B.GMMS, ["inslab"])
    J.gmm_tree(hd / "gmm_lt.xml", gmm, ids)
    st = pd.DataFrame(SITES, columns=["name", "lon", "lat"])
    s = J.CFG["site"]
    (hd / "site_model.csv").write_text("lon,lat,vs30,vs30measured,backarc,soiltype,z1pt0,z2pt5\n" + "".join(
        f"{x},{y},800.0,0,0,{s['soiltype']},{s['z1pt0']},{s['z2pt5']}\n" for x, y in zip(st.lon, st.lat)))
    ini = B.ini("psha9 trial inslab_coast", dict(trunc=3.0)).replace(
        J.FAM["interface"]["trt"], trt).replace(str(J.FAM["interface"]["distance"]), str(J.FAM["inslab"]["distance"]))
    (hd / "job.ini").write_text(ini)
    info = dict(name="inslab", description="psha9 trial inslab_coast", family="inslab", trt=trt, gmm_set=B.GMMS,
                gmm={trt: [g for g, _ in gmm[trt]]}, gmm_ids=ids, gmm_weights={trt: [w for _, w in gmm[trt]]},
                site_names=list(st.name), lonlat=st[["lon", "lat"]].to_numpy().tolist(), paths=[(k, 0.5) for k, _ in paths])
    (hd / "build.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))


def run():
    h = R.HOSTS["local"]
    (TD / "queue.sh").write_text(R.QUEUE)
    subprocess.run(["bash", "-c", f"export OQ_NUM_CORES={h['cores']}; {h['env']}; cd {TD}; "
                    "nohup setsid bash queue.sh inslab >> queue_local.log 2>&1 < /dev/null & echo started"])


def pull():
    jd = TD / "jobs" / "inslab"
    t = (jd / "calc.txt").read_text().split()
    b = json.loads((jd / "build.json").read_text())
    b |= dict(calc_id=int(t[0]), host="local", run_time_s=int(t[1]),
              datastore=str(Path(R.HOSTS["local"]["oqdata"]).expanduser() / f"calc_{t[0]}.hdf5"))
    (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))


def table():
    r = P.load("inslab", RUN)
    lv = r["imtls"]["PGA"]
    rows = []
    for s in B.GMMS:
        q = P.gset(r, s)
        src = np.array(q["src"])
        for b in ("ref", "cut50"):
            k = src == b
            c = np.einsum("r,srml->sml", q["w"][k] / q["w"][k].sum(), q["curves"][:, k])
            for i, n in enumerate(q["names"]):
                rows.append(dict(gmm=s, branch=b, site=n, pga475=P.iml(c[i, 0], lv, 0.002105)))
    d = pd.DataFrame(rows).pivot_table(index=["gmm", "site"], columns="branch", values="pga475", sort=False)
    d["change %"] = 100 * (d.cut50 / d.ref - 1)
    d.round(3).to_csv(TD / "inslab_cut.csv")
    return d


H3 = J.ROOT / "runs" / "hazard" / "haz-03"
ROW = "row_is_from50"


def row():
    import shutil
    src, hd = H3 / "jobs" / "row_is_reference", TD / "jobs" / ROW
    hd.mkdir(parents=True, exist_ok=True)
    for f in ("job.ini", "gmm_lt.xml", "sites.csv"):
        shutil.copy(src / f, hd / f)
    fs = [os.path.relpath(TD / "sources" / f"{k}_cut50.xml", hd) for k in ("slab", "nest")]
    J.source_tree(hd / "source_lt.xml", [("cut50", fs, 1.0)])
    (hd / "job.ini").write_text((hd / "job.ini").read_text().replace("haz-03 row_is_reference", f"trial inslab_coast {ROW}"))
    b = json.loads((src / "build.json").read_text())
    b = {k: v for k, v in b.items() if k not in ("calc_id", "host", "run_time_s", "datastore")}
    (hd / "build.json").write_text(json.dumps(b | dict(name=ROW, row="from50", against="row_is_reference"), indent=1,
                                              ensure_ascii=False))


def rowrun():
    h = R.HOSTS["local"]
    subprocess.run(["bash", "-c", f"export OQ_NUM_CORES={h['cores']}; {h['env']}; cd {TD}; "
                    f"nohup setsid bash queue.sh {ROW} >> queue_local.log 2>&1 < /dev/null & echo started"])


def rowpull():
    jd = TD / "jobs" / ROW
    t = (jd / "calc.txt").read_text().split()
    b = json.loads((jd / "build.json").read_text())
    b |= dict(calc_id=int(t[0]), host="local", run_time_s=int(t[1]),
              datastore=str(Path(R.HOSTS["local"]["oqdata"]).expanduser() / f"calc_{t[0]}.hdf5"))
    (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))


def rowtable():
    from psha9.hazard import combine as K
    c = P.mean(P.load(ROW, RUN))
    rs = {f: P.load(n, "haz-03") for f, n in (("is", "row_is_reference"), ("if", "row_if_ref"), ("cr", "row_cr_reference"))}
    cb = P.mean(rs["is"])
    oth = K.rate(P.mean(rs["if"])) + K.rate(P.mean(rs["cr"]))
    r0 = rs["is"]
    assert r0["names"] == P.load(ROW, RUN)["names"]
    out = []
    for i, s in enumerate(r0["names"]):
        for m, (imt, lv) in enumerate(r0["imtls"].items()):
            for poe in J.CFG["poes"]:
                x, x0 = P.iml(c[i, m], lv, poe), P.iml(cb[i, m], lv, poe)
                y, y0 = (P.iml(1 - np.exp(-(K.rate(v[i, m]) + oth[i, m])), lv, poe) for v in (c, cb))
                out.append(dict(family="inslab", level="depth of the in-slab sources", row="from50",
                                value="in-slab from 50 km (CSN, bravo_2026 p. 38)", against="row_is_reference", site=s,
                                imt=imt, poe=poe, row_g=x, base_g=x0, family_pct=100 * (x / x0 - 1), total_g=y,
                                total_base_g=y0, total_pct=100 * (y / y0 - 1)))
    d = pd.DataFrame(out)
    d.to_csv(TD / "tornado_row.csv", index=False, float_format="%.4g")
    q = d[(d.imt == "PGA") & (d.poe == 0.002105)].set_index("site")
    return q[["base_g", "row_g", "family_pct", "total_base_g", "total_g", "total_pct"]]


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    x = {"build": build, "run": run, "pull": pull, "table": table, "row": row, "rowrun": rowrun, "rowpull": rowpull,
         "rowtable": rowtable}[sys.argv[1]]()
    if isinstance(x, pd.DataFrame):
        print(x.round(2).to_string())
