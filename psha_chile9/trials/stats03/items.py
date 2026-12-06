"""Trial, not used: comparison figures and tables for items a-d of STATS_03, from trials/stats03/run-a."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.stats import mech as M
from psha9.stats.figs import rc, save
from psha9.catalog.class_figs import CLASS

RUN = Path(__file__).parent / "run-a"
OUT = Path(__file__).parent / "figs"
TC = {"normal": "#2166ac", "reverse": "#b2182b", "strike-slip": "#4d9221", "oblique": "#9e9e9e"}


def variants(ev, fam):
    out = {}
    for name, ob in (("oblique own", True), ("largest plunge", False)):
        npd, cnt, sh = M.table(ev, {"crustal": ob, "inslab": ob}, fallback=False)
        out[name] = (npd, cnt, sh)
    return out


def item_a():
    ev = pd.read_csv(RUN / "mech_events.csv")
    V = variants(ev, None)
    cls = list(dict.fromkeys(ev.cls))
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 2.6), sharey=True)
    for ax, (name, (npd, cnt, sh)) in zip(axs, V.items()):
        left = np.zeros(len(cls))
        for k in M.TYPES:
            w = np.array([npd[(npd.cls == c) & (npd.kind == k)].weight.sum() for c in cls])
            ax.barh(range(len(cls)), w, left=left, color=TC[k], label=k, height=0.7)
            left += w
        ax.set_title(f"table weights, {name}", fontsize=7)
        ax.set_xlim(0, 1)
    axs[0].set_yticks(range(len(cls)), [CLASS[c][0] for c in cls])
    axs[0].invert_yaxis()
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False)
    save(fig, OUT / "a_oblique.png")
    t = []
    for name, (npd, cnt, sh) in V.items():
        for c in cls:
            q = npd[npd.cls == c].iloc[::2]
            t.append(dict(variant=name, cls=c, **{k: q[q.kind == k].weight.sum() * 2 for k in M.TYPES},
                          planes="; ".join(f"{r.kind[:2]} {r.strike:.0f}/{r.dip:.0f}/{r.rake:.0f}" for r in q.itertuples())))
    t = pd.DataFrame(t).round(2)
    t.to_csv(OUT / "a_oblique.csv", index=False)
    print(t.to_string())


def item_b():
    from psha9.catalog.figs import MERC, PC, basemap
    ev = pd.read_csv(RUN / "mech_events.csv")
    q = ev[ev.inside & (ev.cls == "intraslab_shallow")].copy()
    q["kind"] = M.kind(q[["pP", "pT", "pB"]].to_numpy(), False)[0]
    q = q[q.kind != "strike-slip"].sort_values("mw")
    fig = plt.figure(figsize=(6.9, 4.2))
    ext = [-76.0, -66.0, -46.0, -17.0]
    ax = fig.add_axes([0.0, 0.08, 0.36, 0.9], projection=MERC)
    ax.set_extent(ext, PC)
    basemap(ax, ext, px=500)
    for k in ("reverse", "normal"):
        e = q[q.kind == k]
        ax.scatter(e.lon, e.lat, s=2 * 3.5 ** (e.mw - 4.5), color=TC[k], alpha=0.25 + 0.5 * e.w, lw=0.2, edgecolor="w", transform=PC, zorder=3, label=k)
    ax.legend(loc="lower left", fontsize=6, frameon=False)
    a2 = fig.add_axes([0.45, 0.58, 0.52, 0.38])
    a3 = fig.add_axes([0.45, 0.1, 0.52, 0.36])
    for k in ("reverse", "normal"):
        e = q[q.kind == k]
        a2.hist(e.depth - e.top, np.arange(-30, 61, 5), weights=e.w, histtype="step", lw=1.4, color=TC[k], label=k)
        a3.hist(e.lat, np.arange(-46, -16, 2), weights=e.w, histtype="step", lw=1.4, color=TC[k])
    a2.set_xlabel("km below the Slab2 top")
    a3.set_xlabel("latitude")
    for a in (a2, a3):
        a.set_ylabel("events (weight)")
    save(fig, OUT / "b_shallow.png")
    q["d"] = q.depth - q.top
    rows = []
    for lab, g in [("all", q), ("north of 30° S", q[q.lat >= -30]), ("30–36° S", q[(q.lat < -30) & (q.lat >= -36)]), ("south of 36° S", q[q.lat < -36]),
                   ("< 15 km below the top", q[q.d < 15]), ("15–30 km", q[(q.d >= 15) & (q.d < 30)]), ("≥ 30 km", q[q.d >= 30])]:
        w = g.groupby("kind").w.sum()
        rows.append(dict(group=lab, weight=round(w.sum(), 1), normal=round(w.get("normal", 0) / w.sum(), 2), reverse=round(w.get("reverse", 0) / w.sum(), 2)))
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "b_shallow.csv", index=False)
    print(t.to_string())


def item_d():
    from psha9.stats import planes_figs as FG
    ev = pd.read_csv(RUN / "depth_events.csv", low_memory=False)
    c = {k: pd.read_csv(RUN / (f"depth_cells_{k}.csv" if k != "both" else "depth_cells.csv")) for k in ("both", "catalogue", "rh")}
    fig, axs = FG.panels(4, [-76.0, -62.0, -46.5, -16.5])
    for ax in axs[:1]:
        ax.remove()
    a = fig.add_axes([0.05, 0.16, 0.2, 0.8])
    col = {"catalogue": "#4682b4", "rh": "#b2182b"}
    for k in ("catalogue", "rh"):
        e = ev[ev.source == k]
        r = (e.d / e.thk).to_numpy()
        a.hist(r, np.arange(-0.3, 1.0, 0.025), weights=e.w, density=True, histtype="step", lw=1.3, color=col[k], label="catalogue" if k == "catalogue" else "Riedel-Hornig")
    a.set_xlabel("depth below the top / Slab2 thickness")
    a.set_yticks([])
    a.legend(fontsize=6, frameon=False)
    b = c["both"]
    for ax, (k, q) in zip(axs[1:], [("catalogue", "w1"), ("rh", "w1"), ("rh", "w3")]):
        x = b[["lon", "lat"]].assign(v=c[k][q] - b[q])
        FG.bar(fig, ax, FG.mesh(ax, x, "v", cmap="RdBu_r", vmin=-0.2, vmax=0.2), f"{'top' if q == 'w1' else 'bottom'} weight: {'catalogue' if k == 'catalogue' else 'R-H'} − both")
    save(fig, OUT / "d_depthsets.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rc()
    globals()["item_" + sys.argv[1]]()


def gc(strike, dip, n=181):
    """Great circle of a plane on a lower-hemisphere equal-area net (x east, y north)."""
    s, d = np.radians(strike), np.radians(dip)
    a = np.linspace(0, np.pi, n)
    v = np.c_[np.cos(a) * np.sin(s) + np.sin(a) * np.cos(d) * np.cos(s), np.cos(a) * np.cos(s) - np.sin(a) * np.cos(d) * np.sin(s), np.sin(a) * np.sin(d)]
    pl = np.arcsin(np.clip(v[:, 2], 0, 1))
    r = np.sqrt(2) * np.sin((np.pi / 2 - pl) / 2)
    az = np.arctan2(v[:, 0], v[:, 1])
    return r * np.sin(az), r * np.cos(az)


def item_class(c):
    """Ternary of one class with its table types, and the two planes of each type on a lower-hemisphere net."""
    from psha9.stats import planes_figs as FG
    ev = pd.read_csv(RUN / "mech_events.csv")
    npd = pd.read_csv(Path(__file__).parent / "a2_max2" / "npd.csv")
    q = ev[ev.inside & (ev.cls == c)].copy()
    q["kind"] = M.kind(q[["pP", "pT", "pB"]].to_numpy(), False)[0]
    r = npd[npd.cls == c].reset_index(drop=True)
    types = list(dict.fromkeys(r.kind))
    fig = plt.figure(figsize=(6.9, 3.0))
    ax = fig.add_axes([0.0, 0.02, 0.4, 0.96])
    ax.set_aspect("equal")
    ax.axis("off")
    tri = np.array([FG.CORNER["normal"], FG.CORNER["reverse"], FG.CORNER["strike-slip"], FG.CORNER["normal"]])
    ax.plot(*tri.T, color="0.4", lw=0.6)
    q = q.sort_values("mw")
    ax.scatter(q.x, q.y, s=(q.mw - 4.2) ** 3 * 4, c=[TC[k] for k in q.kind], alpha=0.2 + 0.5 * q.w, edgecolor="white", lw=0.2)
    for k in types:
        m = r[r.kind == k].iloc[0]
        fx, fy = M.ternary(M.plunges(*np.array([[m.strike, m.dip, m.rake]]).T))
        ax.scatter(fx, fy, marker="*", s=60 + 300 * 2 * m.weight, color=TC[k], edgecolor="0.1", lw=0.6, zorder=3)
    for k, (x, y) in FG.CORNER.items():
        ax.text(x, y + (0.08 if k == "strike-slip" else -0.1), k, ha="center", va="bottom" if k == "strike-slip" else "top", fontsize=6, color="0.35")
    ax.text(-1.4, 1.5, f"{CLASS[c][0]}\n{q.w.sum():.0f} by weight", fontsize=7, va="top")
    for j, k in enumerate(types):
        a = fig.add_axes([0.42 + j * 0.29, 0.1, 0.27, 0.8])
        a.set_aspect("equal")
        a.axis("off")
        t = np.linspace(0, 2 * np.pi, 200)
        a.plot(np.cos(t), np.sin(t), color="0.3", lw=0.6)
        a.text(0, 1.04, "N", ha="center", fontsize=6)
        rr = r[r.kind == k]
        for i, (m, ls) in enumerate(zip(rr.itertuples(), ("-", "--"))):
            a.plot(*gc(m.strike, m.dip), color=TC[k], lw=1.6, ls=ls, label=f"{i + 1}: {m.strike:.0f}/{m.dip:.0f}/{m.rake:.0f}")
        a.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), fontsize=6, frameon=False)
        a.set_title(f"{k}, weight {2 * rr.weight.iloc[0]:.2f}", fontsize=7)
    save(fig, OUT / f"np_{c}.png")
