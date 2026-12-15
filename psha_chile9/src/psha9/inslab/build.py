"""In-slab sources (D-IS-01 to D-IS-13): the rate pattern with its kernel, the depth model smoothed with that kernel,
one point source per cell (shallow and intermediate summed) and the Jujuy nest, as NRML files with the tree and
tornado manifests.

Every branch is a set of options (config/model.yaml, inslab): the tree is the three (a, b) percentiles; each tornado
row changes one option of the reference. Writes runs/inslab/<id>/ (tables/, nrml/).

Usage: python -m psha9.inslab.build
"""
import datetime
import itertools
import json

import numpy as np
import pandas as pd
import yaml
from scipy.spatial import cKDTree

from . import common as C
from . import smooth as S
from ..stats import depth as SD
from ..stats import gr as G

P, SRC, FT = C.CFG["pattern"], C.CFG["sources"], C.FT
CAL = P["calibration"]
REF, M = C.MODEL["reference"], C.MODEL
SHORT = C.CLASSES
UNC = FT["uncertainty"]
LEVEL = {"rates": "rate convention", "ab": "(a, b) percentile", "unc": "uncertainty of the fits", "pattern": "spatial pattern",
         "shape": "MFD shape", "pad": "Mmax pad", "layers": "hypocentres", "lsd": "lower zone limit", "msr": "rupture scaling",
         "cat": "catalogue", "crop": "depth of the in-slab sources", "aspect": "rupture aspect ratio"}
VALUE = {"declustered": "declustered fits (nearest neighbour)", "p05": "5th percentile", "p95": "95th percentile",
         "nb": "negative binomial", "poisson": "Poisson", "gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal",
         "gk_uhrhammer": "Uhrhammer", ("rates", "gk"): "declustered fits (Gardner–Knopoff)",
         ("rates", "gk_gruenthal"): "declustered fits (Grünthal)", ("rates", "gk_uhrhammer"): "declustered fits (Uhrhammer)", "trunc": "cut at Mmax", "one": "one layer", "nll": "NonLinLoc depths for Potin",
         "band20": "interface band ± 20 km (a bound)", "band125": "interface band ± 12.5 km (a bound)", "from50": "in-slab from 50 km down (the CSN's crop)",
         "own": "length over width of the scaling relation"}


# pattern
def events(R):
    """In-slab events from Mw mlow with sub-class weights, completeness flag and year of their bin (the full table
    with the historical steps) and the mainshock flag of every declustering option."""
    d = C.catalogue(R, P["mlow"])
    te = d.attrs["te"]
    d = d[d[[f"W_{c}" for c in SHORT]].sum(axis=1) > 0].reset_index(drop=True)
    yr, _ = G.table_years(C.full_table(R), te)
    k = G.kbin(d.mw)
    ok = (k >= 0) & (k < yr.size)
    ok[ok] = d.t.to_numpy()[ok] >= yr[k[ok]]
    d["complete"], d["yc"] = ok, np.where(ok, yr[np.clip(k, 0, yr.size - 1)], np.nan)
    for m in P["patterns"]:
        d[f"keep_{m}"] = d.event_id.isin(C.mainshocks(R, m))
    d.attrs["te"] = te
    return d


def sel(d, c, m, t0=-np.inf, t1=np.inf, until=None):
    """lon, lat, w of the complete declustered events of sub-class c ("family": all three) in [t0, t1); with `until`
    the weight is a rate over the completeness period of the event's magnitude, until - T_c(m) (D-IS-03)."""
    w = d[[f"W_{q}" for q in SHORT]].sum(axis=1) if c == "family" else d[f"W_{c}"]
    s = d.complete & d[f"keep_{m}"] & (w > 0) & (d.t >= t0) & (d.t < t1)
    w = w[s].to_numpy()
    if until is not None:
        w = w / (until - d.yc[s].to_numpy())
    return pd.DataFrame(dict(lon=d.lon[s].to_numpy(), lat=d.lat[s].to_numpy(), w=w))


def calibration(d, g, split=None, cands=None, patterns=None):
    """Test log-likelihood against n per sub-class, the family and declustering option, and the n used: the first
    local maximum from n_min; a sub-class with less test weight than min_test takes the family n."""
    split, cands = split or CAL["split"], cands or CAL["cands"]
    rows, pick = [], []
    for m in patterns or P["patterns"]:
        for c in list(SHORT) + ["family"]:
            dom = C.domain(g, c) if c != "family" else g.top.notna().to_numpy()
            tr, te = sel(d, c, m, t1=split, until=split), sel(d, c, m, t0=split)
            for n, ll in S.calibrate(tr, te, g.lon[dom].to_numpy(), g.lat[dom].to_numpy(), cands):
                rows.append(dict(option=m, unit=c, split=split, n=n, loglik=ll, train=tr.w.size, test=te.w.sum()))
    t = pd.DataFrame(rows)
    for _, q in t.groupby(["option", "unit"]):
        r = q[q.n >= CAL["n_min"]]
        t.loc[q.index, "best"] = q.n == S.first_max(r.n, r.loglik)
        t.loc[q.index, "best_all"] = q.n == S.first_max(q.n, q.loglik)
        t.loc[q.index, "dloglik"] = q.loglik - q.loglik.max()
    for m in patterns or P["patterns"]:
        fam = int(t[(t.option == m) & (t.unit == "family") & t.best].n.iloc[0])
        for c in list(SHORT) + ["family"]:
            q = t[(t.option == m) & (t.unit == c)]
            own = int(q[q.best].n.iloc[0])
            pick.append(dict(option=m, unit=c, test=q.test.iloc[0], n_own=own, n_all=int(q[q.best_all].n.iloc[0]),
                             n_family=fam, n=CAL["n_fixed"] if CAL.get("n_fixed") else
                             own if q.test.iloc[0] >= CAL["min_test"] or c == "family" else fam))
    return t, pd.DataFrame(pick)


def patterns(d, g, pick):
    """Final pattern per option and sub-class (all complete declustered events up to the end of the catalogue),
    each summing to 1 over its domain."""
    out = {}
    for m in P["patterns"]:
        p = pd.DataFrame(index=g.index)
        for c in SHORT:
            dom = C.domain(g, c)
            e = sel(d, c, m, until=d.attrs["te"])
            n = int(pick[(pick.option == m) & (pick.unit == c)].n.iloc[0])
            f = np.zeros(len(g))
            f[dom] = S.field(e.lon, e.lat, e.w, S.bandwidth(e.lon, e.lat, n), g.lon[dom], g.lat[dom])
            p[c] = f / f.sum()
        out[m] = p
    return out


# depth
def depth(R, n):
    """The STATS depth model (D-IS-04) with the slice weights smoothed with the calibrated pattern kernel: the
    depth events and the grid of the STATS run, the kernel's n set to the pattern's family n, its power and floor to
    those of the pattern kernel."""
    ev = SD.pick(pd.read_csv(R["stats"] / "depth_events.csv", low_memory=False), SD.Z["set"])
    g = SD.grid(R["data"])
    SD.K.update(nn=int(n), power=P["kernel"]["power"], hmin=P["kernel"]["floor_km"])
    res, f, f1 = SD.model(ev, g)
    return res, f, f1


# lists and sources
def lists(base, o):
    """Per sub-class: bin centres, the per-cell yearly rates of the branch o, and the fit."""
    out = {}
    for c in SHORT:
        r = o["rates"]
        f = C.fit(base["R"], c, o["shape"], "full" if r == "full" else "declustered", o["pad"], None if r in ("full", "declustered") else r)
        f = C.ab_variant(f, o["ab"], UNC[o["unc"]])
        cc, n = C.mfd(f)
        out[c] = (cc, base["pat"][o["pattern"]][c].to_numpy()[:, None] * n[None, :], f)
    return out


def hypo(D, o):
    """Hypocentres, their weights (rounded to 0.001, summing to 1) and the lower zone limit per cell."""
    if o["layers"] == "one":
        h, w = D[["h_one"]].to_numpy(), np.ones((len(D), 1))
    else:
        w = D[["w1", "w2", "w3"]].to_numpy()
        w = np.round(w / w.sum(1, keepdims=True), 3)
        w[:, 2] = np.round(1 - w[:, 0] - w[:, 1], 3)
        h = D[["h1", "h2", "h3"]].to_numpy()
    lsd = D.lsd.to_numpy() if o["lsd"] == "zone" else (D.top + float(o["lsd"]) * D.thk).to_numpy()
    f = np.ones(len(D))
    if o.get("crop", "none") != "none":
        w = w * (h >= float(o["crop"][4:]))
        f = w.sum(1)
        w = np.divide(w, f[:, None], out=np.zeros_like(w), where=f[:, None] > 0)
        w = np.round(w, 3)
        j = w.shape[1] - 1 - np.argmax(w[:, ::-1] > 0, axis=1)
        w[np.arange(len(w)), j] = np.round(1 - (w.sum(1) - w[np.arange(len(w)), j]), 3)
        w[f <= 0] = 0.0
    return h, w, lsd, f


def nps(pl):
    return "".join(f'<nodalPlane probability="{p:.3f}" strike="{s:g}" dip="{d:g}" rake="{r:g}"/>' for p, s, d, r in pl)


def aspect(o, m):
    """
    Rupture aspect ratio (length over width) at the magnitudes m.

    The option's number, or for "own" the median length over the median width of the scaling relation's own
    regressions on Mw (`sources.aspect_own`; DECISIONS "One final run", item 36).
    """
    if o["aspect"] != "own":
        return np.full(len(m), float(o["aspect"]))
    assert o["msr"] in SRC["aspect_own"], f"no length and width relations for {o['msr']} in sources.aspect_own"
    q = SRC["aspect_own"][o["msr"]]
    return 10 ** (q["L"][0] - q["W"][0] + (q["L"][1] - q["W"][1]) * np.asarray(m, float))


def bands(o, cc, r):
    """
    The sources of one cell: (first bin centre, bin rates, aspect ratio) each.

    One source with the whole list, unless the aspect ratio changes with magnitude: then the list is cut every
    `sources.aspect_bins` bins, each part a source with the ratio at its mean magnitude; a part without rate is
    left out.
    """
    if o["aspect"] != "own":
        return [(cc[0], r, float(o["aspect"]))]
    n = SRC["aspect_bins"]
    return [(cc[k], r[k:k + n], float(aspect(o, [cc[k:k + n].mean()])[0])) for k in range(0, len(cc), n) if r[k:k + n].sum() > 0]


def point(sid, lon, lat, usd, lsd, h, w, m0, rates, npl, msr, asp):
    hd = "".join(f'<hypoDepth probability="{p:.3f}" depth="{z:.2f}"/>' for p, z in zip(w, h) if p > 0)
    return (f'<pointSource id="{sid}" name="{sid}" tectonicRegion="{SRC["trt"]}">\n<pointGeometry><gml:Point><gml:pos>{lon:.3f} {lat:.3f}'
            f'</gml:pos></gml:Point><upperSeismoDepth>{usd:.2f}</upperSeismoDepth><lowerSeismoDepth>{lsd:.2f}</lowerSeismoDepth>'
            f'</pointGeometry>\n<magScaleRel>{msr}</magScaleRel><ruptAspectRatio>{round(asp, 3)}</ruptAspectRatio>\n'
            f'<incrementalMFD minMag="{m0:.2f}" binWidth="{C.DM:.2f}"><occurRates>{rates}</occurRates></incrementalMFD>\n'
            f'<nodalPlaneDist>{npl}</nodalPlaneDist>\n<hypoDepthDist>{hd}</hypoDepthDist>\n</pointSource>\n')


HEAD = '<?xml version="1.0" encoding="utf-8"?>\n<nrml xmlns:gml="http://www.opengis.net/gml" xmlns="http://openquake.org/xmlns/nrml/0.4">\n'


def guard(R, g):
    """Cells within guard km of an in-slab event of Mw >= m with in-slab weight >= w (D-IS-06)."""
    Q = SRC["guard"]
    d = C.catalogue(R)
    e = d[(d.mw >= Q["m"] - 1e-6) & (d.w_inslab >= Q["w"])]
    r = cKDTree(S.xyz(e.lon.to_numpy(), e.lat.to_numpy())).query(S.xyz(g.lon.to_numpy(), g.lat.to_numpy()))[0]
    return r * S.R <= Q["km"]


def write(nr, bid, base, o):
    """The two files of a branch (slab: shallow and intermediate summed per cell; nest). Returns the drop and rate
    rows of the branch."""
    g, D = base["g"], base["D"]
    L = lists(base, o)
    h, w, lsd, fc = hypo(D, o)
    pl = C.planes(base["R"])
    sh = g.top.to_numpy() <= SRC["shallow_top"]
    drop, rates = [], []
    for q, cl in C.CFG["groups"].items():
        cc = max((L[c][0] for c in cl), key=len)
        part = {c: fc[:, None] * np.pad(L[c][1], ((0, 0), (0, len(cc) - len(L[c][0])))) for c in cl}
        Rq = sum(part.values())
        n0 = Rq.sum(1)
        drop_f = SRC["drop"] if q == "slab" else 0.0
        on = (n0 > 0) & ((n0 >= drop_f * n0.sum()) | base["guard"])
        drop.append(dict(branch=bid, group=q, cells=int((n0 > 0).sum()), kept=int(on.sum()), dropped=int(((n0 > 0) & ~on).sum()),
                         removed=float(n0[~on].sum() / n0.sum()), m_top=float(cc[-1])))
        for c in cl:
            f = L[c][2]
            o5 = dict(branch=bid, cls=c, b=f["b"], mmax=f["mmax_bin"], corner=f["corner"], sources=int(on.sum()))
            for m in C.CFG["checks"]["ref_m"]:
                k = cc > m - C.DM / 2
                o5[f"N{m:g}"] = float(part[c][on][:, k].sum())
                o5[f"N{m:g}_all"] = float(part[c][:, k].sum())
                o5[f"fit_N{m:g}"] = float(f["rate"] * G.surv(f, m - C.DM / 2))
            rates.append(o5)
        npl = np.where(sh, nps(pl["intraslab_shallow"]), nps(pl["intraslab_intermediate"])) if q == "slab" else \
            np.full(len(g), nps(pl["jujuy_nest"]), dtype=object)
        src = []
        for j, i in enumerate(np.flatnonzero(on)):
            bs = bands(o, cc, Rq[i])
            for k, (m0, r, a) in enumerate(bs):
                sid = f"is{q[:2]}{j:05d}" + (f"m{k}" if len(bs) > 1 else "")
                src.append(point(sid, g.lon[i], g.lat[i], D.usd[i], lsd[i], h[i], w[i], m0, " ".join(f"{v:.5e}" for v in r), npl[i], o["msr"], a))
        (nr / f"is_{q}_{bid}.xml").write_text(HEAD + f'<sourceModel name="in-slab {q} {bid}">\n' + "".join(src)
                                              + "</sourceModel>\n</nrml>\n")
    return drop, rates


# branches
def bid(o):
    d = [f"{k}-{v}" for k, v in o.items() if v != REF[k]]
    return "ref" if not d else "_".join(d).replace(".", "")


def branches():
    """Tree paths and tornado rows from config/model.yaml: every branch a dict of options, the tree weights the
    product of the set weights (equal inside a set unless given, D-LT-04)."""
    T = M["tree"]
    sets = {k: dict(level=v["level"], options=v["options"], weights=v.get("weights", [1 / len(v["options"])] * len(v["options"])))
            for k, v in T.items()}
    paths = []
    for combo in itertools.product(*[list(zip(s["options"], s["weights"])) for s in sets.values()]):
        o = dict(REF, **{k: v for k, (v, _) in zip(sets, combo)})
        paths.append(dict(opts=o, weight=float(np.prod([w for _, w in combo]))))
    rows = [dict(id="reference", level="reference", value="reference", against=None, branches=[(dict(REF), 1.0)])]
    ab = list(zip(T["ab"]["options"], T["ab"]["weights"]))
    rows.append(dict(id="ab_set", level=LEVEL["ab"], value="the three (a, b) branches, whole sequences", against="reference",
                     branches=[(dict(REF, ab=a), w) for a, w in ab]))
    for k, vals in M["tornado"].items():
        for v in vals:
            if k == "unc":
                rows.append(dict(id=f"unc_{v}", level=LEVEL[k], value=VALUE.get(v, v), against="ab_set",
                                 branches=[(dict(REF, ab=a, unc=v), w) for a, w in ab]))
            else:
                rows.append(dict(id=f"{k}_{v}".replace(".", ""), level=LEVEL[k], value=VALUE.get((k, v), VALUE.get(v, str(v))), against="reference",
                                 branches=[(dict(REF, **{k: v}), 1.0)]))
    return sets, paths, rows


def base_of(cat, log=print):
    """Everything a branch needs from one base: events, calibration, patterns, the depth model with the
    calibrated kernel, the guard cells."""
    R = C.runs(cat)
    d = events(R)
    g = pd.read_csv(R["stats"] / "depth_cells.csv")
    cal, pick = calibration(d, g)
    log(f"[{cat}] n chosen: " + ", ".join(f"{r.option}/{r.unit} {r.n}" for r in pick.itertuples()))
    pat = patterns(d, g, pick)
    n = int(pick[(pick.option == P["reference"]) & (pick.unit == C.CFG["depth"]["kernel_unit"])].n.iloc[0])
    D, f, f1 = depth(R, n)
    assert np.allclose(D[["lon", "lat"]].to_numpy(), g[["lon", "lat"]].to_numpy()), "depth grid differs from depth_cells"
    log(f"[{cat}] depth kernel n {n}: zone fraction {f:.4f}, one-layer fraction {f1:.4f}")
    return dict(R=R, d=d, g=g, cal=cal, pick=pick, pat=pat, D=D, frac=(f, f1), n_depth=n, guard=guard(R, g))


def main():
    out = C.out_dir()
    if (out / "run.yaml").exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    tab, nr = out / "tables", out / "nrml"
    tab.mkdir(parents=True, exist_ok=True)
    nr.mkdir(exist_ok=True)
    sets, paths, rows = branches()
    need = {bid(o): o for o in [p["opts"] for p in paths] + [o for r in rows for o, _ in r["branches"]]}
    bases = {c: base_of(c) for c in sorted({o["cat"] for o in need.values()})}
    for c, b in bases.items():
        sfx = "" if c == "ref" else f"_{c}"
        b["cal"].round(4).to_csv(tab / f"calibration{sfx}.csv", index=False)
        b["pick"].to_csv(tab / f"kernel_n{sfx}.csv", index=False)
        pd.concat([b["g"][["lon", "lat", "top"]]] + [p.add_prefix(f"{m}_") for m, p in b["pat"].items()], axis=1).to_csv(
            tab / f"pattern{sfx}.csv", index=False, float_format="%.6e")
        b["D"].round(3).to_csv(tab / f"depth_cells{sfx}.csv", index=False)
    s0 = pd.read_csv(bases["ref"]["R"]["stats"] / "depth_cells.csv")
    D = bases["ref"]["D"]
    pd.DataFrame([{"quantity": k, "median new − stats": (D[k] - s0[k]).median(), "5 %": (D[k] - s0[k]).quantile(0.05),
                   "95 %": (D[k] - s0[k]).quantile(0.95), "max |change|": (D[k] - s0[k]).abs().max()}
                  for k in ("w1", "w2", "w3", "h1", "h2", "h3", "lsd", "h_one")]).round(4).to_csv(tab / "depth_vs_stats.csv", index=False)
    drop, rates = [], []
    for i, (b, o) in enumerate(need.items()):
        x, y = write(nr, b, bases[o["cat"]], o)
        drop += x
        rates += y
        print(f"{i + 1}/{len(need)} {b}", flush=True)
    pd.DataFrame(drop).to_csv(tab / "drop.csv", index=False)
    rt = pd.DataFrame(rates)
    rt.to_csv(tab / "rates.csv", index=False)
    files = lambda o: [f"is_{q}_{bid(o)}.xml" for q in C.CFG["groups"]]
    tree = dict(family="inslab", run=C.CFG["run"], trt=SRC["trt"], investigation_time=1.0, min_mag=C.CFG["grid"]["mmin"],
                branch_sets=[dict(id=k, level=s["level"], branches=[dict(value=v, weight=w) for v, w in zip(s["options"], s["weights"])])
                             for k, s in sets.items()],
                fixed={k: v for k, v in REF.items() if k not in sets},
                note="A path is one sourceModel: its files, its option of every set, its weight (the product).",
                paths=[dict(id=bid(p["opts"]), files=files(p["opts"]), values={k: p["opts"][k] for k in sets}, weight=p["weight"]) for p in paths])
    assert abs(sum(p["weight"] for p in tree["paths"]) - 1) < 1e-9
    torn = dict(family="inslab", run=C.CFG["run"], reference="reference",
                rows=[dict(id=r["id"], level=r["level"], value=r["value"], against=r["against"],
                           branches=[dict(id=bid(o), files=files(o), weight=w) for o, w in r["branches"]]) for r in rows])
    for r in torn["rows"]:
        assert abs(sum(b["weight"] for b in r["branches"]) - 1) < 1e-9, r["id"]
    (nr / "tree.json").write_text(json.dumps(tree, indent=1, default=float))
    (nr / "tornado.json").write_text(json.dumps(torn, indent=1, default=float))
    (nr / "branches.json").write_text(json.dumps([dict(id=b, files=files(o), options=o) for b, o in need.items()], indent=1, default=float))
    lt = "".join(f'<logicTreeBranch branchID="is_{p["id"]}"><uncertaintyModel>{" ".join(p["files"])}</uncertaintyModel>'
                 f'<uncertaintyWeight>{p["weight"]:.6f}</uncertaintyWeight></logicTreeBranch>\n' for p in tree["paths"])
    (nr / "source_lt_inslab.xml").write_text(HEAD + '<logicTree logicTreeID="lt_inslab">\n<logicTreeBranchingLevel branchingLevelID="bl_is">\n'
                                             '<logicTreeBranchSet uncertaintyType="sourceModel" branchSetID="bs_is">\n' + lt
                                             + "</logicTreeBranchSet>\n</logicTreeBranchingLevel>\n</logicTree>\n</nrml>\n")
    run = dict(date=datetime.date.today().isoformat(), reads={k: str(v.relative_to(C.ROOT)) for k, v in C.runs("ref").items()},
               reads_rows={c: {k: str(v.relative_to(C.ROOT)) for k, v in C.runs(c).items()} for c in C.CFG["catalogues"]},
               depth={c: dict(kernel_n=b["n_depth"], zone_fraction=b["frac"][0], one_layer_fraction=b["frac"][1]) for c, b in bases.items()},
               settings=C.CFG, model=M)
    (out / "run.yaml").write_text(yaml.safe_dump(run, sort_keys=False, allow_unicode=True))
    k = rt.branch == "ref"
    print(rt[k][["cls", "b", "mmax", "sources", "N5", "fit_N5", "N6", "fit_N6", "N7", "fit_N7"]].round(4).to_string(index=False))
    print(pd.DataFrame(drop).query("branch == 'ref'").to_string(index=False))
    return out


if __name__ == "__main__":
    main()
