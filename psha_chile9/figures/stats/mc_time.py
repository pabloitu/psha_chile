"""Mc(t) of the whole margin and of each interface segment (bootstrap 16-84 %), the measured steps and the
instrumental steps of the fits; stats-06 (psha9 stats/figs.py, fig_mc)."""
import pandas as pd

from stats_common import FG, OUT, ST, end, steps, units

FG.rc()
m = pd.read_csv(ST / "mc_series.csv")
FG.fig_mc(OUT, units(), end(), steps(), {k: g for k, g in m.groupby("series")})
print(f"{ST.name}: margin Mc steps " + ", ".join(f"Mw {a:g} from {b}" for a, b in steps()["margin"]) + f"; catalogue end {end():.2f}")
