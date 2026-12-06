"""Trial, not used (brief IS_03): the pattern test of IS_02 on the crustal seismicity model. The four patterns
(nearest neighbour, Gardner–Knopoff, Grünthal, Uhrhammer) built as crustal/background.py builds them (complete
declustered events from Mw 5.0 as rates ending at the window start, D-IS-03; n per class from cr-20 kernel_n.csv;
each class over the whole crustal grid), from the events before a test window, scored on the events inside it.

Targets: the full catalogue (and, marked, the nearest-neighbour declustered events), complete in the margin steps,
Mw >= 5.0 and >= 4.5, each at its crustal class weight; per class and together (the class patterns summed with the
full fits' rates). Puerto Aysén: target events within 150 km, also with the 2007 sequence (2007, within 150 km) left
out of the targets and, separately, of the training.

Usage: python trials/crustal_pattern_test/test.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

H = Path(__file__).parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.crustal import background as B, common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

PAT = ["nn", "gk", "gk_gruenthal", "gk_uhrhammer"]
CLS = list(C.CLASSES)
SPLITS = [2000.0, 2005.0, 2010.0, 2015.0]
FIVE = [(2000.0, 2005.0), (2005.0, 2010.0), (2010.0, 2015.0), (2015.0, 2020.0), (2020.0, np.inf)]
NSIM, RNG = 1000, np.random.default_rng(1)
AYSEN, RA = (-72.7020, -45.4028), 150.0
CR = C.ROOT / "runs/crustal/cr-20/tables"

# events and cells
d = C.crustal(C.catalogue(4.5))
te = d.attrs["te"]
yr, _ = G.table_years(C.tables()["full"], te)
k = G.kbin(d.mw)
ok = (k >= 0) & (k < yr.size)
ok[ok] = d.t.to_numpy()[ok] >= yr[k[ok]]
d["complete"], d["yc"] = ok, np.where(ok, yr[np.clip(k, 0, yr.size - 1)], np.nan)
st = pd.read_csv(C.RUNS["stats"] / "completeness_steps.csv").query("series == 'margin'")
ty, _ = G.table_years(list(zip(st.mw_from, st.complete_since)), te)
d["target_ok"] = d.t.to_numpy() >= ty[np.clip(k, 0, ty.size - 1)]
for m in PAT:
    d[f"keep_{m}"] = d.event_id.isin(C.mainshocks(m))
d["d_aysen"] = S.hav(d.lon, d.lat, *AYSEN)
d["seq07"] = (d.time.str[:4] == "2007") & (d.d_aysen <= RA)
g = C.grid()
glon, glat = g.lon.to_numpy(), g.lat.to_numpy()
unif = np.cos(np.radians(glat))
unif /= unif.sum()
kn = pd.read_csv(CR / "kernel_n.csv").set_index(["option", "unit"]).n
N = pd.read_csv(CR / "class_fits.csv").query("rates == 'full' and shape == 'taper'").set_index("unit").rate[CLS]
print("class rates at m_lo:", N.round(3).to_dict(), "| 2007 sequence events:", int(d.seq07.sum()))

# patterns trained before each window start, with and without the 2007 sequence
F = {}
for drop in (False, True):
    d5 = d[(d.mw >= 4.95) & ~(d.seq07 & drop)].reset_index(drop=True)
    for t0 in sorted({w[0] for w in FIVE} | set(SPLITS)):
        if drop and t0 < 2008:
            continue
        for m in PAT:
            for c in CLS:
                lon, lat, w = B.sel(d5, c, m, t1=t0, until=t0)
                f = S.field(S.dist(lon, lat, glon, glat), w, S.radii(lon, lat, int(kn[m, c])))
                F[drop, t0, m, c] = f / f.sum()
            F[drop, t0, m, "together"] = sum(N[c] * F[drop, t0, m, c] for c in CLS) / N.sum()

# per-event scores
WIN = [(f"after {s:.0f}", "split", s, np.inf) for s in SPLITS] + \
      [(f"{a:.0f}–{b - 1:.0f}" if np.isfinite(b) else f"{a:.0f}–end", "five", a, b) for a, b in FIVE]
cell = S.cells(glon, glat, d.lon.to_numpy(), d.lat.to_numpy())
rows = []
for drop in (False, True):
    for name, kind, t0, t1 in WIN:
        if drop and t0 < 2008:
            continue
        for c in CLS + ["together"]:
            w = d[C.WCOLS].sum(axis=1) if c == "together" else d[f"W_{c}"]
            for mmin in (5.0, 4.5):
                for tgt in ("full", "nn"):
                    s = d.target_ok & (d.mw >= mmin - 0.05) & (d.t >= t0) & (d.t < t1) & (w > 0) & (cell >= 0)
                    if tgt == "nn":
                        s &= d.keep_nn
                    x = pd.DataFrame(dict(training="no_2007" if drop else "all", window=name, kind=kind, t0=t0, cls=c, mmin=mmin,
                                          target=tgt, event_id=d.event_id[s], lon=d.lon[s], lat=d.lat[s], mw=d.mw[s], w=w[s],
                                          cell=cell[s.to_numpy()], d_aysen=d.d_aysen[s], seq07=d.seq07[s]))
                    for m in PAT:
                        x[m] = np.log(F[drop, t0, m, c][x.cell] + 1e-300)
                    x["uniform"] = np.log(unif[x.cell])
                    rows.append(x)
ev = pd.concat(rows, ignore_index=True)
ev.to_csv(H / "events_scored.csv", index=False, float_format="%.6g")
z = ev[(ev.training == "all")][PAT].min(axis=1) < -600
print("target events in cells a pattern gives zero:", int(z.sum()))


def gain(x, a, b):
    """Weighted mean of log p_a - log p_b per event with its 95 % interval (paired, t with the effective count)."""
    w, z = x.w.to_numpy(), (x[a] - x[b]).to_numpy()
    if w.sum() <= 0:
        return np.nan, np.nan, np.nan, 0.0
    mu = np.average(z, weights=w)
    ne = w.sum() ** 2 / (w ** 2).sum()
    if ne < 2:
        return mu, np.nan, np.nan, ne
    h = stats.t.ppf(0.975, ne - 1) * np.sqrt(np.average((z - mu) ** 2, weights=w) / (ne - 1))
    return mu, mu - h, mu + h, ne


def stest(x, p):
    """S-test quantile: share of catalogues of the same weighted events drawn from p scoring at or below the
    observed log-likelihood; fails below 0.025."""
    w = x.w.to_numpy()
    obs = float((w * np.log(p[x.cell] + 1e-300)).sum())
    lp, cdf = np.log(p + 1e-300), np.cumsum(p)
    j = np.minimum(np.searchsorted(cdf, RNG.random((NSIM, w.size)) * cdf[-1]), p.size - 1)
    return float(((w[None, :] * lp[j]).sum(1) <= obs).mean())


def summary(x, label, t0, drop=False, st=True):
    out = []
    for (c, mmin, tgt), q in x.groupby(["cls", "mmin", "target"], sort=False):
        for m in PAT + ["uniform"]:
            mu, lo, hi, ne = gain(q, m, "nn")
            zq = stest(q, F[drop, t0, m, c]) if st and m != "uniform" and t0 is not None and len(q) else np.nan
            out.append(dict(window=label, cls=c, mmin=mmin, target=tgt, pattern=m, events=len(q), weight=q.w.sum(), n_eff=ne,
                            ll_per_event=np.average(q[m], weights=q.w) if len(q) else np.nan, gain_vs_nn=mu, gain_lo=lo, gain_hi=hi,
                            s_quantile=zq, s_test="" if np.isnan(zq) else "pass" if zq >= 0.025 else "fail"))
    return out


a = ev[ev.training == "all"]
rows = []
for name, kind, t0, t1 in WIN:
    rows += summary(a[a.window == name], name, t0)
rows += summary(a[a.kind == "five"], "five-year pooled", None)
tab = pd.DataFrame(rows)
tab.to_csv(H / "table.csv", index=False, float_format="%.4f")

# Puerto Aysén: target events within 150 km, per window and pooled; the 2007 sequence out of the targets or the training
ay = []
for case, x in (("all", a), ("targets_no_2007", a[~a.seq07]), ("training_no_2007", ev[ev.training == "no_2007"])):
    x = x[x.d_aysen <= RA]
    drop = case == "training_no_2007"
    for name, kind, t0, t1 in WIN:
        q = x[x.window == name]
        if len(q):
            ay += [dict(case=case, **r) for r in summary(q, name, t0, drop, st=False)]
    ay += [dict(case=case, **r) for r in summary(x[x.kind == "five"], "five-year pooled", None, st=False)]
pd.DataFrame(ay).to_csv(H / "aysen.csv", index=False, float_format="%.4f")
print(tab[(tab.target == "full") & (tab.window == "five-year pooled")].round(3).to_string(index=False))
