"""Contreras & Boroschek (2015) against the paper: eq. 1 by hand, curves read from Figs. 6 and 9, the magnitude split,
the distance below Mw 6, the site class, σ and the period range."""
import numpy as np
import pandas as pd
import pytest

import psha9.gmm.gsims  # noqa: F401  (registers the classes)
from psha9.gmm import residuals as R

IF, IS = "[ContrerasBoroschek2015SInter]", "[ContrerasBoroschek2015SSlab]"


def med(g, mw, h, r, vs30, imts, rhypo=None):
    r = np.atleast_1d(np.asarray(r, float))
    d = pd.DataFrame(dict(event_id=0, mw=mw, hypo_depth=h, rrup=r, rhypo=r if rhypo is None else rhypo, vs30=vs30))
    mu, sig, tau, phi = R.evaluate(R.gsim(g), d, imts)
    return np.exp(mu), sig


def test_eq1_by_hand():
    # Table 1, PGA, Mw 8.8, H 30 km, Rrup 100 km, rock
    d = 0.0734 * 10 ** (0.3552 * 8.8)
    rr = np.hypot(100.0, d)
    y = -1.8559 + 0.2549 * 8.8 + 0.0111 * 30 - 0.0013 * rr - (1.5149 - 0.103 * 8.8) * np.log10(rr)
    assert med(IF, 8.8, 30.0, 100.0, 1000.0, ["PGA"])[0][0, 0] == pytest.approx(10 ** y, rel=1e-9)
    # Table 4, SA(1.0), Mw 6.2, H 90 km, Rrup 120 km, soil
    d = 0.00724 * 10 ** (0.507 * 6.2)
    rr = np.hypot(120.0, d)
    y = -7.5438 + 1.3527 * 6.2 + 0.0020 * 90 - 0.0018 * rr - (-0.1245 + 0.2246 * 6.2) * np.log10(rr) + 0.27
    assert med(IS, 6.2, 90.0, 120.0, 400.0, ["SA(1.0)"])[0][0, 0] == pytest.approx(10 ** y, rel=1e-9)


@pytest.mark.parametrize("imt, r, rock, soil", [
    ("PGA", 20.0, 0.25, 0.48), ("PGA", 600.0, 0.02, 0.035), ("SA(0.4)", 20.0, 0.50, 1.0),
    ("SA(1.0)", 20.0, 0.28, 0.52), ("SA(2.0)", 20.0, 0.11, 0.18)])
def test_interface_fig6(imt, r, rock, soil):
    # Fig. 6 (p. 9): interface Mw 8.8, H 30 km; values read from the curves, read to about 15 %
    assert med(IF, 8.8, 30.0, r, 1000.0, [imt])[0][0, 0] == pytest.approx(rock, rel=0.2)
    assert med(IF, 8.8, 30.0, r, 400.0, [imt])[0][0, 0] == pytest.approx(soil, rel=0.2)


@pytest.mark.parametrize("imt, r, rock, soil", [
    ("PGA", 60.0, 0.43, 0.78), ("PGA", 500.0, 0.011, 0.02), ("SA(2.0)", 60.0, 0.09, 0.18)])
def test_inslab_fig9(imt, r, rock, soil):
    # Fig. 9 (p. 11): in-slab Mw 8.0, H 75 km
    assert med(IS, 8.0, 75.0, r, 1000.0, [imt])[0][0, 0] == pytest.approx(rock, rel=0.2)
    assert med(IS, 8.0, 75.0, r, 400.0, [imt])[0][0, 0] == pytest.approx(soil, rel=0.2)


def test_magnitude_split_distance_and_site():
    # Mw 6.49 uses Table 2, Mw 6.5 Table 1: σ tells them apart
    s = [med(IF, m, 30.0, 80.0, 1000.0, ["PGA"])[1][0, 0] for m in (6.49, 6.5)]
    assert s == pytest.approx([0.3117 * np.log(10), 0.2137 * np.log(10)])
    # below Mw 6 the hypocentral distance, from Mw 6 Rrup
    a = med(IS, 5.9, 80.0, 60.0, 1000.0, ["PGA"], rhypo=100.0)[0][0, 0]
    b = med(IS, 5.9, 80.0, 100.0, 1000.0, ["PGA"])[0][0, 0]
    assert a == pytest.approx(b)
    c = med(IS, 6.0, 80.0, 60.0, 1000.0, ["PGA"], rhypo=100.0)[0][0, 0]
    assert c > a
    # rock is Vs30 >= 900: Vs30 800 is soil, a factor 10^C5
    hi, lo = (med(IF, 7.0, 30.0, 50.0, v, ["PGA"])[0][0, 0] for v in (800.0, 900.0))
    assert hi / lo == pytest.approx(10 ** 0.3061)


def test_period_range():
    # interpolated inside 0.04-2.0 s, an error outside
    a, b, c = (med(IF, 7.5, 30.0, 100.0, 1000.0, [k])[0][0, 0] for k in ("SA(0.4)", "SA(0.5)", "SA(1.0)"))
    assert min(a, c) < b < max(a, c)
    for k in ("SA(3.0)", "SA(0.02)"):
        with pytest.raises(KeyError):
            med(IF, 7.5, 30.0, 100.0, 1000.0, [k])
