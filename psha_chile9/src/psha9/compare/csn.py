"""MASCSN26, the CSN hazard model (bravo_2026), run on our setup (brief CSN_01, Q-66). Their distributed sources
(interface; crustal faults at the three couplings; 4 of the 7 background zones; no in-slab) as OpenQuake jobs in
runs/compare/<run>/jobs/: their setup (Vs30 900, their GMMs) at the 21 sites, set against their published results;
our setup (Vs30 800, their GMMs and our fitted set in one run) at the 21 sites and on the 0.05° grid of haz-05. The
trees, the queue and the reading are those of the HAZ harness (hazard.jobs, hazard.remote, hazard.post); the
settings the CSN does not state are ours. Nothing of our model or its runs is written.

Usage: python -m psha9.compare.csn <build|run|pull|status|theirs|ours|grid|maps|rates> [job ...]
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..gmm import sets as G
from ..hazard import combine as K
from ..hazard import jobs as J
from ..hazard import post as P
from ..hazard import remote as R

ROOT = J.ROOT
CFG = yaml.safe_load((ROOT / "config" / "compare.yaml").read_text())["csn"]
RD = ROOT / "runs" / "compare" / CFG["run"]
RUN = os.path.relpath(RD, ROOT / "runs" / "hazard")
SRC = ROOT / CFG["input"]
FAMS = {"interface": "if", "crustal": "cr"}


# sources and jobs
def faults():
    """The fault file of each coupling branch: ids prefixed by the branch (the three share their ids), rates times
    the branch factor."""
    out = {}
    for k, (f, x, _) in CFG["faults"].items():
        t = re.sub(r'(<simpleFaultSource\s+id=")', rf"\1{k}_", (SRC / f).read_text())
        if x != 1.0:
            t = re.sub(r"<occurRates>([^<]*)</occurRates>", lambda m: "<occurRates>" + " ".join(
                repr(float(v) * x) for v in m[1].split()) + "</occurRates>", t)
        d = RD / "sources" / f"faults_{k}.xml"
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text(t)
        out[k] = d
    return out


def paths(fam):
    """Source paths (branch id, [files], weight) of their tree for one family."""
    if fam == "interface":
        return [("csn_if", [SRC / f for f in CFG["interface"]], 1.0)]
    fs = faults()
    return [(k, [fs[k]] + [SRC / b for b in CFG["background"]], w) for k, (_, _, w) in CFG["faults"].items()]


def sites(chunk=None):
    """The 21 sites (chunk None) or one chunk of the haz-05 grid, named as there, north to south."""
    if chunk is None:
        d = pd.concat([pd.read_csv(ROOT / J.CFG["cities"]), pd.DataFrame(J.CFG["extra_sites"])], ignore_index=True)
        return d.sort_values("lat", ascending=False, kind="stable").reset_index(drop=True)[["name", "lon", "lat"]]
    d = pd.read_csv(ROOT / J.CFG["grid"]["file"])
    d["name"] = [f"g{i:05d}" for i in d.index]
    d = d.sort_values("lat", ascending=False, kind="stable").reset_index(drop=True)
    d = d.iloc[np.array_split(np.arange(len(d)), CFG["grid"]["chunks"])[chunk]]
    return d.reset_index(drop=True)[["name", "lon", "lat"]]


def specs():
    out = {}
    for f, s in FAMS.items():
        out[f"theirs_{s}"] = dict(fam=f, chunk=None, **CFG["theirs"])
        out[f"ours_{s}"] = dict(fam=f, chunk=None, **CFG["ours"])
        for c in range(CFG["grid"]["chunks"]):
            out[f"grid_{s}_c{c + 1:02d}"] = dict(CFG["ours"], fam=f, chunk=c, imts=CFG["grid"]["imts"])
    return out


def ini(desc, fam, imts, vs30, model):
    """job.ini as hazard.jobs.ini, with the IMTs and Vs30 of the job and no minimum magnitude (theirs is in the
    files: interface and background from Mw 5, faults from 6)."""
    lv, s = J.CFG["levels"], J.CFG["site"]
    imtl = ", ".join(f'"{m}": logscale({lv["min"]}, {lv["max"]}, {lv["n"]})' for m in imts)
    trt = J.FAM[fam]["trt"]
    geo = "site_model_file = site_model.csv\n" if model else f"""sites_csv = sites.csv

[site_params]
reference_vs30_type = inferred
reference_vs30_value = {vs30}
reference_depth_to_1pt0km_per_sec = {s["z1pt0"]}
reference_depth_to_2pt5km_per_sec = {s["z2pt5"]}
"""
    return f"""[general]
description = {desc}
calculation_mode = classical
random_seed = 23
strict = {str(J.CFG["strict"]).lower()}

[geometry]
{geo}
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
truncation_level = {G.CFG["truncation"]}
maximum_distance = {{"{trt}": {J.FAM[fam]["distance"]}}}

[output]
individual_rlzs = true
mean = true
poes = {" ".join(str(p) for p in J.CFG["poes"])}
"""


def build(name, j):
    """Write the folder of one job (runs/compare/<run>/jobs/<name>) and its build.json, read by hazard.post.load."""
    hd = RD / "jobs" / name
    hd.mkdir(parents=True, exist_ok=True)
    fam, trt = j["fam"], J.FAM[j["fam"]]["trt"]
    st = sites(j["chunk"])
    (hd / "sites.csv").write_text("lon,lat\n" + "".join(f"{x},{y}\n" for x, y in zip(st.lon, st.lat)))
    ps = [(k, [os.path.relpath(f, hd) for f in fs], w) for k, fs, w in paths(fam)]
    J.source_tree(hd / "source_lt.xml", ps)
    gmm, ids = G.gmms(j["gmm"], [fam]), G.labels(j["gmm"], [fam])
    J.gmm_tree(hd / "gmm_lt.xml", gmm, ids)
    from openquake.hazardlib import valid
    req = set().union(*(valid.gsim(g).REQUIRES_SITES_PARAMETERS for g, _ in gmm[trt]))
    model = "soiltype" in req
    if model:
        sv = J.CFG["site"]
        val = dict(vs30=j["vs30"], vs30measured=0, z1pt0=sv["z1pt0"], z2pt5=sv["z2pt5"], soiltype=sv["soiltype"],
                   backarc=0)
        cols = ["vs30", "vs30measured"] + sorted(req - {"vs30", "vs30measured"})
        (hd / "site_model.csv").write_text("lon,lat," + ",".join(cols) + "\n" + "".join(
            f"{x},{y}," + ",".join(str(val[c]) for c in cols) + "\n" for x, y in zip(st.lon, st.lat)))
    h = hashlib.sha1(ini("", fam, j["imts"], j["vs30"], model).encode())
    for f in ("source_lt.xml", "gmm_lt.xml", "site_model.csv" if model else "sites.csv"):
        h.update((hd / f).read_bytes())
    desc = f"psha9 compare {CFG['run']} {name} {h.hexdigest()[:8]}"
    (hd / "job.ini").write_text(ini(desc, fam, j["imts"], j["vs30"], model))
    old = json.loads((hd / "build.json").read_text()) if (hd / "build.json").exists() else {}
    keep = {k: old[k] for k in ("calc_id", "host", "datastore", "run_time_s", "no_sources", "imtls") if k in old} \
        if old.get("description") == desc else {}
    files = sorted({str(f.relative_to(ROOT)) for _, fs, _ in paths(fam) for f in fs})
    info = dict(name=name, description=desc, family=fam, trt=trt, kind="compare", vs30=j["vs30"], imts=j["imts"],
                gmm_set=j["gmm"], gmm={trt: [g for g, _ in gmm[trt]]}, gmm_ids=ids,
                gmm_weights={trt: [w for _, w in gmm[trt]]}, truncation=G.CFG["truncation"], chunk=j["chunk"],
                site_names=list(st.name), lonlat=st[["lon", "lat"]].to_numpy().tolist(),
                paths=[(k, w) for k, _, w in ps], files=files, n_realizations=len(ps) * len(gmm[trt]), **keep)
    (hd / "build.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    print(f"{name}: {len(ps)} source paths, {info['n_realizations']} realizations, {len(st)} sites"
          + (f", unchanged (calc {keep['calc_id']})" if keep else ""))
    return info


def main(names=None):
    sp = specs()
    out = {n: build(n, sp[n]) for n in (names or sp)}
    y = RD / "run.yaml"
    if not y.exists():
        y.write_text(yaml.safe_dump(dict(
            date=str(datetime.date.today()), brief="CSN_01",
            reads=dict(input=CFG["input"], results=CFG["results"], cities=J.CFG["cities"], grid=J.CFG["grid"]["file"],
                       against=[CFG["cities"], CFG["gridrun"], CFG["rates"], CFG["inslab"]]),
            settings=CFG, ours=dict({k: J.CFG[k] for k in ("site", "levels", "poes", "investigation_time", "mfd_bin",
                                                          "mesh", "pointsource_distance", "strict", "families")},
                                    truncation=G.CFG["truncation"]),
            gmm={s: G.CFG["sets"][s] for s in ("csn", "fit")}), sort_keys=False, allow_unicode=True))
    return out


# running (this machine; one OpenQuake job at a time, the HAZ queue)
def host():
    h = R.HOSTS[CFG["host"]]
    if h.get("ssh"):
        raise SystemExit(f"{CFG['host']}: only this machine is set up for the comparison runs")
    return f"export OQ_NUM_CORES={h['cores']}; {h['env']}; " if h.get("cores") else f"{h['env']}; "


def run(names):
    (RD / "queue.sh").write_text(R.QUEUE)
    subprocess.run(["bash", "-c", f"{host()}cd {RD} || exit 1; nohup setsid bash queue.sh {' '.join(names or specs())} "
                    f">> queue_{CFG['host']}.log 2>&1 < /dev/null & echo started"])
    print(f"log: {RD / ('queue_' + CFG['host'] + '.log')}")


def status(names):
    subprocess.run(["bash", "-c", f"tail -6 {RD}/queue_{CFG['host']}.log; uptime"])


def pull(names):
    h = R.HOSTS[CFG["host"]]
    for n in names or specs():
        jd = RD / "jobs" / n
        if not (jd / "calc.txt").exists():
            print(f"{n}: not finished")
            continue
        t = (jd / "calc.txt").read_text().split()
        b = json.loads((jd / "build.json").read_text())
        if t[0] == "none":
            lv = J.CFG["levels"]
            b |= dict(host=CFG["host"], run_time_s=int(t[1]), datastore=None, no_sources=True,
                      imtls={m: np.geomspace(lv["min"], lv["max"], lv["n"]).tolist() for m in b["imts"]})
        else:
            b |= dict(calc_id=int(t[0]), host=CFG["host"], run_time_s=int(t[1]),
                      datastore=str(Path(h["oqdata"]).expanduser() / f"calc_{t[0]}.hdf5"))
        (jd / "build.json").write_text(json.dumps(b, indent=1, ensure_ascii=False))
        print(f"{n}: calc {t[0]}, {t[1]} s")


# reading
def load(name, s=None):
    """One job read by its labels (hazard.post.load), GMM set s read out of the union."""
    r = P.load(name, RUN)
    return P.gset(r, s) if s else r


def gridfam(s, sset):
    """One family on the whole grid: the chunks joined along the sites, the realizations of GMM set sset."""
    rs = [load(f"grid_{s}_c{c + 1:02d}", sset) for c in range(CFG["grid"]["chunks"])]
    return dict(rs[0], curves=np.concatenate([r["curves"] for r in rs]), names=sum((r["names"] for r in rs), []),
                lonlat=np.concatenate([np.array(r["info"]["lonlat"]) for r in rs]))


def ims(c, lv, poe):
    return np.array([P.iml(x, lv, poe) for x in c])


def published():
    """Their published results (Vs30 900) and the levels at which each column is capped (the top of their levels:
    more than one point at exactly the column's maximum)."""
    d = pd.read_csv(ROOT / CFG["results"])
    cap = {c: d[c].max() for c in d.columns[2:] if (d[c] == d[c].max()).sum() > 1}
    return d, cap


def nearest(d, lon, lat):
    """Index of and distance (km) to the nearest point of d for each (lon, lat)."""
    from scipy.spatial import cKDTree
    c = np.cos(np.radians(-35.0))
    t = cKDTree(np.c_[d.lon.to_numpy() * c, d.lat.to_numpy()])
    km, i = t.query(np.c_[np.asarray(lon) * c, np.asarray(lat)])
    return i, 111.2 * km


def col(imt, poe):
    return f"{imt}-{0.1 if J.rp(poe) == 475 else 0.02}"


# tables
def theirs():
    """
    Step 2, their setup at the 21 sites: interface, crustal (faults and the 4 distributed background zones) and the
    two combined, against their published value at the nearest point of their grid; the shares of their published
    total that the two families carry (each family's rate at the published value over the total's), the rest being
    the parts not distributed (in-slab, 3 background zones) and the GMM left out (Contreras & Boroschek 2015).

    Returns
    -------
    DataFrame, written to tables/theirs.csv
    """
    rs = {f: load(f"theirs_{s}") for f, s in FAMS.items()}
    st = sites()
    d, cap = published()
    i, km = nearest(d, st.lon, st.lat)
    out = []
    for m, imt in enumerate(CFG["theirs"]["imts"]):
        lv = rs["interface"]["imtls"][imt]
        mu = {f: P.mean(r)[:, m] for f, r in rs.items()}
        both = K.mean([(r["curves"][:, :, [m]], r["w"]) for r in rs.values()])[:, 0]
        for poe in J.CFG["poes"]:
            c = col(imt, poe)
            for k, x in st.iterrows():
                pub = d[c].iloc[i[k]]
                o = dict(site=x["name"], lat=x.lat, imt=imt, rp=J.rp(poe), csn_g=pub, csn_km=km[k],
                         capped=bool(c in cap and np.isclose(pub, cap[c])),
                         interface_g=P.iml(mu["interface"][k], lv, poe), crustal_g=P.iml(mu["crustal"][k], lv, poe),
                         both_g=P.iml(both[k], lv, poe))
                for f in rs:
                    lr = np.log(np.maximum(K.rate(mu[f][k]), 1e-300))
                    o[f"{f}_share"] = np.exp(np.interp(np.log(pub), np.log(lv), lr)) / K.rate(poe) \
                        if pub > 0 else np.nan
                out.append(o)
    t = pd.DataFrame(out)
    t["ratio"] = t.both_g / t.csn_g
    t["rest_share"] = 1 - t.interface_share - t.crustal_share
    (RD / "tables").mkdir(exist_ok=True)
    t.to_csv(RD / "tables" / "theirs.csv", index=False, float_format="%.5g")
    return t


def ours():
    """
    Step 3, our setup at the 21 sites: per family and the two combined, their sources with their GMMs (csn) and with
    our fitted set (fit), against our sources with the same two sets (haz-03), and our total against their published
    total at the nearest point of their grid (PGA and SA(1.0); Vs30 900, theirs).

    Returns
    -------
    DataFrame (long: site, imt, rp, family, case, g), written to tables/sites.csv
    """
    h = pd.read_csv(J.run_dir(CFG["cities"]) / "tables" / "hazard.csv")
    st = sites()
    d, cap = published()
    i, _ = nearest(d, st.lon, st.lat)
    out = []
    for gs in ("csn", "fit"):
        rs = {f: load(f"ours_{s}", gs) for f, s in FAMS.items()}
        for m, imt in enumerate(CFG["ours"]["imts"]):
            lv = rs["interface"]["imtls"][imt]
            mu = {f: P.mean(r)[:, m] for f, r in rs.items()}
            mu["both"] = K.mean([(r["curves"][:, :, [m]], r["w"]) for r in rs.values()])[:, 0]
            for poe in J.CFG["poes"]:
                for f, c in mu.items():
                    out += [dict(site=n, imt=imt, rp=J.rp(poe), family=f, case=f"theirs_{gs}", g=P.iml(c[k], lv, poe))
                            for k, n in enumerate(st.name)]
    for _, x in h[h.gmm.isin(["csn", "fit"])].iterrows():
        out.append(dict(site=x.site, imt=x.imt, rp=J.rp(x.poe), family=x.model, case=f"ours_{x.gmm}", g=x["mean"]))
    for imt in ("PGA", "SA(1.0)"):
        for poe in J.CFG["poes"]:
            c = col(imt, poe)
            out += [dict(site=n, imt=imt, rp=J.rp(poe), family="all", case="csn_published", g=d[c].iloc[i[k]],
                         capped=bool(c in cap and np.isclose(d[c].iloc[i[k]], cap[c])))
                    for k, n in enumerate(st.name)]
    t = pd.DataFrame(out)
    t.to_csv(RD / "tables" / "sites.csv", index=False, float_format="%.5g")
    return t


def grid():
    """Their sources on the grid (PGA, mean, per family and the two combined, csn and fit; once every grid job is
    pulled), their published values interpolated to the grid (linear, Vs30 900), and our haz-05 values beside them:
    tables/grid.csv."""
    from scipy.interpolate import LinearNDInterpolator
    g = pd.read_csv(J.run_dir(CFG["gridrun"]) / "tables" / "grid_fit.csv")[["name", "lon", "lat"]]
    for s in ("fit", "csn"):
        o = pd.read_csv(J.run_dir(CFG["gridrun"]) / "tables" / f"grid_{s}.csv").set_index("name")
        for poe in J.CFG["poes"]:
            for c in ("mean", "interface_mean", "inslab_mean", "crustal_mean"):
                g[f"ours_{s}_{c.replace('_mean', '').replace('mean', 'all')}_{J.rp(poe)}"] = \
                    o.loc[g["name"], f"{c}_{J.rp(poe)}"].to_numpy()
    done = all("datastore" in json.loads((RD / "jobs" / n / "build.json").read_text())
               for n in specs() if n.startswith("grid_"))
    for s in ("csn", "fit") if done else ():
        rs = {f: gridfam(x, s) for f, x in FAMS.items()}
        idx = {n: k for k, n in enumerate(rs["interface"]["names"])}
        k = [idx[n] for n in g["name"]]
        lv = rs["interface"]["imtls"]["PGA"]
        mu = {f: P.mean(r)[:, 0] for f, r in rs.items()}
        mu["both"] = K.mean([(r["curves"][:, :, [0]], r["w"]) for r in rs.values()])[:, 0]
        for poe in J.CFG["poes"]:
            for f, c in mu.items():
                g[f"theirs_{s}_{f}_{J.rp(poe)}"] = ims(c[k], lv, poe)
    d, cap = published()
    for poe in J.CFG["poes"]:
        c = col("PGA", poe)
        f = LinearNDInterpolator(np.c_[d.lon, d.lat], d[c])
        g[f"csn_published_{J.rp(poe)}"] = f(g.lon, g.lat)
        g[f"csn_capped_{J.rp(poe)}"] = np.isclose(g[f"csn_published_{J.rp(poe)}"], cap[c]) if c in cap else False
    g.to_csv(RD / "tables" / "grid.csv", index=False, float_format="%.5g")
    return g


# maps
def draw(g, z, path, tag, label, norm, cmap, ticks, extend):
    """One grid column as a map in the layout of hazard.grid.maps (three latitude bands side by side on the colour
    basemap with the trench, the grid as a mesh, the tag in the last panel)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ..common.plots import apply, maps as M
    from ..hazard import grid as H
    apply(size=8)
    lo, la = np.round((g.lon - g.lon.min()) / 0.05).astype(int), np.round((g.lat - g.lat.min()) / 0.05).astype(int)
    xs = g.lon.min() + (np.arange(lo.max() + 2) - 0.5) * 0.05
    ys = g.lat.min() + (np.arange(la.max() + 2) - 0.5) * 0.05
    a = np.full((len(ys) - 1, len(xs) - 1), np.nan)
    a[la, lo] = np.where(np.isfinite(z), z, np.nan)
    es = []
    for b in M.bands(3, [g.lon.min() - H.PAD, g.lon.max() + H.PAD, g.lat.min() - H.PAD, g.lat.max() + H.PAD]):
        x = g[(g.lat <= b[3]) & (g.lat >= b[2])]
        es.append([x.lon.min() - H.PAD, x.lon.max() + H.PAD, b[2], b[3]])
    bx = [M.box(e) for e in es]
    ws, h = [b[1] - b[0] for b in bx], bx[0][3] - bx[0][2]
    W, gap, cb = M.CFG["width"], 0.06, 0.8
    ph = (W - 2 * gap) * h / sum(ws)
    fig = plt.figure(figsize=(W, ph + cb))
    gs = fig.add_gridspec(1, 3, width_ratios=ws, left=0, right=1, top=1, bottom=cb / (ph + cb), wspace=gap / (W / 3))
    for i, e in enumerate(es):
        ax = M.domain_map(fig, (gs[i],), e, labels="inside", trench=True)
        pc = ax.pcolormesh(xs, ys, a, transform=M.PC, cmap=cmap, zorder=1.5, shading="flat", norm=norm, alpha=0.85)
    ax.text(0.97, 0.97, tag, transform=ax.transAxes, ha="right", va="top")
    cax = fig.add_axes([0.2, 0.55 * cb / (ph + cb), 0.6, 0.1 * cb / (ph + cb)])
    c = fig.colorbar(pc, cax=cax, orientation="horizontal", extend=extend)
    c.set_ticks(ticks, labels=[f"{x:g}" for x in ticks])
    c.ax.minorticks_off()
    c.set_label(label)
    for ext in ("png", "pdf"):
        fig.savefig(f"{path}.{ext}", dpi=300, facecolor="white")
    plt.close(fig)


def maps():
    """Their published PGA 475 yr on our grid; our PGA 475 yr (fit) over theirs as published; and, once their
    sources have run on the grid, our interface over theirs with the same GMMs (fit), the sources alone."""
    from matplotlib.colors import LogNorm
    from ..hazard import grid as H
    g = pd.read_csv(RD / "tables" / "grid.csv")
    fd = RD / "figs"
    fd.mkdir(exist_ok=True)
    pga = dict(norm=LogNorm(H.VMIN, H.VMAX), cmap="magma", ticks=H.LEVELS, extend="min")
    rat = dict(norm=LogNorm(0.5, 2.0), cmap="RdBu_r", ticks=[0.5, 0.67, 0.8, 1, 1.25, 1.5, 2], extend="both")
    draw(g, g.csn_published_475, fd / "csn_published_475", "PGA 475 yr\nMASCSN26 as published",
         "mean PGA $[g]$, Vs30 900 m/s", **pga)
    draw(g, g.ours_fit_all_475 / g.csn_published_475, fd / "ratio_475",
         "PGA 475 yr\nours (GMMs fit, Vs30 800)\nover MASCSN26 as published\n(Vs30 900)", "ours / theirs", **rat)
    if "theirs_fit_interface_475" in g:
        t = g.theirs_fit_interface_475.where(g.theirs_fit_interface_475 >= H.VMIN)
        draw(g, g.ours_fit_interface_475 / t, fd / "interface_ratio_475",
             f"PGA 475 yr, interface\nour sources over theirs,\nboth with GMMs fit,\nVs30 800; where theirs\n"
             f"≥ {H.VMIN:g} g (their interface\nends at 45° S)", "ours / theirs", **rat)
        draw(g, g.theirs_csn_both_475, fd / "csn_sources_475",
             "PGA 475 yr, MASCSN26 sources\ninterface and crustal as\ndistributed (no in-slab;\n4 of 7 background zones),\n"
             "their GMMs; crustal:\nArteta et al. (2023), out of\nrange for long ruptures", "mean PGA $[g]$, Vs30 800 m/s",
             **pga)
    print(f"wrote {fd}")


# the coast of 26-32° S: rates of Mw >= 7, 8, 8.5
def zone6(ms):
    """Rates of Mw >= ms of the CSN's in-slab zone 6: its truncated Gutenberg-Richter (config zone6)."""
    z = CFG["zone6"]
    return [max(0.0, 10 ** (z["a"] - z["b"] * M) - 10 ** (z["a"] - z["b"] * z["mmax"])) for M in ms]


def counts(f, msr=None, lats=None, ms=None):
    """Rates of ruptures of Mw >= each of ms (default config mags) whose centre lies in each latitude band of config
    coast, from the ruptures OpenQuake builds out of file f (mesh as ours), and the file's totals."""
    from openquake.hazardlib import nrml, sourceconverter
    sc = sourceconverter.SourceConverter(investigation_time=1.0, rupture_mesh_spacing=J.CFG["mesh"],
                                         complex_fault_mesh_spacing=J.CFG["mesh"], width_of_mfd_bin=J.CFG["mfd_bin"])
    ms, bands = ms or CFG["mags"], lats or CFG["coast"]
    out = np.zeros((len(bands) + 1, len(ms)))
    for grp in nrml.to_python(str(f), sc):
        for s in grp:
            if s.source_id.startswith("antarctic"):
                continue
            for r in s.iter_ruptures():
                if r.mag < ms[0] - 1e-6:
                    continue
                y = r.hypocenter.latitude
                for j, M in enumerate(ms):
                    if r.mag >= M - 1e-6:
                        out[-1, j] += r.occurrence_rate
                        for b, (n, sth) in enumerate(bands):
                            if sth <= y < n:
                                out[b, j] += r.occurrence_rate
    return out


def rates():
    """
    Interface and in-slab rates of Mw >= 7, 8, 8.5 on the bands of config coast (our seg4 and seg3), theirs against
    ours. Theirs: interface zone 2 from the ruptures of their file, by rupture centre; in-slab zone 6 of bravo_2026
    Table 16 (p. 56; config zone6; not distributed; the zone is 25-31° S, p. 38), given whole.
    Ours: the segments from if-05 rates.csv (seg4, seg3); the full margin from rates.csv times the share of its rate
    centred in each band (the ruptures of the fit file, msr Strasser); the in-slab from the point sources of the
    is-04 tree in each band.

    Returns
    -------
    DataFrame written to tables/coast_rates.csv
    """
    ms, bands = CFG["mags"], CFG["coast"]
    tag = [f"{-n:g}-{-s:g}S" for n, s in bands]
    rows = []
    c = counts(SRC / CFG["interface"][0])
    for b, t in enumerate(tag):
        rows.append(dict(model="CSN", family="interface", band=t, what="zone 2, ruptures centred in band",
                         **{f"N{M:g}": c[b, j] for j, M in enumerate(ms)}))
    n = zone6(ms)
    rows.append(dict(model="CSN", family="inslab", band="zone 6 (about 25-31S), whole",
                     what="Table 16 Weichert a {a}, b {b}, Mmax {mmax}".format(**CFG["zone6"]), **{f"N{M:g}": v for M, v in zip(ms, n)}))
    rc = pd.read_csv(ROOT / CFG["rates"] / "tables" / "rates.csv")
    seg = {"seg4": tag[0], "seg3": tag[1]}
    for _, x in rc[rc.source.isin(seg) & (rc.weight > 0)].iterrows():
        rows.append(dict(model="ours", family="interface", band=seg[x.source], what=x.id, weight=x.weight,
                         **{f"N{M:g}": x[f"N{M:g}"] for M in ms}))
    nd = ROOT / CFG["rates"] / "nrml"
    fr = counts(nd / "if_margin_full_own_taper_ml_seis_strasser.xml")
    for _, x in rc[(rc.geometry == "margin") & (rc.source == "interface") & (rc.weight > 0)].iterrows():
        for b, t in enumerate(tag):
            rows.append(dict(model="ours", family="interface", band=t, what=x.id, weight=x.weight,
                             **{f"N{M:g}": x[f"N{M:g}"] * fr[b, j] / fr[-1, j] for j, M in enumerate(ms)}))
    tr = json.loads((ROOT / CFG["inslab"] / "nrml" / "tree.json").read_text())
    for p in tr["paths"]:
        r = np.zeros((len(bands), len(ms)))
        for f in p["files"]:
            r += inslab(ROOT / CFG["inslab"] / "nrml" / f, bands, ms)
        for b, t in enumerate(tag):
            rows.append(dict(model="ours", family="inslab", band=t, what=p["id"], weight=p["weight"],
                             **{f"N{M:g}": r[b, j] for j, M in enumerate(ms)}))
    d = pd.DataFrame(rows)
    d.to_csv(RD / "tables" / "coast_rates.csv", index=False, float_format="%.5g")
    o = d[d.model == "ours"].copy()
    o["group"] = np.where(o.family == "inslab", "tree", o.what.str.split("_").str[0] + " "
                          + np.where(o.what.str.endswith("geo08"), "moment-constrained", "seismic"))
    n = [f"N{M:g}" for M in ms]
    s = []
    for keys, x in list(o.groupby(["family", "band", "group"])) + list(o.groupby(["family", "band"])):
        s.append(dict(zip(["family", "band", "group"], keys + ("tree",) * (3 - len(keys))), weight=x.weight.sum(),
                      **{k: (x[k] * x.weight).sum() / x.weight.sum() for k in n}))
    s = pd.DataFrame(s).drop_duplicates(["family", "band", "group"], keep="last")
    s = pd.concat([d[d.model == "CSN"].assign(group="CSN")[["family", "band", "group"] + n], s.assign(model="ours")])
    s.to_csv(RD / "tables" / "coast_rates_summary.csv", index=False, float_format="%.5g")
    return s


def gr():
    """
    Cumulative MFDs per degree of latitude on the coast bands (config coast), theirs against ours, Mw 5.0-9.6.
    Interface: theirs from the ruptures of zone 2 centred in the band; our segments from the MFD of seg4 and seg3 in
    each segmented branch file; our full margin from the ruptures of its files centred in the band (Strasser
    scaling); the tree mean with the if-05 weights. In-slab on the two bands together: theirs zone 6 of Table 16 over
    its 6° (25-31° S, p. 38); ours the point sources of the is-04 tree in the bands.

    Returns
    -------
    DataFrame (family, band, model, weight, M, N per yr per degree), written to tables/gr_coast.csv
    """
    import xml.etree.ElementTree as ET
    ms = list(np.round(np.arange(5.0, 9.65, 0.1), 2))
    bands = CFG["coast"]
    tag = [f"{-n:g}-{-s:g}S" for n, s in bands]
    deg = [n - s for n, s in bands]
    rows = []

    def add(fam, band, model, w, n, d):
        rows.extend(dict(family=fam, band=band, model=model, weight=w, M=M, N=v / d) for M, v in zip(ms, n))

    c = counts(SRC / CFG["interface"][0], ms=ms)
    for b, t in enumerate(tag):
        add("interface", t, "CSN", 1.0, c[b], deg[b])
    rc = pd.read_csv(ROOT / CFG["rates"] / "tables" / "rates.csv").drop_duplicates("id")
    nd = ROOT / CFG["rates"] / "nrml"
    for _, x in rc[rc.weight > 0].iterrows():
        f = nd / f"if_{x.id}_strasser.xml"
        if x.geometry == "margin":
            c = counts(f, ms=ms)
            for b, t in enumerate(tag):
                add("interface", t, x.id, x.weight, c[b], deg[b])
            continue
        root = ET.parse(f).getroot()
        ns = root.tag.split("}")[0] + "}"
        for s in root.iter(ns + "complexFaultSource"):
            seg = s.get("name")
            if seg not in ("seg4", "seg3"):
                continue
            m = s.find(ns + "incrementalMFD")
            r = np.array(m.find(ns + "occurRates").text.split(), float)
            cm = float(m.get("minMag")) + float(m.get("binWidth")) * np.arange(len(r))
            b = 0 if seg == "seg4" else 1
            add("interface", tag[b], x.id, x.weight, [r[cm >= M - 1e-6].sum() for M in ms], deg[b])
    add("inslab", "26-32S", "CSN", 1.0, zone6(ms), CFG["zone6"]["degrees"])
    tr = json.loads((ROOT / CFG["inslab"] / "nrml" / "tree.json").read_text())
    for p in tr["paths"]:
        r = sum(inslab(ROOT / CFG["inslab"] / "nrml" / f, bands, ms) for f in p["files"]).sum(0)
        add("inslab", "26-32S", p["id"], p["weight"], r, sum(deg))
    d = pd.DataFrame(rows)
    o = d[d.model != "CSN"]
    t = (o.assign(wN=o.N * o.weight).groupby(["family", "band", "M"])
         .apply(lambda x: x.wN.sum() / x.weight.sum(), include_groups=False).rename("N").reset_index())
    d = pd.concat([d, t.assign(model="ours, tree", weight=1.0)], ignore_index=True)
    d.to_csv(RD / "tables" / "gr_coast.csv", index=False, float_format="%.6g")
    return d


def grfig():
    """The cumulative MFDs per degree of gr(): seg4 and seg3 bands for the interface, the two together for the
    in-slab; CSN black, our tree thick, our branches thin by kind."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ..common.plots import apply, darkgrid
    apply(size=8)
    d = pd.read_csv(RD / "tables" / "gr_coast.csv")
    pn = [("interface", "26-29.9S", "interface, 26–29.9° S (our seg4)"),
          ("interface", "29.9-32S", "interface, 29.9–32° S (our seg3)"), ("inslab", "26-32S", "in-slab, 26–32° S")]
    sty = {"seg": ("#4682b4", "--"), "margin": ("#4682b4", ":"), "geo08": ("#c0141c", "-")}
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True, layout="constrained")
    for ax, (f, b, tag) in zip(axs, pn):
        x = d[(d.family == f) & (d.band == b)]
        for m, y in x.groupby("model"):
            y = y[y.N > 0]
            if m == "CSN":
                ax.plot(y.M, y.N, color="k", lw=1.8, label="CSN", zorder=4)
            elif m == "ours, tree":
                ax.plot(y.M, y.N, color="#4682b4" if f == "interface" else "#8b0000", lw=2.2, label="ours, tree mean",
                        zorder=3)
            elif f == "interface":
                k = "geo08" if m.startswith("seg") and m.endswith("geo08") else m.split("_")[0]
                lab = {"seg": "ours, segments, seismic", "margin": "ours, full margin",
                       "geo08": "ours, segments, moment-constrained"}[k]
                ax.plot(y.M, y.N, color=sty[k][0], ls=sty[k][1], lw=0.8, alpha=0.8, label=lab, zorder=2)
            else:
                ax.plot(y.M, y.N, color="#8b0000", ls="--", lw=0.8, alpha=0.8, label="ours, branches", zorder=2)
        ax.set_yscale("log")
        ax.set_xlim(5, 9.6)
        ax.set_ylim(1e-5, 3)
        ax.set_xlabel("Mw")
        ax.text(0.97, 0.97, tag, transform=ax.transAxes, ha="right", va="top")
        darkgrid(ax)
    axs[0].set_ylabel("N(≥ Mw) per yr per degree of latitude")
    hs = {}
    for ax in axs:
        for h, lab in zip(*ax.get_legend_handles_labels()):
            hs.setdefault(lab, h)
    fig.legend(hs.values(), hs.keys(), loc="outside lower center", ncol=4, frameon=False)
    fd = RD / "figs"
    for ext in ("png", "pdf"):
        fig.savefig(fd / f"gr_coast.{ext}", dpi=200, facecolor="white")
    plt.close(fig)


def inslab(f, bands, ms):
    """Rates of Mw >= ms of the point sources of f in each latitude band (incremental MFDs, bin centres)."""
    import xml.etree.ElementTree as ET
    out = np.zeros((len(bands), len(ms)))
    root = ET.parse(f).getroot()
    ns = root.tag.split("}")[0] + "}"
    for s in root.iter(ns + "pointSource"):
        y = float(s.find(f".//{{http://www.opengis.net/gml}}pos").text.split()[1])
        b = next((k for k, (n, sth) in enumerate(bands) if sth <= y < n), None)
        if b is None:
            continue
        m = s.find(ns + "incrementalMFD")
        r = np.array(m.find(ns + "occurRates").text.split(), float)
        c = float(m.get("minMag")) + float(m.get("binWidth")) * np.arange(len(r))
        for j, M in enumerate(ms):
            out[b, j] += r[c >= M - 1e-6].sum()
    return out


if __name__ == "__main__":
    cmd, js = sys.argv[1], sys.argv[2:]
    pd.set_option("display.width", 220)
    f = {"build": main, "run": run, "status": status, "pull": pull, "theirs": lambda _: theirs(),
         "ours": lambda _: ours(), "grid": lambda _: grid(), "maps": lambda _: maps(), "rates": lambda _: rates(),
         "gr": lambda _: gr(), "grfig": lambda _: grfig()}[cmd]
    r = f(js or None)
    if isinstance(r, pd.DataFrame):
        print(r.round(4).to_string(index=False))
