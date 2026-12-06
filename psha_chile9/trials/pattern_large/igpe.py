"""Trial, not used (IS_05): information gain per earthquake of the in-slab pattern over a spatially uniform pattern,
IG = (LL - LL_unif) / N_t = ln G (helmstetter_2007 eq. 9; werner_2011 eq. 9, p. 1634), in nats, each target at its
in-slab weight. One panel per partition (prospective: learn 1964 to T, targets from T; leave one out) and target
magnitude; power 1.5 and 2.0; band: 95 % interval from resampling the target events of that panel.

Reads calib2_prospective.csv.gz, calib2_loo.csv.gz. Writes igpe_<group>.png, igpe.csv.
Usage: python trials/pattern_large/igpe.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
MM = [5.5, 6.0, 6.5]
PW = [1.5, 2.0]
NB = 1000
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}
rng = np.random.default_rng(4)

s = pd.concat([pd.read_csv(H / f"calib2_{x}.csv.gz") for x in ("prospective", "loo")], ignore_index=True)
s = s[s.power.isin(PW)]
s["T"] = s["T"].fillna(0)
x = s.pivot_table(index=["design", "T", "event_id", "mw", "w_sh", "w_im", "u", "n", "power"], columns="cls", values="p").reset_index()
x["together"] = (N[SH] * x[SH] + N[IM] * x[IM]) / (N[SH] + N[IM])
GR = {"together": ("together", None), "shallow": (SH, "w_sh"), "intermediate": (IM, "w_im")}
PARTS = [("prospective", t) for t in (2000.0, 2005.0, 2010.0, 2015.0)] + [("loo", 0.0)]

rows = []
for g, (col, wc) in GR.items():
    for design, T in PARTS:
        for mm in MM:
            q = x[(x.design == design) & (x["T"] == T) & (x.mw >= mm - 0.05)]
            w = q[wc] if wc else q.w_sh + q.w_im
            q = q.assign(w=w, ig=np.log(q[col]) - np.log(q.u))
            q = q[q.w > 0]
            tab = q.pivot_table(index="event_id", columns=["power", "n"], values="ig")
            wt = q.drop_duplicates("event_id").set_index("event_id").w.loc[tab.index].to_numpy()
            c = rng.multinomial(len(wt), np.full(len(wt), 1 / len(wt)), NB)
            v = tab.to_numpy()
            ig = (v * wt[:, None]).sum(0) / wt.sum()
            bs = (c * wt) @ v / (c * wt).sum(1)[:, None]
            lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
            for j, (p, n) in enumerate(tab.columns):
                rows.append(dict(group=g, design=design, T=T, mmin=mm, power=p, n=n, events=len(wt), weight=wt.sum(),
                                 ig=ig[j], lo=lo[j], hi=hi[j]))
D = pd.DataFrame(rows)
D.to_csv(H / "igpe.csv", index=False, float_format="%.4g")

cs = {1.5: "C0", 2.0: "C1"}
for g in GR:
    fig, axs = plt.subplots(3, 5, figsize=(16, 8.5), sharex=True)
    for i, mm in enumerate(MM):
        for j, (design, T) in enumerate(PARTS):
            ax = axs[i, j]
            q = D[(D.group == g) & (D.design == design) & (D["T"] == T) & (D.mmin == mm)]
            for p, r in q.groupby("power"):
                r = r.sort_values("n")
                ax.fill_between(r.n, r.lo, r.hi, color=cs[p], alpha=0.15, lw=0)
                ax.plot(r.n, r.ig, "o-", ms=3, lw=1, color=cs[p], label=f"power {p:g}")
                b = r.loc[r.ig.idxmax()]
                ax.plot(b.n, b.ig, "*", color=cs[p], ms=10, mec="k", mew=0.5)
            lab = f"learn 1964-{int(T)}, targets {int(T)}-2026" if design == "prospective" else "leave one out, 1964-2026"
            ax.set_title(f"{lab}\nMw ≥ {mm:g}, {int(q.events.iat[0])} targets", fontsize=8)
            ax.set_xscale("log")
            ax.axhline(0, color="0.6", lw=0.6)
            ax.tick_params(labelsize=7)
            if j == 0:
                ax.set_ylabel("information gain per earthquake (nats)", fontsize=7)
            if i == 2:
                ax.set_xlabel("n (neighbour)", fontsize=8)
    axs[0, 0].legend(fontsize=7)
    fig.suptitle(f"in-slab pattern '{g}': IG = (LL − LL_uniform) / N over a spatially uniform pattern; floor 2.5 km; "
                 f"star: best n; band: 95 % from resampling targets", fontsize=9)
    fig.tight_layout()
    fig.savefig(H / f"igpe_{g}.png", dpi=140)
print(D[(D.group == "together")].loc[lambda q: q.groupby(["design", "T", "mmin", "power"]).ig.idxmax()]
      [["design", "T", "mmin", "power", "n", "events", "ig", "lo", "hi"]].round(3).to_string(index=False))
