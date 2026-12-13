"""IF: the interface source model for OpenQuake (D-IF-01 to D-IF-16).

Geometry of DATA and Slab2, bin lists from the STATS fits for every branch of the tree and every tornado row of
config/model.yaml, NRML files, the moment, fit and area checks, branches.json (every file), tree.json and tornado.json,
the OpenQuake parse jobs and the check figures. The tree is the full margin alone (D-IF-03); the six master units of
STATS are the tornado row `master_own`; a catalogue row is the reference branch built from another STATS run. The
Antarctic plane is the surface of the STATS run and its lists are scaled to the coupling of Pablo's rule (D-IF-10).
The record check of rule H (D-IF-13) for the reference cut and its two rows.

Usage: python -m psha9.interface.build
"""
import datetime
import json

import numpy as np
import pandas as pd
import shapely
import yaml
from scipy.optimize import brentq
from scipy.stats import poisson

from . import geom as GE
from . import mfd as F
from . import nrml as X
from ..stats.gr import ROOT

C = yaml.safe_load((ROOT / "config" / "interface.yaml").read_text())
M = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["interface"]
UNITS = C["units"][1:]
GEO = {"margin": ["interface"], "master": UNITS}
CAT = {"ref": C["stats"]} | {k: v["stats"] for k, v in C["catalogues"].items()}
AB = M["tree"]["ab"]["options"]
MSR = C["msr"]
TM = M["tree"]["msr"]["options"]
REF = {("b_option" if k == "b" else k): v for k, v in M["reference"].items()} | dict(upper=C["rule_h"]["upper"], budget_top="edge")
FIELDS = ["geometry", "rate", "convention", "b_option", "shape", "ab", "uncertainty", "bottom", "aspect", "pad", "upper", "budget_top", "catalogue"]
PRE = {"seq": "", "nb": "nb_", "poisson": "poisson_"}
CHI = M["tree"]["chi"]["options"][0]
RH = f"geo{round(CHI * 10):02d}"
DIST = yaml.safe_load((ROOT / "config" / "hazard.yaml").read_text())["families"]["interface"]["distance"]


def bid(s):
    """Branch id: geometry_convention_b_shape_ab_rate, then the non-reference factors."""
    ab = s["ab"] if s["uncertainty"] == "seq" else f"{s['uncertainty']}{s['ab']}"
    x = f"{s['geometry']}_{s['convention']}_{s['b_option']}_{s['shape']}_{ab}_{s['rate']}"
    x += f"_z{s['bottom']:g}" if s["bottom"] != REF["bottom"] else ""
    x += f"_ar{s['aspect']:g}" if s["aspect"] != REF["aspect"] else ""
    x += f"_pad{round(s['pad'] * 10):02d}" if s["pad"] != REF["pad"] else ""
    x += f"_up{s['upper']:g}" if s["upper"] != REF["upper"] else ""
    x += f"_top{s['budget_top']:g}" if s["budget_top"] != REF["budget_top"] else ""
    return x + ("" if s["catalogue"] == "ref" else f"_{s['catalogue']}")


def geometry(dat, st):
    """Edges of every source per bottom: the full margin between the end lines of DATA; the master units cut at the
    limits of the STATS run, on DATA's limit line where one lies at that latitude, else along the parallel; the
    Antarctic plane of the STATS run. Also the master cut lines."""
    d = GE.load_slab(ROOT / C["slab"])
    edge, g = pd.read_csv(dat / "edge.csv"), C["geometry"]
    f = dat / "interface_segment_limits.geojson"
    L = GE.limits(f, g["extend"])
    lat = sorted(x["properties"]["lat"] for x in json.loads(f.read_text())["features"])
    cut = sorted(yaml.safe_load((st / "run.yaml").read_text())["settings"]["interface"]["master"]["limits"])
    assert len(cut) + 1 == len(UNITS), (cut, UNITS)
    line = lambda q: next((L[i] for i, a in enumerate(lat) if abs(a - q) < 1e-3), shapely.LineString([(-85.0, q), (-60.0, q)]))
    lines = [L[0], *map(line, cut), L[-1]]
    out = {}
    for zb in sorted({REF["bottom"], *M["tornado"]["bottom"]}):
        e = GE.edges(d, edge, L[0].bounds[1] - 0.5, L[-1].bounds[3] + 0.5, zb, g["lat_step"], g["edges"], g["zmin"])
        out[zb] = {"interface": GE.cut(e, L[0], L[-1]), **{u: GE.cut(e, a, b) for u, a, b in zip(UNITS, lines[:-1], lines[1:])},
                   "antarctic": GE.antarctic(st / "antarctic_plane_edges.csv")}
    a = {(zb, u): GE.area(v) for zb, g_ in out.items() for u, v in g_.items()}
    t = pd.DataFrame([dict(bottom=zb, source=u, lat_s=np.vstack(v)[:, 1].min(), lat_n=np.vstack(v)[:, 1].max(),
                           nodes_top=len(v[0]), area_km2=a[(zb, u)],
                           off_slab_km=np.abs(GE.depth_on_slab(d, v)).max() if u != "antarctic" else np.nan)
                      for zb, g_ in out.items() for u, v in g_.items()])
    return out, a, t, lines[1:-1]


def fits(st):
    """Rows of the fit tables by (convention, b option, unit, shape), the pad rows by (pad, unit, shape), the rule-H
    rows of fits_geodetic by ("H", unit, shape, chi, bottom) and its seismic rows by ("seismic", unit, shape)."""
    a = pd.read_csv(st / "fits.csv").assign(method="full")
    x = pd.concat([a, pd.read_csv(st / "fits_declustered.csv").query("method != 'full'")], ignore_index=True)
    x = x[x.unit.isin(C["units"])].assign(b_option="own")
    fx = {(r.method, r.b_option, r.unit, r["shape"]): r for _, r in x.iterrows()}
    m_lo = a.set_index(["unit", "shape"]).m_lo
    p = pd.read_csv(st / "fits_pad.csv")
    fp = {(r.pad, r.unit, r["shape"]): pd.concat([r, pd.Series(dict(m_lo=m_lo[(r.unit, r["shape"])]))])
          for _, r in p[p.unit.isin(C["units"])].iterrows()}
    g = pd.read_csv(st / "fits_geodetic.csv")
    g = g[g.catalogue == "full"]
    fg = {("H", r.unit, r["shape"], r.chi, r.bottom): r for _, r in g[g.construction == "H"].iterrows()}
    fg |= {("seismic", r.unit, r["shape"]): r for _, r in g[g.construction == "seismic"].iterrows()}
    return fx, fp, fg


def below(dat, z0):
    """Share of each unit's budget surface deeper than z0 km: Slab2 nodes inside the edge-50 footprint of DATA, each
    cos(lat) / cos(dip) as the surface area of STATS (`geodetic.area`)."""
    d = GE.load_slab(ROOT / C["slab"])
    q = pd.read_csv(ROOT / F.GD.X["slab2_dip"], header=None, names=["lon", "lat", "dip"]).dropna()
    q["lon"] = np.where(q.lon > 180, q.lon - 360, q.lon)
    d = d.assign(lon=d.lon.round(3), lat=d.lat.round(3)).merge(q.assign(lon=q.lon.round(3), lat=q.lat.round(3)), on=["lon", "lat"])
    w = np.cos(np.radians(d.lat)) / np.cos(np.radians(d.dip))
    out = {}
    for g in json.loads((dat / "interface_footprints.geojson").read_text())["features"]:
        if g["properties"]["bottom"] == REF["bottom"]:
            i = shapely.contains_xy(shapely.geometry.shape(g["geometry"]), d.lon, d.lat)
            out[g["properties"]["segment"].replace("margin", "interface")] = float(w[i & (d.z >= z0)].sum() / w[i].sum())
    return out


def coupling(st):
    """
    Coupling of the Antarctic plane by Pablo's rule (D-IF-10; DECISIONS 13 Dec, item 17): the largest at which its
    list allows, on the 5 % tail of the Poisson count, the events of Mw >= mw with their epicentre in the surface
    footprint of the plane since `since`.

    The count is the one STATS writes in the Antarctic row (column footprint<mw>_<since>: whole events of any class).
    The STATS rows hold the list at their own coupling and the rates are linear in it, so the coupling is the STATS one
    times the Poisson mean of the tail over the count the row expects in the years from `since`. Returns the coupling
    (to `digits`) and the numbers behind it, with the same rule from each year of `beside` (written, not used).
    """
    A = C["antarctic"]
    g = pd.read_csv(st / "fits_geodetic.csv")
    r = g[(g.unit == "antarctic") & (g.construction == "seismic") & (g["shape"] == "taper")].iloc[0]
    te = yaml.safe_load((st / "run.yaml").read_text())["found"]["end"]
    cs, rate = float(r.chi_an), float(r[f"N{A['mw']:g}"])

    def rule(y):
        k = f"footprint{A['mw']:g}_{y}"
        assert k in r.index and np.isfinite(r[k]), f"no column {k} in {st.name}/fits_geodetic.csv: a STATS run of before 13 Dec"
        n = int(r[k])
        lam = brentq(lambda x: poisson.cdf(n, x) - A["tail"], 1e-9, 1e3)
        e = rate * (te - y)
        return n, lam, e, cs * lam / e

    n, lam, e, x = rule(A["since"])
    chi = round(x, A["digits"])
    q = dict(stats=st.name, area_km2=float(r.area_km2), b=float(r.b), chi_stats=cs, since=A["since"], events=n, years=te - A["since"],
             expected_at_stats=e, tail_mean=lam, chi_exact=x, chi=chi, factor=chi / cs, N6=float(r.N6) * chi / cs,
             p_at_chi=float(poisson.cdf(n, e * chi / cs)))
    for y in A["beside"]:
        n, lam, e, x = rule(y)
        q |= {f"events_{y}": n, f"tail_mean_{y}": lam, f"chi_{y}": round(x, A["digits"]), f"N6_{y}": float(r.N6) * round(x, A["digits"]) / cs}
    return chi, q


def sources(s, T, mmin, kb, kan):
    """(unit, bin centres, rates, fit) of every source of a branch, the Antarctic plane last; kb the shares of the
    budget surface below each depth of `budget_top`; kan the factor of the Antarctic lists of the reference STATS run
    (its seismic rows, a budget and no fit; the same plane and lists in every branch)."""
    fx, fp, fg = T[s["catalogue"]]
    out = []
    for u in GEO[s["geometry"]]:
        if s["rate"] == "seis":
            r = fx[(s["convention"], s["b_option"], u, s["shape"])] if s["pad"] == REF["pad"] else fp[(s["pad"], u, s["shape"])]
            f = F.fit(r, s["ab"], PRE[s["uncertainty"]])
        else:
            k = 1.0 if s["budget_top"] == "edge" else kb[s["budget_top"]][u]
            f = F.rule_h(fg[("H", u, "taper", int(s["rate"][3:]) / 10, s["bottom"])], s["upper"], C["rule_h"]["lower"], k)
        out.append((u, *F.bins(f, mmin), f))
    r = T["ref"][2][("seismic", "antarctic", s["shape"])]
    f = F.fit(r)
    f = dict(f, rate=f["rate"] * kan, budget=float(r["budget"]) * kan)
    out.append(("antarctic", *F.bins(f, mmin), f))
    return out


def tree():
    """The branches of the tree with their weights: the full margin alone (D-IF-03)."""
    t = M["tree"]
    w = 1 / len(t["rate"]["options"])
    rows = [(dict(REF, rate="seis", ab=ab), w * wa) for ab, wa in AB.items()]
    return rows + [(dict(REF, rate=f"geo{round(c * 10):02d}"), w / len(t["chi"]["options"])) for c in t["chi"]["options"]]


def tornado():
    """One-at-a-time rows: (id, level, value, changes to the reference, row it is measured against)."""
    tn = M["tornado"]
    rows = [("ref", "reference", "full margin, seismic, full catalogue, own b, tapered, (a, b) ML", {}, None)]
    rows += [(f"{g}_own", "geometry", "six master units, each with its own fit", dict(geometry=g), "ref") for g in tn["geometry"]]
    rows += [(RH, "rate model", f"moment-constrained (rule H), χ {CHI:g}", dict(rate=RH), "ref")]
    rows += [(f"geo{round(c * 10):02d}", "coupling χ", f"{c:g}", dict(rate=f"geo{round(c * 10):02d}"), RH) for c in tn["chi"]]
    rows += [("ab_p05", "(a, b)", "5th percentile", dict(ab="p05"), "ref"),
             ("ab_p95", "(a, b)", "95th percentile", dict(ab="p95"), "ref")]
    nm = {"nb": "negative binomial, 2-yr counts", "poisson": "Poisson covariance", "gk": "Gardner–Knopoff",
          "gk_gruenthal": "Grünthal windows", "gk_uhrhammer": "Uhrhammer windows", "nn": "nearest neighbour"}
    for u in tn["uncertainty"]:
        rows += [(f"{u}_{a}", "(a, b) uncertainty", f"{nm[u]}, {a[1:]}th", dict(uncertainty=u, ab=a), "ref") for a in ("p05", "p95")]
    rows += [("cut", "MFD shape", "cut at Mmax", dict(shape=s), "ref") for s in tn["shape"]]
    rows += [(f"decl_{c.replace('gk_', '')}", "rate convention", f"declustered, {nm[c]}", dict(convention=c), "ref") for c in tn["convention"]]
    rows += [(f"pad{round(p * 10):02d}", "Mmax pad", f"{p:g}", dict(pad=p), "ref") for p in tn["pad"]]
    for z in tn["bottom"]:
        rows += [(f"z{z:g}", "source bottom", f"{z:g} km", dict(bottom=z), "ref"),
                 (f"z{z:g}_{RH}", "source bottom", f"{z:g} km, rule H χ {CHI:g}", dict(bottom=z, rate=RH), RH)]
    rows += [(f"ar{a:g}", "aspect ratio", f"{a:g}", dict(aspect=a), "ref") for a in tn["aspect"]]
    rows += [(c, C["catalogues"][c].get("level", "catalogue"), C["catalogues"][c]["name"], dict(catalogue=c), "ref") for c in tn["catalogue"]]
    rows += [(f"h_upper_{u:g}s", "rule H upper end", f"Gaussian to cap + {u:g} σ, χ {CHI:g}", dict(rate=RH, upper=u), RH) for u in tn["upper"]]
    rows += [(f"budget_{z:g}km", "budget area", f"surface from {z:g} km, χ {CHI:g}", dict(rate=RH, budget_top=z), RH) for z in tn["budget_top"]]
    return rows


def checks(br, mf, T, area):
    """Per branch and source: rates and moment; the moment against STATS (seismic ML lists of every own fit that STATS
    gives a moment rate, rule H and Antarctic lists against the budget); the seismic ML lists against the N(>= 5, 7, 8)
    of their STATS row (every unit, the master units included); the magnitude that fills each source."""
    from openquake.hazardlib.valid import mag_scale_rel
    mr = {c: pd.read_csv(ROOT / CAT[c] / "moment_rates.csv") for c in T}
    ms = {k: mag_scale_rel(v) for k, v in MSR.items()}
    fill = {}
    for (zb, u), a in area.items():
        for k, m in ms.items():
            g = lambda x: np.log10(m.get_median_area(x, C["rake"])) - np.log10(a)
            fill[(zb, u, k)] = brentq(g, 5.0, 11.0) if g(11.0) > 0 else np.nan
    area_ids = {bid(REF), bid(dict(REF, rate=RH))} | {bid(dict(REF, geometry=g)) for g in M["tornado"]["geometry"]}
    rows, mc, ac, fc = [], [], [], []
    for b in br.itertuples():
        fx, fp, _ = T[b.catalogue]
        for u, c, n, f in mf[b.id]:
            mo = F.moment(c, n)
            rows.append(dict(id=b.id, source=u, b_value=f["b"], m_top=c[-1], N5=n.sum(), N55=F.n_ge(c, n, 5.45),
                             **{f"N{m:g}": F.n_ge(c, n, m - F.DM / 2) for m in (7.0, 8.0, 8.5, 9.0)}, moment=mo))
            ref = np.nan
            if u == "antarctic" or b.rate != "seis":
                ref = f["budget"]
            elif b.b_option == "own" and b.ab == "ml":
                q = mr[b.catalogue]
                q = q[(q.catalogue == b.convention) & (q.unit == u) & (q["shape"] == b.shape) & np.isclose(q.pad, b.pad)]
                ref = q.mdot.iloc[0] if len(q) else np.nan
            mc.append(dict(id=b.id, source=u, rate=b.rate, moment=mo, stats=ref, ratio=mo / ref))
            if u != "antarctic" and b.rate == "seis" and b.ab == "ml" and b.uncertainty == "seq":
                r = fx[(b.convention, "own", u, b.shape)] if b.pad == REF["pad"] else fp[(b.pad, u, b.shape)]
                fc.append(dict(id=b.id, source=u, **{f"{k}_{m:g}": v for m in (5, 7, 8) for k, v in (("list", F.n_ge(c, n, m - F.DM / 2)),
                                                                                                     ("stats", float(r[f"N{m:g}"])))}))
            if b.id in area_ids:
                for k in ms:
                    s = c - F.DM / 2 >= fill[(b.bottom, u, k)]
                    ac.append(dict(id=b.id, source=u, msr=k, area_km2=area[(b.bottom, u)], m_fill=fill[(b.bottom, u, k)],
                                   mmax=f["mmax"] - F.DM / 2, corner=f["corner"], m_top=c[-1], rate_above=n[s].sum(),
                                   share_rate=n[s].sum() / n.sum(), share_moment=F.moment(c[s], n[s]) / mo))
    rt = pd.DataFrame(rows).merge(br.drop(columns=["file"]), on="id")
    fc = pd.DataFrame(fc)
    for m in (5, 7, 8):
        fc[f"ratio_{m}"] = fc[f"list_{m}"] / fc[f"stats_{m}"]
    return rt, pd.DataFrame(mc), pd.DataFrame(ac), fc


def closure(T):
    """Seismic moment of the own tapered ML list of each unit and convention over μ A v (edge–50, full coupling)."""
    fx, _, fg = T["ref"]
    rows = []
    for u in [u for u in C["units"] if ("H", u, "taper", CHI, REF["bottom"]) in fg]:
        g = fg[("H", u, "taper", CHI, REF["bottom"])].budget / CHI
        for conv in ["full", *M["tornado"]["convention"]]:
            c, n = F.bins(F.fit(fx[(conv, "own", u, "taper")]), C["mmin"])
            rows.append(dict(source=u, convention=conv, seismic=F.moment(c, n), full_coupling=g, chi_seismic=F.moment(c, n) / g))
    return pd.DataFrame(rows)


def record_check(T, kb, st, ac, rows, kan):
    """
    Rule H at χ 0.8 against the record (D-IF-13), for the reference cut and the rows of rule H measured against it.

    On the full margin: events of Mw ≥ 7.5 since 1830 and ≥ 8.5 since 1550 against the count
    each list expects, the Poisson probabilities of as few and of as many, and the return time of the Gaussian. Per unit:
    the cap, the list ends with the Gaussian to + 2 σ and with the reference cut, the largest event, the magnitude that
    fills the source (each scaling relation) and the share of the list's moment above it.
    """
    x = pd.read_csv(st / "fmd_counts.csv").query("catalogue == 'full' and shape == 'taper'")
    span = x[x.unit.isin(C["units"])].years.max()
    var = [("rule_h", dict(rate=RH))] + [(k, ch) for k, _, _, ch, a in rows if a == RH and {"upper", "budget_top"} & set(ch)]
    hk = next(k for k, ch in var if "upper" in ch)
    rec, L = [], {}
    for k, ch in var:
        for u, c, n, f in sources(dict(REF, **ch), T, C["mmin"], kb, kan)[:-1]:
            L[k, u] = (c, n, f)
            rec.append(dict(variant=k, unit=u, budget=f["budget"], cap=f["cap_m"], top=f["top"], corner=f["corner"], char=f["char"],
                            T_char=1 / f["char"] if f["char"] else np.inf, **F.record(c, n, x[x.unit == u], span)))
    rec = pd.DataFrame(rec)
    for m in ("75", "85"):
        rec[f"p{m}_fewer"] = poisson.cdf(rec[f"n{m}_obs"].round(), rec[f"n{m}_exp"])
        rec[f"p{m}_more"] = poisson.sf(rec[f"n{m}_obs"].round() - 1, rec[f"n{m}_exp"])
    fm = ac[ac.id == bid(dict(REF, rate=RH))].pivot_table(index="source", columns="msr", values="m_fill", dropna=False)
    up = []
    for u in GEO["margin"]:
        o = dict(unit=u, cap=L["rule_h", u][2]["cap_m"], end_2s=L[hk, u][2]["top"], end_ref=L["rule_h", u][2]["top"],
                 largest=x[(x.unit == u) & (x["count"] > 0)].mw.max())
        for k in MSR:
            o[f"fill_{k}"] = fm.loc[u, k]
            for v, lab in ((hk, "2s"), ("rule_h", "ref")):
                c, n, _ = L[v, u]
                a = c - F.DM / 2 >= fm.loc[u, k]
                o[f"share_{k}_{lab}"] = F.moment(c[a], n[a]) / F.moment(c, n)
        up.append(o)
    return rec, pd.DataFrame(up)


def tree_check(tr):
    """Branch sets of a tree.json whose weights do not add up to 1, or that hold a weight 0."""
    bad = [(s["level"], s.get("under")) for s in tr["sets"] if abs(sum(s["values"].values()) - 1) > 1e-9 or min(s["values"].values()) <= 0]
    for k in ("branches", "msr"):
        w = [b["weight"] for b in tr[k]]
        if abs(sum(w) - 1) > 1e-9 or min(w) <= 0:
            bad.append((k, None))
    return bad


def write(out, br, mf, geo, tr, rows, head, chi):
    nr = out / "nrml"
    for b in br.itertuples():
        g = geo[b.bottom]
        for k, v in MSR.items():
            s = [X.complex_fault(f"{u}_{b.id}_{k}", u, g[u], C["trt"], X.mfd(c, n), v, b.aspect, C["rake"]) for u, c, n, _ in mf[b.id]]
            X.model(nr / f"{b.file}_{k}.xml", f"interface {b.id}, {k}", s)
    t = br.set_index("id").loc[[i for i, _ in tr]]
    w = [x for _, x in tr]
    X.logic_tree(nr / "source_lt_interface.xml", [("sourceModel", [(f"b{i:03d}_{k}", [f"{f}_{k}.xml"], x / len(TM))
                                                                   for i, (f, x) in enumerate(zip(t.file, w)) for k in TM])])
    (nr / "branches.json").write_text(json.dumps(dict(head, branches=json.loads(br.to_json(orient="records"))), indent=1))
    tt = M["tree"]
    eq = lambda o: {f"{x:g}" if isinstance(x, float) else x: 1 / len(o) for x in o}
    sets = [dict(level="rate model", values=dict(zip(["seismic", "moment-constrained"], eq(tt["rate"]["options"]).values()))),
            dict(level="coupling χ", under="moment-constrained", values=eq(tt["chi"]["options"])),
            dict(level="(a, b)", under="seismic", values=AB),
            dict(level="rupture scaling", values=eq(TM))]
    fixed = {s["level"]: next(iter(s["values"])) for s in sets if len(s["values"]) == 1} | {
        "geometry": "full margin", "rate convention": REF["convention"], "b": "own fit", "Antarctic coupling χ": chi}
    trj = dict(head, logic_tree="source_lt_interface.xml", sets=[s for s in sets if len(s["values"]) > 1], fixed=fixed,
               branches=[dict(id=i, files={k: f"if_{i}_{k}.xml" for k in TM}, weight=x, **{k: t.loc[i, k] for k in FIELDS}) for i, x in tr],
               msr=[dict(id=f"msr_{k}", value=MSR[k], weight=1 / len(TM)) for k in TM])
    trj = json.loads(json.dumps(trj, default=float))
    assert not tree_check(trj), tree_check(trj)
    (nr / "tree.json").write_text(json.dumps(trj, indent=1))
    msr = {f"msr_{k}": 1 / len(TM) for k in TM}
    rr = [dict(id=k, level=lv, value=va, branches={bid(dict(REF, **ch)): 1.0}, msr=msr, against=a) for k, lv, va, ch, a in rows]
    rr += [dict(id=f"msr_{k}", level="rupture scaling", value=k, branches={bid(REF): 1.0}, msr={f"msr_{k}": 1.0}, against="ref") for k in MSR
           if [k] != TM]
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
    dat, st = ROOT / C["data"], ROOT / C["stats"]
    geo, area, at, lines = geometry(dat, st)
    at.round(3).to_csv(out / "tables" / "areas.csv", index=False)
    print(at.round(2).to_string(index=False))
    chi, cq = coupling(st)
    pd.DataFrame([cq]).to_csv(out / "tables" / "antarctic_coupling.csv", index=False, float_format="%.6g")
    print("Antarctic coupling by the rule:", {k: round(v, 5) if isinstance(v, float) else v for k, v in cq.items()})
    T = {c: fits(ROOT / p) for c, p in CAT.items()}
    tr = [(bid(s), w) for s, w in tree()]
    rows = tornado()
    specs = {bid(s): s for s, _ in tree()} | {bid(dict(REF, **ch)): dict(REF, **ch) for _, _, _, ch, _ in rows}
    br = pd.DataFrame([dict(id=i, file=f"if_{i}", **s) for i, s in specs.items()])
    br["tree"] = br.id.isin([i for i, _ in tr])
    br["weight"] = br.id.map(dict(tr)).fillna(0.0)
    kb = {z: below(dat, z) for z in M["tornado"]["budget_top"]}
    print("share of the budget surface below", {z: {u: round(v, 4) for u, v in q.items()} for z, q in kb.items()})
    mf = {i: sources(s, T, C["mmin"], kb, cq["factor"]) for i, s in specs.items()}
    rt, mc, ac, fc = checks(br, mf, T, area)
    cl = closure(T)
    rc, ue = record_check(T, kb, st, ac, rows, cq["factor"])
    print(rc.round(4).to_string(index=False))
    print(ue.round(3).to_string(index=False))
    for k, x in (("rates", rt), ("moment_check", mc), ("fit_check", fc), ("area_check", ac), ("closure", cl), ("record", rc), ("upper_end", ue)):
        x.round(8).to_csv(out / "tables" / f"{k}.csv", index=False)
    bad = mc[(mc.ratio - 1).abs() > 1e-3]
    print(f"{len(br)} files, {len(tr)} in the tree; moment checks {mc.ratio.notna().sum()}, outside 0.1 %: {len(bad)}")
    print(mc.groupby("rate").ratio.agg(["count", "min", "max"]).round(6).to_string())
    print("fit check, list over STATS:", {m: (round(fc[f"ratio_{m}"].min(), 6), round(fc[f"ratio_{m}"].max(), 6)) for m in (5, 7, 8)}, len(fc), "lists")
    print(ac.round(3).to_string(index=False))
    head = dict(date=datetime.date.today().isoformat(), reads=dict(data=C["data"], stats=C["stats"], catalogues={k: v["stats"] for k, v in C["catalogues"].items()}),
                min_mag=C["mmin"], max_distance_km=round(DIST), antarctic_coupling=chi, msr_note="one file per branch and scaling relation (`file`_<msr>.xml): OpenQuake 3.26.2 "
                "accepts setMSRAbsolute for one source only, so the relation is written into the files and weighted in the sourceModel level")
    write(out, br, mf, geo, tr, rows, head, chi)
    oqcheck.jobs(out, br)
    figs.run(out / "figs", geo, br, mf, rt, cl, T, st, lines)
    meta = dict(date=head["date"], reads=head["reads"], found=dict(files=len(br), tree=len(tr), moment_outside_0p1pct=len(bad), budget_share_below=kb,
                                                                   antarctic=cq),
                settings=dict(interface=C, model=M))
    (out / "run.yaml").write_text(yaml.safe_dump(json.loads(json.dumps(meta, default=float)), sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main())
