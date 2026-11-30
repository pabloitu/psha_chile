# IF session

## Brief IF_01 (27 Nov): interface sources, end to end

**Goal:** the interface family of psha_chile9: the full margin and the seven segments, each under the seismic and the moment-constrained rate model, plus the Antarctic plane, as OpenQuake source files with their tree and tornado branches, built by code from the final base. One session, end to end; save state when the context runs short.

**Read first:**
- `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (Interface, D-ORC-05, D-CLS-08, D-STA-08 to D-STA-11, D-STA-17, Logic tree, Hazard runs); `docs/PORTING_MAP.md` rows I1–I4; `docs/methods/STATS.md` (the moment budget and rule H; the "Final run" section).
- psha_chile8 (read-only): `model/interface/` (`if_geom.py`, `if_mfd.py`, `if_pad.py`, `if_build.py`, `if_nrml.py`, `if_oqcheck.py`, `if_figs.py`), `REPORT_S1_interface.md`, and its last sources `model/interface/nrml_2026-11-18/`.
- Inputs (final, closed): `runs/data/data-09` (`data/raw/shapes/interface_footprints.geojson`: margin and seg1–seg7, edge to 50 and to 60 km; the Antarctic plane); `runs/stats/stats-11`: `fits.csv`, `fits_declustered.csv` (nearest-neighbour rows), `fits_pad.csv`, `fits_geodetic.csv` (construction H), `moment_rates.csv`. Tornado row of the catalogue: `runs/stats/stats-12`.

**Rules to build (all decided; DECISIONS has the detail):**
- Geometry: complex faults on the Slab2 top from the western edge to 50 km (60 km a tornado row); margin or seven segments, 0.5 / 0.5; rake 90°; aspect ratio 1 (2 a tornado row).
- Seismic model: tapered GR in the tree (truncated a tornado row), Mmax and corner from STATS; full / declustered (nearest neighbour) 0.5 / 0.5; three (a, b) branches 0.185 / 0.63 / 0.185 from the whole-sequences columns (the `nb_` and `poisson_` sets are tornado rows); b own / shared / whole margin as D-IF-09.
- Moment-constrained model (rule H), 0.5 with the seismic: per unit and χ 0.7 / 0.8 / 0.9, the tapered GR of `fits_geodetic.csv` (b, rate, corner) to `list_end`, plus the characteristic part: `char` per year spread over the 0.1 bins whose centres lie within `cap` ± 2 × 0.286, with normal weights (σ 0.286) summing to 1. Full catalogue only.
- Bin lists: rates are differences of the fitted cumulative function at the bin edges, first bin centre at source Mmin (5.5 for the tornado, 5.0 in the final run, D-HAZ-03), the tail lumped in the last bin (D-STA-11). No a or b re-entered into an OpenQuake MFD formula.
- Rupture scaling Strasser, Thingbaijam, Allen–Hayes, 1/3 each.
- Antarctic plane: its rows of `fits_geodetic.csv` (unit `antarctic`), bottom 50 km only, always on.
- Moment constant 9.05 everywhere.

**Tasks:**
1. Port the psha_chile8 interface code into `src/psha9/interface/`, settings in `config/interface.yaml`, options in `config/model.yaml` (written with CR; add the interface block, do not rewrite others).
2. Run `runs/interface/if-01`: geometry, bin lists, branches, NRML, the OpenQuake parse check, and a moment check per source: the moment of the written bin list against `moment_rates.csv` and, for rule H, against the budget χ μ A v (they must agree within the binning).
3. Compare with psha_chile8 `nrml_2026-11-18/` by eye (MFDs per unit and model); say which differences come from seven segments, the footprints, the fits or rule H.
4. Check figures in `runs/interface/if-01/figs/` from the psha_chile8 check-figure code as it is (paths only; the new content, seven segments and rule H, in the same layout; no new designs).
5. The NonLinLoc row: the same build from `stats-12`, as a tornado variant.
6. Publish: `tree.json` and `tornado.json`, each branch set adding up to 1; a short note for HAZ.

**Checks to report as defaults, not questions:** the magnitude that fills each source against its Mmax and list end (seg1: the area holds a median Mw 9.08, 1960 was 9.5, rule H caps at the fitted corner); how much rate lies above the magnitude that fills the whole margin (OpenQuake then uses the whole surface); Q-73 (Antarctic plane: bottom 50 only, not cut by the inset).

**Questions for Pablo only if:** a moment check fails, a source cannot hold its list end by a wide margin and the hazard would notice, or a rule in DECISIONS cannot be built as written.

**Out of scope:** DATA, CAT, STATS (closed; an upstream need is written under Requests as a tornado row or a limitation); hazard runs beyond the parse check; paper figures.

**Time:** the port about an hour or two; builds minutes. Say before any long run.

**Report:** below this brief, with the headings of CLAUDE.md; decisions written when Pablo makes them. Last chat line: "Report written to `orchestration/IF.md`."

## Report IF_01 (27 Nov)

### Done
- Ported the psha_chile8 interface code to `src/psha9/interface/`: `geom.py` (from `if_geom.py`), `mfd.py` (from `if_mfd.py`, `if_build.margin_b`, `fits/run_declustered.shared`), `build.py` (from `if_build.py`, `if_pad.py`), `nrml.py` (`if_nrml.py` unchanged), `oqcheck.py` (from `if_oqcheck.py`), `figs.py` (from `if_figs.py`, paths only); settings `config/interface.yaml`; the interface block of `config/model.yaml` (reference, tree sets, tornado rows; the crustal and in-slab blocks untouched); `tests/test_interface.py` (4 tests, passing).
- Geometry: complex faults on the Slab2 top from the DATA western edge to 50 km (60 km row), one node per Slab2 row every 0.25°, 9 edges; the margin cut by the DATA limit lines (perpendicular to the trench, extended 1° so every edge crosses them), so the seven segments share their crossing nodes and tile the margin (area ratio 1.00001). Areas against the STATS footprint surfaces: margin 0.989, seg1 0.977, seg2–seg7 0.992–0.996 (edge–50; the same at edge–60); nodes within 1.3 km of the Slab2 top; top edge 6–11 km deep. Antarctic plane from DATA's edges, 5–50 km, 66 062 km² (D-IF-10: 66 065).
- Bin lists through the STATS moment code (`psha9.stats.geodetic.mlist`): differences of the fitted cumulative function at the bin edges, centres from Mw 5.0, the tapered tail in the last bin (Mmax), the cut line ending at Mmax; (a, b) pairs by `stats.run.branch` (corner kept); rule H from the construction-H rows of `fits_geodetic.csv`: the tapered line plus `char` on the bins within `cap` ± 2 × 0.286 (normal weights summing to 1), the list to the larger of Mmax and the cap's last bin (margin and seg1 to 10.0).
- D-IF-09 b options, refitted in IF (not in `stats-11`, as in psha_chile8): whole-margin b = the margin's cut-line b 0.958; shared b = the random-effects mean of the segments' cut-line b, 0.918 (full) and 0.876 (declustered); each segment's rate refitted at that b with 2 000 resamples of whole sequences, the replicate b of the margin or of the mean in each replicate; (a, b) pairs as STATS (`tables/fits_boptions.csv`).
- `if-01` was built and failed the OpenQuake check: OpenQuake 3.26.2 (`psha9`) accepts `setMSRAbsolute` only with `applyToSources` naming one source, so psha_chile8's scaling level cannot apply to every source. Left as written, superseded.
- `if-02`: 41 branches (27 in the tree, the rest tornado rows), each written once per scaling relation (123 files, the relation inside the file, the 1/3 weights in the sourceModel level). Moment checks (88): seismic lists against `moment_rates.csv` 0.99997–1.00004; rule H against the budget χ μ A v 0.99953–1.00037 (seg1's 0.9995 is the 5-decimal rounding of `char`); Antarctic 1.00000. OpenQuake check (`readinput` of the two geometry jobs): every file read, 46 + 144 sources, N(≥ 5) within 1e-8 and N(≥ 8) within 6e-6 of the written lists, the same top magnitudes.
- `if-03` (28 Nov, update): `if-02` rebuilt with one label fixed. `tree.json` gave every branch `shape` [14] (the pandas Series dimensions) instead of `taper`. The 123 source files and all tables are byte-identical to `if-02`, and the OpenQuake check gives the same numbers. `if-03` is the run to read.
- NonLinLoc row: the reference branch built from `stats-12` (`margin_full_own_taper_ml_seis_nll`): b 0.958 against 0.959, N(≥ 5) −0.6 %, N(≥ 7) and N(≥ 8) within 0.3 %.
- Published in `runs/interface/if-03/nrml/`: `tree.json` (sets, 27 branches with weights and their three files, checked to add up to 1), `tornado.json` (27 rows, among them the three scaling rows, each with the row it is measured against), `branches.json` (every branch), `source_lt_interface.xml`.

*Against psha_chile8 `nrml_2026-11-18/` (reference branches, Strasser files; N(≥ M) per year):*

| source, model | psha8 N(≥ 7) / N(≥ 8) / N(≥ 9), top | if-03 | cause |
|---|---|---|---|
| margin, seismic | 0.325 / 0.0369 / 0.0036, 9.9 | 0.354 / 0.0387 / 0.0037, 9.7 | the fits (`stats-11`, cat-23); the list now ends at Mmax with the tail there (psha8 went to Mmax + 0.2) |
| margin, geodetic χ 0.8 / rule H χ 0.8 | 0.378 / 0.0430 / 0.0042, 9.9; 6.9e20 N m/yr | 0.355 / 0.0396 / 0.0045, 10.0; 8.5e20 | rule H (catalogue line below the cap, the rest on the cap) instead of the whole line scaled; the budget area from the western edge (539 000 km²) instead of 10 km (about 438 000) |
| segments, seismic | four segments | seven segments; seg1 (45.55–37° S) N(≥ 8) 0.0073 against 0.0047 | seven segments and the footprints; seg1's lower b (0.861, its new completeness table, STATS_08) |
| segments, geodetic / rule H | four segments, the line scaled: 32–26° S N(≥ 7) 0.26 | seven segments, rule H: seg3–seg5 N(≥ 7) 0.05–0.08 | rule H keeps the catalogue rates below the cap; psha8 raised the whole line to the budget |
| Antarctic | 0.040 / 0.0034, 8.7 | 0.043 / 0.0042, 8.5 | v 1.82 cm/yr, the area of DATA (5–50 km), b of seg1 0.861; list ends at Mmax 8.5 |

### Outputs (run ids, paths)
- `runs/interface/if-03` (log `runs/interface/if-03.log`, check `if-03_oqcheck.log`): `nrml/` (123 source files `if_<branch>_<msr>.xml`, `source_lt_interface.xml`, `tree.json`, `tornado.json`, `branches.json`), `tables/` (`areas.csv`, `fits_boptions.csv`, `rates.csv`, `moment_check.csv`, `area_check.csv`, `closure.csv`, `oqcheck.csv`), `oqcheck/` (`job_margin.ini`, `job_seg.ini`, their logic trees), `figs/`, `run.yaml`.
- `runs/interface/if-02` (log `if-02.log`, `if-02_oqcheck.log`): superseded, the wrong `shape` label in `tree.json`.
- `runs/interface/if-01` (log `if-01.log`, `if-01_oqcheck.log`): superseded, failed the OpenQuake check.
- Code: `src/psha9/interface/` (`geom.py`, `mfd.py`, `build.py`, `nrml.py`, `oqcheck.py`, `figs.py`); `config/interface.yaml`; `config/model.yaml` (interface block); `tests/test_interface.py`.

### Figures to look at
- `runs/interface/if-03/figs/geometry.png` against psha_chile8 `model/interface/figs/geometry.png`: seven segments cut by the perpendicular limits, the western edge as top, the Antarctic plane.
- `figs/mfds.png` against psha_chile8 `figs/mfds.png`: eight columns (margin and seven segments); top row the seismic fit with its (a, b) range on the observed rates, bottom row the rate branches of the tree and their mean; rule H in orange.
- `figs/closure.png`: the seismic moment of each unit and catalogue over μ A v, against χ 0.7 / 0.8 / 0.9.
- `figs/n8_branches.png`: N(≥ 8) of every branch by factor.

### Decisions with Pablo (in his words)
- None needed in this session. Instructions (27 Nov): "Build it end to end on your own: decide housekeeping yourself and list it under 'Defaults taken'. Ask me only in the cases the brief names." "Check figures come from the psha_chile8 check-figure code unchanged, paths only. No new designs."

### Defaults taken
- One file per branch and scaling relation (`if_<id>_<msr>.xml`), the weights 1/3 in the sourceModel level: OpenQuake 3.26.2 rejects a `setMSRAbsolute` level over several sources. The same model as a scaling level; HAZ reads the files from `tree.json`.
- Files hold the bins from Mw 5.0 (the final run); the tornado jobs read them from 5.5 with `minimum_magnitude` (the bins are differences of the cumulative function, so cutting at 5.5 is exact).
- Seismic lists end at Mmax with the tapered tail in that bin (as STATS computes the moments, D-STA-11), not at Mmax + 0.2 as psha_chile8.
- Rule H and the Antarctic lists built by the STATS functions themselves, so they hold the budget exactly.
- The (a, b) branches of the `nb_` and `poisson_` sets are tornado rows on the reference branch only; the shared and margin b options carry the whole-sequence branches only.
- Mmax pad rows (0.0, 0.4) from `fits_pad.csv` (maximum likelihood) on the reference branch; the Antarctic source unchanged in them.
- Bottom 60 km: a row on the reference (ruptures only) and one on rule H χ 0.8 (its budget from the edge–60 area, `fits_geodetic.csv` bottom 60); the Antarctic plane stays at 50 km (Q-73).
- Antarctic: the construction-H row (tapered) and, under the cut-line rows, the truncated row of construction A (both hold its budget at χ 0.5 and 1.82 cm/yr).
- Segments' top edge where the slab is shallow: rows whose slab does not reach 20 km are left out (psha_chile8's rule), so seg1 ends at 45.1° S, 0.45° short of the Antarctic plane, and its area is 2.3 % below the STATS footprint.
- The limit lines extended 1° at both ends so every edge crosses them; the 45.55° S line lies south of every usable row, so the margin starts at the first row.
- Check figures: the psha_chile8 code with paths only; the palette and pituPLOTS style through `psha9.common.plots` (pituPLOTS is not a dependency; its fmd values copied), the observed rates from `stats-11/fmd_counts.csv`, the latitude lines replaced by the DATA limit lines, "geodetic" labelled "moment-constrained".
- The OpenQuake check reads the jobs with `readinput` (the sources as OpenQuake builds them, no engine run); the job files are written for an engine run if HAZ wants one.
- `if-01` and `if-02` left in `runs/` (a run is never edited); the build to read is `if-03`.

*Checks the brief asks for, as defaults:*
- Magnitude that fills each source (`tables/area_check.csv`, OpenQuake's median areas): margin Strasser 9.67, Thingbaijam 9.50, Allen–Hayes none up to 11 (its bilinear area grows slowly), against Mmax 9.7 and list ends 9.7 (seismic) / 10.0 (rule H); seg1 Strasser 9.07, Thingbaijam 8.90, Allen–Hayes 9.44, against Mmax 9.7 and the rule H cap 9.455 (the fitted corner; STATS' own Strasser magnitude for the edge–50 surface is 8.81, Mw on A, against OpenQuake's A on Mw); the other segments fill at 8.2–8.9.
- Rate above the magnitude that fills the whole margin: under 0.001 per year in every branch; as moment, 0 % (Strasser) and 18 % (Thingbaijam) of the seismic list, 17 % and 35 % of rule H χ 0.8; OpenQuake then uses the whole surface. Per segment, the moment above the filling magnitude is up to 0.68 (seismic) and 0.84 (rule H) of the list: those ruptures take the whole segment.
- Q-73: the Antarctic plane is the DATA plane, bottom 50 km only, not cut by the inset, always on.

### Questions for Pablo
None: every moment check holds, every source holds its list, and every rule of DECISIONS could be built (D-IF-05 as one file per relation instead of a scaling level, the same model).

### Requests for other sessions
- HAZ (note): read `runs/interface/if-03/nrml/tree.json`; each branch has three files (one per scaling relation) and a weight; the branch weight times 1/3 is the weight of each file (`source_lt_interface.xml` holds exactly that). Tornado rows in `tornado.json` (`files` per row, `against`). Files from Mw 5.0: set `minimum_magnitude = 5.5` for the tornado jobs (D-HAZ-03), 5.0 in the final run; integration distance 600 km (D-HAZ-02); tectonic region "Subduction Interface". Example jobs in `if-03/oqcheck/`.
- Orchestrator: DECISIONS D-IF-05 could say "the relation written into each file, weighted in the source-model level (OpenQuake 3.26.2)"; D-IF-09: the shared b is the random-effects mean of the segments' b (0.918 full, 0.876 declustered), refitted in IF; STATUS: IF `if-03`.
- STATS (none required): shared and margin-b fits could live in STATS if the paper wants them there; they are in `if-03/tables/fits_boptions.csv`.

### Learnings (proposed lines)
- OpenQuake 3.26.2 accepts `setMSRAbsolute` only for a single source; a scaling level over many sources becomes one file per relation.
- Building the lists with the STATS moment code keeps the source moment equal to the reported moment by construction.
- Read DataFrame columns by key (`row["shape"]`, `df.loc[i, "shape"]`), never as attributes: a column named `shape` returns the pandas dimensions.

### Left to do
- Nothing for this brief. Paper figures and the hazard runs are other sessions'.
