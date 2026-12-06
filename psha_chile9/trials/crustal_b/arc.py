"""Trial, not used: the arc fit, own b, with the crustal table (from 1976) and with a step 7.5 from 1960 or 1905
(Aysen 1960 inside the table, Q-51). Observed cumulative rates per table and the tapered fits."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import crustal_b as C
from psha9.stats import extend as E
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

base = E.ROOT / "runs" / "stats" / "stats-03"
info, cat, dat, U, d, te, T, dec = E.setup(base)
r = pd.read_csv(C.HERE / "crustal_b.csv")
r = r[(r.unit == "arc") & (r.option == "own")].set_index("table")
FG.rc()
fig, ax = plt.subplots(figsize=(4.2, 3.4))
tbs = {"1976": None, "7.5 from 1960": 1960, "7.5 from 1905": 1905}
for (k, y), c in zip(tbs.items(), ("0.15", "#dd8452", "#4c72b0")):
    tb = R.table_of(U["arc"], T) + ([(7.5, y)] if y else [])
    f = C.refit(d, "arc", U["arc"], te, T, r.loc[k].b, tb if y else None)
    use = f["T"] > 0
    cum = np.cumsum(np.where(use, f["cnt"] / np.where(use, f["T"], 1), 0.0)[::-1])[::-1]
    s = use & (f["cnt"] > 0)
    xx = np.arange(5.0, f["mmax"] + 0.05, 0.01)
    ax.plot(xx, G.n_ge(f, xx), color=c, lw=1, label=f"{k}: b {f['b']:.2f}, N(≥ 7) {G.n_ge(f, 7.0):.4f}")
    ax.plot(G.centres()[s], cum[s], "o", ms=2.5, color=c, mec="white", mew=0.3)
ax.annotate("Aysén 1960, Mw 7.7", (7.7, 1 / 66), (6.6, 0.05), fontsize=6, arrowprops=dict(arrowstyle="-", lw=0.5))
ax.set(yscale="log", ylim=(1e-4, 3), xlim=(4.9, 8.1), xlabel="$M_\\mathrm{w}$", ylabel="Annual rate at and above $M_\\mathrm{w}$")
ax.legend(fontsize=6, frameon=False, loc="lower left", title="Arc, own b; table", title_fontsize=6)
FG.save(fig, C.HERE / "arc.png")
