"""Per-fault slip rates of the existing Liquiñe–Ofqui BEM scenarios (bem_learning, Sep 2026) on the 70 faults of
database A in the region (PLAN, "BEM tryout"). No new BEM run: the solved meshes as exported.

Run with the bem_oq env (pyvista, cutde, geopandas):
    /data/miniforge3/envs/bem_oq/bin/python trials/bem_rates/bem_rates.py
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyvista as pv
import h5py
import shapefile
from cutde.geometry import compute_efcs_to_tdcs_rotations
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point

E = Path("/data/PyCharmProjects/bem_learning/examples")
R = Path(__file__).resolve().parents[2]
OUT = R / "data/raw/faults/bem"
TR = R / "trials/bem_rates"
UTM = "EPSG:32718"
LAT_S = -45.0

SC = {
    "z15": dict(vtu=E / "lofs/lofs_horiz_ss_lofs.vtu", h5=E / "lofs/lofs_horiz_ss.hdf5"),
    "z15_coarse": dict(vtu=E / "lofs/lofs_horiz_ss_lofs_midres.vtu", h5=E / "lofs/lofs_horiz_ss.hdf5"),
    "z15_fric3": dict(vtu=E / "lofs/lofs_friction.vtu", h5=E / "lofs/lofs_horiz_ss.hdf5", scale="scale_tau3"),
    "z10": dict(vtu=E / "lofs_2/model_lofs.vtu", h5=E / "lofs_2/model.hdf5"),
    "backslip": dict(vtu=E / "lofs/chile_backslip_surf.vtu", h5=None),
    "kin": dict(vtu=E / "lofs_3/kin_lofs.vtu", h5=None),
    "kin_a15": dict(vtu=E / "lofs_3/kin_a15_lofs.vtu", h5=None),
    "kin_fm_free": dict(vtu=E / "lofs_3/kin_fm_free_lofs.vtu", h5=None),
    "kin_fm_plate": dict(vtu=E / "lofs_3/kin_fm_plate_lofs.vtu", h5=None),
    "kin_fm_r50_free": dict(vtu=E / "lofs_3/kin_fm_r50_free_lofs.vtu", h5=None),
    "kin_fm_r50_plate": dict(vtu=E / "lofs_3/kin_fm_r50_plate_lofs.vtu", h5=None),
    "kin_fm_rslab_free": dict(vtu=E / "lofs_3/kin_fm_rslab_free_lofs.vtu", h5=None),
    "kin_fm_rslab_plate": dict(vtu=E / "lofs_3/kin_fm_rslab_plate_lofs.vtu", h5=None),
}

# the 70 faults: database A, the Liquiñe–Ofqui system and the other arc faults south of lofs_lat (cr-20 tables)
T = R / "runs/crustal/cr-20/tables"
fs = pd.read_csv(T / "fault_sources.csv").query("db == 'A'").drop_duplicates("fid")
mf = pd.read_csv(T / "mf_lofs_faults.csv")
ids = set(fs[(fs.cls == "arc") & (fs.lat < -38.0)].fid) | set(mf.fid)
A = gpd.read_file(R / "data/raw/faults/faults_A_2026-11-22.shp")
A = A[A.fid.isin(ids)].set_crs(4326, allow_override=True).reset_index(drop=True)
assert len(A) == 70
Au = A.to_crs(UTM)
A["lat"] = A.geometry.centroid.y
seg = [np.diff(np.asarray(g.coords)[:, :2], axis=0) for g in Au.geometry]
A["strike"] = [np.degrees(np.arctan2(*np.c_[np.sum(np.hypot(*s.T) * np.sin(2 * np.arctan2(*s.T))),
                                            np.sum(np.hypot(*s.T) * np.cos(2 * np.arctan2(*s.T)))][0])) / 2 % 180
               for s in seg]
A["L"] = Au.length / 1e3
A["up_az"] = np.where(A.dip_dir.notna(), A.dip_dir, (A.strike + 90) % 360)

# BEM traces, for the untagged backslip mesh
r = shapefile.Reader(str(E / "lofs/lofs"))
nm = [f[0] for f in r.fields[1:]]
B = gpd.GeoDataFrame({"tag": [str(x[nm.index("id_seg")]).strip() for x in r.records()]},
                     geometry=[LineString(s.points) for s in r.shapes()], crs=4326).to_crs(UTM)


def tag_nearest(xy):
    d = np.array([[g.distance(Point(p)) for g in B.geometry] for p in xy])
    return B.tag.to_numpy()[d.argmin(1)], d.min(1)


# per-scenario reduction
cut = {}
k_sign = None
rows, chk = {}, []
for lab, sc in SC.items():
    m = pv.read(sc["vtu"])
    tri = np.ascontiguousarray(m.points[m.cells_dict[5]], dtype=float)
    slip = np.asarray(m.cell_data["slip"], dtype=float)
    if "tag" in m.cell_data:
        tag = np.asarray(m.cell_data["tag"], dtype=str)
        keep = np.ones(len(tag), bool)
    else:
        keep = (np.asarray(m.cell_data["bc_type"]) == [1, 1, 0]).all(1)
        tag = np.full(len(slip), "slab", dtype="<U12")
        tag[keep], dd = tag_nearest(tri[keep].mean(1)[:, :2])
        chk.append((lab, "nearest-trace distance km, max", dd.max() / 1e3))
    tri, slip, tag = tri[keep], slip[keep], np.char.split(tag[keep].astype(str), "_").tolist()
    tag = np.array([t[0] for t in tag])
    if "scale" in sc:
        slip = slip * np.asarray(m.cell_data[sc["scale"]])[keep][:, None]
    rot = compute_efcs_to_tdcs_rotations(tri)
    s, d, n = rot[:, 0], rot[:, 1], rot[:, 2]
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    tau = None
    if sc["h5"] is not None:
        with h5py.File(sc["h5"]) as h:
            x = h["rems"][:]
        sig = np.array([[x[0], x[3], x[4]], [x[3], x[1], x[5]], [x[4], x[5], x[2]]])
        t = np.einsum("iab,ib->ia", rot, n @ sig.T)
        tau = np.linalg.norm(t[:, :2], axis=1)
        c = np.sum(area * (slip[:, 0] * t[:, 0] + slip[:, 1] * t[:, 1]))
        agree = np.sum(area * ((slip[:, :2] * t[:, :2]).sum(1) * np.sign(c) > 0)) / area.sum()
        chk.append((lab, "slip along driving shear, area share", agree))
        if k_sign is None:
            k_sign = np.sign(c)
        chk.append((lab, "convention sign", np.sign(c)))
    # relative motion of the +n side, east-north-up; dextral along n x z, vertical up on the reference side
    v = k_sign * (slip[:, :1] * s + slip[:, 1:2] * d)
    rgt = np.cross(n, [0, 0, 1.0])
    rgt /= np.linalg.norm(rgt, axis=1)[:, None]
    dex = (v * rgt).sum(1)
    sdip = np.sqrt(1 - n[:, 2] ** 2)
    up_az = A.set_index("fid").up_az.reindex(tag).to_numpy()
    h = np.c_[np.sin(np.radians(up_az)), np.cos(np.radians(up_az)), np.zeros(len(tag))]
    side = np.sign((n * h).sum(1))
    ds = side * v[:, 2] / sdip
    mag = np.linalg.norm(slip[:, :2], axis=1)
    cen = tri.mean(1)
    df = pd.DataFrame(dict(tag=tag, a=area, dex=dex * area, ds=ds * area, mag=mag * area,
                           tau=(tau if tau is not None else np.nan) * area, y=cen[:, 1], x=cen[:, 0],
                           dip=np.degrees(np.arcsin(sdip)) * area))
    g = df.groupby("tag")
    f = g[["dex", "ds", "mag", "tau", "dip"]].sum().div(g.a.sum(), axis=0)
    f["area"] = g.a.sum() / 1e6
    f["n_tri"] = g.size()
    sgn = np.sign(f.dex.reindex(tag).to_numpy())
    f["flip"] = df.assign(o=(np.sign(dex) != sgn) * area).groupby("tag").o.sum() / g.a.sum()
    f[["dex", "ds", "mag"]] *= 1e3
    f["tau"] /= 1e6
    f["depth"] = -tri[:, :, 2].min() / 1e3
    rows[lab] = f
    # geometry check of the id match: BEM centroids to the DB trace and back
    if lab in ("z15", "z10", "backslip", "kin_a15"):
        top = df.groupby("tag")[["x", "y"]]
        for fid, geo in zip(Au.fid, Au.geometry):
            p = df[df.tag == fid][["x", "y"]].to_numpy()
            if not len(p):
                chk.append((lab, f"{fid} missing", 1.0))
                continue
            d1 = max(geo.distance(Point(q)) for q in p[:: max(1, len(p) // 200)])
            kd = cKDTree(p)
            vx = np.array([geo.interpolate(u).coords[0] for u in np.linspace(0, geo.length, 50)])
            d2 = kd.query(vx)[0].max()
            cut.setdefault(fid, {})[lab] = (d1 / 1e3, d2 / 1e3)

print("\n".join(f"{a:12s} {b:45s} {c:.3f}" for a, b, c in chk))

# tables, one per scenario, a row per database-A id
OUT.mkdir(parents=True, exist_ok=True)
base = A[["fid", "name", "system", "lat", "strike", "dip", "rake", "sr", "L", "up_az"]].copy()
base["system"] = base.system.fillna("")
tabs = {}
for lab, f in rows.items():
    t = base.join(f.rename(columns={"dip": "dip_bem"}), on="fid")
    t["sr_bem"] = t.mag
    t["rake_bem"] = np.degrees(np.arctan2(t.ds, -t.dex))
    t["rel"] = t.sr_bem / (np.sum(t.sr_bem * t.L) / t.L.sum())
    tabs[lab] = t
    o = t.rename(columns={"sr": "sr_A", "dex": "ss", "L": "L_km"})[
        ["fid", "name", "system", "lat", "strike", "dip", "rake", "up_az", "L_km", "sr_A",
         "ss", "ds", "sr_bem", "rake_bem", "rel", "flip", "dip_bem", "n_tri", "area"]]
    o.round(dict(lat=4, strike=1, up_az=1, L_km=2, ss=4, ds=4, sr_bem=4, rake_bem=1, rel=4, flip=3, dip_bem=1,
                 area=2)).to_csv(OUT / f"bem_{lab}_2026-12-02.csv", index=False)

mp = pd.DataFrame([(fid, *cut[fid].get("z15", (np.nan,) * 2), *cut[fid].get("z10", (np.nan,) * 2),
                    *cut[fid].get("backslip", (np.nan,) * 2), *cut[fid].get("kin_a15", (np.nan,) * 2))
                   for fid in A.fid],
                  columns=["fid", "z15_bem_to_A", "z15_A_to_bem", "z10_bem_to_A", "z10_A_to_bem",
                           "backslip_bem_to_A", "backslip_A_to_bem", "kin_a15_bem_to_A", "kin_a15_A_to_bem"])
mp.round(2).to_csv(TR / "mapping_check.csv", index=False)
pd.to_pickle(dict(tabs=tabs, rows=rows), TR / "tabs.pkl")
print(mp.describe().round(2).to_string())
