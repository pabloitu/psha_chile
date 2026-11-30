import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from psha9.common import plots as P
from psha9.common.plots import colors as C
from psha9.common.plots import maps as M


def test_every_palette_is_registered_both_ways():
    n = [f"pp.{k}" for g in C.GROUPS for k in C.DATA[g]]
    assert "pp.pt_sea" in n and all(k in matplotlib.colormaps and k + "_r" in matplotlib.colormaps for k in n)
    assert C.source("pp.thermal_r").startswith("Thyng")


def test_depth_classes_and_unknown_depth():
    c = C.depth_color([5, 20, 45, 650, np.nan])
    d = C.depth_colors()
    assert len(d) == len(C.DEPTH_EDGES) - 1
    assert c.tolist() == [d[0], d[1], d[2], d[-1], C.NODATA]


def test_size_grows_by_magnitude_and_halves_split_the_height():
    assert np.isclose(M.size(5.0) / M.size(4.0), M.MAP["grow"]) and M.size(4.5) == 2.0 and M.size(np.nan) == M.size(3.0)
    (n, a), (s, b) = M.halves()
    assert n == "north" and a[3] == M.EXTENT[3] and b[2] == M.EXTENT[2] and a[2] == b[3]
    y = M.PROJ.transform_points(M.PC, np.full(3, M.EXTENT[0]), np.array([b[2], a[2], a[3]]))[:, 1]
    assert np.isclose(y[1] - y[0], y[2] - y[1])


def ball(sdr):
    fig, ax = plt.subplots()
    M.beach(ax, 0.0, 0.0, 2.0, sdr, "red", alpha=1.0, n=101)
    im = ax.get_images()[0].get_array()
    plt.close(fig)
    return lambda e, n: im[int(round((n + 1) / 2 * 100)), int(round((e + 1) / 2 * 100)), :3].tolist()


def test_beach_ball_quadrants():
    red, white = [1.0, 0.0, 0.0], [1.0, 1.0, 1.0]
    thrust = ball((0, 45, 90))
    assert thrust(0, 0) == red and thrust(0.95, 0) == white and thrust(-0.95, 0) == white
    normal = ball((0, 45, -90))
    assert normal(0, 0) == white and normal(0.95, 0) == red
    # right-lateral on a north-striking vertical plane: T axis to the north-west and south-east
    dextral = ball((0, 90, 180))
    assert dextral(-0.6, 0.6) == red and dextral(0.6, -0.6) == red and dextral(0.6, 0.6) == white


def test_class_names_have_no_code_names():
    assert all("_" not in v for v in P.CLASS_NAME.values()) and set(P.FAMILY) == {"interface", "in-slab", "crustal", "outer rise"}
