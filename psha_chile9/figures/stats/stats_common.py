"""Inputs of the STATS figures, read from the frozen runs (stats-06, stats-09) only: the units of the fits, the fits,
the completeness steps and series. The drawing functions of psha9.stats write to figures/out/stats here."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import pandas as pd
import yaml

from psha9.common import plots as P
from psha9.stats import figs as FG
from psha9.stats import planes_figs as PF
from psha9.stats import run as R


def save(fig, f):
    P.save(fig, "stats", Path(f).stem)


FG.save = PF.save = save
OUT = Path(".")
ST, GD, DAT = P.run("stats"), P.run("geodetic"), P.run("data")


def units():
    """Units of the fits with the b rule as the run applied it (fits.csv, b_rule)."""
    U = R.units(R.geometry(DAT)[0])
    x = fits()
    for u, r in x[x["shape"] == "taper"].set_index("unit").iterrows():
        if u in U and r.b_rule == "own":
            U[u].pop("b_from", None)
    return U


def fits():
    return pd.read_csv(ST / "fits.csv")


def steps():
    t = pd.read_csv(ST / "completeness_steps.csv")
    return {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in t.groupby("series")}


def end():
    return float(yaml.safe_load((ST / "run.yaml").read_text())["found"]["end"])
