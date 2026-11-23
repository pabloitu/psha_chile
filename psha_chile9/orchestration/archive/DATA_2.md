# DATA session, DATA_02 (archived 22 Nov)

## Brief DATA_02 (20 Nov): publishable input data

**Goal:** `data/raw/` ready to publish as is (Zenodo, D-DAT-04): every external input as obtained and described, every change that made our own data recorded in words, the known defects fixed, and the scripts that changed data set aside outside the final repository. No geometry or model choice changes.

**Read first:** `psha_chile9/CLAUDE.md`; in `orchestration/DECISIONS.md` the Data section (D-DAT-01 to 06), D-CLS-07, D-HAZ-01, D-HAZ-05; the DATA_01 report (`orchestration/archive/DATA_1.md`); for the faults `psha_chile8/model/faults/FAULTS.md` section 1, `FIELDS.md`, `REPORT_D16.md` ("Final fault file", hand rows), `REPORT_D16b.md` section 1, and the code `db.py`, `curate.py`, `dbB.py`, `mascsn.py`.

**Found in the orchestrator's review (20 Nov):**
- Database A (`faults/faults_gem_extra_2026-11-15.shp`): 91 text cells with broken accents ("ValparaÃ­so", "San RamÃ³n"); the `.csv` is correct. The previous-work file `crustal_faults_chile_updated` has the same defect (27 cells); the GEM release (`sara_active_faults`) does not.
- The four hand rows of the previous-work file (Bajo Molle, Marga Marga, Laguna Verde, Carranza) have no recorded origin; Marga Marga's 0.4–0.6 mm/yr is in no source found (REPORT_D16). The rule that chose 156 of the 437 GEM SARA rows for that file is not recorded either.
- Eight fault files in `faults/`, of which several are intermediate steps (`faults_2026-11-15`, `faults_gem_*`, `faults_gem_extra_pablo_*` and `*_b`, `crustal_faults_chile_*` without "updated").
- No source recorded for `outlines/intraarc.shp` (empty metadata), `trenches/sam_nazca_trench_*`, the basemap; `outlines/chile_outline` is from simplemaps.com (licence not recorded).
- `trenches/pb2002_antarctic_trench_2026-11-15.geojson` (used for the western edge and the Antarctic plane) is an extract made in psha_chile8; the full PB2002 files are now in `trenches/`.
- `faults/riedel_hornig_primary_2026-11-14.csv` is a catalogue, not a fault file.
- File names carry the copy date (`_2026-11-15`), not the source version; the CHAF files carry impossible modification times (years 2073 and 2099).
- Checked and fine: every shape valid, WGS84; the crustal classes tile the crustal area exactly; margin footprints are the union of the segments; western sides on the edge except the Chile Rise inset; the interface lies inside the in-slab area; grids 0.1°, no duplicates (47 crustal and 34 in-slab cell centres lie on an area boundary, 2 more within 1e-6°, harmless); city coordinates plausible.

**Added after CAT_01 and CAT_02 (20 Nov):** CAT copied into `data/raw/` the source catalogues (`catalog/`, 28 tables and `MANIFEST.csv`), the hand-made files (`catalog/manual/`: `overrides_A6.csv` with 30 rows added on 20 Nov from the literature, D-CAT-23; `named_events.csv`, `duplicates.csv`), the depth-σ tables (`catalog/depth_sigma/`), the Natural Earth 10 m land outline (`catalog/land/`), and the Slab2 dip and strike grids (`slab2/sam_slab2_dip_…`, `sam_slab2_str_…`). They get README rows too (read only: do not edit anything in `data/raw/catalog/`); the overrides file is its own record of changes (reference, page, reason), and CHANGES.md points to it.

**Added after DATA_03 (21 Nov):** README and CHANGES rows also for the DATA_03 changes: the shape edits (segments, footprints, the areas to 15.5° S, Pablo's arc and backarc edge, the backarc join at 46–47° S, the clean-up to name-only attributes; backups in `trials/data_shapes/before_data03/`, `before_clean_d03/`, Pablo's QGIS files in `pablo_arc_d03/`, `pablo_backarc_d03/`), and the new raw inputs: `basemaps/basemap_chile_2026-11-21/` (four basemaps and the QGIS project), `basemaps/gebco_2025_north/` (with GEBCO's terms of use), `outlines/coastline_2026-11-21`, `chile_borders_2026-11-21`, `borders_ne10m_2026-11-21`, `trenches/nazca_trench_2026-11-21` (edited by Pablo), `antarctic_trench_2026-11-21`, `chile_rise_2026-11-21`. The scripts of `trials/data_shapes/`, `trials/basemap/` and `trials/data_checks/` go to the archive of task 4.

**Answers from Pablo (22 Nov), so these are not asked again (D-DAT-06):**
- Fault database A is the compilation of Santibáñez et al. (2019; year to check, 2018 or 2019) with the slip rates of Costa et al. (2020), released in GEM's South America (SARA) set. The README, CHANGES and file descriptions cite those authors and do not call the faults "GEM" ("GEM" or "SARA" only as the name of the release the files came in). Add the two papers to `docs/REFERENCES.md` (list them for Pablo if not in `refs/`).
- The 156 rows of the earlier file are all the Chile-relevant faults of that set. The four hand rows (Bajo Molle, Marga Marga, Laguna Verde, Carranza) were taken from the MASCSN26 map (bravo_2026) for their relevance; Marga Marga's 0.4–0.6 mm/yr: say what bravo_2026 gives, or that its origin is not recorded.
- `trenches/sam_nazca_trench_*`: the western edge of Slab2. The old basemap: made by Pablo in QGIS from GEBCO (now superseded by the 21 Nov basemaps, D-DAT-05). The Chile outline: from the Biblioteca del Congreso Nacional de Chile (its `.dbf` says simplemaps.com in a `source` field: check the file, and record both if they differ).
- `intraarc.shp` (arc polygon of psha_chile8): ask Pablo in the session if it is still read by anything; otherwise it moves out with 3b.

**Added after CAT_04 (22 Nov), the final catalogue:** the catalogue runs `runs/catalog/cat-15` (build) and `cat-16` (classes) are final for this round. New raw files for the README: `data/raw/catalog/isf_2026-11-22_origins.csv` (271 542 origins, ISF depth errors), `isf_2026-11-22/` (the ISC replies), `{isc,csn_isc,iscehb}_2026-11-22_events.csv` (the 10 Nov tables with `depth_err`), the MANIFEST rows, the overrides rows of 21–22 Nov (1918 Copiapó, Acarí 2013 and the others of CAT_03 / CAT_04); `refs/potin_2016_thesis.pdf`.

**Tasks:**
1. `data/raw/README.md`: one row per input (file or folder): what it is, external or ours, source and citation key (`docs/REFERENCES.md`), version, URL or DOI, licence, when and how obtained, the original file name if renamed, which stage reads it. Unknowns stay as "unknown (asked Pablo)".
2. `data/raw/CHANGES.md`: every change from an external input to our data, in words, with counts, IDs, sources and dates, so a reader can follow it without code:
   - faults: the SARA release of Santibáñez et al. with Costa et al. (2020) slip rates (437 rows) → the earlier selection (156, the Chile-relevant faults) and the four hand rows → database A (cleaning rules of `FIELDS.md`, Pablo's two edits, the removals with reasons, the CHAF additions, the San Ramón trace, the Magallanes–Fagnano GPS rate) → 138 faults; database B from MASCSN26 (restored inputs) and the GEM rows of A. Also `faults/CHANGES_faults.csv`, one row per fault and change (fid, name, change, reason, source, date), made by comparing the files;
   - every shape in `shapes/` (what it was made from, Pablo's choices with dates), the PB2002 extract, the site grid.
3. Fixes, each recorded in CHANGES.md:
   - a. write database A's shapefile again with correct UTF-8 text (values from the `.csv`), and check every field against the `.csv`;
   - b. the intermediate fault files and other superseded files move out of `data/raw/` into the archive of task 4, after Pablo agrees to the list;
   - c. the site grids (`grids/chile_005.csv`, `chile_01.csv`, `chile_02.csv`): `vs30` = 800 for every site (D-HAZ-01, Pablo 22 Nov). Record it as the grids' Vs30 (800, rock); nothing about any earlier value, in the README or in CHANGES.
4. Archive, not published: `psha_chile9/archive/data_provenance/` with copies of the scripts that made or changed data (`trials/data_shapes/*.py`, psha_chile8 `model/faults/{db,curate,dbB,mascsn,chaf,fagnano,geo}.py`, `trials/data_qgis/make_layers.py`) and a short README; add `archive/` to `.gitignore`. psha_chile8 stays unchanged.
5. The published catalogue: `docs/CATALOGUE_README.md`, a short data sheet for `cat-15` / `cat-16`: what each file holds, every column with its unit and meaning (`basis`, `depth_sigma_kind`, the class weights and labels), the sources and their order (pointing to DECISIONS and the method notes, not repeating them), the overrides file as the record of single-event changes, the run ids and the date, how to cite. Read the catalogue files; change nothing in `runs/`.

**Decided with Pablo in the session** (one at a time, with a recommendation):
- A. Anything in the answers above that the files contradict (the outline's source field, Marga Marga's rate).
- B. The site grids: their origin (how they were made), for the README. Vs30 is settled: 800 (Pablo, 22 Nov).
- C. Which inputs are published: only what a stage reads, plus the basemaps and their QGIS project (D-DAT-05); `intraarc.shp` and the old basemap out unless read.
- D. The country outline: keep the BCN file if its terms allow publishing, otherwise use Natural Earth (public domain; already in `data/raw/catalog/land/`).
- E. Licences of the derived fault databases A and B: the terms of the SARA release and of Costa et al. (2020) (share-alike, to check), and of MASCSN26; state them in the README.
- F. The list of files to move out (3b).

**Out of scope:** no geometry or model changes; no edits of files in `data/raw/catalog/` or `runs/` (describe them only); Riedel-Hornig stays where it is (configs read it), the README says it is a catalogue; no renaming of files other sessions read (the README records original names instead); no downloads.

**Time:** short; no step runs longer than a minute.

**Done when:** README.md, CHANGES.md, CHANGES_faults.csv and `docs/CATALOGUE_README.md` exist; 3a done; 3b and 3c done or waiting for Pablo; the archive exists; A–F answered or listed.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report DATA_02 (22 Nov)

### Done
- Task 1: `data/raw/README.md`, one row per published input, grouped by folder (Pablo: "data should be ordered as it is, not by what stage"): what it is, external or ours, source and key, version, URL or DOI, licence, when and how obtained, original name, the stage that reads it; a section "Not published".
- Task 2: `data/raw/CHANGES.md` (faults: release → earlier file → database A in four steps → B; every shape with Pablo's choices and dates; the PB2002 extract, map lines, basemaps; site grids; catalogue pointing to the overrides file; the fixes of 22 Nov). `data/raw/faults/CHANGES_faults.csv`, 499 rows, made by comparing the files (`trials/data_provenance/changes_faults.py`).
- Task 3a: database A's shapefile checked against the `.csv`: all 30 fields and 138 rows identical, longest text 237 characters. The text was never broken: it is UTF-8 and the `.cpg` says so; the broken accents (94 cells, 27 in the earlier file) appear only in a reader that ignores the `.cpg` (the `.dbf` language byte is empty). Not rewritten for that reason; A was rewritten anyway for San Ramón and the field names (below).
- Task 3b: moved out of `data/raw/` (Pablo: "Yes, move them, and use data/restricted"): to `archive/data_provenance/data_raw/` the intermediate fault files (`crustal_faults_chile_2026-11-15`, `faults_2026-11-15`, `faults_gem_2026-11-15`, both `faults_gem_extra_pablo_*`), `sam_nazca_trench_2026-11-15`, the full PB2002 set, `basemap_chile_gray/`, the basemap QGIS project and its rasters except `merged.tif`, `chile_01.csv`, `chile_02.csv` (251 MB); to `data/restricted/faults/` database B and `mascsn26/`. `faults_gem_extra_2026-11-15` stays until CAT reads the new A. Nothing deleted.
- Task 3c: `vs30` = 800 at every site of `chile_005.csv` (34 841), `chile_01.csv` and `chile_02.csv` (before they moved); only that column changed.
- New database A, `data/raw/faults/faults_A_2026-11-22.{shp,csv}` (Pablo, choice E): San Ramón CL-001a traced through the 25 proved CHAF San Ramon strands, 44.4 → 26.8 km (33.38–33.62° S), attributes kept; fields harmonized: `gem_id`, `gem_flt` → `sara_id`, `sara_flt`, source texts say "SARA release", `src_ref` cites Santibáñez et al. (2019) and Costa et al. (2020), CHAF rows Maldonado et al. (2021); no other value changed (`trials/data_provenance/retrace_san_ramon.py`).
- Task 4: `archive/data_provenance/` with copies of every data script (trials/data_shapes, basemap, data_checks, data_qgis make_layers, psha_chile8 db, curate, dbB, mascsn, chaf, fagnano, geo; the two DATA_02 scripts) and a README; `/archive/` added to `psha_chile9/.gitignore` (anchored, so `orchestration/archive/` stays tracked). psha_chile8 unchanged.
- Task 5: `docs/CATALOGUE_README.md`: files of cat-15 / cat-16, every column with unit and meaning, sources and order (pointers to DECISIONS), the overrides file, run ids and date, how to cite.
- `docs/REFERENCES.md`: `santibanez_2019` added (citation from memory, marked "not read, year to check", no PDF); `costa_2020` was already there.
- Licences read on the providers' pages (22 Nov): simplemaps Chile CC BY 4.0; SARA-Active-Faults CC BY-SA 4.0; Riedel-Hornig (Zenodo) CC BY 4.0; CHAF CC BY 4.0; GEBCO public domain; MASCSN26 states none.

### Outputs
- `data/raw/README.md`, `data/raw/CHANGES.md`, `data/raw/faults/CHANGES_faults.csv`, `data/raw/faults/faults_A_2026-11-22.{shp,shx,dbf,prj,cpg,csv}`, `docs/CATALOGUE_README.md`.
- `data/restricted/faults/` (B, MASCSN26; not published), `archive/data_provenance/` (scripts and moved files; not published).
- Trials (trial, not used): `trials/data_provenance/changes_faults.py`, `retrace_san_ramon.py`.
- No run written.

### Figures to look at
- None.

### Decisions with Pablo
- A. Outline: I had read the file's `source` field (simplemaps) as contradicting "BCN"; Pablo asked "Are you sure its not BCN regions, which I merged into the country, therefore the first region was kept??". The BCN regions (repo `data/shapefiles/chile_administrative/Regional.shp`) have other fields and 3.36 M vertices against 17 100, with other ends; the file is simplemaps' regions merged. Recorded as simplemaps (Pablo: "Yes, record that"). Marga Marga: Pablo, "I think Marga Marga has the same slip rate that Santibanez gave to any other coastal faults": its 0.5 mm/yr is the release value of the coastal faults (class 0.1–1, Pichilemu, Topocalma); the range 0.4–0.6 has no recorded source.
- B. Site grids: a regular grid aligned on the outline's north-west corner, cells kept where they touch the outline, made Sep 2025, tool not recorded (Pablo: "Yes").
- C. Published: the data used by the stages, the four basemaps, the sources of A, grouped by folder (Pablo: "I believe now that the basemaps tiffs are enough, not the gen files. I believe data should be ordered as it is, not by what stage. But I agree that we should publish data that is USED by all the stages"). Section topography: Pablo changed CAT to `project/merged.tif` ("I modified the cat to use the GEBCO merged instead of the topo_masked ... which is good, because is the origin file of the basemaps").
- D. Outline kept: simplemaps, CC BY 4.0 (read on simplemaps.com/gis/country/cl); Pablo: "It would be ideal to use BCN's map or Natural Earth, but I believe we had a problem with the way polygons were built, many erroneous features, or cross cutting. That is why we ended in simple maps" (the BCN regions did not merge without repair).
- E. Licences: A CC BY-SA 4.0 as the release. MASCSN26 and database B not published: "I wont publish their data. It was a retrieval from the OQ files of a github they have, didnt asked them the shapefile directly". San Ramón in A then on CHAF: "Write the retraced san ramon. I havent started with CR, so this upstream doesnt matter. I want the CHAF trace"; "our database A fields needs to harmonized of course".
- F. The move-out list and `data/restricted/` (Pablo: "Yes, move them, and use data/restricted").
- `intraarc.shp` is still read (CAT `locate.backarc`), so it stays.

### Questions for Pablo
1. psha_chile8 D16 says the MASCSN26 San Ramón trace lies "on all proved CHAF strands"; its southern 17.6 km (33.62–33.78° S) lies on no San Ramon strand (nearest the unnamed Possible strand 392101, up to 9 km away). San Ramón is now 26.8 km, Leonard Mmax about 6.9 (was 7.1). Recommended: accept for CR; add strand 392101 only with a published basis.
2. Slab2 licence: "USGS data release, public domain (to check)". Recommended: Pablo confirms on the USGS ScienceBase page (not read).
3. `chile_borders_2026-11-21` (from the simplemaps outline) and the site grid inherit CC BY 4.0: credit Simplemaps in the data paper. Recommended: yes, one line in the acknowledgements.

### Requests for other sessions
- CAT: `config/catalog.yaml` `classify.faults` → `data/raw/faults/faults_A_2026-11-22.shp` (CAT reads only `fid` and the traces; only San Ramón's trace changes, so no class change is expected); then `faults_gem_extra_2026-11-15` moves to `data/restricted/`.
- DATA (update run): `runs/data/data-08/sites_grid.csv` was copied from the grid before Vs30 = 800; a data-09 update is needed before HAZ reads it.
- CR: database A is `data/raw/faults/faults_A_2026-11-22.shp` (fields `sara_id`, `sara_flt`; San Ramón 26.8 km); database B is `data/restricted/faults/faults_B_2026-11-15.gpkg`.
- FIG: `docs/FIGURE_STYLE.md` line 30 points to `data/raw/basemaps/basemap_chile_gray/`, now archived; use `basemap_chile_2026-11-21/basemap_gray.tif`.
- HAZ: the 0.1° and 0.2° grids are in `archive/data_provenance/data_raw/grids/` (Vs30 800) if a coarse run needs them.
- Orchestrator: D-DAT-05 (the QGIS project and its rasters are not data; only the four basemaps and `merged.tif`, which CAT reads), D-DAT-06 (the outline is simplemaps, not BCN; Marga Marga as above; MASCSN26 and B not published; A on CHAF for San Ramón, fields `sara_id`, `sara_flt`), D-HAZ-01 (grids at 800), D-CR (San Ramón 26.8 km, replaces the 17 Nov swap); a `data/restricted/` line in CLAUDE.md "Where things go".

### Learnings
- A shapefile's `.cpg` carries its encoding; readers that ignore it (and an empty `.dbf` language byte) show UTF-8 as "Ã" mojibake. Check with GDAL before calling a file broken.
- Statements that a trace lies on given strands need a distance check (Hausdorff to the strands): the MASCSN San Ramón trace ran 17.6 km past them.
- `.gitignore` entries without a leading slash match at every level (`archive/` would hide `orchestration/archive/`).
- The BCN regions shapefile is heavy (3.4 M vertices) and invalid; a union takes minutes and needs `make_valid`.

### Left to do
- The requests above (CAT path, data-09, FIGURE_STYLE), then move `faults_gem_extra_2026-11-15` to `data/restricted/faults/`.
- References not in REFERENCES.md: Bird 2003, Maldonado et al. 2021, GEBCO 2025, Natural Earth, Mendoza et al. 2011 and 2015, Tavakolizadeh et al. 2024; Santibáñez et al. 2019 has no PDF (year to check).
- psha_chile8 `FIELDS.md` still names `gem_id`, `gem_flt`; a fields note for psha_chile9 (or in the README) when CR starts.
