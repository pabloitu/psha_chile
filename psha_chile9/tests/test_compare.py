import re
import xml.etree.ElementTree as ET

import numpy as np
import pytest

from psha9.compare import csn as C

NS = "{http://openquake.org/xmlns/nrml/0.5}"
pytestmark = pytest.mark.skipif(not (C.SRC / C.CFG["interface"][0]).exists(), reason="MASCSN26 input not on disk")


def rates(f):
    return {s.get("id"): np.array(s.find(f".//{NS}occurRates").text.split(), float)
            for s in ET.parse(f).iter(NS + "simpleFaultSource")}


def test_fault_branches_scaled_and_ids_unique():
    fs = C.faults()
    one = rates(C.SRC / C.CFG["faults"]["scc10"][0])
    ids = set()
    for k, (src, x, _) in C.CFG["faults"].items():
        r = rates(fs[k])
        assert len(r) == len(one) and not ids & set(r)
        ids |= set(r)
        base = rates(C.SRC / src)
        for i, v in r.items():
            assert np.allclose(v, x * base[re.sub(f"^{k}_", "", i)], rtol=1e-12)
    assert np.allclose(np.concatenate(list(rates(fs["scc075"]).values())),
                       0.75 * np.concatenate(list(one.values())), rtol=1e-12)
    assert abs(sum(w for *_, w in C.paths("crustal")) - 1) < 1e-12


def test_counts_bands_within_zone_and_total_is_gr():
    c = C.counts(C.SRC / C.CFG["interface"][0], lats=[[-25.0, -36.0]])
    t = ET.parse(C.SRC / C.CFG["interface"][0])
    tot = 0 * np.array(C.CFG["mags"])
    for s in t.iter(NS + "complexFaultSource"):
        m = s.find(NS + "truncGutenbergRichterMFD")
        a, b, mx = (float(m.get(k)) for k in ("aValue", "bValue", "maxMag"))
        tot = tot + np.array([10 ** (a - b * M) - 10 ** (a - b * mx) for M in C.CFG["mags"]])
    assert np.allclose(c[-1], tot, rtol=1e-6)
    assert (c[0] <= c[-1] + 1e-12).all() and (c[0] > 0).all()
