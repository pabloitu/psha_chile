"""Trial, not used: item a. Interface b with seven segments: own b (ESHM20 count of complete events), the b shared by
the seven (random-effects mean, DerSimonian and Laird 1986, as psha_chile8's shared option), the b of neighbour pairs,
and the whole margin; against the four segments of stats-03."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.stats import figs as FG
from psha9.stats.gr import ROOT

HERE = ROOT / "trials/stats04"
x = pd.read_csv(ROOT / "runs/stats/stats-05/fits.csv")
x = x[x["shape"] == "taper"].set_index("unit")
o = pd.read_csv(ROOT / "runs/stats/stats-03/fits.csv")
o = o[o["shape"] == "taper"].set_index("unit")
seg = [f"seg{i}" for i in range(1, 8)]
lim = [-45.55, -37, -32, -29.9, -26, -23.3, -19.1, -15.5]
old = {"seg1": (-45.55, -37), "seg2": (-37, -32), "seg3": (-32, -26), "seg4": (-26, -17.1)}


def shrink(b, s):
    w = 1 / s ** 2
    mu = (w * b).sum() / w.sum()
    tau2 = max(0.0, ((w * (b - mu) ** 2).sum() - (b.size - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (s ** 2 + tau2)
    return (ws * b).sum() / ws.sum(), np.sqrt(1 / ws.sum()), np.sqrt(tau2)


b, s = x.loc[seg, "b"].to_numpy(), x.loc[seg, "b_sd"].to_numpy()
mu, se, tau = shrink(b, s)
rows = []
for i, u in enumerate(seg):
    r = x.loc[u]
    nb = [j for j in (i - 1, i + 1) if 0 <= j < 7]
    pair = {seg[j]: shrink(b[[i, j]], s[[i, j]])[0] for j in nb}
    rows.append(dict(unit=u, band=f"{-lim[i]:g}–{-lim[i + 1]:g}° S", n_complete=int(r.n_complete), events=int(r.events), b=r.b, b_sd=r.b_sd,
                     z_shared=(r.b - mu) / r.b_sd, z_margin=(r.b - x.loc["interface", "b"]) / r.b_sd,
                     **{f"b_with_{k}": v for k, v in pair.items()}))
t = pd.DataFrame(rows)
t.round(3).to_csv(HERE / "a_bseg.csv", index=False)
print(t.round(3).to_string(index=False))
print(f"shared (random effects) {mu:.3f} ± {se:.3f}, between-segment sd {tau:.3f}; margin {x.loc['interface', 'b']:.3f} ± {x.loc['interface', 'b_sd']:.3f}")

FG.rc()
fig, ax = plt.subplots(figsize=(6.9, 3.0))
mid = [(a + c) / 2 for a, c in zip(lim, lim[1:])]
m = x.loc["interface"]
ax.axhspan(m.b - 1.645 * m.b_sd, m.b + 1.645 * m.b_sd, color="0.5", alpha=0.18, lw=0, label=f"Whole margin {m.b:.2f}")
ax.axhline(mu, color="#dd8452", lw=1.0, ls=(0, (4, 2)), label=f"Shared by the seven {mu:.2f} (between-segment sd {tau:.2f})")
for k, (a, c) in old.items():
    ax.plot([-a, -c], [o.loc[k, "b"]] * 2, color="0.55", lw=2.5, solid_capstyle="butt", alpha=0.7)
ax.plot([], [], color="0.55", lw=2.5, alpha=0.7, label="Four segments, stats-03")
ax.errorbar([-v for v in mid], b, yerr=1.645 * s, fmt="o", color=FG.color(dict(cls="interface", family="interface")), ms=4, capsize=2, lw=0.8,
            label="Own b, 5–95 %, seven segments")
for v, bb, r in zip(mid, b, t.itertuples()):
    ax.text(-v, 0.66, f"{r.unit[3:]}\n{r.n_complete}", ha="center", va="bottom", fontsize=5.5, color="0.3")
for v in lim:
    ax.axvline(-v, color="0.6", lw=0.4)
ax.set(xlim=(46, 15), ylim=(0.64, 1.18), xlabel="Latitude, ° S", ylabel="b")
ax.text(46.3, 0.66, "segment\ncomplete events", ha="right", va="bottom", fontsize=5.5, color="0.3")
ax.legend(frameon=False, fontsize=6, loc="upper left", ncol=2)
FG.save(fig, HERE / "a_bseg.png")
