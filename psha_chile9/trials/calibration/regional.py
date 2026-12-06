"""Trial, not used (CAT_04, Pablo 21 Nov): a regional slab plane, the least-squares plane through the Slab2 nodes
within R km of the epicentre, and the interface mechanism misfit with it, for the events of mech_events.csv."""
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import common as K

C = K.C
RS = [50.0, 100.0]


def nodes():
    a = pd.read_csv(K.ROOT / C.S["slab"].format(k="dep"), header=None, names=["x", "y", "z"]).dropna()
    return np.mod(a.x.to_numpy(), 360), a.y.to_numpy(), -a.z.to_numpy()


X, Y, Z = nodes()
tree = cKDTree(np.c_[X * np.cos(np.radians(30)), Y])


def plane(lon, lat, r):
    """Strike and dip (degrees, right-hand rule) of the plane fitted to the Slab2 top within r km."""
    out = np.full((len(lon), 2), np.nan)
    for i, (x0, y0) in enumerate(zip(np.mod(lon, 360), lat)):
        j = tree.query_ball_point([x0 * np.cos(np.radians(30)), y0], r / 111.195 * 1.3)
        if len(j) < 6:
            continue
        e = (X[j] - x0) * 111.195 * np.cos(np.radians(y0))
        n = (Y[j] - y0) * 111.195
        k = np.hypot(e, n) <= r
        if k.sum() < 6:
            continue
        A = np.c_[np.ones(k.sum()), e[k], n[k]]
        _, ge, gn = np.linalg.lstsq(A, Z[j][k], rcond=None)[0]
        dip = np.degrees(np.arctan(np.hypot(ge, gn)))
        ddir = np.degrees(np.arctan2(ge, gn))
        out[i] = (ddir - 90) % 360, dip
    return out


if __name__ == "__main__":
    E = pd.read_csv(K.OUT / "mech_events.csv")
    for r in RS:
        p = plane(E.lon.to_numpy(), E.lat.to_numpy(), r)
        E[f"slab_strike_r{r:g}"], E[f"slab_dip_r{r:g}"] = p[:, 0], p[:, 1]
        E[f"m_r{r:g}"] = C.skew(E.strike1, E.dip1, E.rake1, p[:, 0], p[:, 1])
    E.round(2).to_csv(K.OUT / "mech_events_regional.csv", index=False)
    b = E[E.d.abs() <= 15]
    print("in the band:", len(b))
    for col in ["m", "m_r50", "m_r100"]:
        print(f"{col:7s} passes {int((b[col] <= 1).sum())} ({(b[col] <= 1).mean():.0%}); thrusts left out {int(((b[col] > 1) & (b.type == 'reverse')).sum())}")
    q = b[(b.m > 1) & (b.type == "reverse")]
    print("thrusts left out locally that pass regionally: r50", int((q.m_r50 <= 1).sum()), "r100", int((q.m_r100 <= 1).sum()), "of", len(q))
    print("passing locally, fail regionally: r50", int(((b.m <= 1) & (b.m_r50 > 1)).sum()), "r100", int(((b.m <= 1) & (b.m_r100 > 1)).sum()))
    print("dip local - r100:", np.nanpercentile(b.slab_dip - b.slab_dip_r100, [5, 25, 50, 75, 95]).round(1),
          "strike:", np.nanpercentile(np.abs((b.slab_strike - b.slab_strike_r100 + 180) % 360 - 180), [50, 95]).round(1))
