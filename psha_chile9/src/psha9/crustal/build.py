"""One CR run: the background patterns, the single-fault sources, the multi-fault sources (when enabled), the join,
the OpenQuake files of every branch and tornado row, the manifests tree.json / tornado.json / branches.json
(D-LT-06), the tables and run.yaml. Ported from psha_chile8 model/crustal/build.py.

Usage: python -m psha9.crustal.build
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
from . import nrml as X

OQ, PT = C.CFG["oq"], C.CFG["background"]["point"]
TRT = OQ["trt"]
M = C.MODEL
REF = M["reference"]
MFC = C.CFG["multifault"]
MFE = bool(MFC["enabled"])
REF_SYS = REF["system"] if MFE else "seg"
MMIN_SRC = float(C.CENTRES[0])


def tag(p):
    return f"{int(round(p * 100)):03d}"


def tt(z):
    return f"t{int(z):02d}"


def fk(m):
    return f"m{int(round(m * 10)):02d}"


def fp(pad):
    return f"fpad{int(round(pad * 10)):02d}"


def cell_regions(pat):
    """Per class the region of every cell for that class (the pattern of a class spreads over every cell)."""
    return {c: C.region_of(np.full(len(pat), c, object), pat.lon.to_numpy(), pat.lat.to_numpy()) for c in C.CLASSES}


def bgfile(nr, fn, title, lists, pat, keys, rows):
    """Point sources of one background: lists the rates on CENTRES per region after the join, pat the pattern of one
    declustering option (normalised within each region, so a region's cells carry its own rate), keys the plane set
    of every cell."""
    cell = np.zeros((len(pat), C.CENTRES.size))
    creg = cell_regions(pat)
    for r, c in C.REGIONS.items():
        idx = creg[c] == r
        p = pat[c].to_numpy()[idx]
        if p.sum() > 0:
            cell[idx] += (p / p.sum())[:, None] * lists[r][None, :]
    nd = {k: BG.npd_rows(k) for k in set(keys)}
    srcs = []
    for j in range(len(pat)):
        q = cell[j]
        if q.sum() <= 0:
            continue
        q = q[:np.nonzero(q > 0)[0].max() + 1]
        i = f"bg{j:05d}"
        srcs.append(X.point(i, pat.lon[j], pat.lat[j], PT["usd"], PT["lsd"], PT["hypo"], TRT, X.mfd(MMIN_SRC, q), PT["msr"], PT["aspect"], nd[keys[j]]))
        rows.append(dict(file=fn, source=i, N=q.sum(), m_top=round(MMIN_SRC + C.DM * (len(q) - 1), 2)))
    X.model(nr / fn, title, srcs)
    print(fn, len(srcs), "sources, N", round(float(cell.sum()), 4), flush=True)
    return dict(file=fn, kind="background", n_sources=len(srcs), N5=float(cell.sum()), N6=float(cell[:, C.CENTRES >= 5.95].sum()))


def joined(fit, fm, shape="taper", cuts=None):
    """The background per region of the files: cut at the fault threshold where faults are mapped (or at cuts[region],
    the first bin the branch's faults fill), joined elsewhere."""
    return {r: J.model_bg(fit[(r, shape)], fm[r], r, (cuts or {}).get(r)) for r in C.REGIONS}


def nofaults(fit, shape="taper"):
    return {r: fit[(r, shape)] for r in C.REGIONS}


def sf(q, z, r, fn, rows):
    """One simple-fault source of a source row q with rates r on the fault grid."""
    r = r[:np.nonzero(r > 0)[0].max() + 1]
    sid = "MF_system" if q.system else X.sid(q.fid)
    rows.append(dict(file=fn, source=f"f_{sid}", N=r.sum(), m_top=round(F.MMIN + C.DM * (len(r) - 1), 2)))
    return X.simple_fault(f"f_{sid}", q["name"], q.trace, 0.0, z, q.dip, q.rake, TRT, X.mfd(F.MMIN, r), C.FM["msr"], C.FM["aspect"])


def seg_files(nr, db, s, rr, rows, pad, psis=None):
    files = []
    for j, (p, z, k) in enumerate(F.BR):
        if psis is not None and p not in psis:
            continue
        fn = f"cr_seg_{db}_psi{tag(p)}_{tt(z)}_{k}_{fp(pad)}.xml"
        srcs = [sf(q, z, rr[i, j], fn, rows) for i, q in s.iterrows()]
        X.model(nr / fn, f"crustal faults {db}, segmented, psi {p}, thickness {z:g} km, {k}, fault pad {pad}", srcs)
        files.append(dict(file=fn, kind="faults", system="seg", db=db, psi=p, thickness=z, fshape=k, fault_pad=pad))
    return files


def segcls(s, rr):
    """Per unit the branch-mean fault MFD of a segmented system on CENTRES."""
    return {u: v[0] for u, v in J.fault_classes(s, rr).items()}


def mf_parts(r, S):
    """The (sections, SHERIFS result) of every linked system of one multi-fault branch."""
    return [(S[r["key"]], r)] + [(S[k], q) for k, q in r["other"].items()]


def mf_other(S, s):
    """The single-fault sources that are not sections of a linked system (the joined Fagnano source is)."""
    linked = {f for sl in S.values() for f in sl.fid}
    return np.array([not set(m) <= linked for m in s.members])


def mf_cls(r, S, s, rr, psi):
    """Per unit the fault MFD of one multi-fault branch on CENTRES: the SHERIFS rates of the linked systems' faults and
    scenarios (unit of the longest member), the other faults at their single-fault mean of the shapes at psi."""
    other, xi = mf_other(S, s), r.get("extra_idx")
    if xi is not None:
        other[xi] = False
    j = [i for i, (p, z, k) in enumerate(F.BR) if p == psi]
    um = J.unit_masks(s)
    out = {u: J.on_centres(rr[other & um[u]][:, j].mean(axis=1).sum(axis=0)) for u in C.UNITS}
    if xi is not None:
        reg = C.region_of(s.cls.to_numpy()[xi], s.lon.to_numpy()[xi], s.lat.to_numpy()[xi])
        for c, u2, x in zip(s.cls.to_numpy()[xi], reg, r["extra_rates"]):
            for u in (c, u2):
                out[u] = out[u] + J.on_centres(x)
    for sl, q in mf_parts(r, S):
        reg = C.region_of(sl.cls, sl.lon, sl.lat)
        for i in range(len(sl)):
            for u in (sl.cls[i], reg[i]):
                out[u] = out[u] + J.on_centres(q["fault_rates"][i])
        for mem, x in zip(q["members"], q["scenario_rates"]):
            k = max(mem, key=lambda i: sl.L[i])
            for u in (sl.cls[k], reg[k]):
                out[u] = out[u] + J.on_centres(x)
    return out


def mf_file(nr, r, S, s, rr, rows, db="A", suffix=""):
    """One multi-fault branch file: the other faults with their single-fault rates (mean of the shapes at the branch
    psi, model thickness) or, when they ran inside SHERIFS, with their SHERIFS rates at the system thickness, the
    sections of each linked system with their SHERIFS MFD, the linked ruptures of each system as one multi-fault
    source; the sections file of the thickness."""
    z, psi = r["z"], r["psi"]
    fn = f"cr_mf_{db}_{r['method']}_j{r['jump']:g}{'c' if r['coulomb'] else 'n'}_psi{tag(psi)}_{tt(z)}_{r['scl']}{'_decl' if r.get('rates', 'full') == 'declustered' else ''}{suffix}.xml"
    sec = f"cr_sections_{db}_{tt(z)}{'_u3' if r['method'] == 'u3' else ''}.xml"
    z0 = C.FM["thickness"][0]
    j = [i for i, (p, zz, k) in enumerate(F.BR) if p == psi and zz == z0]
    other, xi = mf_other(S, s), r.get("extra_idx")
    if xi is not None:
        other[xi] = False
    srcs = [sf(s.loc[i], z0, rr[i, j].mean(axis=0), fn, rows) for i in np.flatnonzero(other)]
    if xi is not None:
        srcs += [sf(s.loc[i], z, x, fn, rows) for i, x in zip(xi, r["extra_rates"]) if x.sum() > 0]
    secs, nrup, nsc = [], 0, 0
    for sl, q in mf_parts(r, S):
        key = q["key"]
        pl = {k: X.planes(np.asarray(sl.trace[k]), z, float(sl.dip[k])) for k in range(len(sl))}
        pre = "u3_" if r["method"] == "u3" else ""
        ids = {k: [f"s_{db}_{tt(z)}_{pre}{X.sid(sl.fid[k])}_{n}" for n in range(len(pl[k]))] for k in pl}
        if q.get("paths") is None:
            secs += [(i, [pp]) for k in pl for i, pp in zip(ids[k], pl[k])]
        for k in range(len(sl)):
            if q["fault_rates"][k].sum() > 0:
                srcs.append(sf(sl.loc[k], z, q["fault_rates"][k], fn, rows))
        rups = []
        if q.get("paths") is not None:
            # the inversion: each path on its own subsections (decision 19), one section per 5 km piece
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
            # the name with an ASCII hyphen: OpenQuake 3.26.2's getsizeof recurses without end on a character beyond latin-1
            srcs.append(X.multi_fault(f"mf_{db}_{key}", f"{MFC['systems'][key]['name'].replace('–', '-')} multi-fault ruptures, {db}", TRT, rups))
            rows.append(dict(file=fn, source=f"mf_{db}_{key}", N=sum(u[3] for u in rups), m_top=round(max(u[0] for u in rups), 2)))
        nrup, nsc = nrup + len(rups), nsc + len(q["members"])
    X.model(nr / fn, f"crustal faults {db}, multi-fault ({'SHERIFS' if r['method'] == 'sherifs' else 'UCERF3-form inversion'}; Fagnano by SHERIFS), jump {r['jump']:g} km{' with the Coulomb filter' if r['coulomb'] else ''}, "
            f"psi {psi}, thickness {z:g} km, {r['scl']}", srcs, itime=OQ["itime"])
    if not (nr / sec).exists():
        X.sections(nr / sec, f"linked-system sections {db}, 0-{z:g} km", secs)
    print(fn, len(srcs), "sources", nrup, "ruptures", flush=True)
    return dict(file=fn, sections=sec, kind="faults", system="mf", method=r["method"], db=db, jump=r["jump"], coulomb=r["coulomb"], psi=psi, thickness=z, scaling=r["scl"],
                scenarios=nsc, n_ruptures=nrup)


def coupling(d, sA, rA, mfr, keys, fit, b, tab):
    """
    Effective coupling per method in the Liquiñe–Ofqui region (CR_02 Part A; HAZ_01 Q2e). Three quantities kept apart:
    psi, the input share of the slip rate declared seismic; the unspent share, the budget a method could not turn into
    earthquakes (SHERIFS's NMS); c = psi x (1 - unspent), the share of the database slip rate that becomes earthquakes.

    Writes coupling.csv (per method, psi and law: unspent, c, the moment released, N(>= 6) against the fit and against
    the count observed since the crustal table, P(>= test magnitude since the test year)), coupling_fit.csv (per method
    and law the psi at which N(>= 6) meets the fit, the count observed on the crustal table and on the margin table
    with its historical steps, with the 16-84 % Poisson interval of the count, and the c that goes with it) and
    lofs_events_m6.csv (the Mw >= 6 events of the region inside the margin table). Returns the fit table.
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
        jb = [i for i, (pp, z, kk) in enumerate(F.BR) if pp == p and z == C.FM["thickness"][0]]
        r = np.array([J.on_centres(rA[inreg][:, j].sum(axis=0)) for j in jb])
        m = r.mean(axis=0)
        rows.append(dict(method="single", psi=p, scaling=f"{len(jb)} shapes", unspent=0.0, c=p, moment=J.mom(m), N6=J.nge(m, 6.0),
                         N6_lo=min(J.nge(x, 6.0) for x in r), N6_hi=max(J.nge(x, 6.0) for x in r), N_test=J.nge(m, T["m"]), P_test=pt(m)))
    for key in keys:
        r = mfr[key]
        tot = r["cls"]["lofs"]
        bud, left = np.r_[r["budget"], r.get("extra_budget", [])], np.r_[r["slip_left"], r.get("extra_left", [])]
        uns = float(np.average(left, weights=bud))
        rows.append(dict(method=r["method"], psi=r["psi"], scaling=r["scl"], unspent=uns, c=r["psi"] * (1 - uns), moment=J.mom(tot), N6=J.nge(tot, 6.0),
                         N6_lo=np.nan, N6_hi=np.nan, N_test=J.nge(tot, T["m"]), P_test=pt(tot)))
    ct = pd.DataFrame(rows)
    ct["N6_over_fit"], ct["N6_over_obs"] = ct.N6 / fit6, ct.N6 / obs["crustal_table"]["rate"]
    ct["fit_N6"], ct["obs_N6"], ct["obs_count"] = fit6, obs["crustal_table"]["rate"], obs["crustal_table"]["count"]
    ct.to_csv(tab / "coupling.csv", index=False, float_format="%.5g")
    # the psi at which N(>= 6) meets a target: N(>= 6) is linear in psi for single faults (the budget) and nearly so
    # for SHERIFS and the inversion (a line through the three psi); the interval from the Poisson 16-84 % bounds of the count
    nc = obs["crustal_table"]["count"]
    lo, hi = stats.chi2.ppf(0.16, 2 * nc) / 2 / nc, stats.chi2.ppf(0.84, 2 * nc + 2) / 2 / nc
    targets = {"fit": fit6, "observed_crustal_table": obs["crustal_table"]["rate"], "observed_margin_table": obs["margin_table"]["rate"]}
    fits = []
    for (me, sc), g in ct.groupby(["method", "scaling"], sort=False):
        g = g.sort_values("psi")
        a, b0 = np.polyfit(g.psi, g.N6, 1)
        for tg, v in targets.items():
            for lab, f in (("", 1.0), ("_lo", lo), ("_hi", hi)):
                pf = (v * f - b0) / a if abs(a) > 1e-12 else np.nan
                uns = float(np.interp(pf, g.psi, g.unspent)) if np.isfinite(pf) else np.nan
                fits.append(dict(method=me, scaling=sc, target=tg + lab, N6_target=v * f, psi=pf, unspent=uns, c=pf * (1 - uns)))
    cf = pd.DataFrame(fits)
    cf.to_csv(tab / "coupling_fit.csv", index=False, float_format="%.4g")
    pd.DataFrame([dict(table=k, **v) for k, v in obs.items()]).to_csv(tab / "lofs_counts.csv", index=False)
    # the Mw >= 6 events of the region inside the margin table (the completeness counter-argument)
    yr, _ = __import__("psha9.stats.gr", fromlist=["gr"]).table_years(C.tables()["full"], te)
    kb = __import__("psha9.stats.gr", fromlist=["gr"]).kbin(d.mw)
    w = C.weight(d, "lofs")
    ok = (w > 0) & (d.mw.to_numpy() >= 5.95) & (kb >= 0) & (kb < yr.size)
    ok[ok] = d.t.to_numpy()[ok] >= yr[kb[ok]]
    cols = [c for c in ("time", "t", "lon", "lat", "depth", "depth_sigma", "depth_kind", "depth_src", "mw", "mw_sigma", "mw_src", "a6_class_hint") if c in d]
    ev = d.loc[ok, cols].copy()
    ev["weight_lofs"] = w[ok]
    ev["complete_since"] = yr[kb[ok]]
    ev.to_csv(tab / "lofs_events_m6.csv", index=False, float_format="%.4f")
    return ct, cf, obs


def seg_at_coupling(nr, s, rr, rows, c, pad=0.0):
    """Single-fault files at an effective coupling c (CR_02 Part B): the six shapes at the model thickness, the rates of
    the reference psi scaled by c / psi (a single-fault MFD is linear in its moment, hence in psi); fault pad as given."""
    p, z = REF["psi"], C.FM["thickness"][0]
    files = []
    for j, (pp, zz, k) in enumerate(F.BR):
        if pp != p or zz != z:
            continue
        fn = f"cr_seg_A_c{tag(c)}_{tt(z)}_{k}_{fp(pad)}.xml"
        srcs = [sf(q, z, rr[i, j] * (c / p), fn, rows) for i, q in s.iterrows()]
        X.model(nr / fn, f"crustal faults A, segmented, effective coupling {c:.3f}, thickness {z:g} km, {k}, fault pad {pad}", srcs)
        files.append(dict(file=fn, kind="faults", system="seg", db="A", psi=c, coupling=c, thickness=z, fshape=k, fault_pad=pad))
    return files


def cat_row(cat):
    """
    A catalogue tornado row (D-LT-09): the reference path rebuilt on another base, the stats and catalogue runs of
    `catalogues[cat]` in crustal.yaml (the NonLinLoc twin, the interface band). On that base: the patterns, the class
    fits, the single faults' b and the SHERIFS reference branch (the 22 inside; Fagnano likewise), into
    <run>/cat_<cat>/ (patterns, class fits, the SHERIFS runs, the rates manifest); the background (joined with that
    branch's fault classes) and the fault file into nrml/ with the suffix _cat_<cat>; a record nrml/cat_<cat>.json the
    main build reads to add the row. Run before the main build: python -m psha9.crustal.build --cat <cat>.
    """
    from . import multifault as MF
    C.RUNS.update(C.runs(cat))
    out = C.out_dir()
    sub, nr = out / f"cat_{cat}", out / "nrml"
    tab = sub / "tables"
    tab.mkdir(parents=True, exist_ok=True)
    nr.mkdir(exist_ok=True)
    d = C.crustal(C.catalogue(5.0))
    b = {u: C.unit_fit(u)["b"] for u in C.UNITS}
    pats = BG.run(sub)
    ft = J.fits("full")
    pd.DataFrame([dict(unit=u, rates="full", **{q: v for q, v in C.unit_fit(u, sh).items() if q not in ("row", "unit")}) for u in C.UNITS for sh in ("taper", "trunc")]).to_csv(tab / "class_fits.csv", index=False)
    p0 = REF["fault_pad"]
    sA, rA = F.load("A", pad=p0)
    S_mf = {k: MF.system(k, "A") for k in MFC["systems"]}
    chains = {k: MF.scenarios(S_mf[k], k, REF["jump"], REF["coulomb"])[0] for k in S_mf}
    xi = np.flatnonzero(mf_other(S_mf, sA) & J.unit_masks(sA)["lofs"]) if MFC.get("others_inside") else None
    extra = sA.iloc[xi] if xi is not None else None
    z, p, sc = REF["mf_thickness"], REF["psi"], REF["scaling"]
    log = out.parent / f"{C.CFG['run']}_cat_{cat}_sherifs.log"
    r = MF.branch(sub, "lofs", S_mf["lofs"], chains["lofs"], z, p, sc, b["lofs"], log, jump=REF["jump"], coulomb=REF["coulomb"], extra=extra)
    if xi is not None:
        r["extra_idx"] = xi
    r["method"], r["rates"] = REF["method"], "full"
    r["other"] = {k: MF.branch(sub, k, S_mf[k], chains[k], z, p, sc, b[S_mf[k].cls[0]], log, jump=REF["jump"], coulomb=REF["coulomb"]) for k in S_mf if k != "lofs"}
    r["cls"] = mf_cls(r, S_mf, sA, rA, p)
    rows_r = []
    f = mf_file(nr, r, S_mf, sA, rA, rows_r, suffix=f"_cat_{cat}")
    keys = C.plane_key(C.cells().cls, C.cells().lat)
    fn = f"cr_bg_full_{REF['pattern']}_taper_mfA_cat_{cat}.xml"
    bgfile(nr, fn, f"crustal background, catalogue row {cat}, {REF['pattern']} pattern, tapered fit, multi-fault A", joined(ft, r["cls"]), pats[REF["pattern"]], keys, rows_r)
    pd.DataFrame(rows_r).to_csv(tab / "rates.csv", index=False, float_format="%.6e")
    fit = ft[("lofs", "taper")]
    tst = mf_test(d, r, S_mf["lofs"], r["cls"], fit, b["lofs"])
    pd.DataFrame([tst]).round(5).to_csv(tab / "mf_reference.csv", index=False)
    rec = dict(cat=cat, reads={k: str(v.relative_to(C.ROOT)) for k, v in C.RUNS.items()}, bg=fn, file=f["file"], sections=f["sections"],
               b_lofs=float(b["lofs"]), lofs_fit_N6=float(J.nge(fit, 6.0)), lofs_N6=float(tst["lofs_N6"]), faults_over_fit6=float(tst["faults_over_fit6"]), slip_left=float(tst["slip_left"]))
    (nr / f"cat_{cat}.json").write_text(json.dumps(rec, indent=1, default=float))
    print(f"catalogue row {cat}: {rec}", flush=True)


def mf_test(d, r, sl, cls, fit, b):
    """The Mw 7.7 test of the handoff on one branch against the LOFS region: the region's faults over its fit at
    Mw >= 6 and 7, N(>= 7), the top magnitude, the rate and P(at least one) of the test magnitude since its year, the
    slip left, and the counts with the seismicity model cut at the fault threshold; for every other linked system its
    N(>= 6), N(>= 7), N(>= 7.5), top magnitude and slip left."""
    T = MFC["test"]
    tot = cls["lofs"]
    lofs = r["fault_rates"].sum(axis=0) + (r["scenario_rates"].sum(axis=0) if len(r["scenario_rates"]) else 0)
    n77 = float(lofs[C.FC >= T["m"] - 0.05].sum())
    jit = lambda q: float(np.std(q["n6_runs"]) / np.mean(q["n6_runs"])) if q.get("n6_runs") is not None and len(q["n6_runs"]) > 1 else np.nan
    ext = {"lofs_N6_cv": jit(r), "runs": r.get("runs", 1)}
    if "extra_rates" in r:
        x = r["extra_rates"].sum(axis=0)
        ext.update(x_n=len(r["extra_rates"]), x_N6=float(x.sum()), x_N7=float(x[C.FC >= 6.95].sum()), x_top=float(C.FC[x > 0].max()) if (x > 0).any() else np.nan,
                   x_slip_left=float(np.average(r["extra_left"], weights=r["extra_budget"])))
    for k, q in r["other"].items():
        x = q["fault_rates"].sum(axis=0) + (q["scenario_rates"].sum(axis=0) if len(q["scenario_rates"]) else 0)
        ext.update({f"{k}_N6": float(x.sum()), f"{k}_N7": float(x[C.FC >= 6.95].sum()), f"{k}_N75": float(x[C.FC >= 7.45].sum()),
                    f"{k}_top": float(C.FC[x > 0].max()) if (x > 0).any() else np.nan, f"{k}_slip_left": float(np.average(q["slip_left"], weights=q["budget"])),
                    f"{k}_N6_cv": jit(q)})
    return dict(name=r["name"], method=r["method"], rates=r.get("rates", "full"), thickness=r["z"], psi=r["psi"], scaling=r["scl"], jump=r["jump"], coulomb=r["coulomb"],
                scenarios=len(r["members"]), coupling=r.get("coupling", np.nan), mmin_fill=r.get("mmin_fill", F.MMIN),
                slip_left_c=float(np.average(r["slip_left_c"], weights=r["budget"])) if "slip_left_c" in r else np.nan,
                lofs_N6=float(lofs.sum()), lofs_N7=float(lofs[C.FC >= 6.95].sum()), faults_over_fit6=J.nge(tot, 6.0) / J.nge(fit, 6.0),
                faults_over_fit7=J.nge(tot, 7.0) / J.nge(fit, 7.0), top=float(C.FC[lofs > 0].max()) if (lofs > 0).any() else np.nan,
                n_test=n77, p_test=1 - np.exp(-n77 * (d.attrs["te"] - T["since"])), fit_n_test=J.nge(fit, T["m"]), fit_p_test=1 - np.exp(-J.nge(fit, T["m"]) * (d.attrs["te"] - T["since"])),
                slip_left=float(np.average(r["slip_left"], weights=r["budget"])), **ext, **J.hist_checks(d, "lofs", tot, fit, b, bg=J.model_bg(fit, tot, "lofs", r.get("mmin_fill"))))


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
    d = C.crustal(C.catalogue(5.0))
    b = {u: C.unit_fit(u)["b"] for u in C.UNITS}
    found = {}

    # background patterns and the class fits
    pats = BG.run(out)
    ft = {k: J.fits(k) for k in ("full", "declustered")}
    ftp = {pad: J.fits("full", pad) for pad in C.FT["pad_rows"]}
    pd.DataFrame([dict(unit=u, rates=k, **{q: v for q, v in C.unit_fit(u, sh, k).items() if q not in ("row", "unit")})
                  for k in ft for u in C.UNITS for sh in ("taper", "trunc")]).to_csv(tab / "class_fits.csv", index=False)

    # single-fault sources: the model database at every pad, the row databases at the reference pad
    dbs = [C.FM["model"]] + list(C.FM["rows"])
    S, RR, rows_f, cls_f = {}, {}, [], []
    for db in dbs:
        for pad in (C.FM["pads"] if db == C.FM["model"] else [REF["fault_pad"]]):
            s, rr = F.load(db, pad=pad)
            S[(db, pad)], RR[(db, pad)] = s, rr
            np.savez_compressed(tab / f"fault_rates_{db}_{fp(pad)}.npz", rates=rr, weights=F.W, fid=s.fid.to_numpy(),
                                branches=np.array([f"psi{p:g}_z{z:g}_{k}" for p, z, k in F.BR]))
            rows_f.append(F.table(db, s, rr).assign(fault_pad=pad))
            cls_f += [dict(fault_pad=pad, **o) for o in F.summary(db, s, rr)]
            print(db, "pad", pad, len(s), "sources;", int(s.system.sum()), "system source", flush=True)
    pd.concat(rows_f).round(6).to_csv(tab / "fault_sources.csv", index=False)
    pd.DataFrame(cls_f).round(6).to_csv(tab / "fault_classes.csv", index=False)
    p0 = REF["fault_pad"]
    s0 = {db: S[(db, p0)] for db in dbs}
    fcs = {db: J.fault_classes(S[(db, p0)], RR[(db, p0)]) for db in dbs}
    for pad in C.FM["pads"]:
        if pad != p0:
            fcs[f"A_{fp(pad)}"] = J.fault_classes(S[("A", pad)], RR[("A", pad)])
    sA, rA = S[("A", p0)], RR[("A", p0)]

    # multi-fault branches by the original SHERIFS: the tree (thickness x psi x scaling) and the rows
    mfr, mf_mean = {}, None
    if MFE:
        from . import multifault as MF
        S_mf = {k: MF.system(k, "A") for k in MFC["systems"]}
        sl = S_mf["lofs"]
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
        xi = np.flatnonzero(mf_other(S_mf, sA) & J.unit_masks(sA)["lofs"]) if MFC.get("others_inside") else None
        extra = sA.iloc[xi] if xi is not None else None
        jr, cr, mr = REF["jump"], REF["coulomb"], REF["method"]
        methods = M["tree"]["method"]["options"]
        # the inversion's target follows the rates option (decision 18); SHERIFS has no target, one branch serves both
        cases = [(z, p, sc, jr, cr, me, "full") for z in MFC["thickness"] for p in C.FM["psi"] for sc in MFC["scaling"] for me in methods]
        rows_mf = [(z, REF["psi"], REF["scaling"], jr, cr, mr, "full") for z in MFC["thickness_rows"]]
        rows_mf += [(REF["mf_thickness"], REF["psi"], REF["scaling"], jk, cr, mr, "full") for jk in M["tornado"].get("jump", [])]
        rows_mf += [(REF["mf_thickness"], REF["psi"], REF["scaling"], jr, cf, mr, "full") for cf in M["tornado"].get("coulomb", [])]
        for z, p, sc, jk, cf, me, rk in cases + rows_mf:
            key = (z, p, sc, jk, cf, me, rk)
            if key in mfr:
                continue
            print(me, key, flush=True)
            if me == "u3":
                from . import u3 as U
                jp = [i for i, (pp, zz, kk) in enumerate(F.BR) if pp == p]
                oth = None if xi is not None else rA[mf_other(S_mf, sA) & J.unit_masks(sA)["lofs"]][:, jp].mean(axis=1).sum(axis=0)
                r = U.branch(out, "lofs", sl, z, p, sc, b["lofs"], ft[rk][("lofs", "taper")], log, jump=jk, coulomb=cf, oth=oth, extra=extra,
                             tag="" if rk == "full" else "_decl")
            else:
                r = MF.branch(out, "lofs", sl, chains[("lofs", jk, cf)], z, p, sc, b["lofs"], log, jump=jk, coulomb=cf, extra=extra)
            if xi is not None:
                r["extra_idx"] = xi
            r["method"], r["rates"] = me, rk
            r["other"] = {k: MF.branch(out, k, S_mf[k], chains[(k, jk, cf)], z, p, sc, b[S_mf[k].cls[0]], log, jump=jk, coulomb=cf) for k in S_mf if k != "lofs"}
            r["cls"] = mf_cls(r, S_mf, sA, rA, p)
            mfr[key] = r
        tree_keys = [k for k in mfr if k in set(cases)]
        tk_full = [k for k in tree_keys if k[6] == "full"]
        mf_mean = {u: sum(mfr[k]["cls"][u] for k in tk_full) / len(tk_full) for u in C.UNITS}
        fcs["A_mf"] = {u: (mf_mean[u], np.array([mfr[k]["cls"][u] for k in tk_full])) for u in C.UNITS}
        tests = pd.DataFrame([mf_test(d, r, sl, r["cls"], ft[r["rates"]][("lofs", "taper")], b["lofs"]) for r in mfr.values()])
        tests.round(5).to_csv(tab / "mf_branches.csv", index=False)
        np.savez_compressed(tab / "mf_rates.npz", **{q["name"]: np.r_[q["fault_rates"], q["scenario_rates"]] for r in mfr.values() for _, q in mf_parts(r, S_mf)},
                            **{f"{q['name']}_x": q["extra_rates"] for r in mfr.values() for _, q in mf_parts(r, S_mf) if "extra_rates" in q},
                            fc=C.FC, **{f"{k}_fid": S_mf[k].fid.to_numpy() for k in S_mf}, **({"lofs_xfid": extra.fid.to_numpy()} if xi is not None else {}))
        cpl_t, cpl_f, obs6 = coupling(d, sA, rA, mfr, tree_keys, ft["full"][("lofs", "taper")], b["lofs"], tab)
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
    J.cities({db: fcs[db] for db in dbs}, ft["full"], pats[REF["pattern"]], pts).round(5).to_csv(tab / "cities.csv", index=False)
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

    # the class MFDs of the tree: observed, fit, faults and background per system and rates branch
    wpad = 1.0 / len(C.FM["pads"])
    segsets = {c: sum(wpad * fcs["A" if pad == p0 else f"A_{fp(pad)}"][c][0] for pad in C.FM["pads"]) for c in C.UNITS}
    sysw = {"seg": 1.0} if not MFE else {k: 1.0 / len(M["tree"]["system"]["options"]) for k in M["tree"]["system"]["options"]}
    rows = []
    for c in C.UNITS:
        x = dict(cls=c, m=C.CENTRES, observed=obs[c])
        for k in ft:
            x[f"fit_{k}"] = ft[k][(c, "taper")]
            x[f"background_seg_{k}"] = sum(wpad * J.model_bg(ft[k][(c, "taper")], fcs["A" if pad == p0 else f"A_{fp(pad)}"][c][0], c) for pad in C.FM["pads"])
            x[f"total_seg_{k}"] = x[f"background_seg_{k}"] + segsets[c]
            if MFE:
                x[f"background_mf_{k}"] = J.model_bg(ft[k][(c, "taper")], mf_mean[c], c)
                x[f"total_mf_{k}"] = x[f"background_mf_{k}"] + mf_mean[c]
        x["faults_seg"] = segsets[c]
        if MFE:
            x["faults_mf"] = mf_mean[c]
        x["total"] = sum(0.5 * sysw[sy] * x[f"total_{sy}_{k}"] for sy in sysw for k in ft)
        rows.append(pd.DataFrame(x))
    pd.concat(rows).to_csv(tab / "class_mfd.csv", index=False, float_format="%.6e")

    # OpenQuake files: the fault files of every branch and row, the backgrounds joined with their branch set
    rows_r, files, seg = [], [], {}
    for (db, pad), s in S.items():
        psis = None if db == C.FM["model"] else [REF["psi"]]
        seg[(db, pad)] = seg_files(nr, db, s, RR[(db, pad)], rows_r, pad, psis)
        files += seg[(db, pad)]
    mff = {}
    if MFE:
        for key, r in mfr.items():
            mff[key] = mf_file(nr, r, S_mf, sA, rA, rows_r)
            files.append(mff[key])
    keys = C.plane_key(C.cells().cls, C.cells().lat)
    bgs = {}

    def add(key, title, lists, pat, **kw):
        fn = f"cr_bg_{key}.xml"
        bgs[key] = fn
        files.append({**bgfile(nr, fn, title, lists, pats[pat], keys, rows_r), "pattern": pat, **kw})

    seg_m = {pad: segcls(S[("A", pad)], RR[("A", pad)]) for pad in C.FM["pads"]}
    for k in ft:
        for pad in C.FM["pads"]:
            add(f"{k}_{REF['pattern']}_taper_segA_{fp(pad)}", f"crustal background, {k} rates, segmented A, fault pad {pad}",
                joined(ft[k], seg_m[pad]), REF["pattern"], rates=k, shape="taper", system="seg", db="A", fault_pad=pad)
        if MFE:
            add(f"{k}_{REF['pattern']}_taper_mfA", f"crustal background, {k} rates, multi-fault A", joined(ft[k], mf_mean), REF["pattern"],
                rates=k, shape="taper", system="mf", db="A")
            for fill in sorted({mfr[q]["mmin_fill"] for q in mfr if q[5] == "u3"}):
                add(f"{k}_{REF['pattern']}_taper_mfA_u3_{fk(fill)}", f"crustal background, {k} rates, multi-fault A, inversion branches, LOFS region to Mw {fill:.1f}",
                    joined(ft[k], mf_mean, cuts={"lofs": fill}), REF["pattern"], rates=k, shape="taper", system="mf", db="A", method="u3", fill=fill)
    r0 = REF["rates"]
    rset, rtag = (mf_mean, "mfA") if MFE else (seg_m[p0], f"segA_{fp(p0)}")
    for m in M["tornado"]["pattern"]:
        add(f"{r0}_{m}_taper_{rtag}", f"crustal background, {m} pattern, {REF_SYS} A", joined(ft[r0], rset), m, rates=r0, shape="taper", system=REF_SYS, db="A")
    for sh in M["tornado"]["shape"]:
        add(f"{r0}_{REF['pattern']}_{sh}_{rtag}", f"crustal background, {sh} fit, {REF_SYS} A", joined(ft[r0], rset, sh),
            REF["pattern"], rates=r0, shape=sh, system=REF_SYS, db="A")
    for pad in M["tornado"]["pad"]:
        add(f"{r0}_{REF['pattern']}_taper_pad{int(round(pad * 10)):02d}_{rtag}", f"crustal background, class Mmax pad {pad}, {REF_SYS} A",
            joined(ftp[pad], rset), REF["pattern"], rates=r0, shape="taper", pad=pad, system=REF_SYS, db="A")
    for db in C.FM["rows"]:
        add(f"{r0}_{REF['pattern']}_taper_seg{db}_{fp(p0)}", f"crustal background, segmented {db}", joined(ft[r0], segcls(S[(db, p0)], RR[(db, p0)])),
            REF["pattern"], rates=r0, shape="taper", system="seg", db=db, fault_pad=p0)
    if MFE:
        for key in mfr:
            if key not in set(tree_keys):
                add(f"{r0}_{REF['pattern']}_taper_{mfr[key]['name']}", f"crustal background, multi-fault row {mfr[key]['name']}", joined(ft[r0], mfr[key]["cls"]),
                    REF["pattern"], rates=r0, shape="taper", system="mf", db="A", row=mfr[key]["name"])
    if M["tornado"].get("no_faults"):
        add(f"{r0}_{REF['pattern']}_taper_nofaults", "crustal background, no faults", nofaults(ft[r0]), REF["pattern"], rates=r0, shape="taper", system="none")
    # the catalogue rows, built before this run by `--cat` (their files, rates and record)
    cat_rows = {}
    for cat in M["tornado"].get("cat", []):
        fj = nr / f"cat_{cat}.json"
        assert fj.exists(), f"catalogue row {cat}: run `python -m psha9.crustal.build --cat {cat}` first"
        cat_rows[cat] = json.loads(fj.read_text())
        rows_r += pd.read_csv(out / f"cat_{cat}" / "tables" / "rates.csv").to_dict("records")
        files += [dict(file=cat_rows[cat]["file"], sections=cat_rows[cat]["sections"], kind="faults", system="mf", db="A", cat=cat), dict(file=cat_rows[cat]["bg"], kind="background", cat=cat)]

    # tree: one path per combination of the branch sets (D-LT-06)
    systems = M["tree"]["system"]["options"] if MFE else ["seg"]
    methods_t = M["tree"]["method"]["options"] if MFE and "mf" in systems else []
    sets = []
    for sid, q in M["tree"].items():
        o = [v for v in q["options"] if sid != "system" or v in systems]
        if q["applies"] != "all" and q["applies"] not in systems and q["applies"] not in methods_t:
            continue
        sets.append(dict(id=sid, level=q["level"], applies=q["applies"], **({"under": q["applies"]} if q["applies"] in methods_t else {}),
                         branches=[dict(value=v, weight=1.0 / len(o)) for v in o]))
    wt = {s["id"]: {x["value"]: x["weight"] for x in s["branches"]} for s in sets}
    k = REF["rates"]
    paths = []
    for pad in (wt["fault_pad"] if "seg" in systems else []):
        bg = bgs[f"{k}_{REF['pattern']}_taper_segA_{fp(pad)}"]
        for f in seg[("A", pad)]:
            br = dict(system="seg", fault_pad=pad, psi=f["psi"], fshape=f["fshape"])
            w = np.prod([wt[s][v] for s, v in br.items()])
            paths.append(dict(id=f"seg_{k}_{f['file'][7:-4]}", branches=br, files=[bg, f["file"]], weight=float(w)))
    if MFE and "mf" in systems:
        for key in tree_keys:
            f = mff[key]
            if key[6] != k or (f["method"] != "sherifs" and f["psi"] != REF["psi"] and M["tree"]["psi"]["applies"] != "all"):
                continue
            bg = bgs[f"{k}_{REF['pattern']}_taper_mfA"] if key[5] != "u3" else bgs[f"{k}_{REF['pattern']}_taper_mfA_u3_{fk(mfr[key]['mmin_fill'])}"]
            br = dict(system="mf", method=f["method"], scaling=f["scaling"])
            if M["tree"]["psi"]["applies"] in ("all", f["method"]):
                br["psi"] = f["psi"]
            w = np.prod([wt[s][v] for s, v in br.items()])
            paths.append(dict(id=f"mf_{k}_{f['file'][6:-4]}", branches=br, files=[bg, f["file"], f["sections"]], weight=float(w)))
    tj = dict(family="crustal", run=C.CFG["run"], trt=TRT, investigation_time=OQ["itime"], min_mag=MMIN_SRC, branch_sets=sets,
              fixed=dict(fault_database="A", background_rates=REF["rates"], thickness_km=C.FM["thickness"][0], class_mmax_pad=C.FT["pad"], arc_mmax=C.FT["mmax_fixed"],
                         background_mfd="tapered", pattern=REF["pattern"], source_mmin=MMIN_SRC, fault_mmin=F.MMIN, regions=dict(C.REGIONS), lofs_lat=C.RG["lofs_lat"],
                         **(dict(multifault=dict(thickness_km=MFC["thickness"], jump_km=MFC["jump"], coulomb_filter=REF["coulomb"], cap=MFC["cap"], systems=list(MFC["systems"]), fagnano_method="sherifs")) if MFE else {})),
              note="A path is one sourceModel: its files, its branch of every set that applies, its weight (the product).", paths=paths)
    assert abs(sum(p["weight"] for p in paths) - 1) < 1e-9, sum(p["weight"] for p in paths)
    (nr / "tree.json").write_text(json.dumps(tj, indent=1, ensure_ascii=False, default=float))

    # tornado rows: the reference and one choice changed (D-LT-06)
    ref_files = lambda db, pad, p: [f for f in seg[(db, pad)] if f["psi"] == p]
    segrow = lambda bg, fl: [dict(id=f"r{j}", files=[bg, f["file"]], weight=1.0 / len(fl)) for j, f in enumerate(fl)]
    mfrow = lambda bg, key: [dict(id="r", files=[bg, mff[key]["file"], mff[key]["sections"]], weight=1.0)]
    bgk = lambda **kw: bgs["_".join([kw.get("rates", r0), kw.get("pattern", REF["pattern"]), kw.get("shape", "taper")] +
                                    ([f"pad{int(round(kw['pad'] * 10)):02d}"] if "pad" in kw else []) +
                                    ([f"seg{kw['db']}", fp(kw.get("fault_pad", p0))] if kw.get("system", REF_SYS) == "seg" else ["mfA"]))]
    nm = {"gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer", "nn": "nearest-neighbour"}
    kref = (REF["mf_thickness"], REF["psi"], REF["scaling"], REF["jump"], REF["coulomb"], REF["method"], "full") if MFE else None
    ref_br = lambda **kw: (mfrow(bgk(**kw), kref) if MFE else segrow(bgk(system="seg", db="A", **kw), ref_files("A", p0, REF["psi"])))
    lab = (f"multi-fault A ({REF['method']}), psi {REF['psi']}, {REF['scaling']}, {REF['mf_thickness']:g} km, jump {REF['jump']:g} km with the Coulomb filter" if MFE
           else f"single faults A, psi {REF['psi']}, pad 0") + f", {nm[REF['pattern']]} pattern, tapered fit, full rates"
    rows_t = [dict(id="reference", level="reference", value=lab, against=None, branches=ref_br())]
    add_row = lambda i, lv, v, br, against="reference": rows_t.append(dict(id=i, level=lv, value=v, against=against, branches=br))
    add_row("rates_declustered", "background rates", "declustered fits", ref_br(rates="declustered"))
    for m in M["tornado"]["pattern"]:
        add_row(f"pattern_{m}", "spatial pattern", nm[m], ref_br(pattern=m))
    for sh in M["tornado"]["shape"]:
        add_row("fit_cut", "background MFD", "cut at Mmax", ref_br(shape=sh))
    for pad in M["tornado"]["pad"]:
        add_row(f"mmax_pad{int(round(pad * 10)):02d}", "class Mmax pad", pad, ref_br(pad=pad))
    if MFE:
        add_row("segmented", "fault linkage", f"segmented, psi {REF['psi']}", segrow(bgk(system="seg", db="A"), ref_files("A", p0, REF["psi"])))
        # single faults at a coupling (CR_02 Part B): the psi fitted to the regional fit, the c of the SHERIFS reference
        # branch, the c of the inversion; two rows within 0.015 of each other are one row
        cfs = cpl_f[(cpl_f.target == "fit") & (cpl_f.method == "single")].iloc[0]
        kref_c = {"sherifs": cpl_t[(cpl_t.method == "sherifs") & (cpl_t.psi == REF["psi"]) & (cpl_t.scaling == REF["scaling"])].c.iloc[0],
                  "u3": cpl_t[(cpl_t.method == "u3") & (cpl_t.psi == REF["psi"]) & (cpl_t.scaling == REF["scaling"])].c.iloc[0]}
        cps = [("fitted", float(cfs.psi), f"psi fitted to the regional fit N(>= 6), c {cfs.psi:.2f}")]
        for me, cv in kref_c.items():
            if all(abs(cv - x[1]) >= 0.015 for x in cps):
                cps.append((f"as_{me}", float(cv), f"the c of the {me} reference branch, {cv:.2f}"))
            else:
                print(f"single-fault row as_{me} (c {cv:.3f}) is the fitted row (psi {cfs.psi:.3f}); one row kept", flush=True)
        for name, cv, lab in cps:
            fl = seg_at_coupling(nr, S[("A", p0)], RR[("A", p0)], rows_r, cv, p0)
            files += fl
            add_row(f"single_{name}", "single faults at a coupling", lab, segrow(bgk(system="seg", db="A"), fl))
        for p in M["tornado"]["psi"]:
            add_row(f"psi{tag(p)}", "aseismic coefficient psi", p, mfrow(bgk(), (REF["mf_thickness"], p, REF["scaling"], REF["jump"], REF["coulomb"], REF["method"], "full")))
        for sc in MFC["scaling"]:
            if sc != REF["scaling"]:
                add_row(f"scaling_{sc}", "scaling law of the linked ruptures", sc, mfrow(bgk(), (REF["mf_thickness"], REF["psi"], sc, REF["jump"], REF["coulomb"], REF["method"], "full")))
        for me in M["tree"]["method"]["options"]:
            if me != REF["method"]:
                km = (REF["mf_thickness"], REF["psi"], REF["scaling"], REF["jump"], REF["coulomb"], me, "full")
                bgm = bgs[f"{r0}_{REF['pattern']}_taper_mfA_u3_{fk(mfr[km]['mmin_fill'])}"] if me == "u3" else bgk()
                add_row(f"method_{me}", "moment partition of the linked ruptures", me, mfrow(bgm, km))
        for key in mfr:
            if key not in set(tree_keys):
                z, p, sc, jk, cf, me, rk = key
                lv, v = ("multi-fault thickness (km)", z) if z != REF["mf_thickness"] else ("max. jump distance (km)", jk) if jk != REF["jump"] else ("Coulomb filter", cf)
                add_row(mfr[key]["name"], lv, v, mfrow(bgs[f"{r0}_{REF['pattern']}_taper_{mfr[key]['name']}"], key))
        seg_against = "segmented"
    else:
        for p in M["tornado"]["psi"]:
            add_row(f"psi{tag(p)}", "aseismic coefficient psi", p, segrow(bgk(system="seg", db="A"), ref_files("A", p0, p)))
        seg_against = "reference"
    for pad in M["tornado"]["fault_pad"]:
        add_row(f"fault_pad{int(round(pad * 10)):02d}", "single-fault Mmax pad", pad, segrow(bgk(system="seg", db="A", fault_pad=pad), ref_files("A", pad, REF["psi"])), seg_against)
    for db in M["tornado"]["db"]:
        add_row(f"db_{db}", "fault database, single-fault", db, segrow(bgk(system="seg", db=db), ref_files(db, p0, REF["psi"])), seg_against)
    for cat, rec in cat_rows.items():
        add_row(f"cat_{cat}", "catalogue", C.CFG["catalogues"][cat].get("label", cat), [dict(id="r", files=[rec["bg"], rec["file"], rec["sections"]], weight=1.0)])
    if M["tornado"].get("no_faults"):
        add_row("no_faults", "with faults", "no faults", [dict(id="r", files=[bgs[f"{r0}_{REF['pattern']}_taper_nofaults"]], weight=1.0)])
    (nr / "tornado.json").write_text(json.dumps(dict(family="crustal", run=C.CFG["run"], reference="reference", rows=rows_t), indent=1, ensure_ascii=False, default=float))
    X.logic_tree(nr / "lt_crustal_tree.xml", [("sourceModel", [(q["id"], q["files"], q["weight"]) for q in paths])])
    X.logic_tree(nr / "lt_crustal_reference.xml", [("sourceModel", [(x["id"], x["files"], x["weight"]) for x in rows_t[0]["branches"]])])
    pd.DataFrame(rows_r).to_csv(tab / "rates.csv", index=False, float_format="%.6e")
    (nr / "branches.json").write_text(json.dumps(dict(run=C.CFG["run"], trt=TRT, min_mag=MMIN_SRC, investigation_time=OQ["itime"],
                                                      max_distance_km=OQ["max_distance_km"], point=PT, fault=dict(usd=0.0, msr=C.FM["msr"], aspect=C.FM["aspect"]),
                                                      reference=REF, files=files,
                                                      note="Families add in rate space. A multi-fault file lists its sections file; jobs need investigation_time = 1.0."),
                                                 indent=1, ensure_ascii=False, default=float))
    check(nr)

    # run.yaml
    x = jt[(jt["shape"] == "taper") & (jt.M == 6.0) & (jt.db == "A")]
    found["N6_fit"] = {r.cls: round(float(r.fit), 4) for r in x.itertuples()}
    found["N6_faults_seg_A"] = {r.cls: round(float(r.faults), 4) for r in x.itertuples()}
    found["N6_total_over_fit_seg_A"] = {r.cls: round(float(r.ratio), 3) for r in x.itertuples()}
    if MFE:
        y = jt[(jt["shape"] == "taper") & (jt.M == 6.0) & (jt.db == "A_mf")]
        found["N6_faults_mf_A"] = {r.cls: round(float(r.faults), 4) for r in y.itertuples()}
        found["N6_faults_over_fit_mf_A"] = {r.cls: round(float(r.faults / r.fit), 3) for r in y.itertuples()}
        found["mf_branches"] = int(len(mfr))
        found["mf_systems"] = {k: int(len(S_mf[k])) for k in S_mf}
        found["lofs_fit"] = {k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in C.region_fit("lofs").items() if k in ("b", "b_own", "rate", "nev", "n", "mmax_bin")}
    found["fault_sources"] = {db: int(len(s0[db])) for db in dbs}
    found["fagnano_mmax"] = {f"{z:g}": float(s0["A"][s0["A"].system][f"mmax{z:g}"].iloc[0]) for z in C.FM["thickness"]}
    found["kernel_n"] = pd.read_csv(tab / "kernel_n.csv").query("option == @REF['pattern']").set_index("unit").n.to_dict()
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
