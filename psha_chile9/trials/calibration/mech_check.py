"""Trial, not used (CAT_04, Pablo 21 Nov): the interface mechanism test (D-CLS-04) against two criteria, one nodal
plane close to the Slab2 plane at the epicentre and the P axis in a cone around the convergence direction; synthetic
cases, then the events over the shallow slab that the test leaves out of the interface, and why."""
import numpy as np
import pandas as pd

import common as K
from psha9.stats import mech as M

C = K.C
TOL, AZ = C.SI["tol"], C.SI["az"]
ang = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))


def parts(s, d, k, ss, sd):
    """Swing (normal to the Slab2 normal) and twist (slip to convergence on the plane) of the best of the four
    descriptions, as in classify.skew; plus the plane angle of each nodal plane and the P-axis angle to convergence."""
    n, u = C.nu(s, d, k)
    N = C.nu(ss, sd, 90.0)[0]
    h = np.array([np.cos(np.radians(AZ)), np.sin(np.radians(AZ)), 0.0])
    V = h - (h * N).sum(-1, keepdims=True) * N
    V /= np.linalg.norm(V, axis=-1, keepdims=True)
    best = np.full((len(N), 3), np.inf)
    for a, b in ((n, u), (-n, -u), (u, n), (-u, -n)):
        sw = ang(a, N)
        ax = np.cross(a, N)
        ax /= np.maximum(np.linalg.norm(ax, axis=-1, keepdims=True), 1e-12)
        t = np.radians(sw)[:, None]
        b = b * np.cos(t) + np.cross(ax, b) * np.sin(t) + ax * (ax * b).sum(-1, keepdims=True) * (1 - np.cos(t))
        tw = ang(b, V)
        m = np.hypot(sw / TOL[0], tw / TOL[1])
        k_ = m < best[:, 0]
        best[k_] = np.c_[m, sw, tw][k_]
    plane = np.minimum(np.minimum(ang(n, N), 180 - ang(n, N)), np.minimum(ang(u, N), 180 - ang(u, N)))
    p = (n - u) / np.sqrt(2)
    pa = ang(np.abs((p * h).sum(-1, keepdims=True)) * 0 + p * np.sign((p * h).sum(-1, keepdims=True)), h)
    return best[:, 0], best[:, 1], best[:, 2], plane, pa


# synthetic: Slab2 strike 5, dip 20 (northern Chile offshore)
ss, sd = 5.0, 20.0
cases = {"interface thrust (plane 5/20/90)": (5, 20, 90), "same, the other nodal plane (185/70/90)": (185, 70, 90),
         "interface thrust, oblique rake 120": (5, 20, 120), "interface thrust, oblique rake 45": (5, 20, 45),
         "normal fault on the slab plane (5/20/-90)": (5, 20, -90), "thrust 15 deg steeper (5/35/90)": (5, 35, 90),
         "thrust 25 deg steeper (5/45/90)": (5, 45, 90), "west-dipping thrust (185/20/90)": (185, 20, 90),
         "strike-slip (5/90/180)": (5, 90, 180), "thrust striking N40E (40/20/90)": (40, 20, 90)}
x = np.array(list(cases.values()), float)
m, sw, tw, pl, pa = parts(x[:, 0], x[:, 1], x[:, 2], np.full(len(x), ss), np.full(len(x), sd))
m0 = C.skew(x[:, 0], x[:, 1], x[:, 2], np.full(len(x), ss), np.full(len(x), sd))
S = pd.DataFrame({"case": list(cases), "m": m0, "swing": sw, "twist": tw, "closest_plane": pl, "P_to_convergence": pa})
pd.set_option("display.width", 250, "display.max_columns", 20)
print(S.round(1).to_string(index=False))
print("same as classify.skew:", np.allclose(m, m0))
S.round(2).to_csv(K.OUT / "mech_synthetic.csv", index=False)

# events over the shallow slab with a mechanism
c, g = K.load()
k = ((g.mw >= 4.45) & g.known & (c.depth_kind == "measured").to_numpy() & g.em.notna() & (g.top <= C.SI["top"])
     & ~g.sea & ~g.an & ~g.nonquake).to_numpy()
e = c[k]
m, sw, tw, pl, pa = parts(e.strike1.to_numpy(float), e.dip1.to_numpy(float), e.rake1.to_numpy(float), g.sstr[k].to_numpy(), g.dip[k].to_numpy())
kd = M.kind(M.plunges(e.strike1.to_numpy(float), e.dip1.to_numpy(float), e.rake1.to_numpy(float)), False)[0]
w0 = C.classify(g, mech=False)[0].a_interface.to_numpy()[k]
d = g.d.to_numpy()[k]
why = np.select([m <= 1, (sw <= TOL[0]) & (tw <= TOL[1]), (sw > TOL[0]) & (tw <= TOL[1]), (sw <= TOL[0]) & (tw > TOL[1])],
                ["passes (m <= 1)", "each within its tolerance, together not", "plane off (> 20 deg)", "slip off (> 45 deg)"], "plane and slip off")
E = pd.DataFrame({"event_id": e.event_id, "time": e.time, "lon": e.lon, "lat": e.lat, "mw": e.mw, "depth": e.depth, "d": d, "top": g.top[k],
                  "slab_strike": g.sstr[k], "slab_dip": g.dip[k], "strike1": e.strike1, "dip1": e.dip1, "rake1": e.rake1,
                  "strike2": e.strike2, "dip2": e.dip2, "rake2": e.rake2, "mech_src": e.mech_src, "type": kd, "m": m, "swing": sw,
                  "twist": tw, "P_to_convergence": pa, "why": why, "w_interface_without_mech": w0})
E.round(2).to_csv(K.OUT / "mech_events.csv", index=False)
band = np.abs(d) <= 15
for lab, q in (("all over the shallow slab", np.ones(len(E), bool)), ("in the band, |d| <= 15 km", band)):
    t = E[q].groupby("why").agg(events=("m", "size"), interface_weight_without_mech=("w_interface_without_mech", "sum"))
    t["share"] = t.events / t.events.sum()
    print(f"\n{lab}: {q.sum()} events")
    print(t.round(2).to_string())
print("\nin the band, type of the events left out:")
print(pd.crosstab(E.why[band], E.type[band]).to_string())
r = E[band & (E.type == "reverse")]
print("\nreverse in the band:", len(r), "passes", int((r.m <= 1).sum()), "| m 1-1.5", int(((r.m > 1) & (r.m <= 1.5)).sum()))
print(r[r.m > 1][["swing", "twist", "P_to_convergence"]].describe(percentiles=[.25, .5, .75]).round(1).to_string())
