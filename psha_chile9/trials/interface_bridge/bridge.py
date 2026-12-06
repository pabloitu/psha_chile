"""Trial, not used by the pipeline. The interface of the CSN model (MASCSN26) against ours, ingredient by ingredient, at
coastal sites from Concepción northward, with the same GMMs (our sets fit and csn, one union run) and the same site
(Vs30 800, rock class sI, backarc off; no interface model of either set reads Z1.0 or Z2.5).

Theirs (T): three complex faults, 15-25, 25-36, 36-45° S, truncated GR from Mw 5 (a, b, Mmax per zone), Leonard
(2014). Ours (O): the full margin, seismic, ML (a, b), one complex fault 15.5-45.1° S, tapered MFD from Mw 5, our
three scaling relations (the Antarctic plane is left out, more than 600 km from every site). The ingredients:
- the MFD, by magnitude slice: on their three faults, each zone's MFD on our magnitudes (theirs: the truncated GR
  integrated over each 0.1 bin; ours: our margin MFD times the zone's share of our margin's area, the same rate per
  area), one slice taken from the other model at a time, from both ends;
- the scaling relation: Leonard against Strasser, Thingbaijam, Allen-Hayes, at their MFD and at ours;
- the extent: our rates on their three faults against our surface cut at 25 and 36° S;
- the zone edges: our surface cut at 25 and 36° S against our continuous margin;
- the discretisation: their truncated GR as written against its 0.1 bins on our magnitudes;
- our tree (segments, moment-constrained rates, (a, b), b per segment, scaling) against our full margin;
- the settings both share: Vs30 900, truncation 2.5 and 4 sigma; the GMMs, one by one and as sets.
Magnitude-slice sources of both models give the exceedance rate per slice at any level (disaggregation by Mw).

Writes trials/interface_bridge/sources/, jobs/, queue_local.log; read by trials/interface_bridge/analysis.py.

Usage: python trials/interface_bridge/bridge.py <build|run|pull|status> [job ...]
"""
import itertools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.gmm import sets as G
from psha9.hazard import jobs as J
from psha9.hazard import remote as R

ROOT = J.ROOT
TD = Path(__file__).resolve().parent
RUN = os.path.relpath(TD, ROOT / "runs" / "hazard")
OURS = ROOT / "runs" / "interface" / "if-05" / "nrml"
THEIRS = ROOT / "data" / "restricted" / "mascsn26" / "github_73b5a8d" / "Openquake" / "SOURCES" / \
    "Interplate_CSN25_Leonard14.xml"
MSR = {"L": "Leonard2014_Interplate", "S": "StrasserInterface", "Th": "ThingbaijamInterface",
       "AH": "AllenHayesInterfaceBilinear"}
CUTS = [-25.0, -36.0]
SLICES = [(5.0, 6.0), (6.0, 7.0), (7.0, 7.5), (7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 9.8)]
MAGS = np.round(5.0 + 0.1 * np.arange(48), 2)
GMMS = ["fit", "csn"]
IMTS = ["PGA", "SA(0.2)", "SA(1.0)"]
SITES = [("Arica", -70.3126, -18.4783), ("Iquique", -70.1357, -20.2133), ("Tocopilla", -70.212, -22.092),
         ("Mejillones", -70.45, -23.10), ("Antofagasta", -70.4, -23.65), ("Taltal", -70.485, -25.405),
         ("Chañaral", -70.62, -26.35), ("Caldera", -70.823, -27.067), ("Huasco coast", -71.536415178, -28.881588208),
         ("La Serena", -71.2519, -29.9027), ("Fray Jorge coast", -71.736415178, -30.631588208),
         ("Los Vilos", -71.51, -31.91), ("Valparaíso", -71.6127, -33.0472), ("Constitución", -72.412, -35.333),
         ("Concepción", -73.0503, -36.8269)]
HEAD = ("<?xml version='1.0' encoding='utf-8'?>\n<nrml xmlns=\"http://openquake.org/xmlns/nrml/0.4\" "
        "xmlns:gml=\"http://www.opengis.net/gml\">\n")
EDGE = ["faultTopEdge"] + ["intermediateEdge"] * 20


# the two models as read from their files
def edges(t):
    return [np.array(m.split(), float).reshape(-1, 3) for m in re.findall(r"<gml:posList>(.*?)</gml:posList>", t, re.S)]


def theirs():
    """Their three zones: id, edges, a, b, Mmin, Mmax."""
    t = THEIRS.read_text()
    out = []
    for m in re.finditer(r'<complexFaultSource\s+id="([^"]+)".*?</complexFaultSource>', t, re.S):
        g = re.search(r'aValue="([\d.]+)" bValue="([\d.]+)" maxMag="([\d.]+)" minMag="([\d.]+)"', m[0])
        out.append(dict(id=m[1], edges=edges(m[0]), a=float(g[1]), b=float(g[2]), mmax=float(g[3]),
                        mmin=float(g[4])))
    return out


def ours():
    """Our full margin, seismic, ML: edges and the MFD on MAGS (the same in the three scaling files)."""
    t = (OURS / "if_margin_full_own_taper_ml_seis_strasser.xml").read_text()
    a = t.index('id="interface_margin')
    s = t[a:t.index("</complexFaultSource>", a)]
    m = re.search(r'<incrementalMFD minMag="([\d.]+)" binWidth="([\d.]+)">\s*<occurRates>([^<]*)</occurRates>', s)
    r = np.array(m[3].split(), float)
    if float(m[1]) != 5.0 or float(m[2]) != 0.1 or len(r) != len(MAGS):
        raise ValueError("our margin MFD is not on MAGS")
    return dict(edges=edges(s), rates=r)


def gr_bins(a, b, mmax, mmin=5.0):
    """A truncated GR (cumulative 10^(a - b m) - 10^(a - b mmax) on [mmin, mmax]) on MAGS: each magnitude takes the
    rate of the 0.1 bin around it, cut at mmin and mmax."""
    n = lambda m: np.where(m < mmax, 10 ** (a - b * m) - 10 ** (a - b * mmax), 0.0)
    lo, hi = np.clip(MAGS - 0.05, mmin, mmax), np.clip(MAGS + 0.05, mmin, mmax)
    return n(lo) - np.where(hi >= mmax, 0.0, n(hi))


def area(es):
    from openquake.hazardlib.geo import Line, Point
    from openquake.hazardlib.geo.surface import ComplexFaultSurface
    return ComplexFaultSurface.from_fault_data([Line([Point(*p) for p in e]) for e in es], 5.0).get_area()


def cut(es, north, south):
    """The part of each edge between two latitudes, the ends interpolated at the cuts."""
    out = []
    for e in es:
        k = (e[:, 1] <= north) & (e[:, 1] >= south)
        p = [e[k]]
        for c in (north, south):
            i = np.where(np.diff(np.sign(e[:, 1] - c)) != 0)[0]
            for j in i:
                f = (c - e[j, 1]) / (e[j + 1, 1] - e[j, 1])
                p.append((e[j] + f * (e[j + 1] - e[j]))[None])
        q = np.concatenate(p)
        q = q[np.argsort(-q[:, 1] if e[0, 1] > e[-1, 1] else q[:, 1])]
        out.append(q[np.r_[True, np.abs(np.diff(q[:, 1])) > 1e-6]])
    return out


# variants
def frames():
    """The faults of each frame with their areas: T (their three zones), Ocut (our surface cut at CUTS), O (ours)."""
    th, o = theirs(), ours()
    ao = area(o["edges"])
    lat = [-15.0] + CUTS + [-46.0]
    oc = [cut(o["edges"], n, s) for n, s in zip(lat[:-1], lat[1:])]
    t = [dict(z, area=area(z["edges"]), mine=o["rates"] * area(z["edges"]) / ao,
              theirs=gr_bins(z["a"], z["b"], z["mmax"], z["mmin"])) for z in th]
    c = [dict(id=f"piece{i + 1}", edges=e, area=area(e), mine=o["rates"] * area(e) / ao) for i, e in enumerate(oc)]
    return dict(T=t, Ocut=c, O=[dict(id="margin", edges=o["edges"], area=ao, mine=o["rates"])])


def pick(f, take):
    """Each zone's MFD with the slices in take from ours, the rest from theirs."""
    k = np.zeros(len(MAGS), bool)
    for i in take:
        lo, hi = SLICES[i]
        k |= (MAGS > lo - 1e-6) & (MAGS < hi - 1e-6)
    return np.where(k, f["mine"], f["theirs"])


def only(r, i):
    lo, hi = SLICES[i]
    return np.where((MAGS > lo - 1e-6) & (MAGS < hi - 1e-6), r, 0.0)


def variants():
    """Every source variant: name -> list of (fault, rates on MAGS, scaling key); T is their file as written."""
    fr = frames()
    al, n = set(range(len(SLICES))), len(SLICES)
    v = {}
    for m in MSR:
        v[f"Ti_{m}"] = [(f, pick(f, set()), m) for f in fr["T"]]
        v[f"OT_{m}"] = [(f, pick(f, al), m) for f in fr["T"]]
        v[f"O_{m}"] = [(f, f["mine"], m) for f in fr["O"]]
    for m in ("S", "L"):
        v[f"Ocut_{m}"] = [(f, f["mine"], m) for f in fr["Ocut"]]
    for i in range(n):
        v[f"Ti_L_s{i + 1}"] = [(f, pick(f, {i}), "L") for f in fr["T"]]
        v[f"OT_S_s{i + 1}"] = [(f, pick(f, al - {i}), "S") for f in fr["T"]]
        v[f"Ti_L_only{i + 1}"] = [(f, only(pick(f, set()), i), "L") for f in fr["T"]]
        v[f"Ti_S_only{i + 1}"] = [(f, only(pick(f, set()), i), "S") for f in fr["T"]]
        v[f"OT_S_only{i + 1}"] = [(f, only(pick(f, al), i), "S") for f in fr["T"]]
        v[f"O_S_only{i + 1}"] = [(f, only(f["mine"], i), "S") for f in fr["O"]]
    return v, fr


def write(name, faults):
    """One variant as an NRML file, source ids prefixed by the variant; the MFD from its first to its last non-zero
    magnitude."""
    out = [HEAD, f'    <sourceModel name="bridge {name}">\n']
    for f, r, m in faults:
        nz = np.nonzero(r > 0)[0]
        if not len(nz):
            continue
        r = r[nz[0]:nz[-1] + 1]
        es = f["edges"]
        tags = ["faultTopEdge"] + ["intermediateEdge"] * (len(es) - 2) + ["faultBottomEdge"]
        geo = "".join(f"                <{g}><gml:LineString><gml:posList>"
                      + " ".join(f"{x:.5f} {y:.5f} {z:.3f}" for x, y, z in e)
                      + f"</gml:posList></gml:LineString></{g}>\n" for g, e in zip(tags, es))
        out.append(f'        <complexFaultSource id="{name}_{f["id"]}" name="{f["id"]}" '
                   f'tectonicRegion="Subduction Interface">\n            <complexFaultGeometry>\n{geo}'
                   f"            </complexFaultGeometry>\n            <magScaleRel>{MSR[m]}</magScaleRel>\n"
                   f"            <ruptAspectRatio>1.0</ruptAspectRatio>\n"
                   f'            <incrementalMFD minMag="{MAGS[nz[0]]:.2f}" binWidth="0.10">\n'
                   f"                <occurRates>{' '.join(f'{x:.8e}' for x in r)}</occurRates>\n"
                   f"            </incrementalMFD>\n            <rake>90.0</rake>\n        </complexFaultSource>\n")
    out.append("    </sourceModel>\n</nrml>\n")
    p = TD / "sources" / f"{name}.xml"
    p.write_text("".join(out))
    return p


def copy(name, src, pre):
    """A file of ours or theirs with its source ids prefixed by pre (no id shared across branches)."""
    t = re.sub(r'(<complexFaultSource\s+id=")', rf"\1{pre}_", Path(src).read_text())
    t = re.sub(r'<complexFaultSource\s+id="[^"]*antarctic[^"]*".*?</complexFaultSource>\s*', "", t, flags=re.S)
    p = TD / "sources" / f"{name}.xml"
    p.write_text(t)
    return p


# jobs
TREE = {k: (fs, w) for k, fs, w in J.paths("interface")}
JOBS = {
    "frame_t": dict(br=["T", "Ti_L", "Ti_S", "Ti_Th", "Ti_AH"] + [f"Ti_L_s{i + 1}" for i in range(7)]
                    + ["OT_L", "OT_S", "OT_Th", "OT_AH"] + [f"OT_S_s{i + 1}" for i in range(7)], vs30=800.0, trunc=3.0),
    "frame_o": dict(br=["Ocut_S", "Ocut_L", "O_S", "O_Th", "O_AH", "O_L"], vs30=800.0, trunc=3.0),
    "slices": dict(br=[f"{p}_only{i + 1}" for p in ("Ti_L", "Ti_S", "OT_S", "O_S") for i in range(7)], vs30=800.0, trunc=3.0),
    "tree": dict(br=list(TREE), vs30=800.0, trunc=3.0),
    "vs900": dict(br=["T", "Ti_L", "OT_S", "O_S", "O_Th", "O_AH"], vs30=900.0, trunc=3.0),
    "trunc25": dict(br=["T", "Ti_L", "O_S", "O_Th", "O_AH"], vs30=800.0, trunc=2.5),
    "trunc40": dict(br=["T", "Ti_L", "O_S", "O_Th", "O_AH"], vs30=800.0, trunc=4.0),
    # completeness (complete.py): our full margin and our seven segments refitted with other completeness tables
    "complete": dict(br=[f"{p}_{a}" for p in ("Oc", "Sc") for a in ("ref", "hg2012", "albarello2001", "automatic",
                                                                   "instrumental", "csn")], vs30=800.0, trunc=3.0),
    # their faults with each MFD parameter and the scaling taken from theirs or ours (params.py), 32 combinations
    "params": dict(br=["P_" + "".join(map(str, x)) for x in itertools.product((0, 1), repeat=5)], vs30=800.0, trunc=3.0),
    # the catalogue (catalogue.py): their fit re-done on both catalogues (their faults, Leonard), our fit on their
    # catalogue and on ours with their magnitudes (full margin, segments); our Mmax pad +0 and +0.4 (if-05 rows)
    "catalog": dict(br=["Tm_theirs_theirs", "Tm_theirs_ours", "Tm_ours_ours", "Tm_ours_theirmags_ours",
                        "Oa_theirs_ours", "Oa_ours_theirmags_ours", "Sa_theirs_ours", "Sa_ours_theirmags_ours",
                        "Opad00", "Opad04", "OTd_csn", "OTd_csn_complete", "OTd_nn", "OTd_gk", "OTa_theirs_ours",
                        "OTa_ours_theirmags_ours"], vs30=800.0, trunc=3.0),
    # the same with the completeness tables of stats-11 held (catalogue.py fixed)
    "catalog2": dict(br=["Oa_theirs_ours_T11", "Oa_ours_theirmags_ours_T11", "Sa_theirs_ours_T11",
                         "Sa_ours_theirmags_ours_T11"], vs30=800.0, trunc=3.0),
    # declustering (decluster.py): the same, on declustered catalogues (ours and the CSN's windows)
    "decluster": dict(br=[f"{p}_{m}" for p in ("Od", "Sd") for m in ("nn", "gk", "gk_gruenthal", "gk_uhrhammer", "csn",
                                                                   "csn_complete")], vs30=800.0, trunc=3.0),
}


def ini(desc, j):
    lv = J.CFG["levels"]
    imtl = ", ".join(f'"{m}": logscale({lv["min"]}, {lv["max"]}, {lv["n"]})' for m in IMTS)
    trt = J.FAM["interface"]["trt"]
    return f"""[general]
description = {desc}
calculation_mode = classical
random_seed = 23
strict = {str(J.CFG["strict"]).lower()}

[geometry]
site_model_file = site_model.csv

[logic_tree]
number_of_logic_tree_samples = 0

[erf]
rupture_mesh_spacing = {J.CFG["mesh"]}
complex_fault_mesh_spacing = {J.CFG["mesh"]}
width_of_mfd_bin = {J.CFG["mfd_bin"]}
pointsource_distance = {J.CFG["pointsource_distance"]}

[calculation]
source_model_logic_tree_file = source_lt.xml
gsim_logic_tree_file = gmm_lt.xml
investigation_time = {J.CFG["investigation_time"]}
intensity_measure_types_and_levels = {{{imtl}}}
truncation_level = {j["trunc"]}
maximum_distance = {{"{trt}": {J.FAM["interface"]["distance"]}}}

[output]
individual_rlzs = true
mean = true
poes = {" ".join(str(p) for p in J.CFG["poes"])}
"""


def build(names=None):
    (TD / "sources").mkdir(parents=True, exist_ok=True)
    v, fr = variants()
    files = {k: write(k, fs) for k, fs in v.items()}
    files["T"] = copy("T", THEIRS, "T")
    for k, x in (("Opad00", "pad00"), ("Opad04", "pad04")):
        files[k] = copy(k, OURS / f"if_margin_full_own_taper_ml_seis_{x}_strasser.xml", k)
    for i, (k, (fs, _)) in enumerate(TREE.items()):
        if len(fs) != 1:
            raise ValueError(f"{k}: {len(fs)} files")
        files[k] = copy(k, fs[0], f"t{i:02d}")
    for p in [*(TD / "sources").glob("[OST][cdam]_*.xml"), *(TD / "sources").glob("P_*.xml"),
              *(TD / "sources").glob("OT[da]_*.xml")]:
        files[p.stem] = p
    trt = J.FAM["interface"]["trt"]
    gmm, ids = G.gmms(GMMS, ["interface"]), G.labels(GMMS, ["interface"])
    st = pd.DataFrame(SITES, columns=["name", "lon", "lat"])
    for n in names or JOBS:
        j = JOBS[n]
        hd = TD / "jobs" / n
        hd.mkdir(parents=True, exist_ok=True)
        ps = [(b, [os.path.relpath(files[b], hd)], 1 / len(j["br"])) for b in j["br"]]
        J.source_tree(hd / "source_lt.xml", ps)
        J.gmm_tree(hd / "gmm_lt.xml", gmm, ids)
        s = J.CFG["site"]
        (hd / "site_model.csv").write_text("lon,lat,vs30,vs30measured,backarc,soiltype,z1pt0,z2pt5\n" + "".join(
            f"{x},{y},{j['vs30']},0,0,{s['soiltype']},{s['z1pt0']},{s['z2pt5']}\n" for x, y in zip(st.lon, st.lat)))
        desc = f"psha9 trial interface_bridge {n}"
        (hd / "job.ini").write_text(ini(desc, j))
        info = dict(name=n, description=desc, family="interface", trt=trt, kind="trial", vs30=j["vs30"],
                    truncation=j["trunc"], imts=IMTS, gmm_set=GMMS, gmm={trt: [g for g, _ in gmm[trt]]},
                    gmm_ids=ids, gmm_weights={trt: [w for _, w in gmm[trt]]}, site_names=list(st.name),
                    lonlat=st[["lon", "lat"]].to_numpy().tolist(), paths=[(k, w) for k, _, w in ps],
                    tree_weights={k: TREE[k][1] for k in j["br"] if k in TREE})
        (hd / "build.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
        print(f"{n}: {len(ps)} branches, {len(ps) * len(gmm[trt])} realizations, {len(st)} sites")
    rows = [dict(frame=k, zone=f["id"], area_km2=f["area"], **{f"N{m:g}_{w}": f[w][MAGS > m - 0.051].sum()
                                                           for w in ("mine", "theirs") if w in f for m in (5, 7, 8, 8.5, 9)})
            for k, fs in fr.items() for f in fs]
    pd.DataFrame(rows).to_csv(TD / "frames.csv", index=False, float_format="%.6g")
    print(pd.DataFrame(rows).round(4).to_string(index=False))


def run(names):
    h = R.HOSTS["local"]
    (TD / "queue.sh").write_text(R.QUEUE)
    subprocess.run(["bash", "-c", f"export OQ_NUM_CORES={h['cores']}; {h['env']}; cd {TD} || exit 1; "
                    f"nohup setsid bash queue.sh {' '.join(names or JOBS)} >> queue_local.log 2>&1 < /dev/null & "
                    "echo started"])
    print(f"log: {TD / 'queue_local.log'}")


def pull(names):
    h = R.HOSTS["local"]
    for n in names or JOBS:
        jd = TD / "jobs" / n
        if not (jd / "calc.txt").exists():
            print(f"{n}: not finished")
            continue
        t = (jd / "calc.txt").read_text().split()
        b = json.loads((jd / "build.json").read_text())
        b |= dict(calc_id=int(t[0]), host="local", run_time_s=int(t[1]),
                  datastore=str(Path(h["oqdata"]).expanduser() / f"calc_{t[0]}.hdf5"))
        (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))
        print(f"{n}: calc {t[0]}, {t[1]} s")


if __name__ == "__main__":
    k, names = sys.argv[1], sys.argv[2:]
    {"build": build, "run": run, "pull": pull,
     "status": lambda _: subprocess.run(["bash", "-c", f"tail -8 {TD}/queue_local.log"])}[k](names)
