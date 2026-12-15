import numpy as np
import pandas as pd
import shapely
import yaml
from scipy import integrate

from psha9.stats import geodetic as Q
from psha9.stats import gr as G


def line(shape, b=0.95, mmax=9.25, rate=30.0):
    return dict(shape=shape, b=b, rate=rate, m_lo=4.95, mmax=mmax, corner=float(G.kagan_corner(mmax, b)) if shape == "taper" else None)


def test_budget_of_the_margin():
    # chi mu A v in N m per year: 30 GPa, 67 mm/yr (DECISIONS 13 Dec, item 12), the margin's surface of stats-18
    assert Q.X["v"] == 0.067 and Q.X["mu"] == 3.0e10
    g = Q.budget(538743.0, 0.8)
    assert np.isclose(g, 0.8 * 3.0e10 * 538743.0e6 * 0.067, rtol=1e-12) and np.isclose(g, 8.663e20, rtol=1e-4)
    assert np.isclose(Q.budget(1.0, 1.0, Q.X["antarctic"]["v"]) / Q.budget(1.0, 1.0), Q.X["antarctic"]["v"] / 0.067)


def test_rows_keep_the_budget_of_the_reference():
    # the runs behind the catalogue rows may name their run in `geodetic`, never another budget
    for p in (Q.ROOT / "config").glob("stats_*.yaml"):
        o = yaml.safe_load(p.read_text()).get("geodetic", {})
        assert set(o) <= {"base", "run"}, p.name


def test_a_line_above_the_budget_lowers_its_corner():
    # the branch without a Gaussian: reached by the bootstrap replicates whose line alone holds the budget (4 % of the
    # margin's at coupling 0.8 in stats-23), so the bands of the moment-constrained rows read it (FIXES_01)
    f = line("taper", mmax=9.05)
    g = 0.9 * Q.mdot(f)
    c = Q.construct(f, g, 8.6)
    assert c["char"] == 0 and c["corner"] < f["corner"] and np.isclose(Q.mdot(c), g, rtol=1e-6)
    assert Q.construct(f, 0.01 * Q.mdot(f), 8.6) is None


def test_filling_magnitude_by_allen_hayes():
    # DECISIONS item 32: Allen-Hayes in the Gaussian and in the master units' Mmax (allen_hayes_2017 p. 1245, Table 2)
    k = "AllenHayesInterfaceBilinear"
    assert Q.X["mw_area"]["msr"] == k and Q.R.S["interface"]["master"]["fill"] == k and Q.X["mw_area"]["sigma"] == 0.267
    assert np.isclose(Q.R.m_fill(10 ** (-5.62 + 1.22 * 8.0), k), 8.0) and np.isclose(Q.R.m_fill(10 ** (2.23 + 0.31 * 9.2), k), 9.2)
    assert np.isclose(Q.R.m_fill(10 ** (-3.476 + 0.952 * 8.5), "StrasserInterface"), 8.5)
    # the whole margin (538 743 km2) is larger than the rupture of any magnitude of the relation: no filling magnitude
    assert np.isnan(Q.R.m_fill(538743.0, k)) and np.isclose(Q.R.m_fill(538743.0, "StrasserInterface"), 9.672, atol=1e-3)


def test_no_filling_magnitude_leaves_the_cap_on_the_corner():
    f = line("taper", mmax=9.05)
    g = 2.0 * Q.mdot(f)
    c = Q.construct(f, g, np.nan)
    assert c["cap_m"] == f["corner"] == c["corner"] and c["char"] > 0 and np.isclose(Q.mdot(c), g, rtol=1e-6)
    assert Q.construct(f, g, f["corner"] + 0.2)["cap_m"] == f["corner"] + 0.2 and Q.construct(f, g, f["corner"] - 0.2)["cap_m"] == f["corner"]


def test_antarctic_events_by_the_footprint():
    # item 17 of the final run: every Mw >= 6 with its epicentre in the footprint, any class, each one event
    ed = pd.DataFrame([dict(edge=e, lon=-76.0 + e, lat=y, depth=5 + 20 * e) for e in range(3) for y in (-47.0, -48.0, -49.0)])
    fp = Q.footprint(ed)
    assert np.isclose(fp.area, 4.0) and fp.contains(shapely.Point(-74.5, -48.5)) and not fp.contains(shapely.Point(-73.9, -48.5))
    d = pd.DataFrame(dict(event_id=list("abcdefg"), t=[1960.4, 1963.4, 1972.1, 2024.9, 1970.5, 1980.0, 1959.0], mw=[6.1, 6.4, 6.0, 6.3, 6.5, 5.9, 7.0],
                          lon=[-75.5, -74.5, -75.0, -75.9, -75.0, -75.0, -75.0], lat=[-47.5, -48.5, -48.9, -47.1, -48.0, -48.0, -48.0],
                          w_interface=[0.8, 0.0, 0.07, 1.0, 0.0, 1.0, 1.0]))
    K = dict(mw=6.0, since=[1960, 1964], exclude=[dict(event_id="e", reason="strike-slip")])
    e = Q.footprint_events(pd.concat([d, pd.DataFrame(dict(event_id=["h"], t=[1990.0], mw=[6.2], lon=[-72.0], lat=[-48.0], w_interface=[1.0]))]), fp, K)
    assert list(e.event_id) == list("abcde") and list(e.counted_1960) == [True] * 4 + [False] and list(e.counted_1964) == [False, False, True, True, False]
    assert e.excluded[4] == "strike-slip" and bool(e.inside[4])


def test_list_keeps_the_rate():
    for sh in ("taper", "trunc"):
        f = line(sh)
        c, n = Q.mlist(f)
        assert c[0] == 5.0 and c[-1] == 9.2
        assert np.isclose(n.sum(), f["rate"], rtol=1e-9)


def test_list_moment_against_the_integral():
    f = line("trunc")
    exact = integrate.quad(lambda m: G.moment(m) * f["rate"] * f["b"] * np.log(10) * 10 ** (-f["b"] * (m - 4.95))
                           / (1 - 10 ** (-f["b"] * (f["mmax"] - 4.95))), 4.95, f["mmax"], limit=200)[0]
    assert abs(Q.mdot(f) / exact - 1) < 0.03


def test_kagan_rule_same_moment():
    a, b = Q.mdot(line("taper"), 10.5), Q.mdot(line("trunc"))
    assert abs(a / b - 1) < 0.05


def test_capped_rule_meets_the_budget_with_a_gaussian():
    f = line("taper", mmax=9.05)
    g = 2.0 * Q.mdot(f)
    c = Q.construct(f, g, 8.6)
    assert c["char"] > 0 and np.isclose(c["corner"], max(8.6, f["corner"]))
    assert np.isclose(Q.mdot(c), g, rtol=1e-6)
    cc, n = Q.mlist(c)
    w = Q.gauss(cc, c["cap_m"])
    k = Q.X["mw_area"]["cut"] * Q.X["mw_area"]["sigma"]
    assert np.isclose(w.sum(), 1) and cc[w > 0].min() >= c["cap_m"] - k - 1e-9 and cc[w > 0].max() <= c["cap_m"] + k + 1e-9
    assert cc[-1] >= cc[w > 0].max() and np.isclose(Q.cum(c, 4.95), n.sum())
    k = Q.construct(f, 1.05 * Q.mdot(f), 9.6)
    assert k["char"] == 0 and np.isclose(Q.mdot(k), 1.05 * Q.mdot(f), rtol=1e-6)
