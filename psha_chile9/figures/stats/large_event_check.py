"""Large-event check: fitted and observed numbers of Mw >= 7 and >= 8 inside the completeness table of each unit, with
the 5-95 % band of the fitted number (clusters drawn whole); stats-06 (psha9 stats/figs.py, fig_check)."""
from stats_common import FG, OUT, fits, units

FG.rc()
FG.fig_check(OUT, units(), fits())
