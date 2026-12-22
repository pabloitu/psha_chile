"""Class totals under other settings of the classification rules, against the classified catalogue of config/fig.yaml
(topic 20 D: psha_chile8 catalog/FIGURES/classes/sensitivity.png, rerun on the current rules; Pablo, 1-2 Dec: rerun
with the new results, the settings settled for other reasons left out: hardening (weights used as computed, CAT_04
question 7), the band width from the Slab2 depth error and the 13 Nov rule set). The catalogue build is classified in
memory by psha9.catalog.classify (read only) once per row, one setting changed at a time; the baseline reproduces the
classified catalogue exactly. Change of the summed interface, in-slab and crustal weight of the events in the
collection box, Mw >= 4.5 and Mw >= 5.5. Rows: band half-width 10 and 20 km (15, Q-69); band end at a slab top of
50 km and a 5 km fade (sharp at 60, D-CLS-08); mechanism factor not used, 2 and 8 (3.9); reverse near-pass as a hard
cut at m = 1 (m <= 2, CAT_04 item c); crustal spread ± 20 km above and below the slab top (none, CAT_04 item e);
depth-error floor 3 and 8 km (5); events without a depth left out (they take the shares, D-CLS-06)."""
import copy
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from psha9.catalog import classify as C
from psha9.common import plots as P

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

FAM = [("w_interface", "Interface", P.FAMILY_COLOR["interface"]), ("w_inslab", "In-slab", P.FAMILY_COLOR["in-slab"]),
       ("w_crustal", "Crustal", P.FAMILY_COLOR["crustal"])]
SI, SC = C.SI, C.SC
src = P.ROOT / yaml.safe_load((P.run("classes") / "run.yaml").read_text())["reads"]["catalog"]
c = pd.read_csv(src / "catalog.csv", low_memory=False)
rej = C.rejected(src, c.event_id[~C.has_depth(c)])
G0 = C.geometry(c, rej)
box_ = (c.in_box.astype(bool) & c.nonquake.isna()).to_numpy()


def totals(o, drop_nodepth=False):
    k = box_ & ~(o.rule.str.startswith("nodepth").to_numpy(bool) if drop_nodepth else np.zeros(len(o), bool))
    return {m: o[[f for f, _, _ in FAM]].to_numpy()[k & (c.mw >= m - 0.05).to_numpy(bool)].sum(0) for m in (4.5, 5.5)}


def with_settings(d, f):
    """Run f with the settings in d (dict, section) changed in memory, then put them back."""
    old = copy.deepcopy(d[0])
    d[0].update(d[1])
    try:
        return f()
    finally:
        d[0].clear()
        d[0].update(old)


def floor(v):
    old = C.S["sig_min"]
    C.S["sig_min"] = v
    try:
        return C.classify(C.geometry(c, rej))[0]
    finally:
        C.S["sig_min"] = old


base = C.classify(G0)[0]
ref = pd.read_csv(P.run("classes") / "classes.csv")
assert np.allclose(base[[f for f, _, _ in FAM]].to_numpy(), ref[[f for f, _, _ in FAM]].to_numpy(), atol=1e-6)
T0 = totals(base)
rows = [("Band half-width 10 km (15)", lambda: C.classify(G0, w=10.0)[0]), ("Band half-width 20 km", lambda: C.classify(G0, w=20.0)[0]),
        ("Band end at a slab top of 50 km (60)", lambda: with_settings((SI, {"top": 50.0}), lambda: C.classify(G0)[0])),
        ("Band end faded over ± 5 km", lambda: C.classify(G0, fade=5.0)[0]),
        ("Mechanisms not used", lambda: C.classify(G0, mech=False)[0]),
        ("Mechanism factor 2 (3.9)", lambda: with_settings((SI, {"lr": 2.0}), lambda: C.classify(G0)[0])),
        ("Mechanism factor 8", lambda: with_settings((SI, {"lr": 8.0}), lambda: C.classify(G0)[0])),
        ("Reverse near-pass: hard cut at m = 1 (m ≤ 2)", lambda: C.classify(G0, near=0.0)[0]),
        ("Crustal spread ± 20 km at the slab top (none)", lambda: with_settings((SC, {"diff": [-20.0, 20.0]}), lambda: C.classify(G0)[0])),
        ("Depth-error floor 3 km (5)", lambda: floor(3.0)), ("Depth-error floor 8 km", lambda: floor(8.0)),
        ("Events without a depth left out", None)]
R = []
for lab, f in rows:
    T = totals(base, True) if f is None else totals(f())
    R.append({"row": lab, **{f"{m}|{k}": 100 * (T[m][j] / T0[m][j] - 1) for m in T for j, (k, _, _) in enumerate(FAM)}})
R = pd.DataFrame(R)
pd.set_option("display.width", 200)
print(f"{src.name} classified as {P.run('classes').name}: change of the summed weights (%) per row, box, Mw ≥ 4.5 and 5.5")
print(R.round(1).to_string(index=False))
print(f"{P.run('classes').name}: summed weights in the box, " + "; ".join(
    f"Mw ≥ {m}: " + ", ".join(f"{lab} {T0[m][j]:,.0f}" for j, (_, lab, _) in enumerate(FAM)) for m in T0))
style.apply()
fig, ax = plt.subplots(1, 2, figsize=(6.9, 3.6), sharey=True, sharex=True, layout="constrained")
y = np.arange(len(R))[::-1]
for a, m in zip(ax, (4.5, 5.5)):
    P.darkgrid(a)
    for j, (k, lab, col) in enumerate(FAM):
        a.barh(y + (1 - j) * 0.26, R[f"{m}|{k}"], 0.24, color=col, label=lab, zorder=3)
    a.axvline(0, color="0.2", lw=0.6, zorder=4)
    a.set_xlabel("Summed weight against the classified catalogue (%)")
    a.text(0.98, 0.02, f"$M_\\mathrm{{w}}$ ≥ {m}", transform=a.transAxes, ha="right", va="bottom", fontsize=6.5)
    a.tick_params(length=0)
ax[0].set_yticks(y, R.row, fontsize=5.8)
box(fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=3, fontsize=6, **BOX))
P.save(fig, "catalog", "class_sensitivity")
