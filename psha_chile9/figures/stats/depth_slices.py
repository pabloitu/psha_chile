"""In-slab depth model per cell (D-IS-04): the zone below the slab top, the weights of the three slices, and the one
layer of the tornado row; stats-06 (psha9 stats/planes_figs.py, fig_depth)."""
import pandas as pd

from stats_common import OUT, PF, ST

PF.rc()
PF.fig_depth(OUT, pd.read_csv(ST / "depth_cells.csv"))
