"""The fits of the STATS run named in config/fig.yaml as the drawing functions of psha9.stats.figs read them, rebuilt
from the run's tables: fits.csv (b, rate, corner, Mmax), fmd_counts.csv (weighted count and observation time per
0.1 bin), fits_boot.npz (the bootstrap replicates of b and rate) and completeness.csv; the events of the run through
psha9.stats.run.load for the named events of a unit."""
import numpy as np
import pandas as pd

from stats_common import DAT, ST, fits, steps, units

from psha9.common import plots as P
from psha9.stats import gr as G
from psha9.stats import run as R

BOOT = np.load(ST / "fits_boot.npz")
COUNTS = pd.read_csv(ST / "fmd_counts.csv")
TABLE = pd.read_csv(ST / "completeness.csv")


def fit(u, shape="taper", cat="full"):
    """The fit dict of a unit: b, rate, corner, m_lo, mmax, shape, cnt and T on the bin grid, bb and rr."""
    r = fits()
    r = r[(r.unit == u) & (r["shape"] == shape)].iloc[0]
    c = G.centres()
    q = COUNTS[(COUNTS.catalogue == cat) & (COUNTS["shape"] == shape) & (COUNTS.unit == u)]
    cnt, T = np.zeros(c.size), np.zeros(c.size)
    k = G.kbin(q.mw.to_numpy())
    cnt[k], T[k] = q["count"].to_numpy(), q.years.to_numpy()
    return dict(shape=shape, b=float(r.b), rate=float(r.rate_mlo), corner=float(r.corner) if shape == "taper" else None, m_lo=float(r.m_lo),
                mmax=float(r.mmax) + G.DM / 2, cnt=cnt, T=T, bb=BOOT[f"{cat}|{shape}|{u}|b"], rr=BOOT[f"{cat}|{shape}|{u}|rate"])


def table(u):
    t = TABLE[TABLE.unit == u]
    return [(float(a), int(b)) for a, b in zip(t.mw_from, t.complete_since)]


def events():
    """The events of the run with a weight column per unit (psha9.stats.run.load on the run's catalogue)."""
    lim, area = R.geometry(DAT)
    U = R.units(lim)
    return R.load(P.run("classes"), lim, area, U)


def named_events(d, u, tb, n=3, mmin=6.5):
    """The largest weight-1 events of a unit before the completeness year of their magnitude, with their name
    (psha9.stats.figs.named without the fit's weights)."""
    nm = pd.read_csv(P.ROOT / R.S["named"]).set_index("event_id").name
    yr = np.full(len(d), np.inf)
    for mf, y in sorted(tb):
        yr[d.mw.to_numpy() >= mf - 1e-6] = y
    e = d[(d["W_" + u] >= 0.999) & (d.t.to_numpy() < yr) & (d.mw >= mmin)].nlargest(n, "mw")
    return [(r.mw, nm.get(r.event_id, str(int(r.t)))) for r in e.itertuples()]
