# 261209 deck: meeting with Sergio Ruiz

Built 8 Dec 2026 from the preamble and style of `../261124_psha9_catalog_gmm/pres.tex`. 60 pages: 26 main, 34 backup (one index page and 33 slides). `pres.tex` is the source, `pres.pdf` the result (16 MB). Sources and details are in the `\note{}` of each slide.

Revised 8 Dec (evening): the deck no longer addresses Sergio. The purpose slide is replaced by the mechanisms map of the final catalog, the three publication slides by "Open questions" and "Next, the paper" (the full hazard model in one paper; no options, no names, no version 2.0, no faults paper), and the questions are worded without "you".

Revised 8 Dec (night), third round: order hazard, catalog, interface, in-slab, faults, ground motion, with the part shown in the foot line; new slides on the magnitude conversions (7), margin against segment (11), the smoothed in-slab pattern (14, from the backup), the linked ruptures (19) and the slip rate with the CSN's rates in blue (20, replacing the two-panel figure). The classification histogram is redrawn with plain labels. New figures: `figs/extra.py`.

## How it is built
- Compile: `pdflatex -output-directory=build pres.tex` twice, then copy `build/pres.pdf`.
- `figures/`: every figure of the deck. Official figures are copied unchanged from psha_chile9 (heavy maps as JPEG, quality 88); crops are made by `figs/crops.py`.
- New figures are replots from existing tables, nothing is computed: `figs/haz.py`, `figs/other.py`, `figs/extra.py`, `figs/hazmap.py`, `figs/mech.py` and `figs/round6.py`, run with the psha9 environment and `PYTHONPATH=../../psha_chile9/src` from this folder. They use the house look (`psha9.common.plots`): gray background for statistics, gray basemap with the trench for maps.
- psha_chile9 was only read. No git.
- Slide text has no run names, question numbers or decision codes; the notes name files and runs. Database B is not named, except on slide 21, where Pablo asked for it to be labeled CSN (9 Dec).

## Main slides
Order: hazard, catalog, interface, in-slab, faults, ground motion; the foot line of each slide shows the part in color.

| # | part | title | figure (file in `figures/`) | from |
|---|---|---|---|---|
| 1 |  | title | `logo_gfz.png` | 16 Nov deck |
| 2 | Hazard | Final model (what is modeled, four PGA values) | `haz_map_pga475.png` | new, `figs/hazmap.py`: haz-09 `tables/grid_proposed.csv`, the official layout, same range 0.01 to 2 g, square-root color scale instead of log; the official map is kept as `haz_map_pga475_log.jpg` |
| 3 | Hazard | What carries the hazard | `haz_shares_crop.png` | `runs/hazard/haz-08/figs/shares/contribution_proposed.png`, run label cropped |
| 4 | Hazard | What moves the hazard | `haz_tornado_plain.png` (new) | `figs/round6.py tornado`: haz-08 `tables/tornado.csv` at La Serena, the agreed tornado style with plain names; our and the CSN's ground-motion sets only, the ten largest levels |
| 5 | Hazard | Next to the CSN model | `csn_ratio.jpg` (new) | `figs/haz.py`: haz-09 `grid_csn_nga.csv` over the CSN's published grid in `runs/compare/csn-01/tables/grid.csv` |
| 6 | Hazard | Why higher in regions III and IV | `csn_why.png` (new), values in `csn_sites.csv` | `figs/haz.py`: haz-08 `hazard.csv`, `hazard_models.csv`, `csn.csv`; csn-01 grid |
| 7 | Catalog | Catalog | `cat_mechanisms.png` | registry figure 3, `figures/catalog/mechanisms.py`, run unchanged on cat-27 by `figs/mech.py` (the registry copy is on cat-23) |
| 8 | Catalog | Hypocenters | `cat_depth_error_section.png` | the 35° S section of `figures/analysis/17_depth_sigma_sections.png`, cropped (cat-23) |
| 9 | Catalog | Magnitude homogenization | `cat_mw_conversions.png` | `figures/analysis/08_mw_conversions.png`, unchanged (cat-22) |
| 10 | Catalog | What homogeneous magnitudes give | `cat_mw_b_floor.png` | `figures/analysis/09_mw_b_floor.png` |
| 11 | Catalog | Event classification | `cat_depth_sketch.png`, `cat_band_plain.png` (new) | right panel of `17_depth_sources.png`; `figs/extra.py band`: left panel of `figures/analysis/15_class_band.png` redrawn on cat-27 with plain labels |
| 12 | Catalog | From events to rates | `st_completeness.png` | `figures/paper/26_completeness_table.png` (stats-11) |
| 13 | Interface | The interface is one source, the full margin | `src_interface.png` (new), `if_master.jpg` | `figs/round6.py subduction` (the interface surface of the full margin, data-09 footprint); right panel of `trials/master_segments/geometry.png` |
| 14 | Interface | One margin or segments | `if_mfd_margin_segment.png` (new) | `figs/extra.py mfd`: the whole-margin and 29.9–25.5° S panels of `trials/master_segments/fmd_geo.py`, larger type |
| 15 | Interface | Why the segments left the logic tree | `if_moment_units.png` (new) | `figs/other.py`: the table of `docs/methods/INTERFACE_SEGMENTATION.md` section 4.5; the full margin is the last pair of bars |
| 16 | In-slab | The slab is active below the interface, under the coast | `is_section_30S_crop.png` | `figures/analysis/16_section_30.30S.png` without the locator map |
| 17 | In-slab | The in-slab is a smoothed seismicity model | `src_inslab.png` (new) | `figs/round6.py subduction`: the in-slab rate of all classes (is-06 `pattern.csv`, the last panel of registry figure 58); the four-panel official figure stays as `is_pattern.jpg` |
| 18 | In-slab | Depth and mechanism of the sources come from the events | `src_npd_balls.png`, `is_depth_hist_north.png` | `figures/paper/36_npd_balls.png`; top two rows of `figures/analysis/37_inslab_depth_hist.png` |
| 19 | In-slab | The double seismic zone | `is_dsz_slices.png` (new) | `figs/round6.py dsz`: sections at 21 and 23° S with the helpers of `figures/stats/inslab_sections.py`, events of stats-13, the three slices of is-06 `depth_cells.csv`, line width the weight |
| 20 | Faults | Where the faults matter | `flt_where.png` (new) | `figs/other.py`: the no-faults level in `runs/hazard/haz-08/tables/tornado.csv` |
| 21 | Faults | Single faults do not match the seismicity | `flt_single_mfd.png` (new) | `figs/round6.py single`: databases A and B of `figures/analysis/56_lofs_single.png` on one axes, from the caches of `figures/crustal/lofs_single.py` (cr-21), branches without Mmax margin, plain labels |
| 22 | Faults | The faults can break together | `flt_ruptures.png` (new) | `figs/extra.py ruptures`: database A traces and three of the 97 linked ruptures of `runs/crustal/cr-22/tables/mf_scenarios.csv`; Mw from `figures/analysis/57_ruptures/j15c_allowed/index.csv` (cr-21) |
| 23 | Faults | Seismicity, geology and seismogenic depth have to agree | `flt_lofs_methods.png` | `figures/supplement/57_lofs_methods.png` |
| 24 | Faults | The slip rate of the Liquiñe–Ofqui | `flt_slip_csn.png` (new) | `figs/extra.py slip`: as `trials/partition/latitude.py`, ours and the CSN fault sources (traces from their OpenQuake input, slip rates from `psha_chile8/model/faults/tables/mascsn_restored_2026-11-15.csv`) |
| 25 | Ground motion | Ground-motion models chosen on the large events | `gm_bias_large.png` (new) | `figs/round6.py bias`: `runs/gmm/gmm-03/stats.csv`, `trials/gmm_sets/screened_boot.csv`, and the mean residual of every event as a transparent cloud (`residuals_*.csv.gz`) |
| 26 | Ground motion | What the in-slab residuals show | `gm_dist_inslab.png` (new) | `figs/round6.py dist`: gmm-03 in-slab PGA residuals against hypocentral distance, every record as a cloud, bias per bin; Montalva 2017, Parker 2020, Zhao 2016 |
| 27 |  | Open questions | none | the questions of slides 15, 16, 19 and 24, and the fault database |
| 28 |  | Next, the paper | none |  |

Open questions on the slides: six master segments (15), events to cite for the in-slab under the coast (16), double seismic zone (19), slip rate of the Liquiñe–Ofqui (24); database A or B is on slide 27 and in the backup.

## Audit of the narrative (8 Dec, fourth round)
The deck was read slide by slide against two tests: does each slide follow from the one before, and does its figure show its message.

| found | where | done |
|---|---|---|
| The hazard part gave a status ("sources are decided"), not a result, and nothing said why the parts come in the order they do | 2, 3 | Message of slide 2 is now the result (highest on the coast of regions III and IV). New slide 3, the shares per source type from the backup, ends with the order of the rest |
| "The red is in the sources, not in the ground motion" was stronger than HAZ_03 section 5, which says sources and site, not separated | 4 | Reworded; the unseparated site condition (Vs30 800 against 900, Contreras and Boroschek reading 800 as soil) is on the slide |
| "The difference is the in-slab under the coast" next to "without the events above 50 km: −6 to −9 %" ten slides later read as a contradiction | 5, 15 | Slide 5 names the three parts (in-slab rates 1.5–2 × theirs, sources closer to the coast, and what is not separated) and says it is by elimination. Slide 15 points back to it and gives the 6–9 % as its worth in our model |
| The figure showed where depths come from, the message was the depth error | 7 | Replaced by a section with each event's depth error bar (official figure, one panel) |
| The catalog part ended on the classes and the next slide quoted expected against observed counts with no word on how rates are made | 11 | New slide "From events to rates": completeness, no declustering, the fit |
| The figure showed rupture extents, the message was the record and the budget | 12, 13 | Slide 12 now says what its figure shows (one surface, ruptures cross the limits). The record and budget numbers moved to slide 13, where the two curves show them |
| Faults: the result (only linked ruptures agree) came before the idea (ruptures can link) | 20, 21 | Swapped; slide 21 ends on the slip rates, which leads to slide 22 |
| Ground motion started without saying why it matters | 23 | First line: the largest lever of the model |
| The backup slide on shares duplicated the new slide 3 | backup | Removed |

Still weak, not fixed:
- **CSN comparison.** The site condition is not separated from the sources: no run has their Contreras and Boroschek branch on its rock class at our sites. Slides 4 and 5 say so. HAZ_03 names the run that would settle it.
- **Slide 5 is an argument by elimination**, since their in-slab sources are not distributed.
- **Slide 17** shows the mechanisms of every class under the in-slab part.
- **Slide 21** carries a dense official figure; it needs to be talked through.
- **No closing slide on what moves the hazard.** The tornado figures use internal labels, so they stay in the backup.
- **Length.** 26 main slides. If time is short, slides 9, 17 and 21 can be skipped without breaking the thread.

## Fifth round (9 Dec)

- Slide 2 no longer leads with "highest on the coast of regions III and IV". It says what is modeled (sources, shaking, sites, uncertainty) and gives four PGA values at 475 yr; the highest value is one of them.
- The PGA map is redrawn with more contrast: same range, square-root scale. Only this map changed; the SA(1.0 s) map and the two CSN-set maps in the backup are still the official ones on the log scale.

## Sixth round (9 Dec)

| Asked | Done |
|---|---|
| A tornado before "Why higher in regions III and IV", with the CSN ground-motion models | New slide 4 "What moves the hazard": La Serena, plain names. Of the four ground-motion sets in the table only ours and the CSN's are drawn; the GEM and best-fit sets are left out |
| In-slab smoothed seismicity: one figure of all classes, with the full margin | Slide 17: interface surface beside the in-slab rate of all classes |
| Residual figures with the points behind | Slide 25: every event behind each bias marker. Slide 26: every record behind the binned bias |
| Keep "Where the faults matter", smaller, then the seismicity against the geology | Slide 20 with a smaller figure; new slide 21, single faults against the catalog, database A |
| Show the three slices for the double seismic zone | Slide 19: sections at 21 and 23° S with the three slices, line width the weight |
| Ground motion: show from the residuals what goes wrong | Slide 26 replaces "The chosen set, and why Montalva et al. (2017) is out"; the interface version is backup slide "What the interface residuals show" |
| Closing slide with more on what was done | Slide 28: three lines per part |

To know:
- Slide 21 (eighth round): one axes with the catalog fit, the observed rates and the single faults of the two databases, labeled SARA (A) and CSN (B; named on this slide at Pablo's word, 9 Dec). Band: the seismic share of the slip 0.6 to 1, no Mmax margin. No background line, no Mw >= 7 point since 1905 (it lies on the SARA curve; it is in the note). Each fault is drawn with a truncated Gutenberg–Richter (one of the six shapes of the model), so N(Mw >= 6) is 9 x the fit for SARA and 27 x for CSN (7 x and 21 x over the six shapes). Longest single fault 118 km, Mw 7.4 (SARA) and 110 km, Mw 7.3 (CSN). For Mw 7.7 the 118 km fault needs 5.6 m of mean slip (2.0 m at Mw 7.4), or a rupture of about 256 km at 20 km width under the model's scaling law. The CSN curve is their database with our single-fault treatment, not their own magnitude–frequency distributions.
- Slide 26: Parker 2020 is too low on all events (+0.47 in-slab, +0.41 interface, in ln units) and much less on the large ones (+0.17, +0.05). The slide gives both.
- Slide 19: the two planes are not visible as two bands in the sections; the figure shows the slices, not a resolved double zone.
- `gm_m17_near.png` and `is_depth_hist_20S.png` are no longer used. `figs/other.py gmm_bias` is replaced by `figs/round6.py bias` (same file name).
- The backup table below was not renumbered: one slide was added there ("What the interface residuals show").

## Eighth round (9 Dec)

- Slide 4, tornado: short labels ("CSN GMM", "our GMM"); the in-slab under the interface is its own column, modeled against not modeled (in-slab sources only from 50 km down): -5.6 % at La Serena, -8.3 % Huasco coast, -9.1 % at 30.6° S. Values of haz-08.
- Slide 19, double seismic zone: sections at 20.5 and 22.5° S, 20 km wide (at 100 km the two bands merge; tried 19 to 24° S at +-10 and +-25 km), from the trench, with the relief, the coast, the interface source and its events.
- Slide 21: see above.

## Ninth round (9 Dec, text review by slide number)

- Slide 1: title "(Crustal) Seismic Hazard Model in Chile"; affiliations added: Sergio Ruiz, Universidad de Chile; Muriel Gerbault, Géosciences Environnement Toulouse (GET; the lab's French name, its English site writes "Geosciences Environment Toulouse"); Jorge Crempien, Pontificia Universidad Católica de Chile.
- Slide 2: title "Final model". Slide 7 "Catalog" (blue line removed), 8 "Hypocenters", 9 "Magnitude homogenization", 11 "Event classification".
- Slide 4: the column of the in-slab under the interface is out again (Pablo: the change is small next to the ground-motion models). New backup slide "Sensitivity at Concepción", the same plain tornado on a coast set by the interface, where the declustering goes both ways (+23, +13, -12, -14 %).
- Slide 5: footnote says the map is total hazard over total hazard, the crustal faults included in both.
- Slide 6: two short bullets left.
- Slide 8: "No default depths" replaced by what is done: an agency default is not taken as a depth, the next source with a solved depth is used; 2 016 of the 15 748 events have no solved depth and stay in the catalog with the depth unknown. "Coming" (NonLinLoc) removed from the slide, kept in the note.
- Slide 13: the full-margin interface map (moved from slide 17) to the left of the segments and ruptures. Slide 17 keeps the in-slab map alone.
- Slides 13, 15, 27: "the six proposed segments" instead of "master segments".
- Slide 19: shortened to one message, one bullet, a shorter question.
- Slide 28: "The full hazard model".

## Tenth round (9 Dec)

- Two backup slides after the in-slab depth histograms: "The double seismic zone in two catalogs", at 20.5 and 22.5° S (`is_dsz_cats_205S.png`, `is_dsz_cats_225S.png`, `figs/round6.py dsz_cats`): Potin depths of our catalog against Riedel-Hornig et al., all events, Mw >= 4 and Mw >= 4.5, sections 20 km wide. Most small Potin events have no magnitude in the run's table, so they appear only under "all events".

## Backup
| # | title | figure | from |
|---|---|---|---|
| B1 | Backup (index) | none | |
| B3 | Sensitivity on the coast at 30.6° S | `haz_tor_fray_jorge.png` | `runs/hazard/haz-08/figs/tornado/Fray_Jorge_coast.png` |
| B4 | Sensitivity at Santiago | `haz_tor_santiago.png` | `.../tornado/Santiago_centro.png` |
| B5 | Every site next to the CSN model | `csn_allsites.png`, `csn_ratio_model.jpg` (new) | `figs/haz.py` |
| B6 | Where we differ from the CSN model, choice by choice | table | `docs/methods/CSN_COMPARISON.md` section 3; Report HAZ_03 |
| B7 | Source catalogs in time | `cat_sources_time.png` | `figures/presentation/06_sources_time.png` |
| B8 | Which source for each property | `cat_rules.png` | `figures/presentation/07_catalog_rules_slide.png` |
| B9 | Conversions to Mw | `cat_mw_fit_direction.png` | `figures/analysis/08_mw_fit_direction.png` |
| B10 | Four homogenizations on the same events | `cat_mw_four.png` | `trials/csn_homogenisation/compare.png` |
| B11 | Acceptance tests of the magnitudes | `cat_mw_acceptance.png` | `figures/analysis/13_mw_acceptance.png` |
| B12 | Historical events changed in the last update | table | `docs/methods/CATALOGUE.md`, `orchestration/CAT.md` |
| B13 | Interface thrusts around Slab2 | `cat_class_band.png` | `figures/analysis/15_class_band.png` |
| B14 | Validation of the classification rules | `cat_class_review.png` | `figures/analysis/19_fig_review.png` |
| B15 | How firm is the shallow in-slab under the coast | `cat_certainty.png` | `trials/class_certainty/certainty.png` |
| B16 | NonLinLoc relocation, first results | `cat_nonlinloc.png` | `trials/depth_error/nonlinloc/fig_note.png`, `note_sergio.md` |
| B17 | Completeness | `st_completeness.png` | `figures/paper/26_completeness_table.png` |
| B18 | Do the fits forecast the large events | `st_large_event_check.png` | `figures/supplement/32_large_event_check.png` |
| B19 | No declustering for the rates | `st_declustered_rates.png` | `figures/presentation/29_declustered_rates.png` |
| B20 | Interface magnitude–frequency distributions | `if_mfds.png` | `figures/paper/59_if_mfds.png` |
| B21 | Seismic moment against the plate budget | `if_moment_ratio.png` | `figures/supplement/42_moment_ratio.png` |
| B22 | More questions on the interface | none | `INTERFACE_SEGMENTATION.md` section 11 |
| B23 | In-slab depth model along the margin | `is_sections_north.jpg` | `figures/paper/37_inslab_sections_north.png` |
| B24 | In-slab depths below the slab top, all latitudes | `is_depth_hist.png` | `figures/analysis/37_inslab_depth_hist.png` |
| B25 | The fault model | `flt_faults_model.jpg` | `figures/paper/54_faults_model.png` |
| B26 | Linking the traces of the Liquiñe–Ofqui | `flt_mf_sketch.png` | `figures/presentation/57_mf_sketch.png` |
| B27 | The seismic share of the slip, method by method | `flt_coupling.png` | `figures/supplement/56_coupling.png` |
| B28 | Hazard curves at three towns on the Liquiñe–Ofqui | `flt_curves_towns.png` | `trials/nov2025_model/figs/compare_curves.png` |
| B29 | Sharing one arc slip rate among the traces | `flt_slip_profile.png` | `figures/supplement/54_slip_profile.png` |
| B30 | Bias per magnitude band, interface | `gm_bias_mw_interface.png` | `runs/gmm/gmm-03/figs/bias_mw_interface.png` |
| B31 | Montalva et al. (2017) in-slab at the coast | `gm_m17_coast.png` | `trials/m17_slab/m17_slab_coast.png` |
| B32 | Arteta et al. (2023) in the south | `haz_map_csn_exact.jpg`, `haz_map_csn_nga.jpg`, `gm_arteta_scaling.png` | haz-09 grid maps; `trials/haz_arteta/scaling.png` |
| B33 | Contreras and Boroschek (2015), and truncation | none | `docs/methods/GROUND_MOTION.md`; Report HAZ_03 section 7 |
| B35, B36 | What we tried and dropped | tables | `docs/methods/TRIED_AND_DROPPED.md` |

Copied but not used: `haz_map_sa10.jpg`, `haz_tor_concepcion.png`, `cat_margin_cartoon.png`, `cat_class_sensitivity.png`, `st_historical.png`.

## To check before the meeting
1. **The CSN ratio.** The brief says 1.1–1.4 × in regions III and IV. That is the haz-07 figure after all levers (in-slab cut, CSN magnitudes, CSN ground motion). On haz-08 / haz-09, with the CSN's subduction ground-motion models and NGA-West2 crustal, the grid gives 1.2–1.7 × in regions III and IV (median 1.4) and the sites 1.4–1.8 ×. The slides carry these numbers.
2. **"The shallow in-slab explains the difference."** The data support a slightly different sentence, which the slides use: with the same ground-motion models our interface is 1.0–1.1 × theirs at the seven sites of regions III and IV, so the difference is the in-slab. The cut at 50 km hypocentral depth alone is only −6 to −9 % of the total; the rest is in-slab rate (full catalog, larger Mmax) and the site condition (Vs30 800 against 900, with Contreras and Boroschek reading 800 as soil). This last part is not separated in any run.
3. **How the CSN treats in-slab events under the coupled zone.** Our notes say two things: `orchestration/CSN.md` (4–5 Dec) that they are in no source, `docs/methods/CSN_COMPARISON.md` that they count as interface. The slide only states what both agree on: their in-slab sources begin where the slab top reaches 50 km. Worth asking Sergio.
4. **Named in-slab events** (La Ligua 1965, Punitaqui 1997, Coquimbo 2019): the papers are not read. They appear only inside an open question.
5. **Double seismic zone.** psha_chile9 holds two lines on it; the evidence on the slide (two planes only at 20–23.5° S, 80–120 km, 8–13 km apart) is from `psha_chile8/explore/X1/REPORT.md`. No test of two planes as separate sources exists.
6. **Published slip rates of the Liquiñe–Ofqui** (Wang 2007, Astudillo-Sotomayor 2021, De Pascale 2021) are quoted from an earlier report and sit in the figure legend; the papers are not read.
7. **CSN slip rates (slide 20).** The blue line is labeled "CSN model", as asked. Its rates are the ones psha_chile8 restored from their moment budget (15 Nov); whether that restoration assumes full coupling is not checked. The sum over parallel sources gives 14 mm/yr (median) where their Table 17 gives 4–12 for the system. "Database B" stays unnamed; the A or B question is off this slide.
8. **Segment fits (slide 11).** The six master units with their own fits stay inside the 5–95 % band of their record (24 of 24 checks). The slide says they follow it worse than the margin (0.6–1.4 against 0.98), not that they fail.
9. **Mw of the linked ruptures (slide 19)** come from the cr-21 index; cr-22 moves the fits by less than 2 %.

## Figures outdated or not in slide style
- `if_master.jpg` (slide 10): a trial figure, cropped. It keeps the label "26° S (now)" of the old seven-segment limit, and was drawn on the source run before if-07.
- `if_moment_units.png` (slide 11): numbers of 5 Dec on stats-11. The margin on stats-13 is 27.6 / 32.3 at Mw ≥ 7.5.
- `flt_where.png` (slide 14): the no-faults case was run on 1 Dec (haz-02, cr-20, the earlier ground-motion set) and not rerun; the final values for three towns are in the foot.
- `flt_lofs_methods.png`, `flt_coupling.png`, `flt_faults_model.jpg`: cr-21 (cr-22 moves the fits by less than 2 %).
- Catalog and statistics figures of the registry are on cat-22 / cat-23 / stats-11, before the last update (cat-27, stats-13). `st_large_event_check.png` and `if_mfds.png` show the seven segments.
- `src_npd_balls.png`, `is_pattern.jpg`, `is_sections_north.jpg`: stats-11 and the source runs of 2 Dec.
- `gm_*`: gmm-03 reads cat-23. No ground-motion figure exists in `psha_chile9/figures/` yet; the two on the main slides are new.
- Trial figures with titles inside or the default style, backup only: `cat_mw_four.png`, `cat_certainty.png`, `gm_m17_coast.png`, `cat_class_review.png`. The tornado figures have a few overlapping labels.
- `figures/presentation/03_mechanisms.png` (cat-23) still shows 1751 as 9.0, 1575 as 8.3 and 1647 off the coast; slide 2 uses a redraw on cat-27 saved in the deck folder. The registry copy is not updated (psha_chile9 is read-only here).

## Missing
- A map of the historical events alone after the update (1575, 1647, 1751); slide 2 shows them among the others.
- A record figure of the large interface events on if-07 / stats-13 in slide style.
- A NonLinLoc figure on the final twin catalog (cat-28 / cat-29); `cat_nonlinloc.png` is from the relocation note.
- A with / without faults map of the final model (only the three towns exist).
- The share of the site condition in the CSN comparison (Contreras and Boroschek on rock at our sites).
