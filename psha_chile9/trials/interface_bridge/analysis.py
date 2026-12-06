"""Trial, not used by the pipeline. Reads the jobs of bridge.py and writes the tables of the interface bridge between
the CSN model (T) and ours, per site, GMM set (fit, csn) or single model, IMT and return period:
- values.csv: every variant, our tree and its conditional branches;
- ladder.csv: the steps from theirs to our tree and back, in two orders;
- swaps.csv: each ingredient swapped alone, from their end and from ours, and the interaction checks;
- disagg.csv: the exceedance rate per magnitude slice of both models at the same level (their 475 yr level and
  ours), from the magnitude-slice sources.

Usage: python trials/interface_bridge/analysis.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.hazard import post as P
from psha9.hazard.figs import short

import bridge as B

TD = B.TD
POES = {475: 0.002105, 2475: 0.000404}
MSRS = ("S", "Th", "AH")


def curves(job):
    """Mean curves (sites, imts, levels) per (branch, GMM key): the sets fit and csn and each single model."""
    r = P.load(job, B.RUN)
    trt = r["info"]["trt"]
    txt = dict(zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt]))
    out = {}
    src = np.array(r["src"])
    for s in B.GMMS:
        q = P.gset(r, s)
        qs = np.array(q["src"])
        for b in dict.fromkeys(q["src"]):
            k = qs == b
            out[(b, s)] = np.einsum("r,srml->sml", q["w"][k] / q["w"][k].sum(), q["curves"][:, k])
    for g in dict.fromkeys(r["gmm"]):
        for b in dict.fromkeys(r["src"]):
            k = (src == b) & (np.array(r["gmm"]) == g)
            out[(b, short(txt[g]))] = r["curves"][:, k][:, 0]
    return r, out


def tok(k, opts):
    return next((o for o in opts if f"_{o}_" in f"_{k}_"), None)


# our tree's levels: (option of a path or None where the level does not apply, the path with that option blanked)
LEVELS = {
    "geometry": (lambda k: k.split("_")[0], lambda k: "*"),
    "rate model": (lambda k: tok(k, ["seis", "geo08"]), lambda k: k.split("_")[0]),
    "(a, b)": (lambda k: tok(k, ["p05", "ml", "p95"]) if "_seis_" in k else None,
               lambda k: "_".join("*" if x in ("p05", "ml", "p95") else x for x in k.split("_"))),
    "b per segment": (lambda k: tok(k, ["own", "shared"]) if k.startswith("seg") and "_seis_" in k else None,
                      lambda k: k.replace("_own_", "_*_").replace("_shared_", "_*_")),
    "rupture scaling": (lambda k: k.split("__")[1], lambda k: k.split("__")[0]),
}


def reweight(ws, opt, key, o):
    """Path weights with option o of one level: each group of paths that differ only in that level gives its whole
    weight to its members with o, in proportion to their weights; paths where the level does not apply keep theirs."""
    out, grp = dict(ws), {}
    for k in ws:
        if opt(k) is not None:
            grp.setdefault(key(k), []).append(k)
    for g in grp.values():
        hit = [k for k in g if opt(k) == o]
        if hit:
            tot, th = sum(ws[k] for k in g), sum(ws[k] for k in hit)
            for k in g:
                out[k] = ws[k] * tot / th if k in hit else 0.0
    return out


def mix(cs, ws):
    ws = np.asarray(ws, float)
    return sum(w * c for w, c in zip(ws / ws.sum(), cs))


def main():
    C, info = {}, {}
    for j in B.JOBS:
        if not (TD / "jobs" / j / "calc.txt").exists():
            print(f"{j}: not run yet, left out")
            continue
        r, c = curves(j)
        info[j] = r
        for (b, g), v in c.items():
            C[(j, b, g)] = v
    lv = {m: v for m, v in info["frame_t"]["imtls"].items()}
    keys = sorted({g for _, _, g in C})
    tw = info["tree"]["info"]["tree_weights"]
    # composed variants: our scaling mixture (1/3 each), our tree and its conditional branches
    for j in ("frame_o", "vs900", "trunc25", "trunc40"):
        for g in keys:
            if all((j, f"O_{m}", g) in C for m in MSRS):
                C[(j, "O_mix", g)] = mix([C[(j, f"O_{m}", g)] for m in MSRS], [1, 1, 1])
    for g in keys:
        C[("frame_t", "OT_mix", g)] = mix([C[("frame_t", f"OT_{m}", g)] for m in MSRS], [1, 1, 1])
        C[("tree", "tree", g)] = mix([C[("tree", k, g)] for k in tw], list(tw.values()))
        for a, (opt, key) in LEVELS.items():
            for o in dict.fromkeys(x for x in map(opt, tw) if x is not None):
                nw = reweight(tw, opt, key, o)
                C[("tree", f"tree | {a}: {o}", g)] = mix([C[("tree", k, g)] for k in nw], list(nw.values()))
    rows = []
    names = info["frame_t"]["names"]
    for (j, b, g), c in C.items():
        if j == "slices":
            continue
        for si, s in enumerate(names):
            for mi, m in enumerate(lv):
                for rp, p in POES.items():
                    rows.append(dict(job=j, branch=b, gmm=g, site=s, imt=m, rp=rp, g_=P.iml(c[si, mi], lv[m], p)))
    d = pd.DataFrame(rows).rename(columns={"g_": "value"})
    d.to_csv(TD / "values.csv", index=False, float_format="%.5g")
    disagg(C, info, names, lv, keys).to_csv(TD / "disagg.csv", index=False, float_format="%.5g")
    return d


def disagg(C, info, names, lv, keys):
    """Exceedance rate per magnitude slice at a level x, per GMM set: the slice curves of each single model as
    rates, weighted by the set's models (rates add over slices; at 475 yr the mean PoE is the mean rate)."""
    from psha9.gmm import sets as G
    rows = []
    members = {s: [short(G.gsim(m)) for m in G.members(s, "interface")] for s in B.GMMS}
    for s, ms in members.items():
        ref = {"theirs 475": ("frame_t", "Ti_L"), "ours 475": ("frame_o", "O_S")}
        for si, site in enumerate(names):
            for mi, m in enumerate(lv):
                for tag, (j, b) in ref.items():
                    x = P.iml(C[(j, b, s)][si, mi], lv[m], POES[475])
                    for model in ("Ti_L", "Ti_S", "OT_S", "O_S"):
                        for k in range(len(B.SLICES)):
                            lam = np.mean([-np.log(1 - np.clip(np.exp(np.interp(
                                np.log(x), np.log(lv[m]), np.log(np.clip(C[("slices", f"{model}_only{k + 1}", g)][si, mi],
                                                                        1e-30, 1)))), 0, 1 - 1e-12)) for g in ms])
                            rows.append(dict(gmm=s, site=site, imt=m, level=tag, level_g=x, model=model,
                                             slice=f"{B.SLICES[k][0]:g}-{B.SLICES[k][1]:g}", rate=lam))
                        full = {"Ti_L": ("frame_t", "Ti_L"), "Ti_S": ("frame_t", "Ti_S"), "OT_S": ("frame_t", "OT_S"),
                                "O_S": ("frame_o", "O_S")}[model]
                        pe = np.exp(np.interp(np.log(x), np.log(lv[m]), np.log(np.clip(C[(*full, s)][si, mi], 1e-30, 1))))
                        rows.append(dict(gmm=s, site=site, imt=m, level=tag, level_g=x, model=model, slice="all (branch)",
                                         rate=-np.log(1 - pe)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    d = main()
    q = d[(d.imt == "PGA") & (d.rp == 475) & (d.gmm == "fit") & d.job.isin(["frame_t", "frame_o", "tree"])]
    t = q.pivot_table(index="site", columns="branch", values="value", sort=False)
    pd.set_option("display.width", 250)
    print(t[["T", "Ti_L", "Ti_S", "OT_S", "Ocut_S", "O_S", "O_mix", "tree"]].round(3).to_string())
