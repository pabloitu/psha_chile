"""The catalogue rules: which source gives Mw, epicentre and depth, by period and place, first choice on top
(D-MAG-02, D-MAG-03, D-CAT-12, D-CAT-14; orders of config/catalog.yaml). Ported from psha_chile8
catalog/figs/rules/rules_fig.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from psha9.common import plots as P

RULES = [("Mw", [("before 1904", [("Ruiz and\nMadariaga\n2018", "lit"), ("Cabello\net al. 2025", "hist")]),
                 ("1904–1975", [("Ruiz and\nMadariaga\n2018", "lit"), ("Centennial\nMw", "best"), ("ISC-GEM\ndirect Mw", "best"),
                                ("Centennial\nMs, mB\nconverted", "glob"), ("ISC-GEM\nproxy Mw", "glob")]),
                 ("1976–", [("GCMT\n(Mw ≥ 5.4)", "best"), ("W-phase,\nregional Mw", "best"), ("GCMT < 5.4,\nlowered", "best"),
                            ("Ruiz and\nMadariaga\n2018", "lit"), ("Ms, ML, mb\nconverted", "glob")])]),
         ("epicentre", [("before 1904", [("Cabello\net al. 2025", "hist")]),
                        ("1904–1963", [("Centennial,\nrelocated", "best"), ("ISC-GEM", "glob"), ("ISC", "glob")]),
                        ("1964–,\noutside the\nnetwork", [("GCCEL", "best"), ("ISC-EHB\nL1/L2", "best"), ("ISC", "glob"), ("ComCat", "glob"),
                                                         ("Potin et al.\n2024, CSN", "local")]),
                        ("1982–,\nnetwork,\n18–36° S", [("Potin et al.\n2024, CSN", "local"), ("GCCEL", "best"), ("ISC-EHB\nL1/L2", "best"),
                                                      ("ISC", "glob"), ("ComCat", "glob")])]),
         ("depth", [("before 1904", [("not measured", "hist")]),
                    ("1904–1963", [("Centennial\nfree depth", "best"), ("ISC-GEM\nquality A, B", "best"), ("ISC", "glob")]),
                    ("1964–, outside\nthe network,\noffshore", [("GCCEL", "best"), ("ISC-EHB\nL1/L2", "best"), ("ISC", "glob"), ("ComCat", "glob"),
                                                               ("low quality\nlast", "hist")]),
                    ("1982–,\nnetwork,\n18–36° S", [("Potin et al.\n2024, CSN", "local"), ("GCCEL", "best"), ("ISC-EHB\nL1/L2", "best"),
                                                  ("ISC", "glob"), ("low quality\nlast", "hist")])])]
KIND = {"lit": ("#e3defa", "#6250d6", "review paper"), "best": ("#cfeee2", "#1baf7a", "measured moment or calibrated"),
        "local": ("#fbdccf", "#eb6834", "local network"), "glob": ("#cde2fb", "#2a78d6", "global catalogue or converted"),
        "hist": ("#e6e5df", "#8a897f", "historical or last")}


def draw(width, fs, name, slide=False):
    P.apply(fs)
    fig, axs = plt.subplots(1, 3, figsize=(width, width * 0.42), gridspec_kw=dict(wspace=0.05, width_ratios=[3, 4, 4]))
    bh, gap = 0.78, 0.2
    for ax, (prop, cols) in zip(axs, RULES):
        ax.set_xlim(0, len(cols))
        ax.set_ylim(-5 * (bh + gap) - 0.2, 2.2)
        ax.axis("off")
        ax.text(0.02, 2.2, prop, fontsize=fs * 1.6, va="top")
        for i, (per, boxes) in enumerate(cols):
            ax.text(i + 0.5, 1.0, per, fontsize=fs * 0.9, color="0.4", ha="center", va="center", linespacing=1.1)
            for k, (lab, kind) in enumerate(boxes):
                fc, ec, _ = KIND[kind]
                y = 0.35 - (k + 1) * (bh + gap)
                ax.add_patch(FancyBboxPatch((i + 0.04, y), 0.92, bh, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=0.8))
                ax.text(i + 0.5, y + bh / 2, lab, fontsize=fs * 0.85, ha="center", va="center", linespacing=1.05)
    h = [FancyBboxPatch((0, 0), 1, 1, fc=v[0], ec=v[1]) for v in KIND.values()]
    fig.legend(h, [v[2] for v in KIND.values()], loc="lower center", ncol=5, fontsize=fs, bbox_to_anchor=(0.5, -0.03))
    P.save(fig, "catalog", name, pdf=not slide, slide=slide)


draw(6.9, 5.0, "catalog_rules")
draw(16.0, 11.0, "catalog_rules_slide", slide=True)
