"""G1: what changed against the GM1 tables of psha_chile8 (GMM_01 task 5). Records that changed class or Mw, dropped
out or came in, and the ranks along a chain of record sets from the old table to the new run, so each rank change
can be put on one kind of record change."""
import numpy as np
import pandas as pd

from . import residuals as R
from .records import CFG, CLASSES, ROOT

STEPS = {"S0": "15 Nov records",
         "S1": "records in both runs, 15 Nov values",
         "S2": "as S1, records that changed class with the new values",
         "S3": "records in both runs, new values (adds the Mw and depth changes)",
         "S4": "this run (adds the records that came in)"}


def changes(old, new, drop):
    """One row per record of either table: old and new class and Mw, and what happened to it."""
    o = old[["record_id", "event_id", "cls", "mw"]].rename(columns=lambda k: "old_" + k if k != "record_id" else k)
    n = new[["record_id", "event_id", "cls", "mw", "split"]].rename(
        columns=lambda k: "new_" + k if k != "record_id" else k)
    c = o.merge(n, on="record_id", how="outer")
    c = c.merge(drop.drop_duplicates("record_id").rename(columns={"step": "drop_step"}), on="record_id", how="left")
    both = c.old_cls.notna() & c.new_cls.notna()
    dmw = c.new_mw - c.old_mw
    c["dmw"] = dmw
    cl = both & (c.old_cls != c.new_cls)
    mw = both & (dmw.abs() >= 0.05)
    c["status"] = np.select([cl & mw, cl, mw, both, c.new_cls.isna()],
                            ["class and Mw changed", "class changed", "Mw changed", "same", "dropped"], "came in")
    return c


def events(c):
    """The record changes per event."""
    c = c[c.status != "same"].copy()
    c["event"] = c.new_event_id.fillna(c.old_event_id)
    c["reason"] = np.where(c.status == "dropped", c.drop_step, np.where(c.status == "came in",
                           np.where(c.new_split, "split event", "single class"), ""))
    g = c.groupby(["event", "status", "reason"], dropna=False).agg(
        old_cls=("old_cls", "first"), new_cls=("new_cls", "first"), old_mw=("old_mw", "first"),
        new_mw=("new_mw", "first"), dmw=("dmw", "first"), records=("record_id", "size")).reset_index()
    return g.sort_values(["status", "records"], ascending=[True, False])


def ranks(d, cfg):
    """Mean rank and place of every candidate per class on the record set d, subsets all and Mw >= 6.5."""
    from .run import common, rank_all
    out = []
    for cls in CLASSES:
        dc = d[d.cls == cls]
        com = common(R.residuals(dc, R.cands(cls, cfg), list(cfg["imts"])))
        c2 = {**cfg, "subsets": {k: v for k, v in cfg["subsets"].items() if not v.get("w1")}}
        sc, rk, tp, _ = rank_all(com, dc, cls, c2, boot=False)
        out.append((sc, rk))
    return pd.concat([x[0] for x in out]), pd.concat([x[1] for x in out])


def main(out, cfg=CFG):
    src = ROOT / cfg["compare"]
    old = pd.read_csv(src / f"records_{cfg['compare_date']}.csv").assign(split=False)
    new = pd.read_csv(out / "records.csv")
    drop = pd.read_csv(out / "dropped_records.csv")
    c = changes(old, new, drop)
    c.to_csv(out / "changes_records.csv", index=False)
    events(c).to_csv(out / "changes_events.csv", index=False)
    s = c.groupby(["status", c.old_cls.fillna(c.new_cls)]).size().rename("records").reset_index()
    s.columns = ["status", "cls", "records"]
    s.to_csv(out / "changes_summary.csv", index=False)

    ids = set(c.record_id[c.old_cls.notna() & c.new_cls.notna()])
    moved = set(c.record_id[c.status.str.startswith("class")])
    cols = [k for k in old if k in new]
    o, n = old[old.record_id.isin(ids)][cols], new[new.record_id.isin(ids)][cols]
    sets = {"S0": old, "S1": o,
            "S2": pd.concat([o[~o.record_id.isin(moved)], n[n.record_id.isin(moved)]], ignore_index=True),
            "S3": n}
    sc, rk = [], []
    for k, d in sets.items():
        a, b = ranks(d, cfg)
        sc.append(a.assign(step=k))
        rk.append(b.assign(step=k))
    now = pd.read_csv(out / "mean_rank.csv")
    rk.append(now[now.subset != "w1"].assign(step="S4"))
    rk = pd.concat(rk, ignore_index=True)
    rk["step_label"] = rk.step.map(STEPS)
    rk.to_csv(out / "rank_steps.csv", index=False)

    # the port check: S0 against the GM1 scores on the same records
    g = pd.read_csv(src / f"scores_{cfg['compare_date']}.csv")
    g = g[g.records == "common"][["cls", "imt", "gmm", "llh", "edr"]]
    s0 = sc[0][sc[0].subset == "all"][["cls", "imt", "gmm", "llh", "edr", "n_rec"]]
    m = g.merge(s0, on=["cls", "imt", "gmm"], suffixes=("_gm1", ""))
    m.assign(d_llh=m.llh - m.llh_gm1, d_edr=m.edr - m.edr_gm1).to_csv(out / "port_check.csv", index=False)
