"""T1: declustered catalogues, four algorithms inside each class family (D-STA-13), ported from psha_chile8
fits/decluster.py.

Gardner and Knopoff (1974) with three window sets of van Stiphout et al. (2012, eqs. 1-3), largest event first,
foreshock window equal to the aftershock window; nearest neighbour (Zaliapin and Ben-Zion 2013) with the b of the
catalogue, d_f 1.6, epicentral distance, one threshold of log10 eta from a two-Gaussian mixture of the events since
1964, the largest event of a cluster kept. An event belongs to the family of its largest class weight and is never
removed because of an event of another family.
"""
from multiprocessing import Pool

import numpy as np
import pandas as pd

from .gr import CFG

S = CFG["decluster"]
FAMILY = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise", "w_nonquake"]


def km(lon1, lat1, lon2, lat2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def gk_window(m, window="gk"):
    """Aftershock windows (km, days) of van Stiphout et al. (2012, eqs. 1-3): Gardner and Knopoff (1974) as fitted
    there ("gk"), Gruenthal ("gruenthal") and Uhrhammer (1986) ("uhrhammer"); the same forms as openquake.hmtk."""
    m = np.asarray(m, float)
    if window == "gruenthal":
        d = np.exp(1.77 + np.sqrt(0.037 + 1.02 * m))
        return d, np.where(m >= 6.5, 10 ** (2.8 + 0.024 * m), np.abs(np.exp(-3.95 + np.sqrt(0.62 + 17.32 * m))))
    if window == "uhrhammer":
        return np.exp(-1.024 + 0.804 * m), np.exp(-2.87 + 1.235 * m)
    return 10 ** (0.1238 * m + 0.983), np.where(m >= 6.5, 10 ** (0.032 * m + 2.7389), 10 ** (0.5409 * m - 0.547))


def gardner_knopoff(t, lon, lat, m, group, fs=S["fs"], window="gk"):
    """Window method, largest event first; the foreshock window is fs times the aftershock window. An event only
    removes events of its own group.

    Returns the mainshock flag and the index of the mainshock of every event (its own index for a mainshock)."""
    n = t.size
    main, done, cl = np.ones(n, bool), np.zeros(n, bool), np.arange(n)
    for i in np.argsort(-m, kind="stable"):
        if done[i]:
            continue
        d, tt = gk_window(m[i], window)
        dt = (t - t[i]) * 365.25
        near = (dt <= tt) & (dt >= -fs * tt) & ~done & (group == group[i])
        near[i] = False
        j = np.where(near)[0]
        j = j[km(lon[i], lat[i], lon[j], lat[j]) <= d]
        main[j], done[j], cl[j] = False, True, i
        done[i] = True
    return main, cl


def nearest_neighbour(t, lon, lat, m, b, df):
    """Zaliapin and Ben-Zion (2013): nearest-neighbour proximity eta of every event (t in years, time order) and the
    index of its parent; epicentral distances in km, at least 1 km. An earlier event at the same time is no parent
    (eta infinite for t_ij <= 0, as in the paper)."""
    n = t.size
    eta, par = np.full(n, np.inf), np.full(n, -1)
    for j in range(1, n):
        dt = t[j] - t[:j]
        e = np.where(dt > 0, dt, np.inf) * np.maximum(km(lon[j], lat[j], lon[:j], lat[:j]), 1.0) ** df * 10 ** (-b * m[:j])
        i = np.argmin(e)
        if np.isfinite(e[i]):
            eta[j], par[j] = e[i], i
    return eta, par


def nn_threshold(eta):
    """Threshold of log10 eta between the clustered and the background mode (two-Gaussian mixture, equal posterior)."""
    from sklearn.mixture import GaussianMixture
    x = np.log10(eta[np.isfinite(eta)]).reshape(-1, 1)
    g = GaussianMixture(2, random_state=0, n_init=3).fit(x)
    lo, hi = np.sort(g.means_.ravel())
    xs = np.linspace(lo, hi, 2000).reshape(-1, 1)
    p = g.predict_proba(xs)[:, np.argmin(g.means_.ravel())]
    return float(xs[np.argmin(np.abs(p - 0.5)), 0])


def nn_clusters(eta, par, thr, m):
    """Mainshock flag and the mainshock of the cluster of every event. A cluster is a tree of links below the
    threshold; its largest event stays (the first on ties)."""
    link = np.log10(eta) < thr
    root = np.arange(eta.size)
    for j in range(eta.size):
        if link[j]:
            root[j] = root[par[j]]
    best = np.arange(eta.size)
    for j in range(eta.size):
        if m[j] > m[best[root[j]]]:
            best[root[j]] = j
    cl = best[root]
    return cl == np.arange(eta.size), cl


def one(a):
    """One method on a catalogue in time order (columns t, lon, lat, mw and the family weights); b for nn."""
    name, d, b = a
    s = S["methods"][name]
    t, lon, lat, m = (d[c].to_numpy(float) for c in ("t", "lon", "lat", "mw"))
    grp = np.argmax(d[FAMILY].to_numpy(), 1)
    ids = d.event_id.to_numpy()
    if s["kind"] == "gk":
        main, cl = gardner_knopoff(t, lon, lat, m, grp, window=s["window"])
        return name, pd.DataFrame(dict(event_id=ids, mw=m, mainshock=main, cluster=ids[cl])), {}
    eta, par = np.full(t.size, np.inf), np.full(t.size, -1)
    for g in np.unique(grp):
        i = np.where(grp == g)[0]
        e, p = nearest_neighbour(t[i], lon[i], lat[i], m[i], b, S["nn"]["df"])
        eta[i], par[i] = e, np.where(p >= 0, i[np.maximum(p, 0)], -1)
    thr = nn_threshold(eta[t >= S["nn"]["since"]])
    main, cl = nn_clusters(eta, par, thr, m)
    o = pd.DataFrame(dict(event_id=ids, mw=m, mainshock=main, cluster=ids[cl], parent=np.where(par >= 0, ids[np.maximum(par, 0)], ""),
                          log10_eta=np.log10(eta).round(3)))
    return name, o, dict(threshold=round(thr, 3), b=round(float(b), 4))


def run(d, b):
    """Every method on the events of Mw >= mmin (time order). Returns the frames and the nearest-neighbour settings
    found (threshold, b)."""
    d = d[d.mw >= S["mmin"] - 1e-9].sort_values("t", kind="stable").reset_index(drop=True)
    with Pool(len(S["methods"])) as p:
        res = p.map(one, [(k, d, b) for k in S["methods"]])
    return {k: o for k, o, _ in res}, {k: i for k, _, i in res if i}
