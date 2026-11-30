"""The UCERF3 grand-inversion form on the Liquiñe–Ofqui system (Page et al. 2014, Table 1, characteristic branch; the
night-2 and run-14 trials of psha_chile8 drafts/crustal/overnight, ported unchanged in their numbers).

Units are the 5 km subsections of the traces; sources are every whole trace (one source at its Mmax), every
floating run of min_subs or more subsections of a trace (one magnitude), and every subsection path of the rule set
(jumps to 15 km under the UCERF3 path rules, no negative Coulomb change at a jump), one magnitude each from its area
by the scaling law of the branch. Rows: the slip rate of every subsection, normalized by its rate (weight wn) and in
m/yr (weight wu), each source slipping M0 / (mu A) on its subsections; the regional MFD per 0.1 bin up to mtop, the
LOFS fit times the SHERIFS on-fault share (weight wmfd); a water level (share wl of the on-fault moment on a b = 1
GR). Solver: exact bounded least squares (one corner of the solution set), or UCERF3's simulated annealing averaged
over runs (page_2014 p. 1184-1186: zero start, one rupture perturbed per step, Metropolis acceptance with fast
cooling, rates kept non-negative; the mean of the runs is the branch's solution). For the files the floating runs go
to their trace and each path to the whole-fault scenario of its members.
"""
import json

import numpy as np
import pandas as pd
from numba import njit, prange
from pyproj import Transformer
from scipy import sparse
from scipy.optimize import lsq_linear

from . import common as C
from . import faults as F

M = C.CFG["multifault"]
U = M["u3"]
SH = M["sherifs"]
NB, MB = F.NB, C.FC
_PATHS = {}


def paths():
    """The frozen subsections (fault, k, L) and paths (faults, subs, L) of psha_chile8 (the run-14 reference)."""
    p = json.loads((C.ROOT / U["paths_frozen"]).read_text())
    return pd.DataFrame(p["sub"]), p["paths"]


def rule_paths(s, jump, coulomb=True):
    """Subsections and every multi-trace path by the ported rules at a jump distance; with the Coulomb filter a path
    is kept when, walked from one of its ends, no jump lands on a receiver with a negative change (the pair rule of
    multifault.scenarios)."""
    from . import multifault as MF
    from . import rupset as RS
    rups, sub = RS.ruptures(s, jump)
    pc = MF.pair_coulomb(s, "lofs") if coulomb else {}
    out = []
    for r in rups:
        c = r["faults"]
        if coulomb:
            fwd = [pc.get((a, b), np.nan) for a, b in zip(c[:-1], c[1:])]
            bwd = [pc.get((b, a), np.nan) for a, b in zip(c[:-1], c[1:])]
            if not (all(v >= 0 for v in fwd) or all(v >= 0 for v in bwd)):
                continue
        out.append(dict(faults=list(c), subs=[int(x) for x in r["subs"]], L=float(r["L"])))
    return sub[["fault", "k", "L"]].reset_index(drop=True), out


def scenario_paths(s, jump, coulomb=True):
    """Subsections and the whole-fault scenarios of the SHERIFS set as paths: every subsection of every member trace."""
    from . import multifault as MF
    from . import rupset as RS
    sub = RS.subsections(s)
    ch, _ = MF.scenarios(s, "lofs", jump, coulomb)
    fa = sub.fault.to_numpy()
    out = [dict(faults=list(c), subs=[int(i) for f in c for i in np.flatnonzero(fa == f)], L=float(s.L[list(c)].sum())) for c in ch]
    return sub[["fault", "k", "L"]].reset_index(drop=True), out


def area_mag(A, rake, scl):
    """Mw of a rupture area (km2): Le2010 (Leonard 2014 interplate, the coefficients of Leonard 2010), WC1994 (area,
    the strike-slip regression 3.98 + 1.02 log A; all types would be 4.07 + 0.98 log A) or HB08 (Hanks and Bakun 2008)."""
    A = float(A)
    if scl == "Le2010":
        return F.leonard(A, rake)
    if scl == "WC1994":
        return 3.98 + 1.02 * np.log10(A)
    if scl == "HB08":
        return np.log10(A) + 3.98 if A <= 537 else 4 / 3 * np.log10(A) + 3.07
    raise KeyError(scl)


def sources(s, sub, pth, z, scl, cap=None):
    """
    Sources of the system and the subsection areas (km2): whole traces, floating runs of >= min_subs subsections
    (not the whole trace), and the paths (one per set of subsections; magnitude from the area with the rake of the
    trace with the longest part; dropped above cap; the lowest bin one above the largest single-trace part).
    Each source: members (subsections), area (m2), lo, hi, faults, L (km), mw, whole (the whole trace).
    """
    W = z / np.sin(np.radians(s.dip.to_numpy()))
    rk = s.rake.to_numpy()
    fa = sub.fault.to_numpy()
    Ls = sub.L.to_numpy()
    A = Ls * W[fa]
    on = F.on_grid
    out = []
    for i in range(len(s)):
        m = np.flatnonzero(fa == i)
        mx = on(area_mag(A[m].sum(), rk[i], scl))
        out.append(dict(members=tuple(m), area=A[m].sum() * 1e6, faults=(i,), L=float(Ls[m].sum()), mw=mx, whole=True))
        for a0 in range(len(m)):
            for a1 in range(a0 + U["min_subs"], len(m) + 1):
                if a1 - a0 == len(m):
                    continue
                mm = m[a0:a1]
                mw = on(area_mag(A[mm].sum(), rk[i], scl))
                out.append(dict(members=tuple(mm), area=A[mm].sum() * 1e6, faults=(i,), L=float(Ls[mm].sum()), mw=mw, whole=False))
    seen = set()
    for r in pth:
        key = frozenset(r["subs"])
        if key in seen:
            continue
        seen.add(key)
        m = np.array(r["subs"])
        big = max(r["faults"], key=lambda f: Ls[m[fa[m] == f]].sum())
        hi = on(area_mag(A[m].sum(), rk[big], scl))
        if cap is not None and hi > cap + 1e-9:
            continue
        lo = round(max(on(area_mag(A[m[fa[m] == f]].sum(), rk[f], scl)) for f in r["faults"]) + F.DM, 2)
        if hi >= lo - 1e-9:
            out.append(dict(members=tuple(m), area=A[m].sum() * 1e6, lo=lo, hi=hi, faults=tuple(r["faults"]), L=float(r["L"]), mw=hi, whole=False))
    return out, A


def slipmat(src, n):
    """Slip matrix (subsection, source), mm per event: M0 / (mu A) on every member."""
    r, c, v = [], [], []
    for j, q in enumerate(src):
        D = F.m0(q["mw"]) / (F.MU * q["area"])
        r += list(q["members"])
        c += [j] * len(q["members"])
        v += [D * 1e3] * len(q["members"])
    return sparse.csr_matrix((v, (r, c)), shape=(n, len(src)))


def system(src, S, ua, bud, target, mask=None, smooth=0.0, norm=None):
    """
    The inversion system: G, d' (water level taken out), xmin, bin per source. Slip rows normalized by the subsection
    rate (rates below 0.1 mm/yr not normalized, weight wn) and in m/yr (weight wu); MFD rows per bin up to mtop where
    `norm` (the target when None) is positive, normalized by norm (weight wmfd), counting the sources of mask: with
    norm the regional fit, a bin whose target is zero keeps its row and holds the system at zero; with `smooth`, rows on the second
    difference of the summed rate over the target in adjacent bins (weight smooth); the water level xmin a b = 1 GR
    carrying the share wl of the on-fault moment, split within each bin by the lowest subsection rate of each source.
    """
    n, k = S.shape
    bud = np.asarray(bud, float)
    mw = np.array([q["mw"] for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    nrm = np.where(bud >= 0.1, bud, 1.0)
    Gn = sparse.diags(U["wn"] / nrm) @ S
    Gu = S * (U["wu"] * 1e-3)
    norm = target if norm is None else np.asarray(norm, float)
    tb = np.where((norm > 0) & (MB <= U["mtop"] + 1e-6))[0]
    ok = np.isin(kb, tb) & (np.ones(k, bool) if mask is None else np.asarray(mask, bool))
    Mr = sparse.csr_matrix((ok.astype(float), (np.searchsorted(tb, kb).clip(0, len(tb) - 1), np.arange(k))), shape=(len(tb), k))
    Mr = sparse.diags(U["wmfd"] / norm[tb]) @ Mr
    blocks, ds = [Gn, Gu, Mr], [U["wn"] * bud / nrm, U["wu"] * 1e-3 * bud, U["wmfd"] * target[tb] / norm[tb]]
    if smooth > 0 and len(tb) > 2:
        Q = sparse.diags(1.0 / norm[tb]) @ sparse.csr_matrix((ok.astype(float), (np.searchsorted(tb, kb).clip(0, len(tb) - 1), np.arange(k))), shape=(len(tb), k))
        D2 = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(len(tb) - 2, len(tb)))
        blocks.append((D2 @ Q) * smooth)
        ds.append(np.zeros(len(tb) - 2))
    G = sparse.vstack(blocks).tocsc()
    d = np.concatenate(ds)
    mo = F.MU * (np.asarray(ua, float) * 1e6 * bud * 1e-3).sum()
    ub = np.unique(kb)
    g = 10 ** (-1.0 * MB[ub])
    g *= U["wl"] * mo / (g * F.m0(MB[ub])).sum()
    smin = np.array([bud[list(q["members"])].min() for q in src])
    xmin = np.zeros(k)
    for b_, rr in zip(ub, g):
        m = kb == b_
        xmin[m] = rr * smin[m] / smin[m].sum() if smin[m].sum() > 0 else rr / m.sum()
    return G, d - G @ xmin, xmin, kb


@njit(parallel=True)
def _sa(val, idx, ptr, d, amp, runs, iters, t0, seed):
    n, k = len(ptr) - 1, len(d)
    X = np.zeros((runs, n))
    E = np.zeros(runs)
    for r in prange(runs):
        np.random.seed(seed + r)
        x = np.zeros(n)
        res = -d.copy()
        e = 0.0
        for i in range(k):
            e += res[i] * res[i]
        for it in range(iters):
            j = np.random.randint(n)
            dl = amp[j] * 10.0 ** (-3.0 + 4.0 * np.random.random())
            if np.random.random() < 0.5:
                dl = -dl
            if x[j] + dl < 0.0:
                dl = -x[j]
            if dl == 0.0:
                continue
            gr, gg = 0.0, 0.0
            for q in range(ptr[j], ptr[j + 1]):
                gr += val[q] * res[idx[q]]
                gg += val[q] * val[q]
            de = 2.0 * dl * gr + dl * dl * gg
            if de < 0.0 or np.random.random() < np.exp(-de * (it + 1) / t0):
                x[j] += dl
                for q in range(ptr[j], ptr[j + 1]):
                    res[idx[q]] += dl * val[q]
                e += de
        X[r] = x
        E[r] = e
    return X, E


def anneal(G, d, xmin, kb, runs=None, iters=None, t0=None, seed=None):
    """UCERF3's solver on the system of `system`: simulated annealing from a zero start, one rupture moved per step by
    a multiple (1e-3 to 10, log-uniform, either sign) of its scale (100 times its water level), accepted when the
    energy falls or with probability exp(-dE / T), T = t0 / step (fast cooling); `runs` independent runs (seeds
    seed, seed + 1, ...) averaged. Returns the rates per bin of the mean, the mean solution and a record (energy of
    the mean, energies per run, share of sources above the water level per run and in the mean)."""
    A = U.get("anneal", {})
    runs, iters, t0, seed = (A.get("runs", 10) if runs is None else runs, int(A.get("iters", 5e7) if iters is None else iters),
                             A.get("t0", 1.0) if t0 is None else t0, A.get("seed", 0) if seed is None else seed)
    Gc = sparse.csc_matrix(G)
    amp = np.where(xmin > 0, 100.0 * xmin, 100.0 * xmin[xmin > 0].min() if (xmin > 0).any() else 1e-6)
    X, E = _sa(Gc.data, Gc.indices, Gc.indptr, np.asarray(d, float), amp, int(runs), iters, float(t0), int(seed))
    xm = X.mean(axis=0)
    em = float(((G @ xm - d) ** 2).sum())
    x = xm + xmin
    rate = np.zeros((len(x), NB))
    rate[np.arange(len(x)), kb.clip(0, NB - 1)] = x
    above = (X > 1e-12).mean(axis=1)
    return rate, x, dict(energy=em, energies=E, status=0, solver=f"anneal{runs}", above=above, above_mean=float((xm > 1e-12).mean()), X=X)


def solve(G, d, xmin, kb):
    """Exact bounded least squares (x' >= 0): the source rates per bin (sources, NB) and the solution. When the
    active-set solver fails on an ill-conditioned free set (a LinAlgError inside its least squares) it is run again
    with a ridge of 1e-6 on every rate (rows eps I), which conditions the system and leaves the solution within a
    per cent (reported as `solver`)."""
    try:
        r, solver = lsq_linear(G.toarray(), d, bounds=(0, np.inf), method="bvls", max_iter=20000, verbose=0), "bvls"
    except np.linalg.LinAlgError:
        Ge = sparse.vstack([G, sparse.identity(G.shape[1]) * 1e-6]).tocsc()
        r, solver = lsq_linear(Ge.toarray(), np.r_[d, np.zeros(G.shape[1])], bounds=(0, np.inf), method="bvls", max_iter=20000, verbose=0), "bvls_ridge"
    x = r.x + xmin
    rate = np.zeros((len(x), NB))
    rate[np.arange(len(x)), kb.clip(0, NB - 1)] = x
    return rate, x, dict(energy=float(2 * r.cost), status=int(r.status), solver=solver)


def share(shares=None):
    """The SHERIFS on-fault share of the regional MFD per bin (a table at Mw 4, 4.5, ..., 8, then 1; the run's bg_shares)."""
    return np.interp(MB, [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 10], list(SH["bg_shares"] if shares is None else shares) + [1.0])


def target(fit, oth=None):
    """Incremental target per bin on MB and the normalization of its rows: the regional fit (rates on C.CENTRES) times
    the on-fault share, normalized by itself (`share`, run 14); or the fit minus the other single faults of the region,
    the faults of the system carrying all of it, normalized by the fit (`files`), so a bin the other faults already
    fill keeps a row that holds the system at zero."""
    inc = np.zeros(NB)
    k = np.rint((C.CENTRES - F.MMIN) / F.DM).astype(int)
    ok = (k >= 0) & (k < NB)
    inc[k[ok]] = np.asarray(fit)[ok]
    if U.get("target", "share") == "files":
        return (inc if oth is None else np.clip(inc - np.asarray(oth), 0, None)), inc
    tg = np.clip(inc * share(), 0, None)
    return tg, tg


def collect(s, src, rate, S, x, bud, ua):
    """Per trace: its rate (the whole trace and its floating runs), the whole-fault scenarios of the paths (members,
    rates summed over the paths with the same traces) and the slip left (share of the budget, by subsection area)."""
    fr = np.zeros((len(s), NB))
    mem, sr = [], {}
    for q, r in zip(src, rate):
        if len(q["faults"]) == 1:
            fr[q["faults"][0]] += r
        else:
            key = min(tuple(q["faults"]), tuple(q["faults"])[::-1])
            if key not in sr:
                mem.append(key)
                sr[key] = np.zeros(NB)
            sr[key] += r
    rel = np.asarray(S @ x).ravel()
    sub_f = np.zeros(S.shape[0], int)
    for q in src:
        if q.get("whole"):
            sub_f[list(q["members"])] = q["faults"][0]
    left = np.zeros(len(s))
    for i in range(len(s)):
        m = sub_f == i
        b, u = (bud[m] * ua[m]).sum(), (rel[m] * ua[m]).sum()
        left[i] = max(1 - u / b, 0.0) if b > 0 else 0.0
    return fr, mem, np.array([sr[k] for k in mem]) if mem else np.zeros((0, NB)), left


def branch(out, key, s, z, psi, scl, b, fit, log=None, jump=None, coulomb=True, oth=None, extra=None, tag=""):
    """One branch of the inversion (reused from out/u3 when solved before), in the form of multifault.branch: the
    trace rates, the whole-fault scenarios of the paths with their rates, the slip left and the budget per trace.
    `extra`: single faults of the region outside the system as members behind the traces (cr-16), each with its
    whole-trace and floating-run sources, no path, budget psi times its slip rate, counted in the MFD rows against the
    regional fit as the one target (`oth` then None); their rates and slip left come back apart. The MFD rows run from the
    first bin the sources reach (below it the background keeps the fit, decision 17); with `moment_fix: apply` every
    budget is scaled by the implied coupling coefficient, the moment of the target rows over the moment of the budget
    (field_2014 p. 1149, "Apply Implied Coupling Coefficient"; decision 20). `tag` names the fit of the target when it
    is not the full one. Returns also the linked sources path by path (subsections, magnitude, rate) and the
    subsection end points in lon/lat for the files (decision 19)."""
    from . import multifault as MF
    from . import rupset as RS
    jump = M["jump"] if jump is None else jump
    mode = U["paths"]
    n, nx = len(s), 0 if extra is None else len(extra)
    name = f"U3_z{z:g}_psi{psi:g}_{scl}" + ("" if mode == "file" else f"_{mode}_j{jump:g}{'c' if coulomb else 'n'}") + (f"_x{nx}" if nx else "") + tag
    w = out / "u3"
    w.mkdir(parents=True, exist_ok=True)
    pk = (mode, tuple(s.fid), jump, coulomb)
    if pk not in _PATHS:
        _PATHS[pk] = {"rules": rule_paths, "scenarios": scenario_paths}[mode](s, jump, coulomb) if mode != "file" else paths()
    sub, pth = _PATHS[pk]
    sub = sub.copy()
    s2, bud2 = MF.members(s, extra, psi)
    if nx:
        s2["cls"] = s.cls[0]
        sub = pd.concat([sub, RS.subsections(s2.iloc[n:])[["fault", "k", "L"]]], ignore_index=True)
    tg, nm = target(fit, oth)
    cap = C.class_mmax()[s.cls[0]] if M["cap"] else (min(float(MB[nm > 0].max()), U["mtop"]) if U.get("cap_fit") else None)
    src, A = sources(s2, sub, pth, z, scl, cap=cap)
    fa = sub.fault.to_numpy()
    bud = bud2[fa]
    kb0 = np.rint((np.array([q["mw"] for q in src]) - F.MMIN) / F.DM).astype(int)
    reach = np.bincount(kb0, minlength=NB) > 0
    tg = np.where(reach, tg, 0.0)
    mo_b = F.MU * (A * 1e6 * bud * 1e-3).sum()
    c = float((tg * F.m0(MB)).sum() / mo_b)
    if U.get("moment_fix") == "apply":
        bud = bud * c
    # every source of the system counts against the regional target (the two traces north of 38° S included: a source
    # left out of the MFD rows is a free outlet for the slip rows and piles rate into one bin, found 27 Nov)
    mask = np.ones(len(src), bool)
    S = slipmat(src, len(sub))
    f = w / f"{name}.npz"
    stg = json.dumps({k: U.get(k) for k in ("min_subs", "wn", "wu", "wmfd", "wl", "mtop", "cap_fit", "target", "smooth", "solver", "anneal", "moment_fix")} | {"cap": M["cap"]}, sort_keys=True)
    if f.exists():
        zf = np.load(f)
        if "settings" in zf.files and str(zf["settings"]) != stg:
            raise ValueError(f"{f.name}: the saved solution was made with other settings than the run's")
        x = zf["x"]
        rate = np.zeros((len(src), NB))
        kb = np.rint((np.array([q["mw"] for q in src]) - F.MMIN) / F.DM).astype(int)
        rate[np.arange(len(x)), kb.clip(0, NB - 1)] = x
    else:
        G, d, xmin, kb = system(src, S, A, bud, tg, mask, smooth=float(U.get("smooth", 0.0)), norm=nm)
        rate, x, st = (anneal if U.get("solver", "bvls") == "anneal" else solve)(G, d, xmin, kb)
        np.savez_compressed(f, x=x, energy=st["energy"], status=st["status"], solver=st["solver"], settings=stg,
                            **({"energies": st["energies"], "above": st["above"], "X": st["X"]} if "X" in st else {}))
        if log:
            with open(log, "a") as lg:
                print(name, len(src), "sources", "energy %.4g status %d solver %s" % (st["energy"], st["status"], st["solver"]), file=lg)
    fr, mem, sr, left = collect(s2, src, rate, S, x, bud2[fa], A)
    left_c = collect(s2, src, rate, S, x, bud, A)[3]
    lk = [i for i, q in enumerate(src) if len(q["faults"]) > 1]
    paths_ = dict(subs=[src[i]["members"] for i in lk], faults=[src[i]["faults"] for i in lk], mw=np.array([src[i]["mw"] for i in lk]), rate=x[lk])
    np.savez_compressed(w / f"{name}_paths.npz", subs=np.concatenate([np.asarray(q, int) for q in paths_["subs"]]) if lk else np.zeros(0, int),
                        offsets=np.cumsum([0] + [len(q) for q in paths_["subs"]]), mw=paths_["mw"], rate=paths_["rate"])
    nm_ = len(sub) - (len(RS.subsections(s2.iloc[n:])) if nx else 0)
    from_utm = Transformer.from_crs("EPSG:32719", "EPSG:4326", always_xy=True).transform
    sub_ll = [[from_utm(r.x0, r.y0), from_utm(r.x1, r.y1)] for r in RS.subsections(s2.iloc[:n]).itertuples()]
    assert len(sub_ll) == nm_
    out = dict(name=name, key=key, z=z, psi=psi, scl=scl, jump=jump, coulomb=coulomb, fault_rates=fr[:n], members=mem, scenario_rates=sr,
               slip_left=left[:n], slip_left_c=left_c[:n], budget=bud2[:n], coupling=c, mmin_fill=float(MB[reach].min()), n_sources=len(src), n_paths=len(pth),
               paths=paths_, sub=sub.iloc[:nm_][["fault", "k", "L"]].reset_index(drop=True), sub_ll=sub_ll)
    if nx:
        out.update(extra_fid=extra.fid.to_numpy(), extra_rates=fr[n:], extra_left=left[n:], extra_left_c=left_c[n:], extra_budget=bud2[n:])
    return out
