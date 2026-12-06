"""The Potin events table with the NonLinLoc p4 depth and depth error (sigma_z = sqrt(CovZZ)) for the alternative
catalogue. Time, epicentre and every other column stay as in potin_2026-11-10_events.csv; events NonLinLoc did not
locate keep Potin's depth and no error (the table sigma then applies). Writes data/raw/catalog/potin_2026-11-26_events.csv
and its MANIFEST row."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[2]
sys.path.insert(0, str(H))
from compare import nll  # noqa: E402

CAT = ROOT / "data/raw/catalog"
out = CAT / "potin_2026-11-26_events.csv"
p = pd.read_csv(CAT / "potin_2026-11-10_events.csv", dtype={"src_id": str, "origin_id": str})
ev = pd.read_csv(H / "nll/potin_events.csv")
n = nll("p4").join(ev.set_index("i")[["t0", "lon", "lat", "z"]])
t = pd.to_datetime(p.time, format="ISO8601")
n["t0"] = pd.to_datetime(n.t0)
k = p.src_id.astype(int)
print("located, not in the frozen table:", list(n.index[~n.index.isin(k)]))
j = n.reindex(k.to_numpy())
ok = j.z_nll.notna().to_numpy()
assert (abs(t[ok].to_numpy() - j.t0[ok].to_numpy()) < np.timedelta64(1, "s")).all()
assert np.allclose(j.lat[ok], p.lat[ok]) and np.allclose(j.lon[ok], p.lon[ok]) and np.allclose(j.z[ok], p.depth[ok])
p.loc[ok, "depth"] = j.z_nll[ok].round(3).to_numpy()
p.loc[ok, "depth_err"] = j.sz[ok].round(3).to_numpy()
p.to_csv(out, index=False)
print("events", len(p), "| NonLinLoc depth", int(ok.sum()), "| Potin depth kept", int((~ok).sum()))
sha = hashlib.sha256(out.read_bytes()).hexdigest()
m = CAT / "MANIFEST.csv"
row = (f'{out.name},potin,"potin_2026-11-10_events.csv with depth and depth_err replaced by the NonLinLoc p4 relocation '
       f'(trials/depth_error/nonlinloc, Lomax and Savvaidis 2022 setting + station corrections; depth_err = sqrt(CovZZ)); '
       f'time and epicentre unchanged; events not located keep the Potin depth; alternative catalogue only",'
       f'2026-11-26,{len(p)},{sha}\n')
lines = [x for x in m.read_text().splitlines(True) if not x.startswith(out.name + ",")]
m.write_text("".join(lines) + row)
