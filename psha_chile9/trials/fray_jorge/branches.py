"""Trial, not used by the pipeline. The tree branches at the grid maximum (Fray Jorge coast) and at La Serena, read
from the haz-05 grid datastores (GMM set fit): per level of each family's tree, the family's mean with one branch of
the level (the other levels at their tree weights), combined in rate space with the other families' means. Drawn
with the reduced tornado of hazard/figs.py; 0 is the tree mean, not a reference branch.

Writes trials/fray_jorge/branches.csv and trials/fray_jorge/<site>.png

Usage: python trials/fray_jorge/branches.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.hazard import combine as K
from psha9.hazard import figs as F
from psha9.hazard import jobs as J
from psha9.hazard import post as P

OUT = Path(__file__).parent
SITES = {"Fray Jorge coast": (-71.74, -30.63), "La Serena": (-71.24, -29.88)}
POE = J.CFG["poes"][0]


def tok(k, opts):
    return next((o for o in opts if f"_{o}_" in f"_{k}_"), None)


# level: (option of a path or None where the level does not apply, the path with that option blanked)
LEVELS = {
    "interface": {
        "geometry": (lambda k: k.split("_")[0], lambda k: "*"),
        "rate model": (lambda k: tok(k, ["seis", "geo08"]), lambda k: k.split("_")[0]),
        "(a, b)": (lambda k: tok(k, ["p05", "ml", "p95"]) if "_seis_" in k else None,
                   lambda k: "_".join("*" if x in ("p05", "ml", "p95") else x for x in k.split("_"))),
        "b per segment": (lambda k: tok(k, ["own", "shared"]) if k.startswith("seg") and "_seis_" in k else None,
                          lambda k: k.replace("_own_", "_*_").replace("_shared_", "_*_")),
        "rupture scaling": (lambda k: k.split("__")[1], lambda k: k.split("__")[0]),
    },
    "inslab": {"(a, b) percentile": (lambda k: k, lambda k: "*")},
    "crustal": {"source path": (lambda k: k, lambda k: "*")},
}
LAB = {"margin": "full margin", "seg": "seven segments", "seis": "seismic", "geo08": "moment-constrained",
       "p05": "5th", "ml": "ML", "p95": "95th", "own": "own b", "shared": "shared b", "strasser": "Strasser",
       "thingbaijam": "Thingbaijam", "allenhayes": "Allen–Hayes", "ab-p05": "5th", "ref": "ML", "ab-p95": "95th"}


def reweight(ws, opt, key, o):
    """Path weights with option o of one level: each group of paths that differ only in that level gives its whole
    weight to its members with o, in proportion to their weights; paths where the level does not apply keep theirs."""
    out = dict(ws)
    grp = {}
    for k in ws:
        if opt(k) is not None:
            grp.setdefault(key(k), []).append(k)
    for g in grp.values():
        hit = [k for k in g if opt(k) == o]
        if not hit:
            continue
        tot, th = sum(ws[k] for k in g), sum(ws[k] for k in hit)
        for k in g:
            out[k] = ws[k] * tot / th if k in hit else 0.0
    return out


def cond(r, i, wr):
    return np.einsum("r,rl->l", wr / wr.sum(), r["curves"][i, :, 0])


def main():
    rows = []
    for site, (lo, la) in SITES.items():
        c, i = next((c, int(np.argmin((s.lon - lo) ** 2 + (s.lat - la) ** 2))) for c in range(J.CFG["grid"]["chunks"])
                    for s in [J.sites(chunk=c)] if ((s.lon - lo) ** 2 + (s.lat - la) ** 2).min() < 1e-3)
        rs = {f: P.gset(P.family(f, chunk=c), "fit") for f in J.FAM}
        lv = rs["interface"]["imtls"]["PGA"]
        m = {f: P.mean(r)[i, 0] for f, r in rs.items()}
        base = {f: P.iml(m[f], lv, POE) for f in m}
        tot0 = P.iml(1 - np.exp(-sum(K.rate(x) for x in m.values())), lv, POE)
        print(f"{site}: total {tot0:.3f} g, " + ", ".join(f"{f} {v:.3f}" for f, v in base.items()))

        def add(f, axis, label, kind, curve):
            t = P.iml(1 - np.exp(-(K.rate(curve) + sum(K.rate(m[g]) for g in m if g != f))), lv, POE)
            v = P.iml(curve, lv, POE)
            rows.append(dict(site=site, family=f, axis=axis, label=label, kind=kind, family_g=v, total_g=t,
                             family_pct=100 * (v / base[f] - 1), combined_pct=100 * (t / tot0 - 1)))

        for f, r in rs.items():
            ws = {k: w for k, _, w in J.paths(f)}
            src = np.array(r["src"])
            for axis, (opt, key) in LEVELS[f].items():
                os = list(dict.fromkeys(x for x in map(opt, ws) if x is not None))
                p = np.array([sum(w for k, w in ws.items() if opt(k) == o) for o in os])
                mix = 0
                for o, po in zip(os, p / p.sum()):
                    nw = reweight(ws, opt, key, o)
                    wr = r["w"] * np.array([nw[s] / ws[s] for s in src])
                    cv = cond(r, i, wr)
                    mix = mix + po * cv
                    add(f, axis, LAB.get(o, o), "branch", cv)
                if not np.allclose(mix, m[f], rtol=1e-6, atol=1e-12):
                    raise RuntimeError(f"{site} {f} {axis}: the branches do not average to the tree mean")
                add(f, axis, "tree", "set", m[f])
            for g in dict.fromkeys(r["gmm"]):
                wr = r["w"] * np.array([x == g for x in r["gmm"]])
                add(f, "GMM-FIT", F.short(r["info"]["gmm"][r["info"]["trt"]][r["info"]["gmm_ids"][r["info"]["trt"]]
                                                                             .index(g)]), "branch", cond(r, i, wr))
            add(f, "GMM-FIT", "set", "set", m[f])
    d = pd.DataFrame(rows)
    d.round(4).to_csv(OUT / "branches.csv", index=False)
    plot(d)
    return d


def plot(d=None):
    """The reduced tornado per site, without reference labels (0 is the tree mean), at least 15 in wide."""
    d = pd.read_csv(OUT / "branches.csv") if d is None else d
    F.REF = {}
    F.apply(size=16)
    sub = F.plt.subplots
    F.plt.subplots = lambda *a, figsize=None, **k: sub(*a, figsize=(max(figsize[0], 15), figsize[1]), **k)
    for site, g in d.groupby("site", sort=False):
        F.reduced(g, site, OUT)
    F.plt.subplots = sub


if __name__ == "__main__":
    import sys
    pd.set_option("display.width", 200)
    if sys.argv[1:] == ["plot"]:
        raise SystemExit(plot())
    d = main()
    print(d[d.kind == "branch"].pivot_table(index=["family", "axis", "label"], columns="site", values="total_g",
                                            sort=False).round(2).to_string())
