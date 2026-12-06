# STATUS (6 Dec)

## The base: final and closed (D-ORC-05)
| stage | run | what it holds |
|---|---|---|
| DATA | `runs/data/data-09` | frozen geometry (`data/raw/shapes/`), areas cut to the western edge, Antarctic plane, grids, site files with Vs30 800; inputs documented in `data/raw/README.md`, `CHANGES.md` |
| CAT | `runs/catalog/cat-22` (build), `cat-23` (classified); final, 27 Nov | Mw ≥ 4.5 catalogue with class weights; interface 4 972.6, in-slab 8 781.0, crustal 1 304.4, outer rise 688.0. Tornado row: NonLinLoc depths for Potin, being rebuilt on the final recipe |
| STATS | `runs/stats/stats-11`; final, 27 Nov | completeness, fits (both shapes, pads, three uncertainty methods), declustered fits, nodal planes, crustal cell classes, in-slab depth model, moment rates, moment-constrained fits (rule H), regional units `arc_lofs` and `forearc_inland`, files for FMD figures |
| IF | `runs/interface/if-06`; 3 Dec (superseded, `if-07` to build) | the tree decided 5–6 Dec: full margin alone, 4 branches, 26 tornado rows, Antarctic coupling 0.12 (D-IF-03, D-IF-16) |
| IS | `runs/inslab/is-05`; 5 Dec | in-slab sources with the kernel n 7, power 2.0, floor 2.5 km; tree and rows as `is-04` |
| CR | `runs/crustal/cr-21`; 1 Dec | crustal sources, the tree after the tornado: 12 paths (SHERIFS × ψ × law, inversion × law); 26 tornado rows with the single-fault rows at four couplings; coupling tables |
| HAZ | `runs/hazard/haz-03`, `haz-05` (grid, before the pruning), `haz-06`, `haz-07`; 1–4 Dec | the pruned model at 21 sites and its tornado at 25 coastal-heavy sites; the grid of the pruned model not run |
| GMM | `runs/gmm/gmm-03`; 5 Dec | residuals of 17 candidates (with Contreras & Boroschek 2015); the model set `proposed` and `csn_exact` in `config/model.yaml`; launcher `psha9.gmm.oqrun` |
| compare | `runs/compare/csn-01`; 2 Dec | the CSN model (MASCSN26) at our 21 sites and on our grid, with their and our GMMs (`src/psha9/compare/`) |
| tornado row | `cat-24` / `cat-25`, `stats-12` | the same chain with NonLinLoc depths for Potin |

Method notes, reviewed rule by rule with Pablo (METHODS_01, 24 Nov): `docs/methods/DATA.md`, `CATALOGUE.md`, `CLASSIFICATION.md`, `STATS.md`, `SEGMENTATION.md`. Changes from the review wait for the final run (PLAN, "Final run").

Figures: the base figures (topics 1–44) are final, 63 approved (`docs/FIGURES.md`); next the interface, in-slab and crustal figures on `if-05`, `is-04`, `cr-21` (same files as `if-04`, `is-03`, `cr-20`). Decided and waiting for the next base update: the Antarctic plane and rule (D-CLS-14).

## What each source stage reads
- **IF:** footprints `data/raw/shapes/interface_footprints.geojson` (edge to 50 km; 60 km tornado row); seismic fits `stats-11` (`fits.csv`, nearest-neighbour rows of `fits_declustered.csv`, `fits_pad.csv`); moment-constrained fits `stats-11/fits_geodetic.csv`, construction H, taper, bottom 50, χ 0.7 / 0.8 / 0.9: the tapered GR to `list_end` plus `char` per year spread over the 0.1 bins within `cap` ± 2 × 0.286 (normal weights summing to 1); Antarctic rows unit `antarctic`.
- **IS:** `stats-11/npd.csv`, `depth_cells.csv`, fits; area and grid from `data-09`.
- **CR:** `stats-11/npd.csv`, `crustal_cell_class.csv`, fits and the regional units `arc_lofs`, `forearc_inland`; database A `data/raw/faults/faults_A_2026-11-22`; B in `data/restricted/faults/`.
- **GMM:** flatfiles `data/raw/ground_motion/bastias_2026-11-15/`.
- **HAZ:** `data-09/sites_cities.csv` (16), `sites_grid.csv` (0.05°, Vs30 800).

## What each source stage reads
- **IF:** footprints `data/raw/shapes/interface_footprints.geojson` (edge to 50 km; 60 km tornado row); seismic fits `stats-11` (`fits.csv`, nearest-neighbour rows of `fits_declustered.csv`, `fits_pad.csv`); moment-constrained fits `stats-11/fits_geodetic.csv`, construction H, taper, bottom 50, χ 0.7 / 0.8 / 0.9: the tapered GR to `list_end` plus `char` per year spread over the 0.1 bins within `cap` ± 2 × 0.286 (normal weights summing to 1); Antarctic rows unit `antarctic`.
- **IS:** `stats-11/npd.csv`, `depth_cells.csv`, fits; area and grid from `data-09`.
- **CR:** `stats-11/npd.csv`, `crustal_cell_class.csv`, fits and the regional units `arc_lofs`, `forearc_inland`; database A `data/raw/faults/faults_A_2026-11-22`; B in `data/restricted/faults/`.
- **GMM:** flatfiles `data/raw/ground_motion/bastias_2026-11-15/`.
- **HAZ:** `data-09/sites_cities.csv` (16), `sites_grid.csv` (0.05°, Vs30 800).

## Next
After the pruning the coast is still 1.1–1.4 × the CSN with their GMMs (D-HAZ-13). Two tasks, briefed 4 Dec, both judging the model on the large events it must forecast: IS_05 (the in-slab and crustal patterns scored on Mw ≥ 6.5 targets) and IF_05 (one rule for the segment rates). Then new source runs, HAZ at the 25 sites, the grid once. Open: Q-90 (shallow in-slab), Q-91, Q-92, Q-93, Q-94, Q-30. Next catalogue run: the 1751 and 1575 overrides. Not started: method notes of the three source stages; the spectral periods on the grid.

Configs still pointing to old runs: `config/fig.yaml` (`cat-15` / `cat-17`).

## Next (6 Dec)
The trees are decided in every family (DECISIONS, first block). Before the final round: Q-96 (a base update or not), Q-97 (in-slab fits at Mw ≥ 6.5), the tornado rows to run. Then `if-07` (and `is-06` / a new crustal run only if the base changes), `haz-08` at the 25 sites with `proposed` and `csn_exact`, the grid once, then 2475 yr and the spectral periods. `config/model.yaml`: `gmm.model` still `fit` and `hazard.yaml` `gmm_union` still [fit, fit65, csn]; switched in the HAZ brief. Not started: method notes of the three source stages.

Configs still pointing to old runs: `config/fig.yaml` (`cat-15` / `cat-17`).

## Pablo
- Papers to place in `refs/`: Bergman et al. 2023 (GCCEL), Hausman and Wise 1977, Maldonado et al. 2021, Frohlich 1992 and 2006, Kostrov 1974, Zaliapin and Ben-Zion 2013, Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, Helmstetter et al. 2007, van der Elst 2021, Keefer and Bodily 1983; quoted secondhand: Moernaut et al. 2018, Marinière et al. 2021, Kagan, Jackson and Geller 2012, Scholz and Campos 2012. `docs/REFERENCES.md` is behind `refs/` (15 PDFs without a row); to sync.
- A source for the 30° dip of the Antarctic plane, if there is one; the Puerto Williams coordinates.
- Send the note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`, Q-84) and the co-author questions (QUESTIONS.md, first table).
- The Liquiñe–Ofqui slip-rate question for the co-authors (Q-23).
