# Figure audit (FIG_02, part A)

Every existing version of each figure topic, built 2026-11-24 by `figures/audit.py` from the folders the brief names. `figures/out/AUDIT.pdf` shows them side by side, one page per topic (page number = topic number), newest on the right. Nothing was redrawn. Paths are relative to the repository root. 'script' is the manifest's script where the file is listed, else the plotting file that names the figure (word match of the file stem; 'script not found' otherwise).

**Pablo:** per topic, write in the 'Pablo' column of the master's row the word `master` and what to change (or `drop` on the topic's rows). In the 'use' column: paper, supplement, slide or analysis.

| topic | letter | path | date | script | Pablo | use |
|---|---|---|---|---|---|---|
| 1 class map | A | `presentations/261104_catalog_review/figures/cat_map_decisions.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 1 class map | B | `presentations/261104_catalog_review/figures/cat_map_decisions_left.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 1 class map | C | `presentations/261104_catalog_review/figures/catalog_classified.jpg` | 2026-11-04 | `presentations/261104_catalog_review/figs/great_table.py (by prefix catalog_)` | keep as is | backup |
| 1 class map | D | `presentations/261104_catalog_review/figures/cls_K1.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 1 class map | E | `presentations/261104_catalog_review/figures/cls_K1_left.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 1 class map | F | `presentations/261104_catalog_review/figures/cls_K2.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix cls_)` | drop (not picked) |  |
| 1 class map | G | `presentations/261104_catalog_review/figures/cls_K3.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix cls_)` | drop (not picked) |  |
| 1 class map | H | `presentations/261116_psha8_results/figures/fig_classes.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | superseded by topic 16 | drop |
| 1 class map | I | `psha_chile8/catalog/FIGURES/maps/classes_m45.png` | 2026-11-18 | `psha_chile8/catalog/fig_classes.py` | drop (not picked) |  |
| 1 class map | J | `psha_chile8/catalog/FIGURES/maps/classes_m65.png` | 2026-11-18 | `psha_chile8/catalog/fig_classes.py` | drop (not picked) |  |
| 1 class map | K | `presentations/261116_psha8_results/figures/cat_classes_map.jpg` | 2026-11-20 | `script not found` | drop (not picked) |  |
| 1 class map | L | `psha_chile9/runs/catalog/cat-17/figs/class_map.png` | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | drop (not picked) |  |
| 1 class map | M | `psha_chile9/figures/out/_fig01/catalog/class_bands.png` | 2026-11-24 | `psha_chile9/figures/catalog/class_bands.py` | master; better magnitude scaling and legend labels | backup |
| 1 class map | N | `psha_chile9/figures/out/_fig01/catalog/classes_m45.png` | 2026-11-24 | `psha_chile9/figures/catalog/classes_ns.py` | drop (not picked) |  |
| 1 class map | O | `psha_chile9/figures/out/_fig01/catalog/classes_m65.png` | 2026-11-24 | `psha_chile9/figures/catalog/classes_ns.py` | drop (not picked) |  |
| 2 class map per family | A | `psha_chile8/catalog/FIGURES/classes/maps.png` | 2026-11-18 | `psha_chile8/catalog/classify_check.py` | drop (not picked) |  |
| 2 class map per family | B | `psha_chile9/figures/out/_fig01/catalog/class_maps.png` | 2026-11-24 | `psha_chile9/figures/catalog/class_maps.py` | master; better magnitude scaling; legend panel inside the map, the classes of that panel only, counts of events ≥ the shown magnitudes only | analysis |
| 3 mechanisms map | A | `presentations/261104_catalog_review/figures/cat_map_m7.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix cat_map_)` | drop (not picked) |  |
| 3 mechanisms map | B | `psha_chile8/catalog/FIGURES/maps/mechanisms_utm.png` | 2026-11-18 | `psha_chile8/catalog/fig_mechanisms.py` | drop (not picked) |  |
| 3 mechanisms map | C | `presentations/261116_psha8_results/figures/cat_mechanisms.jpg` | 2026-11-20 | `script not found` | master; redrawn on the latest catalogue (cat-17) on basemap_color_trench | paper, slide |
| 3 mechanisms map | D | `psha_chile9/figures/out/_fig01/catalog/mechanisms.png` | 2026-11-24 | `psha_chile9/figures/catalog/mechanisms.py` | drop (not picked) |  |
| 4 epicentres by depth | A | `psha_chile8/catalog/FIGURES/maps/positions_m45.png` | 2026-11-18 | `psha_chile8/catalog/fig_positions.py` | drop (not picked) |  |
| 4 epicentres by depth | B | `psha_chile8/catalog/FIGURES/maps/positions_m65.png` | 2026-11-18 | `psha_chile8/catalog/fig_positions.py` | drop (not picked) |  |
| 4 epicentres by depth | C | `psha_chile9/runs/catalog/cat-04/figs/map_mw.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 4 epicentres by depth | D | `psha_chile9/trials/catalog_port/dev/figs/map_mw.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 4 epicentres by depth | E | `psha_chile9/figures/out/_fig01/catalog/positions_m45.png` | 2026-11-24 | `psha_chile9/figures/catalog/positions.py` | master; legend labels inside the map (right panel); slide version with larger fonts | analysis, slide |
| 4 epicentres by depth | F | `psha_chile9/figures/out/_fig01/catalog/positions_m65.png` | 2026-11-24 | `psha_chile9/figures/catalog/positions.py` | drop (not picked) |  |
| 5 source catalogues (maps) | A | `psha_chile8/catalog/FIGURES/sources/sources_maps.png` | 2026-11-18 | `psha_chile8/catalog/sources_figs.py` | drop (not picked) |  |
| 5 source catalogues (maps) | B | `presentations/261116_psha8_results/figures/cat_sources_maps.jpg` | 2026-11-20 | `script not found` | drop (not picked) |  |
| 5 source catalogues (maps) | C | `psha_chile9/figures/out/_fig01/catalog/sources_maps.png` | 2026-11-24 | `psha_chile9/figures/catalog/sources_maps.py` | master; bigger fonts; less vertical pad between the two rows | analysis, slide |
| 6 source catalogues (time) | A | `presentations/261104_catalog_review/figures/cat_large_events.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 6 source catalogues (time) | B | `presentations/261104_catalog_review/figures/large_events.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/large_events.py` | drop (not picked) |  |
| 6 source catalogues (time) | C | `presentations/261104_catalog_review/figures/mag_M3_source_mix.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 6 source catalogues (time) | D | `psha_chile8/catalog/FIGURES/sources/sources_time.png` | 2026-11-18 | `psha_chile8/catalog/sources_figs.py` | drop (not picked) |  |
| 6 source catalogues (time) | E | `presentations/261116_psha8_results/figures/cat_sources_time.png` | 2026-11-20 | `script not found` | drop (not picked) |  |
| 6 source catalogues (time) | F | `psha_chile9/figures/out/_fig01/catalog/sources_time.png` | 2026-11-24 | `psha_chile9/figures/catalog/sources_time.py` | master; remove "(stretched …)" | analysis, slide |
| 7 catalogue rules | A | `presentations/261104_catalog_review/figures/cat_pipeline.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 7 catalogue rules | B | `presentations/261116_psha8_results/figures/fig_rules.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (not picked) |  |
| 7 catalogue rules | C | `psha_chile8/catalog/FIGURES/rules/catalog_rules.png` | 2026-11-18 | `psha_chile8/catalog/figs/rules/rules_fig.py` | drop (not picked) |  |
| 7 catalogue rules | D | `psha_chile9/figures/out/_fig01/catalog/catalog_rules.png` | 2026-11-24 | `psha_chile9/figures/catalog/rules.py` | master | paper, slide |
| 7 catalogue rules | E | `psha_chile9/figures/out/_fig01/catalog/catalog_rules_slide.png` | 2026-11-24 | `psha_chile9/figures/catalog/rules.py` | drop (not picked) |  |
| 8 conversions to Mw | A | `presentations/261104_catalog_review/figures/mag_A1_same_event_consistency.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 8 conversions to Mw | B | `presentations/261104_catalog_review/figures/mag_A2_corrections.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 8 conversions to Mw | C | `presentations/261104_catalog_review/figures/mag_A4_relations_vs_cabello.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 8 conversions to Mw | D | `psha_chile8/explore/X1/figs/t3_dmw_variants.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (not picked) |  |
| 8 conversions to Mw | E | `psha_chile8/explore/X1/figs/t3_pairs_fits.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (not picked) |  |
| 8 conversions to Mw | F | `psha_chile8/explore/X2/figs/x2_relations.png` | 2026-11-11 | `psha_chile8/explore/X2/x2_eval.py` | drop (not picked) |  |
| 8 conversions to Mw | G | `presentations/261116_psha8_results/figures/fig_conv.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (not picked) |  |
| 8 conversions to Mw | H | `psha_chile8/catalog/FIGURES/magnitudes/compare_relations.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | keep |  |
| 8 conversions to Mw | I | `psha_chile8/catalog/FIGURES/magnitudes/relations.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 8 conversions to Mw | J | `psha_chile8/catalog/FIGURES/magnitudes/relations_others.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 8 conversions to Mw | K | `psha_chile9/runs/catalog/cat-04/figs/mw_relations.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 8 conversions to Mw | L | `psha_chile9/trials/catalog_port/dev/figs/mw_relations.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 8 conversions to Mw | M | `psha_chile9/trials/reference/forward.png` | 2026-11-20 | `psha_chile9/trials/reference/` | keep |  |
| 8 conversions to Mw | N | `psha_chile9/trials/reference/relations_others.png` | 2026-11-20 | `psha_chile9/trials/reference/` | drop (not picked) |  |
| 8 conversions to Mw | O | `psha_chile9/figures/out/_fig01/catalog/abe_pairs.png` | 2026-11-24 | `psha_chile9/figures/catalog/abe_pairs.py` | drop (not picked) |  |
| 8 conversions to Mw | P | `psha_chile9/figures/out/_fig01/catalog/mw_conversions.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_conversions.py` | keep |  |
| 8 conversions to Mw | Q | `psha_chile9/figures/out/_fig01/catalog/mw_relations.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_relations.py` | keep |  |
| 9 b against the fit floor (ours, Cabello, Candia) | A | `presentations/261104_catalog_review/figures/mag_A6_b_floor_before_after.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 9 b against the fit floor (ours, Cabello, Candia) | B | `psha_chile8/explore/X1/figs/t4_b_vs_floor.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_stats.py` | drop (not picked) |  |
| 9 b against the fit floor (ours, Cabello, Candia) | C | `psha_chile8/explore/X2/figs/x2_b_vs_floor.png` | 2026-11-11 | `psha_chile8/explore/X2/x2_eval.py` | drop (not picked) |  |
| 9 b against the fit floor (ours, Cabello, Candia) | D | `presentations/261116_psha8_results/figures/fig_bstab.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (not picked) |  |
| 9 b against the fit floor (ours, Cabello, Candia) | E | `psha_chile8/catalog/FIGURES/magnitudes/test1_b_floor.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 9 b against the fit floor (ours, Cabello, Candia) | F | `psha_chile8/catalog/FIGURES/magnitudes/test7_comparison.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | keep |  |
| 9 b against the fit floor (ours, Cabello, Candia) | G | `presentations/261116_psha8_results/figures/mag_b_floor.png` | 2026-11-20 | `script not found` | keep |  |
| 9 b against the fit floor (ours, Cabello, Candia) | H | `psha_chile9/figures/out/_fig01/catalog/mw_b_floor.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_b_floor.py` | keep |  |
| 10 residuals against depth and size | A | `psha_chile8/explore/X1/figs/t3_residuals_time.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (not picked) |  |
| 10 residuals against depth and size | B | `psha_chile8/catalog/FIGURES/magnitudes/compare_residual_converted.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 10 residuals against depth and size | C | `psha_chile8/catalog/FIGURES/magnitudes/compare_residual_depth.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 10 residuals against depth and size | D | `psha_chile8/catalog/FIGURES/magnitudes/residual_converted.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 10 residuals against depth and size | E | `psha_chile8/catalog/FIGURES/magnitudes/residual_depth.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | keep |  |
| 10 residuals against depth and size | F | `presentations/261116_psha8_results/figures/mag_compare_residual.png` | 2026-11-20 | `script not found` | keep |  |
| 10 residuals against depth and size | G | `presentations/261116_psha8_results/figures/mag_residual_converted.png` | 2026-11-20 | `script not found` | keep |  |
| 10 residuals against depth and size | H | `psha_chile9/figures/out/_fig01/catalog/mw_residual_depth.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_residual_depth.py` | keep |  |
| 11 their Mw minus ours | A | `presentations/261104_catalog_review/figures/mag_A5_change_per_event.png` | 2026-11-04 | `script not found` | drop (none kept) |  |
| 11 their Mw minus ours | B | `psha_chile8/explore/X1/figs/t3_mww_vs_gcmt.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (none kept) | |
| 11 their Mw minus ours | C | `psha_chile8/explore/X1/figs/t3_type_year_raster.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (none kept) | |
| 11 their Mw minus ours | D | `psha_chile8/explore/X2/figs/x2_consistency.png` | 2026-11-11 | `psha_chile8/explore/X2/x2_eval.py` | drop (none kept) | |
| 11 their Mw minus ours | E | `presentations/261116_psha8_results/figures/fig_mw.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (none kept) | |
| 12 synthetic regression test | A | `presentations/261104_catalog_review/figures/mag_A3_synthetic_selection.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 12 synthetic regression test | B | `psha_chile8/catalog/FIGURES/magnitudes/test9_synthetic.png` | 2026-11-18 | `psha_chile8/catalog/magnitude_check.py` | drop (not picked) |  |
| 12 synthetic regression test | C | `psha_chile9/figures/out/_fig01/catalog/mw_synthetic.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_synthetic.py` | keep |  |
| 13 acceptance tests | A | `psha_chile8/explore/X1/figs/t3_checks.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (not picked) |  |
| 13 acceptance tests | B | `psha_chile8/explore/X1/figs/t3_fmd_variants.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (not picked) |  |
| 13 acceptance tests | C | `psha_chile9/runs/catalog/cat-04/figs/mw_acceptance.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 13 acceptance tests | D | `psha_chile9/runs/catalog/cat-04/figs/mw_converted_vs_regional.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 13 acceptance tests | E | `psha_chile9/trials/catalog_port/dev/figs/mw_acceptance.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 13 acceptance tests | F | `psha_chile9/trials/catalog_port/dev/figs/mw_converted_vs_regional.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 13 acceptance tests | G | `psha_chile9/figures/out/_fig01/catalog/mw_acceptance.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_acceptance.py` | keep |  |
| 13 acceptance tests | H | `psha_chile9/figures/out/_fig01/catalog/mw_converted_vs_regional.png` | 2026-11-24 | `psha_chile9/figures/catalog/mw_acceptance.py` | keep |  |
| 14 CSN outliers | A | `psha_chile9/runs/catalog/cat-04/figs/mw_csn_outliers.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | keep |  |
| 14 CSN outliers | B | `psha_chile9/trials/catalog_port/dev/figs/mw_csn_outliers.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (not picked) |  |
| 15 interface band | A | `psha_chile8/catalog/FIGURES/classes/band.png` | 2026-11-18 | `psha_chile8/catalog/classify_check.py` | drop (not picked) |  |
| 15 interface band | B | `psha_chile9/trials/band_width/band_width.png` | 2026-11-20 | `psha_chile9/trials/band_width/run.py` | keep |  |
| 15 interface band | C | `psha_chile9/trials/calibration/fig_fade.png` | 2026-11-21 | `psha_chile9/trials/calibration/fig_fade.py` | drop (not picked) |  |
| 15 interface band | D | `psha_chile9/trials/calibration/fig_width.png` | 2026-11-21 | `psha_chile9/trials/calibration/fig_width.py` | keep |  |
| 15 interface band | E | `psha_chile9/runs/catalog/cat-17/figs/class_band.png` | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | drop (not picked) |  |
| 15 interface band | F | `psha_chile9/runs/catalog/cat-17/figs/class_depth.png` | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | drop (not picked) |  |
| 15 interface band | G | `psha_chile9/figures/out/_fig01/catalog/class_band.png` | 2026-11-24 | `psha_chile9/figures/catalog/class_band.py` | keep |  |
| 15 interface band | H | `psha_chile9/figures/out/_fig01/catalog/class_depth.png` | 2026-11-24 | `psha_chile9/figures/catalog/class_depth.py` | keep |  |
| 16 sections by class | A | `presentations/261104_catalog_review/figures/sec_19S_all.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 16 sections by class | B | `presentations/261104_catalog_review/figures/sec_23S.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 16 sections by class | C | `presentations/261104_catalog_review/figures/sec_33S_all.png` | 2026-11-04 | `script not found` | drop (not picked) |  |
| 16 sections by class | D | `psha_chile8/explore/X1/figs/t2_sections.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_loc.py` | drop (not picked) |  |
| 16 sections by class | E | `psha_chile8/catalog/FIGURES/classes/sections.png` | 2026-11-18 | `psha_chile8/catalog/classify_check.py` | drop (not picked) |  |
| 16 sections by class | F | `psha_chile9/trials/data_classify/t1/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-20 | `psha_chile9/trials/data_classify/sections.py` | drop (not picked) |  |
| 16 sections by class | G | `psha_chile9/trials/data_classify/t2/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-21 | `psha_chile9/trials/data_classify/sections.py` | drop (not picked) |  |
| 16 sections by class | H | `psha_chile9/trials/data_classify/t3/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-21 | `psha_chile9/trials/data_classify/sections.py` | drop (not picked) |  |
| 16 sections by class | I | `psha_chile9/runs/catalog/cat-17/figs/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | drop (not picked) |  |
| 16 sections by class | J | `psha_chile9/trials/sections_topo/cat-16_check/figs/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-22 | `psha_chile9/trials/data_classify/sections.py` | drop (not picked) |  |
| 16 sections by class | K | `psha_chile9/trials/sections_topo/sections_topo_x1.png` | 2026-11-22 | `psha_chile9/trials/sections_topo/sections_topo.py (by prefix sections_topo_)` | drop (not picked) |  |
| 16 sections by class | L | `psha_chile9/trials/sections_topo/sections_topo_x3.png` | 2026-11-22 | `psha_chile9/trials/sections_topo/sections_topo.py (by prefix sections_topo_)` | drop (not picked) |  |
| 16 sections by class | M | `psha_chile9/trials/sections_topo/sections_topo_xland2.png` | 2026-11-22 | `psha_chile9/trials/sections_topo/sections_topo.py (by prefix sections_topo_)` | drop (not picked) |  |
| 16 sections by class | N | `psha_chile9/trials/sections_topo/sections_topo_xland3.png` | 2026-11-22 | `psha_chile9/trials/sections_topo/sections_topo.py (by prefix sections_topo_)` | drop (not picked) |  |
| 16 sections by class | O | `psha_chile9/figures/out/_fig01/catalog/figs/sections/section_30.30S.png` (1 of 14 sections) | 2026-11-24 | `psha_chile9/figures/catalog/class_sections.py` | keep |  |
| 17 depth sources and depth errors | A | `presentations/261104_catalog_review/figures/cat_depth_era.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 17 depth sources and depth errors | B | `presentations/261104_catalog_review/figures/cat_depth_spikes.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 17 depth sources and depth errors | C | `presentations/261104_catalog_review/figures/cat_depth_status.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix cat_depth_)` | drop (not picked) |  |
| 17 depth sources and depth errors | D | `presentations/261104_catalog_review/figures/cat_depth_status2.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (not picked) |  |
| 17 depth sources and depth errors | E | `psha_chile8/explore/X1/figs/t2_depth_spikes.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_loc.py` | drop (not picked) |  |
| 17 depth sources and depth errors | F | `psha_chile8/explore/X1/figs/t2_dz_vs_lat.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_loc.py` | drop (not picked) |  |
| 17 depth sources and depth errors | G | `psha_chile8/explore/X1/figs/t2_potin_vs_ehb_maps.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_loc.py` | drop (not picked) |  |
| 17 depth sources and depth errors | H | `psha_chile8/explore/X3/figs/x3_diff_by_depth.png` | 2026-11-11 | `psha_chile8/explore/X3/x3_gccel.py` | drop (not picked) |  |
| 17 depth sources and depth errors | I | `psha_chile8/explore/X3/figs/x3_gccel_map.png` | 2026-11-11 | `psha_chile8/explore/X3/x3_gccel.py` | drop (not picked) |  |
| 17 depth sources and depth errors | J | `psha_chile8/explore/X3/figs/x3_potin_ehb_depth.png` | 2026-11-11 | `psha_chile8/explore/X3/x3_gccel.py` | drop (not picked) |  |
| 17 depth sources and depth errors | K | `presentations/261116_psha8_results/figures/fig_depth.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep; right panel redrawn: figures/out/catalog/depth_weight.png (event with its error, "slab interface") |  |
| 17 depth sources and depth errors | L | `psha_chile9/trials/depth_error/nonlinloc/fig_note.png` | 2026-11-22 | `psha_chile9/trials/depth_error/nonlinloc/fig_note.py` | drop (not picked) |  |
| 17 depth sources and depth errors | M | `psha_chile9/trials/depth_error/sections_sigma_cat-10.png` | 2026-11-22 | `psha_chile9/trials/depth_error/` | keep |  |
| 17 depth sources and depth errors | N | `psha_chile9/trials/depth_error/sigma_kind_cat-09.png` | 2026-11-22 | `psha_chile9/trials/depth_error/sigma_kind.py` | drop (not picked) |  |
| 17 depth sources and depth errors | O | `psha_chile9/trials/depth_error/sigma_kind_cat-11.png` | 2026-11-22 | `psha_chile9/trials/depth_error/` | keep |  |
| 18 magnitude errors | A | `psha_chile8/explore/X1/figs/t3_tc_sigma.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_mag.py` | drop (X1 sigma by type) |  |
| 18 magnitude errors | B | `psha_chile8/explore/B9/figs/weights_and_error_correction.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (B9 weights, superseded) |  |
| 18 magnitude errors | C | `psha_chile8/explore/B9/figs/magerr_weight.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_9_magerr.py` | drop (superseded by the redraw) |  |
| 18 magnitude errors | D | `presentations/261116_psha8_results/figures/fig_sigma.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep; redrawn: figures/out/catalog/mw_errors.png (two panels, formula in the x label) | supplement |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | A | `psha_chile8/explore/X3/figs/x3_variant_scores.png` | 2026-11-11 | `psha_chile8/explore/X3/x3_gccel.py` | drop (location variants, not classification) |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | B | `psha_chile8/explore/X4/figs/x4_rule_choice.png` | 2026-11-12 | `psha_chile8/explore/X4/x4_fig.py` | drop (Ms rules, not classification) |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | C | `psha_chile8/explore/X4/figs/x4b_variants.png` | 2026-11-13 | `psha_chile8/explore/X4/x4b_figs.py` | drop |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | D | `psha_chile9/trials/calibration/fig_end60.png` | 2026-11-21 | `psha_chile9/trials/calibration/` | keep (comparison) | analysis |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | E | `psha_chile9/trials/calibration/fig_mech.png` | 2026-11-21 | `psha_chile9/trials/calibration/` | keep | analysis |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | F | `psha_chile9/trials/calibration/fig_nodepth.png` | 2026-11-21 | `psha_chile9/trials/calibration/` | keep | analysis |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | G | `psha_chile9/trials/calibration/fig_outliers.png` | 2026-11-21 | `psha_chile9/trials/calibration/fig_outliers.py` | drop (check) |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | H | `psha_chile9/trials/calibration/fig_why15.png` | 2026-11-21 | `psha_chile9/trials/calibration/` | drop (covered by I and J) |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | I | `psha_chile9/trials/calibration/withheld.png` | 2026-11-21 | `psha_chile9/trials/calibration/` | keep | analysis |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | J | `psha_chile9/trials/method_review/fig_review.png` | 2026-11-21 | `psha_chile9/trials/method_review/` | keep (the validation figure) | analysis |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | K | `psha_chile9/runs/catalog/cat-17/figs/class_shares.png` | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | drop (same as L, older run) |  |
| 19 calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares) | L | `psha_chile9/figures/out/_fig01/catalog/class_shares.png` | 2026-11-24 | `psha_chile9/figures/catalog/class_shares.py` | keep | analysis |
| 20 class sensitivity | A | `psha_chile8/explore/X1/figs/t2_class_changes.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_loc.py` | drop (location rule, settled) |  |
| 20 class sensitivity | B | `psha_chile8/explore/X4/figs/x4b_maps.png` | 2026-11-13 | `psha_chile8/explore/X4/x4b_figs.py` | drop (class map, older run) |  |
| 20 class sensitivity | C | `psha_chile8/explore/X4/figs/x4b_sections.png` | 2026-11-13 | `psha_chile8/explore/X4/x4b_figs.py` | drop (sections, older run) |  |
| 20 class sensitivity | D | `psha_chile8/catalog/FIGURES/classes/sensitivity.png` | 2026-11-18 | `psha_chile8/catalog/classify_check.py` | keep | analysis |
| 20 class sensitivity | E | `psha_chile9/trials/q74/q74_cat-03.png` | 2026-11-20 | `psha_chile9/trials/q74/fig.py` | drop (check) |  |
| 21 Jujuy nest | A | `psha_chile8/catalog/FIGURES/classes/nest.png` | 2026-11-18 | `psha_chile8/catalog/classify_check.py` | keep | analysis |
| 21 Jujuy nest | B | `psha_chile9/trials/stats03/figs/np_jujuy_nest.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | drop (covered by 36) |  |
| 22 Liquiñe–Ofqui events | A | `presentations/261116_psha8_results/figures/flt_lofs_events.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (crop of D) |  |
| 22 Liquiñe–Ofqui events | B | `presentations/261116_psha8_results/figures/flt_lofs_map.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py (by prefix flt_lofs_)` | to topic 57 (multi-fault share map) | analysis |
| 22 Liquiñe–Ofqui events | C | `psha_chile8/catalog/FIGURES/classes/lofs_full.png` | 2026-11-16 | `psha_chile8/explore/A9/a9_lofs.py` | keep; redrawn: figures/out/catalog/lofs_full.png (Aysén 1960 at the Centennial epicentre, no agencies) | supplement |
| 22 Liquiñe–Ofqui events | D | `psha_chile8/catalog/FIGURES/classes/lofs_south.png` | 2026-11-16 | `psha_chile8/explore/A9/a9_lofs.py` | keep; redrawn: figures/out/catalog/lofs_south.png (same changes) | paper, slide |
| 22 Liquiñe–Ofqui events | E | `psha_chile8/model/crustal/figs/2026-11-16e/check_lofs_map.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | to topic 57 (same as B, with title) | analysis |
| 23 Mc(t) | A | `presentations/261104_catalog_review/figures/mag_A7_rates_per_period.png` | 2026-11-04 | `script not found` | drop (review deck, method comparison) |  |
| 23 Mc(t) | B | `presentations/261104_catalog_review/figures/mc_windows.png` | 2026-11-04 | `psha_chile8/fits/run.py` | drop (replaced by F) |  |
| 23 Mc(t) | C | `presentations/261104_catalog_review/figures/v3_C1_real_mc_by_period_raw.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix v3_)` | drop (review deck, estimators) |  |
| 23 Mc(t) | D | `psha_chile8/explore/B9/figs/b_per_period.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep | analysis |
| 23 Mc(t) | E | `psha_chile8/explore/B9/figs/mc_from_40.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_8_mc40.py` | keep | analysis |
| 23 Mc(t) | F | `presentations/261116_psha8_results/figures/fig_completeness.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep | paper, slide |
| 23 Mc(t) | G | `psha_chile8/fits/FIGURES/completeness/mc_time.png` | 2026-11-18 | `psha_chile8/fits/run.py` | drop (older run of O) |  |
| 23 Mc(t) | H | `psha_chile8/fits/figs/2026-11-18/mc_time.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (older run of O) |  |
| 23 Mc(t) | I | `presentations/261116_psha8_results/figures/fit_mc_time.png` | 2026-11-20 | `script not found` | drop (older run of O) |  |
| 23 Mc(t) | J | `psha_chile9/trials/stats04/quick/figs/mc_time.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of O) |  |
| 23 Mc(t) | K | `psha_chile9/runs/stats/stats-06/figs/mc_time.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (older run of O) |  |
| 23 Mc(t) | L | `psha_chile9/runs/stats/stats-09/figs/mc_time.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as O, run figure) |  |
| 23 Mc(t) | M | `psha_chile9/trials/stats06_geodetic/quick/figs/mc_time.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of O) |  |
| 23 Mc(t) | N | `psha_chile9/trials/arc_trial/stats/figs/mc_time.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of O) |  |
| 23 Mc(t) | O | `psha_chile9/figures/out/_fig01/stats/mc_time.png` | 2026-11-24 | `psha_chile9/figures/stats/mc_time.py` | keep | supplement |
| 24 historical completeness | A | `psha_chile8/explore/B9/figs/cumulative_large_events.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep | analysis |
| 24 historical completeness | B | `psha_chile8/explore/B9/figs/historical_tables_rates.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (table selection, superseded) |  |
| 24 historical completeness | C | `psha_chile8/fits/FIGURES/completeness/historical.png` | 2026-11-18 | `psha_chile8/fits/run.py` | drop (older run of K) |  |
| 24 historical completeness | D | `psha_chile8/fits/figs/2026-11-18/historical.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (older run of K) |  |
| 24 historical completeness | E | `presentations/261116_psha8_results/figures/fit_historical.png` | 2026-11-20 | `script not found` | drop (older run of K) |  |
| 24 historical completeness | F | `psha_chile9/trials/stats04/quick/figs/historical.png` | 2026-11-21 | `psha_chile9/trials/stats_a_e/e_hg.py` | drop (trial run of K) |  |
| 24 historical completeness | G | `psha_chile9/runs/stats/stats-06/figs/historical.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (older run of K) |  |
| 24 historical completeness | H | `psha_chile9/runs/stats/stats-09/figs/historical.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as K, run figure) |  |
| 24 historical completeness | I | `psha_chile9/trials/stats06_geodetic/quick/figs/historical.png` | 2026-11-22 | `psha_chile9/trials/stats_a_e/e_hg.py` | drop (trial run of K) |  |
| 24 historical completeness | J | `psha_chile9/trials/arc_trial/stats/figs/historical.png` | 2026-11-23 | `psha_chile9/trials/stats_a_e/e_hg.py` | drop (trial run of K) |  |
| 24 historical completeness | K | `psha_chile9/figures/out/_fig01/stats/historical.png` | 2026-11-24 | `psha_chile9/figures/stats/historical.py` | keep | supplement |
| 25 Mc maps | A | `presentations/261104_catalog_review/figures/v3_C6_real_zones_raw.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix v3_)` | drop (review deck, estimators) |  |
| 25 Mc maps | B | `psha_chile8/explore/B9/figs/mc_maps.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (per-class Mc, question dropped) |  |
| 25 Mc maps | C | `psha_chile8/explore/B9/figs/mc_all_map_05deg.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_10_mc_all.py (by prefix mc_all_map_)` | drop (superseded by K) |  |
| 25 Mc maps | D | `psha_chile8/explore/B9/figs/mc_all_map_1deg.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_10_mc_all.py` | drop (superseded by K) |  |
| 25 Mc maps | E | `presentations/261116_psha8_results/figures/fig_mcmap.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep; redraw on the new basemap | slide |
| 25 Mc maps | F | `psha_chile8/fits/FIGURES/completeness/mc_maps.png` | 2026-11-18 | `psha_chile8/fits/mc_maps.py` | drop (older run of K) |  |
| 25 Mc maps | G | `psha_chile9/runs/stats/stats-06/figs/mc_maps.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (older run of K) |  |
| 25 Mc maps | H | `psha_chile9/runs/stats/stats-09/figs/mc_maps.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as K, run figure) |  |
| 25 Mc maps | I | `psha_chile9/trials/stats06_geodetic/quick/figs/mc_maps.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of K) |  |
| 25 Mc maps | J | `psha_chile9/trials/arc_trial/stats/figs/mc_maps.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of K) |  |
| 25 Mc maps | K | `psha_chile9/figures/out/_fig01/stats/mc_maps.png` | 2026-11-24 | `psha_chile9/figures/stats/mc_maps.py` | keep | supplement |
| 26 completeness table | A | `psha_chile8/explore/X1/figs/t1_events_per_year.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | B | `psha_chile8/explore/X1/figs/t1_grid_heatmap.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | C | `psha_chile8/explore/X1/figs/t1_hotspot_maps.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | D | `psha_chile8/explore/X1/figs/t1_rm18_table.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | E | `psha_chile8/explore/X1/figs/t1_window_calibration.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | F | `psha_chile8/explore/X1/figs/t1_window_p99_period_mag.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_match.py` | drop (event matching, belongs to 15) |  |
| 26 completeness table | G | `psha_chile8/explore/B9/figs/magnitude_time_tables.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep | analysis |
| 26 completeness table | H | `psha_chile8/explore/B9/figs/tables_one_window_or_mixed.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (table selection) |  |
| 26 completeness table | I | `psha_chile8/explore/B9/figs/auto_table.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_11_autotable.py` | drop (table selection) |  |
| 26 completeness table | J | `psha_chile8/explore/B9/figs/refit_single_table.png` | 2026-11-15 | `psha_chile8/explore/B9/b9_12_refit.py` | drop (superseded by the stats fits) |  |
| 26 completeness table | K | `psha_chile9/figures/out/_fig01/stats/completeness_table.png` | 2026-11-24 | `psha_chile9/figures/stats/completeness_table.py` | keep (with 23 F, one of the two) | paper |
| 27 FMD per class | A | `presentations/261104_catalog_review/figures/cr_fmd.png` | 2026-11-04 | `script not found` | drop (review deck) |  |
| 27 FMD per class | B | `presentations/261104_catalog_review/figures/fmd.png` | 2026-11-04 | `presentations/261116_psha8_results/figs/figs.py` | to topic 63 (rate-and-state LOFS MFD, Istanbul) | slide |
| 27 FMD per class | C | `presentations/261104_catalog_review/figures/is_fmd.png` | 2026-11-04 | `script not found` | drop (review deck) |  |
| 27 FMD per class | D | `presentations/261104_catalog_review/figures/mfd_shapes.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/mfd_before_after.py (by prefix mfd_)` | keep (GR, truncated, tapered explainer) | slide |
| 27 FMD per class | E | `psha_chile8/explore/X2/figs/x2_fmd.png` | 2026-11-11 | `psha_chile8/explore/X2/x2_eval.py` | drop (X2, superseded) |  |
| 27 FMD per class | F | `psha_chile8/explore/B9/figs/frequency_magnitude_classes.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (table selection) |  |
| 27 FMD per class | G | `presentations/261116_psha8_results/figures/fig_fmd_classes.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (deck crop of R) |  |
| 27 FMD per class | H | `presentations/261116_psha8_results/figures/fit_classes.png` | 2026-11-16 | `script not found` | drop (deck crop of R) |  |
| 27 FMD per class | I | `presentations/261116_psha8_results/figures/old_is_fmd.png` | 2026-11-16 | `script not found` | drop (review deck) |  |
| 27 FMD per class | J | `psha_chile8/fits/figs/2026-11-15b/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | K | `psha_chile8/fits/figs/2026-11-16/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | L | `psha_chile8/fits/figs/2026-11-16b/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | M | `psha_chile8/fits/figs/2026-11-16c/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | N | `psha_chile8/fits/figs/2026-11-16d/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | O | `psha_chile8/fits/figs/2026-11-16e/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | P | `psha_chile8/fits/figs/2026-11-16f/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | Q | `psha_chile8/fits/figs/fmd_classes.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of R) |  |
| 27 FMD per class | R | `psha_chile8/fits/FIGURES/fits/fmd_classes.png` | 2026-11-18 | `psha_chile8/fits/run.py` | drop (superseded by X; its minimaps are the model for X) |  |
| 27 FMD per class | S | `psha_chile8/fits/figs/2026-11-18/fmd_classes.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (same as R) |  |
| 27 FMD per class | T | `presentations/261116_psha8_results/figures/fit_fmd_classes.png` | 2026-11-20 | `script not found` | drop (deck crop of R) |  |
| 27 FMD per class | U | `psha_chile9/trials/stats_a_e/a_fmd.png` | 2026-11-20 | `psha_chile9/trials/stats_a_e/fig_a.py` | keep | analysis |
| 27 FMD per class | V | `psha_chile9/trials/stats04/quick/figs/fmd_classes.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of X) |  |
| 27 FMD per class | W | `psha_chile9/runs/stats/stats-06/figs/fmd_classes.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of X) |  |
| 27 FMD per class | X | `psha_chile9/runs/stats/stats-09/figs/fmd_classes.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | keep; the minimaps as in R, S, T (basemap, class polygons with outlines, two maps: in-slab and crustal) | paper |
| 27 FMD per class | Y | `psha_chile9/trials/stats06_geodetic/quick/figs/fmd_classes.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of X) |  |
| 27 FMD per class | Z | `psha_chile9/trials/arc_trial/fmd_classes_NEW_arc.png` | 2026-11-23 | `script not found` | drop (arc trial check) |  |
| 27 FMD per class | AA | `psha_chile9/trials/arc_trial/fmd_classes_OLD_intraarc.png` | 2026-11-23 | `script not found` | drop (arc trial check) |  |
| 27 FMD per class | AB | `psha_chile9/trials/arc_trial/stats/figs/fmd_classes.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of X) |  |
| 28 FMD interface segments | A | `presentations/261104_catalog_review/figures/if_fmd.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix if_)` | drop (review deck) |  |
| 28 FMD interface segments | B | `presentations/261104_catalog_review/figures/v3_C5_interface.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck crop) |  |
| 28 FMD interface segments | C | `psha_chile8/explore/B9/figs/frequency_magnitude_segments.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (table selection) |  |
| 28 FMD interface segments | D | `presentations/261116_psha8_results/figures/old_if_fmd.png` | 2026-11-16 | `script not found` | drop (old review version) |  |
| 28 FMD interface segments | E | `psha_chile8/fits/figs/2026-11-15b/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | F | `psha_chile8/fits/figs/2026-11-16/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | G | `psha_chile8/fits/figs/2026-11-16b/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | H | `psha_chile8/fits/figs/2026-11-16c/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | I | `psha_chile8/fits/figs/2026-11-16d/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | J | `psha_chile8/fits/figs/2026-11-16e/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | K | `psha_chile8/fits/figs/2026-11-16f/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | L | `psha_chile8/fits/figs/fmd_interface_segments.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (daily rerun of M) |  |
| 28 FMD interface segments | M | `psha_chile8/fits/FIGURES/fits/fmd_interface_segments.png` | 2026-11-18 | `psha_chile8/fits/run.py` | drop (superseded by R; its basemap minimap is the model) |  |
| 28 FMD interface segments | N | `psha_chile8/fits/figs/2026-11-18/fmd_interface_segments.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (same as M) |  |
| 28 FMD interface segments | O | `presentations/261116_psha8_results/figures/fit_if_segments.png` | 2026-11-20 | `script not found` | drop (deck crop of M) |  |
| 28 FMD interface segments | P | `psha_chile9/trials/stats04/quick/figs/fmd_interface_segments.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of R) |  |
| 28 FMD interface segments | Q | `psha_chile9/runs/stats/stats-06/figs/fmd_interface_segments.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of R) |  |
| 28 FMD interface segments | R | `psha_chile9/runs/stats/stats-09/figs/fmd_interface_segments.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | keep; try two rows of four panels plus a fifth column with the map over the legend; minimap on the basemap as in M | paper |
| 28 FMD interface segments | S | `psha_chile9/trials/stats06_geodetic/quick/figs/fmd_interface_segments.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of R) |  |
| 28 FMD interface segments | T | `psha_chile9/trials/arc_trial/stats/figs/fmd_interface_segments.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of R) |  |
| 29 declustered fits | A | `psha_chile8/explore/B9/figs/declustering.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (first version of B) |  |
| 29 declustered fits | B | `presentations/261116_psha8_results/figures/fig_decluster.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep | slide |
| 29 declustered fits | C | `psha_chile8/fits/figs/2026-11-15/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | D | `psha_chile8/fits/figs/2026-11-15/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | E | `psha_chile8/fits/figs/2026-11-15/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | F | `psha_chile8/fits/figs/2026-11-15b/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | G | `psha_chile8/fits/figs/2026-11-15b/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | H | `psha_chile8/fits/figs/2026-11-15b/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | I | `psha_chile8/fits/figs/2026-11-16/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | J | `psha_chile8/fits/figs/2026-11-16/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | K | `psha_chile8/fits/figs/2026-11-16/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | L | `psha_chile8/fits/figs/2026-11-16b/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | M | `psha_chile8/fits/figs/2026-11-16b/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | N | `psha_chile8/fits/figs/2026-11-16b/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | O | `psha_chile8/fits/figs/2026-11-16c/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | P | `psha_chile8/fits/figs/2026-11-16c/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | Q | `psha_chile8/fits/figs/2026-11-16c/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | R | `psha_chile8/fits/figs/2026-11-16d/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | S | `psha_chile8/fits/figs/2026-11-16d/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | T | `psha_chile8/fits/figs/2026-11-16d/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | U | `psha_chile8/fits/figs/2026-11-16e/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | V | `psha_chile8/fits/figs/2026-11-16e/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | W | `psha_chile8/fits/figs/2026-11-16e/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | X | `psha_chile8/fits/figs/2026-11-16f/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | Y | `psha_chile8/fits/figs/2026-11-16f/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | Z | `psha_chile8/fits/figs/2026-11-16f/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AA | `psha_chile8/fits/figs/declustered_N7.png` | 2026-11-16 | `psha_chile8/fits/run_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AB | `psha_chile8/fits/figs/declustered_b_floor.png` | 2026-11-16 | `psha_chile8/fits/run_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AC | `psha_chile8/fits/figs/declustered_fmd.png` | 2026-11-16 | `psha_chile8/fits/run_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AD | `psha_chile8/fits/FIGURES/declustering/interface_margin_declustered.png` | 2026-11-18 | `psha_chile8/fits/run_declustered.py` | keep | analysis |
| 29 declustered fits | AE | `psha_chile8/fits/FIGURES/declustering/interface_segments_declustered.png` | 2026-11-18 | `psha_chile8/fits/run_declustered.py` | drop (old segments, superseded by AM) |  |
| 29 declustered fits | AF | `psha_chile8/fits/figs/2026-11-18/declustered_N7.png` | 2026-11-18 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AG | `psha_chile8/fits/figs/2026-11-18/declustered_b_floor.png` | 2026-11-18 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AH | `psha_chile8/fits/figs/2026-11-18/declustered_fmd.png` | 2026-11-18 | `psha_chile8/fits/figs_declustered.py` | drop (psha_chile8 check set, superseded by AM) |  |
| 29 declustered fits | AI | `psha_chile8/fits/figs/2026-11-18/interface_margin_declustered.png` | 2026-11-18 | `psha_chile8/fits/figs_declustered.py` | drop (same as AD) |  |
| 29 declustered fits | AJ | `psha_chile8/fits/figs/2026-11-18/interface_segments_declustered.png` | 2026-11-18 | `psha_chile8/fits/figs_declustered.py` | drop (same as AE) |  |
| 29 declustered fits | AK | `presentations/261116_psha8_results/figures/fit_if_declustered.png` | 2026-11-20 | `script not found` | drop (deck crop of AE) |  |
| 29 declustered fits | AL | `psha_chile9/runs/stats/stats-06/figs/declustered_fmd.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | drop (stats-06 run of AM) |  |
| 29 declustered fits | AM | `psha_chile9/runs/stats/stats-09/figs/declustered_fmd.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | keep | supplement |
| 29 declustered fits | AN | `psha_chile9/trials/stats06_geodetic/quick/figs/declustered_fmd.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | drop (trial run of AM) |  |
| 30 declustering scores | A | `psha_chile8/explore/B9/figs/cumulative_counts_full.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py (by prefix cumulative_counts_)` | drop (rate jumps, covered by 23 and 24) |  |
| 30 declustering scores | B | `psha_chile8/explore/B9/figs/cumulative_counts_gk.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py (by prefix cumulative_counts_)` | drop (same, declustered) |  |
| 30 declustering scores | C | `psha_chile8/explore/B9/figs/nearest_neighbour.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep; redraw in the house style (darkgrid, Ubuntu, class or SERIES colours, no titles, labels as caption) | analysis |
| 30 declustering scores | D | `psha_chile9/runs/stats/stats-06/figs/declustered_scores.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | drop (stats-06 run of G) |  |
| 30 declustering scores | E | `psha_chile9/runs/stats/stats-09/figs/declustered_scores.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | drop (same as G, run figure) |  |
| 30 declustering scores | F | `psha_chile9/trials/stats06_geodetic/quick/figs/declustered_scores.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/extend.py` | drop (trial run of G) |  |
| 30 declustering scores | G | `psha_chile9/figures/out/_fig01/stats/declustered_scores.png` | 2026-11-24 | `psha_chile9/figures/stats/declustered_scores.py` | keep | supplement |
| 31 fits against Cabello and Candia | A | `presentations/261104_catalog_review/figures/mfd_before_after.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/mfd_before_after.py` | drop (superseded by B) |  |
| 31 fits against Cabello and Candia | B | `presentations/261116_psha8_results/figures/fig_fmd.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep | supplement, slide |
| 32 large-event check | A | `psha_chile8/explore/X1/figs/t4_large_events.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_stats.py` | drop (X1/X2 on 17g) |  |
| 32 large-event check | B | `psha_chile8/explore/X1/figs/t6_censoring_m9.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_deep.py` | drop (X1/X2 on 17g) |  |
| 32 large-event check | C | `psha_chile8/explore/X2/figs/x2_large_events.png` | 2026-11-11 | `psha_chile8/explore/X2/x2_eval.py` | drop (X1/X2 on 17g) |  |
| 32 large-event check | D | `psha_chile8/explore/B9/figs/large_event_check_M7.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py (by prefix large_event_check_)` | drop (table selection) |  |
| 32 large-event check | E | `psha_chile8/explore/B9/figs/large_event_check_M8.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py (by prefix large_event_check_)` | drop (table selection) |  |
| 32 large-event check | F | `psha_chile8/explore/B9/figs/large_events_per_era.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep | analysis |
| 32 large-event check | G | `presentations/261116_psha8_results/figures/fig_large.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep (with 31 B) | supplement |
| 32 large-event check | H | `presentations/261116_psha8_results/figures/fig_large_ours.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (same as G, ratio form) |  |
| 32 large-event check | I | `presentations/261116_psha8_results/figures/fig_test3.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | keep | slide |
| 32 large-event check | J | `presentations/261116_psha8_results/figures/fit_large.png` | 2026-11-16 | `script not found` | drop (deck crop of Y) |  |
| 32 large-event check | K | `psha_chile8/fits/figs/2026-11-15b/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | L | `psha_chile8/fits/figs/2026-11-16/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | M | `psha_chile8/fits/figs/2026-11-16b/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | N | `psha_chile8/fits/figs/2026-11-16c/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | O | `psha_chile8/fits/figs/2026-11-16d/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | P | `psha_chile8/fits/figs/2026-11-16e/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | Q | `psha_chile8/fits/figs/2026-11-16f/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | R | `psha_chile8/fits/figs/large_event_check.png` | 2026-11-16 | `psha_chile8/fits/run.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | S | `psha_chile8/fits/figs/2026-11-18/large_event_check.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of Y) |  |
| 32 large-event check | T | `psha_chile9/trials/stats04/quick/figs/large_event_check.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of Y) |  |
| 32 large-event check | U | `psha_chile9/runs/stats/stats-06/figs/large_event_check.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of Y) |  |
| 32 large-event check | V | `psha_chile9/runs/stats/stats-09/figs/large_event_check.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as Y, run figure) |  |
| 32 large-event check | W | `psha_chile9/trials/stats06_geodetic/quick/figs/large_event_check.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of Y) |  |
| 32 large-event check | X | `psha_chile9/trials/arc_trial/stats/figs/large_event_check.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of Y) |  |
| 32 large-event check | Y | `psha_chile9/figures/out/_fig01/stats/large_event_check.png` | 2026-11-24 | `psha_chile9/figures/stats/large_event_check.py` | keep | supplement |
| 33 b against floor per unit | A | `presentations/261104_catalog_review/figures/if_bfloor.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix if_)` | drop (review deck) |  |
| 33 b against floor per unit | B | `presentations/261104_catalog_review/figures/v3_C5_real_b_floor.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck crop) |  |
| 33 b against floor per unit | C | `psha_chile8/explore/B9/figs/b_against_floor_classes.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (superseded by V) |  |
| 33 b against floor per unit | D | `psha_chile8/explore/B9/figs/b_against_floor_segments.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (superseded by V) |  |
| 33 b against floor per unit | E | `psha_chile8/fits/figs/2026-11-15b/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | F | `psha_chile8/fits/figs/2026-11-16/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | G | `psha_chile8/fits/figs/2026-11-16b/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | H | `psha_chile8/fits/figs/2026-11-16c/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | I | `psha_chile8/fits/figs/2026-11-16d/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | J | `psha_chile8/fits/figs/2026-11-16e/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | K | `psha_chile8/fits/figs/2026-11-16f/b_floor.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | L | `psha_chile8/fits/figs/b_floor.png` | 2026-11-16 | `psha_chile8/fits/run.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | M | `psha_chile8/fits/figs/2026-11-18/b_floor.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | drop (psha_chile8 rerun of V) |  |
| 33 b against floor per unit | N | `psha_chile9/trials/crustal_b/arc.png` | 2026-11-20 | `psha_chile9/trials/crustal_b/arc.py` | keep; clearer legend | analysis |
| 33 b against floor per unit | O | `psha_chile9/trials/crustal_b/crustal_b.png` | 2026-11-20 | `psha_chile9/trials/crustal_b/arc.py` | keep; clearer legend | analysis |
| 33 b against floor per unit | P | `psha_chile9/trials/stats04/a_bseg.png` | 2026-11-21 | `psha_chile9/trials/stats04/a_bseg.py` | keep; clearer legend | analysis |
| 33 b against floor per unit | Q | `psha_chile9/trials/stats04/quick/figs/b_floor.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of V) |  |
| 33 b against floor per unit | R | `psha_chile9/runs/stats/stats-06/figs/b_floor.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of V) |  |
| 33 b against floor per unit | S | `psha_chile9/runs/stats/stats-09/figs/b_floor.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as V, run figure) |  |
| 33 b against floor per unit | T | `psha_chile9/trials/stats06_geodetic/quick/figs/b_floor.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of V) |  |
| 33 b against floor per unit | U | `psha_chile9/trials/arc_trial/stats/figs/b_floor.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of V) |  |
| 33 b against floor per unit | V | `psha_chile9/figures/out/_fig01/stats/b_floor.png` | 2026-11-24 | `psha_chile9/figures/stats/b_floor.py` | keep; add a legend (adopted b as the band, fitted b with its 5-95 %, the floor used) | supplement |
| 34 weight-1 | A | `psha_chile9/trials/stats04/quick/figs/weight1.png` | 2026-11-21 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of F) |  |
| 34 weight-1 | B | `psha_chile9/runs/stats/stats-06/figs/weight1.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of F) |  |
| 34 weight-1 | C | `psha_chile9/runs/stats/stats-09/figs/weight1.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as F, run figure) |  |
| 34 weight-1 | D | `psha_chile9/trials/stats06_geodetic/quick/figs/weight1.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of F) |  |
| 34 weight-1 | E | `psha_chile9/trials/arc_trial/stats/figs/weight1.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/figs.py` | drop (trial run of F) |  |
| 34 weight-1 | F | `psha_chile9/figures/out/_fig01/stats/weight1.png` | 2026-11-24 | `psha_chile9/figures/stats/weight1.py` | keep | supplement |
| 35 pads | A | `presentations/261116_psha8_results/figures/flt_pads.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (crustal model pad test; belongs with the crustal sources) | slide |
| 35 pads | B | `psha_chile8/model/crustal/figs/2026-11-16e/check_mmax_pads.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check version of A) |  |
| 35 pads | C | `psha_chile8/model/crustal/figs/summary/11_mmax_pad_rows.png` | 2026-11-16 | `script not found` | drop (summary version of A) |  |
| 35 pads | D | `psha_chile9/runs/stats/stats-06/figs/pad.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (stats-06 run of G) |  |
| 35 pads | E | `psha_chile9/runs/stats/stats-09/figs/pad.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as G, run figure) |  |
| 35 pads | F | `psha_chile9/trials/stats06_geodetic/quick/figs/pad.png` | 2026-11-22 | `psha_chile9/trials/stats06_geodetic/fig_item_b.py` | drop (trial run of G) |  |
| 35 pads | G | `psha_chile9/figures/out/_fig01/stats/pad.png` | 2026-11-24 | `psha_chile9/figures/stats/pad.py` | keep; markers in the class colours | supplement |
| 36 ternary and nodal planes | A | `psha_chile8/explore/X5/figs/ace.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_ace_fig.py` | keep (plane families, justifies m <= 1) | analysis |
| 36 ternary and nodal planes | B | `psha_chile8/explore/X5/figs/footprint.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_footprint.py` | drop (X5 working figure) |  |
| 36 ternary and nodal planes | C | `psha_chile8/explore/X5/figs/plane_slip.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_skew.py` | drop (X5 working figure) |  |
| 36 ternary and nodal planes | D | `psha_chile8/explore/X5/figs/planes.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_ace_fig.py` | keep | analysis |
| 36 ternary and nodal planes | E | `psha_chile8/explore/X5/figs/scheme_E.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_scheme.py` | drop (X5 working figure) |  |
| 36 ternary and nodal planes | F | `psha_chile8/explore/X5/figs/scheme_kagan.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_kagan_scheme.py` | keep (Kagan angle explainer) | slide |
| 36 ternary and nodal planes | G | `psha_chile8/explore/X5/figs/skew_kagan.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_skew.py` | drop (X5 working figure) |  |
| 36 ternary and nodal planes | H | `psha_chile8/explore/X5/figs/spread.png` | 2026-11-14 | `psha_chile8/explore/X5/x5_spread.py` | drop (X5 working figure) |  |
| 36 ternary and nodal planes | I | `psha_chile8/model/mechanisms/figs/ternary_2026-11-15.png` | 2026-11-16 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | J | `psha_chile8/model/mechanisms/figs/ternary_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | K | `psha_chile8/model/mechanisms/figs/ternary_2026-11-16c.png` | 2026-11-16 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | L | `psha_chile8/model/mechanisms/figs/ternary_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | M | `psha_chile8/model/mechanisms/figs/beachballs_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AJ) |  |
| 36 ternary and nodal planes | N | `psha_chile8/model/mechanisms/figs/ternary.png` | 2026-11-18 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | O | `psha_chile8/model/mechanisms/figs/ternary_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/mechanisms/npd.py` | drop (psha_chile8 version of AK) |  |
| 36 ternary and nodal planes | P | `psha_chile9/trials/stats03/a2_max2/figs/ternary.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (trial run of AK) |  |
| 36 ternary and nodal planes | Q | `psha_chile9/trials/stats03/a2_max3/figs/ternary.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (trial run of AK) |  |
| 36 ternary and nodal planes | R | `psha_chile9/trials/stats03/a3_medoid/figs/ternary.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (trial run of AK) |  |
| 36 ternary and nodal planes | S | `psha_chile9/trials/stats03/figs/a_oblique.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (intermediate choice) |  |
| 36 ternary and nodal planes | T | `psha_chile9/trials/stats03/figs/b_shallow.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (intermediate choice) |  |
| 36 ternary and nodal planes | U | `psha_chile9/trials/stats03/figs/d_depthsets.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (intermediate choice) |  |
| 36 ternary and nodal planes | V | `psha_chile9/trials/stats03/figs/np_arc.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | W | `psha_chile9/trials/stats03/figs/np_backarc.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | X | `psha_chile9/trials/stats03/figs/np_forearc.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | Y | `psha_chile9/trials/stats03/figs/np_intraslab_intermediate.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | Z | `psha_chile9/trials/stats03/figs/np_intraslab_shallow.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | AA | `psha_chile9/trials/stats03/figs/np_jujuy_nest.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | AB | `psha_chile9/trials/stats03/figs/np_patagonia.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py (by prefix np_)` | keep (per-class ternary and stereonet) | analysis |
| 36 ternary and nodal planes | AC | `psha_chile9/trials/stats03/run-a/figs/ternary.png` | 2026-11-20 | `psha_chile9/trials/stats03/items.py` | drop (trial run of AK) |  |
| 36 ternary and nodal planes | AD | `psha_chile9/runs/stats/stats-06/figs/ternary.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (stats-06 run of AK) |  |
| 36 ternary and nodal planes | AE | `psha_chile9/runs/stats/stats-09/figs/ternary.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (same as AK, run figure) |  |
| 36 ternary and nodal planes | AF | `psha_chile9/trials/stats04/c_arc.png` | 2026-11-22 | `psha_chile9/trials/stats04/c_arc.py` | keep | analysis |
| 36 ternary and nodal planes | AG | `psha_chile9/trials/stats04/c_balls.png` | 2026-11-22 | `psha_chile9/trials/stats04/c_balls.py` | keep | analysis |
| 36 ternary and nodal planes | AH | `psha_chile9/trials/stats04/c_fore_back.png` | 2026-11-22 | `psha_chile9/trials/stats04/c_fore_back.py` | keep | analysis |
| 36 ternary and nodal planes | AI | `psha_chile9/trials/stats06_geodetic/quick/figs/ternary.png` | 2026-11-22 | `psha_chile9/trials/stats03/items.py` | drop (trial run of AK) |  |
| 36 ternary and nodal planes | AJ | `psha_chile9/figures/out/_fig01/stats/npd_balls.png` | 2026-11-24 | `psha_chile9/figures/stats/npd_balls.py` | keep | paper |
| 36 ternary and nodal planes | AK | `psha_chile9/figures/out/_fig01/stats/ternary.png` | 2026-11-24 | `psha_chile9/figures/stats/ternary.py` | keep; darkgrid background as the other figures; note: a Kaverina diagram (Kaverina et al. 1996) of the same events would be as informative as the Frohlich ternary, try it as the alternative | paper |
| 37 in-slab depth slices and sections | A | `presentations/261104_catalog_review/figures/is_depths.png` | 2026-11-04 | `script not found` | drop (review deck) |  |
| 37 in-slab depth slices and sections | B | `presentations/261104_catalog_review/figures/is_maps.png` | 2026-11-04 | `script not found` | drop (review deck) |  |
| 37 in-slab depth slices and sections | C | `psha_chile8/explore/X1/figs/t5_dslab_histograms.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_dsz.py` | drop (X1, one or two layers, answered) |  |
| 37 in-slab depth slices and sections | D | `psha_chile8/explore/X1/figs/t5_sections_dslab.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_dsz.py` | drop (X1, one or two layers, answered) |  |
| 37 in-slab depth slices and sections | E | `psha_chile8/explore/X1/figs/t5_two_plane_strip.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_dsz.py` | drop (X1, one or two layers, answered) |  |
| 37 in-slab depth slices and sections | F | `psha_chile8/explore/X1/figs/t6_potin_flat_slab.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_deep.py` | drop (X1, one or two layers, answered) |  |
| 37 in-slab depth slices and sections | G | `psha_chile8/explore/X1/figs/t6_two_plane_exclusions.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_deep.py` | drop (X1, one or two layers, answered) |  |
| 37 in-slab depth slices and sections | H | `psha_chile8/model/inslab/figs/bench_depths.png` | 2026-11-15 | `psha_chile8/model/inslab/bench.py` | keep (depth bias per source; belongs with 17) | analysis |
| 37 in-slab depth slices and sections | I | `psha_chile8/model/inslab/figs/hist_d_lat.png` | 2026-11-15 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AD) |  |
| 37 in-slab depth slices and sections | J | `psha_chile8/model/inslab/figs/sections_cells.png` | 2026-11-15 | `psha_chile8/model/inslab/run.py` | drop (rerun of AF) |  |
| 37 in-slab depth slices and sections | K | `psha_chile8/model/inslab/figs/sections_events.png` | 2026-11-15 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AG) |  |
| 37 in-slab depth slices and sections | L | `presentations/261116_psha8_results/figures/ssm_is_sections.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of AH) |  |
| 37 in-slab depth slices and sections | M | `psha_chile8/model/inslab/figs/2026-11-16/hist_d_lat.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AD) |  |
| 37 in-slab depth slices and sections | N | `psha_chile8/model/inslab/figs/2026-11-16/sections_cells.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AF) |  |
| 37 in-slab depth slices and sections | O | `psha_chile8/model/inslab/figs/2026-11-16/sections_events.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AG) |  |
| 37 in-slab depth slices and sections | P | `psha_chile8/model/inslab/figs/2026-11-16b/maps_onelayer.png` | 2026-11-16 | `psha_chile8/model/inslab/options.py` | drop (rerun of AE) |  |
| 37 in-slab depth slices and sections | Q | `psha_chile8/model/inslab/figs/2026-11-16b/sections_layers.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AH, AI) |  |
| 37 in-slab depth slices and sections | R | `psha_chile8/model/inslab/figs/2026-11-16c/hist_d_lat.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AD) |  |
| 37 in-slab depth slices and sections | S | `psha_chile8/model/inslab/figs/2026-11-16c/maps_onelayer.png` | 2026-11-16 | `psha_chile8/model/inslab/options.py` | drop (rerun of AE) |  |
| 37 in-slab depth slices and sections | T | `psha_chile8/model/inslab/figs/2026-11-16c/sections_cells.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AF) |  |
| 37 in-slab depth slices and sections | U | `psha_chile8/model/inslab/figs/2026-11-16c/sections_events.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AG) |  |
| 37 in-slab depth slices and sections | V | `psha_chile8/model/inslab/figs/2026-11-16c/sections_layers.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AH, AI) |  |
| 37 in-slab depth slices and sections | W | `psha_chile8/model/inslab/figs/2026-11-16c/sections_layers_south.png` | 2026-11-16 | `psha_chile8/model/inslab/options.py` | drop (rerun of AH, AI) |  |
| 37 in-slab depth slices and sections | X | `psha_chile8/model/inslab/figs/2026-11-16d/hist_d_lat.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AD) |  |
| 37 in-slab depth slices and sections | Y | `psha_chile8/model/inslab/figs/2026-11-16d/maps_onelayer.png` | 2026-11-16 | `psha_chile8/model/inslab/options.py` | drop (rerun of AE) |  |
| 37 in-slab depth slices and sections | Z | `psha_chile8/model/inslab/figs/2026-11-16d/sections_cells.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AF) |  |
| 37 in-slab depth slices and sections | AA | `psha_chile8/model/inslab/figs/2026-11-16d/sections_events.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AG) |  |
| 37 in-slab depth slices and sections | AB | `psha_chile8/model/inslab/figs/2026-11-16d/sections_layers.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of AH, AI) |  |
| 37 in-slab depth slices and sections | AC | `psha_chile8/model/inslab/figs/2026-11-16d/sections_layers_south.png` | 2026-11-16 | `psha_chile8/model/inslab/options.py` | drop (rerun of AH, AI) |  |
| 37 in-slab depth slices and sections | AD | `psha_chile8/model/inslab/figs/2026-11-18/hist_d_lat.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | keep | analysis |
| 37 in-slab depth slices and sections | AE | `psha_chile8/model/inslab/figs/2026-11-18/maps_onelayer.png` | 2026-11-18 | `psha_chile8/model/inslab/options.py` | drop (superseded by AR) |  |
| 37 in-slab depth slices and sections | AF | `psha_chile8/model/inslab/figs/2026-11-18/sections_cells.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | drop (first form of AH) |  |
| 37 in-slab depth slices and sections | AG | `psha_chile8/model/inslab/figs/2026-11-18/sections_events.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | keep | analysis |
| 37 in-slab depth slices and sections | AH | `psha_chile8/model/inslab/figs/2026-11-18/sections_layers.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | keep (sections, north) | paper |
| 37 in-slab depth slices and sections | AI | `psha_chile8/model/inslab/figs/2026-11-18/sections_layers_south.png` | 2026-11-18 | `psha_chile8/model/inslab/options.py` | keep (sections, south) | paper |
| 37 in-slab depth slices and sections | AJ | `psha_chile9/trials/stats03/run-a/figs/depth_slices.png` | 2026-11-20 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (run or trial of AR) |  |
| 37 in-slab depth slices and sections | AK | `psha_chile9/trials/stats03/run-a/figs/depth_vs_psha8.png` | 2026-11-20 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (port check against psha_chile8) |  |
| 37 in-slab depth slices and sections | AL | `psha_chile9/runs/stats/stats-06/figs/depth_slices.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (run or trial of AR) |  |
| 37 in-slab depth slices and sections | AM | `psha_chile9/runs/stats/stats-06/figs/depth_vs_psha8.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (port check against psha_chile8) |  |
| 37 in-slab depth slices and sections | AN | `psha_chile9/runs/stats/stats-09/figs/depth_slices.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (run or trial of AR) |  |
| 37 in-slab depth slices and sections | AO | `psha_chile9/runs/stats/stats-09/figs/depth_vs_psha8.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (port check against psha_chile8) |  |
| 37 in-slab depth slices and sections | AP | `psha_chile9/trials/stats06_geodetic/quick/figs/depth_slices.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (run or trial of AR) |  |
| 37 in-slab depth slices and sections | AQ | `psha_chile9/trials/stats06_geodetic/quick/figs/depth_vs_psha8.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (port check against psha_chile8) |  |
| 37 in-slab depth slices and sections | AR | `psha_chile9/figures/out/_fig01/stats/depth_slices.png` | 2026-11-24 | `psha_chile9/figures/stats/depth_slices.py` | keep | supplement |
| 38 crustal cells | A | `psha_chile9/trials/stats03/run-a/figs/crustal_cells.png` | 2026-11-20 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (trial run of E) |  |
| 38 crustal cells | B | `psha_chile9/runs/stats/stats-06/figs/crustal_cells.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (stats-06 run of E) |  |
| 38 crustal cells | C | `psha_chile9/runs/stats/stats-09/figs/crustal_cells.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (same as E, run figure) |  |
| 38 crustal cells | D | `psha_chile9/trials/stats06_geodetic/quick/figs/crustal_cells.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/planes_figs.py` | drop (trial run of E) |  |
| 38 crustal cells | E | `psha_chile9/figures/out/_fig01/stats/crustal_cells.png` | 2026-11-24 | `psha_chile9/figures/stats/crustal_cells.py` | keep (or merged into the 39 overview) | supplement |
| 39 areas overview | A | `presentations/261116_psha8_results/figures/flt_arc_regions.png` | 2026-11-16 | `script not found` | drop (psha_chile8 arc parts, superseded by 27 and 33) |  |
| 39 areas overview | B | `psha_chile8/fits/figs/arc_2026-11-16.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 arc parts, superseded by 27 and 33) |  |
| 39 areas overview | C | `psha_chile8/fits/figs/arc_regions_2026-11-16f.png` | 2026-11-16 | `script not found` | drop (psha_chile8 arc parts, superseded by 27 and 33) |  |
| 39 areas overview | D | `psha_chile8/fits/figs/forearc_2026-11-16.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (psha_chile8 arc parts, superseded by 27 and 33) |  |
| 39 areas overview | E | `psha_chile9/trials/data_choices/a_northern_end.png` | 2026-11-19 | `script not found` | drop (first version of G) |  |
| 39 areas overview | F | `psha_chile9/trials/data_choices/d_scotia_antarctic.png` | 2026-11-19 | `psha_chile9/trials/data_choices/fig_d.py` | keep; redraw on the new basemap | analysis |
| 39 areas overview | G | `psha_chile9/trials/data_choices/a03_northern_end.png` | 2026-11-20 | `psha_chile9/trials/data_choices/fig_a03.py` | keep; redraw on the new basemap | analysis |
| 39 areas overview | H | `psha_chile9/trials/data_choices/arc_fwhm.png` | 2026-11-20 | `psha_chile9/trials/data_choices/fig_arc_fwhm.py` | keep; redraw on the new basemap | analysis |
| 39 areas overview | I | `psha_chile9/trials/data_choices/arc_north.png` | 2026-11-20 | `psha_chile9/trials/data_choices/fig_arc_north.py` | keep; redraw on the new basemap | analysis |
| 39 areas overview | J | `psha_chile9/trials/data_choices/b03_arc_backarc.png` | 2026-11-20 | `psha_chile9/trials/data_choices/fig_b03.py` | drop |  |
| 39 areas overview | K | `psha_chile9/trials/data_choices/backarc_join.png` | 2026-11-21 | `script not found` | drop |  |
| 39 areas overview | L | `psha_chile9/runs/data/data-09/figs/areas_vs_psha8.png` | 2026-11-22 | `psha_chile9/src/psha9/data_processing/figs.py` | drop (port check) |  |
| 39 areas overview | M | `psha_chile9/runs/data/data-09/figs/overview.png` | 2026-11-22 | `psha_chile9/src/psha9/data_processing/figs.py` | drop (same as O, run figure) |  |
| 39 areas overview | N | `psha_chile9/runs/data/data-09/figs/zoom_45_47S.png` | 2026-11-22 | `psha_chile9/src/psha9/data_processing/figs.py` | keep; redraw on the new basemap | analysis |
| 39 areas overview | O | `psha_chile9/figures/out/_fig01/data/overview.png` | 2026-11-24 | `psha_chile9/figures/data/overview.py` | keep; on the new basemap | paper |
| 40 crustal classes | A | `presentations/261104_catalog_review/figures/cr_maps.png` | 2026-11-04 | `script not found` | drop (review deck, old pattern) |  |
| 40 crustal classes | B | `psha_chile9/trials/data_choices/c_crustal_classes.png` | 2026-11-19 | `psha_chile9/trials/data_choices/fig_classes.py` | drop (first draft of F) |  |
| 40 crustal classes | C | `psha_chile9/trials/data_classify/t2/data/figs/crustal_classes.png` | 2026-11-21 | `psha_chile9/trials/data_classify/sections.py` | drop (classify trial) |  |
| 40 crustal classes | D | `psha_chile9/trials/data_classify/t3/data/figs/crustal_classes.png` | 2026-11-21 | `psha_chile9/trials/data_classify/sections.py` | drop (classify trial) |  |
| 40 crustal classes | E | `psha_chile9/runs/data/data-09/figs/crustal_classes.png` | 2026-11-22 | `psha_chile9/src/psha9/stats/figs.py` | drop (same as F, run figure) |  |
| 40 crustal classes | F | `psha_chile9/figures/out/_fig01/data/crustal_classes.png` | 2026-11-24 | `psha_chile9/figures/data/crustal_classes.py` | keep | paper |
| 41 segments map | A | `presentations/261104_catalog_review/figures/if_geometry_full.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix if_geometry_)` | drop (review deck) |  |
| 41 segments map | B | `presentations/261104_catalog_review/figures/if_geometry_map.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck crop) |  |
| 41 segments map | C | `presentations/261104_catalog_review/figures/seg_effect.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/seg_effect.py` | keep (segmented against one margin, hazard change) | analysis |
| 41 segments map | D | `presentations/261116_psha8_results/figures/fig_segments.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (superseded by 28 R) |  |
| 41 segments map | E | `psha_chile8/model/interface/figs/geometry.png` | 2026-11-18 | `psha_chile8/model/interface/if_build.py` | drop (psha_chile8 geometry) |  |
| 41 segments map | F | `psha_chile9/trials/segment_limits/seg_compare_clean.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_compare_clean.py` | keep; new basemap; the rupture-extent bars go with every segment map; no grey panel background | supplement |
| 41 segments map | G | `psha_chile9/trials/segment_limits/seg_limits_map.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_limits_map.py` | keep; new basemap; rupture bars as in F; no grey panel | analysis |
| 41 segments map | H | `psha_chile9/trials/segment_limits/seg_north_maps.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_north_maps.py` | drop (first version of I) |  |
| 41 segments map | I | `psha_chile9/trials/segment_limits/seg_north_maps2.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_pa_rm.py` | drop (working set, G and J suffice) |  |
| 41 segments map | J | `psha_chile9/trials/segment_limits/seg_pa_rm.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_pa_rm.py` | keep; new basemap; rupture bars as in F; no grey panel | analysis |
| 41 segments map | K | `psha_chile9/trials/segment_limits/seg_proposals_map.png` | 2026-11-20 | `psha_chile9/trials/segment_limits/seg_pa_rm.py` | drop |  |
| 41 segments map | L | `psha_chile9/trials/segments_23/bend.png` | 2026-11-20 | `psha_chile9/trials/segments_23/bend.py` | keep | analysis |
| 41 segments map | M | `psha_chile9/trials/segments_23/seg23.png` | 2026-11-20 | `psha_chile9/trials/segments_23/bend.py` | keep | analysis |
| 41 segments map | N | `psha_chile9/trials/stats06_geodetic/segments_map.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/merge.py` | drop (trial version of O) |  |
| 41 segments map | O | `psha_chile9/figures/out/_fig01/data/segments_map.png` | 2026-11-24 | `psha_chile9/figures/data/segments_map.py` | keep; new basemap; add the rupture-extent bars of F (1550 on) beside the map; no grey panel | paper |
| 42 moment ratio | A | `psha_chile9/trials/stats06_geodetic/item_b_margin_segments.png` | 2026-11-22 | `psha_chile9/trials/stats06_geodetic/fig_item_b.py` | keep (margin against segments) | analysis |
| 42 moment ratio | B | `psha_chile9/runs/stats/stats-09/figs/moment_ratio.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/geodetic.py` | drop (same as E, run figure) |  |
| 42 moment ratio | C | `psha_chile9/trials/stats06_geodetic/deficit_sawtooth.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/deficit.py` | keep (moment deficit in time, set aside) | analysis |
| 42 moment ratio | D | `psha_chile9/trials/stats06_geodetic/quick/figs/moment_ratio.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/gem.py` | drop (trial run of E) |  |
| 42 moment ratio | E | `psha_chile9/figures/out/_fig01/stats/moment_ratio.png` | 2026-11-24 | `psha_chile9/figures/stats/moment_ratio.py` | keep | supplement |
| 43 rule H | A | `psha_chile9/runs/stats/stats-09/figs/geodetic_H_mfd_chi08.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/geodetic.py (by prefix geodetic_H_mfd_)` | keep (suggested: rule H per unit against the seismic fit) | supplement |
| 43 rule H | B | `psha_chile9/runs/stats/stats-09/figs/geodetic_mfd_chi08.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/geodetic.py (by prefix geodetic_mfd_)` | keep (suggested: the four rules A, B, C, H compared) | analysis |
| 43 rule H | C | `psha_chile9/trials/stats06_geodetic/gem_mfd_chi08.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/gem.py` | keep (suggested: GEM hybrid alternative) | analysis |
| 43 rule H | D | `psha_chile9/trials/stats06_geodetic/quick/figs/geodetic_H_mfd_chi08.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/geodetic.py (by prefix geodetic_H_mfd_)` | drop (trial run of A) |  |
| 43 rule H | E | `psha_chile9/trials/stats06_geodetic/quick/figs/geodetic_mfd_chi08.png` | 2026-11-23 | `psha_chile9/src/psha9/stats/geodetic.py (by prefix geodetic_mfd_)` | drop (trial run of B) |  |
| 44 record check Mw ≥ 8.5 | A | `psha_chile9/trials/stats06_geodetic/gem_record.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/gem.py` | drop (GEM hybrid record check) |  |
| 44 record check Mw ≥ 8.5 | B | `psha_chile9/trials/stats06_geodetic/record_m85.png` | 2026-11-23 | `psha_chile9/trials/stats06_geodetic/fig_record.py` | keep (suggested: Mw >= 8.5 since 1550, seismic fit against rule H) | supplement |
| 45 GMM data | A | `presentations/261116_psha8_results/figures/fig_gm_data.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | drop (deck crop of B) |  |
| 45 GMM data | B | `psha_chile8/gmm/figures/data.png` | 2026-11-16 | `psha_chile8/gmm/gm1_run.py` | keep (suggested: the strong-motion data) | supplement |
| 46 GMM residuals | A | `psha_chile8/gmm/figures/resid_example.png` | 2026-11-16 | `psha_chile8/gmm/gm1_figs.py` | drop (one model example) |  |
| 46 GMM residuals | B | `psha_chile8/gmm/figures/tau_phi.png` | 2026-11-16 | `psha_chile8/gmm/gm1_figs.py` | keep (suggested: tau and phi, data against model) | analysis |
| 46 GMM residuals | C | `psha_chile8/gmm/figures/trends_inslab.png` | 2026-11-16 | `psha_chile8/gmm/gm1_figs.py (by prefix trends_)` | keep (suggested: residual trends, in-slab) | supplement |
| 46 GMM residuals | D | `psha_chile8/gmm/figures/trends_interface.png` | 2026-11-16 | `psha_chile8/gmm/gm1_figs.py (by prefix trends_)` | keep (suggested: residual trends, interface) | supplement |
| 46 GMM residuals | E | `psha_chile8/gmm/figures/z_inslab.png` | 2026-11-16 | `script not found` | keep (suggested: normalised residuals, in-slab) | analysis |
| 46 GMM residuals | F | `psha_chile8/gmm/figures/z_interface.png` | 2026-11-16 | `script not found` | keep (suggested: normalised residuals, interface) | analysis |
| 46 GMM residuals | G | `presentations/261116_psha8_results/figures/fig_gm_resid.png` | 2026-11-17 | `presentations/261116_psha8_results/figs/gm.py` | keep (suggested: slide version of the trends, five models) | slide |
| 47 GMM ranking | A | `presentations/261116_psha8_results/figures/fig_gm_llh.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | drop (deck crop of B) |  |
| 47 GMM ranking | B | `psha_chile8/gmm/figures/scores.png` | 2026-11-16 | `psha_chile8/gmm/gm1_run.py` | keep (suggested: LLH and EDR per model) | supplement |
| 47 GMM ranking | C | `psha_chile8/gmm/figures/summary_ranking.png` | 2026-11-16 | `psha_chile8/gmm/summary.py` | keep (suggested: the ranking table with the sets A to D) | paper |
| 48 GMM bias | A | `presentations/261116_psha8_results/figures/fig_gm_bias.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | drop (deck crop of B) |  |
| 48 GMM bias | B | `psha_chile8/gmm/figures/summary_bias.png` | 2026-11-16 | `psha_chile8/gmm/summary.py` | keep (suggested: mean residual per model) | supplement |
| 49 GMM large events | A | `psha_chile8/gmm/figures/summary_large.png` | 2026-11-16 | `psha_chile8/gmm/summary.py` | keep (suggested: LLH on all against Mw >= 6.5 events) | analysis |
| 50 GMM sets | A | `presentations/261116_psha8_results/figures/fig_gm_sets.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | drop (deck crop of C) |  |
| 50 GMM sets | B | `presentations/261116_psha8_results/figures/haz_gmm_sets.png` | 2026-11-16 | `script not found` | keep (suggested: PGA 475 yr per city per GMM set) | slide |
| 50 GMM sets | C | `psha_chile8/gmm/figures/summary_sets.png` | 2026-11-16 | `psha_chile8/gmm/summary.py` | keep (suggested: the sets on scenario ruptures) | supplement |
| 51 added: comparison with psha_chile8 17g | A | `presentations/261104_catalog_review/figures/cat_counts_old_new.png` | 2026-11-04 | `script not found` | drop (review deck) |  |
| 51 added: comparison with psha_chile8 17g | B | `presentations/261104_catalog_review/figures/cat_moves.png` | 2026-11-04 | `script not found` | drop (review deck, 17g moves) |  |
| 51 added: comparison with psha_chile8 17g | C | `psha_chile9/runs/catalog/cat-04/figs/compare_17g_counts.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (older run of G) |  |
| 51 added: comparison with psha_chile8 17g | D | `psha_chile9/runs/catalog/cat-04/figs/compare_17g_m7_changed.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | keep (suggested: Mw >= 7 changed against 17g) | analysis |
| 51 added: comparison with psha_chile8 17g | E | `psha_chile9/trials/catalog_port/dev/figs/compare_17g_counts.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (trial copy of C) |  |
| 51 added: comparison with psha_chile8 17g | F | `psha_chile9/trials/compare/compare_17g_m7_changed_cat-02.png` | 2026-11-20 | `psha_chile9/src/psha9/catalog/figs.py` | drop (trial copy of D) |  |
| 51 added: comparison with psha_chile8 17g | G | `psha_chile9/runs/catalog/cat-17/figs/compare_17g_classes.png` | 2026-11-22 | `psha_chile9/src/psha9/catalog/class_figs.py` | keep (suggested: class weights against 17g, cat-17) | analysis |
| 52 added: basemap and outline | A | `psha_chile9/trials/basemap/exports_preview.png` | 2026-11-21 | `psha_chile9/trials/basemap/preview.py` | drop (basemap trial) |  |
| 52 added: basemap and outline | B | `psha_chile9/trials/basemap/exports_zoom.png` | 2026-11-21 | `psha_chile9/trials/basemap/preview.py (by prefix exports_)` | drop (basemap trial) |  |
| 52 added: basemap and outline | C | `psha_chile9/trials/data_basemap/sea_compare.png` | 2026-11-21 | `psha_chile9/trials/data_basemap/sea_compare.py` | drop (basemap trial) |  |
| 52 added: basemap and outline | D | `psha_chile9/trials/data_basemap/sea_gray_backup.png` | 2026-11-21 | `psha_chile9/trials/data_basemap/sea_variants.py` | drop (basemap trial) |  |
| 52 added: basemap and outline | E | `psha_chile9/trials/data_basemap/sea_i_hillshade.png` | 2026-11-21 | `psha_chile9/trials/data_basemap/sea_i.py` | drop (basemap trial) |  |
| 52 added: basemap and outline | F | `psha_chile9/trials/data_basemap/sea_variants.png` | 2026-11-21 | `psha_chile9/trials/data_basemap/sea_i.py` | keep (suggested: the sea variants, records the basemap choice) | analysis |
| 52 added: basemap and outline | G | `psha_chile9/trials/data_basemap/trench_lines.png` | 2026-11-21 | `psha_chile9/trials/data_basemap/trench_lines.py` | drop (trench lines trial) |  |
| 52 added: basemap and outline | H | `psha_chile9/trials/data_outline/bcn_vs_ne.png` | 2026-11-22 | `psha_chile9/trials/data_outline/fig_compare.py` | drop (outline trial) |  |
| 53 added: fitting methods and stationarity | A | `presentations/261104_catalog_review/figures/v3_C4_real_forest_n6.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix v3_)` | drop (review deck, estimator forest) |  |
| 53 added: fitting methods and stationarity | B | `psha_chile8/explore/B9/figs/regions_band_ratio.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (band ratio per region, Mc check) |  |
| 53 added: fitting methods and stationarity | C | `psha_chile8/explore/B9/figs/stationarity.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | keep (suggested: stationarity of Mw >= 5.5 per period) | analysis |
| 53 added: fitting methods and stationarity | D | `psha_chile8/fits/figs/2026-11-15b/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | E | `psha_chile8/fits/figs/2026-11-15b/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | F | `psha_chile8/fits/figs/2026-11-16/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | G | `psha_chile8/fits/figs/2026-11-16/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | H | `psha_chile8/fits/figs/2026-11-16b/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | I | `psha_chile8/fits/figs/2026-11-16b/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | J | `psha_chile8/fits/figs/2026-11-16c/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | K | `psha_chile8/fits/figs/2026-11-16c/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | L | `psha_chile8/fits/figs/2026-11-16d/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | M | `psha_chile8/fits/figs/2026-11-16d/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | N | `psha_chile8/fits/figs/2026-11-16e/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | O | `psha_chile8/fits/figs/2026-11-16e/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | P | `psha_chile8/fits/figs/2026-11-16f/methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | Q | `psha_chile8/fits/figs/2026-11-16f/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/figs.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | R | `psha_chile8/fits/figs/methods.png` | 2026-11-16 | `psha_chile8/fits/run.py` | drop (rerun of T) |  |
| 53 added: fitting methods and stationarity | S | `psha_chile8/fits/figs/synthetic_methods.png` | 2026-11-16 | `psha_chile8/fits/compare.py`, `fits/run.py` | drop (rerun of U) |  |
| 53 added: fitting methods and stationarity | T | `psha_chile8/fits/figs/2026-11-18/methods.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | keep (suggested: fitting methods compared per unit) | supplement |
| 53 added: fitting methods and stationarity | U | `psha_chile8/fits/figs/2026-11-18/synthetic_methods.png` | 2026-11-18 | `psha_chile8/fits/figs.py` | keep (suggested: the methods on synthetic catalogues) | supplement |
| 53 added: fitting methods and stationarity | V | `psha_chile9/trials/stats_a_e/a_compare.png` | 2026-11-20 | `psha_chile9/trials/stats_a_e/fig_a.py` | drop (same as 27 U) |  |
| 53 added: fitting methods and stationarity | W | `psha_chile9/trials/stats_a_e/b_inslab.png` | 2026-11-20 | `psha_chile9/trials/stats_a_e/fig_b.py` | keep (suggested: in-slab from 1964 against 1905) | analysis |
| 53 added: fitting methods and stationarity | X | `psha_chile9/trials/stats_a_e/d_likelihood.png` | 2026-11-20 | `psha_chile9/trials/stats_a_e/fig_d.py` | keep (suggested: bins above Mmax kept, likelihood) | analysis |
| 53 added: fitting methods and stationarity | Y | `psha_chile9/trials/stats_a_e/e_hg.png` | 2026-11-20 | `psha_chile9/trials/stats_a_e/e_hg.py` | keep (suggested: historical step by Hakimhashemi-Grünthal, real and synthetic) | analysis |
| 53 added: fitting methods and stationarity | Z | `psha_chile9/trials/stats04/d_moves.png` | 2026-11-22 | `psha_chile9/trials/stats04/d_moves.py` | drop (stats-05 against stats-03 port check) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | A | `presentations/261104_catalog_review/figures/bem_hazard.png` | 2026-11-04 | `script not found` | drop (Istanbul BEM, in 63) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | B | `presentations/261104_catalog_review/figures/bem_setup.png` | 2026-11-04 | `script not found` | drop (Istanbul BEM, in 63) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | C | `presentations/261104_catalog_review/figures/bem_sliprates_n.png` | 2026-11-04 | `script not found` | drop (Istanbul BEM, in 63) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | D | `presentations/261104_catalog_review/figures/bem_sliprates_s.png` | 2026-11-04 | `script not found` | drop (Istanbul BEM, in 63) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | E | `presentations/261104_catalog_review/figures/cr_cap_north.png` | 2026-11-04 | `script not found` | drop (old capped background) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | F | `presentations/261104_catalog_review/figures/cr_cap_south.png` | 2026-11-04 | `script not found` | drop (old capped background) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | G | `presentations/261104_catalog_review/figures/fault_orientation_schematic.png` | 2026-11-04 | `presentations/261116_psha8_results/figs/crustal.py (by prefix fault_)` | drop (BEM schematic, in 63) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | H | `presentations/261104_catalog_review/figures/faults_maldonado_mmax.png` | 2026-11-04 | `presentations/261116_psha8_results/figs/faultmaps.py (by prefix faults_)` | keep (suggested: Maldonado faults with Mmax; literature figure) | slide |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | I | `presentations/261104_catalog_review/figures/original_sliprates.png` | 2026-11-04 | `script not found` | drop (old slip-rate render) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | J | `psha_chile8/model/faults/figs/2026-11-15_before_san_ramon/faults_A_B_map.png` | 2026-11-15 | `psha_chile8/model/faults/compare.py` | drop (before San Ramón) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | K | `psha_chile8/model/faults/figs/fagnano_segments.png` | 2026-11-15 | `psha_chile8/model/faults/fagnano.py` | drop (first form of P) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | L | `psha_chile8/model/faults/figs/gem_chaf_map.png` | 2026-11-15 | `psha_chile8/model/faults/chaf.py` | keep (suggested: GEM against CHAF) | analysis |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | M | `psha_chile8/model/faults/figs/mascsn_slip_systems.png` | 2026-11-15 | `psha_chile8/model/faults/mascsn.py` | keep (suggested: MASCSN slip rates restored against Table 17) | analysis |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | N | `presentations/261116_psha8_results/figures/fig_mascsn.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | drop (deck crop of M) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | O | `presentations/261116_psha8_results/figures/flt_A_B.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/faultmaps.py` | drop (deck crop of U) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | P | `presentations/261116_psha8_results/figures/flt_fagnano.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: Magallanes-Fagnano segments) | supplement |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | Q | `presentations/261116_psha8_results/figures/flt_fagnano_row.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of 35 A) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | R | `presentations/261116_psha8_results/figures/flt_mascsn_slip.png` | 2026-11-16 | `script not found` | drop (deck crop of M) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | S | `psha_chile8/model/crustal/figs/2026-11-16e/mf_fagnano.png` | 2026-11-16 | `psha_chile8/model/crustal/fagnano_row.py` | drop (older run of V) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | T | `psha_chile8/model/crustal/figs/summary/12_fagnano_row.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (summary form of V) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | U | `psha_chile8/model/faults/figs/faults_A_B_map.png` | 2026-11-17 | `psha_chile8/model/faults/compare.py` | keep (suggested: database A against B) | supplement |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | V | `psha_chile8/model/crustal/figs/2026-11-18/mf_fagnano.png` | 2026-11-18 | `psha_chile8/model/crustal/fagnano_row.py` | keep (suggested: Fagnano multi-fault against the joined system) | analysis |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | W | `psha_chile8/model/faults/figs/faults_A_B_map_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/faults/compare.py` | drop (same as U, dated copy) |  |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | X | `presentations/261116_psha8_results/figures/flt_faults_A.jpg` | 2026-11-20 | `script not found` | keep (suggested: the fault map of the model with the crustal classes) | paper |
| 54 added: crustal faults (databases, MASCSN, Fagnano) | Y | `presentations/261116_psha8_results/figures/flt_gem_chaf.png` | 2026-11-20 | `presentations/261116_psha8_results/figs/faultmaps.py` | drop (deck crop of L) |  |
| 55 added: crustal background (kernels, patterns, class fits) | A | `psha_chile8/model/crustal/figs/background_N5_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/background.py` | drop (early NN pattern) |  |
| 55 added: crustal background (kernels, patterns, class fits) | B | `psha_chile8/model/crustal/figs/kernel_calibration_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/kernels.py` | drop (first kernel calibration) |  |
| 55 added: crustal background (kernels, patterns, class fits) | C | `presentations/261116_psha8_results/figures/fig_crustal_fits.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/figs.py` | drop (deck crop of U) |  |
| 55 added: crustal background (kernels, patterns, class fits) | D | `presentations/261116_psha8_results/figures/ssm_cr_fits.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of U) |  |
| 55 added: crustal background (kernels, patterns, class fits) | E | `presentations/261116_psha8_results/figures/ssm_cr_pattern.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of S) |  |
| 55 added: crustal background (kernels, patterns, class fits) | F | `psha_chile8/model/crustal/figs/2026-11-16d/grid_events.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | keep (suggested: grid against the complete events) | analysis |
| 55 added: crustal background (kernels, patterns, class fits) | G | `psha_chile8/model/crustal/figs/2026-11-16d/kernel_loglik.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of R) |  |
| 55 added: crustal background (kernels, patterns, class fits) | H | `psha_chile8/model/crustal/figs/2026-11-16d/mfd_classes.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of U) |  |
| 55 added: crustal background (kernels, patterns, class fits) | I | `psha_chile8/model/crustal/figs/2026-11-16d/pattern_gk.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (rerun of S) |  |
| 55 added: crustal background (kernels, patterns, class fits) | J | `psha_chile8/model/crustal/figs/2026-11-16d/pattern_nn.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (rerun of T) |  |
| 55 added: crustal background (kernels, patterns, class fits) | K | `psha_chile8/model/crustal/figs/2026-11-16e/grid_events.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | keep (suggested: grid against the complete events) | analysis |
| 55 added: crustal background (kernels, patterns, class fits) | L | `psha_chile8/model/crustal/figs/2026-11-16e/kernel_loglik.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of R) |  |
| 55 added: crustal background (kernels, patterns, class fits) | M | `psha_chile8/model/crustal/figs/2026-11-16e/mfd_classes.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of U) |  |
| 55 added: crustal background (kernels, patterns, class fits) | N | `psha_chile8/model/crustal/figs/2026-11-16e/pattern_gk.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of S) |  |
| 55 added: crustal background (kernels, patterns, class fits) | O | `psha_chile8/model/crustal/figs/2026-11-16e/pattern_nn.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of T) |  |
| 55 added: crustal background (kernels, patterns, class fits) | P | `psha_chile8/model/crustal/figs/background_N5_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_paper.py` | drop (early NN pattern) |  |
| 55 added: crustal background (kernels, patterns, class fits) | Q | `psha_chile8/model/crustal/figs/background_N5_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_paper.py` | drop (early NN pattern) |  |
| 55 added: crustal background (kernels, patterns, class fits) | R | `psha_chile8/model/crustal/figs/kernel_loglik_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | keep (suggested: kernel calibration per class) | supplement |
| 55 added: crustal background (kernels, patterns, class fits) | S | `psha_chile8/model/crustal/figs/summary/01_background_pattern_gk.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: crustal rate pattern per class, GK) | paper |
| 55 added: crustal background (kernels, patterns, class fits) | T | `psha_chile8/model/crustal/figs/summary/01b_background_pattern_nn.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (NN pattern, V shows the pair) |  |
| 55 added: crustal background (kernels, patterns, class fits) | U | `psha_chile8/model/crustal/figs/summary/02_class_fits_vs_catalogue.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: crustal class fits against the catalogue; same as 27 X crustal row, keep one) | supplement |
| 55 added: crustal background (kernels, patterns, class fits) | V | `presentations/261116_psha8_results/figures/ssm_cr_pattern_gk_nn.png` | 2026-11-17 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: GK against NN pattern) | analysis |
| 55 added: crustal background (kernels, patterns, class fits) | W | `presentations/261116_psha8_results/figures/flt_mfd_classes.png` | 2026-11-20 | `script not found` | drop (deck crop of U with named events) |  |
| 55 added: crustal background (kernels, patterns, class fits) | X | `presentations/261116_psha8_results/figures/ssm_cr_background_nn.jpg` | 2026-11-20 | `presentations/261116_psha8_results/figs/crustal.py (by prefix ssm_cr_)` | drop (deck jpg of T) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | A | `psha_chile8/model/crustal/figs/arc_join_classmax_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (arc join with class Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | B | `psha_chile8/model/crustal/figs/arc_join_leonard_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (rerun of BN) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | C | `psha_chile8/model/crustal/figs/arc_test_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/arc.py` | drop (rerun of BO) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | D | `psha_chile8/model/crustal/figs/fault_share_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/join.py` | drop (rerun of BP) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | E | `psha_chile8/model/crustal/figs/mfd_A_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/join.py` | drop (rerun of BQ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | F | `psha_chile8/model/crustal/figs/mfd_A_cm_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | G | `psha_chile8/model/crustal/figs/mfd_B_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | H | `psha_chile8/model/crustal/figs/mfd_B_cm_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | I | `psha_chile8/model/crustal/figs/mfd_Bmm_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | J | `psha_chile8/model/crustal/figs/mfd_Bmm_cm_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | K | `presentations/261116_psha8_results/figures/flt_arc_test.png` | 2026-11-16 | `script not found` | drop (deck crop of BO) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | L | `presentations/261116_psha8_results/figures/flt_counts.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of BI) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | M | `presentations/261116_psha8_results/figures/flt_join_A.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of BG) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | N | `presentations/261116_psha8_results/figures/flt_moments.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of BJ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | O | `presentations/261116_psha8_results/figures/flt_near_share.png` | 2026-11-16 | `script not found` | drop (deck crop of BK) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | P | `presentations/261116_psha8_results/figures/flt_share_map.png` | 2026-11-16 | `script not found` | drop (deck crop of BL) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | Q | `presentations/261116_psha8_results/figures/flt_tradeoff.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of BH) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | R | `psha_chile8/model/crustal/figs/2026-11-16d/join_A.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (rerun of BG) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | S | `psha_chile8/model/crustal/figs/2026-11-16d/join_B.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix join_)` | drop (join of B and Bmm, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | T | `psha_chile8/model/crustal/figs/2026-11-16d/join_Bmm.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix join_)` | drop (join of B and Bmm, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | U | `psha_chile8/model/crustal/figs/2026-11-16e/check_counts.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check form of BI) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | V | `psha_chile8/model/crustal/figs/2026-11-16e/check_fault_share_map.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check form of BL) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | W | `psha_chile8/model/crustal/figs/2026-11-16e/check_moments.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check form of BJ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | X | `psha_chile8/model/crustal/figs/2026-11-16e/check_near_share.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check form of BK) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | Y | `psha_chile8/model/crustal/figs/2026-11-16e/check_tradeoff.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (check form of BH) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | Z | `psha_chile8/model/crustal/figs/2026-11-16e/join_A.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (rerun of BG) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AA | `psha_chile8/model/crustal/figs/2026-11-16e/join_B.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (join of B and Bmm, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AB | `psha_chile8/model/crustal/figs/2026-11-16e/join_Bmm.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (join of B and Bmm, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AC | `psha_chile8/model/crustal/figs/arc_join_classmax_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (arc join with class Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AD | `psha_chile8/model/crustal/figs/arc_join_classmax_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (arc join with class Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AE | `psha_chile8/model/crustal/figs/arc_join_classmax_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (arc join with class Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AF | `psha_chile8/model/crustal/figs/arc_join_leonard_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (rerun of BN) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AG | `psha_chile8/model/crustal/figs/arc_join_leonard_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (rerun of BN) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AH | `psha_chile8/model/crustal/figs/arc_join_leonard_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (rerun of BN) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AI | `psha_chile8/model/crustal/figs/arc_test_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py` | drop (rerun of BO) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AJ | `psha_chile8/model/crustal/figs/arc_test_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py` | drop (rerun of BO) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AK | `psha_chile8/model/crustal/figs/arc_test_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/arc.py` | drop (rerun of BO) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AL | `psha_chile8/model/crustal/figs/fault_share_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (rerun of BP) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AM | `psha_chile8/model/crustal/figs/fault_share_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (rerun of BP) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AN | `psha_chile8/model/crustal/figs/fault_share_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (rerun of BP) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AO | `psha_chile8/model/crustal/figs/mfd_A_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (rerun of BQ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AP | `psha_chile8/model/crustal/figs/mfd_A_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (rerun of BQ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AQ | `psha_chile8/model/crustal/figs/mfd_A_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (rerun of BQ) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AR | `psha_chile8/model/crustal/figs/mfd_A_cm_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AS | `psha_chile8/model/crustal/figs/mfd_A_cm_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AT | `psha_chile8/model/crustal/figs/mfd_A_cm_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AU | `psha_chile8/model/crustal/figs/mfd_B_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AV | `psha_chile8/model/crustal/figs/mfd_B_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AW | `psha_chile8/model/crustal/figs/mfd_B_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AX | `psha_chile8/model/crustal/figs/mfd_B_cm_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AY | `psha_chile8/model/crustal/figs/mfd_B_cm_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | AZ | `psha_chile8/model/crustal/figs/mfd_B_cm_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BA | `psha_chile8/model/crustal/figs/mfd_Bmm_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BB | `psha_chile8/model/crustal/figs/mfd_Bmm_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BC | `psha_chile8/model/crustal/figs/mfd_Bmm_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BD | `psha_chile8/model/crustal/figs/mfd_Bmm_cm_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BE | `psha_chile8/model/crustal/figs/mfd_Bmm_cm_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BF | `psha_chile8/model/crustal/figs/mfd_Bmm_cm_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BG | `psha_chile8/model/crustal/figs/summary/03_join_faults_background_A.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: faults, background and the join per class, with the LOFS multi-fault panel) | paper |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BH | `psha_chile8/model/crustal/figs/summary/07_count_tests_all_cases.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: count tests of every fault model, the trade-off) | supplement |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BI | `psha_chile8/model/crustal/figs/summary/08_counts_by_magnitude.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: counts by magnitude per class and model) | supplement |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BJ | `psha_chile8/model/crustal/figs/summary/09_moment_rates.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: moment rates per class and model) | analysis |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BK | `psha_chile8/model/crustal/figs/summary/10_near_fault_share.png` | 2026-11-16 | `script not found` | keep (suggested: near-fault share of Mw >= 6) | analysis |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BL | `psha_chile8/model/crustal/figs/summary/13_fault_share_map.png` | 2026-11-16 | `script not found` | keep (suggested: fault share map) | supplement |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BM | `psha_chile8/model/crustal/figs/arc_join_classmax_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | drop (arc join with class Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BN | `psha_chile8/model/crustal/figs/arc_join_leonard_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/arc.py (by prefix arc_join_)` | keep (suggested: arc join per database, Leonard Mmax) | analysis |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BO | `psha_chile8/model/crustal/figs/arc_test_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/arc.py` | keep (suggested: arc count test per database, the tree passes) | supplement |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BP | `psha_chile8/model/crustal/figs/fault_share_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_checks.py` | keep (suggested: fault share of N(>= 6) per cell, three databases) | analysis |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BQ | `psha_chile8/model/crustal/figs/mfd_A_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | keep (suggested: crustal MFDs with faults and background, database A) | supplement |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BR | `psha_chile8/model/crustal/figs/mfd_A_cm_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BS | `psha_chile8/model/crustal/figs/mfd_B_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BT | `psha_chile8/model/crustal/figs/mfd_B_cm_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BU | `psha_chile8/model/crustal/figs/mfd_Bmm_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 56 added: crustal faults in the model (MFDs, joins, arc test, shares, counts) | BV | `psha_chile8/model/crustal/figs/mfd_Bmm_cm_2026-11-18.png` | 2026-11-18 | `psha_chile8/model/crustal/figs_s3.py (by prefix mfd_)` | drop (other databases or class-max Mmax, sensitivity) |  |
| 57 added: multi-fault ruptures | A | `psha_chile8/model/crustal/figs/mf_A_arc_jump10_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_A_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | B | `psha_chile8/model/crustal/figs/mf_A_arc_jump15_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_A_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | C | `psha_chile8/model/crustal/figs/mf_A_arc_jump20_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_A_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | D | `psha_chile8/model/crustal/figs/mf_A_arc_jump5_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_A_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | E | `psha_chile8/model/crustal/figs/mf_A_arc_quick_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_A_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | F | `psha_chile8/model/crustal/figs/mf_B_arc_jump10_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | G | `psha_chile8/model/crustal/figs/mf_B_arc_jump5_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | H | `psha_chile8/model/crustal/figs/mf_Bmm_arc_jump10_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | I | `psha_chile8/model/crustal/figs/mf_Bmm_arc_jump15_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | J | `psha_chile8/model/crustal/figs/mf_Bmm_arc_jump5_2026-11-15.png` | 2026-11-15 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (quick estimate, 15 Nov) |  |
| 57 added: multi-fault ruptures | K | `presentations/261116_psha8_results/figures/flt_largest.png` | 2026-11-16 | `script not found` | drop (deck crop of AB) |  |
| 57 added: multi-fault ruptures | L | `presentations/261116_psha8_results/figures/flt_mf_sketch.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | keep | slide |
| 57 added: multi-fault ruptures | M | `presentations/261116_psha8_results/figures/flt_mf_study.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of AC) |  |
| 57 added: multi-fault ruptures | N | `presentations/261116_psha8_results/figures/flt_mf_zoom.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/mfzoom.py` | keep; redrawn: figures/out/quick_2026-11-24/57N_lofs_rupture_examples.png | slide |
| 57 added: multi-fault ruptures | O | `presentations/261116_psha8_results/figures/flt_strict_set.png` | 2026-11-16 | `script not found` | drop (deck crop of AA) |  |
| 57 added: multi-fault ruptures | P | `psha_chile8/model/crustal/figs/2026-11-16e/check_ruptures_j15.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | keep (suggested: rupture set, main traces and splays) | supplement |
| 57 added: multi-fault ruptures | Q | `psha_chile8/model/crustal/figs/2026-11-16e/check_splays_j15.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (splays only, in P) |  |
| 57 added: multi-fault ruptures | R | `psha_chile8/model/crustal/figs/2026-11-16e/check_strict_scenarios.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_checks.py` | drop (strict scenarios, in P) |  |
| 57 added: multi-fault ruptures | S | `psha_chile8/model/crustal/figs/2026-11-16e/mf_lofs_study_A.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | keep (suggested: LOFS study by jump and thickness, database A) | supplement |
| 57 added: multi-fault ruptures | T | `psha_chile8/model/crustal/figs/2026-11-16e/mf_lofs_study_B.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_lofs_study_)` | drop (database B) |  |
| 57 added: multi-fault ruptures | U | `psha_chile8/model/crustal/figs/2026-11-16e/mf_lofs_study_Bmm.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_lofs_study_)` | drop (database Bmm) |  |
| 57 added: multi-fault ruptures | V | `psha_chile8/model/crustal/figs/mf_A_lofs_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (older run of X) |  |
| 57 added: multi-fault ruptures | W | `psha_chile8/model/crustal/figs/mf_A_lofs_2026-11-16d.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | drop (older run of X) |  |
| 57 added: multi-fault ruptures | X | `psha_chile8/model/crustal/figs/mf_A_lofs_2026-11-16e.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py` | keep; redrawn: figures/out/quick_2026-11-24/57X_lofs_mfd_multifault_z20.png (20 km, single faults 10 km on top) | paper |
| 57 added: multi-fault ruptures | Y | `psha_chile8/model/crustal/figs/mf_B_lofs_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (database B) |  |
| 57 added: multi-fault ruptures | Z | `psha_chile8/model/crustal/figs/mf_Bmm_lofs_2026-11-16.png` | 2026-11-16 | `psha_chile8/model/crustal/figs_s3.py (by prefix mf_)` | drop (database Bmm) |  |
| 57 added: multi-fault ruptures | AA | `psha_chile8/model/crustal/figs/summary/04_multifault_rupture_set.png` | 2026-11-16 | `script not found` | keep (suggested: the rupture set summary) | analysis |
| 57 added: multi-fault ruptures | AB | `psha_chile8/model/crustal/figs/summary/05_largest_ruptures.png` | 2026-11-16 | `script not found` | keep (suggested: largest potential ruptures) | supplement |
| 57 added: multi-fault ruptures | AC | `psha_chile8/model/crustal/figs/summary/06_multifault_mfd_jump_thickness_A.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (summary form of S) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | A | `psha_chile8/model/inslab/figs/maps_weights.png` | 2026-11-15 | `psha_chile8/model/inslab/run.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | B | `psha_chile8/model/inslab/figs/maps_zone.png` | 2026-11-15 | `psha_chile8/model/inslab/run.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | C | `psha_chile8/model/inslab/figs/mfd_sources.png` | 2026-11-15 | `psha_chile8/model/inslab/figs_s2.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | D | `psha_chile8/model/inslab/figs/pattern_gk.png` | 2026-11-15 | `presentations/261116_psha8_results/figs/crustal.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | E | `psha_chile8/model/inslab/figs/pattern_nn.png` | 2026-11-15 | `presentations/261116_psha8_results/figs/crustal.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | F | `psha_chile8/model/inslab/figs/sections_sources.png` | 2026-11-15 | `psha_chile8/model/inslab/figs_s2.py` | drop (15 Nov version) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | G | `presentations/261116_psha8_results/figures/ssm_is_mfds.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of W) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | H | `presentations/261116_psha8_results/figures/ssm_is_pattern.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of AH) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | I | `psha_chile8/model/inslab/figs/2026-11-16/kernel_loglik.png` | 2026-11-16 | `psha_chile8/model/inslab/figs_s2.py` | keep (suggested: in-slab kernel calibration; T is the final) | supplement |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | J | `psha_chile8/model/inslab/figs/2026-11-16/maps_weights.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of U) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | K | `psha_chile8/model/inslab/figs/2026-11-16/maps_zone.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of V) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | L | `psha_chile8/model/inslab/figs/2026-11-16/mfd_sources.png` | 2026-11-16 | `psha_chile8/model/inslab/figs_s2.py` | drop (rerun of W) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | M | `psha_chile8/model/inslab/figs/2026-11-16/pattern_gk.png` | 2026-11-16 | `psha_chile8/model/inslab/figs_s2.py` | drop (rerun of AH) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | N | `psha_chile8/model/inslab/figs/2026-11-16/pattern_nn.png` | 2026-11-16 | `psha_chile8/model/inslab/figs_s2.py` | drop (rerun of AI) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | O | `psha_chile8/model/inslab/figs/2026-11-16/sections_sources.png` | 2026-11-16 | `psha_chile8/model/inslab/figs_s2.py` | drop (rerun of AJ) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | P | `psha_chile8/model/inslab/figs/2026-11-16c/maps_weights.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of U) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | Q | `psha_chile8/model/inslab/figs/2026-11-16c/maps_zone.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of V) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | R | `psha_chile8/model/inslab/figs/2026-11-16d/maps_weights.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of U) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | S | `psha_chile8/model/inslab/figs/2026-11-16d/maps_zone.png` | 2026-11-16 | `psha_chile8/model/inslab/figs.py` | drop (rerun of V) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | T | `psha_chile8/model/inslab/figs/2026-11-18/kernel_loglik.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | keep (suggested: in-slab kernel calibration; T is the final) | supplement |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | U | `psha_chile8/model/inslab/figs/2026-11-18/maps_weights.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | keep (suggested: layer weights per cell and the double-zone index) | supplement |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | V | `psha_chile8/model/inslab/figs/2026-11-18/maps_zone.png` | 2026-11-18 | `psha_chile8/model/inslab/figs.py` | keep (suggested: seismogenic zone and hypocentres against psha_chile7) | analysis |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | W | `psha_chile8/model/inslab/figs/2026-11-18/mfd_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | keep (suggested: in-slab sources against the catalogue; same content as 27 X in-slab row) | supplement |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | X | `psha_chile8/model/inslab/figs/2026-11-18/old_18b/kernel_loglik.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | Y | `psha_chile8/model/inslab/figs/2026-11-18/old_18b/mfd_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | Z | `psha_chile8/model/inslab/figs/2026-11-18/old_18b/pattern_gk.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AA | `psha_chile8/model/inslab/figs/2026-11-18/old_18b/pattern_nn.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AB | `psha_chile8/model/inslab/figs/2026-11-18/old_18b/sections_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AC | `psha_chile8/model/inslab/figs/2026-11-18/old_18d/kernel_loglik.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AD | `psha_chile8/model/inslab/figs/2026-11-18/old_18d/mfd_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AE | `psha_chile8/model/inslab/figs/2026-11-18/old_18d/pattern_gk.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AF | `psha_chile8/model/inslab/figs/2026-11-18/old_18d/pattern_nn.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AG | `psha_chile8/model/inslab/figs/2026-11-18/old_18d/sections_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | drop (old_18b, old_18d) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AH | `psha_chile8/model/inslab/figs/2026-11-18/pattern_gk.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | keep (suggested: in-slab rate pattern per class, GK) | paper |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AI | `psha_chile8/model/inslab/figs/2026-11-18/pattern_nn.png` | 2026-11-18 | `presentations/261116_psha8_results/figs/crustal.py` | drop (NN pattern) |  |
| 58 added: in-slab model (zones, weights, patterns, MFDs) | AJ | `psha_chile8/model/inslab/figs/2026-11-18/sections_sources.png` | 2026-11-18 | `psha_chile8/model/inslab/figs_s2.py` | keep (suggested: in-slab sources on the sections; with 37 AH, AI) | supplement |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | A | `presentations/261104_catalog_review/figures/ant_geometry.png` | 2026-11-04 | `script not found` | keep (suggested: Antarctic interface geometry; redraw in the house style) | analysis |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | B | `presentations/261116_psha8_results/figures/ssm_if_geometry.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of E) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | C | `presentations/261116_psha8_results/figures/ssm_if_mfds.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/crustal.py` | drop (deck crop of I) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | D | `psha_chile8/model/interface/figs/2026-11-18_before_sigma_counts/closure.png` | 2026-11-18 | `psha_chile8/model/interface/if_figs.py` | drop (before sigma counts) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | E | `psha_chile8/model/interface/figs/2026-11-18_before_sigma_counts/geometry.png` | 2026-11-18 | `psha_chile8/model/interface/if_figs.py` | drop (before sigma counts) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | F | `psha_chile8/model/interface/figs/2026-11-18_before_sigma_counts/mfds.png` | 2026-11-18 | `psha_chile8/model/interface/if_figs.py` | drop (before sigma counts) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | G | `psha_chile8/model/interface/figs/2026-11-18_before_sigma_counts/n8_branches.png` | 2026-11-18 | `psha_chile8/model/interface/if_figs.py` | drop (before sigma counts) |  |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | H | `psha_chile8/model/interface/figs/closure.png` | 2026-11-18 | `psha_chile8/model/interface/if_build.py` | keep (suggested: moment closure per unit and declustering) | supplement |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | I | `psha_chile8/model/interface/figs/mfds.png` | 2026-11-18 | `psha_chile8/model/interface/if_build.py` | keep (suggested: interface MFDs, seismic fit and the rate branches) | paper |
| 59 added: interface model (MFDs, closure, N8 branches, Antarctic) | J | `psha_chile8/model/interface/figs/n8_branches.png` | 2026-11-18 | `psha_chile8/model/interface/if_figs.py` | keep (suggested: N(>= 8) of every branch by factor) | supplement |
| 60 added: hazard curves, shares and comparisons | A | `presentations/261104_catalog_review/figures/curve_iquique.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck curve, superseded by Y-AB) |  |
| 60 added: hazard curves, shares and comparisons | B | `presentations/261104_catalog_review/figures/curve_iquique_old.jpg` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix curve_)` | drop (old jpg curve) |  |
| 60 added: hazard curves, shares and comparisons | C | `presentations/261104_catalog_review/figures/curve_pucon.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck curve, superseded by Y-AB) |  |
| 60 added: hazard curves, shares and comparisons | D | `presentations/261104_catalog_review/figures/curve_pucon_old.jpg` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix curve_)` | drop (old jpg curve) |  |
| 60 added: hazard curves, shares and comparisons | E | `presentations/261104_catalog_review/figures/curve_santiago_centro.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (review deck curve, superseded by Y-AB) |  |
| 60 added: hazard curves, shares and comparisons | F | `presentations/261104_catalog_review/figures/curve_santiago_old.jpg` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix curve_santiago_)` | drop (old jpg curve) |  |
| 60 added: hazard curves, shares and comparisons | G | `presentations/261104_catalog_review/figures/curves3.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/curves3.py` | drop (review deck, three curves; superseded by Y-AB) |  |
| 60 added: hazard curves, shares and comparisons | H | `presentations/261104_catalog_review/figures/fr_curves_grid_PGA.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix fr_curves_)` | keep (suggested: hazard curves per family, all cities; the compact form of Y-AB) | supplement |
| 60 added: hazard curves, shares and comparisons | I | `presentations/261104_catalog_review/figures/fr_epistemic.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix fr_)` | keep (suggested: epistemic band of the tree and which family carries it) | supplement |
| 60 added: hazard curves, shares and comparisons | J | `presentations/261104_catalog_review/figures/fr_shares_period.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix fr_)` | keep (suggested: family share by period and city) | supplement |
| 60 added: hazard curves, shares and comparisons | K | `presentations/261104_catalog_review/figures/fr_uhs_grid.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py (by prefix fr_)` | keep (suggested: UHS per city with the family contributions) | supplement |
| 60 added: hazard curves, shares and comparisons | L | `presentations/261104_catalog_review/figures/gf_crustal.png` | 2026-11-04 | `script not found` | keep (suggested: GMM medians against distance per family, scenario) | analysis |
| 60 added: hazard curves, shares and comparisons | M | `presentations/261104_catalog_review/figures/gf_interface.png` | 2026-11-04 | `script not found` | keep (suggested: GMM medians against distance per family, scenario) | analysis |
| 60 added: hazard curves, shares and comparisons | N | `presentations/261104_catalog_review/figures/gf_intraslab.png` | 2026-11-04 | `script not found` | keep (suggested: GMM medians against distance per family, scenario) | analysis |
| 60 added: hazard curves, shares and comparisons | O | `presentations/261104_catalog_review/figures/haz_absdiff.jpeg` | 2026-11-04 | `script not found` | drop (Istanbul fault effect jpg, in 63) |  |
| 60 added: hazard curves, shares and comparisons | P | `presentations/261104_catalog_review/figures/haz_comp_sara.jpg` | 2026-11-04 | `script not found` | keep (suggested: PGA 475 against SARA / GEM) | slide |
| 60 added: hazard curves, shares and comparisons | Q | `presentations/261104_catalog_review/figures/haz_faults.jpeg` | 2026-11-04 | `script not found` | keep (suggested: PGA 475 map with faults, Istanbul render; redraw from the psha9 run) | slide |
| 60 added: hazard curves, shares and comparisons | R | `presentations/261104_catalog_review/figures/haz_nofaults.jpeg` | 2026-11-04 | `script not found` | drop (same without faults) |  |
| 60 added: hazard curves, shares and comparisons | S | `presentations/261104_catalog_review/figures/hazard_rs.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/curves3.py (by prefix hazard_)` | drop (Istanbul rate-and-state hazard, in 63) |  |
| 60 added: hazard curves, shares and comparisons | T | `presentations/261104_catalog_review/figures/pucon_PGA.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/crop.py` | drop (Istanbul BEM curves, in 63) |  |
| 60 added: hazard curves, shares and comparisons | U | `presentations/261104_catalog_review/figures/puerto_aysen_PGA.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/shares.py (by prefix puerto_)` | drop (Istanbul BEM curves, in 63) |  |
| 60 added: hazard curves, shares and comparisons | V | `presentations/261104_catalog_review/figures/shares.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/shares.py` | drop (older form of AC) |  |
| 60 added: hazard curves, shares and comparisons | W | `presentations/261116_psha8_results/figures/fig_haz_ours.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/gm.py` | keep (suggested: PGA 475 per city against the old model, the one-figure summary) | paper |
| 60 added: hazard curves, shares and comparisons | X | `presentations/261116_psha8_results/figures/haz_contribution.png` | 2026-11-16 | `script not found` | keep (suggested: family share per city with PGA 475) | paper |
| 60 added: hazard curves, shares and comparisons | Y | `presentations/261116_psha8_results/figures/haz_curve_Concepcion.png` | 2026-11-16 | `script not found` | keep (suggested: hazard curve per family with tornado range; four cities) | slide |
| 60 added: hazard curves, shares and comparisons | Z | `presentations/261116_psha8_results/figures/haz_curve_Iquique.png` | 2026-11-16 | `script not found` | keep (suggested: hazard curve per family with tornado range; four cities) | slide |
| 60 added: hazard curves, shares and comparisons | AA | `presentations/261116_psha8_results/figures/haz_curve_Puerto_Aysen.png` | 2026-11-16 | `script not found` | keep (suggested: hazard curve per family with tornado range; four cities) | slide |
| 60 added: hazard curves, shares and comparisons | AB | `presentations/261116_psha8_results/figures/haz_curve_Santiago_centro.png` | 2026-11-16 | `script not found` | keep (suggested: hazard curve per family with tornado range; four cities) | slide |
| 60 added: hazard curves, shares and comparisons | AC | `presentations/261116_psha8_results/figures/haz_shares.png` | 2026-11-16 | `script not found` | drop (same as X as vertical bars) |  |
| 60 added: hazard curves, shares and comparisons | AD | `presentations/261116_psha8_results/figures/haz_steps.png` | 2026-11-16 | `presentations/261116_psha8_results/figs/hazard.py` | keep (suggested: old model, new sources, new GMMs: the steps) | supplement |
| 61 added: tornado | A | `presentations/261104_catalog_review/figures/tornado_cities_1.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_cities_)` | drop (first tornado layout) |  |
| 61 added: tornado | B | `presentations/261104_catalog_review/figures/tornado_cities_2.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_cities_)` | drop (first tornado layout) |  |
| 61 added: tornado | C | `presentations/261104_catalog_review/figures/tornado_concepcion.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_)` | drop (review deck, superseded by Y-AC) |  |
| 61 added: tornado | D | `presentations/261104_catalog_review/figures/tornado_overview.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_)` | drop (review deck heat map, superseded by X) |  |
| 61 added: tornado | E | `presentations/261104_catalog_review/figures/tornado_puerto_aysen.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_)` | drop (review deck, superseded by Y-AC) |  |
| 61 added: tornado | F | `presentations/261104_catalog_review/figures/tornado_santiago_centro.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_)` | drop (review deck, superseded by Y-AC) |  |
| 61 added: tornado | G | `presentations/261104_catalog_review/figures/tornado_tree_overview.png` | 2026-11-04 | `presentations/261104_catalog_review/figs/tornado_cities.py (by prefix tornado_)` | drop (review deck heat map, superseded by X) |  |
| 61 added: tornado | H | `psha_chile8/explore/X1/figs/t4_tornado.png` | 2026-11-10 | `psha_chile8/explore/X1/x1_stats.py` | drop (X1 upstream tornado on 17g) |  |
| 61 added: tornado | I | `psha_chile8/explore/B9/figs/tornado_N7.png` | 2026-11-14 | `psha_chile8/explore/B9/b9_7_figs.py` | drop (B9 tornado, superseded) |  |
| 61 added: tornado | J | `presentations/261116_psha8_results/figures/haz_full_Antofagasta.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | K | `presentations/261116_psha8_results/figures/haz_full_Calama.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | L | `presentations/261116_psha8_results/figures/haz_full_Concepcion.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | M | `presentations/261116_psha8_results/figures/haz_full_Copiapo.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | N | `presentations/261116_psha8_results/figures/haz_full_Hornopiren.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | O | `presentations/261116_psha8_results/figures/haz_full_Iquique.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | P | `presentations/261116_psha8_results/figures/haz_full_La_Serena.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | Q | `presentations/261116_psha8_results/figures/haz_full_Pucon.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | R | `presentations/261116_psha8_results/figures/haz_full_Puerto_Aysen.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | S | `presentations/261116_psha8_results/figures/haz_full_Puerto_Montt.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | T | `presentations/261116_psha8_results/figures/haz_full_Puerto_Williams.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | U | `presentations/261116_psha8_results/figures/haz_full_Santiago_Penalolen.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | V | `presentations/261116_psha8_results/figures/haz_full_Santiago_centro.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | W | `presentations/261116_psha8_results/figures/haz_full_Valparaiso.png` | 2026-11-16 | `script not found` | keep (suggested: full tornado per city; the agreed layout, FIGURE_STYLE_tornado) | supplement |
| 61 added: tornado | X | `presentations/261116_psha8_results/figures/haz_matrix.png` | 2026-11-16 | `script not found` | keep (suggested: largest change per branch axis and city, the heat map) | paper |
| 61 added: tornado | Y | `presentations/261116_psha8_results/figures/haz_tor_Concepcion.png` | 2026-11-16 | `script not found` | keep (suggested: compact tornado per city, four cities) | slide |
| 61 added: tornado | Z | `presentations/261116_psha8_results/figures/haz_tor_Iquique.png` | 2026-11-16 | `script not found` | keep (suggested: compact tornado per city, four cities) | slide |
| 61 added: tornado | AA | `presentations/261116_psha8_results/figures/haz_tor_Puerto_Aysen.png` | 2026-11-16 | `script not found` | keep (suggested: compact tornado per city, four cities) | slide |
| 61 added: tornado | AB | `presentations/261116_psha8_results/figures/haz_tor_Santiago_centro.png` | 2026-11-16 | `script not found` | keep (suggested: compact tornado per city, four cities) | slide |
| 61 added: tornado | AC | `presentations/261116_psha8_results/figures/haz_tornado_iquique.png` | 2026-11-16 | `script not found` | drop (same as Z) |  |
| 62 added: logic tree | A | `presentations/261104_catalog_review/figures/gfz_p37_crop.png` | 2026-11-04 | `script not found` | drop (Istanbul tree, superseded) |  |
| 62 added: logic tree | B | `presentations/261116_psha8_results/figures/logictree.png` | 2026-11-17 | `presentations/261116_psha8_results/figs/logictree.py` | keep (suggested: the logic tree; redraw with the psha9 tree) | paper, slide |
| 63 added: tectonic setting and other context | A | `presentations/261104_catalog_review/figures/spatial.png` | 2026-11-04 | `psha_chile8/hazard/jobs.py` | keep (rate-and-state spatial, Istanbul) | slide |
| 63 added: tectonic setting and other context | B | `presentations/261104_catalog_review/figures/tect_faults_slab.jpg` | 2026-11-04 | `script not found` | keep (suggested: tectonic setting, faults and slab) | slide |
| 63 added: tectonic setting and other context | C | `presentations/261104_catalog_review/figures/tect_subduction_block.png` | 2026-11-04 | `script not found` | drop (textbook block diagram) |  |
| 63 added: tectonic setting and other context | D | `presentations/261104_catalog_review/figures/tect_topo_convergence.jpg` | 2026-11-04 | `script not found` | drop (same as B without faults) |  |
| 63 added: tectonic setting and other context | E | `presentations/261104_catalog_review/figures/temporal.png` | 2026-11-04 | `psha_chile9/trials/refs/merge_refs.py` | keep (suggested: rate-and-state temporal, with A) | slide |

## Not tiled

| files | why |
|---|---|
| `presentations/261104_catalog_review/check/p-001…p-102.png` | 102 slide renders of the 4 Nov deck, not figures |
| `presentations/261104_catalog_review/figures/gfz_p*.png` | slide renders of an older deck (gfz_p37_crop kept under logic tree) |
| `psha_chile9/trials/calibration/cases/*.png` | 40 single-case plots of the calibration trial |
| `psha_chile8/model/crustal/figs/*/scenarios_j*/*.png` | 196 per-scenario rupture pictures |
| `psha_chile9/trials/depth_error/nonlinloc/{nll_src,tomo}/**` | NonLinLoc source tree and the CSN tomography package (documentation and sample images) |
| `*/logo_gfz.png, *.pdf` | logos; PDF twins of PNG files and the decks' pres.pdf (faults_labeled.pdf has no PNG) |
| `sections sets (14 files each)` | one section (30.30° S) stands for each set of 14 under 'sections by class' |
| `presentations/261124_psha9_catalog_gmm/figures/` | not in the brief's list; copies (24 Nov) of psha_chile9 run and trial figures under new names |
