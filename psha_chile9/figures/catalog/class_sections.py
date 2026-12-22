"""East-west sections at 14 latitudes: events within ± 25 km of the line coloured by class, Slab2 top, relief (land
× 2, sea floor true), the crustal classes along the line, a location map. cat-17 (psha9 catalog/class_figs.py,
fig_sections); written to figures/out/catalog/figs/sections/."""
from class_common import CF, P, catalog

CF.fig_sections(P.ROOT / P.CFG["out"] / "catalog", catalog())
print("figures/out/catalog/figs/sections/")
Q = CF.K["sections"]
print(f"{P.run('classes').name}: sections at {', '.join(f'{-y:.2f}' for y in Q['lats'])}° S, events within ± {Q['half'] * 111:.0f} km, "
      f"Mw ≥ {Q['m_min']:g}, relief × {Q['ex']:g}")
