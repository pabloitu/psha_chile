"""Rupture set of a linked system by the UCERF3 plausibility rules (Milner et al. 2013, Appendix T, Table T1) on
fault subsections, reduced to whole-fault scenarios.

Traces are cut into subsections of sub_km (the subsection is a resolution for the path rules only, so every
thickness shares one connectivity). A rupture is a path of subsections: along one trace a contiguous run in one
direction; between traces a jump from the subsection where the two traces are closest (within the jump distance)
onto the closest subsection of the next trace, from where the run continues in one of its two directions; each
trace at most once; at least min_subs subsections of each trace; only main traces link. Filters: azimuth change at
a jump <= az_junction; azimuth change from the first to the last subsection <= az_total; cumulative azimuth change
along the path <= az_cum; cumulative rake change <= rake_cum. For a sinistral trace joining a dextral one the
azimuth is reversed (Appendix T, p. 3). Azimuths are those of single subsections, not of the midpoints of two.
Strict rule: a linked rupture is kept only if it uses every member trace entirely; kept ruptures are merged to
whole-fault scenarios (the set of member traces).
"""
import math

import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely.geometry import LineString
from shapely.ops import transform

from . import common as C

P = C.CFG["multifault"]["paths"]
TO = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform


def adiff(a, b):
    return (b - a + 180.0) % 360.0 - 180.0


def subsections(s):
    """
    Subsections of every trace: the trace (UTM 19S) cut into n = max(1, round(L / sub_km)) equal pieces.

    Returns
    -------
    DataFrame
        fault (index in s), k (position along the trace), x0, y0, x1, y1 (UTM m), az (azimuth of the piece,
        degrees), L (km), geom (LineString in UTM).
    """
    rows = []
    for i, q in s.iterrows():
        g = transform(TO, LineString(q.trace))
        n = max(1, int(round(g.length / 1e3 / P["sub_km"])))
        br = np.linspace(0, g.length, n + 1)
        for k in range(n):
            a, b = g.interpolate(br[k]), g.interpolate(br[k + 1])
            pts = [a] + [g.interpolate(d) for d in np.linspace(br[k], br[k + 1], 8)[1:-1]] + [b]
            piece = LineString([(p.x, p.y) for p in pts])
            az = (math.degrees(math.atan2(b.x - a.x, b.y - a.y))) % 360.0
            rows.append(dict(fault=i, k=k, x0=a.x, y0=a.y, x1=b.x, y1=b.y, az=az, L=piece.length / 1e3, geom=piece))
    return pd.DataFrame(rows)


def jumps(s, sub, main, jump):
    """Closest subsection pair of every pair of main traces within the jump distance: (i, j) -> (subsection on i,
    subsection on j, distance km), both directions."""
    g = {i: transform(TO, LineString(s.trace[i])) for i in s.index}
    out = {}
    idx = {i: sub.index[sub.fault == i].to_numpy() for i in s.index}
    for a in s.index:
        for b in s.index:
            if a >= b or not (main[a] and main[b]):
                continue
            if g[a].distance(g[b]) / 1e3 > jump:
                continue
            best = None
            for ia in idx[a]:
                for ib in idx[b]:
                    dd = sub.geom[ia].distance(sub.geom[ib]) / 1e3
                    if best is None or dd < best[2]:
                        best = (ia, ib, dd)
            out[(a, b)] = best
            out[(b, a)] = (best[1], best[0], best[2])
    return out


def runs(sub, fault, start, direction):
    """Subsection indices of a trace from `start` in `direction` (+1 toward larger k, -1 toward smaller)."""
    idx = sub[sub.fault == fault].sort_values("k").index.to_numpy()
    k0 = int(np.where(idx == start)[0][0])
    return idx[k0:] if direction > 0 else idx[k0::-1]


def az_of(sub, idx, direction):
    return (sub.az[idx] + (0.0 if direction > 0 else 180.0)) % 360.0


def ruptures(s, jump):
    """
    Every multi-trace rupture (2+ traces) allowed by the rules at a jump distance (km).

    Returns
    -------
    list of dict
        faults (tuple, in path order), subs (tuple of subsection indices along the path), full (every member used
        entirely), L (km), az_total, az_cum, rake_cum.
    sub : DataFrame of subsections.
    """
    sub = subsections(s)
    main = pd.Series(s.main.to_numpy(bool), index=s.index)
    jp = jumps(s, sub, main, jump)
    nb = {}
    for (a, b), v in jp.items():
        nb.setdefault(a, []).append((b, v))
    nsub = sub.groupby("fault").size()
    rake = s.rake.to_dict()
    sin = {i: abs(adiff(0.0, r)) <= 45.0 for i, r in rake.items()}
    ms = P["min_subs"]
    out = []

    def walk(faults, subs, az_first, az_last, cum, rk, last_full):
        i = faults[-1]
        for j, (ia, ib, d) in nb.get(i, []):
            if j in faults or subs[-1] != ia:
                continue
            for direction in (1, -1):
                run = runs(sub, j, ib, direction)
                if len(run) < ms:
                    continue
                az_j = az_of(sub, run[0], direction)
                if sin[i] != sin[j]:
                    az_j = (az_j + 180.0) % 360.0
                dj = abs(adiff(az_last, az_j))
                if dj > P["az_junction"]:
                    continue
                azs = [az_of(sub, r, direction) for r in run]
                inner = sum(abs(adiff(azs[t], azs[t + 1])) for t in range(len(azs) - 1))
                c2 = cum + dj + inner
                r2 = rk + abs(adiff(rake[i], rake[j]))
                if c2 > P["az_cum"] or r2 > P["rake_cum"]:
                    continue
                for stop in range(ms, len(run) + 1):
                    part = run[:stop]
                    az_end = az_of(sub, part[-1], direction)
                    if abs(adiff(az_first, az_end)) > P["az_total"]:
                        continue
                    full = last_full and stop == nsub[j]
                    f2, s2 = faults + [j], subs + list(part)
                    out.append(dict(faults=tuple(f2), subs=tuple(s2), full=full, L=float(sub.L[list(s2)].sum()),
                                    az_total=abs(adiff(az_first, az_end)), az_cum=c2, rake_cum=r2))
                    walk(f2, s2, az_first, az_end, c2, r2, full)

    for i in s.index:
        if not main[i]:
            continue
        idx = sub.index[sub.fault == i].to_numpy()
        for direction in (1, -1):
            for start in idx:
                run = runs(sub, i, start, direction)
                if len(run) < ms:
                    continue
                for stop in range(ms, len(run) + 1):
                    part = run[:stop]
                    az0, az1 = az_of(sub, part[0], direction), az_of(sub, part[-1], direction)
                    azs = [az_of(sub, r, direction) for r in part]
                    inner = sum(abs(adiff(azs[t], azs[t + 1])) for t in range(len(azs) - 1))
                    full = stop == nsub[i] and len(part) == nsub[i]
                    walk([i], list(part), az0, az1, inner, 0.0, full)
    uniq = {}
    for r in out:
        uniq.setdefault((r["faults"], r["subs"]), r)
    return list(uniq.values()), sub


def scenarios(rups):
    """Whole-fault scenarios of the strict ruptures: the unique sets of member traces, each with its longest path,
    as tuples of trace indices in path order."""
    best = {}
    for r in rups:
        if not r["full"]:
            continue
        k = frozenset(r["faults"])
        if k not in best or r["L"] > best[k]["L"]:
            best[k] = r
    return [tuple(r["faults"]) for r in best.values()]
