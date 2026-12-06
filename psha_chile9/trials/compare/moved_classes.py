"""Trial, not used by the pipeline (CAT_02 task 3): the 52 events of Mw >= 5.5 whose epicentre moved against 17g
(epicentre_changed_cat-02.csv): class in cat-03 against the 17g class, and what made the change. The reason comes
from classifying each event again with the cat-03 rules under the 17g epicentre and depth (rule), the new epicentre
with the 17g depth (epicentre) and the 17g epicentre with the new depth (depth).

Usage: python trials/compare/moved_classes.py
"""
import numpy as np
import pandas as pd

from psha9.catalog import classify as C
from psha9.catalog.match import ROOT

RUN = ROOT / "runs/catalog/cat-03"
W = C.COLS[:4]


def main():
    src = ROOT / C.S["catalog"]
    c = pd.read_csv(src / "catalog.csv", low_memory=False)
    o = pd.read_csv(ROOT / C.S["compare"], low_memory=False).set_index("event_id")
    mv = pd.read_csv(ROOT / "trials/compare/epicentre_changed_cat-02.csv")
    rej = C.rejected(src, c.event_id)
    k = c.event_id.isin(mv.event_id).to_numpy()
    old = o.loc[c.event_id[k]]
    pos, dep = ["lon", "lat", "offshore"], ["depth", "depth_sigma", "depth_kind", "depth_src"]
    res = {}
    for name, cols in (("a", pos + dep), ("b", dep), ("c", pos), ("d", [])):
        x = c.copy()
        for q in cols:
            x.loc[k, q] = old[q].to_numpy()
        # 17g carries assigned depths of literature classes; they are not measured
        res[name] = C.run(x, rej)[1][k].set_index("event_id")
    new = pd.read_csv(RUN / "catalog.csv", low_memory=False).set_index("event_id").loc[c.event_id[k]]
    assert np.allclose(res["d"][W], new[W])
    same = lambda p, q: (np.abs(p[W].to_numpy() - q[W].to_numpy()).max(1) < 0.2) & (p.cls.to_numpy() == q.cls.to_numpy())
    a, b, cc, d = (res[i] for i in "abcd")
    why = np.where(same(d, old), "no change", np.where(same(a, d), "rule", np.where(
        same(b, d) & ~same(cc, d), "epicentre", np.where(same(cc, d) & ~same(b, d), "depth", np.where(
            same(a, old), "both", "rule and position")))))
    lab = lambda p: np.where(p.cls == "split", ["split " + "/".join(f"{n[2:5]} {v:.2f}" for n, v in zip(W, r) if v > 0.005)
                                                for r in p[W].to_numpy()], p.cls)
    t = pd.DataFrame({"event_id": d.index, "time": new.time.str[:16].to_numpy(), "mw": new.mw.round(1).to_numpy(),
                      "lat": new.lat.round(2).to_numpy(), "lon": new.lon.round(2).to_numpy(), "top": new.top.to_numpy(),
                      "depth_17g": old.depth.where(old.depth_kind == "measured").round(0).to_numpy(), "depth": new.depth.where(new.depth_kind == "measured").round(0).to_numpy(),
                      "class_17g": lab(old), "class": lab(new), "rule": new.rule.to_numpy(), "reason": why,
                      "new_rules_17g_position": lab(a)}).merge(mv[["event_id", "dkm"]], on="event_id")
    order = {"outer rise": 0, "in-slab": 1}
    t["o"] = old.cls.map(order).fillna(2).to_numpy() + (why == "no change")
    t = t.sort_values(["o", "mw"], ascending=[True, False]).drop(columns="o")
    t.to_csv(ROOT / "trials/compare/moved_classes_cat-03.csv", index=False)
    pd.set_option("display.width", 260, "display.max_columns", 30, "display.max_rows", 100, "display.max_colwidth", 40)
    print(t.drop(columns="event_id").to_string())
    print(pd.crosstab(old.cls.to_numpy(), new.cls.to_numpy()))
    print(pd.Series(why).value_counts().to_dict())


if __name__ == "__main__":
    main()
