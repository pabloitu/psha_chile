"""Read a finished job from its OpenQuake datastore, by the labels written into its trees (LEARNINGS, Hazard): the
realizations' source and GMM branch ids and weights are checked against build.json, and the weighted mean of the
realizations against OpenQuake's mean. Ported from psha_chile8 hazard/post.py (load, mean, wquant, iml)."""
import json
from pathlib import Path

import numpy as np

from .jobs import run_dir


def labels(rl, info):
    """
    Source and GMM branch of every realization, checked against build.json: the same source branch ids, the same
    models, and each branch's summed weight equal to its weight in the trees. OpenQuake keeps the source branch ids
    as written and renames the GMM branches (gA0, gB0, ...), so a GMM is matched by its model text.

    Returns
    -------
    src, gmm (lists of branch ids per realization), w (realization weights)
    """
    trt = info["trt"]
    txt = {"".join(g.split()): k for k, g in zip(info["gmm_ids"][trt], info["gmm"][trt])}
    w = np.array([x.weight[-1] if np.ndim(x.weight) else x.weight for x in rl], float)
    src = [x.sm_lt_path[0] for x in rl]
    gm = [txt.get("".join(str(x.gsim_rlz.value[0]).split())) for x in rl]
    ws = dict(info["paths"])
    wg = dict(zip(info["gmm_ids"][trt], info["gmm_weights"][trt]))
    if set(src) != set(ws) or set(gm) != set(wg):
        raise RuntimeError(f"{info['name']}: branches of the calculation differ from build.json")
    for lab, ref in ((src, ws), (gm, wg)):
        for k, v in ref.items():
            s = w[[x == k for x in lab]].sum()
            if abs(s - v) > 1e-6:
                raise RuntimeError(f"{info['name']}: branch {k} has weight {s}, tree {v}")
    return src, gm, w


def load(job, run=None):
    """
    Curves, weights and labels of one job.

    Returns
    -------
    dict
        curves (sites, rlzs, imts, levels) in the order of build.json site_names, w (rlzs), src (source branch id
        per rlz), gmm (GMM branch id per rlz), imtls, names, info (build.json), calc_id, host, mean_check; a job with
        no source within the integration distance (build.json no_sources) gives zero curves on the tree's labels
    """
    from openquake.commonlib.datastore import read
    hd = run_dir(run) / "jobs" / job
    info = json.loads((hd / "build.json").read_text())
    if info.get("no_sources"):
        trt = info["trt"]
        ws, wg = dict(info["paths"]), dict(zip(info["gmm_ids"][trt], info["gmm_weights"][trt]))
        src, gm = [k for k in ws for _ in wg], [g for _ in ws for g in wg]
        w = np.array([ws[s] * wg[g] for s, g in zip(src, gm)])
        imtls = {k: np.asarray(v) for k, v in info["imtls"].items()}
        c = np.zeros((len(info["site_names"]), len(w), len(imtls), len(next(iter(imtls.values())))))
        return dict(curves=c, w=w / w.sum(), src=src, gmm=gm, imtls=imtls, names=info["site_names"], info=info,
                    calc_id=None, host=info["host"], mean_check=0.0)
    if info.get("datastore") is None:
        raise SystemExit(f"{job}: no datastore in {hd / 'build.json'} (not pulled)")
    f = Path(info["datastore"]).expanduser()
    ds = read(str(f if f.is_absolute() else hd / f))
    if ds["oqparam"].description != info["description"]:
        raise SystemExit(f"{job}: calc {info['calc_id']} is '{ds['oqparam'].description}', "
                         f"build is '{info['description']}'")
    lt = ds["full_lt"]
    rl = sorted(lt.get_realizations(), key=lambda x: x.ordinal)
    c = ds["hcurves-rlzs"][:][:, [x.ordinal for x in rl]].astype(float)
    st = ds["hcurves-stats"][:] if "hcurves-stats" in ds else None
    lon, lat = ds["sitecol"].lons, ds["sitecol"].lats
    imtls = {k: np.asarray(v) for k, v in ds["oqparam"].imtls.items()}
    ds.close()
    src, gm, w = labels(rl, info)

    xy = np.array(info["lonlat"])
    i = [int(np.argmin(np.hypot(lon - x, lat - y))) for x, y in xy]
    if max(np.hypot(lon[i] - xy[:, 0], lat[i] - xy[:, 1])) > 1e-4:
        raise SystemExit(f"{job}: calc {info['calc_id']} sites do not match build.json")
    r = dict(curves=c[i], w=w / w.sum(), src=src, gmm=gm, imtls=imtls, names=info["site_names"], info=info,
             calc_id=info["calc_id"], host=info["host"])
    if st is not None:
        m = np.einsum("r,srml->sml", r["w"], r["curves"])
        s = st[i, 0]
        ok = s > 1e-8
        r["mean_check"] = float(np.max(np.abs(m[ok] / s[ok] - 1))) if ok.any() else 0.0
        if r["mean_check"] > 1e-3:
            raise RuntimeError(f"{job}: realization mean and OpenQuake mean differ by {r['mean_check']:.1e}")
    return r


def mean(r):
    """Weighted mean curves (sites, imts, levels)."""
    return np.einsum("r,srml->sml", r["w"], r["curves"])


def wquant(c, w, q):
    """Weighted quantiles across realizations by OpenQuake's rule (hazardlib.stats.quantile_curve of 3.26: linear
    interpolation on the cumulative weight of the sorted curves, equal curves in the order of their weights);
    c (rlzs, levels)."""
    o = np.lexsort((np.broadcast_to(w[:, None], c.shape), c), axis=0)
    cs = np.cumsum(w[o], axis=0)
    s = np.take_along_axis(c, o, axis=0)
    return np.array([[np.interp(qq, cs[:, j], s[:, j]) for j in range(c.shape[1])] for qq in q])


def iml(curve, lv, poe):
    """Ground motion at probability poe, log-log interpolation; NaN outside the curve."""
    ok = curve > 0
    if ok.sum() < 2 or not curve[ok].min() <= poe <= curve[ok].max():
        return np.nan
    return float(np.exp(np.interp(np.log(poe), np.log(curve[ok][::-1]), np.log(lv[ok][::-1]))))


def family(fam, run=None, kind="tree", chunk=None):
    """
    The full tree of a family as one set of realizations: its tree job, or the parts of jobs.parts joined with each
    part's weights times its share (chunk: one chunk of the grid, 0-based). The source branches and their weights are
    checked against the family's tree.
    """
    from .jobs import paths, specs
    ns = [n for n, j in specs().items() if j["kind"] == kind and j["fam"] == fam and j.get("chunk") == chunk]
    rs = [load(n, run) for n in ns]
    sh = np.array([r["info"]["part"] for r in rs])
    if abs(sh.sum() - 1) > 1e-9:
        raise RuntimeError(f"{fam}: part shares sum to {sh.sum()}")
    w = np.concatenate([r["w"] * s for r, s in zip(rs, sh)])
    src = sum((r["src"] for r in rs), [])
    for k, _, v in paths(fam):
        s = w[[x == k for x in src]].sum()
        if abs(s - v) > 1e-6:
            raise RuntimeError(f"{fam}: branch {k} has weight {s} in the joined parts, tree {v}")
    r0 = rs[0]
    if any(r["names"] != r0["names"] for r in rs):
        raise RuntimeError(f"{fam}: the parts {ns} hold different sites")
    return dict(curves=np.concatenate([r["curves"] for r in rs], axis=1), w=w, src=src,
                gmm=sum((r["gmm"] for r in rs), []), imtls=r0["imtls"], names=r0["names"], jobs=ns, info=r0["info"],
                calc_id="+".join(str(r["calc_id"]) for r in rs), host="+".join(sorted({r["host"] for r in rs})),
                mean_check=max(r.get("mean_check", 0) for r in rs))


def pick(r, ids, ws=None):
    """
    The realizations of the GMM branches ids out of a job (or a family) that ran more models: each source path keeps
    its weight, the models share it by ws (in the order of ids; default equal shares).
    """
    trt = r["info"]["trt"]
    wg = dict(zip(r["info"]["gmm_ids"][trt], r["info"]["gmm_weights"][trt]))
    ws = dict(zip(ids, [1 / len(ids)] * len(ids) if ws is None else ws))
    i = np.array([g in ws for g in r["gmm"]])
    gi = np.array(r["gmm"])[i]
    w = r["w"][i] / np.array([wg[g] for g in gi]) * np.array([ws[g] for g in gi])
    if abs(w.sum() / r["w"].sum() - 1) > 1e-6:
        raise RuntimeError(f"{r['info']['name']}: models {ids} take {w.sum()} of the weight")
    return dict(r, curves=r["curves"][:, i], w=w / w.sum(), src=[x for x, k in zip(r["src"], i) if k],
                gmm=[x for x, k in zip(r["gmm"], i) if k])


def gset(r, s):
    """The realizations of GMM set s (config/model.yaml) out of a job that ran a union of sets, by the model text,
    with the set's weights (gmm.sets.weights)."""
    from ..gmm import sets as G
    trt = r["info"]["trt"]
    fam = next(f for f, x in G.TRT.items() if x == trt)
    txt = {k: "".join(g.split()) for k, g in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt])}
    want = {"".join(G.gsim(m).split()): w for m, w in zip(G.members(s, fam), G.weights(s, fam))}
    if set(want) - set(txt.values()):
        raise RuntimeError(f"{r['info']['name']}: set {s} has models the job did not run")
    ids = [k for k, v in txt.items() if v in want]
    return pick(r, ids, [want[txt[k]] for k in ids])
