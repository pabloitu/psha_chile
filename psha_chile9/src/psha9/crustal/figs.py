"""Check figures of a CR run, ported from psha_chile8 model/crustal/figs_s3.py, figs_checks.py and arc.py as they
were (the pituPLOTS map calls replaced by psha9.common.plots): rate pattern maps per declustering option, the class
fits against the catalogue, the kernel calibration, the grid against the complete events, the join per database, the
arc count test and the arc join, the fault share per cell, the counts by magnitude, the moment rates and the
near-fault share; with the multi-fault branches the LOFS region as one model. Writes runs/crustal/<id>/figs/*.png.

Usage: python -m psha9.crustal.figs [run_dir]
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from . import common as C
from . import faults as F
from . import join as J
from . import background as BG
from ..common.plots import CLASS_COLOR, CLASS_NAME, SERIES, apply, darkgrid
from ..common.plots.maps import basemap, outline

PC = ccrs.PlateCarree()
EXTENT = [-77.0, -65.0, -56.5, -17.0]
DH = 0.1
DBS = (C.FM["model"], *C.FM["rows"])
DB_COLOR = dict(zip(DBS, SERIES))
DB_NAME = {db: C.FM[db]["name"] for db in DBS}
DECL_NAME = {"gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer", "nn": "nearest neighbour"}
UNIT_NAME = {**CLASS_NAME, "forearc_inland": "forearc, inland", "forearc_offshore": "forearc, offshore",
             "arc_north": f"arc north of {-C.RG['lofs_lat']:g}° S", "lofs": f"arc south of {-C.RG['lofs_lat']:g}° S (Liquiñe–Ofqui)"}
REGIONS = list(C.REGIONS)
CK = C.CFG["checks"]
# observation windows per magnitude: the crustal fit table and the historical steps (out of the fit)
WIN = tuple(sorted(set(C.tables()["fit"]) | {tuple(x) for x in CK["hist"]}))
Y0 = min(y for m, y in C.tables()["fit"] if m < 7.0)
MS = CK["ms"]
pos = lambda r: np.where(np.asarray(r) > 0, r, np.nan)


def start(M):
    """Start year of the observation window of magnitude M: the step of the largest magnitude not above M."""
    return max((m, y) for m, y in WIN if M >= m - 1e-6)[1]


def mapax(fig, pos_, ext, labels=True):
    ax = fig.add_subplot(*pos_, projection=PC)
    ax.set_extent(ext, crs=PC)
    try:
        basemap(ax, ext)
    except Exception as e:
        print("basemap:", e)
    for k in ("coast", "borders"):
        try:
            outline(ax, k, lw=0.4, color="0.3")
        except Exception:
            pass
    gl = ax.gridlines(draw_labels=labels, lw=0.3, color="0.5", alpha=0.5)
    gl.top_labels = gl.right_labels = False
    return ax


def mesh(ax, lon, lat, v, dh=DH, **kw):
    """Cells as a mesh (not markers): a regular grid filled with nan where no cell."""
    lo, la = np.round(np.asarray(lon), 3), np.round(np.asarray(lat), 3)
    ulo, ula = np.unique(lo), np.unique(la)
    Z = np.full((ula.size, ulo.size), np.nan)
    Z[np.searchsorted(ula, la), np.searchsorted(ulo, lo)] = v
    return ax.pcolormesh(np.r_[ulo - dh / 2, ulo[-1] + dh / 2], np.r_[ula - dh / 2, ula[-1] + dh / 2], Z, transform=PC, **kw)


class Run:
    """The tables of a run, loaded once."""

    def __init__(self, out):
        self.out, self.tab, self.fig = out, out / "tables", out / "figs"
        self.fig.mkdir(exist_ok=True)
        self.pats = {m: pd.read_csv(self.tab / f"pattern_{m}.csv") for m in C.CFG["background"]["patterns"]}
        self.ft = J.fits()
        self.d = C.crustal(C.catalogue(5.0))
        self.te = self.d.attrs["te"]
        self.b = {u: C.unit_fit(u)["b"] for u in C.UNITS}
        self.T = C.tables()["fit"]
        self.srcs, self.rates, self.fc = {}, {}, {}
        for db in DBS:
            s, rr = F.load(db, pad=C.MODEL["reference"]["fault_pad"])
            self.srcs[db], self.rates[db], self.fc[db] = s, rr, J.fault_classes(s, rr)

    def save(self, fig, name, dpi=150):
        fig.savefig(self.fig / f"{name}.png", dpi=dpi)
        plt.close(fig)

    def models(self, c):
        """Total crustal MFD of a unit on CENTRES for every model of the checks."""
        fit = self.ft[(c, "taper")]
        out = {"catalogue fit": ("0.45", "o", fit)}
        for db in self.fc:
            fm = self.fc[db][c][0]
            out[f"{DB_NAME[db]}, single faults"] = (DB_COLOR[db], "o", fm + J.model_bg(fit, fm, c))
        return out


def maps(R):
    """N(>= 5) per cell of every class and of the four together, one figure per declustering option."""
    n5 = {c: R.ft[(c, "taper")].sum() for c in C.CLASSES}
    for k, p in R.pats.items():
        v = {c: p[c].to_numpy() * n5[c] for c in C.CLASSES}
        v["all"] = sum(v.values())
        fig = plt.figure(figsize=(17, 10.5), layout="constrained")
        for j, c in enumerate(list(C.CLASSES) + ["all"]):
            ax = mapax(fig, (1, 5, j + 1), EXTENT, labels=j == 0)
            on = v[c] > 0
            im = mesh(ax, p.lon[on], p.lat[on], np.log10(v[c][on]), cmap="pp.lajolla" if "pp.lajolla" in plt.colormaps else "viridis", vmin=-6, vmax=-2, zorder=3, rasterized=True)
            fig.colorbar(im, ax=ax, orientation="horizontal", shrink=0.85, pad=0.02, label="log₁₀ N(≥ 5) per cell and year")
            t = "all crustal classes" if c == "all" else CLASS_NAME[c]
            ax.set_title(f"{t}\nN(≥ 5) {sum(n5.values()) if c == 'all' else n5[c]:.2f} per year", fontsize=11)
        fig.suptitle(f"Crustal rate pattern, {DECL_NAME[k]} declustering", x=0.01, ha="left")
        R.save(fig, f"pattern_{k}")


def catalogue(ax, R, c, b):
    """Observed N(>= M) of class c: cumulative steps (each 0.1 bin over its own completeness period) and the periods as dots."""
    r, T, n = J.observed(R.d, c, b, R.T)
    cum = np.cumsum(r[::-1])[::-1]
    ax.step(C.CENTRES, pos(cum), where="mid", color="0.45", lw=1.4, label="catalogue", zorder=4)
    for i, (lab, m, nn) in enumerate(J.periods(R.d, c, b, R.T)):
        ax.plot(m, nn, "o", ms=4, color=SERIES[i % len(SERIES)], mec="black", mew=0.4, alpha=0.85, zorder=3, label=lab)


def old_events(R, c, b, m):
    """Per 0.1 bin on m, the observed rate of Mw >= 7 before the fit table, out of the fit: each bin over the
    historical step of its magnitude, unit and magnitude-error weights."""
    d = R.d
    w = C.weight(d, c) * C.G.magw(d.mw_sigma.fillna(0).to_numpy(), b)
    k = np.rint((d.mw.to_numpy() - m[0]) / C.DM).astype(int)
    out = np.zeros(m.size)
    for i, x in enumerate(m):
        st = [(M, yy) for M, yy in CK["hist"] if x >= M - 1e-6]
        if st:
            y = max(st)[1]
            out[i] = w[(k == i) & (d.t.to_numpy() >= y)].sum() / (R.te - y)
    return out


def mfds(R):
    """Class fits against the catalogue: cumulative steps, the completeness periods as dots, the tapered and cut
    lists, the 5-95 % band of the tapered line from the (a, b) covariance of the fit."""
    fig, axs = plt.subplots(1, 4, figsize=(19, 5.6), layout="constrained", sharey=True)
    for ax, c in zip(axs, C.CLASSES):
        f = C.fit(c, "taper")
        q = f["row"]
        catalogue(ax, R, c, f["b"])
        nn = R.ft[(c, "taper")]
        x = C.CENTRES - C.DM / 2
        cn = np.cumsum(nn[::-1])[::-1]
        if "var_a" in q:
            sd = 1.645 * np.sqrt(q.var_a + x ** 2 * q.var_b - 2 * x * q.cov_ab)
            ax.fill_between(x, cn * 10 ** -sd, cn * 10 ** sd, color="0.55", alpha=0.3, lw=0, label="(a, b) 5–95 %", zorder=2)
        for sh, ls, lab in (("taper", "-", "tapered"), ("trunc", "--", "cut")):
            r = R.ft[(c, sh)]
            ax.plot(x, pos(np.cumsum(r[::-1])[::-1]), color="black", ls=ls, lw=1.6, label=lab, zorder=5)
        darkgrid(ax)
        ax.set_title(f"{CLASS_NAME[c]}, b {f['b']:.2f}, Mmax {f['mmax_bin']:.1f}", fontsize=12)
        ax.set_xlabel("Mw")
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 20)
        ax.set_xlim(4.9, 8.5)
    axs[0].set_ylabel("N(≥ Mw) per year")
    axs[0].legend(fontsize=9, loc="lower left", frameon=False)
    fig.suptitle("Crustal sources against the catalogue", x=0.01, ha="left")
    R.save(fig, "mfd_classes")


def kernel_ll(R):
    """Test log-likelihood against n relative to the best, per class and declustering option."""
    cal = pd.read_csv(R.tab / "calibration.csv")
    pick = pd.read_csv(R.tab / "kernel_n.csv")
    opts = C.CFG["background"]["patterns"]
    cands = C.CFG["background"]["calibration"]["cands"]
    fig, axs = plt.subplots(1, len(opts), figsize=(6 * len(opts), 4.8), sharey=True, layout="constrained")
    for ax, k in zip(np.ravel(axs), opts):
        for c in list(C.CLASSES) + ["crustal"]:
            q = cal[(cal.option == k) & (cal.unit == c)].sort_values("n")
            name, col = (CLASS_NAME[c], CLASS_COLOR[c]) if c in C.CLASSES else ("all crustal (reference)", "0.4")
            ax.plot(q.n, q.dloglik, "--" if c == "crustal" else "-", marker="o", ms=4, color=col, label=f"{name} ({q.test.iloc[0]:.0f} test events)")
            if c in C.CLASSES:
                bq = q[q.n == int(pick[(pick.option == k) & (pick.unit == c)].n.iloc[0])]
                ax.plot(bq.n, bq.dloglik, "o", ms=9, mfc="none", mec=col, mew=1.5)
        ax.axvspan(0.85, C.CFG["background"]["calibration"]["n_min"] * 0.9, color="0.93", zorder=0, lw=0)
        ax.set_xscale("log")
        ax.set_xlim(0.85, 118)
        ax.set_xticks(cands, [str(n) for n in cands])
        ax.minorticks_off()
        ax.set_ylim(-25, 2)
        ax.axhline(-2, color="0.6", lw=0.8, ls=":")
        ax.set_xlabel("kernel n (neighbour of the bandwidth)")
        ax.set_title(f"{DECL_NAME[k]} declustering")
        ax.legend(fontsize=8, loc="lower left", frameon=False)
    np.ravel(axs)[0].set_ylabel("test log-likelihood − best")
    fig.suptitle("Crustal kernel calibration: events before 2010 against 2010 to the end (circled: n used; shaded: scored, not chosen)", x=0.01, ha="left")
    R.save(fig, "kernel_loglik")


def grid_events(R):
    """The crustal grid against the complete events of every class: filled inside the grid, open outside."""
    import shapely
    from matplotlib.colors import to_rgba
    from .smooth import cells
    g = C.grid()
    h = DH / 2
    poly = shapely.union_all([shapely.box(x - h, y - h, x + h, y + h) for x, y in zip(g.lon, g.lat)]).buffer(0.01).buffer(-0.01)
    d = BG.events()
    d = d[d.complete]
    ins = cells(g.lon.to_numpy(), g.lat.to_numpy(), d.lon.to_numpy(), d.lat.to_numpy()) >= 0
    fig = plt.figure(figsize=(17, 10.5), layout="constrained")
    for j, c in enumerate(C.CLASSES):
        ax = mapax(fig, (1, 4, j + 1), [-77.0, -63.0, -59.0, -17.0], labels=j == 0)
        for q in getattr(poly, "geoms", [poly]):
            x, y = q.exterior.xy
            ax.fill(x, y, color="0.15", alpha=0.15, lw=0, transform=PC, zorder=2)
            ax.plot(x, y, color="0.15", lw=1.2, transform=PC, zorder=3)
        w = d[f"W_{c}"].to_numpy()
        col = CLASS_COLOR[c]
        for k, lab in enumerate(("inside the grid", "outside the grid")):
            s = (w > 0) & (ins if k == 0 else ~ins)
            ec = np.tile(to_rgba(col), (s.sum(), 1))
            ec[:, 3] = np.clip(w[s], 0.5, 1)
            fc = ec.copy() if k == 0 else np.zeros_like(ec)
            ax.scatter(d.lon[s], d.lat[s], s=6 * 2.2 ** (d.mw[s] - 4), facecolors=fc, edgecolors=ec, lw=1.0, transform=PC, zorder=5, label=lab)
        out = w[~ins].sum() / w.sum() if w.sum() else 0
        ax.set_title(f"{CLASS_NAME[c]}\n{w.sum():.0f} events by weight, {out:.0%} outside the grid", fontsize=11)
        if j == 0:
            ax.legend(loc="lower left", fontsize=9, frameon=True)
    fig.suptitle("Crustal grid against the complete events (size by Mw, opacity by class weight)", x=0.01, ha="left")
    R.save(fig, "grid_events")


def joins(R, db="A"):
    """The model per region, as rates per 0.1 bin: the regional fit, the observed table-corrected rates, the faults
    (mean and range of the branches), the background of the files (cut where faults are mapped, joined offshore) and
    the model in the files (Pablo, 29 Nov: simple labels, the table-corrected rate only)."""
    m = C.CENTRES
    fig, axs = plt.subplots(2, 3, figsize=(15, 9.6), layout="constrained", sharey=True)
    for ax, c in zip(axs.ravel(), REGIONS):
        fit, (fm, fb) = R.ft[(c, "taper")], R.fc[db][c]
        bg = J.model_bg(fit, fm, c)
        obs = J.observed(R.d, c, R.b[c], R.T)[0]
        cc = CLASS_COLOR[C.unit_class(c)]
        ax.plot(m, pos(fit), "--", color=cc, lw=1.6, label="Fit", zorder=3)
        ax.fill_between(m, pos(fb.min(0)), pos(fb.max(0)), color=SERIES[1], alpha=0.2, lw=0, label="Faults, range of the branches", zorder=2)
        ax.plot(m, pos(fm), color=SERIES[1], lw=1.8, label="Faults, mean", zorder=5)
        ax.plot(m, pos(bg), color=cc, lw=1.8, label="Background in the files", zorder=5)
        ax.plot(m, pos(bg + fm), color="black", lw=1.4, label="Model in the files", zorder=6)
        ko = obs > 0
        ax.plot(m[ko], obs[ko], "o", ms=5, mfc="white", mec=cc, mew=1.2, zorder=7, label="Observed")
        ax.axvline(J.CUT - 0.05, color="0.6", lw=0.8, ls=":")
        darkgrid(ax)
        ax.text(0.98, 0.98, f"{UNIT_NAME[c]}\n{DB_NAME[db]}, single faults\nN(≥ 6): fit {J.nge(fit, 6.0):.3f}, faults {J.nge(fm, 6.0):.3f}", transform=ax.transAxes, ha="right", va="top", fontsize=8)
        ax.set_xlabel("Mw")
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 1)
        ax.set_xlim(4.9, 8.4)
    axs[0, 0].set_ylabel("Events per year in the 0.1 bin")
    axs[1, 0].set_ylabel("Events per year in the 0.1 bin")
    axs[0, 0].legend(fontsize=8, loc="lower left", frameon=False)
    R.save(fig, f"join_{db}")


def arc_test(R):
    """The count test of the single faults per database in the Liquiñe–Ofqui region and the inland forearc: the
    distribution of the expected Mw >= 6 over the fault branches against the observed count and its Poisson band."""
    t = pd.read_csv(R.tab / "count_test.csv")
    bq = pd.read_csv(R.tab / "count_branches.csv")
    dbs = list(DBS)
    units = ["lofs", "forearc_inland"]
    fig, axs = plt.subplots(len(units), len(dbs), figsize=(5 * len(dbs), 4.6 * len(units)), layout="constrained", squeeze=False)
    for row, u in zip(axs, units):
        bmax = bq[(bq.cls == u) & bq.db.isin(dbs)].expected.max()
        edges = np.logspace(-1, np.log10(max(bmax, 1) * 1.2), 30)
        for a, db in zip(row, dbs):
            x = bq[(bq.cls == u) & (bq.db == db)]
            r = t[(t.cls == u) & (t.db == db) & (t.band == "≥ 6.0")].iloc[0]
            a.hist(x.expected, bins=edges, weights=x.weight, color=SERIES[0], alpha=0.75, label="fault branches (weight)")
            lo, hi = stats.poisson.ppf([0.05, 0.95], r.observed)
            a.axvspan(max(lo, 0.1), hi, color="0.88", zorder=0, label="Poisson 5–95 % of the observed count")
            a.axvline(r.observed, color="k", lw=2, label="observed (weighted)")
            a.axvline(r.fit, color="k", lw=1, ls="--", label="regional fit")
            a.set_xscale("log")
            a.set_title(f"{UNIT_NAME[u]}, {DB_NAME[db]}\n{r.weight_pass:.0%} of the branches pass", fontsize=10)
            a.set_xlabel("events of Mw ≥ 6 expected inside the completeness table")
    axs[0, 0].legend(fontsize=8.5, loc="upper left")
    R.save(fig, "count_test")


def arc_join(R):
    """The Liquiñe–Ofqui region (arc south of 38° S) with the single faults, one panel per fault database: rates per 0.1
    bin of the regional fit, the faults, the background of the files (cut) and their sum, with the observed rates."""
    m = C.CENTRES
    fit = R.ft[("lofs", "taper")]
    obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
    fig, ax = plt.subplots(1, len(DBS), figsize=(5.3 * len(DBS), 5.2), sharey=True, layout="constrained", squeeze=False)
    ax = ax[0]
    for a, db in zip(ax, DBS):
        fm = R.fc[db]["lofs"][0]
        bg = J.model_bg(fit, fm, "lofs")
        a.plot(m, pos(fit), color="0.55", lw=2.5, label="catalogue fit")
        a.plot(m, pos(fm), color=SERIES[1], lw=2, marker="o", ms=3, label="faults")
        a.plot(m, pos(bg), color=CLASS_COLOR["arc"], lw=2, marker="o", ms=3, label="background")
        a.plot(m, pos(bg + fm), color="k", lw=1.2, ls="--", label="faults + background")
        a.plot(m, pos(obs), "s", color="k", mfc="white", ms=5, label="observed")
        a.axvline(5.95, color="0.75", lw=0.8)
        a.set_yscale("log")
        a.set_xlim(4.9, 8.6)
        a.set_ylim(1e-5, 1)
        a.set_xlabel("Mw (0.1 bins)")
        a.set_title(DB_NAME[db])
    ax[0].set_ylabel("events per year in the bin")
    ax[0].legend(fontsize=9, loc="lower left")
    fig.suptitle(f"{UNIT_NAME['lofs']}: regional fit, single faults and background, fault Mmax by Leonard (2014)", x=0.01, ha="left")
    R.save(fig, "lofs_join_leonard")


def share_map(R):
    """Fault share of N(>= 6) per 0.5 degree cell (faults over faults plus background), single faults per database."""
    g = R.pats[C.MODEL["reference"]["pattern"]]
    sc = CK["share_cell"]
    e = np.arange(-80, -59.9, sc), np.arange(-58, -16.9, sc)
    fig = plt.figure(figsize=(4.7 * len(DBS), 10.5), layout="constrained")
    for j, db in enumerate(DBS):
        bg = np.zeros(len(g))
        for c in C.CLASSES:
            bg += g[c].to_numpy() * J.nge(J.background(R.ft[(c, "taper")], R.fc[db][c][0]), 6.0)
        n6 = F.n_ge(np.tensordot(F.W, R.rates[db], axes=(0, 1)), 6.0)
        p, v = J.fault_points(R.srcs[db], n6)
        hb = np.histogram2d(g.lon, g.lat, e, weights=bg)[0]
        hf = np.histogram2d(p[:, 0], p[:, 1], e, weights=v)[0]
        ok = np.histogram2d(g.lon, g.lat, e)[0] > 0
        sh = np.where(ok & (hb + hf > 0), hf / np.where(hb + hf > 0, hb + hf, 1), np.nan)
        ax = mapax(fig, (1, len(DBS), j + 1), EXTENT, labels=j == 0)
        im = ax.pcolormesh(e[0], e[1], sh.T, transform=PC, cmap="viridis", vmin=0, vmax=1, zorder=3, rasterized=True)
        fig.colorbar(im, ax=ax, orientation="horizontal", shrink=0.85, pad=0.02, label="fault share of N(≥ 6)")
        ax.set_title(f"{DB_NAME[db]}, single faults", fontsize=11)
    fig.suptitle("Crustal faults: share of the rate of Mw ≥ 6 per 0.5° cell (faults / (faults + background))", x=0.01, ha="left")
    R.save(fig, "check_fault_share_map")


def counts(R):
    """Per class: expected N(>= M) in the observation window of M for every model, with its Poisson 5-95 % range,
    against the observed weighted count."""
    fig, axs = plt.subplots(2, 3, figsize=(16, 10.5), layout="constrained")
    for ax, c in zip(axs.ravel(), REGIONS):
        mo = R.models(c)
        dx = np.linspace(-0.15, 0.15, len(mo))
        for i, M in enumerate(MS):
            y = start(M)
            obs = C.hist_count(R.d, c, R.b[c], M, y)
            ax.plot([i - 0.25, i + 0.25], [obs, obs], color="k", lw=2.5, zorder=6, label="observed" if i == 0 else None)
            for x, (lab, (col, mk, r)) in zip(dx, mo.items()):
                e = J.nge(r, M) * (R.te - y)
                lo, hi = stats.poisson.ppf([0.05, 0.95], e)
                ax.plot([i + x, i + x], [max(lo, 0.05), max(hi, 0.05)], color=col, lw=4, alpha=0.35, zorder=3)
                ax.plot(i + x, e, mk, color=col, mec="k", mew=0.4, ms=6, zorder=4, label=lab if i == 0 else None)
        ax.set_xticks(range(len(MS)), [f"≥ {M:g}\n{start(M):.0f}–" for M in MS])
        ax.set_yscale("log")
        ax.set_ylim(0.05, 1e3)
        darkgrid(ax)
        ax.set_title(UNIT_NAME[c], fontsize=12)
        ax.legend(fontsize=8, loc="upper right", frameon=False)
    axs[0, 0].set_ylabel("events in the window (bar: Poisson 5–95 % of the model)")
    axs[1, 0].set_ylabel("events in the window (bar: Poisson 5–95 % of the model)")
    fig.suptitle("Crustal models against the catalogue per region: counts above each magnitude in its observation window (single faults)", x=0.01, ha="left")
    R.save(fig, "check_counts")


def moments(R):
    """Per class: observed seismic moment rate against the fit, the faults alone and faults plus background."""
    d = R.d
    m0 = C.G.moment(d.mw.to_numpy())
    fig, axs = plt.subplots(1, 4, figsize=(19, 5.8), layout="constrained", sharey=True)
    y1 = Y0
    for ax, c in zip(axs, C.CLASSES):
        w = d[f"W_{c}"].to_numpy()
        ys = np.array([start(round(x, 1)) for x in d.mw.to_numpy()])
        ok = d.t.to_numpy() >= ys
        bars = {"observed, windows by magnitude": float((w * m0 / (R.te - ys))[ok].sum()),
                f"observed, {y1:.0f}–": float((w * m0)[d.t.to_numpy() >= y1].sum() / (R.te - y1)),
                "catalogue fit": J.mom(R.ft[(c, "taper")])}
        cols = ["k", "0.35", "0.6"]
        for db in R.fc:
            fm = R.fc[db][c][0]
            bars[f"{DB_NAME[db]}: faults"] = J.mom(fm)
            bars[f"{DB_NAME[db]}: faults + background"] = J.mom(fm + J.background(R.ft[(c, 'taper')], fm))
            cols += [DB_COLOR[db], DB_COLOR[db]]
        for i, ((lab, v), col) in enumerate(zip(bars.items(), cols)):
            ax.bar(i, v, color=col, edgecolor="k", lw=0.5, alpha=0.85, hatch=".." if "background" in lab else "")
        ax.set_xticks(range(len(bars)), list(bars), rotation=60, ha="right", fontsize=8.5)
        ax.set_yscale("log")
        darkgrid(ax)
        ax.set_title(CLASS_NAME[c], fontsize=12)
    axs[0].set_ylabel("seismic moment rate [N m / yr]")
    fig.suptitle("Crustal moment rates: catalogue (windows by magnitude) against the models (dotted: with background)", x=0.01, ha="left")
    R.save(fig, "check_moments")


def near_share(R):
    """Per class: the share of the observed Mw >= 6 weight within near_km of a fault of each database against the
    model share of N(>= 6) on faults."""
    d = R.d[R.d.mw >= 5.95]
    p = J.xyz(d.lon.to_numpy(), d.lat.to_numpy())
    tr = J.trees(R.srcs)
    near = {db: np.array([min(t.query(q)[0] for t in tr[db]) for q in p]) <= CK["near_km"] for db in R.srcs}
    fig, axs = plt.subplots(1, 4, figsize=(18, 5.6), layout="constrained", sharey=True)
    for ax, c in zip(axs, C.CLASSES):
        w = d[f"W_{c}"].to_numpy()
        rows = []
        for db in R.fc:
            fm = R.fc[db][c][0]
            tot = fm + J.background(R.ft[(c, "taper")], fm)
            for y in (Y0, CK["hist"][0][1]):
                k = d.t.to_numpy() >= y
                rows.append((db, f"observed since {y:.0f}", float((w * near[db])[k].sum() / max(w[k].sum(), 1e-9)), float(w[k].sum())))
            rows.append((db, "model", J.nge(fm, 6.0) / J.nge(tot, 6.0), np.nan))
        for i, (db, lab, v, n) in enumerate(rows):
            ax.bar(i, v, color=DB_COLOR[db], alpha=0.35 if lab.startswith("observed") else 0.9, edgecolor="k", lw=0.5, hatch="//" if "1905" in lab else "")
            if lab.startswith("observed"):
                ax.text(i, v + 0.02, f"{n:.1f}", ha="center", fontsize=7.5)
        ax.set_xticks(range(len(rows)), [f"{DB_NAME[r[0]]}: {r[1]}" for r in rows], rotation=60, ha="right", fontsize=8)
        ax.set_ylim(0, 1.08)
        darkgrid(ax)
        ax.set_title(CLASS_NAME[c], fontsize=12)
    axs[0].set_ylabel("share of Mw ≥ 6 on faults")
    fig.suptitle(f"Crustal faults: observed Mw ≥ 6 within {CK['near_km']:g} km of a trace against the model share of N(≥ 6) on faults (numbers: observed events by weight)", x=0.01, ha="left")
    R.save(fig, "check_near_share")


def mf_arc(R):
    """The multi-fault branches on the LOFS region, one figure per partition method, one panel per scaling law: the
    model in the files (faults + the seismicity model) for each psi, the rows dashed, the fit and the observed
    table-corrected rates (Pablo, 29 Nov: simple labels, only the table-corrected rate)."""
    t = pd.read_csv(R.tab / "mf_branches.csv")
    t = t[t.rates == "full"] if "rates" in t else t
    z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
    MF = C.CFG["multifault"]
    m, fit = C.CENTRES, R.ft[("lofs", "taper")]
    obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
    sA = R.srcs["A"]
    inreg = J.unit_masks(sA)["lofs"] & ~sA.fid.isin(set(z["lofs_fid"])).to_numpy()
    bgc = J.model_bg(fit, None, "lofs")
    ref = (t.thickness == MF["thickness"][0]) & (t.jump == MF["jump"]) & t.coulomb
    names = {"sherifs": "SHERIFS", "u3": "Inversion"}
    rowlab = lambda r: (f"Row: {r.thickness:g} km" if r.thickness != MF["thickness"][0] else f"Row: jump {r.jump:g} km" if r.jump != MF["jump"] else "Row: no Coulomb filter")
    # the off-system faults: inside the run (`<name>_x`) or single sources at their shape mean
    def others(name, p):
        if f"{name}_x" in z.files:
            return J.on_centres(z[f"{name}_x"].sum(axis=0))
        j = [i for i, (pp, zz, k) in enumerate(F.BR) if pp == p]
        return J.on_centres(R.rates["A"][inreg][:, j].mean(axis=1).sum(axis=0))
    c_obs = CLASS_COLOR["arc"]
    for me in sorted(t.method.unique()):
        fig, axs = plt.subplots(1, len(MF["scaling"]), figsize=(5.2 * len(MF["scaling"]), 5.2), layout="constrained", sharey=True)
        for ax, sc in zip(np.ravel(axs), MF["scaling"]):
            ax.plot(m, pos(fit), "--", color=c_obs, lw=1.6, zorder=3, label="Fit")
            tag = [f"{names.get(me, me)}, {sc}", f"{MF['thickness'][0]:g} km, jump {MF['jump']:g} km, Coulomb filter"]
            for col, p in zip(SERIES, C.FM["psi"]):
                q = t[(t.scaling == sc) & (t.psi == p) & ref & (t.method == me)]
                if not len(q):
                    continue
                r = q.iloc[0]
                v = J.on_centres(z[r["name"]].sum(axis=0)) + others(r["name"], p) + bgc
                ax.plot(m, pos(v), color=col, lw=1.8, zorder=5, label=f"Model, ψ {p:g}")
                tag.append(f"ψ {p:g}: top {r.top:.1f}, P({MF['test']['m']:g}) {r.p_test:.2f}")
            for r in t[(t.scaling == sc) & (t.method == me) & ~ref].itertuples():
                v = J.on_centres(z[r.name].sum(axis=0)) + others(r.name, r.psi) + bgc
                ax.plot(m, pos(v), color="0.35", lw=0.9, ls="--", zorder=4, label=rowlab(r))
            ko = obs > 0
            ax.plot(m[ko], obs[ko], "o", ms=5, mfc="white", mec=c_obs, mew=1.2, zorder=7, label="Observed")
            ax.axvline(J.CUT - 0.05, color="0.6", lw=0.8, ls=":")
            ax.text(0.98, 0.98, "\n".join(tag), transform=ax.transAxes, ha="right", va="top", fontsize=7.5)
            darkgrid(ax)
            ax.set_yscale("log")
            ax.set_ylim(1e-5, 1)
            ax.set_xlim(4.9, 8.4)
            ax.set_xlabel("Mw")
        np.ravel(axs)[0].set_ylabel("Events per year in the 0.1 bin")
        np.ravel(axs)[0].legend(fontsize=7.5, loc="lower left", frameon=False)
        R.save(fig, f"mf_arc_{me}")


def lofs_model(R, me="sherifs"):
    """
    The Liquiñe–Ofqui region as one model (Pablo, 28 and 29 Nov): the seismicity model from Mw 5 (to the cut, the fit
    above it dashed), the single-fault model of every fault of the region as a band (the six MFD shapes), the model
    that comes out of the partition method for the system (the reference scaling law as a line, the three laws as a
    band, the line split into one-trace and linked ruptures), the off-system faults, their sum as the fault model in
    the files, verticals at the largest single-fault Mmax and the top magnitude, and the observed table-corrected
    rates. `me`: the partition method (the reference method as `lofs_model`, another as `lofs_model_<me>`).
    """
    MN = {"sherifs": "SHERIFS", "u3": "Inversion"}.get(me, me)
    t = pd.read_csv(R.tab / "mf_branches.csv")
    t = t[t.rates == "full"] if "rates" in t else t
    z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
    MF, RF = C.CFG["multifault"], C.MODEL["reference"]
    m, fit = C.CENTRES, R.ft[("lofs", "taper")]
    obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
    sA, rA = R.srcs["A"], R.rates["A"]
    inreg = J.unit_masks(sA)["lofs"]
    lofs = sA.fid.isin(set(z["lofs_fid"])).to_numpy()
    nl, no = int(lofs.sum()), int((inreg & ~lofs).sum())
    psi, zs = RF["psi"], C.FM["thickness"][0]
    ref = (t.thickness == MF["thickness"][0]) & (t.jump == MF["jump"]) & t.coulomb & (t.method == me) & (t.psi == psi)
    # the background of this method's files runs to the first bin its faults fill (decision 17; 6.0 for SHERIFS)
    mcut = float(t[ref].mmin_fill.max()) if "mmin_fill" in t and ref.any() else J.CUT
    bgc = J.model_bg(fit, None, "lofs", mcut)
    cum = lambda v: np.cumsum(v[::-1])[::-1]
    jb = {k: next(i for i, (p, zz, kk) in enumerate(F.BR) if p == psi and zz == zs and kk == k) for k in F.SHAPES}
    sf = np.array([J.on_centres(rA[inreg][:, jb[k]].sum(axis=0)) for k in F.SHAPES])
    oth = J.on_centres(rA[inreg & ~lofs][:, list(jb.values())].mean(axis=1).sum(axis=0))
    rows = {sc: t[ref & (t.scaling == sc)] for sc in MF["scaling"]}
    names = {sc: q.iloc[0]["name"] for sc, q in rows.items() if len(q)}
    sysr = {sc: J.on_centres(z[nm].sum(axis=0)) for sc, nm in names.items()}
    tops = {sc: float(rows[sc].iloc[0].top) for sc in sysr}
    rs = RF["scaling"]
    sref, vref = sysr[rs], z[names[rs]]
    if f"{names[rs]}_x" in z.files:
        oth = J.on_centres(z[f"{names[rs]}_x"].sum(axis=0))
    sys_lo, sys_hi = np.min(list(sysr.values()), axis=0), np.max(list(sysr.values()), axis=0)
    fmod = sref + oth
    mx1 = float(sA[f"mmax{zs:g}"][inreg].max())
    lo, up, fm = m < mcut - 0.06, m >= mcut - 0.06, m >= F.MMIN - 0.06
    c_obs, c_sf, c_me, c_ot = CLASS_COLOR["arc"], SERIES[0], SERIES[1] if me == "sherifs" else SERIES[3], SERIES[2]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.6), layout="constrained")
    # cumulative curves start at the first filled bin of their series (no plateau below it, Pablo, 30 Nov)
    cumf = lambda v: np.where(np.arange(len(v)) >= int(np.argmax(np.asarray(v) > 0)), cum(v), np.nan) if (np.asarray(v) > 0).any() else cum(v)
    for ax, f, yl, inc in ((axs[0], lambda v: v, "Events per year in the 0.1 bin", True), (axs[1], cumf, "Events per year, Mw ≥ M", False)):
        if inc:
            ax.plot(m[lo], pos(bgc)[lo], "--", color=c_obs, lw=2.2, zorder=3, label=f"Seismicity model (fit, cut at Mw {mcut:g})")
            ax.plot(m[up], pos(fit)[up], ":", color=c_obs, lw=1.2, zorder=3, label="Fit above the cut")
        else:
            ax.plot(m, pos(cum(fit)), ":", color=c_obs, lw=1.2, zorder=3, label="Fit")
            ax.plot(m, pos(cum(bgc + fmod)), "-", color=c_obs, lw=2.2, zorder=3, label="Model, seismicity and faults")
        fs = np.array([f(v) for v in sf])
        ax.fill_between(m[fm], pos(fs.min(0))[fm], pos(fs.max(0))[fm], color=c_sf, alpha=0.25, lw=0, zorder=4, label=f"Single-fault model, {len(F.SHAPES)} shapes")
        ax.fill_between(m[fm], pos(f(sys_lo))[fm], pos(f(sys_hi))[fm], color=c_me, alpha=0.3, lw=0, zorder=5, label=f"{MN}, {len(sysr)} scaling laws")
        ax.plot(m[fm], pos(f(sref))[fm], color=c_me, lw=2, zorder=6, label=f"{MN}, {rs}")
        ax.plot(m[fm], pos(f(J.on_centres(vref[:nl].sum(axis=0))))[fm], color=c_me, lw=1, ls=":", zorder=5, label="   One-trace ruptures")
        ax.plot(m[fm], pos(f(J.on_centres(vref[nl:].sum(axis=0))))[fm], color=c_me, lw=1, ls="-.", zorder=5, label="   Linked ruptures")
        ax.plot(m[fm], pos(f(oth))[fm], color=c_ot, lw=1.6, ls="--", zorder=6, label=f"Off-system faults ({no})")
        ax.plot(m[fm], pos(f(fmod))[fm], color="k", lw=2.2, zorder=7, label="Fault model in the files")
        for tp in sorted(set(tops.values())):
            ax.axvline(tp, color=c_me, lw=0.8, ls="--", zorder=2)
            ax.text(tp + 0.02, 1.3e-5, f"Top {tp:.1f} ({', '.join(sc for sc, v in tops.items() if v == tp)})", rotation=90, fontsize=6.5, color=c_me, va="bottom", ha="left")
        ax.axvline(mx1, color="0.3", lw=0.8, ls="--", zorder=2)
        ax.text(mx1 - 0.02, 1.3e-5, f"Largest single-fault Mmax {mx1:.1f}", rotation=90, fontsize=6.5, color="0.3", va="bottom", ha="right")
        ko = obs > 0
        if inc:
            ax.plot(m[ko], obs[ko], "o", ms=5, mfc="white", mec=c_obs, mew=1.2, zorder=8, label="Observed")
        else:
            ax.plot(m[ko], cum(obs)[ko], "o", ms=5.5, color=c_obs, mec="white", mew=0.8, zorder=8, label="Observed")
        darkgrid(ax)
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 1)
        ax.set_xlim(4.9, 8.4)
        ax.set_xlabel("Mw")
        ax.set_ylabel(yl)
    axs[1].legend(fontsize=7, loc="lower left", frameon=False)
    axs[0].text(0.02, 0.02, f"{UNIT_NAME['lofs']}\n{MN}, ψ {psi:g}, {MF['thickness'][0]:g} km, jump {MF['jump']:g} km, Coulomb filter", transform=axs[0].transAxes, ha="left", va="bottom", fontsize=7.5)
    R.save(fig, "lofs_model" if me == RF["method"] else f"lofs_model_{me}")


def coupling(R):
    """
    Effective coupling per method in the Liquiñe–Ofqui region (CR_02 Part A): N(>= 6) against psi per method with the
    fit and the observed count, and the effective coupling c = psi x (1 - unspent) against psi.
    """
    t = pd.read_csv(R.tab / "coupling.csv")
    cf = pd.read_csv(R.tab / "coupling_fit.csv")
    lo, hi = cf[cf.target == "observed_crustal_table_lo"].N6_target.iloc[0], cf[cf.target == "observed_crustal_table_hi"].N6_target.iloc[0]
    col = {"single": SERIES[0], "sherifs": SERIES[1], "u3": SERIES[3]}
    name = {"single": "Single faults", "sherifs": "SHERIFS", "u3": "Inversion"}
    ls = {"Le2010": "-", "WC1994": "--", "HB08": ":"}
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 5), layout="constrained")
    ax = axs[0]
    ax.axhspan(lo, hi, color=CLASS_COLOR["arc"], alpha=0.15, lw=0, label="Observed since the crustal table, 16–84 %")
    ax.axhline(t.fit_N6.iloc[0], color=CLASS_COLOR["arc"], lw=2, ls="--", label="Fit")
    ax.axhline(t.obs_N6.iloc[0], color=CLASS_COLOR["arc"], lw=1, label="Observed")
    s = t[t.method == "single"].sort_values("psi")
    ax.fill_between(s.psi, s.N6_lo, s.N6_hi, color=col["single"], alpha=0.25, lw=0)
    ax.plot(s.psi, s.N6, "o-", color=col["single"], label=f"{name['single']}, 6 shapes")
    for me in ("sherifs", "u3"):
        for sc, g in t[t.method == me].groupby("scaling"):
            g = g.sort_values("psi")
            ax.plot(g.psi, g.N6, "o", ls=ls.get(sc, "-"), color=col[me], label=f"{name[me]}, {sc}")
    ax.set_xlabel("ψ"); ax.set_ylabel("Events per year, Mw ≥ 6")
    ax.set_xlim(0.5, 1.05); ax.set_yscale("log"); ax.set_ylim(0.02, 1.2)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", ncol=2); darkgrid(ax)
    ax = axs[1]
    ax.plot([0, 1.05], [0, 1.05], color="0.6", lw=1, ls="--", label="c = ψ, nothing unspent")
    for me in ("single", "sherifs", "u3"):
        for sc, g in t[t.method == me].groupby("scaling"):
            g = g.sort_values("psi")
            ax.plot(g.psi, g.c, "o", ls=ls.get(sc, "-"), color=col[me], label=f"{name[me]}, {sc}")
    for me in ("single", "sherifs"):
        for i, q in enumerate(cf[(cf.method == me) & (cf.target == "fit")].itertuples()):
            ax.plot(q.psi, q.c, "D", color=col[me], ms=7, mec="k", mew=0.8, label=f"{name[me]}, ψ fitted to the fit" if i == 0 else None)
            ax.annotate(f"{q.scaling if me != 'single' else ''} ψ {q.psi:.2f}".strip(), (q.psi, q.c), xytext=(6, -4), textcoords="offset points", fontsize=6.5, color=col[me])
    ax.set_xlabel("ψ"); ax.set_ylabel("Effective coupling c")
    ax.set_xlim(0, 1.05); ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left"); darkgrid(ax)
    R.save(fig, "coupling")


def mf_map(R):
    """Map of the Liquiñe–Ofqui traces coloured by the share of their slip budget spent in linked ruptures (reference
    branch), width by slip rate; Mw >= 6.5 arc events as stars."""
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    from . import multifault as MFm
    t = pd.read_csv(R.tab / "mf_branches.csv")
    t = t[t.rates == "full"] if "rates" in t else t
    z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
    MF = C.CFG["multifault"]
    ref = C.MODEL["reference"]
    r = t[(t.scaling == ref["scaling"]) & (t.psi == ref["psi"]) & (t.thickness == ref["mf_thickness"]) & (t.jump == ref["jump"]) & t.coulomb & (t.method == ref["method"])].iloc[0]
    sl = MFm.system("lofs", "A")
    rates = z[r["name"]]
    nf = len(sl)
    sc = rates[nf:]
    chains, _ = MFm.scenarios(sl, "lofs", ref["jump"], ref["coulomb"])
    bud = MFm.budget(sl, ref["psi"])
    W = ref["mf_thickness"] / np.sin(np.radians(sl.dip.to_numpy()))
    used = np.zeros(nf)
    for mem, x in zip(chains, sc):
        if x.sum() > 0:
            mo = (x * F.m0(C.FC)).sum()
            A = (sl.L.to_numpy()[list(mem)] * W[list(mem)]).sum() * 1e6
            used[list(mem)] += mo / (F.MU * A) * 1e3
    share = np.where(bud > 0, used / bud, 0)
    d = R.d[(R.d.W_arc > 0.3) & (R.d.mw >= 6.45) & (R.d.lat < -37.5) & (R.d.lat > -48)]
    cm, nrm = plt.get_cmap("viridis"), Normalize(0, 1)
    fig = plt.figure(figsize=(7.5, 9.5), layout="constrained")
    ax = mapax(fig, (1, 1, 1), [-76.0, -70.5, -48.0, -37.5])
    for q in R.srcs["A"][~R.srcs["A"].fid.isin(sl.fid).to_numpy() & R.srcs["A"].cls.isin(["arc", "patagonia"]).to_numpy()].itertuples():
        tr = np.asarray(q.trace)
        ax.plot(tr[:, 0], tr[:, 1], color="0.45", lw=0.8, transform=PC, zorder=3)
    for i, q in enumerate(sl.itertuples()):
        tr = np.asarray(q.trace)
        ax.plot(tr[:, 0], tr[:, 1], color=cm(nrm(share[i])), lw=0.8 + 0.5 * q.sr, transform=PC, zorder=4, solid_capstyle="round")
    ax.scatter(d.lon, d.lat, s=40 * 2.2 ** (d.mw - 7), marker="*", color=SERIES[3], edgecolor="k", lw=0.5, transform=PC, zorder=6)
    for e in d.itertuples():
        ax.annotate(f"{e.time[:4]} {e.mw:.1f}", (e.lon, e.lat), xytext=(5, -3), textcoords="offset points", fontsize=8, transform=PC, zorder=7)
    fig.colorbar(ScalarMappable(nrm, cm), ax=ax, orientation="horizontal", shrink=0.6, pad=0.02, label="share of the slip budget spent in linked ruptures")
    ax.set_title(f"{r['name']}: {int((sc.sum(axis=1) > 0).sum())} chains with rate, top {r.top:.1f}, slip left {r.slip_left:.2f}", fontsize=10)
    R.save(fig, "mf_map")


def run(out=None):
    apply(size=10)
    R = Run(out or C.out_dir())
    for f in (maps, mfds, kernel_ll, grid_events, arc_test, arc_join, share_map, counts, moments, near_share):
        print(f.__name__, flush=True)
        f(R)
    for db in R.fc:
        joins(R, db)
    if (R.tab / "mf_branches.csv").exists():
        for f in (mf_arc, mf_map, lofs_model) + ((coupling,) if (R.tab / "coupling.csv").exists() else ()):
            print(f.__name__, flush=True)
            f(R)
        for me in C.MODEL["tree"]["method"]["options"]:
            if me != C.MODEL["reference"]["method"]:
                lofs_model(R, me)
    print("figures in", R.fig)


if __name__ == "__main__":
    run(C.ROOT / sys.argv[1] if len(sys.argv) > 1 else None)
