"""Multi-fault sources of the linked systems (D-CR-17, D-MF-01; Liquiñe–Ofqui and Magallanes–Fagnano) by the
original SHERIFS code, run unchanged in its own environment (docs/methods/SHERIFS_setup.md).

A system: its traces of database A, every trace a single-fault source from Mw 6 to its Mmax, linked by whole-fault
scenarios: for the Liquiñe–Ofqui the strict set of the UCERF3 path rules at the jump distance, filtered by the Coulomb
change at every jump (the frozen stiffness); for the Fagnano the contiguous runs of its measured sections along
strike. Each branch (thickness, psi, scaling law) is one SHERIFS run per system with the slip budget psi x slip rate
per trace and a GR target with the regional b; SHERIFS spends the budget over the single faults and the scenarios.
The rates come back per source and 0.1 bin from Mmin.
"""
import json
import os
import pickle
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import toml
from pyproj import Transformer

from . import common as C
from . import faults as F

M = C.CFG["multifault"]
SY = M["systems"]
SH = M["sherifs"]
TO = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform


def system(key, db="A"):
    """
    The sources of a linked system: its traces of a database as separate sources, with `main` (a trace that links)
    and `utm`. The Liquiñe–Ofqui keeps the database row order (the frozen scenarios index it); a system with
    contiguous scenarios is ordered along strike, by the projection of the trace midpoints on its long axis.
    """
    q = SY[key]
    f = F.read(db)
    s = F.sources(f[f.system == q["name"]].reset_index(drop=True), split_system=True)
    s["main"] = s.sr >= q["main_sr"]
    s["utm"] = [np.c_[TO(*np.asarray(t).T)] for t in s.trace]
    if q["scenarios"] == "contiguous":
        pts = np.vstack(list(s.utm))
        v = np.linalg.svd(pts - pts.mean(axis=0), full_matrices=False)[2][0]
        v = v if v[0] >= 0 else -v
        mid = np.array([(u[0] + u[-1]) / 2 for u in s.utm])
        s = s.iloc[np.argsort((mid - pts.mean(axis=0)) @ v)].reset_index(drop=True)
    return s


def check_order(s, key):
    """The frozen subsection key (Coulomb file) follows the same trace order: subsection 0 of fault k starts at an end
    of trace k, within 1 km."""
    z = np.load(C.ROOT / SY[key]["coulomb"]["file"])
    for k, u in enumerate(s.utm):
        q = z["xy"][(z["fault"] == k) & (z["k"] == 0)][0, :2]
        assert min(np.hypot(*(u[0] - q)), np.hypot(*(u[-1] - q))) < 1000.0, (k, s.fid[k])
    assert np.unique(z["fault"]).size == len(s)


def pair_coulomb(s, key, jump=None):
    """Coulomb change (MPa per metre of slip) at every ordered fault pair (source a -> receiver b) closer than the
    largest jump (between subsection midpoints, so one subsection length more): the stiffness of all subsections of
    a summed on the subsection of b nearest to a."""
    jump = jump or max([M["jump"]] + list(M["jump_rows"]))
    z = np.load(C.ROOT / SY[key]["coulomb"]["file"])
    cff, fa, xy = z["cff"], z["fault"], z["xy"]
    mid = (xy[:, :2] + xy[:, 2:]) / 2
    out = {}
    n = len(s)
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            ia, ib = np.flatnonzero(fa == a), np.flatnonzero(fa == b)
            d = np.linalg.norm(mid[ib][:, None] - mid[ia][None], axis=2)
            if d.min() > (jump + M["paths"]["sub_km"]) * 1e3:
                continue
            r = ib[np.argmin(d.min(axis=1))]
            out[(a, b)] = float(np.nansum(cff[r, ia]))
    return out


def scenarios(s, key, jump, coulomb=True):
    """
    Whole-fault scenarios of a system and the table of the jumps. By the UCERF3 path rules at a jump distance
    (rupset.py) with the Coulomb filter (a scenario is kept when walked from one of its ends no jump has a negative
    change), or every contiguous run of two or more sections of a system ordered along strike (no jump distance, no
    filter).
    """
    q = SY[key]
    if q["scenarios"] == "contiguous":
        n = len(s)
        ch = [tuple(range(i, j + 1)) for i in range(n) for j in range(i + 1, n)]
        rows = [dict(scenario=" ".join(map(str, c)), n=len(c), L=float(s.L[list(c)].sum()), min_fwd=np.nan, min_bwd=np.nan, pass_coulomb=True) for c in ch]
        return ch, pd.DataFrame(rows)
    cache = C.ROOT / M["rupset_cache"] / f"{q['tag']}_j{jump:g}_msr{q['main_sr']:g}_sub{M['paths']['sub_km']:g}.json"
    if cache.exists():
        ch = [tuple(c) for c in json.loads(cache.read_text())["scenarios"]]
    else:
        from . import rupset as RS
        ch = RS.scenarios(RS.ruptures(s, jump)[0])
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(dict(note=f"whole-fault scenarios of {q['name']} ({len(s)} traces, {int(s.main.sum())} linking, fids {s.fid.iloc[0]}..{s.fid.iloc[-1]}) "
                                         f"by the path rules {M['paths']} at jump {jump:g} km, traces with slip rate >= {q['main_sr']:g} linking; "
                                         "trace indices in the order of multifault.system", scenarios=[list(c) for c in ch])))
    pc = pair_coulomb(s, key)
    rows, keep = [], []
    for c in ch:
        fwd = [pc.get((a, b), np.nan) for a, b in zip(c[:-1], c[1:])]
        bwd = [pc.get((b, a), np.nan) for a, b in zip(c[:-1], c[1:])]
        ok = all(v >= 0 for v in fwd) or all(v >= 0 for v in bwd)
        rows.append(dict(scenario=" ".join(map(str, c)), n=len(c), L=float(s.L[list(c)].sum()), min_fwd=min(fwd), min_bwd=min(bwd), pass_coulomb=ok))
        if ok or not coulomb:
            keep.append(c)
    return keep, pd.DataFrame(rows)


def budget(s, psi):
    """Slip budget per trace, mm/yr: psi times the slip rate (D-CR-08, D-CR-12); `sr_used` where a table carries it."""
    return psi * s.sr_used.to_numpy() if "sr_used" in s else psi * s.sr.to_numpy()


def members(s, extra, psi):
    """
    The members of one run and their budget: the traces of the system and, behind them, the extra single faults (rows
    of the single-fault sources), so the scenarios keep indexing the traces.
    """
    cols = ["fid", "trace", "dip", "rake", "sr"]
    if extra is None or not len(extra):
        return s[cols].reset_index(drop=True), budget(s, psi)
    x = extra[cols].assign(sr=extra.sr_used.to_numpy() if "sr_used" in extra else extra.sr.to_numpy())
    return pd.concat([s[cols], x], ignore_index=True), np.r_[budget(s, psi), budget(x, psi)]


def workdir(out):
    """A copy of the SHERIFS code inside the run folder, ready to run."""
    w = out / "sherifs"
    if not (w / "1_SHERIFS.py").exists():
        w.mkdir(parents=True, exist_ok=True)
        repo = C.ROOT.parent.parent / "SHERIFS" if not os.path.isabs(SH["repo"]) else SH["repo"]
        shutil.copy(f"{repo}/1_SHERIFS.py", w / "1_SHERIFS.py")
        shutil.copytree(f"{repo}/lib", w / "lib", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (w / "data" / "Example").mkdir(parents=True)
        shutil.copy(f"{repo}/data/Example/Background_properties.txt", w / "data" / "Example" / "Background_properties.txt")
        (w / "input" / "Example").mkdir(parents=True)
        shutil.copy(f"{repo}/input/Example/sherifs_in.toml", w / "input" / "Example" / "sherifs_in.toml")
    return w


def write_run(w, name, tag, s, bud, z, scl, chains, b, shape="GR"):
    """The input of one SHERIFS run (one system, one scaling law): sections, ruptures, background workaround, LT and
    parameters. `shape` is the target of SHERIFS's MFD_shape: "GR" the truncated line, "YC" its Youngs–Coppersmith form."""
    for d in (f"data/{name}", f"input/{name}"):
        os.makedirs(w / d, exist_ok=True)
    fs = [dict(type="Feature", geometry=dict(type="LineString", coordinates=[list(map(float, p)) for p in t]),
               properties=dict(si=k, up_s_d=0.0, lo_s_d=float(z), dip=float(s.dip[k]), oriented="E", Domain="Active Shallow Crust",
                               shear_modulus=f"{F.MU / 1e9:g}", rake=float(s.rake[k]), sr_min=float(bud[k]), sr_mean=float(bud[k]), sr_max=float(bud[k]), model=tag))
          for k, t in enumerate(s.trace)]
    json.dump(dict(type="FeatureCollection", features=fs), open(w / f"data/{name}/sections.geojson", "w"))
    xs = [p[0] for q in fs for p in q["geometry"]["coordinates"]]
    ys = [p[1] for q in fs for p in q["geometry"]["coordinates"]]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 0.5
    json.dump(dict(type="FeatureCollection", features=[dict(type="Feature", properties=dict(id=0, model=tag),
              geometry=dict(type="MultiPolygon", coordinates=[[[[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]]]))]),
              open(w / f"data/{name}/bg.geojson", "w"))
    (w / f"data/{name}/Background_properties.txt").write_text((w / "data/Example/Background_properties.txt").read_text().replace("Example", tag))
    (w / f"input/{name}/ruptures.txt").write_text("set set_1\n" + "".join(" ".join(map(str, c)) + "\n" for c in chains))
    (w / f"input/{name}/bg_seismicity.txt").write_text(f"bg {SH['bg']}\n" + " ".join(f"{v:g}" for v in SH["bg_shares"]) + "\n")
    toml.dump(dict(Models=[tag], MFD_shape=[[shape, f"{b:.3f}"]], Background=[SH["bg"]], scenario_set=["set_1"],
                   Scaling_Laws=[[scl, "Area", "m"]]), open(w / f"input/{name}/LT.toml", "w"))
    p = toml.load(w / "input/Example/sherifs_in.toml")
    p["Run_Name"] = name
    p["main"].update(faults_file=f"data/{name}/sections.geojson", rupture_file=f"input/{name}/ruptures.txt", LT_file=f"input/{name}/LT.toml")
    p["main"]["background"].update(option_bg="zone", File_bg=f"data/{name}/bg.geojson", file_prop_bg=f"data/{name}/Background_properties.txt")
    p["main"]["parameters"].update(dsr=SH["dsr"], Mmin=SH["mmin"], Mmax_range=SH["mmax_range"], nb_sample=SH["nb_sample"], Random_seed=SH["seed"],
                                   fit_quality=SH["fit_quality"])
    p["figures"].update(print="False", part_mfd="False", model_mfd="False")
    toml.dump(p, open(w / f"input/{name}/sherifs_in.toml", "w"))


# the published code never applies its seed: the generators are seeded here, then the code runs unchanged
SEEDED = ("import random, runpy, sys\nimport numpy as np\nseed = int(sys.argv[1])\nrandom.seed(seed)\nnp.random.seed(seed)\n"
          "sys.argv = ['1_SHERIFS.py', sys.argv[2]]\nrunpy.run_path('1_SHERIFS.py', run_name='__main__')\n")


def run(w, name, log, seed):
    """One SHERIFS run in its environment, the random generators seeded first (D-CR-17; Pablo, 13 Dec); raises on a
    failure."""
    with open(log, "a") as lg:
        r = subprocess.run([SH["python"], "-c", SEEDED, str(seed), f"input/{name}/sherifs_in.toml"], cwd=w, stdout=lg, stderr=lg,
                           env=dict(os.environ, MPLBACKEND="Agg", OMP_NUM_THREADS="1", PYTHONHASHSEED="0"))
    if r.returncode:
        raise RuntimeError(f"SHERIFS {name} failed, see {log}")


def read_run(w, name, nflt, bud):
    """
    The result of one run: the magnitude bins, the rates of every single fault and of every scenario (0.1 bins from
    Mmin), the scenario members and the slip left unspent per trace (share of the budget).
    """
    b = next(int(l.split("\t")[0]) for l in (w / name / "ssm" / "lt_branches_id.txt").read_text().splitlines() if l[:1].isdigit())
    p = pickle.load(open(w / name / "ssm" / f"log_b_{b}" / "mfd_1.pkl", "rb"))
    n = len(p[0])
    mags = np.round(SH["mmin"] + C.DM * np.arange(n), 2)
    flt = np.array([np.asarray(x, float)[:n] for x in p[2]])
    assert flt.shape[0] == nflt, (flt.shape, nflt)
    sc = np.array([np.asarray(x, float)[:n] for x in p[4]]) if len(p[4]) else np.zeros((0, n))
    mem = []
    for l in (w / name / "ssm" / f"log_b_{b}" / "ruptures.txt").read_text().splitlines()[1:]:
        t = l.split("\t")
        if len(t) > 1 and len(t[1].split()) > 1:
            mem.append(tuple(int(x) for x in t[1].split()))
    assert len(mem) == sc.shape[0], (len(mem), sc.shape)
    left = np.array([p[6][str(k)]["NMS"] * SH["dsr"] for k in range(nflt)]) / np.where(bud > 0, bud, 1)
    return mags, flt, mem, sc, left


def on_fault_grid(mags, r):
    """Rates on the fault grid (C.FC) from the SHERIFS bins."""
    out = np.zeros(F.NB)
    k = np.rint((mags - F.MMIN) / C.DM).astype(int)
    ok = (k >= 0) & (k < F.NB)
    np.add.at(out, k[ok], r[..., ok].T if r.ndim > 1 else r[ok])
    return out


def branch(out, key, s, chains, z, psi, scl, b, log, jump=None, coulomb=True, extra=None, shape="GR"):
    """
    One multi-fault branch of a system: SHERIFS run (or reused) `runs` times on the same input, run i seeded with
    seed + i, the rates and the slip left their mean, with the total rate of every run (the sampling spread). The
    runs still to make go `workers` at a time, each in its own folders. `shape`: the target shape (write_run).
    Arrays on the fault grid. A contiguous system has one set whatever the jump and filter, so its runs are
    shared by the rows. `extra`: single faults of the region outside the system run as members of the same SHERIFS
    model, linked by no scenario, their budget spent against the same target (D-CR-17); their rates and slip left
    come back apart (extra_rates, extra_left, extra_budget, extra_fid).
    """
    jump = M["jump"] if jump is None else jump
    q = SY[key]
    n, nx = len(s), 0 if extra is None else len(extra)
    name = (f"{q['tag']}_z{z:g}_psi{psi:g}_{scl}" + ("" if q["scenarios"] == "contiguous" else f"_j{jump:g}{'c' if coulomb else 'n'}")
            + (f"_x{nx}" if nx else "") + ("" if shape == "GR" else f"_{shape.lower()}"))
    w = workdir(out)
    s2, bud = members(s, extra, psi)
    k = SH["runs"]
    nms = [name if k == 1 else f"{name}_r{i + 1}" for i in range(k)]
    todo = [i for i in range(k) if not (w / nms[i] / "ssm" / "lt_branches_id.txt").exists()]
    for i in todo:
        write_run(w, nms[i], q["tag"], s2, bud, z, scl, chains, b, shape)
    with ThreadPoolExecutor(SH["workers"]) as ex:
        list(ex.map(lambda i: run(w, nms[i], log, SH["seed"] + i), todo))
    res = [read_run(w, nm, len(s2), bud) for nm in nms]
    mags, mem = res[0][0], res[0][2]
    assert all(r[2] == mem for r in res), name
    flt = np.mean([r[1] for r in res], axis=0)
    sc = np.mean([r[3] for r in res], axis=0) if len(mem) else np.zeros((0, len(mags)))
    left = np.mean([r[4] for r in res], axis=0)
    fr = np.array([on_fault_grid(mags, x) for x in flt])
    sr = np.array([on_fault_grid(mags, x) for x in sc]) if len(sc) else np.zeros((0, F.NB))
    tot = np.array([r[1][:n].sum() + (r[3].sum() if len(mem) else 0.0) for r in res])
    out = dict(name=name, key=key, z=z, psi=psi, scl=scl, jump=jump, coulomb=coulomb, fault_rates=fr[:n], members=mem, scenario_rates=sr,
               slip_left=left[:n], budget=bud[:n], runs=k, n6_runs=tot)
    if nx:
        out.update(extra_fid=extra.fid.to_numpy(), extra_rates=fr[n:], extra_left=left[n:], extra_budget=bud[n:])
    return out
