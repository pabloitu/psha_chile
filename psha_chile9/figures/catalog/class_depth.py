"""Depth below the Slab2 top per range of slab-top depth: summed class weights, weight-1 events only, and the events
with a mechanism (interface-like or not); measured depths, Mw >= 4.5. cat-17 (psha9 catalog/class_figs.py, fig_depth)."""
from class_common import CF, RUN, catalog

CF.fig_depth(RUN, catalog())
