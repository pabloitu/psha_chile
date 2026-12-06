"""Stability of the relative BEM slip rates between scenarios, and what sets them (trial, not used)."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

TR = Path(__file__).resolve().parent
t = pd.read_pickle(TR / "tabs.pkl")["tabs"]
L = list(t)
z = t["z15"].set_index("fid")
grp = np.select([(z.system == "Liquiñe–Ofqui") & (z.sr == 3.0), z.system == "Liquiñe–Ofqui"],
                ["main", "secondary"], "transverse+other")
z["grp"] = grp
z["south"] = z.lat < -45.0
pd.set_option("display.width", 200)

# sense against database A
for k in L:
    x = t[k].set_index("fid")
    dexA = np.where(z.rake.abs() > 90, 1, -1)
    print(f"{k:11s} strike-slip sense as A: {np.mean(np.sign(x.dex) == dexA):.2f}   "
          f"|ds|/|ss| median {np.median(x.ds.abs() / x.dex.abs()):.2f}   flip area max {x.flip.max():.2f}")

# rank correlation of the relative rate between scenarios, all / north / south of 45 S
rel = pd.DataFrame({k: t[k].set_index("fid").rel for k in L})
rel["A"] = z.sr / (np.sum(z.sr * z.L) / z.L.sum())
for part, m in [("all", np.ones(70, bool)), ("north of 45 S", ~z.south.to_numpy()), ("south of 45 S", z.south.to_numpy())]:
    r = rel[m]
    c = pd.DataFrame([[spearmanr(r[a], r[b])[0] for b in r] for a in r], index=r.columns, columns=r.columns)
    print(f"\nSpearman of rel, {part} ({m.sum()} faults)\n{c.round(2).to_string()}")

# per-fault spread of rel over the four rems scenarios
rr = rel[["z15", "z15_coarse", "z15_fric3", "z10"]]
lr = np.log(rr.div(rr.z15, axis=0))
print("\nper-fault |log ratio| to z15, median / 90th percentile")
print(lr.abs().quantile([0.5, 0.9]).round(3).to_string())
sp = rr.max(1) / rr.min(1)
print(f"max/min of rel over the rems scenarios: median {sp.median():.2f}, 90 % {sp.quantile(0.9):.2f}, "
      f"south of 45 S median {sp[z.south].median():.2f}")

# moment-proxy shares (L x rate) by group and by the 45 S line
mo = rel.mul(z.L, axis=0)
sh = mo.groupby(z.grp).sum() / mo.sum()
sh.loc["south of 45 S"] = mo[z.south].sum() / mo.sum()
sh.loc["south of 46.5 S"] = mo[z.lat < -46.5].sum() / mo.sum()
print(f"\nshare of sum(L x rate)\n{sh.round(3).to_string()}")

# what sets the rate in the rems scenarios: driving shear and size
for k in ["z15", "z10"]:
    x = t[k].set_index("fid")
    X = np.c_[np.ones(70), np.log(x.tau), np.log(z.L)]
    y = np.log(x.mag)
    b, res, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - res[0] / np.sum((y - y.mean()) ** 2)
    r2t = np.corrcoef(np.log(x.tau), y)[0, 1] ** 2
    print(f"\n{k}: log sr = {b[0]:.2f} + {b[1]:.2f} log tau + {b[2]:.2f} log L, R2 {r2:.2f} (tau alone {r2t:.2f}); "
          f"Spearman(sr, A) {spearmanr(x.mag, z.sr)[0]:+.2f}, Spearman(sr, L) {spearmanr(x.mag, z.L)[0]:+.2f}")
for kk in [k_ for k_ in ("kin", "kin_a15", "kin_fm_free", "kin_fm_plate", "kin_fm_r50_free", "kin_fm_r50_plate",
                           "kin_fm_rslab_free", "kin_fm_rslab_plate") if k_ in t]:
    x = t[kk].set_index("fid")
    X = np.c_[np.ones(70), np.log(z.tau), np.log(z.L)]
    y = np.log(x.mag)
    b, res, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - res[0] / np.sum((y - y.mean()) ** 2)
    print(f"\n{kk}, on the z15 driving shear: log sr = {b[0]:.2f} + {b[1]:.2f} log tau_z15 + {b[2]:.2f} log L, "
          f"R2 {r2:.2f}; Spearman(sr, A) {spearmanr(x.mag, z.sr)[0]:+.2f}, Spearman(sr, L) {spearmanr(x.mag, z.L)[0]:+.2f}; "
          f"in-plane {x.mag.min():.2f}-{x.mag.max():.2f} mm/yr, median {x.mag.median():.2f}")
    k = z.grp == "main"
    print(f"{kk} dextral rate of the main traces by latitude band (mm/yr, length-weighted):")
    for lo, hi in [(-38, -40), (-40, -42), (-42, -44), (-44, -46), (-46, -48)]:
        m = k & (z.lat <= lo) & (z.lat > hi)
        print(f"  {-lo}-{-hi} S: {np.sum(x.dex[m] * z.L[m]) / z.L[m].sum():.2f} ({m.sum()} traces)")
    dexA = np.where(z.rake.abs() > 90, 1, -1)
    bad = x.index[np.sign(x.dex) != dexA]
    print(f"{kk} strike-slip sense differs from A on {len(bad)}: {', '.join(bad)}")

# south of 45 S, fault by fault
s = rel[z.south].join(z[["name", "strike", "L", "sr", "lat"]]).sort_values("lat", ascending=False)
print(f"\nsouth of 45 S\n{s.round(2).to_string()}")
rel.join(z[["name", "lat", "strike", "L", "grp"]]).to_csv(TR / "rel_all.csv")
