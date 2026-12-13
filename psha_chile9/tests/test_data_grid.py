import numpy as np
from shapely.geometry import box

from psha9.data_processing.build import grid


def test_grid_centres_and_boundary():
    g = grid(box(-70.0, -30.0, -69.5, -29.5), 0.1)
    assert len(g) == 36
    assert np.allclose(g.lon * 10, np.round(g.lon * 10)) and np.allclose(g.lat * 10, np.round(g.lat * 10))
    assert ((g.lon == -70.0) & (g.lat == -30.0)).any()


def test_grid_outside_excluded():
    g = grid(box(-70.05, -30.05, -69.95, -29.95), 0.1)
    assert len(g) == 1 and g.lon.iloc[0] == -70.0 and g.lat.iloc[0] == -30.0


def test_grid_boundary_row_with_float_noise():
    for d in (1e-11, -1e-11):
        g = grid(box(-70.05, -30.05, -69.95, -15.5 + d), 0.1)
        assert np.isclose(g.lat.max(), -15.5)
    g = grid(box(-70.05, -30.05, -69.95, -15.5 - 1e-4), 0.1)
    assert np.isclose(g.lat.max(), -15.6)


def test_data_builds_the_antarctic_plane_of_the_classes():
    import json
    import yaml
    from psha9.data_processing.build import CFG, ROOT, plane, trench
    d = yaml.safe_load(CFG.read_text())
    a = d["interface"]["antarctic"]
    c = yaml.safe_load((ROOT / "config" / "catalog.yaml").read_text())["classify"]["interface"]["antarctic"]
    p = c["plane"]
    assert (a["name"], a["lat_north"], a["dip"], a["z0"], a["top"], a["bottom"]) == (c["name"], -46.2, 15.0, 5.0, 5.0, 50.0)
    assert (a["lat_north"], a["dip"], a["z0"], a["bottom"]) == (p["lat_north"], p["dip"], p["z0"], p["bottom"])
    xy = trench(json.loads((ROOT / d["inputs"]["pb2002"]).read_text()), a["name"], a["lat_north"], a["step"])
    e = plane(xy, a["dip"], a["z0"], a["top"], a["bottom"], a["n"])
    # as STATS builds it from the settings of the classes (stats.geodetic.plane)
    s = plane(trench(json.loads((ROOT / d["inputs"]["pb2002"]).read_text()), a["name"], p["lat_north"], a["step"]),
              p["dip"], p["z0"], p["z0"], p["bottom"], a["n"])
    assert np.array_equal(e, s) and e.shape[0] == a["n"]
    assert np.isclose(e[0, :, 1].max(), -46.2) and np.allclose(e[0, :, :2], xy) and np.allclose(e[0, :, 2], 5.0)
    assert np.allclose(e[-1, :, 2], 50.0)
    i = len(xy) // 2
    la, lo = np.radians(e[[0, -1], i, 1]), np.radians(e[[0, -1], i, 0])
    w = 2 * 6371.0 * np.arcsin(np.sqrt(np.sin((la[1] - la[0]) / 2) ** 2 + np.cos(la[0]) * np.cos(la[1]) * np.sin((lo[1] - lo[0]) / 2) ** 2))
    assert abs(w - 45.0 / np.tan(np.radians(15.0))) < 0.5
