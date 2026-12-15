"""OpenQuake jobs of a HAZ run, one per family (D-LT-03): the full tree of a family from its tree.json, a tornado row
from its tornado.json (D-LT-06), each in runs/hazard/<run>/jobs/<name>/ with job.ini, source_lt.xml, gmm_lt.xml,
sites.csv and build.json. The source files stay in the source runs; the trees point to them by relative paths, so a
machine holding the same layout (remote.py) runs the same folder. Branch ids in the trees are the branch and path ids
of the manifests (interface: <branch>__<scaling>), read back from the datastore by post.load. On the grid
(config sites "grid") a tree is one job per chunk of sites. Ported from psha_chile8 hazard/jobs.py, build.py and
nrml.py.

Usage: [PSHA9_HAZARD_ALT=<file in config/>] python -m psha9.hazard.jobs [--run <run>] [job ...]
"""
import datetime
import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..gmm import gsims  # noqa: F401  (Contreras & Boroschek 2015, D-GMM-03)
from ..gmm import sets as G

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "hazard.yaml").read_text())
# another run of the stage (the grid, the disaggregation): PSHA9_HAZARD_ALT names a file in config/ whose keys replace
# those of hazard.yaml (dictionaries one level deep)
if os.environ.get("PSHA9_HAZARD_ALT"):
    for k, v in yaml.safe_load((ROOT / "config" / os.environ["PSHA9_HAZARD_ALT"]).read_text()).items():
        CFG[k] = {**CFG[k], **v} if isinstance(v, dict) and isinstance(CFG.get(k), dict) else v
FAM = CFG["families"]
SHORT = {v["short"]: k for k, v in FAM.items()}
HEAD = ('<?xml version="1.0" encoding="utf-8"?>\n'
        '<nrml xmlns:gml="http://www.opengis.net/gml" xmlns="http://openquake.org/xmlns/nrml/0.4">\n')
MFD = re.compile(r'(<incrementalMFD minMag="([\d.]+)" binWidth="([\d.]+)">\s*<occurRates>)([^<]*)(</occurRates>)')


def run_dir(run=None):
    return ROOT / "runs" / "hazard" / (run or CFG["run"])


def sites(names=None, chunk=None):
    """Name, lon, lat of the sites of this run (config sites), north to south: the DATA run's site file and the extra
    sites, or the grid (sites "grid": the grid file named by row, split into chunks of equal size)."""
    if CFG["sites"] == "grid":
        g = CFG["grid"]
        d = pd.read_csv(ROOT / g["file"])
        d["name"] = [f"g{i:05d}" for i in d.index]
        d = d.sort_values("lat", ascending=False, kind="stable").reset_index(drop=True)
        if chunk is not None:
            d = d.iloc[np.array_split(np.arange(len(d)), g["chunks"])[chunk]].reset_index(drop=True)
        return d[["name", "lon", "lat"]]
    d = pd.concat([pd.read_csv(ROOT / CFG["cities"]), pd.DataFrame(CFG.get("extra_sites") or [])], ignore_index=True)
    d = d.sort_values("lat", ascending=False, kind="stable").reset_index(drop=True)
    names = names if names is not None else CFG["sites"]
    if names:
        miss = set(names) - set(d.name)
        if miss:
            raise KeyError(f"no cities {sorted(miss)} in {CFG['cities']}")
        d = d.set_index("name").loc[names].reset_index()
    return d[["name", "lon", "lat"]]


def manifests(fam):
    d = ROOT / CFG["sources"][fam] / "nrml"
    return d, json.loads((d / "tree.json").read_text()), json.loads((d / "tornado.json").read_text())


def paths(fam, row=None):
    """
    Source paths of a family's tree (row None) or of one tornado row.

    Returns
    -------
    list of (label, [files], weight); files are paths in the family's nrml folder, the weights sum to 1
    """
    d, t, r = manifests(fam)
    out = []
    if row is None and fam == "interface":
        for b in t["branches"]:
            for m in t["msr"]:
                k = m["id"].removeprefix("msr_")
                out.append((f"{b['id']}__{k}", [b["files"][k]], b["weight"] * m["weight"]))
    elif row is None:
        out = [(p["id"], p["files"], p["weight"]) for p in t["paths"]]
    else:
        x = next((y for y in r["rows"] if y["id"] == row), None)
        if x is None:
            raise KeyError(f"{fam}: no tornado row {row}")
        if fam == "interface":
            for b, w in x["branches"].items():
                for m, wm in x["msr"].items():
                    k = m.removeprefix("msr_")
                    out.append((f"{b}__{k}", [x["files"][b][k]], w * wm))
        else:
            out = [(b["id"], b["files"], b["weight"]) for b in x["branches"]]
    w = sum(p[2] for p in out)
    if abs(w - 1) > 1e-6:
        raise ValueError(f"{fam} {row or 'tree'}: weights sum to {w}")
    return [(k, [d / f for f in fs], w) for k, fs, w in out]


def reference(fam):
    """Id of the family's tornado reference: the base row of level 'reference'."""
    r = manifests(fam)[2]["rows"]
    return next(x["id"] for x in r if x["against"] is None and x["level"] == "reference")


def gmm_rows(fam):
    """GMM rows of a family: the sets of config gmm_rows (default every set of config/model.yaml) that name the
    family with models or weights other than the model's and than an earlier set's."""
    seen, out = [G.gmms(None, [fam])], []
    for s in CFG.get("gmm_rows") or G.CFG["sets"]:
        g = G.gmms(s, [fam])
        if fam in G.CFG["sets"][s] and g not in seen:
            seen.append(g)
            out.append(f"gmm_{s}")
    return out


def rows(fam, ids):
    """Job specs of tornado rows and of every row they are measured against; GMM rows are gmm_<set> on the
    reference's sources; ids "all": every row of tornado.json and the GMM rows."""
    r = {x["id"]: x for x in manifests(fam)[2]["rows"]}
    ids = list(r) + gmm_rows(fam) if ids == "all" else ids
    s, out, todo = FAM[fam]["short"], {}, list(ids)
    while todo:
        k = todo.pop(0)
        if f"row_{s}_{k}" in out:
            continue
        if k.startswith("gmm_"):
            ref = reference(fam)
            job = dict(paths=paths(fam, ref), gmm=k[4:], against=f"row_{s}_{ref}")
            todo.append(ref)
        else:
            a = r[k]["against"]
            job = dict(paths=paths(fam, k), gmm=None, against=f"row_{s}_{a}" if a else None)
            todo += [a] if a else []
        out[f"row_{s}_{k}"] = dict(job, fam=fam, kind="row", row=k, mmin=CFG["mmin"].get(fam), part=1.0)
    return out


def parts(ps):
    """
    Paths grouped by their sections files and their background file, each group a job of its own; the family is the
    mixture of the groups (weights the groups' shares). OpenQuake merges the sections of every branch of a job and
    needs their ids unique (cr-20: the SHERIFS and inversion sections share the Fagnano ids). With unique ids (cr-21)
    one job still fails: the two methods' backgrounds share their 20 725 point-source ids, 6 486 of them with other
    rates, and in one job the inversion paths lose most of their background north of 39° S (haz-03, tree_cr against
    row_cr_method_u3). So a job holds one background file: the paths without a sections file, the single-fault system
    (DECISIONS item 34; its background is cut by the single-fault buffers), are the group "single", and paths of one
    sections file with different backgrounds are groups named by the last words of the background's name (cr-28: the
    inversion from Mw 6.1 under two scaling laws and from 6.2 under Wells–Coppersmith, A_t15_u3_m61 and _m62).

    Returns
    -------
    {suffix: (paths with weights summing to 1, share)}; suffix "" when there is one group
    """
    g = {}
    for p in ps:
        k = "_".join(f.stem.split("_sections_", 1)[1] for f in p[1] if "_sections_" in f.name) or "single"
        b = "_".join(sorted(f.stem for f in p[1] if "_bg_" in f.name))
        g.setdefault(k, {}).setdefault(b, []).append(p)
    if sum(len(v) for v in g.values()) == 1:
        return {"": (ps, 1.0)}
    out = {}
    for k, v in g.items():
        n = os.path.commonprefix(list(v)).rfind("_") + 1
        for b, q in v.items():
            w = sum(x[2] for x in q)
            out[k if len(v) == 1 else f"{k}_{b[n:] or 'base'}"] = ([(x, fs, c / w) for x, fs, c in q], w)
    return out


def specs():
    """Every job of this run (config jobs): the trees (on the grid one job per chunk), the tornado rows, checks (a
    tornado row alone, kind "check") and the measurement jobs of config jobs mmax (a family's tree, one job, with its
    magnitude lists ended at a magnitude, kind "mmax", model's set). The trees run the union of the GMM sets of config
    gmm_union, each model once (null: the model's set); the rows run the model's set. Every job of a family starts at
    the same magnitude (config mmin)."""
    out = {}
    n = CFG["grid"]["chunks"] if CFG["sites"] == "grid" else 1
    for f in CFG["jobs"].get("trees") or []:
        for k, (ps, w) in parts(paths(f)).items():
            for c in range(n):
                nm = "_".join(x for x in ("tree", FAM[f]["short"], k, f"c{c + 1:02d}" if n > 1 else "") if x)
                out[nm] = dict(fam=f, kind="tree", row=None, paths=ps, gmm=CFG.get("gmm_union"), against=None, part=w,
                               mmin=CFG["mmin"].get(f), chunk=c if n > 1 else None)
    for f, ids in (CFG["jobs"].get("rows") or {}).items():
        out |= rows(f, ids)
    for f, ids in (CFG["jobs"].get("checks") or {}).items():
        for k in ids:
            j = rows(f, [k])[f"row_{FAM[f]['short']}_{k}"]
            out[f"check_{FAM[f]['short']}_{k}"] = dict(j, kind="check", against=None)
    for f, m in (CFG["jobs"].get("mmax") or {}).items():
        out[f"mmax_{FAM[f]['short']}"] = dict(fam=f, kind="mmax", row=None, paths=paths(f), gmm=None, against=None,
                                              part=1.0, mmin=CFG["mmin"].get(f), mmax=m)
    return out | disagg_specs()


def rp(poe):
    """Return period (yr) of an annual probability of exceedance."""
    return int(round(-1 / np.log(1 - poe)))


def targets():
    """
    Total mean ground motion of each site, IMT and return period of the disaggregation (config disagg targets): the
    run's tables/hazard.csv (model all, set gmm); where it has none, the mean of the nearest grid point of the grid
    run.

    Returns
    -------
    DataFrame site, imt, poe, iml, source ("run" or "grid <point> <km>")
    """
    c = CFG["disagg"]["targets"]
    d = pd.read_csv(run_dir(c["run"]) / "tables" / "hazard.csv")
    d = d[(d.gmm == c["gmm"]) & (d.model == "all")][["site", "imt", "poe", "mean"]].rename(columns={"mean": "iml"})
    d["source"] = "run"
    miss = d.iml.isna()
    if miss.any():
        g = pd.read_csv(run_dir(c["grid"]) / "tables" / f"grid_{c['gmm']}.csv")
        st = sites(list(d.site.unique())).set_index("name")
        for i in d.index[miss]:
            x, y = st.loc[d.site[i], ["lon", "lat"]]
            q = g[g.imt == d.imt[i]]
            km = np.hypot((q.lon - x) * 111.2 * np.cos(np.radians(y)), (q.lat - y) * 111.2)
            j = km.idxmin()
            d.loc[i, "iml"] = q.loc[j, f"mean_{rp(d.poe[i])}"]
            d.loc[i, "source"] = f"grid {q.name[j]} {km[j]:.1f} km"
    return d.reset_index(drop=True)


def disagg_specs():
    """Disaggregation jobs (config disagg steps): per step, site and family part of the trees, one job holding the
    step's IMTs at one return period, each at its total ground motion (targets); then the tornado rows (config disagg
    rows, row_step) at their own totals (runs/hazard/<run>/row_targets.csv, written by disagg.row_targets): per row
    and site the families the row changes and the other families' trees. A model alone is a set of its own (alone_<row
    id>), added to the sets of config/model.yaml here."""
    if not CFG.get("disagg") or CFG["disagg"].get("run", CFG["run"]) != CFG["run"]:
        return {}
    c, out = CFG["disagg"], {}
    t = targets().set_index(["site", "imt", "poe"]).iml
    allst = list(sites().name)
    pick = {"key": c["key"], "other": [x for x in allst if x not in c["key"]], "all": allst}
    for s in c["steps"]:
        for n in pick[s["sites"]]:
            for f in FAM:
                for k, (ps, w) in parts(paths(f)).items():
                    slug = n.lower().replace(" ", "_")
                    im = "pga" if s["imts"] == ["PGA"] else "sa"
                    nm = "_".join(x for x in (f"dis{s['step']}", FAM[f]["short"], k, slug, im, str(rp(s["poe"]))) if x)
                    out[nm] = dict(fam=f, kind="disagg", row=None, paths=ps, gmm=None, against=None, part=w,
                                   mmin=CFG["mmin"].get(f), site=n, step=s["step"], poe=s["poe"],
                                   iml={m: float(t[n, m, s["poe"]]) for m in s["imts"]})
    f = run_dir() / "row_targets.csv"
    if not c.get("rows") or not f.exists():
        return out
    rt = pd.read_csv(f).set_index(["row", "site", "imt"]).iml
    s = c["row_step"]
    for r in c["rows"]:
        for fam, m in (r.get("alone") or {}).items():
            G.CFG["sets"][f"alone_{r['id']}"] = {fam: [m]}
        for n in pick[s["sites"]]:
            slug = n.lower().replace(" ", "_")
            for fam in FAM:
                if fam in (r.get("rows") or {}):
                    j = rows(fam, [r["rows"][fam]])[f"row_{FAM[fam]['short']}_{r['rows'][fam]}"]
                    ps = {"": (j["paths"], 1.0)}
                else:
                    ps = parts(paths(fam))
                gs = r.get("gmm") or (f"alone_{r['id']}" if fam in (r.get("alone") or {}) else None)
                for k, (p, w) in ps.items():
                    nm = "_".join(x for x in (f"dis{s['step']}", r["id"], FAM[fam]["short"], k, slug, "pga",
                                              str(rp(s["poe"]))) if x)
                    out[nm] = dict(fam=fam, kind="disagg", row=r["id"], paths=p, gmm=gs, against=None, part=w,
                                   mmin=CFG["mmin"].get(fam), site=n, step=s["step"], poe=s["poe"],
                                   iml={m: float(rt[r["id"], n, m]) for m in s["imts"]})
    return out


def weights(ws):
    """Weights as written (12 decimals), the last one taking the rounding, so OpenQuake sees a sum of 1."""
    if abs(sum(ws) - 1.0) > 1e-6:
        raise ValueError(f"weights sum to {sum(ws)}")
    out = [f"{w:.12f}" for w in ws[:-1]]
    return out + [f"{1.0 - sum(float(x) for x in out):.12f}"]


def source_tree(path, ps):
    """One sourceModel branch set; ps [(branch id, [relative files], weight)] (at most 183 branches)."""
    if len(ps) > 183:
        raise ValueError(f"{len(ps)} branches (OpenQuake limit 183)")
    br = "".join(f'<logicTreeBranch branchID="{b}"><uncertaintyModel>{" ".join(fs)}</uncertaintyModel>'
                 f"<uncertaintyWeight>{w}</uncertaintyWeight></logicTreeBranch>\n"
                 for (b, fs, _), w in zip(ps, weights([p[2] for p in ps])))
    path.write_text(HEAD + '<logicTree logicTreeID="lt_source">\n<logicTreeBranchingLevel branchingLevelID="bl1">\n'
                    f'<logicTreeBranchSet uncertaintyType="sourceModel" branchSetID="bs1">\n{br}'
                    "</logicTreeBranchSet>\n</logicTreeBranchingLevel>\n</logicTree>\n</nrml>\n")


def gmm_tree(path, gmm, ids):
    """GMM tree; gmm {trt: [(gsim text, weight)]}, ids {trt: [branch id]}."""
    lv = []
    for i, (trt, ms) in enumerate(gmm.items()):
        br = "".join(f'<logicTreeBranch branchID="{b}"><uncertaintyModel>{g}</uncertaintyModel>'
                     f"<uncertaintyWeight>{w}</uncertaintyWeight></logicTreeBranch>\n"
                     for b, (g, _), w in zip(ids[trt], ms, weights([w for _, w in ms])))
        lv.append(f'<logicTreeBranchingLevel branchingLevelID="gl{i + 1}">\n'
                  f'<logicTreeBranchSet uncertaintyType="gmpeModel" branchSetID="gs{i + 1}" '
                  f'applyToTectonicRegionType="{trt}">\n{br}</logicTreeBranchSet>\n</logicTreeBranchingLevel>\n')
    path.write_text(HEAD + '<logicTree logicTreeID="lt_gmm">\n' + "".join(lv) + "</logicTree>\n</nrml>\n")


def ini(desc, fam, mmin, model=False, iml=None):
    """job.ini text; model: the sites and their parameters from site_model.csv (a GMM needs a parameter that has no
    reference value in OpenQuake, as Idini et al. 2017 the soil type); iml: {imt: level}, a disaggregation at these
    levels (config disagg bins; every realization and their weighted mean)."""
    lv = CFG["levels"]
    imtl = ", ".join(f'"{m}": logscale({lv["min"]}, {lv["max"]}, {lv["n"]})' for m in CFG["imts"])
    im, dis = f"intensity_measure_types_and_levels = {{{imtl}}}\n", ""
    if iml:
        b = CFG["disagg"]["bins"]
        im = ""
        dis = ("iml_disagg = {" + ", ".join(f'"{m}": {v:.6g}' for m, v in iml.items()) + "}\n\n[disaggregation]\n"
               f"mag_bin_width = {b['mag']}\ndistance_bin_width = {b['dist']}\ncoordinate_bin_width = {b['coord']}\n"
               f"num_epsilon_bins = {b['eps']}\nnum_rlzs_disagg = 0\ndisagg_outputs = Mag_Dist_Eps\n")
    s = CFG["site"]
    trt = FAM[fam]["trt"]
    mm = f'minimum_magnitude = {{"{trt}": {mmin}}}\n' if mmin else ""
    geo = "site_model_file = site_model.csv\n" if model else f"""sites_csv = sites.csv

[site_params]
reference_vs30_type = inferred
reference_vs30_value = {s["vs30"]}
reference_depth_to_1pt0km_per_sec = {s["z1pt0"]}
reference_depth_to_2pt5km_per_sec = {s["z2pt5"]}
"""
    return f"""[general]
description = {desc}
calculation_mode = {"disaggregation" if iml else "classical"}
random_seed = 23
strict = {str(CFG["strict"]).lower()}

[geometry]
{geo}
[logic_tree]
number_of_logic_tree_samples = 0

[erf]
rupture_mesh_spacing = {CFG["mesh"]}
complex_fault_mesh_spacing = {CFG["mesh"]}
width_of_mfd_bin = {CFG["mfd_bin"]}
pointsource_distance = {CFG["pointsource_distance"]}

[calculation]
source_model_logic_tree_file = source_lt.xml
gsim_logic_tree_file = gmm_lt.xml
investigation_time = {CFG["investigation_time"]}
{im}truncation_level = {G.CFG["truncation"]}
maximum_distance = {{"{trt}": {FAM[fam]["distance"]}}}
{mm}{dis}
[output]
individual_rlzs = true
mean = true
""" + ("" if iml else f"poes = {' '.join(str(p) for p in CFG['poes'])}\n")


def capped(f, mmax, d):
    """
    Copy of a source file in folder d with every magnitude list ended at the bin centred on mmax: the bins above it
    are dropped, the rates below stay as they are (no moment is moved). A file holding another kind of MFD, or a list
    the pattern does not find, is refused.
    """
    txt = f.read_text()
    n = lambda m: int(np.floor((mmax - float(m[2])) / float(m[3]) + 1e-6)) + 1
    out, k = MFD.subn(lambda m: m[1] + " ".join(m[4].split()[:n(m)]) + m[5], txt)
    if set(re.findall(r"<(\w*MFD)\b", txt)) != {"incrementalMFD"} or k != txt.count("<incrementalMFD"):
        raise ValueError(f"{f.name}: magnitude lists not all read")
    d.mkdir(exist_ok=True)
    (d / f.name).write_text(out)
    return d / f.name


def build(name, job, hd=None):
    """Write the folder of one job (default runs/hazard/<run>/jobs/<name>); returns build.json as a dict. An
    unchanged job keeps its calc id. A job with mmax reads copies of its source files, in its own folder src/."""
    hd = hd or run_dir() / "jobs" / name
    hd.mkdir(parents=True, exist_ok=True)
    if job.get("mmax"):
        job = dict(job, paths=[(k, [capped(f, job["mmax"], hd / "src") for f in fs], w) for k, fs, w in job["paths"]])
    fam, trt = job["fam"], FAM[job["fam"]]["trt"]
    st = sites([job["site"]]) if job.get("site") else sites(chunk=job.get("chunk"))
    (hd / "sites.csv").write_text("lon,lat\n" + "".join(f"{x},{y}\n" for x, y in zip(st.lon, st.lat)))
    ps =[(k, [os.path.relpath(f, hd) for f in fs], w) for k, fs, w in job["paths"]]
    source_tree(hd / "source_lt.xml", ps)
    gs = job["gmm"] or G.CFG["model"]
    gmm, ids = G.gmms(gs, [fam]), G.labels(gs, [fam])
    gmm_tree(hd / "gmm_lt.xml", gmm, ids)
    from openquake.hazardlib import valid
    req = set().union(*(valid.gsim(g).REQUIRES_SITES_PARAMETERS for g, _ in gmm[trt]))
    model = "soiltype" in req
    if model:
        sv = CFG["site"]
        val = dict(vs30=sv["vs30"], vs30measured=0, z1pt0=sv["z1pt0"], z2pt5=sv["z2pt5"], soiltype=sv["soiltype"],
                   backarc=0)
        cols = ["vs30", "vs30measured"] + sorted(req - {"vs30", "vs30measured"})
        (hd / "site_model.csv").write_text("lon,lat," + ",".join(cols) + "\n" + "".join(
            f"{x},{y}," + ",".join(str(val[c]) for c in cols) + "\n" for x, y in zip(st.lon, st.lat)))
    txt = ini("", fam, job["mmin"], model, job.get("iml"))
    h = hashlib.sha1((txt + (f"mmax {job['mmax']}" if job.get("mmax") else "")).encode())
    for f in ("source_lt.xml", "gmm_lt.xml", "site_model.csv" if model else "sites.csv"):
        h.update((hd / f).read_bytes())
    desc = f"psha9 {CFG['run']} {name} {h.hexdigest()[:8]}"
    (hd / "job.ini").write_text(ini(desc, fam, job["mmin"], model, job.get("iml")))
    old = json.loads((hd / "build.json").read_text()) if (hd / "build.json").exists() else {}
    keep = {k: old[k] for k in ("calc_id", "host", "datastore", "run_time_s", "no_sources", "imtls") if k in old} \
        if old.get("description") == desc else {}
    files = sorted({os.path.relpath(f, ROOT) for _, fs, _ in job["paths"] for f in fs})
    info = dict(name=name, description=desc, family=fam, trt=trt, kind=job["kind"], row=job["row"],
                against=job["against"], gmm_set=gs, gmm={trt: [g for g, _ in gmm[trt]]}, gmm_ids=ids,
                gmm_weights={trt: [w for _, w in gmm[trt]]}, truncation=G.CFG["truncation"], mmin=job["mmin"],
                part=job["part"], site_names=list(st.name), lonlat=st[["lon", "lat"]].to_numpy().tolist(),
                paths=[(k, w) for k, _, w in ps], files=files, n_source_paths=len(ps),
                n_realizations=len(ps) * len(gmm[trt]),
                **{k: job[k] for k in ("step", "poe", "iml", "mmax") if k in job}, **keep)
    (hd / "build.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    print(f"{name}: {len(ps)} source paths, {info['n_realizations']} realizations, {len(files)} files"
          + (f", unchanged (calc {keep['calc_id']} on {keep['host']})" if keep else ""))
    return info


def main(names=None):
    sp = specs()
    rd = run_dir()
    rd.mkdir(parents=True, exist_ok=True)
    out = {n: build(n, sp[n]) for n in (names or sp)}
    y = rd / "run.yaml"
    if not y.exists():
        y.write_text(yaml.safe_dump(dict(date=str(datetime.date.today()), reads=CFG["sources"] | {"cities": CFG["cities"]},
                                         settings=CFG, gmm=G.CFG), sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if a[:1] == ["--run"]:
        CFG["run"] = a[1]
        a = a[2:]
    main(a or None)
