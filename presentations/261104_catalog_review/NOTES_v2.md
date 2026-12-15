# NOTES for the deck v2 (4 Nov 2026)

`pres.tex` rebuilt from `PROMPT_deck_v2.md`; the previous version is kept as `pres_v1.tex` / `pres_v1.pdf`.
Build: `latexmk -pdf -interaction=nonstopmode pres.tex` (pdflatex), zero errors; the remaining overfull boxes are
3–5 pt (interface slide bullets, classification list), invisible. 102 pages: 42 main (title, 4 section outlines,
37 content) and 60 backup. PDF 36 MB (v1 was 192 MB: the GFZ deck pages are now rendered PNGs, `figures/gfz_pNN.png`,
instead of `\includegraphics[page=N]` of the 12 MB PDF).

Scripts in `figs/` (run with `conda run -n psha_renta python figs/<name>.py`; `common.py` holds the paths and palette):

| script | writes | from |
|---|---|---|
| seg_effect.py | figures/seg_effect.png, figs/seg_effect.csv | rock800_tornado/_tornado/bars.csv, axis "geometry: segmented" |
| seg_rates.py | figs/seg_rates.csv | psha_chile6/outputs/interface/mmin_haz-5.5/rates/branches.csv |
| shares.py | figures/shares.png | rock800_final/_report/fr_summary.csv |
| curves3.py | figures/curves3.png | OpenQuake datastores calc 454–456 (~/oqdata), read with h5py |
| tornado_cities.py | figures/tornado_cities_{1,2}.png, figs/tornado_rows.csv | bars.csv, set C |
| great_table.py | great_pre1900.tex, great_1900_1963.tex, great_post1964.tex (+ `_notes.tex` for `\note`) | results/cat_handler_2/catalog_marked.csv |
| m7_tables.py | m7_1.tex … m7_7.tex | frozen catalog 2026-11-04, results/cat_handler_2/check/review_rm.csv |
| mfd_before_after.py | figures/mfd_before_after.png | psha_chile7/outputs/a2/{v2,v3}/real_fits.csv, the frozen catalog and homog/catalog_mw.csv |
| large_events.py | figures/large_events.png | frozen catalog 2026-11-04 |
| crop.py | if_geometry_map, cls_K1_left, cat_depth_era, cat_depth_spikes, v3_C5_interface, cat_map_decisions_left (crops); downsamples rasters > 2 MB | figures/ |

## 1. Choices made without asking

1. **Interface fits figure.** `psha_chile6/outputs/forecast_slides/fc03_fmd_interface.png` (Oct 2026): five panels with
   b, floor, Mmax in the titles; the newest figure with one panel per segment. Its b values differ from the build record
   (`rates/branches.csv`) by ≤ 0.02 (segment 45.6–37°S: 0.87 in the figure, 0.854 in the record). The slide quotes the
   record. `s04_mfd.png` and `interface_summary.png` were rejected (tiny text, no annotations).
2. **Intraslab and crustal slides split in two each**: map on the source slide, fits (`fc03_fmd_*`) on their own slide,
   because map + fits on one slide left both illegible at 100 dpi.
3. **Hazard map**: the only map is `haz_faults.jpeg` (ESC deck, Sep 2026, psha_chile5 campaign, Vs30 250 m/s). Checked:
   `psha_chile6/outputs/s1/05_hazard.png` is a bar chart (campaign vs psha_chile6 at the cities), psha_chile5's report
   has source maps only, psha_chile6 was run at the 14 cities. Stated in the caption.
4. **Hazard curves regenerated** at slide size with h5py from the datastores (the `fr_curves_<city>_PGA.png` fonts are
   illegible at 5 cm width). The engine import (`hazard/post.py` → openquake.commonlib) fails in every env
   (`openquake.pfd`, `openquake.calculators.displacement` missing in the psha_renta oq-engine checkout), so the curves
   are read directly: family mean = weighted mean of `hcurves-rlzs`; full model = sum of family rates; envelopes
   2.5–97.5 %: weighted quantiles per family, 20 000 Monte Carlo draws for the full model (the report uses the exact
   enumeration; the sampled band is visually the same). PGA 475 and shares on the slide are from `fr_summary.csv`.
5. **Shares chart**: Puerto Williams left out. In `fr_summary.csv` it has 0.02 g at 475 yr with no interface share,
   while the tornado reference (same tree, 1 Oct) gives 0.105 g. To verify (see section 3). `fr_summary.csv` has no
   background / faults split, so crustal is one bar; `faults_pct` is in the speaker note.
6. **Tornado per city**: redrawn from `bars.csv` (set C) at slide size (`tornado_cities.py`) instead of the
   `paper_<city>.png` files, which are unreadable at a third of the slide width. Same rows and values; the axis labels
   follow the display names (intraslab, not in-slab).
7. **Tornado bullets**: "catalog rows" = (a, b) 5/95, fit floors, completeness, segmentation, Mmax pad, separate b,
   fit-floor variants (list `CAT` in `tornado_cities.py`). Coupling and the geodetic rate are not counted as catalog rows.
8. **Great-event tables**: 44 rows with a label; split into three slides (before 1900: 16 rows, 1900–1963: 12,
   1964–2022: 16) because 28 rows do not fit one slide at `\scriptsize`. Source strings shortened (R&M 2018, rule
   `name`, Cabello remark); the `note` column of each row is in the slide's `\note`.
9. **All M ≥ 7 tables** (backup): 157 events on seven slides of 28 rows at `\tiny`; names from the non-weak R&M matches.
10. **Large-events figure**: `slides/11_large_events.png` is unreadable at slide width; replaced by `large_events.py`
    (magnitude against year by family, era bands, nine named events).
11. **Segmentation slide**: rates quoted for the tapered MFD (the model's), seismic branch:
    N(≥8) segments 0.0635 vs full 0.0530 /yr, N(≥9) 0.0035 vs 0.0057 /yr. With the truncated GR: 0.052 vs 0.051 and
    0.0015 vs 0.0042 (the "October values" of the brief). Both in `figs/seg_rates.csv`.
    Catalog / geodetic moment ratios per segment from `rates/closure.csv`. The coupling in this build is χ = 0.8
    (`closure.csv`), not 0.83 as the ESC deck said; the inputs slide says 0.8.
12. **Depth-status table**: counts from EXPLAINER_depths_classification 1.2 (4 Nov freeze: filled 2 526). The pipeline
    slide says 2 546 refilled (numbers.json `filled`): 20 refilled rows were later merged or relocated. Both kept, the
    difference is in the speaker note.
13. **Default-depths slide**: numbers from EXPLAINER_depths_classification 1.4 (4 Nov freeze: 2 557 unknown in the
    fitted families, 441 of M ≥ 5.5, interface 2 503). DEPTHS.md (3 Nov freeze) has 2 525 / 2 383 / 336; the "336
    M ≥ 5.5 interface defaults" of the cheap-sensitivity line is the DEPTHS.md number, kept because the sensitivity
    was defined on it.
14. **v3 figures redrawn** (allowed by the brief, section 4.3): `A2_CATALOG=…/homog/catalog_mw.csv A2_TAG=v3 python
    psha_chile7/a2/report2.py real_mc real_mc_lat real_map real_forest real_b real_zones` redraws from the existing
    `v3/*.csv` without a refit (`report2.py` only reads the csv files; `real_b` reloads the catalog for the table-free
    b, seconds). `psha_chile7/outputs/a2/v3/fig/*.png` now date from 4 Nov 16:51. Nothing else outside the deck folder
    was written.
15. **mfd_before_after**: C4 B2 at floor 5.5 (the brief's first choice), `variant == raw`. Observed rates are
    1/T-weighted with each fit's own completeness table (`mc` column, six periods). In this one combination the
    intraslab N(≥7) falls (0.102 → 0.043) while the table's ×1.5–2.5 is the range over 12 combinations; said on the slide.
16. **Completeness slide**: A7 (rates per period) as the main figure; `v3/fig/C1_real_mc_by_period_raw.png` (eight
    panels) is unreadable at slide width and went to the backup.
17. **Itemize style**: short grey dashes, no coloured balls; enumerate numbers grey.
18. **Backup kept**: all v1 backup slides, plus Antarctic interface, Magallanes–Fagnano, GMMs (moved from the main
    part, unchanged), the seven M ≥ 7 tables, M3, A3, A4, A5, C1, C4, C6, two cross-sections (19°S, 33°S), the
    depth-status histograms, the M ≥ 7 map, K3, the interface b-floor figure.
19. **GFZ deck pages** rendered to PNG at 150 dpi (`figures/gfz_pNN.png`); `gfz_2602.pdf` removed from `figures/`.

## 2. Figures not found or not regenerated

- No hazard map of the final model exists (see 1.3).
- `fr_summary.csv` does not split crustal into background and faults.
- The `fc03_fmd_*` fit figures are the Oct 2026 fits (before the 4 Nov reclassification and the magnitude correction),
  stated in a footnote on each slide.
- `paper_<city>.png`, `fr_curves_<city>_PGA.png`, `11_large_events.png`, `C1_real_mc_by_period_raw.png` were replaced or
  moved to the backup for legibility (above).

## 3. To verify by hand before the meeting

1. **NEIC mb, Table 3 eq. IV** of Cabello et al. (2025): confirm Mw = 1.04·mb − 0.02 and that the file holds
   1.03·mb + 0.28 (`psha_chile7/outputs/a2/mag/table3_check.csv`). Row counts: 15 500 rows in the file vs 10 404 in the
   fitted catalog (EXPLAINER_magnitudes 8.2): the slide uses 15 500 for the file statement and 10 404 in the correction
   table.
2. **CERESIS free depths**: the 15 pre-1900 events and the six class changes are in
   `psha_chile7/outputs/a2/checks_1104/a_ceresis_selected.csv` and `a_ceresis_free_to_assigned.csv`. The 251 events of
   1900–1963 (105 of the 266 at round values, 134 intermediate-depth) have not been run through the classifier; the
   slide asks the question without that effect.
3. **Hazard map used**: `haz_faults.jpeg` (Sep 2026 model, Vs30 250 m/s), not the final model.
4. **Puerto Williams** in `rock800_final/_report/fr_summary.csv`: 0.02 g, interface share 0, while the tornado reference
   is 0.105 g: check whether the final run carried the Antarctic interface and the Fagnano faults.
5. **Interface fits figure vs build record**: b of segment 45.6–37°S 0.87 (figure) vs 0.854 (record).
6. **Great-event notes**: Pichilemu 2010a/b ordering against the paper (note in the 1964–2022 slide).
7. **2014-04-01 23:58**: the catalog row's location (19.60°S 71.14°W, 11.5 km) is the USGS moment-tensor centroid from
   `anss_fm.csv`; the event is real (GCMT C201404012358A, ComCat usc000nzwm).

## 4. Sources per slide (main part)

| page | slide | numbers from | figure |
|---|---|---|---|
| 4 | Inputs and source families | numbers.json (64 439 → 50 214); README_final_tornado (6.6 cm/yr, 10–50 km, Antarctic on); closure.csv (χ 0.8); TORNADO_final §3 | tect_faults_slab (ESC, Sep 2026) |
| 5 | Logic tree | TORNADO_final §3, README_final_tornado (3 φ × 5 MFD × 3 Mmax; 4 GMMs per subduction family: c_if_final/gmm_lt.xml) | GFZ deck p.37 (Feb 2026), cropped; footnote on the full/declustered node |
| 6 | Segment the margin or not? | interface/config.py (SEG_BOUNDS, MMAX); figs/seg_rates.csv; closure.csv; bars.csv | s00_geometry (map crop), seg_effect.png |
| 7 | Interface fits | rates/branches.csv (b), config.py (floors 5.8, seg2 6.0), ab/decluster_sensitivity.csv and FORECAST_v2 item 7 (0.69–0.73), TORNADO_final §3 (weights) | fc03_fmd_interface (Oct 2026) |
| 8–9 | Intraslab sources, fits | classify.json (189 / 814 / 70); TORNADO_final (pooled b, Mmax + 0.2, declustered map) | fc08_maps_intraslab, fc03_fmd_intraslab |
| 10–11 | Crustal background, fits | classify.json (53 / 29 / 61 / 3); params.py (30 / 50 km, 27–33.5°S); README_final_tornado (5 km buffer, 10 km) | fc08_maps_crustal, fc03_fmd_crustal |
| 12 | Crustal faults | README_final_tornado (φ, MFD, Mmax, 20 km, bin centres); 147 faults from the psha_chile5 report | faults_labeled (ESC), cr_cap_north (final build crop) |
| 14 | Hazard map | — | haz_faults (ESC, Sep 2026) |
| 15 | Hazard curves | fr_summary.csv (PGA, shares) | curves3.png (datastores) |
| 16 | Which family controls | fr_summary.csv | shares.png |
| 18 | Tornado overview | _tornado/summary.txt | paper_overview.png |
| 19–20 | Tornado cities | figs/tornado_rows.csv (bars.csv) | tornado_cities_{1,2}.png |
| 22 | From Cabello to our catalog | numbers.json (dup_frac 0.222, north_dropped 7 937, potin 5 456, filled 2 546); classify.json family_M>=5.5; frozen SHA256SUMS | 01_pipeline.png |
| 23 | Three eras | EXPLAINER_large_events table; numbers.json large (157 / 52 / 0), mag_over 22; hand.class 14 R&M rows | large_events.png |
| 24–26 | Great events | catalog_marked.csv (great == 1, label) | tables |
| 27 | Historical events by position | EXPLAINER_large_events; EXPLAINER_depths_classification 1.4 (266 / 107 / 15 / 251 / 105); checks_1104/a_ceresis_free_to_assigned.csv | 07_map_decisions (left panel) |
| 28 | Classification rules | classify.py (order), params.py (thresholds), EXPLAINER_depths_classification 2.3 (counts) | K1 (scatter panel) |
| 29 | Changed on 4 Nov / open | DECISIONS 35; class_rule_counts.csv (2 434 / 367 / 198; 2 602 / 237); EXPLAINER 2.3 (deep_mid 627 / 48) | K2 |
| 30 | Depth status | EXPLAINER_depths_classification 1.1–1.3; params.py (UNKNOWN_DEPTH, IF_TOL); checks_1104/c2_depth_status_m5.csv | c2_depth_status (left panel) |
| 31 | Default depths | EXPLAINER_depths_classification 1.4; DEPTHS.md (117, 336) | sections_slide/sec04_23S |
| 32 | Same earthquake, different Mw | EXPLAINER_magnitudes 1–2 (23 710, 13; 0.3–0.5, 0.3–0.4, 0.6) | A1 |
| 33 | Four causes | EXPLAINER_magnitudes 3 | A2 |
| 34 | Targeted correction | EXPLAINER_magnitudes 4–5 | tables |
| 35 | b no longer depends on the floor | ROUND3 §1 | A6 |
| 36 | Rates | v3/compare_floors.csv via EXPLAINER_magnitudes 6 | table |
| 37 | Observed and fitted rates | v2 / v3 real_fits.csv (C4 B2 F3_5.5) | mfd_before_after.png |
| 38 | Completeness in time | ROUND3 §4 | A7 |
| 39 | What the correction does not fix | ROUND3 §1, §3; EXPLAINER_magnitudes 7 | C5 (interface panel, redrawn 4 Nov) |
| 40 | Known issues | EXPLAINER_large_events points 2–6; checks_1104 (b) | — |
| 41 | Questions for you | collected from slides 6, 27, 29, 31, 33, 39, 40; the Pampean cap and the 50 km interface limit from CLASSES.md questions 4–5 | — |
