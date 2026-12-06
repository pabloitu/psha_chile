"""Trial, not used (IS_05 rerun): scores of calib2.py. For each design (prospective: every T pooled and each T alone;
leave one out), pattern (shallow, intermediate, the two summed with their fitted rates, the pooled pattern) and
target magnitude (5.5, 6.0, 6.5): the log-likelihood per target weighted by in-slab weight, the probability gain
per target over a uniform pattern, G = exp((LL - LL_unif) / N) (Helmstetter et al. 2007, eq. 9; Werner et al. 2011,
eq. 9, p. 1634), and the difference to the best candidate with a 95 % interval from resampling target events.

Writes calib2_scores.csv, calib2_<group>.png. Usage: python trials/pattern_large/calib2_scores.py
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

MM = [5.5, 6.0, 6.5]
NB = 1000
SH, IM = "intraslab_shallow", "intraslab_intermediate"
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}
rng = np.random.default_rng(1)

s = pd.concat([pd.read_csv(f) for x in ("prospective", "loo") for f in sorted(H.glob(f"calib2_{x}*.csv.gz"))], ignore_index=True)
s["T"] = s["T"].fillna(0)
x = s.pivot_table(index=["design", "T", "event_id", "mw", "w_sh", "w_im", "u", "n", "power"], columns="cls", values="p").reset_index()
x["together"] = (N[SH] * x[SH] + N[IM] * x[IM]) / (N[SH] + N[IM])
GR = {"shallow": (SH, "w_sh"), "intermediate": (IM, "w_im"), "together": ("together", None), "pooled": ("slab", None)}

rows = []
for design in ("prospective", "loo"):
    xd = x[x.design == design]
    wins = [("all T", xd)] + ([(f"T{int(t)}", xd[xd["T"] == t]) for t in sorted(xd["T"].unique())] if design == "prospective" else [])
    for win, xw in wins:
        for mm in MM:
            q = xw[xw.mw >= mm - 0.05]
            for gname, (col, wc) in GR.items():
                w = q[wc] if wc else q.w_sh + q.w_im
                z = q.assign(ll=np.log(q[col]), lu=np.log(q.u), w=w)
                z = z[z.w > 0]
                tab = z.pivot_table(index=["T", "event_id"], columns=["n", "power"], values="ll")
                W = z.drop_duplicates(["T", "event_id"]).set_index(["T", "event_id"]).loc[tab.index]
                wt, lu = W.w.to_numpy(), W.lu.to_numpy()
                ll = (tab.to_numpy() * wt[:, None]).sum(0) / wt.sum()
                b = int(np.argmax(ll))
                ev, inv = np.unique([i[1] for i in tab.index], return_inverse=True)
                c = rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)), NB)[:, inv] if win == "all T" or design == "loo" else None
                dz = tab.to_numpy() - tab.to_numpy()[:, [b]]
                for j, (n, p) in enumerate(tab.columns):
                    lo = hi = np.nan
                    if c is not None:
                        m = (c * wt * dz[:, j]).sum(1) / (c * wt).sum(1)
                        lo, hi = np.percentile(m, [2.5, 97.5])
                    rows.append(dict(design=design, window=win, group=gname, mmin=mm, n=n, power=p, targets=len(tab),
                                     events=len(ev), weight=wt.sum(), ll=ll[j], G=np.exp(ll[j] - (wt * lu).sum() / wt.sum()),
                                     d_best=ll[j] - ll[b], lo=lo, hi=hi, best=j == b))
S = pd.DataFrame(rows)
S.to_csv(H / "calib2_scores.csv", index=False, float_format="%.5g")

B = S[S.best]
print(B[["design", "window", "group", "mmin", "targets", "events", "n", "power", "G"]].round(3).to_string(index=False))
A = S[S.window == "all T"].copy()
A["tie"] = A.hi >= 0
print("\ncandidates whose 95 % interval reaches the best (n range per power):")
for k, q in A[A.tie].groupby(["design", "group", "mmin"]):
    print(k, {p: f"{r.n.min():g}-{r.n.max():g}" for p, r in q.groupby("power")})

# figures: one per group; columns design x target magnitude, lines per power, band = 95 % interval to the best
cs = {1.5: "C0", 2.0: "C1", 2.5: "C3", 3.0: "C4", 3.5: "C5"}
for gname in GR:
    fig, axs = plt.subplots(1, 6, figsize=(16, 3.4), sharex=True)
    for i, (design, dl) in enumerate((("prospective", "prospective, T 2000-2015"), ("loo", "leave one out"))):
        for j, mm in enumerate(MM):
            ax = axs[3 * i + j]
            q = A[(A.design == design) & (A.group == gname) & (A.mmin == mm)]
            for p, r in q.groupby("power"):
                r = r.sort_values("n")
                ax.fill_between(r.n, r.ll - r.d_best + r.lo, r.ll - r.d_best + r.hi, color=cs[p], alpha=0.1, lw=0)
                ax.plot(r.n, r.ll, "o-", ms=3, lw=1, color=cs[p], label=f"power {p:g}")
            b = q.loc[q.ll.idxmax()]
            ax.plot(b.n, b.ll, "k*", ms=10, zorder=5)
            ax.set_xscale("log")
            ax.set_title(f"{dl}\nMw ≥ {mm:g}: {int(b.events)} events, best n {b.n:g}, p {b.power:g}", fontsize=7)
            ax.set_xlabel("n (neighbour)", fontsize=7)
            ax.tick_params(labelsize=6)
    axs[0].set_ylabel("LL per target", fontsize=7)
    axs[0].legend(fontsize=6)
    fig.suptitle(f"in-slab pattern '{gname}', floor 2.5 km; band: 95 % interval of each candidate minus the best (star), drawn from the best", fontsize=8)
    fig.tight_layout()
    fig.savefig(H / f"calib2_{gname}.png", dpi=150)
print("written")
