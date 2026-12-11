"""One GMM run: the record table on the catalogue of config/gmm.yaml; per class the residuals of every candidate, their
decomposition (bias, event, station and within-event terms), trends and scores with the event bootstrap of the ranks;
the choice of the subduction sets (select.py, D-GMM-01), the residuals by distance and the check figures.

Usage: python -m psha9.gmm.run
"""
import datetime
import os
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
import yaml

from . import records as B
from . import residuals as R
from . import scores as S
from . import select as C
from .records import CFG, CLASSES, ROOT

warnings.filterwarnings("ignore", category=DeprecationWarning)


SEL = ("select_boot", "select_steps", "sets", "stability", "resid_distance")


def model_keys(cls, cfg=CFG):
    """Candidate keys of the class whose OpenQuake text is a member of the model's set (config/model.yaml)."""
    from . import sets
    want = {"".join(sets.gsim(x).split()) for x in sets.members(sets.CFG["model"], cls)}
    return [k for k, v in cfg[cls]["gmms"].items() if "".join(sets.gsim(v["gsim"]).split()) in want]


def scaling(cfg=CFG):
    """{key: (Mw, PGA median g)} of the model's interface models at the scenario of select.scaling."""
    sc = cfg["select"]["scaling"]
    M = np.round(np.arange(*sc["mw"]), 2)
    d = pd.DataFrame(dict(event_id=np.arange(len(M)), mw=M, rake=sc["rake"], dip=sc["dip"], ztor=sc["ztor"],
                          width=sc["width"], hypo_depth=sc["hypo_depth"], hypo_lat=0.0, hypo_lon=0.0, rrup=sc["rrup"],
                          rjb=sc["rjb"], rhypo=sc["rhypo"], repi=sc["rhypo"], rx=sc["rx"], ry0=0.0, rvolc=0.0,
                          vs30=sc["vs30"], vs30measured=False, backarc=False, soiltype=1, sta_lon=0.0, sta_lat=0.0))
    G = cfg["interface"]["gmms"]
    out = {}
    for k in model_keys("interface", cfg):
        mu = R.evaluate(R.gsim(R.text(G[k]["gsim"])), d, ["PGA"])[0]
        out[k] = (M, np.exp(mu[0]))
    return out


def common(res):
    """Records every GMM of the class can be evaluated on, per intensity measure."""
    n = res.groupby(["imt", "record_id"]).gmm.nunique()
    full = n[n == res.gmm.nunique()].index
    return res.set_index(["imt", "record_id"]).loc[lambda x: x.index.isin(full)].reset_index()


def main(cfg=CFG):
    from . import decomp as D
    out = ROOT / "runs" / "gmm" / cfg["run"]
    if (out / "run.yaml").exists():
        raise SystemExit(f"{out} exists: a change is a new run")
    out.mkdir(parents=True, exist_ok=True)
    imts, mi, K = list(cfg["imts"]), list(cfg["map_imts"]), cfg["rank"]
    d, cnt, drop, _ = B.build(cfg)
    d.to_csv(out / "records.csv", index=False)
    cnt.to_csv(out / "selection_counts.csv", index=False)
    drop.to_csv(out / "dropped_records.csv", index=False)
    print(cnt.to_string(index=False), flush=True)
    T = {k: [] for k in ("stats", "trends", "trends_bins", "scores", "boot", "select_boot", "select_steps", "sets",
                         "stability", "resid_distance")}
    for cls in CLASSES:
        dc = d[d.cls == cls]
        res = R.residuals(dc, R.cands(cls, cfg), imts)
        res.to_csv(out / f"residuals_{cls}.csv.gz", index=False)
        com = common(res)
        st, terms = D.decompose(com, dc, cls, cfg)
        terms.to_csv(out / f"terms_{cls}.csv.gz", index=False)
        tr, tb = D.trends(terms, dc, cls, cfg)
        T["stats"].append(st)
        T["trends"].append(tr)
        T["trends_bins"].append(tb)
        for sk, s in cfg["subsets"].items():
            rs = com[com.record_id.isin(D.subset(dc, s).record_id)]
            if rs.event_id.nunique() < 5:
                continue
            lab = dict(cls=cls, subset=sk, n_ev=rs.event_id.nunique())
            T["scores"].append(S.score(rs, K["nboot"], K["seed"]).assign(**lab))
            T["boot"].append(D.boot(rs, st[st.subset == sk], mi, K["nboot"], K["boot_seed"], K["scores"])
                             .assign(**lab))
        if cls in cfg["select"]:
            sel = common(res[res.gmm.isin(C.screen(cls, cfg))])
            b, s3, fin = C.choose(sel, dc, st, cls, cfg)
            T["select_boot"].append(b)
            T["select_steps"].append(s3)
            T["sets"].append(fin.assign(model_set=" ".join(model_keys(cls, cfg))))
            T["stability"].append(C.stability(sel, dc, st, cls, cfg))
            T["resid_distance"].append(C.resid_distance(terms, dc, cls, model_keys(cls, cfg), cfg))
        print(cls, "done", flush=True)
    T = {k: pd.concat(v, ignore_index=True) for k, v in T.items()}
    T["sets"]["same_as_model"] = [set(a.split()) == set(b.split()) for a, b in zip(T["sets"].models, T["sets"].model_set)]
    (out / "tables").mkdir(exist_ok=True)
    for k, v in T.items():
        v.to_csv(out / ("tables" if k in SEL else "") / f"{k}.csv", index=False)
    print(T["sets"].to_string(index=False), flush=True)
    flags = pd.DataFrame([dict(cls=c, gmm=k, name=v["name"], successor=v.get("successor"), congress=v.get("congress", False),
                               deprecated=v.get("deprecated", False)) for c in CLASSES for k, v in cfg[c]["gmms"].items()])
    m = T["stats"].merge(T["scores"][["cls", "subset", "gmm", "imt", "llh", "llh_16", "llh_84"]],
                         on=["cls", "subset", "gmm", "imt"], how="left")
    m = m.merge(T["boot"].drop(columns="n_ev"), on=["cls", "subset", "gmm"], how="left").merge(flags, on=["cls", "gmm"])
    m.to_csv(out / "model_table.csv", index=False)
    from . import plots
    plots.main(out, cfg)
    for cls in [c for c in CLASSES if c in cfg["select"]]:
        plots.scores(m, cls, out, C.screen(cls, cfg), list(cfg["imts"]))
        plots.set_bias(T["select_steps"], T["sets"], cls, out)
        plots.resid_distance(T["resid_distance"], cls, out)
    plots.near_scaling(d, out, scaling(cfg), cfg["select"]["scaling"])
    meta = dict(date=datetime.date.today().isoformat(), reads=dict(catalog=cfg["catalog"]), settings=cfg)
    (out / "run.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    if not T["sets"].same_as_model.all():
        raise SystemExit(f"the rule's sets differ from the model's (config/model.yaml): {out / 'tables' / 'sets.csv'}")


if __name__ == "__main__":
    main()
