# Interface mechanism review (CAT_04, 21 Nov), trial, not used

One figure per event: left, a section along the slab dip through the event (catalogue events within 25 km, Slab2 top,
the ± 15 km band where the slab top is ≤ 60 km, the nodal planes and the local and 100 km slab planes at their
apparent dip); right, the lower-hemisphere mechanism with both slab planes and the convergence direction (257°).
Weights are those of `cat-07` (data-07; crustal sub-class `outside` north of 17.1° S becomes forearc on data-08).

- `case1–8`: chosen cases (passes, plane off, near-passes).
- `random1–8`: random order of the 91 events of Mw ≥ 6.5 with a mechanism over the shallow slab (`../random65.csv`, seed 21); 1–6 reviewed.
- `notfull1–24`: the 24 of them that are not fully interface, same order (`../random65_notfull.csv`); 1–23 reviewed.
- `index.csv`: every figure with the event, misfit m (local and 100 km plane), weights and the verdict from the review with Pablo.

Redraw one: `python ../case_fig.py <event_id> <name>` (reads `../mech_events_regional.csv`, from `../mech_check.py` and `../regional.py`).
