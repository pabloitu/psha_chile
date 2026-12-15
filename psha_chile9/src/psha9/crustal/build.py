"""One CR run: the background patterns, the single-fault sources, the multi-fault sources, the join, the OpenQuake
files of every branch and tornado row, the manifests tree.json / tornado.json / branches.json (D-LT-06), the tables
and run.yaml.

Usage: python -m psha9.crustal.build [--cat <row>]   (the catalogue rows first, then the run)
"""
import datetime
import json

import numpy as np
import pandas as pd
import yaml

from . import background as BG
from . import common as C
from . import faults as F
from . import join as J
from . import multifault as MF
from . import nrml as X
from . import u3 as U
from ..stats import gr as G

OQ, PT = C.CFG["oq"], C.CFG["background"]["point"]
TRT = OQ["trt"]
M = C.MODEL
REF = M["reference"]
MFC = C.CFG["multifault"]
MMIN_SRC = float(C.CENTRES[0])
NM = {"gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer", "nn": "nearest-neighbour"}


def fk(m):
    return f"m{int(round(m * 10)):02d}"


# the inversion as in the tree, with the budget psi times the slip rate (tornado rows), and the same with the catalogue
# rows only up to a magnitude (MROW, tornado rows); FSH: the SHERIFS reference with another target shape on the Fagnano
MROW = {f"u3_{fk(m)}": m for m in M["tornado"].get("u3_free_mrow", [])}
FSH = {f"sherifs_fag{s.lower()}": s for s in M["tornado"].get("fagnano_shape", [])}
INV = {"u3": "UCERF3-form inversion", "u3_free": "UCERF3-form inversion without the implied coupling",
       **{k: f"UCERF3-form inversion without the implied coupling, catalogue rows to Mw {m:g}" for k, m in MROW.items()}}


def tag(p):
    return f"{int(round(p * 100)):03d}"


def tt(z):
    return "tcls" if z is None else f"t{int(z):02d}"


def fp(pad):
    return f"fpad{int(round(pad * 10)):02d}"


def hypo(key, three=False):
    """Hypocentre depths of a cell as (probability, depth): the one depth of its class, or its three at 1/3 each
    (equal depths merged)."""
    h = BG.depths()["arc" if key == "arc_north" else key]
    if not three:
        return [(1.0, h["one"])]
    w = (0.3334, 0.3333, 0.3333)
    return [(round(sum(p for p, z in zip(w, h["three"]) if z == u), 4), u) for u in sorted(set(h["three"]))]


def bgfile(nr, fn, title, lists, pat, keys, rows, three=False, db="A"):
    """Point sources of one background: lists the rates on CENTRES per region after the join, pat the pattern of one
    declustering option (normalised within each region, so a region's cells carry its own rate), keys the plane set
    of every cell."""
    cell = np.zeros((len(pat), C.CENTRES.size))
    ins = BG.inside(db, pat.lon, pat.lat)
    for r, c in C.REGIONS.items():
        idx = C.region_of(np.full(len(pat), c, object), pat.lon.to_numpy(), pat.lat.to_numpy()) == r
        p = pat[c].to_numpy()[idx]
        if p.sum() > 0:
            # a list alone: no cut (the row without faults); (fit, m): inside the buffers the cell ends below m
            fit, m = lists[r] if isinstance(lists[r], tuple) else (lists[r], None)
            part = (p / p.sum())[:, None] * fit[None, :]
            if m is not None:
                # inside the buffers; the whole region where the linked system has a region of its own
                part[np.ones(len(p), bool) if r in J.WHOLE else ins[idx]] *= (C.CENTRES < m - 1e-6)[None, :]
            cell[idx] += part
    nd = {k: BG.npd_rows(k) for k in set(keys)}
    hd = {k: hypo(k, three) for k in set(keys)}
    srcs = []
    for j in range(len(pat)):
        q = cell[j]
        if q.sum() <= 0:
            continue
        q = q[:np.nonzero(q > 0)[0].max() + 1]
        i = f"bg{j:05d}"
        srcs.append(X.point(i, pat.lon[j], pat.lat[j], PT["usd"], PT["lsd"], hd[keys[j]], TRT, X.mfd(MMIN_SRC, q), PT["msr"], PT["aspect"], nd[keys[j]]))
        rows.append(dict(file=fn, source=i, N=q.sum(), m_top=round(MMIN_SRC + C.DM * (len(q) - 1), 2)))
    X.model(nr / fn, title, srcs)
    print(fn, len(srcs), "sources, N", round(float(cell.sum()), 4), flush=True)
    return dict(file=fn, kind="background", n_sources=len(srcs), N5=float(cell.sum()), N6=float(cell[:, C.CENTRES >= 5.95].sum()))


def joined(fit, fm, shape="taper", cuts=None):
    """The fit per region and the magnitude where its background ends inside the fault buffers (the fault threshold,
    or cuts[region], the first bin the branch's faults fill); outside the buffers the background keeps the fit."""
    return {r: (fit[(r, shape)], (cuts or {}).get(r, J.CUT)) for r in C.REGIONS}


def sf(q, z, r, fn, rows):
    """One simple-fault source of a source row q with rates r on the fault grid."""
    r = r[:np.nonzero(r > 0)[0].max() + 1]
    sid = "MF_system" if q.system else X.sid(q.fid)
    rows.append(dict(file=fn, source=f"f_{sid}", N=r.sum(), m_top=round(F.MMIN + C.DM * (len(r) - 1), 2)))
    return X.simple_fault(f"f_{sid}", q["name"], q.trace, 0.0, z, q.dip, q.rake, TRT, X.mfd(F.MMIN, r), C.FM["msr"], C.FM["aspect"])


def seg_files(nr, db, s, rr, rows, pad, psis=None, scale=None):
    """Single-fault files of a database, one per branch (psi, thickness, shape); with `scale` the rates of the
    reference psi scaled to that effective coupling (a single-fault MFD is linear in its moment, hence in psi)."""
    files = []
    for j, (p, z, k) in enumerate(F.BR):
        if psis is not None and p not in psis:
            continue
        if scale is None:
            fn, c, f = f"cr_seg_{db}_psi{tag(p)}_{tt(z)}_{k}_{fp(pad)}.xml", p, 1.0
            title = f"crustal faults {db}, segmented, psi {p}, thickness by class, {k}, fault pad {pad}"
        else:
            fn, c, f = f"cr_seg_{db}_c{tag(scale)}_{tt(z)}_{k}_{fp(pad)}.xml", scale, scale / p
            title = f"crustal faults {db}, segmented, effective coupling {scale:.3f}, thickness by class, {k}, fault pad {pad}"
        X.model(nr / fn, title, [sf(q, q.z, rr[i, j] * f, fn, rows) for i, q in s.iterrows()])
        files.append(dict(file=fn, kind="faults", system="seg", db=db, psi=c, **({} if scale is None else {"coupling": c}), thickness="class", fshape=k, fault_pad=pad))
    return files


def mf_parts(r, S):
    """The (sections, result) of every linked system of one multi-fault branch."""
    return [(S[r["key"]], r)] + [(S[k], q) for k, q in r["other"].items()]


def mf_other(S, s):
    """The single-fault sources that are not sections of a linked system (the joined Fagnano source is)."""
    linked = {f for sl in S.values() for f in sl.fid}
    return np.array([not set(m) <= linked for m in s.members])


def mf_cls(r, S, s, rr, psi):
    """Per unit the fault MFD of one multi-fault branch on CENTRES: the rates of the linked systems' faults and
    scenarios and of the region's other faults inside the run (unit of the longest member), the remaining faults at
    their single-fault mean of the shapes at psi."""
    other, xi = mf_other(S, s), r["extra_idx"]
    other[xi] = False
    j = [i for i, (p, z, k) in enumerate(F.BR) if p == psi]
    um = J.unit_masks(s)
    out = {u: J.on_centres(rr[other & um[u]][:, j].mean(axis=1).sum(axis=0)) for u in C.UNITS}
    reg = C.region_of(s.cls.to_numpy()[xi], s.lon.to_numpy()[xi], s.lat.to_numpy()[xi])
    # a unit that is both class and region (backarc, Patagonia) is counted once
    for c, u2, x in zip(s.cls.to_numpy()[xi], reg, r["extra_rates"]):
        for u in {c, u2}:
            out[u] = out[u] + J.on_centres(x)
    for sl, q in mf_parts(r, S):
        reg = C.region_of(sl.cls, sl.lon, sl.lat)
        for i in range(len(sl)):
            for u in {sl.cls[i], reg[i]}:
                out[u] = out[u] + J.on_centres(q["fault_rates"][i])
        for mem, x in zip(q["members"], q["scenario_rates"]):
            k = max(mem, key=lambda i: sl.L[i])
            for u in {sl.cls[k], reg[k]}:
                out[u] = out[u] + J.on_centres(x)
    return out


def mf_file(nr, r, S, s, rr, rows, db="A", suffix=""):
    """One multi-fault branch file: the faults outside the run with their single-fault rates (mean of the shapes at
    the branch psi, model thickness), the region's other faults with their rates of the run at the system thickness,
    the sections of each linked system with their MFD, the linked ruptures of each system as one multi-fault source;
    the sections file of the thickness."""
    z, psi = r["z"], r["psi"]
    fn = f"cr_mf_{db}_{r['method']}_j{r['jump']:g}{'c' if r['coulomb'] else 'n'}_psi{tag(psi)}_{tt(z)}_{r['scl']}{suffix}.xml"
    inv = r["method"] in INV
    sec = f"cr_sections_{db}_{tt(z)}{'_u3' if inv else ''}.xml"
    j = [i for i, (p, zz, k) in enumerate(F.BR) if p == psi]
    other, xi = mf_other(S, s), r["extra_idx"]
    other[xi] = False
    srcs = [sf(s.loc[i], s.z[i], rr[i, j].mean(axis=0), fn, rows) for i in np.flatnonzero(other)]
    srcs += [sf(s.loc[i], z, x, fn, rows) for i, x in zip(xi, r["extra_rates"]) if x.sum() > 0]
    secs, nrup, nsc = [], 0, 0
    for sl, q in mf_parts(r, S):
        key = q["key"]
        pl = {k: X.planes(np.asarray(sl.trace[k]), z, float(sl.dip[k])) for k in range(len(sl))}
        pre = "u3_" if inv else ""
        ids = {k: [f"s_{db}_{tt(z)}_{pre}{X.sid(sl.fid[k])}_{n}" for n in range(len(pl[k]))] for k in pl}
        if q.get("paths") is None:
            secs += [(i, [pp]) for k in pl for i, pp in zip(ids[k], pl[k])]
        for k in range(len(sl)):
            if q["fault_rates"][k].sum() > 0:
                srcs.append(sf(sl.loc[k], z, q["fault_rates"][k], fn, rows))
        rups = []
        if q.get("paths") is not None:
            # the inversion: each path on its own subsections, one section per 5 km piece
            sb = q["sub"]
            sids = [f"s_{db}_{tt(z)}_{pre}{X.sid(sl.fid[int(f)])}_{int(k)}" for f, k in zip(sb.fault, sb.k)]
            secs += [(i, X.planes(np.asarray(ll), z, float(sl.dip[int(f)]))) for i, ll, f in zip(sids, q["sub_ll"], sb.fault)]
            for subs, fts, mw, x in zip(q["paths"]["subs"], q["paths"]["faults"], q["paths"]["mw"], q["paths"]["rate"]):
                if x <= 0:
                    continue
                rake = float(sl.rake[max(fts, key=lambda k: sl.L[k])])
                rups.append((float(mw), [sids[i] for i in subs], rake, float(x)))
        else:
            for mem, x in zip(q["members"], q["scenario_rates"]):
                if x.sum() <= 0:
                    continue
                rake = float(sl.rake[max(mem, key=lambda k: sl.L[k])])
                for kk in np.nonzero(x > 0)[0]:
                    rups.append((C.FC[kk], [i for k in mem for i in ids[k]], rake, x[kk]))
        if rups:
            srcs.append(X.multi_fault(f"mf_{db}_{key}", f"{MFC['systems'][key]['name']} multi-fault ruptures, {db}", TRT, rups))
            rows.append(dict(file=fn, source=f"mf_{db}_{key}", N=sum(u[3] for u in rups), m_top=round(max(u[0] for u in rups), 2)))
        nrup, nsc = nrup + len(rups), nsc + len(q["members"])
    X.model(nr / fn, f"crustal faults {db}, multi-fault ({INV[r['method']] if inv else 'SHERIFS'}; Fagnano by SHERIFS), jump {r['jump']:g} km{' with the Coulomb filter' if r['coulomb'] else ''}, "
            f"psi {psi}, thickness {z:g} km, {r['scl']}", srcs, itime=OQ["itime"])
    if not (nr / sec).exists():
        X.sections(nr / sec, f"linked-system sections {db}, 0-{z:g} km", secs)
    print(fn, len(srcs), "sources", nrup, "ruptures", flush=True)
    return dict(file=fn, sections=sec, kind="faults", system="mf", method=r["method"], db=db, jump=r["jump"], coulomb=r["coulomb"], psi=psi, thickness=z, scaling=r["scl"],
                scenarios=nsc, n_ruptures=nrup)


def mf_branch(out, S, chains, sA, rA, xi, fit, b, log, z, p, sc, jk, cf, me):
    """One multi-fault branch: the Liquiñe–Ofqui by its method with the region's other faults inside the run, every
    other linked system by SHERIFS, and the fault MFD per unit."""
    sl, extra = S["lofs"], sA.iloc[xi]
    if me in INV:
        # the inversion fits the whole regional fit: the region is cut whole, its share outside is 0 (item 22)
        r = U.branch(out, "lofs", sl, z, p, sc, fit * (1.0 - J.OUT.get("lofs", 0.0)), extra, log, jump=jk, coulomb=cf, implied=me == "u3", mrow=MROW.get(me))
    else:
        r = MF.branch(out, "lofs", sl, chains["lofs"], z, p, sc, b["lofs"], log, jump=jk, coulomb=cf, extra=extra)
    r["extra_idx"], r["method"] = xi, me
    r["other"] = {k: MF.branch(out, k, S[k], chains[k], z, p, sc, b[S[k].cls[0]], log, jump=jk, coulomb=cf, shape=FSH.get(me, "GR") if k == "fagnano" else "GR")
                  for k in S if k != "lofs"}
    r["cls"] = mf_cls(r, S, sA, rA, p)
    return r


def coupling(d, sA, rA, mfr, keys, fit, b, tab):
    """
    Effective coupling per method in the Liquiñe–Ofqui region (D-CR-12, D-CR-19). Three quantities kept apart: psi,
    the input share of the slip rate declared seismic; the unspent share, the budget a method could not turn into
    earthquakes (SHERIFS's NMS); c = psi x (1 - unspent), the share of the database slip rate that becomes earthquakes.

    Writes coupling.csv (per method, psi and law: unspent, c, the moment released, N(>= 6) against the fit and against
    the count observed since the crustal table, P(>= test magnitude since the test year)), coupling_fit.csv (per method
    and law the psi at which N(>= 6) meets the fit, the count observed on the crustal table and on the margin table
    with its historical steps, with the 16-84 % Poisson interval of the count, and the c that goes with it),
    lofs_counts.csv and lofs_events_m6.csv (the Mw >= 6 events of the region inside the margin table). Returns the
    two tables.
    """
    from scipy import stats
    T, te = MFC["test"], d.attrs["te"]
    inreg = J.unit_masks(sA)["lofs"]
    k6 = C.CENTRES >= 5.95
    fit6 = J.nge(fit, 6.0)
    obs = {}
    for name, table in (("crustal_table", C.tables()["fit"]), ("margin_table", C.tables()["full"])):
        n, Tb, cnt = J.observed(d, "lofs", b, table)
        yr = te - Tb
        steps = {}
        for m, y in zip(C.CENTRES[k6], yr[k6]):
            if np.isfinite(y):
                steps.setdefault(round(float(y)), float(m))
        obs[name] = dict(rate=float(n[k6].sum()), count=float(cnt[k6].sum()), since=float(np.nanmin(np.where(np.isfinite(yr[k6]), yr[k6], np.nan))),
                         years="; ".join(f"{m:.1f} from {y}" for y, m in sorted(steps.items(), key=lambda q: q[1])))
    pt = lambda r: 1 - np.exp(-J.nge(r, T["m"]) * (te - T["since"]))
    rows = []
    for p in C.FM["psi"]:
        jb = [i for i, (pp, z, kk) in enumerate(F.BR) if pp == p]
        r = np.array([J.on_centres(rA[inreg][:, j].sum(axis=0)) for j in jb])
        m = r.mean(axis=0)
        rows.append(dict(method="single", psi=p, scaling=f"{len(jb)} shapes", unspent=0.0, c=p, moment=J.mom(m), N6=J.nge(m, 6.0),
                         N6_lo=min(J.nge(x, 6.0) for x in r), N6_hi=max(J.nge(x, 6.0) for x in r), N_test=J.nge(m, T["m"]), P_test=pt(m)))
    for key in keys:
        r = mfr[key]
        tot = r["cls"]["lofs"]
        uns = float(np.average(np.r_[r["slip_left"], r["extra_left"]], weights=np.r_[r["budget"], r["extra_budget"]]))
        rows.append(dict(method=r["method"], psi=r["psi"], scaling=r["scl"], unspent=uns, c=r["psi"] * (1 - uns), moment=J.mom(tot), N6=J.nge(tot, 6.0),
                         N6_lo=np.nan, N6_hi=np.nan, N_test=J.nge(tot, T["m"]), P_test=pt(tot)))
    ct = pd.DataFrame(rows)
    ct["N6_over_fit"], ct["N6_over_obs"] = ct.N6 / fit6, ct.N6 / obs["crustal_table"]["rate"]
    ct["fit_N6"], ct["obs_N6"], ct["obs_count"] = fit6, obs["crustal_table"]["rate"], obs["crustal_table"]["count"]
    ct.to_csv(tab / "coupling.csv", index=False, float_format="%.5g")
    # the psi at which N(>= 6) meets a target: N(>= 6) is linear in psi for single faults (the budget) and nearly so
    # for SHERIFS (a line through the three psi); the interval from the Poisson 16-84 % bounds of the count. The
    # inversion has no such psi: its MFD rows hold it at the fit whatever the budget (rows left empty)
    nc = obs["crustal_table"]["count"]
    lo, hi = stats.chi2.ppf(0.16, 2 * nc) / 2 / nc, stats.chi2.ppf(0.84, 2 * nc + 2) / 2 / nc
    targets = {"fit": fit6, "observed_crustal_table": obs["crustal_table"]["rate"], "observed_margin_table": obs["margin_table"]["rate"]}
    fits = []
    for (me, sc), g in ct.groupby(["method", "scaling"], sort=False):
        g = g.sort_values("psi")
        a, b0 = (0.0, 0.0) if me in INV else np.polyfit(g.psi, g.N6, 1)
        for tg, v in targets.items():
            for lab, f in (("", 1.0), ("_lo", lo), ("_hi", hi)):
                pf = (v * f - b0) / a if abs(a) > 1e-12 else np.nan
                uns = float(np.interp(pf, g.psi, g.unspent)) if np.isfinite(pf) else np.nan
                fits.append(dict(method=me, scaling=sc, target=tg + lab, N6_target=v * f, psi=pf, unspent=uns, c=pf * (1 - uns)))
    cf = pd.DataFrame(fits)
    cf.to_csv(tab / "coupling_fit.csv", index=False, float_format="%.4g")
    pd.DataFrame([dict(table=k, **v) for k, v in obs.items()]).to_csv(tab / "lofs_counts.csv", index=False)
    yr, _ = G.table_years(C.tables()["full"], te)
    kb = G.kbin(d.mw)
    w = C.weight(d, "lofs")
    ok = (w > 0) & (d.mw.to_numpy() >= 5.95) & (kb >= 0) & (kb < yr.size)
    ok[ok] = d.t.to_numpy()[ok] >= yr[kb[ok]]
    cols = [c for c in ("time", "t", "lon", "lat", "depth", "depth_sigma", "depth_kind", "depth_src", "mw", "mw_sigma", "mw_src", "a6_class_hint") if c in d]
    ev = d.loc[ok, cols].copy()
    ev["weight_lofs"] = w[ok]
    ev["complete_since"] = yr[kb[ok]]
    ev.to_csv(tab / "lofs_events_m6.csv", index=False, float_format="%.4f")
    return ct, cf


def cat_row(cat):
    """
    A catalogue tornado row (D-LT-09): the reference path rebuilt on another base, the stats and catalogue runs of
    `catalogues[cat]` in crustal.yaml (the NonLinLoc twin, the interface band). On that base: the patterns, the class
    fits, the single faults' b and the SHERIFS reference branch, into <run>/cat_<cat>/ (patterns, class fits, the
    SHERIFS runs, the rates manifest); the background (joined with that branch's fault classes) and the fault file
    into nrml/ with the suffix _cat_<cat>; a record nrml/cat_<cat>.json the main build reads to add the row.
    """
    C.RUNS.update(C.runs(cat))
    out = C.out_dir()
    sub, nr = out / f"cat_{cat}", out / "nrml"
    tab = sub / "tables"
    tab.mkdir(parents=True, exist_ok=True)
    nr.mkdir(exist_ok=True)
    d = C.crustal(C.catalogue())
    b = {u: C.unit_fit(u)["b"] for u in C.UNITS}
    pats = BG.run(sub)
    J.OUT.update(BG.outside_share(pats[REF["pattern"]], "A")[0])
    ft = J.fits("full")
    pd.DataFrame([dict(unit=u, rates="full", **{q: v for q, v in C.unit_fit(u, sh).items() if q not in ("row", "unit")}) for u in C.UNITS for sh in ("taper", "trunc")]).to_csv(tab / "class_fits.csv", index=False)
    sA, rA = F.load("A", pad=REF["fault_pad"])
    S = {k: MF.system(k, "A") for k in MFC["systems"]}
    chains = {k: MF.scenarios(S[k], k, REF["jump"], REF["coulomb"])[0] for k in S}
    xi = np.flatnonzero(mf_other(S, sA) & J.unit_masks(sA)["lofs"])
    fit = ft[("lofs", "taper")]
    r = mf_branch(sub, S, chains, sA, rA, xi, fit, b, out.parent / f"{C.CFG['run']}_cat_{cat}_sherifs.log",
                  REF["mf_thickness"], REF["psi"], REF["scaling"], REF["jump"], REF["coulomb"], "sherifs")
    rows_r = []
    f = mf_file(nr, r, S, sA, rA, rows_r, suffix=f"_cat_{cat}")
    keys = C.plane_key(C.cells().cls, C.cells().lat)
    fn = f"cr_bg_full_{REF['pattern']}_taper_mfA_cat_{cat}.xml"
    bgfile(nr, fn, f"crustal background, catalogue row {cat}, {REF['pattern']} pattern, tapered fit, multi-fault A", joined(ft, r["cls"]), pats[REF["pattern"]], keys, rows_r)
    pd.DataFrame(rows_r).to_csv(tab / "rates.csv", index=False, float_format="%.6e")
    tst = mf_test(d, r, r["cls"], fit, b["lofs"])
    pd.DataFrame([tst]).round(5).to_csv(tab / "mf_reference.csv", index=False)
    rec = dict(cat=cat, reads={k: str(v.relative_to(C.ROOT)) for k, v in C.RUNS.items()}, bg=fn, file=f["file"], sections=f["sections"],
               b_lofs=float(b["lofs"]), lofs_fit_N6=float(J.nge(fit, 6.0)), lofs_N6=float(tst["lofs_N6"]), faults_over_fit6=float(tst["faults_over_fit6"]), slip_left=float(tst["slip_left"]))
    (nr / f"cat_{cat}.json").write_text(json.dumps(rec, indent=1, default=float))
    print(f"catalogue row {cat}: {rec}", flush=True)


def mf_test(d, r, cls, fit, b):
    """The Mw 7.7 test on one branch against the LOFS region: the region's faults over its fit at Mw >= 6 and 7,
    N(>= 7), the top magnitude, the rate and P(at least one) of the test magnitude since its year, the slip left, and
    the counts with the seismicity model cut at the fault threshold; for the region's other faults and for every other
    linked system N(>= 6), N(>= 7), top magnitude and slip left."""
    T = MFC["test"]
    tot = cls["lofs"]
    lofs = r["fault_rates"].sum(axis=0) + (r["scenario_rates"].sum(axis=0) if len(r["scenario_rates"]) else 0)
    n77 = float(lofs[C.FC >= T["m"] - 0.05].sum())
    jit = lambda q: float(np.std(q["n6_runs"]) / np.mean(q["n6_runs"])) if q.get("n6_runs") is not None and len(q["n6_runs"]) > 1 else np.nan
    x = r["extra_rates"].sum(axis=0)
    ext = dict(lofs_N6_cv=jit(r), runs=r.get("runs", 1), x_n=len(r["extra_rates"]), x_N6=float(x.sum()), x_N7=float(x[C.FC >= 6.95].sum()),
               x_top=float(C.FC[x > 0].max()) if (x > 0).any() else np.nan, x_slip_left=float(np.average(r["extra_left"], weights=r["extra_budget"])))
    for k, q in r["other"].items():
        x = q["fault_rates"].sum(axis=0) + (q["scenario_rates"].sum(axis=0) if len(q["scenario_rates"]) else 0)
        ext.update({f"{k}_N6": float(x.sum()), f"{k}_N7": float(x[C.FC >= 6.95].sum()), f"{k}_N75": float(x[C.FC >= 7.45].sum()),
                    f"{k}_top": float(C.FC[x > 0].max()) if (x > 0).any() else np.nan, f"{k}_slip_left": float(np.average(q["slip_left"], weights=q["budget"])),
                    f"{k}_N6_cv": jit(q)})
    return dict(name=r["name"], method=r["method"], thickness=r["z"], psi=r["psi"], scaling=r["scl"], jump=r["jump"], coulomb=r["coulomb"],
                scenarios=len(r["members"]), coupling=r.get("coupling", np.nan), mmin_fill=r.get("mmin_fill", F.MMIN),
                slip_left_c=float(np.average(r["slip_left_c"], weights=r["budget"])) if "slip_left_c" in r else np.nan,
                lofs_N6=float(lofs.sum()), lofs_N7=float(lofs[C.FC >= 6.95].sum()), faults_over_fit6=J.nge(tot, 6.0) / J.nge(fit, 6.0),
                faults_over_fit7=J.nge(tot, 7.0) / J.nge(fit, 7.0), top=float(C.FC[lofs > 0].max()) if (lofs > 0).any() else np.nan,
                n_test=n77, p_test=1 - np.exp(-n77 * (d.attrs["te"] - T["since"])), fit_n_test=J.nge(fit, T["m"]), fit_p_test=1 - np.exp(-J.nge(fit, T["m"]) * (d.attrs["te"] - T["since"])),
                slip_left=float(np.average(r["slip_left"], weights=r["budget"])), **ext, **J.hist_checks(d, "lofs", tot, fit, b, bg=J.model_bg(fit, tot, "lofs", r.get("mmin_fill"))))


def tree(cases, mff, segf, bgu, bgseg, r0, psi0):
    """
    The branch sets and the paths of the tree (D-LT-06, D-LT-08; single faults back on 15 Dec, DECISIONS item 34): one
    path per combination of the sets that apply. The multi-fault system by method, scaling and, under SHERIFS, psi
    (the inversion's files at the reference psi); the single-fault system by psi and MFD shape. Weights equal inside
    a set; a path's weight is the product of its branches.

    Parameters
    ----------
    cases : the multi-fault keys of the tree (thickness, psi, scaling, jump, filter, method)
    mff : per key the record of its fault file (method, psi, scaling, file, sections)
    segf : the single-fault files of the model database at the reference pad (psi, fshape, file)
    bgu : key -> the background file of a multi-fault path; bgseg : the background file of the single-fault paths

    Returns
    -------
    sets, paths : as written to tree.json
    """
    T = M["tree"]
    systems, methods = T["system"]["options"], T["method"]["options"]
    sets = []
    for sid, q in T.items():
        if q["applies"] != "all" and q["applies"] not in systems and q["applies"] not in methods:
            continue
        sets.append(dict(id=sid, level=q["level"], applies=q["applies"], **({"under": q["applies"]} if q["applies"] in methods else {}),
                         branches=[dict(value=v, weight=1.0 / len(q["options"])) for v in q["options"]]))
    if "seg" in systems:
        sets.append(dict(id="fshape", level="single-fault MFD shape", applies="seg", branches=[dict(value=k, weight=1.0 / len(F.SHAPES)) for k in F.SHAPES]))
    wt = {s["id"]: {x["value"]: x["weight"] for x in s["branches"]} for s in sets}
    paths = []
    for key in cases if "mf" in systems else []:
        f = mff[key]
        if f["method"] != "sherifs" and f["psi"] != psi0 and T["psi"]["applies"] != "all":
            continue
        br = dict(system="mf", method=f["method"], scaling=f["scaling"])
        if T["psi"]["applies"] in ("all", f["method"]):
            br["psi"] = f["psi"]
        paths.append(dict(id=f"mf_{r0}_{f['file'][6:-4]}", branches=br, files=[bgu(key), f["file"], f["sections"]], weight=float(np.prod([wt[s][v] for s, v in br.items()]))))
    for f in segf if "seg" in systems else []:
        br = dict(system="seg", psi_seg=f["psi"], fshape=f["fshape"])
        paths.append(dict(id=f"seg_{r0}_{f['file'][7:-4]}", branches=br, files=[bgseg, f["file"]], weight=float(np.prod([wt[s][v] for s, v in br.items()]))))
    assert abs(sum(p["weight"] for p in paths) - 1) < 1e-9, sum(p["weight"] for p in paths)
    return sets, paths


def check(nr):
    """tree.json: every branch set adds up to 1 with no weight-0 branch, every path weight is the product of its
    branches, paths add up to 1, every path holds one branch of each set that applies, every file exists;
    tornado.json: every row's branches add up to 1 and its `against` row exists."""
    tj = json.loads((nr / "tree.json").read_text())
    sets = {s["id"]: s for s in tj["branch_sets"]}
    for s in sets.values():
        w = [x["weight"] for x in s["branches"]]
        assert min(w) > 0 and abs(sum(w) - 1) < 1e-9, s["id"]
    for q in tj["paths"]:
        need = {k for k, s in sets.items() if s["applies"] in ("all", q["branches"]["system"], q["branches"].get("method"))}
        assert set(q["branches"]) == need, q["id"]
        w = np.prod([next(x["weight"] for x in sets[k]["branches"] if x["value"] == q["branches"][k]) for k in need])
        assert abs(w - q["weight"]) < 1e-12 and q["weight"] > 0, q["id"]
        assert all((nr / f).exists() for f in q["files"]), q["id"]
    assert abs(sum(q["weight"] for q in tj["paths"]) - 1) < 1e-9
    assert len({q["id"] for q in tj["paths"]}) == len(tj["paths"])
    tor = json.loads((nr / "tornado.json").read_text())
    ids = {r["id"] for r in tor["rows"]}
    for r in tor["rows"]:
        assert abs(sum(x["weight"] for x in r["branches"]) - 1) < 1e-9 and (r["against"] is None or r["against"] in ids), r["id"]
        assert all((nr / f).exists() for x in r["branches"] for f in x["files"]), r["id"]
    print("tree.json:", len(sets), "branch sets,", len(tj["paths"]), "paths, each set adds up to 1;", "tornado.json:", len(tor["rows"]), "rows")


def main():
    out = C.out_dir()
    assert not (out / "run.yaml").exists(), f"{out} exists: a run is never edited, use a new id"
    tab, nr = out / "tables", out / "nrml"
    tab.mkdir(parents=True, exist_ok=True)
    nr.mkdir(exist_ok=True)
    T = C.tables()
    d = C.crustal(C.catalogue())
    b = {u: C.unit_fit(u)["b"] for u in C.UNITS}
    pat0, r0, p0 = REF["pattern"], REF["rates"], REF["fault_pad"]
    zm, psi0, sc0, j0, cf0, me0 = REF["mf_thickness"], REF["psi"], REF["scaling"], REF["jump"], REF["coulomb"], REF["method"]
    # the options named in model.yaml and in crustal.yaml are the same
    assert M["tree"]["psi"]["options"] == C.FM["psi"] and M["tree"]["scaling"]["options"] == MFC["scaling"]
    assert "seg" not in M["tree"]["system"]["options"] or M["tree"]["psi_seg"]["options"] == C.FM["psi"]
    assert M["tornado"]["jump"] == MFC["jump_rows"] and M["tornado"]["mf_thickness"] == MFC["thickness_rows"]
    assert M["tornado"]["db"] == C.FM["rows"] and [p0] + M["tornado"]["fault_pad"] == C.FM["pads"]
    # the linked systems run at the thickness of their class
    assert MFC["thickness"] == [C.FM["thickness"]["arc"]] == [C.FM["thickness"]["patagonia"]]

    # background patterns, the hypocentre depths and the class fits
    pats = BG.run(out)
    pd.DataFrame([dict(cls=c, **v) for c, v in BG.depths().items()]).to_csv(tab / "hypo_depths.csv", index=False)
    # fault buffers (D-CR-13 as reversed on 13 Dec): the share of every unit's pattern outside them, their outline, the map
    from shapely.geometry import mapping
    shares, ins = BG.outside_share(pats[pat0], C.FM["model"])
    J.OUT.update(shares)
    buf, bt = BG.buffers(C.FM["model"])
    (out / "buffers.geojson").write_text(json.dumps(dict(type="FeatureCollection", features=[dict(
        type="Feature", properties=dict(database=C.FM["model"], buffer_km=C.CFG["join"]["buffer_km"]), geometry=mapping(buf))])))
    bt.round(3).to_csv(tab / "buffer_faults.csv", index=False)
    pd.DataFrame([dict(unit=u, share_outside=v, cells_inside=int(ins.sum()), cells=len(ins)) for u, v in shares.items()]).round(5).to_csv(tab / "buffer_shares.csv", index=False)
    (out / "figs").mkdir(exist_ok=True)
    BG.buffer_figure(out / "figs" / "buffers.png", C.FM["model"], pats[pat0])
    print("buffers: share of the pattern outside,", {u: round(v, 3) for u, v in shares.items()}, flush=True)
    ft = {k: J.fits(k) for k in ("full", "declustered")}
    ftp = {pad: J.fits("full", pad) for pad in C.FT["pad_rows"]}
    pd.DataFrame([dict(unit=u, rates=k, **{q: v for q, v in C.unit_fit(u, sh, k).items() if q not in ("row", "unit")})
                  for k in ft for u in C.UNITS for sh in ("taper", "trunc")]).to_csv(tab / "class_fits.csv", index=False)

    # single-fault sources: the model database at every pad, the row databases at the reference pad
    dbs = [C.FM["model"]] + list(C.FM["rows"])
    S, RR, rows_f, cls_f = {}, {}, [], []
    for db in dbs:
        for pad in (C.FM["pads"] if db == C.FM["model"] else [p0]):
            s, rr = F.load(db, pad=pad)
            S[(db, pad)], RR[(db, pad)] = s, rr
            np.savez_compressed(tab / f"fault_rates_{db}_{fp(pad)}.npz", rates=rr, weights=F.W, fid=s.fid.to_numpy(),
                                branches=np.array([f"psi{p:g}_{k}" for p, _, k in F.BR]))
            rows_f.append(F.table(db, s, rr).assign(fault_pad=pad))
            cls_f += [dict(fault_pad=pad, **o) for o in F.summary(db, s, rr)]
            print(db, "pad", pad, len(s), "sources;", int(s.system.sum()), "system source", flush=True)
    pd.concat(rows_f).round(6).to_csv(tab / "fault_sources.csv", index=False)
    pd.DataFrame(cls_f).round(6).to_csv(tab / "fault_classes.csv", index=False)
    s0 = {db: S[(db, p0)] for db in dbs}
    fcs = {db: J.fault_classes(S[(db, p0)], RR[(db, p0)]) for db in dbs}
    for pad in C.FM["pads"]:
        if pad != p0:
            fcs[f"A_{fp(pad)}"] = J.fault_classes(S[("A", pad)], RR[("A", pad)])
    sA, rA = S[("A", p0)], RR[("A", p0)]

    # multi-fault branches: the tree (method x psi x scaling) and the rows (thickness, jump, filter) on the reference
    S_mf = {k: MF.system(k, "A") for k in MFC["systems"]}
    log = out.parent / f"{C.CFG['run']}_sherifs.log"
    chains, ctab = {}, []
    for k, sk in S_mf.items():
        if MFC["systems"][k]["coulomb"]:
            MF.check_order(sk, k)
        for jk in [MFC["jump"]] + list(MFC["jump_rows"]):
            for cf in (True, False):
                chains[(k, jk, cf)], t = MF.scenarios(sk, k, jk, cf)
                if cf:
                    ctab.append(t.assign(system=k, jump=jk))
        sk.drop(columns=["geometry", "utm", "trace"]).to_csv(tab / f"mf_{k}_faults.csv", index=False)
    pd.concat(ctab).round(4).to_csv(tab / "mf_scenarios.csv", index=False)
    xi = np.flatnonzero(mf_other(S_mf, sA) & J.unit_masks(sA)["lofs"])
    lfit = ft["full"][("lofs", "taper")]
    cases = [(z, p, sc, j0, cf0, me) for z in MFC["thickness"] for p in C.FM["psi"] for sc in MFC["scaling"] for me in M["tree"]["method"]["options"]]
    rows_mf = [(z, psi0, sc0, j0, cf0, me0) for z in MFC["thickness_rows"]]
    rows_mf += [(zm, psi0, sc0, jk, cf0, me0) for jk in M["tornado"].get("jump", [])]
    rows_mf += [(zm, psi0, sc0, j0, cf, me0) for cf in M["tornado"].get("coulomb", [])]
    rows_u3 = [(zm, p, sc0, j0, cf0, "u3_free") for p in M["tornado"].get("u3_free", [])]
    # item 36: the inversion at the slip rates with the catalogue rows to a magnitude; the Fagnano with another target
    rows_um = [(zm, psi0, sc0, j0, cf0, me) for me in MROW]
    rows_fs = [(zm, psi0, sc0, j0, cf0, me) for me in FSH]
    mfr = {}
    for key in cases + rows_mf + rows_u3 + rows_um + rows_fs:
        if key in mfr:
            continue
        print(key[5], key, flush=True)
        z, p, sc, jk, cf, me = key
        mfr[key] = mf_branch(out, S_mf, {k: chains[(k, jk, cf)] for k in S_mf}, sA, rA, xi, lfit, b, log, z, p, sc, jk, cf, me)
    mf_mean = {u: sum(mfr[k]["cls"][u] for k in cases) / len(cases) for u in C.UNITS}
    fcs["A_mf"] = {u: (mf_mean[u], np.array([mfr[k]["cls"][u] for k in cases])) for u in C.UNITS}
    tests = pd.DataFrame([mf_test(d, r, r["cls"], lfit, b["lofs"]) for r in mfr.values()])
    tests.round(5).to_csv(tab / "mf_branches.csv", index=False)
    np.savez_compressed(tab / "mf_rates.npz", **{q["name"]: np.r_[q["fault_rates"], q["scenario_rates"]] for r in mfr.values() for _, q in mf_parts(r, S_mf)},
                        **{f"{q['name']}_x": q["extra_rates"] for r in mfr.values() for _, q in mf_parts(r, S_mf) if "extra_rates" in q},
                        fc=C.FC, **{f"{k}_fid": S_mf[k].fid.to_numpy() for k in S_mf}, lofs_xfid=sA.fid.to_numpy()[xi])
    cpl_t, cpl_f = coupling(d, sA, rA, mfr, cases + rows_u3 + rows_um, lfit, b["lofs"], tab)
    with pd.option_context("display.width", 250):
        print(cpl_t.round(4).to_string(index=False))
        print(cpl_f[cpl_f.target.isin(["fit", "observed_crustal_table", "observed_margin_table"])].round(3).to_string(index=False))
        cols = ["name", "method", "jump", "coulomb", "scenarios", "lofs_N6", "lofs_N6_cv", "lofs_N7", "faults_over_fit6", "top", "n_test", "p_test", "fit_p_test", "slip_left", "exp6", "obs6", "p6"]
        print(tests[cols + [c for c in tests.columns if c.split("_")[0] in S_mf and c.split("_")[0] != "lofs" and c.endswith(("_N6", "_N6_cv", "_N75", "_top", "_slip_left"))]].round(4).to_string(index=False))

    # the join and its checks
    obs = {u: J.observed(d, u, b[u], T["fit"])[0] for u in C.UNITS}
    jt, jp, mf = J.tables(ft["full"], fcs, obs)
    jt.round(6).to_csv(tab / "join.csv", index=False)
    jp.round(6).to_csv(tab / "jump.csv", index=False)
    mf.to_csv(tab / "background_mfd.csv", index=False, float_format="%.6e")
    ne = J.near_events(d, s0)
    ne[ne.near].round(3).to_csv(tab / "events_near_faults.csv", index=False)
    le, mm = J.large_events(d, s0)
    le.round(3).to_csv(tab / "large_events.csv", index=False)
    mm.to_csv(tab / "mmax_rules.csv", index=False)
    pts = {db: J.fault_points(s0[db], F.n_ge(np.tensordot(F.W, RR[(db, p0)], axes=(0, 1)), 6.0)) for db in dbs}
    J.cities({db: fcs[db] for db in dbs}, ft["full"], pats[pat0], pts).round(5).to_csv(tab / "cities.csv", index=False)
    ct, cb = [], []
    for c in C.UNITS:
        for key in fcs:
            if key == "A_mf":
                continue
            t1, t2 = J.count_test(d, c, ft["full"][(c, "taper")], fcs[key][c][1], b[c], T["fit"])
            ct.append(t1.assign(db=key))
            cb.append(t2.assign(db=key))
    pd.concat(ct).round(5).to_csv(tab / "count_test.csv", index=False)
    pd.concat(cb).round(6).to_csv(tab / "count_branches.csv", index=False)
    hc = [dict(db=key, cls=c, **J.hist_checks(d, c, fcs[key][c][0], ft["full"][(c, "taper")], b[c],
                                               bg=J.model_bg(ft["full"][(c, "taper")], fcs[key][c][0], c)))
          for key in fcs for c in C.UNITS]
    pd.DataFrame(hc).round(5).to_csv(tab / "hist_checks.csv", index=False)
    with pd.option_context("display.width", 250):
        x = jt[(jt["shape"] == "taper") & (jt.M == 6.0)]
        print(x[["db", "cls", "fit", "observed", "faults", "faults_lo", "faults_hi", "background", "ratio", "bulge_bins"]].round(4).to_string(index=False))
        print("note: the join table joins every unit as a check; in the files the seismicity model is cut at", J.CUT, "in", sorted(J.CUTR))
        print(pd.DataFrame(hc)[["db", "cls", "exp6", "obs6", "p6", "exp7_hist", "obs7_hist", "p7_hist", "exp7.5_hist", "obs7.5_hist", "p7.5_hist"]].round(3).to_string(index=False))

    # the class MFDs: observed, fit, faults and background per rates option, for the multi-fault mean of the tree and
    # for single faults at the reference pad (the row `segmented`)
    rows = []
    for c in C.UNITS:
        x = dict(cls=c, m=C.CENTRES, observed=obs[c])
        for k in ft:
            x[f"fit_{k}"] = ft[k][(c, "taper")]
            x[f"background_seg_{k}"] = J.model_bg(ft[k][(c, "taper")], fcs["A"][c][0], c)
            x[f"total_seg_{k}"] = x[f"background_seg_{k}"] + fcs["A"][c][0]
            x[f"background_mf_{k}"] = J.model_bg(ft[k][(c, "taper")], mf_mean[c], c)
            x[f"total_mf_{k}"] = x[f"background_mf_{k}"] + mf_mean[c]
        x["faults_seg"] = fcs["A"][c][0]
        x["faults_mf"] = mf_mean[c]
        rows.append(pd.DataFrame(x))
    pd.concat(rows).to_csv(tab / "class_mfd.csv", index=False, float_format="%.6e")

    # OpenQuake files: the fault files of every branch and row, the backgrounds joined with their branch set
    rows_r, files, seg = [], [], {}
    for (db, pad), s in S.items():
        seg[(db, pad)] = seg_files(nr, db, s, RR[(db, pad)], rows_r, pad, None if db == C.FM["model"] else [psi0])
        files += seg[(db, pad)]
    mff = {key: mf_file(nr, r, S_mf, sA, rA, rows_r) for key, r in mfr.items()}
    files += list(mff.values())
    keys = C.plane_key(C.cells().cls, C.cells().lat)
    bgs = {}

    def add(key, title, lists, pat, three=False, **kw):
        fn = f"cr_bg_{key}.xml"
        bgs[key] = fn
        files.append({**bgfile(nr, fn, title, lists, pats[pat], keys, rows_r, three, kw.get("db") or "A"), "pattern": pat, "hypo": "three" if three else "one", **kw})

    seg_m = {(db, pad): {u: v[0] for u, v in J.fault_classes(S[(db, pad)], RR[(db, pad)]).items()} for db, pad in S}
    fills = sorted({mfr[q]["mmin_fill"] for q in mfr if q[5] in INV})
    for k in ft:
        for pad in C.FM["pads"]:
            add(f"{k}_{pat0}_taper_segA_{fp(pad)}", f"crustal background, {k} rates, segmented A, fault pad {pad}",
                joined(ft[k], seg_m[("A", pad)]), pat0, rates=k, shape="taper", system="seg", db="A", fault_pad=pad)
        add(f"{k}_{pat0}_taper_mfA", f"crustal background, {k} rates, multi-fault A", joined(ft[k], mf_mean), pat0, rates=k, shape="taper", system="mf", db="A")
        for fill in fills:
            add(f"{k}_{pat0}_taper_mfA_u3_{fk(fill)}", f"crustal background, {k} rates, multi-fault A, inversion branches, LOFS region to Mw {fill:.1f}",
                joined(ft[k], mf_mean, cuts={"lofs": fill}), pat0, rates=k, shape="taper", system="mf", db="A", method="u3", fill=fill)
    for m in M["tornado"]["pattern"]:
        add(f"{r0}_{m}_taper_mfA", f"crustal background, {m} pattern, mf A", joined(ft[r0], mf_mean), m, rates=r0, shape="taper", system="mf", db="A")
    add(f"{r0}_{pat0}_taper_mfA_depth3", "crustal background, three hypocentre depths per class, mf A", joined(ft[r0], mf_mean), pat0, three=True,
        rates=r0, shape="taper", system="mf", db="A")
    for sh in M["tornado"]["shape"]:
        add(f"{r0}_{pat0}_{sh}_mfA", f"crustal background, {sh} fit, mf A", joined(ft[r0], mf_mean, sh), pat0, rates=r0, shape=sh, system="mf", db="A")
    for pad in M["tornado"]["pad"]:
        add(f"{r0}_{pat0}_taper_pad{int(round(pad * 10)):02d}_mfA", f"crustal background, class Mmax pad {pad}, mf A",
            joined(ftp[pad], mf_mean), pat0, rates=r0, shape="taper", pad=pad, system="mf", db="A")
    for db in C.FM["rows"]:
        add(f"{r0}_{pat0}_taper_seg{db}_{fp(p0)}", f"crustal background, segmented {db}", joined(ft[r0], seg_m[(db, p0)]),
            pat0, rates=r0, shape="taper", system="seg", db=db, fault_pad=p0)
    for key in rows_mf:
        nm = mfr[key]["name"]
        add(f"{r0}_{pat0}_taper_{nm}", f"crustal background, multi-fault row {nm}", joined(ft[r0], mfr[key]["cls"]), pat0, rates=r0, shape="taper", system="mf", db="A", row=nm)
    if M["tornado"].get("no_faults"):
        add(f"{r0}_{pat0}_taper_nofaults", "crustal background, no faults", {r: ft[r0][(r, "taper")] for r in C.REGIONS}, pat0, rates=r0, shape="taper", system="none")
    # the catalogue rows, built before this run by `--cat` (their files, rates and record)
    cat_rows = {}
    for cat in M["tornado"].get("cat", []):
        fj = nr / f"cat_{cat}.json"
        assert fj.exists(), f"catalogue row {cat}: run `python -m psha9.crustal.build --cat {cat}` first"
        cat_rows[cat] = json.loads(fj.read_text())
        rows_r += pd.read_csv(out / f"cat_{cat}" / "tables" / "rates.csv").to_dict("records")
        files += [dict(file=cat_rows[cat]["file"], sections=cat_rows[cat]["sections"], kind="faults", system="mf", db="A", cat=cat), dict(file=cat_rows[cat]["bg"], kind="background", cat=cat)]

    # tree: the multi-fault and the single-fault systems (D-LT-06, D-LT-08; item 34)
    bgu = lambda key: bgs[f"{r0}_{pat0}_taper_mfA_u3_{fk(mfr[key]['mmin_fill'])}"] if key[5] in INV else bgs[f"{r0}_{pat0}_taper_mfA"]
    sets, paths = tree(cases, mff, seg[("A", p0)], bgu, bgs[f"{r0}_{pat0}_taper_segA_{fp(p0)}"], r0, psi0)
    tj = dict(family="crustal", run=C.CFG["run"], trt=TRT, investigation_time=OQ["itime"], min_mag=MMIN_SRC, branch_sets=sets,
              fixed=dict(fault_database="A", background_rates=r0, thickness_km=C.FM["thickness"], slab_cap=C.FM["slab"]["classes"], class_mmax_pad=C.FT["pad"], arc_mmax=C.FT["mmax_fixed"],
                         background_mfd="tapered", pattern=pat0, source_mmin=MMIN_SRC, fault_mmin=F.MMIN, regions=dict(C.REGIONS), lofs_lat=C.RG["lofs_lat"],
                         multifault=dict(thickness_km=MFC["thickness"], jump_km=MFC["jump"], coulomb_filter=cf0, systems=list(MFC["systems"]), fagnano_method="sherifs"),
                         single_fault=dict(fault_pad=p0, shapes=list(F.SHAPES))),
              note="A path is one sourceModel: its files, its branch of every set that applies, its weight (the product).", paths=paths)
    (nr / "tree.json").write_text(json.dumps(tj, indent=1, ensure_ascii=False, default=float))

    # tornado rows: the reference and one choice changed (D-LT-06)
    segrow = lambda bg, fl: [dict(id=f"r{j}", files=[bg, f["file"]], weight=1.0 / len(fl)) for j, f in enumerate(fl)]
    mfrow = lambda bg, key: [dict(id="r", files=[bg, mff[key]["file"], mff[key]["sections"]], weight=1.0)]
    bgseg = lambda db="A", pad=p0: bgs[f"{r0}_{pat0}_taper_seg{db}_{fp(pad)}"]
    kref, bg0 = (zm, psi0, sc0, j0, cf0, me0), bgs[f"{r0}_{pat0}_taper_mfA"]
    lab = f"multi-fault A ({me0}), psi {psi0}, {sc0}, {zm:g} km, jump {j0:g} km with the Coulomb filter, {NM[pat0]} pattern, tapered fit, full rates"
    rows_t = [dict(id="reference", level="reference", value=lab, against=None, branches=mfrow(bg0, kref))]
    add_row = lambda i, lv, v, br, against="reference": rows_t.append(dict(id=i, level=lv, value=v, against=against, branches=br))
    add_row("rates_declustered", "background rates", "declustered fits", mfrow(bgs[f"declustered_{pat0}_taper_mfA"], kref))
    for m in M["tornado"]["pattern"]:
        add_row(f"pattern_{m}", "spatial pattern", NM[m], mfrow(bgs[f"{r0}_{m}_taper_mfA"], kref))
    add_row("depth3", "hypocentre depth", "three depths per class", mfrow(bgs[f"{r0}_{pat0}_taper_mfA_depth3"], kref))
    for sh in M["tornado"]["shape"]:
        add_row("fit_cut", "background MFD", "cut at Mmax", mfrow(bgs[f"{r0}_{pat0}_{sh}_mfA"], kref))
    for pad in M["tornado"]["pad"]:
        add_row(f"mmax_pad{int(round(pad * 10)):02d}", "class Mmax pad", pad, mfrow(bgs[f"{r0}_{pat0}_taper_pad{int(round(pad * 10)):02d}_mfA"], kref))
    add_row("segmented", "fault linkage", f"segmented, psi {psi0}", segrow(bgseg(), [f for f in seg[("A", p0)] if f["psi"] == psi0]))
    # single faults at a coupling (D-CR-19): the psi fitted to the regional fit, the c of the SHERIFS reference branch,
    # the c of the inversion; two rows closer than same_coupling are one row
    cfs = cpl_f[(cpl_f.target == "fit") & (cpl_f.method == "single")].iloc[0]
    cps = [("fitted", float(cfs.psi), f"psi fitted to the regional fit N(>= 6), c {cfs.psi:.2f}")]
    for me in ("sherifs", "u3"):
        cv = cpl_t[(cpl_t.method == me) & (cpl_t.psi == psi0) & (cpl_t.scaling == sc0)].c.iloc[0]
        if all(abs(cv - x[1]) >= C.CFG["checks"]["same_coupling"] for x in cps):
            cps.append((f"as_{me}", float(cv), f"the c of the {me} reference branch, {cv:.2f}"))
        else:
            print(f"single-fault row as_{me} (c {cv:.3f}) is the fitted row (psi {cfs.psi:.3f}); one row kept", flush=True)
    for name, cv, lab in cps:
        fl = seg_files(nr, "A", S[("A", p0)], RR[("A", p0)], rows_r, p0, [psi0], scale=cv)
        files += fl
        add_row(f"single_{name}", "single faults at a coupling", lab, segrow(bgseg(), fl))
    for p in M["tornado"]["psi"]:
        add_row(f"psi{tag(p)}", "aseismic coefficient psi", p, mfrow(bg0, (zm, p, sc0, j0, cf0, me0)))
    for sc in MFC["scaling"]:
        if sc != sc0:
            add_row(f"scaling_{sc}", "scaling law of the linked ruptures", sc, mfrow(bg0, (zm, psi0, sc, j0, cf0, me0)))
    for me in M["tree"]["method"]["options"]:
        if me != me0:
            km = (zm, psi0, sc0, j0, cf0, me)
            add_row(f"method_{me}", "moment partition of the linked ruptures", me, mfrow(bgu(km), km))
    for key in rows_mf:
        z, p, sc, jk, cf, me = key
        lv, v = ("multi-fault thickness (km)", z) if z != zm else ("max. jump distance (km)", jk) if jk != j0 else ("Coulomb filter", cf)
        add_row(mfr[key]["name"], lv, v, mfrow(bgs[f"{r0}_{pat0}_taper_{mfr[key]['name']}"], key))
    for key in rows_u3:
        add_row(f"u3_free_psi{tag(key[1])}", "inversion without the implied coupling, psi", key[1], mfrow(bgu(key), key), "method_u3")
    for key in rows_um:
        add_row(f"u3_free_{fk(MROW[key[5]])}", "inversion at the slip rates, catalogue rows up to Mw", MROW[key[5]], mfrow(bgu(key), key), "method_u3")
    for key in rows_fs:
        add_row(f"fagnano_{FSH[key[5]].lower()}", "target shape of the Magallanes–Fagnano (SHERIFS)", {"YC": "Youngs–Coppersmith"}.get(FSH[key[5]], FSH[key[5]]), mfrow(bg0, key))
    for pad in M["tornado"]["fault_pad"]:
        add_row(f"fault_pad{int(round(pad * 10)):02d}", "single-fault Mmax pad", pad, segrow(bgseg(pad=pad), [f for f in seg[("A", pad)] if f["psi"] == psi0]), "segmented")
    for db in M["tornado"]["db"]:
        add_row(f"db_{db}", "fault database, single-fault", db, segrow(bgseg(db), [f for f in seg[(db, p0)] if f["psi"] == psi0]), "segmented")
    for cat, rec in cat_rows.items():
        add_row(f"cat_{cat}", "catalogue", C.CFG["catalogues"][cat].get("label", cat), [dict(id="r", files=[rec["bg"], rec["file"], rec["sections"]], weight=1.0)])
    if M["tornado"].get("no_faults"):
        add_row("no_faults", "with faults", "no faults", [dict(id="r", files=[bgs[f"{r0}_{pat0}_taper_nofaults"]], weight=1.0)])
    (nr / "tornado.json").write_text(json.dumps(dict(family="crustal", run=C.CFG["run"], reference="reference", rows=rows_t), indent=1, ensure_ascii=False, default=float))
    X.logic_tree(nr / "lt_crustal_tree.xml", [("sourceModel", [(q["id"], q["files"], q["weight"]) for q in paths])])
    X.logic_tree(nr / "lt_crustal_reference.xml", [("sourceModel", [(x["id"], x["files"], x["weight"]) for x in rows_t[0]["branches"]])])
    pd.DataFrame(rows_r).to_csv(tab / "rates.csv", index=False, float_format="%.6e")
    (nr / "branches.json").write_text(json.dumps(dict(run=C.CFG["run"], trt=TRT, min_mag=MMIN_SRC, investigation_time=OQ["itime"],
                                                      max_distance_km=OQ["max_distance_km"], point=PT, hypo=BG.depths(), fault=dict(usd=0.0, msr=C.FM["msr"], aspect=C.FM["aspect"]),
                                                      reference=REF, files=files,
                                                      note="Families add in rate space. A multi-fault file lists its sections file; jobs need investigation_time = 1.0."),
                                                 indent=1, ensure_ascii=False, default=float))
    check(nr)

    # run.yaml
    found = {}
    x = jt[(jt["shape"] == "taper") & (jt.M == 6.0) & (jt.db == "A")]
    found["N6_fit"] = {r.cls: round(float(r.fit), 4) for r in x.itertuples()}
    found["N6_faults_seg_A"] = {r.cls: round(float(r.faults), 4) for r in x.itertuples()}
    found["N6_total_over_fit_seg_A"] = {r.cls: round(float(r.ratio), 3) for r in x.itertuples()}
    y = jt[(jt["shape"] == "taper") & (jt.M == 6.0) & (jt.db == "A_mf")]
    found["N6_faults_mf_A"] = {r.cls: round(float(r.faults), 4) for r in y.itertuples()}
    found["N6_faults_over_fit_mf_A"] = {r.cls: round(float(r.faults / r.fit), 3) for r in y.itertuples()}
    found["mf_branches"] = int(len(mfr))
    found["inversion_top"] = sorted({float(r["mtop"]) for r in mfr.values() if "mtop" in r})
    found["buffer_share_outside"] = {u: round(float(v), 4) for u, v in J.OUT.items()}
    found["mf_systems"] = {k: int(len(S_mf[k])) for k in S_mf}
    found["lofs_fit"] = {k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in C.unit_fit("lofs").items() if k in ("b", "rate", "nev", "n", "mmax_bin")}
    found["fault_sources"] = {db: int(len(s0[db])) for db in dbs}
    found["fagnano_mmax"] = float(s0["A"][s0["A"].system].mmax.iloc[0])
    found["kernel_n"] = pd.read_csv(tab / "kernel_n.csv").query("option == @pat0").set_index("unit").n.to_dict()
    found["files"], found["paths"], found["tornado_rows"] = len(files), len(paths), len(rows_t)
    (out / "run.yaml").write_text(yaml.safe_dump(dict(date=str(datetime.date.today()), reads={k: str(v.relative_to(C.ROOT)) for k, v in C.RUNS.items()},
                                                     found=found, settings=C.CFG, model=M), sort_keys=False, allow_unicode=True))
    print(len(paths), "tree paths;", len(rows_t), "tornado rows;", len(files), "files;", out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--cat":
        cat_row(sys.argv[2])
    else:
        main()
