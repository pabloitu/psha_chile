"""Crustal background of the crustal run of config/fig.yaml (block C items 10, 11, 13): the kernel calibration (55 R;
test log-likelihood against the kernel n, events before 2010 against 2010 to the end, the n used circled), for the
reference nearest-neighbour declustering and for all options; the rate pattern N(Mw >= 5) per 0.1° cell and year of
the four classes summed, nearest neighbour, north and south halves, on the basemap with per-value opacity and the
class polygons (55 S); and the same for Gardner–Knopoff beside it (55 V)."""
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

import cr_common as K
from cr_common import P
from psha9.common.plots import maps as M

T = K.RUN / "tables"
cal, pick = pd.read_csv(T / "calibration.csv"), pd.read_csv(T / "kernel_n.csv")
n5 = pd.read_csv(T / "class_fits.csv").query("rates == 'full' and shape == 'taper'").set_index("unit").rate
B = K.C.CFG["background"]
DN = {"nn": "Nearest neighbour", "gk": "Gardner–Knopoff", "gk_gruenthal": "Grünthal", "gk_uhrhammer": "Uhrhammer"}
CL = list(K.C.CLASSES)
poly = gpd.read_file(P.run("data") / "crustal_classes.geojson")
DH = 0.1
LIM = (-5.5, -1.5)
P.apply()


def kernel(ax, k):
    for c in CL + ["crustal"]:
        q = cal[(cal.option == k) & (cal.unit == c)].sort_values("n")
        col = P.CLASS_COLOR[c] if c in CL else "0.35"
        ax.plot(q.n, q.dloglik, "--" if c == "crustal" else "-", marker="o", ms=2.5, lw=1.0, color=col, zorder=4)
        if c in CL:
            b = q[q.n == int(pick[(pick.option == k) & (pick.unit == c)].n.iloc[0])]
            ax.plot(b.n, b.dloglik, "o", ms=6, mfc="none", mec=col, mew=1.1, zorder=5)
    ax.axvspan(0.85, B["calibration"]["n_min"] * 0.9, color="0.8", alpha=0.5, lw=0, zorder=1)
    ax.axhline(-2, color="0.45", lw=0.7, ls=":", zorder=2)
    P.darkgrid(ax)
    ax.set_xscale("log")
    ax.set(xlim=(0.85, 118), ylim=(-25, 2))
    ax.set_xticks(B["calibration"]["cands"], [str(n) for n in B["calibration"]["cands"]])
    ax.minorticks_off()


def khandles():
    h = [plt.Line2D([], [], color=P.CLASS_COLOR[c], marker="o", ms=2.5, lw=1.0) for c in CL] + [plt.Line2D([], [], color="0.35", ls="--", marker="o", ms=2.5, lw=1.0),
         plt.Line2D([], [], ls="", marker="o", ms=6, mfc="none", mec="0.3", mew=1.1)]
    return h, [P.CLASS_NAME[c] for c in CL] + ["All crustal", "n used"]


# kernel, reference option
fig, ax = plt.subplots(figsize=(3.4, 2.6), layout="constrained")
kernel(ax, "nn")
ax.set(xlabel="Kernel n", ylabel="Test log-likelihood − best")
fig.legend(*khandles(), loc="outside lower center", ncol=3, fontsize=6, frameon=False)
print(P.save(fig, "crustal", "kernel_nn"))
# kernel, every option
fig, axs = plt.subplots(1, 4, figsize=(6.9, 2.3), sharey=True, layout="constrained")
for ax, k in zip(axs, B["patterns"]):
    kernel(ax, k)
    ax.text(0.96, 0.05, DN[k], transform=ax.transAxes, ha="right", va="bottom", fontsize=6.5)
    ax.set_xlabel("Kernel n")
axs[0].set_ylabel("Test log-likelihood − best")
fig.legend(*khandles(), loc="outside lower center", ncol=6, fontsize=6, frameon=False)
print(P.save(fig, "crustal", "kernel_all"))


def mesh(ax, lon, lat, v, fade=(0.15, 0.95), **kw):
    x = np.round(np.arange(lon.min(), lon.max() + DH / 2, DH), 2)
    y = np.round(np.arange(lat.min(), lat.max() + DH / 2, DH), 2)
    z = np.full((y.size, x.size), np.nan)
    z[np.rint((lat - y[0]) / DH).astype(int), np.rint((lon - x[0]) / DH).astype(int)] = v
    q = np.clip((z - kw["vmin"]) / (kw["vmax"] - kw["vmin"]), 0, 1)
    kw["alpha"] = np.where(np.isfinite(z), fade[0] + (fade[1] - fade[0]) * q, 0.0)
    return ax.pcolormesh(np.r_[x - DH / 2, x[-1] + DH / 2], np.r_[y - DH / 2, y[-1] + DH / 2], z, transform=M.PC, **kw)


def pattern(opts, name):
    hv = M.halves()
    w, h = M.panel_size(hv[0][1], 6.6 / (2 * len(opts)))
    fig = plt.figure(figsize=(6.9, h + 0.75), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.01)
    gs = fig.add_gridspec(2, 2 * len(opts), height_ratios=[h, 0.08])
    for i, k in enumerate(opts):
        p = pd.read_csv(T / f"pattern_{k}.csv")
        v = sum(p[c].to_numpy() * n5[c] for c in CL)
        ok = v > 0
        for j, (_, ext) in enumerate(hv):
            ax = M.domain_map(fig, (gs[0, 2 * i + j],), ext, labels="left" if i + j == 0 else ("right" if (i, j) == (len(opts) - 1, 1) else "bottom"), fs=5.5, trench=False)
            mesh(ax, p.lon.to_numpy()[ok], p.lat.to_numpy()[ok], np.log10(v[ok]), cmap="magma", vmin=LIM[0], vmax=LIM[1], zorder=3, rasterized=True)
            for g in shapely.get_parts(poly.boundary.values):
                x = shapely.get_coordinates(g)
                ax.plot(x[:, 0], x[:, 1], color="0.2", lw=0.35, ls="--", transform=M.PC, zorder=4)
            if j == 0:
                ax.text(0.04, 0.985, DN[k], transform=ax.transAxes, va="top", fontsize=6.5, zorder=7, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.2))
        print(k, f"N(>=5) {v.sum():.3f} per year")
    cax = fig.add_subplot(gs[1, :])
    cb = fig.colorbar(plt.cm.ScalarMappable(mc.Normalize(*LIM), "magma"), cax=cax, orientation="horizontal")
    cb.set_label("log$_{10}$ N($M_\\mathrm{w}$ ≥ 5) per cell and year", fontsize=5.5)
    cb.ax.tick_params(labelsize=5, length=0)
    cb.outline.set_visible(False)
    print(P.save(fig, "crustal", name))


pattern(["nn"], "pattern_nn")
pattern(["nn", "gk"], "pattern_nn_gk")
