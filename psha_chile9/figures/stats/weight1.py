"""Fits with the weight-1 events only against all weights (D-STA-15): b and N(Mw >= 5), N(Mw >= 7) as a share of the
fit with all weights; stats-06 (psha9 stats/figs.py, fig_w1)."""
from stats_common import FG, OUT, fits, units

FG.rc()
FG.fig_w1(OUT, units(), fits())
