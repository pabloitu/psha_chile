"""Sketch of the multi-fault ruptures (block C item 22, 57 L; slide, from presentations/261116_psha8_results/figs/
crustal.py fig_sketch): four traces cut into 5 km subsections and a splay; a rupture on one trace, a rupture that
links traces across jumps up to 15 km, one that takes the splay; the trace 25 km away never links."""
import matplotlib.pyplot as plt
import numpy as np

from psha9.common import plots as P

TR = {"F1": [(0, 0), (45, 12)], "F2": [(53, 14), (100, 28)], "F3": [(108, 30), (150, 42)],
      "F4": [(175, 48), (205, 57)], "S": [(100, 28), (116, 56)]}
RUPS = [("a  Fault system", []), ("b  One trace", ["F2"]), ("c  Linked traces, jumps ≤ 15 km", ["F1", "F2", "F3"]),
        ("d  With the splay", ["F1", "F2", "S"])]
BL, RD = P.SERIES[0], "#c0141c"


def sub(p, q, step=5):
    p, q = np.array(p, float), np.array(q, float)
    n = max(int(round(np.hypot(*(q - p)) / step)), 1)
    return [p + (q - p) * k / n for k in range(1, n)]


def gap(a, p, q, t, dy=-7):
    p, q = np.array(p, float), np.array(q, float)
    a.annotate("", p + [0, dy], q + [0, dy], arrowprops=dict(arrowstyle="<->", lw=0.5, color="0.35", shrinkA=0, shrinkB=0))
    a.text(*((p + q) / 2 + [0, dy - 2]), t, ha="center", va="top", fontsize=6, color="0.3")


P.apply()
fig, axs = plt.subplots(2, 2, figsize=(6.9, 3.0), layout="constrained")
for a, (lab, on) in zip(axs.ravel(), RUPS):
    for k, t in TR.items():
        (x0, y0), (x1, y1) = t
        hit = k in on
        a.plot([x0, x1], [y0, y1], color=RD if hit else BL, lw=3.2 if hit else 1.3, ls="--" if k == "S" and not hit else "-",
               solid_capstyle="round", zorder=4 if hit else 3)
        if not on:
            d = np.array(t[1], float) - np.array(t[0], float)
            n = np.array([-d[1], d[0]]) / np.hypot(*d) * 1.6
            for p in sub(*t):
                a.plot([p[0] - n[0], p[0] + n[0]], [p[1] - n[1], p[1] + n[1]], color=BL, lw=0.6)
            if k != "S":
                a.text(*(np.mean(t, 0) + [3, -8]), k, ha="center", fontsize=6.5, color="0.25")
    if not on:
        gap(a, TR["F1"][1], TR["F2"][0], "8 km")
        gap(a, TR["F3"][1], TR["F4"][0], "25 km, no link", dy=-6)
        a.text(118, 57, "Splay", ha="left", va="center", fontsize=6.5, color="0.25")
        a.text(210, -12, "Ticks: 5 km subsections", ha="right", fontsize=6, color="0.4")
    a.text(-8, 70, lab, fontsize=7, va="top", color="0.15")
    a.set(xlim=(-8, 212), ylim=(-14, 72), aspect="equal")
    a.axis("off")
print(P.save(fig, "crustal", "mf_sketch"))
