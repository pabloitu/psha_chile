"""The one-fault toy of the inversion form (trial, not used): the fault of the SHERIFS toy (100 x 15 km, 3 mm/yr, dip
90, strike-slip), 5 km subsections, every run of 2 or more subsections a rupture with one magnitude (Le2010 on area,
rounded to the 0.1 bin), the slip matrix and the truncated GR at the full moment for reference."""
import numpy as np
from scipy.optimize import lsq_linear

from psha9.crustal import faults as F

L, Z, SR, B, SUB, MIN_SUBS = 100.0, 15.0, 3.0, 1.0, 5.0, 2
MU = F.MU
n = int(round(L / SUB))
A = np.full(n, L / n * Z)
MO = MU * L * 1e3 * Z * 1e3 * SR * 1e-3
rups = [(a, a + k) for k in range(MIN_SUBS, n + 1) for a in range(n - k + 1)]
nsub = np.array([b - a for a, b in rups])
mw = np.array([F.on_grid(F.leonard(A[a:b].sum(), 0.0)) for a, b in rups])
area = np.array([A[a:b].sum() for a, b in rups]) * 1e6
mmax = mw.max()
m = np.round(np.arange(F.MMIN, mmax + 1e-9, F.DM), 1)
kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
D = F.m0(mw) / (MU * area)
S = np.zeros((n, len(rups)))
for i, (a, b) in enumerate(rups):
    S[a:b, i] = D[i] * 1e3
M = np.zeros((m.size, len(rups)))
M[kb, np.arange(len(rups))] = 1.0
order = np.lexsort((np.array([a for a, b in rups]), nsub))
cg, rg = F.mfd("al2", B, mmax, MO)
gr = F.grid(cg, rg, m.size)
cum = lambda r: np.cumsum(r[::-1])[::-1]


def solve(G, d):
    """Bounded least squares, all rates >= 0 (the solver of u3.py)."""
    return lsq_linear(G, d, bounds=(0, np.inf), method="bvls").x


def by_bin(x):
    return np.bincount(kb, x, minlength=m.size)
