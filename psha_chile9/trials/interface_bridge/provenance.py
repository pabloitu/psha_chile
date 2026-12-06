"""Trial, not used by the pipeline. Our full-margin MFDs of other catalogue treatments put on their three faults (each
zone the margin's rate per area, as OT_L), Leonard, for the ladder from our MFD to theirs on one frame:
OT_L (ours) -> OTd_csn (their declustering windows) -> OTd_csn_complete (and their completeness) -> Tm_ours_ours (their
zoning and Weichert fit, our catalogue and classes) -> Tm_theirs_ours (their catalogue) -> Tm_theirs_theirs (their
Slab2 classes) -> Ti_L (their Table 16).

Writes sources/OTd_<m>.xml, OTa_<tag>.xml.

Usage: python trials/interface_bridge/provenance.py
"""
import re

import numpy as np

import bridge as B


def margin_rates(p):
    t = p.read_text()
    a = t.index("<complexFaultSource")
    m = re.search(r'<incrementalMFD minMag="([\d.]+)" binWidth="([\d.]+)">\s*<occurRates>([^<]*)</occurRates>', t[a:])
    r = np.array(m[3].split(), float)
    if abs(float(m[1]) - 5.0) > 1e-6:
        raise ValueError(f"{p.name}: MFD from {m[1]}")
    out = np.zeros(max(len(r), len(B.MAGS)))
    out[:len(r)] = r
    return out


def main():
    fr = B.frames()
    ao = fr["O"][0]["area"]
    out = []
    for src, name in [(f"Od_{m}", f"OTd_{m}") for m in ("csn", "csn_complete", "nn", "gk")] + \
                     [(f"Oa_{t}", f"OTa_{t}") for t in ("theirs_ours", "ours_theirmags_ours")]:
        p = B.TD / "sources" / f"{src}.xml"
        if not p.exists():
            continue
        r = margin_rates(p)
        B.write(name, [(f, r * f["area"] / ao, "L") for f in fr["T"]])
        out.append(name)
    return out


if __name__ == "__main__":
    print(main())
