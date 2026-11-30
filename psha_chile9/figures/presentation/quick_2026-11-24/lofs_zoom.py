"""57N for the slides: two Liquiñe–Ofqui multi-fault scenarios of the strict rupture set (database A, jump 15 km,
thickness 20 km, psi 0.8, main traces and splays; model/crustal/mfsource.py cache): the large Aysén chain and the
Caburgua pair near Pucón. Run from psha_chile8/model/crustal in the psha_renta environment; argv[1] = output folder."""
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import rasterio.windows

sys.path.insert(0, "/data/PyCharmProjects/pituPLOTS/src")
import pituplots as pp

ROOT = Path("/data/PyCharmProjects/psha_chile")
PKL = ROOT / "psha_chile8/model/crustal/tables/mfsrc_A_j15_t20_psi080_splays_2026-11-16e.pkl"
BASE = ROOT / "data/basemaps/basemap_chile_gray/basemap_gray.tif"
OUT = Path(sys.argv[1])
PICK = [("Aysén chain", {"006zz", "006yy", "006uu", "006tt", "006kkk"}), ("Caburgua faults", {"006q", "006p"})]
CITY = {"Pucón": (-71.97, -39.27), "Villarrica": (-72.23, -39.28), "Puerto Aysén": (-72.69, -45.40), "Coyhaique": (-72.07, -45.57),
        "Puerto Cisnes": (-72.70, -44.74)}
COL = ["#c0141c", "#e0641e"]
MAIN_SR = 1.0


def main():
    pp.use_theme("slides")
    d = pickle.loads(PKL.read_bytes())
    sl, src, rate = d["sl"], d["src"], d["rate"]
    fid = sl.fid.str.replace("CL-", "").tolist()
    idx = {frozenset(fid[i] for i in q["members"]): (q, r) for q, r in zip(src, rate)}
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 6.4), gridspec_kw=dict(wspace=0.12))
    for ax, (lab, pk), col in zip(axs, PICK, COL):
        q, r = idx[frozenset(pk)]
        mem = list(q["members"])
        xy = np.vstack([np.asarray(sl.trace[i]) for i in mem])
        cx, cy = xy[:, 0].mean(), xy[:, 1].mean()
        h = max(np.ptp(xy[:, 1]) * 0.72, 0.5)
        asp = 1 / np.cos(np.radians(cy))
        box = (cx - h * 0.95 * asp * 0.75, cx + h * 0.95 * asp * 0.75, cy - h, cy + h)
        with rasterio.open(BASE) as b:
            win = rasterio.windows.from_bounds(box[0], box[2], box[1], box[3], b.transform)
            img = b.read(window=win, boundless=True)
        ax.imshow(np.moveaxis(img, 0, -1), extent=(box[0], box[1], box[2], box[3]), interpolation="bilinear", zorder=0)
        for i, t in enumerate(sl.trace):
            t = np.asarray(t)
            main = sl.sr[i] >= MAIN_SR
            ax.plot(t[:, 0], t[:, 1], color="#1f5f8b", lw=1.6 if main else 1.0, ls="-" if main else (0, (3, 2)), zorder=3)
        for i in mem:
            t = np.asarray(sl.trace[i])
            ax.plot(t[:, 0], t[:, 1], color=col, lw=4.5, solid_capstyle="round", zorder=5)
        for c, (lo, la) in CITY.items():
            if box[0] < lo < box[1] and box[2] < la < box[3]:
                ax.plot(lo, la, "o", ms=7, mfc="white", mec="0.15", zorder=6)
                ax.text(lo + 0.02 * asp, la + 0.025, c, fontsize=11, zorder=6,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7))
        L = float(sl.L[mem].sum())
        ax.text(0.03, 0.03, f"{lab}\n{len(mem)} faults, {L:.0f} km\nMw {q['lo']:.1f}–{q['hi']:.1f}\n{r.sum() * 1e4:.1f} per 10 000 yr",
                transform=ax.transAxes, fontsize=12, va="bottom", bbox=dict(fc="white", ec="none", alpha=0.85), zorder=7)
        ax.set_xlim(box[:2])
        ax.set_ylim(box[2:])
        ax.set_aspect(asp)
        ax.xaxis.set_major_locator(plt.MaxNLocator(4))
        ax.yaxis.set_major_locator(plt.MaxNLocator(5))
        ax.xaxis.set_major_formatter(lambda v, _: f"{-v:g}° W")
        ax.yaxis.set_major_formatter(lambda v, _: f"{-v:g}° S")
        ax.tick_params(labelsize=10)
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True)
        print(lab, len(mem), round(L), q["lo"], q["hi"], r.sum() * 1e4)
    fig.savefig(OUT / "57N_lofs_rupture_examples.png", dpi=200, bbox_inches="tight", pad_inches=0.08, facecolor="white")


if __name__ == "__main__":
    main()
