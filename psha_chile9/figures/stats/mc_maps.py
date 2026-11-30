"""Mc on 1° nodes per network window (events within the radius of the settings), drawn as a mesh; stats-06 (psha9
stats/figs.py, fig_maps)."""
import pandas as pd

from stats_common import FG, OUT, ST

FG.rc()
FG.fig_maps(OUT, pd.read_csv(ST / "mc_nodes.csv"))
