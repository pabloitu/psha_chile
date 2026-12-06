"""Trial, not used (CAT_04, Pablo 21 Nov): soundness of the classification, every setting scored blind.

Evidence (none is used by the rules it scores):
  lit   events with a literature class, classified by the rules alone (hint withheld); three-class Brier and log score
  mech  events with a mechanism, classified without it; Brier of the interface weight against interface-like (m <= 1)
  rh    matched Riedel-Hornig events inside Chile: our rules with our depths against the same rules with their depths
        (interface, in-slab, crustal totals and mean weight change), and against their own classes (control)
Settings vary one at a time from the chosen one (cat-08): band width, mechanism rule, crustal boundary, depth-sigma
floor, rounding, local Slab2 shift. Block cross-validation by interface segment for the choices that are scored.
Usage: python review.py
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[1] / "calibration"))
import common as K  # noqa: E402
from psha9.stats import depth as DP  # noqa: E402
from psha9.stats.gr import CFG  # noqa: E402

C = K.C
OUT = K.ROOT / "trials/method_review"
CL = ["interface", "in-slab", "crustal"]
c, g0 = K.load()
lim = K.limits()
nb = len(lim) - 1

# labels
hint = c.a6_class_hint.map({q: i for i, q in enumerate(CL)}).to_numpy(float)
lit = np.isfinite(hint) & g0.top.notna().to_numpy() & ~g0.sea.to_numpy() & ~g0.an.to_numpy()
mk = ((g0.mw >= 4.45) & g0.known & (c.depth_kind == "measured").to_numpy() & g0.em.notna() & (g0.top <= C.SI["top"] + 5) & ~g0.sea & ~g0.an
      & ~g0.nonquake).to_numpy()
ymech = (g0.em <= 1).to_numpy(float)
R = CFG["depth"]["rh"]
r = pd.read_csv(K.ROOT / R["file"], usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml", "Type"])
r = r[r.Ml >= R["ml"]]
r["t"] = (pd.to_datetime(r.Date + "T" + r.Time, format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds()
r = r.sort_values("t").reset_index(drop=True)
tq = (pd.to_datetime(c.time.str[:23], format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
k = (g0.known & (c.depth_kind == "measured")).to_numpy() & (tq >= r.t.min() - 60) & (tq <= r.t.max() + 60)
ia, ib = DP.match(tq[k], c.lat.to_numpy()[k], c.lon.to_numpy()[k], r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), R["dt"], R["dd"])
rix, rr = np.flatnonzero(k)[ia], r.iloc[ib].reset_index(drop=True)
keep = g0.top.notna().to_numpy()[rix] & ~g0.sea.to_numpy()[rix] & (rr.Type != "NC").to_numpy() & (rr.Type != "Outerrise").to_numpy()
rix, rr = rix[keep], rr[keep].reset_index(drop=True)
rlab = rr.Type.map({"Interplate": 0, "Intraslab": 1, "Crustal": 2}).to_numpy()
print("labels: literature", int(lit.sum()), "| mechanisms", int(mk.sum()), "| Riedel-Hornig matched", len(rix))


def rhgeo(g):
    h = g.copy()
    h.loc[h.index[rix], "z"] = -rr.Dep.to_numpy()
    h.loc[h.index[rix], "sig"] = np.maximum(np.nan_to_num(rr.Dep_Error.to_numpy(), nan=2.0), 2.0)
    h["d"] = h.z - h.top
    return h


def brier3(P, y):
    Y = np.eye(3)[y.astype(int)]
    return np.mean(((P - Y) ** 2).sum(1)), -np.mean(np.log(np.clip(P[np.arange(len(y)), y.astype(int)], 0.01, 1)))


def run(name, g=None, cfg=None, **kw):
    """Scores of one setting. cfg: temporary config changes {(section, key): value}."""
    g = g0 if g is None else g
    sec_ = {"SI": C.SI, "SC": C.SC}
    old = []
    for (sn, key), v in (cfg or {}).items():
        old.append((sn, key, sec_[sn][key]))
        sec_[sn][key] = v
    if "sig_min" in kw:
        s0 = kw.pop("sig_min")
        g = g.copy()
        g["sig"] = np.where(g.known, np.maximum(c.depth_sigma.fillna(s0).to_numpy(), s0), np.nan)
    o = C.classify(g, **kw)[0]
    A = o[["a_interface", "a_inslab", "a_crustal"]].to_numpy()
    Am = C.classify(g, **dict(kw, mech=False))[0].a_interface.to_numpy()
    Or = C.classify(rhgeo(g), **kw)[0][["a_interface", "a_inslab", "a_crustal"]].to_numpy()
    for sn, key, v in old:
        sec_[sn][key] = v
    row = {"setting": name}
    L = lit & (A.sum(1) > 0.5)
    P = A[L] / A[L].sum(1, keepdims=True)
    row["lit_n"], (row["lit_brier"], row["lit_log"]) = int(L.sum()), brier3(P, hint[L])
    row["lit_acc"] = np.mean(P.argmax(1) == hint[L])
    row["_lit_ev"] = ((P - np.eye(3)[hint[L].astype(int)]) ** 2).sum(1)
    row["_mech_ev"] = (Am[mk] - ymech[mk]) ** 2
    row["mech_brier"] = np.mean((Am[mk] - ymech[mk]) ** 2)
    W, W2 = A[rix], Or[rix]
    for j, q in enumerate(CL):
        row[f"rh_ratio_{q}"] = W[:, j].sum() / max(W2[:, j].sum(), 1e-9)
    row["rh_mean_change"] = np.abs(W - W2).sum(1).mean() / 2
    row["rh_type_brier"] = brier3(np.clip(W / np.maximum(W.sum(1, keepdims=True), 1e-9), 0, 1), rlab)[0]
    m = (g0.mw >= 4.45).to_numpy()
    for j, q in enumerate(CL):
        row[f"total_{q}"] = o[["w_interface", "w_inslab", "w_crustal"][j]].to_numpy()[m].sum()
    blk = K.blocks(g0.lat.to_numpy(), lim)
    row["_lit_blk"] = [brier3(P[blk[L] == i], hint[L][blk[L] == i])[0] if (blk[L] == i).sum() >= 5 else np.nan for i in range(nb)]
    row["_mech_blk"] = [np.mean((Am[mk & (blk == i)] - ymech[mk & (blk == i)]) ** 2) for i in range(nb)]
    return row


SI, SC = C.SI, C.SC
rows = [run("chosen (cat-08)")]
for w in (10.0, 12.5, 20.0):
    rows.append(run(f"band ± {w:g} km", w=w))
rows.append(run("mechanism: hard cut at m = 1", near=0.0))
rows.append(run("mechanism: no mechanism", mech=False))
rows.append(run("mechanism factor 2", cfg={("SI", "lr"): 2.0}))
rows.append(run("mechanism factor 8", cfg={("SI", "lr"): 8.0}))
rows.append(run("crustal: fade ± 20 km", cfg={("SC", "diff"): [-20.0, 20.0]}))
rows.append(run("crustal: Moho 30 km", cfg={("SC", "moho"): 30.0}))
rows.append(run("crustal: Moho 50 km", cfg={("SC", "moho"): 50.0}))
for s in (3.0, 8.0):
    rows.append(run(f"depth sigma floor {s:g} km", sig_min=s))
rows.append(run("no rounding (weights as computed)", hard=None))
rows.append(run("rounding at 0.9", hard=0.9))
T = pd.DataFrame(rows)
T.drop(columns=[q for q in T if q.startswith("_")]).round(4).to_csv(OUT / "scores.csv", index=False)
pd.set_option("display.width", 300, "display.max_columns", 30)
print(T.drop(columns=[q for q in T if q.startswith("_")]).round(3).to_string(index=False))
pd.to_pickle(T, OUT / "scores.pkl")

# alternatives that use Riedel-Hornig (scored on the literature and mechanism labels only; the rh columns are not blind)
X = pd.read_csv(OUT / "matched_depths.csv")
S = X.groupby(["src", "off"]).dz.agg(n="size", med="median", iqr=lambda v: np.subtract(*np.percentile(v, [75, 25])))
S = S[S.n >= 30]
S["sig"] = np.hypot(S.med, S.iqr / 1.349)
S.round(2).to_csv(OUT / "depth_error_by_source.csv")
print(S.round(1).to_string())
key = list(zip(c.depth_src.to_numpy(), c.offshore.to_numpy()))
med = np.array([S.med.get(q, 0.0) for q in key])
sgs = np.array([S.sig.get(q, np.nan) for q in key])


def shifted(g, z=None, sig=None, top=None):
    h = g.copy()
    if z is not None:
        h["z"] = z
    if sig is not None:
        h["sig"] = sig
    if top is not None:
        h["top"] = top
    h["d"] = h.z - h.top
    return h


kn = g0.known.to_numpy()
rows2 = [run("depths debiased by source (against Riedel-Hornig)", g=shifted(g0, z=np.where(kn, np.maximum(g0.z - med, 0.5), np.nan)))]
rows2.append(run("depth sigma = bias and spread by source", g=shifted(g0, sig=np.where(kn, np.fmax(g0.sig, sgs), np.nan))))
O = pd.read_csv(OUT / "rh_offset.csv")
O = O[(O.mode_p95 - O.mode_p05) <= 5]
off = np.interp(-g0.lat.to_numpy(), -O.lat.to_numpy()[::-1], O["mode"].to_numpy()[::-1], left=0, right=0)
off = np.where((g0.lat > -17.5) | (g0.lat < -35.5), 0, off)
rows2.append(run("Slab2 shifted to the Riedel-Hornig interface mode", g=shifted(g0, top=g0.top + off)))
rows2.append(run("sigma by source + no rounding", g=shifted(g0, sig=np.where(kn, np.fmax(g0.sig, sgs), np.nan)), hard=None))
T2 = pd.DataFrame(rows2)
T = pd.concat([T, T2], ignore_index=True)
T.drop(columns=[q for q in T if q.startswith("_")]).round(4).to_csv(OUT / "scores.csv", index=False)
pd.to_pickle(T, OUT / "scores.pkl")
print(T2.drop(columns=[q for q in T2 if q.startswith("_")]).round(3).to_string(index=False))

# paired bootstrap of the blind scores against the chosen setting
rng = np.random.default_rng(7)
ref = T.iloc[0]
bt = []
for _, q in T.iloc[1:].iterrows():
    o = {"setting": q.setting}
    for lab in ("lit", "mech"):
        dlt = q[f"_{lab}_ev"] - ref[f"_{lab}_ev"]
        b = [dlt[rng.integers(0, dlt.size, dlt.size)].mean() for _ in range(2000)]
        o[f"{lab}_diff"], o[f"{lab}_p05"], o[f"{lab}_p95"] = dlt.mean(), *np.percentile(b, [5, 95])
    bt.append(o)
B = pd.DataFrame(bt)
B.round(4).to_csv(OUT / "bootstrap_vs_chosen.csv", index=False)
print(B.round(3).to_string(index=False))
