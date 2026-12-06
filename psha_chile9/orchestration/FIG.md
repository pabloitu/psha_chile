# FIG session

## Brief FIG_01 (24 Nov): figures of the frozen stages (DATA, CAT, STATS)

**Goal:** the paper, supplement and slide figures of the three frozen stages, drawn on the frozen runs with the house style, each from its own script, listed in one manifest. Pablo is auditing these methods now; he and the new deck need the figures. Source, hazard and tornado figures come later (FIG_02).

**Read first:**
- `psha_chile9/CLAUDE.md`, `docs/FIGURE_STYLE.md`, `orchestration/DECISIONS.md` (D-FIG-01 and the rules each figure shows).
- psha_chile8 `FIGURES.md` (the manifest: 100 rows with message, status, script, file) and the code it names (read-only): `plots/colors.py`, `plots/maps.py`, `plots/palettes.json`, `palette.py`; `catalog/fig_classes.py`, `fig_mechanisms.py`, `fig_positions.py`, `sources_figs.py`, `magnitude_check.py`, `classify_check.py`, `figs/rules/rules_fig.py`; `fits/figs.py`, `figs_declustered.py`; `presentations/261116_psha8_results/figs/figs.py` (the restyled deck versions, e.g. the Cabello / Candia comparisons).
- `docs/PORTING_MAP.md`, rows C8, T10, F1, F2.
- The check-figure code already in psha_chile9: `src/psha9/catalog/class_figs.py`, `src/psha9/stats/figs.py`, `planes_figs.py`, `geodetic.py` (figures part).
- Session reports for what each figure must show: `orchestration/archive/` (CAT_1–4, STATS_1–5, DATA_3–4).

**Tasks:**
1. **Plotting module.** Port `plots/` and `palette.py` into `src/psha9/common/plots/`: class palette, basemap (`data/raw/basemaps/basemap_chile_2026-11-21/basemap_gray.tif`, colour `basemap_color_trench.tif`), map frames, outlines (`data/raw/outlines/*_2026-11-22`, Natural Earth), font and sizes from FIGURE_STYLE. `catalog/class_figs.py` and `stats/figs.py` then take the colours from it (only the import changes; no rerun of the stages).
2. **Manifest.** Write `docs/FIGURES.md`, the same columns as psha_chile8's: number (1, 2, … paper; S supplement; D deck only), figure, message, status, script, file. Rows: every psha_chile8 row for data, catalogue, magnitudes, classification, completeness, fits, declustering, planes and depths, plus the candidates the psha_chile9 sessions reported:
   - CAT: conversions per scale; acceptance tests; conversions against regional Mw with forward and published fits (co-authors or supplement only); the Abe pairs (supplement); the Mw ≥ 7 changes against 17g (co-authors); class map, depth below the slab top, band; depth-error kinds and sections (`trials/depth_error/`); calibration figures (`trials/calibration/fig_why15`, `fig_end60`, `fig_mech`, `fig_nodepth`, `withheld`).
   - STATS: FMD panels, completeness, Mc maps, large-event check, b against floor, weight-1, declustered fits, ternary and planes, in-slab depth slices; moment ratio, rule H against the seismic fit, the Mw ≥ 8.5 record check (`trials/stats06_geodetic/record_m85.png`).
   - DATA: overview of areas, footprints, segments and cities; crustal classes; segment map.
   Mark each row's status as psha_chile8 had it (paper / supplement / deck candidate); a row dropped there stays dropped.
3. **Draw them.** One script per figure in `figures/` (`figures/<topic>/<name>.py`), reading only the frozen runs (`data-09`, `cat-15` build, `cat-17` classes, `stats-06`, `stats-09`) and `data/raw/`; output PNG and PDF to `figures/out/<topic>/`. Port the psha_chile8 code where it exists; keep the message, change only paths, colours and the style. First the ones Pablo asked for: the three-panel class maps on the new basemap; the focal-mechanism map (three panels, beach balls by class); the magnitude figures (relations, acceptance, comparison with Cabello and Candia: b against the floor, residuals against depth, the synthetic regression test); the catalogue-rules figure; the source catalogues in space and time; epicentres by depth.
4. **Check sheet.** `figures/out/CONTACT_SHEET.pdf` with every figure, its number and its message, so Pablo can go through them in one file.

**Out of scope:** no change to any run, rule, config of another stage or `data/raw/`; no new analysis. A figure that needs a number no run has (e.g. a psha_chile8-only comparison) is listed with "needs …" and not drawn.

**Defaults:** the house class palette everywhere (the X4 section colours forearc #ffb000, arc #2e8b57, backarc #8c6d1f, Patagonia #c2a5cf are replaced by it); English labels; the gray basemap for maps, the colour one only where the bathymetry matters. List them under "Defaults taken".

**Time:** porting the module about an hour; the figures a few minutes each to draw, longer to port. Tell Pablo before the first full drawing run.

**Done when:** the module exists, `docs/FIGURES.md` lists every row, the figures of task 3 are drawn, the contact sheet exists.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/FIG.md`."

## Report FIG_01 (24 Nov)

### Done
- **Plotting module** `src/psha9/common/plots/` (port of psha_chile8 `plots/` and `palette.py`, D-FIG-01):
  - `colors.py`: class palette, family colours, bands and series, pituPLOTS palettes (`palettes.json` copied), depth colours, `apply(size)` (Ubuntu, 7 pt page / 16 pt slide), `darkgrid`, `tones`.
  - `maps.py`: map frames on the gray or colour basemap of `data/raw/basemaps/basemap_chile_2026-11-21/`, north/south halves, the three-panel UTM frame of the mechanism map, marker sizes, Natural Earth outlines, legend handles, and beach balls drawn without obspy.
  - `__init__.py`: run folders and output paths from the new `config/fig.yaml`, `save` (PNG + PDF), `events()`.
  - `catalog/class_figs.py` and `stats/figs.py` now import `CLASS` and `FAMILY` from it (only the import changed; no stage rerun).
  - `tests/test_plots.py`: palettes, depth colours, sizes and halves, beach-ball quadrants (thrust, normal, dextral). All 48 tests pass.
- **Manifest** `docs/FIGURES.md`: 64 rows in the psha_chile8 columns (data, catalogue, magnitudes, classification, completeness, fits, declustering, planes and depths), with the psha8 statuses kept and the psha9 candidates added.
- **Figures**: 38 scripts in `figures/{data,catalog,stats}/`, plus three shared loaders. 47 rows drawn or shown, 17 listed as "needs …" or "to draw".
  - All of Pablo's first list is drawn: class maps on the gray basemap, the mechanism map, the magnitude figures (relations, acceptance, the Cabello/Candia b-floor and residual-depth comparisons, the synthetic regression test), the rules figure, the source catalogues in space and time, and epicentres by depth.
- **Contact sheet** `figures/out/CONTACT_SHEET.pdf`, built by `figures/contact_sheet.py` from the manifest. Page 1 is an index. Then one page per figure with its number, message and status; trial and check figures that were not redrawn are marked in red. The last pages list the rows that are not drawn.

### Outputs (run ids, paths)
- Reads: `data-09`, `cat-15`, `cat-17`, `stats-06`, `stats-09` (as in `config/fig.yaml`) and `data/raw/`. Candia and Macedo (2026) is also read from `refs/candia_2026_supp_b.xlsx`; see Defaults.
- Code: `src/psha9/common/plots/`, `config/fig.yaml`, `figures/data/*.py`, `figures/catalog/*.py`, `figures/stats/*.py`, `figures/contact_sheet.py`, `tests/test_plots.py`.
- Docs: `docs/FIGURES.md`.
- Figures: `figures/out/data/`, `figures/out/catalog/` (class sections in `figures/out/catalog/figs/sections/`), `figures/out/stats/`. That is 53 PNG and 39 PDF; the slide versions are PNG only.
- Contact sheet: `figures/out/CONTACT_SHEET.pdf` (26 MB).
- Cache: `figures/out/cache/candia_macedo.csv`. `figures/out/` is git-ignored.

### Figures to look at (paths, and what to compare with)
- `figures/out/catalog/class_bands.png` (figure 1, three latitude bands in the mechanism-map frame) and `class_maps.png` (supplement, one panel per family): compare with psha_chile8 `catalog/FIGURES/classes/maps.png`.
- `figures/out/catalog/mechanisms.png`: compare with psha_chile8 `catalog/FIGURES/maps/mechanisms_utm.png`. It has 614 beach balls (50 from the ISC-GEM literature), 47 circles and 41 labels. In-slab balls now take the sub-class colours.
- `figures/out/catalog/mw_b_floor.png`: compare with the deck's `fig_bstab.png` and psha8 `test1_b_floor.png`.
  - From 1976, our b range over floors 4.7–5.8 is 0.08; Cabello's is 0.24 and Candia's 0.14.
  - Declustered Mw ≥ 5.0 per year: ours 43–55, theirs 64–102.
- `figures/out/catalog/mw_residual_depth.png`: compare with psha8 `compare_residual_depth.png` and `residual_depth.png`.
- `figures/out/catalog/mw_synthetic.png`: compare with psha8 `test9_synthetic.png`. With a floor on the measured reference, over Mw 4.5–6.0:
  - inverse fit: within 0.05;
  - forward least squares: 0.26 off;
  - orthogonal: 0.14 off.
- `figures/out/catalog/mw_conversions.png`, `mw_relations.png`, `mw_acceptance.png`: compare with the deck's `fig_conv.png` and the CAT check figures (cat-15 itself has no figs folder).
- `figures/out/catalog/catalog_rules.png`: compare with psha8 `catalog_rules.png`. It now follows the psha9 orders: the network box 18–36° S, ComCat and the local networks last outside the network, and low-quality depths last.
- `figures/out/stats/completeness_table.png`: new, the psha8 figure-2 candidate, with the stats-06 tables.
- `figures/out/stats/*.png`: the same drawings as `runs/stats/stats-06/figs/` (and `stats-09/figs/moment_ratio.png`), redrawn from the run tables. They should match those by eye.

### Decisions with Pablo (in his words)
- Figure 1 class map (question 1): "Three latitude bands". `class_bands` is numbered 1 in `docs/FIGURES.md`, next to the mechanism map; `class_maps` moves to the supplement. Contact sheet rebuilt.
- Map extent (question 2): "Keep 65° W". The catalogue maps stay at 76.5–65.0° W; no basemap extension.

### Defaults taken
- Catalogue maps run from 76.5° W to 65.0° W, not to 60° W: the basemap's content ends at 65.1° W. That leaves 403 events of Mw ≥ 4.5 off the maps (236 deep-focus, 100 crustal outside the area, 63 intermediate in-slab; 9 of Mw ≥ 7). The source maps use 80–65° W but count events in the full box.
- Fonts: `apply(7)` for page figures and `apply(16)` for slides. `apply` resets rcParams first, because the CAT figure module sets its own at import.
- `darkgrid`: the pituPLOTS values (background 0.9, white grid), with tick sizes scaled to the font.
- Beach balls come from my own routine in `psha9.common.plots.maps.beach` (lower hemisphere, equal area), tested. obspy is not in the psha9 environment, and the brief allows no installs.
- The mechanism map's label-dragging mode (EDIT) is not ported: it wrote positions into `named_events.csv`, which is now `data/raw`.
- Mechanism map colours:
  - In-slab beach balls take the sub-class colours, not psha8's single in-slab colour.
  - Deep-focus events are drawn as intermediate.
  - Crustal events outside the area are drawn as forearc or backarc, split at 70° W as in psha8.
- The house class colours replace the X4 section colours in `figures/data/crustal_classes.py`. `data_processing/figs.py` still has its own copy and is unchanged; see Requests.
- Candia and Macedo (2026) is read from `refs/candia_2026_supp_b.xlsx`, because it is not in `data/raw`. Its duplicate rows (flag 1) are left out as psha8 did. The csv is cached in `figures/out/cache/`.
- STATS figures are drawn by the psha9 check-figure functions (`stats/figs.py`, `extend.py`, `planes_figs.py`, `geodetic.py`), fed from the run tables. They keep their own rc, which FIGURE_STYLE was written from. Their `save` is redirected to `figures/out/stats/`.
- Class sections go to `figures/out/catalog/figs/sections/`, because the CAT function builds its own sub-path.
- Figure 3 (b against the floor) leaves out the "forecasted Mw ≥ 7" panel of psha8 test 7 and the native-magnitude curve of test 1. The acceptance and large-event figures cover them.
- `mw_relations`: one tol_muted colour per depth group; the CAT greys were hard to tell apart.
- Segment map: latitude ranges only, without segment names (the trial named five of the seven).
- The completeness-table figure draws the tables of the interface margin, an in-slab unit and a crustal unit as the three family tables. The in-slab and crustal units share one table each.
- Rows with two files keep one script: Mw ≥ 4.5 and 6.5 (`classes_ns`, `positions`); paper and slide (`rules`).
- Output at 300 dpi (slides 200), PNG and PDF. The empty folders `figures/paper`, `presentation` and `supplement` are left as they were.

### Questions for Pablo
1. Answered (see Decisions). (figure content) Which reading of "three-panel class maps" should go in the paper? I drew both:
   - one panel per family, with the shared events grey (`class_maps`, a full page tall);
   - all classes in the three UTM bands of the mechanism map (`class_bands`).

   Recommendation: `class_bands` in the paper next to the mechanism map, since it uses the same frame and scale. `class_maps` in the supplement, as it carries the "how many events are shared" message.
2. Answered (see Decisions). (figure content) Should the catalogue maps reach 60° W, to show the deep-focus and backarc events east of 65° W (9 of Mw ≥ 7)? Recommendation: no. They enter no source (D-IS-11), and 65° W keeps the panels narrow. If yes, DATA has to extend the basemap.

### Requests for other sessions
- DATA: add the Candia and Macedo (2026) catalogue (supplement B) to `data/raw` as a comparison input, with a README row, so that figures stop reading `refs/`.
- DATA: `data_processing/figs.py` can take its class colours from `psha9.common.plots`; its comment waits for this module.
- Orchestrator (the stages are frozen): the FMD panels, the declustered FMDs and rule H with their 95 % bands cannot be redrawn from the runs. The runs keep fit summaries only, not the bootstrap replicates of b, rate and corner or the binned weighted counts.
  - If a STATS run ever writes those (for example `fits_boot.npz` and `fmd_counts.csv`), FIG redraws these figures from them.
  - Until then, the check figures in `stats-06/figs` and `stats-09/figs` are the paper versions. They are in the house style.

### Learnings (proposed lines)
- The gray and colour basemaps have content only to 65.1° W; maps that reach the collection box's east edge (60° W) show a white band.
- obspy is not in `psha9`; beach balls come from `psha9.common.plots.maps.beach`.
- Stage figure functions write through a module-level `save(fig, out / name)`, which FIG redirects. A new figure function should take its output path, not build it from the run folder.
- STATS runs keep fit summaries only: a figure with bootstrap bands cannot be redrawn from a run.

### Left to do
- Draw the rows marked "to draw" in `docs/FIGURES.md`:
  - magnitude − measured Mw against size;
  - Jujuy nest;
  - Liquiñe–Ofqui intra-arc events;
  - depth sources per period, with the schematic;
  - large events per era (intermediate in-slab);
  - in-slab sections with the cell hypocentres;
  - depths against Riedel-Hornig (`stats-06/depth_cells_rh.csv`).
- FIG_02: sources, faults, hazard and tornado figures.

## Brief FIG_02 (24 Nov): figure audit. Collect every version, Pablo picks, then redraw

**Why:** FIG_01 redesigned the figures, and no file says which version of each figure Pablo last settled. Versions are spread over psha_chile8, the deck, the psha_chile9 runs and trials. The deck is not the master (Pablo: "the deck sucks"). Nobody guesses the master: Pablo picks it, figure by figure, from a sheet that shows every version.

**Part A: the audit sheet. Draw nothing new.**
1. Move FIG_01's output to `figures/out/_fig01/` (do not delete).
2. For each figure topic (list below), collect every existing image of it from:
   - psha_chile8 `catalog/FIGURES/`, `fits/FIGURES/`, `fits/figs/`, `explore/*/figs/`, `model/*/figs/`, `gmm/figures/`;
   - `presentations/261116_psha8_results/figures/` and `presentations/261104_catalog_review/`;
   - psha_chile9 `runs/data/data-09/figs/`, `runs/catalog/cat-04/figs/` (build figures), `runs/catalog/cat-17/figs/`, `runs/stats/stats-06/figs/`, `runs/stats/stats-09/figs/`;
   - psha_chile9 `trials/*/` (any PNG);
   - `figures/out/_fig01/`.
3. Build `figures/out/AUDIT.pdf`: one page per topic, the versions side by side at the same height, newest on the right. Under each: a letter (A, B, C …), the path, the file date, and the script that made it if you can find it by file name (else "script not found"). Page number = topic number.
4. Write `figures/out/AUDIT.md`: the same list as a table (topic, letter, path, date, script), with an empty column "Pablo".
5. Nothing may be missing. Do not rely on the folder list of step 2 alone: run a search for every image (`*.png`, `*.jpg`, `*.jpeg`, `*.pdf`, `*.svg`) under `psha_chile8/`, `psha_chile9/` (without `refs/` and `data/raw/basemaps/`) and `presentations/` (all decks), and under any older folder Pablo names (`psha_chile6`, `psha_chile7`). Save the full list as `figures/out/AUDIT_all_files.csv` (path, date, size, topic or "unassigned"). Every file gets a topic or goes on the last pages of the PDF, "Unassigned", as thumbnails with path and date. Per-run copies of the same check figure (cat-03 … cat-16, stats-01 … stats-07) are listed in the csv but only the newest goes on the topic page. Report the counts: files found, on topic pages, unassigned, older copies skipped.
6. Stop. Tell Pablo the PDF is ready. He answers per topic: the letter of the master, and what to change in it (or "drop").

Topics: class map; class map per family; mechanisms map; epicentres by depth; source catalogues (maps); source catalogues (time); catalogue rules; conversions to Mw; b against the fit floor (ours, Cabello, Candia); residuals against depth and size; their Mw minus ours; synthetic regression test; acceptance tests; CSN outliers; interface band; sections by class; depth sources and depth errors; magnitude errors; calibration (why 15 km, end at 60 km, mechanism rule, no-depth shares); class sensitivity; Jujuy nest; Liquiñe–Ofqui events; Mc(t); historical completeness; Mc maps; completeness table; FMD per class; FMD interface segments; declustered fits; declustering scores; fits against Cabello and Candia; large-event check; b against floor per unit; weight-1; pads; ternary and nodal planes; in-slab depth slices and sections; crustal cells; areas overview; crustal classes; segments map; moment ratio; rule H; record check Mw ≥ 8.5; GMM data, residuals, ranking, bias, large events, sets. Add a topic if you find figures that fit none.

**Part B: redraw, only after Pablo's picks are written in `AUDIT.md`.**
6. For each topic: take the script of the picked master, copy it into `figures/<topic>/`, change the data paths to the frozen psha_chile9 runs, apply only the changes Pablo wrote. Nothing else changes: basemap, extent, colours, sizes, fonts, legend, layout stay as in the master.
7. Show each result next to its master (`figures/out/compare/<name>.png`), in batches of about five. Pablo answers by number.
8. `docs/FIGURES.md` becomes the registry: one row per figure with the master, the script, Pablo's changes, the psha_chile9 file and the date he said ok. Only those rows count as settled.
9. The plotting module follows from the picked masters (their `plots/` code copied, not rewritten). Check that `catalog/class_figs.py` and `stats/figs.py` still get the same colours as before FIG_01.

**Out of scope:** runs, rules, other stages, `data/raw`, references, any design choice not written by Pablo.

**Time:** Part A is file collection and tiling, well under an hour. Part B depends on the picks.

**Report:** below this brief. Last chat line: "Report written to `orchestration/FIG.md`."

## Report FIG_02, part A (24 Nov): the audit sheet

### Done
- FIG_01's output moved to `figures/out/_fig01/` (catalog, data, stats, CONTACT_SHEET.pdf; nothing deleted). `figures/out/cache/` stays where the FIG_01 scripts read it.
- Every image of the folders the brief names collected into 63 topics: the 50 topics of the brief in its order, plus 13 added topics for figures that fit none (comparison with 17g, basemap and outline, fitting methods, crustal faults, crustal background, crustal faults in the model, multi-fault ruptures, in-slab model, interface model, hazard, tornado, logic tree, tectonic setting). 820 files in all; no topic is empty.
- `figures/out/AUDIT.pdf`: 63 pages, A3 landscape, page number = topic number. Versions side by side at the same height per row (several rows when a topic has many), oldest left, newest right; under each a letter, the path, the file date and the script.
- `figures/out/AUDIT.md`: the same 820 rows as a table (topic, letter, path, date, script, Pablo), then the list of what was not tiled and why.
- Built by `figures/audit.py` (new; no existing script was changed, nothing was redrawn). Rerun: `python figures/audit.py` (about two minutes).

### Outputs (run ids, paths)
- `figures/out/AUDIT.pdf` (73 MB), `figures/out/AUDIT.md`, `figures/audit.py`, `figures/out/_fig01/`.
- Reads only image files and the two manifests (`psha_chile8/FIGURES.md`, `docs/FIGURES.md`); no run is read.

### Figures to look at (paths, and what to compare with)
- `figures/out/AUDIT.pdf`, topic by topic. The letters go from the oldest file (left) to the newest (right); the psha_chile9 versions (runs, trials, `_fig01`) are therefore on the right of each page.

### Decisions with Pablo (in his words)
- None yet. Part B waits for the picks in `AUDIT.md`.

### Defaults taken
- The script of a file is the manifest's where the file is listed there (both manifests), else the plotting file that names the file stem; where only a prefix of the stem is found (names built from a variable, e.g. `mfd_A_cm_2026-11-15` → `f"mfd_{...}"`), the script is marked "(by prefix …)". 104 files have "script not found": the deck copies and jpg exports (the 16 Nov deck's `fit_*`, `haz_*`, `cat_*.jpg`, the 4 Nov deck's `bem_*`, `gf_*`, `tect_*`), five crustal `summary/` figures and two GMM figures. The psha_chile8 hazard scripts build their names from the city, so the tornado and curve images of the deck stay unmatched.
- One section (30.30° S) stands for each set of 14 class sections (cat-17, `_fig01`, trials t1–t3, sections_topo); the caption says "1 of 14 sections".
- Not tiled, listed at the end of `AUDIT.md`: the 102 slide renders of the 4 Nov deck (`check/p-*.png`) and its `gfz_p*.png` renders of an older deck (`gfz_p37_crop` kept under logic tree), the 40 single-case plots of `trials/calibration/cases/`, the 196 per-scenario rupture pictures of the crustal model, the NonLinLoc and tomography package images, logos, and the PDF twins of PNG files (`faults_labeled.pdf` of the 4 Nov deck has no PNG and is not shown).
- Dated versions of the same check figure (psha_chile8 `fits/figs/2026-11-1*/`, `model/inslab/figs/2026-11-1*/`, `model/crustal/figs/*_2026-11-1*`) are all shown; they make the FMD, in-slab and crustal pages crowded, so the tiles are small there. Zoom in the PDF viewer.
- The deck figure names were read against `pres.tex` to place them: `fig_test3` and `fig_large_ours` under large-event check, `fig_fmd` under fits against Cabello and Candia, `fig_mw` under their Mw minus ours, `fig_sigma` under magnitude errors, `fig_depth` under depth sources, `fig_completeness` under Mc(t); of the 4 Nov deck, `large_events` and `mag_M3_source_mix` under source catalogues (time), `mag_A1`, `mag_A2`, `mag_A4` under conversions, `mag_A5` under their Mw minus ours, `mag_A6` under b against the floor (ours, Cabello, Candia), `mag_A7` and `v3_C1` and `mc_windows` under Mc(t), `mfd_before_after` under fits against Cabello and Candia, `cls_K*` and `cat_map_decisions*` under class map.
- `class_depth` (depth below the slab top) is under interface band; `class_shares` (no-depth shares) under calibration; `cat_map_m7` under mechanisms map; `trials/q74` under class sensitivity; `stats04/a_bseg` and `trials/crustal_b` under b against floor per unit; `stats04/c_*` under ternary and nodal planes; `stats04/d_moves` and `trials/stats_a_e` under fitting methods.
- `presentations/261124_psha9_catalog_gmm/figures/` is not in the brief's list and was not collected: it holds copies (24 Nov) of the psha_chile9 run and trial figures under new names.

### Questions for Pablo
- None (Part A is file collection).

### Requests for other sessions
- None.

### Learnings (proposed lines)
- The deck scripts (`presentations/*/figs/*.py`) and the psha_chile8 hazard scripts build file names from variables; a figure's script cannot always be found from the file name alone.

### Left to do
- Part B after the picks: for each topic, the master's script into `figures/<topic>/`, paths to the frozen runs, only Pablo's changes; comparisons in `figures/out/compare/`; `docs/FIGURES.md` as the registry; the plotting module from the picked masters.

## Report FIG_02, part A, picks (26 Nov): the selection

### Done
- Picks for topics 1 to 42 written in `figures/out/AUDIT.md` with Pablo in chat (24 to 26 Nov); topics 43 to 63 filled with suggested picks, marked "suggested" in the Pablo column, for Pablo to confirm. Every row now carries keep or drop; 212 of 820 kept.
- `figures/out/KEPT.md`: the kept figures grouped by the first-guess use (paper 23, supplement 65, slide 28, analysis 75, 24 of topics 1 to 17 not yet classified). Pablo places each figure finally.
- Redrawn on request while picking, scripts in `figures/catalog/` (psha9 code, outside trials): `mw_errors.py` (18, two panels, weight formula in the x label), `depth_weight.py` (17 K right panel, an event with its error on the Gaussian, "slab interface"), `calibration.py` (19 D, E, F, I, J in the house style), `lofs_events.py` (22 C and D: Aysén 1960 at the Centennial epicentre, one blue, no agencies, legend circles 1.25×). Outputs in `figures/out/catalog/`.
- Slide set of 24 Nov (22D, 36AK arc, 57 L, N, X, LOFS MFDs, 63A, Istanbul BEM figures) in `figures/out/quick_2026-11-24/`, zipped as `figures/out/lofs_slides_2026-11-24.zip`; scripts in `figures/presentation/quick_2026-11-24/`.

### Decisions with Pablo
- "Im actually gonna select figures only, then we classify and we format them better" (24 Nov): picks are keep or drop; use and formatting come after.
- Use classes: paper, supplement, slide, analysis, backup.
- 27 X paper, "but the minimaps must be those of R, S or T"; 28 R "try making it two rows (4 columns + one long column for the legend and map)".
- 36 AK: grey background as the other figures; "a Kaverina plot would also be informative as the ternary".
- 39 and 41 maps on the new basemap; 41: the historical rupture bars of F go with every segment map, no grey panel background.
- 22: Aysén 1960 drawn at the Centennial epicentre (western master fault); "things will be re-run with the latest catalog as long as the code is settled".

### Defaults taken
- Rows Pablo did not name in topics 1 to 17 marked "drop (not picked)".
- 22 B and E, 27 B moved to topics 57 and 63 in the notes; 26 A to F noted as belonging to 15.
- The redraws read the psha_chile8 tables and catalogue of 16 Nov (B9, calibration trials, frozen catalogue); Part B ports them to cat-17 and stats-09.

### Questions for Pablo
1. Aysén 1960 epicentre: the override in `data/raw/catalog/manual/overrides_A6.csv` (rows 112, 113) still moves it to ISC-GEM. Keeping the Centennial position in the figures means reversing those rows in the catalogue; a science call on a Mw 7.7 against Bondár's quality-A relocation. Recommendation: reverse, with Pablo's reason as the source, by the CAT session.

### Requests for other sessions
- CAT: reverse the Aysén 1960 lon and lat override rows if Pablo confirms (above).

### Left to do
- State saved 26 Nov. The audit sheet is complete: `figures/out/AUDIT.md` (every row keep or drop, picks 1 to 42 Pablo's, 43 to 63 suggested), `figures/out/KEPT.md` (kept figures by first-guess use). Do not rerun `figures/audit.py`: it rebuilds AUDIT.md and loses the picks.
- Pablo confirms the suggested picks of 43 to 63 and places the kept figures in paper, supplement, slide, analysis (the use column of AUDIT.md).
- Part B as in the brief: for each kept topic the master's script into `figures/<topic>/`, on cat-17 and stats-09, with the notes in the Pablo column of AUDIT.md as the formatting changes (minimaps for 27 X and 28 R, Kaverina alternative and darkgrid for 36 AK, new basemap and rupture bars for 39 and 41, class colours for 35 G, legends for 33, the Mw 7.2 single-fault model on top in 57 X). The four scripts in `figures/catalog/` and the slide scripts in `figures/presentation/quick_2026-11-24/` are the starting points; they still read psha_chile8 inputs.
- Nothing committed: `figures/` and `orchestration/FIG.md` are untracked. Pablo commits.

## Brief FIG_03 (27 Nov): the kept figures of the closed base, on the final runs

**Goal:** DATA, CAT and STATS are closed (D-ORC-05), so their figures can be made final now. Draw the figures Pablo kept in the audit on the final runs, with his notes and nothing else, show each next to the version he kept, and record the approved ones. From now on this step is part of closing every stage.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (D-FIG-02, D-ORC-05); `docs/FIGURES_audit_picks_2026-11-26.md` (the picks: the rows not dropped, with Pablo's notes in the "Pablo" column and the use in the last column; `figures/out/AUDIT.md` is the same file, do not rerun `figures/audit.py`) and `docs/FIGURES_kept_2026-11-26.md`; `docs/FIGURE_STYLE.md`.

**Scope:** topics 1–44, the rows whose use is paper or supplement (slide and analysis rows only where Pablo's note asks for a change). Topics 45–63 (GMM, faults, sources, hazard, tornado, logic tree) wait for their stages.

**The one rule:** a figure is the kept version with the final data. Take the script that made the kept file (the "script" column; for a kept `_fig01` file it is the script in `figures/<topic>/`; for a kept run figure it is the stage's figure function), point it to `runs/data/data-09`, `runs/catalog/cat-22` (build) and `cat-23` (classified), `runs/stats/stats-11` (`config/fig.yaml`), and apply only what Pablo wrote in his note. Basemap, extent, colours, sizes, fonts, legend and layout stay as in the kept version unless his note changes them. No redesign, no "improvements". If a note is unclear, or two kept versions of one topic compete (topics 8–17 have several kept rows and no master), ask Pablo which one, in one line, before drawing.

**Known cases:**
- Eight catalogue figures of the final runs are not the kept design, because the CAT stage draws its own older check figures: class map (kept: `class_bands`, topic 1 M), epicentres (kept: `positions_m45`, 4 E), conversions (kept: `mw_relations`, `mw_conversions`, topic 8), acceptance and converted vs regional (topic 13), interface band, depth below the slab, shares (topics 15, 19). Draw the kept ones from `figures/catalog/`; leave the CAT check figures as they are.
- Notes to apply: 1 M and 2 B (magnitude scaling, legend labels; 2 B legend inside the map); 4 E (legend inside the right panel; slide version); 5 C (bigger fonts, less pad); 6 F (remove "(stretched …)"); 27 X (minimaps as R, S, T); 28 R (two rows of four panels, a fifth column with the map over the legend); 33 V (legend); 35 G (class colours); 36 AK (darkgrid; a Kaverina diagram as the alternative, both shown); 39 and 41 (new basemap; the rupture bars of 41 F beside every segment map; no grey panel); 25 E (new basemap).
- The redraws made during the audit (`figures/catalog/mw_errors.py`, `depth_weight.py`, `calibration.py`, `lofs_events.py`) still read psha_chile8 inputs: move them to the final runs. Aysén 1960 is now at the Centennial epicentre in `cat-22`.
- STATS figures with bands: `stats-11` has `fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv`.

**Steps:**
1. First figure only: the class map (1 M) with its note. Make `figures/out/compare/class_bands.png`: the kept version left, the new one right, same height. Show Pablo and wait for "ok".
2. Then in batches of about five, each with its side-by-side in `figures/out/compare/`; Pablo answers by number: ok, or what to change.
3. Outputs: `figures/out/<topic>/` (PNG and PDF).
4. Registry: rewrite `docs/FIGURES.md` from the picks: one row per kept figure with topic, use, the kept version, the script, Pablo's note, the final file, and the date he said ok (empty until he does). Sessions read it before drawing any figure.

5. Make it final (after Pablo's ok on a figure):
   - copy the approved PNG and PDF to `figures/paper/`, `figures/supplement/` or `figures/presentation/` by its use (these folders are in git; `figures/out/` is not), named `<topic number>_<name>`;
   - the script that made it stays in `figures/<topic>/`, one script per figure, reading only `config/fig.yaml` and the runs; its row in `docs/FIGURES.md` gets the script path, the runs it read and the approval date;
   - `figures/make_all.py`: redraws every approved figure of the registry in one command, so the whole set can be rebuilt and compared;
   - an approved script is not edited again without Pablo asking; a change he asks for later is a new approval date in the registry.

**Out of scope:** runs, rules, configs of the stages (only `config/fig.yaml`), `data/raw`, the stage check figures, topics 45–63, any design choice Pablo did not write.

**Time:** minutes per figure; say before a batch that takes longer.

**Report:** below this brief. Last chat line: "Report written to `orchestration/FIG.md`."

### Report FIG_03 (27–29 Nov)

**Done**
- The registry `docs/FIGURES.md` rewritten from the audit picks (27 Nov); 63 rows have an ok date: 45 of 27 Nov, 1 of 28 Nov (1 N, the margin cartoon), 17 of 29 Nov. Every dated row has its script in `figures/<topic>/`, its output in `figures/out/` and its final copy by use; `figures/make_all.py` redraws the dated rows.
- 29 Nov: 29 B declustered rates (stats-11, four methods, GK variants as small marks); 30 C nearest-neighbour distances (two panels); 33 P segment b; 33 N/O crustal b (the trial's profile likelihoods and arc refits redone on stats-11); 37 AH/AI in-slab sections (restyled, four trial styles shown, style A chosen and refined); 39 N zoom 45–47° S; 39 F/G/H/I areas (Scotia–Antarctic, northern end, half-height arc, arc north) on the house basemap; 41 F this study against GEM, Martin 1990 and psha_chile8 as bar columns; 41 P (new) the full margin in two panels with the ruptures; 31 B, 32 G, 32 I the Cabello and Candia comparisons on the psha_chile8 P1 tables; 1 N the margin cartoon (28 Nov).
- 41 G and 41 J drawn on data-09 and set aside by Pablo (registry note; scripts left undated).
- `figures/make_all.py` run end to end on 29 Nov after the last approval: 57 scripts, every one of the 63 dated rows redrawn and its final copy refreshed (70 files), no errors (`figures/out/make_all.log`; the PROJ database lines are the usual warnings).
- Shared helpers: `figures/style.py` (house legend box), `figures/data/seg_common.py` (segment cuts, GEM outlines, interface counts, rupture lanes copied from the approved `segments_map.py`), `figures/data/arc_common.py` (crustal events, typed mechanisms, volcanoes), `figures/compare.py` (side-by-sides).

- 1 Dec, block A of `figures/QUEUE.md` (the undated rows, by blocks): topics 36 and 37 drawn on stats-11 / cat-22 / cat-23 and approved ("Register all"): 36 A, D, F (copied), V–AB, AF, AG, AH, new 36 AL (arc north of 19.1° S); 37 H, AD, AG, new 37 AS (matched events). `figures/make_all.py 36 37` ran clean. New scripts in `figures/stats/`: `npd_classes.py`, `kaverina.py` (the 36 AK diagram, copied), `mech_common.py`, `mech_ace.py`, `mech_planes.py`, `npd_arc.py`, `npd_reps.py`, `npd_strikes.py`, `inslab_bench.py`, `inslab_depth_hist.py`, `inslab_sections_events.py`. Trial, not used: `trials/arc_split/split20.py`.

- 1 Dec, rest of block A: 24 A, 26 G, 29 AD, 32 F, 43 B, 43 C drawn on stats-11 / cat-23 / data-09 in the house style and registered; `figures/make_all.py 24 26 29 32 43` ran clean. New scripts in `figures/stats/`: `large_events.py` (24 A, 26 G, 32 F), `declustered_margin.py`, `geodetic_rules.py`, `geodetic_gem.py`; drawn and not registered: `table_choice.py` (27 U, imports `trials/stats_a_e/alt.py`), `geodetic_margin_segments.py` (42 A), `geodetic_deficit.py` (42 C, set aside).

- 1 Dec, block B, topic 59 on `if-05` (config/fig.yaml now names `interface: if-05`, `inslab: is-04`, `crustal: cr-21`, the runs after the tornado, STATUS 1 Dec): 59 A, H, I, J drawn in the house style from the run's NRML lists and tables and registered; scripts in `figures/interface/` (`if_common.py`, `if_mfds.py`, `if_closure.py`, `if_n8.py`, `if_antarctic.py`).

- 1 Dec, block B, topic 58 on `is-04`: 58 AH (paper), T (supplement, all declusterings and nearest neighbour alone), U (supplement) and W (analysis) registered; 58 V and AJ set aside (AJ duplicates 37 AH/AI); 58 I folded into T. Scripts in `figures/inslab/` (`is_common.py`, `is_pattern.py`, `is_kernel.py`, `is_depth_maps.py`, `is_mfd.py`; `is_sections.py` drawn, set aside).

- 1–2 Dec, block G (CAT leftovers, one row at a time with Pablo): redrawn and registered: 9 G, 10 F, 10 G, 14 A, 17 M, 17 O, 19 L, 21 A, 23 D, 23 E (analysis), 20 D (supplement: the classification sensitivity rerun on cat-23, 12 rows, `figures/catalog/class_sensitivity.py`, the stage's classifier in memory); kept as is: 15 B (backup), 15 D, 19 D, 19 E, 19 F, 19 I, 19 J (analysis); set aside: 9 F, 10 E. 22 B and E wait for topic 57.

- 2 Dec, block F (context and side figures, one row at a time): redrawn and registered: 8 H, 8 M, 51 D, 51 G, 53 C (analysis), 53 T, 53 U (supplement), 53 W (analysis); copied as is: 1 C (backup), 27 B, 63 A, 63 B, 63 E (presentation), 52 F, 53 X, 53 Y (analysis). Block F is done. Scripts in `figures/catalog/` (`mw_relations_compare.py`, `mw_fit_direction.py`, `compare_17g_m7.py`, `compare_17g_classes.py`) and `figures/stats/` (`stationarity.py`, `fit_methods.py` with four methods copied from psha_chile8 fits/gr.py, `fit_methods_synth.py` from psha_chile8 fits/tables/synth_methods.csv, `inslab_period.py` importing trials/stats_a_e/alt.py). What remains undated waits for CR, GMM and HAZ (blocks C, D, E of figures/QUEUE.md), or was set aside by Pablo. `figures/make_all.py` run end to end on 2 Dec after the last approval: 99 scripts, all 132 dated rows redrawn and their finals refreshed, exit 0, no errors.

- 2–3 Dec, block C (crustal, on `cr-21`), reviewed with the PDF `figures/out/review/block_C_review.pdf` (42 items) and closed 3 Dec ("Yes, close block C"). Redrawn and registered: 54 L (database A over CHAF), 54 U (A over B, analysis), 54 X (the model's faults by class, paper), 54 M (MASCSN slip rates by group, analysis), 55 R (kernel, nearest neighbour and all options), 55 S (pattern, paper), 55 V (NN and GK tagged), 56 BN (single faults of the three databases as bands), 56 BH (count test), 56 BG (the join per region, paper), 57 L (sketch, slide), 57 P (folder of every multi-fault rupture, longest first: 118 allowed, 24 removed by the Coulomb filter); new rows 54 AA (margin-parallel slip and sharing factor), 57 AD (SHERIFS story, 10 figures), 57 AE (inversion story, 11 figures), 57 AF (the Liquiñe–Ofqui model, SHERIFS and inversion, paper; per bin in the supplement), 57 AG (both methods on one axes), 57 AH (method × scaling law). Copied as is: 22 B (the run's mf_map), 54 H, 54 P, 55 K, 56 BI, BJ, BK, new 54 Z (partition against latitude), 56 BW (coupling), 57 AI (cr-20 unspent slip). Set aside: 35 A, 54 V, 55 U, 56 BL/BP, 57 X; folded: 22 E, 55 F, 56 BO/BQ, 57 N/AA/AB/S. Scripts in `figures/crustal/` (`cr_common.py`, `fault_maps.py`, `mascsn_slip.py`, `slip_profile.py`, `background.py`, `lofs_single.py`, `count_test.py`, `join_regions.py`, `mf_sketch.py`, `ruptures.py`, `sherifs_story.py`, `inversion_story.py`, `lofs_methods.py`, `lofs_laws.py`). `figures/make_all.py` now copies a folder output whole (57 P, AD, AE). Item 42 (the CR_03 partitioned rates) is a supplement table, no figure. `figures/make_all.py 54 55 56 57` ran clean on 3 Dec (13 scripts, exit 0, `figures/out/make_all_block_c.log`); 160 rows are now dated, every block C final file checked present.

**Outputs**
- Finals (2 Dec): `figures/paper/` 17, `figures/supplement/` 27, `figures/presentation/` 18, `figures/analysis/` 76, `figures/backup/` 3 (png or jpg, with pdf for paper and supplement); names `<topic>_<name>`; 132 dated registry rows (`docs/FIGURES.md`), all redrawn by `figures/make_all.py` on 2 Dec (99 scripts, no errors).
- Side-by-sides for Pablo: `figures/out/compare/` (kept left, new right).
- The queue of the undated rows by blocks: `figures/QUEUE.md` (A, B, F, G done; C, D, E wait for CR, GMM, HAZ).
- New script folders: `figures/interface/` (59), `figures/inslab/` (58); new scripts in `figures/catalog/` and `figures/stats/` listed under Done by day.
- Runs read: data-09, cat-22, cat-23, stats-11, if-05, is-04 (`config/fig.yaml`; `crustal: cr-21` named, not yet read); psha_chile8 tables for 9 G / 8 H (P1, 16 Nov), 53 U (fits/tables/synth_methods.csv) and the 17g catalogue (51 G); trial code imported unchanged: `trials/stats_a_e/alt.py` (27 U, 53 W).

**Figures to look at**
- All approved; the compares in `figures/out/compare/` show each against its kept version. The ones that changed most from the kept design, at Pablo's request: `37_inslab_sections_north|south.png` (style A, class-coloured events, blue seismogenic depth, amber/green/purple slices, single layer), `41_seg_gem.png` (the GEM comparison as bar columns beside our map), `figures/out/data/margin_ruptures.png` (new).
- 1–2 Dec: the redraws Pablo shaped most: `36_np_*` (Kaverina and beach balls), `20_class_sensitivity` (rerun on cat-23), `51_compare_17g_classes` and `51_compare_17g_m7` (the causes written in), `53_fit_methods` (rerun on stats-11), `58_is_pattern`, `08_mw_relations_compare`, `08_mw_fit_direction`.

**Decisions with Pablo (29 Nov, his words)**
- 30 C: "make it double panel with the clusters delimitation rescaled space/time axis".
- 37 AH/AI: "These figures are interesting, but ugly. Can you try different, more stylized, sections"; "No, the smoothed densities are ugly. First, nice on putting the interface end... We could also place the inslab shallow/intermediate color bars. Please come with multiple alternatives. The main idea ... is that we show our depth-weights are consistent to where the seismicity is located"; "I think we will have to stick with the A type. ... Maybe remove the interface, and just split inslab bars. Change the shaded % of the slab to a different color. Plot the earthquakes as the color of their classes (only inslab plotted). Try a different color palette for the 3 lvls, different than red or the new shading. ... If tornadoed, just place one"; legend: "Remove slab2 top + thickness, remove sea and land relief. The 'Zone: slab top to...' change to 'Seismogenic depth'. The 'One layer' change to 'Single layer'. Then, Slice 1 hypocenter and weight"; "fit the three slices in one column of the legend"; "remove the (tornado row)".
- 33 O: "the crustal b profiles go as is"; 33 N after the explanation (what the dots and lines are, where Aysén 1960 and the other old events are): "Ok".
- 39 F–I: "Yes, all four".
- 41: "Most of the figures are not so useful. I want to keep the comparison with GEM (and possibly the MASCSN?). Also, I want a full two panel figure that contains the full nazca/SAM subduction margin, with its corresponding ruptures"; "try making the rupture panel more compact in width? Like lowering the pad between the text and its bar"; "place our model next to the ruptures. Or maybe draw our model, and the bars representing other models, as in 41_seg_limits_map, next to it"; "Yes, register" (41 G and J set aside).
- 31 B, 32 G, 32 I: "Yes, all three, and note the homogenisation in the registry" (ours homogenised to Mw; Cabello and Candia as published with their own Mw; same classes, table, Mmax and line).
- 39 N: "There are some antarctic interface earthquakes over the taitao peninsula, outside of the antarctic interface footprint" → checked, reported (Questions); "note the Antarctic rule question in the report. I already reported it to the main conversation".
- 1 N: "make the margin cartoon as a slide figure"; "ok, register it".
- Interface figures (Pablo, 30 Nov, for the coming topics 59 and 41): "For interface plots, lets try using two blues, one for full margin and another for segments".
- 36 and 37, 1 Dec: "Focal mechanisms. Why not kaverina plots? Why not filled FM beachballs. Use design style"; 36 A and D "Use design style"; 36 AG "Why not all crustal classes?"; 36 AH "Use basemap instead of darkgrid. Fix horizontal pad between figures"; 37 H "Use our Figure style"; 37 AD "Use default style"; 37 AG "Use default section format ... Also I want a figure with the same events, not the whole harmonized catalogs, just the matched events to actually see the difference on localization"; then "Register all".
- 36 AF, 1 Dec: "Wouldn't it make sense split 20s upwards? ... DOES IT CHANGE TOO MUCH?" → with the split at 20° S three strike-slip events (2001 Mw 6.3, 2002, 2007, near 19.5° S) move to arc north; the planes stay, the arc-north weights go normal 0.53 → 0.46, strike-slip 0.47 → 0.54 (arc south 0.89 / 0.11 → 0.88 / 0.12). The figures stay on the run's 19.1° S (D-CR-05).
- Block A rest, 1 Dec: "SUPER WITH 26G. IM NOT SURE what 27U is showing. 29AD ok. 32F ok. What is 42A. 42C is left, but not really part of our anlysis. 43B is okay, 43C not cool with steps, make it continuous"; then "Register them" (24 A, 26 G, 29 AD, 32 F, 43 B, 43 C).
- 58, 1 Dec: "58 AH NEEDS TRANSPARENCY OF the forecast, with alpha variable per value. The summed forecast needs to be to the right. JUst leave everything to the same scale ... Bring it back to the high value >>> light color of the magma scale"; "For 58T. do one figure for all as shown, and do one only for NN, which is the final model"; "58U remove double zone index. Also make the figures transparent, with alpha variable per value"; "58V remove, doesnt add value"; "58W, just save for detailed analysis"; "58AJ, wasnt this figure worked before in another place, and much better than now?" (yes: 37 AH/AI); then "Ok".
- The decisions of 27–28 Nov are in the registry notes of the rows dated 27 and 28 Nov (e.g. 36 AK Kaverina diagram, 38 E, 39 O, 40 F, 41 O, 43 A).
- Block C, 2 Dec (notes per item of the review PDF, in `figures/QUEUE.md` block C): 54 L "Redo with basemap. Dont use GEM, but Database A. Improve visibility of faults"; 54 M "Santa maria lanalgue and morguilla,. bibio alumine, are perhaps NW TRansvesales ... YOU CAN come up with a better classification"; 56 BN "Make those plots as epistemic uncertainty actually, for different Mmax model and the three couplings"; 56 BL/BP "Looks horrible. I think we can elimiate this"; 57 N/P "all multi ruptures in a folder ... Order their filename decreasingly by length"; SHERIFS and inversion toys "a sub-folder that says sherifs explanation ... narrative ... Name them numerically"; mf_arc / 57 X "different color palet ... not uniting the fault MFD with that small jump line at 6 ... simplify with the epistemic uncertainty ... check that the 7.7 event could have been used in the fit, but not the 1927"; lofs_model "important ... redo the legend and text as ... a paper figure ... different color palletes for both methods"; 3 Dec: "Meh. Keep them" (the NW group, 54 P and the partition against latitude as drawn), "Yes, close block C".

**Defaults taken**
- 36 V–AB: the auxiliary plane of each table plane drawn beside it (the run keeps one plane per type); 36 AF panels split at the run's 19.1° S, not 20° S (Pablo asked, the split is a STATS setting).
- 36 A: the ACE families named by a stated rule that reproduces X5's hand naming.
- 37 H, 37 AS: matched by the depth model's window (config/stats.yaml depth.rh); 37 AS reproduces the run's 11 731 duplicates.
- 43 C, 58 AH, 58 U: lines and cells continuous / with per-value opacity as Pablo asked; 58 AH the reference nearest-neighbour pattern, not the kept GK.
- 20 D, 51 G, 53 T: computations rerun in the figure scripts (the stage's classifier in memory; four fitting methods copied from psha_chile8 fits/gr.py; 51 G causes by first match), written nowhere but figures/out.
- 8 H, 10 F/G: the Mw 5.4 range shaded is the catalogue's m_hi; the ± 0.10 band is sigma_ref of the reference Mw.
- 39 N: the run figure's 46.15° S line (no setting behind it) dropped; only the 45.55° S limit of `config/data.yaml` drawn.
- 37: trench azimuth of a section smoothed over ±150 km (pituPLOTS used ±30 km; on the coarse 2026-11-21 trench line the south sections converged); events of the depth set faded by their in-slab weight; palette amber / green / purple for the slices, blue for the seismogenic depth; the one-layer line is `h_one` (top + 0.216 × thickness, the tornado row), the per-cell median column not drawn.
- 30 C: T and R recomputed from the run's parents and the run's b and df (`declustered_nn.csv` holds η only); they reproduce η to 0.001.
- 33 N/O: the trial's computation redone on stats-11 inside the figure script (the trial's code no longer runs on stats-03); the arc alternatives are now the absence of the Mw 7.5 step and the step from 1960, since the run adopted 1905.
- 29 B: the two GK window variants as small marks around the GK circle.
- 39 F: the PB2002 step file read from `archive/data_provenance/data_raw/trenches/` (it left `data/raw` in the data audit); the run's cities Punta Arenas and Puerto Williams instead of Ushuaia; the map cut to the basemap's content, 58° S and 65° W.
- 39 G: the trial's draft areas not drawn (their shapes were not kept); the map starts at 14.5° S, the basemap's edge.
- 39 H/I: crustal events of cat-23 from Mw 4; mechanisms of stats-11 typed by axis plunge as in the trial; the trial's GVP volcano list; 39 I contours from the basemap's merged GEBCO tile.
- 41: the rupture lanes as inset axes on the map frame, bars cut to the panel's latitudes; 41 F other models GEM SAM 2016, Martin 1990 (poulos_2019 p. 68), psha_chile8 (D-IF-03); 41 P panels split at equal projected height (about 31.5° S).
- 31 B / 32 G / 32 I: one script for the three; 32 G rebuilt from the P1 table's expected and observed Mw ≥ 7 counts (the deck's code for it is gone); 32 I at slide size.
- 1 N: the cartoon's crustal zones split forearc / arc / backarc at 240 and 360 km from the trench, the slab drawn as a parabola, dots random per zone.
- `figures/compare.py` resolves relative paths from the repository root (`psha_chile`), so kept and new paths are given as `psha_chile9/...`; its height argument is pixels.
- Block C: 54 P, the partition against latitude (54 Z), 56 BI and the coupling (56 BW) kept as is, not redrawn at page width ("Keep them", "close block C with the figures as drawn"); 56 BN, 54 U and 54 M analysis only (database B restricted, D-CR-07); the two stories filed as analysis (Pablo: "so I can look at them and remember"); the rupture folder in `figures/analysis/57_ruptures/` is 66 MB of PNG (142 maps); 57 S read as folded into 57 AH (the geometry rows band); the corner, annealing and moment fix of the inversion story drawn on the toys, since the saved LOFS solutions used min_subs 1; the 1927 Mw 7.0 event drawn as a red diamond, not in the fit (Mw < 7.5 counts from 1976), the 1960 Mw 7.7 in it.

**Questions for Pablo**
1. Antarctic interface rule width (39 N). Four Antarctic-interface events over the Taitao peninsula (1959-09-04 Mw 5.8, 1960-06-02 Mw 6.6 at 18 km, 1960-07-02 Mw 5.6, 1999-05-01 Mw 5.0 at 24 km) lie 108–147 km from the Antarctic trench, inside the 150 km width of the classification rule (`config/catalog.yaml`, south_lat −45.55, width 150 km, z 60) but outside the DATA plane (30° dip, 5–50 km, about 80 km wide); at 130 km a 30° plane is about 80 km deep. Recommendation: the rule width equal to the plane's downdip extent (about 80 km), or a depth test against the plane. Already reported by Pablo to the main conversation; for CAT.

**Requests for other sessions**
- Orchestrator: `docs/FIGURE_STYLE.md` (FIG may not edit it): interface figures in two blues, margin and segments (Pablo, 30 Nov); figures may carry short notes of why something changed when Pablo asks (51 D, 51 G).
- Orchestrator / STATS: Pablo asked (1 Dec) whether the arc nodal-plane split should move from 19.1° S to 20° S; the effect on the table is above under Decisions (planes unchanged, arc-north weights ±0.07). A change is a STATS setting (`config/stats.yaml` planes.parts, D-CR-05), not FIG.
- CAT: the Antarctic rule width (question 1).
- Whoever reads bravo_2026: the MASCSN26 interface segment limits (none in the repository; only its crustal faults and its GMM set), for a fourth bar column in 41 F.
- Orchestrator: 41 G and 41 J set aside by Pablo (29 Nov); the registry rows carry the note.

**Learnings**
- The X5 ACE families were named by hand; on a new catalogue one stated rule (normal by mean rake; tight thrust when most of a reverse cluster lies inside the ellipse) reproduces the old naming and needs no hand step.
- Interface source figures: two blues, one for the full-margin source and one for the segments (Pablo, 30 Nov); proposed for `docs/FIGURE_STYLE.md` Colours.
- A bar panel beside a Mercator map must be an inset on the map's frame (`ax.inset_axes`); a gridspec cell with `sharey` drifts once the map shrinks to its aspect.
- Map extents stop at the basemap's content (14.5° S, 58° S, 65° W), or a white band appears.
- Trial code decays with the pipeline (the stats-03 trials no longer run); a figure that needs a trial's computation redoes it on the final run inside the figure script and says so in the registry.
- Pablo reads a comparison figure from its caption: say what the dots are, what the lines are and which events are in or out of the table before asking for an ok (33 N).

**Left to do**
- Blocks D (GMM, 13 rows: 45–50) and E (HAZ, tornado, logic tree, 37 rows: 41 C, 60–62) of `figures/QUEUE.md`; they wait for their stages. Same procedure.
- 41 F: add MASCSN26 once its interface limits are read (bravo_2026).
- Rows set aside by Pablo stay undated on purpose (9 F, 10 E, 41 G/J/L/M, 42 C, 58 I/V/AJ, and in block C 35 A, 54 V, 55 U, 56 BL/BP, 57 X, plus the folded rows); each carries the reason in its note.
