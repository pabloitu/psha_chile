"""b of the four crustal classes (topics 33 O crustal_b_profiles and 33 N crustal_b_arc: trials/crustal_b on the STATS
run, Pablo 26 Nov: clearer legend). The trial's computation redone on the run, since the profiles are in no run and the
trial's code no longer runs on stats-03: the profile likelihood of b per class (the line cut at Mmax, rate refitted,
event counts at the family b), the family b of all crustal classes with its sd, own b at the peak, and b penalised by a
normal prior on the family b with sd the scatter of the own b (and the EPRI moderate prior, 0.6, epri_2012_b p. 5-39);
then the arc with its table (Mw 7.5 complete from 1905, the step that holds Aysén 1960), without that step, and with
the step from 1960: own b per table, the tapered fit with that b held, and the observed cumulative rates (33 N). In
the trial (stats-03) the table had no 7.5 step and the two steps were the alternatives; the run adopted the 1905 step,
so here the alternatives are the step's absence and 1960. The run applies own b to forearc, arc and backarc and the
family b to Patagonia (fits.csv, b_rule)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from stats_common import ST, fits, save

from psha9.common import plots as P
from psha9.stats import extend as E
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

CR = ["forearc", "arc", "backarc", "patagonia"]
LAB = {"forearc": "Forearc", "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia"}
BG = np.arange(0.5, 1.8, 0.002)
EPRI = 0.6
OPT = {"family": "Family b (all crustal classes)", "own": "Own b", "pen_scatter": "Penalised, prior sd = scatter of own b",
       "pen_epri": f"Penalised, EPRI moderate prior (sd {EPRI:g})"}
OPT_COL = [P.SERIES[0], P.SERIES[1], P.SERIES[2], P.SERIES[5]]

info, cat, dat, U, d, te, T, dec = E.setup(ST)
m, t, sig = d.mw.to_numpy(), d.t.to_numpy(), d.mw_sigma.to_numpy()
x = fits()
bf = float(x[(x.unit == "crustal") & (x["shape"] == "trunc")].b.iloc[0])
bf_sd = float(x[(x.unit == "crustal") & (x["shape"] == "taper")].b_sd.iloc[0])


def profile(u, tb):
    w = d["W_" + u].to_numpy() * G.magw(sig, bf)
    return np.array([G.fit(m, t, w, tb, te, shape="trunc", top=R.top(d, u), bfix=b)["lnL"] for b in BG])


def peak(ll):
    i = np.argmax(ll)
    ok = BG[ll >= ll[i] - 0.5]
    return BG[i], (ok.max() - ok.min()) / 2


def taper(u, tb, b):
    """Tapered fit of a unit on a table with b held, as the run makes it (corner from Mmax and b)."""
    top = R.top(d, u)
    return G.fit(m, t, d["W_" + u].to_numpy(), tb, te, sig=sig, shape="taper", top=top, floor=R.F["floor"], bfix=b,
                 corner=round(float(G.kagan_corner(top - G.DM / 2, b)), 3))


tab = {u: R.table_of(U[u], T) for u in CR}
base = [q for q in tab["arc"] if q[0] < 7.5]
arc_tabs = {"1905": tab["arc"], "none": base, "1960": base + [(7.5, 1960)]}
ll = {u: profile(u, tab[u]) for u in CR}
own = {u: peak(ll[u]) for u in CR}
sd = float(np.std([own[u][0] for u in CR], ddof=1))
opts = {u: {"family": (bf, bf_sd), "own": own[u], "pen_scatter": peak(ll[u] - (BG - bf) ** 2 / (2 * sd ** 2)),
            "pen_epri": peak(ll[u] - (BG - bf) ** 2 / (2 * EPRI ** 2))} for u in CR}
la = {k: profile("arc", tb) for k, tb in arc_tabs.items()}
print(f"family b {bf:.3f} ± {bf_sd:.3f}; scatter of own b {sd:.3f}")
for u in CR:
    print(u, {k: f"{b:.3f} ± {s:.3f}" for k, (b, s) in opts[u].items()}, "run:", x[(x.unit == u) & (x["shape"] == "taper")][["b", "b_sd", "b_rule"]].to_numpy().tolist())

# 33 O: profiles and the b of every option
FG.rc()
col = {u: FG.color(U[u]) for u in CR}
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
a = ax[0]
for u in CR:
    a.plot(BG, ll[u] - ll[u].max(), color=col[u], lw=1.2, label=LAB[u])
for k, ls, lab in (("none", "--", "Arc, no Mw 7.5 step"), ("1960", ":", "Arc, Mw 7.5 from 1960")):
    a.plot(BG, la[k] - la[k].max(), color=col["arc"], lw=1.0, ls=ls, label=lab)
a.axvspan(bf - bf_sd, bf + bf_sd, color="0.6", alpha=0.3, lw=0)
a.axvline(bf, color="0.3", lw=0.8)
bb = np.linspace(0.5, 1.6, 200)
a.plot(bb, -(bb - bf) ** 2 / (2 * sd ** 2), color="0.3", lw=0.8, ls="-.")
h, l = a.get_legend_handles_labels()
h += [(plt.Rectangle((0, 0), 1, 1, color="0.6", alpha=0.3), plt.Line2D([], [], color="0.3", lw=0.8)), plt.Line2D([], [], color="0.3", lw=0.8, ls="-.")]
l += [f"Family b ± 1 sd, {bf:.2f} ± {bf_sd:.2f}", f"Prior on b, sd = scatter of own b, {sd:.2f}"]
a.set(ylim=(-6, 0.3), xlim=(0.5, 1.6), xlabel="b", ylabel="Log-likelihood, relative to its maximum")
a.legend(h, l, fontsize=6, frameon=False, loc="lower center", ncol=2, handlelength=2.2)
a = ax[1]
y = np.arange(4)[::-1]
for j, (k, lab) in enumerate(OPT.items()):
    b, s = (np.array([opts[u][k][i] for u in CR]) for i in (0, 1))
    a.errorbar(b, y + (j - 1.5) * 0.15, xerr=s, fmt="o", ms=4, color=OPT_COL[j], ecolor="0.5", lw=0.6, label=lab)
a.set_yticks(y, [LAB[u] for u in CR])
a.set_xlabel("b (± 1 sd)")
a.legend(fontsize=6, frameon=False, loc="lower right")
fig.tight_layout()
save(fig, "crustal_b_profiles.png")

# 33 N: the arc with its three tables
fig, ax = plt.subplots(figsize=(4.2, 3.4))
TAB = {"1905": ("Mw 7.5 from 1905 (the run's table)", col["arc"]), "none": ("No Mw 7.5 step", "0.25"), "1960": ("Mw 7.5 from 1960", P.SERIES[1])}
for k, (lab, c) in TAB.items():
    b = peak(la[k])[0]
    f = taper("arc", arc_tabs[k], b)
    use = f["T"] > 0
    cum = np.cumsum(np.where(use, f["cnt"] / np.where(use, f["T"], 1), 0.0)[::-1])[::-1]
    s = use & (f["cnt"] > 0)
    xx = np.arange(5.0, f["mmax"] + 0.05, 0.01)
    ax.plot(xx, G.n_ge(f, xx), color=c, lw=1, label=f"{lab}: b {b:.2f}, N(≥ 7) {G.n_ge(f, 7.0):.4f} / yr")
    ax.plot(G.centres()[s], cum[s], "o", ms=2.5, color=c, mec="white", mew=0.3)
    print(k, f"b {b:.3f} N7 {float(G.n_ge(f, 7.0)):.4f} n {f['n']:.1f} corner {f['corner']}")
ax.annotate("Aysén 1960, Mw 7.7", (7.7, 1 / 66), (6.6, 0.05), fontsize=6, arrowprops=dict(arrowstyle="-", lw=0.5))
ax.plot([], [], "o", ms=2.5, color="0.5", mec="white", mew=0.3, label="Observed cumulative rate, per table")
ax.set(yscale="log", ylim=(1e-4, 3), xlim=(4.9, 8.1), xlabel="$M_\\mathrm{w}$", ylabel="Annual rate at and above $M_\\mathrm{w}$")
ax.legend(fontsize=6, frameon=False, loc="lower left", title="Arc, own b per table", title_fontsize=6)
save(fig, "crustal_b_arc.png")
