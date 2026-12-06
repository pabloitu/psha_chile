"""Trial, not used by the pipeline (Brief IF_13, 6 Dec). if-07 against if-06: the branches of the margin (N(>= 5, 7, 8,
8.5, 9), b, moment), the interface N(>= 8) of every tornado row both runs hold, the Antarctic lists (if-06 at coupling 0.5
on DATA's 30 deg plane, and the same times 0.24 for the 0.12 of D-IF-10), and the six master units of master_own against
the trial of IF_08 (trials/master_segments: own_units.csv, the margin's table, stats-11; its source files).

Writes trials/base_update/compare_if_*.csv. Usage: python trials/base_update/compare_if.py
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
RI = TD.parents[1] / "runs" / "interface"
MS = TD.parents[1] / "trials" / "master_segments"
Q = ["N5", "N7", "N8", "N8.5", "N9"]
TRIAL = {"master1": "seg1", "master2": "m23", "master3": "s255", "master4": "n255", "master5": "seg6", "master6": "seg7"}


def rates(r):
    return pd.read_csv(RI / r / "tables" / "rates.csv").set_index(["id", "source"])


def xml_list(f, key):
    """Bin centres and rates of the source whose id holds `key` in a NRML file."""
    t = f.read_text()
    a = t.index(f'id="{key}')
    s = t[a:t.index("</complexFaultSource>", a)]
    m0, r = float(re.search(r'minMag="([^"]+)"', s)[1]), np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s)[1].split(), float)
    return np.round(m0 + 0.1 * np.arange(r.size), 2), r


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    a, b = rates("if-06"), rates("if-07")
    # the branches of the margin
    ids = [i for i in b.index.get_level_values(0).unique() if (i, "interface") in a.index and i.startswith("margin")]
    m = pd.DataFrame({i: {**{f"{k}_06": a.loc[(i, "interface"), k] for k in Q + ["b_value", "moment"]},
                          **{f"{k}_07": b.loc[(i, "interface"), k] for k in Q + ["b_value", "moment"]}} for i in ids}).T
    for k in Q + ["moment"]:
        m[f"r_{k}"] = m[f"{k}_07"] / m[f"{k}_06"]
    m.to_csv(TD / "compare_if_margin.csv", float_format="%.6g")
    print(m[["b_value_06", "b_value_07"] + [f"r_{k}" for k in Q + ["moment"]]].round(4).to_string())
    # tornado rows of both runs
    rw = lambda r: {x["id"]: x for x in json.loads((RI / r / "nrml" / "tornado.json").read_text())["rows"]}
    t6, t7 = rw("if-06"), rw("if-07")
    print("rows only in if-06:", sorted(set(t6) - set(t7)), "| only in if-07:", sorted(set(t7) - set(t6)), "| both:", len(set(t6) & set(t7)))
    # the Antarctic lists
    an = pd.DataFrame({"if-06, coupling 0.5": a.xs("antarctic", level=1).loc["margin_full_own_taper_ml_seis", Q[:4] + ["m_top", "b_value", "moment"]],
                       "if-07": b.xs("antarctic", level=1).loc["margin_full_own_taper_ml_seis", Q[:4] + ["m_top", "b_value", "moment"]]})
    an["if-06 × 0.24 (0.12)"] = an["if-06, coupling 0.5"] * np.where(an.index.isin(["m_top", "b_value"]), 1.0, 0.24)
    ar = {r: pd.read_csv(RI / r / "tables" / "areas.csv").query("bottom == 50 and source == 'antarctic'").area_km2.iloc[0] for r in ("if-06", "if-07")}
    print(an.round(6).to_string(), "\nAntarctic area, km2:", {k: round(v) for k, v in ar.items()})
    an.to_csv(TD / "compare_if_antarctic.csv", float_format="%.6g")
    # master_own against the trial
    t = pd.read_csv(MS / "own_units.csv").query("table == 'margin'").set_index("unit")
    mo = b.xs("master_full_own_taper_ml_seis", level=0)
    ab = pd.read_csv(RI / "if-07" / "tables" / "areas.csv").query("bottom == 50").set_index("source").area_km2
    ac = pd.read_csv(RI / "if-06" / "tables" / "area_check.csv").query("id == 'seg_full_own_taper_ml_seis' and msr == 'strasser'").set_index("source").area_km2
    sh = (72715.0 - ac["seg4"]) / ac["seg5"]
    area_trial = {"master1": ac["seg1"], "master2": ac["seg2"] + ac["seg3"], "master3": ac["seg4"] + sh * ac["seg5"], "master4": (1 - sh) * ac["seg5"],
                  "master5": ac["seg6"], "master6": ac["seg7"]}
    rows = []
    for u, k in TRIAL.items():
        c, n = xml_list(MS / "sources" / "own_margin_strasser.xml", f"own_margin_{k}_" if k in ("s255", "n255") else ("rest_own_margin_m23" if k == "m23" else f"own_margin_{k}_"))
        rows.append(dict(unit=u, trial=k, b_trial=t.loc[k, "b"], b=mo.loc[u, "b_value"], mmax_trial=t.loc[k, "mmax"], m_top=mo.loc[u, "m_top"],
                         N5_trial=t.loc[k, "N5"], N5=mo.loc[u, "N5"], N7_trial=t.loc[k, "N7"], N7=mo.loc[u, "N7"], N8_trial=t.loc[k, "N8"], N8=mo.loc[u, "N8"],
                         N8_trial_file=float(n[c > 7.95].sum()), area_trial=area_trial[u], area=ab[u]))
    x = pd.DataFrame(rows)
    x["r_N5"], x["r_N8"], x["r_area"] = x.N5 / x.N5_trial, x.N8 / x.N8_trial, x.area / x.area_trial
    x.to_csv(TD / "compare_if_master.csv", index=False, float_format="%.6g")
    print(x.round(4).to_string(index=False))
