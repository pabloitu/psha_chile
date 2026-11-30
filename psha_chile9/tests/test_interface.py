import numpy as np
import pandas as pd
import shapely

from psha9.interface import build as B
from psha9.interface import geom as GE
from psha9.interface import mfd as F


def test_lists_hold_the_fitted_cumulative():
    f = dict(shape="taper", b=1.0, rate=10.0, m_lo=4.95, mmax=8.55, corner=8.3)
    c, n = F.bins(f, 5.0)
    assert abs(c[0] - 5.0) < 1e-9 and abs(n.sum() - 10.0) < 1e-9
    k = int(np.argmin(np.abs(c - 7.0)))
    assert abs(n[k:].sum() - 10.0 * float(F.G.surv(f, 6.95))) < 1e-9
    c, n = F.bins(f, 5.5)
    assert abs(c[0] - 5.5) < 1e-9 and abs(n.sum() - 10.0 * float(F.G.surv(f, 5.45))) < 1e-9


def test_rule_h_list_holds_char_on_the_cap():
    r = pd.Series(dict(b=1.0, rate_mlo=10.0, m_lo=4.95, mmax=9.0, corner=8.5, cap=8.8, char=0.01))
    f = F.rule_h(r)
    c, n = F.bins(f, 5.0)
    g = F.bins(dict(f, char=0.0), 5.0)[1]
    k = np.abs(c - 8.8) <= 2 * 0.286 + 1e-9
    assert abs((n - g).sum() - 0.01) < 1e-12 and np.all((n - g)[~k] == 0) and c[-1] >= 9.3


def test_cut_pieces_tile_the_margin():
    lat = np.linspace(-40.0, -30.0, 41)
    e = np.array([np.c_[np.full(41, -74.0 + i), lat, np.full(41, 10.0 * i)] for i in range(3)])
    L = [shapely.LineString([(-76, -39.0), (-70, -39.6)]), shapely.LineString([(-76, -35.0), (-70, -35.0)]), shapely.LineString([(-76, -31.2), (-70, -31.0)])]
    m = GE.cut(e, L[0], L[-1])
    s = [GE.cut(e, a, b) for a, b in zip(L[:-1], L[1:])]
    assert abs(sum(GE.area(x) for x in s) / GE.area(m) - 1) < 1e-4
    assert np.allclose(s[0][1][-1], s[1][1][0])


def test_tree_weights_add_up():
    w = [x for _, x in B.tree()]
    assert abs(sum(w) - 1) < 1e-12 and min(w) > 0 and len({B.bid(s) for s, _ in B.tree()}) == len(w)
