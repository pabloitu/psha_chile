"""Local ground-motion models not in OpenQuake.

Contreras & Boroschek (2015), "Curvas de atenuación espectrales para sismos chilenos", XI Congreso Chileno de
Sismología e Ingeniería Sísmica, paper 188 (contreras_boroschek_2015; congress paper, not peer reviewed). Used by the
CSN with weight 0.2 interface and 0.34 in-slab (bravo_2026 Table 27, p. 105).

Eq. 1 (p. 7): log10 Y = C1 + C2 Mw + C3 H + C4 R − g log10 R + C5 Z, Y in g (geometric mean of the two horizontal
components, 5 % damping), H focal depth (km), R = sqrt(Rrup² + Δ²), Δ = C6 10^(C7 Mw), g = C8 + C9 Mw; Z = 0 rock,
1 soil. Rrup for Mw ≥ 6 and the hypocentral distance below (p. 4). Rock is Vs30 ≥ 900 m/s (D.S. 61, p. 7); the class
uses Vs30 only. Two coefficient sets per source type, split at Mw 6.5 (p. 7; Tables 1–4, p. 8). σ is the total
standard deviation in log10 units (Tables 1–4); no between/within split is published. Periods PGA and 0.04–2.0 s
(p. 2, p. 6): OpenQuake interpolates the coefficients between tabulated periods (log period) and raises a KeyError
outside 0.04–2.0 s; nothing is extrapolated.
"""
import numpy as np
from openquake.hazardlib import const
from openquake.hazardlib.gsim.base import CoeffsTable, GMPE
from openquake.hazardlib.imt import PGA, SA

LN10 = np.log(10.0)
HEAD = "IMT C1 C2 C3 C4 C5 C6 C7 C8 C9 sigma\n"

# Table 1 (p. 8): interface, Mw >= 6.5
IF_L = CoeffsTable(sa_damping=5, table=HEAD + """\
pga  -1.8559 0.2549 0.0111 -0.0013 0.3061 0.0734 0.3552 1.5149 -0.103 0.2137
0.04 -1.7342 0.2567 0.0111 -0.0016 0.2865 0.0734 0.3552 1.5149 -0.103 0.2311
0.10 -1.4240 0.2597 0.0081 -0.0019 0.2766 0.0734 0.3552 1.5149 -0.103 0.2557
0.20 -1.0028 0.2375 0.0023 -0.0014 0.2699 0.0734 0.3552 1.5149 -0.103 0.2469
0.40 -1.4161 0.2568 0.0049 -0.0008 0.3150 0.0734 0.3552 1.5149 -0.103 0.2414
1.00 -3.3352 0.4013 0.0186 -0.0010 0.2839 0.0734 0.3552 1.5149 -0.103 0.2351
2.00 -3.9051 0.4079 0.0215 -0.0008 0.2057 0.0734 0.3552 1.5149 -0.103 0.2592
""")

# Table 2 (p. 8): interface, Mw < 6.5
IF_S = CoeffsTable(sa_damping=5, table=HEAD + """\
pga   0.2565 -0.1151  0.0064 -0.0012 0.28 0.00724 0.507 1.6241 -0.1425 0.3117
0.04  0.1387 -0.0981  0.0087 -0.0016 0.25 0.00724 0.507 1.6241 -0.1425 0.3252
0.10  0.5043 -0.1165  0.0094 -0.0017 0.30 0.00724 0.507 1.6241 -0.1425 0.3206
0.20  0.0572 -0.0220  0.0044 -0.0006 0.30 0.00724 0.507 1.6241 -0.1425 0.3290
0.40 -1.2186  0.2032 -0.0007 -0.0012 0.34 0.00724 0.507 1.6241 -0.1425 0.3328
1.00 -2.6394  0.3206  0.0007 -0.0004 0.27 0.00724 0.507 1.6241 -0.1425 0.3409
2.00 -3.2792  0.3577 -0.0022  0.0000 0.30 0.00724 0.507 1.6241 -0.1425 0.3724
""")

# Table 3 (p. 8): intermediate-depth in-slab, Mw >= 6.5
IS_L = CoeffsTable(sa_damping=5, table=HEAD + """\
pga  -4.6760 0.9665  0.0007 -0.0011 0.28 0.00724 0.507 -0.1245 0.2246 0.2284
0.04 -4.3376 0.9447  0.0023 -0.0019 0.25 0.00724 0.507 -0.1245 0.2246 0.2150
0.10 -4.5964 1.0054  0.0021 -0.0016 0.30 0.00724 0.507 -0.1245 0.2246 0.2071
0.20 -4.6903 1.0384  0.0012 -0.0017 0.30 0.00724 0.507 -0.1245 0.2246 0.2569
0.40 -5.4094 1.0822 -0.0001 -0.0005 0.34 0.00724 0.507 -0.1245 0.2246 0.2472
1.00 -7.3594 1.2354  0.0053 -0.0014 0.27 0.00724 0.507 -0.1245 0.2246 0.2056
2.00 -8.5968 1.3302  0.0046 -0.0005 0.30 0.00724 0.507 -0.1245 0.2246 0.1967
""")

# Table 4 (p. 8): intermediate-depth in-slab, Mw < 6.5
IS_S = CoeffsTable(sa_damping=5, table=HEAD + """\
pga  -4.6187 0.9127  0.0030 -0.0012 0.28 0.00724 0.507 -0.1245 0.2246 0.2448
0.04 -5.0036 1.0097  0.0033 -0.0018 0.25 0.00724 0.507 -0.1245 0.2246 0.2532
0.10 -4.4810 0.9645  0.0030 -0.0014 0.30 0.00724 0.507 -0.1245 0.2246 0.2749
0.20 -4.5984 0.9536  0.0030 -0.0008 0.30 0.00724 0.507 -0.1245 0.2246 0.2945
0.40 -5.9103 1.1634 -0.0003 -0.0004 0.34 0.00724 0.507 -0.1245 0.2246 0.3194
1.00 -7.5438 1.3527  0.0020 -0.0018 0.27 0.00724 0.507 -0.1245 0.2246 0.3412
2.00 -8.4678 1.4300  0.0018 -0.0019 0.30 0.00724 0.507 -0.1245 0.2246 0.3678
""")


def log10y(C, mag, h, r, z):
    d = C["C6"] * 10 ** (C["C7"] * mag)
    R = np.sqrt(r ** 2 + d ** 2)
    return C["C1"] + C["C2"] * mag + C["C3"] * h + C["C4"] * R - (C["C8"] + C["C9"] * mag) * np.log10(R) + C["C5"] * z


class ContrerasBoroschek2015SInter(GMPE):
    """Contreras & Boroschek (2015), interface (Tables 1 and 2)."""
    DEFINED_FOR_TECTONIC_REGION_TYPE = const.TRT.SUBDUCTION_INTERFACE
    DEFINED_FOR_INTENSITY_MEASURE_TYPES = {PGA, SA}
    DEFINED_FOR_INTENSITY_MEASURE_COMPONENT = const.IMC.GEOMETRIC_MEAN
    DEFINED_FOR_STANDARD_DEVIATION_TYPES = {const.StdDev.TOTAL}
    REQUIRES_SITES_PARAMETERS = {"vs30"}
    REQUIRES_RUPTURE_PARAMETERS = {"mag", "hypo_depth"}
    REQUIRES_DISTANCES = {"rrup", "rhypo"}
    COEFFS_LARGE, COEFFS_SMALL = IF_L, IF_S

    def compute(self, ctx: np.recarray, imts, mean, sig, tau, phi):
        big = ctx.mag >= 6.5
        r = np.where(ctx.mag >= 6.0, ctx.rrup, ctx.rhypo)
        z = (ctx.vs30 < 900.0).astype(float)
        for m, imt in enumerate(imts):
            CL, CS = self.COEFFS_LARGE[imt], self.COEFFS_SMALL[imt]
            y = np.where(big, log10y(CL, ctx.mag, ctx.hypo_depth, r, z), log10y(CS, ctx.mag, ctx.hypo_depth, r, z))
            mean[m] = y * LN10
            sig[m] = np.where(big, CL["sigma"], CS["sigma"]) * LN10


class ContrerasBoroschek2015SSlab(ContrerasBoroschek2015SInter):
    """Contreras & Boroschek (2015), intermediate-depth in-slab (Tables 3 and 4)."""
    DEFINED_FOR_TECTONIC_REGION_TYPE = const.TRT.SUBDUCTION_INTRASLAB
    COEFFS_LARGE, COEFFS_SMALL = IS_L, IS_S
