"""IF: the interface source model for OpenQuake (D-IF-01 to D-IF-11).

Ported from psha_chile8 model/interface/if_build.py and if_pad.py. Geometry of DATA and Slab2, bin lists from the
STATS fits for every branch of the tree and every tornado row of config/model.yaml, NRML files, the moment and area
checks, branches.json (every file), tree.json and tornado.json, the OpenQuake parse jobs and the check figures. The
NonLinLoc row is the reference branch built from the NonLinLoc STATS run.

Usage: python -m psha9.interface.build
"""
import datetime
import json
import sys

import numpy as np
import pandas as pd
import yaml

from . import geom as GE
from . import mfd as F
from . import nrml as X
from ..stats.gr import ROOT

C = yaml.safe_load((ROOT / "config" / "interface.yaml").read_text())
M = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["interface"]
SEGS = C["units"][1:]
AB = M["tree"]["ab"]["options"]
MSR = C["msr"]
REF = {("b_option" if k == "b" else k): v for k, v in M["reference"].items()}
FIELDS = ["geometry", "rate", "convention", "b_option", "shape", "ab", "uncertainty", "bottom", "aspect", "pad", "catalogue"]
PRE = {"seq": "", "nb": "nb_", "poisson": "poisson_"}


def bid(s):
    """Branch id: geometry_convention_b_shape_ab_rate (psha_chile8), then the non-reference factors."""
    ab = s["ab"] if s["uncertainty"] == "seq" else f"{s['uncertainty']}{s['ab']}"
    x = f"{s['geometry']}_{s['convention']}_{s['b_option']}_{s['shape']}_{ab}_{s['rate']}"
    x += f"_z{s['bottom']:g}" if s["bottom"] != REF["bottom"] else ""
    x += f"_ar{s['aspect']:g}" if s["aspect"] != REF["aspect"] else ""
    x += f"_pad{round(s['pad'] * 10):02d}" if s["pad"] != REF["pad"] else ""
    return x + ("" if s["catalogue"] == "ref" else f"_{s['catalogue']}")


def geometry(dat):
    d = GE.load_slab(ROOT / C["slab"])
    edge, g = pd.read_csv(dat / "edge.csv"), C["geometry"]
    L = GE.limits(dat / "interface_segment_limits.geojson", g["extend"])
    out = {}
    for zb in sorted({REF["bottom"], *M["tornado"]["bottom"]}):
        e = GE.edges(d, edge, L[0].bounds[1] - 0.5, L[-1].bounds[3] + 0.5, zb, g["lat_step"], g["edges"], g["zmin"])
        out[zb] = {"interface": GE.cut(e, L[0], L[-1]), **{u: GE.cut(e, a, b) for u, a, b in zip(SEGS, L[:-1], L[1:])},
                   "antarctic": GE.antarctic(dat / "antarctic_plane_edges.csv")}
    a = {(zb, u): GE.area(v) for zb, g_ in out.items() for u, v in g_.items()}
    t = pd.DataFrame([dict(bottom=zb, source=u, lat_s=np.vstack(v)[:, 1].min(), lat_n=np.vstack(v)[:, 1].max(),
                           nodes_top=len(v[0]), area_km2=a[(zb, u)],
                           off_slab_km=np.abs(GE.depth_on_slab(d, v)).max() if u != "antarctic" else np.nan)
                      for zb, g_ in out.items() for u, v in g_.items()])
    return out, a, t


def fits(st, bopt=None):
    """Rows of the fit tables by (convention, b option, unit, shape), the pad rows by (pad, unit, shape) and the
    fits_geodetic rows by (construction, unit, shape, chi, bottom)."""
    a = pd.read_csv(st / "fits.csv").assign(method="full")
    x = pd.concat([a, pd.read_csv(st / "fits_declustered.csv").query("method != 'full'")], ignore_index=True)
    x = x[x.unit.isin(C["units"])].assign(b_option="own")
    if bopt is not None:
        x = pd.concat([x, bopt.rename(columns={"convention": "method"})], ignore_index=True)
    fx = {(r.method, r.b_option, r.unit, r["shape"]): r for _, r in x.iterrows()}
    m_lo = a.set_index(["unit", "shape"]).m_lo
    p = pd.read_csv(st / "fits_pad.csv")
    fp = {(r.pad, r.unit, r["shape"]): pd.concat([r, pd.Series(dict(m_lo=m_lo[(r.unit, r["shape"])]))])
          for _, r in p[p.unit.isin(C["units"])].iterrows()}
    g = pd.read_csv(st / "fits_geodetic.csv")
    g = g[g.catalogue == "full"]
    fg = {(r.construction, r.unit, r["shape"], r.chi, r.bottom): r for _, r in g.iterrows()}
    return fx, fp, fg


def sources(s, T, mmin):
    """(unit, bin centres, rates, fit) of every source of a branch, the Antarctic plane last."""
    fx, fp, fg = T[s["catalogue"]]
    out = []
    for u in ["interface"] if s["geometry"] == "margin" else SEGS:
        if s["rate"] == "seis":
            r = fx[(s["convention"], s["b_option"], u, s["shape"])] if s["pad"] == REF["pad"] else fp[(s["pad"], u, s["shape"])]
            f = F.fit(r, s["ab"], PRE[s["uncertainty"]])
        else:
            f = F.rule_h(fg[("H", u, "taper", int(s["rate"][3:]) / 10, s["bottom"])])
        out.append((u, *F.bins(f, mmin), f))
    r = fg[("H", "antarctic", "taper", 0.8, 50.0)] if s["shape"] == "taper" else fg[("A", "antarctic", "trunc", 0.8, 50.0)]
    f = F.rule_h(r) if s["shape"] == "taper" else F.fit(r)
    out.append(("antarctic", *F.bins(f, mmin), f))
    return out


def tree():
    """The branches of the tree with their weights."""
    t = M["tree"]
    rows = []
    for geo in t["geometry"]["options"]:
        wg = 1 / len(t["geometry"]["options"])
        for conv in t["convention"]["options"]:
            bo = ["own"] if geo == "margin" else t[f"b_{conv}"]["options"]
            for b in bo:
                for ab, wa in AB.items():
                    w = wg / 2 / len(t["convention"]["options"]) / len(bo) * wa
                    rows.append((dict(REF, geometry=geo, rate="seis", convention=conv, b_option=b, ab=ab), w))
        for chi in t["chi"]["options"]:
            rows.append((dict(REF, geometry=geo, rate=f"geo{round(chi * 10):02d}"), wg / 2 / len(t["chi"]["options"])))
    return rows


def tornado():
    """One-at-a-time rows: (id, level, value, changes to the reference, row it is measured against)."""
    tn = M["tornado"]
    rows = [("ref", "reference", "full margin, seismic, full catalogue, own b, tapered, (a, b) ML", {}, None),
            ("seg", "geometry", "seven segments", dict(geometry="seg"), "ref"),
            ("geo08", "rate model", "moment-constrained (rule H), χ 0.8", dict(rate="geo08"), "ref"),
            ("geo07", "coupling χ", "0.7", dict(rate="geo07"), "geo08"),
            ("geo09", "coupling χ", "0.9", dict(rate="geo09"), "geo08"),
            ("ab_p05", "(a, b)", "5th percentile", dict(ab="p05"), "ref"),
            ("ab_p95", "(a, b)", "95th percentile", dict(ab="p95"), "ref"),
            ("decl_nn", "rate convention", "declustered, nearest neighbour", dict(convention="nn"), "ref"),
            ("b_shared", "b per segment", "shared b", dict(geometry="seg", b_option="shared"), "seg"),
            ("b_margin", "b per segment", "whole-margin b", dict(geometry="seg", b_option="margin"), "seg")]
    nm = {"nb": "negative binomial, 2-yr counts", "poisson": "Poisson covariance", "gk": "Gardner–Knopoff",
          "gk_gruenthal": "Grünthal windows", "gk_uhrhammer": "Uhrhammer windows"}
    for u in tn["uncertainty"]:
        rows += [(f"{u}_{a}", "(a, b) uncertainty", f"{nm[u]}, {a[1:]}th", dict(uncertainty=u, ab=a), "ref") for a in ("p05", "p95")]
    rows += [("cut", "MFD shape", "cut at Mmax", dict(shape=s), "ref") for s in tn["shape"]]
    rows += [(f"decl_{c.replace('gk_', '')}", "rate convention", f"declustered, {nm[c]}", dict(convention=c), "ref") for c in tn["convention"]]
    rows += [(f"pad{round(p * 10):02d}", "Mmax pad", f"{p:g}", dict(pad=p), "ref") for p in tn["pad"]]
    for z in tn["bottom"]:
        rows += [(f"z{z:g}", "source bottom", f"{z:g} km", dict(bottom=z), "ref"),
                 (f"z{z:g}_geo08", "source bottom", f"{z:g} km, rule H χ 0.8", dict(bottom=z, rate="geo08"), "geo08")]
    rows += [(f"ar{a:g}", "aspect ratio", f"{a:g}", dict(aspect=a), "ref") for a in tn["aspect"]]
    rows += [(c, "catalogue", "NonLinLoc depths for Potin", dict(catalogue=c), "ref") for c in tn["catalogue"]]
    return rows


def checks(br, mf, T, area):
    """Per branch and source: rates and moment; the moment against STATS (seismic ML lists of every own fit, rule H
    lists against the budget) and the magnitude that fills each source."""
    from openquake.hazardlib.valid import mag_scale_rel
    from scipy.optimize import brentq
    mr = {c: pd.read_csv(ROOT / C["stats" if c == "ref" else "stats_nll"] / "moment_rates.csv") for c in T}
    ms = {k: mag_scale_rel(v) for k, v in MSR.items()}
    fill = {}
    for (zb, u), a in area.items():
        for k, m in ms.items():
            g = lambda x: np.log10(m.get_median_area(x, 90.0)) - np.log10(a)
            fill[(zb, u, k)] = brentq(g, 5.0, 11.0) if g(11.0) > 0 else np.nan
    rows, mc, ac = [], [], []
    for b in br.itertuples():
        for u, c, n, f in mf[b.id]:
            mo = F.moment(c, n)
            rows.append(dict(id=b.id, source=u, b_value=f["b"], m_top=c[-1], N5=n.sum(), N55=F.n_ge(c, n, 5.45),
                             **{f"N{m:g}": F.n_ge(c, n, m - F.DM / 2) for m in (7.0, 8.0, 8.5, 9.0)}, moment=mo))
            ref = np.nan
            if u == "antarctic" or b.rate != "seis":
                g = T[b.catalogue][2]
                key = ("H", u, "taper", 0.8 if u == "antarctic" else int(b.rate[3:]) / 10, 50.0 if u == "antarctic" else b.bottom)
                ref = g[key].budget if b.shape == "taper" or u != "antarctic" else g[("A", u, "trunc", 0.8, 50.0)].budget
            elif b.b_option == "own" and b.ab == "ml":
                q = mr[b.catalogue]
                q = q[(q.catalogue == b.convention) & (q.unit == u) & (q["shape"] == b.shape) & np.isclose(q.pad, b.pad)]
                ref = q.mdot.iloc[0] if len(q) else np.nan
            mc.append(dict(id=b.id, source=u, rate=b.rate, moment=mo, stats=ref, ratio=mo / ref))
            if b.id in (bid(REF), bid(dict(REF, rate="geo08")), bid(dict(REF, geometry="seg")), bid(dict(REF, geometry="seg", rate="geo08"))):
                for k in ms:
                    s = c - F.DM / 2 >= fill[(b.bottom, u, k)]
                    ac.append(dict(id=b.id, source=u, msr=k, area_km2=area[(b.bottom, u)], m_fill=fill[(b.bottom, u, k)],
                                   mmax=f["mmax"] - F.DM / 2, corner=f["corner"], m_top=c[-1], rate_above=n[s].sum(),
                                   share_rate=n[s].sum() / n.sum(), share_moment=(n[s] * 10 ** (1.5 * c[s] + 9.05)).sum() / mo))
    rt = pd.DataFrame(rows).merge(br.drop(columns=["file"]), on="id")
    return rt, pd.DataFrame(mc), pd.DataFrame(ac)


def closure(T, area):
    """Seismic moment of the own tapered ML list of each unit and convention over μ A v (edge–50, full coupling)."""
    fx, _, fg = T["ref"]
    rows = []
    for u in C["units"]:
        g = fg[("H", u, "taper", 0.8, 50.0)].budget / 0.8
        for conv in ["full", "nn", *M["tornado"]["convention"]]:
            c, n = F.bins(F.fit(fx[(conv, "own", u, "taper")]), C["mmin"])
            rows.append(dict(source=u, convention=conv, seismic=F.moment(c, n), full_coupling=g, chi_seismic=F.moment(c, n) / g))
    return pd.DataFrame(rows)


def tree_check(tr):
    """Branch sets of a tree.json whose weights do not add up to 1, or that hold a weight 0 (psha_chile8)."""
    bad = [(s["level"], s.get("under")) for s in tr["sets"] if abs(sum(s["values"].values()) - 1) > 1e-9 or min(s["values"].values()) <= 0]
    for k in ("branches", "msr"):
        w = [b["weight"] for b in tr[k]]
        if abs(sum(w) - 1) > 1e-9 or min(w) <= 0:
            bad.append((k, None))
    return bad


def write(out, br, mf, geo, tr, rows, head):
    nr = out / "nrml"
    for b in br.itertuples():
        g = geo[b.bottom]
        for k, v in MSR.items():
            s = [X.complex_fault(f"{u}_{b.id}", u, g[u], C["trt"], X.mfd(c, n), v, b.aspect, C["rake"]) for u, c, n, _ in mf[b.id]]
            X.model(nr / f"{b.file}_{k}.xml", f"interface {b.id}, {k}", s)
    t = br.set_index("id").loc[[i for i, _ in tr]]
    w = [x for _, x in tr]
    X.logic_tree(nr / "source_lt_interface.xml", [("sourceModel", [(f"b{i:03d}_{k}", [f"{f}_{k}.xml"], x / len(MSR))
                                                                   for i, (f, x) in enumerate(zip(t.file, w)) for k in MSR])])
    (nr / "branches.json").write_text(json.dumps(dict(head, branches=json.loads(br.to_json(orient="records"))), indent=1))
    tt = M["tree"]
    ng, nc = len(tt["geometry"]["options"]), len(tt["convention"]["options"])
    sets = [dict(level="geometry", values={g: 1 / ng for g in tt["geometry"]["options"]}),
            dict(level="rate model", values={"seismic": 0.5, "moment-constrained": 0.5}),
            dict(level="coupling χ", under="moment-constrained", values={f"{c:g}": 1 / len(tt["chi"]["options"]) for c in tt["chi"]["options"]}),
            dict(level="rate convention", under="seismic", values={c: 1 / nc for c in tt["convention"]["options"]}),
            *[dict(level="b per segment", under=f"seven segments, {c}", values={b: 1 / len(tt[f"b_{c}"]["options"]) for b in tt[f"b_{c}"]["options"]})
              for c in tt["convention"]["options"]],
            dict(level="(a, b)", under="seismic", values=AB),
            dict(level="rupture scaling", values={k: 1 / len(MSR) for k in MSR})]
    trj = dict(head, logic_tree="source_lt_interface.xml", sets=sets,
               branches=[dict(id=i, files={k: f"if_{i}_{k}.xml" for k in MSR}, weight=x, **{k: t.loc[i, k] for k in FIELDS}) for i, x in tr],
               msr=[dict(id=f"msr_{k}", value=v, weight=1 / len(MSR)) for k, v in MSR.items()])
    trj = json.loads(json.dumps(trj, default=float))
    assert not tree_check(trj), tree_check(trj)
    (nr / "tree.json").write_text(json.dumps(trj, indent=1))
    msr = {f"msr_{k}": 1 / len(MSR) for k in MSR}
    rr = [dict(id=k, level=lv, value=va, branches={bid(dict(REF, **ch)): 1.0}, msr=msr, against=a) for k, lv, va, ch, a in rows]
    rr += [dict(id=f"msr_{k}", level="rupture scaling", value=k, branches={bid(REF): 1.0}, msr={f"msr_{k}": 1.0}, against="ref") for k in MSR]
    for r in rr:
        r["files"] = {b: {k.removeprefix("msr_"): f"if_{b}_{k.removeprefix('msr_')}.xml" for k in r["msr"]} for b in r["branches"]}
        assert all((nr / f).exists() for v in r["files"].values() for f in v.values()), r["id"]
        assert r["against"] in {None, *(q["id"] for q in rr)}, r["id"]
    (nr / "tornado.json").write_text(json.dumps(dict(head, note="one-at-a-time rows: level, value, branches with their weights, scaling "
                                                     "weights, and the row each is measured against (null: a base row)", rows=rr), indent=1))


def main():
    from . import figs, oqcheck
    out = ROOT / "runs" / "interface" / C["run"]
    if (out / "run.yaml").exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    (out / "tables").mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250, "display.max_columns", 40)
    dat, st, sn = (ROOT / C[k] for k in ("data", "stats", "stats_nll"))
    geo, area, at = geometry(dat)
    at.round(3).to_csv(out / "tables" / "areas.csv", index=False)
    print(at.round(2).to_string(index=False))
    bo = F.b_options(st, SEGS, sorted({REF["shape"], *M["tornado"]["shape"]}), 6)
    bo.round(6).to_csv(out / "tables" / "fits_boptions.csv", index=False)
    print(bo[["convention", "b_option", "unit", "shape", "b", "b_sd", "N5", "N8", "Nctrl_p05", "Nctrl_p95"]].round(4).to_string(index=False))
    T = {"ref": fits(st, bo), "nll": fits(sn)}
    tr = [(bid(s), w) for s, w in tree()]
    rows = tornado()
    specs = {bid(s): s for s, _ in tree()} | {bid(dict(REF, **ch)): dict(REF, **ch) for _, _, _, ch, _ in rows}
    br = pd.DataFrame([dict(id=i, file=f"if_{i}", **s) for i, s in specs.items()])
    br["tree"] = br.id.isin([i for i, _ in tr])
    br["weight"] = br.id.map(dict(tr)).fillna(0.0)
    mf = {i: sources(s, T, C["mmin"]) for i, s in specs.items()}
    rt, mc, ac = checks(br, mf, T, area)
    cl = closure(T, area)
    for k, x in (("rates", rt), ("moment_check", mc), ("area_check", ac), ("closure", cl)):
        x.round(8).to_csv(out / "tables" / f"{k}.csv", index=False)
    bad = mc[(mc.ratio - 1).abs() > 1e-3]
    print(f"{len(br)} files, {len(tr)} in the tree; moment checks {mc.ratio.notna().sum()}, outside 0.1 %: {len(bad)}")
    print(mc.groupby("rate").ratio.agg(["count", "min", "max"]).round(6).to_string())
    print(ac.round(3).to_string(index=False))
    head = dict(date=datetime.date.today().isoformat(), reads=dict(data=C["data"], stats=C["stats"], stats_nll=C["stats_nll"]),
                min_mag=C["mmin"], max_distance_km=600, msr_note="one file per branch and scaling relation (`file`_<msr>.xml): OpenQuake 3.26.2 "
                "accepts setMSRAbsolute for one source only, so the relation is written into the files and weighted in the sourceModel level")
    write(out, br, mf, geo, tr, rows, head)
    oqcheck.jobs(out, br)
    figs.run(out / "figs", geo, br, mf, rt, cl, T, st)
    meta = dict(date=head["date"], reads=head["reads"], found=dict(files=len(br), tree=len(tr), moment_outside_0p1pct=len(bad)),
                settings=dict(interface=C, model=M))
    (out / "run.yaml").write_text(yaml.safe_dump(json.loads(json.dumps(meta, default=float)), sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main())
