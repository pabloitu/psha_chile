"""Trial, not used: representative mechanism (summed moment tensor) of each type in the forearc and backarc of
stats-05 as lower-hemisphere beach balls with both nodal planes, the picked plane over it in black."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.stats import mech as M
from psha9.stats import figs as FG
from psha9.stats.gr import ROOT

HERE = ROOT / "trials/stats04"
COL = {"strike-slip": "#4c72b0", "normal": "#55a868", "reverse": "#c44e52"}


def ball(ax, m, col):
    X, Y = np.meshgrid(np.linspace(-1, 1, 301), np.linspace(-1, 1, 301))
    r = np.hypot(X, Y)
    th = 2 * np.arcsin(np.clip(r, 0, 1) / np.sqrt(2))
    az = np.arctan2(X, Y)
    v = np.stack([np.sin(th) * np.cos(az), np.sin(th) * np.sin(az), np.cos(th)], -1)
    n, s = M.vectors(*m)
    p = np.where(r <= 1, np.sign((v @ n) * (v @ s)), np.nan)
    ax.contourf(X, Y, p, levels=[0, 2], colors=[col])
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, lw=0.8, color="0.2"))


def arc(ax, m, **kw):
    f, d = np.radians(m[0]), np.radians(m[1])
    a = np.array([np.cos(f), np.sin(f), 0.0])
    b = np.array([np.cos(d) * np.cos(f + np.pi / 2), np.cos(d) * np.sin(f + np.pi / 2), np.sin(d)])
    t = np.linspace(0, np.pi, 200)
    v = np.outer(np.cos(t), a) + np.outer(np.sin(t), b)
    th, az = np.arccos(np.clip(v[:, 2], -1, 1)), np.arctan2(v[:, 1], v[:, 0])
    rr = np.sqrt(2) * np.sin(th / 2)
    ax.plot(rr * np.sin(az), rr * np.cos(az), **kw)


e = pd.read_csv(ROOT / "runs/stats/stats-05/mech_events.csv", low_memory=False)
e = e[e.inside.astype(bool) & e.cls.isin(["forearc", "backarc"])].copy()
e["kind"], _ = M.kind(e[["pP", "pT", "pB"]].to_numpy(), False)
npd = pd.read_csv(ROOT / "runs/stats/stats-05/npd.csv")
FG.rc()
fig, axs = plt.subplots(2, 3, figsize=(6.0, 4.3))
for i, c in enumerate(("forearc", "backarc")):
    q = e[e.cls == c]
    sh = M.shares(q)
    for j, k in enumerate(("reverse", "normal", "strike-slip")):
        ax = axs[i, j]
        ax.set(aspect="equal", xlim=(-1.15, 1.15), ylim=(-1.5, 1.25))
        ax.axis("off")
        z = q[q.kind == k]
        if z.w.sum() < 1:
            continue
        a, b = M.representative(z)
        ball(ax, a, COL[k])
        arc(ax, a, color="0.25", lw=0.6)
        arc(ax, b, color="0.25", lw=0.6)
        r = npd[(npd.cls == c) & (npd.kind == k)]
        txt = f"{c}, {k}\nshare {sh[k]:.2f}, {z.w.sum():.0f} by weight"
        mean = f"mean {'/'.join(f'{x:.0f}' for x in M.rnd(a))}, {'/'.join(f'{x:.0f}' for x in M.rnd(b))}"
        if len(r):
            pk = tuple(r[["strike", "dip", "rake"]].iloc[0])
            arc(ax, pk, color="k", lw=1.6)
            mean += f"\npick {pk[0]:g}/{pk[1]:g}/{pk[2]:g} (black), Kagan {r.kagan.iloc[0]:.0f}°"
        else:
            mean += "\nnot in the table"
        ax.text(0, 1.12, txt, ha="center", va="bottom", fontsize=6)
        ax.text(0, -1.08, mean, ha="center", va="top", fontsize=5.5, color="0.25")
fig.tight_layout(pad=0.4)
FG.save(fig, HERE / "c_balls.png")
