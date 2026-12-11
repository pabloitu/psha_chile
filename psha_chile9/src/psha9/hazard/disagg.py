"""Disaggregation of the decided model (brief HAZ_04, run haz-11): the jobs of jobs.disagg_specs read back, the families
joined on one grid of bins and added in rate space, with tables per step and the magnitude-distance-epsilon figures.

OpenQuake (3.26, calculators/disaggregation.py, hazardlib/calc/disagg.py) disaggregates every realization of a job
(num_rlzs_disagg 0) and stores the weighted mean of the realizations' rates per bin, as probabilities
(disagg-stats); here the probabilities go back to rates, -ln(1 - p). A family is its job, or the parts of the crustal
tree weighted by their shares; the total is the sum of the families at the same ground motion. Distance is the
rupture distance.

Usage: python -m psha9.hazard.disagg [targets] | [gather <this host>] [table] [figs]
(targets: the rows' own totals, row_targets.csv, before the jobs are built)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

from ..common.plots import INK, apply
from . import jobs as J

NAME = {"interface": "Interface", "inslab": "In-slab", "crustal": "Crustal", "total": "Total"}


def load(job, run=None):
    """
    Mean disaggregation of one job.

    Returns
    -------
    dict rate (mag, dist, eps, imt) annual rates of the weighted mean of the realizations, mag, dist, eps (bin
    edges), imts, curve (imt) the rate of the job's mean curve at the level, info (build.json)
    """
    from openquake.commonlib.datastore import read
    hd = J.run_dir(run) / "jobs" / job
    info = json.loads((hd / "build.json").read_text())
    if info.get("datastore") is None:
        raise SystemExit(f"{job}: no datastore (not pulled)")
    f = Path(info["datastore"])
    ds = read(str(f if f.is_absolute() else hd / f))
    if ds["oqparam"].description != info["description"]:
        raise SystemExit(f"{job}: calc {info['calc_id']} is not this build")
    d = ds["disagg-stats/Mag_Dist_Eps"]
    if list(d.attrs["shape_descr"]) != ["site_id", "Mag", "Dist", "Eps", "imt", "poe", "Z"]:
        raise RuntimeError(f"{job}: Mag_Dist_Eps is {list(d.attrs['shape_descr'])}")
    p = d[:][0, ..., 0, 0]
    out = dict(rate=-np.log1p(-p), mag=ds["disagg-bins/Mag"][:], dist=ds["disagg-bins/Dist"][:],
               eps=ds["disagg-bins/Eps"][:], imts=list(ds["oqparam"].imtls),
               curve=-np.log1p(-ds["hcurves-stats"][0, 0, :, 0]), info=info)
    ds.close()
    return out


def row_targets(run=None):
    """
    Total mean ground motion of each tornado row of config disagg rows at the sites of row_step, from the trees of
    the targets run (set gmm): a source row as the tornado reads it, the tree's rate times the row's over the
    reference's (both from the targets run); a GMM set, the trees read out with that set; a model alone, the family's
    tree with that model's realizations. Writes runs/hazard/<run>/row_targets.csv (row, site, imt, iml, and the
    families' shares of the row's total rate there).
    """
    import yaml
    from ..gmm import sets as G
    from . import combine as K
    from . import post as P
    c, cfg = J.CFG["disagg"], dict(J.CFG)
    run = run or cfg["run"]
    s = c["row_step"]
    t = c["targets"]
    J.CFG.clear()
    J.CFG.update(yaml.safe_load((J.run_dir(t["run"]) / "run.yaml").read_text())["settings"])
    try:
        full = {f: P.family(f, t["run"]) for f in J.FAM}
        tree = {f: P.gset(r, t["gmm"]) for f, r in full.items()}
        nm, lv = full["interface"]["names"], full["interface"]["imtls"]
        rate = {f: K.rate(P.mean(r)) for f, r in tree.items()}
        out = []
        for r in c["rows"]:
            q = dict(rate)
            for f, k in (r.get("rows") or {}).items():
                sh = J.FAM[f]["short"]
                ra, rb = P.load(f"row_{sh}_{k}", t["run"]), P.load(f"row_{sh}_{J.reference(f)}", t["run"])
                if ra["names"] != nm or rb["names"] != nm:
                    raise RuntimeError(f"{r['id']}: the rows of {t['run']} hold other sites than its trees")
                a, b = K.rate(P.mean(ra)), K.rate(P.mean(rb))
                q[f] = rate[f] * np.where(b > 0, a / np.where(b > 0, b, 1), 1.0)
            if r.get("gmm"):
                q = {f: K.rate(P.mean(P.gset(x, r["gmm"]))) for f, x in full.items()}
            for f, m in (r.get("alone") or {}).items():
                trt = full[f]["info"]["trt"]
                txt = "".join(G.gsim(m).split())
                ids = [k for k, g in zip(full[f]["info"]["gmm_ids"][trt], full[f]["info"]["gmm"][trt])
                       if "".join(g.split()) == txt]
                if len(ids) != 1:
                    raise RuntimeError(f"{r['id']}: {m} not run once in {t['run']}'s {f} tree")
                q[f] = K.rate(P.mean(P.pick(full[f], ids)))
            for n in {"key": c["key"]}[s["sites"]]:
                i = nm.index(n)
                for imt in s["imts"]:
                    m = list(lv).index(imt)
                    tot = sum(x[i, m] for x in q.values())
                    x = P.iml(1 - np.exp(-tot), np.asarray(lv[imt]), s["poe"])
                    sh = {f"{f}_share": float(np.exp(np.interp(np.log(x), np.log(lv[imt]),
                                                               np.log(np.maximum(q[f][i, m], 1e-300)))))
                          for f in J.FAM}
                    tr = sum(sh.values())
                    out.append(dict(row=r["id"], site=n, imt=imt, iml=x, **{k: v / tr for k, v in sh.items()}))
    finally:
        J.CFG.clear()
        J.CFG.update(cfg)
    d = pd.DataFrame(out)
    J.run_dir(run).mkdir(parents=True, exist_ok=True)
    d.to_csv(J.run_dir(run) / "row_targets.csv", index=False, float_format="%.6g")
    return d


def grid(ds, w=0.25, dw=10.0):
    """Common bin edges of several loads: magnitude on multiples of w, distance from 0 in steps of dw."""
    m0 = min(d["mag"][0] for d in ds)
    m1 = max(d["mag"][-1] for d in ds)
    r1 = max(d["dist"][-1] for d in ds)
    return np.round(np.arange(m0, m1 + w / 2, w), 3), np.arange(0, r1 + dw / 2, dw), ds[0]["eps"]


def place(d, me, de, m):
    """Rates of one load for IMT m on the common edges; the load's edges must be edges of the common grid."""
    i = int(round((d["mag"][0] - me[0]) / (me[1] - me[0])))
    a, b = me[i:i + len(d["mag"])], de[:len(d["dist"])]
    if len(a) != len(d["mag"]) or len(b) != len(d["dist"]) or not (np.allclose(a, d["mag"]) and np.allclose(b, d["dist"])):
        raise ValueError(f"bin edges {d['mag'][0]}..{d['mag'][-1]}, {d['dist'][-1]} km are not on the common grid")
    out = np.zeros((len(me) - 1, len(de) - 1, d["rate"].shape[2]))
    r = d["rate"][..., m]
    out[i:i + r.shape[0], :r.shape[1]] = r
    return out


def stats(r, me, de, ee):
    """Mean and modal magnitude, distance, epsilon of a rate matrix (mag, dist, eps), the shares with epsilon above
    1 and 2 and beyond 300 km."""
    s = r.sum()
    if s <= 0:
        return {}
    mc, dc, ec = (me[1:] + me[:-1]) / 2, (de[1:] + de[:-1]) / 2, (ee[1:] + ee[:-1]) / 2
    md = r.sum(2)
    i, j = np.unravel_index(np.argmax(md), md.shape)
    return dict(mean_mw=(r.sum((1, 2)) * mc).sum() / s, mean_r=(r.sum((0, 2)) * dc).sum() / s,
                mean_eps=(r.sum((0, 1)) * ec).sum() / s, modal_mw=mc[i], modal_r=dc[j],
                modal_eps=ec[np.argmax(r.sum((0, 1)))], eps_gt1=r[..., ec > 1].sum() / s,
                eps_gt2=r[..., ec > 2].sum() / s, r_gt300=r[:, dc > 300].sum() / s)


def collect(run=None):
    """
    Every finished site, IMT and return period with all its family parts pulled.

    Returns
    -------
    rows (list of dicts, one per family and the total), mats {(row, site, imt, rp): (edges, {family: rates})};
    row "" the model
    """
    run = run or J.CFG["run"]
    jd = J.run_dir(run) / "jobs"
    bs = [json.loads((p / "build.json").read_text()) for p in sorted(jd.glob("dis*")) if (p / "build.json").exists()]
    n = {}
    for b in bs:
        n.setdefault((b.get("row") or "", b["site_names"][0], b["poe"], tuple(b["iml"])), []).append(b)
    rows, mats = [], {}
    for (row, st, poe, imts), x in n.items():
        if any(b.get("datastore") is None and not b.get("no_sources") for b in x):
            continue
        x = [b for b in x if not b.get("no_sources")]
        ds = {b["name"]: load(b["name"], run) for b in x}
        me, de, ee = grid(list(ds.values()))
        for m, imt in enumerate(ds[x[0]["name"]]["imts"]):
            fam, cur = {}, {}
            for b in x:
                d = ds[b["name"]]
                f = b["family"]
                fam[f] = fam.get(f, 0) + b["part"] * place(d, me, de, m)
                cur[f] = cur.get(f, 0) + b["part"] * d["curve"][m]
            z = np.zeros_like(next(iter(fam.values())))
            fam |= {f: z for f in J.FAM if f not in fam}
            cur |= {f: 0.0 for f in J.FAM if f not in cur}
            fam["total"] = sum(fam[f] for f in J.FAM)
            tot, tgt = fam["total"].sum(), -np.log1p(-poe)
            rp = J.rp(poe)
            mats[row, st, imt, rp] = ((me, de, ee), fam)
            for f, r in fam.items():
                rows.append(dict(row=row, site=st, imt=imt, rp=rp, step=x[0]["step"], family=f, iml=x[0]["iml"][imt],
                                 share=r.sum() / tot, rate=r.sum(),
                                 bins_vs_curve=r.sum() / (sum(cur.values()) if f == "total" else cur[f]) - 1,
                                 total_vs_target=tot / tgt - 1, **stats(r, me, de, ee)))
    return rows, mats


def table(run=None):
    run = run or J.CFG["run"]
    rows, mats = collect(run)
    d = pd.DataFrame(rows)
    td = J.run_dir(run) / "tables"
    td.mkdir(exist_ok=True)
    order = {s: i for i, s in enumerate(J.sites().name)}
    d = d.sort_values(["step", "row", "rp", "imt", "site"], key=lambda c: c.map(order) if c.name == "site" else c,
                      kind="stable")
    d.to_csv(td / "disagg.csv", index=False, float_format="%.5g")
    for s, x in d.groupby("step"):
        x.to_csv(td / f"disagg_step{s}.csv", index=False, float_format="%.4g")
    b = []
    for (row, st, imt, rp), ((me, de, ee), fam) in mats.items():
        for f, r in fam.items():
            i, j, k = np.nonzero(r)
            b.append(pd.DataFrame(dict(row=row, site=st, imt=imt, rp=rp, family=f, mag=(me[i] + me[i + 1]) / 2,
                                       dist=(de[j] + de[j + 1]) / 2, eps=(ee[k] + ee[k + 1]) / 2, rate=r[i, j, k])))
    if b:
        pd.concat(b).to_csv(td / "disagg_bins.csv", index=False, float_format="%.4g")
    print(f"{len(mats)} site-IMT-return periods, {len(d)} rows; wrote {td / 'disagg.csv'}")
    return d, mats


def figs(mats, run=None, rmax=300.0, redo=False):
    """Magnitude-distance bars coloured by epsilon, one panel per family and the total, in % of the total rate at
    the site's ground motion; cells under 0.1 % of the total not drawn, distance to rmax (both in the tables)."""
    fd = J.run_dir(run) / "figs" / "disagg"
    fd.mkdir(parents=True, exist_ok=True)
    apply(size=8)
    for (row, st, imt, rp), ((me, de, ee), fam) in mats.items():
        nm = f"{st.lower().replace(' ', '_')}_{imt.replace('(', '').replace(')', '').replace('.', '')}_{rp}.png"
        out = fd / "rows" / f"{row}_{nm}" if row else fd / nm
        if out.exists() and not redo:
            continue
        tot = fam["total"].sum()
        ec = (ee[1:] + ee[:-1]) / 2
        cm = plt.get_cmap("RdBu_r", len(ec))
        jm = de[1:] <= rmax + 1e-6
        top = max(100 * fam[f][:, jm].sum(2).max() / tot for f in fam)
        fig = plt.figure(figsize=(12, 3.6))
        for a, f in enumerate(list(J.FAM) + ["total"]):
            ax = fig.add_subplot(1, 4, a + 1, projection="3d")
            r = 100 * fam[f][:, jm] / tot
            i, j = np.meshgrid(np.arange(r.shape[0]), np.arange(r.shape[1]), indexing="ij")
            x, y = me[:-1][i].ravel() + 0.03, de[:-1][j].ravel() + 1.0
            z = np.zeros(x.size)
            big = r.sum(2).ravel() >= 0.1
            for k in range(len(ec)):
                h = r[..., k].ravel()
                ok = big & (h > 0)
                if ok.any():
                    ax.bar3d(x[ok], y[ok], z[ok], 0.19, 8.0, h[ok], color=cm(k), shade=True, linewidth=0)
                z += h
            ax.set(xlim=(me[0], me[-1]), ylim=(0, rmax), zlim=(0, top * 1.05))
            ax.set_xlabel("Mw", labelpad=-2)
            ax.set_ylabel("R$_{rup}$ [km]", labelpad=-2)
            ax.tick_params(pad=-2, labelsize=6)
            ax.view_init(elev=28, azim=-55)
            ax.text2D(0.03, 0.95, f"{NAME[f]} {100 * fam[f].sum() / tot:.0f} %", transform=ax.transAxes, color=INK)
        fig.text(0.01, 0.99, f"{st}, {imt}, {rp} yr" + (f", row {row}" if row else "") + "; % of the total rate", va="top", color=INK)
        cax = fig.add_axes([0.35, 0.06, 0.3, 0.025])
        sm = plt.cm.ScalarMappable(norm=BoundaryNorm(ee, len(ec)), cmap=ListedColormap([cm(k) for k in range(len(ec))]))
        c = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=ee[::2])
        c.set_label("epsilon")
        fig.subplots_adjust(left=0.0, right=0.98, top=0.95, bottom=0.12, wspace=0.12)
        out.parent.mkdir(exist_ok=True)
        fig.savefig(out, dpi=200, facecolor="white")
        plt.close(fig)
    print(f"wrote {len(mats)} figures in {fd}")


def gather(here):
    """Pull every finished, not yet pulled job of the run onto this machine (here: its host name in
    config/hosts.yaml): from the other hosts their datastores into runs/hazard/<run>/calcs/<host>/, its own left in
    its oqdata (the hosts' job lists jobs_<host>.txt, jobs4_<host>.txt in the run folder)."""
    from . import remote as R
    rd = J.run_dir()
    h0 = R.HOSTS[here]
    R.HOSTS[here] = dict(h0, ssh=None, dir=str(Path.home() / h0["dir"]), oqdata=str(Path.home() / h0["oqdata"]))
    for h in ("rs28", "rs1", "rs80"):
        js = sum((f.read_text().split() for f in sorted(rd.glob(f"jobs*_{h}.txt")) if f.name.split("_")[0] in
                  ("jobs", "jobs4")), [])
        todo = [j for j in js if json.loads((rd / "jobs" / j / "build.json").read_text()).get("datastore") is None]
        if not todo:
            continue
        R.HOST = h
        fin = R.sh(f"cd {R.rel()}/jobs && for j in {' '.join(todo)}; do [ -f $j/calc.txt ] && echo $j; done",
                   capture=True).split()
        if fin:
            R.pull(fin)


if __name__ == "__main__":
    st = sys.argv[1:] or ["table", "figs"]
    if st[0] == "targets":
        print(row_targets().round(4).to_string(index=False))
    if st[0] == "gather":
        gather(st[1])
        st = st[2:]
    if "table" in st or "figs" in st:
        d, m = table()
        if "figs" in st:
            figs(m)
