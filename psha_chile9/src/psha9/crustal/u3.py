"""The UCERF3 grand-inversion form on the Liquiñe–Ofqui system (D-CR-18; Page et al. 2014, characteristic branch).

Units are the 5 km subsections of the traces; sources are every whole trace (one source at its Mmax), every floating
run of min_subs or more subsections of a trace (one magnitude), and every subsection path of the rule set (the UCERF3
path rules at the jump distance, no negative Coulomb change at a jump), one magnitude each from its area by the
scaling law of the branch. Rows (page_2014 Table 1, p. 1183): the slip rate of every subsection, normalized by its
rate (weight wn; by sr_min where the rate is below it, page_2014 eq. 1) and in m/yr (weight wu), each source slipping
M0 / (mu A) on its subsections; the regional MFD per 0.1 bin, from the first bin min_reach sources reach up to the
class Mmax of the region, the fit of the region (weight wmfd); a water level (share wl of the on-fault moment on a b = 1 GR, p. 1184). Every budget is scaled by the
implied coupling coefficient (field_2014 p. 1149); without it (a tornado row) the budget is psi times the slip rate,
as in SHERIFS. Solver: simulated annealing
as UCERF3's (page_2014 pp. 1187-1188: zero start, one rupture perturbed per step, Metropolis acceptance at the
temperature 1 / step, rates kept non-negative), the mean of the runs the branch's solution (p. 1189); the size of a
perturbation is ours; a run returns the best state it passed through and its seed is fixed. For the files the floating runs go to their
trace and each path is written on its own subsections.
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
NB, MB = F.NB, C.FC
_PATHS = {}


def rule_paths(s, jump, coulomb=True):
    """Subsections and every multi-trace path by the path rules at a jump distance; with the Coulomb filter a path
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


def area_mag(A, rake, scl):
    """Mw of a rupture area (km2): Le2010 (the OpenQuake Leonard 2014 interplate relation), WC1994 (area, the
    strike-slip regression 3.98 + 1.02 log A) or HB08 (Hanks and Bakun 2008)."""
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
    trace with the longest part; dropped above cap, and where the magnitude is not at least one bin above that of
    its largest single-trace part).
    Each source: members (subsections), area (m2), faults, L (km), mw, whole (the whole trace).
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


def system(src, S, ua, bud, target, mtop, mask=None, smooth=0.0, norm=None):
    """
    The inversion system: G, d' (water level taken out), xmin, bin per source. Slip rows normalized by the subsection
    rate (by sr_min where the rate is below it, weight wn) and in m/yr (weight wu); MFD rows per bin up to mtop where
    `norm` (the target when None) is positive, normalized by norm (weight wmfd), counting the sources of mask: with
    norm the regional fit, a bin whose target is zero keeps its row and holds the system at zero; with `smooth`, rows on the second
    difference of the summed rate over the target in adjacent bins (weight smooth); the water level xmin a b = 1 GR
    carrying the share wl of the on-fault moment, split within each bin by the lowest subsection rate of each source.
    """
    n, k = S.shape
    bud = np.asarray(bud, float)
    mw = np.array([q["mw"] for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    nrm = np.maximum(bud, U["sr_min"])
    Gn = sparse.diags(U["wn"] / nrm) @ S
    Gu = S * (U["wu"] * 1e-3)
    norm = target if norm is None else np.asarray(norm, float)
    tb = np.where((norm > 0) & (MB <= mtop + 1e-6))[0]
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
    L = 100000
    for r in prange(runs):
        np.random.seed(seed + r)
        x = np.zeros(n)
        res = -d.copy()
        e = 0.0
        for i in range(k):
            e += res[i] * res[i]
        # the best state: x less the nj moves made since it (jj, jd), or the copy xb once they are more than L
        xb = np.zeros(n)
        jj = np.zeros(L, np.int64)
        jd = np.zeros(L)
        eb, nj, snap = e, 0, False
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
                if e < eb:
                    eb, nj, snap = e, 0, False
                elif not snap:
                    if nj < L:
                        jj[nj], jd[nj] = j, dl
                        nj += 1
                    else:
                        xb[:] = x
                        xb[j] -= dl
                        for q in range(nj):
                            xb[jj[q]] -= jd[q]
                        snap = True
        if not snap:
            xb[:] = x
            for q in range(nj):
                xb[jj[q]] -= jd[q]
        X[r] = np.maximum(xb, 0.0)
        E[r] = eb
    return X, E


def anneal(G, d, xmin, kb, runs=None, iters=None, t0=None, seed=None):
    """Simulated annealing on the system of `system`: from a zero start, one rupture moved per step by a multiple
    (1e-3 to 10, log-uniform, either sign) of its scale (100 times its water level), accepted when the energy falls
    or with probability exp(-dE / T), T = t0 / step; `runs` independent runs (seeds seed, seed + 1, ..., so a solve
    repeats), each returning the state of lowest energy it passed through (Pablo, 15 Dec), averaged.
    Returns the rates per bin of the mean, the mean solution and a record (energy of the mean, energies per run, share
    of sources above the water level per run and in the mean)."""
    A = U["anneal"]
    runs, iters, t0, seed = (A["runs"] if runs is None else runs, int(A["iters"] if iters is None else iters),
                             A["t0"] if t0 is None else t0, A["seed"] if seed is None else seed)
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
    """Exact bounded least squares (x' >= 0), the reference of the tests: the source rates per bin (sources, NB) and
    the solution. When the active-set solver fails on an ill-conditioned free set it is run again with a ridge of
    1e-6 on every rate (reported as `solver`)."""
    try:
        r, solver = lsq_linear(G.toarray(), d, bounds=(0, np.inf), method="bvls", max_iter=20000, verbose=0), "bvls"
    except np.linalg.LinAlgError:
        Ge = sparse.vstack([G, sparse.identity(G.shape[1]) * 1e-6]).tocsc()
        r, solver = lsq_linear(Ge.toarray(), np.r_[d, np.zeros(G.shape[1])], bounds=(0, np.inf), method="bvls", max_iter=20000, verbose=0), "bvls_ridge"
    x = r.x + xmin
    rate = np.zeros((len(x), NB))
    rate[np.arange(len(x)), kb.clip(0, NB - 1)] = x
    return rate, x, dict(energy=float(2 * r.cost), status=int(r.status), solver=solver)


def first_bin(kb):
    """The bins that carry a target row, from the bins of the sources: every bin with a source, from the first one
    that at least `min_reach` sources reach (a row that a handful of sources must fill alone is missed)."""
    n = np.bincount(kb, minlength=NB)[:NB]
    return (n > 0) & (np.arange(NB) >= np.flatnonzero(n >= U["min_reach"])[0])


def target(fit, oth=None):
    """Incremental target per bin on MB, the regional fit (rates on C.CENTRES) less `oth` when given, and the
    normalization of its rows, the fit: a bin with a zero target keeps a row that holds the system at zero."""
    inc = np.zeros(NB)
    k = np.rint((C.CENTRES - F.MMIN) / F.DM).astype(int)
    ok = (k >= 0) & (k < NB)
    inc[k[ok]] = np.asarray(fit)[ok]
    return (inc if oth is None else np.clip(inc - np.asarray(oth), 0, None)), inc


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


def branch(out, key, s, z, psi, scl, fit, extra, log=None, jump=None, coulomb=True, implied=True, mrow=None):
    """
    One branch of the inversion (reused from out/u3 when solved before), in the form of multifault.branch.

    The members are the traces of the system and, behind them, the single faults of the region outside it (`extra`),
    each with its whole-trace and floating-run sources and no path, all counted against the regional fit. The MFD
    rows run from the first bin at least `min_reach` sources reach (below it the background keeps the fit and the few
    sources there are held at zero; Pablo, 15 Dec) to the class Mmax of the region (the top of the inversion, D-CR-18),
    or to `mrow` when given (above it the rates are free up to the top, held by the slip rows only); no source lies
    above the top. With `implied` every budget is scaled by the implied coupling coefficient, the moment of the target rows
    over the moment of the budget; without, the budget is psi times the slip rate and the coefficient is only reported.

    Returns
    -------
    dict : the trace rates, the whole-fault scenarios of the paths with their rates, the slip left (of psi x slip
    rate, and `slip_left_c` of the budget used) and the budget per trace, the implied coupling, the first bin filled,
    the top, the linked sources path by path (subsections, magnitude, rate) and the subsection end points in
    lon / lat; the same for the extra faults under `extra_*`.
    """
    from . import multifault as MF
    from . import rupset as RS
    jump = M["jump"] if jump is None else jump
    n, nx = len(s), len(extra)
    mtop = C.unit_fit(key)["mmax_bin"]
    name = f"U3_z{z:g}_psi{psi:g}_{scl}_rules_j{jump:g}{'c' if coulomb else 'n'}_x{nx}{'' if implied else '_free'}{'' if mrow is None else f'_m{mrow:g}'}"
    w = out / "u3"
    w.mkdir(parents=True, exist_ok=True)
    pk = (tuple(s.fid), jump, coulomb)
    if pk not in _PATHS:
        _PATHS[pk] = rule_paths(s, jump, coulomb)
    sub, pth = _PATHS[pk]
    s2, bud2 = MF.members(s, extra, psi)
    msub, xsub = RS.subsections(s2.iloc[:n]), RS.subsections(s2.iloc[n:])
    sub = pd.concat([sub, xsub[["fault", "k", "L"]]], ignore_index=True)
    tg, nm = target(fit)
    src, A = sources(s2, sub, pth, z, scl, cap=mtop)
    fa = sub.fault.to_numpy()
    kb = np.rint((np.array([q["mw"] for q in src]) - F.MMIN) / F.DM).astype(int)
    assert MB[kb].max() <= mtop + 1e-6, (name, MB[kb].max(), mtop)
    reach = first_bin(kb)
    tg = np.where(reach, tg, 0.0)
    c = float((tg * F.m0(MB)).sum() / (F.MU * (A * 1e6 * bud2[fa] * 1e-3).sum()))
    bud = bud2[fa] * (c if implied else 1.0)
    S = slipmat(src, len(sub))
    f = w / f"{name}.npz"
    stg = json.dumps({**U, "mtop": mtop, "implied": implied, "mrow": mrow}, sort_keys=True)
    if f.exists():
        zf = np.load(f)
        if str(zf["settings"]) != stg:
            raise ValueError(f"{f.name}: the saved solution was made with other settings than the run's")
        x = zf["x"]
    else:
        G, d, xmin, _ = system(src, S, A, bud, tg, mtop if mrow is None else mrow, norm=nm)
        _, x, st = anneal(G, d, xmin, kb)
        np.savez_compressed(f, x=x, energy=st["energy"], status=st["status"], solver=st["solver"], settings=stg,
                            energies=st["energies"], above=st["above"], X=st["X"])
        if log:
            with open(log, "a") as lg:
                print(name, len(src), "sources", "energy %.4g status %d solver %s" % (st["energy"], st["status"], st["solver"]), file=lg)
    rate = np.zeros((len(src), NB))
    rate[np.arange(len(x)), kb.clip(0, NB - 1)] = x
    fr, mem, sr, left = collect(s2, src, rate, S, x, bud2[fa], A)
    left_c = collect(s2, src, rate, S, x, bud, A)[3]
    lk = [i for i, q in enumerate(src) if len(q["faults"]) > 1]
    paths = dict(subs=[src[i]["members"] for i in lk], faults=[src[i]["faults"] for i in lk], mw=np.array([src[i]["mw"] for i in lk]), rate=x[lk])
    np.savez_compressed(w / f"{name}_paths.npz", subs=np.concatenate([np.asarray(q, int) for q in paths["subs"]]) if lk else np.zeros(0, int),
                        offsets=np.cumsum([0] + [len(q) for q in paths["subs"]]), mw=paths["mw"], rate=paths["rate"])
    back = Transformer.from_crs("EPSG:32719", "EPSG:4326", always_xy=True).transform
    sub_ll = [[back(r.x0, r.y0), back(r.x1, r.y1)] for r in msub.itertuples()]
    nm_ = len(sub) - len(xsub)
    assert len(sub_ll) == nm_
    return dict(name=name, key=key, z=z, psi=psi, scl=scl, jump=jump, coulomb=coulomb, fault_rates=fr[:n], members=mem, scenario_rates=sr,
                slip_left=left[:n], slip_left_c=left_c[:n], budget=bud2[:n], coupling=c, implied=implied, mmin_fill=float(MB[reach].min()), mtop=mtop,
                n_sources=len(src), n_paths=len(pth),
                paths=paths, sub=sub.iloc[:nm_][["fault", "k", "L"]].reset_index(drop=True), sub_ll=sub_ll,
                extra_fid=extra.fid.to_numpy(), extra_rates=fr[n:], extra_left=left[n:], extra_left_c=left_c[n:], extra_budget=bud2[n:])
