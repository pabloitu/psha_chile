"""How a depth with its error becomes class weights (the right panel of the 16 Nov deck figure fig_depth, topic 17 K):
an event at 47 ± 12 km over the Slab2 interface at 40 km, band half-width from the classes run of config/fig.yaml
(15 km in cat-47); the Gaussian is the event's depth and the weight of each class is the area of the curve inside its
depth range. Writes figures/out/catalog/depth_weight.png.
Run from psha_chile9 with PYTHONPATH=src."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from scipy.stats import norm

from psha9.common import plots as P
from psha9.common.plots.colors import CLASS_COLOR

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402

RUN = P.run("classes")
W = yaml.safe_load((RUN / "run.yaml").read_text())["settings"]["interface"]["w"]
TOP, Z0, SG = 40.0, 47.0, 12.0


def panel(a):
    """The Gaussian of one event's depth split into the class weights, on axes a."""
    z = np.linspace(0, 100, 400)
    pdf = norm.pdf(z, Z0, SG)
    reg = [(0, TOP - W, CLASS_COLOR["forearc"], "crustal"), (TOP - W, TOP + W, CLASS_COLOR["interface"], "interface"),
           (TOP + W, 100, CLASS_COLOR["intraslab_intermediate"], "in-slab")]
    for z1, z2, col, lab in reg:
        a.axhspan(z1, z2, color=col, alpha=0.10, lw=0)
        m = (z >= z1) & (z <= z2)
        a.fill_betweenx(z[m], 0, pdf[m], color=col, alpha=0.8, lw=0)
        wt = norm.cdf(z2, Z0, SG) - norm.cdf(z1, Z0, SG)
        a.text(0.060, (z1 + z2) / 2 + (-9 if lab == "interface" else 0), f"{lab}  {wt:.2f}", va="center", ha="right", color=col)
    a.plot(pdf, z, color="0.15", lw=1.4)
    a.axhline(TOP, color="0.15", lw=1.2, ls="--")
    a.text(0.060, TOP - 1.5, "slab interface", va="bottom", ha="right", color="0.15")
    # the event: reported depth with its error
    x0 = 0.040
    a.errorbar(x0, Z0, yerr=SG, fmt="o", color="0.1", mfc="white", mew=1.5, ms=9, elinewidth=1.5, capsize=5, zorder=5)
    a.text(x0, Z0 + SG + 4, f"event\n{Z0:.0f} ± {SG:.0f} km", ha="center", va="top", color="0.1")
    a.set_ylim(100, 0)
    a.set_xlim(0, 0.062)
    a.set_xticks([])
    a.set_ylabel("depth (km)")
    a.set_xlabel("probability of the event's depth")
    a.spines["bottom"].set_visible(False)


def main(size=12):
    style.apply(size)
    fig, a = plt.subplots(figsize=(5.2, 5.0))
    panel(a)
    return P.save(fig, "catalog", "depth_weight", pdf=False, slide=True)


if __name__ == "__main__":
    main()
    print(f"{RUN.name}: sketch event {Z0:g} ± {SG:g} km over a slab top at {TOP:g} km, band ± {W:g} km")
