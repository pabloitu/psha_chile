# STATUS (23 Nov)

## psha_chile9
- Design: `claude/DESIGN_psha_chile9_orchestration.md` rev. 4 (project doc). Work on git branch `psha9`.
- SETUP done (references, environment). DATA done: geometry frozen in `data/raw/shapes/`, latest run `runs/data/data-08` (DATA_03, 21 Nov).
- CAT_01–02 done; CAT_03 (literature) reported, catalogue `cat-06` (build), `cat-07` (classified; superseded by `cat-08`); segments recorded (D-IF-03).
- STATS_01 done: `runs/stats/stats-02` (on `cat-07`, `data-07`; identical in every fit to `stats-01` on `cat-05`). Code `src/psha9/stats/` (`gr.py`, `decluster.py`, `table.py`, `run.py`, `figs.py`), `config/stats.yaml`, `tests/test_stats.py` (17 tests); not committed yet. Trials, not used: `trials/stats_a_e/`, `trials/segments_23/`.
- STATS_02 done: `runs/stats/stats-03` = `stats-02` + declustered fits (4 algorithms, scoring) + pad tables; its reference fits are those of `stats-02`. Decided but not yet in the code (next update run after Q-77): ESHM20 b rule, crustal 7.5 step from 1905, three figure fixes. Code: `stats/extend.py`, `run.py`, `config/stats.yaml` (section extend), `tests/test_extend.py`; trials `trials/crustal_b/`.
- STATS_03 done: `runs/stats/stats-04` (nodal planes `npd.csv`, crustal cell classes, in-slab depth cells; reads `cat-07`, `stats-02`). Code `stats/mech.py`, `depth.py`, `planes_figs.py`, entry `python -m psha9.stats.planes`, `tests/test_planes.py`. CAT_04 (calibration) written in `orchestration/CAT_04.md`; DATA_02 (input data for publication, not urgent: before CR).
- DATA_03 done (21 Nov): `data-08`. CAT_04 done (22 Nov): `cat-15` / `cat-16`. STATS_05 done (22 Nov): `stats-06`. DATA_02 done (22 Nov): publication records, A on CHAF for San Ramón. Running: STATS_06 (geodetic → `stats-07`). Then the orchestrator's clean-up of the documents, then IF, IS, CR, GMM. DATA_04 done (23 Nov): `data-09`, `cat-17` (= cat-16), Natural Earth outline, data audit; DATA finished.

## Freeze point (D-ORC-05, 22 Nov)
Fixed now: geometry `data-09`, catalogue `cat-17` (= cat-16), fits `stats-06`, geodetic rows of STATS_06. Upstream questions closed; the only exception is Q-84 (Potin σ), reopened only if it moves the class totals. Everything else open belongs to IF, IS, CR, GMM, HAZ.

## Latest runs
- data: `data-09`. catalog: `cat-17` (= `cat-16`; classes on the build `cat-15`; final for this round). stats: `stats-06` (fits, declustered, pads, planes, depths on `cat-16`). interface, inslab, crustal, gmm, hazard: none yet.

## Waiting for later briefs (from the DATA_01, CAT_01 and CAT_02 reports)
- IF, IS, CR: read `runs/stats/stats-05` (`stats-06`; the geodetic rows in `stats-07` after STATS_06): fits, nearest-neighbour rows of `fits_declustered.csv`, `fits_pad.csv`, `npd.csv` (new class `arc_north`: arc sources north of 19.1° S take its planes; the arc rates stay one class), `crustal_cell_class.csv`, `depth_cells.csv`.
- IF: footprints from `data/raw/shapes/interface_footprints.geojson`; top at the edge only, bottom 50 / 60 km; geodetic moment about +10 % against 10–50 km; seg1's western side at 45.05–45.56° S is the inset line; Antarctic plane 5–50 km from 45.55° S, about 57,800 km² (Q-73).
- IS: planes and depth cells from `stats-06` (`npd.csv`, `depth_cells.csv`); area and grid from data-08 (to 15.5° S, 17 898 cells); south of 44.3° S the area is the edge–60 km band; Q-71.
- CR: planes and cell classes from `stats-06` (`npd.csv`, `crustal_cell_class.csv`); crustal area, grid and classes from data-08; database A `data/raw/faults/faults_A_2026-11-22.shp` (fields `sara_id`, `sara_flt`; San Ramón 26.8 km), B `data/restricted/faults/faults_B_2026-11-22` (same field names); the 1949 doublet stays in the Patagonia fit (D-CR-16).
- HAZ: `sites_cities.csv` (16), `sites_grid.csv` (0.05°, Vs30 800) from `data-09`; coarse grids 0.1° and 0.2° in `archive/data_provenance/data_raw/grids/`.
- GMM: Bastías flatfiles in `data/raw/ground_motion/bastias_2026-11-15/`.
- STATS: write the STATS_06 report into `orchestration/STATS.md` (it was given in the chat only).
- Pablo: commit DATA now; commit again when STATS_06 is recorded (the freeze). Send the note to Sergio Ruiz, `trials/depth_error/nonlinloc/note_sergio.md` (Q-84).
- FIG: basemap path in `docs/FIGURE_STYLE.md`; the X4 section colours (forearc #ffb000, arc #2e8b57, backarc #8c6d1f, Patagonia #c2a5cf) differ from the house class palette, to reconcile.
- STATS: in-slab Mw ≥ 7 of 1904–1963 about 0.4 lower (D-CAT-15), the 17g values the Mmax comparison case (D-IS-13); Q-76; the in-slab depth model reads all events with their weights (D-CLS-03).
- FIG (candidates from CAT_01 and CAT_02, none final): conversions per scale (`runs/catalog/cat-02/figs/mw_relations.png`), acceptance tests (`figs/mw_acceptance.png`), conversions against regional Mw with forward and published fits (`trials/reference/forward.png`, `relations_others.png`; co-authors or supplement only), the Abe pairs (supplement), the Mw ≥ 7 changes against 17g (`trials/compare/compare_17g_m7_changed_cat-02.png`; co-authors), the catalogue map by class (`runs/catalog/cat-05/figs/class_map.png`), depth below the slab top (`figs/class_depth.png`), the band figure (`figs/class_band.png`). The class colours are copied in `class_figs.py` until `psha9.common.plots` exists.

- CAT: add a name for Pica 1768 in `named_events.csv` (the STATS class figure labels it "1768").
- FIG: `psha9.common.plots` does not exist; `stats/figs.py` takes the class colours from `catalog/class_figs.py`. Candidates from STATS_01: `runs/stats/stats-02/figs/` (FMD panels, completeness, Mc maps, large-event check, b against floor, weight-1).
- psha_chile8 project reports for sessions: `docs/psha_chile8_reports/` (FITS_state placed 20 Nov).

## Where psha_chile8 stopped (inputs for the port)
- Catalogue `catalog/frozen/2026-11-17g/`.
- Fits, declustered catalogues, pad tables `2026-11-18`; nodal planes `npd_2026-11-18`; depth cells `2026-11-18`.
- Interface `model/interface/nrml_2026-11-18/`; in-slab `model/inslab/nrml/2026-11-18i/`; crustal `model/crustal/nrml/2026-11-18b/`.
- Hazard: cities calcs 646–648 (final trees), interface grid calc 698.
