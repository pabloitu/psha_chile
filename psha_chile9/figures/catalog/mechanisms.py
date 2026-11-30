"""Focal mechanisms of the final catalogue in three panels (UTM 19 S, one map scale), the compressional quadrants in
the class colour: crustal events from Mw 5, the others from Mw 6, every named event with a mechanism. Mechanisms are
the catalogue's (GCMT, ComCat from 1976; before, the literature mechanisms listed by ISC-GEM). Named events without a
mechanism (named_events.csv) as circles of the same size rule, labels for those marked label = 1; the other events of
Mw >= 4.5 as dots behind. Ported from psha_chile8 catalog/fig_mechanisms.py; as there, in-slab is one class and the
crustal sub-classes carry no prefix (the kept version 3 C, redrawn on the final catalogue on the colour basemap with the
trench)."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
from matplotlib.patches import Circle

from psha9.common import plots as P
from psha9.common.plots import maps as M

MMIN = {"crustal": 5.0, "other": 6.0}
# diameter (km) at Mw 5, growing by sqrt(GROW) per magnitude unit (gentler than the point maps, so the great events
# do not cover their neighbours)
D5, GROW = 12.0, 2.5
FM_ALPHA, CIRCLE_ALPHA = 0.55, 0.45
# crustal events outside the crustal area: drawn as backarc east of OUT_LON, else forearc
OUT_LON = -70.0
FAM = {"interface": "w_interface", "inslab": "w_inslab", "crustal": "w_crustal", "outer_rise": "w_outer_rise"}
ORDER = ["interface", "inslab", "forearc", "arc", "backarc", "patagonia", "outer_rise"]
NAME = {"interface": "Interface", "inslab": "In-slab", "forearc": "Forearc", "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia",
        "outer_rise": "Outer rise"}
COLOR = {k: P.CLASS_COLOR[k] for k in ORDER if k != "inslab"} | {"inslab": P.FAMILY_COLOR["in-slab"]}
CRUSTAL = ("forearc", "arc", "backarc", "patagonia")
LEFT = ("interface", "outer_rise")
# labels next to their event (offshore events to the west, onshore to the east), PAD_PT from its edge, at least GAP_PT
# apart vertically; dx, dy of named_events.csv shift one label (km), label_lon, label_lat place it
GAP_PT, PAD_PT = 6.0, 6.0
LABEL = dict(fontsize=4.8, color="0.1", zorder=7)
LEG_AT = (0.97, 0.60)


def diam(m):
    return D5 * 1e3 * np.sqrt(GROW) ** (m - 5.0)


P.apply()
c = P.events()
f = np.array(list(FAM))[c[list(FAM.values())].to_numpy().argmax(axis=1)]
cr = c.sub_crustal.where(c.sub_crustal.notna() & (c.sub_crustal != "outside"), np.where(c.lon > OUT_LON, "backarc", "forearc"))
c["lab"] = np.select([f == "interface", f == "inslab", f == "crustal"], ["interface", "inslab", cr], "outer_rise")
nm = pd.read_csv(P.ROOT / "data/raw/catalog/manual/named_events.csv", dtype={"dx": float, "dy": float, "label_lon": float, "label_lat": float})
c = c.join(nm.set_index("event_id"), on="event_id")
m0 = np.where(f == "crustal", MMIN["crustal"], MMIN["other"])
fm = c[c.strike1.notna() & ((c.mw >= m0 - 0.05) | c.name.notna())]
ci = c[c.name.notna() & c.strike1.isna()]
big = pd.concat([fm.assign(kind="fm"), ci.assign(kind="circle")]).sort_values("mw", ascending=False)
big["px"], big["py"] = M.UTM.transform_points(M.PC, big.lon.to_numpy(), big.lat.to_numpy())[:, :2].T
bg = c[~c.event_id.isin(big.event_id)]

fig, axs, PB, s = M.utm_frame()
for i, ax in enumerate(axs):
    ax.scatter(bg.lon, bg.lat, s=M.size(bg.mw) * 0.35, c=bg.lab.map(COLOR), alpha=0.35, edgecolors="none", transform=M.PC,
               zorder=3, rasterized=True)
    b = big[big.py.between(PB[i][2] - 2e5, PB[i][3] + 2e5)]
    for r in b.itertuples():
        d, col = diam(r.mw), COLOR[r.lab]
        if r.kind == "fm":
            M.beach(ax, r.px, r.py, d, (r.strike1, r.dip1, r.rake1), col, alpha=FM_ALPHA, z=4.5 if r.lab in CRUSTAL else 4.0)
        else:
            ax.add_patch(Circle((r.px, r.py), d / 2, facecolor=col, edgecolor="0.15", linewidth=0.4, alpha=CIRCLE_ALPHA,
                                zorder=4.4 if r.lab in CRUSTAL else 3.5))
    t = b[(b.label == 1) & b.py.between(PB[i][2], PB[i][3])].copy()
    t["x"], t["y"] = t.px, t.py
    x0, x1, y0, y1 = PB[i]
    pt = 1 / (s * 72)
    t["side"] = np.where(t.offshore.astype(bool) | t.lab.isin(LEFT), "left", "right")
    wd = (t.name.str.len() + 5) * 0.52 * LABEL["fontsize"] * pt + t.mw.map(diam) / 2 + PAD_PT * pt
    t.loc[(t.side == "right") & (t.x + wd > x1), "side"] = "left"
    t.loc[(t.side == "left") & (t.x - wd < x0), "side"] = "right"
    for side, u in t.groupby("side"):
        u = u.sort_values("y", ascending=False)
        sg = -1 if side == "left" else 1
        ty = np.minimum(u.y.to_numpy() + np.nan_to_num(u.dy.to_numpy()) * 1e3, y1 - GAP_PT * pt)
        for j in range(1, len(ty)):
            ty[j] = min(ty[j], ty[j - 1] - GAP_PT * pt)
        lo = y0 + 2.5 * GAP_PT * pt
        for j in range(len(ty) - 1, -1, -1):
            ty[j] = max(ty[j], lo)
            lo = ty[j] + GAP_PT * pt
        for r, yy in zip(u.itertuples(), ty):
            txt = f"{r.name}, {r.mw:.1f}"
            rad = diam(r.mw) / 2
            tx = r.x + sg * (rad + PAD_PT * pt)
            ha = "right" if side == "left" else "left"
            if np.isfinite(r.label_lon):
                tx, yy = M.UTM.transform_point(r.label_lon, r.label_lat, M.PC)
                ha = "right" if tx < r.x else "left"
            w_ = (len(txt) * 0.52 * LABEL["fontsize"] + 3) * pt
            if ha == "left" and tx + w_ > x1:
                ha = "right"
            elif ha == "right" and tx - w_ < x0:
                ha = "left"
            far = np.hypot(tx - r.x, yy - r.y) - rad > 1.5 * PAD_PT * pt
            arrow = dict(arrowstyle="-", color="0.3", lw=0.3, shrinkA=1.0, shrinkB=rad / pt) if far else None
            a = ax.annotate(txt, xy=(r.x, r.y), xytext=(tx, yy), textcoords="data", ha=ha, va="center", annotation_clip=False,
                            arrowprops=arrow, **LABEL)
            a.set_in_layout(False)
n = big.lab.value_counts()
keys = [k for k in ORDER if n.get(k, 0)]
hc = M.color_handles([COLOR[k] for k in keys], [NAME[k] for k in keys], ms=4)
axs[2].legend(handles=hc, loc="upper right", bbox_to_anchor=LEG_AT, fontsize=5.5, frameon=False, labelspacing=0.4, handletextpad=0.3)
P.save(fig, "catalog", "mechanisms")
print("beach balls", len(fm), f"(ISC-GEM literature {int((fm.mech_src == 'ISC-GEM literature').sum())})", "| circles", len(ci),
      "| labels", int((big.label == 1).sum()))
