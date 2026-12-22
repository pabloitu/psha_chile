"""Classified catalogue, north and south maps (Mw >= 4.5, each event in the colour of the sub-class of its weight-1
class, shared events grey), with the western edge and the crustal area: the run's check figure class_map.png drawn
again from the classified catalogue of config/fig.yaml by the same function (psha9 catalog/class_figs.py, fig_map),
without rerunning the classification. Writes figures/out/catalog/class_map.png."""
from class_common import CF, P, RUN, catalog

c = catalog()
c = c[c.in_box]
CF.fig_map(RUN, c)
x = c[c.mw >= CF.K["m_min"] - 0.05]
print(f"{RUN.name}: class_map n = {len(x):,} events of Mw >= {CF.K['m_min']:g} in the box, "
      f"{x.time.str[:4].min()}-{x.time.str[:4].max()}, shared class {(CF.show(x) == 'split').sum():,}")
