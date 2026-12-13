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
    r = pd.Series(dict(b=1.0, rate_mlo=10.0, m_lo=4.95, mmax=9.0, corner=8.8, cap=8.8, char=0.01, budget=np.nan))
    f = F.rule_h(r, 2.0, 2.0)
    c, n = F.bins(f, 5.0)
    g = F.bins(dict(f, char=0.0), 5.0)[1]
    k = np.abs(c - 8.8) <= 2 * 0.286 + 1e-9
    assert abs((n - g).sum() - 0.01) < 1e-12 and np.all((n - g)[~k] == 0) and c[-1] >= 9.3


def test_rule_h_cut_holds_the_budget():
    line = F.moment(*F.bins(dict(shape="taper", b=1.0, rate=10.0, m_lo=4.95, mmax=9.05, corner=8.8, top=9.0), 5.0))
    r = pd.Series(dict(b=1.0, rate_mlo=10.0, m_lo=4.95, mmax=9.0, corner=8.8, cap=8.8, char=0.01, budget=line))
    for k in (1.3, 0.7):
        h = F.rule_h(r, 0.5, 2.0, k)
        c, n = F.bins(h, 5.0)
        d = n - F.bins(dict(h, char=0.0), 5.0)[1]
        assert abs(F.moment(c, n) / (k * line) - 1) < 1e-9 and c[-1] == 9.0
        assert np.all(d[(c > 8.8 + 0.5 * 0.286 + 1e-9) | (c < 8.8 - 2 * 0.286 - 1e-9)] == 0)
        assert (h["char"] > 0) if k > 1 else (h["char"] == 0 and h["corner"] < 8.8)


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


def test_catalogue_rows_have_their_runs():
    assert set(B.M["tornado"]["catalogue"]) == set(B.C["catalogues"])
    assert {x[0] for x in B.tornado()} >= set(B.C["catalogues"])


def test_antarctic_list_is_the_seismic_row_scaled(monkeypatch):
    monkeypatch.setitem(B.GEO, "none", [])
    r = dict(budget=3e19, b=0.85, rate_mlo=3.6, m_lo=4.95, mmax=8.5)
    fg = {("seismic", "antarctic", sh): pd.Series(dict(r, shape=sh, corner=8.25 if sh == "taper" else np.nan)) for sh in ("taper", "trunc")}
    for sh in fg:
        u, c, n, f = B.sources(dict(B.REF, geometry="none", shape=sh[2]), {"ref": (None, None, fg)}, 5.0, {}, 0.2)[-1]
        assert u == "antarctic" and abs(n.sum() - 0.2 * 3.6) < 1e-9 and abs(f["budget"] - 0.2 * 3e19) < 1 and abs(c[-1] - 8.5) < 1e-9


def test_antarctic_coupling_by_the_rule(tmp_path):
    from scipy.stats import poisson
    # the Antarctic row of stats-18 (N6 at coupling 0.5) with the footprint counts of DECISIONS 13 Dec, item 17; the
    # class count (1.03 weighted, the rule until if-10) is in the row and must not be read
    row = dict(unit="antarctic", construction="seismic", shape="taper", chi_an=0.5, N6=0.568733, obs6_1964=1.0349, events6_1964=2,
               footprint6_1960=5, footprint6_1964=2, area_km2=116012.0, b=0.844051)
    pd.DataFrame([row]).to_csv(tmp_path / "fits_geodetic.csv", index=False)
    (tmp_path / "run.yaml").write_text("found: {end: 2026.8592}\n")
    chi, q = B.coupling(tmp_path)
    assert B.C["antarctic"]["since"] == 1960 and q["events"] == 5 and abs(q["years"] - 66.8592) < 1e-9
    assert abs(q["tail_mean"] - 10.513) < 1e-3 and chi == 0.138 and abs(q["N6"] - 0.157) < 5e-4
    assert abs(poisson.cdf(5, q["expected_at_stats"] * q["chi_exact"] / 0.5) - 0.05) < 1e-9
    assert q["events_1964"] == 2 and q["chi_1964"] == 0.088 and abs(q["N6_1964"] - 0.100) < 5e-4


def test_antarctic_coupling_needs_the_footprint_count(tmp_path):
    import pytest
    pd.DataFrame([dict(unit="antarctic", construction="seismic", shape="taper", chi_an=0.5, N6=0.568733, obs6_1964=1.0349, events6_1964=2,
                       area_km2=116012.0, b=0.844051)]).to_csv(tmp_path / "fits_geodetic.csv", index=False)
    (tmp_path / "run.yaml").write_text("found: {end: 2026.8592}\n")
    with pytest.raises(AssertionError, match="footprint6_1960"):
        B.coupling(tmp_path)


def test_tree_scaling_is_allen_hayes_alone():
    """DECISIONS, One final run, item 26; Strasser and Thingbaijam stay in the relations the files are written for."""
    assert B.TM == ["allenhayes"] and B.MSR["allenhayes"] == "AllenHayesInterfaceBilinear"
    assert set(B.MSR) == {"strasser", "thingbaijam", "allenhayes"}
