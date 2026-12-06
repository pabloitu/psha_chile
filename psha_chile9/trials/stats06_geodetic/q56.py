"""Trial, not used (Q-56): the geodetic constructions on the nearest-neighbour declustered fit against the full fit,
tapered, pad 0.2, edge-50 surface areas, the cluster bootstrap. Writes q56.csv next to this script."""
from pathlib import Path

import pandas as pd

from psha9.stats import geodetic as Q

Q.setup(Q.ROOT / "runs" / "stats" / Q.X["base"])
A = Q.area(Q.ROOT / "runs" / "data" / "data-08")[0]
x = []
for c in ("full", "nn"):
    fx = Q.fit_all((c, Q.F["pad"], "taper", Q.F["nboot"], False))[1]
    ev = Q.fit_all((c, Q.F["pad"], "taper", Q.F["nboot"], True))[1]
    x.append(Q.geodetic(fx, ev, A, c, bottoms=[Q.X["bottom"]])[0])
x = pd.concat(x, ignore_index=True)
x.round(6).to_csv(Path(__file__).with_name("q56.csv"), index=False)
pd.set_option("display.width", 250)
print(x[(x.chi.isna()) | (x.chi == 0.8)][["catalogue", "unit", "construction", "b", "rate_mlo", "corner", "N5", "N6", "N7", "N8", "T9", "LR", "p_cluster"]].round(4).to_string(index=False))
