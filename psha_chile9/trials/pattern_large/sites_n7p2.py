"""Trial, not used (IS_05): in-slab rates at the five sites of proposed.py, kernel n 7, power 2.0, floor 2.5 km against
the present n 3, power 1.5, floor 5 km (maps_n7p2.csv: each class pattern x its fitted rate). Per site: the rate in
the cell under the site per 1000 km2 and the rate within 50 km, Mw >= 5 and Mw >= 6.5 (each class scaled by its own
fitted N(>= 6.5) / N(>= 5)), shallow and intermediate apart.

Writes sites_n7p2.csv. Usage: python trials/pattern_large/sites_n7p2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
SITES = {"Fray Jorge coast": (-71.736415178, -30.631588208), "Huasco coast": (-71.536415178, -28.881588208),
         "Mejillones": (-70.45, -23.10), "Valparaíso": (-71.6127, -33.0472), "Calama": (-68.9333, -22.4667)}
R = C.runs()
F = {s: C.fit(R, c) for s, c in (("sh", SH), ("im", IM))}
f65 = {s: float(G.n_ge(f, 6.5) / f["rate"]) for s, f in F.items()}
m = pd.read_csv(H / "maps_n7p2.csv")
area = (111.195 * 0.1) ** 2 * np.cos(np.radians(m.lat))

rows = []
for site, (lo, la) in SITES.items():
    j = S.cell_of([lo], [la], m.lon.to_numpy(), m.lat.to_numpy())[0]
    r50 = S.hav(lo, la, m.lon.to_numpy(), m.lat.to_numpy()) <= 50
    row = dict(site=site, slab_top_km=m.top[j])
    for r in ("present", "new"):
        for s in ("sh", "im"):
            row[f"{r}_{s}_cell_1000km2"] = m[f"{r}_{s}"][j] / area[j] * 1e3
            row[f"{r}_{s}_50km"] = m[f"{r}_{s}"][r50].sum()
        row[f"{r}_cell_1000km2"] = row[f"{r}_sh_cell_1000km2"] + row[f"{r}_im_cell_1000km2"]
        row[f"{r}_50km"] = row[f"{r}_sh_50km"] + row[f"{r}_im_50km"]
        row[f"{r}_50km_m65"] = sum(row[f"{r}_{s}_50km"] * f65[s] for s in ("sh", "im"))
    row["ratio_cell"] = row["new_cell_1000km2"] / row["present_cell_1000km2"]
    row["ratio_50km"] = row["new_50km"] / row["present_50km"]
    rows.append(row)
T = pd.DataFrame(rows)
T.to_csv(H / "sites_n7p2.csv", index=False, float_format="%.5g")
pd.set_option("display.width", 250)
print(f"N(>= 6.5) / N(>= 5): shallow {f65['sh']:.4f}, intermediate {f65['im']:.4f}")
print(T[["site", "slab_top_km", "present_cell_1000km2", "new_cell_1000km2", "ratio_cell", "present_50km", "new_50km",
         "ratio_50km", "present_sh_50km", "new_sh_50km", "present_50km_m65", "new_50km_m65"]].round(4).to_string(index=False))
