"""T8 and T9: one run of the nodal-plane tables, the class of every crustal cell and the in-slab depth model, with
their check figures. Settings: the `planes` and `depth` sections of config/stats.yaml.

Usage: python -m psha9.stats.planes [out_dir]
"""
import datetime
import sys
import time

import pandas as pd
import yaml

from . import depth as DP
from . import mech as M
from .gr import CFG, ROOT
from .run import decyear, geometry, load, newest, units

P, Z = CFG["planes"], CFG["depth"]


def main(out=None):
    t0 = time.time()
    cat, dat = (ROOT / CFG[k] if CFG.get(k) else newest(k) for k in ("catalog", "data"))
    st = ROOT / "runs" / "stats" / P["stats_in"]
    out = ROOT / (out or f"runs/stats/{P['run']}")
    same = st == out
    if (out / "npd.csv").exists():
        raise SystemExit(f"{out} has its planes; a run is never edited")
    (out / "figs").mkdir(parents=True, exist_ok=same)
    print("reads", cat.name, dat.name, st.name, "->", out, flush=True)

    # T8 nodal planes
    lim, area = geometry(dat)
    U = units(lim)
    fam = {c: "inslab" for c in CFG["inslab"]["units"]} | {c: "crustal" for c in CFG["crustal"]["units"]}
    d = load(cat, lim, area, U, mlow=P["mlow"])
    tb = pd.read_csv(st / "completeness.csv")
    tables = {c: list(zip(tb[tb.unit == c].mw_from, tb[tb.unit == c].complete_since)) for c in fam}
    ev = M.events(d, fam, tables)
    ev.drop(columns=[c for c in ev if c.startswith("W_")]).to_csv(out / "mech_events.csv", index=False)
    npd, cnt, sh, pairs = M.table(ev, P["oblique"], P["fallback"])
    npd.to_csv(out / "npd.csv", index=False)
    pairs.to_csv(out / "npd_representative.csv", index=False)
    cnt.to_csv(out / "npd_counts.csv", index=False)
    sh.to_csv(out / "npd_shares.csv", index=False)
    cells = M.cells(dat)
    cells.to_csv(out / "crustal_cell_class.csv", index=False)
    print(cnt.to_string(), sh.to_string(), npd.to_string(), sep="\n\n", flush=True)
    print(f"T8 done, {time.time() - t0:.0f} s", flush=True)

    # T9 depth model
    c = pd.read_csv(cat / "catalog.csv", low_memory=False)
    dev, log = DP.events(c, decyear(c.time))
    dev.to_csv(out / "depth_events.csv", index=False)
    log.to_csv(out / "depth_events_log.csv", index=False)
    print(log.to_string(), flush=True)
    g = DP.grid(dat)
    fr, res = [], {}
    for k in Z["sets"]:
        e = DP.pick(dev, k)
        res[k], f, f1 = DP.model(e, g)
        res[k].round(3).to_csv(out / ("depth_cells.csv" if k == Z["set"] else f"depth_cells_{k}.csv"), index=False)
        fr.append(dict(set=k, events=len(e), weight=round(e.w.sum(), 1), fraction=round(f, 4), one_layer=round(f1, 4)))
        print(fr[-1], f"{time.time() - t0:.0f} s", flush=True)
    pd.DataFrame(fr).to_csv(out / "depth_fractions.csv", index=False)

    from . import planes_figs as FG
    FG.run(out, ev, npd, cells, dat, res)
    meta = dict(date=datetime.date.today().isoformat(), reads=dict(catalog=cat.name, data=dat.name, stats=st.name),
                settings=dict(planes=P, depth=Z), seconds=round(time.time() - t0))
    if same:
        info = yaml.safe_load((out / "run.yaml").read_text())
        info.setdefault("parts", {})["planes"] = dict(date=meta["date"], seconds=meta["seconds"])
        meta = info
    (out / "run.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    print(f"done, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
