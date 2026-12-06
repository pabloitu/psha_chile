"""Trial, not used: uniform against truncated-exponential dithering within the 0.1 bin (D-MAG-08)."""
import sys
import zlib

import numpy as np
import pandas as pd

from psha9.catalog import build, figs, magnitude as G

BETA = np.log(10) * 1.0


def texp(x, name, ids):
    h = np.array([zlib.crc32(f"{G.C['seed']}|{name}|{i}".encode()) for i in ids], float) / 2 ** 32
    u = -np.log(1 - h * (1 - np.exp(-BETA * 0.1))) / BETA - 0.05
    return np.where(np.abs(x * 10 - np.round(x * 10)) < 1e-6, x + u, x)


if sys.argv[1] == "texp":
    G.dither = texp
out = build.main(f"trials/dither/{sys.argv[1]}")
c = pd.read_csv(out / "catalog.csv", low_memory=False)
c["nonquake"] = c.nonquake.fillna("")
c["t"] = figs.tsec(c.time)
c["yr"] = figs.year(c.t)
q = c[c.in_domain_17g & c.nonquake.eq("")]
T, show, B, rate, big, hb, H = figs.acceptance(q)
T.to_csv(out / "acceptance.csv", index=False)
pd.DataFrame(H, index=hb).to_csv(out / "hist.csv")
pd.DataFrame(B, index=show).to_csv(out / "b.csv")
