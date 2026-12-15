"""Crustal part of the deck: crops of the S3 summary figures (model/crustal/figs/summary, 16 Nov) without their
titles, four strict Liquine-Ofqui scenarios side by side, and the multi-fault sketch. Writes ../figures/flt_*.png."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

import figs as F

P = F.P

HERE = Path(__file__).resolve().parent
P8 = HERE.parents[2] / "psha_chile8"
S3 = P8 / "model/crustal/figs"
OUT = HERE.parent / "figures"

# source, output, crop box (left, top, right, bottom; None = full)
CROPS = [
    (P8 / "catalog/figs/classify/lofs_south.png", "flt_lofs_events", (0, 75, None, None)),
    (S3 / "summary/03_join_faults_background_A.png", "flt_join_A", (0, 42, None, None)),
    (S3 / "summary/06_multifault_mfd_jump_thickness_A.png", "flt_mf_study", (0, 60, None, None)),
    (S3 / "summary/07_count_tests_all_cases.png", "flt_tradeoff", (0, 32, None, None)),
    (S3 / "summary/08_counts_by_magnitude.png", "flt_counts", (0, 44, None, None)),
    (S3 / "summary/09_moment_rates.png", "flt_moments", (0, 44, None, None)),
    (S3 / "summary/12_fagnano_row.png", "flt_fagnano_row", (0, 60, None, None)),
]
# source-model figures: the first line of text (figure title) is cut
TOPCUT = [
    (P8 / "model/interface/figs/geometry.png", "ssm_if_geometry"),
    (P8 / "model/interface/figs/mfds.png", "ssm_if_mfds"),
    (P8 / "model/inslab/figs/2026-11-16/pattern_gk.png", "ssm_is_pattern"),
    (P8 / "model/inslab/figs/2026-11-16/mfd_sources.png", "ssm_is_mfds"),
    (P8 / "model/inslab/figs/2026-11-16d/sections_layers.png", "ssm_is_sections"),
    (S3 / "summary/01_background_pattern_gk.png", "ssm_cr_pattern"),
    (S3 / "summary/02_class_fits_vs_catalogue.png", "ssm_cr_fits"),
]
PAGES = ["scenarios_j15_main/001", "scenarios_j15_all/003", "scenarios_j15_all/005", "scenarios_j15_main/070"]


def crop(src, box):
    im = Image.open(src).convert("RGB")
    l, t, r, b = box
    return im.crop((l, t, r or im.width, b or im.height))


def fig_crops():
    for src, name, box in CROPS:
        crop(src, box).save(OUT / f"{name}.png")


def cut_title(src):
    im = Image.open(src).convert("RGB")
    ink = (np.asarray(im.convert("L")) < 200).sum(1) > 0
    i = int(np.argmax(ink))
    j = i + int(np.argmax(~ink[i:]))
    return im.crop((0, j + 2, im.width, im.height))


def fig_ssm():
    for src, name in TOPCUT:
        cut_title(src).save(OUT / f"{name}.png")


def fig_scenarios():
    ims = [crop(S3 / f"2026-11-16e/{p}.png", (0, 30, None, None)) for p in PAGES]
    gap = 30
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    c = Image.new("RGB", (w, max(i.height for i in ims)), "white")
    x = 0
    for i in ims:
        c.paste(i, (x, 0))
        x += i.width + gap
    c.save(OUT / "flt_mf_zoom.png")


# multi-fault sketch: four traces, a splay, a gap
TR = {"F1": [(0, 0), (45, 12)], "F2": [(53, 14), (100, 28)], "F3": [(108, 30), (150, 42)],
      "F4": [(175, 48), (205, 57)], "S": [(100, 28), (116, 56)]}
RUPS = [("fault system", []), ("single-fault rupture", ["F2"]), ("multi-fault rupture", ["F1", "F2", "F3"]),
        ("with a splay", ["F1", "F2", "S"])]


def sub(p, q, step=5):
    p, q = np.array(p, float), np.array(q, float)
    n = max(int(round(np.hypot(*(q - p)) / step)), 1)
    return [p + (q - p) * k / n for k in range(1, n)]


def fig_sketch():
    F.style()
    fig, ax = plt.subplots(2, 2, figsize=(11, 5.4), gridspec_kw=dict(wspace=0.05, hspace=0.15))
    for a, (lab, on) in zip(ax.ravel(), RUPS):
        for k, t in TR.items():
            (x0, y0), (x1, y1) = t
            hit = k in on
            a.plot([x0, x1], [y0, y1], color="crimson" if hit else "#2b6a99", lw=4 if hit else 1.6,
                   ls="--" if k == "S" and not hit else "-", solid_capstyle="round")
            if not on:
                for p in sub(*t):
                    d = np.array(t[1], float) - np.array(t[0], float)
                    n = np.array([-d[1], d[0]]) / np.hypot(*d) * 1.6
                    a.plot([p[0] - n[0], p[0] + n[0]], [p[1] - n[1], p[1] + n[1]], color="#2b6a99", lw=0.8)
                if k != "S":
                    a.text(*(np.mean(t, 0) + [4, -9]), k, ha="center", fontsize=11, color="0.3")
        if not on:
            a.text(49, 1, "8 km", ha="center", fontsize=10, color="0.3")
            a.text(171, 54, "25 km: no link", ha="right", fontsize=10, color="0.3")
            a.text(112, 55, "splay", ha="right", fontsize=10, color="0.3")
            a.text(0, 60, "ticks: 5 km subsections", fontsize=10, color="0.45")
        a.set_title(lab, fontsize=12, loc="left", color="0.2")
        a.set_xlim(-8, 212)
        a.set_ylim(-12, 66)
        a.set_aspect("equal")
        a.axis("off")
    F.save(fig, "flt_mf_sketch")


# Mmax pad rows (model/crustal/tables/pad_rows), drawn like check_counts: expected count with its Poisson 5-95 %
PADS = P8 / "model/crustal/tables/pad_rows_2026-11-16e.csv"
CHECKS = [("exp6", "obs6", "Mw ≥ 6\n1976–"), ("exp7_hist", "obs7_hist", "Mw ≥ 7\n1905–"),
          ("exp7.5_hist", "obs7.5_hist", "Mw ≥ 7.5\n1830–")]
PCLS = ["forearc", "arc", "backarc", "patagonia"]


def fig_pads():
    """Fault Mmax pad (single faults) and background Mmax pad per class; the multi-fault branch only where it exists
    (arc: Liquine-Ofqui; Patagonia: Magallanes-Fagnano)."""
    from scipy import stats
    F.style()
    t = pd.read_csv(PADS)
    seg = t[t.system == "segmented"]
    rows = [("fault_pad", seg[seg["pad"] == 0.2], ["#9ecae1", "#4292c6", "#08519c"], "fault $M_{{max}}$ + {:g}"),
            ("pad", seg[seg.fault_pad == 0], ["#fee391", "#fec44f", "#cc8a00"], "background $M_{{max}}$ + {:g}")]
    mf = t[(t.system == "multi-fault") & (t["pad"] == 0.2)]
    fig, axs = plt.subplots(1, 4, figsize=(16, 4.6), gridspec_kw=dict(wspace=0.18))
    bot = 3e-4
    for ax, c in zip(axs, PCLS):
        n = 7 if c in ("arc", "patagonia") else 6
        dx = np.linspace(-0.3, 0.3, n)
        for i, (e, o, lab) in enumerate(CHECKS):
            pts = []
            for col, x, cols, txt in rows:
                for (_, r), cc in zip(x[x.cls == c].sort_values(col).iterrows(), cols):
                    pts.append((r[e], cc, txt.format(r[col])))
            if n == 7:
                pts.append((float(mf[mf.cls == c][e].iloc[0]), "#2e8b57", "multi-fault"))
            for k, (v, cc, lb) in enumerate(pts):
                lo, hi = stats.poisson.ppf([0.05, 0.95], v)
                ax.plot([i + dx[k]] * 2, [max(lo, bot), max(hi, bot)], color=cc, lw=5, alpha=0.5, zorder=3,
                        solid_capstyle="butt")
                ax.plot(i + dx[k], v, "o", color=cc, mec="k", mew=0.4, ms=6.5, zorder=4,
                        label=lb if i == 0 and c == "arc" else None)
            ob = float(t[t.cls == c][o].iloc[0])
            ax.plot([i - 0.4, i + 0.4], [max(ob, bot)] * 2, color="k", lw=2.5, zorder=6,
                    label="observed" if i == 0 and c == "arc" else None)
        ax.set_xticks(range(3), [q[2] for q in CHECKS])
        ax.set_yscale("log")
        ax.set_ylim(bot, 200)
        ax.set_xlim(-0.5, 2.5)
        ax.set_title(P.CLASS_NAME[c], fontsize=12)
        F.dg(ax)
    axs[0].set_ylabel("expected events in the window")
    h, l = axs[1].get_legend_handles_labels()
    o = [0, 3, 1, 4, 2, 5, 6, 7]
    fig.legend([h[i] for i in o], [l[i] for i in o], loc="lower center", ncol=4, fontsize=10, frameon=False,
               bbox_to_anchor=(0.5, -0.14), columnspacing=1.2)
    F.save(fig, "flt_pads")


def fig_pattern_pair():
    """The all-classes panel of the crustal pattern, GK74 and NN side by side (labels on the slide)."""
    ims = [Image.open(S3 / f"summary/{f}.png").convert("RGB").crop((2060, 42, 2550, 1575))
           for f in ("01_background_pattern_gk", "01b_background_pattern_nn")]
    c = Image.new("RGB", (ims[0].width * 2 + 40, ims[0].height), "white")
    c.paste(ims[0], (0, 0))
    c.paste(ims[1], (ims[0].width + 40, 0))
    c.save(OUT / "ssm_cr_pattern_gk_nn.png")


def run():
    OUT.mkdir(exist_ok=True)
    fig_crops()
    fig_scenarios()
    fig_sketch()
    fig_pads()
    fig_ssm()
    fig_pattern_pair()


if __name__ == "__main__":
    run()
