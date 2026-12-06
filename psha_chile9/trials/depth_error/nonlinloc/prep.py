"""Trial, not used: inputs for NonLinLoc (Lomax et al. 2000) from the Potin et al. (2024) picks and 3D models.

Per model window: Grid2Time controls for P and S with the stations inside the grid, and one NLLOC_OBS file with the
events assigned to the window (the window whose centre latitude is closest, among those that contain the event).
Phases P* -> P, S* -> S; pick error = the published uncertainty (GAU)."""
import datetime as dt
import glob
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
TOMO = H / "tomo/chilean_tomography_csn_version_2019-publication_release"
ARR = H / "potin_arrivals/CSN_1982-2020_arrival-times.light_ins"
STA = H / "potin_arrivals/CSN_1982-2020_station_list.csv"
NLL = H / "nll"
C111 = 10000.0 / 90.0


def windows():
    w = {}
    for f in sorted(glob.glob(str(TOMO / "*/*.P.mod.hdr"))):
        a = open(f).read().split()
        nx, ny, nz = map(int, a[:3])
        x0, y0, z0, d = map(float, a[3:7])
        k = Path(f).parent.name
        lat0, lon0 = float(a[a.index("latOrig") + 1]), float(a[a.index("longOrig") + 1])
        w[k] = dict(nx=nx, ny=ny, nz=nz, x0=x0, y0=y0, z0=z0, d=d, lat0=lat0, lon0=lon0, root=f[:-10],
                    lat_c=-(int(k.split("_")[0]) + int(k.split("_")[1])) / 2)
    return w


def xy(w, lon, lat):
    return (lon - w["lon0"]) * C111 * np.cos(np.radians(w["lat0"])), (lat - w["lat0"]) * C111


def inside(w, lon, lat, z=None, m=1):
    x, y = xy(w, lon, lat)
    ok = (x > w["x0"] + m * w["d"]) & (x < w["x0"] + (w["nx"] - 1 - m) * w["d"]) & \
         (y > w["y0"] + m * w["d"]) & (y < w["y0"] + (w["ny"] - 1 - m) * w["d"])
    if z is not None:
        ok &= (z > w["z0"]) & (z < w["z0"] + (w["nz"] - 1 - m) * w["d"])
    return ok


def events():
    ev, cur = [], None
    for l in open(ARR):
        s = l.rstrip("\n")
        if not s.strip():
            continue
        if "#" in s and s[:6].strip().isdigit():
            p = s.split("#")[0].split()
            yy = int(p[0][:2])
            t0 = dt.datetime(1900 + yy if yy > 50 else 2000 + yy, int(p[0][2:4]), int(p[0][4:6]), int(p[1][:2]), int(p[1][2:4]))
            cur = dict(i=len(ev), t0=t0, sec=float(p[2]), lon=float(p[3]), lat=float(p[4]), z=float(p[5]), rms=float(p[6]),
                       rmsn=float(p[7]), picks=[])
            ev.append(cur)
        else:
            q = s.split()
            cur["picks"].append((q[0], q[3], q[4] if len(q) == 7 else "?", float(q[-2]), float(q[-1])))
    return ev


def obs_line(t0, sta, ph, pol, sig, sec):
    t = t0 + dt.timedelta(seconds=sec)
    fm = pol if pol in ("C", "D", "U", "+", "-") else "?"
    return f"{sta:<6s} ?    ?    ? {ph[0]:<6s} {fm} {t:%Y%m%d} {t:%H%M} {t.second + t.microsecond / 1e6:7.4f} GAU {sig:9.2e} -1.00e+00 -1.00e+00 -1.00e+00"


def main():
    W = windows()
    s = pd.read_csv(STA)
    s.columns = ["i", "sta", "lon", "lat", "alt"]
    s["sta"] = s.sta.astype(str)
    ev = events()
    lon, lat, z = (np.array([e[k] for e in ev]) for k in ("lon", "lat", "z"))
    names = list(W)
    ins = np.array([inside(W[k], lon, lat, z, m=2) for k in names])
    dc = np.array([np.abs(lat - W[k]["lat_c"]) for k in names])
    dc[~ins] = np.inf
    win = np.where(np.isfinite(dc.min(axis=0)), dc.argmin(axis=0), -1)
    rows = []
    for j, k in enumerate(names):
        w = W[k]
        d = NLL / k
        for sub in ("time", "loc"):
            (d / sub).mkdir(parents=True, exist_ok=True)
        st = s[inside(w, s.lon.to_numpy(), s.lat.to_numpy())]
        for ph in ("P", "S"):
            g = [f"CONTROL 1 54321", f"TRANS SIMPLE {w['lat0']} {w['lon0']} 0.0",
                 f"GTFILES {w['root']} {d}/time/t {ph}", "GTMODE GRID3D ANGLES_NO", "GT_PLFD 1.0e-3 0"]
            g += [f"GTSRCE {r.sta} LATLON {r.lat:.6f} {r.lon:.6f} 0.0 {r.alt / 1000:.3f}" for r in st.itertuples()]
            (d / f"gt_{ph}.in").write_text("\n".join(g) + "\n")
        ok = set(st.sta)
        n_used, lines, ids = 0, [], []
        for e in (ev[i] for i in np.flatnonzero(win == j)):
            p = [q for q in e["picks"] if q[0] in ok]
            if len(p) < 4:
                continue
            lines.append(f"PUBLIC_ID potin_{e['i']}")
            lines += [obs_line(e["t0"], *q) for q in p]
            lines.append("")
            n_used += 1
            ids.append(e["i"])
        (d / "picks.obs").write_text("\n".join(lines) + "\n")
        rows.append(dict(window=k, stations=len(st), events=int((win == j).sum()), located=n_used))
    pd.DataFrame([dict(i=e["i"], t0=e["t0"] + dt.timedelta(seconds=e["sec"]), lon=e["lon"], lat=e["lat"], z=e["z"], rms=e["rms"],
                       rmsn=e["rmsn"], n=len(e["picks"]), window=names[win[e["i"]]] if win[e["i"]] >= 0 else "")
                  for e in ev]).to_csv(NLL / "potin_events.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print("outside every window:", int((win < 0).sum()))


if __name__ == "__main__":
    main()
