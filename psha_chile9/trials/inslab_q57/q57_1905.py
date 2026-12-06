"""Trial, not used (Q-57, Pablo 27 Nov): the split calibration and the fields with the completeness windows from 1905
only: the historical steps 7.5 from 1830 and 8.5 from 1550 replaced by 7.0 from 1905, so every event of Mw >= 7 is
a rate over its years since 1905. Both declusterings (nearest neighbour, Gardner–Knopoff); n = 1-100; the fields of
shallow + intermediate for n = 3, 4, 5 against the windows with the historical steps."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psha9.inslab import build as B, common as C, smooth as S  # noqa: E402
from psha9.common.plots import CLASS_COLOR, CLASS_NAME, apply  # noqa: E402

sys.path.insert(0, C.CFG["figs"]["pituplots"])
from pituplots.maps import dress_map  # noqa: E402

SPLITS, CANDS, NS, Y0 = [2000.0, 2005.0, 2010.0, 2015.0], [1, 2, 3, 4, 5, 7, 10, 15, 25, 50, 100], [3, 4, 5], 1905.0
OPTS = ["nn", "gk"]
R = C.runs()
full = C.full_table(R)
d_hist = B.events(R)
C.full_table = lambda R: [(m, y) for m, y in full if y >= Y0]
d = B.events(R)
print("table from 1905:", C.full_table(R))
ch = d_hist.yc != d.yc
print("events whose window changes:", int((ch & d.complete).sum()), d[ch & d.complete][["time", "mw"]].values.tolist())
g = pd.read_csv(R["stats"] / "depth_cells.csv")

t = pd.concat([B.calibration(d, g, split=s, cands=CANDS, patterns=OPTS)[0] for s in SPLITS], ignore_index=True)
t.to_csv(H / "q57_1905_loglik.csv", index=False)
p = t[t.n.isin([2, 3, 4, 5, 7])].pivot_table(index=["option", "unit", "split"], columns="n", values="dloglik").round(2)
p.to_csv(H / "q57_1905_table.csv")
print(p.to_string())
best = t[t.best_all].pivot_table(index=["option", "unit"], columns="split", values="n")
print(best.to_string())

apply(9)
units = list(C.CLASSES) + ["family"]
fig, axs = plt.subplots(2, 4, figsize=(17, 8), sharey=True, sharex=True, layout="constrained")
for i, o in enumerate(OPTS):
    for ax, u in zip(axs[i], units):
        for s, ls in zip(SPLITS, ["-", "--", "-.", ":"]):
            q = t[(t.option == o) & (t.unit == u) & (t.split == s)].sort_values("n")
            col = CLASS_COLOR.get(u, "0.3")
            ax.plot(q.n, q.dloglik, ls, marker="o", ms=4, color=col, label=f"test from {s:.0f} ({q.test.iloc[0]:.0f})")
            b = q[q.best_all]
            ax.plot(b.n, b.dloglik, "o", ms=9, mfc="none", mec=col, mew=1.4)
        ax.set_xscale("log")
        ax.set_xticks(CANDS, [str(n) for n in CANDS])
        ax.minorticks_off()
        ax.set_ylim(-30, 2)
        ax.set_title(f"{CLASS_NAME.get(u, 'all in-slab (family)')}, {'nearest neighbour' if o == 'nn' else 'Gardner–Knopoff'}")
        ax.legend(fontsize=7, loc="lower right", frameon=False)
    axs[i, 0].set_ylabel("test log-likelihood − best")
for ax in axs[1]:
    ax.set_xlabel("kernel n")
fig.suptitle("Q-57: kernel calibration, completeness windows from 1905 only, four splits (circled: maximum)", x=0.01, ha="left")
fig.savefig(H / "q57_1905_splits.png", dpi=150)

F = {}
for o in OPTS:
    for hist, dd in (("1905", d), ("hist", d_hist)):
        for n in NS:
            tot = np.zeros(len(g))
            for c in ("intraslab_shallow", "intraslab_intermediate"):
                e = B.sel(dd, c, o, until=dd.attrs["te"])
                f = S.field(e.lon, e.lat, e.w, S.bandwidth(e.lon, e.lat, n), g.lon, g.lat)
                tot += f / f.sum() * C.fit(R, c)["rate"]
            F[(o, hist, n)] = tot
pd.DataFrame({"lon": g.lon, "lat": g.lat, **{f"{o}_{h}_n{n}": v for (o, h, n), v in F.items()}}).to_csv(
    H / "q57_1905_fields.csv", index=False, float_format="%.6e")
rows = []
for o in OPTS:
    for n in NS:
        a, b = F[(o, "1905", n)], F[(o, "hist", 5)]
        rows.append(dict(option=o, n=n, ratio_p05=np.percentile(a / b, 5), ratio_p50=np.percentile(a / b, 50),
                         ratio_p95=np.percentile(a / b, 95), half_rate_cells=int((np.sort(a)[::-1].cumsum() < 0.5 * a.sum()).sum())))
x = pd.DataFrame(rows).round(3)
x.to_csv(H / "q57_1905_fields_summary.csv", index=False)
print("fields from 1905 against is-01 (with historical steps, n = 5):")
print(x.to_string(index=False))

pc = ccrs.PlateCarree()
base = ROOT / C.CFG["figs"]["basemap"]
cities = C.cities()
fig = plt.figure(figsize=(17, 17), layout="constrained")
for i, o in enumerate(OPTS):
    panels = [(F[(o, "1905", n)], f"n = {n}") for n in NS] + [(F[(o, "1905", 4)] / F[(o, "hist", 5)], "n = 4 from 1905 / is-01"),
                                                             (F[(o, "1905", 5)] / F[(o, "hist", 5)], "n = 5 from 1905 / is-01")]
    for j, (v, tt) in enumerate(panels):
        ax = fig.add_subplot(2, 5, 5 * i + j + 1, projection=pc)
        dress_map(ax, [-76.0, -63.0, -44.0, -15.0], basemap=str(base), gridlines=j == 0)
        r = "/" in tt
        s = ax.scatter(g.lon, g.lat, c=v if r else np.log10(v), s=3.2, marker="s", lw=0, transform=pc, rasterized=True, zorder=3,
                       cmap="RdBu_r" if r else "magma_r",
                       norm=matplotlib.colors.LogNorm(0.5, 2.0) if r else matplotlib.colors.Normalize(-5.5, -2.0))
        for lo, la in cities.values():
            ax.plot(lo, la, "k^", ms=3, transform=pc, zorder=4)
        fig.colorbar(s, ax=ax, orientation="horizontal", shrink=0.85, pad=0.02, label="ratio" if r else "log₁₀ N(≥ 5) per cell and year")
        ax.set_title(f"{'NN' if o == 'nn' else 'GK'}: {tt}", fontsize=11)
fig.suptitle("Q-57: in-slab pattern (shallow + intermediate), completeness windows from 1905; top nearest neighbour, bottom Gardner–Knopoff", x=0.01, ha="left")
fig.savefig(H / "q57_1905_fields.png", dpi=120)
