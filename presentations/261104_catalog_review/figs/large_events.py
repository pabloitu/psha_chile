# M >= 7 events of the frozen catalog: magnitude against year by family, era bands, named great events
import matplotlib.pyplot as plt
import pandas as pd

from common import PAL, ROOT, save

d = pd.read_csv(ROOT / "results" / "cat_handler_2" / "frozen" / "2026-11-04" / "catalog.csv", dtype={"id": str}, low_memory=False)
d = d[d["mag"] >= 7]
PAL.apply(9)
fig, a = plt.subplots(figsize=(6.3, 2.9))
for x0, x1, c in ((1500, 1900, "0.96"), (1900, 1964, "0.90"), (1964, 2023, "0.96")):
    a.axvspan(x0, x1, color=c, lw=0, zorder=0)
for fam, lab in (("interface", "interface"), ("in-slab", "intraslab"), ("crustal", "crustal"), ("excluded", "excluded")):
    e = d[d["family"] == fam]
    a.scatter(e["year"], e["mag"], s=12 + 9 * (e["mag"] - 7) ** 2 * 6, c=PAL.FAMILY[fam], ec="k", lw=0.3, alpha=0.85, label=f"{lab} ({len(e)})", zorder=3)
for y, m, t in ((1575, 9.1, "Valdivia 1575"), (1730, 9.1, "1730"), (1751, 9.0, "1751"), (1868, 9.0, "1868"), (1877, 8.8, "1877"), (1960, 9.5, "Valdivia 1960"),
                (2010, 8.8, "Maule 2010"), (1647, 8.4, "Santiago 1647"), (1950, 8.0, "Calama 1950")):
    a.annotate(t, (y, m), xytext=(10, -3) if t == "Valdivia 1960" else (0, 6), textcoords="offset points", ha="left" if t == "Valdivia 1960" else "center", fontsize=6.5)
for x, t in ((1700, "CERESIS-GEM, assigned depths"), (1932, "ISC-GEM / ISC\ndefault depths"), (1994, "GCMT\nfree depths")):
    a.text(x, 9.68, t, ha="center", fontsize=7, color="0.3")
a.set(xlim=(1500, 2025), ylim=(6.9, 10.0), xlabel="year", ylabel="$M_w$")
a.legend(loc="lower left", fontsize=7, ncol=4, handletextpad=0.3, columnspacing=0.8)
save(fig, "large_events.png")
