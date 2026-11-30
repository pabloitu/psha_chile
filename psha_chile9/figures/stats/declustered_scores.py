"""Declustering per unit: b of each algorithm against b-positive of the full catalogue, and N(>= 5), N(>= 7) as ratios
to the full catalogue; stats-06 (psha9 stats/extend.py, fig_n)."""
import pandas as pd

from stats_common import FG, OUT, ST, units

from psha9.stats import extend as E

FG.rc()
E.fig_n(OUT, units(), pd.read_csv(ST / "declustered_compare.csv"))
