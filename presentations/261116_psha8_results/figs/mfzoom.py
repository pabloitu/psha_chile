"""Zoom-in of Liquine-Ofqui multi-fault ruptures: database A, jump 15 km, depth 20 km, psi 0.8, seed 1
(model/crustal/multifault.run). Reads /tmp/mf.pkl written by the run in model/crustal."""
import pickle

import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cf

import figs as F

PKL = "/tmp/mf.pkl"
CITY = {"Pucón": (-71.97, -39.27), "Puerto Aysén": (-72.69, -45.40), "Coyhaique": (-72.07, -45.57)}
PICK = [("Falla Caburgua 006q", "Falla Caburgua 006p"),
        ("Falla Neltume 006u", "Falla Liquiñe 006t", "Falla Caburgua 006q", "Falla Caburgua 006o"),
        ("Falla Lomin 006f", "Falla Troyo 006j", "Falla Troyo 006m", "Falla Lolco 006b", "Falla Troyo 006k",
         "Falla Lolco 006c", "Falla Malalcahuello 006b"),
        ("Falla Wager 006aaa", "Falla Golfo de Penas 006zz", "Falla San Rafael 006yy", "Falla Seno Elefante 006xx",
         "Falla Canal Costa 006ww")]
COL = ["#2166ac", "#e0641e", "#2e8b57", "#7b4fa0"]


def fig_mfzoom():
    d = pickle.load(open(PKL, "rb"))
    name, tr, m = d["name"], d["trace"], d["m"]
    idx = {frozenset(name[i] for i in q["members"]): (q, r) for q, r in zip(d["src"], d["rate"]) if len(q["members"]) > 1}
    pc = ccrs.PlateCarree()
    fig, ax = plt.subplots(1, 4, figsize=(15, 5.6), subplot_kw=dict(projection=pc), gridspec_kw=dict(wspace=0.08))
    out = []
    for a, pk, col in zip(ax, PICK, COL):
        q, r = idx[frozenset(pk)]
        mem = q["members"]
        xy = np.vstack([tr[i] for i in mem])
        cx, cy = xy[:, 0].mean(), xy[:, 1].mean()
        h = max(np.ptp(xy[:, 1]) * 0.75, 0.55)
        a.set_extent([cx - h * 0.85, cx + h * 0.85, cy - h, cy + h], pc)
        a.add_feature(cf.COASTLINE.with_scale("10m"), lw=0.6, color="0.3")
        a.add_feature(cf.BORDERS.with_scale("10m"), lw=0.4, color="0.5")
        for t in d["other"]:
            a.plot(t[:, 0], t[:, 1], color="0.75", lw=0.7, transform=pc)
        for i, t in enumerate(tr):
            a.plot(t[:, 0], t[:, 1], color="0.45", lw=0.6 + 0.35 * d["sr"][i], transform=pc)
        for i in mem:
            a.plot(tr[i][:, 0], tr[i][:, 1], color=col, lw=4.0, solid_capstyle="round", transform=pc, zorder=5)
        for c, (lo, la) in CITY.items():
            if abs(lo - cx) < h * 0.85 and abs(la - cy) < h:
                a.plot(lo, la, "o", ms=6, mfc="white", mec="0.15", transform=pc, zorder=6)
                a.text(lo + 0.04, la + 0.04, c, fontsize=10, transform=pc, zorder=6)
        L = sum(d["L"][i] for i in mem)
        mm = m[r > 0]
        a.text(0.03, 0.03, f"{len(mem)} faults, {L:.0f} km\n$M_w$ {mm.min():.1f}–{mm.max():.1f}\n{r.sum() * 1e4:.1f} per 10 000 yr",
               transform=a.transAxes, fontsize=11, va="bottom", bbox=dict(fc="white", ec="none", alpha=0.85), zorder=7)
        gl = a.gridlines(draw_labels=["bottom", "left"], lw=0.3, color="0.85", x_inline=False, y_inline=False)
        gl.xlabel_style = gl.ylabel_style = dict(size=9, color="0.3")
        gl.xlocator = plt.MaxNLocator(3)
        gl.ylocator = plt.MaxNLocator(4)
        out.append((len(mem), round(L), mm.min(), mm.max(), r.sum()))
    F.save(fig, "flt_mf_zoom")
    return out


if __name__ == "__main__":
    F.style()
    print(fig_mfzoom())
