"""Trial, not used: Potin depth errors by each method, scored on independent depths of the same events.
References: GCCEL (Bergman et al. 2023; depth error per event, mostly 3 km) and Riedel-Hornig et al. (2026; NonLinLoc
68 % error per event). For each method: share of |dz| within 1 sigma (68 % if calibrated), median |z|, mean Gaussian
log-likelihood of dz (higher: better), Spearman rank correlation of sigma with |dz| (does sigma tell good from bad
depths), with sigma_total^2 = sigma^2 + sigma_ref^2. dz = Potin depth - reference depth."""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

H = Path(__file__).parent
ROOT = H.parents[2]
sys.path.insert(0, str(ROOT / "src"))
from psha9.stats import depth as DP  # noqa: E402

PY_T = lambda s: (pd.to_datetime(s, format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()


def nll(p):
    rows = []
    for f in glob.glob(str(H / f"nll/pass_{p}/*/loc/*.sum.grid0.loc.hyp")):
        for b in open(f).read().split("END_NLLOC"):
            if "PUBLIC_ID" not in b or '"LOCATED"' not in b:
                continue
            i = int(b.split("PUBLIC_ID")[1].split()[0].split("_")[1])
            s = b.split("STATISTICS")[1].split("\n")[0].split()
            g = b.split("GEOGRAPHIC")[1].split("\n")[0].split()
            q = b.split("QML_OriginQuality")[1].split("\n")[0].split()
            rows.append(dict(i=i, z_nll=float(g[g.index("Depth") + 1]), sz=np.sqrt(float(s[s.index("ZZ") + 1])),
                             gap=float(q[q.index("azGap") + 1]), dmin=float(q[q.index("minDist") + 1])))
    return pd.DataFrame(rows).drop_duplicates("i").set_index("i")


def sigmas():
    p = pd.read_csv(H / "nll/potin_events.csv").set_index("i")
    lin = pd.read_csv(H / "nll/linear_errors.csv").set_index("i")
    from psha9.catalog import locate
    off = locate.offshore(p.lon.to_numpy(), p.lat.to_numpy())
    tab = pd.Series(locate.sigma(np.full(len(p), "potin", object), p.z.to_numpy(), off, np.zeros(len(p), bool))[0], index=p.index)
    p["off"] = off
    S = pd.DataFrame({"table (cat-08)": tab, "linearized a priori": lin.sz_prior, "linearized a posteriori": lin.sz_post}, index=p.index)
    if (H / "nll/boot_errors.csv").exists():
        S["bootstrap (p2 settings)"] = pd.read_csv(H / "nll/boot_errors.csv").set_index("i").sz_boot
    for k in ("p1", "p2", "p3", "p4"):
        if glob.glob(str(H / f"nll/pass_{k}/*/loc/*.sum.grid0.loc.hyp")):
            n = nll(k)
            S[f"NonLinLoc {k}"] = n.sz
            p[f"gap_{k}"], p[f"dmin_{k}"] = n.gap, n.dmin
    return p, S


def refs(p):
    t = PY_T(p.t0.astype(str))
    g = pd.read_csv(ROOT / "data/raw/catalog/gccel_2026-11-11_events.csv")
    g = g[g.depth_fixed.astype(str) != "True"]
    g = g.assign(t=PY_T(g.time)).sort_values("t")
    ia, ib = DP.match(t, p.lat.to_numpy(), p.lon.to_numpy(), g.t.to_numpy(), g.lat.to_numpy(), g.lon.to_numpy(), 10.0, 50.0)
    G = pd.DataFrame({"i": p.index[ia], "zr": g.depth.to_numpy()[ib], "sr": g.depth_err.fillna(3.0).to_numpy()[ib], "ref": "GCCEL"})
    r = pd.read_csv(ROOT / "data/raw/faults/riedel_hornig_primary_2026-11-14.csv", usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml"])
    r = r[r.Ml >= 2.5]
    r = r.assign(t=PY_T(r.Date + "T" + r.Time)).sort_values("t")
    ia, ib = DP.match(t, p.lat.to_numpy(), p.lon.to_numpy(), r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), 10.0, 50.0)
    R = pd.DataFrame({"i": p.index[ia], "zr": -r.Dep.to_numpy()[ib], "sr": r.Dep_Error.clip(0, 20).fillna(0).to_numpy()[ib], "ref": "Riedel-Hornig"})
    s = pd.read_csv(H.parent / "sippl_2018/IPOC_seismicity_catalogue_2007_2014.txt", sep=r"\s+", comment="#", header=None,
                    names=["y", "mo", "d", "h", "mi", "s", "lat", "lon", "z", "ml", "c"])
    s = s[s.ml >= 2.5]
    ts = pd.to_datetime(s[["y", "mo", "d", "h", "mi"]].rename(columns={"y": "year", "mo": "month", "d": "day", "h": "hour", "mi": "minute"}))
    s = s.assign(t=(ts - pd.Timestamp("1970-01-01")).dt.total_seconds() + s.s).sort_values("t")
    ia, ib = DP.match(t, p.lat.to_numpy(), p.lon.to_numpy(), s.t.to_numpy(), s.lat.to_numpy(), s.lon.to_numpy(), 10.0, 50.0)
    Q = pd.DataFrame({"i": p.index[ia], "zr": s.z.to_numpy()[ib], "sr": 0.0, "ref": "Sippl 2018 (no error)"})
    return pd.concat([G, R, Q], ignore_index=True)


def score(dz, s, sr):
    v = np.sqrt(s ** 2 + sr ** 2)
    z = dz / v
    ok = np.isfinite(z)
    dz, v, z, s = dz[ok], v[ok], z[ok], s[ok]
    return dict(n=int(ok.sum()), med_sigma=np.median(s), within_1sigma=np.mean(np.abs(z) <= 1), med_absz=np.median(np.abs(z)),
                loglik=np.mean(-0.5 * z ** 2 - np.log(v) - 0.5 * np.log(2 * np.pi)), spearman=spearmanr(s, np.abs(dz))[0])


def main():
    p, S = sigmas()
    M = refs(p)
    print(M.groupby("ref").size().to_dict(), S.notna().sum().to_dict())
    M["dz"] = p.z.reindex(M.i).to_numpy() - M.zr
    rows = []
    full = [k for k in S if not k.startswith("bootstrap")]
    for sub, cols in (("all", full), ("bootstrap sample", list(S))):
        if sub != "all" and len(cols) == len(full):
            continue
        for ref, m in M.groupby("ref"):
            m = m[S[cols].reindex(m.i).notna().all(axis=1).to_numpy()]
            print(f"{sub}, {ref}: {len(m)} events; median dz {np.median(m.dz):.1f} km, median |dz| {np.median(np.abs(m.dz)):.1f} km")
            for k in cols:
                rows.append(dict(set=sub, ref=ref, method=k, **score(m.dz.to_numpy(), S[k].reindex(m.i).to_numpy(), m.sr.to_numpy())))
    for ref, m in M.groupby("ref"):
        q = p.reindex(m.i)
        a = np.abs(m.dz.to_numpy())
        print(f"{ref}: Spearman |dz| with RMS {spearmanr(q.rms, a, nan_policy='omit')[0]:.2f}, normalized RMS {spearmanr(q.rmsn, a, nan_policy='omit')[0]:.2f}")
        k = [c for c in p if c.startswith("dmin_")]
        if k:
            r = q[k[-1]].to_numpy() / np.maximum(q.z.to_numpy(), 1.0)
            ok = np.isfinite(r)
            print(f"   closest station / depth: Spearman {spearmanr(r[ok], a[ok])[0]:.2f}; median |dz| ratio <= 1.4: {np.median(a[ok][r[ok] <= 1.4]):.1f} km "
                  f"({(r[ok] <= 1.4).sum()}), > 1.4: {np.median(a[ok][r[ok] > 1.4]):.1f} km ({(r[ok] > 1.4).sum()})")
    O = pd.DataFrame(rows).round(3)
    O.to_csv(H / "compare_scores.csv", index=False)
    print(O.to_string(index=False))
    M.to_csv(H / "compare_matched.csv", index=False)
    S.to_csv(H / "sigmas.csv")


if __name__ == "__main__":
    main()
