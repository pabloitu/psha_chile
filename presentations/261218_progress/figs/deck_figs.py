"""Four figures of the 261218 deck, from the final runs' tables (nothing computed):
haz_map_pga475.png (haz-28 grid, colour scale ending at the largest value), paperB_south.png (faults' effect in the
south, values at Puerto Aysén), csn_sites.png (ours against the CSN's published PGA 475 yr),
paperA_shares.png (shares by family at the 25 sites, with a map of the sites).

Run from the deck folder: python figs/deck_figs.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tifffile
from matplotlib.colors import PowerNorm, TwoSlopeNorm
from matplotlib.patches import ConnectionPatch

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
P9 = ROOT / "psha_chile9"
H = P9 / "runs/hazard/haz-27/tables"
OUT = HERE / "figures"
plt.rcParams.update({"font.size": 24, "axes.labelsize": 24, "xtick.labelsize": 18, "ytick.labelsize": 18,
                     "legend.fontsize": 20, "legend.frameon": False, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.bbox": "tight"})

BM = ROOT / "data/basemaps/basemap_chile_gray/basemap_gray.tif"
DX, LON0, LAT0 = 0.004, -80.0, -17.0  # from the GeoTIFF tags (the .tfw is stale)
tif = tifffile.imread(BM)


def crop(e):
    a0, a1 = int((e[0] - LON0) / DX), int((e[1] - LON0) / DX)
    b0, b1 = int((LAT0 - e[3]) / DX), int((LAT0 - e[2]) / DX)
    return tif[max(b0, 0):b1, max(a0, 0):a1, :3]


def boxed(ax):
    for k in ax.spines.values():
        k.set_visible(True)
    ax.set_xticks([])
    ax.set_yticks([])


# hazard map
g = pd.read_csv(P9 / "runs/hazard/haz-28/tables/grid_proposed.csv", usecols=["lon", "lat", "imt", "mean_475"])
g = g[g.imt == "PGA"].reset_index(drop=True)
vmax = g.mean_475.max()
lo = np.round((g.lon - g.lon.min()) / 0.05).astype(int)
la = np.round((g.lat - g.lat.min()) / 0.05).astype(int)
xs = g.lon.min() + (np.arange(lo.max() + 2) - 0.5) * 0.05
ys = g.lat.min() + (np.arange(la.max() + 2) - 0.5) * 0.05
z = np.full((len(ys) - 1, len(xs) - 1), np.nan)
z[la, lo] = g.mean_475
pad = 0.4
edges = np.linspace(g.lat.max() + pad, g.lat.min() - pad, 4)
es = []
for k in range(3):
    x = g[(g.lat <= edges[k]) & (g.lat >= edges[k + 1])]
    es.append([x.lon.min() - pad, x.lon.max() + pad, edges[k + 1], edges[k]])
ws = [(e[1] - e[0]) * np.cos(np.radians((e[2] + e[3]) / 2)) for e in es]
hh, ph, gap = edges[0] - edges[1], 5.9, 0.12
W = ph * sum(ws) / hh + 2 * gap
nrm = PowerNorm(0.5, 0.01, vmax)
fig = plt.figure(figsize=(W, ph + 1.1))
x0 = 0
for w_, e in zip(ws, es):
    w = ph * w_ / hh
    ax = fig.add_axes([x0 / W, 1.1 / (ph + 1.1), w / W, ph / (ph + 1.1)])
    x0 += w + gap
    ax.imshow(crop(e), extent=e, zorder=0)
    pc = ax.pcolormesh(xs, ys, z, cmap="magma", norm=nrm, alpha=0.85, zorder=1, shading="flat", rasterized=True)
    ax.set_xlim(e[0], e[1])
    ax.set_ylim(e[2], e[3])
    ax.set_aspect(1 / np.cos(np.radians((e[2] + e[3]) / 2)))
    boxed(ax)
    ax.text(0.04, 0.02, f"{-e[3]:.0f}° to {-e[2]:.0f}° S", transform=ax.transAxes, fontsize=16,
            bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
cax = fig.add_axes([0.2, 0.45 / (ph + 1.1), 0.6, 0.2 / (ph + 1.1)])
cb = fig.colorbar(pc, cax=cax, orientation="horizontal")
tk = [0.01, 0.1, 0.3, 0.5, 1.0, round(vmax, 2)]
cb.set_ticks(tk, labels=[f"{t:g}" for t in tk])
cb.ax.minorticks_off()
cb.set_label("mean PGA 475 yr (g), Vs30 800 m/s", fontsize=20)
fig.savefig(OUT / "haz_map_pga475.png", dpi=150)
plt.close(fig)

# paper B
x0, x1, y0, y1 = -75.6, -70.4, -47.6, -37.6
d = pd.read_csv(P9 / "trials/fixes_haz/faults_in_maps/with_without_haz28.csv")
d = d[(d.imt == "PGA") & (d.rp == 475) & d.lon.between(x0, x1) & d.lat.between(y0, y1)]
s = pd.read_csv(P9 / "runs/data/data-13/sites_cities.csv")
t, h, c = pd.read_csv(H / "tornado.csv"), pd.read_csv(H / "hazard.csv"), pd.read_csv(H / "csn.csv")
site, poe = "Puerto Aysén", 0.002105
q = t[(t.family == "crustal") & (t.site == site) & (t.imt == "PGA") & (t.poe == poe)]
v = {"CSN model": c[(c.site == site) & (c.imt == "PGA") & (c.poe == poe)].csn_g.iloc[0],
     "without faults": q[q.row == "no_faults"].total_g.iloc[0],
     "multi-fault": q[q.row == "no_faults"].total_base_g.iloc[0],
     "single faults": q[q.row == "segmented"].total_g.iloc[0],
     "our model": h[(h.gmm == "proposed") & (h.site == site) & (h.imt == "PGA") & (h.model == "all")
                    & (h.poe == poe)]["mean"].iloc[0]}
fig = plt.figure(figsize=(13.33, 6.4))
a = fig.add_axes([0.0, 0.08, 0.36, 0.88])
b = fig.add_axes([0.6, 0.16, 0.38, 0.72])
a.imshow(crop([x0, x1, y0, y1]), extent=[x0, x1, y0, y1], aspect=1 / np.cos(np.radians(42.6)), zorder=0)
top = float(d.pct.max())
sc = a.scatter(d.lon, d.lat, c=d.pct, s=7, marker="s", cmap="RdBu_r", norm=TwoSlopeNorm(vmin=-50, vcenter=0, vmax=top),
               linewidths=0, alpha=0.85, zorder=1, rasterized=True)
for n in ["Pucón", "Hornopirén", "Puerto Aysén"]:
    r = s[s.name == n].iloc[0]
    a.plot(r.lon, r.lat, "o", ms=10, mfc="white", mec="black", mew=1.5, zorder=3)
    a.text(r.lon - 0.4, r.lat, n, fontsize=18, va="center", ha="right", zorder=3,
           bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
a.set_xlim(x0, x1)
a.set_ylim(y0, y1)
boxed(a)
cb = fig.colorbar(sc, ax=a, orientation="horizontal", fraction=0.04, pad=0.02)
cb.set_ticks([-50, 0, 50, 100, top], labels=["−50", "0", "50", "100", f"{top:.0f}"])
cb.set_label("with faults, against without (%)", fontsize=20)
a.set_title("PGA 475 yr, 37.6–47.6° S", fontsize=20, loc="left")
labs = list(v)[::-1]
vals = [v[k] for k in labs]
b.barh(range(len(labs)), vals, color=["#1F4E79", "#C9A40E", "#C9A40E", "#B8B8B8", "#555555"], height=0.62,
       edgecolor=["none", "#7a640a", "none", "none", "none"], hatch=["", "//", "", "", ""])
for i, xv in enumerate(vals):
    b.text(xv + 0.01, i, f"{xv:.2f} g", va="center", fontsize=20)
b.set_yticks(range(len(labs)), labs)
b.set_xlim(0, 0.68)
b.set_xlabel("PGA 475 yr (g)")
b.set_title(site, loc="left")
fig.savefig(OUT / "paperB_south.png", dpi=200)
plt.close(fig)

# ours against the CSN
d = c[(c.imt == "PGA") & (c.poe == poe)].reset_index(drop=True)
x = np.arange(len(d))
fig, ax = plt.subplots(figsize=(13.33, 6.0))
ax.vlines(x, d.csn_g, d.proposed_g, color="#B8B8B8", lw=2, zorder=1)
ax.plot(x, d.csn_g, "s", ms=11, color="#555555", label="CSN, published", zorder=2)
ax.plot(x, d.proposed_g, "o", ms=12, color="#1F4E79", label="ours", zorder=3)
for i, r in d.iterrows():
    ax.text(i, 1.68 + 0.13 * (i % 2), f"{r.proposed_ratio:.1f}", ha="center", fontsize=17, color="#1F4E79")
ax.text(len(d) - 0.4, 1.97, "ratio ours / CSN", ha="right", fontsize=18, color="#6B6B6B")
ax.set_xticks(x, d.site, rotation=55, ha="right")
ax.set_ylabel("PGA 475 yr (g)")
ax.set_ylim(0, 2.1)
ax.set_yticks([0, 0.4, 0.8, 1.2, 1.6])
ax.set_xlim(-0.7, len(d) - 0.3)
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.5))
fig.savefig(OUT / "csn_sites.png", dpi=200)

plt.close(fig)

# paper A: shares by family, sites north to south, with a map
sh = pd.read_csv(H / "shares.csv")
sh = sh[(sh.gmm == "proposed") & (sh.imt == "PGA") & (sh.poe == poe)].reset_index(drop=True)
st = pd.read_csv(P9 / "runs/data/data-13/sites_cities.csv")[["name", "lon", "lat"]]
ex = pd.DataFrame([("Mejillones", -70.45, -23.10), ("Chañaral", -70.62, -26.35), ("Los Vilos", -71.51, -31.91),
                   ("Talca", -71.6554, -35.4264), ("Valdivia", -73.2459, -39.8142),
                   ("Huasco coast", -71.536415178, -28.881588208), ("Fray Jorge coast", -71.736415178, -30.631588208),
                   ("Fray Jorge 24 km E", -71.486415178, -30.631588208), ("Ovalle", -71.1997, -30.6015)],
                  columns=["name", "lon", "lat"])  # extra_sites of config/hazard.yaml
st = pd.concat([st, ex]).set_index("name")
e = [-76.5, -65.5, -56.2, -17.2]
n = len(sh)
fig = plt.figure(figsize=(9.0, 7.6))
m = fig.add_axes([0.0, 0.03, 0.17, 0.94])
b = fig.add_axes([0.46, 0.03, 0.42, 0.94])
m.imshow(crop(e), extent=e, zorder=0)
m.set_aspect(1 / np.cos(np.radians(36)))
m.set_xlim(e[0], e[1])
m.set_ylim(e[2], e[3])
boxed(m)
cols = {"interface": "#4682B4", "inslab": "#7F1D1D", "crustal": "#C9A40E"}
yy = np.arange(n)[::-1]
left = np.zeros(n)
for k in ["interface", "inslab", "crustal"]:
    b.barh(yy, sh[k], left=left, color=cols[k], height=0.72, label={"inslab": "in-slab"}.get(k, k))
    for i in range(n):
        if sh[k][i] >= 9:
            b.text(left[i] + sh[k][i] / 2, yy[i], f"{sh[k][i]:.0f}", ha="center", va="center", fontsize=16,
                   color="black" if k == "crustal" else "white")
    left += sh[k]
for i, r in sh.iterrows():
    b.text(101.5, yy[i], f"{r.all_g:.2f} g", va="center", fontsize=16, color="#555555")
b.set_yticks(yy, sh.site, fontsize=18)
b.set_xlim(0, 100)
b.set_ylim(-0.6, n - 0.4)
b.set_xticks([0, 50, 100])
b.tick_params(axis="y", length=0)
b.spines["left"].set_visible(False)
b.set_xlabel("share of the PGA 475-yr hazard (%)", fontsize=18)
b.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, fontsize=18, handlelength=1.0, columnspacing=1.0)
fig.canvas.draw()
xl = min(t.get_window_extent().x0 for t in b.get_yticklabels())
xlab = b.transData.inverted().transform((xl - 6, 0))[0]
for i, r in sh.iterrows():
    lo, la = st.loc[r.site, "lon"], st.loc[r.site, "lat"]
    m.plot(lo, la, "o", ms=5, mfc="black", mec="white", mew=0.6, zorder=3)
    cp = ConnectionPatch(xyA=(lo, la), coordsA=m.transData, xyB=(xlab, yy[i]), coordsB=b.transData,
                         color="#8A8A8A", lw=0.7, zorder=0)
    cp.set_in_layout(False)
    fig.add_artist(cp)
fig.savefig(OUT / "paperA_shares.png", dpi=200)
plt.close(fig)

# backup: in-slab total residuals by distance, the two selected models against Montalva et al. (2017)
G = P9 / "runs/gmm/gmm-08"
rec = pd.read_csv(G / "records.csv", usecols=["record_id", "mw", "rrup"])
r = pd.read_csv(G / "residuals_inslab.csv.gz")
r = r[(r.imt == "PGA") & r.gmm.isin(["P20_SA", "Z16", "M17"])].merge(rec, on="record_id")
r["b2"] = pd.cut(r.rrup, [30, 60, 100, 150, 200, 300])
M = {"P20_SA": ("Parker et al. 2020, selected", "#1F4E79", "o", "-"),
     "Z16": ("Zhao et al. 2016, selected", "#4682B4", "s", "-"),
     "M17": ("Montalva et al. 2017, not selected", "#B8860B", "D", "--")}
fig, ax = plt.subplots(1, 2, figsize=(13.33, 5.6), sharey=True)
for a, (ttl, sub) in zip(ax, [("All in-slab events", r), ("Mw ≥ 6 (32 events)", r[r.mw >= 6])]):
    for g_, (lab, c_, mk, ls) in M.items():
        ev = sub[sub.gmm == g_].groupby(["b2", "event_id"], observed=True).r.mean().reset_index()
        q = ev.groupby("b2", observed=True).r.agg(["mean", "std", "size"])
        x = np.array([iv.mid for iv in q.index])
        a.errorbar(x, q["mean"], yerr=1.645 * q["std"] / np.sqrt(q["size"]), color=c_, marker=mk, ls=ls, ms=9, lw=2,
                   label=lab)
    a.axhline(0, color="black", lw=0.8, zorder=0)
    a.set_title(ttl, loc="left", fontsize=22)
    a.set_xlabel("rupture distance (km)")
    a.set_xticks([50, 100, 150, 200, 250])
    a.margins(0.05)
ax[0].set_ylabel("total residual ln(obs / pred)")
fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=18,
           handlelength=1.6, columnspacing=1.2)
fig.tight_layout()
fig.savefig(OUT / "gm_inslab_montalva.png", dpi=200)
