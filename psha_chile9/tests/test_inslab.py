import numpy as np

from psha9.inslab import build as B
from psha9.inslab import common as C
from psha9.stats import gr as G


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
    lo, hi = C.ab_variant(f, "p05"), C.ab_variant(f, "p95")
    m = lo["mc"]
    n = lambda q: G.n_ge(q, m)
    assert n(lo) < n(f) < n(hi)


def test_tree_and_rows_sum_to_one():
    sets, paths, rows = B.branches()
    assert np.isclose(sum(p["weight"] for p in paths), 1) and len(paths) == np.prod([len(s["options"]) for s in sets.values()])
    for r in rows:
        assert np.isclose(sum(w for _, w in r["branches"]), 1)
