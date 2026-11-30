"""Seismic moment rate over mu A v per interface unit (the coupling the fit implies), every pad, shape and catalogue,
against chi 0.7-0.9; stats-09 (psha9 stats/geodetic.py, fig_ratio)."""
import pandas as pd

from stats_common import FG, GD, OUT, units

from psha9.stats import geodetic as GE

FG.rc()
GE.U = units()
GE.fig_ratio(OUT, pd.read_csv(GD / "moment_rates.csv"), pd.read_csv(GD / "fits_geodetic.csv"))
