# Tornado of the set-C axes for six cities, three per figure (bars.csv), and the per-city largest GMM / catalog rows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import BARS, CITY, FAM, PAL, ROOT, save

PAL.apply(9)
d = pd.read_csv(BARS)
c = d[d["set"].eq("C")].copy()
order = c.groupby("paper")["range"].max().sort_values(ascending=False).index.tolist()
CAT = ["(a, b): 5th / 95th percentile", "fit floor -0.2 / +0.2", "fit floors -0.2 / +0.2", "completeness -0.1 / +0.1", "geometry: segmented",
       "segment Mmax +0.2 (segmented)", "segment Mmax from the area (segmented)", "Mmax pad 0 / 0.4", "separate b per class",
       "intra-arc fit floor 5.0", "backarc b borrowed", "Patagonia b own", "background Mmax 7.5", "MFD: truncated",
       "corner 9.1 / 10.1 (Bird & Kagan interval)"]
LABEL = {"Interface segmentation": "interface segmentation", "Recurrence parameters (a, b)": "interface (a, b) 5th / 95th",
         "Coupling coefficient": "coupling 0.7 / 0.9", "Geodetic rate": "geodetic rate", "Interface Mmax": "segment Mmax +0.2",
         "In-slab Mmax": "intraslab Mmax pad", "GMM, in-slab": "GMM, intraslab", "GMM, interface": "GMM, interface", "GMM, crust": "GMM, crustal",
         "Crustal faults removed": "faults removed", "Fault Mmax": "fault Mmax", "Fault seismogenic depth": "fault depth 10 / 30 km",
         "Fault MFD shape": "fault MFD shape", "Fault aseismic coefficient": "fault aseismic 0.6 / 1.0"}

rows = []
for s in sorted(set(d["site"])):
    t = d[d["site"].eq(s)]
    g = t[t["axis"].str.startswith("GMM")].sort_values("amax").iloc[-1]
    k = t[t["axis"].isin(CAT)].sort_values("amax").iloc[-1]
    rows.append({"site": s, "ref_g": g["iml_ref"], "gmm_axis": f"{FAM[g['family']]} GMM", "gmm_lo": g["lo"], "gmm_hi": g["hi"],
                 "cat_axis": f"{FAM[k['family']]}: {k['axis']}", "cat_lo": k["lo"], "cat_hi": k["hi"]})
pd.DataFrame(rows).round(1).to_csv(ROOT / "presentations" / "261104_catalog_review" / "figs" / "tornado_rows.csv", index=False)
print(pd.DataFrame(rows).round(1).to_string())


def panel(a, site, ylab):
    t = c[c["site"].eq(site)].set_index("paper").reindex(order)
    y = np.arange(len(order))[::-1]
    for yi, (p, r) in zip(y, t.iterrows()):
        a.barh(yi, r["hi"] - r["lo"], left=r["lo"], color=PAL.FAMILY[FAM[r["family"]]], height=0.62)
    a.axvline(0, color="0.3", lw=0.8)
    a.axvspan(-5, 5, color="0.9", zorder=0)
    a.set_yticks(y, [LABEL.get(p, p) for p in order])
    a.tick_params(labelleft=ylab)
    a.set(xlim=(-32, 32))
    a.set_title(f"{CITY[site]}: {t['iml_ref'].iloc[0]:.2f} g", fontsize=9)
    a.set_xticks([-30, -15, 0, 15, 30])
    a.tick_params(axis="y", length=0)


for i, cs in enumerate((["iquique", "copiapo", "santiago_centro"], ["la_serena", "concepcion", "puerto_montt"]), 1):
    fig, ax = plt.subplots(1, 3, figsize=(6.3, 2.9), sharey=True, gridspec_kw={"wspace": 0.08})
    for a, s in zip(ax, cs):
        panel(a, s, a is ax[0])
    fig.supxlabel("change of PGA 475 yr against the reference [%]", y=-0.04, fontsize=9)
    for k, lab in (("interface", "interface"), ("in-slab", "intraslab"), ("crustal", "crustal")):
        ax[2].barh([], [], color=PAL.FAMILY[k], label=lab)
    ax[2].legend(loc="lower right", fontsize=7, handlelength=1)
    save(fig, f"tornado_cities_{i}.png")
