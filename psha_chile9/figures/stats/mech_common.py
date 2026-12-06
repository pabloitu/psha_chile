"""The events of the X5 mechanism analyses (psha_chile8 explore/X5, x5_models.subset) on the classified catalogue of
config/fig.yaml: Mw >= 4.5 in the box, measured depth, not outer rise or Scotia by position, not Antarctic interface,
slab top not deeper than the interface band's limit (config/catalog.yaml), with a mechanism and its misfit m."""
import pandas as pd
import yaml

from psha9.common import plots as P

TOP = yaml.safe_load((P.ROOT / "config" / "catalog.yaml").read_text())["classify"]["interface"]["top"]


def events():
    d = P.run("classes")
    c = pd.read_csv(d / "catalog.csv", low_memory=False)
    g = pd.read_csv(d / "class_geometry.csv")
    c = c.merge(g[["event_id", "sea", "an", "sstr"]], on="event_id")
    k = (c.mw >= 4.45) & c.in_box & c.d.notna() & ~c.sea.astype(bool) & ~c.an.astype(bool) & (c.top <= TOP) & c.mech_m.notna()
    return c[k].reset_index(drop=True)
