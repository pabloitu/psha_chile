"""Figure audit (brief FIG_02, part A): every existing version of each figure topic on one page, newest on the right.

Draws nothing new. Reads the image files listed in TOPICS (globs relative to the repository root), finds the script
that made each one (manifest rows first, then a word match of the file stem in the plotting code), and writes
figures/out/AUDIT.pdf (page number = topic number) and figures/out/AUDIT.md (the same list as a table with an empty
column for Pablo's pick). Usage: python figures/audit.py (conda psha9, from psha_chile9).
"""
import datetime as dt
import glob
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/data/PyCharmProjects/psha_chile")
P8, P9 = ROOT / "psha_chile8", ROOT / "psha_chile9"
D16 = "presentations/261116_psha8_results/figures"
D04 = "presentations/261104_catalog_review/figures"
F01 = "psha_chile9/figures/out/_fig01"
R06, R09 = "psha_chile9/runs/stats/stats-06/figs", "psha_chile9/runs/stats/stats-09/figs"
C17, C04 = "psha_chile9/runs/catalog/cat-17/figs", "psha_chile9/runs/catalog/cat-04/figs"
T = "psha_chile9/trials"
FITS = "psha_chile8/fits/figs"
INS = "psha_chile8/model/inslab/figs"
CRU = "psha_chile8/model/crustal/figs"
OUT = P9 / "figures/out"
SEC = "section_30.30S.png"  # one section stands for a set of 14 (16.30-38.00 S)


def quick(name):
    return [f"{T}/arc_trial/stats/figs/{name}", f"{T}/stats04/quick/figs/{name}", f"{T}/stats06_geodetic/quick/figs/{name}"]


def stats(name):
    return [f"{R06}/{name}", f"{R09}/{name}", f"{F01}/stats/{name}"] + quick(name)


# topic -> globs, in the order of the brief; extra topics at the end
TOPICS = [
    ("class map", ["psha_chile8/catalog/FIGURES/maps/classes_m*.png", f"{D16}/cat_classes_map.jpg", f"{D16}/fig_classes.png",
                   f"{D04}/catalog_classified.jpg", f"{D04}/cls_K*.png", f"{D04}/cat_map_decisions*.png", f"{C17}/class_map.png",
                   f"{F01}/catalog/classes_m*.png", f"{F01}/catalog/class_bands.png"]),
    ("class map per family", ["psha_chile8/catalog/FIGURES/classes/maps.png", f"{F01}/catalog/class_maps.png"]),
    ("mechanisms map", ["psha_chile8/catalog/FIGURES/maps/mechanisms_utm.png", f"{D16}/cat_mechanisms.jpg", f"{D04}/cat_map_m7.png",
                        f"{F01}/catalog/mechanisms.png"]),
    ("epicentres by depth", ["psha_chile8/catalog/FIGURES/maps/positions_m*.png", f"{C04}/map_mw.png", f"{T}/catalog_port/dev/figs/map_mw.png",
                             f"{F01}/catalog/positions_m*.png"]),
    ("source catalogues (maps)", ["psha_chile8/catalog/FIGURES/sources/sources_maps.png", f"{D16}/cat_sources_maps.jpg", f"{F01}/catalog/sources_maps.png"]),
    ("source catalogues (time)", ["psha_chile8/catalog/FIGURES/sources/sources_time.png", f"{D16}/cat_sources_time.png", f"{D04}/large_events.png",
                                  f"{D04}/cat_large_events.png", f"{D04}/mag_M3_source_mix.png", f"{F01}/catalog/sources_time.png"]),
    ("catalogue rules", ["psha_chile8/catalog/FIGURES/rules/catalog_rules.png", f"{D16}/fig_rules.png", f"{D04}/cat_pipeline.png",
                         f"{F01}/catalog/catalog_rules*.png"]),
    ("conversions to Mw", ["psha_chile8/catalog/FIGURES/magnitudes/relations.png", "psha_chile8/catalog/FIGURES/magnitudes/relations_others.png",
                           "psha_chile8/catalog/FIGURES/magnitudes/compare_relations.png", f"{D16}/fig_conv.png", f"{D04}/mag_A1_same_event_consistency.png",
                           f"{D04}/mag_A2_corrections.png", f"{D04}/mag_A4_relations_vs_cabello.png", "psha_chile8/explore/X2/figs/x2_relations.png",
                           "psha_chile8/explore/X1/figs/t3_pairs_fits.png", "psha_chile8/explore/X1/figs/t3_dmw_variants.png",
                           f"{C04}/mw_relations.png", f"{T}/catalog_port/dev/figs/mw_relations.png", f"{T}/reference/*.png",
                           f"{F01}/catalog/mw_relations.png", f"{F01}/catalog/mw_conversions.png", f"{F01}/catalog/abe_pairs.png"]),
    ("b against the fit floor (ours, Cabello, Candia)", ["psha_chile8/catalog/FIGURES/magnitudes/test1_b_floor.png",
                                                         "psha_chile8/catalog/FIGURES/magnitudes/test7_comparison.png", f"{D16}/fig_bstab.png",
                                                         f"{D16}/mag_b_floor.png", f"{D04}/mag_A6_b_floor_before_after.png",
                                                         "psha_chile8/explore/X1/figs/t4_b_vs_floor.png", "psha_chile8/explore/X2/figs/x2_b_vs_floor.png",
                                                         f"{F01}/catalog/mw_b_floor.png"]),
    ("residuals against depth and size", ["psha_chile8/catalog/FIGURES/magnitudes/residual_*.png", "psha_chile8/catalog/FIGURES/magnitudes/compare_residual_*.png",
                                          f"{D16}/mag_compare_residual.png", f"{D16}/mag_residual_converted.png", "psha_chile8/explore/X1/figs/t3_residuals_time.png",
                                          f"{F01}/catalog/mw_residual_depth.png"]),
    ("their Mw minus ours", [f"{D16}/fig_mw.png", f"{D04}/mag_A5_change_per_event.png", "psha_chile8/explore/X2/figs/x2_consistency.png",
                             "psha_chile8/explore/X1/figs/t3_mww_vs_gcmt.png", "psha_chile8/explore/X1/figs/t3_type_year_raster.png"]),
    ("synthetic regression test", ["psha_chile8/catalog/FIGURES/magnitudes/test9_synthetic.png", f"{D04}/mag_A3_synthetic_selection.png",
                                   f"{F01}/catalog/mw_synthetic.png"]),
    ("acceptance tests", [f"{C04}/mw_acceptance.png", f"{C04}/mw_converted_vs_regional.png", f"{T}/catalog_port/dev/figs/mw_acceptance.png",
                          f"{T}/catalog_port/dev/figs/mw_converted_vs_regional.png", "psha_chile8/explore/X1/figs/t3_checks.png",
                          "psha_chile8/explore/X1/figs/t3_fmd_variants.png", f"{F01}/catalog/mw_acceptance.png", f"{F01}/catalog/mw_converted_vs_regional.png"]),
    ("CSN outliers", [f"{C04}/mw_csn_outliers.png", f"{T}/catalog_port/dev/figs/mw_csn_outliers.png"]),
    ("interface band", ["psha_chile8/catalog/FIGURES/classes/band.png", f"{T}/band_width/band_width.png", f"{T}/calibration/fig_width.png",
                        f"{T}/calibration/fig_fade.png", f"{C17}/class_band.png", f"{C17}/class_depth.png", f"{F01}/catalog/class_band.png",
                        f"{F01}/catalog/class_depth.png"]),
    ("sections by class", ["psha_chile8/catalog/FIGURES/classes/sections.png", "psha_chile8/explore/X1/figs/t2_sections.png", f"{D04}/sec_*.png",
                           f"{T}/data_classify/t1/sections/{SEC}", f"{T}/data_classify/t2/sections/{SEC}", f"{T}/data_classify/t3/sections/{SEC}",
                           f"{T}/sections_topo/cat-16_check/figs/sections/{SEC}", f"{T}/sections_topo/sections_topo_*.png", f"{C17}/sections/{SEC}",
                           f"{F01}/catalog/figs/sections/{SEC}"]),
    ("depth sources and depth errors", [f"{D16}/fig_depth.png", f"{D04}/cat_depth_*.png", "psha_chile8/explore/X1/figs/t2_depth_spikes.png",
                                        "psha_chile8/explore/X1/figs/t2_dz_vs_lat.png", "psha_chile8/explore/X1/figs/t2_potin_vs_ehb_maps.png",
                                        "psha_chile8/explore/X3/figs/x3_potin_ehb_depth.png", "psha_chile8/explore/X3/figs/x3_diff_by_depth.png",
                                        "psha_chile8/explore/X3/figs/x3_gccel_map.png", f"{T}/depth_error/*.png", f"{T}/depth_error/nonlinloc/fig_note.png"]),
    ("magnitude errors", [f"{D16}/fig_sigma.png", "psha_chile8/explore/B9/figs/magerr_weight.png", "psha_chile8/explore/B9/figs/weights_and_error_correction.png",
                          "psha_chile8/explore/X1/figs/t3_tc_sigma.png"]),
    ("calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares)", ["psha_chile8/explore/X4/figs/x4_rule_choice.png",
                                                                                "psha_chile8/explore/X4/figs/x4b_variants.png",
                                                                                "psha_chile8/explore/X3/figs/x3_variant_scores.png",
                                                                                f"{T}/calibration/fig_why15.png", f"{T}/calibration/fig_end60.png",
                                                                                f"{T}/calibration/fig_mech.png", f"{T}/calibration/fig_nodepth.png",
                                                                                f"{T}/calibration/fig_outliers.png", f"{T}/calibration/withheld.png",
                                                                                f"{T}/method_review/fig_review.png", f"{C17}/class_shares.png",
                                                                                f"{F01}/catalog/class_shares.png"]),
    ("class sensitivity", ["psha_chile8/catalog/FIGURES/classes/sensitivity.png", "psha_chile8/explore/X1/figs/t2_class_changes.png",
                           "psha_chile8/explore/X4/figs/x4b_maps.png", "psha_chile8/explore/X4/figs/x4b_sections.png", f"{T}/q74/q74_cat-03.png"]),
    ("Jujuy nest", ["psha_chile8/catalog/FIGURES/classes/nest.png", f"{T}/stats03/figs/np_jujuy_nest.png"]),
    ("Liquiñe–Ofqui events", ["psha_chile8/catalog/FIGURES/classes/lofs_*.png", f"{D16}/flt_lofs_*.png", f"{CRU}/2026-11-16e/check_lofs_map.png"]),
    ("Mc(t)", ["psha_chile8/fits/FIGURES/completeness/mc_time.png", f"{FITS}/2026-11-18/mc_time.png", f"{D16}/fig_completeness.png", f"{D16}/fit_mc_time.png",
               f"{D04}/mc_windows.png", f"{D04}/v3_C1_real_mc_by_period_raw.png", f"{D04}/mag_A7_rates_per_period.png",
               "psha_chile8/explore/B9/figs/mc_from_40.png", "psha_chile8/explore/B9/figs/b_per_period.png"] + stats("mc_time.png")),
    ("historical completeness", ["psha_chile8/fits/FIGURES/completeness/historical.png", f"{FITS}/2026-11-18/historical.png", f"{D16}/fit_historical.png",
                                 "psha_chile8/explore/B9/figs/historical_tables_rates.png", "psha_chile8/explore/B9/figs/cumulative_large_events.png"]
     + stats("historical.png")),
    ("Mc maps", ["psha_chile8/fits/FIGURES/completeness/mc_maps.png", f"{D16}/fig_mcmap.png", f"{D04}/v3_C6_real_zones_raw.png",
                 "psha_chile8/explore/B9/figs/mc_maps.png", "psha_chile8/explore/B9/figs/mc_all_map_*.png"] + stats("mc_maps.png")),
    ("completeness table", ["psha_chile8/explore/B9/figs/auto_table.png", "psha_chile8/explore/B9/figs/magnitude_time_tables.png",
                            "psha_chile8/explore/B9/figs/tables_one_window_or_mixed.png", "psha_chile8/explore/B9/figs/refit_single_table.png",
                            "psha_chile8/explore/X1/figs/t1_*.png", f"{F01}/stats/completeness_table.png"]),
    ("FMD per class", ["psha_chile8/fits/FIGURES/fits/fmd_classes.png", f"{FITS}/fmd_classes.png", f"{FITS}/*/fmd_classes.png", f"{D16}/fig_fmd_classes.png",
                       f"{D16}/fit_fmd_classes.png", f"{D16}/fit_classes.png", f"{D16}/old_is_fmd.png", f"{D04}/fmd.png", f"{D04}/is_fmd.png", f"{D04}/cr_fmd.png",
                       f"{D04}/mfd_shapes.png", "psha_chile8/explore/B9/figs/frequency_magnitude_classes.png", "psha_chile8/explore/X2/figs/x2_fmd.png",
                       f"{T}/stats_a_e/a_fmd.png", f"{T}/arc_trial/fmd_classes_*.png"] + stats("fmd_classes.png")),
    ("FMD interface segments", ["psha_chile8/fits/FIGURES/fits/fmd_interface_segments.png", f"{FITS}/fmd_interface_segments.png",
                                f"{FITS}/*/fmd_interface_segments.png", f"{D16}/fit_if_segments.png", f"{D16}/old_if_fmd.png", f"{D04}/if_fmd.png",
                                f"{D04}/v3_C5_interface.png", "psha_chile8/explore/B9/figs/frequency_magnitude_segments.png"]
     + stats("fmd_interface_segments.png")),
    ("declustered fits", ["psha_chile8/fits/FIGURES/declustering/*.png", f"{FITS}/declustered_*.png", f"{FITS}/*/declustered_*.png",
                          f"{FITS}/2026-11-18/interface_*_declustered.png", f"{D16}/fig_decluster.png", f"{D16}/fit_if_declustered.png",
                          "psha_chile8/explore/B9/figs/declustering.png"] + stats("declustered_fmd.png")),
    ("declustering scores", ["psha_chile8/explore/B9/figs/nearest_neighbour.png", "psha_chile8/explore/B9/figs/cumulative_counts_*.png"]
     + stats("declustered_scores.png")),
    ("fits against Cabello and Candia", [f"{D16}/fig_fmd.png", f"{D04}/mfd_before_after.png"]),
    ("large-event check", [f"{FITS}/large_event_check.png", f"{FITS}/*/large_event_check.png", f"{D16}/fig_large.png", f"{D16}/fig_large_ours.png",
                           f"{D16}/fit_large.png", f"{D16}/fig_test3.png", "psha_chile8/explore/B9/figs/large_event_check_M*.png",
                           "psha_chile8/explore/B9/figs/large_events_per_era.png", "psha_chile8/explore/X1/figs/t4_large_events.png",
                           "psha_chile8/explore/X1/figs/t6_censoring_m9.png", "psha_chile8/explore/X2/figs/x2_large_events.png"]
     + stats("large_event_check.png")),
    ("b against floor per unit", [f"{FITS}/b_floor.png", f"{FITS}/*/b_floor.png", f"{D04}/v3_C5_real_b_floor.png", f"{D04}/if_bfloor.png",
                                  "psha_chile8/explore/B9/figs/b_against_floor_*.png", f"{T}/stats04/a_bseg.png", f"{T}/crustal_b/*.png"]
     + stats("b_floor.png")),
    ("weight-1", stats("weight1.png")),
    ("pads", [f"{D16}/flt_pads.png", f"{CRU}/summary/11_mmax_pad_rows.png", f"{CRU}/2026-11-16e/check_mmax_pads.png"] + stats("pad.png")),
    ("ternary and nodal planes", ["psha_chile8/model/mechanisms/figs/*.png", "psha_chile8/explore/X5/figs/*.png", f"{T}/stats03/figs/*.png",
                                  f"{T}/stats03/a*/figs/ternary.png", f"{T}/stats03/run-a/figs/ternary.png", f"{T}/stats04/c_*.png",
                                  f"{F01}/stats/npd_balls.png"] + stats("ternary.png")),
    ("in-slab depth slices and sections", [f"{INS}/bench_depths.png", f"{INS}/hist_d_lat.png", f"{INS}/*/hist_d_lat.png", f"{INS}/sections_cells.png",
                                           f"{INS}/*/sections_cells.png", f"{INS}/sections_events.png", f"{INS}/*/sections_events.png",
                                           f"{INS}/*/sections_layers*.png", f"{INS}/*/maps_onelayer.png", f"{D16}/ssm_is_sections.png", f"{D04}/is_depths.png",
                                           f"{D04}/is_maps.png", "psha_chile8/explore/X1/figs/t5_*.png", "psha_chile8/explore/X1/figs/t6_two_plane_exclusions.png",
                                           "psha_chile8/explore/X1/figs/t6_potin_flat_slab.png", f"{T}/stats03/run-a/figs/depth_*.png",
                                           f"{R06}/depth_vs_psha8.png", f"{R09}/depth_vs_psha8.png", f"{T}/stats06_geodetic/quick/figs/depth_vs_psha8.png"]
     + stats("depth_slices.png")),
    ("crustal cells", [f"{T}/stats03/run-a/figs/crustal_cells.png"] + stats("crustal_cells.png")),
    ("areas overview", ["psha_chile9/runs/data/data-09/figs/overview.png", "psha_chile9/runs/data/data-09/figs/areas_vs_psha8.png",
                        "psha_chile9/runs/data/data-09/figs/zoom_45_47S.png", f"{T}/data_choices/a*_northern_end.png", f"{T}/data_choices/arc_*.png",
                        f"{T}/data_choices/b03_arc_backarc.png", f"{T}/data_choices/backarc_join.png", f"{T}/data_choices/d_scotia_antarctic.png",
                        f"{FITS}/arc_2026-11-16.png", f"{FITS}/*arc_regions_2026-11-16f.png", f"{FITS}/forearc_2026-11-16.png", f"{D16}/flt_arc_regions.png",
                        f"{F01}/data/overview.png"]),
    ("crustal classes", ["psha_chile9/runs/data/data-09/figs/crustal_classes.png", f"{T}/data_classify/t*/data/figs/crustal_classes.png",
                         f"{T}/data_choices/c_crustal_classes.png", f"{D04}/cr_maps.png", f"{F01}/data/crustal_classes.png"]),
    ("segments map", [f"{D16}/fig_segments.png", f"{D04}/if_geometry_*.png", f"{D04}/seg_effect.png", "psha_chile8/model/interface/figs/geometry.png",
                      f"{T}/segment_limits/*.png", f"{T}/segments_23/*.png", f"{T}/stats06_geodetic/segments_map.png", f"{F01}/data/segments_map.png"]),
    ("moment ratio", [f"{T}/stats06_geodetic/deficit_sawtooth.png", f"{T}/stats06_geodetic/item_b_margin_segments.png",
                      f"{T}/stats06_geodetic/quick/figs/moment_ratio.png", f"{R09}/moment_ratio.png", f"{F01}/stats/moment_ratio.png"]),
    ("rule H", [f"{T}/stats06_geodetic/gem_mfd_chi08.png", f"{T}/stats06_geodetic/quick/figs/geodetic_*.png", f"{R09}/geodetic_*.png"]),
    ("record check Mw ≥ 8.5", [f"{T}/stats06_geodetic/gem_record.png", f"{T}/stats06_geodetic/record_m85.png"]),
    ("GMM data", ["psha_chile8/gmm/figures/data.png", f"{D16}/fig_gm_data.png"]),
    ("GMM residuals", ["psha_chile8/gmm/figures/resid_example.png", "psha_chile8/gmm/figures/trends_*.png", "psha_chile8/gmm/figures/z_*.png",
                       "psha_chile8/gmm/figures/tau_phi.png", f"{D16}/fig_gm_resid.png"]),
    ("GMM ranking", ["psha_chile8/gmm/figures/scores.png", "psha_chile8/gmm/figures/summary_ranking.png", f"{D16}/fig_gm_llh.png"]),
    ("GMM bias", ["psha_chile8/gmm/figures/summary_bias.png", f"{D16}/fig_gm_bias.png"]),
    ("GMM large events", ["psha_chile8/gmm/figures/summary_large.png"]),
    ("GMM sets", ["psha_chile8/gmm/figures/summary_sets.png", f"{D16}/fig_gm_sets.png", f"{D16}/haz_gmm_sets.png"]),
    # added: figures that fit no topic of the brief
    ("added: comparison with psha_chile8 17g", [f"{C04}/compare_17g_*.png", f"{T}/catalog_port/dev/figs/compare_17g_counts.png",
                                                f"{T}/compare/compare_17g_m7_changed_cat-02.png", f"{C17}/compare_17g_classes.png",
                                                f"{D04}/cat_counts_old_new.png", f"{D04}/cat_moves.png"]),
    ("added: basemap and outline", [f"{T}/basemap/*.png", f"{T}/data_basemap/*.png", f"{T}/data_outline/bcn_vs_ne.png"]),
    ("added: fitting methods and stationarity", [f"{FITS}/methods.png", f"{FITS}/*/methods.png", f"{FITS}/synthetic_methods.png", f"{FITS}/*/synthetic_methods.png",
                                                 "psha_chile8/explore/B9/figs/stationarity.png", "psha_chile8/explore/B9/figs/regions_band_ratio.png",
                                                 f"{D04}/v3_C4_real_forest_n6.png", f"{T}/stats_a_e/a_compare.png", f"{T}/stats_a_e/b_inslab.png",
                                                 f"{T}/stats_a_e/d_likelihood.png", f"{T}/stats_a_e/e_hg.png", f"{T}/stats04/d_moves.png"]),
    ("added: crustal faults (databases, MASCSN, Fagnano)", ["psha_chile8/model/faults/figs/*.png", "psha_chile8/model/faults/figs/*/*.png", f"{D16}/flt_A_B.png",
                                                            f"{D16}/flt_faults_A.jpg", f"{D16}/flt_gem_chaf.png", f"{D16}/flt_mascsn_slip.png", f"{D16}/fig_mascsn.png",
                                                            f"{D16}/flt_fagnano.png", f"{D16}/flt_fagnano_row.png", f"{CRU}/summary/12_fagnano_row.png",
                                                            f"{CRU}/*/mf_fagnano.png", f"{D04}/faults_maldonado_mmax.png", f"{D04}/fault_orientation_schematic.png",
                                                            f"{D04}/cr_cap_*.png", f"{D04}/bem_*.png", f"{D04}/original_sliprates.png"]),
    ("added: crustal background (kernels, patterns, class fits)", [f"{CRU}/background_N5_*.png", f"{CRU}/kernel_*.png", f"{CRU}/*/kernel_loglik.png",
                                                                   f"{CRU}/*/pattern_*.png", f"{CRU}/*/grid_events.png", f"{CRU}/*/mfd_classes.png",
                                                                   f"{CRU}/summary/01*_background_pattern_*.png", f"{CRU}/summary/02_class_fits_vs_catalogue.png",
                                                                   f"{D16}/ssm_cr_*.png", f"{D16}/ssm_cr_background_nn.jpg", f"{D16}/fig_crustal_fits.png",
                                                                   f"{D16}/flt_mfd_classes.png"]),
    ("added: crustal faults in the model (MFDs, joins, arc test, shares, counts)", [f"{CRU}/mfd_*.png", f"{CRU}/arc_join_*.png", f"{CRU}/arc_test_*.png",
                                                                                     f"{CRU}/fault_share_*.png", f"{CRU}/*/join_*.png", f"{CRU}/*/check_counts.png",
                                                                                     f"{CRU}/*/check_fault_share_map.png", f"{CRU}/*/check_moments.png",
                                                                                     f"{CRU}/*/check_near_share.png", f"{CRU}/*/check_tradeoff.png",
                                                                                     f"{CRU}/summary/03_*.png", f"{CRU}/summary/07_*.png", f"{CRU}/summary/08_*.png",
                                                                                     f"{CRU}/summary/09_*.png", f"{CRU}/summary/10_*.png", f"{CRU}/summary/13_*.png",
                                                                                     f"{D16}/flt_join_A.png", f"{D16}/flt_arc_test.png", f"{D16}/flt_counts.png",
                                                                                     f"{D16}/flt_moments.png", f"{D16}/flt_near_share.png", f"{D16}/flt_share_map.png",
                                                                                     f"{D16}/flt_tradeoff.png"]),
    ("added: multi-fault ruptures", [f"{CRU}/mf_A_*.png", f"{CRU}/mf_B_*.png", f"{CRU}/mf_Bmm_*.png", f"{CRU}/*/mf_lofs_study_*.png", f"{CRU}/*/check_ruptures_j15.png",
                                     f"{CRU}/*/check_splays_j15.png", f"{CRU}/*/check_strict_scenarios.png", f"{CRU}/summary/04_*.png", f"{CRU}/summary/05_*.png",
                                     f"{CRU}/summary/06_*.png", f"{D16}/flt_mf_*.png", f"{D16}/flt_largest.png", f"{D16}/flt_strict_set.png"]),
    ("added: in-slab model (zones, weights, patterns, MFDs)", [f"{INS}/maps_zone.png", f"{INS}/*/maps_zone.png", f"{INS}/maps_weights.png", f"{INS}/*/maps_weights.png",
                                                               f"{INS}/pattern_*.png", f"{INS}/*/pattern_*.png", f"{INS}/*/*/pattern_*.png", f"{INS}/*/kernel_loglik.png",
                                                               f"{INS}/*/*/kernel_loglik.png", f"{INS}/mfd_sources.png", f"{INS}/*/mfd_sources.png",
                                                               f"{INS}/*/*/mfd_sources.png", f"{INS}/sections_sources.png", f"{INS}/*/sections_sources.png",
                                                               f"{INS}/*/*/sections_sources.png", f"{D16}/ssm_is_mfds.png", f"{D16}/ssm_is_pattern.png"]),
    ("added: interface model (MFDs, closure, N8 branches, Antarctic)", ["psha_chile8/model/interface/figs/mfds.png", "psha_chile8/model/interface/figs/closure.png",
                                                                        "psha_chile8/model/interface/figs/n8_branches.png", "psha_chile8/model/interface/figs/*/*.png",
                                                                        f"{D16}/ssm_if_geometry.png", f"{D16}/ssm_if_mfds.png", f"{D04}/ant_geometry.png"]),
    ("added: hazard curves, shares and comparisons", [f"{D16}/haz_curve_*.png", f"{D16}/haz_steps.png", f"{D16}/haz_contribution.png", f"{D16}/haz_shares.png",
                                                       f"{D16}/fig_haz_ours.png", f"{D04}/curve*.*", f"{D04}/hazard_rs.png",
                                                       f"{D04}/haz_*.jp*g", f"{D04}/pucon_PGA.png", f"{D04}/puerto_aysen_PGA.png", f"{D04}/fr_curves_grid_PGA.png",
                                                       f"{D04}/fr_uhs_grid.png", f"{D04}/fr_epistemic.png", f"{D04}/fr_shares_period.png", f"{D04}/shares.png",
                                                       f"{D04}/gf_*.png"]),
    ("added: tornado", [f"{D16}/haz_tor*.png", f"{D16}/haz_full_*.png", f"{D16}/haz_matrix.png", f"{D04}/tornado_*.png", "psha_chile8/explore/B9/figs/tornado_N7.png",
                        "psha_chile8/explore/X1/figs/t4_tornado.png"]),
    ("added: logic tree", [f"{D16}/logictree.png", f"{D04}/gfz_p37_crop.png"]),
    ("added: tectonic setting and other context", [f"{D04}/tect_*", f"{D04}/spatial.png", f"{D04}/temporal.png"]),
]

SKIPPED = [
    ("presentations/261104_catalog_review/check/p-001…p-102.png", "102 slide renders of the 4 Nov deck, not figures"),
    ("presentations/261104_catalog_review/figures/gfz_p*.png", "slide renders of an older deck (gfz_p37_crop kept under logic tree)"),
    ("psha_chile9/trials/calibration/cases/*.png", "40 single-case plots of the calibration trial"),
    ("psha_chile8/model/crustal/figs/*/scenarios_j*/*.png", "196 per-scenario rupture pictures"),
    ("psha_chile9/trials/depth_error/nonlinloc/{nll_src,tomo}/**", "NonLinLoc source tree and the CSN tomography package (documentation and sample images)"),
    ("*/logo_gfz.png, *.pdf", "logos; PDF twins of PNG files and the decks' pres.pdf (faults_labeled.pdf has no PNG)"),
    ("sections sets (14 files each)", "one section (30.30° S) stands for each set of 14 under 'sections by class'"),
    ("presentations/261124_psha9_catalog_gmm/figures/", "not in the brief's list; copies (24 Nov) of psha_chile9 run and trial figures under new names"),
]

# script lookup
PY_ROOTS = ["psha_chile8", "psha_chile9/src", "psha_chile9/figures", "psha_chile9/trials", "presentations/261116_psha8_results/figs",
            "presentations/261104_catalog_review/figs"]


def py_index():
    idx = {}
    for r in PY_ROOTS:
        for p in (ROOT / r).rglob("*.py"):
            s = str(p.relative_to(ROOT))
            if "nll_src" in s or "__pycache__" in s or s.endswith("figures/audit.py"):
                continue
            try:
                idx[s] = p.read_text(errors="ignore")
            except OSError:
                pass
    return idx


def manifest_map():
    m = {}
    for md, base in [(P8 / "FIGURES.md", "psha_chile8"), (P9 / "docs/FIGURES.md", "psha_chile9")]:
        for line in md.read_text().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 6 or not cells[4].startswith("`"):
                continue
            script = re.sub(r"\s*\(.*\)$", "", cells[4]).strip("` ")
            files = re.findall(r"`([^`]+\.(?:png|jpg|pdf))`", cells[5])
            folder = None
            for f in files:
                if "/" in f:
                    folder = f.rsplit("/", 1)[0]
                elif folder:
                    f = f"{folder}/{f}"
                f = f.replace("figures/out/", "figures/out/_fig01/")
                m[f"{base}/{f}"] = f"{base}/{script}" if not script.startswith("(") else script
    return m


STRIP = re.compile(r"(_\d{4}-\d{2}-\d{2}[a-z]?|_cat-\d+|_run-a)$")


def find_script(rel, idx, mani):
    if rel in mani:
        return mani[rel]
    stem = STRIP.sub("", Path(rel).stem)
    if stem.startswith("section_"):
        stem = "section_"
    pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(stem) + r"(?![A-Za-z0-9])")
    hits = [s for s, txt in idx.items() if pat.search(txt)]
    parts = Path(rel).parts

    def common(s):
        n = 0
        for a, b in zip(parts, Path(s).parts):
            if a != b:
                break
            n += 1
        return n

    tag = ""
    toks = stem.split("_")
    while not hits and len(toks) > 1:
        toks = toks[:-1]
        pre = "_".join(toks)
        if len(pre) < 2 or pre in ("fig", "check", "summary", "fit", "flt", "haz", "cat", "mag", "ssm", "old"):
            break
        p2 = re.compile(r"[\"'/]" + re.escape(pre) + r"[_{]")
        hits = [s for s, txt in idx.items() if p2.search(txt) and (len(pre) >= 4 or common(s) >= 2)]
        tag = f" (by prefix {pre}_)"
    if not hits:
        return "script not found"

    def score(s):
        return (common(s), "fig" in Path(s).name, -len(s))

    return sorted(hits, key=score, reverse=True)[0] + tag


# collect
def collect():
    idx, mani = py_index(), manifest_map()
    topics = []
    for i, (name, globs) in enumerate(TOPICS, 1):
        files = []
        for g in globs:
            files += [Path(p) for p in glob.glob(str(ROOT / g)) if p.lower().endswith((".png", ".jpg", ".jpeg"))]
        files = sorted(set(files), key=lambda p: (dt.date.fromtimestamp(p.stat().st_mtime), str(p)))
        rows = []
        for j, p in enumerate(files):
            rel = str(p.relative_to(ROOT))
            rows.append(dict(letter=letter(j), path=rel, date=dt.date.fromtimestamp(p.stat().st_mtime).isoformat(),
                             script=find_script(rel, idx, mani), note="1 of 14 sections" if p.name == SEC else ""))
        topics.append((i, name, rows))
    return topics


def letter(j):
    return chr(65 + j) if j < 26 else chr(65 + j // 26 - 1) + chr(65 + j % 26)


# pdf
W, H = 4961, 3508  # A3 landscape at 300 dpi
M, GAP, CAP = 80, 40, 150
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f_head, f_let, f_cap = ImageFont.truetype(FONTB, 60), ImageFont.truetype(FONTB, 40), ImageFont.truetype(FONT, 24)
MINW = 560


def layout(sizes):
    avail_w, avail_h = W - 2 * M, H - 2 * M - 120
    best = None
    for c in range(1, len(sizes) + 1):
        r = math.ceil(len(sizes) / c)
        h = (avail_h - r * (CAP + GAP)) / r
        if h < 100:
            continue
        rows = [sizes[k:k + c] for k in range(0, len(sizes), c)]
        wmax = max(sum(max(w * h / hh, MINW) for w, hh in row) + GAP * (len(row) - 1) for row in rows)
        if wmax > avail_w:
            h *= avail_w / wmax
        if best is None or h > best[0]:
            best = (h, c)
    return best


def wrap(draw, text, font, width):
    out, line = [], ""
    for ch in text.split("/"):
        t = ch if not line else line + "/" + ch
        if draw.textlength(t, font=font) <= width or not line:
            line = t
        else:
            out.append(line + "/")
            line = ch
    return out + [line]


def page(i, name, rows):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((M, M), f"{i}  {name}", font=f_head, fill="black")
    d.text((W - M - 300, M), f"{len(rows)} version{'s' if len(rows) != 1 else ''}", font=f_cap, fill="gray")
    if not rows:
        d.text((M, M + 200), "no file found", font=f_let, fill="gray")
        return im
    imgs = []
    for r in rows:
        try:
            x = Image.open(ROOT / r["path"])
            x.draft("RGB", (W, H))
            imgs.append(x.convert("RGB"))
        except OSError:
            imgs.append(Image.new("RGB", (800, 600), "lightgray"))
    sizes = [x.size for x in imgs]
    h, c = layout(sizes)
    h = int(h)
    y = M + 120
    for k in range(0, len(rows), c):
        x0 = M
        for r, x in zip(rows[k:k + c], imgs[k:k + c]):
            w = max(1, int(x.size[0] * h / x.size[1]))
            tile = max(w, MINW)
            im.paste(x.resize((w, h), Image.LANCZOS), (x0 + (tile - w) // 2, y))
            d.rectangle([x0 + (tile - w) // 2, y, x0 + (tile - w) // 2 + w, y + h], outline="#bbbbbb")
            d.text((x0, y + h + 8), r["letter"], font=f_let, fill="black")
            lines = wrap(d, r["path"], f_cap, tile - 70) + [r["date"] + ("   " + r["note"] if r["note"] else ""), "script: " + r["script"]]
            for n, t in enumerate(lines[:5]):
                d.text((x0 + 60, y + h + 10 + 27 * n), t, font=f_cap, fill="black" if n < len(lines) - 1 else "#555555")
            x0 += tile + GAP
        y += h + CAP + GAP
    return im


def main():
    topics = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    pages = [page(i, name, rows) for i, name, rows in topics]
    pages[0].save(OUT / "AUDIT.pdf", save_all=True, append_images=pages[1:], resolution=300)
    md = ["# Figure audit (FIG_02, part A)", "",
          f"Every existing version of each figure topic, built {dt.date.today().isoformat()} by `figures/audit.py` from the folders the brief names. "
          "`figures/out/AUDIT.pdf` shows them side by side, one page per topic (page number = topic number), newest on the right. "
          "Nothing was redrawn. Paths are relative to the repository root. 'script' is the manifest's script where the file is listed, "
          "else the plotting file that names the figure (word match of the file stem; 'script not found' otherwise).", "",
          "**Pablo:** per topic, write in the 'Pablo' column of the master's row the word `master` and what to change (or `drop` on the topic's rows).", "",
          "| topic | letter | path | date | script | Pablo | use |", "|---|---|---|---|---|---|---|"]
    for i, name, rows in topics:
        if not rows:
            md.append(f"| {i} {name} | | (no file found) | | | | |")
        for r in rows:
            note = f" ({r['note']})" if r["note"] else ""
            md.append(f"| {i} {name} | {r['letter']} | `{r['path']}`{note} | {r['date']} | `{r['script']}` | | |")
    md += ["", "## Not tiled", "", "| files | why |", "|---|---|"] + [f"| `{a}` | {b} |" for a, b in SKIPPED]
    (OUT / "AUDIT.md").write_text("\n".join(md) + "\n")
    n = sum(len(r) for _, _, r in topics)
    print(f"{len(topics)} topics, {n} files; empty: {[name for _, name, r in topics if not r]}")
    print("script not found:", sum(r['script'] == 'script not found' for _, _, rows in topics for r in rows))


if __name__ == "__main__":
    main()
