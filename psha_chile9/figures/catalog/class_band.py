"""Interface band (D-CLS-03): interface-like thrusts (mechanism misfit <= 1) against the Slab2 top, all depths and
calibrated or depth-phase depths; depth below the top against the slab-top depth; offset and width per subset; the
± 15 km band as dashed lines. cat-17 (psha9 catalog/class_figs.py, band and fig_band)."""
from class_common import CF, RUN, catalog

t, x = CF.band(catalog())
CF.fig_band(RUN, t, x)
