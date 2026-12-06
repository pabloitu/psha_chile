"""Trial, not used (brief IS_02): the four in-slab spatial patterns (nearest neighbour, Gardner–Knopoff, Grünthal,
Uhrhammer) built from the events before a test window and scored on the events inside it.

Patterns as the model (inslab/build.py sel, smooth.py field): complete declustered events from Mw 5.0, rates over
their complete period ending at the window start (D-IS-03), n = 3, normalised over the in-slab cells. Targets: the
full catalogue (and, marked, the nearest-neighbour declustered events), complete in the margin steps (no floor), Mw >= 5.0 and
>= 4.5, each at its in-slab weight; shallow, intermediate and the two together (the patterns summed with the full fits'
rates, as the sources); the nest left out. Scores per event: log of the pattern in the event's cell; the S-test by
drawing the same weighted events from the pattern.

Usage: python trials/inslab_pattern_test/test.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

H = Path(__file__).parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import build as B, common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

PAT = ["nn", "gk", "gk_gruenthal", "gk_uhrhammer"]
SPLITS = [2000.0, 2005.0, 2010.0, 2015.0]
FIVE = [(2000.0, 2005.0), (2005.0, 2010.0), (2010.0, 2015.0), (2015.0, 2020.0), (2020.0, np.inf)]
SH, IM = "intraslab_shallow", "intraslab_intermediate"
NSIM, RNG = 1000, np.random.default_rng(1)
R = C.runs()

# events and cells
d = C.catalogue(R, 4.5)
te = d.attrs["te"]
d = d[d[[f"W_{c}" for c in C.CLASSES]].sum(axis=1) > 0].reset_index(drop=True)
yr, _ = G.table_years(C.full_table(R), te)
k = G.kbin(d.mw)
ok = (k >= 0) & (k < yr.size)
ok[ok] = d.t.to_numpy()[ok] >= yr[k[ok]]
d["complete"], d["yc"] = ok, np.where(ok, yr[np.clip(k, 0, yr.size - 1)], np.nan)
st = pd.read_csv(R["stats"] / "completeness_steps.csv").query("series == 'margin'")
ty, _ = G.table_years(list(zip(st.mw_from, st.complete_since)), te)
d["target_ok"] = d.t.to_numpy() >= ty[np.clip(k, 0, ty.size - 1)]
for m in PAT:
    d[f"keep_{m}"] = d.event_id.isin(C.mainshocks(R, m))
d5 = d[d.mw >= 4.95].reset_index(drop=True)
g = pd.read_csv(R["stats"] / "depth_cells.csv")
g = g[g.top.notna()].reset_index(drop=True)
glon, glat = g.lon.to_numpy(), g.lat.to_numpy()
unif = np.cos(np.radians(glat))
unif /= unif.sum()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}
calama = C.cities()["Calama"]

# patterns trained before each window start
F = {}
for t0 in sorted({w[0] for w in FIVE} | set(SPLITS)):
    for m in PAT:
        for c in (SH, IM):
            e = B.sel(d5, c, m, t1=t0, until=t0)
            f = S.field(e.lon, e.lat, e.w, S.bandwidth(e.lon, e.lat, 3), glon, glat)
            F[t0, m, c] = f / f.sum()
        F[t0, m, "together"] = (N[SH] * F[t0, m, SH] + N[IM] * F[t0, m, IM]) / (N[SH] + N[IM])
    print("patterns trained before", t0, "zero cells:", {m: int((F[t0, m, "together"] <= 0).sum()) for m in PAT})

# per-event scores
WIN = [(f"after {s:.0f}", "split", s, np.inf) for s in SPLITS] + [(f"{a:.0f}–{min(b, 2027) - 1:.0f}" if np.isfinite(b) else f"{a:.0f}–end", "five", a, b) for a, b in FIVE]
cell = S.cell_of(d.lon, d.lat, glon, glat)
rows = []
for name, kind, t0, t1 in WIN:
    for c in (SH, IM, "together"):
        w = d[f"W_{SH}"] + d[f"W_{IM}"] if c == "together" else d[f"W_{c}"]
        for mmin in (5.0, 4.5):
            for tgt in ("full", "nn"):
                s = d.target_ok & (d.mw >= mmin - 0.05) & (d.t >= t0) & (d.t < t1) & (w > 0)
                if tgt == "nn":
                    s &= d.keep_nn
                x = pd.DataFrame(dict(window=name, kind=kind, t0=t0, cls=c, mmin=mmin, target=tgt, event_id=d.event_id[s],
                                      lon=d.lon[s], lat=d.lat[s], mw=d.mw[s], w=w[s], cell=cell[s.to_numpy()]))
                for m in PAT:
                    x[m] = np.log(F[t0, m, c][x.cell] + 1e-300)
                x["uniform"] = np.log(unif[x.cell])
                rows.append(x)
ev = pd.concat(rows, ignore_index=True)
ev["d_calama"] = S.hav(ev.lon, ev.lat, *calama)
ev.to_csv(H / "events_scored.csv", index=False, float_format="%.6g")


def gain(x, a, b):
    """Weighted mean of log p_a - log p_b per event with its 95 % interval (paired, t with the effective count)."""
    w, z = x.w.to_numpy(), (x[a] - x[b]).to_numpy()
    if w.sum() <= 0:
        return np.nan, np.nan, np.nan
    mu = np.average(z, weights=w)
    ne = w.sum() ** 2 / (w ** 2).sum()
    if ne < 2:
        return mu, np.nan, np.nan
    se = np.sqrt(np.average((z - mu) ** 2, weights=w) * ne / (ne - 1) / ne)
    h = stats.t.ppf(0.975, ne - 1) * se
    return mu, mu - h, mu + h


def stest(x, p):
    """S-test quantile: share of catalogues with the same weighted events drawn from p whose log-likelihood is at or
    below the observed one; fails below 0.025."""
    w = x.w.to_numpy()
    obs = float((w * np.log(p[x.cell] + 1e-300)).sum())
    lp, cdf = np.log(p + 1e-300), np.cumsum(p)
    j = np.minimum(np.searchsorted(cdf, RNG.random((NSIM, w.size)) * cdf[-1]), p.size - 1)
    sim = (w[None, :] * lp[j]).sum(1)
    return float((sim <= obs).mean())


def summary(x, label, t0):
    out = []
    for (c, mmin, tgt), q in x.groupby(["cls", "mmin", "target"], sort=False):
        for m in PAT + ["uniform"]:
            mu, lo, hi = gain(q, m, "nn")
            u = gain(q, m, "uniform")[0]
            z = np.nan
            if m != "uniform" and t0 is not None:
                z = stest(q, F[t0, m, c])
            out.append(dict(window=label, cls=c, mmin=mmin, target=tgt, pattern=m, events=len(q), weight=q.w.sum(),
                            ll_per_event=np.average(q[m], weights=q.w), gain_vs_nn=mu, gain_lo=lo, gain_hi=hi,
                            gain_vs_uniform=u, s_quantile=z, s_test=("" if np.isnan(z) else "pass" if z >= 0.025 else "fail")))
    return out


rows = []
for name, kind, t0, t1 in WIN:
    rows += summary(ev[ev.window == name], name, t0)
five = ev[ev.kind == "five"]
rows += summary(five, "five-year pooled", None)
tab = pd.DataFrame(rows)
tab.to_csv(H / "table.csv", index=False, float_format="%.4f")

# Calama: target events within 200 km, five-year windows pooled
cal = []
for r in (200.0,):
    x = five[five.d_calama <= r]
    for (c, mmin, tgt), q in x.groupby(["cls", "mmin", "target"], sort=False):
        for m in PAT + ["uniform"]:
            mu, lo, hi = gain(q, m, "nn")
            cal.append(dict(radius_km=r, cls=c, mmin=mmin, target=tgt, pattern=m, events=len(q), weight=q.w.sum(),
                            ll_per_event=np.average(q[m], weights=q.w), gain_vs_nn=mu, gain_lo=lo, gain_hi=hi))
pd.DataFrame(cal).to_csv(H / "calama.csv", index=False, float_format="%.4f")
print(tab[(tab.target == "full") & (tab.cls == "together")].round(3).to_string(index=False))
