"""The classified catalogue cat-17 as the CAT check figures read it, and their drawing functions writing to
figures/out/catalog (psha9 catalog/class_figs.py)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import pandas as pd

from psha9.catalog import class_figs as CF
from psha9.common import plots as P

CF.save = lambda fig, f: P.save(fig, "catalog", Path(f).stem)
RUN = P.run("classes")


def catalog():
    c = pd.read_csv(RUN / "catalog.csv", low_memory=False).merge(pd.read_csv(RUN / "class_geometry.csv"), on="event_id")
    c["nonquake"] = c.nonquake.fillna("")
    for k in ("sub_interface", "sub_inslab", "sub_crustal"):
        c[k] = c[k].fillna("")
    return c
