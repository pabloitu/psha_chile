"""Verdicts of the tornado (D-LT-01): a level is a branch when the spread of its options is at least 10 % of PGA
475 yr at some city, otherwise it is fixed and its range stated. The spread at a city is the range of the total
PGA 475 yr (the three families) over the level's branches with its base at 0, as psha_chile8 verdicts.py; the
family's own spread is kept next to it. The GMM sets other than the model's are comparisons (D-GMM-01 to 05).
Reads tables/tornado.csv; writes tables/verdicts.csv (one line per level, next to what tree.json holds now) and
tables/spread.csv (levels by sites).

Usage: python -m psha9.hazard.verdicts
"""
import numpy as np
import pandas as pd

from ..gmm import sets as G
from . import jobs as J

LINE = J.CFG["branch_line"]
IMT = "PGA"


def tree(fam):
    """Branch sets of the family's tree now: {level: 'v1 / v2 / v3 (weights)'}, sets with one option left out."""
    t, out = J.manifests(fam)[1], {}
    for s in t.get("sets") or t.get("branch_sets"):
        v = s["values"] if "values" in s else {str(b["value"]): b["weight"] for b in s["branches"]}
        if len(v) > 1:
            w = " / ".join(f"{x:.3g}" for x in v.values())
            txt = " / ".join(map(str, v)) + f" ({w})" + (f" under {s['under']}" if s.get("under") else "")
            out[s["level"]] = "; ".join(filter(None, [out.get(s["level"]), txt]))
    return out


def main():
    d = pd.read_csv(J.run_dir() / "tables" / "tornado.csv")
    d = d[(d.imt == IMT) & (d.poe == J.CFG["poes"][0]) & (d.kind != "set")]
    sites = list(dict.fromkeys(d.site))
    model = f"GMM-{G.CFG['model'].upper()}"
    out, sp = [], {}
    for (f, lev), q in d.groupby(["family", "level"], sort=False):
        g = q.groupby("site", sort=False)
        m = (g.total_pct.max().clip(lower=0) - g.total_pct.min().clip(upper=0)).reindex(sites)
        mf = g.family_pct.max().clip(lower=0) - g.family_pct.min().clip(upper=0)
        sp[(f, lev)] = m
        now = tree(f).get(lev)
        if lev == model:
            now = "branch: " + " / ".join(G.labels(None, [f])[J.FAM[f]["trt"]]) + " (equal)"
        elif now:
            now = "branch: " + now
        if lev.startswith("GMM-") and lev != model:
            v, now = "comparison", "comparison (D-GMM-01 to 05)"
        else:
            v = "branch" if m.max() >= LINE else f"fixed, {q.total_pct.min():+.1f} to {q.total_pct.max():+.1f} %"
        out.append(dict(family=f, level=lev, options=" / ".join(q.row.unique()), against=" / ".join(q.against.unique()),
                        spread_pct=m.max(), city=m.idxmax(), cities_ge10=int((m >= LINE).sum()),
                        family_spread_pct=mf.max(), family_city=mf.idxmax(), total_min_pct=q.total_pct.min(),
                        total_max_pct=q.total_pct.max(), proposed=v, tree_now=now or "fixed",
                        agrees="" if v == "comparison" else ("yes" if v.startswith("branch") == bool(now) else "no")))
    t = pd.DataFrame(out)
    t["k"] = t.family.map({f: i for i, f in enumerate(J.FAM)})
    t = t.sort_values(["k", "spread_pct"], ascending=[True, False]).drop(columns="k")
    f = J.run_dir() / "tables"
    t.to_csv(f / "verdicts.csv", index=False, float_format="%.1f")
    s = pd.DataFrame(sp).T
    s.index.names = ["family", "level"]
    s.loc[list(zip(t.family, t.level))].to_csv(f / "spread.csv", float_format="%.1f")
    return t


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 60)
    print(main().drop(columns=["options", "against"]).round(1).to_string(index=False))
