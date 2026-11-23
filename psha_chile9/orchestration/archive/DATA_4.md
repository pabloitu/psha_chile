# DATA session

Finished briefs and reports: `orchestration/archive/DATA_1.md` (DATA_01), `DATA_2.md` (DATA_02, publication records, 22 Nov), `DATA_3.md` (DATA_03, `data-08`).

## Deferred, not a brief (22 Nov): three leftovers, done at the start of CR and HAZ

Pablo, 22 Nov: no going back to DATA now. The CR brief starts with items 2–3, the HAZ brief with item 1. Kept here only as the list.

### Former brief DATA_04: two leftovers before the freeze

**Goal:** close the two requests of DATA_02, so the frozen inputs are consistent (D-ORC-05). Nothing else changes.

**Read first:** `psha_chile9/CLAUDE.md`; the DATA_02 report, "Requests for other sessions" (`orchestration/archive/DATA_2.md`).

**Tasks:**
1. `runs/data/data-09`: data-08 run again, so `sites_grid.csv` carries `vs30` = 800 (D-HAZ-01). Check that every other file is identical to data-08.
2. `config/catalog.yaml`: `classify.faults` → `data/raw/faults/faults_A_2026-11-22.shp` (only San Ramón's trace changed). Classify `cat-15` again on `data-09` as `cat-17` and compare with `cat-16`: if every class weight is identical, say so; `cat-16` and `cat-17` are then the same catalogue and the fits of `stats-06` stand. If anything differs, list it and stop.
3. Move `data/raw/faults/faults_gem_extra_2026-11-15.*` to `data/restricted/faults/`; add the README and CHANGES lines.

**Out of scope:** any other change. This session may edit `config/catalog.yaml` for task 2 only.

**Time:** minutes.

**Done when:** `data-09` and `cat-17` exist, the comparison is reported, the file is moved.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report: Chile outline (22 Nov, after DATA_02, asked by Pablo in chat)

### Done
- Searched for an open outline from a known institution. Official: Subdere DPA 2023 (Subdere limits, DIFROL border, IGM coast, 1:50 000; licence not stated; not downloaded); DIFROL border lines only. HDX COD-AB is BCN with known topology errors.
- The simplemaps outline (`chile_outline_2026-11-15`) is Natural Earth 10 m admin-0 with coordinates rounded: same 157 parts, under 1 m and 0.11 km² apart. `chile_borders_2026-11-21` has the same vertices.
- Built two outlines and checked them (buffer 10 km, 0.05° grid inside the buffer leaving no land uncovered, GEBCO crop, masks at 0.005° over the country and 0.001° over 41–47° S): Natural Earth (17 k vertices, all checks in under 1 s) and the BCN regions repaired (878 k vertices, 47 min to build, buffer 405 s, 60 000 km² apart from Natural Earth). Both pass; in both the buffer has several parts (islands more than 20 km offshore).
- Natural Earth written to `data/raw/outlines/chile_outline_ne10m_2026-11-22.*`; README and CHANGES updated; `ne_outline.py` copied to `archive/data_provenance/data_shapes/`.

### Outputs
- `data/raw/outlines/chile_outline_ne10m_2026-11-22.*` (public domain).
- Trial, not used: `trials/data_outline/` (`bcn_outline.py`, `ne_outline.py`, `checks.py`, `fig_compare.py`, `out/`, logs).

### Figures to look at
- `trials/data_outline/bcn_vs_ne.png`: BCN repaired (red) against Natural Earth (black) in four boxes.

### Decisions with Pablo
- "yes, of course remove the V region offshore islands".
- "so what about natural earth admin. TRy it also".
- Natural Earth chosen ("Natural Earth").

### Questions for Pablo
None. (Archive the simplemaps file: Pablo, "yes, archive the simplemaps file"; done.)

### Requests for other sessions
- STATS: `config/stats.yaml` `depth.chile` now points to `chile_outline_ne10m_2026-11-22.shp` (edited here, one path, to archive the old file). Same geometry within 1 m: no rerun needed; the next STATS run reads it.
- No change to site grids, `chile_borders` or basemaps.

### Learnings
- simplemaps' Chile outline is Natural Earth 10 m admin-0; cite Natural Earth (public domain).

### Left to do
- Nothing.

## Report DATA_04 and data audit (22 Nov, done now at Pablo's request: "Finish everything in one go")

### Done
- `data-09`: data-08 rebuilt with a `vs30` column (800) in `sites_grid.csv` and `sites_cities.csv` (setting `vs30` in `config/data.yaml`, D-HAZ-01; `build.py` stops if the raw grid differs). Every other file identical to data-08; the 106 checks pass (`trials/data_checks/check_data-09.txt`); tests pass (42).
- `cat-17`: `classify.faults` → `faults_A_2026-11-22.shp`, data → `data-09`. Every output identical to cat-16 (only the run name in two comparison headers). The faults enter only as the Mocha fracture zone, whose seven traces are the same in both files. cat-16 and cat-17 are the same catalogue; the fits of `stats-06` stand.
- Old database A `faults_gem_extra_2026-11-15` → `data/restricted/faults/`. FIGURE_STYLE already pointed to the new gray basemap.
- STATS config reads the Natural Earth outline; the simplemaps file archived.
- Audit of every file in `data/raw` and `data/restricted` (`trials/data_audit/audit.py`, `audit.txt`: validity, empty or repeated geometry, encodings, README coverage, catalogue sha256, fields of A and B, Slab2, site grid, cities). Fixed:
  - `chile_borders` and `coastline` had empty rows (2 of 7, 440 of 5 964) and the borders kept the simplemaps attributes → `_2026-11-22`, lines unchanged; old files archived; basemaps unchanged.
  - Database B still had `gem_id`, `gem_flt` and "GEM" texts → `faults_B_2026-11-22` with A's field names and, for its 37 rows of A, A's source texts (numbers and traces were already A's); old B archived.
  - Strong-motion flatfiles of Bastías et al. (2026) were the one model input not in `data/raw` (psha_chile8 GMM residuals read them) → `data/raw/ground_motion/bastias_2026-11-15/`, unchanged.
  - Slab2 licence stated (public domain, USGS release doi:10.5066/F7PV6JNV); `bird_2003`, `maldonado_2021`, `gebco_2025`, `naturalearth` added to REFERENCES (from memory, not read).
- No other input is missing: psha_chile8's interface, in-slab, crustal and hazard code read no geodetic, Vs30, Z1/Z2.5 or hazard-map file (those are constants in the code: convergence, coupling, Fagnano GPS rate, site terms).

### Outputs
- `runs/data/data-09`, `runs/catalog/cat-17` (+ figs, logs `cat-17.log`, `cat-17_figs.log`).
- `data/raw/outlines/{chile_borders,coastline}_2026-11-22.*`, `data/restricted/faults/faults_B_2026-11-22.{gpkg,csv}`, `data/raw/ground_motion/bastias_2026-11-15/`.
- Config: `config/data.yaml` (run data-09, `vs30`), `config/catalog.yaml` (classify cat-17, data-09, faults A), `config/stats.yaml` (outline). Code: `src/psha9/data_processing/build.py` (vs30 column).
- Archived: scripts `archive/data_provenance/data_audit/`; old files in `archive/data_provenance/data_raw/outlines/`, `data_restricted/faults/`.
- Trial, not used: `trials/data_audit/`.

### Figures to look at
- `runs/data/data-09/figs/`, `runs/catalog/cat-17/figs/`: same as data-08 and cat-16.

### Decisions with Pablo
- "Yes, use vs30=800. This is the default forever."
- "yes, archive the simplemaps file."
- "Finish everything in one go, make the database all what the model needs to run upwards."
- 23 Nov: old arc in the Potin rule, "Keep the freeze"; "But leave the arc polygon as the new."
- 23 Nov: Bastías licence "Open DAta Common Attribution" (DesignSafe PRJ-5828 v3); "santibanez paper has been added"; SARA on GitHub is CC BY-SA 4.0 (as recorded).

### Questions for Pablo
1. Bastías flatfiles licence: answered (Pablo, 23 Nov: Open Data Commons Attribution, DesignSafe PRJ-5828 v3); README updated.
2. `santibanez_2019`: PDF added by Pablo; 2019, Andean Geology 46(1) 32–65, DOI confirmed from page 1.
3. Old arc `outlines/intraarc` in CAT: used by one rule only, Potin's depth first at 18–36° S except in the backarc (east of the arc's eastern edge; `locate.backarc`). Your arc's eastern edge lies up to 1.1° further east at 20–24° S and 0.6° further west at 28° S: with it, 30 159 events since 1982 at 18–36° S change side (28 491 leave the backarc), 1 061 of Mw ≥ 4.5. Switching means a new build, classification and STATS run, against the freeze (D-ORC-05). Trial (23 Nov, Pablo: "do the trial"; `trials/arc_trial/`, trial, not used): build, classification and STATS with Pablo's arc. Depths change for 4 183 events (491 of Mw ≥ 4.5, median 4.4 km); class weights change for 3 events of Mw ≥ 4.5 (2006 Mw 4.7, 2007 Mw 4.5, 2011 Mw 5.2: intermediate in-slab → crustal with the Potin depth of 34–47 km), none of Mw ≥ 5.5; summed weights in-slab −3.0, crustal +3.1. Fits: largest change forearc N5 +0.6 %, b +0.3 %; all others under 1 % (`fmd_classes_OLD_intraarc.png`, `fmd_classes_NEW_arc.png`). The two Mw ≥ 5 events near Santiago's latitudes that leave the old arc for the backarc: 1999-03-05 Mw 5.9 (34.97° S; GCMT reverse, 170/12/69 and 12/79/94, a backarc thrust) and 2010-02-27 23:59 Mw 5.4 (34.27° S; no mechanism in any source). Recommendation: keep the freeze; the change is within the fit spread. Answered (Pablo, 23 Nov): "Keep the freeze". The method note states that the frozen catalogue used `outlines/intraarc`. Then "But leave the arc polygon as the new": `intraarc` archived; `config/catalog.yaml` `inputs.arc` → `shapes/crustal_classes.geojson`, `locate.backarc` takes its class arc (tests pass). A new CAT build would use the new arc.

### Requests for other sessions
- Orchestrator: D-DAT-06 says the outline is simplemaps → Natural Earth 10 m (public domain; simplemaps was Natural Earth). D-ORC-05 and STATUS: geometry `data-09`, catalogue `cat-17` (= cat-16). D-CR-07 / STATUS CR line: B is `faults_B_2026-11-22` (fields `sara_id`, `sara_flt`). DATA_04 is done, remove it from the CR and HAZ briefs.
- GMM: the flatfiles are in `data/raw/ground_motion/bastias_2026-11-15/`.

### Learnings
- A shapefile can carry empty rows (null geometry) that QGIS hides; check with `geometry.isna()` after each export.

### Left to do
- Nothing in DATA. Kept as obtained (noted, not fixed): CHAF and SARA ship without `.cpg` (CHAF is ASCII except one "±" lost in the original text; SARA reads as cp1252); 21 and 2 repeated nodes in those two.
