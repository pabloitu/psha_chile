"""Abe's mB of the Centennial catalogue against the reference Mw of the same events (cat-15 `abe_pairs.csv`): events
deeper than 60 km take Mw = mB - 0.08 (D-CAT-15, σ 0.3); shallower ones are not converted from mB."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from psha9.common import plots as P

P.apply()
r = P.run("build")
p = pd.read_csv(r / "abe_pairs.csv")
off = yaml.safe_load((r / "run.yaml").read_text())["abe_offset"]["offset"]
deep = p.z > 60
fig, ax = plt.subplots(figsize=(3.0, 2.8), layout="constrained")
v = np.array([6.0, 8.6])
ax.plot(v, v, color="0.45", lw=0.5, ls=":")
ax.plot(v, v + off, color=P.FAMILY["in-slab"], lw=1.0, label=f"Mw = mB − {abs(off):.2f}, deeper than 60 km")
ax.fill_between(v, v + off - 0.3, v + off + 0.3, color=P.FAMILY["in-slab"], alpha=0.12, lw=0, label="± 0.3")
ax.scatter(p.x[deep], p.y[deep], s=12, color=P.FAMILY["in-slab"], ec="white", lw=0.3, zorder=3, label=f"deeper than 60 km ({deep.sum()})")
ax.scatter(p.x[~deep], p.y[~deep], s=12, color="0.55", ec="white", lw=0.3, zorder=3, label=f"60 km or shallower ({(~deep).sum()})")
ax.set(xlim=v, ylim=v, xlabel="Abe mB (Centennial)", ylabel="reference Mw of the same event")
ax.legend(fontsize=5.5, loc="upper left")
P.darkgrid(ax, minor=False)
P.save(fig, "catalog", "abe_pairs")
