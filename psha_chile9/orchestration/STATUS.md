# STATUS (30 Nov)

## The base: final and closed (D-ORC-05)
| stage | run | what it holds |
|---|---|---|
| DATA | `runs/data/data-09` | frozen geometry (`data/raw/shapes/`), areas cut to the western edge, Antarctic plane, grids, site files with Vs30 800; inputs documented in `data/raw/README.md`, `CHANGES.md` |
| CAT | `runs/catalog/cat-22` (build), `cat-23` (classified); final, 27 Nov | Mw ≥ 4.5 catalogue with class weights; interface 4 972.6, in-slab 8 781.0, crustal 1 304.4, outer rise 688.0. Tornado row: NonLinLoc depths for Potin, being rebuilt on the final recipe |
| STATS | `runs/stats/stats-11`; final, 27 Nov | completeness, fits (both shapes, pads, three uncertainty methods), declustered fits, nodal planes, crustal cell classes, in-slab depth model, moment rates, moment-constrained fits (rule H), regional units `arc_lofs` and `forearc_inland`, files for FMD figures |
| IF | `runs/interface/if-03`; 28 Nov | interface sources: margin and seg1–seg7, seismic and moment-constrained, Antarctic plane; `tree.json`, `tornado.json`; moment checks hold |
| IS | `runs/inslab/is-03`; 27 Nov | in-slab sources: pattern (n = 3), depth model with the calibrated kernel, 25 branches, 20 tornado rows; `tree.json`, `tornado.json` |
| CR | `runs/crustal/cr-20`; 30 Nov | crustal sources: seismicity model per region (cut at Mw 6 where faults are mapped), multi-fault Liquiñe–Ofqui and Magallanes–Fagnano by SHERIFS and by the inversion; 36 paths, 23 tornado rows, 128 files; one-site OpenQuake jobs ran (calcs 706, 707) |
| tornado row | `cat-24` / `cat-25`, `stats-12` | the same chain with NonLinLoc depths for Potin |

Method notes, reviewed rule by rule with Pablo (METHODS_01, 24 Nov): `docs/methods/DATA.md`, `CATALOGUE.md`, `CLASSIFICATION.md`, `STATS.md`, `SEGMENTATION.md`. Changes from the review wait for the final run (PLAN, "Final run").

Figures: the base figures (topics 1–44) are final, 63 approved (`docs/FIGURES.md`); next the interface and in-slab figures on `if-03` and `is-03`, the crustal ones on `cr-20`. Decided and waiting for the next base update: the Antarctic plane and rule (D-CLS-14).

## What each source stage reads
- **IF:** footprints `data/raw/shapes/interface_footprints.geojson` (edge to 50 km; 60 km tornado row); seismic fits `stats-11` (`fits.csv`, nearest-neighbour rows of `fits_declustered.csv`, `fits_pad.csv`); moment-constrained fits `stats-11/fits_geodetic.csv`, construction H, taper, bottom 50, χ 0.7 / 0.8 / 0.9: the tapered GR to `list_end` plus `char` per year spread over the 0.1 bins within `cap` ± 2 × 0.286 (normal weights summing to 1); Antarctic rows unit `antarctic`.
- **IS:** `stats-11/npd.csv`, `depth_cells.csv`, fits; area and grid from `data-09`.
- **CR:** `stats-11/npd.csv`, `crustal_cell_class.csv`, fits and the regional units `arc_lofs`, `forearc_inland`; database A `data/raw/faults/faults_A_2026-11-22`; B in `data/restricted/faults/`.
- **GMM:** flatfiles `data/raw/ground_motion/bastias_2026-11-15/`.
- **HAZ:** `data-09/sites_cities.csv` (16), `sites_grid.csv` (0.05°, Vs30 800).

## Not started
GMM, HAZ, tornado; the method notes of the three source stages. Every source family is published for HAZ (`if-03`, `is-03`, `cr-20`).

For HAZ: OpenQuake 3.26.2 fails on a multi-fault source name with a character beyond latin-1; 66 crustal files still carry an en dash in single-fault source names (not sized by the engine so far).

Configs still pointing to old runs: `config/fig.yaml` (`cat-15` / `cat-17`).

## Pablo
- Papers to place in `refs/`: Bergman et al. 2023 (GCCEL), Hausman and Wise 1977, Maldonado et al. 2021, Frohlich 1992 and 2006, Kostrov 1974, Zaliapin and Ben-Zion 2013, Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, Helmstetter et al. 2007, van der Elst 2021, Keefer and Bodily 1983; quoted secondhand: Moernaut et al. 2018, Marinière et al. 2021, Kagan, Jackson and Geller 2012, Scholz and Campos 2012. `docs/REFERENCES.md` is behind `refs/` (15 PDFs without a row); to sync.
- A source for the 30° dip of the Antarctic plane, if there is one; the Puerto Williams coordinates.
- Send the note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`, Q-84) and the co-author questions (QUESTIONS.md, first table).
- The Liquiñe–Ofqui slip-rate question for the co-authors (Q-23).
