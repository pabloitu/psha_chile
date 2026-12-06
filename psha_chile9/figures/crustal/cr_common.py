"""Shared pieces of the crustal figures (block C): the crustal run of config/fig.yaml read through psha9.crustal (read
only), the curves of the Liquiñe–Ofqui region per multi-fault branch cached in figures/out/cache, and the method
palettes (SHERIFS oranges, the inversion purples)."""
import pickle
import sys

import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.crustal import common as C, faults as F, join as J

sys.path.insert(0, str(P.ROOT / "figures"))
from style import BOX, box  # noqa: E402,F401

RUN = P.run("crustal")
MF, RF = C.CFG["multifault"], C.MODEL["reference"]
M = C.CENTRES
CACHE = P.ROOT / P.CFG["out"] / "cache" / f"lofs_{RUN.name}.pkl"
NAME = {"sherifs": "SHERIFS", "u3": "Inversion", "single": "Single faults"}
COL = {"sherifs": "#d95f02", "u3": "#7b3294", "single": "0.45"}
LIGHT = {"sherifs": "#fdae6b", "u3": "#c2a5cf", "single": "0.75"}
ARC = P.CLASS_COLOR["arc"]
pos = lambda r: np.where(np.asarray(r) > 0, r, np.nan)
cum = lambda v: np.cumsum(np.asarray(v)[::-1])[::-1]


def cumf(v):
    """Cumulative from the first filled bin (no plateau below it)."""
    v = np.asarray(v)
    return np.where(np.arange(v.size) >= int(np.argmax(v > 0)), cum(v), np.nan) if (v > 0).any() else cum(v)


def lofs():
    """
    The Liquiñe–Ofqui region per multi-fault branch, cached.

    Returns
    -------
    dict
        fit, obs (table-corrected rates per bin), the events of Mw >= 6.8 of the region, the single-fault model per
        shape (psi of the reference), and per method {(psi, scaling): dict(sys, linked, oth, bg, row)} for the
        reference geometry; rows of other geometries under "rows".
    """
    if CACHE.exists():
        return pickle.load(open(CACHE, "rb"))
    from psha9.crustal.figs import Run
    R = Run(RUN)
    t = pd.read_csv(R.tab / "mf_branches.csv")
    t = t[t.rates == "full"] if "rates" in t else t
    z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
    sA, rA = R.srcs["A"], R.rates["A"]
    inreg = J.unit_masks(sA)["lofs"]
    nl = int(sA.fid.isin(set(z["lofs_fid"])).sum())
    fit = R.ft[("lofs", "taper")]
    d = R.d
    w = C.weight(d, "lofs")
    ev = d[(w > 0) & (d.mw >= 6.8)].assign(w=w[(w > 0) & (d.mw >= 6.8)])[["time", "t", "lat", "lon", "mw", "w"]]
    zs = C.FM["thickness"][0]
    jb = {k: next(i for i, (p, zz, kk) in enumerate(F.BR) if p == RF["psi"] and zz == zs and kk == k) for k in F.SHAPES}
    out = dict(fit=fit, obs=J.observed(d, "lofs", R.b["lofs"], R.T)[0], te=R.te, table=R.T, events=ev, nl=nl,
               single=np.array([J.on_centres(rA[inreg][:, jb[k]].sum(axis=0)) for k in F.SHAPES]),
               mmax1=float(sA[f"mmax{zs:g}"][inreg].max()), rows={})
    ref = (t.thickness == MF["thickness"][0]) & (t.jump == MF["jump"]) & t.coulomb
    for r in t.itertuples():
        v = z[r.name]
        q = dict(sys=J.on_centres(v.sum(axis=0)), linked=J.on_centres(v[nl:].sum(axis=0)),
                 oth=J.on_centres(z[f"{r.name}_x"].sum(axis=0)), bg=J.model_bg(fit, None, "lofs", float(r.mmin_fill)), row=r._asdict())
        if ref[r.Index]:
            out.setdefault(r.method, {})[(r.psi, r.scaling)] = q
        else:
            out["rows"][r.name] = q
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    pickle.dump(out, open(CACHE, "wb"))
    return out
