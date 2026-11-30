"""The check sheet of the figures: figures/out/CONTACT_SHEET.pdf, one page per drawn figure with its number, name,
message and status as in docs/FIGURES.md, the trial and check figures that are not redrawn marked as such, and the
rows listed but not drawn on the last pages."""
import re
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

from psha9.common import plots as P

PAGE = (11.69, 8.27)
PX = 2200


def rows():
    """Rows of the manifest: section, number, figure, message, status, script and the image files."""
    out, sec = [], ""
    for line in (P.ROOT / "docs/FIGURES.md").read_text().splitlines():
        if line.startswith("## "):
            sec = line[3:]
        if not line.startswith("| ") or line.startswith("| # ") or line.startswith("|---"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) != 6:
            continue
        files, base = [], None
        for t in re.findall(r"`([^`]+\.png)`", c[5]):
            f = P.ROOT / t if "/" in t else base / t
            base = f.parent
            files.append(f)
        out.append(dict(section=sec, n=c[0], figure=c[1], message=c[2], status=c[3], script=c[4].replace("`", ""), files=files))
    return out


def text(fig, x, y, s, width, **kw):
    t = "\n".join(textwrap.wrap(s, width))
    fig.text(x, y, t, va="top", ha="left", **kw)
    return t.count("\n") + 1


P.apply(9)
R = rows()
drawn = [r for r in R if r["files"] and any(f.exists() for f in r["files"])]
listed = [r for r in R if r not in drawn]
with PdfPages(P.ROOT / P.CFG["out"] / "CONTACT_SHEET.pdf") as pdf:
    fig = plt.figure(figsize=PAGE)
    fig.text(0.06, 0.9, "psha_chile9 figures of the frozen stages (DATA, CAT, STATS)", fontsize=18)
    fig.text(0.06, 0.85, f"{len(R)} rows of docs/FIGURES.md: {len(drawn)} with a figure on the next pages, {len(listed)} listed only (last pages)",
             fontsize=11, color="0.3")
    y, pg = 0.78, 2
    for i, r in enumerate(drawn):
        fig.text(0.06 + 0.47 * (i // 30), y - 0.024 * (i % 30), f"{pg:>3}  {r['n'] or '·':>2}  {r['figure'][:62]}", fontsize=6.5,
                 family="DejaVu Sans Mono")
        pg += sum(f.exists() for f in r["files"])
    pdf.savefig(fig)
    plt.close(fig)
    for r in drawn:
        for f in [f for f in r["files"] if f.exists()]:
            fig = plt.figure(figsize=PAGE)
            n = text(fig, 0.04, 0.97, f"{r['section']}  ·  {r['n'] or 'no number'}  ·  {r['figure']}", 150, fontsize=10, weight="medium")
            y = 0.97 - 0.028 * n
            n = text(fig, 0.04, y, r["message"], 170, fontsize=8.5, color="0.2")
            y -= 0.025 * n
            col = "#c0141c" if r["status"].startswith(("needs", "trial", "to draw")) else "0.35"
            n = text(fig, 0.04, y, f"{r['status']}  ·  {r['script']}  ·  {f.relative_to(P.ROOT)}", 190, fontsize=7.5, color=col)
            y -= 0.022 * n + 0.01
            im = Image.open(f).convert("RGB")
            im.thumbnail((PX, PX))
            a = np.asarray(im)
            ax = fig.add_axes([0.03, 0.02, 0.94, y - 0.03])
            ax.imshow(a, interpolation="lanczos")
            ax.set_axis_off()
            pdf.savefig(fig, dpi=150)
            plt.close(fig)
    for k in range(0, len(listed), 14):
        fig = plt.figure(figsize=PAGE)
        fig.text(0.04, 0.96, "Listed, not drawn", fontsize=14)
        y = 0.91
        for r in listed[k:k + 14]:
            n = text(fig, 0.04, y, f"{r['section']}  ·  {r['n'] or '·'}  ·  {r['figure']}", 160, fontsize=8, weight="medium")
            y -= 0.022 * n
            n = text(fig, 0.06, y, f"{r['status']}", 170, fontsize=7.5, color="#c0141c")
            y -= 0.021 * n + 0.012
        pdf.savefig(fig)
        plt.close(fig)
print(f"{len(drawn)} rows drawn, {len(listed)} listed only")
