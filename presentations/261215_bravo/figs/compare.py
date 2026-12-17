"""Comparison figures of the deck, from the tables of psha_chile9 runs/compare/csn-02 (waterfall.csv,
gmm_branches.csv). The drawing code is that run's figs.py, with plain step names, no notes under the tables, the
two scaling steps merged, and the eight-site cascade split in two figures (coast, inland). Nothing is computed.

Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/compare.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm, to_rgb
from matplotlib.patches import Patch, Rectangle

from psha9.common.plots import FAMILY_COLOR, INK, ROOT, apply, darkgrid

OUT = Path(__file__).resolve().parents[1] / "figures"
TAB = ROOT / "runs/compare/csn-02/tables"
COAST = ["Iquique", "Huasco coast", "Fray Jorge coast", "Valparaíso", "Concepción"]
INLAND = ["Copiapó", "Calama", "Santiago centro"]
EIGHT = COAST + INLAND
VER = "factor"
SIZE = (13.33, 5.9)
WRAP = {"Huasco coast": "Huasco\ncoast", "Fray Jorge coast": "Fray Jorge\ncoast", "Santiago centro": "Santiago\ncentro"}
IF_ROWS = [(["site"], "Vs30 900 → 800 m/s"),
           (["discretisation"], "magnitude bins"),
           (["scaling L→S", "scaling S→AH"], "rupture scaling"),
           (["reproduction"], "our refit of their rates"),
           (["catalogue"], "catalogue"),
           (["Mmax"], "Mmax"),
           (["rate method"], "rate fit: declustered → full catalogue"),
           (["geometry"], "fault geometry"),
           (["zone edges"], "three zones → one margin"),
           (["our tree"], "our logic tree"),
           (["run"], "run")]
STEP = {"published": "CSN published", "excess": "rerun above published", "port": "our rerun of their model",
        "site": "Vs30 900 → 800, interface", "discretisation": "magnitude bins", "scaling": "rupture scaling",
        "reproduction": "our refit of their rates", "catalogue": "catalogue", "Mmax": "Mmax",
        "rate method": "rate fit, full catalogue", "geometry": "fault geometry",
        "zone edges": "three zones → one margin", "our tree": "our logic tree", "is50": "in-slab below 50 km",
        "issh": "in-slab above 50 km", "crust": "crust", "gmm_if": "ground motion, interface",
        "site_is": "Vs30 900 → 800, in-slab", "gmm_is": "ground motion, in-slab", "ours": "ours"}
LEG = [("port", "our rerun and refit of their model"), ("interface", "interface sources"),
       ("inslab", "in-slab sources"), ("crust", "crust"), ("gm_if", "ground motion, interface"),
       ("gm_is", "ground motion, in-slab")]
COL = {"port": "0.82", "interface": FAMILY_COLOR["interface"], "inslab": FAMILY_COLOR["in-slab"], "crust": "0.5"}
MODEL = {"Parker": "Parker", "AG20": "Abr.–Gülerce", "Zhao16": "Zhao", "CB15": "Contreras & B.", "Idini17": "Idini",
         "Montalva17": "Montalva", "Youngs97": "Youngs"}
MARK = {"Parker": "o", "AG20": "s", "Zhao16": "D", "CB15": "v", "Idini17": "^", "Montalva17": "P", "Youngs97": "X"}
SETC = {"proposed": "#c0141c", "csn_exact": "#2166ac"}


def sel(t, imt="PGA", rp=475, **k):
    q = t[(t.imt == imt) & (t.rp == rp)]
    for a, b in k.items():
        q = q[q[a] == b]
    return q


def kind(step, group):
    if step in ("site", "gmm_if"):
        return "gm_if"
    if step in ("site_is", "gmm_is"):
        return "gm_is"
    return group if isinstance(group, str) and group in COL else "interface"


def look(k):
    if k not in ("gm_if", "gm_is"):
        return dict(facecolor=COL[k], edgecolor="none")
    c = np.array(to_rgb(FAMILY_COLOR["interface" if k == "gm_if" else "in-slab"]))
    return dict(facecolor=tuple(c + (1 - c) * 0.6), edgecolor=tuple(c), hatch="////", lw=0.8)


def heat(ax, z, rows, cols, nr=None, lim=60.0):
    lim = min(lim, max(10.0, np.nanmax(np.abs(z))))
    ax.imshow(np.where(np.isfinite(z), z, 0), cmap="RdBu_r", norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
    last = len(rows) - 1
    for (i, j), v in np.ndenumerate(z):
        no = nr is not None and nr[i, j]
        if no:
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, color="0.85", zorder=2))
        ax.text(j, i, "n.r." if no else f"{v:+.0f}", ha="center", va="center", zorder=3,
                fontweight="bold" if i == last else "normal",
                color="white" if abs(v) > 0.6 * lim and not no else INK)
    ax.set_xticks(range(len(cols)), [WRAP.get(c, c) for c in cols])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), rows)
    ax.get_yticklabels()[last].set_fontweight("bold")
    for x in np.arange(-0.5, len(cols), 1):
        ax.axvline(x, color="white", lw=1.5)
    for y in np.arange(-0.5, len(rows), 1):
        ax.axhline(y, color="white", lw=1.5)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def interface(t):
    """Change of the interface hazard at each step (%), coastal sites; rows under 1 % everywhere left out."""
    f = sel(t, measure="interface", order="forward", version="")
    val = lambda st: f[f.step.isin(st)].groupby("site").factor.prod().reindex(COAST)
    rows, z = [], []
    for st, lab in IF_ROWS:
        a = 100 * (val(st) - 1)
        if (np.abs(a) >= 1).any():
            rows.append(lab)
            z.append(a.to_numpy())
    rows.append("ground-motion models")
    z.append(100 * (val(["gmm_if"]) - 1).to_numpy())
    s = f[f.step == "start"].set_index("site").value.reindex(COAST)
    e = f[f.step == "gmm_if"].set_index("site").value.reindex(COAST)
    rows.append("total")
    z.append(100 * (e / s - 1).to_numpy())
    fig, ax = plt.subplots(figsize=SIZE, layout="constrained")
    heat(ax, np.array(z), rows, COAST)
    fig.savefig(OUT / "fig1_interface.png", dpi=200)
    plt.close(fig)


def inslab(t):
    """Change of the total hazard at each in-slab step (%), eight sites."""
    f = sel(t, measure="total", order="forward", version=VER)
    a = sel(t, measure="add", version=VER)
    rows = ["+ their in-slab (below 50 km)", "theirs → ours, below 50 km", "+ ours above 50 km", "Vs30 900 → 800 m/s",
            "ground-motion models", "total"]
    z, nr = [], []
    for k, q in enumerate((a, f[f.step == "is50"], f[f.step == "issh"], f[f.step == "site_is"], f[f.step == "gmm_is"])):
        q = q.set_index("site").reindex(EIGHT)
        z.append(100 * (q.factor.to_numpy() - 1))
        nr.append(q.nr.astype(bool).to_numpy() if k < 2 else np.zeros(8, bool))
    z.append(100 * (np.prod(np.array(z) / 100 + 1, axis=0) - 1))
    nr.append(np.zeros(8, bool))
    fig, ax = plt.subplots(figsize=SIZE, layout="constrained")
    heat(ax, np.array(z), rows, EIGHT, nr=np.array(nr))
    ax.axvline(len(COAST) - 0.5, color=INK, lw=1.2)
    fig.savefig(OUT / "fig2_inslab.png", dpi=200)
    plt.close(fig)


def bridge(t):
    """From the CSN's published PGA 475 yr (x 1) to ours: the steps compounded by what they change."""
    f = sel(t, measure="total", order="forward", version=VER)
    f = f[f.step != "published"].copy()
    f["k"] = [kind(a, b) for a, b in zip(f.step, f.group)]
    order = [k for k, _ in LEG]
    fig, ax = plt.subplots(figsize=SIZE, layout="constrained")
    ys = {s: i + (0.6 if s in INLAND else 0) for i, s in enumerate(EIGHT)}
    h = 0.15
    for s in EIGHT:
        lf = f[f.site == s].groupby("k").factor.apply(lambda x: np.log(x).sum())
        c, y0, top = 0.0, ys[s] - 2.5 * h, 0.0
        for k, g in enumerate(order):
            v = float(lf.get(g, 0.0))
            a, b = np.exp(c), np.exp(c + v)
            ax.add_patch(Rectangle((min(a, b), y0 + k * h - h * 0.45), abs(b - a), h * 0.9, **look(g)))
            if k:
                ax.plot([a, a], [y0 + (k - 1) * h, y0 + k * h], color="0.4", lw=0.5)
            c += v
            top = max(top, c)
        ax.text(np.exp(top) * 1.02, y0 + 5 * h, f"× {np.exp(c):.2f}", va="center", ha="left", fontsize=13,
                fontweight="bold")
    ax.set_xscale("log")
    ax.axvline(1, color=INK, lw=1)
    ax.set_yticks([ys[s] for s in EIGHT], EIGHT)
    ax.set_ylim(max(ys.values()) + 0.6, -0.6)
    xs = [0.8, 1, 1.25, 1.5, 2, 2.5, 3]
    ax.set_xticks(xs, [f"{x:g}" for x in xs])
    ax.minorticks_off()
    lo = np.exp(f.groupby("site").factor.apply(lambda x: np.log(x).cumsum().min()).min())
    ax.set_xlim(min(0.8, lo * 0.97), 2.9)
    ax.set_xlabel("ours / CSN published, PGA 475 yr")
    darkgrid(ax, minor=False)
    fig.legend([Patch(**look(g)) for g in order], [n for _, n in LEG], loc="outside lower center", ncol=3, fontsize=12)
    fig.savefig(OUT / "fig3_bridge.png", dpi=200)
    plt.close(fig)


def fall(a, q, fs=10, cut=0.95, labels=True, room=1.25):
    """One site's cascade, top to bottom: the CSN's value, every step from the previous value to the next, ours."""
    q = q[~q.step.isin(["run", "scaling L→S"])].sort_values("n").replace({"step": {"scaling S→AH": "scaling"}})
    v = q.value.to_numpy()
    lo, hi = 0.75 * np.nanmin(v), room * np.nanmax(v)
    rows = []
    for _, r in q.iterrows():
        rows.append(("published", lo, r.value, "start", np.nan) if r.step == "published" else
                    (r.step, prev, r.value, kind(r.step, r.group), 100 * (r.value / prev - 1)))
        prev = r.value
    rows.append(("ours", lo, prev, "start", np.nan))
    for i, (st, x0, x1, k, pc) in enumerate(rows):
        sty = dict(facecolor=INK, edgecolor="none") if k == "start" else look(k)
        w = x1 - x0
        a.barh(i, w if abs(w) > 1e-4 else 1e-4, left=x0, height=0.72, **sty)
        if 0 < i < len(rows) - 1:
            a.plot([x0, x0], [i - 1.36, i - 0.36], color="0.45", lw=0.5)
        if k == "start":
            txt = f"{x1:.2f} g" + (f"  × {x1 / rows[0][2]:.2f}" if st == "ours" else "")
            a.text(x1, i, " " + txt, va="center", ha="left", fontsize=fs, fontweight="bold")
        elif abs(pc) >= cut:
            a.text(max(x0, x1), i, f" {pc:+.0f}", va="center", ha="left", fontsize=fs - 1, color="0.25")
    a.set_ylim(len(rows) - 0.4, -0.6)
    a.set_xlim(lo, hi)
    a.set_yticks(range(len(rows)), [STEP.get(r[0], r[0]) for r in rows] if labels else [""] * len(rows), fontsize=fs)
    darkgrid(a, minor=False)
    a.grid(False, axis="y")


def cascade(t, sites, name):
    """Every step per site (PGA 475 yr, g), from the CSN's published value at the top to ours at the bottom."""
    matplotlib.rcParams["hatch.linewidth"] = 0.8
    f = sel(t, measure="total", order="forward", version=VER)
    fig, axs = plt.subplots(1, len(sites), figsize=SIZE, layout="constrained")
    for j, (ax, s) in enumerate(zip(axs, sites)):
        fall(ax, f[f.site == s], fs=11, cut=2, labels=j == 0, room=1.5)
        ax.set_title(s, fontsize=13, loc="center")
        ax.tick_params(axis="x", labelsize=10)
        ax.set_xlabel("PGA 475 yr (g)", fontsize=10)
    fig.legend([Patch(**look(g)) for g, _ in LEG], [n for _, n in LEG], loc="outside lower center", ncol=6, fontsize=10)
    fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)


def card(t, b, s, imt="PGA", name=None):
    """One site: its cascade (left) and each family's hazard with each ground-motion model alone (right)."""
    matplotlib.rcParams["hatch.linewidth"] = 1.0
    f = sel(t, imt=imt, measure="total", order="forward", version=VER)
    fig, ax = plt.subplot_mosaic([["w", "i"], ["w", "s"]], figsize=SIZE, layout="constrained", width_ratios=[2.6, 1])
    fall(ax["w"], f[f.site == s], fs=11)
    ax["w"].set_xlabel(f"{imt} 475 yr (g); numbers: change in %", fontsize=12)
    ax["w"].legend([Patch(**look(g)) for g, _ in LEG], [n for _, n in LEG], loc="upper right", fontsize=10)
    bb = b[(b.imt == imt) & (b.rp == 475) & (b.site == s)]
    for k, fam, nm in (("i", "interface", "Interface alone"), ("s", "inslab", "In-slab alone")):
        x = ax[k]
        vv = bb[bb.family == fam].value
        gap = 0.055 * (1.18 * vv.max() - 0.85 * vv.min())
        for j, st in enumerate(("proposed", "csn_exact")):
            g = bb[(bb.family == fam) & bb.sets.str.split().apply(lambda u: st in u)]
            pts = g[~g.model.str.startswith("mean")].sort_values("value")
            ys = list(pts.value)
            for i in range(1, len(ys)):
                ys[i] = max(ys[i], ys[i - 1] + gap)
            for (_, r), yl in zip(pts.iterrows(), ys):
                x.scatter(j, r.value, marker=MARK.get(r.model, "o"), s=40, color=SETC[st], edgecolor="white", lw=0.4,
                          zorder=3)
                x.text(j + 0.12, yl, MODEL.get(r.model, r.model), va="center", fontsize=9, color="0.3")
            m = g[g.model == f"mean {st}"].value
            if len(m):
                x.plot([j - 0.25, j + 0.25], [m.iloc[0]] * 2, color=SETC[st], lw=2.5, zorder=2)
        x.set_ylim(0.85 * vv.min(), 1.22 * vv.max())
        x.set_xticks([0, 1], ["our models", "CSN models"], fontsize=11)
        x.set_xlim(-0.5, 2.0)
        x.set_ylabel(f"{imt} 475 yr (g)", fontsize=11)
        x.tick_params(labelsize=10)
        x.text(0.03, 0.97, nm, transform=x.transAxes, va="top", fontsize=11)
        darkgrid(x, minor=False)
    fig.savefig(OUT / f"{name or 'site_' + s.split()[0]}.png", dpi=200)
    plt.close(fig)


def vs30(t):
    """Change of the total PGA 475 yr when the CSN models are read at Vs30 800 instead of 900 m/s (the step where
    Contreras and Boroschek 2015 turns from rock to soil), per family."""
    f = sel(t, measure="total", order="forward", version=VER)
    a = 100 * (f[f.step == "site"].set_index("site").factor.reindex(EIGHT) - 1)
    b = 100 * (f[f.step == "site_is"].set_index("site").factor.reindex(EIGHT) - 1)
    fig, ax = plt.subplots(figsize=(7.5, 5.2), layout="constrained")
    y = np.arange(8)
    ax.barh(y - 0.2, a, height=0.38, color=FAMILY_COLOR["interface"], label="through the interface")
    ax.barh(y + 0.2, b, height=0.38, color=FAMILY_COLOR["in-slab"], label="through the in-slab")
    for yy, v in list(zip(y - 0.2, a)) + list(zip(y + 0.2, b)):
        ax.text(v, yy, f" {v:+.0f}", va="center", ha="left", fontsize=11, color="0.25")
    ax.set_yticks(y, EIGHT)
    ax.set_ylim(7.6, -0.6)
    ax.set_xlim(0, 1.15 * max(a.max(), b.max()))
    ax.set_xlabel("change of the total PGA 475 yr (%)")
    darkgrid(ax, minor=False)
    ax.grid(False, axis="y")
    ax.legend(loc="lower right", fontsize=12)
    fig.savefig(OUT / "gm_cb15_vs30.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    t = pd.read_csv(TAB / "waterfall.csv", keep_default_na=True)
    t["version"] = t.version.fillna("")
    b = pd.read_csv(TAB / "gmm_branches.csv")
    apply(16)
    interface(t)
    inslab(t)
    bridge(t)
    cascade(t, COAST, "cascade_coast")
    cascade(t, INLAND, "cascade_inland")
    for s, n in (("Huasco coast", "site_Huasco_coast"), ("Calama", "site_Calama"), ("Santiago centro", "site_Santiago"),
                 ("Concepción", "site_Concepcion")):
        card(t, b, s, name=n)
    card(t, b, "Huasco coast", imt="SA(1.0)", name="site_Huasco_coast_SA10")
    apply(13)
    vs30(t)
