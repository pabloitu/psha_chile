"""Conversions to Mw per native scale and depth group (D-MAG-07), from the build run of config/fig.yaml: reference Mw
against the native magnitude with the relation of each group (solid over the Mw range of its pairs, dotted beyond;
dashed, the all-depth relation of events without a depth); the pairs sized and made more opaque with their reference
Mw, the large ones on top, so the change of slope at large magnitudes shows. Each tag of the paper figure gives n and σ of the
relation and its share of the converted Mw >= 4.5 of the catalogue (the supplement figure names the scale only; the
numbers are printed). Two figures:
- mw_relations (paper): one scale per magnitude type, the most used (ISC mb, CSN ML, ISC MS);
- mw_relations_all (supplement): the six scales, with converted − reference Mw below (median per 0.2 bin and its
  16–84 % band; the pairs the relations were fitted on, so the fit, not an independent test: that is acceptance.csv,
  D-MAG-12).
Surface-wave relations only to their depth limit. CSN web ML and Mlv use the CSN ML relation, us/USCGS/NEIS mb the
NEIC mb one (via). Ported from the CAT check figure (psha9 catalog/figs.py, fig_relations).

Pablo, 18 Dec (FIG_C): lines dotted outside the data, depth groups named by their limits, panel letters, Mw upright,
scales with subscripts, n and σ in each tag, integer ticks, square panels with the 1:1 line, the legend in the house
box (the depth groups only; dotted lines and the 1:1 line in the caption); then: three scales in the paper, the six with
the residuals in the supplement, the large events bigger and more opaque."""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import to_rgba

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import build  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.catalog.figs import K  # noqa: E402
from psha9.common import plots as P  # noqa: E402

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

PAPER = ["ISC mb", "GUC ML", "ISC MS"]
C = P.palette("tol_muted")
LO, HI = 3.5, 8.0
MW = "$\\mathrm{M_w}$"
SUB = {"mb": "$m_\\mathrm{b}$", "ML": "$M_\\mathrm{L}$", "MS": "$M_\\mathrm{S}$"}
AG = {"GUC": "CSN", "SJA": "INPRES"}
zc, zn = G.C["z_cut"], G.C["z_nest"]
GROUP = {"shallow": (C[1], f"0–{zc:g} km"), "deep": (C[6], f"{zc:g}–{zn:g} km"), f"below {zn:.0f} km": (C[0], f"> {zn:g} km"),
         "all": ("0.3", "All depths"), "no depth": ("0.3", "No depth")}
# scales converted through another relation, as the catalogue names them
VIA = {"us mb": "NEIC mb", "USCGS mb": "NEIC mb", "NEIS mb": "NEIC mb", "us ms": "NEIC MS", "CSN Ml": "GUC ML", "CSN Mlv": "GUC ML"}
BINS = np.arange(4.0, 7.6, 0.2)
# marker area (pt²) at Mw 4 and growth per unit; opacity from A0 at Mw 4 to A1 at Mw 7
S0, GROW, A0, A1 = 0.5, 2.6, 0.1, 0.9


def label(s):
    a, m = s.split()
    return f"{AG.get(a, a)} {SUB[m]}"


def pct(v):
    return f"{v:.0%}" if v >= 0.01 else f"{v:.1%}"


def draw(sc, resid, name, width):
    h = 3.0 if resid else width / len(sc) + 0.2
    fig, ax = plt.subplots(2 if resid else 1, len(sc), figsize=(width, h), squeeze=False, layout="constrained",
                           gridspec_kw=dict(height_ratios=[1, 0.55]) if resid else None)
    fig.get_layout_engine().set(h_pad=0.02, hspace=0.0, wspace=0.02)
    fs = 5.5 if len(sc) > 3 else 6.5
    kz = (width / len(sc) / 2.2) ** 2
    yy = np.linspace(LO, HI, 200)
    for i, s in enumerate(sc):
        p, f = p0[p0.scale == s], F[s]
        sw = bool(re.match(G.C["sw"], s))
        g = G.groups(f["split"], p.z.to_numpy(float), p.yr.to_numpy(float))
        conv = G.convert(f, p.mag.to_numpy(float), p.z.to_numpy(float), p.yr.to_numpy(float))[0]
        a, pts = ax[0, i], []
        for q, part in f["parts"].items():
            if sw and q in ("deep", f"below {zn:.0f} km"):
                continue
            col = GROUP[q][0]
            x = G.pl(part["p"], yy)
            inr = (yy >= part["ymin"]) & (yy <= part["ymax"])
            a.plot(np.where(inr, x, np.nan), np.where(inr, yy, np.nan), color=col, lw=1.1, ls="--" if q == "no depth" else "-", zorder=4)
            a.plot(x, yy, color=col, lw=0.7, ls=":", zorder=3)
            if q == "no depth":
                continue
            k = (g == q) & np.isfinite(p.z.to_numpy(float))
            pts.append(pd.DataFrame({"x": p.mag.to_numpy()[k], "y": p.y.to_numpy()[k], "r": conv[k] - p.y.to_numpy()[k], "c": col}))
            if resid:
                y, rr = pts[-1].y.to_numpy(), pts[-1].r.to_numpy()
                st = np.array([np.percentile(rr[(y >= v) & (y < v + 0.2)], [16, 50, 84]) if ((y >= v) & (y < v + 0.2)).sum() >= 10
                               else [np.nan] * 3 for v in BINS])
                ax[1, i].fill_between(BINS + 0.1, st[:, 0], st[:, 2], color=col, alpha=0.25, lw=0, zorder=2)
                ax[1, i].plot(BINS + 0.1, st[:, 1], color=col, lw=1.1, zorder=3)
        d = pd.concat(pts).sort_values("y")
        rgba = np.array([to_rgba(v) for v in d.c])
        rgba[:, 3] = A0 + (A1 - A0) * np.clip((d.y.to_numpy() - 4.0) / 3.0, 0, 1)
        a.scatter(d.x, d.y, s=kz * S0 * GROW ** (np.clip(d.y, 4, 8) - 4), c=rgba, lw=0, zorder=2, rasterized=True)
        a.plot([LO, HI], [LO, HI], color="k", lw=0.5, ls=(0, (1, 1.5)), zorder=1)
        a.text(0.035, 0.97, "abcdef"[i], transform=a.transAxes, va="top", fontweight="bold", fontsize=fs + 1)
        tag = label(s) if len(sc) > 3 else f"{label(s)}\nn = {f['n']:,}, σ = {f['sigma']:.2f}\n{pct(SH.get(s, 0))} of converted"
        a.text(0.035 if len(sc) <= 3 else 0.16, 0.87 if len(sc) <= 3 else 0.97, tag, transform=a.transAxes, va="top", fontsize=fs, linespacing=1.15)
        a.set(xlim=(LO, HI), ylim=(LO, HI), xticks=range(4, 9), yticks=range(4, 9), aspect="equal")
        if i:
            a.set_yticklabels([])
        if resid:
            b = ax[1, i]
            b.scatter(d.y, d.r, s=0.6, c=d.c, alpha=0.08, lw=0, rasterized=True)
            b.axhline(0, color="k", lw=0.5)
            b.set(xlim=(LO, HI), ylim=(-1, 1), xticks=range(4, 9), yticks=[-1, -0.5, 0, 0.5, 1])
            if i:
                b.set_yticklabels([])
    P.darkgrid(ax, minor=False)
    ax[0, 0].set(ylabel=f"Reference {MW}")
    ax[0, 0].set_xlabel("Native magnitude", labelpad=1)
    if resid:
        ax[1, 0].set_ylabel("Converted − reference", labelpad=2)
        ax[1, 0].set_xlabel(f"Reference {MW}", labelpad=1)
    keys = [q for q in ("shallow", "deep", f"below {zn:.0f} km", "no depth") if any(q in F[s]["parts"] for s in sc)]
    hs = [plt.Line2D([], [], color=GROUP[q][0], lw=1.1, ls="--" if q == "no depth" else "-", label=GROUP[q][1]) for q in keys]
    box(ax[0, -1].legend(handles=hs, loc="lower right", bbox_to_anchor=(0.99, 0.01), ncol=2, fontsize=fs - 1, handlelength=1.2,
                         labelspacing=0.15, handletextpad=0.3, columnspacing=0.6, **BOX))
    return P.save(fig, "catalog", name)


style.apply()
c, M, F, R, e = build()
run = P.run("build").name
cv = c[(c.mw >= 4.45) & c.mw_kind.eq("proxy")]
SH = (cv.mw_agency.astype(str) + " " + cv.mw_type.astype(str)).replace(VIA).value_counts() / len(cv)
p0 = M[M.scale.isin(F)].drop_duplicates(["event_id", "scale"]).join(R[R.fit][["y"]], on="event_id", how="inner").join(
    e.set_index("event_id")[["z", "yr"]], on="event_id")
allsc = [s for s in K["scales"] if s in F]
draw(PAPER, False, "mw_relations", 6.9)
draw(allsc, True, "mw_relations_all", 6.9)
for s in allsc:
    f = F[s]
    print(f"{run}: {s} ({label(s)}), split {f['split']}, n = {f['n']:,}, σ = {f['sigma']:.3f}, {SH.get(s, 0):.1%} of the converted "
          f"Mw >= 4.5; " + "; ".join(f"{GROUP[q][1]}: n {v['n']:,}, σ {v['sigma']:.2f}, Mw {v['ymin']:.1f}–{v['ymax']:.1f}"
                                     for q, v in f["parts"].items()))
print(f"{run}: converted Mw >= 4.5: {len(cv):,} events; paper panels {', '.join(PAPER)}: {sum(SH.get(s, 0) for s in PAPER):.0%}")
