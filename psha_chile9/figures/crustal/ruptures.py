"""One small map per multi-fault rupture of the final crustal model (cr-21), for picking ruptures for slides and the
manuscript (Pablo, 2 Dec). The reference branch is jump 15 km with the Coulomb filter (j15c): the Liquiñe–Ofqui
whole-fault scenarios that pass the filter and every contiguous run of the Magallanes–Fagnano sections are in the
model (j15c_allowed); the Liquiñe–Ofqui scenarios the filter removes are drawn apart (j15c_not_allowed), with their
rates in the branch without the filter (j15n). Files are ranked by decreasing length, 001 the longest; the tag gives
the length, the traces and the rate-weighted Mw of the SHERIFS branch (psi 0.8, 15 km, Le2010).
Writes figures/out/crustal/ruptures/{j15c_allowed,j15c_not_allowed}/*.png, index.csv and README.md.
Run from psha_chile9 with PYTHONPATH=src: python figures/crustal/ruptures.py [n], n maps per folder for a trial."""
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds

from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.crustal import multifault as MF

RUN = P.ROOT / "runs/crustal/cr-21"
OUT = P.ROOT / P.CFG["out"] / "crustal/ruptures"
JUMP = 15.0
BR = {"lofs": ("LOFS_z15_psi0.8_Le2010_j15{}_x22", 48), "fagnano": ("FAG_z15_psi0.8_Le2010", 7)}
NAME = {"lofs": "Liquiñe–Ofqui", "fagnano": "Magallanes–Fagnano"}
RED, GREY = "#c0141c", "0.25"
WIDTH, DPI = 3.4, 200
EAST = -65.0
BASE = [-79.0, -63.6, -57.5, -35.0]

t0 = time.time()
nmax = int(sys.argv[1]) if len(sys.argv) > 1 else None
P.apply(6.5)

# traces, scenarios and rates
S = {k: MF.system(k, "A") for k in BR}
d = pd.read_csv(RUN / "tables/mf_scenarios.csv")
z = np.load(RUN / "tables/mf_rates.npz", allow_pickle=True)


def rates(name, n):
    """Scenario -> rate row of one SHERIFS branch, by the members SHERIFS wrote back (run r1)."""
    f = next((RUN / "sherifs" / f"{name}_r1" / "ssm").glob("log_b_*/ruptures.txt"))
    mem = [tuple(map(int, l.split("\t")[1].split())) for l in f.read_text().splitlines()[1:]]
    mem = [m for m in mem if len(m) > 1]
    a = z[name][n:]
    assert len(mem) == len(a), name
    return {frozenset(m): r for m, r in zip(mem, a)}


R = {}
for k, (nm, n) in BR.items():
    R[(k, True)] = rates(nm.format("c"), n)
    R[(k, False)] = rates(nm.format("n"), n) if k == "lofs" else {}

q = d[d.jump == JUMP].copy()
q["mem"] = [tuple(map(int, s.split())) for s in q.scenario]
q["names"] = ["; ".join(S[k].name[list(m)]) for k, m in zip(q.system, q.mem)]
q["fids"] = [" ".join(S[k].fid[list(m)]) for k, m in zip(q.system, q.mem)]
ok = {frozenset(m) for m, k, p in zip(q.mem, q.system, q.pass_coulomb) if p and k == "lofs"}
assert set(R[("lofs", True)]) == ok, "the passing scenarios are not the SHERIFS set of j15c"
r = [R[(k, p)].get(frozenset(m)) for k, m, p in zip(q.system, q.mem, q.pass_coulomb)]
assert all(v is not None for v in r)
q["rate"] = [v.sum() for v in r]
q["mw"] = [(v * z["fc"]).sum() / v.sum() for v in r]
q["branch"] = np.where(q.pass_coulomb, "j15c", "j15n")

# basemap, read once
with rasterio.open(P.ROOT / P.CFG["basemap"]) as src:
    win = from_bounds(BASE[0], BASE[2], BASE[1], BASE[3], src.transform).round_offsets().round_lengths()
    img = np.moveaxis(src.read(window=win), 0, -1)
    bb = src.window_bounds(win)
res = (bb[2] - bb[0]) / img.shape[1]
xe = M.PROJ.transform_point(EAST, -45.0, M.PC)[0]


def extent(xy):
    """Projected box around the rupture: a margin, h/w between 0.8 and 1.45, east edge at most 65° W."""
    m = max(0.25, 0.12 * max(np.ptp(xy[:, 0]), np.ptp(xy[:, 1])))
    x0, x1, y0, y1 = M.box([xy[:, 0].min() - m, xy[:, 0].max() + m, xy[:, 1].min() - m, xy[:, 1].max() + m])
    w, h = x1 - x0, y1 - y0
    if h > 1.45 * w:
        x0, x1 = (x0 + x1 - h / 1.45) / 2, (x0 + x1 + h / 1.45) / 2
    elif h < 0.8 * w:
        y0, y1 = (y0 + y1 - 0.8 * w) / 2, (y0 + y1 + 0.8 * w) / 2
    if x1 > xe:
        x0, x1 = x0 - (x1 - xe), xe
    return x0, x1, y0, y1


def draw(row, f):
    s = S[row.system]
    xy = np.vstack([np.asarray(s.trace[i]) for i in row.mem])
    x0, x1, y0, y1 = extent(xy)
    q = M.PC.transform_points(M.PROJ, np.array([x0, x1, x0, x1]), np.array([y0, y0, y1, y1]))
    lo, la = [q[:, 0].min() - 0.2, q[:, 0].max() + 0.2], [q[:, 1].min() - 0.2, q[:, 1].max() + 0.2]
    i0, i1 = int((bb[3] - la[1]) / res), int((bb[3] - la[0]) / res)
    j0, j1 = int((lo[0] - bb[0]) / res), int((lo[1] - bb[0]) / res)
    i0, j0 = max(i0, 0), max(j0, 0)
    k = max(1, max(i1 - i0, j1 - j0) // 1000)
    a = img[i0:i1:k, j0:j1:k]
    fig = plt.figure(figsize=(WIDTH, WIDTH * (y1 - y0) / (x1 - x0)))
    ax = fig.add_axes([0, 0, 1, 1], projection=M.PROJ)
    ax.set_extent((x0, x1, y0, y1), crs=M.PROJ)
    ax.imshow(a, extent=(bb[0] + j0 * res, bb[0] + (j0 + a.shape[1] * k) * res, bb[3] - (i0 + a.shape[0] * k) * res, bb[3] - i0 * res),
              origin="upper", transform=M.PC, zorder=0, interpolation="lanczos")
    span = max(lo[1] - lo[0], la[1] - la[0])
    g = 0.5 if span < 2 else 1.0 if span < 5 else 2.0
    gl = ax.gridlines(crs=M.PC, draw_labels=True, zorder=1, xlocs=np.arange(-80, -60, g), ylocs=np.arange(-60, -30, g), **M.GRID)
    gl.top_labels = gl.right_labels = False
    gl.xlabel_style = gl.ylabel_style = {"size": 5.5, "color": "0.25"}
    for sk in S.values():
        for t in sk.trace:
            ax.plot(*np.asarray(t).T, color=GREY, lw=0.6, transform=M.PC, zorder=2, solid_capstyle="round")
    for i in row.mem:
        ax.plot(*np.asarray(s.trace[i]).T, color=RED, lw=1.8, transform=M.PC, zorder=3, solid_capstyle="round")
    ax.text(0.03, 0.97, f"L {row.L:.0f} km · {row.n} traces · Mw {row.mw:.1f}", transform=ax.transAxes, ha="left", va="top",
            fontsize=6.5, zorder=5, path_effects=[pe.withStroke(linewidth=2, foreground="white")])
    fig.savefig(f, dpi=DPI, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


# maps, index and README
cols = ["rank", "file", "scenario", "system", "n", "L", "mw", "rate", "branch", "names", "fids", "pass_coulomb", "min_fwd", "min_bwd"]
cnt = {}
for tag, ok in (("j15c_allowed", True), ("j15c_not_allowed", False)):
    o = OUT / tag
    o.mkdir(parents=True, exist_ok=True)
    u = q[q.pass_coulomb == ok].sort_values(["L", "n"], ascending=False).reset_index(drop=True)
    u["rank"] = np.arange(1, len(u) + 1)
    u["file"] = [f"{r.rank:03d}_L{r.L:04.0f}km_{r.system}_{r.n}traces.png" for r in u.itertuples()]
    for r in u.head(nmax).itertuples():
        draw(r, o / r.file)
    u[cols].round({"L": 1, "mw": 2, "min_fwd": 4, "min_bwd": 4}).to_csv(o / "index.csv", index=False, float_format="%.6g")
    cnt[tag] = u.system.value_counts().to_dict()
    print(tag, len(u), f"{time.time() - t0:.0f} s", flush=True)

c = d.groupby(["jump", "system"]).pass_coulomb.agg(["size", "sum"])
row = lambda j: ", ".join(f"{NAME[k]} {int(c.loc[(j, k), 'sum'])} of {int(c.loc[(j, k), 'size'])}" for k in BR)
L = q[q.pass_coulomb].sort_values("L").iloc[-1]
(OUT / "README.md").write_text(f"""# Multi-fault ruptures of the crustal model (cr-21)

One map per whole-fault multi-trace rupture of the reference branch, jump 15 km with the Coulomb filter (j15c), drawn by
`figures/crustal/ruptures.py` from `runs/crustal/cr-21/tables/mf_scenarios.csv`. Red: the rupture's traces; grey: the
other traces of the Liquiñe–Ofqui and Magallanes–Fagnano systems. File names: rank by decreasing length (001 the
longest), length, system, number of traces. The tag gives the summed trace length, the traces and the rate-weighted Mw.

- `j15c_allowed/` ({sum(cnt['j15c_allowed'].values())} maps): the ruptures in the model. Liquiñe–Ofqui
  {cnt['j15c_allowed'].get('lofs', 0)}: the scenarios of the UCERF3 path rules at 15 km that pass the Coulomb filter
  (walked from one end, no jump onto a receiver with a negative change); Magallanes–Fagnano
  {cnt['j15c_allowed'].get('fagnano', 0)}: every contiguous run of its sections (no jump distance, no filter).
  Rates and Mw from the SHERIFS branch psi 0.8, 15 km, Le2010.
- `j15c_not_allowed/` ({sum(cnt['j15c_not_allowed'].values())} maps): the Liquiñe–Ofqui scenarios at 15 km that the
  Coulomb filter removes from the model. Rates and Mw from the tornado row without the filter (j15n).
- `index.csv` in each folder: rank, file, scenario (trace indices of `multifault.system`), system, n, L (km), mw, rate
  (per year, all bins), branch of the rate, trace names and fids, pass_coulomb, min_fwd and min_bwd (smallest Coulomb
  change along the rupture, MPa per m of slip, walked each way).

Longest allowed rupture: {L.L:.0f} km, {L.n} traces ({NAME[L.system]}), Mw {L.mw:.1f}.

Not drawn, the jump rows of the tornado (passing the filter, of all scenarios): 10 km: {row(10.0)}; 20 km: {row(20.0)}.
""")
print(f"done {time.time() - t0:.0f} s")
