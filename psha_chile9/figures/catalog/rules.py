"""The catalogue rules as a grid: which source gives Mw, epicentre, depth and the focal mechanism, by period (columns, the
limits of the source time figure) and place (sub-rows, from the network year); in each cell the first choice (medium
weight) and the fallbacks after it in order, the cell coloured by the kind of the first choice (D-MAG-02, D-MAG-03, D-CAT-12,
D-CAT-14, D-CAT-16).

Pablo, 18 Dec (FIG_C): shorter and clearer than the box diagram, with the mechanisms; the network sub-rows on
top, plain place names (in the network, elsewhere), the first choice not bold (bold read as the most important). The epicentre and depth chains
are read from settings.locate of the build run of config/fig.yaml (run.yaml) and their first sources checked; the
period and place limits come from there too. The Mw chains are drawn as written here, their old-period order and years
checked against settings.magnitude. The mechanism order is the one of psha9.catalog.locate.mechanisms (not a
setting); before 1976 only ISC-GEM's literature mechanisms exist. CSN is the panel of the source figures: Potin et al.
(2024) to Jul 2020, the CSN web catalogue after.

19 Dec (REV_CAT_RULES, cat-53): one depth order inside the network (settings.locate.inside_depth: a relocation made for
depth first, then the local network, then the routine bulletins); the land / sea split and the 30 km rule are gone, so
depth has two sub-rows like the epicentre. Before 1904 the epicentre takes Cabello et al. and then the 1904–1963 order,
and the depth the 1904–1963 order (a Cabello depth is never used). For the caption, not drawn: low-quality depths
(ISC-GEM C, ISC-EHB L3, error > 20 km) come last in every depth cell; before 1964 only constrained depths count; no
event before 1904 has a depth; the CSN regional/W-phase Mw comes from the ISC Bulletin, else from Potin's file (ww);
CSN ML of 7.0 or more is not read (ml_max)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.patches import Rectangle

from psha9.common import plots as P

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

RUN = P.run("build")
ST = yaml.safe_load((RUN / "run.yaml").read_text())["settings"]
L, MG = ST["locate"], ST["magnitude"]
NAME = {"potin": "CSN", "csn": "CSN", "gccel": "GCCEL", "ehb1": "ISC-EHB", "ehb2": "ISC-EHB", "isc": "ISC", "comcat": "ComCat",
        "cabello": "Cabello et al.", "cent_ehb": "Centennial EHB", "iscgem": "ISC-GEM", "centennial": "Centennial"}
KIND = {"CSN": "local", "GCCEL": "best", "ISC-EHB": "best", "Centennial EHB": "best", "GCMT": "best", "ISC": "glob",
        "ComCat": "glob", "ISC-GEM": "glob", "ISC-GEM literature": "lit", "Ruiz & Madariaga": "lit", "Cabello et al.": "hist",
        "none": "hist"}
COL = {"lit": ("#e3defa", "Review or literature"), "best": ("#cfeee2", "Measured or calibrated"), "local": ("#fbdccf", "Local network"),
       "glob": ("#cde2fb", "Global or converted"), "hist": ("#e6e5df", "Historical")}
# relative column widths (by content), the label column (in), font size (pt), cell padding (in), line height (× font)
CW, LABW, FS, PAD, LH = [0.68, 1.0, 0.8, 0.8, 1.6], 1.3, 5.5, 0.04, 1.3


def chain(order, n, depth=False):
    """The first n distinct names of a locate order (ISC-EHB L3 and CSN in ISC left out; for depths the sources that
    never give one are skipped)."""
    out = []
    for k in order:
        if k in ("ehb3", "csn_isc") or (depth and k in L["never"]) or k not in NAME:
            continue
        if NAME[k] not in out:
            out.append(NAME[k])
    return out[:n]


y0, y1, y76, net = L["hist_before"], L["old_before"], MG["pre76"], L["network"]
assert MG["old"] == ["Centennial Mw", "ISC-GEM direct", "Centennial converted", "ISC-GEM proxy"], f"{RUN.name}: Mw old order changed"
assert MG["cab_before"] == y0, f"{RUN.name}: Mw historical limit changed"
assert y1 < y76 < net["from"], f"{RUN.name}: period limits out of order"
COLS = [f"before {y0}", f"{y0}–{y1 - 1}", f"{y1}–{y76 - 1}", f"{y76}–{net['from'] - 1}", f"{net['from']}–"]
tele, ins, dep = chain(L["outside"], 5), chain(L["inside"], 5), chain(L["inside_depth"], 5, True)
assert tele[0] == "GCCEL" and ins[0] == "CSN" and dep[:3] == ["GCCEL", "ISC-EHB", "CSN"], f"{RUN.name}: locate orders changed"
assert MG["m_hi"] == 5.4 and MG["wfam"][:2] == ["NEIC Mww", "GUC Mwr"], f"{RUN.name}: measured Mw order changed"
NET = f"In the network, {-net['lat'][1]:g}–{-net['lat'][0]:g}° S"
old = [NAME[k] for k in L["old"] if k in L["old_ok"]]
# row label, sub-row labels, cells: (first column, last column, first sub-row, last sub-row, chain)
ROWS = [("$\\mathbf{M}_\\mathbf{w}$", [""],
         [(0, 0, 0, 0, ["Ruiz & Madariaga", "Cabello et al."]),
          (1, 2, 0, 0, ["Ruiz & Madariaga", "Centennial", "ISC-GEM", "Centennial converted", "ISC-GEM proxy"]),
          (3, 4, 0, 0, ["GCMT", "W-phase or regional", "GCMT < 5.4 lowered", "Ruiz & Madariaga", "converted Ms, ML, mb"])]),
        ("Epicentre", [NET, "Elsewhere"],
         [(0, 0, 0, 1, chain(L["hist"], 3)), (1, 1, 0, 1, chain(L["old"], 3)), (2, 3, 0, 1, tele), (4, 4, 0, 0, ins), (4, 4, 1, 1, tele)]),
        ("Depth", [NET, "Elsewhere"],
         [(0, 1, 0, 1, old), (2, 3, 0, 1, chain(L["outside"], 5, True)), (4, 4, 0, 0, dep), (4, 4, 1, 1, chain(L["outside"], 5, True))]),
        ("Mechanism", [""], [(1, 2, 0, 0, ["ISC-GEM literature"]),
                             (3, 4, 0, 0, ["GCMT", "ComCat W-phase", "ComCat tensor", "ComCat planes", "ISC-GEM literature"])])]


def lines(ch, w, fs):
    """The chain as lines that fit w inches, broken only between sources: (bold, rest) per line, the first name bold."""
    n = int(w / (0.53 * fs / 72))
    out, cur = [], len(ch[0]) * 1.15
    out.append([ch[0], ""])
    for c in ch[1:]:
        t = " › " + c
        if cur + len(t) > n and (out[-1][0] or out[-1][1]):
            out[-1][1] += " ›"
            out.append(["", c])
            cur = len(c)
        else:
            out[-1][1] += t if out[-1][0] or out[-1][1] else c
            cur += len(t)
    return [tuple(v) for v in out]


def draw(width, name, slide=False):
    fs = FS if not slide else 12.0
    style.apply(fs)
    k = fs / FS
    lab, pad, lh = LABW * k, PAD * k, LH * fs / 72
    x = [lab]
    for c in CW:
        x.append(x[-1] + c / sum(CW) * (width - lab))
    cell = {}
    for i, (_, subs, cells) in enumerate(ROWS):
        for a, b, s0, s1, ch in cells:
            cell[i, a, b, s0, s1] = lines(ch, x[b + 1] - x[a] - 2 * pad - 0.02, fs)
    sub = []
    for i, (_, subs, cells) in enumerate(ROWS):
        sub.append([max([len(v) for (r, a, b, s0, s1), v in cell.items() if r == i and s0 == s1 == j] + [1]) * lh + 2 * pad for j in range(len(subs))])
    head = 2.2 * fs / 72
    tot = head + sum(map(sum, sub)) + 0.04 * k * len(ROWS) + 3.0 * fs / 72
    fig = plt.figure(figsize=(width, tot))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, width), ylim=(tot, 0))
    ax.axis("off")
    for j, c in enumerate(COLS):
        ax.text((x[j] + x[j + 1]) / 2, head - 0.4 * fs / 72, c, ha="center", va="bottom", color="0.3")
    used, y = set(), head
    for i, (rl, subs, cells) in enumerate(ROWS):
        ys = [y]
        for h in sub[i]:
            ys.append(ys[-1] + h)
        ax.text(0.02 * k, (ys[0] + ys[-1]) / 2 if len(subs) == 1 else ys[0] + sub[i][0] / 2, rl, va="center", fontweight="bold")
        for j, s in enumerate(subs):
            if s:
                ax.text(lab - 0.05 * k, (ys[j] + ys[j + 1]) / 2, s, ha="right", va="center", color="0.35", fontsize=fs - 0.5)
        for a, b, s0, s1, ch in cells:
            kind = KIND.get(ch[0], "best")
            used.add(kind)
            ax.add_patch(Rectangle((x[a] + 0.012, ys[s0] + 0.012), x[b + 1] - x[a] - 0.024, ys[s1 + 1] - ys[s0] - 0.024, fc=COL[kind][0], ec="none"))
            yy = (ys[s0] + ys[s1 + 1]) / 2 - (len(cell[i, a, b, s0, s1]) - 1) * lh / 2
            for n, (bo, rest) in enumerate(cell[i, a, b, s0, s1]):
                t = ax.text(x[a] + pad, yy + n * lh, bo, va="center", fontweight="medium")
                ax.annotate(rest, (1, 0), xycoords=t, va="bottom", color="0.25") if bo else ax.text(x[a] + pad, yy + n * lh, rest, va="center", color="0.25")
        y = ys[-1] + 0.04 * k
    h = [Rectangle((0, 0), 1, 1, fc=v[0], ec="none", label=v[1]) for q, v in COL.items() if q in used]
    box(ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=len(h), fontsize=fs, handlelength=1.2, **BOX))
    return P.save(fig, "catalog", name, pdf=not slide, slide=slide)


draw(6.9, "catalog_rules")
draw(16.0, "catalog_rules_slide", slide=True)
print(f"{RUN.name}: rules from settings.locate and settings.magnitude (network {net['from']}–, {-net['lat'][1]:g}–{-net['lat'][0]:g}° S; "
      f"depth in the network: {' > '.join(dep)}; elsewhere: {' > '.join(chain(L['outside'], 5, True))}; CSN ML read below {MG['ml_max']:g}; "
      f"Potin {', '.join(MG['potin']['types'])} read as {MG['potin']['as']} unless {', '.join(MG['potin']['unless'])})")
