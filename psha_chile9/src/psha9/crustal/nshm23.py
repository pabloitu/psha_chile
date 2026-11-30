"""NSHM23 rupture plausibility (the "Coulomb" model, weight 1 in NSHM23; Milner et al. 2022; settings of OpenSHA
RuptureSets.CoulombRupSetConfig, commit a0bba0d) on our Liquine-Ofqui path set.

Paths: rupset.ruptures (closest-subsection jumps up to 15 km, at least 2 subsections per fault) with the UCERF3 azimuth
limits off and the cumulative rake limit at 360 deg, as in the NSHM23 config. Filters, each as in OpenSHA:
- adaptive connections: every jump up to 6 km; a longer one (to 15 km) only from a subsection without a shorter kept
  jump (AdaptiveClusterConnectionStrategy, r0 6 km, one per subsection);
- no indirect paths: no path through a fault when a direct, shorter connection skips it (DirectPathPlausibilityFilter);
- jump distance: product over the jumps of exp(-d / 3 km) >= 0.001 (Shaw07JumpDistProb);
- slip rate: at each jump, the mean slip rate of the fault jumped to over the best alternative (continuing on the
  fault, or other jumps up to d + 2 km), only at jumps that precede an increase; product >= 0.05 (RelativeSlipRateProb);
- net Coulomb: share of positive patch-to-patch interactions among all subsections of the path > 0.75
  (NetRuptureCoulombFilter);
- path Coulomb, grown subsection by subsection from a nucleation fault; passes if any nucleation fault passes both:
  ratio of the summed Coulomb change on each added subsection to the sum of its two highest contributions, product
  >= 0.5 (CoulombSectRatioProb, N 2); Coulomb change from the rupture so far over the best alternative addition,
  product >= 0.01 (RelativeCoulombProb, no negative).
Simplifications: the jump points are our closest subsections, not OpenSHA's "plausible" connection points chosen by
the same filters, and the "favourable jump" option is not used; the self-stiffness cap is not applied; the slip-rate
filter passes if either direction passes."""
import numpy as np

import harness as H

# settings
ADAPT_KM, R0_KM, PJUMP = 6.0, 3.0, 0.001
PSLIP, FPOS, PRATIO, PREL = 0.05, 0.75, 0.5, 0.01
STIFF = "coulomb_stiffness.npz"


def connections(sl, sub):
    """Allowed connections {(a, b): (sub on a, sub on b, km)} after the adaptive rule."""
    main = (sl.sr >= H.RS.MIN_SR).to_numpy() if H.RS.MIN_SR > 0 else np.ones(len(sl), bool)
    jp = H.RS.jumps(sl, sub, dict(enumerate(main)))
    keep = set()
    for a in range(len(sl)):
        js = sorted([(v[2], v[0], b) for (f, b), v in jp.items() if f == a])
        n = {}
        for d, ia, b in js:
            if d <= ADAPT_KM or n.get(ia, 0) < 1:
                n[ia] = n.get(ia, 0) + 1
                keep |= {(a, b), (b, a)}
    return {k: v for k, v in jp.items() if k in keep}


def filters(r, fa, cj, S, NP, NT, sr):
    """Pass/fail of each NSHM23 filter for one path; returns a dict of booleans."""
    u = np.asarray(r["subs"])
    f = list(r["faults"])
    cl = np.split(u, np.flatnonzero(np.diff(fa[u]) != 0) + 1)
    out = dict(adaptive=all((f[k - 1], f[k]) in cj for k in range(1, len(f))))
    if not out["adaptive"]:
        return out
    d = [cj[(f[k - 1], f[k])][2] for k in range(1, len(f))]
    out["indirect"] = not any((f[i], f[j]) in cj and cj[(f[i], f[j])][2] < sum(d[i:j])
                              for i in range(len(f)) for j in range(i + 2, len(f)))
    out["jump"] = float(np.prod(np.exp(-np.array(d) / R0_KM))) >= PJUMP
    ok = False
    for o in (1, -1):
        ff, cc = f[::o], cl[::o]
        v = [sr[c].mean() for c in cc]
        skip, m = set(), len(cc) - 1
        while m > 0 and v[m - 1] >= v[m]:
            skip.add(m)
            m -= 1
        p = 1.0
        for k in range(1, len(cc)):
            if k in skip:
                continue
            ia, dk = cc[k - 1][-1], d[::o][k - 1]
            alt = [sr[w].mean() for w in [np.flatnonzero(fa == ff[k - 1])] if len(set(w) - set(cc[k - 1])) and ia not in (w[0], w[-1])]
            alt += [sr[fa == g].mean() for (a, g), q in cj.items() if a == ff[k - 1] and q[0] == ia and g not in ff and q[2] <= dk + 2]
            p *= v[k] / max([v[k]] + alt) if v[k] > 0 else 0.0
        ok |= p >= PSLIP
    out["slip"] = ok
    q = np.ix_(u, u)
    out["netcff"] = np.nansum(NP[q]) / (NT[q].sum() - NT[u, u].sum()) > FPOS
    passed = False
    for c0 in range(len(cl)):
        lo, hi = sum(len(c) for c in cl[:c0]), sum(len(c) for c in cl[:c0 + 1]) - 1
        pr, pc = 1.0, 1.0
        while (lo > 0 or hi < len(u) - 1) and (pr >= PRATIO and pc >= PREL):
            cur = u[lo:hi + 1]
            adds = [(u[lo - 1], u[lo]) for _ in [0] if lo > 0] + [(u[hi + 1], u[hi]) for _ in [0] if hi < len(u) - 1]
            for rcv, frm in adds:
                x = S[rcv, cur]
                top = np.sort(x)[-2:].sum()
                pr *= min(1.0, max(0.0, x.sum() / abs(top))) if top != 0 else 0.0
                my = x.sum()
                alt = []
                if fa[rcv] != fa[frm]:
                    w = np.flatnonzero(fa == fa[frm])
                    nxt = [s_ for s_ in w if abs(s_ - frm) == 1 and s_ not in u]
                    alt += [S[s_, cur].sum() for s_ in nxt]
                alt += [S[q_[1], cur].sum() for (a, g), q_ in cj.items() if a == fa[frm] and q_[0] == frm
                        and g not in f and g != fa[rcv]]
                pc *= 0.0 if my < 0 else (my / max([my] + alt) if my > 0 else 0.0)
            lo, hi = max(lo - 1, 0), min(hi + 1, len(u) - 1)
        if pr >= PRATIO and pc >= PREL:
            passed = True
            break
    out["pathcff"] = passed
    return out


def build(z=20.0, rule="gem_geo", u3=False):
    """Paths of the system at thickness z (UCERF3 rules if u3, else the NSHM23 path set) with the filter results.
    Returns the traces, subsections, paths and a list of filter dicts (multi-fault paths only)."""
    s0 = H.thickness(z)
    if not u3:
        H.RS.AZ_JUNCTION = H.RS.AZ_TOTAL = H.RS.AZ_CUM = 1e9
        H.RS.RAKE_CUM = 360.0
    sl, sub, rups = H.lofs_system(s0, z, 15.0, partial=True)
    H.RS.AZ_JUNCTION, H.RS.AZ_TOTAL, H.RS.AZ_CUM, H.RS.RAKE_CUM = 60.0, 60.0, 560.0, 180.0
    fa = sub.fault.to_numpy()
    K = np.load(H.HERE / STIFF)
    S = np.nan_to_num(K["mean"]) * K["npatch"][:, None]
    NP, NT = np.nan_to_num(K["npos"]), K["npair"]
    s = H.slip(s0, rule)
    sr = s[s.lofs].reset_index(drop=True).sr_used.to_numpy()[fa]
    cj = connections(sl, sub)
    res = [filters(r, fa, cj, S, NP, NT, sr) if len(r["faults"]) > 1 else None for r in rups]
    return sl, sub, rups, res


if __name__ == "__main__":
    import pandas as pd
    for u3 in (True, False):
        sl, sub, rups, res = build(u3=u3)
        t = pd.DataFrame([x for x in res if x is not None]).fillna(False)
        print("U3 paths" if u3 else "NSHM23 paths", len(t), {c: int(t[c].sum()) for c in t}, "all:", int(t.all(1).sum()))
