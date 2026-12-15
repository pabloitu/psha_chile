# All M >= 7 events of the frozen catalog as tex tables (28 rows per table), names from the Ruiz & Madariaga match (non-weak)
import pandas as pd

from common import PAL, ROOT

OUT = ROOT / "presentations" / "261104_catalog_review"
d = pd.read_csv(ROOT / "results" / "cat_handler_2" / "frozen" / "2026-11-04" / "catalog.csv", dtype={"id": str}, low_memory=False)
rm = pd.read_csv(ROOT / "results" / "cat_handler_2" / "check" / "review_rm.csv", dtype={"id": str})
rm = rm[~rm["weak"].astype(bool) & rm["id"].notna()].set_index("id")["name"]
d = d[d["mag"] >= 7].sort_values("time_iso").copy()
d["name"] = d["id"].map(rm).fillna("")
d["cls"] = d["class"].map(PAL.NAME)
ERAS = [("1513-1899", d["year"] < 1900), ("1900-1963", (d["year"] >= 1900) & (d["year"] < 1964)), ("1964-2022", d["year"] >= 1964)]
N = 28
k = 0
for era, m in ERAS:
    t = d[m]
    for i in range(0, len(t), N):
        k += 1
        L = [r"\begin{tabular}{@{}llrrrrlll@{}}", r"\toprule",
             r"date & name (R\&M 2018) & $M$ & lat & lon & depth & status & class & rule \\", r"\midrule"]
        for _, r in t.iloc[i:i + N].iterrows():
            z = "--" if pd.isna(r["depth"]) else f"{r['depth']:.0f}"
            L.append(f"{r['time_iso'][:10]} & {r['name']} & {r['mag']:.1f} & {r['latitude']:.2f} & {r['longitude']:.2f} & {z} & "
                     f"{r['depth_status'].replace('_', ' ')} & {r['cls']} & {r['cls_rule'].replace('_', ' ')} \\\\")
        L += [r"\bottomrule", r"\end{tabular}"]
        (OUT / f"m7_{k}.tex").write_text("\n".join(L) + "\n")
        print(k, era, i + 1, min(i + N, len(t)), "of", len(t))
