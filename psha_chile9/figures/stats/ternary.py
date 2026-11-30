"""Mechanism types per in-slab and crustal class on the Kaverina diagram (topic 36 AK; Pablo 27 Nov: the Kaverina
diagram in place of the Frohlich triangle, only the octant in grey, clearer labels): events inside completeness sized
by Mw, the planes of the table as stars sized by their weight, from the STATS run of config/fig.yaml.

The diagram: an event's (P, T, B) plunges give a unit vector (sin P, sin T, sin B) on the octant of the focal sphere;
Frohlich (1992) projects it from the sphere's centre onto the plane tangent at the octant centre (a straight-edged
triangle, psha9.stats.mech.ternary), Kaverina et al. (1996, not read) by the Lambert azimuthal equal-area projection
about the same centre, so equal areas of the sphere stay equal on the page and the octant's edges bow outwards. The
class regions are those of the FMC diagram (Alvarez-Gomez 2019, functionsFMC.py `mecclass`, read on GitHub 27 Nov;
Pablo's sketch): a pure class where the largest plunge is 67.5 degrees or more, else a mixed class named by the largest
plunge and then the larger of the other two. The boundaries are the three pure arcs and the three great circles of two
equal plunges through the octant centre, each from a corner to the midpoint of the opposite edge. The nodal-plane
table itself was built with the limits of config/stats.yaml (planes.limits), not with these regions.
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import PF, ST, save

from psha9.stats import mech as M

C35 = np.radians(35.26)
NAME = {"normal": "Normal", "reverse": "Reverse", "strike-slip": "Strike-slip"}
PURE = 67.5
# the seven FMC regions: (P, T, B) plunges of a point inside each, for the label
REGION = {"N": (52, 34, 18), "N–SS": (52, 18, 34), "SS–N": (34, 18, 52), "SS": (8, 5, 80), "SS–R": (18, 34, 52), "R–SS": (18, 52, 34), "R": (34, 52, 18)}


def project(pl):
    """Kaverina coordinates of (P, T, B) plunges in degrees."""
    p, t, b = np.radians(np.asarray(pl, float)).T
    z = np.arctan2(np.sin(t), np.sin(p)) - np.pi / 4
    k = np.sqrt(2 / (1 + np.sin(C35) * np.sin(b) + np.cos(C35) * np.cos(b) * np.cos(z)))
    return k * np.cos(b) * np.sin(z), k * (np.cos(C35) * np.sin(b) - np.sin(C35) * np.cos(b) * np.cos(z))


def bounds(n=60):
    """The FMC class boundaries: a small circle at PURE around each corner, and from the octant centre the three
    lines where two plunges are equal (the third one larger), to the midpoint of the opposite edge."""
    out = []
    g = np.linspace(0, np.pi / 2, n)
    for i in range(3):
        pl = np.zeros((n, 3))
        pl[:, i] = PURE
        pl[:, [j for j in range(3) if j != i]] = np.degrees(np.arcsin(np.cos(np.radians(PURE)) * np.c_[np.cos(g), np.sin(g)]))
        out.append(np.c_[project(pl)])
    # the three great circles of two equal plunges, each from a corner through the centre to the opposite edge:
    # P = T (N | R, SS-N | SS-R), B = T (N | N-SS, SS-R | R-SS), B = P (R | R-SS, N-SS | SS-N); checked against the
    # FMC rule on a random set of mechanisms (FIG_03, 27 Nov)
    for i in range(3):
        a = np.linspace(0, 45, n)
        c = np.degrees(np.arcsin(np.sqrt(np.clip(1 - 2 * np.sin(np.radians(a)) ** 2, 0, 1))))
        pl = np.c_[a, a, a]
        pl[:, i] = c
        out.append(np.c_[project(pl)])
    return out


def edges(n=60):
    """The octant's outline: on each edge one plunge is zero and the other two are complementary."""
    e = np.linspace(0, 90, n)
    pts = []
    # chained: reverse corner to normal (T falls, P rises), normal to strike-slip, strike-slip to reverse
    for i, j in ((0, 1), (2, 0), (1, 2)):
        pl = np.zeros((n, 3))
        pl[:, i], pl[:, j] = e, 90 - e
        pts.append(np.c_[project(pl)])
    return np.vstack(pts)


ev, npd = pd.read_csv(ST / "mech_events.csv", low_memory=False), pd.read_csv(ST / "npd.csv")
q0 = ev[ev.inside]
cls = list(dict.fromkeys(q0.cls))
lab = dict(PF.CLASS) | {k: (f"{PF.CLASS[c][0]} north of {-v:g}° S", PF.CLASS[c][1]) for c, d in M.P.get("parts", {}).items() for k, v in d.items()}
corner = {k: tuple(float(v[0]) for v in project(np.array([[90.0 * (k == "normal"), 90.0 * (k == "reverse"), 90.0 * (k == "strike-slip")]])))
          for k in NAME}
out = edges()
nr = -(-(len(cls) + 1) // 4)
PF.rc()
fig, axs = plt.subplots(nr, 4, figsize=(6.9, 2.2 * nr))
panels = list(axs.flat[:len(cls)])
if len(cls) % 4 == 0:
    for ax in axs[-1]:
        ax.remove()
    key = fig.add_subplot(axs[0, 0].get_gridspec()[-1, :2])
else:
    key = axs.flat[len(cls)]
    for ax in axs.flat[len(cls) + 1:]:
        ax.axis("off")
for ax, c in zip(panels + [key], cls + [None]):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.5, 4.5 if c is None else 1.5)
    ax.set_ylim(out[:, 1].min() - 0.2, out[:, 1].max() + 0.75)
    ax.fill(out[:, 0], out[:, 1], color="0.9", zorder=0)
    ax.plot(np.r_[out[:, 0], out[0, 0]], np.r_[out[:, 1], out[0, 1]], color="0.4", lw=0.6, zorder=1)
    for line in bounds():
        ax.plot(line[:, 0], line[:, 1], color="white", lw=0.9, zorder=1)
    for k, (xx, yy) in corner.items():
        ax.text(xx, yy + (0.07 if k == "strike-slip" else -0.09), NAME[k], ha="center", va="bottom" if k == "strike-slip" else "top",
                fontsize=5.5, color="0.35")
    if c is None:
        for name, pl in REGION.items():
            xx, yy = project(np.array([pl], float))
            ax.text(float(xx[0]), float(yy[0]), name, ha="center", va="center", fontsize=5.5, color="0.25")
        for m in (5, 6, 7):
            ax.scatter([], [], s=(m - 4.2) ** 3 * 2, color="0.5", alpha=0.6, label=f"Event, Mw {m}")
        ax.scatter([], [], marker="*", s=80, color="0.7", edgecolor="0.1", lw=0.6, label="Plane of the table, sized by its weight")
        ax.legend(loc="center left", bbox_to_anchor=(0.36, 0.45), frameon=False, labelspacing=0.6, fontsize=5.5, handletextpad=0.4)
        ax.text(-1.45, out[:, 1].max() + 0.72, "Classes of the diagram", fontsize=6.5, va="top", color="0.1")
        ax.text(-1.45, out[:, 1].max() + 0.52, "N normal, SS strike-slip, R reverse; N–SS: mostly normal, then strike-slip",
                fontsize=5.5, va="top", color="0.4")
        continue
    q = q0[q0.cls == c].sort_values("mw")
    x, y = project(q[["pP", "pT", "pB"]].to_numpy(float))
    ax.scatter(x, y, s=(q.mw - 4.2) ** 3 * 2, color=lab[c][1], alpha=0.2 + 0.5 * q.w, edgecolor="white", lw=0.2, zorder=2)
    r = npd[npd.cls == c]
    fx, fy = project(M.plunges(*r[["strike", "dip", "rake"]].to_numpy(float).T))
    ax.scatter(fx, fy, marker="*", s=40 + 160 * r.weight, color=lab[c][1], edgecolor="0.1", lw=0.6, zorder=3)
    for xx, yy, w in zip(fx, fy, r.weight):
        ax.text(xx + 0.09, yy + 0.06, f"{w:.2f}", fontsize=5.5, zorder=4)
    nm = lab[c][0]
    ax.text(-1.45, out[:, 1].max() + 0.72, nm[0].upper() + nm[1:], fontsize=6.5, va="top", color="0.1")
    ax.text(-1.45, out[:, 1].max() + 0.52, f"{q.w.sum():.0f} events by weight", fontsize=5.5, va="top", color="0.4")
fig.tight_layout(pad=0.3)
save(fig, "ternary.png")
