import numpy as np

from psha9.inslab import build as B
from psha9.inslab import common as C
from psha9.stats import gr as G
from psha9.stats.run import pairs


def test_list_holds_the_fit():
    R = C.runs()
    for c in C.CLASSES:
        for sh in ("taper", "trunc"):
            f = C.fit(R, c, sh)
            cc, n = C.mfd(f)
            assert np.isclose(cc[0], C.CFG["grid"]["mmin"]) and np.allclose(np.diff(cc), C.DM)
            assert np.isclose(n.sum(), G.n_ge(f, cc[0]), rtol=1e-9)
            assert np.isclose(cc[-1], f["mmax_bin"] + (C.FT["taper_end"] if sh == "taper" else 0))


def test_ab_branches_bracket_the_fit():
    f = C.fit(C.runs(), "intraslab_intermediate")
    r = f["row"].copy()
    for k, v in pairs(f, r.a, np.array([[r.var_a, r.cov_ab], [r.cov_ab, r.var_b]])).items():
        r[k] = v
    f["row"] = r
    lo, hi = C.ab_variant(f, "p05"), C.ab_variant(f, "p95")
    m = lo["mc"]
    n = lambda q: G.n_ge(q, m)
    assert n(lo) < n(f) < n(hi)


def test_catalogue_rows_have_their_runs():
    assert set(B.M["tornado"]["cat"]) == set(C.CFG["catalogues"])


def test_tree_and_rows_sum_to_one():
    sets, paths, rows = B.branches()
    assert np.isclose(sum(p["weight"] for p in paths), 1) and len(paths) == np.prod([len(s["options"]) for s in sets.values()])
    for r in rows:
        assert np.isclose(sum(w for _, w in r["branches"]), 1)


def test_crop_keeps_the_rate_below_the_cut():
    import pandas as pd
    D = pd.DataFrame(dict(h1=[20.0, 60.0, 30.0], h2=[55.0, 80.0, 40.0], h3=[90.0, 120.0, 45.0], w1=[0.5, 0.2, 0.3],
                          w2=[0.3, 0.3, 0.3], w3=[0.2, 0.5, 0.4], lsd=[150.0] * 3, top=[10.0] * 3, thk=[80.0] * 3))
    o = dict(B.REF, crop="from50")
    h, w, lsd, f = B.hypo(D, o)
    assert np.allclose(f, [0.5, 1.0, 0.0])
    assert np.allclose(w.sum(1), [1, 1, 0]) and (w[h < 50] == 0).all()
    assert np.allclose(w[0], [0, 0.6, 0.4])
    h0, w0, _, f0 = B.hypo(D, dict(B.REF))
    assert np.allclose(f0, 1) and np.allclose(w[1], w0[1])
