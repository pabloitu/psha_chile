"""Trial, not used (CAT_04): the catalogue cat-06 on the geometry data-08, classified with the settings compared."""
import json
import time

import numpy as np
import pandas as pd

from psha9.catalog import classify as C
from psha9.catalog.match import ROOT

C.S["data"] = "runs/data/data-08"
OUT = ROOT / "trials/calibration"
SET = {"w10": dict(w=10.0, fade=0.0), "w12.5": dict(w=12.5, fade=0.0), "w15": dict(w=15.0, fade=0.0),
       "w10 fade": dict(w=10.0, fade=5.0), "w12.5 fade": dict(w=12.5, fade=5.0), "w15 fade": dict(w=15.0, fade=5.0),
       "w15 near2": dict(w=15.0, fade=0.0, near=2.0), "w15 near2 diff0": dict(w=15.0, fade=0.0, near=2.0, diff=[-20.0, 0.0]),
       "w15 near2 sharp": dict(w=15.0, fade=0.0, near=2.0, diff=[-0.01, 0.01])}
REF = "w15"
BEST = ["gccel", "ehb1"]


def load():
    t = time.time()
    src = ROOT / C.S["catalog"]
    c = pd.read_csv(src / "catalog.csv", low_memory=False)
    g = C.geometry(c, C.rejected(src, c.event_id[~C.has_depth(c)]))
    print(f"geometry {time.time() - t:.0f} s")
    return c, g


def limits():
    f = json.loads((ROOT / C.S["data"] / "interface_segment_limits.geojson").read_text())["features"]
    return sorted(q["properties"]["lat"] for q in f)


def blocks(lat, lim):
    """Index of the interface segment (south to north) of each latitude, -1 outside."""
    i = np.digitize(lat, lim) - 1
    return np.where((i >= 0) & (i < len(lim) - 1), i, -1)


def scores(p, y):
    q = np.clip(p, 0.01, 0.99)
    return {"brier": np.mean((p - y) ** 2), "log": -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)), "sum_ratio": p.sum() / max(y.sum(), 1)}
