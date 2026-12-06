"""MASCSN26 fault sources: the slip rate restored from their FaultQuake moment budget per fault system, against the
range of Table 17 of the MASCSN report (block C item 6, 54 M; analysis only, database B is restricted). The 26 sources
outside the Table 17 systems are grouped by place and strike (strike from the trace ends): the NW-striking faults
south of 37° S next to the Transversales Noroeste, the Santa María faults, the faults east of the Liquiñe–Ofqui at
46–47.5° S, the Salar de Atacama, and three others. Reads the psha_chile8 restored table (read only) and the database B
traces."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

T8 = P.ROOT.parent / "psha_chile8" / "model" / "faults" / "tables"
d = pd.read_csv(T8 / "mascsn_restored_2026-11-15.csv")
t17 = pd.read_csv(T8 / "mascsn_systems_2026-11-15.csv").set_index("t17")
g = gpd.read_file(P.ROOT / "data" / "restricted" / "faults" / "faults_B_2026-11-22.gpkg", layer="faults").set_index("mascsn_id")


def strike(i):
    c = np.asarray(g.loc[float(i)].geometry.coords)
    return np.degrees(np.arctan2((c[-1, 0] - c[0, 0]) * np.cos(np.radians(c[:, 1].mean())), c[-1, 1] - c[0, 1])) % 180


def group(r):
    if isinstance(r.t17, str):
        return r.t17
    n = str(r["name"])
    if n.startswith("Santa Maria"):
        return "SMA"
    if r.lat_mid < -45.5:
        return "AYS"
    if "Salar" in n or "Peine" in n:
        return "SAT"
    if r.lat_mid < -37.5 and 95 <= strike(r.id) <= 165:
        return "NW"
    return "OTH"


d["grp"] = [group(r) for _, r in d.iterrows()]
G = [("SFA", "Atacama"), ("TEW", "Transversales\nEste–Oeste"), ("SFR", "San Ramón"), ("FTA", "Transversales\nNoroeste"),
     ("NW", "NW faults\n37–41° S"), ("SMA", "Santa María"), ("SFLO", "Liquiñe–\nOfqui"), ("AYS", "East of the\nLOFS, 46–48° S"),
     ("SFM", "Magallanes"), ("SAT", "Salar de\nAtacama"), ("OTH", "Others")]
P.apply()
fig, ax = plt.subplots(figsize=(6.9, 3.0), layout="constrained")
rng = np.random.default_rng(1)
for i, (k, lab) in enumerate(G):
    v = d[d.grp == k]
    if k in t17.index and pd.notna(t17.loc[k, "t17_lo"]):
        ax.fill_between([i - 0.38, i + 0.38], t17.loc[k, "t17_lo"] * 0.95, t17.loc[k, "t17_hi"] * 1.05, color="0.55", alpha=0.45, lw=0, zorder=2)
    inn = k in t17.index
    ax.scatter(i + rng.uniform(-0.28, 0.28, len(v)), v.slip, s=6 + 0.12 * v.L, c=P.SERIES[0] if inn else "white",
               ec=P.SERIES[0], lw=0.6, zorder=4, alpha=0.9)
    ax.text(i, 0.0062, f"{len(v)}", ha="center", fontsize=6, color="0.35")
P.darkgrid(ax)
ax.set_yscale("log")
ax.set_ylim(0.005, 30)
ax.set_xlim(-0.6, len(G) - 0.4)
ax.set_xticks(range(len(G)), [lab for _, lab in G], fontsize=6)
ax.set_ylabel("Restored slip rate (mm/yr)")
ax.axvline(len([k for k, _ in G if k in t17.index]) - 0.5, color="w", lw=0)
h = [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.45, lw=0), plt.Line2D([], [], ls="", marker="o", ms=4, color=P.SERIES[0], mec=P.SERIES[0]),
     plt.Line2D([], [], ls="", marker="o", ms=4, mfc="white", mec=P.SERIES[0])]
fig.legend(h, ["Table 17 range", "Source in a Table 17 system", "Source outside Table 17"], loc="outside lower center", ncol=3, fontsize=6.5, frameon=False)
print(P.save(fig, "crustal", "mascsn_slip"))
print(d[d.t17.isna()].groupby("grp")["name"].apply(lambda x: sorted(set(map(str, x)))).to_string())
