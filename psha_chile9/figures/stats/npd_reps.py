"""Representative mechanism (summed moment tensor) of each type in every crustal class as a lower-hemisphere beach
ball with both nodal planes, the table plane over it in black with its Kagan angle to the mean (topic 36 AG:
trials/stats04/c_balls.py, redrawn on the STATS run of config/fig.yaml; Pablo, 1 Dec: all crustal classes, the arc
north of the split apart; the balls by the house helper). A type below one event by weight is left blank."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import FG, ST

from psha9.common import plots as P
from psha9.common.plots import maps as MP
from psha9.stats import mech as M

COL = {"strike-slip": "#4d9221", "normal": "#2166ac", "reverse": "#b2182b"}


def arc(ax, m, **kw):
    f, d = np.radians(m[0]), np.radians(m[1])
    a = np.array([np.cos(f), np.sin(f), 0.0])
    b = np.array([np.cos(d) * np.cos(f + np.pi / 2), np.cos(d) * np.sin(f + np.pi / 2), np.sin(d)])
    t = np.linspace(0, np.pi, 200)
    v = np.outer(np.cos(t), a) + np.outer(np.sin(t), b)
    th, az = np.arccos(np.clip(v[:, 2], -1, 1)), np.arctan2(v[:, 1], v[:, 0])
    rr = np.sqrt(2) * np.sin(th / 2)
    ax.plot(rr * np.sin(az), rr * np.cos(az), **kw)


CLS = ["forearc", "arc", "arc_north", "backarc", "patagonia"]
cut = M.P["parts"]["arc"]["arc_north"]
NAME = {"forearc": "Forearc", "arc": f"Arc south of {-cut:g}° S", "arc_north": f"Arc north of {-cut:g}° S", "backarc": "Backarc", "patagonia": "Patagonia"}
e = pd.read_csv(ST / "mech_events.csv", low_memory=False)
e = e[e.inside.astype(bool) & e.cls.isin(CLS)].copy()
e["kind"], _ = M.kind(e[["pP", "pT", "pB"]].to_numpy(), False)
npd = pd.read_csv(ST / "npd.csv")
P.apply()
fig, axs = plt.subplots(len(CLS), 3, figsize=(5.6, 1.75 * len(CLS)), layout="constrained")
fig.get_layout_engine().set(h_pad=0.01, w_pad=0.01, hspace=0.0, wspace=0.0)
for j, k in enumerate(("reverse", "normal", "strike-slip")):
    axs[0, j].set_title(k[0].upper() + k[1:], fontsize=7, pad=8, loc="center")
for i, c in enumerate(CLS):
    q = e[e.cls == c]
    sh = M.shares(q)
    axs[i, 0].text(-1.75, 0, NAME[c], rotation=90, ha="center", va="center", fontsize=7)
    for j, k in enumerate(("reverse", "normal", "strike-slip")):
        ax = axs[i, j]
        ax.set(aspect="equal", xlim=(-1.9 if j == 0 else -1.15, 1.15), ylim=(-1.75, 1.35))
        ax.axis("off")
        z = q[q.kind == k]
        if z.w.sum() < 1:
            continue
        a, b = M.representative(z)
        MP.beach(ax, 0, 0, 2, a, COL[k], alpha=0.9, lw=0.6, n=301)
        arc(ax, a, color="0.25", lw=0.5, zorder=5)
        arc(ax, b, color="0.25", lw=0.5, zorder=5)
        r = npd[(npd.cls == c) & (npd.kind == k)]
        txt = f"share {sh[k]:.2f}, {z.w.sum():.0f} by weight"
        mean = f"mean {'/'.join(f'{x:.0f}' for x in M.rnd(a))}, {'/'.join(f'{x:.0f}' for x in M.rnd(b))}"
        if len(r):
            pk = tuple(r[["strike", "dip", "rake"]].iloc[0])
            arc(ax, pk, color="k", lw=1.4, zorder=6)
            kg = r.kagan.iloc[0]
            mean += f"\ntable {pk[0]:g}/{pk[1]:g}/{pk[2]:g}" + (f", Kagan {kg:.0f}°" if np.isfinite(kg) else ", fault plane")
        else:
            mean += "\nnot in the table"
        ax.text(0, 1.1, txt, ha="center", va="bottom", fontsize=5.5)
        ax.text(0, -1.1, mean, ha="center", va="top", fontsize=5.2, color="0.25")
        print(c, k, round(sh[k], 2), round(z.w.sum(), 1), M.rnd(a), r.kagan.tolist())
P.save(fig, "stats", "npd_reps")
