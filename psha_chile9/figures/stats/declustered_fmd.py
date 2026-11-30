"""Declustered fits per unit (topic 29 AM): the check figure of the STATS run named in config/fig.yaml
(psha9 stats/extend.py, fig_fmd), copied to figures/out/stats. The per-bin counts and times it draws are not written
by the run, so the figure is taken from the run itself rather than redrawn."""
import shutil

from stats_common import ST

from psha9.common import plots as P

shutil.copy(ST / "figs" / "declustered_fmd.png", P.ROOT / "figures/out/stats/declustered_fmd.png")
print("figures/out/stats/declustered_fmd.png from", ST.name)
