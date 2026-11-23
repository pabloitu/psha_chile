# STATUS (23 Nov)

## Done and frozen (D-ORC-05)
| stage | run | what it holds |
|---|---|---|
| DATA | `runs/data/data-09` | frozen geometry (`data/raw/shapes/`), areas cut to the western edge, Antarctic plane, grids, site files with Vs30 800; inputs documented in `data/raw/README.md`, `CHANGES.md` |
| CAT | `runs/catalog/cat-15` (build), `cat-17` (classified, = `cat-16`) | Mw ≥ 4.5 catalogue with class weights; interface 4 972.6, in-slab 8 793.8, crustal 1 292.7, outer rise 688.0 |
| STATS | `runs/stats/stats-06` | completeness, fits (both shapes, pads), declustered fits (four algorithms), nodal planes, crustal cell classes, in-slab depth model |
| STATS | `runs/stats/stats-09` | moment rates against the budget; moment-constrained fits (rule H) for the margin, seg1–seg7 and the Antarctic plane |

Method notes written: `docs/methods/CLASSIFICATION.md` (to revise), `docs/methods/SEGMENTATION.md`.

## What each source stage reads
- **IF:** footprints `data/raw/shapes/interface_footprints.geojson` (edge to 50 km; 60 km tornado row); seismic fits `stats-06` (`fits.csv`, nearest-neighbour rows of `fits_declustered.csv`, `fits_pad.csv`); moment-constrained fits `stats-09/fits_geodetic.csv`, construction H, taper, bottom 50, χ 0.7 / 0.8 / 0.9: the tapered GR to `list_end` plus `char` per year spread over the 0.1 bins within `cap` ± 2 × 0.286 (normal weights summing to 1); Antarctic rows unit `antarctic`.
- **IS:** `stats-06/npd.csv`, `depth_cells.csv`, fits; area and grid from `data-09`.
- **CR:** `stats-06/npd.csv`, `crustal_cell_class.csv`, fits; database A `data/raw/faults/faults_A_2026-11-22`; B in `data/restricted/faults/`.
- **GMM:** flatfiles `data/raw/ground_motion/bastias_2026-11-15/`.
- **HAZ:** `data-09/sites_cities.csv` (16), `sites_grid.csv` (0.05°, Vs30 800).

## Not started
IF, IS, CR, GMM, HAZ, tornado, FIG. psha_chile8's last sources (for the port): interface `model/interface/nrml_2026-11-18/`, in-slab `model/inslab/nrml/2026-11-18i/`, crustal `model/crustal/nrml/2026-11-18b/`.

## Pablo
- Send the note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`, Q-84).
- Send the co-author questions (QUESTIONS.md, first table).
