"""Interface geometry: complex-fault edges on the Slab2 top from the western edge to the source bottom, the margin
cut into the seven segments by the limit lines of DATA, and the Antarctic plane of DATA.

Ported from psha_chile8 model/interface/if_geom.py (edges per Slab2 row, areas). Two changes: the top edge follows the
western edge of DATA (D-CLS-08), and the segments are cut by the limit lines drawn perpendicular to the trench
(D-IF-03), not at latitudes, so neighbouring pieces share their crossing nodes. Edges run south to north, so the
surface dips to the right (east) of each edge, as OpenQuake asks.
"""
import json

import numpy as np
import pandas as pd
import shapely

R = 6371.0


def load_slab(f):
    """Slab2 grid as lon (-180..180), lat, depth (km, positive down)."""
    d = pd.read_csv(f, header=None, names=["lon", "lat", "z"]).dropna()
    d["lon"] = np.where(d.lon > 180, d.lon - 360, d.lon)
    d["z"] = -d.z
    return d.reset_index(drop=True)


def lon_at(lon, z, zz):
    """Longitude of the first crossing of depth zz along a row (west to east), None if the row does not reach it."""
    for i in range(len(z) - 1):
        a, b = z[i], z[i + 1]
        if min(a, b) <= zz <= max(a, b):
            return float(lon[i]) if a == b else float(lon[i] + (zz - a) / (b - a) * (lon[i + 1] - lon[i]))
    return None


def edges(d, edge, lat0, lat1, zbot, step=0.25, n=9, zmin=20.0):
    """
    Edges from the western edge to zbot, one node per row of the Slab2 grid every `step` degrees of latitude.

    On each row the top node is the western edge (lon from `edge`, the slab depth there) and the others sit at n - 1
    depths evenly spaced down to min(zbot, deepest slab of the row), at the longitude where the slab top reaches them.
    Rows whose slab does not reach zmin are skipped.

    Returns
    -------
    ndarray (n, nrow, 3)
        lon, lat, depth; edge 0 is the top, rows south to north.
    """
    d = d[d.lat.between(lat0, lat1)]
    lats = np.sort(d.lat.unique())
    keep = [lats[0]]
    for la in lats[1:]:
        if la - keep[-1] >= step - 1e-6:
            keep.append(la)
    el = edge.sort_values("lat")
    rows = []
    for la in keep:
        g = d[d.lat == la].sort_values("lon")
        lon, z = g.lon.to_numpy(), g.z.to_numpy()
        if len(lon) < 2 or z.max() < zmin:
            continue
        x0 = float(np.interp(la, el.lat, el.lon))
        z0 = float(np.interp(x0, lon, z))
        k = lon > x0
        lon, z = np.r_[x0, lon[k]], np.r_[z0, z[k]]
        zz = np.linspace(z0, min(zbot, z.max()), n)
        x = [lon_at(lon, z, q) for q in zz]
        if None not in x:
            rows.append([(xi, la, q) for xi, q in zip(x, zz)])
    return np.transpose(np.array(rows), (1, 0, 2))


def limits(f, ext=1.0):
    """The limit lines of DATA, south to north, each extended by ext degrees at both ends."""
    out = []
    for x in sorted(json.loads(f.read_text())["features"], key=lambda q: q["properties"]["lat"]):
        c = np.array(x["geometry"]["coordinates"], float)[:, :2]
        u, v = c[1] - c[0], c[-1] - c[-2]
        c = np.vstack([c[0] - ext * u / np.hypot(*u), c, c[-1] + ext * v / np.hypot(*v)])
        out.append(shapely.LineString(c))
    return out


def cut(e, south, north):
    """Edges between two limit lines (None: the end of the edge), the crossing nodes interpolated along each edge, so
    neighbouring pieces share them. Returns a list of edges (their node counts may differ)."""
    out = []
    for ed in e:
        p = shapely.LineString(ed[:, :2])
        s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(ed[:, :2], axis=0).T))]
        q = []
        for line, end in ((south, 0.0), (north, s[-1])):
            x = None if line is None else p.intersection(line)
            q.append(end if x is None or x.is_empty else min(p.project(g) for g in getattr(x, "geoms", [x])))
        k = (s > q[0] + 1e-9) & (s < q[1] - 1e-9)
        at = lambda t: np.array([np.interp(t, s, ed[:, i]) for i in range(3)])
        out.append(np.vstack([at(q[0]), ed[k], at(q[1])]))
    return out


def resample(ed, m=200):
    s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(ed[:, :2], axis=0).T))]
    t = np.linspace(0.0, s[-1], m)
    return np.stack([np.interp(t, s, ed[:, i]) for i in range(3)], -1)


def xyz(p):
    lon, lat, r = np.radians(p[..., 0]), np.radians(p[..., 1]), R - p[..., 2]
    return np.stack([r * np.cos(lat) * np.cos(lon), r * np.cos(lat) * np.sin(lon), r * np.sin(lat)], -1)


def area(e, m=200):
    """Area (km2) of the surface between consecutive edges, two triangles per cell in Earth-centred coordinates; each
    edge resampled to m nodes, so edges of different node counts can be paired."""
    e = [resample(np.asarray(ed), m) for ed in e]
    a = 0.0
    for e1, e2 in zip(e[:-1], e[1:]):
        p, q = xyz(e1), xyz(e2)
        u = np.cross(p[1:] - p[:-1], q[:-1] - p[:-1])
        v = np.cross(p[1:] - q[:-1], q[1:] - q[:-1])
        a += 0.5 * (np.linalg.norm(u, axis=1).sum() + np.linalg.norm(v, axis=1).sum())
    return a


def antarctic(f):
    """Edges of the Antarctic plane of DATA (`edge`, lon, lat, depth), each south to north."""
    d = pd.read_csv(f)
    return [g.sort_values("lat")[["lon", "lat", "depth"]].to_numpy() for _, g in d.groupby("edge")]


def depth_on_slab(d, e):
    """Slab2 depth at the nodes of an edge list (nearest grid node), to check that the edges lie on the slab top."""
    from scipy.spatial import cKDTree
    t = cKDTree(d[["lon", "lat"]].to_numpy())
    p = np.vstack(e)
    _, i = t.query(p[:, :2])
    return d.z.to_numpy()[i] - p[:, 2]
