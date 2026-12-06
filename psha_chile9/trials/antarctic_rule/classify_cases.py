"""CAT_08 trial (not used): cat-22 classified with the switch off (must equal cat-23) or, with
PSHA9_CATALOG_ALT=catalog_antarctic.yaml, on the Antarctic plane for the three northern starts.

Usage: python trials/antarctic_rule/classify_cases.py off|on
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.catalog import classify as C

D = Path(__file__).parent
CASES = {"a4555": -45.55, "b4620": -46.2, "c4700": -47.0}
src = C.ROOT / C.S["catalog"]
c = pd.read_csv(src / "catalog.csv", low_memory=False)
rej = C.rejected(src, c.event_id[~C.has_depth(c)])
keep = ["event_id", "top", "dip", "sstr", "az", "d", "zone", "south", "sea", "an", "d_an", "em", "reverse", "known", "z", "sig"]

if sys.argv[1] == "off":
    assert C.SI["antarctic"].get("plane") is None
    g, o, tab = C.run(c, rej)
    ref = pd.read_csv(C.ROOT / "runs/catalog/cat-23/classes.csv", low_memory=False)
    o[C.FIELDS].to_csv(D / "classes_off.csv", index=False)
    o = pd.read_csv(D / "classes_off.csv", low_memory=False)
    pd.testing.assert_frame_equal(o, ref[C.FIELDS], check_exact=True)
    print("switch off: cat-23 classes reproduced exactly,", len(o), "events")
    g[keep].to_csv(D / "geometry_off.csv", index=False)
else:
    for k, lat in CASES.items():
        C.SI["antarctic"]["plane"]["lat_north"] = lat
        g, o, tab = C.run(c, rej)
        assert np.allclose(o[C.COLS].sum(axis=1), 1, atol=2e-4) and (o.rule != "").all()
        o[C.FIELDS].to_csv(D / f"classes_{k}.csv", index=False)
        g[keep].to_csv(D / f"geometry_{k}.csv", index=False)
        tab.round(4).to_csv(D / f"class_shares_{k}.csv", index=False)
        print(k, lat, "done")
