"""Inputs of the interface figures, read from the IF run of config/fig.yaml only: the branch table (nrml/branches.json),
the incremental MFD of every source of every branch file (the NRML occurRates, one relation's file: the MFD is the
same in the three scaling-relation files), the run's tables, and the observed rates of the STATS run (fmd_counts.csv).
Colours: two blues, one for the full margin and one for the segments (Pablo, 30 Nov)."""
import json
import re

import numpy as np
import pandas as pd

from psha9.common import plots as P

IF, ST, DAT = P.run("interface"), P.run("stats"), P.run("data")
DM = 0.1
BLUE = {"margin": "#1f4e79", "seg": "#6fa8dc"}
GEO = "#e07b00"
UNITS = ["interface"] + [f"seg{i}" for i in range(7, 0, -1)]


def branches():
    return pd.DataFrame(json.loads((IF / "nrml" / "branches.json").read_text())["branches"])


def mfd(file):
    """{source name: (bin centres, annual rates)} of one branch file."""
    s = (IF / "nrml" / f"{file}_strasser.xml").read_text()
    out = {}
    for name, body in re.findall(r'<complexFaultSource id="[^"]*" name="([^"]*)".*?(<incrementalMFD.*?</incrementalMFD>)', s, re.S):
        m0, dm = (float(x) for x in re.search(r'minMag="([\d.]+)" binWidth="([\d.]+)"', body).groups())
        r = np.array(re.search(r"<occurRates>(.*?)</occurRates>", body, re.S).group(1).split(), float)
        out[name] = (np.round(m0 + dm * np.arange(r.size), 2), r)
    return out


def cum(c, n, edges):
    return np.array([n[c > e].sum() for e in edges])


def names():
    lim = sorted(json.loads((DAT / "interface_segment_limits.geojson").read_text())["features"], key=lambda x: x["properties"]["lat"])
    lim = [x["properties"]["lat"] for x in lim]
    n = {"interface": "Full margin", "antarctic": "Antarctic interface"}
    n.update({f"seg{i + 1}": f"{-a:g}–{-b:g}° S" for i, (a, b) in enumerate(zip(lim, lim[1:]))})
    return n


def observed(u):
    x = pd.read_csv(ST / "fmd_counts.csv")
    x = x[(x.catalogue == "full") & (x["shape"] == "taper") & (x.unit == u) & (x["count"] > 0)]
    return x.mw.to_numpy() - DM / 2, x.cum_rate.to_numpy()


def fit(u):
    f = pd.read_csv(ST / "fits.csv")
    return f[(f.unit == u) & (f["shape"] == "taper")].iloc[0]
