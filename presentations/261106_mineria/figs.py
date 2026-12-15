"""Schematics for the mining-students deck. Run: python figs.py  -> figures/sch_*.png"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch, Circle, Polygon, Wedge, PathPatch
from matplotlib.offsetbox import DrawingArea, AnnotationBbox
from matplotlib.path import Path

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.facecolor": "#ebebeb",
                     "axes.edgecolor": "none", "axes.grid": True, "grid.color": "white",
                     "axes.axisbelow": True, "xtick.color": "#333", "ytick.color": "#333"})
OUT = "figures/"
BLUE, RED, ORANGE, GREY = "#2f6db3", "#b22222", "#e67e22", "#555"
C_IF, C_IS, C_CR = "#3a8fd9", "#c0392b", "#e8a020"


def beachball(kind, color, size=26):
    """Stylised focal mechanism as a DrawingArea: thrust, normal or strike-slip."""
    da = DrawingArea(size, size, 0, 0)
    r, c = size / 2 - 1, size / 2
    disc = Circle((c, c), r, fc="white", ec="k", lw=1.2)
    da.add_artist(disc)
    if kind == "thrust":
        band = Rectangle((0, c - 0.42 * r), size, 0.84 * r, fc=color, ec="none")
        band.set_clip_path(disc); da.add_artist(band)
    elif kind == "normal":
        for y0 in (c + 0.42 * r, 0):
            cap = Rectangle((0, y0), size, c - 0.42 * r if y0 == 0 else size, fc=color, ec="none")
            cap.set_clip_path(disc); da.add_artist(cap)
    else:
        for a in (0, 180):
            w = Wedge((c, c), r, a, a + 90, fc=color, ec="none"); da.add_artist(w)
    da.add_artist(Circle((c, c), r, fc="none", ec="k", lw=1.2))
    return da


# cross-section: three earthquake families (same axes as the real 35S section)
def section():
    f, ax = plt.subplots(figsize=(13, 6.2))
    ax.set_xlim(-80, 400); ax.set_ylim(205, -28); ax.grid(False)
    ax.set_facecolor("white")
    x = np.linspace(-80, 400, 400)
    # slab top (Slab2-like at 35S) and bottom
    top = np.interp(x, [-80, 0, 50, 100, 150, 200, 250, 300, 350, 400], [7, 8, 16, 28, 45, 70, 100, 130, 158, 185])
    bot = top + 70
    # surface: seafloor (no exaggeration) to the trench, then land, relief x3
    surf = np.where(x < 0, np.interp(x, [-80, -20, 0], [5, 5.5, 8]),
                    np.interp(x, [0, 60, 110, 160, 230, 280, 320, 400], [8, 3, 0, -1.5, -3, -13.5, -7.5, -4.5]))
    ax.fill_between(x, bot, 205, color="#efe6d8", lw=0)                      # mantle below the slab
    ax.fill_between(x, np.minimum(surf, top), top, color="#d9c9b0", lw=0)     # continental plate
    ax.fill_between(x, top, bot, color="#9aa5ad", lw=0)                      # subducting plate
    ax.fill_between(x, 0, surf, where=surf > 0, color="#9ec5e8", lw=0)       # ocean
    ax.plot(x, top, color="#4b5560", lw=2)
    ax.plot(x, surf, color="#4b5560", lw=1.2)
    # locked zone
    xl = np.linspace(5, 150, 100)
    ax.plot(xl, np.interp(xl, x, top), color=C_IF, lw=7, solid_capstyle="round", alpha=0.95)
    ax.text(45, 50, "zona trabada:\nacumula energía", color="white", fontsize=11, ha="center", va="top")
    # convergence arrow
    ax.annotate("", (-10, -16), (-70, -16), arrowprops=dict(arrowstyle="-|>", lw=3, color="#1b4f8a", mutation_scale=22))
    ax.text(-40, -19, "65 mm/año", color="#1b4f8a", ha="center", va="bottom", fontsize=12)
    ax.text(-40, 45, "placa\nde Nazca", ha="center", color="#2c3e50", fontsize=12)
    ax.text(355, 100, "placa\nSudamericana", ha="center", color="#2c3e50", fontsize=12)
    ax.text(0, -2, "fosa", ha="center", va="bottom", fontsize=10, color="#4b5560")
    ax.text(110, -4, "costa", ha="center", va="bottom", fontsize=10, color="#4b5560")
    ax.text(280, -19, "Andes", ha="center", va="bottom", fontsize=10, color="#4b5560")
    ax.plot([280], [-14.4], marker="^", ms=14, color="#6d4c41", mec="k")
    # families
    ev = [(95, 29, "thrust", C_IF), (190, 100, "normal", C_IS), (150, 11, "strike", C_CR)]
    for xe, ye, k, col in ev:
        ab = AnnotationBbox(beachball(k, col, 30), (xe, ye), frameon=False, box_alignment=(0.5, 0.5))
        ax.add_artist(ab)
    lab = [(95, 29, (40, 118), "Interfaz (interplaca)", "contacto entre las dos placas\n10–50 km de profundidad · hasta M 9.5\nValdivia 1960 · Maule 2010 · Illapel 2015", C_IF, "right"),
           (190, 100, (255, 150), "Intraplaca", "dentro de la placa que se hunde\n60–150 km · hasta M 8\nChillán 1939 · Tarapacá 2005 · Punitaqui 1997", C_IS, "left"),
           (150, 11, (225, 40), "Cortical", "fallas someras en el continente\n0–20 km · hasta M 7\nPichilemu 2010 · Las Melosas 1958", C_CR, "left")]
    for xe, ye, (tx, ty), t, s, col, ha in lab:
        ax.annotate("", (xe + (12 if ha == "left" else -12), ye), (tx, ty), arrowprops=dict(arrowstyle="-", color=col, lw=1.2))
        ax.text(tx, ty - 3, t, color=col, fontsize=13, weight="bold", ha=ha, va="bottom")
        ax.text(tx, ty + 2, s, color="#333", fontsize=10.5, ha=ha, va="top", linespacing=1.4)
    ax.set_xlabel("distancia desde la fosa (km)"); ax.set_ylabel("profundidad (km)")
    ax.set_xticks([0, 100, 200, 300, 400]); ax.set_yticks([0, 50, 100, 150, 200])
    ax.tick_params(colors="#4b5560")
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(True); ax.spines[sp].set_color("#4b5560")
    f.tight_layout(); f.savefig(OUT + "sch_section.png", dpi=220); plt.close(f)


# ground acceleration and inertia: the building leans
def fma():
    f, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(-0.3, 5.0); ax.axis("off"); ax.grid(False)
    ax.add_patch(Rectangle((0, 0.3), 10, 0.45, color="#8d6e63"))
    ax.add_patch(Rectangle((0, -0.3), 10, 0.6, color="#6d4c41"))
    def building(x0, shear=0.0, fc="#cfd8dc"):
        w, h = 1.6, 2.6
        pts = [(x0, 0.75), (x0 + w, 0.75), (x0 + w + shear, 0.75 + h), (x0 + shear, 0.75 + h)]
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec="#37474f", lw=1.6))
        for k in range(1, 4):
            y = 0.75 + h * k / 4
            ax.plot([x0 + shear * k / 4, x0 + w + shear * k / 4], [y, y], color="#90a4ae", lw=1)
    building(1.7)
    ax.text(2.5, 3.5, "en reposo", ha="center", fontsize=12, color=GREY)
    building(6.2, shear=-0.55)
    ax.text(7.0, 3.5, "el suelo se mueve", ha="center", fontsize=12, color=GREY)
    ax.annotate("", (8.3, 0.52), (6.6, 0.52), arrowprops=dict(arrowstyle="-|>", lw=3, color=RED, mutation_scale=22))
    ax.text(7.45, 0.0, "aceleración del suelo", color="white", ha="center", va="center", fontsize=11)
    ax.annotate("", (5.0, 2.7), (6.1, 2.7), arrowprops=dict(arrowstyle="-|>", lw=3, color="#1b4f8a", mutation_scale=22))
    ax.text(5.55, 2.95, "inercia", color="#1b4f8a", ha="center", fontsize=11)
    ax.text(5.0, 4.85, "la masa se resiste a moverse: el edificio\nsiente una fuerza lateral proporcional a la aceleración",
            ha="center", va="top", fontsize=12, color="#222")
    f.tight_layout(); f.savefig(OUT + "sch_fma.png", dpi=220); plt.close(f)


# ground-motion model: PGA vs distance, scatter and site effect
def gmm():
    rng = np.random.default_rng(3)
    r = np.logspace(np.log10(5), np.log10(300), 200)

    def med(m, r):
        return np.exp(1.8 + 0.75 * (m - 6) - 1.2 * np.log(r + 10) - 0.003 * r)

    for stage in (1, 2, 3):
        f, ax = plt.subplots(figsize=(7.2, 5))
        for m, c in [(6, BLUE), (7, ORANGE), (8, RED)]:
            if stage >= 2:
                rs = np.exp(rng.uniform(np.log(5), np.log(300), 80))
                ax.scatter(rs, med(m, rs) * np.exp(rng.normal(0, 0.55, rs.size)), s=14, color=c, alpha=0.35, lw=0)
                ax.fill_between(r, med(m, r) * np.exp(-0.55), med(m, r) * np.exp(0.55), color=c, alpha=0.12, lw=0)
            ax.plot(r, med(m, r), color=c, lw=2.5, label=f"M {m}")
        if stage == 3:
            ax.plot(r, 2.2 * med(8, r), color=RED, lw=2.5, ls="--", label="M 8, suelo blando")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlim(5, 300); ax.set_ylim(0.005, 2)
        ax.set_xticks([5, 10, 20, 50, 100, 200]); ax.set_xticklabels(["5", "10", "20", "50", "100", "200"])
        ax.set_yticks([0.01, 0.1, 1]); ax.set_yticklabels(["0.01", "0.1", "1"])
        ax.set_xlabel("distancia a la ruptura [km]"); ax.set_ylabel("PGA [g]")
        ax.legend(loc="upper right", frameon=False)
        f.tight_layout(); f.savefig(OUT + f"sch_gmm_{stage}.png", dpi=220); plt.close(f)


# Gutenberg-Richter
def gr():
    m = np.linspace(4, 8.5, 200)
    n = 10 ** (6 - m)
    f, ax = plt.subplots(figsize=(7.2, 5))
    ax.semilogy(m, n, color=BLUE, lw=3)
    for mm, lab in [(5, "10 por año"), (6, "1 por año"), (7, "1 cada 10 años"), (8, "1 cada 100 años")]:
        ax.plot(mm, 10 ** (6 - mm), "o", color=RED, ms=9)
        ax.annotate(lab, (mm, 10 ** (6 - mm)), (12, 8), textcoords="offset points", fontsize=12, color=RED)
    ax.axvline(8.2, color="k", ls=":", lw=1.5)
    ax.text(8.25, 30, "$M_{max}$", fontsize=12, va="top")
    ax.set_xlabel("magnitud M"); ax.set_ylabel("número de sismos por año con magnitud $\\geq$ M")
    ax.set_ylim(0.003, 300); ax.set_xlim(4, 8.6)
    f.tight_layout(); f.savefig(OUT + "sch_gr.png", dpi=220); plt.close(f)


# hazard curve with the two design levels
def curve():
    pga = np.logspace(-2, 0.5, 300)
    lam = 0.5 * (pga / 0.01) ** -1.1 * np.exp(-1.6 * pga ** 1.3)
    for stage in (1, 2):
        f, ax = plt.subplots(figsize=(7.2, 5))
        ax.loglog(pga, lam, color=RED, lw=3)
        ax.set_xlim(0.01, 3); ax.set_ylim(1e-5, 1)
        ax.set_xlabel("PGA [g]"); ax.set_ylabel("probabilidad anual de excedencia")
        if stage == 2:
            for p, lab, c in [(1 / 475, "10 % en 50 años  (1 vez cada 475 años)", BLUE),
                              (1 / 2475, "2 % en 50 años  (1 vez cada 2475 años)", GREY)]:
                x = np.exp(np.interp(np.log(p), np.log(lam[::-1]), np.log(pga[::-1])))
                ax.axhline(p, color=c, ls="--", lw=1.5)
                ax.plot([x, x], [1e-5, p], color=c, ls=":", lw=1.5)
                ax.plot(x, p, "o", color=c, ms=9)
                ax.text(0.011, p * 1.25, lab, color=c, fontsize=11, va="bottom")
                ax.text(x, 2.2e-5 if c == BLUE else 6e-5, f"{x:.2f} g", color=c, fontsize=12, weight="bold",
                        ha="right" if c == BLUE else "left")
        f.tight_layout(); f.savefig(OUT + f"sch_curve_{stage}.png", dpi=220); plt.close(f)


# from the hazard model to the design
def chain():
    f, ax = plt.subplots(figsize=(13, 4.4))
    ax.axis("off"); ax.grid(False); ax.set_xlim(0, 13); ax.set_ylim(0, 4.4)
    steps = [("Fuentes\nsísmicas", "dónde, cuán grande,\ncuán seguido", BLUE),
             ("Movimiento\ndel suelo", "intensidad según\nmagnitud y distancia", BLUE),
             ("Curva y mapa\nde amenaza", "PGA a 475 y\n2475 años", RED),
             ("Diseño\nestático", "talud, drenaje,\ndensidad, revancha", ORANGE),
             ("Sismo\nrepresentativo", "desagregación:\nM, R, tipo", RED),
             ("Registros", "reales o\nsintéticos", ORANGE),
             ("Análisis\ndinámico", "deformaciones,\nlicuefacción", ORANGE)]
    w, g = 1.6, 0.27
    for i, (t, s, c) in enumerate(steps):
        x = 0.2 + i * (w + g)
        ax.add_patch(FancyBboxPatch((x, 1.9), w, 1.5, boxstyle="round,pad=0.05", facecolor=c, edgecolor="none", alpha=0.9))
        ax.text(x + w / 2, 2.65, t, ha="center", va="center", color="white", fontsize=12, weight="bold")
        ax.text(x + w / 2, 1.3, s, ha="center", va="center", color=GREY, fontsize=10.5)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.02, 2.65), (x + w + g - 0.02, 2.65), arrowstyle="-|>", mutation_scale=16, color=GREY))
    for x0, x1, lab in [(0.2, 0.2 + 3 * w + 2 * g, "modelo de amenaza"), (0.2 + 3 * (w + g), 13 - 0.2, "diseño")]:
        ax.plot([x0, x1], [3.85, 3.85], color=GREY, lw=1.5)
        ax.text((x0 + x1) / 2, 3.98, lab, ha="center", fontsize=12, color=GREY)
    f.tight_layout(); f.savefig(OUT + "sch_chain.png", dpi=220); plt.close(f)


if __name__ == "__main__":
    section(); fma(); gmm(); gr(); curve(); chain()
    print("ok")
