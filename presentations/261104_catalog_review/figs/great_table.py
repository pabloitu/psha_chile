# Tables of the great events (catalog_marked.csv: great == 1 with a label) as booktabs tex; notes to a separate file
import re

import pandas as pd

from common import ROOT

OUT = ROOT / "presentations" / "261104_catalog_review"
d = pd.read_csv(ROOT / "results" / "cat_handler_2" / "catalog_marked.csv", dtype={"id": str}, low_memory=False)
d = d[(d["great"] == 1) & d["label"].notna()].sort_values("time_iso")

SHORT = [(r"CERESIS-GEM \(GEM historical catalogue\)", "CERESIS-GEM"), (r"Ruiz and Madariaga 2018 \((\w+)\.csv\)", r"R\\&M 2018"),
         (r"rule (\w+) \(cat_handler_2\)", r"rule \\texttt{\1}"), (r"Cabello et al\. 2025 remark Crustal \((.*)\)", r"Cabello remark"), (r"Ruiz and Madariaga 2018; Kanamori and Rivera 2017", "R\\\\&M 2018; Kanamori \\\\& Rivera 2017"), (r"Pelayo and Wiens 1989; Lomnitz 1970", "Pelayo \\\\& Wiens 1989"),
         (r" \(class_overrides\.csv\)", ""), (r"CSN, converted by Cabello et al\. 2025", "CSN (Cabello)"), (r"_", r"\\_")]


def short(s):
    s = str(s)
    for a, b in SHORT:
        s = re.sub(a, b, s)
    return s


def tex(rows, name):
    L = [r"\begin{tabular}{@{}llrrrlll@{}}", r"\toprule", r"date & name & $M_w$ & lat & lon & class & $M_w$ source & class source \\", r"\midrule"]
    for _, r in rows.iterrows():
        L.append(f"{r['time_iso'][:10]} & {r['label']} & {r['mag']:.1f} & {r['latitude']:.2f} & {r['longitude']:.2f} & {r['class_label']} & "
                 f"{short(r['mag_ref'])} & {short(r['class_ref'])} \\\\")
    L += [r"\bottomrule", r"\end{tabular}"]
    (OUT / f"{name}.tex").write_text("\n".join(L) + "\n")
    notes = [f"{r['label']}: {r['note']}" for _, r in rows.iterrows() if isinstance(r["note"], str)]
    (OUT / f"{name}_notes.tex").write_text(("\\begin{itemize}\n" + "".join(f"\\item {short(n)}\n" for n in notes) + "\\end{itemize}\n") if notes else "")
    print(name, len(rows), "rows,", len(notes), "notes")


tex(d[d["year"] < 1900], "great_pre1900")
tex(d[(d["year"] >= 1900) & (d["year"] < 1964)], "great_1900_1963")
tex(d[d["year"] >= 1964], "great_post1964")
