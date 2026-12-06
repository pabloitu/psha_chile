"""Where the depth sigma of each event comes from, per depth source (topic 17 O: trials/depth_error/sigma_kind.py on
cat-11, redrawn on the classified catalogue of config/fig.yaml in the house style): reported by the source, the table of
D-CAT-14 where none is reported, the low-quality rule, literature (the overrides), and the events without a depth (or
with a depth assigned by the classification), for all events and for Mw >= 4.5."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

NAME = {"potin": "Potin et al.", "csn": "CSN web", "gccel": "GCCEL", "ehb1": "ISC-EHB L1", "ehb2": "ISC-EHB L2", "ehb3": "ISC-EHB L3",
        "isc": "ISC Bulletin", "comcat": "ComCat", "csn_isc": "CSN in ISC", "iscgem": "ISC-GEM", "cent_ehb": "Centennial (EHB)",
        "centennial": "Centennial", "gcmt": "GCMT hypocentre", "a6": "Literature (overrides)"}
KIND = {"reported": ("Reported by the source", P.SERIES[0]), "table": ("Table, no error reported", "#e0a030"),
        "low quality": ("Low-quality rule", "0.55"), "literature": ("Literature", "#7b4fa0"), "none": ("No depth or assigned", "0.15")}
c = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False, usecols=["mw", "depth_src", "depth_sigma_kind", "depth_kind"])
c["src"] = c.depth_src.map(NAME).fillna("No depth or assigned")
c["kind"] = np.where(c.depth_src.eq("a6"), "literature", np.where(c.depth_kind.isin(["unknown", "assigned"]) | c.depth_src.isna(), "none",
                                                                  c.depth_sigma_kind.fillna("none")))
P.apply()
fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.2), sharey=True, layout="constrained")
for a, (lab, k) in zip(ax, (("All events", np.ones(len(c), bool)), ("$M_\\mathrm{w}$ ≥ 4.5", (c.mw >= 4.45).to_numpy()))):
    P.darkgrid(a)
    t = c[k].groupby(["src", "kind"]).size().unstack(fill_value=0).reindex(columns=list(KIND), fill_value=0)
    order = [n for n in list(NAME.values()) + ["No depth or assigned"] if n in t.index]
    t = t.reindex(order[::-1]).fillna(0)
    left = np.zeros(len(t))
    for q, (nm, col) in KIND.items():
        a.barh(t.index, t[q], left=left, color=col, height=0.7, label=nm, zorder=3)
        left += t[q].to_numpy()
    for y, (n, r) in enumerate(zip(left, t.reported)):
        a.text(n + left.max() * 0.02, y, f"{int(n):,}" + (f"  ({100 * r / n:.0f} % reported)" if n and r else ""), va="center", fontsize=5.2, zorder=4)
    a.set_xlim(0, left.max() * 1.5)
    a.set_xlabel(f"Events, {lab.lower() if lab.startswith('All') else lab}")
    a.tick_params(length=0, labelsize=6)
    print(lab, t.sum().to_dict())
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=5, fontsize=6, frameon=False)
P.save(fig, "catalog", "depth_sigma_kinds")
