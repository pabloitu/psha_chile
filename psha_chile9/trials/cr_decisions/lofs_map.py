# The database-A traces of the arc south of 36° S by their role in the model (cr-09): LOFS main, LOFS secondary,
# the "Liquiñe–Ofqui Transverse" system, other arc traces inside the LOFS region, other classes. Trial, not used.
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, faults as F, multifault as MF

OUT = Path(__file__).parent
f = F.read("A")
s = F.sources(f)
reg = C.region_of(s.cls.to_numpy(object), s.lon.to_numpy(), s.lat.to_numpy())
sysn = f.set_index("fid").system
main = {q.fid: q.sr >= MF.SY["lofs"]["main_sr"] for q in f.itertuples()}
kind = []
for q in s.itertuples():
    sy = sysn.get(q.fid, None)
    if sy == "Liquiñe–Ofqui":
        kind.append("LOFS main (3.0 mm/yr)" if main[q.fid] else "LOFS secondary (0.5 mm/yr)")
    elif sy == "Liquiñe–Ofqui Transverse":
        kind.append("system 'Liquiñe–Ofqui Transverse' (0.5)")
    elif q.cls == "arc" and reg[s.index.get_loc(q.Index)] == "lofs":
        kind.append("other arc traces in the LOFS region (0.5)")
    else:
        kind.append("other classes / arc north of 38° S")
s["kind"] = kind
col = {"LOFS main (3.0 mm/yr)": "tab:red", "LOFS secondary (0.5 mm/yr)": "tab:orange", "system 'Liquiñe–Ofqui Transverse' (0.5)": "tab:blue",
       "other arc traces in the LOFS region (0.5)": "tab:green", "other classes / arc north of 38° S": "0.6"}
fig, ax = plt.subplots(figsize=(7.5, 13), layout="constrained")
try:
    import geopandas as gpd
    land = gpd.read_file(C.ROOT / C.RG["land"]).cx[-76:-70, -48:-36]
    land.plot(ax=ax, color="0.92", edgecolor="0.75", lw=0.4, zorder=0)
except Exception as e:
    print("no land:", e)
for k, c in col.items():
    x = s[s.kind == k]
    for t in x.trace:
        t = np.asarray(t)
        ax.plot(t[:, 0], t[:, 1], color=c, lw=2.2 if "main" in k else 1.5, zorder=3 if "main" in k else 2)
    ax.plot([], [], color=c, lw=2, label=f"{k}: {len(x)} traces, {x.L.sum():.0f} km")
for q in s[s.kind.str.startswith("system 'Liq")].itertuples():
    ax.annotate(q.fid, (q.lon, q.lat), fontsize=6.5, color="tab:blue", xytext=(3, 2), textcoords="offset points")
ax.axhline(C.RG["lofs_lat"], color="k", ls=":", lw=1)
ax.text(-75.9, C.RG["lofs_lat"] + 0.05, f"{C.RG['lofs_lat']}° S: arc north / LOFS region", fontsize=8)
ax.set_xlim(-76, -70); ax.set_ylim(-47.5, -36.5); ax.set_aspect(1 / np.cos(np.radians(42)))
ax.legend(fontsize=8, loc="lower left")
ax.set_title("Database A traces south of 36.5° S by their role in cr-09", fontsize=10)
fig.savefig(OUT / "lofs_map.png", dpi=150)
print(s.kind.value_counts().to_string())
