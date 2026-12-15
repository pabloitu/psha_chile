"""Hazard figures of the 9 Dec deck, replotted from the tables of haz-08, haz-09 and csn-01 (nothing is computed).

Run from psha_chile9 with the psha9 environment:
    PYTHONPATH=src python ../presentations/261209_sergio/figs/haz.py
"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D

from psha9.common.plots import FAMILY_COLOR, INK, apply, darkgrid, maps as M

OUT = Path(__file__).resolve().parents[1] / "figures"
R = M.ROOT / "runs"
M.CFG["basemap_trench"] = "data/raw/basemaps/basemap_chile_2026-11-21/basemap_gray_trench.tif"
CITY = {"Arica": (-70.31, -18.48), "Iquique": (-70.14, -20.21), "Antofagasta": (-70.40, -23.65),
        "Copiapó": (-70.33, -27.37), "La Serena": (-71.25, -29.90), "Valparaíso": (-71.62, -33.05),
        "Santiago": (-70.65, -33.45), "Concepción": (-73.05, -36.83), "Valdivia": (-73.25, -39.81),
        "Puerto Montt": (-72.94, -41.47)}


def grid():
    """haz-09 PGA 475 yr per GMM set joined to the CSN columns of csn-01, one row per grid site."""
    c = pd.read_csv(R / "compare/csn-01/tables/grid.csv")[["name", "csn_published_475", "theirs_csn_interface_475"]]
    g = None
    for s in ("proposed", "csn_nga"):
        x = pd.read_csv(R / f"hazard/haz-09/tables/grid_{s}.csv")
        x = x[x.imt == "PGA"][["name", "lon", "lat", "mean_475", "interface_mean_475", "inslab_mean_475"]]
        x = x.rename(columns={k: f"{s}_{k}" for k in x.columns[3:]})
        g = x if g is None else g.merge(x.drop(columns=["lon", "lat"]), on="name")
    return g.merge(c, on="name")


def ratio_map(g, z, name, label, south=-44.6, n=2, width=5.2, size=11):
    """Ratio z on the grid north of `south`, in n latitude bands side by side on the gray basemap with the trench."""
    apply(size=size)
    k = g.lat >= south
    g, z = g[k].reset_index(drop=True), np.asarray(z)[k]
    lo, la = np.round((g.lon - g.lon.min()) / 0.05).astype(int), np.round((g.lat - g.lat.min()) / 0.05).astype(int)
    xs = g.lon.min() + (np.arange(lo.max() + 2) - 0.5) * 0.05
    ys = g.lat.min() + (np.arange(la.max() + 2) - 0.5) * 0.05
    a = np.full((len(ys) - 1, len(xs) - 1), np.nan)
    a[la, lo] = z
    pad, es = 0.4, []
    for b in M.bands(n, [g.lon.min() - pad, g.lon.max() + pad, g.lat.min() - pad, g.lat.max() + pad]):
        x = g[(g.lat <= b[3]) & (g.lat >= b[2])]
        es.append([x.lon.min() - 1.6, x.lon.max() + pad, b[2], b[3]])
    bx = [M.box(e) for e in es]
    ws, h = [b[1] - b[0] for b in bx], bx[0][3] - bx[0][2]
    gap, cb = 0.06, 0.95
    ph = (width - (n - 1) * gap) * h / sum(ws)
    fig = plt.figure(figsize=(width, ph + cb))
    gs = fig.add_gridspec(1, n, width_ratios=ws, left=0, right=1, top=1, bottom=cb / (ph + cb), wspace=gap / (width / n))
    norm = LogNorm(0.5, 2.0)
    for i, e in enumerate(es):
        ax = M.domain_map(fig, (gs[i],), e, labels="inside", trench=True)
        pc = ax.pcolormesh(xs, ys, a, transform=M.PC, cmap="RdBu_r", zorder=1.5, shading="flat", norm=norm, alpha=0.9)
        for c, (x, y) in CITY.items():
            if e[2] < y < e[3]:
                ax.plot(x, y, "o", ms=3.2, mfc="white", mec=INK, mew=0.7, transform=M.PC, zorder=5)
                ax.text(x - 0.5, y + (0.3 if c == "La Serena" else 0), c, transform=M.PC, ha="right", va="center",
                        fontsize=size - 2, color=INK, zorder=5)
    cax = fig.add_axes([0.12, 0.68 * cb / (ph + cb), 0.76, 0.09 * cb / (ph + cb)])
    c = fig.colorbar(pc, cax=cax, orientation="horizontal", extend="both")
    tk = [0.5, 0.67, 0.8, 1, 1.25, 1.5, 2]
    c.set_ticks(tk, labels=[f"{x:g}" for x in tk])
    c.ax.minorticks_off()
    c.set_label(label)
    fig.savefig(OUT / f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)


def sites():
    """PGA 475 yr at the 25 sites: the CSN as published, the CSN interface on our setup, ours per family with the
    CSN's subduction GMMs, and the model's total (haz-08, csn-01)."""
    h = pd.read_csv(R / "hazard/haz-08/tables/hazard_models.csv")
    h = h[(h.imt == "PGA") & (h.poe > 0.002)]
    t = pd.read_csv(R / "hazard/haz-08/tables/hazard.csv")
    t = t[(t.imt == "PGA") & (t.poe > 0.002)].pivot_table(index="site", columns=["gmm", "model"], values="mean")
    s = pd.read_csv(R / "hazard/haz-08/tables/csn.csv")
    s = s[(s.imt == "PGA") & (s.poe > 0.002)].set_index("site")
    g = pd.read_csv(R / "compare/csn-01/tables/grid.csv")
    c = pd.read_csv(R / "data/data-09/sites_cities.csv")[["name", "lon", "lat"]]
    ex = re.findall(r"\{name: ([^,]+), lon: ([-\d.]+), lat: ([-\d.]+)\}", (M.ROOT / "config/hazard.yaml").read_text())
    c = pd.concat([c, pd.DataFrame(ex, columns=["name", "lon", "lat"]).astype({"lon": float, "lat": float})])
    c = c.drop_duplicates("name").set_index("name")
    i = h[h.family == "interface"].pivot_table(index="site", columns="gmm_id", values="mean")
    four = [k for k in i.columns if any(x in k for x in ("Idini", "MontalvaEtAl2017", "Youngs", "ZhaoEtAl2016"))]
    out = []
    for n in t.index.intersection(c.index):
        d = np.hypot((g.lon - c.lon[n]) * np.cos(np.radians(c.lat[n])), g.lat - c.lat[n])
        out.append(dict(site=n, lat=c.lat[n], csn=s.csn_g.get(n), csn_if=g.theirs_csn_interface_475[d.idxmin()],
                        our_if=i.loc[n, four].mean(), our_is=t[("csn_nga", "inslab")][n],
                        our_all=t[("csn_nga", "all")][n], model=t[("proposed", "all")][n]))
    out = pd.DataFrame(out).sort_values("lat", ascending=False).reset_index(drop=True)
    out.to_csv(OUT / "csn_sites.csv", index=False, float_format="%.3f")
    return out


def why(d, names, name="csn_why", figsize=(6.0, 4.3), size=13):
    """Per site, north to south: the interface of the two models with the same GMMs, our in-slab, and the totals."""
    apply(size=size)
    d = d.set_index("site").loc[names]
    fig, ax = plt.subplots(figsize=figsize)
    y = np.arange(len(d))[::-1]
    bl, rd = FAMILY_COLOR["interface"], FAMILY_COLOR["in-slab"]
    ax.hlines(y, d.csn, d.our_all, color="0.55", lw=1.2, zorder=1)
    ax.plot(d.csn_if, y + 0.2, "s", ms=7, mfc="none", mec=bl, mew=1.8)
    ax.plot(d.our_if, y + 0.2, "o", ms=7, color=bl)
    ax.plot(d.our_is, y - 0.2, "o", ms=7, color=rd)
    ax.plot(d.csn, y, "s", ms=8.5, mfc="white", mec=INK, mew=1.8)
    ax.plot(d.our_all, y, "o", ms=8.5, color=INK)
    ax.set_yticks(y, d.index)
    ax.set(xlabel="PGA 475 yr $[g]$", xlim=(0.3, 1.7), ylim=(-0.6, len(d) - 0.4))
    ax.tick_params(axis="y", length=0)
    darkgrid(ax, minor=False)
    ax.grid(False, axis="y")
    hs = [Line2D([], [], ls="", marker="s", ms=7, mfc="none", mec=bl, mew=1.8, label="Interface, CSN sources"),
          Line2D([], [], ls="", marker="o", ms=7, color=bl, label="Interface, our sources"),
          Line2D([], [], ls="", marker="o", ms=7, color=rd, label="In-slab, our sources"),
          Line2D([], [], ls="", marker="s", ms=8.5, mfc="white", mec=INK, mew=1.8, label="Total, CSN published"),
          Line2D([], [], ls="", marker="o", ms=8.5, color=INK, label="Total, our sources")]
    fig.legend(handles=hs, loc="lower center", ncol=3, fontsize=size - 2.5, columnspacing=1.2, handletextpad=0.2)
    fig.subplots_adjust(left=0.27, right=0.98, top=0.98, bottom=0.3)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


def allsites(d, name="csn_allsites", figsize=(6.4, 6.6), size=12):
    """Backup: every site north to south, the CSN as published, ours with the CSN's subduction GMMs, and the model."""
    apply(size=size)
    d = d[d.lat > -46].set_index("site")
    fig, ax = plt.subplots(figsize=figsize)
    y = np.arange(len(d))[::-1]
    ax.hlines(y, d.csn, d.model, color="0.55", lw=1.0, zorder=1)
    ax.plot(d.csn, y, "s", ms=7, mfc="white", mec=INK, mew=1.6, label="CSN published")
    ax.plot(d.our_all, y, "o", ms=7, mfc="white", mec="#e0641e", mew=1.8, label="Our sources, CSN subduction GMMs")
    ax.plot(d.model, y, "o", ms=7, color=INK, label="Our model")
    ax.set_yticks(y, d.index)
    ax.set(xlabel="PGA 475 yr $[g]$", ylim=(-0.7, len(d) - 0.3))
    ax.tick_params(axis="y", length=0)
    darkgrid(ax, minor=False)
    ax.grid(False, axis="y")
    fig.legend(loc="lower center", ncol=3, fontsize=size - 2.5, columnspacing=1.0, handletextpad=0.2)
    fig.subplots_adjust(left=0.27, right=0.98, top=0.99, bottom=0.13)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    g = grid()
    ratio_map(g, g.csn_nga_mean_475 / g.csn_published_475, "csn_ratio",
              "PGA 475 yr, our sources with the CSN's subduction\nGMMs over the CSN model as published")
    ratio_map(g, g.proposed_mean_475 / g.csn_published_475, "csn_ratio_model",
              "PGA 475 yr, our model over the CSN model as published")
    d = sites()
    why(d, ["Chañaral", "Copiapó", "Huasco coast", "La Serena", "Fray Jorge coast", "Ovalle", "Los Vilos"])
    allsites(d)
    for s in ("III-IV", "all"):
        k = (g.lat > -32.2) & (g.lat < -26) if s == "III-IV" else g.lat > -38
        for c in ("csn_nga", "proposed"):
            q = (g[f"{c}_mean_475"] / g.csn_published_475)[k].quantile([0.05, 0.5, 0.95])
            print(s, c, q.round(2).tolist())
