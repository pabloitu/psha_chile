"""Figures added on 8 Dec (second round), replotted from existing tables and trial files (nothing is computed anew).

Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/extra.py
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import FAMILY_COLOR, INK, SERIES, apply, darkgrid, maps as M

OUT = Path(__file__).resolve().parents[1] / "figures"
ROOT = M.ROOT
ORANGE = "#e0641e"


def band(size=13):
    """Interface thrusts against the Slab2 top: depth minus slab top, all depths and the best depths
    (psha9.catalog.class_figs.band on cat-27; left panel of registry figure 15 with plain labels)."""
    from psha9.catalog import class_figs as CF
    run = ROOT / "runs/catalog/cat-27"
    c = pd.read_csv(run / "catalog.csv", low_memory=False).merge(pd.read_csv(run / "class_geometry.csv"), on="event_id")
    c["nonquake"] = c.nonquake.fillna("")
    t, x = CF.band(c)
    apply(size=size)
    col = FAMILY_COLOR["interface"]
    b = np.arange(-40, 41, 2.5)
    fig, ax = plt.subplots(figsize=(5.0, 4.4))
    ax.axvspan(-15, 15, color="white", alpha=0.55, lw=0, zorder=0.5)
    ax.hist(x.d, b, color=col, alpha=0.4, label=f"All interface thrusts ({len(x)})")
    ax.hist(x.d[x.best], b, color="#08306b", label=f"Those with the best depths ({int(x.best.sum())})")
    for s in (-15, 15):
        ax.axvline(s, color=INK, lw=1.0, ls=(0, (4, 2)))
    ax.axvline(0, color=INK, lw=0.8)
    top = ax.get_ylim()[1] * 1.32
    ax.text(0, top * 0.74, "±15 km band", ha="center", va="bottom", fontsize=size - 2)
    ax.set(xlim=(-40, 40), ylim=(0, top), xlabel="Depth of the event minus depth of the Slab2 top (km)", ylabel="Events")
    ax.text(-38, top * 0.02, "← above the slab top", ha="left", va="bottom", fontsize=size - 3.5, color="0.35")
    ax.text(38, top * 0.02, "below →", ha="right", va="bottom", fontsize=size - 3.5, color="0.35")
    darkgrid(ax, minor=False)
    ax.legend(loc="upper left", fontsize=size - 2.5, frameon=False, borderaxespad=0.2)
    fig.subplots_adjust(left=0.15, right=0.98, top=0.98, bottom=0.15)
    fig.savefig(OUT / "cat_band_plain.png", dpi=300)
    plt.close(fig)
    q = t[(t.subset == "all")].set_index("depths")
    print("band", len(x), int(x.best.sum()), q[["n", "offset", "spread", "within_15"]].to_dict("index"))


def mfd(unit="s255", size=11):
    """Full margin against one master unit: the seismic fit and the moment-constrained list at coupling 0.8 over the
    observed rates (trials/master_segments/fmd_geo.py, two of its panels, larger type)."""
    from psha9.stats import figs as FG, gr as G
    td = ROOT / "trials/master_segments"
    Z, Z0, L = np.load(td / "own_boot.npz"), np.load(td.parent / "interface_audit" / "twounits_boot.npz"), np.load(td / "geo_lists.npz")
    X = pd.read_csv(td / "own_units.csv").query("table == 'margin'").set_index("unit")
    H = pd.read_csv(td / "geo_units.csv").set_index("unit")
    S = dict(cls="interface", family="interface", name="interface")
    tb = [(5.0, 1990), (5.1, 1964), (7.0, 1905), (7.5, 1830), (8.5, 1550)]

    def fit(z, k):
        b, rate, corner, m_lo, mmax = z[f"{k}|fit"]
        return dict(shape="taper", b=float(b), rate=float(rate), corner=float(corner), m_lo=float(m_lo), mmax=float(mmax),
                    cnt=z[f"{k}|cnt"], T=z[f"{k}|T"], bb=z[f"{k}|bb"], rr=z[f"{k}|rr"])

    FG.rc()
    plt.rcParams.update({"font.size": size})
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 4.5), sharey=True)
    h = H.loc[unit]
    rows = [(fit(Z0, "interface"), L["interface"], "Full margin", f"Plate budget:\n$M_\\mathrm{{w}}$ {L['margin'][0]:.1f} every {1 / L['margin'][1]:.0f} yr"),
            (fit(Z, f"margin|{unit}"), L[unit], f"One segment, {X.loc[unit, 'limits']}° S",
             f"Plate budget:\n$M_\\mathrm{{w}}$ {h.cap:.1f} every {h.T_char:.0f} yr")]
    for a, (f, r, name, note) in zip(axs, rows):
        FG.fmd(a, None, None, S, f, tb, (4.9, 9.85), fs=size - 2.5, name=name)
        k = (L["C"] >= 5.0 - 1e-6) & (r > 0)
        a.plot(L["C"][k] - G.DM / 2, np.cumsum(r[k][::-1])[::-1], color=ORANGE, lw=1.8, zorder=3.5)
        a.text(0.97, 0.80, note, transform=a.transAxes, ha="right", va="top", fontsize=size - 2, color=ORANGE, linespacing=1.3)
        a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])
        a.set_xlabel(r"$M_\mathrm{w}$")
    axs[0].set_ylabel("Annual rate")
    hh, ll, kw = FG.handles(S)
    keep = [0, 2]
    hh = [hh[i] for i in keep] + [plt.Line2D([], [], color=ORANGE, lw=1.8)]
    ll = ["Observed, with the seismic fit", "95 % band of the fit", "Seismic fit plus the rest of the plate budget"]
    fig.legend(hh, ll, loc="lower center", ncol=3, fontsize=size - 2.5, frameon=False, columnspacing=1.4, **kw)
    fig.subplots_adjust(left=0.1, right=0.99, top=0.985, bottom=0.21, wspace=0.06)
    fig.savefig(OUT / "if_mfd_margin_segment.png", dpi=300)
    plt.close(fig)
    print("mfd", unit, X.loc[unit, "limits"], "b", round(float(X.loc[unit, "b"]), 2), "+-", round(float(X.loc[unit, "b_sd"]), 2),
          "N8 list / seis", round(h.N8, 4), round(h.N8_seis, 4))


def csn_lofs():
    """The CSN fault sources of the Liquiñe–Ofqui system: latitude range of each trace (their OpenQuake input) and the
    slip rate restored from their moment budget (psha_chile8 table of 15 Nov)."""
    d = pd.read_csv(ROOT.parent / "psha_chile8/model/faults/tables/mascsn_restored_2026-11-15.csv")
    d = d[d.t17 == "SFLO"].set_index("id")
    x = (ROOT / "data/restricted/mascsn26/github_73b5a8d/Openquake/SOURCES/DBCSN_OQ_FAULTS_SCC1_leonard.xml").read_text()
    out = []
    for i, p in re.findall(r'<simpleFaultSource id="(\d+)".*?<gml:posList>(.*?)</gml:posList>', x, flags=re.S):
        if int(i) in d.index:
            la = np.array(p.split(), float)[1::2]
            out.append((la.min(), la.max(), d.slip[int(i)], d.mmax[int(i)]))
    return np.array(out)


def crossing(lo, hi, sr, lats):
    return np.array([sr[(lo <= y) & (hi >= y)].sum() for y in lats])


def slip(size=13):
    """Summed slip rate of the traces crossing each latitude on the Liquiñe–Ofqui: database A (the model) and the CSN
    fault sources, with the published rates (as trials/partition/latitude.py; the papers are not read)."""
    from psha9.crustal import multifault as MF
    s = MF.system("lofs")
    lo = np.array([np.asarray(t)[:, 1].min() for t in s.trace])
    hi = np.array([np.asarray(t)[:, 1].max() for t in s.trace])
    c = csn_lofs()
    lats = np.arange(-47.2, -37.5, 0.05)
    ours, theirs = crossing(lo, hi, s.sr.to_numpy(), lats), crossing(c[:, 0], c[:, 1], c[:, 2], lats)
    apply(size=size)
    fig, ax = plt.subplots(figsize=(5.4, 4.8))
    ax.plot(theirs, lats, color=SERIES[0], lw=2.0, label="CSN model")
    ax.plot(ours, lats, color=ORANGE, lw=2.2, label="Our model")
    g, bb = "0.2", dict(fc="white", ec="none", alpha=0.85, pad=1.5)
    ax.axvline(6.5, color=g, lw=1.2, ls=":", zorder=4)
    ax.text(6.5, -43.75, "GPS, 6.5 (Wang et al. 2007)", fontsize=size - 3.5, color=g, va="center", ha="center", rotation=90, bbox=bb, zorder=6)
    ax.errorbar(18.8, -39.7, xerr=2.0, fmt="D", color=g, ms=7, capsize=3, zorder=7, mec="white", mew=0.8)
    ax.text(24.5, -38.85, "Holocene, 18.8 ± 2\n(Astudillo-Sotomayor et al. 2021)", fontsize=size - 3.5, color=g, va="center", ha="center", bbox=bb, zorder=6)
    ax.plot([11.6, 24.6], [-45.5, -45.5], color=g, lw=3.5, solid_capstyle="butt", zorder=7)
    ax.text(20.5, -44.75, "Geologic, 11.6–24.6\n(De Pascale et al. 2021)", fontsize=size - 3.5, color=g, va="center", ha="center", bbox=bb, zorder=6)
    ax.set(xlim=(0, 34), ylim=(-47.2, -37.5), xlabel="Slip rate summed over the traces at each latitude (mm/yr)")
    ax.set_yticks(range(-46, -37, 2), [f"{-y}° S" for y in range(-46, -37, 2)])
    darkgrid(ax, minor=False)
    ax.legend(loc="lower right", fontsize=size - 2, frameon=True, facecolor="white", edgecolor="none", framealpha=0.85)
    fig.subplots_adjust(left=0.14, right=0.98, top=0.98, bottom=0.13)
    fig.savefig(OUT / "flt_slip_csn.png", dpi=300)
    plt.close(fig)
    on, onc = ours > 0, theirs > 0
    print("slip ours", np.round([ours[on].min(), np.median(ours[on]), ours[on].max()], 1), "csn",
          np.round([theirs[onc].min(), np.median(theirs[onc]), theirs[onc].max()], 1), "csn sources", len(c),
          "mmax", c[:, 3].min(), c[:, 3].max(), "our traces", len(s))


def ruptures(size=11):
    """The traces of the Liquiñe–Ofqui each alone, and three of the linked ruptures in the model (cr-22
    mf_scenarios.csv, jump 15 km, passing the Coulomb filter; Mw of the cr-21 index of figures/analysis/57_ruptures)."""
    from psha9.crustal import multifault as MF
    s = MF.system("lofs", "A")
    q = pd.read_csv(ROOT / "runs/crustal/cr-22/tables/mf_scenarios.csv")
    q = q[(q.jump == 15.0) & (q.system == "lofs") & q.pass_coulomb].copy()
    ix = pd.read_csv(ROOT / "figures/analysis/57_ruptures/j15c_allowed/index.csv").query("system == 'lofs'").set_index("scenario")
    q["mw"] = q.scenario.map(ix.mw)
    q["mem"] = [list(map(int, x.split())) for x in q.scenario]
    la = [np.concatenate([np.asarray(s.trace[i])[:, 1] for i in m]) for m in q.mem]
    q["lo"], q["hi"] = [x.min() for x in la], [x.max() for x in la]
    q = q.sort_values("L", ascending=False).reset_index(drop=True)
    pick = [0]
    for i in range(1, len(q)):
        if all(q.hi[i] < q.lo[j] - 0.2 or q.lo[i] > q.hi[j] + 0.2 for j in pick):
            pick.append(i)
        if len(pick) == 3:
            break
    pick = sorted(pick, key=lambda i: -q.hi[i])
    apply(size=size)
    ext = [-75.7, -70.5, -47.3, -37.6]
    bx = M.box(ext)
    w, h = bx[1] - bx[0], bx[3] - bx[2]
    pw = 1.62
    fig = plt.figure(figsize=(4 * pw + 3 * 0.06, pw * h / w))
    gs = fig.add_gridspec(1, 4, left=0, right=1, top=1, bottom=0, wspace=0.06 / pw)
    red = "#c0141c"
    for k in range(4):
        ax = M.domain_map(fig, (gs[k],), ext, labels="inside" if k == 0 else None, trench=False)
        for t in s.trace:
            t = np.asarray(t)
            ax.plot(t[:, 0], t[:, 1], color="0.2" if k == 0 else "0.45", lw=1.5 if k == 0 else 0.9, transform=M.PC, zorder=4,
                    solid_capstyle="round")
        if k == 0:
            txt = f"{len(s)} traces,\neach alone"
        else:
            r = q.loc[pick[k - 1]]
            for i in r.mem:
                t = np.asarray(s.trace[i])
                ax.plot(t[:, 0], t[:, 1], color=red, lw=3.2, transform=M.PC, zorder=5, solid_capstyle="round")
            txt = f"{r.L:.0f} km, {r.n} traces\n$M_\\mathrm{{w}}$ {r.mw:.1f}"
        ax.text(0.05, 0.985, txt, transform=ax.transAxes, ha="left", va="top", fontsize=size - 0.5, color=INK if k == 0 else red,
                fontweight="bold", zorder=8, bbox=dict(fc="white", ec="none", alpha=0.8, pad=2.5))
    fig.savefig(OUT / "flt_ruptures.png", dpi=300, facecolor="white")
    plt.close(fig)
    print("ruptures", len(q), "allowed; shown", q.loc[pick, ["scenario", "n", "L", "mw"]].to_dict("records"), "longest", q.L.max(),
          "mw range", q.mw.min(), q.mw.max())


if __name__ == "__main__":
    import sys
    for f in (sys.argv[1:] or ["band", "mfd", "slip", "ruptures"]):
        globals()[f]()
