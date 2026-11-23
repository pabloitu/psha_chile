import numpy as np
from scipy import integrate

from psha9.stats import geodetic as Q
from psha9.stats import gr as G


def line(shape, b=0.95, mmax=9.25, rate=30.0):
    return dict(shape=shape, b=b, rate=rate, m_lo=4.95, mmax=mmax, corner=float(G.kagan_corner(mmax, b)) if shape == "taper" else None)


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


def test_constructions_meet_the_budget():
    f = line("taper", mmax=9.05)
    g = 2.0 * Q.mdot(f)
    for k in ("A", "B", "C"):
        c = Q.construct(f, g, k)
        assert np.isclose(Q.mdot(c, Q.top_of(c, k)), g, rtol=1e-6)
    assert Q.construct(f, g, "C")["b"] < f["b"]
    assert Q.construct(f, g, "B")["corner"] > f["corner"]
