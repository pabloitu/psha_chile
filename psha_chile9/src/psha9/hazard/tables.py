"""Tables of a HAZ run, every number with the calc ids it comes from: hazard per GMM set, city, IMT and family and the
three families combined in rate space (mean and quantiles, D-LT-03; a family run in parts is their mixture,
post.family; the trees run the union of the sets, each set read out by its models, post.gset), the mean of every
model alone, and the tornado rows against the row each is measured against (D-LT-06), alone and in the total; the
family shares; psha_chile8 and an earlier run against this one; the lighter interface settings against the full ones
(Q-33); the single-fault rows; the CSN's published hazard read twice (D-GMM-03). Writes
runs/hazard/<run>/tables/hazard.csv, hazard_models.csv, tornado.csv, shares.csv, compare.csv, csn.csv, light.csv and
single.csv. Ported from psha_chile8 hazard/tables.py, tornado_final.py and
tornado_prelim.py (the numbers only).

Usage: python -m psha9.hazard.tables
"""
import json

import numpy as np
import pandas as pd

from ..gmm import sets as G
from . import combine as K
from . import jobs as J
from . import post as P


def done(n):
    f = J.run_dir() / "jobs" / n / "build.json"
    b = json.loads(f.read_text()) if f.exists() else {}
    return b.get("datastore") is not None or bool(b.get("no_sources"))


def trees(kind="tree"):
    """The families whose tree jobs (kind) are all done, each as one set of realizations (post.family)."""
    sp = J.specs()
    return {f: P.family(f, kind=kind) for f in J.FAM
            if all(done(n) for n, j in sp.items() if j["kind"] == kind and j["fam"] == f)
            and any(j["kind"] == kind and j["fam"] == f for j in sp.values())}


def bysets(rs):
    """The families' realizations of every GMM set of the run (config gmm_union; post.gset), {set: {family: ...}};
    without a union the model's set alone."""
    if not J.CFG.get("gmm_union"):
        return {G.CFG["model"]: rs}
    return {s: {f: P.gset(r, s) for f, r in rs.items()} for s in J.CFG["gmm_union"]}


def hazard(ss):
    """Mean and quantiles at each poe per GMM set, city, IMT, family and the three combined."""
    q = J.CFG["quantiles"]
    out = []
    for g, rs in ss.items():
        parts = {f: [(r["curves"], r["w"])] for f, r in rs.items()}
        if len(rs) == 3:
            parts["all"] = [(r["curves"], r["w"]) for r in rs.values()]
        r0 = next(iter(rs.values()))
        for k, ps in parts.items():
            m, qs = K.mean(ps), K.quantiles(ps, q)
            cid = " ".join(f"{J.FAM[f]['short']}:{r['calc_id']}@{r['host']}" for f, r in rs.items() if k in (f, "all"))
            for i, s in enumerate(r0["names"]):
                for j, (imt, lv) in enumerate(r0["imtls"].items()):
                    for poe in J.CFG["poes"]:
                        row = dict(gmm=g, site=s, imt=imt, model=k, poe=poe, mean=P.iml(m[i, j], lv, poe))
                        row |= {f"q{int(round(x * 100)):02d}": P.iml(qs[n, i, j], lv, poe) for n, x in enumerate(q)}
                        out.append(row | dict(calcs=cid))
    d = pd.DataFrame(out)
    f = J.run_dir() / "tables" / "hazard.csv"
    f.parent.mkdir(exist_ok=True)
    d.to_csv(f, index=False, float_format="%.6g")
    return d


def models(rs):
    """Mean of each family with every GMM of its job alone (the source tree kept), each poe, city and IMT; another
    set or other weights are a mixture of these in rate space per family. Writes tables/hazard_models.csv."""
    out = []
    for f, r in rs.items():
        trt = r["info"]["trt"]
        for g, txt in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt]):
            m = P.mean(P.pick(r, [g]))
            for i, s in enumerate(r["names"]):
                for j, (imt, lv) in enumerate(r["imtls"].items()):
                    out += [dict(family=f, gmm_id=g, gmm=" ".join(txt.split()), site=s, imt=imt, poe=poe,
                                 mean=P.iml(m[i, j], lv, poe)) for poe in J.CFG["poes"]]
    d = pd.DataFrame(out)
    d.to_csv(J.run_dir() / "tables" / "hazard_models.csv", index=False, float_format="%.6g")
    return d


def tornado():
    """
    Every tornado row at each site, IMT and poe against the row it is measured against: the family's own ground
    motion (family_pct) and the total of the three families, the row in place of its family's reference combined in
    rate space with the references of the other two (total_pct, the number of the verdicts). Kind "row": the source
    rows. A GMM level (GMM-<set>) holds each model of the set, read from the realizations of the set job (kind
    "model"; GMM-FIT: the models of the reference), and the set itself (kind "set"). Each source level adds its
    average (kind "set"): its branches' and its base's curves averaged with equal weights; a level whose rows have
    different bases takes the mean of the changes with 0. A ground motion below the lowest level is set to that level
    (below True). Config reuse {family: [runs]}: the levels of a family this run does not hold, from those runs' tables
    in that order (GMM levels only of the sets that are GMM rows here), with their run in the column run (D-LT-09).
    """
    sp, L = J.specs(), {}
    rows = [n for n, j in sp.items() if j["kind"] == "row"]
    if not rows or not all(done(n) for n in rows):
        return pd.DataFrame()
    get = lambda n: L.setdefault(n, P.load(n))
    ref = {f: f"row_{v['short']}_{J.reference(f)}" for f, v in J.FAM.items()}
    rt = {f: K.rate(P.mean(get(n))) for f, n in ref.items()}
    r0 = get(ref["interface"])
    cs = []
    for f in J.FAM:
        man = {x["id"]: x for x in J.manifests(f)[2]["rows"]}
        src = [(n, j) for n, j in sp.items() if j["kind"] == "row" and j["fam"] == f and j["against"]]
        q = [(f, man[j["row"]]["level"], j["row"], man[j["row"]]["value"], "row", n, j["against"], P.mean(get(n)))
             for n, j in src if j["gmm"] is None]
        cs += q
        for k in dict.fromkeys(c[1] for c in q):
            g = [c for c in q if c[1] == k]
            if len({c[6] for c in g}) == 1:
                cs.append((f, k, "average", "average", "set", "+".join(c[5] for c in g), g[0][6],
                           np.mean([P.mean(get(g[0][6]))] + [c[7] for c in g], axis=0)))
        for n, s in [(ref[f], G.CFG["model"])] + [(n, j["gmm"]) for n, j in src if j["gmm"]]:
            r = get(n)
            txt = dict(zip(r["info"]["gmm_ids"][r["info"]["trt"]], r["info"]["gmm"][r["info"]["trt"]]))
            cs.append((f, f"GMM-{s.upper()}", s, s, "set", n, ref[f], P.mean(r)))
            for g in dict.fromkeys(r["gmm"]):
                i = np.array([x == g for x in r["gmm"]])
                c = np.einsum("r,srml->sml", r["w"][i] / r["w"][i].sum(), r["curves"][:, i])
                cs.append((f, f"GMM-{s.upper()}", g, " ".join(txt[g].split()), "model", n, ref[f], c))
    gm = lambda c, lv, poe: (lv[0], True) if c.max() < poe else (P.iml(c, lv, poe), False)
    cid = lambda n: " ".join(f"{L[k]['calc_id']}@{L[k]['host']}" for k in n.split("+"))
    out = []
    for f, lev, row, val, kind, n, b, c in cs:
        oth = sum(v for k, v in rt.items() if k != f)
        cb = P.mean(get(b))
        if get(b)["names"] != r0["names"]:
            raise RuntimeError(f"{b}: sites differ from {ref['interface']}")
        for i, s in enumerate(r0["names"]):
            for m, (imt, lv) in enumerate(r0["imtls"].items()):
                for poe in J.CFG["poes"]:
                    (x, lo), (x0, _) = gm(c[i, m], lv, poe), gm(cb[i, m], lv, poe)
                    (y, ly), (y0, _) = (gm(1 - np.exp(-(K.rate(v[i, m]) + oth[i, m])), lv, poe) for v in (c, cb))
                    out.append(dict(family=f, level=lev, row=row, value=val, kind=kind, against=b, site=s, imt=imt,
                                    poe=poe, row_g=x, base_g=x0, family_pct=100 * (x / x0 - 1), total_g=y,
                                    total_base_g=y0, total_pct=100 * (y / y0 - 1), below=lo or ly,
                                    calcs=f"{cid(n)} / {cid(b)}"))
    d = pd.DataFrame(out).assign(run=J.CFG["run"])
    k = ["family", "level", "site", "imt", "poe"]
    r = d[d.kind == "row"]
    mix = r.groupby(["family", "level"]).against.nunique()
    for (f, lev) in mix[mix > 1].index:
        g = r[(r.family == f) & (r.level == lev)].groupby(k, sort=False)
        a = g[["family_pct", "total_pct"]].sum().div(g.size() + 1, axis=0)
        a = a.reset_index().assign(row="average", value="average", kind="set", against="mixed", below=False,
                                   calcs="mean of the rows and 0")
        d = pd.concat([d, a], ignore_index=True)
    for f, rus in (J.CFG.get("reuse") or {}).items():
        sets = {x[4:].upper() for x in J.gmm_rows(f)}
        for ru in rus:
            o = pd.read_csv(J.run_dir(ru) / "tables" / "tornado.csv")
            o = o[(o.family == f) & ~o.level.isin(set(d.level[d.family == f]))]
            o = o[~o.level.str.startswith("GMM-") | o.level.str[4:].isin(sets)]
            d = pd.concat([d, o.assign(run=o.run.fillna(ru) if "run" in o else ru)], ignore_index=True)
    (J.run_dir() / "tables").mkdir(exist_ok=True)
    d.to_csv(J.run_dir() / "tables" / "tornado.csv", index=False, float_format="%.6g")
    return d


def shares(ss, h):
    """
    Share of each family in the hazard of every site, IMT and poe, per GMM set: at the mean ground motion of the
    three combined, the annual rate of exceedance of each family's mean curve over their sum (rates add; the shares
    sum to 100). Ported from psha_chile8 hazard/shares_bar.py (shares).
    """
    out = []
    for g, rs in ss.items():
        r0 = next(iter(rs.values()))
        rt = {f: K.rate(P.mean(r)) for f, r in rs.items()}
        a = h[(h.gmm == g) & (h.model == "all")].set_index(["site", "imt", "poe"])["mean"]
        for i, s in enumerate(r0["names"]):
            for m, (imt, lv) in enumerate(r0["imtls"].items()):
                for poe in J.CFG["poes"]:
                    x = a[(s, imt, poe)]
                    v = {f: np.exp(np.interp(np.log(x), np.log(lv), np.log(np.maximum(r[i, m], 1e-30))))
                         for f, r in rt.items()}
                    out.append(dict(gmm=g, site=s, imt=imt, poe=poe, all_g=x)
                               | {f: 100 * y / sum(v.values()) for f, y in v.items()})
    d = pd.DataFrame(out)
    d.to_csv(J.run_dir() / "tables" / "shares.csv", index=False, float_format="%.6g")
    return d


def compare(h):
    """
    This run against psha_chile8's references at its cities (PGA 475 yr; each family and the three combined; every
    GMM set of this run) and against an earlier run (config compare run, on the set compare gmm, default the model's;
    every IMT, mean and quantiles of the sites both hold).
    """
    c = J.CFG["compare"]
    fam8 = {"interface": "interface", "in-slab": "inslab", "crustal": "crustal", "all three": "all"}
    poe = J.CFG["poes"][0]
    now = h.set_index(["gmm", "site", "imt", "model", "poe"])
    p8 = pd.read_csv(J.ROOT / c["psha8"]).set_index("site")
    out = [dict(against="psha_chile8", gmm=g, site=s, imt="PGA", model=m, poe=poe, stat="mean", then_g=p8.loc[s, k],
                now_g=now.loc[(g, s, "PGA", m, poe), "mean"])
           for g in h.gmm.unique() for s in p8.index if (g, s, "PGA", "all", poe) in now.index
           for k, m in fam8.items()]
    old = pd.read_csv(J.run_dir(c["run"]) / "tables" / "hazard.csv")
    g = c.get("gmm") or G.CFG["model"]
    old = old[old.gmm == g] if "gmm" in old else old
    stats = ["mean"] + [f"q{int(round(x * 100)):02d}" for x in J.CFG["quantiles"]]
    for _, r in old.iterrows():
        k = (g, r.site, r.imt, r.model, next((p for p in J.CFG["poes"] if abs(r.poe / p - 1) < 0.01), None))
        if k in now.index:
            out += [dict(against=c["run"], gmm=g, site=r.site, imt=r.imt, model=r.model, poe=k[4], stat=x,
                         then_g=r[x], now_g=now.loc[k, x]) for x in stats]
    d = pd.DataFrame(out)
    d["pct"] = 100 * (d.now_g / d.then_g - 1)
    d.to_csv(J.run_dir() / "tables" / "compare.csv", index=False, float_format="%.6g")
    return d


def csn(h):
    """
    The trees against the CSN's published hazard (MASCSN26, Vs30 900, the nearest point of their grid; D-HAZ-12) at
    the IMTs both hold, PGA and SA(1.0), 475 and 2475 yr, read twice (D-GMM-03): our sources with their ground-motion
    models exactly (csn_exact, crustal Arteta 2023) and with the four NGA-West2 crustal models (csn_nga); beside them
    the model (gmm.model). note: Arteta 2023 moves the total by more than 5 % against NGA-West2 there, so its value
    carries the flag of D-GMM-03 (out of range for long ruptures). capped: their value is the top of their levels.
    Writes tables/csn.csv.
    """
    from ..compare import csn as CS
    d, cap = CS.published()
    st = J.sites()
    i, km = CS.nearest(d, st.lon.to_numpy(), st.lat.to_numpy())
    x = h.set_index(["gmm", "site", "imt", "model", "poe"])["mean"]
    g = lambda s, n, imt, poe, m="all": x.get((s, n, imt, m, poe), np.nan)
    out = []
    for j, n, k in zip(i, st.name, km):
        for imt in ("PGA", "SA(1.0)"):
            for poe in J.CFG["poes"]:
                c = CS.col(imt, poe)
                p = d[c].iloc[j]
                r = dict(site=n, imt=imt, poe=poe, csn_g=p, capped=c in cap and p >= cap[c], dist_km=k)
                for s in (G.CFG["model"], "csn_exact", "csn_nga"):
                    r[f"{s}_g"] = g(s, n, imt, poe)
                    r[f"{s}_ratio"] = r[f"{s}_g"] / p
                r |= dict(crustal_a23_g=g("csn_exact", n, imt, poe, "crustal"),
                          crustal_nga_g=g("csn_nga", n, imt, poe, "crustal"))
                r["a23_pct"] = 100 * (r["csn_exact_g"] / r["csn_nga_g"] - 1)
                r["note"] = "Arteta 2023 out of range for long ruptures (D-GMM-03)" if r["a23_pct"] > 5 else ""
                out.append(r)
    o = pd.DataFrame(out)
    o.to_csv(J.run_dir() / "tables" / "csn.csv", index=False, float_format="%.4g")
    return o


def lighter(ss):
    """
    The trees with the lighter settings (kind "light", D-HAZ-07) against the full trees, per GMM set: mean and
    quantiles of the family and of the three combined (the other families' full trees), every site, IMT and poe
    (Q-33).
    """
    lt = trees("light")
    if not lt or any(len(rs) < 3 for rs in ss.values()):
        return pd.DataFrame()
    sl = bysets(lt)
    q = J.CFG["quantiles"]
    out = []
    for gs, rs in ss.items():
        r0 = next(iter(rs.values()))
        for f, rl in sl[gs].items():
            a = {k: (r["curves"], r["w"]) for k, r in rs.items()}
            b = a | {f: (rl["curves"], rl["w"])}
            x = {k: (K.mean(p), K.quantiles(p, q)) for k, p in (("full", [a[f]]), ("light", [b[f]]),
                                                                 ("all_full", list(a.values())),
                                                                 ("all_light", list(b.values())))}
            for i, s in enumerate(r0["names"]):
                for m, (imt, lv) in enumerate(r0["imtls"].items()):
                    for poe in J.CFG["poes"]:
                        for n, st in enumerate(["mean"] + [f"q{int(round(y * 100)):02d}" for y in q]):
                            g = {k: P.iml(v[0][i, m] if n == 0 else v[1][n - 1, i, m], lv, poe) for k, v in x.items()}
                            out.append(dict(gmm=gs, family=f, site=s, imt=imt, poe=poe, stat=st,
                                            family_full_g=g["full"], family_light_g=g["light"],
                                            family_pct=100 * (g["light"] / g["full"] - 1),
                                            total_full_g=g["all_full"], total_light_g=g["all_light"],
                                            total_pct=100 * (g["all_light"] / g["all_full"] - 1),
                                            calcs=f"{rl['calc_id']}@{rl['host']} / {rs[f]['calc_id']}@{rs[f]['host']}"))
    d = pd.DataFrame(out)
    d.to_csv(J.run_dir() / "tables" / "light.csv", index=False, float_format="%.6g")
    return d


def single(t):
    """The crustal rows of config single (the single-fault rows) at its sites, in the family and in the total."""
    c = J.CFG["single"]
    d = t[(t.family == "crustal") & (t.kind == "row") & t.row.isin(c["rows"]) & t.site.isin(c["sites"])]
    d = d.drop(columns=["family", "level", "kind", "below"])
    d.to_csv(J.run_dir() / "tables" / "single.csv", index=False, float_format="%.6g")
    return d


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    rs = trees()
    ss = bysets(rs) if rs else {}
    h = hazard(ss) if rs else pd.DataFrame()
    if len(h):
        models(rs)
        print(h[h.poe == J.CFG["poes"][0]].drop(columns="calcs").round(3).to_string(index=False))
    if len(rs) == 3:
        print(shares(ss, h).round(1).to_string(index=False))
        if J.CFG.get("compare"):
            c = compare(h)
            print(c.groupby(["against", "gmm", "model", "stat"]).pct.median().round(1).to_string())
        if {"csn_exact", "csn_nga"} <= set(ss):
            o = csn(h)
            print(o[(o.imt == "PGA") & (o.poe == J.CFG["poes"][0])].round(2).to_string(index=False))
        lighter(ss)
    t = tornado()
    if len(t):
        print(f"tornado: {t.groupby(['family', 'level']).ngroups} levels, {t.site.nunique()} sites, {len(t)} lines")
        if J.CFG.get("single"):
            print(single(t).round(3).to_string(index=False))
