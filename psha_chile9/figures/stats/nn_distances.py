"""Nearest-neighbour distances of the STATS run (topic 30 C: psha_chile8 explore/B9 nearest_neighbour, redrawn in the
house style, Pablo 26 Nov; both panels, Pablo 29 Nov): left, the histogram of log10 eta (Zaliapin and Ben-Zion 2013) of
the events since the run's `nn.since` with the threshold the run found between the two modes; right, the rescaled time
and distance to the parent, the threshold as the line T R = eta_0. The run writes eta and the parent of every event;
T and R are recomputed here with the run's b, d_f and distance (psha9.stats.decluster), and checked against eta."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from stats_common import ST, save

from psha9.common import plots as P
from psha9.stats.decluster import km
from psha9.stats.run import S, decyear

P.apply(8)
y = yaml.safe_load((ST / "run.yaml").read_text())["found"]
thr, b, df = y["nn"]["threshold"], y["nn"]["b"], S["decluster"]["nn"]["df"]
n = pd.read_csv(ST / "declustered_nn.csv")
c = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False, usecols=["event_id", "time", "lon", "lat", "mw"])
c["t"] = decyear(c.time)
n = n.merge(c, on="event_id").merge(c.add_suffix("_p"), left_on="parent", right_on="event_id_p", how="left")
k = np.isfinite(n.log10_eta) & (n.t >= S["decluster"]["nn"]["since"])
n = n[k]
f = 10 ** (-b * n.mw_p.round(1) / 2)
T = (n.t - n.t_p) * f
R = np.maximum(km(n.lon, n.lat, n.lon_p, n.lat_p), 1.0) ** df * f
err = np.abs(np.log10(T * R) - n.log10_eta).max()
print(len(n), "events since", S["decluster"]["nn"]["since"], "threshold", thr, f"largest |log10(TR) - log10 eta| {err:.3f}")
fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.0), gridspec_kw=dict(wspace=0.28))
ax[0].hist(n.log10_eta, bins=80, color=P.SERIES[0], lw=0)
ax[0].axvline(thr, color=P.BAND["M ≥ 7"], lw=1.0)
ax[0].set_xlabel(r"$\log_{10}$ nearest-neighbour distance $\eta$")
ax[0].set_ylabel("Events")
ax[1].scatter(np.log10(T), np.log10(R), s=1.5, color=P.SERIES[0], alpha=0.3, lw=0, rasterized=True)
xs = np.array([-9, 0.5])
ax[1].plot(xs, thr - xs, color=P.BAND["M ≥ 7"], lw=1.0)
ax[1].set_xlabel(r"$\log_{10}$ rescaled time $T$")
ax[1].set_ylabel(r"$\log_{10}$ rescaled distance $R$")
for a in ax:
    P.darkgrid(a)
ax[0].legend([plt.Line2D([], [], color=P.BAND["M ≥ 7"], lw=1.0)], [f"Threshold $\\log_{{10}}\\eta_0 = {thr:.2f}$"], frameon=False, fontsize=6.5,
             loc="upper left")
save(fig, "nn_distances.png")
