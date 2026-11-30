"""LOFS magnitude-frequency figures for the slides (database A, psi 0.8, mean of the six shapes; multi-fault thickness argv[2], single-fault thickness argv[3], 10 km):
 - lofs_mfd_single: the crustal arc (fit and observed, as 57X) against the single-fault model of the 48 LOFS
   faults summed, and the Caburgua faults alone;
 - 57X_lofs_mfd_multifault: model/crustal/figs/mf_A_lofs (the crustal arc: LOFS multi-fault ruptures of the strict
   rupture set at jump 15 km plus the other arc faults, per psi, band of the 10 seeds; tables/mf_A_lofs_mfd) with the
   arc single-fault model on top.
Run from psha_chile8/model/crustal in the psha_renta environment; argv[1] = output folder."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from shapely.geometry import LineString
from shapely.ops import transform, unary_union

sys.path.insert(0, "/data/PyCharmProjects/pituPLOTS/src")
import faults as F
import join as J
import background as BG
import gr
import multifault as MF
import palette as P
from pituplots.style.axes import darkgrid

HERE = Path(__file__).resolve().parent
TAB = F.HERE / "tables"
DATE = "2026-11-16e"
OUT = Path(sys.argv[1])
NEAR = 50.0
PSI = 0.8
Z = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
# thickness of the single-fault model: 10 km, the lowest Mmax (Pablo, 24 Nov)
ZS = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
CAB = ["CL-006o", "CL-006p", "CL-006q"]
TO = Transformer.from_crs("EPSG:4326", "EPSG:32719", always_xy=True).transform


def pos(r):
    r = np.asarray(r, float)
    return np.where(r > 0, r, np.nan)


def to_centres(r):
    out = np.zeros(J.CENTRES.size)
    k0 = int(round((F.R.MMIN - J.CENTRES[0]) / 0.1))
    n = min(r.size, J.CENTRES.size - k0)
    out[k0:k0 + n] = r[:n]
    return out


def multi(psi):
    x = pickle.loads((TAB / f"mfsrc_A_j15_t{Z:g}_psi{int(psi * 100):03d}_{DATE}.pkl").read_bytes())
    return x, to_centres(x["rate"].sum(0))


def single(sl):
    """Single-fault rates at (PSI, Z), mean of the six shapes: the LOFS faults summed, the Caburgua traces summed,
    every arc fault of database A summed."""
    z = np.load(TAB / f"fault_rates_A_{DATE}.npz", allow_pickle=True)
    j = [i for i, b in enumerate(z["branches"]) if b.startswith(f"psi{PSI:g}_z{ZS:g}_")]
    r = pd.DataFrame(z["rates"][:, j].mean(1), index=z["fid"])
    cls = pd.read_csv(TAB / f"fault_sources_{DATE}.csv").query("db == 'A'").set_index("fid").cls
    arc = [f for f in r.index if cls.get(f) == "arc"]
    return to_centres(r.loc[sl.fid].sum(0).to_numpy()), to_centres(r.loc[CAB].sum(0).to_numpy()), \
        to_centres(r.loc[arc].sum(0).to_numpy())


def observed(sl, b):
    """Weighted rate per 0.1 bin of the intra-arc events within NEAR km of the LOFS traces, each bin over its
    completeness period (the crustal steps), and the Mw >= 7 events before 1976 over the historical steps."""
    d = gr.load(BG.CAT, mlow=4.45)
    te = gr.tend(d)
    lines = unary_union([transform(TO, LineString(t)) for t in sl.trace])
    x, y = TO(d.lon.to_numpy(), d.lat.to_numpy())
    near = np.array([lines.distance(p) for p in map(lambda a: __import__("shapely").geometry.Point(a), zip(x, y))]) / 1e3 <= NEAR
    w = d.W_arc.to_numpy() * gr.magw(d.mw_sigma.to_numpy(), b) * near
    yr, T = gr.table_years(BG.TABLE, te)
    k = gr.kbin(d.mw)
    ok = (w > 0) & (d.t.to_numpy() >= yr[k])
    n = np.bincount(k[ok], w[ok], minlength=yr.size)
    c = gr.centres()
    s = (c >= J.CENTRES[0] - 1e-6) & (c <= J.CENTRES[-1] + 1e-6)
    rate = np.where(T[s] > 0, n[s] / np.where(T[s] > 0, T[s], 1), 0.0)
    old = np.zeros(J.CENTRES.size)
    for i, m in enumerate(J.CENTRES):
        st = [(M, yy) for M, yy in MF.HIST if m >= M - 1e-6]
        if st:
            yy = max(st)[1]
            old[i] = w[(k == i + int(round((J.CENTRES[0] - gr.M0) / 0.1))) & (d.t.to_numpy() >= yy)].sum() / (te - yy)
    ev = d[(w > 0) & (d.mw >= 5.95)][["event_id", "time", "mw", "lon", "lat"]]
    return J.on(c[s], rate), old, ev, int(near[w > 0].sum())


def axes_(ax):
    darkgrid(ax)
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 1)
    ax.set_xlim(4.9, 8.4)
    ax.set_xlabel("Mw (0.1 bins)")
    ax.set_ylabel("events per year in the bin")
    ax.axvline(5.95, color="0.6", lw=0.8, ls=":")


def main():
    import pituplots as pp
    import matplotlib.pyplot as plt
    pp.use_theme("slides")
    b = F.bvals()["arc"]
    x8, mf8 = multi(0.8)
    mf6, mf1 = multi(0.6)[1], multi(1.0)[1]
    sl = x8["sl"]
    sg, cab, sarc = single(sl)
    obs, old, ev, nn = observed(sl, b)
    fit = J.fits()[("arc", "taper")]
    m = J.CENTRES
    s6 = m >= 5.95
    import arc as A
    n, T = A.observed()
    oarc = np.where(T > 0, n / np.where(T > 0, T, 1), 0.0)
    d = gr.load(BG.CAT, mlow=4.45)
    oldarc = __import__("figs_s3").old_events(d, "arc", b, m)
    z = np.load(TAB / f"mf_A_lofs_mfd_{DATE}.npz")
    tag = f"z{Z:g}"
    tags = f"z{ZS:g}"
    print(f"thickness {Z:g}: {len(sl)} LOFS faults; {nn} intra-arc events Mw >= 4.45 within {NEAR:g} km; N(>=6)/yr: observed near LOFS {obs[s6].sum():.3f}, "
          f"arc observed {oarc[s6].sum():.3f}, arc fit {fit[s6].sum():.3f}, LOFS single {sg[s6].sum():.3f}, LOFS multi psi 0.8 {mf8[s6].sum():.3f}, "
          f"arc single {sarc[s6].sum():.3f}, arc with multi psi 0.8 {z[f'j15_z{Z:g}_psi0.8'].mean(0)[s6].sum():.3f}, Caburgua {cab[s6].sum():.4f}")
    print(ev.to_string())
    c0, c1, c2 = P.SERIES[0], P.SERIES[1], P.SERIES[2]
    kw = dict(ms=7, mfc="white", mec="black", mew=1.2, ls="", zorder=7)
    # single faults
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    ax.plot(m, pos(fit), color="0.55", lw=3, label="catalogue fit", zorder=3)
    ax.plot(m, pos(sg), color=c1, lw=2.5, label=f"single-fault model, {len(sl)} LOFS faults", zorder=5)
    ax.plot(m, pos(cab), color=c2, lw=2.5, label="Caburgua faults (3 traces)", zorder=5)
    ax.plot(m, pos(oarc), "s", label="observed", **kw)
    ax.plot(m, pos(oldarc), "D", ms=7, mfc="white", mec=P.SERIES[3], mew=1.4, ls="", zorder=7, label="Mw ≥ 7 since 1905, not in the fit")
    axes_(ax)
    ax.legend(loc="lower left", frameon=False, fontsize=10)
    fig.savefig(OUT / f"lofs_mfd_single_{tags}.png", dpi=200, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    # 57X: the crustal arc, LOFS multi-fault ruptures plus the other arc faults per psi (band: 10 seeds), the arc
    # single-fault model on top
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    ax.plot(m, pos(fit), color="0.55", lw=3, label="catalogue fit", zorder=3)
    for col, ps in zip(P.SERIES, MF.PSIS):
        r = z[f"j15_z{Z:g}_psi{ps:g}"]
        ax.fill_between(m, pos(r.min(0)), pos(r.max(0)), color=col, alpha=0.2, lw=0, zorder=2)
        ax.plot(m, pos(r.mean(0)), color=col, lw=2.2, label=f"multi-fault ruptures, ψ {ps:g}", zorder=5)
    ax.plot(m, pos(sarc), color="0.15", lw=2.2, ls="--", label=f"single faults, ψ 0.8, {ZS:g} km", zorder=6)
    ax.plot(m, pos(oarc), "s", label="observed", **kw)
    ax.plot(m, pos(oldarc), "D", ms=7, mfc="white", mec=P.SERIES[3], mew=1.4, ls="", zorder=7, label="Mw ≥ 7 since 1905, not in the fit")
    axes_(ax)
    ax.legend(loc="lower left", frameon=False, fontsize=10)
    fig.savefig(OUT / f"57X_lofs_mfd_multifault_{tag}.png", dpi=200, bbox_inches="tight", pad_inches=0.08, facecolor="white")


if __name__ == "__main__":
    main()
