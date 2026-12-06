"""Trial, not used by the pipeline. Their interface (three faults) with each MFD parameter and the scaling relation
taken from theirs or from ours, all 32 combinations, for a Shapley decomposition of the change from theirs to ours
on their faults. Per zone, the MFD is a line from Mw 5 with:
- rate: N(Mw >= 7) of the zone, theirs (Table 16) or ours (our margin's rate times the zone's share of its area);
- b: the zone's b (0.84, 0.92, 0.78) or our margin's 0.959;
- Mmax: their Mmax (9.3, 9.3, 9.6) or ours (upper edge 9.75, our Mw 9.7 bin);
- shape: their truncated line, or our tapered line (Kagan 2002) with the corner STATS sets from Mmax and b
  (stats.gr.kagan_corner), its tail above Mmax in the last bin;
- scaling: Leonard 2014 or Strasser 2010.
Bits in the name, in that order: 0 theirs, 1 ours (P_00000 their model on our bins, P_11111 ours on their faults).

Writes trials/interface_bridge/params.csv (the zone MFDs' rates) and sources/P_<bits>.xml.

Usage: python trials/interface_bridge/params.py
"""
import itertools

import numpy as np
import pandas as pd

from psha9.stats import gr as G

import bridge as B

OURS = dict(b=0.95874, mmax=9.75)
FACTORS = ["rate", "b", "Mmax", "shape", "scaling"]


def cum(e, b, mmax, shape):
    """Cumulative N(>= e), unnormalised, of a truncated or tapered line cut at mmax."""
    e = np.asarray(e, float)
    if shape == "trunc":
        return np.where(e < mmax, 10 ** (-b * e) - 10 ** (-b * mmax), 0.0)
    mc = float(G.kagan_corner(mmax, b))
    return np.where(e < mmax, 10 ** (-b * e) * np.exp(-10 ** (1.5 * (e - mc))), 0.0)


def mfd(n7, b, mmax, shape):
    """Rates on MAGS: N(>= 6.95) = n7; each bin the difference at its edges, the last bin below mmax taking the tail
    of a tapered line."""
    lo, hi = B.MAGS - 0.05, B.MAGS + 0.05
    a = n7 / cum(6.95, b, mmax, shape)
    r = a * (cum(lo, b, mmax, shape) - cum(np.minimum(hi, mmax), b, mmax, shape))
    if shape == "taper":
        k = np.nonzero(lo < mmax - 1e-9)[0][-1]
        r[k] = a * cum(lo[k], b, mmax, shape)
    r[lo >= mmax - 1e-9] = 0.0
    return np.clip(r, 0, None)


def main():
    fr = B.frames()
    rows = []
    for bits in itertools.product((0, 1), repeat=5):
        fs = []
        for f, z in zip(fr["T"], ("inter_1", "inter_2", "inter_3")):
            th = next(x for x in B.theirs() if x["id"] == z)
            n7 = (f["mine"] if bits[0] else f["theirs"])[B.MAGS > 6.99].sum()
            b = OURS["b"] if bits[1] else th["b"]
            mx = OURS["mmax"] if bits[2] else th["mmax"]
            r = mfd(n7, b, mx, "taper" if bits[3] else "trunc")
            fs.append((f, r, "S" if bits[4] else "L"))
            rows.append(dict(bits="".join(map(str, bits)), zone=z, **{f"N{m:g}": r[B.MAGS > m - 0.051].sum()
                                                                     for m in (5, 6, 7, 7.5, 8, 8.5, 9, 9.5)}))
        B.write("P_" + "".join(map(str, bits)), fs)
    d = pd.DataFrame(rows)
    d.to_csv(B.TD / "params.csv", index=False, float_format="%.6g")
    t = pd.DataFrame([dict(zone=f["id"], **{f"N{m:g}_{w}": f[w][B.MAGS > m - 0.051].sum() for w in ("theirs", "mine")
                                           for m in (7, 8, 8.5, 9, 9.5)}) for f in fr["T"]])
    return d, t


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    d, t = main()
    print("check: P_0000x against their bins, P_1111x against ours on their faults")
    print(d[d.bits.isin(["00000", "11110"])].round(5).to_string(index=False))
    print(t.round(5).to_string(index=False))
