"""Trial, not used: where the depth sigma of each event comes from in a catalogue run (reported by the depth source,
the table of D-CAT-14 where none is reported, low-quality rule), per depth source, plus the events without a depth.
All events and Mw >= 4.5. Usage: sigma_kind.py <run id> (default cat-09)."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
run = sys.argv[1] if len(sys.argv) > 1 else "cat-09"
c = pd.read_csv(ROOT / f"runs/catalog/{run}/catalog.csv", low_memory=False)
NAME = {"potin": "Potin", "csn": "CSN web", "gccel": "GCCEL", "ehb1": "ISC-EHB L1", "ehb2": "ISC-EHB L2", "ehb3": "ISC-EHB L3",
        "isc": "ISC Bulletin origin", "comcat": "ComCat", "csn_isc": "CSN in ISC", "iscgem": "ISC-GEM", "cent_ehb": "Centennial (EHB)",
        "centennial": "Centennial", "gcmt": "GCMT hypocentre", "a6": "Literature (overrides)"}
KIND = {"reported": ("Reported by the source", "#2a78b5"), "table": ("Table (no error reported)", "#e0a030"),
        "low quality": ("Low-quality rule", "#8a8a8a"), "literature": ("Literature", "#7b4fa0"), "none": ("No depth", "#1e1e1e")}
plt.rcParams.update({"font.family": "Ubuntu", "font.size": 7, "axes.facecolor": "#eaeaf2", "axes.edgecolor": "none",
                     "axes.grid": True, "grid.color": "white", "axes.axisbelow": True})
c["src"] = c.depth_src.map(NAME).fillna("No depth")
c["kind"] = np.where(c.depth_src.eq("a6"), "literature", np.where(c.depth.isna(), "none", c.depth_sigma_kind.fillna("none")))
rows = []
fig, ax = plt.subplots(1, 2, figsize=(17.5 / 2.54, 9 / 2.54), sharey=True)
for a, (lab, k) in zip(ax, (("All events", c.mw.notna() | True), ("Mw ≥ 4.5", c.mw >= 4.45))):
    t = c[k].groupby(["src", "kind"]).size().unstack(fill_value=0).reindex(columns=list(KIND), fill_value=0)
    order = [n for n in list(NAME.values()) + ["No depth"] if n in t.index]
    t = t.reindex(order[::-1]).fillna(0)
    left = np.zeros(len(t))
    for q, (nm, col) in KIND.items():
        a.barh(t.index, t[q], left=left, color=col, height=0.7, label=nm)
        left += t[q].to_numpy()
    for y, (n, r) in enumerate(zip(left, t.reported)):
        a.text(n * 1.02, y, f"{int(n)}" + (f"  ({100 * r / n:.0f} % reported)" if n and r else ""), va="center", fontsize=5.5)
    a.set_xlim(0, left.max() * 1.45)
    a.set_xlabel(f"Events ({lab})")
    a.tick_params(length=0)
    rows.append(t.assign(set=lab))
ax[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.13), ncol=5, frameon=False, fontsize=6.5)
fig.subplots_adjust(left=0.17, right=0.98, top=0.98, bottom=0.2, wspace=0.08)
out = H / f"sigma_kind_{run}"
fig.savefig(out.with_suffix(".png"), dpi=300)
pd.concat(rows).to_csv(out.with_suffix(".csv"))
print(pd.concat(rows).to_string())
