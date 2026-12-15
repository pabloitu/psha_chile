"""Logic tree proposed after the tornado of 17 Nov (TORNADO_verdicts_2026-11-17.md). One column per source type, one
row per level. Solid: branch; dashed: open, to discuss with the team; white: fixed. Writes ../figures/logictree.svg
(and .pdf with rsvg-convert)."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"

FONT = "Ubuntu, DejaVu Sans, sans-serif"
INK = "#262626"
GREY = "#8c8c8c"
COLS = [("Interface", "#2166ac", "#c6dbef"), ("In-slab", "#a50f15", "#f6c4c4"),
        ("Crustal faults", "#d9600f", "#fbd5b5"), ("Crustal background", "#b8900f", "#f3e3a6")]

# level name, then per column: None (line passes), ("fix", text) or (kind, [labels], weights); kind "b" or "q" (open)
ROWS = [
    ("Geometry", [("b", ["full margin", "4 segments"], "1/2"), ("fix", "Slab2 points, 3 layers"),
                  ("fix", "main + secondary traces"), ("fix", "smoothed, NN")]),
    ("Fault database", [None, None, ("q", ["A (GEM)", "B (CSN)"], ""), None]),
    ("Fault system", [None, None, ("q", ["single faults", "multi-fault"], "1/2"), None]),
    ("Rates", [("q", ["full", "declustered"], ""), ("q", ["full", "declustered"], ""), ("fix", "slip rate"),
               ("fix", "full catalogue")]),
    ("Moment rate", [("b", ["seismic", "χ 0.7", "χ 0.8", "χ 0.9"], "seismic 1/2, χ 1/6 each"), None,
                     ("b", ["ψ 0.6", "ψ 0.8", "ψ 1.0"], "1/3"), None]),
    ("b value", [("b", ["own", "shared", "margin"], "1/3"), ("fix", "per class"), None, ("fix", "family b")]),
    ("(a, b)", [("b", ["5th", "ML", "95th"], "1/3"), ("b", ["5th", "ML", "95th"], "1/3"), None, ("fix", "ML")]),
    ("Seismogenic thickness", [None, None, ("b", ["10 km", "20 km"], "1/2"), None]),
    ("Mmax", [("fix", "largest + 0.2"), ("fix", "largest + 0.2"), ("b", ["Leonard", "+ 0.2", "+ 0.4"], "1/3"),
              ("fix", "largest + 0.2")]),
    ("Rupture scaling", [("b", ["S10", "T17", "AH17"], "1/3"), ("fix", "S10"), ("fix", "L14"), ("fix", "WC94")]),
    ("GMM", [("b", ["M17", "Z16", "AG20", "Y97"], "1/4"), ("b", ["M17", "A15", "AG20", "Y97"], "1/4"),
             ("b", ["ASK14", "BSSA14", "CB14", "CY14"], "1/4"), ("fix", "as faults")]),
]
NOTES = [("Fault database", 2, "B fails the arc count"), ("b value", 0, "segments only")]

W, LEFT, TOP, RH, CW = 1440, 230, 150, 76, 300
BH = 30


def esc(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return s.replace("χ", '<tspan font-family="DejaVu Serif" font-style="italic">χ</tspan>')


def text(x, y, s, size=15, anchor="middle", color=INK, weight=400, italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}"{st}>{esc(s)}</text>')


def box(x, y, w, h, fill, stroke, dash=False, sw=1.4, r=6):
    d = ' stroke-dasharray="5,3"' if dash else ""
    return (f'<rect x="{x - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>')


def line(x1, y1, x2, y2, color, w=1.6):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"/>'


def curve(x1, y1, x2, y2, color, w=1.6):
    m = (y1 + y2) / 2
    return (f'<path d="M{x1:.1f},{y1:.1f} C{x1:.1f},{m:.1f} {x2:.1f},{m:.1f} {x2:.1f},{y2:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{w}"/>')


def dot(x, y, color):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="white" stroke="{color}" stroke-width="1.6"/>'


def build():
    H = TOP + RH * len(ROWS) + 150
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="white"/>']
    for i in range(len(ROWS)):
        if i % 2 == 0:
            s.append(f'<rect x="0" y="{TOP + i * RH}" width="{W}" height="{RH}" fill="#f2f2f2"/>')
    s.append(text(LEFT - 20, 92, "Level", 17, "end", INK, 500))
    xc = [LEFT + CW * (j + 0.5) for j in range(len(COLS))]
    for x, (name, col, light) in zip(xc, COLS):
        s.append(box(x, 70, CW - 30, 44, col, col, r=8))
        s.append(text(x, 98, name, 18, color="white", weight=500))
    bottom = TOP + RH * len(ROWS)
    for j, (x, (_, col, light)) in enumerate(zip(xc, COLS)):
        y = 114
        for i, (lev, cells) in enumerate(ROWS):
            c = cells[j]
            y0, y1 = TOP + i * RH, TOP + (i + 1) * RH
            ym = y0 + (RH - BH) / 2
            if c is None:
                s.append(line(x, y, x, y1, col))
            elif c[0] == "fix":
                s.append(line(x, y, x, ym, col))
                w = min(CW - 50, 12 + 8.6 * len(c[1]))
                s.append(box(x, ym, w, BH, "white", col))
                s.append(text(x, ym + 20, c[1], 14))
                s.append(line(x, ym + BH, x, y1, col))
            else:
                kind, labs, wts = c
                n = len(labs)
                gap = (CW - 24) / n
                bw = min(gap - 8, 104)
                xs = [x - (CW - 24) / 2 + gap * (k + 0.5) for k in range(n)]
                ys, yj = y0 + 8, y1 - 6
                s.append(line(x, y, x, ys, col))
                s.append(dot(x, ys, col))
                for k, (xk, lab) in enumerate(zip(xs, labs)):
                    s.append(curve(x, ys, xk, ym, col))
                    s.append(curve(xk, ym + BH, x, yj, col))
                    s.append(box(xk, ym, bw, BH, light if kind == "b" else "white", col, dash=kind == "q"))
                    s.append(text(xk, ym + 20, lab, 14))
                s.append(dot(x, yj, col))
                s.append(line(x, yj, x, y1, col))
                if wts:
                    lab = wts if " " in wts else f"{wts} each"
                    s.append(text(x + CW / 2 - 6, y1 - 4, lab, 11, "end", GREY))
            y = y1
        s.append(line(x, y, x, bottom + 14, col))
        s.append(f'<path d="M{x - 6:.1f},{bottom + 10:.1f} L{x + 6:.1f},{bottom + 10:.1f} L{x:.1f},{bottom + 20:.1f} Z" '
                 f'fill="{col}"/>')
    for i, (lev, _) in enumerate(ROWS):
        s.append(text(LEFT - 20, TOP + i * RH + RH / 2 + 5, lev, 16, "end", INK, 500))
    for lev, j, note in NOTES:
        i = [r[0] for r in ROWS].index(lev)
        if lev == "b value":
            s.append(text(xc[j] - CW / 2 + 12, TOP + (i + 1) * RH - 4, note, 11, "start", GREY, italic=True))
        else:
            s.append(text(xc[j] + CW / 2 - 8, TOP + i * RH + 13, note, 11, "end", GREY, italic=True))
    # legend
    ly = bottom + 50
    s.append(box(LEFT + 40, ly, 70, BH, "#dddddd", "#555555"))
    s.append(text(LEFT + 85, ly + 20, "branch", 15, "start"))
    s.append(box(LEFT + 250, ly, 70, BH, "white", "#555555", dash=True))
    s.append(text(LEFT + 295, ly + 20, "open, to discuss", 15, "start"))
    s.append(box(LEFT + 520, ly, 70, BH, "white", "#555555"))
    s.append(text(LEFT + 565, ly + 20, "fixed", 15, "start"))
    s.append(text(LEFT + 700, ly + 20, "equal weights in each level", 15, "start", GREY))
    s.append(text(LEFT, ly + 66, "S10 Strasser 2010, T17 Thingbaijam 2017, AH17 Allen and Hayes 2017, L14 Leonard 2014, "
                  "WC94 Wells and Coppersmith 1994, M17 Montalva 2017, Z16 Zhao 2016, AG20 Abrahamson and Gülerce 2020,",
                  12, "start", GREY))
    s.append(text(LEFT, ly + 84, "Y97 Youngs 1997, A15 Abrahamson 2015 (BC Hydro), χ geodetic coupling, ψ seismic share of the slip rate. "
                  "Outside the tree, as comparisons: no faults, GMM sets 1R, CSN and GEM.", 12, "start", GREY))
    s.append("</svg>")
    OUT.mkdir(exist_ok=True)
    p = OUT / "logictree.svg"
    p.write_text("\n".join(s), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(OUT / "logictree.pdf"), str(p)], check=True)
    subprocess.run(["rsvg-convert", "-z", "1.5", "-o", str(OUT / "logictree.png"), str(p)], check=True)


if __name__ == "__main__":
    build()
