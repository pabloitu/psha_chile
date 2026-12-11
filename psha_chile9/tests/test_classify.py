import numpy as np

from psha9.catalog import classify as C


def test_scores_by_depth():
    z, s, top = np.array([30.0, 5.0, 90.0]), np.full(3, 5.0), np.full(3, 30.0)
    q = C.by_depth(z, s, top, 15.0, 0.0, np.ones(3))
    assert np.allclose(q.sum(1), 1) and (q >= 0).all()
    assert q.argmax(1).tolist() == [0, 2, 1]
    assert C.by_depth(z[:1], s[:1], top[:1], 15.0, 0.0, np.zeros(1))[0, 0] == 0


def test_band_offset_moves_the_band():
    z, s, top = np.array([52.0]), np.array([1.0]), np.array([30.0])
    assert C.by_depth(z, s, top, 5.0, 0.0, np.ones(1))[0, 0] < 0.01
    assert C.by_depth(z, s, top, 5.0, 20.0, np.ones(1))[0, 0] > 0.9


def test_interface_mechanism_has_no_misfit():
    ss, sd = np.array([10.0, 350.0]), np.array([20.0, 15.0])
    n = C.nu(ss, sd, 90.0)[0]
    h = np.array([np.cos(np.radians(C.SI["az"])), np.sin(np.radians(C.SI["az"])), 0.0])
    v = h - (h * n).sum(-1, keepdims=True) * n
    # rake of the convergence direction on the slab plane
    k = np.degrees(np.arctan2(-v[:, 2] / np.sin(np.radians(sd)), v[:, 0] * np.cos(np.radians(ss)) + v[:, 1] * np.sin(np.radians(ss))))
    assert np.allclose(C.skew(ss, sd, k, ss, sd), 0, atol=1e-4)
    assert (C.skew(ss, sd, k - 180, ss, sd) > 1).all()


def test_lift_keeps_the_sum():
    q = C.lift(np.array([[0.2, 0.5, 0.3]]), np.array([True]), 3.9)
    assert np.isclose(q.sum(), 1) and q[0, 0] > 0.2 and np.isclose(q[0, 1] / q[0, 2], 5 / 3)


def test_west_of_the_edge():
    assert C.west_of_edge([-80.0, -70.0], [-30.0, -30.0]).tolist() == [True, False]


def test_reverse_type():
    s, d, k = np.array([5.0, 5.0, 5.0, 185.0]), np.array([20.0, 20.0, 90.0, 70.0]), np.array([90.0, -90.0, 180.0, 90.0])
    assert C.reverse(s, d, k).tolist() == [True, False, False, True]
    # oblique thrust 5/60/140: T plunges 48 degrees, the largest of the three axes, below Frohlich's 50
    s, d, k = np.array([5.0, 5.0]), np.array([20.0, 60.0]), np.array([90.0, 140.0])
    assert C.reverse(s, d, k, False).tolist() == [True, True] and C.reverse(s, d, k, True).tolist() == [True, False]


def test_sharp_crustal_boundary():
    z, s, top = np.array([25.0, 35.0]), np.full(2, 0.5), np.full(2, 30.0)
    C.SC["diff"], old = [0.0, 0.0], C.SC["diff"]
    q = C.by_depth(z, s, top, 15.0, 0.0, np.zeros(2))
    C.SC["diff"] = old
    assert np.isfinite(q).all() and q[0, 2] > 0.99 and q[1, 1] > 0.99


def test_no_moho_fade():
    z, s, top = np.array([45.0, 58.0]), np.full(2, 0.5), np.full(2, 55.0)
    C.SC["diff"], old = [0.0, 0.0], C.SC["diff"]
    q = C.by_depth(z, s, top, 15.0, 0.0, np.zeros(2))
    C.SC["diff"] = old
    assert q[0, 2] > 0.99 and q[1, 1] > 0.99


def test_great_event_without_depth_takes_the_shares():
    import pandas as pd
    n = 40
    g = pd.DataFrame({"z": np.r_[np.nan, np.full(n - 1, 110.0)], "sig": np.r_[np.nan, np.full(n - 1, 5.0)],
                      "known": np.r_[False, np.ones(n - 1, bool)], "top": 119.0, "mw": np.r_[8.1, np.full(n - 1, 5.0)],
                      "sea": False, "an": False, "em": np.nan, "reverse": False, "nonquake": False, "hint": None,
                      "in_box": True, "yr": 2000, "nrej": 0, "zrej": np.nan, "zone": "forearc", "lat": -16.6})
    out, _ = C.classify(g)
    assert out.rule.iloc[0] == "nodepth_share" and out.w_interface.iloc[0] == 0 and out.w_inslab.iloc[0] > 0.99 and not out.equal_split.any()
    # over a slab top with no classified event in its range: no share, equal parts among the three classes, flagged
    g.loc[0, "top"] = 30.0
    out, _ = C.classify(g)
    assert out.equal_split.tolist() == [True] + [False] * (n - 1) and np.allclose(out.iloc[0, :3], 1 / 3, atol=1e-4)
