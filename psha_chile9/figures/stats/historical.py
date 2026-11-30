"""Historical completeness: cumulative number of events per step of the table (Mw 7.0-7.4, 7.5-8.4, >= 8.5) in time,
the completeness year, the rate from it and the two published checks; catalogue cat-17 inside the areas of data-09
(psha9 stats/figs.py, fig_historical)."""
from stats_common import DAT, FG, OUT, R, end, units

from psha9.common import plots as P

FG.rc()
lim, area = R.geometry(DAT)
U = units()
FG.fig_historical(OUT, R.load(P.run("classes"), lim, area, U), U, end())
