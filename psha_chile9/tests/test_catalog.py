import numpy as np

from psha9.catalog import magnitude as G


def test_dither_in_bin_and_fixed_per_event():
    x = np.round(np.arange(4.0, 6.0, 0.1), 1)
    ids = np.array([f"cl{i}" for i in range(len(x))])
    d = G.dither(x, "ISC mb", ids)
    assert np.all(np.abs(d - x) <= 0.05) and np.ptp(d - x) > 0.05
    assert np.allclose(G.dither(x[5:], "ISC mb", ids[5:]), d[5:])
    assert np.allclose(G.dither(np.array([4.234]), "ISC mb", ids[:1]), 4.234)


def test_inverse_fit_recovers_line():
    rng = np.random.default_rng(0)
    y = rng.uniform(4.0, 6.5, 20000)
    x = 0.5 + 0.9 * y + rng.normal(0, 0.2, len(y))
    yo = y + rng.normal(0, 0.1, len(y))
    f = G.fit_inv(yo, x, 0.1)
    mw = G.conv(f, np.array([4.6, 5.9]))[0]
    assert np.allclose(mw, (np.array([4.6, 5.9]) - 0.5) / 0.9, atol=0.03)


def test_unknown_depth_takes_the_all_depth_relation():
    rng = np.random.default_rng(1)
    y = rng.uniform(4.0, 6.5, 6000)
    z = np.where(np.arange(len(y)) % 2, 20.0, 100.0)
    x = np.where(z > 50, 0.3, 0.0) + y + rng.normal(0, 0.15, len(y))
    f = G.fit_scale("test", x, y, np.full(len(y), 2000.0), z, 0.1, cand=[("linear", "depth")], boot=0)
    mw, _, g, _ = G.convert(f, np.array([5.0, 5.0, 5.0]), np.array([20.0, 100.0, np.nan]), np.full(3, 2000.0))
    assert list(g) == ["shallow", "deep", "no depth"]
    assert mw[1] < mw[2] < mw[0]


def test_added_event_from_overrides():
    import pandas as pd
    from psha9.catalog.build import added
    cols = ["event_id", "property", "old_value", "new_value", "sigma", "reference", "page", "reason", "status"]
    rows = [["cl1", "exists", "", "true", "", "", "", "", "accepted"], ["cl1", "time", "", "1768-01-01T00:00:00.000", "", "", "", "", "accepted"],
            ["cl1", "lat", "", "-20.48", "", "", "", "", "accepted"], ["cl1", "lon", "", "-69.33", "", "", "", "", "accepted"],
            ["cl1", "mw", "", "7.7", "0.5", "", "", "", "accepted"], ["cl1", "class_hint", "", "in-slab", "", "", "", "", "accepted"],
            ["cl2", "exists", "", "true", "", "", "", "", "proposed"], ["cl0", "exists", "", "true", "", "", "", "", "accepted"]]
    o = pd.DataFrame(rows, columns=cols)
    cat = pd.DataFrame({"event_id": ["cl0"], "time": ["2000"], "lon": [0.0], "lat": [0.0], "mw": [5.0], "mw_sigma": [0.1],
                        "a6_class_hint": [None], "depth": [10.0]})
    n = added(o, cat)
    assert list(n.event_id) == ["cl1"]
    r = n.iloc[0]
    assert (r.lat, r.lon, r.mw, r.mw_sigma, r.a6_class_hint) == (-20.48, -69.33, 7.7, 0.5, "in-slab") and pd.isna(r.depth)


def test_old_neic_codes_take_the_neic_mb_relation():
    import re
    import pandas as pd
    assert G.C["via"] == {"NEIS mb": "NEIC mb", "USCGS mb": "NEIC mb"}
    assert (G.scale("isc", "USCGS", "mb"), G.scale("isc", "NEIS", "mb")) == ("USCGS mb", "NEIS mb")
    p = G.C["priority"]
    assert p.index("ISC mb") < p.index("NEIC mb") < p.index("NEIS mb") < p.index("USCGS mb") < p.index("SJA ML")
    # no fit: the regular expression of the fitted scales does not take them
    assert not re.match(G.C["proxy"], "NEIS mb") and not re.match(G.C["proxy"], "USCGS mb") and re.match(G.C["proxy"], "NEIC mb")
    rng = np.random.default_rng(2)
    n = 400
    y = rng.uniform(4.0, 6.5, n)
    ids = [f"e{i}" for i in range(n)]
    M = pd.DataFrame({"event_id": ids + ["old1", "old2", "old3", "old3"], "scale": ["NEIC mb"] * n + ["USCGS mb", "NEIS mb", "NEIC mb", "NEIS mb"],
                      "mag": list(np.round(0.4 + 0.9 * y + rng.normal(0, 0.15, n), 1)) + [5.1, 5.1, 5.1, 4.0]})
    R = pd.DataFrame({"y": y, "sig": 0.1, "fit": True, "scale": "GCMT Mw"}, index=ids)
    e = pd.DataFrame({"event_id": ids + ["old1", "old2", "old3"], "yr": [2000.0] * n + [1967.0, 1971.0, 1972.0], "z": 30.0})
    F = G.relations(M, R, e, boot=0)
    assert F["USCGS mb"]["via"] == F["NEIS mb"]["via"] == "NEIC mb" and F["NEIC mb"]["parts"] is F["NEIS mb"]["parts"]
    assert sum(f["n"] for q, f in F["NEIC mb"]["parts"].items() if q != "no depth") == n
    P = G.proxies(e, M, F, [s for s in p if s in F])
    a, b, c = (P[s].raw.iloc[n + i] for i, s in enumerate(["USCGS mb", "NEIS mb", "NEIC mb"]))
    assert np.isclose(a, b) and np.isclose(a, c) and abs(a - (5.1 - 0.4) / 0.9) < 0.1 and P["USCGS mb"].rel.iloc[n].startswith("NEIC mb")
    t = G.rel_table(F)
    assert set(t.via[t.relation_id.str.startswith(("NEIS", "USCGS"))]) == {"NEIC mb"}


def test_moved_records(tmp_path):
    import pandas as pd
    import pytest
    from psha9.catalog.match import moved
    L = pd.DataFrame({"event_id": ["a", "a", "a", "b", "c", "c", "c"], "src": ["potin", "isc", "isc", "isc", "potin", "isc", "rm2018"],
                      "src_id": ["1", "10", "10", "20", "2", "30", "X"], "origin_id": ["1", "100", "101", "200", "2", "300", "X"],
                      "rule": ["ref", "window", "window", "ref", "ref", "window", "rm18"], "dt": [0.0, 25.0, 26.0, 0.0, 0.0, 5.0, None]})
    cols = ["src", "src_id", "into", "reference", "reason", "status"]
    f = tmp_path / "moves.csv"
    pd.DataFrame([["potin", "1", "b", "", "", "accepted"], ["potin", "2", "a", "", "", "proposed"]], columns=cols).to_csv(f, index=False)
    M, mv = moved(L, f)
    r = M[(M.src == "potin") & (M.src_id == "1")].iloc[0]
    assert (r.event_id, r.rule) == ("b", "moved") and pd.isna(r["dt"])
    assert list(M[M.src_id == "2"].event_id) == ["c"] and len(M) == len(L)
    assert list(M[M.src == "isc"].event_id) == ["a", "a", "b", "c"] and list(M[M.src == "isc"]["dt"]) == [25.0, 26.0, 0.0, 5.0]
    assert mv.values.tolist() == [["potin", "1", "a", "b", "moved"]]
    # the event has a record of the source: the moved record is left out, its other records stay
    pd.DataFrame([["potin", "1", "c", "", "", "accepted"]], columns=cols).to_csv(f, index=False)
    M, mv = moved(L, f)
    assert not ((M.src == "potin") & (M.src_id == "1")).any() and len(M) == len(L) - 1 and mv.done[0].startswith("left out")
    assert set(M.event_id[M.src == "isc"]) == {"a", "b", "c"}
    # a row that names no record, a row that names no event, a move that empties an event
    for row in (["potin", "9", "b"], ["potin", "1", "z"], ["isc", "20", "a"]):
        pd.DataFrame([row + ["", "", "accepted"]], columns=cols).to_csv(f, index=False)
        with pytest.raises(SystemExit):
            moved(L, f)


def test_depth_override_without_value_leaves_no_depth(tmp_path, monkeypatch):
    import pandas as pd
    from psha9.catalog import build as B
    cols = ["event_id", "property", "old_value", "new_value", "sigma", "reference", "page", "reason", "status"]
    f = tmp_path / "ov.csv"
    pd.DataFrame([["cl1", "depth", "25", "", "", "", "", "", "accepted"], ["cl2", "depth", "80", "60", "20", "", "", "", "accepted"]],
                 columns=cols).to_csv(f, index=False)
    monkeypatch.setitem(B.CFG["inputs"], "overrides", str(f))
    d = pd.DataFrame({"event_id": ["cl1", "cl2", "cl3"], "depth": [25.0, 80.0, 30.0], "depth_sigma": [20.0, 5.0, 5.0],
                      "depth_kind": ["low quality", "measured", "measured"], "depth_src": ["iscgem"] * 3, "depth_src_id": ["1", "2", "3"],
                      "depth_sigma_kind": ["low quality", "reported", "reported"], "loc_flags": ["x", "", ""]})
    o, rows = B.overrides(d, ["depth"], "loc_flags")
    a, b, c = (o.iloc[i] for i in range(3))
    assert pd.isna(a.depth) and pd.isna(a.depth_sigma) and a.depth_kind == "unknown" and pd.isna(a.depth_src) and a.loc_flags == "x;a6_depth"
    assert (b.depth, b.depth_sigma, b.depth_kind, b.depth_src, b.depth_sigma_kind) == (60.0, 20.0, "measured", "a6", "literature")
    assert (c.depth, c.depth_kind, c.depth_src) == (30.0, "measured", "iscgem") and len(rows) == 2
