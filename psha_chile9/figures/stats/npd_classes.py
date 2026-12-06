"""One in-slab or crustal class: its mechanisms on the Kaverina diagram, coloured by type, and the planes of its
nodal-plane table as filled beach balls (topic 36 V-AB: trials/stats03/items.py item_class on the STATS run of
config/fig.yaml; Pablo, 1 Dec: the Kaverina diagram and filled beach balls in place of the Frohlich triangle and the
stereonets, in the house style of 36 AK and AJ). Events inside completeness sized by Mw, faded by weight; stars at
the table planes sized by the type weight. Event types by the limits of config/stats.yaml (planes.limits), as the
table. One figure per class, eight with arc north."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from kaverina import octant, project
from stats_common import PF, ST

from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.stats import mech as M2

TC = {"normal": "#2166ac", "reverse": "#b2182b", "strike-slip": "#4d9221", "oblique": "#9e9e9e"}

ev, npd = pd.read_csv(ST / "mech_events.csv", low_memory=False), pd.read_csv(ST / "npd.csv")
lab = dict(PF.CLASS) | {k: (f"{PF.CLASS[c][0]} north of {-v:g}° S", PF.CLASS[c][1]) for c, d in M2.P.get("parts", {}).items() for k, v in d.items()}
P.apply()
for c in dict.fromkeys(npd.cls):
    q = ev[ev.inside & (ev.cls == c)].copy()
    q["kind"] = M2.kind(q[["pP", "pT", "pB"]].to_numpy(), False)[0]
    q = q.sort_values("mw")
    r = npd[npd.cls == c].reset_index(drop=True)
    fig = plt.figure(figsize=(6.9, 2.5))
    ax = fig.add_axes([0.01, 0.02, 0.36, 0.86])
    out = octant(ax)
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(out[:, 1].min() - 0.2, out[:, 1].max() + 0.15)
    x, y = project(q[["pP", "pT", "pB"]].to_numpy(float))
    ax.scatter(x, y, s=(q.mw - 4.2) ** 3 * 2.5, c=[TC[k] for k in q.kind], alpha=0.2 + 0.5 * q.w, edgecolor="white", lw=0.2, zorder=2)
    fx, fy = project(M2.plunges(*r[["strike", "dip", "rake"]].to_numpy(float).T))
    ax.scatter(fx, fy, marker="*", s=40 + 160 * r.weight, c=[TC[k] for k in r.kind], edgecolor="0.1", lw=0.6, zorder=3)
    nm = lab[c][0]
    fig.text(0.015, 0.97, nm[0].upper() + nm[1:], fontsize=7, va="top", color="0.1")
    fig.text(0.015, 0.89, f"{q.w.sum():.0f} events by weight", fontsize=5.5, va="top", color="0.4")
    b = fig.add_axes([0.38, 0.02, 0.61, 0.96])
    b.set(xlim=(0, 6.1), ylim=(-1.6, 1.4), aspect="equal")
    b.axis("off")
    for j, m in enumerate(r.itertuples()):
        x0 = 0.85 + 3.0 * j
        M.beach(b, x0, 0.25, 1.5, (m.strike, m.dip, m.rake), TC[m.kind], alpha=0.9, lw=0.5, n=301)
        a2 = M2.aux((m.strike, m.dip, m.rake))
        b.text(x0 + 0.95, 0.25, f"{m.kind[0].upper() + m.kind[1:]}, weight {m.weight:.2f}\n{m.strike:.0f} / {m.dip:.0f} / {m.rake:.0f}\n"
               f"{a2[0] % 360:.0f} / {a2[1]:.0f} / {a2[2]:.0f}", va="center", fontsize=6, linespacing=1.5)
    h = [plt.Line2D([], [], ls="", marker="o", ms=4, color=TC[k], label=k[0].upper() + k[1:]) for k in ("normal", "reverse", "strike-slip")]
    h += [plt.Line2D([], [], ls="", marker="o", ms=np.sqrt((mw - 4.2) ** 3 * 2.5), color="0.5", alpha=0.6, label=f"Mw {mw}") for mw in (5, 6, 7)]
    h += [plt.Line2D([], [], ls="", marker="*", ms=8, mfc="0.7", mec="0.1", mew=0.6, label="Plane of the table")]
    b.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=7, fontsize=5.5, frameon=False, handletextpad=0.3, columnspacing=1.0)
    P.save(fig, "stats", f"np_{c}")
