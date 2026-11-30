"""b of the seven interface segments against the whole margin (topic 33 P: trials/stats04/a_bseg.py on the STATS run,
Pablo 26 Nov: clearer legend): own b of each segment with its 5-95 % range, the b shared by the seven (random-effects
mean, DerSimonian and Laird 1986), the whole margin's b with its 5-95 % band, and the four segments of stats-03 as
drawn in the trial (that run is the comparison the trial made; it is not refitted)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST, fits, save

from psha9.common import plots as P
from psha9.stats import figs as FG

OLD = P.ROOT / "runs/stats/stats-03/fits.csv"
OLD_LIM = {"seg1": (45.55, 37), "seg2": (37, 32), "seg3": (32, 26), "seg4": (26, 17.1)}
C = P.CLASS_COLOR["interface"]


def shrink(b, s):
    w = 1 / s ** 2
    mu = (w * b).sum() / w.sum()
    tau2 = max(0.0, ((w * (b - mu) ** 2).sum() - (b.size - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (s ** 2 + tau2)
    return (ws * b).sum() / ws.sum(), np.sqrt(tau2)


x = fits()
x = x[x["shape"] == "taper"].set_index("unit")
seg = [u for u in x.index if u.startswith("seg")]
lim = [float(v) for v in x.loc[seg, "name"].str.extract(r"(\d+\.?\d*)–")[0]] + [float(x.loc[seg[-1], "name"].split("–")[1].split("°")[0])]
b, s = x.loc[seg, "b"].to_numpy(), x.loc[seg, "b_sd"].to_numpy()
mu, tau = shrink(b, s)
m = x.loc["interface"]
o = pd.read_csv(OLD)
o = o[o["shape"] == "taper"].set_index("unit")

FG.rc()
fig, ax = plt.subplots(figsize=(6.9, 3.0))
mid = [(a + c) / 2 for a, c in zip(lim, lim[1:])]
ax.axhspan(m.b - 1.645 * m.b_sd, m.b + 1.645 * m.b_sd, color="0.5", alpha=0.18, lw=0)
ax.axhline(m.b, color="0.35", lw=0.8)
ax.axhline(mu, color="#dd8452", lw=1.0, ls=(0, (4, 2)))
for k, (a, c) in OLD_LIM.items():
    ax.plot([a, c], [o.loc[k, "b"]] * 2, color="0.55", lw=2.5, solid_capstyle="butt", alpha=0.7)
ax.errorbar(mid, b, yerr=1.645 * s, fmt="o", color=C, ms=4, capsize=2, lw=0.8)
for v, r in zip(mid, x.loc[seg].itertuples()):
    ax.text(v, 0.66, f"{r.Index[3:]}\n{int(r.n_complete)}", ha="center", va="bottom", fontsize=5.5, color="0.3")
for v in lim:
    ax.axvline(v, color="0.6", lw=0.4)
ax.set(xlim=(46, 15), ylim=(0.64, 1.18), xlabel="Latitude (° S)", ylabel="b")
ax.text(46.3, 0.66, "segment\ncomplete events", ha="right", va="bottom", fontsize=5.5, color="0.3")
h = [plt.Line2D([], [], ls="", marker="o", color=C, ms=4, label="Segment: own b, 5–95 %"),
     plt.Line2D([], [], color="#dd8452", lw=1.0, ls=(0, (4, 2)), label=f"Shared by the seven segments, {mu:.2f}"),
     (plt.Rectangle((0, 0), 1, 1, color="0.5", alpha=0.18), plt.Line2D([], [], color="0.35", lw=0.8)),
     plt.Line2D([], [], color="0.55", lw=2.5, alpha=0.7, label="Four segments of stats-03")]
ax.legend(h, [h[0].get_label(), h[1].get_label(), f"Whole margin, {m.b:.2f}, 5–95 %", h[3].get_label()], frameon=False, fontsize=6,
          loc="upper left", ncol=2)
print(f"shared {mu:.3f}, between-segment sd {tau:.3f}; margin {m.b:.3f} ± {m.b_sd:.3f}")
save(fig, "segment_b.png")
