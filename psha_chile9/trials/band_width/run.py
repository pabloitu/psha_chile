"""Trial, not used by the pipeline (CAT_02 item a, Q-69): half-width of the interface band around the Slab2 top.

1. Withheld mechanisms: events with a mechanism over the interface band's range are scored without it (the depth
   score of the interface for half-widths W) against what the mechanism says (interface-like, misfit <= 1). Brier
   and log score; W chosen on four latitude blocks and scored on the fifth.
2. The same with the depths of Riedel-Hornig et al. (2026) on the matched events (2017-2021), and the scatter of the
   interface-like thrusts around Slab2 in their depths.

Usage: python trials/band_width/run.py
"""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.catalog import classify as C
from psha9.catalog import figs  # noqa: F401  (house rcParams)
from psha9.catalog.match import ROOT, hav, tsec

OUT = ROOT / "trials/band_width"
RH = ROOT.parent / "psha_chile8/data/riedel_hornig_primary_2026-11-14.csv"
WS = np.arange(2.5, 30.1, 2.5)
BLOCKS = [("north of 17.1° S", -17.1, 0), ("17.1–26° S", -26, -17.1), ("26–32° S", -32, -26), ("32–37° S", -37, -32),
          ("37–45.55° S", -45.55, -37)]
DT, DD, SIG_MIN = 15.0, 100.0, 2.0


def scores(p, y):
    q = np.clip(p, 0.01, 0.99)
    return {"brier": np.mean((p - y) ** 2), "log": -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)), "sum_ratio": p.sum() / max(y.sum(), 1)}


def sweep(x, z, s):
    """Interface score without the mechanism per half-width: (n events, n widths)."""
    return np.stack([C.by_depth(z, s, x.top.to_numpy(float), w, 0.0, np.ones(len(x)))[:, 0] for w in WS], 1)


def table(x, P, name):
    y = (x.em <= 1).to_numpy(float)
    blk = np.full(len(x), -1)
    for i, (_, a, b) in enumerate(BLOCKS):
        blk[(x.lat > a) & (x.lat <= b)] = i
    rows = [{"depths": name, "block": "all", "n": len(x), "thrusts": int(y.sum()), "W": w, **scores(P[:, j], y)} for j, w in enumerate(WS)]
    rows.append({"depths": name, "block": "all", "n": len(x), "thrusts": int(y.sum()), "W": "constant", **scores(np.full(len(y), y.mean()), y)})
    cv = []
    for i, (lab, _, _) in enumerate(BLOCKS):
        te, tr = blk == i, (blk != i) & (blk >= 0)
        if te.sum() < 20:
            continue
        for j, w in enumerate(WS):
            rows.append({"depths": name, "block": lab, "n": int(te.sum()), "thrusts": int(y[te].sum()), "W": w, **scores(P[te, j], y[te])})
        j = int(np.argmin([np.mean((P[tr, k] - y[tr]) ** 2) for k in range(len(WS))]))
        j15 = int(np.argmin(np.abs(WS - 15)))
        cv.append({"depths": name, "held_out": lab, "n": int(te.sum()), "thrusts": int(y[te].sum()), "W_chosen": WS[j],
                   "brier_chosen": np.mean((P[te, j] - y[te]) ** 2), "brier_15": np.mean((P[te, j15] - y[te]) ** 2),
                   "brier_constant": np.mean((y[tr].mean() - y[te]) ** 2), "W_best_in_block": WS[int(np.argmin(((P[te] - y[te, None]) ** 2).mean(0)))]})
    return pd.DataFrame(rows), pd.DataFrame(cv)


def riedel(x):
    """Closest Riedel-Hornig event within DT s and DD km of each event: their depth and depth error."""
    r = pd.read_csv(RH, usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml"])
    r = r[r.Ml >= 3.0]
    r["t"] = tsec(r.Date + "T" + r.Time)
    r = r.dropna(subset=["t"]).sort_values("t").reset_index(drop=True)
    t, rt = tsec(x.time), r.t.to_numpy()
    z, s = np.full(len(x), np.nan), np.full(len(x), np.nan)
    for i in np.flatnonzero((t >= rt[0] - DT) & (t <= rt[-1] + DT)):
        a, b = np.searchsorted(rt, [t[i] - DT, t[i] + DT])
        if b > a:
            c = r.iloc[a:b]
            dd = hav(x.lat.iloc[i], x.lon.iloc[i], c.Lat.to_numpy(), c.Lon.to_numpy())
            j = int(np.argmin(np.abs(c.t.to_numpy() - t[i]) / DT + dd / DD))
            if dd[j] <= DD:
                z[i], s[i] = -c.Dep.iloc[j], c.Dep_Error.iloc[j]
    return z, s


def main():
    src = ROOT / C.S["catalog"]
    c = pd.read_csv(src / "catalog.csv", low_memory=False)
    g = C.geometry(c, C.rejected(src, c.event_id[~C.has_depth(c)]))
    k = (g.mw >= 4.45) & (c.depth_kind == "measured").to_numpy() & g.em.notna() & (g.top <= C.SI["top"]) & ~g.sea & ~g.an & ~g.nonquake
    x = g[k].reset_index(drop=True)
    T, CV = table(x, sweep(x, x.z.to_numpy(float), x.sig.to_numpy(float)), "catalogue")
    # Riedel-Hornig depths on the matched events
    rz, rs = riedel(x)
    m = np.isfinite(rz) & (rz > 0)
    xr = x[m].reset_index(drop=True)
    zr, sr = rz[m], np.maximum(np.nan_to_num(rs[m], nan=SIG_MIN), SIG_MIN)
    T2, CV2 = table(xr, sweep(xr, zr, sr), "Riedel-Hornig")
    T3, _ = table(xr, sweep(xr, xr.z.to_numpy(float), xr.sig.to_numpy(float)), "catalogue, same events")
    T, CV = pd.concat([T, T2, T3]), pd.concat([CV, CV2])
    T.round(4).to_csv(OUT / "scores.csv", index=False)
    CV.round(4).to_csv(OUT / "cross_validation.csv", index=False)
    thr = (xr.em <= 1).to_numpy()
    rsd = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
    sp = []
    for lab, d, s in (("Riedel-Hornig depths", zr - xr.top.to_numpy(), sr), ("catalogue depths, same events", xr.d.to_numpy(), xr.sig.to_numpy())):
        d, s = d[thr], s[thr]
        sp.append({"depths": lab, "thrusts": int(thr.sum()), "median_d": np.median(d), "spread": rsd(d), "median_sigma": np.median(s),
                   "spread_without_sigma": np.sqrt(max(rsd(d) ** 2 - np.mean(s ** 2), 0)), "p05": np.percentile(d, 5), "p95": np.percentile(d, 95),
                   **{f"within_{w}": np.mean(np.abs(d) <= w) for w in (5, 10, 15, 20)}})
    sp = pd.DataFrame(sp).round(2)
    sp.to_csv(OUT / "riedel_spread.csv", index=False)

    fig, ax = plt.subplots(1, 3, figsize=(9.2, 2.7))
    a = T[(T.depths == "catalogue") & (T.W != "constant")]
    for lab, q in a.groupby("block", sort=False):
        ax[0].plot(q.W.astype(float), q.brier, lw=2 if lab == "all" else 0.9, color="k" if lab == "all" else None, marker="o", ms=2,
                   label=f"{lab} ({q.n.iloc[0]}, {q.thrusts.iloc[0]} thrusts)")
    ax[0].axhline(T[(T.depths == "catalogue") & (T.W == "constant")].brier.iloc[0], color="k", lw=0.7, ls=":")
    ax[0].set(xlabel="half-width W (km)", ylabel="Brier score, mechanism withheld")
    ax[0].legend(frameon=False, fontsize=5)
    for nm, col in (("Riedel-Hornig", "#c0141c"), ("catalogue, same events", "#4682b4")):
        q = T[(T.depths == nm) & (T.block == "all")]
        cst = q[q.W == "constant"].brier.iloc[0]
        q = q[q.W != "constant"]
        ax[1].plot(q.W.astype(float), q.brier, color=col, marker="o", ms=2, label=f"{nm} depths ({q.n.iloc[0]})")
        ax[1].axhline(cst, color="k", lw=0.7, ls=":")
    ax[1].set(xlabel="half-width W (km)", ylabel="Brier score, matched events 2017–2021")
    ax[1].legend(frameon=False, fontsize=5)
    b = np.arange(-40, 41, 2.5)
    ax[2].hist(xr.d[thr], b, color="#4682b4", alpha=0.5, label="catalogue depths")
    ax[2].hist((zr - xr.top.to_numpy())[thr], b, histtype="step", color="#c0141c", lw=1.2, label="Riedel-Hornig depths")
    for s in (-15, 15):
        ax[2].axvline(s, color="k", lw=0.8, ls="--")
    ax[2].set(xlabel="depth − Slab2 top (km), interface-like thrusts", ylabel="events")
    ax[2].legend(frameon=False, fontsize=5)
    for q in ax[:2]:
        q.axvline(15, color="k", lw=0.8, ls="--")
    fig.tight_layout()
    fig.savefig(OUT / "band_width.png", dpi=200, bbox_inches="tight")
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 300)
    print(T[T.block == "all"].round(3).to_string())
    print(CV.round(3).to_string())
    print(sp.to_string())


if __name__ == "__main__":
    main()
