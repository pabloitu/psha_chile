"""Trial, not used: linearized (formal) hypocentre covariance of each Potin event (Flinn 1965; the standard
single-event error of linearized locators, which Pavlis 1986 shows to underestimate the true error, cited in
sippl_2018 p. 5). Partial derivatives from the published ray azimuth and take-off angle of each pick and the P or S
velocity at the hypocentre in the Potin model of the event's window:
    dT/dt0 = 1, dT/dx = -sin(i) sin(az) / v, dT/dy = -sin(i) cos(az) / v, dT/dz = cos(i) / v  (z down, i from up).
Weights 1 / sigma_pick^2. Two scalings: a priori (pick errors as given) and a posteriori (times the normalized RMS^2)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from prep import ARR, NLL, windows, xy  # noqa: E402

W = windows()


def grid(k, ph):
    w = W[k]
    return np.fromfile(f"{w['root']}.{ph}.mod.buf", dtype="<f4").reshape(w["nx"], w["ny"], w["nz"])


def main():
    p = pd.read_csv(NLL / "potin_events.csv")
    G = {(k, ph): grid(k, ph) for k in W for ph in "PS"}
    out, e, rows = [], None, []
    picks = []
    for l in open(ARR):
        s = l.rstrip("\n")
        if not s.strip():
            continue
        if "#" in s and s[:6].strip().isdigit():
            if picks:
                rows.append(picks)
            picks = []
        else:
            q = s.split()
            picks.append((q[3][0], float(q[1]), float(q[2]), float(q[-2])))
    rows.append(picks)
    for r, pk in zip(p.itertuples(), rows):
        if not isinstance(r.window, str):
            out.append((r.i, np.nan, np.nan, np.nan, np.nan))
            continue
        w = W[r.window]
        x, y = xy(w, r.lon, r.lat)
        ix, iy, iz = (int(round((a - b) / w["d"])) for a, b in ((x, w["x0"]), (y, w["y0"]), (r.z, w["z0"])))
        v = {ph: w["d"] / G[(r.window, ph)][ix, iy, iz] for ph in "PS"}
        a = np.array([[1.0, -np.sin(np.radians(i)) * np.sin(np.radians(az)) / v[ph], -np.sin(np.radians(i)) * np.cos(np.radians(az)) / v[ph],
                       np.cos(np.radians(i)) / v[ph]] for ph, az, i, sg in pk])
        wt = np.array([1 / sg ** 2 for *_, sg in pk])
        try:
            c = np.linalg.inv(a.T @ (a * wt[:, None]))
        except np.linalg.LinAlgError:
            out.append((r.i, np.nan, np.nan, v["P"], len(pk)))
            continue
        out.append((r.i, np.sqrt(c[3, 3]), np.sqrt(c[3, 3]) * max(r.rmsn, 0), v["P"], len(pk)))
    o = pd.DataFrame(out, columns=["i", "sz_prior", "sz_post", "vp_src", "n"])
    o.to_csv(NLL / "linear_errors.csv", index=False)
    print(o.describe(percentiles=[0.1, 0.5, 0.9]).round(2).to_string())


if __name__ == "__main__":
    main()
