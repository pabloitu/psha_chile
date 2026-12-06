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

## Brief IF_02 (30 Nov): the upper end of the moment-constrained lists (Q-88)

**Kind:** Change, small. One session, end to end. Nothing upstream is rerun (the base is closed); the change is made inside IF, where the bin lists are built.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (Interface, D-IF-13); this file's Report IF_01 (Defaults taken: the magnitude that fills each source; the rate above it); `refs/pagani_etal_2021.pdf`, sections "Interface seismicity modelling" and "Interface sources" (the list runs to Mchar + 0.5 σ); `refs/ucerf2_2007.pdf` (Gaussian σ 0.12, ± 2 σ), for the method text only.

**Why:** on the moment-constrained branch (rule H) the Gaussian on the cap runs to + 2 σ (σ 0.286, so + 0.57). The margin and seg1 lists reach Mw 10.0, above what their surfaces hold; 17–35 % of the margin's moment sits there. No published model read puts a characteristic earthquake more than about 0.25 above its centre (GEM + 0.5 σ; UCERF2 + 0.24; NSHMP 2002 + 0.15).

**The rule (D-IF-13, Pablo 30 Nov):**
- Reference: the Gaussian is cut at cap + 0.5 σ on its upper side (pagani_etal_2021); the lower side stays at − 2 σ; σ and the cap as they are. The rate of the Gaussian is recomputed so the list's moment equals the budget, as now. A setting, not a number in code (`config/interface.yaml`).
- Tornado row `h_upper_2s`: today's lists (+ 2 σ), from `if-03`.
- Tornado row `budget_10km`: the budget of every unit times the ratio of its surface from 10 km depth to its surface from the western edge (compute the ratio per unit from the Slab2 nodes; the margin's is about 0.81), with the reference cut. No new source geometry: only the budget changes.

**Tasks:**
1. Build `runs/interface/if-04`: every rule H branch with the new cut, the seismic branches untouched (check they are identical to `if-03`); the two rows; moment checks, parse check, `tree.json`, `tornado.json`, the note for HAZ.
2. The record check for the reference and for both rows, margin and the seven segments summed: expected against observed events of Mw ≥ 7.5 since 1830 and Mw ≥ 8.5 since 1550, with P, as `docs/methods/STATS.md` gives for `stats-09` (margin 27.0 and 6.4 against 31.8 and 7.7; segments summed 40.1 and 11.9 against 32.0 and 7.9). And the return time of the characteristic part per unit.
3. A table per unit: cap, old and new list end, the largest observed event, the magnitude that fills the surface (three relations), the share of the moment above it before and after.
4. The check figures of `if-03`, same set.

**One question for Pablo, only if it arises:** if the summed segments fail the record check with the new cut (P below 0.05 at Mw ≥ 8.5), say so with the table and with what `budget_10km` gives: the moment taken from the tail then shows a budget too high for the record, and the reference budget area is his call. Otherwise no question.

**Out of scope:** the cap rule (the larger of the fitted corner and the area magnitude) and σ stay; STATS, DATA; figures for the paper; hazard runs.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/IF.md`."

## Report IF_02 (30 Nov)

### Done
- Rule H's Gaussian is now cut at cap − 2 σ and cap + 0.5 σ (σ 0.286; pagani_etal_2021, "Interface sources"). Its rate is recomputed so that each list holds the budget. The cut is a setting: `config/interface.yaml`, `rule_h: {lower: 2.0, upper: 0.5}`. The recomputation is the STATS construction of rule H (`geodetic.construct`) with the two sides of the Gaussian set apart, written in `interface/mfd.py`; STATS is untouched. Port check: with ± 2 σ it returns the `stats-11` Gaussian rate within 2e-5 on every unit and χ.
- `runs/interface/if-04` built: 43 branches (27 in the tree), 129 files. The seismic branches are byte-identical to `if-03`: 103 of if-03's 124 files are identical, and the 21 that differ are the 7 rule H branches times 3 scaling relations. Moment checks (92): rule H with the new cut 0.99999–1.00000 of the budget, seismic 0.99997–1.00004. OpenQuake check: 50 + 144 sources read, N(≥ 5) within 1e-8 and N(≥ 8) within 6e-6 of the written lists, the same top magnitudes.
- Row `h_upper_2s` (`margin_full_own_taper_ml_geo08_up2`): the `if-03` lists; its files are identical to if-03's rule H χ 0.8 files apart from the id. Row `budget_10km` (`margin_full_own_taper_ml_geo08_top10`): the budget times the share of the unit's surface deeper than 10 km, with the reference cut. Both are measured against `geo08`. The Antarctic source is the same in both.
- Share of the budget surface deeper than 10 km, from the Slab2 nodes inside each edge–50 footprint (each node cos(lat) / cos(dip), as the STATS surface area): margin 0.918; seg1 0.846, seg2 0.916, seg3 0.903, seg4 0.903, seg5 0.994, seg6 1.000, seg7 0.944. The brief expected about 0.81 for the margin. The footprint starts at 6.5 km depth and only 9.4 % of its nodes lie above 10 km; in seg6 the western edge is already 9.7 km deep. The 0.81 is psha8's area over ours (438 325 / 538 743 km²), and psha8's margin was also shorter (17.6–45.6° S against 15.5–45.55° S).
- What changed in the lists (rule H χ 0.8): the moment that sat above cap + 0.5 σ moves into the bins from cap − 0.57 to cap + 0.14, so the Gaussian's rate roughly doubles. Margin: list end 10.0 → 9.7 (Mmax); N(≥ 8) 0.0396 → 0.0404; N(≥ 9) 0.0045 → 0.0053. Segments: N(≥ 8) up 7–49 %, most on seg3–seg5.

*Record check, rule H χ 0.8: events expected / observed (weighted), and the Poisson probability of the observed count on its side (as few when fewer are observed, as many when more):*

| | Mw ≥ 7.5 since 1830 | Mw ≥ 8.5 since 1550 |
|---|---|---|
| margin, reference (+ 0.5 σ) | 27.4 / 31.8, P 0.21 | 6.8 / 7.7, P 0.37 |
| margin, `h_upper_2s` (+ 2 σ) | 27.0 / 31.8, P 0.19 | 6.4 / 7.7, P 0.31 |
| margin, `budget_10km` | 27.2 / 31.8, P 0.20 | 6.6 / 7.7, P 0.34 |
| segments summed, reference (+ 0.5 σ) | **46.7 / 32.0, P 0.015** | 14.0 / 7.9, P 0.063 |
| segments summed, `h_upper_2s` (+ 2 σ) | 39.8 / 32.0, P 0.12 | 11.9 / 7.9, P 0.16 |
| segments summed, `budget_10km` | **45.1 / 32.0, P 0.026** | 13.1 / 7.9, P 0.096 |

The + 2 σ numbers reproduce `stats-11` (`fits_geodetic.csv`) within 1e-4. The excess at Mw ≥ 7.5 comes from seg3–seg5 (32–23.3° S): with the reference cut they expect 24.7 events against 10.5 observed (seg3 6.4 / 2.8, seg4 9.2 / 4.8, seg5 9.1 / 2.9, P 0.020). The other four segments are within one event of the record or below it (seg1 5.1 / 5.1, seg2 7.0 / 7.7, seg6 5.4 / 4.8, seg7 4.5 / 3.9).

*Return time of the characteristic part (1 / the Gaussian's rate), years, reference / + 2 σ / budget from 10 km:* margin 596 / 1 140 / 824; seg1 1 115 / 2 488 / 1 708; seg2 338 / 637 / 399; seg3 78 / 142 / 95; seg4 81 / 154 / 96; seg5 69 / 128 / 69; seg6 209 / 383 / 209; seg7 318 / 575 / 346.

*Per unit, rule H χ 0.8 (`tables/upper_end.csv`): the magnitude whose median rupture fills the surface (Strasser / Thingbaijam / Allen–Hayes, OpenQuake's areas) and the share of the list's moment above it, + 2 σ → + 0.5 σ:*

| unit | cap | list end | largest event | fills (S / T / AH) | moment above the fill, S; T; AH (%) |
|---|---|---|---|---|---|
| margin | 9.48 | 10.0 → 9.7 | 9.5 | 9.67 / 9.50 / none | 17 → 0; 35 → 23; 0 → 0 |
| seg1 | 9.46 | 10.0 → 9.7 | 9.5 | 9.07 / 8.90 / 9.44 | 74 → 72; 82 → 82; 53 → 34 |
| seg2 | 9.00 | 9.5 → 9.2 | 9.0 | 8.86 / 8.70 / 8.81 | 59 → 46; 71 → 68; 66 → 59 |
| seg3 | 8.27 | 8.8 → 8.5 | 8.3 | 8.41 / 8.24 / 8.32 | 38 → 5; 60 → 47; 50 → 28 |
| seg4 | 8.51 | 9.0 → 8.7 | 8.5 | 8.70 / 8.53 / 8.54 | 31 → 0; 55 → 31; 55 → 31 |
| seg5 | 8.38 | 8.9 → 8.5 | 8.0 | 8.54 / 8.37 / 8.42 | 45 → 0; 57 → 30; 57 → 30 |
| seg6 | 8.89 | 9.4 → 9.1 | 8.9 | 8.80 / 8.63 / 8.62 | 69 → 52; 82 → 77; 82 → 77 |
| seg7 | 8.98 | 9.5 → 9.2 | 9.0 | 8.78 / 8.62 / 8.61 | 74 → 66; 84 → 82; 84 → 82 |

On seg1, seg2, seg6 and seg7 much of the moment stays above the fill after the cut: there the cap is the fitted corner, above the fill, so the line itself runs past it (the cap rule, out of scope). OpenQuake gives those ruptures the whole segment (D-IF-05). The largest event is the highest bin with a count in `fmd_counts.csv`.
- Trial, not used (Pablo, 30 Nov: "Just as a learning, Can you show me what it would be to merge the three segments, both for the geodetic and seismic fits?"): seg3–seg5 merged into one unit, built as STATS builds a segment (the three weights summed, its own Mc(t), the historical steps), with rule H on the summed surface (142 970 km², Strasser magnitude 8.80, the cap). Seismic fit: b 0.90 (0.82–0.93 apart), Mmax 8.7, N(≥ 7) 0.158 per year against 0.171 apart; 11.6 events of Mw ≥ 7.5 expected since 1830 against 12.0 apart, 10.4 observed. Rule H χ 0.8: the Gaussian moves up to 8.2–8.9 (one per 138 yr); Mw ≥ 7.5 15.7 expected against 24.7 apart (P 0.088 against 0.002); Mw ≥ 8.5 5.6 against 5.0 apart, 1.6 observed (P 0.085). The seven segments with these three merged: Mw ≥ 7.5 37.7 / 31.9 (P 0.20), Mw ≥ 8.5 14.6 / 7.9 (P 0.047). Merging fixes the 7.5 check and moves the excess to 8.5. `trials/if_merge_seg345/` (`merge.py`, `merge.csv`, `merge.png`, `merge.log`).

### Outputs (run ids, paths)
- `runs/interface/if-04` (log `runs/interface/if-04.log`, check `if-04_oqcheck.log`): the `if-03` set plus `tables/record.csv` (per variant and unit, and the segments summed) and `tables/upper_end.csv`. `nrml/tree.json` has 27 branches, each now with the fields `upper` and `budget_top`; `nrml/tornado.json` has 29 rows.
- `runs/interface/if-03`: superseded by `if-04`; its seismic files are unchanged in `if-04`.
- Code: `src/psha9/interface/mfd.py` (`rule_h` with the two-sided cut and a budget factor, `gauss`, `record`, `bins`); `src/psha9/interface/build.py` (`below`, `record_check`, the two rows, the fields `upper` and `budget_top`, the moment check against each list's own budget); `config/interface.yaml` (`rule_h`, `run: if-04`); `config/model.yaml` (tornado `upper`, `budget_top`); `tests/test_interface.py` (`test_rule_h_cut_holds_the_budget`; 5 tests pass).

### Figures to look at
- `runs/interface/if-04/figs/mfds.png` against `if-03/figs/mfds.png`, bottom row: the moment-constrained curves now end at Mmax (9.7 on the margin) instead of 10.0. On 32–29.9°, 29.9–26° and 26–23.3° S the bump is taller and lower (Mw 7.7–8.5), above the observed rates there.
- `figs/n8_branches.png`: the χ rows move to higher N(≥ 8). `geometry.png` and `closure.png` are unchanged.
- `trials/if_merge_seg345/merge.png` (trial, not used): seg3–seg5 apart and merged, the seismic fit and rule H against the observed rates of 32–23.3° S.

### Decisions with Pablo (in his words)
- D-IF-13 (30 Nov, through the brief): "I want our treatment to be solid scientifically ... im trusting with you on this one, even if we tornado the differences".
- Question 1, the segments' excess at Mw ≥ 7.5 (30 Nov): "a, keep it as a limitation." D-IF-13 stands with the + 0.5 σ cut. The limitation to state: the moment-constrained branch on seven segments expects 46.7 events of Mw ≥ 7.5 since 1830 against 32.0 observed (P 0.015), from seg3–seg5 (32–23.3° S); the full margin passes.

### Defaults taken
- Share below 10 km from the Slab2 nodes inside each footprint, as the brief names it: 0.918 on the margin, not the expected 0.81, which compares psha8's area with ours (see Done).
- `budget_10km`: the Antarctic source unchanged (D-IF-10: always on, not a tornado factor; its plane starts at 5 km).
- `h_upper_2s` built from the `stats-11` rows as STATS wrote them, so its files equal `if-03`'s; its moment holds the budget to the rounding of the stored rate (0.99999), as in `if-03`.
- Where the line alone reaches a budget, its corner is solved below the cap with no Gaussian, as in STATS. No unit needed it: every reference and `budget_10km` list has a Gaussian.
- Record check from STATS `fmd_counts.csv` (full catalogue, tapered). Each bin's expected count is taken over its complete years, and bins above the counts get the span from 1550, as `geodetic.record` does. Only χ 0.8, the brief's and STATS.md's case.
- Branch ids get the suffixes `_up2` and `_top10`; row ids as the brief names them.
- The moment check compares each rule H list with the budget it was built for, so `budget_10km` is checked against its reduced budget.

### Questions for Pablo
1. (Answered 30 Nov: (a), see Decisions.) With the new cut, the seven segments summed fail the record at Mw ≥ 7.5: 46.7 expected against 32.0 observed since 1830 (P 0.015). At Mw ≥ 8.5 they pass (14.0 against 7.9, P 0.063). D-IF-13 says the rule stands if the record check still passes. The brief's trigger is the 8.5 check, so I raise it because DECISIONS names both. The excess comes from seg3–seg5, where the caps are low (8.27–8.51) and the moment deficit is large. Cutting at + 0.5 σ puts that deficit into Mw 7.7–8.6 events, which the record since 1830 does not show. With + 2 σ, a third to a half of it sat above what those surfaces hold, and that is why + 2 σ passed. The budget from 10 km does not fix it (P 0.026); the margin passes in every case. Options:
   - (a) keep D-IF-13 and state the segmented moment-constrained branch's excess at Mw 7.5–8.5 on 32–23.3° S as a limitation. That branch is 0.25 of the tree; the margin passes.
   - (b) make the budget from 10 km the reference: it still fails at 7.5.
   - (c) go back to + 2 σ: it passes, but 17–35 % of the margin's moment sits above what its surface holds.

   Recommendation: (a). It is the referenced cut (GEM), and the record is telling us something real: on 32–23.3° S the full budget at χ 0.8 does not fit into segment-sized ruptures. The full-margin geometry, which passes, carries the other half of that branch.

### Requests for other sessions
- HAZ (note): read `runs/interface/if-04/nrml/tree.json`, the same layout as `if-03` (27 branches, three files each, weights in `source_lt_interface.xml`). `tornado.json` has two new rows measured against `geo08`: `h_upper_2s` and `budget_10km`. Files are from Mw 5.0; `minimum_magnitude = 5.5` for the tornado jobs; 600 km; "Subduction Interface". Example jobs in `if-04/oqcheck/`.
- Orchestrator: D-IF-12 could read `if-04` with "rule H lists run to the larger of Mmax and cap + 0.5 σ (margin and seg1 to Mw 9.7)". D-IF-13 stands (Pablo, 30 Nov, option (a)), with the limitation stated as in Decisions. STATUS: IF `if-04`.

### Learnings (proposed lines)
- Cutting the characteristic Gaussian lower while holding the budget moves moment into smaller, more frequent events. Check the record at Mw ≥ 7.5, not only at the top.
- A budget area "from 10 km" removes only about 8 % of the Chilean interface surface: the western edge is 6.5–11 km deep.

### Left to do
- Nothing for this brief: Pablo chose (a), so `if-04` stands as built.


## Brief IF_03 (1 Dec): the interface tree after the tornado

**Kind:** Update, a new selection from files that exist where possible. No method changes.

**Read first:** `orchestration/DECISIONS.md` (D-IF-01 to D-IF-13, D-STA-07, D-LT-08).

**The tree:**
- geometry: full margin / seven segments, 0.5 / 0.5;
- rate model: seismic / moment-constrained, 0.5 / 0.5; the moment-constrained model at χ 0.8 only (D-IF-02);
- rates and b from the full catalogue only (D-STA-07): no declustered paths;
- b on the segments: own / shared, 0.5 / 0.5 (D-IF-09);
- (a, b) under the seismic model: 0.185 / 0.63 / 0.185;
- rupture scaling: Strasser / Thingbaijam / Allen–Hayes, 1/3 each.
**Tornado rows:** all of `if-04`, plus what left the tree: χ 0.7 and 0.9, whole-margin b on the segments, the declustered fits (four algorithms).

**Tasks:** `config/model.yaml` (interface block); `runs/interface/if-05` with `tree.json`, `tornado.json`, `source_lt_interface.xml`, the note for HAZ; kept branch files identical to `if-04` (say so, with the check); weights sum to 1 at every level; moment checks; parse check. One line in the report per check.

**Report:** below this brief. Last chat line: "Report written to `orchestration/IF.md`."

## Report IF_03 (1 Dec)

### Done
- The tree in `config/model.yaml` (interface block), as in the brief:
  - geometry 0.5 / 0.5;
  - rate model 0.5 / 0.5, the moment-constrained model at χ 0.8 only;
  - full catalogue only;
  - b on the segments own / shared 0.5 / 0.5 (seismic model);
  - (a, b) 0.185 / 0.63 / 0.185 (seismic model);
  - rupture scaling 1/3 each.
  
  That gives 11 branches (margin 4, segments 7), and 33 files in `source_lt_interface.xml`.
- Tornado: the 29 rows of `if-04`, unchanged.
  - Everything that left the tree was already a row there: `geo07`, `geo09` (against `geo08`), `b_margin` (against `seg`), and `decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer` (against `ref`).
  - These rows now come from lists in `model.yaml` (`tornado: chi, b, convention`) instead of the code.
- Built `runs/interface/if-05` (38 s). Checks:
  - Kept files: all 93 files (31 branches × 3 scaling relations) are byte-identical to `if-04` (`filecmp`, full content). There are no new files. The 36 files of `if-04` that are dropped belong to 12 branches:
    - the nearest-neighbour paths that are not the tornado row (margin p05/p95; segments own and shared × 3);
    - whole-margin b p05/p95;
    - segments χ 0.7 / 0.9.
  - `tornado.json`: 29 rows, each identical to `if-04` (id, level, branches, files, against).
  - Weights:
    - every set in `tree.json` sums to 1 (geometry, rate model, b per segment, (a, b), rupture scaling);
    - the 11 branch weights sum to 1, and so do the 33 weights of `source_lt_interface.xml`;
    - the levels with one option are under `fixed`: χ 0.8, rate convention full.
  - Moment checks: 59, all within 0.1 % (seismic 0.99997–1.00004, rule H 0.99999–1.00000).
  - Parse check: OpenQuake 3.26.2 reads every file (`readinput`). The rates it stores match `tables/rates.csv`:
    - margin job: 46 sources (23 branches × interface and Antarctic), |dN5| ≤ 8e-10, |dN8| ≤ 1.1e-6;
    - segments job: 64 sources (8 branches × 8), |dN5| ≤ 2.6e-9, |dN8| ≤ 3.1e-6;
    - the top magnitude is equal everywhere (4 min 30 s).
  - Check figures, as an update against `if-04`. The same four figures. N(≥ 8) of the tree:

    | | tree mean, `if-04` → `if-05` | branch range, `if-04` → `if-05` |
    |---|---|---|
    | margin | 0.0372 → 0.0399 | 0.0216–0.0525 → 0.0285–0.0525 |
    | segments | 0.0641 → 0.0692 | 0.0129–0.1016 → 0.0174–0.0975 |

    The low end rose because the declustered paths left; the top dropped because χ 0.9 left.

### Outputs
- `runs/interface/if-05`: `nrml/` (93 files, `tree.json`, `tornado.json`, `source_lt_interface.xml`, `branches.json`), `tables/`, `figs/`, `oqcheck/`.
- Logs: `runs/interface/if-05.log`, `runs/interface/if-05_oqcheck.log`.

### Figures to look at
- `runs/interface/if-05/figs/n8_branches.png` against `if-04`: 11 tree branches in blue, the tornado-only branches in grey; the declustered and χ 0.7 / 0.9 rows now hold no blue points.
- `runs/interface/if-05/figs/mfds.png`, bottom row: one seismic line (full catalogue) and the moment-constrained line at χ 0.8, with no χ band.

### Decisions with Pablo
- None in this brief. The tree follows D-IF-02 ("The coupling can be trimmed then"), D-IF-09 ("Own / Share, we keep it 0.5") and D-STA-07 ("It is settled no declustering for rates, yes for spatial field").

### Defaults taken
- b own / shared applies under the seismic model only, as in `if-04`. The moment-constrained lists stay on the STATS rule H fits with own b; a shared-b rule H would be a new fit, not a selection.
- Levels with one option (χ, rate convention) are left out of `sets` in `tree.json` and listed under `fixed`.
- The tornado rows that left the tree moved from the code into `model.yaml` lists (`chi: [0.7, 0.9]`, `b: [margin]`, `nn` added to `convention`). The row ids and contents are unchanged; `decl_nn` now sits next to the other declustered rows in `tornado.json`.
- `mfds.png`: the figure code is unchanged. Its χ band is empty now that χ is fixed, which is why there is a `RuntimeWarning` (a mean over no branches) in the log.
- No stale-job check: `oq` is not on the PATH, and the parse check reads the sources without the engine.

### Questions for Pablo
- None.

### Requests for other sessions
- HAZ (note): read `runs/interface/if-05/nrml/tree.json`.
  - 11 branches (margin 4, segments 7), three files each; the branch weight × 1/3 is the weight of each file (as in `source_lt_interface.xml`). The levels that are fixed now are under `fixed`.
  - `tornado.json` has the same 29 rows as `if-04` (ids, files, `against`).
  - The files start at Mw 5.0: set `minimum_magnitude = 5.5` for the tornado jobs, 5.0 in the final run. Integration distance 600 km; "Subduction Interface". Example jobs in `if-05/oqcheck/`.
- Orchestrator: update D-IF-12 to `if-05` (1 Dec: 11 tree branches, 29 tornado rows, the files identical to `if-04`), and update the STATUS line.

### Learnings
- A tree trimmed after the tornado is a selection: rebuild it from the same fits and check the kept files byte for byte against the previous run.

### Left to do
- Nothing. Pablo commits `config/model.yaml`, `config/interface.yaml`, `src/psha9/interface/build.py` and this report.

## Brief IF_04 (3 Dec): the interface tree pruned

(Given in the chat on 3 Dec; copied here as given.)

IF_04: the interface tree pruned (D-IF-05, D-IF-14, D-LT-08). Update, a new selection from files that exist; no method change. Tree: geometry full margin / seven segments 0.5 / 0.5; under the full margin the rate model seismic / moment-constrained 0.5 / 0.5 (χ 0.8); under the segments the seismic fits only (no moment-constrained rates), b own / shared 0.5 / 0.5; (a, b) percentiles under the seismic model 0.185 / 0.63 / 0.185; rupture scaling Strasser / Allen–Hayes 0.5 / 0.5 (Thingbaijam out). Tornado rows: all of if-05, plus what left the tree (the segments with moment-constrained rates; Thingbaijam). Write `runs/interface/if-06` with `tree.json`, `tornado.json`, `source_lt_interface.xml` and the note for HAZ; kept files byte-identical to if-05 (say so, with the check); weights sum to 1 at every level; source ids unique across branches; parse check. HAZ then reruns the trees at the 21 sites and the grid; the expected change is the reweighting preview in `trials/pruned_tree/pruned.csv` (coastal interface −7 to −17 % north of 30° S, −2 to −5 % south of Valparaíso).

## Report IF_04 (3 Dec)

### Done
- The tree in `config/model.yaml` (interface block):
  - geometry 0.5 / 0.5;
  - under the full margin, the rate model seismic / moment-constrained 0.5 / 0.5 (χ 0.8);
  - under the segments, the seismic fits only, with b own / shared 0.5 / 0.5;
  - (a, b) 0.185 / 0.63 / 0.185 under the seismic model;
  - rupture scaling Strasser / Allen–Hayes 0.5 / 0.5.
  
  That gives 10 branches (margin 4, segments 6), and 20 files in `source_lt_interface.xml`.
- Tornado: the 29 rows of `if-05`, plus `seg_geo08` (the seven segments with rule H χ 0.8, measured against `seg`), 30 rows in all. Thingbaijam was already a row (`msr_thingbaijam`, the reference with Thingbaijam alone, against `ref`).
- Source ids are now `<unit>_<branch>_<relation>` (before: `<unit>_<branch>`), so the two scaling files of a branch no longer share ids.
- Built `runs/interface/if-06` (40 s). Checks:
  - Kept files: the same 93 files as `if-05` (31 branches × 3 relations), none new and none dropped. With the relation suffix removed from the source ids (the only change inside them), every file is byte-identical to `if-05`.
  - Source ids:
    - all 330 ids across the 93 files are unique;
    - the job of `source_lt_interface.xml` reads 112 sources, all with ids of their own;
    - before, OpenQuake told the scaling files of one branch apart by appending the branch id (`!b…`), because the relation changes the source's checksum.
  - `tornado.json`: 30 rows.
    - The kept rows equal `if-05` except for their scaling weights: Strasser / Allen–Hayes 0.5 / 0.5 instead of the three relations at 1/3, and so their file lists change too.
    - The three single-relation rows are unchanged.
  - Weights:
    - every set in `tree.json` sums to 1 (geometry; rate model under the full margin; b per segment; (a, b); rupture scaling);
    - the 10 branch weights sum to 1, and so do the 20 weights of `source_lt_interface.xml`;
    - fixed: χ 0.8, rate convention full, and the rate model under the segments (seismic).
  - Moment checks: 59, all within 0.1 %; the same lists as `if-05`.
  - Parse check: OpenQuake 3.26.2 reads every file (`readinput`, all 31 branches and their three relations). The rates match `tables/rates.csv`:
    - margin job: 46 sources (23 branches × interface and Antarctic), |dN5| ≤ 8e-10, |dN8| ≤ 1.1e-6;
    - segments job: 64 sources (8 branches × 8), |dN5| ≤ 2.6e-9, |dN8| ≤ 3.1e-6;
    - the top magnitude is equal everywhere.
  - Check figures, as an update against `if-05`. N(≥ 8) of the tree:

    | | tree mean, `if-05` → `if-06` | branch range, `if-05` → `if-06` |
    |---|---|---|
    | margin | 0.0399 (unchanged) | 0.0285–0.0525 (unchanged) |
    | segments | 0.0692 → 0.0466 | 0.0174–0.0975 (unchanged) |

    The segments' top branch is their seismic p95 with own b (0.0975). The moment-constrained one (0.0918) now sits in the tornado.

### Outputs
- `runs/interface/if-06`: `nrml/` (93 files, `tree.json`, `tornado.json`, `source_lt_interface.xml`, `branches.json`), `tables/`, `figs/`, `oqcheck/`.
- Logs: `runs/interface/if-06.log`, `runs/interface/if-06_oqcheck.log`.

### Figures to look at
- `runs/interface/if-06/figs/mfds.png`, bottom row, against `if-05`: the segments carry the seismic mean only; the full margin is unchanged.
- `runs/interface/if-06/figs/n8_branches.png`: the segments' moment-constrained point is now grey (tornado only).

### Decisions with Pablo
- None in this brief. The tree follows D-IF-05 (Pablo, 3 Dec: "Keep str and ah, and remove thing") and D-IF-14 (Pablo, 3 Dec: "ok remove segments only", "Keep the levels").

### Defaults taken
- **Source ids carry the scaling relation.** The brief asks for files byte-identical to `if-05` and for unique source ids, and in `if-05` the scaling files of each branch shared their ids. So the id is the one change inside the files, and the identity check is made with the suffix removed.
- **The tornado rows use the tree's scaling weights** (Strasser / Allen–Hayes 0.5 / 0.5), as the `if-05` rows used that tree's 1/3. `msr_thingbaijam` is the reference with Thingbaijam alone.
- **Thingbaijam files are still written for every branch**, so every branch has the same three files. Only the reference's Thingbaijam file is used, by its row.
- **`mfds.png`:** where the tree has no moment-constrained branch (the segments), the figure code now skips that band and line, as it already skipped missing conventions. Without this it stopped with an error. No change to the design.
- **`oqcheck.py`** reads the branch id from the new source id (it drops the relation suffix).
- **No stale-job check:** `oq` is not on the PATH, and the parse check reads the sources without the engine.

### Questions for Pablo
- None.

### Requests for other sessions
- HAZ (note): read `runs/interface/if-06/nrml/tree.json`.
  - 10 branches (margin 4, segments 6), two files each (Strasser, Allen–Hayes); the branch weight × 1/2 is the weight of each file (as in `source_lt_interface.xml`).
  - Source ids are now unique across all interface files (`<unit>_<branch>_<relation>`), so the interface tree runs as one job without OpenQuake renaming ids.
  - `tornado.json`: 30 rows. The new row is `seg_geo08`, against `seg`. The rows are at Strasser / Allen–Hayes 0.5 / 0.5; `msr_thingbaijam` is the reference with Thingbaijam alone.
  - The files start at Mw 5.0: set `minimum_magnitude = 5.5` for the tornado jobs, 5.0 in the final run. Integration distance 600 km; "Subduction Interface". Example jobs in `if-06/oqcheck/`.
  - Then the reruns in the brief: the 21 sites and the grid, against the preview in `trials/pruned_tree/pruned.csv`.
- Orchestrator:
  - update D-IF-12 to `if-06` (3 Dec: 10 tree branches, 30 tornado rows, the files identical to `if-05` apart from the source ids);
  - D-IF-11 is superseded: the segmented moment-constrained row is back as `seg_geo08`, now that the segments' tree leaves it out (D-IF-14);
  - update the STATUS line.

### Learnings
- A source id must be unique across every file of a job, including the copies of a source that differ only in scaling relation. OpenQuake renames a repeated id only when the content differs, and a parse check that compares rates cannot see a scaling relation mixed up.

### Left to do
- Nothing. Pablo commits `config/model.yaml`, `config/interface.yaml`, `src/psha9/interface/build.py`, `figs.py`, `oqcheck.py` and this report.


## Brief IF_05 (4 Dec): one rule for the segment rates, judged on the large events

**Kind:** analysis and a proposal, in `trials/segment_rule/`. Nothing in `runs/` or `config/` changes in this brief; `if-07` follows Pablo's choice.

**Why:** the segment rates are each segment's own fit, extrapolated from its Mw 5 seismicity. seg3 (29.9–32° S, the Fray Jorge coast) expects 2.3 × its Mw ≥ 7 record, from no cause that can be removed (D-IF-15, `trials/seg_fits/`). Along the margin the large events follow fault area (r 0.88), not the Mw 5 count (r 0.08). GEM, NZ 2022 and USGS 2023 Alaska set the large interface events by area, moment or paleoseismology and the moderate ones by seismicity; none extrapolates a segment's own Mw 5 to its great events. The same principle as IS_05: the model is built from the small events and judged on the large ones it must forecast.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (Interface, D-IF-03, D-IF-09, D-IF-13 to D-IF-15, D-STA-04, D-LT-08, D-HAZ-13); `orchestration/HAZ.md`, Report HAZ_02, "The segment fits" and Q14, and `trials/seg_fits/`, `trials/tornado_rows/` (rows `seg_area`, `seg3rec`); `docs/methods/CSN_COMPARISON.md` section 7; `refs/pagani_etal_2021.pdf` pp. 226, 230 (GEM's segment MFD); `docs/methods/SEGMENTATION.md`.

**Tasks:**
1. Rules to compare, each one rule for all seven segments, Mw 5.0 floor (D-IF-12), own Mmax per segment:
   (a) own fits (now);
   (b) the full margin's MFD shared out by fault area (the `seg_area` row);
   (c) a hybrid as GEM: the segment's own fit for the moderate magnitudes and the area-shared rates for the large ones, with a stated crossover and how the two join (say which form has a precedent, page cited);
   (d) any other rule you find in the literature that fits our data (cited), at most one.
2. Judge every rule on the record, per segment and summed: expected against observed Mw ≥ 7, ≥ 7.5 and ≥ 8 in the windows of the completeness table, with stats' dispersion band; one summary score per rule (mean |ln(expected / observed)| and a likelihood). A prospective check where the events allow it: fit before 1990, score after.
3. What each rule does to the hazard, by reweighting the haz-07 rows where it can (as `trials/pruned_tree/`), otherwise one HAZ-style job on this machine at the 25 sites: interface and total PGA 475 yr at the coast (Fray Jorge coast, Huasco coast, Los Vilos, La Serena, Valparaíso) and in the south (Valdivia, Puerto Montt: the area rule raises them).
4. What the tree becomes under each rule: does the b own / shared level (D-IF-09) still mean anything; do the geometry weights (D-IF-03) need a word.

**Questions for Pablo:** one, at the end: the rule for the segment rates, with one table (rules × record scores × hazard at the seven sites), one figure and your recommendation; the rejected rules become tornado rows.

**Out of scope:** the full margin (it passes its record), χ, the scaling relations, new source runs (`if-07` after Pablo's choice), the in-slab.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/IF.md`."

## Report IF_05 (4 Dec)

### Done
Trial, not used (`trials/segment_rule/`). Nothing in `runs/` or `config/` changed.

**1. The rules.** Each rule applies to all seven segments, from the Mw 5.0 floor, with each segment's own Mmax and corner (cat-23, the stats-11 tables, `stats.run.fit` tapered ML):
- **(a) own:** each segment's own fit (the tree now). The refit reproduces the `if-06` lists to 1e-4.
- **(b) area:** the full margin's fit shared out by fault area, with the margin's b (the tornado row `seg_area`).
- **(c) switch at Mw 7.0:** the segment's own fit for Mw 5.0–6.9, the area-shared rates from the Mw 7.0 bin up, with the incremental rates switching at 7.0.
  - Precedent for the crossover and the join: USGS 2023 Alaska, gridded seismicity for the "small M5–7 earthquakes", a finite-fault model "used for M7+ earthquakes" (petersen_2024 p. 30).
  - Our own basis for 7.0: the first historical step (7.0 from 1905, D-STA-03), and the large-event shares follow area from Mw 7 (r 0.88, D-IF-15).
  - GEM's own join is a different form: the larger of the GR and the characteristic rate in every bin, with a transition magnitude per segment (pagani_etal_2021 p. 230; p. 231 "transition ... on a per-segment basis"). I scored it and ran it too, as `gem_max`.
- **(d) seismicity:** the full margin's fit shared out by each segment's share of the declustered (nearest-neighbour) Mw ≥ 5.1 since 1964. This is the smoothed-seismicity rule of GEM's GR part and the USGS grids (pagani_etal_2021 p. 230; petersen_2024 p. 30), and our spatial pattern for in-slab and crustal (D-LT-08).

**2. The record** (stats' check inside each segment's table, 5–95 % band with the cluster dispersion). Observed, segments summed: Mw ≥ 7 57.2, ≥ 7.5 32.0, ≥ 8 14.1.

| rule | Mw 5.0–6.9, expected / observed per segment | mean \|ln(e/o)\| per segment, Mw ≥ 7 / 7.5 / 8 | in band (7 segments × 3) | summed, Mw ≥ 7 / ≥ 8 expected | ΔlogL, Mw ≥ 7 bins | ΔlogL, fit before 1990 |
|---|---|---|---|---|---|---|
| (a) own | 0.98–1.02 | 0.35 / 0.22 / 0.39 | 21 | 59.8 / 10.1 | 0 | 0 |
| (b) area | **0.42–2.88** | 0.21 / 0.43 / 0.68 | 21 | 54.0 / 9.3 | +2.5 | +3.6 |
| (c) switch at Mw 7 | 0.98–1.02 | 0.21 / 0.43 / 0.68 | 21 | 54.0 / 9.3 | +2.5 | +3.6 |
| GEM max | 0.98–2.88 | 0.31 / 0.20 / 0.37 | 21 | 69.2 / 11.5 | +0.4 | +3.4 |
| (d) seismicity | 0.76–1.65 | 0.43 / 0.35 / 0.56 | 21 | 53.3 / 8.5 | −1.9 | +2.4 |

Correction (4 Dec, after Pablo's question): the first version of this table used a Poisson band by mistake. The trial's catalogue setup, taken from `trials/interface_bridge/complete.py`, gave every event its own cluster. With the nearest-neighbour clusters of stats (D-STA-08) every rule is in band on all 21 checks, and the likelihoods and ranking are unchanged. The Mw 5.0–6.9 check is below.

- **Mw ≥ 7, per segment** (ln e/o):
  - own: seg3 +0.83, seg4 +0.46, seg7 −0.41;
  - area and switch: all within ±0.33 except seg5 (−0.55).
  
  On the ≥ 7 bins the area-shared rates are 2.5 log units more likely than the own fits; most of that comes from seg3 (+1.6), with seg5 (−0.7) and seg1 (−0.4) against.
- **Mw ≥ 7.5 and ≥ 8:** the area-shared rates are worse in mean |ln| (0.43 and 0.68 against 0.22 and 0.39). Each segment caps its ruptures at its own corner, so the seven summed expect 9.3 Mw ≥ 8 against 14.1 observed. The own fits miss the same way (10.1), and so does every rule (8.5–11.5). The full margin expects 11.1 and passes (D-IF-13).
- **The two scores disagree** because the mean |ln| weighs a class of 1–4 events as much as a class of 50. The likelihood weighs by the counts, so I rank by the likelihood.
- **The moderate events decide between (b) and (c)** (`moderate.csv`). Counts as the fits count them: class and magnitude-error weights, only the events inside each segment's completeness table; the band is negative binomial with the variance of whole clusters (D-STA-08).
  - The area rule falls outside that band in 3 of 7 segments:
    - seg1: 497 expected against 172 observed (band 322–701);
    - seg3: 114 against 270 (band 36–226);
    - seg7: 259 against 174 (band 182–347).
  - seg2 (× 0.55) stays inside because Maule's sequence widens its band (dispersion 70). seg4, seg5 and seg6 are also inside.
  - The switch keeps each segment's own fit there (0.98–1.02, all inside), and from Mw 7.0 up it scores the same as the area rule.
- **How much the large events weigh in the fits from Mw 5** (`weight.py`, `weight.csv`; Pablo, 5 Dec). Each unit was refitted on Mw 5.0–6.9 alone, with the same table, weights and corner, against the fit on all bins.
  - The Mw ≥ 7 events are 1.4–5.9 % of the fitted events, and 7.5–27 % of the summed magnitude excess over the floor, which is what sets b.
  - Margin: without them, b 0.959 → 0.971 and N(≥ 7) × 0.94. The small and the large events agree.
  - Segments: they move N(≥ 7) by × 0.65 (seg3), × 0.70 (seg4), × 1.36–1.79 (seg1, seg6, seg7), but the Mw 5–6 events dominate. seg3's Mw 5–6.9 alone give 0.091 Mw ≥ 7 per year; with its large events the fit gives 0.059; its record about 0.025.
- **Partial pooling, a first estimate** (`pooled.py`, `pooled.csv`; Pablo, 5 Dec, asking for one general rule). Each segment's rate density of Mw 5.0–6.9 is pulled toward the mean of the seven (random effects, as D-IF-09 pools b). Its own precision comes from the count with the cluster dispersion (var(ln n) = φ / n); τ 0.37.
  - Factors: seg1 × 1.70, seg2 × 0.73, seg3 × 0.67, seg4–seg7 × 0.99–1.10.
  - Mw ≥ 7 expected / observed: seg3 2.30 → 1.53, seg1 0.80 → 1.36, seg2 1.17 → 0.85; seg4 stays at 1.57.
  - Halfway everywhere, not a fix. Not run in hazard.
- **Prospective** (every rule fitted on the catalogue before 1990, scored on 1990–2026; `prospective.csv`):
  - every rule under-predicts the 1990–2026 cluster of great events: Mw ≥ 7, 10.8–14.7 expected against 17.6 observed; Mw ≥ 8, 0.9–1.4 against 5.0. So the test ranks the rules but validates none;
  - the area-shared rates (b, c) are 3.6 log units more likely than the own fits. The gain is in the north (seg7 +2.8, seg6 +0.8) and on seg4 (+1.1);
  - on seg3 the own fit from before 1990 did better (−0.7): it expected 1.2 Mw ≥ 7 against the 2 of 2015, and the area-shared rate 0.66. seg3's present excess comes from its Mw 5 seismicity after 1990.

**3. The hazard.**
- **Method:** a HAZ row job on this machine at the 25 sites of `haz-07` with its settings (calc 742, 7 min; GMM set fit, Mw ≥ 5.5, 600 km). It ran the segment path (seismic, ML, Strasser and Allen–Hayes 0.5 / 0.5) under own, switch, GEM max and seismicity; the own path equals `haz-07`'s `row_if_seg` to 2e-7. The area rule is the tornado trial's row (rs1) against `row_if_seg`.
- **The tree:** `haz-07`'s `tree_if` (fit set) with its segment half scaled, level by level, by each rule's rate ratio to the own path; the total adds `haz-07`'s in-slab and crustal trees.
- **Result:** PGA 475 yr, interface tree, % against the own fits (total in brackets):

| site (own: interface / total, g) | (b) area | (c) switch at Mw 7 | GEM max | (d) seismicity |
|---|---|---|---|---|
| Fray Jorge coast (1.28 / 1.61) | −20 (−10) | −16 (−8) | 0 | −2 (−1) |
| Los Vilos (0.88 / 1.07) | −16 (−8) | −12 (−7) | 0 | −1 (0) |
| La Serena (0.72 / 1.03) | −13 (−4) | −11 (−4) | 0 | −3 (−1) |
| Huasco coast (1.21 / 1.47) | −11 (−6) | −10 (−6) | 0 | −5 (−3) |
| Valparaíso (0.94 / 1.14) | −6 (−3) | −5 (−3) | 0 | +2 (+1) |
| Valdivia (0.54 / 0.57) | +10 (+8) | +8 (+7) | +10 (+8) | −11 (−10) |
| Puerto Montt (0.36 / 0.40) | +10 (+8) | +9 (+7) | +10 (+8) | −13 (−10) |

- **What drives it:**
  - the switch does about four fifths of the area rule (it keeps the own Mw 5–7);
  - GEM max leaves 29.9–37° S unchanged (own > area in every bin on seg2–seg4) and raises only the south;
  - the seismicity rule lowers the south: seg1 carries 10 % of the declustered Mw ≥ 5 but 27 % of the area.
  
  Every rule's whole-chain numbers per site and the 25 sites are in `hazard.csv`.

**4. The tree under each rule.**
- **b own / shared (D-IF-09):**
  - under (b) and (d) the level is empty: there is one b, the margin's;
  - under (c) it acts only on Mw 5.0–6.9. In `haz-07` shared b moved the segment path +26 % at Valparaíso and −16 to −17 % at Valdivia and Puerto Montt, mostly through the large magnitudes. Under the switch its reach should shrink to the moderate events, probably below D-LT-01's 10 %; the `if-07` tornado can measure it before the level is fixed or kept;
  - under GEM max it stays where own wins (seg2–seg4).
- **(a, b) percentiles (D-IF-07):** under (c) one level, p05 with p05:
  - below Mw 7 the segment's own percentile; from Mw 7 the margin's percentile shared by area;
  - the segment branch's spread at Mw ≥ 7 becomes the margin's, much narrower than the segments' own (seg1's 5th and 95th 28 × apart).
- **Geometry (D-IF-03):**
  - under (b) and (c), from Mw 7 the two geometries carry the same rate per unit area, so the level becomes a question of rupture extent only (segments stop at the limits with their own Mmax and corner): Mw ≥ 8 0.035 / yr summed against the margin's 0.039;
  - this is D-IF-03's own reason ("inhibit, not prohibit"). The weights can stay at 0.5 / 0.5; D-IF-03 needs one sentence: the segment branch differs from the margin in rupture extent, not in rate;
  - under the own fits the geometry level also changes the rates (segments against margin in `haz-07`: +28 % at Fray Jorge coast, −18 % at Valdivia), which is why it reaches the hazard as much as it does now.

### Outputs
- Code: `trials/segment_rule/rules.py` (the rules, record, prospective check, source files), `moderate.py` (the Mw 5.0–6.9 check), `hazard.py` (the job and the reweighting), `figure.py`.
- Tables in `trials/segment_rule/`:
  - `rules.csv` (b, N5–N8.5 per segment and rule), `mfds.csv`;
  - `record.csv`, `prospective.csv`, `moderate.csv`, `scores.csv`, `hazard.csv`.
- Job, sources and log: `trials/segment_rule/jobs/row_if_segrules` (calc 742, local), `sources/<rule>_<msr>.xml`, `queue_local.log`, `rules.log`.

### Figures to look at
- `trials/segment_rule/segment_rule.png`:
  - a) and b): expected Mw ≥ 7 and Mw ≥ 8 per segment under each rule, with its 5–95 % band, against the observed count;
  - c): the interface tree's PGA 475 yr under each rule against the own fits at the seven sites.
  
  Compare with `trials/seg_fits/segfits.png` (HAZ_02 Q14).
- `trials/segment_rule/mfd_panels.png` (`mfd_panels.py`, asked by Pablo on 4 Dec): N(≥ M) of the full margin and the seven segments under own, area and switch, with the observed rates.
  - The margin panel adds the moment-constrained list and the seven segments summed.
  - Above Mw 8 every segment rule lies below the observed points on seg2, seg6 and seg7, and the segments summed lie below the margin: the segments' own corners.
- `trials/segment_rule/fmd_area.png` (`fmd_area.py`, asked by Pablo on 5 Dec): figure 28 of the paper, its code unchanged, with each segment's fit replaced by the margin's fit shared out by area.
  - The margin's b and bootstrap carry over, with the rate and its replicates × the area share. The band is the margin's uncertainty, not the segment's.
  - Compare with `figures/paper/28_fmd_interface_segments.png`.

### Decisions with Pablo
- None in this brief; the question is below.

### Defaults taken
- **(c)'s crossover at Mw 7.0, the rates switching at that bin.** The incremental MFD steps there by × 0.38 (seg3) to × 1.99 (seg1).
- **GEM's own join** (max per bin) was scored and run as a second hybrid, since it has no stated crossover.
- **(d) is the smoothed-seismicity rule:** the margin shared by the declustered Mw ≥ 5.1 since 1964, the same weights as HAZ_02's "split".
- **Scores:**
  - mean |ln(e/o)| over the segments with events observed;
  - the likelihood is Poisson, over the 0.1-bin weighted counts from Mw 7.0 inside the tables (the fit likelihood of stats limited to the large events);
  - prospective: Poisson over the counts in [7, 7.5), [7.5, 8) and ≥ 8 per segment.
- **The fit before 1990:**
  - the tables without the steps dated 1990 or later (seg2's 5.0 step of 1994 and the margin's of 1990 drop, so those floors become 5.1);
  - Mmax from the events before 1990;
  - the nearest-neighbour mainshock flags from stats-11's declustering of the whole catalogue.
- **Hazard of the tree:**
  - the rate-ratio scaling of the segment half (the method of `trials/seg_fits/hazard.py`) assumes the (a, b) and b levels scale like the ML path;
  - the rows run from Mw 5.5, the tree from 5.0;
  - `if-07` gives the exact numbers.

### Questions for Pablo
1. **The rule for the segment rates (Q-93).** Recommendation: **(c) switch at Mw 7**. Each segment keeps its own fit for Mw 5.0–6.9; from Mw 7.0 the segments take the full margin's rate per unit area, with the margin's b.
   - The table: the two tables above (record scores, hazard at the seven sites). The figure: `trials/segment_rule/segment_rule.png`.
   - Why (c):
     - it fits the large events best (likelihood +2.5 on the record and +3.6 fitted before 1990, against the own fits), with two free parameters from Mw 7 instead of fourteen;
     - it fits the moderate events too, where the area rule falls outside the cluster band in 3 of 7 segments (seg1 × 2.9, seg3 × 0.42, seg7 × 1.5);
     - it has a published form, USGS 2023 Alaska (petersen_2024 p. 30), and the same spirit as GEM (pagani_etal_2021 pp. 230–231: the lower magnitudes from seismicity, the higher from the segment's area).
   - What it does: coastal interface 29–33° S −11 to −16 % (Fray Jorge coast total −8 %), Valdivia and Puerto Montt +8 to +9 %.
   - Against it:
     - the switch is a step in the incremental MFD at Mw 7.0;
     - the segments still under-predict the summed Mw ≥ 8 record (9.3 against 14.1, inside the band), as every rule does; that is the rupture extent, which the margin branch carries;
     - on seg3 the fit from before 1990 forecast Illapel 2015 better than the area rate.
   - The rejected rules become tornado rows against the new segment path: own fits (`seg_own`), area (`seg_area`), GEM max (`seg_gem_max`), seismicity (`seg_seismicity`).

### Requests for other sessions
- Orchestrator: record the answer to Q-93. With (c):
  - D-IF-03: one sentence on rupture extent;
  - D-IF-09: b own / shared now acts on Mw 5.0–6.9 only, to be measured in the `if-07` tornado;
  - D-IF-15: superseded by the rule.
  
  Then a brief for `if-07` (the rule into `src/psha9/interface/`, the tornado rows above).
- HAZ: nothing now. After `if-07`, the trees at the 25 sites and the grid.

### Learnings
- A rule for the large events must also be checked on the moderate events it implies: the area rule fits Mw ≥ 7 but falls outside the cluster band of the segments' Mw 5–7 counts in 3 of 7 segments.
- Trial scripts that borrow another trial's catalogue setup must carry the clusters of stats: `trials/interface_bridge/complete.py` gives every event its own cluster, which turns stats' band into a Poisson band.
- The mean |ln(expected / observed)| over classes of 1–4 events and the likelihood can rank rules in opposite orders; rank by the likelihood and show both.
- A prospective split at 1990 in Chile is dominated by the cluster of great events of 1995–2016 (5.0 Mw ≥ 8 against 0.9–1.4 expected under every rule): it ranks rules, it does not validate any.

### Left to do
- `if-07` after Pablo's choice.

## Brief IF_06 (5 Dec): full audit of the interface branch

(Given in the chat on 5 Dec; copied here as given.)

Ok. I want a full audit of the entire interface branch. You can relax the use of segments only in the sesumuc branch levl. I need the best fits that is consistent with the observation at the hazard levels that matters. Restruction is always to use referenceable methods, or simple criteria that is easy to defend on a kanuscript. A rule must apply to every segment. Tiny Segments can also be re-merged if necessary. Be thorough

## Report IF_06 (5 Dec)

### Done
Trial, not used (`trials/interface_audit/`). Nothing in `runs/` or `config/` changed.

**Result in one paragraph.** The record of large events does not support seven rate units. Of the 64 segmentations that the six limits allow, the seven-segment model ranks 62nd; the best has two units, Valdivia (45.55–37° S) and the rest of the margin (37–15.5° S), and the full margin as one unit is close behind. In those two units the fit from Mw 5 is stable with the floor and reproduces the large events, and the moment-constrained model passes the record again. The proposal: geometry full margin / two units, 0.5 / 0.5, with seismic / moment-constrained 0.5 / 0.5 on both. (Not taken: Pablo, 5 Dec; see "Decisions with Pablo" and section 11.)

**1. Which magnitudes matter.**
- Mw ≥ 7 gives about 90 % of the exceedance rate of PGA 475 yr at the coast, and Mw ≥ 8 about half; Mw 5–6 gives about 0 % and Mw 6–7 about 10 % (`trials/interface_bridge/disagg.csv`, our margin as built, 15 coastal sites, GMM set fit).
- In the tornado of `haz-07`, the two largest levers of the source model are the two that come from fitting rates per segment:
  - geometry, segments against margin: −26 to +28 % (+28 % at Fray Jorge coast);
  - b per segment: −27 to +31 %.
- The other levers are smaller: (a, b) percentiles −14 to +16 %; moment-constrained model on the margin +5 to +9 %; bottom at 60 km −5 to +17 %; scaling ±5 %; aspect ratio ±3 %; Mmax pad ±3 %; cut shape −1.6 %.

**2. The observation at those magnitudes** (`events.py`, `events.csv`, `counts.csv`).
- Each segment holds 4 to 13 events of Mw ≥ 7 inside the completeness windows, and 3 to 13 independent sequences.
- seg1 (Valdivia): six of its 12.6 events belong to the sequence of May 1960.
- seg3 (Illapel): three independent events since 1830 (1880, 1943, 2015).
- Note (5 Dec, on re-reading): the counts of this section and of the correction in section 5 carry the class weights only (66.2 events of Mw ≥ 7 summed over the segments, 52 sequences). The record tables and the scores use the fits' weights, class × magnitude error (57.2 summed): with those each segment holds 3.8 to 10.9 events and 2.8 to 10.6 sequences of Mw ≥ 7, and the correlation with area is 0.84 on events and 0.21 on sequences (0.84 and 0.27 with the class weights). No score or conclusion changes.

**3. Why a segment's own fit from Mw 5 does not forecast its large events.**
- **The large events enter the fit with little weight** (`trials/segment_rule/weight.csv`, `windows.py`, `windows.csv`): they are 1.4–5.9 % of the fitted events.
  - The fit reads two kinds of window (D-STA-03): the Mw 5.0–6.9 events from 1964 (62 years; 117–515 fitted events per segment) and the large events from 1905 (Mw 7.0), 1830 (Mw 7.5) and 1550 (Mw 8.5) (3.8–10.9 per segment).
  - The Mw 5.0–6.9 events alone expect 0.36–3.6 × the segments' Mw ≥ 7 record (seg1 0.56, seg2 1.14, seg3 3.63, seg4 2.33, seg5 0.75, seg6 0.56, seg7 0.36); the fit on all bins 0.66–2.3 × (0.80, 1.17, 2.32, 1.59, 0.88, 0.79, 0.66). On the full margin: 0.92 and 0.98.
- **The window of the Mw 5.0–6.9 events of a single segment (1964–2026, 62 years) is one or two sequences** (`cycle.py`, `cycle.csv`, `decades.csv`):
  - in seg2, seg3, seg5 and seg6, 44–59 % of the Mw ≥ 5.1 weight since 1964 falls in the three years after their Mw ≥ 7.5 events;
  - one single year holds 30–38 % in seg1, seg2, seg3 and seg6;
  - Valdivia's own sequence lies before the window: 25 events of Mw ≥ 6 in the 1960s against 0–2 per decade afterwards (14 in the 2010s, Maule's southern end and Chiloé);
  - the background rate per unit area (median year) differs by a factor of 8 between seg1 and seg3.
- **The fits of the small segments move with the floor** (`floors.py`, stats-11 `fits_floor.csv`): N(≥ 7) of seg3 falls 28 % from floor 5.0 to 6.0, and seg6 and seg7 rise 19–25 %. The margin and the two units below stay within −5 to +11 % up to floor 6.5.
- **Correction (5 Dec, after Pablo's question: "Are we not going back to 1500-1600 for big earthquakes? that is not 62 years").**
  - The 62 years are the window of the Mw 5.0–6.9 events only; the large events are counted from 1905, 1830 and 1550. The wording above now says so.
  - I also wrote that a segment's rate "depends on where the unit is in its cycle". The numbers do not show that cause: seg6 and seg7 had their great earthquakes inside 1964–2026 and their Mw 5.0–6.9 events expect 0.56 and 0.36 of their record; seg4 had no dominant sequence and expects 2.3 ×.
  - What is shown: in a segment, few and clustered events extrapolated over two magnitude units miss the long record in both directions, and the large events close a third to two thirds of the gap. Whether that is sampling or a real difference along strike between the small and the large events, the data do not separate.

**4. Every segmentation, scored on the same record** (`segmentations.py`, `segmentations.csv`, `segmentation_limits.csv`).
- Method:
  - each unit is a run of neighbouring segments with its own tapered fit from Mw 5.0, as stats fits a unit; a pooled unit is complete where all its members are;
  - its rate is spread by fault area;
  - every model is scored on the seven segments, Mw ≥ 7 inside the windows.
- Five scores, each the gain in log-likelihood against the seven segments:
  - (1) Poisson on the 0.1 bins;
  - (2) negative binomial with the cluster dispersion (D-STA-08);
  - (3) Poisson on whole sequences;
  - (4) and (5): scores (1) and (3) with every unit fitted before 1990 and scored on 1990–2026.

| segmentation (limits kept, ° S) | units | (1) events | (2) clusters | (3) sequences | (4) events, fit < 1990 | (5) sequences, fit < 1990 | mean |
|---|---|---|---|---|---|---|---|
| 37 | 2 | +2.5 | +3.9 | +2.1 | +8.3 | +5.8 | **+4.5** |
| 37, 32 | 3 | +1.9 | +3.5 | +2.3 | +7.9 | +5.9 | +4.3 |
| 32 | 2 | +2.1 | +3.8 | +0.1 | +8.0 | +6.0 | +4.0 |
| 37, 29.9 | 3 | +1.2 | +2.8 | +1.7 | +8.0 | +5.8 | +3.9 |
| 29.9 | 2 | +1.8 | +3.9 | −0.6 | +7.7 | +5.8 | +3.7 |
| none (full margin) | 1 | +1.3 | +3.7 | −0.9 | +7.3 | +5.6 | +3.4 |
| 37, 26 (as the CSN's three zones) | 3 | +0.2 | +1.8 | +1.2 | +5.6 | +4.2 | +2.6 |
| all six (now) | 7 | 0 | 0 | 0 | 0 | 0 | 0 (rank 62 of 64) |

- **By AIC** (two parameters per unit): on events the full margin is best (−26.7 against the seven segments), then the limit at 37° S (−25.0); on sequences the limit at 37° S is best (−24.3), then the full margin (−22.2).
- **Support per limit** (mean score of the 32 segmentations that keep it minus the 32 that do not): only 37° S has support, and only on the sequence score (+2.4). Every other limit is negative or near zero on every score; 26° and 23.3° S lose 2.0 and 3.3 log units when fitted before 1990.
- **On a finer partition** (2° bands by hypocentre, `along.py`): the two units are best or near best on all four scores (Mw ≥ 7 events −35.3, margin −36.1, seven −39.1). The full margin expects 10.5 hypocentres of Mw ≥ 7 south of 39.5° S and 1.75 are observed; the two units expect 6.1.

**5. The other rules, on the same scores** (`audit.py`, `audit_scores.csv`).

| rule | parameters | (1) | (2) | (3) | (4) | (5) |
|---|---|---|---|---|---|---|
| seven own fits (now) | 14 | 0 | 0 | 0 | 0 | 0 |
| own fits from floor 5.5 / 6.0 | 14 | +1.0 / +1.3 | +0.9 / +1.4 | +0.7 / +0.9 | +1.2 / +0.8 | +0.8 / +0.5 |
| own rate, margin's b | 9 | −3.4 | −2.9 | −1.5 | −0.8 | −0.9 |
| margin shared by area, segment Mmax (`seg_area`) | 2 | +2.6 | +2.8 | −1.9 | +3.6 | +1.8 |
| the same, Mmax at least the magnitude that fills the segment | 2 | +2.4 | +3.2 | −1.5 | +6.6 | +4.8 |
| each segment's rate fitted on its own Mw ≥ 7 | 9 | +4.4 | +4.1 | +1.7 | +1.8 | +1.3 |

- Fitting each segment's own large events over-fits: best in sample, poor out of sample.
- **Correction to IF_05 and D-IF-15:** "large events follow fault area (r 0.88)" rests on counting the 1960 sequence as six events. Counting sequences, Valdivia has 5.8 of 52 (11 %) on 27 % of the area, and the correlation is 0.27 (`uniform.py`). Uniform rates still pass (χ² p 0.88 on events, 0.32 on sequences), but area is not evidence for them.

**6. The two units** (`twounits.py`, `twounits.csv`, `twounits_record.csv`; bootstrap of 2 000 whole sequences).

| unit | events | b | Mmax | N(≥ 7) / yr | Mw ≥ 7: expected / observed | Mw ≥ 7.5 | Mw ≥ 8 | Mw ≥ 8.5 |
|---|---|---|---|---|---|---|---|---|
| full margin | 2 291 | 0.96 ± 0.03 | 9.7 | 0.354 | 55.4 / 56.7 | 26.6 / 31.8 | 11.1 / 14.0 | 6.0 / 7.7 |
| north-central, 37–15.5° S | 2 039 | 0.97 ± 0.03 | 9.2 | 0.303 | 46.8 / 46.0 | 21.9 / 26.7 | 8.7 / 11.8 | 4.3 / 6.4 |
| Valdivia, 45.55–37° S | 243 | 0.86 ± 0.09 | 9.7 | 0.054 | 8.8 / 10.9 | 4.6 / 5.1 | 2.2 / 2.3 | 1.3 / 1.4 |

- All are inside the band. Every seismic fit runs low from Mw 7.5 up (6–34 %), the same way in every unit.
- **The moment-constrained model passes again** (rule H, χ 0.8, the cut of D-IF-13; budgets of stats-11 summed):

| unit | cap | characteristic return time | Mw ≥ 7.5 since 1830: expected / observed | Mw ≥ 8.5 since 1550 |
|---|---|---|---|---|
| full margin | 9.48 | 596 yr | 27.4 / 31.8 | 6.8 / 7.7 |
| north-central | 9.17 (Strasser's magnitude of its surface) | 181 yr | 24.9 / 26.7 | 7.3 / 6.4 |
| Valdivia | 9.46 | 1 115 yr | 5.1 / 5.1 | 1.7 / 1.4 |

  It failed on the segments (D-IF-14) because the budget was forced into ruptures of segment size. In the units it goes into the Mw 8.6–9.3 events the record holds, and it is closer to the Mw ≥ 8.5 record than the seismic fit.
- **Mmax** (largest observed + 0.2):
  - on the small segments it failed when fitted before 1990: Antofagasta 1995 (Mw 8.0 against 7.9) and Illapel 2015 (8.3 against 8.1) exceeded it within 36 years;
  - in the two units it holds, and the north-central Mmax (9.2) equals Strasser's magnitude of its surface (9.17).

**7. Published segmentations** (read for this).
- Rong et al.: one tapered GR for "Andean South America" (rong_2014 p. 2364).
- GEM: three segments inside our margin, limits at about 32.5° and 21.7° S (pagani_etal_2021 pp. 232–233).
- Poulos et al.: three interface zones, with the divisions of Martin (1990) and Leyton et al. (2009) (poulos_2019 p. 68; the limits are in a figure, not read off).
- The CSN: three interface faults, 15–25, 25–36 and 36–45° S (as HAZ_02 read their input; the page of bravo_2026 not read for this).
- No published model of Chile uses seven rate units.

**8. The hazard** (`hazard.py`, `hazard.csv`).
- Method: a HAZ row job on this machine at the 25 sites of `haz-07` (calc 763, 3 min; GMM set fit, Mw ≥ 5.5) for the two-unit paths; the trees are put together in rate space from `haz-07`'s `tree_if`.
- PGA 475 yr, interface tree in g (total of the three families in brackets):

| site | now (`if-06`) | full margin 0.5 + two units 0.5 | full margin alone |
|---|---|---|---|
| Arica | 0.35 (0.51) | 0.39, +12 % (0.53) | 0.38, +8 % |
| Iquique | 0.63 (0.83) | 0.68, +7 % (0.86) | 0.65, +3 % |
| Antofagasta | 0.80 (0.90) | 0.93, +16 % (1.01) | 0.90, +12 % |
| Huasco coast | 1.21 (1.47) | 1.23, +1 % (1.49) | 1.19, −2 % |
| La Serena | 0.72 (1.03) | 0.74, +3 % (1.05) | 0.72, 0 % |
| Fray Jorge coast | 1.28 (1.61) | 1.13, −12 % (1.53) | 1.10, −14 % |
| Los Vilos | 0.88 (1.07) | 0.83, −6 % (1.05) | 0.82, −7 % |
| Valparaíso | 0.94 (1.14) | 0.87, −7 % (1.10) | 0.87, −7 % |
| Concepción | 0.85 (0.90) | 0.75, −12 % (0.80) | 0.84, −1 % |
| Valdivia | 0.54 (0.57) | 0.54, 0 % (0.57) | 0.58, +8 % |
| Puerto Montt | 0.36 (0.40) | 0.36, +1 % (0.40) | 0.38, +5 % |

- With the two units on their seismic fits alone: Fray Jorge coast −15 %, Antofagasta +11 %.
- **Fray Jorge coast:** the interface falls to the level of the full-margin model (1.28 → 1.13 g). The total stays at 1.53 g, because the in-slab gives 1.13 g there on its own (Q-90 and Montalva 2017, outside this branch).
- **Concepción:** it falls 12 % because the limit at 37° S lies on the Arauco zone, where the hypocentres of Valdivia's large events concentrate (8.8 events in 39.5–37.5° S against 2.2 expected by the two units). Counted as sequences, the band is not contradicted (3 observed, 1.7 expected). It is the weak point of the two-unit branch.
- **The north** rises because the present fits of seg5–seg7 expect 0.66–0.87 of their Mw ≥ 7 record, and seg5's Mmax (8.2) goes.

**9. The Antarctic plane** (`antarctic.py`, `antarctic.csv`). Its rates come from a moment budget alone (D-IF-10: χ 0.5, 1.82 cm/yr) and fail the catalogue by a factor of ten:

| | model | expected | observed |
|---|---|---|---|
| Mw ≥ 5 since 1964 | 2.30 / yr | 145 | 15 |
| Mw ≥ 6 since 1964 | 0.32 / yr | 19.9 | 1 |
| Mw ≥ 7 since 1905 | 0.043 / yr | 5.3 | 0 (P 0.005) |

  At the cities it adds little (interface at Puerto Aysén 0.10 g of a total of 0.37 g; Punta Arenas 0.02 of 0.05 g), but it is the main source on the coast south of 46° S in the map.

**10. The rest of the branch, checked and kept.**
- **Surface, western edge to 50 km:** as the CSN, GEM (50 km; pagani_etal_2021 p. 233) and the USGS (petersen_2024 p. 30); 60 km stays a tornado row.
- **Fit:** tapered maximum likelihood from Mw 5.0, corner from Mmax; the cut shape and the pads move the hazard by under 3 %.
- **(a, b) percentiles** from whole sequences: −14 to +16 %; kept.
- **Scaling** Strasser / Allen–Hayes: ±5 %; kept.
- **Historical windows:** the `hg` and `mags` rows move it by under 1 % (`haz-07`).

**11. Where the question stands after Pablo's answer (5 Dec): what was tried, what holds, what fails.** Everything tried on the interface rates since IF_02, once, under its verdict. Checks are on the Mw ≥ 7 record inside the completeness windows; scores are gains in log-likelihood against the seven own fits. Severity: *severe* contradicts the record or is what raises the hazard; *moderate* agrees with the record but is hard to defend or misses part of it; *minor* does no harm and solves nothing.
- **Holds:**
  - **The full margin as one unit, seismic fit from Mw 5.0.** Expected / observed 55.4 / 56.7 (Mw ≥ 7), 26.6 / 31.8 (≥ 7.5), 11.1 / 14.0 (≥ 8), 6.0 / 7.7 (≥ 8.5), all in band. N(≥ 7) stays within +8 % up to a fit floor of 6.5 (`floors.csv`); without its Mw ≥ 7 events b goes from 0.959 to 0.971 and N(≥ 7) × 0.94 (`trials/segment_rule/weight.csv`).
  - **The full margin, moment-constrained** (rule H, χ 0.8): 27.4 / 31.8 at Mw ≥ 7.5 since 1830, 6.8 / 7.7 at Mw ≥ 8.5 since 1550. It passes on every margin-scale unit tried (section 6).
  - **The segments' fits at the magnitudes they are fitted on:** Mw 5.0–6.9 expected / observed 0.98–1.02 (figure 28).
  - **Merging:** the best segmentations all have one to three units (section 4).
  - **The yardstick:** the Mw ≥ 7 record with the cluster band (D-STA-08), events and whole sequences, and fits before 1990 scored on 1990–2026.
  - **The rest of the branch** (section 10): surface to 50 km, tapered fit, (a, b) percentiles (−14 to +16 %), Strasser / Allen–Hayes (±5 %); and the pruning of 3 Dec (D-IF-05, D-IF-14).
- **Fails, severe:**
  - **Moment-constrained rates on the seven segments** (`if-02` to `if-05`): Mw ≥ 7.5 since 1830, 46.7 expected against 32.0 observed, from seg3–seg5; the map maximum of 1.69 g (D-HAZ-11). Removed (D-IF-14).
  - **The seven own fits as rate units for the large events** (the tree now): each check in band, but rank 62 of 64; seg3 expects 2.3 × its Mw ≥ 7 record (8.8 against 3.8); the segment half of the tree gives 1.40 g at Fray Jorge coast against 1.10 g for the margin half (`hazard.csv`); N(≥ 7) of seg3 falls 28 % and of seg6 and seg7 rises 19–25 % with the floor at 6.0.
  - **The margin's rate shared by area** (`seg_area`): +2.6 on events but −1.9 on sequences, and outside the cluster band at Mw 5.0–6.9 in 3 of 7 segments (seg1 497 expected against 172 observed; seg3 114 against 270; seg7 259 against 174).
  - **The Antarctic plane** (section 9): 145 events of Mw ≥ 5 expected since 1964 against 15 observed. Severe as a misfit, small at the cities.
- **Fails, moderate:**
  - **Switch at Mw 7.0** (own fit below, the area rule above): the large-event scores of the area rule and the moderate counts of the own fits, but the incremental MFD steps at Mw 7.0 by × 0.38 (seg3) to × 1.99 (seg1).
  - **Two units** (limit at 37° S): the best of the 64 (mean +4.5), stable fits, in band to Mw ≥ 8.5; but the limit's support over no limit is +2.4 on one score of five (the others −0.6 to +0.05), and Concepción falls 12 % at the sharp limit.
  - **The full margin's uniform spread along strike:** 10.5 hypocentres of Mw ≥ 7 expected south of 39.5° S against 1.75 observed (`along.csv`); Valdivia +8 %.
  - **Every seismic fit runs low from Mw 7.5 up** (6–34 %, in band): at Mw ≥ 8 the margin expects 11.1 and the segments summed 9.5–10.3 against 14.1 observed; the segments' own corners take about one event more.
  - **Mmax = largest observed + 0.2 on small segments:** exceeded twice in 36 years when fitted before 1990 (Antofagasta 1995, Illapel 2015).
  - **b per segment** (own / shared, D-IF-09): a lever of −27 to +31 % that rests on the per-segment fits; own rates with the margin's b score below the own fits on all five scores (−0.8 to −3.4).
- **Fails, minor:**
  - **A higher fit floor on the segments** (5.5, 6.0): +0.5 to +1.4.
  - **GEM's join** (the larger of the two rates in every bin; pagani_etal_2021 p. 230): no change from Huasco to Valparaíso, +10 % at Valdivia and Puerto Montt.
  - **The margin shared by seismicity** (declustered Mw ≥ 5.1 since 1964): −1.9 in sample; Fray Jorge coast −2 %, Valdivia and Puerto Montt −11 to −13 %.
  - **Partial pooling of the rate density** (random effects): halfway (seg3 from 2.30 to 1.53 × its record; seg4 stays at 1.57).
  - **Each segment's rate fitted on its own Mw ≥ 7:** +4.4 in sample, +1.8 fitted before 1990: over-fit.
  - **The fit before 1990 as a validation:** every rule expects 0.9–1.4 events of Mw ≥ 8 in 1990–2026 against 5.0 observed; it ranks the rules and validates none.
- **What was learnt:**
  - Mw ≥ 7 gives about 90 % of PGA 475 yr at the coast, and those events are 1.4–5.9 % of what a fit from Mw 5 sees.
  - A fit from Mw 5 is set by the Mw 5.0–6.9 events of 1964–2026, which are 94–99 % of a segment's fitted events; the large events of the long windows (from 1905, 1830, 1550) pull it only part of the way. Those events alone expect 0.36–3.6 × the segments' Mw ≥ 7 record, the full fits 0.66–2.3 ×; on the margin 0.92 and 0.98 (`windows.csv`). The cause in the segments is not established (section 3, correction).
  - The moderate and the large events do not share one pattern along the margin: the background rate per unit area differs by a factor of 8 between seg1 and seg3, while the Mw ≥ 7 counts are compatible with one rate per unit area (χ² p 0.88 on events, 0.32 on sequences). A segment curve tied to its Mw 5 count misses its large events, and one tied to area misses its Mw 5 count.
  - Count whole sequences as well as events (the 1960 sequence).
  - The moment budget works at the scale of the margin and fails when it is forced into ruptures of segment size.
  - At Fray Jorge coast the interface can fall 12–14 % (1.28 to 1.10–1.13 g), but the total stays at 1.52–1.53 g because the in-slab gives 1.13 g there.
  - "Segments" holds two hypotheses, own statistics per segment and limits that stop ruptures. The tree carries them together; this audit speaks to the first only.
- **Not tested:** limits at other latitudes than the six of D-IF-03; the limits as rupture barriers apart from the rates; a rate that varies smoothly along strike, without limits.

**12. After Pablo's recap (5 Dec): the declustered fits, the two hypotheses apart, the literature, and a proposal for the last exploration.** Existing results and reading only: no new fit, no new hazard job. Access to each paper: *held* (in `refs/`, the pages read), *online* (read on the web by the search of this brief, not held), *abstract* (abstract only). Paper content is paraphrased; the pages are given.

**12.1 The existing declustered fits** (stats-11 `declustered_compare.csv`; figure `runs/stats/stats-11/figs/declustered_fmd.png`). Expected ÷ observed Mw ≥ 7, each fit against its own declustered record, with its b:

| unit | full catalogue | nearest neighbour | Gardner–Knopoff | Grünthal | Uhrhammer |
|---|---|---|---|---|---|
| seg1, 45.55–37° S | 0.80 (b 0.86) | 0.67 (b 0.89) | 0.73 (b 0.79) | 0.82 (b 0.74) | 0.70 (b 0.78) |
| seg2, 37–32° S | 1.17 (b 1.02) | 0.79 (b 0.91) | 1.08 (b 0.68) | 1.14 (b 0.64) | 0.91 (b 0.75) |
| seg3, 32–29.9° S | 2.30 (b 0.93) | 2.21 (b 0.87) | 2.01 (b 0.72) | 2.12 (b 0.65) | 1.85 (b 0.79) |
| seg4, 29.9–26° S | 1.58 (b 0.86) | 1.16 (b 0.83) | 1.25 (b 0.73) | 1.31 (b 0.67) | 1.06 (b 0.84) |
| seg5, 26–23.3° S | 0.87 (b 0.82) | 0.71 (b 0.81) | 0.80 (b 0.79) | 0.78 (b 0.78) | 0.62 (b 0.85) |
| seg6, 23.3–19.1° S | 0.78 (b 0.97) | 0.53 (b 0.97) | 0.68 (b 0.79) | 0.71 (b 0.75) | 0.55 (b 0.94) |
| seg7, 19.1–15.5° S | 0.66 (b 0.93) | 0.63 (b 0.90) | 0.71 (b 0.78) | 0.74 (b 0.75) | 0.60 (b 0.85) |
| full margin | 0.98 (b 0.96) | 0.82 (b 0.90) | 0.93 (b 0.76) | 0.98 (b 0.72) | 0.81 (b 0.84) |

- seg3 stays at about twice its record under every method (1.8–2.2); seg4 improves (1.58 to 1.06–1.31); seg6 and seg7 stay under-predicted (0.53–0.74).
- Every check is in band, as with the full catalogue. Declustering does not rescue the per-segment fits.
- In hazard, the nearest-neighbour rates on the reference path are −16 % at Antofagasta, Fray Jorge coast and Valparaíso (`haz-07` tornado, row `decl_nn`).

**12.2 The two hypotheses in existing hazard rows** (`hypotheses.py`, `hypotheses.csv`). Interface PGA 475 yr in g on the seismic ML path, from the rows of `trials/segment_rule/` and `haz-07`; in brackets against the full margin:

| site | full margin | ruptures confined, the margin's rate per km² | confined, own Mw 5.0–6.9 | own fits (now) |
|---|---|---|---|---|
| Arica | 0.36 | 0.32 (-13 %) | 0.31 | 0.29 (-20 %) |
| Iquique | 0.63 | 0.59 (-6 %) | 0.59 | 0.55 (-13 %) |
| Antofagasta | 0.87 | 0.65 (-25 %) | 0.66 | 0.73 (-16 %) |
| Chañaral | 0.83 | 0.60 (-27 %) | 0.63 | 0.74 (-11 %) |
| Huasco coast | 1.15 | 1.01 (-12 %) | 1.04 | 1.28 (+12 %) |
| La Serena | 0.70 | 0.53 (-24 %) | 0.57 | 0.72 (+3 %) |
| Fray Jorge coast | 1.07 | 0.90 (-16 %) | 1.01 | 1.36 (+27 %) |
| Los Vilos | 0.79 | 0.62 (-21 %) | 0.69 | 0.87 (+11 %) |
| Valparaíso | 0.84 | 0.75 (-11 %) | 0.78 | 0.85 (+1 %) |
| Concepción | 0.81 | 0.67 (-17 %) | 0.70 | 0.74 (-9 %) |
| Valdivia | 0.57 | 0.58 (+2 %) | 0.56 | 0.47 (-18 %) |
| Puerto Montt | 0.37 | 0.40 (+8 %) | 0.39 | 0.33 (-12 %) |

- **Ruptures confined** (hypothesis 1 alone, seven limits, Mmax of D-STA-10): −6 to −27 % from Arica to Concepción, +2 to +10 % from Valdivia south. The great events go with it: the seven units summed expect 4.4 events of Mw ≥ 8.5 since 1550 (`trials/segment_rule/rules.csv`), the full margin 6.0, against 7.7 observed.
- **Own statistics** (hypothesis 2 on top): from 0.90 to 1.36 g at Fray Jorge coast (+51 %), and lower than the confined rows north of Antofagasta.
- The present segment branch is the sum of both, so its difference from the margin has two causes with opposite signs.
- **The moderate events:** one rate per km² instead of each segment's own Mw 5.0–6.9 is −10 to −11 % at Fray Jorge coast, Ovalle and Los Vilos and within ±6 % elsewhere (`confined` against `confined_own_moderate`).

**12.3 The six limits as rupture barriers** (the classification of Philibosian and Meltzner 2020, *online*, pp. 7, 10, as taken up for Chile by molina_2021 pp. 19–20, *held*; rupture ends from the held papers and from `crossings.csv`, the extents of Ruiz and Madariaga already in `data/raw/catalog/`):

| limit, ° S | published barrier, class | large ruptures across it | note |
|---|---|---|---|
| 19.1 | Arica, persistent | none of M 8+ | 1868 and 1877 meet there within 0.3° (ruiz_2018 Fig. 1); 1877 may not reach it (metois_2013 p. 8: 20.3–22.6° S) |
| 23.3 | Mejillones, persistent (the evidence weaker, a short record) | none in the current sources | 1877 and 2007 end there, 1995 starts there |
| 26 | Taltal, persistent (the evidence weaker); the barrier is at 25.2–25.5° S | none of M 8+; 1966 (Mw 7.7) by 0.2° | our limit is 0.5–0.8° south of the barrier (kept at 26 for the per-segment fit, `docs/methods/SEGMENTATION.md`) |
| 29.9 | Tongoy / La Serena, persistent | 1730 in ruiz_2018 Fig. 2 only (28.6–36.4° S) | the other sources end 1730 near 30° S (metois_2016 p. 1442; herrera_2024 p. 783) |
| 32 | Juan Fernández Ridge, **frequent** | 1730 in every source; possibly 1647; 1971 (Mw 7.8) by 0.4° | the south end of 1943 and 2015, the north end of 1906 and 1985 |
| 37 | Arauco (about 37.5° S), persistent, broad | none fully: 2010 reached 37.6–38.4° S, 1751 37.5° S; about 150 km of overlap with 1960 | a broad barrier lets ruptures of both sides enter without crossing it (molina_2021 p. 19) |
| none | Constitución–Pichilemu (about 34–35.7° S), persistent, broad | – | no limit in our footprints |

- The rupture evidence keeps the northern limits and drops 32° S. The rate audit (section 4) kept only 37° S and found 23.3° and 26° S harmful: the two hypotheses pick different limits.

**12.4 Literature, by question.**
- **Is there a precedent for "a prior segmentation, then move or merge until the fits agree with the data"?**
  - Merging or pooling where a zone's own fit is not supported: yes.
    - France: zones whose b fell outside 0.7–1.3 were aggregated with a neighbour (drouet_etal_2020 p. 1881, *held*).
    - CEUS-SSC: domains pooled into superdomains; the split and the merged models are both kept because the separation is not statistically strong (epri_2012_b, section 5, *held*; the page as the search gave it, 5-13).
    - ESHM13: a zone's b moves away from the superzone's prior only where the local data support it (woessner_2015 p. 3566, *held*). ESHM20: under 30 events, the b of the tectonic superzone (danciu_2021 p. 46, *held*; our D-STA-12).
    - Italy MPS19 (Visini et al. 2021) and Switzerland (Wiemer et al. 2009): zones grouped for b after a first test with one b per zone; a regional b unless AICc asks for a zone b (*online*).
  - Moving limits until the fit matches the record of large events: none found. The pitfall is named: biases when regions are selected on the basis of the seismicity itself (kagan_2002_b p. 738, *held*); options tried and discarded are not counted in the test (Mulargia 2001, *online*).
  - For rupture limits the recipe exists and is the definition itself: a barrier is persistent only if no known rupture crossed it, and a master segment between two persistent barriers is the longest rupture that can plausibly occur (Philibosian and Meltzner 2020 p. 7, *online*).
- **Own statistics per segment.**
  - Among 125 circum-Pacific zones the mean β lies inside the 95 % interval of almost all: the regional variations are not significant (kagan_2002_b p. 739, *held*).
  - No compelling reason to subdivide subduction zones (bird_2004 p. 2395, *held*); the null hypothesis is one b, and apparent variations come from small catalogues, mixed populations or the statistics (p. 2398).
  - With one generic β the corner magnitudes of the subduction zones come out similar (rong_2014 p. 2364, *held*).
  - Sample size: by Utsu's test (1966, *online*) two zones of about 230 events each need a 20 % difference in b to be told apart, and of 850 events a 10 % difference (arithmetic of the search, checked); Marzocchi et al. (2020, *online*) ask for about a thousand events. Our segments have 154–702 events and b 0.82–1.02.
  - Chile: the three published zonations fit a and b per zone, three zones each: bravo_2026 p. 56 (b 0.84, 0.92, 0.78), poulos_2019 p. 69 (0.87, 0.88, 0.77; pooled 0.86), leyton_2009 (as the search read it). candia_2026 p. 21 finds the interface b stable along most of the margin (all *held*).
- **Space or time.**
  - The rate inside a rupture zone is back at its earlier level about 1.5 yr after Iquique (sippl_2023 p. 32, *held*) and 3 yr after Maule (Derode et al. 2021, *online*); around the rupture the change lasts decades (Toda and Stein 2022, *online*). b fell before Iquique from 0.75 to below 0.6 (sippl_2023 p. 14, *held*).
  - A regional rate changed by a factor of about 3 between two catalogue windows through the 2004 Sumatra earthquake and its aftershocks (Kagan and Jackson 2013, *online*, preprint).
  - No paper found that tests steps at segment limits against a smooth trend on the Chilean interface. Morales-Yáñez et al. (2022, *online*) find three b domains in Central Chile from four years of microseismicity, with changes at 33.6° and 31.6° S, not at our limits.
  - The published answer is to pool in space: data collected widely in space stand in for a long local record (bird_2004 p. 2380, *held*). New Zealand 2022 uses one b for the whole Hikurangi–Kermadec interface and takes the uncertainty of its rate from global data, because its own 54 years hold no M ≥ 8 (rollins_2024 pp. 167–168, *held*).
- **The two hypotheses apart in published models.**
  - UCERF3 lists them as two separate parts of characteristic behaviour: ruptures that end persistently at fixed places, and a raised rate of large events (field_2014 p. 1147, *held*).
  - USGS 2023: b and segmentation are separate nodes of the fault tree, five options each, the segmentation from classic to unsegmented with 0.1 / 0.2 / 0.3 / 0.3 / 0.1 (petersen_2024 pp. 23–24, *held*).
  - A segmented and an unsegmented branch together: UCERF2, 0.9 / 0.1, with the statement that neither is fully right (ucerf2_2007 p. 41, *held*); Cascadia partial ruptures 0.5 / 0.5; USGS South America 2017, its zones 0.5 and the margin-wide tapered GR of Medina et al. 0.5 (Petersen et al. 2018, *online*; Medina et al. 2017 not opened).
  - Segments for the largest events only: USGS Alaska 2023, gridded seismicity for M 5–7 and a fault model for M 7+ (petersen_2024 p. 30, *held*), with floating ruptures for M 7–8 and 14 sections for M 8+ that rupture one, two or three at a time (Powers et al. 2024, *online*). Nankai: one recurrence for the whole trough, its regions rupturing singly or together (ERC 2025, *online*, in Japanese).
  - No published model found whose segments only limit the rupture extent while a catalogue (a, b) is pooled over the margin.
  - GEM names the segmentation as the main uncertainty of its own Nazca model (pagani_etal_2021 p. 240, *held*).
- **Barriers are partial.**
  - In the parametric models of herrera_2024 (p. 780, *held* as `refs/herrera_etal_2025.pdf`) ruptures pass the single geometric complexity in about 25–30 % of the cycles; the authors call the barriers partial, not permanent. Their Central Chile model makes a rupture of the whole region very unlikely (p. 783).
  - Of the historical ruptures, over 60 % start or stop near a low-coupling zone and no more than 15 % went through one, mostly the giant ones (metois_2016 p. 1440, *held*).
  - A doubt: historical source lengths cannot be tied to the structural features (ruiz_2018 p. 51, *held*).

**12.5 Proposal for the last exploration (question 3): master segments as rupture limits, one statistics.**
- **Units:** the limits the published classification holds as persistent and our footprints have: 19.1, 23.3, 26, 29.9 and 37° S. The limit at 32° S goes, so 1730 lies inside the unit 29.9–37° S. Six units.
- **Rates:** the margin's fit shared by fault area in every unit; no per-unit (a, b), and the b own / shared level goes. The moment-constrained model stays on the full margin only (D-IF-14).
- **Mmax per unit:** the larger of the largest observed + 0.2 (D-STA-10) and the magnitude that fills the unit.
- **Judged on:** the record at Mw ≥ 7, 7.5, 8 and 8.5, per unit and summed (cluster band, events and sequences), and the hazard at the 25 sites against the full margin.
- **Agreed before the run:** inside the band everywhere, it replaces the seven own-fit segments as the segmented geometry, 0.5 / 0.5 with the full margin as now; outside, the tree is the full margin alone and the segmentation is a tornado row.
- **Expected from the seven-limit rows:** it passes, at the low edge for the great events, with a hazard below the margin north of 37° S.
- **Deviations to state:** Taltal lies at 25.2–25.5° S and our limit at 26; the Constitución–Pichilemu barrier has no limit in our footprints; ruiz_2018 draws 1730 across 29.9° S; the moderate events are spread uniformly (12.2).
- **Cost:** a trial; sources from the existing edges, one job of a few minutes.

### Outputs
- Code in `trials/interface_audit/`:
  - `events.py`, `cycle.py`, `uniform.py`, `floors.py`, `antarctic.py`, `windows.py`: the record and the checks;
  - `audit.py`, `segmentations.py`, `along.py`: the scores;
  - `twounits.py`, `hazard.py`: the two units and their hazard;
  - `figure.py`, `fmd_two.py`: the figures.
- Tables in `trials/interface_audit/`: one `.csv` per script; `segmentations.csv` holds the 64 segmentations.
- Sources and job: `sources/two_<rate>_<msr>.xml`, `jobs/row_if_twounits` (calc 763, local), `run_direct.sh`, `openquake_trial.cfg`.

### Figures to look at
- `trials/interface_audit/audit.png`:
  - a) the 64 segmentations against their number of rate units;
  - b) expected and observed Mw ≥ 7 per segment under seven fits, two units and the full margin;
  - c) N(≥ 7) against the fit floor;
  - d) the interface tree at 11 sites.
- `trials/interface_audit/fmd_two.png`: the full margin and the two units in the format of figure 28 (its drawing code), with the moment-constrained lists. Compare with `figures/paper/28_fmd_interface_segments.png`.

### Decisions with Pablo
- **5 Dec, after the report:** "what I'm getting here, is that the arbitrary segmentation do not talk with the data. Honestly, the two margin you propose is pretty silly .... why segmenting at all then. Just store that main results with its numbers, but we keep exploring."
  - The two units are not taken. The rule for the interface rates stays open (Q-93); nothing changes in the tree, and `if-06` stays the published run.
  - The results of this report stand as recorded; section 11 lists everything tried with its verdict.
- **Earlier in the chat, on the rules of IF_05** (4–5 Dec):
  - the switch at Mw 7: "Es horrible tu corte a la magnitud 7. A nadie le va a gustar. Especialmente en Valdivia y en el segmento Illapel."
  - the margin's rate shared by area: "Olvídate los de ahora de esto de repartir el momento, está terrible, la data no está colaborando."
  - the excess at Fray Jorge is not an ordinary limitation: "esta limitación me está dando un hazard obsceno".
  - what he asks for: "una regla general, simple y que aplique a todos los segmentos".
- **5 Dec, his recap after the list** (section 12 answers it):
  - "Seismic and Geodetic Full MArgin branches (2) are in. They are different hypothesis and each speaks well with the data. Questions arise with the segmentation hyphotheses."
  - "Segmentation poses two complementary hyphoteses: One, ruptures can't cross boundaries (sometimes they could do, e.g. Valparaiso 17**, Herrera, Crempien Cembrano, et al., 2024/5?). Two, segments have their own statistical properties."
  - "If I were to choose segments, I would take a prior (e.g., authors), and change their limits or merge them until fits are consistent with the data, or hazard-relevant data ---- (Is there a literature precedent for this approach?)."
  - "I would try to keep both segmentation assumptions separate ---- only the rupture impossibility to cross segment hopefully. That is because I don't like the different a,b properties per segment, because that hypothesis could get mixed up with actually having a, b variable in time (equally doubtful) according to the segment position in its seismic-cycle. Also, spatially variable a,b is not the same as spatially a,b variable ONLY in different segments."
  - "Spar with me, search for literature, and let's agree on the last fit exploration to settle this out."

### Defaults taken
- **Scope.** I read "relax the use of segments" as: the segments may be merged, replaced or dropped, and whether the moment-constrained model returns to them is open.
- **Limits.** Only the six limits of D-IF-03 were tested (the footprints are frozen, D-DAT-03); a limit at another latitude would need DATA.
- **Pooled units.** A pooled unit is complete where all its members are (seg2's Mw 5.0 step of 1994 carries over). Its surface is the segments' edges of the `if-06` file joined end to end.
- **Scores.** Sequences are the nearest-neighbour clusters of stats, counted once at their largest event. A model's expected sequences are its expected events times the margin's ratio of sequences to events per class (0.69, 0.76, 0.93).
- **Hazard of the tree.**
  - The two-unit seismic path is the ML path times the full margin's ratio of its (a, b) mean to its ML path.
  - The rows run from Mw 5.5, the tree from 5.0.
  - `if-07` gives the exact numbers.
- **OpenQuake.** The engine on this machine lists a stale job of another trial (calcs 743–760, "gmm_sets cr", no process) and makes every new job wait. I did not touch them: my job ran with a trial setting that lifts the wait (`openquake_trial.cfg`), and I cleared only my own two failed attempts (761, 762).

### Questions for Pablo
Answered on 5 Dec: 1 is not taken and stays open (see "Decisions with Pablo"); 2 is not answered yet.

1. **The interface rates and geometry.** Recommendation: **full margin 0.5 / two units 0.5** (Valdivia 45.55–37° S; north-central 37–15.5° S), each unit its own fit from Mw 5.0, with **seismic / moment-constrained 0.5 / 0.5 on both geometries**.
   - What goes: the seven rate units, the b own / shared level (D-IF-09) and the exception of D-IF-14. The seven segments stay as a tornado row (`seg7_own`) and as figure 28, which documents how b and the moderate rates vary along the margin.
   - Why:
     - it is the best of the 64 segmentations on the large-event record, in sample and fitted before 1990;
     - it is one rule for every unit, with no new parameter;
     - the fits are stable with the floor and pass at Mw ≥ 7, 7.5, 8 and 8.5;
     - the moment-constrained model passes on both geometries;
     - the published models use one to three units.
   - Against: Concepción falls 12 % from a sharp limit at 37° S; the support for that limit over no limit is modest (it rests on the sequence count of Valdivia).
   - The alternative: **the full margin alone** (no geometry level). It is simpler and has no limit, but it expects 10.5 hypocentres of Mw ≥ 7 south of 39.5° S against 1.75 observed, and it raises Valdivia by 8 %.
   - The table is in section 8, the figures are `audit.png` and `fmd_two.png`.
2. **The Antarctic plane.** Recommendation: a seismic fit as every other unit (its 15 events of Mw ≥ 5 since 1964, the b of Valdivia), with the present moment budget as a tornado row. Its present rates are ten times the catalogue's. The reclassification of D-CLS-14 may change the count; the size of the gap will not.
3. **The last exploration (5 Dec; section 12.5).** Recommendation: run it as proposed: master segments as rupture limits (19.1, 23.3, 26, 29.9, 37° S; no limit at 32° S), the margin's rate per km² in every unit, Mmax the larger of the largest observed + 0.2 and the filling magnitude; judged on the record at Mw ≥ 7 to 8.5 and on the hazard at the 25 sites; with the rule agreed before the run (in band: it is the segmented branch; out of band: the full margin alone).
   - The alternative: no exploration, the full margin alone (seismic / moment-constrained), the segmentation a tornado row.
   - What stays a stated limitation either way: one rate per km² misses the moderate events along strike (12.2).

### Requests for other sessions
- Orchestrator:
  - (revised 5 Dec, after Pablo's answer) record that the two units are not taken and that Q-93 stays open; no brief for `if-07` yet;
  - D-IF-15: the r 0.88 is to correct (0.27 on sequences), and the area rule and the switch at Mw 7 are rejected (Pablo, 4–5 Dec); PLAN's line "IF_05 reported: recommends (c)" is superseded;
  - D-IF-10 (Antarctic): question 2 is open;
  - the stale OpenQuake jobs 743–760 on this machine ("gmm_sets cr") block every `oq engine --run`: their owner should abort them.
- HAZ: nothing now; after `if-07`, the trees at the 25 sites and the grid.
- FIG: after the decision, figure 28 with the units of the tree (`fmd_two.py` is the trial version); the seven-segment figure to the supplement.
- Orchestrator, from section 12:
  - `docs/REFERENCES.md`: `herrera_2024` is held as `refs/herrera_etal_2025.pdf` (GJI 237, 772–787; first author Marco T. Herrera) and is read in full; its row still says "no PDF, abstract only".
  - `docs/methods/SEGMENTATION.md`: 1730 across 29.9° S rests on ruiz_2018 Fig. 2 alone; molina_2021 p. 20 supports the crossing near 32° S only. The barrier classes of 12.3 can be added there.
  - Papers read online and not held, for Pablo to place in `refs/` if they are cited:
    - Philibosian and Meltzner (2020), Quat. Sci. Rev. 241, 106390, 10.1016/j.quascirev.2020.106390 (open access; the source of the persistent / frequent classes);
    - Petersen et al. (2018), BSSA 108(2), 781–800, 10.1785/0120170002; Medina, Harmsen and Barrientos (2017), 16WCEE paper 2994 (not opened);
    - Powers et al. (2024), Earthquake Spectra 40(4), 10.1177/87552930241266741;
    - Marzocchi et al. (2020), GJI 220, 1845–1856, 10.1093/gji/ggz541; Utsu (1966), J. Phys. Earth 14, 37–40, 10.4294/jpe1952.14.37;
    - Kagan and Jackson (2013), BSSA 103(2B), 1181–1194, 10.1785/0120120110; Derode et al. (2021), Sci. Rep. 11, 2705, 10.1038/s41598-021-82152-0; Toda and Stein (2022), Nat. Geosci. 15, 494–500, 10.1038/s41561-022-00954-x;
    - Wiemer et al. (2009), J. Seismol. 13, 449–478, 10.1007/s10950-008-9138-7; Visini et al. (2021), Ann. Geophys. 64, SE220, 10.4401/ag-8608; Mulargia (2001), GJI 146, 489–496, 10.1046/j.1365-246x.2001.01458.x;
    - Morales-Yáñez et al. (2022), Sci. Rep. 12, 21710; Saillard et al. (2017), Tectonics 36, 241–256, 10.1002/2016TC004156; Carvajal et al. (2017), JGR 122, 3648–3660, 10.1002/2017JB014063.
  - The search kept its copies in the session's cache outside the repository; nothing was placed in `refs/`.

### Learnings
- Score a rate model on the events that drive the hazard, on one partition for every candidate, and count sequences as well as events: the 1960 sequence alone turned a correlation of 0.27 into 0.88.
- A fit from Mw 5 is set by the Mw 5.0–6.9 events of the short window; the large events of the long windows weigh 1–6 %. In a small unit those are few and clustered events: pool until the fit is stable with the floor. (Corrected 5 Dec: the first wording named the unit's place in its cycle as the cause, which the numbers do not show.)
- A limit near the nucleation zone of a giant rupture (37° S, Arauco) makes counts by hypocentre unstable on both sides.
- Trial files named after standard-library modules (`select.py`, `dis.py`) break the imports of pandas.
- "Segments" holds two hypotheses, own statistics per segment and limits that stop ruptures; test and report them apart.
- A trial table that says "as the fits count them" must carry the fits' weights (class × magnitude error), not the class weights alone.
- A segmentation carries two hypotheses with opposite effects on the hazard (confined ruptures lower it; own fits raise or lower it): show the two apart before weighing the branch.
- The limits that rupture extents support and the limits that the rates support are not the same limits.

### Left to do
- The rule for the interface rates is open (Q-93); the exploration goes on with Pablo. No `if-07` until a rule is chosen.
- The Antarctic plane (question 2).
- The last exploration of section 12.5, after Pablo's answer to question 3.


## Brief IF_07 (5 Dec): the last exploration, master segments as rupture limits

(Given in the chat on 5 Dec, as the answer to question 3 of Report IF_06; copied here as given.)

I like your proposal. Do you want to get the references? Download them yourself and place it in refs before we start working and doing this? Regarding your 1730, 29.9s is okay. We can be keeping that 10 kilometer difference. It's okay. About Tal, yeah, I mean, we could put Tal is only 50 kilometers at 25.5. That will not really change anything, right?

The proposal is section 12.5 of Report IF_06: limits 19.1, 23.3, 26, 29.9 and 37° S (none at 32° S); the margin's rate per km² in every unit; Mmax the larger of the largest observed + 0.2 and the filling magnitude; judged on the record at Mw ≥ 7, 7.5, 8 and 8.5 per unit and summed and on the hazard at the 25 sites. Agreed before the run: inside the band everywhere, it becomes the segmented branch (0.5 / 0.5 with the full margin); outside, the tree is the full margin alone and the segments are a tornado row.

## Report IF_07 (5 Dec)

### Done
Trial, not used (`trials/master_segments/`). Nothing in `runs/` or `config/` changed.

**Result.** By the rule agreed before the run, the master segments do not pass: with the limit at 26° S two of the 24 unit checks are outside the band, with the limit at 25.5° S one. Under that rule the interface tree is the full margin alone (seismic / moment-constrained) and the master segments are a tornado row. Section 5 gives what to weigh before confirming.

**1. The references.**
- 20 papers placed in `refs/` from open copies on the web (the 15 the search of IF_06 had fetched, and 5 downloaded now: Kagan and Jackson 2013, Derode et al. 2021, Kamer and Hiemer 2015, Morales-Yáñez et al. 2022, Saillard et al. 2017). Their rows are at the end of `docs/REFERENCES.md` ("Added by IF_07").
- Not obtained (closed, or the publisher refused the automated download; I did not go around the refusals): Powers et al. 2024, Carvajal et al. 2017, Mulargia 2001, Toda and Stein 2022, Medina et al. 2017, Legrand et al. 2012, Sparkes et al. 2010. Listed with their DOIs under the same heading.

**2. The units** (`master.py`, `master_units.csv`).

| variant | unit, ° S | surface, km² | largest observed + 0.2 | filling magnitude | Mmax | corner | N(≥ 7) / yr | N(≥ 8.5) / yr |
|---|---|---|---|---|---|---|---|---|
| limit at 26 | 45.55–37 | 143 800 | 9.7 | 9.1 | 9.7 | 9.48 | 0.0967 | 0.0034 |
| limit at 26 | 37–29.9 | 125 130 | 9.2 | 9.0 | 9.2 | 8.98 | 0.0827 | 0.0026 |
| limit at 26 | 29.9–26 | 63 563 | 8.7 | 8.7 | 8.7 | 8.48 | 0.0418 | 0.0006 |
| limit at 26 | 26–23.3 | 45 015 | 8.2 | 8.5 | 8.5 | 8.28 | 0.0295 | 0.0002 |
| limit at 26 | 23.3–19.1 | 78 902 | 9.1 | 8.8 | 9.1 | 8.88 | 0.0520 | 0.0015 |
| limit at 26 | 19.1–15.5 | 76 530 | 9.2 | 8.8 | 9.2 | 8.98 | 0.0504 | 0.0016 |
| limit at 25.5 | 29.9–25.5 | 72 715 | 8.7 | 8.8 | 8.8 | 8.58 | 0.0479 | 0.0009 |
| limit at 25.5 | 25.5–23.3 | 35 864 | 8.2 | 8.4 | 8.4 | 8.18 | 0.0234 | 0.0001 |

- Every unit has the margin's b (0.959) and the margin's N(≥ 5.0) per km²; the corner follows from Mmax as in stats (D-STA-10).
- With the limit at 26° S the largest observed + 0.2 sets Mmax in every unit but the Antofagasta one, where the filling magnitude is larger (8.5 against 8.2). With the limit at 25.5° S the filling magnitude sets it in both units next to the limit (8.8 and 8.4).
- With the limit at 25.5° S, 20 % of seg5's footprint passes to the Atacama unit.

**3. The record** (`master_record.csv`). Expected / observed events inside the completeness windows; **out** is outside the 5–95 % band (cluster band of stats):

| variant | unit, ° S | Mw ≥ 7 | Mw ≥ 7.5 | Mw ≥ 8 | Mw ≥ 8.5 |
|---|---|---|---|---|---|
| limit at 26 | 45.55–37 | 15.1 / 10.6 | 7.3 / 4.9 | 3.0 / 2.2 | 1.6 / 1.3 |
| limit at 26 | 37–29.9 | 12.9 / 14.8 | 6.1 / 10.7 **out** | 2.5 / 5.0 | 1.2 / 2.6 |
| limit at 26 | 29.9–26 | 6.3 / 6.4 | 2.8 / 4.6 | 1.0 / 1.6 | 0.3 / 1.6 **out** |
| limit at 26 | 26–23.3 | 4.3 / 7.1 | 1.9 / 2.9 | 0.5 / 1.0 | 0.1 / 0.0 |
| limit at 26 | 23.3–19.1 | 8.1 / 8.7 | 3.8 / 4.8 | 1.5 / 1.9 | 0.7 / 0.9 |
| limit at 26 | 19.1–15.5 | 7.8 / 9.2 | 3.7 / 3.8 | 1.5 / 2.3 | 0.7 / 1.3 |
| limit at 26 | all units | 54.5 / 56.7 | 25.6 / 31.8 | 10.0 / 14.0 | 4.7 / 7.7 |
| limit at 25.5 | 29.9–25.5 | 7.3 / 7.7 | 3.3 / 5.5 | 1.2 / 1.6 | 0.4 / 1.6 |
| limit at 25.5 | 25.5–23.3 | 3.4 / 5.7 | 1.4 / 2.0 | 0.3 / 1.0 | 0.0 / 0.0 |
| limit at 25.5 | all units | 54.6 / 56.7 | 25.7 / 31.8 | 10.1 / 14.0 | 4.8 / 7.7 |
| full margin, one unit | 45.55–15.5 | 55.4 / 56.7 | 26.6 / 31.8 | 11.1 / 14.0 | 6.0 / 7.7 |

- Outside the band, limit at 26° S: 37–29.9° S at Mw ≥ 7.5 (6.1 expected, 10.7 observed; band to 10; P 0.05), and 29.9–26° S at Mw ≥ 8.5 (0.30 expected, 1.6 observed, the events of 1819 and 1922; band to 1; P 0.04).
- Outside the band, limit at 25.5° S: 37–29.9° S at Mw ≥ 7.5 only. The Atacama unit then expects 0.45 events of Mw ≥ 8.5 and its band reaches 2.
- Counted as whole sequences, one more check is outside in both variants: the Valdivia unit at Mw ≥ 7 (11.5 expected, 4.7 observed), the uniform rate in the south that section 4 of Report IF_06 already showed.
- Summed over the units, everything is in band; the great events run lower than under the full margin (Mw ≥ 8.5 since 1550: 4.7 expected against 6.0 for the margin and 7.7 observed).

**4. The scores of the audit** (gain in log-likelihood on the Mw ≥ 7 record against the seven own fits; `master_scores.csv`):

| model | events | clusters | sequences | events, fit < 1990 | sequences, fit < 1990 | mean |
|---|---|---|---|---|---|---|
| seven own fits (now) | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| full margin | +1.4 | +3.9 | -0.8 | +7.3 | +5.5 | +3.5 |
| master segments, limit at 26° S | +2.2 | +3.4 | -1.3 | +7.0 | +5.2 | +3.3 |
| master segments, limit at 25.5° S | +2.3 | +3.5 | -1.2 | +6.9 | +5.1 | +3.3 |
| seven limits, the margin's rate, Mmax by the same rule | +2.4 | +3.2 | -1.5 | +6.6 | +4.8 | +3.1 |
| two units, own fits (IF_06) | +2.5 | +3.9 | +2.1 | +8.3 | +5.8 | +4.5 |

- The master segments score as the full margin, a little lower. The limits add nothing that the record of large events can see.

**5. What to weigh before confirming the rule's verdict.**
- **Chance.** With 24 checks at a 5–95 % band, one or two misses are expected for a model that is right. Each miss here has a probability of 0.04–0.05. The rule "inside the band everywhere" was mine and did not allow for that.
- **The miss at 37–29.9° S is not caused by the limits.** The full margin puts the same 6.1 events of Mw ≥ 7.5 there; it is the uniform rate. The same check, applied to the full margin on that stretch, would be outside too.
- **The miss at 29.9–26° S is caused by the limits:** the unit's Mmax (8.7) and corner (8.48) leave almost no room for its two Mw 8.5 events. It goes away with the limit at 25.5° S (Mmax 8.8).
- **Against the branch on other grounds:** no gain in likelihood over the margin; fewer great events than observed; and a hazard that depends on where a limit is drawn (section 7).

**6. The hazard** (`hazard.py`, `hazard.csv`; a HAZ row job on this machine at the 25 sites of `haz-07`, calc 768, 171 s; GMM set fit, Mw ≥ 5.5). Interface PGA 475 yr in g: the first three columns are the seismic ML path (in brackets against the full margin); the last three are the interface tree, with the total of the three families in brackets:

| site | full margin | master, limit at 26° S | master, limit at 25.5° S | tree now: interface (total) | margin + master 26: interface (total) | margin alone: interface (total) |
|---|---|---|---|---|---|---|
| Arica | 0.36 | 0.32 (-13 %) | 0.32 (-13 %) | 0.35 (0.51) | 0.35 (0.51) | 0.38 (0.52) |
| Iquique | 0.63 | 0.59 (-6 %) | 0.59 (-6 %) | 0.63 (0.83) | 0.62 (0.82) | 0.65 (0.84) |
| Antofagasta | 0.87 | 0.68 (-22 %) | 0.68 (-21 %) | 0.80 (0.90) | 0.79 (0.89) | 0.90 (0.98) |
| Chañaral | 0.83 | 0.62 (-26 %) | 0.70 (-15 %) | 0.78 (0.89) | 0.74 (0.86) | 0.86 (0.96) |
| Copiapó | 0.52 | 0.44 (-16 %) | 0.46 (-12 %) | 0.54 (0.62) | 0.49 (0.59) | 0.54 (0.63) |
| Huasco coast | 1.15 | 1.01 (-12 %) | 1.01 (-12 %) | 1.21 (1.47) | 1.10 (1.40) | 1.19 (1.47) |
| La Serena | 0.70 | 0.53 (-24 %) | 0.53 (-24 %) | 0.72 (1.03) | 0.63 (0.99) | 0.72 (1.04) |
| Fray Jorge coast | 1.07 | 0.88 (-18 %) | 0.88 (-18 %) | 1.28 (1.60) | 1.00 (1.44) | 1.10 (1.52) |
| Los Vilos | 0.79 | 0.73 (-7 %) | 0.73 (-7 %) | 0.88 (1.07) | 0.78 (1.02) | 0.82 (1.05) |
| Valparaíso | 0.84 | 0.81 (-3 %) | 0.81 (-3 %) | 0.94 (1.14) | 0.84 (1.08) | 0.87 (1.10) |
| Concepción | 0.81 | 0.65 (-20 %) | 0.65 (-20 %) | 0.85 (0.90) | 0.74 (0.80) | 0.84 (0.89) |
| Valdivia | 0.57 | 0.58 (+2 %) | 0.58 (+2 %) | 0.54 (0.56) | 0.58 (0.60) | 0.58 (0.60) |
| Puerto Montt | 0.37 | 0.40 (+8 %) | 0.40 (+8 %) | 0.36 (0.40) | 0.39 (0.42) | 0.38 (0.41) |

- **Master segments against the full margin:** −3 % (Valparaíso) to −26 % (Chañaral) from Arica to Concepción; +2 % at Valdivia, +8 % at Puerto Montt.
- **As the segmented half of the tree** (in place of the seven own fits): the interface falls 22 % at Fray Jorge coast (1.28 to 1.00 g; total 1.61 to 1.44 g), 9–13 % from Huasco to Concepción, and rises 8 % at Valdivia and Puerto Montt.
- **The full margin alone:** the interface falls 14 % at Fray Jorge coast (to 1.10 g; total 1.52 g) and rises 3–12 % from Arica to Chañaral (Antofagasta total 0.90 to 0.98 g) and 8 % at Valdivia.

**7. Taltal at 25.5° S instead of 26° S.**
- The hazard changes only near the limit: Chañaral +14 % on the segmented path (+6 % on the interface tree, +4 % in the total), Copiapó +4 %, Antofagasta +1 %; every other site under 0.5 %.
- The record changes in one check: the Atacama unit at Mw ≥ 8.5 moves inside the band.
- So a shift of 50 km is not nothing at the sites next to the limit. That is a property of hard limits: a site near a limit sees a different set of ruptures on each side of it (field_2014 p. 1162 describes the same effect for segmented faults).

**8. Follow-up for Pablo (5 Dec): Taltal, the units' MFDs and geometry, PGA at the coastal sites.** Trial, not used; no new hazard calculation.

*8.1 Which record moves with the Taltal limit.*
- It is the count of Mw ≥ 8.5 since 1550 in the Atacama unit: two events, 1819 (Mw 8.5, hypocentre 27.85° S) and 1922 (Mw 8.5, 28.99° S), each with a fit weight of 0.80, so 1.61 observed.
- No event changes unit. The unit grows by 50 km (63 563 to 72 715 km²), its filling magnitude and Mmax go from 8.7 to 8.8 (corner 8.48 to 8.58), so it expects 0.45 events instead of 0.30 and the top of its band goes from 1 to 2. It is a pass by a small margin, not a different picture.

*8.2 Where the two ruptures lie.*
- Both lie south of both limits: 1922 from 26.1 to 29.8° S, 1819 from 26.3 to 29.7° S (the bars CAT_03 read off klein_2018 Fig. 1b, p. 1925; checked on the figure now).
- klein_2018 places the stop at Taltal: the Taltal bay (25.5° S) is where the 1995 and 1922 ruptures stopped (p. 1930); 1819 and 1922 broke the Atacama and Chañaral segments and were probably stopped by the Taltal low-coupling zone, with no damage reported north of Taltal (p. 1931). The same page holds a rupture across Taltal as possible in the future.
- The boundary itself is not sharp: klein_2018 p. 1925 puts it somewhere near Taltal (25.4° S), not clearly identified.
- ruiz_2018 p. 44 gives the 1922 rupture a length of at least 300 km; it gives no rupture ends in the text I read.
- So the ruptures come up to Taltal from the south and none goes north of it. The limit at 25.5° S is where the held source puts the stop; 26° S is drawn about 50 km south of it, 10–30 km north of the bar ends.
- Why 26° S is in the frozen shapes: `docs/methods/SEGMENTATION.md` (Limitations) says it was kept so that the Antofagasta segment is large enough to fit. Units without their own fit do not need that.
- The smaller ruptures do not decide it: 1966 (Mw 7.7, bar 25.0–25.75° S) is cut by a limit at 25.5° S, 1918 (Mw 7.8, bar 25.8–26.5° S) by one at 26° S.
- One weak point of 25.5° S: the hypocentres of 1966 (25.51° S) and of the Mw 7.1 event of 1925 (25.50° S) lie on the line. The trial counted both south. Counted north, every event check stays inside the band; the sequence check of the unit 25.5–23.3° S at Mw ≥ 7 goes outside (6.1 observed, band to 5).

*8.3 The MFDs of the units* (`fmd_master.py`, `fmd_master.png`, `fmd_master.csv`; format of figure 28, drawing code unchanged). The line of a unit is the margin's fit shared by area with the unit's Mmax; the band is the margin's bootstrap carried the same way; the dotted line is the unit's own rate with the margin's b (not used).

| unit, ° S | N(≥ 5) / yr, model | N(≥ 5) / yr, own rate | own ÷ model |
|---|---|---|---|
| 19.1–15.5 | 4.17 | 2.85 | 0.68 |
| 23.3–19.1 | 4.31 | 3.87 | 0.90 |
| 25.5–23.3 | 1.96 | 1.50 | 0.76 |
| 29.9–25.5 | 3.97 | 4.03 | 1.01 |
| 37–29.9 | 6.85 | 13.76 | 2.01 |
| 45.55–37 | 8.00 | 2.82 | 0.35 |
| 26–23.3 (limit at 26) | 2.46 | 1.89 | 0.77 |
| 29.9–26 (limit at 26) | 3.47 | 3.64 | 1.05 |

- The uniform rate per km² is the weak part at Mw 5–6.5: twice too low between 37 and 29.9° S, three times too high south of 37° S. The gap narrows towards the large events but does not close: at Mw ≥ 7, observed ÷ expected is 1.15 between 37 and 29.9° S (1.76 at Mw ≥ 7.5) and 0.70 south of 37° S.
- The full margin alone has the same property (its rate is spread evenly over the surface); only the seven own fits carry the difference along the margin. Spreading the Mw 5.0–6.9 events evenly costs 10–11 % of the interface PGA 475 yr at Fray Jorge coast, Ovalle and Los Vilos and stays within 6 % elsewhere (section 12.2 of Report IF_06).

*8.4 The geometry* (`geometry.py`, `geometry.png`; format of `figures/data/seg_pa_rm.py`, `seg_common` unchanged). Left the seven segments of the tree now, right the six master units with the limit at 25.5° S (26° S dashed), each with the rupture bars and the unit's Mmax. Bars that cross a master limit: 1730 (29.9° S), 2010 (37° S) and 1966 (25.5° S); 1751 ends at 36.9° S in the figure's bar and at 37.5° S in the rm2018 events file.

*8.5 PGA 475 yr at the coastal sites* (`pga_coast.py`, `pga_coast.png`, `pga_coast.csv`; from `hazard.csv`, 17 of the 25 sites of `haz-07`; a denser coastal profile has not been calculated). Total hazard in g; in brackets against the tree now; master segments with the limit at 25.5° S:

| site | tree now | full margin alone | full margin + master segments |
|---|---|---|---|
| Arica | 0.51 | 0.52 (+3 %) | 0.51 (0 %) |
| Iquique | 0.83 | 0.84 (+2 %) | 0.82 (−1 %) |
| Mejillones | 1.06 | 1.15 (+8 %) | 1.06 (−1 %) |
| Antofagasta | 0.90 | 0.98 (+9 %) | 0.89 (−1 %) |
| Chañaral | 0.89 | 0.96 (+7 %) | 0.89 (0 %) |
| Huasco coast | 1.47 | 1.47 (0 %) | 1.40 (−5 %) |
| La Serena | 1.03 | 1.04 (+1 %) | 0.99 (−4 %) |
| Fray Jorge coast | 1.61 | 1.52 (−6 %) | 1.44 (−10 %) |
| Los Vilos | 1.07 | 1.05 (−3 %) | 1.02 (−5 %) |
| Valparaíso | 1.14 | 1.10 (−3 %) | 1.08 (−5 %) |
| Concepción | 0.90 | 0.89 (−1 %) | 0.80 (−10 %) |
| Valdivia | 0.57 | 0.60 (+7 %) | 0.60 (+7 %) |
| Puerto Montt | 0.40 | 0.41 (+4 %) | 0.42 (+6 %) |
| Hornopirén | 0.44 | 0.44 (+1 %) | 0.44 (+1 %) |
| Puerto Aysén | 0.37 | 0.37 (0 %) | 0.37 (0 %) |
| Punta Arenas | 0.05 | 0.05 | 0.05 |
| Puerto Williams | 0.10 | 0.10 | 0.10 |

- With the limit at 26° S only Chañaral differs: 0.86 g (−4 %).
- The interface alone is in panel b of the figure and in the CSV. The numbers are assembled in rate space from reference paths (Defaults); `if-07` gives the exact ones.

*8.6 What the three trees say.*
- **Tree now (if-06):** two geometries, half weight each. (i) The full margin: one source from 45.55 to 15.5° S, a rupture of any size up to Mmax 9.7 anywhere along it, one rate law for the whole margin in two versions (from the earthquake counts; from the plate-convergence moment, χ 0.8). (ii) Seven segments: ruptures cannot cross the six limits, and each segment has its own fitted rate, b (own or shared) and Mmax. It says: the margin is one piece, or seven independent pieces with their own statistics.
- **Full margin alone:** only (i). No limits, and the same rate per km² everywhere. It says: we do not model segmentation. Against the tree now the hazard falls where a segment's own fit is high (Illapel coast) and rises where it is low (Mejillones to Chañaral, Valdivia).
- **Full margin + master segments:** (i) as before; the other half has six units between the five barriers held as persistent, ruptures cannot cross them, each unit has its own Mmax (8.4 to 9.7), and the statistics are the margin's (its b, its rate per km²). It says: ruptures stop at the barriers, and nothing else differs along the margin. Against the full margin alone the hazard falls 5–10 % from Huasco to Concepción, because fewer large ruptures can reach a site.

### Outputs
- Code in `trials/master_segments/`: `master.py` (units, rates, record, scores, sources), `hazard.py` (job and tables), `figure.py`.
- Tables in `trials/master_segments/`: `master_units.csv`, `master_record.csv`, `master_scores.csv`, `hazard.csv`; log `master.log`.
- Sources and job: `sources/<variant>_<msr>.xml` (`m26`, `m255`; Strasser, Allen–Hayes), `jobs/row_if_master` (calc 768, local), `queue_local.log`.
- `refs/`: 20 PDFs; `docs/REFERENCES.md`: the section "Added by IF_07".
- Follow-up (section 8), in `trials/master_segments/`: `fmd_master.py`, `fmd_master.png`, `fmd_master.csv`; `geometry.py`, `geometry.png`; `pga_coast.py`, `pga_coast.png`, `pga_coast.csv`.

### Figures to look at
- `trials/master_segments/master.png`: a) to c) expected (band) and observed events per unit at Mw ≥ 7, 7.5 and 8.5 with the limit at 26° S, a diamond where the count is outside the band; d) interface PGA 475 yr under the full margin, the two variants and the seven own-fit segments. Compare with `trials/interface_audit/audit.png`.
- `trials/master_segments/fmd_master.png`: the MFDs of the master units in the format of figure 28 (compare with figure 28, `figures/out/stats/fmd_interface_segments.png`): the points against the line show where the uniform rate holds.
- `trials/master_segments/geometry.png`: the seven segments and the master units with the rupture bars (compare with `figures/out/data/seg_pa_rm.png`).
- `trials/master_segments/pga_coast.png`: PGA 475 yr at the 17 coastal sites under the three trees, total and interface alone.

### Decisions with Pablo
- 5 Dec: "I like your proposal." The exploration ran as proposed.
- 5 Dec, the references: "Download them yourself and place it in refs before we start working and doing this?" Done for the open copies.
- 5 Dec, the limit at 29.9° S with 1730: "29.9s is okay. We can be keeping that 10 kilometer difference."
- 5 Dec, Taltal: "we could put Tal is only 50 kilometers at 25.5. That will not really change anything, right?" Answered in section 7: it changes Chañaral by 14 % on that path and one record check; run as a second variant.
- 5 Dec, after the result: "About taltal. Chanaral change is okay. Which record? dopes the rupture extent goes north or south (e.g. where is that rupture better placed?). Before crystalizing, show me the segments' MFD in our plot style, ain another figure with their geometry (e.g., like the RM18 segments plot). If already calculated, show me the PGA (tree now/full margin alone/ margin + master segments) for all the possible coastal sites. PLUS explain me what each of those means." Answered in section 8. The choice of the tree (question 1) is still open.

### Defaults taken
- **Filling magnitude:** the magnitude whose median rupture area (Strasser) equals the unit's surface, to 0.1, as the if-06 area check and the audit's row `area_fill`. The magnitude-from-area form of rule H (D-IF-13) gives 0.1–0.4 less; it would change only the Antofagasta unit.
- **The cut at 25.5° S** runs along the parallel (the frozen limits run perpendicular to the trench; the two differ by 9–28 km at the other limits). Events go to a side by their latitude; the unit south of the cut is complete where seg4 and seg5 both are.
- **Sources** from the edges of the if-06 segment file; seg2 and seg3 joined end to end; source ids carry the variant.
- **The moment-constrained model** was not built on the units (it stays on the full margin, D-IF-14).
- **Sequences per unit** use a Poisson band and the margin's ratio of sequences to events per class, as the audit.
- **Hazard of the tree:** assembled in rate space from `haz-07` as in IF_06 (the master path times the margin's ratio of its (a, b) mean to its ML path); rows from Mw 5.5, tree from 5.0; `if-07` gives the exact numbers.
- **References:** files named `<author>_<year>.pdf`; copies that are not the journal's final version are marked in their rows; the rows were appended as a section of their own, because `docs/REFERENCES.md` was being edited by another session.
- **OpenQuake:** the engine list held no running or waiting job; the job ran through the ordinary queue.
- **Follow-up figures (section 8):** the MFD figure shows the six units of the limit at 25.5° S and the two units that 26° S changes, without the whole-margin panel (it is in figure 28); a dotted line for the unit's own rate was added to the unchanged panels. The geometry figure uses the frozen footprints (not a cut of the margin along parallels) and the whole margin. "Coastal sites" are the 17 of the 25 sites of `haz-07` on the coast, the inner sea or a channel.
- **Events on the 25.5° S line** (1966, 1925) were counted south, as `master.py` does (latitude ≤ −25.5).

### Questions for Pablo
1. **The verdict of the rule.** Recommendation: keep to the rule. The interface tree is the full margin alone, seismic / moment-constrained 0.5 / 0.5, with the (a, b) percentiles and the two scaling relations as now; the master segments (limit at 25.5° S) become a tornado row, and the seven own-fit segments stay as figure 28 and a second row.
   - Why: no gain in likelihood over the margin; fewer great events than observed; a hazard that moves 14 % at Chañaral with a 50 km shift of one limit; and the published models closest in size (New Zealand 2022, ESHM20) use an unsegmented interface.
   - The alternative: keep the master segments as the segmented half (0.5 / 0.5), on the ground that one or two misses in 24 checks are what chance gives. It lowers the coast from Huasco to Concepción by 9–22 % against the tree now and has the published barrier classification behind it.
   - What changes at the sites under the recommendation: Fray Jorge coast total 1.61 to 1.52 g; Antofagasta total 0.90 to 0.98 g; Valdivia total 0.57 to 0.60 g.

### Requests for other sessions
- Orchestrator: record the answer; with the recommendation, D-IF-03 (no geometry level; the reasons of IF_06 and IF_07), D-IF-09 (the b own / shared level goes), D-IF-12 and D-IF-14 (superseded), D-IF-15 (closed, with the r 0.88 corrected), Q-93 (closed); then a brief for `if-07`. The Antarctic plane (question 2 of Report IF_06) is still open.
- HAZ: after `if-07`, the trees at the 25 sites and the grid; the tornado rows `master` and `seg7_own`.
- FIG: figure 28 moves to the supplement if the segments leave the tree; the figure of the tree needs the new levels.
- CAT or the orchestrator: `docs/REFERENCES.md`, row `herrera_2024` (the PDF is `refs/herrera_etal_2025.pdf`), as asked in Report IF_06.

### Learnings
- A pass rule over many checks must say how many misses chance allows: 24 checks at 5–95 % bands will often show one or two misses for a model that is right.
- Check a segmented model's misses against the unsegmented model on the same stretch before blaming the limits: here one of the two was the uniform rate, not the limit.
- Hard limits make the hazard next to a limit depend on its position: 50 km moved Chañaral by 14 %.
- A unit's Mmax at "largest observed + 0.2" with the corner below it leaves almost no rate for a repeat of its largest events (29.9–26° S: 0.30 expected, two observed).
- A limit drawn through a place where events nucleate makes the unit counts depend on a few kilometres of hypocentre error (Taltal 1966 at 25.51° S against a limit at 25.5° S).
- Before moving a limit, read why it was drawn where it is: 26° S was kept for the size of a fit, not for a rupture end.

### Left to do
- `if-07` after Pablo's answer to question 1.
- The Antarctic plane (question 2 of Report IF_06).

## Brief IF_08 (5 Dec): own seismic fits on the master segments, two completeness tables
Pablo, in the chat, after section 8 of Report IF_07: "Yeah, no, the feeds by master segments really fucking suck, because we cannot really put the p-value of the margin towards them. It's crazy. So one last thing, since now we tried the last segmentations, I want to try those margins up there were those margins. Could you try on top to make a seismic fit on these margins? I don't think we haven't tried it. We have tried it before, but you can try both using the completeness table from the global catalog, or you can also try to attempt to get the completeness table for each of the segments automatically using whatever criteria you consider. So try both fits, please."

Read as (dictated message): the fits of the master segments with the margin's b are bad; fit each master segment on its own (own b and rate), once with the completeness table of the whole margin and once with a table made automatically for each segment.

## Report IF_08 (5 Dec)

### Done
Trial, not used (`trials/master_segments/`). Nothing in `runs/` or `config/` changed.

**Result.**
- **Own fits on the margin's table:** every unit is inside the band at Mw ≥ 7, 7.5, 8 and 8.5 (24 of 24 checks, by events and by whole sequences). On the scores of the audit they are better than the seven segments (+1.6) and below the full margin (+3.5). As the segmented half of the tree they leave the hazard within 4 % of the tree now at twelve of the fifteen coastal sites; Fray Jorge coast goes from 1.61 to 1.49 g.
- **Own fits on an automatic table per unit:** not usable. The rule returns 1500 for Mw ≥ 7.5 in every unit, the start of its search, and the fits score below the seven segments (−0.7).
- **Tried before:** own fits on these units with the limit at 26° S were one of the 64 segmentations of Report IF_06 (rank 47, +1.1). New here: the limit at 25.5° S, the Mmax rule of IF_07, the margin's table for every unit, the automatic tables, the unit checks at Mw ≥ 8.5, and the hazard.

**1. The fits** (`ownfits.py`, `own_units.csv`). Six units, limit at 25.5° S; tapered, maximum likelihood from Mw 5.0, own b and rate (`stats.run.fit`); Mmax as in IF_07 (the larger of the largest observed + 0.2 and the magnitude that fills the unit); b ± the sd of 2 000 whole-sequence replicates.

| unit, ° S | events | b | Mmax | N(≥ 5) / yr | N(≥ 7) / yr | N(≥ 8) / yr | events, auto | b, auto | N(≥ 5), auto | N(≥ 7), auto | N(≥ 8), auto | N(≥ 7), auto against margin's table |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 45.55–37 | 232 | 0.88 ± 0.10 | 9.7 | 2.94 | 0.050 | 0.0066 | 284 | 0.91 ± 0.08 | 2.79 | 0.043 | 0.0053 | −14 % |
| 37–29.9 | 1064 | 1.00 ± 0.04 | 9.2 | 13.64 | 0.135 | 0.0130 | 1110 | 0.97 ± 0.03 | 12.90 | 0.151 | 0.0159 | +12 % |
| 29.9–25.5 | 342 | 0.88 ± 0.04 | 8.8 | 4.11 | 0.072 | 0.0084 | 408 | 0.96 ± 0.04 | 3.81 | 0.045 | 0.0044 | −37 % |
| 25.5–23.3 | 113 | 0.81 ± 0.08 | 8.4 | 1.54 | 0.035 | 0.0033 | 131 | 0.89 ± 0.06 | 1.44 | 0.023 | 0.0019 | −34 % |
| 23.3–19.1 | 300 | 1.01 ± 0.07 | 9.1 | 4.07 | 0.039 | 0.0037 | 341 | 1.06 ± 0.05 | 3.68 | 0.027 | 0.0023 | −31 % |
| 19.1–15.5 | 240 | 0.96 ± 0.06 | 9.2 | 2.98 | 0.036 | 0.0038 | 274 | 0.98 ± 0.04 | 2.77 | 0.030 | 0.0031 | −16 % |

- The margin's table: 5.0 from 1990, 5.1 from 1964, 7.0 from 1905, 7.5 from 1830, 8.5 from 1550 (stats-11; D-STA-02, D-STA-03). The full margin's own b is 0.96.
- b runs from 0.81 to 1.01. The unit 25.5–23.3° S has 113 events and the widest relative error with Valdivia.

**2. The automatic tables** (`own_tables.csv`, `own_mc_series.csv`, `own_checks.csv`). The rules of `stats/table.py`, unchanged, on the events inside each unit's footprint (all classes, as stats reads completeness): instrumental steps measured from Mc(t) in windows of 250 events (D-STA-02), historical steps by the automatic rule (5-year blocks against the unit's instrumental line, BIC).

| unit, ° S | automatic table |
|---|---|
| 45.55–37 | 5.0 from 1964, 6.0 from 1920, 6.5 from 1915, 7.5 from 1500 |
| 37–29.9 | 5.0 from 1964, 7.0 from 1925, 7.5 from 1850, 8.0 from 1500 |
| 29.9–25.5 | 5.0 from 1964, 6.0 from 1915, 6.5 from 1845, 7.0 from 1830, 7.5 from 1500 |
| 25.5–23.3 | 5.0 from 1964, 6.0 from 1920, 6.5 from 1905, 7.5 from 1500 |
| 23.3–19.1 | 5.0 from 1964, 6.0 from 1915, 6.5 from 1830, 7.5 from 1500 |
| 19.1–15.5 | 5.0 from 1964, 6.0 from 1940, 6.5 from 1915, 7.0 from 1830, 7.5 from 1500 |

- The instrumental part works: the measured steps of seg1, seg6 and seg7 reproduce stats-11 exactly, and every unit is complete at Mw 5.0 from 1964.
- The historical part does not:
  - **1500 is the start of the rule's search**, before any written record. The rule keeps a band "complete" as long as the unit's line expects fewer than about six events in the empty years (its BIC penalty). A unit expects one event of Mw ≥ 7.5 every 20 to 130 years (its own fit), so in five of the six units three empty centuries cannot be told from three unrecorded ones.
  - **The parts come out complete before the whole.** The same rule on the whole margin gives 6.0 from 1964, 6.5 from 1940, 7.0 from 1905, 7.5 from 1845 (stats-11 `historical_checks.csv`); the units give 6.0 from 1915–1940 and 6.5 from 1830–1915. That cannot be: with fewer events the test loses the power to see a deficit.
  - **The two published checks do no better** per unit: Hakimhashemi and Grünthal (2012) returns no year for 26 of the 36 unit bands (too few events); Albarello et al. (2001) returns, for the sparse bands, the year its span weight gives without data (as the docstring of `stats/table.py` warns).
- The effect on the fits is the expected one: long windows with few reported events lower the rates. N(≥ 7) falls by 14 to 37 % in five units and b rises in five.

**3. The record** (`own_record.csv`). Expected / observed events inside each fit's own windows; **out** is outside the 5–95 % band:

| table | unit, ° S | Mw ≥ 7 | Mw ≥ 7.5 | Mw ≥ 8 | Mw ≥ 8.5 |
|---|---|---|---|---|---|
| margin's | 45.55–37 | 8.1 / 10.8 | 4.2 / 5.0 | 1.9 / 2.3 | 1.1 / 1.4 |
| margin's | 37–29.9 | 20.6 / 14.6 | 9.3 / 10.6 | 3.6 / 5.0 | 1.7 / 2.6 |
| margin's | 29.9–25.5 | 11.1 / 8.0 | 5.5 / 5.7 | 2.1 / 1.7 | 0.8 / 1.7 |
| margin's | 25.5–23.3 | 5.3 / 5.8 | 2.6 / 2.0 | 0.7 / 1.0 | 0.1 / 0.0 |
| margin's | 23.3–19.1 | 6.0 / 8.6 | 2.7 / 4.8 | 1.0 / 1.9 | 0.5 / 0.9 |
| margin's | 19.1–15.5 | 5.6 / 9.2 | 2.6 / 3.8 | 1.1 / 2.3 | 0.5 / 1.3 |
| margin's | all units | 56.7 / 57.0 | 27.0 / 31.9 | 10.4 / 14.1 | 4.7 / 7.8 |
| automatic | 45.55–37 | 11.2 / 12.2 | 8.0 / 6.4 | 2.8 / 2.8 | 1.0 / 1.3 |
| automatic | 37–29.9 | 24.7 / 16.4 **out** | 14.3 / 12.3 | 8.4 / 6.6 | 2.4 / 2.6 |
| automatic | 29.9–25.5 | 13.8 / 10.4 | 7.8 / 6.0 | 2.3 / 1.6 | 0.5 / 1.6 |
| automatic | 25.5–23.3 | 6.0 / 5.8 | 4.1 / 2.0 | 1.0 / 1.0 | 0.0 / 0.0 |
| automatic | 23.3–19.1 | 8.0 / 10.0 | 4.2 / 5.8 | 1.2 / 1.9 | 0.3 / 0.9 |
| automatic | 19.1–15.5 | 9.1 / 11.6 | 5.1 / 5.8 | 1.6 / 3.9 | 0.5 / 1.9 |
| automatic | all units | 72.8 / 66.3 | 43.5 / 38.3 | 17.3 / 17.8 | 4.6 / 8.3 |

- **Margin's table:** 24 of 24 unit checks inside, by events and by whole sequences, and the sums inside. It stays so with the two events on the 25.5° S line (1966, 1925) counted north.
- **How much that says:** less than for IF_07. A fit made on a unit's own events is checked here against part of the same events, and the seven segments' own fits pass the same check too (21 of 21 at Mw ≥ 7, 7.5 and 8 in `trials/interface_audit/audit_record.csv`). The scores below separate the models; the band does not.
- **The pattern of the seven segments is still there, weaker.** Expected ÷ observed at Mw ≥ 7: 1.41 and 1.40 in the two central units (37–25.5° S), 0.61 and 0.70 in the two northern ones, 0.75 south of 37° S. For the seven segments it ran from 0.66 to 2.32.
- **Automatic tables:** one unit check outside (37–29.9° S at Mw ≥ 7), and the sum at Mw ≥ 8.5 at the edge of its band (4.6 expected, 8.3 observed, band to 8).

**4. The scores of the audit** (gain in log-likelihood on the Mw ≥ 7 record against the seven own fits, on the seven-segment partition; `own_scores.csv`, `master_scores.csv`):

| model | events | clusters | sequences | events, fit < 1990 | sequences, fit < 1990 | mean |
|---|---|---|---|---|---|---|
| seven own fits (now) | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 |
| master segments, own fits, margin's table | −0.0 | +0.8 | +1.2 | +3.1 | +3.1 | +1.6 |
| master segments, own fits, automatic tables | −3.8 | −2.8 | −1.7 | +2.3 | +2.4 | −0.7 |
| master segments, the margin's b and rate per km² (IF_07) | +2.3 | +3.5 | −1.2 | +6.9 | +5.1 | +3.3 |
| full margin | +1.4 | +3.9 | −0.8 | +7.3 | +5.5 | +3.5 |
| two units, own fits (IF_06) | +2.5 | +3.9 | +2.1 | +8.3 | +5.8 | +4.5 |

- Among the 64 segmentations of Report IF_06 the own fits on the margin's table would rank 36th, the ones on the automatic tables last.
- The largest gap is in the two columns fitted before 1990 and scored on 1990–2026: the full margin +7.3 and +5.5, the own fits +3.1 and +3.1. One rate law forecasts the large events of the last 36 years better than six.

**5. The hazard** (`hazard_own.py`, `hazard_own.csv`; a HAZ row job on this machine at the 25 sites of `haz-07`, calc 769, 158 s; put together as in IF_07). Total PGA 475 yr in g; in brackets against the tree now; the master segments are the segmented half (0.5) beside the full margin (0.5):

| site | tree now | full margin alone | master, the margin's b and rate | master, own fits, margin's table | master, own fits, automatic tables |
|---|---|---|---|---|---|
| Arica | 0.51 | 0.52 (+3 %) | 0.51 (0 %) | 0.50 (−2 %) | 0.49 (−4 %) |
| Iquique | 0.83 | 0.84 (+2 %) | 0.82 (−1 %) | 0.80 (−3 %) | 0.78 (−6 %) |
| Mejillones | 1.06 | 1.15 (+8 %) | 1.06 (−1 %) | 1.04 (−2 %) | 1.01 (−5 %) |
| Antofagasta | 0.90 | 0.98 (+9 %) | 0.89 (−1 %) | 0.93 (+3 %) | 0.88 (−2 %) |
| Chañaral | 0.89 | 0.96 (+7 %) | 0.89 (0 %) | 0.95 (+7 %) | 0.89 (0 %) |
| Huasco coast | 1.47 | 1.47 (0 %) | 1.40 (−5 %) | 1.48 (0 %) | 1.39 (−6 %) |
| La Serena | 1.03 | 1.04 (+1 %) | 0.99 (−4 %) | 1.01 (−2 %) | 1.00 (−3 %) |
| Fray Jorge coast | 1.61 | 1.52 (−6 %) | 1.44 (−10 %) | 1.49 (−7 %) | 1.51 (−6 %) |
| Los Vilos | 1.07 | 1.05 (−3 %) | 1.02 (−5 %) | 1.06 (−1 %) | 1.09 (+1 %) |
| Valparaíso | 1.14 | 1.10 (−3 %) | 1.08 (−5 %) | 1.14 (0 %) | 1.17 (+2 %) |
| Concepción | 0.90 | 0.89 (−1 %) | 0.80 (−10 %) | 0.85 (−5 %) | 0.87 (−3 %) |
| Valdivia | 0.57 | 0.60 (+7 %) | 0.60 (+7 %) | 0.55 (−3 %) | 0.54 (−5 %) |
| Puerto Montt | 0.40 | 0.41 (+4 %) | 0.42 (+6 %) | 0.39 (−3 %) | 0.37 (−5 %) |
| Hornopirén | 0.44 | 0.44 (+1 %) | 0.44 (+1 %) | 0.43 (−1 %) | 0.43 (−2 %) |
| Puerto Aysén | 0.37 | 0.37 (0 %) | 0.37 (0 %) | 0.37 (0 %) | 0.37 (0 %) |

- **Own fits on the margin's table against the tree now:** within 4 % at twelve of the fifteen sites; Fray Jorge coast −7 % (interface 1.28 to 1.09 g), Chañaral +7 %, Concepción −5 %.
- **Against the full margin alone:** −9 % at Mejillones and Valdivia, −5 to −6 % at Arica, Iquique, Antofagasta and Puerto Montt, +3 % at Valparaíso. On the seismic path alone the own fits are 18–27 % below the full margin from Arica to Mejillones and 17–22 % below at Valdivia and Puerto Montt, and 8–17 % above at Huasco coast, Los Vilos and Valparaíso.
- **Automatic tables against the margin's table:** 5–7 % lower from Antofagasta to Huasco, 2–3 % lower in the north and south, 1–3 % higher from Fray Jorge to Concepción.

**6. Reading.**
- This is the first segmentation with a published basis for its limits whose own fits pass every unit check, and it removes the worst misfit of the seven segments (Illapel, 2.3 times the observed Mw ≥ 7).
- It is also the hypothesis Pablo set aside on 5 Dec (own a and b per segment may reflect where a segment is in its cycle). The numbers show that effect: the own rates, set by 62 years of Mw 5–6.9 events, give too many large events where recent sequences were rich (37–25.5° S, × 1.4) and too few in the northern gap (23.3–15.5° S, × 0.6–0.7).
- In the tree the two halves would bracket this: the full margin carries the long record of large events, the units carry the moderate events of each stretch.
- Per-unit completeness cannot be measured for the large events: six units share too few of them. The margin's table is the defensible one for every unit.

### Outputs
- Code in `trials/master_segments/`: `ownfits.py` (tables, fits, record, scores, sources), `hazard_own.py`, `fmd_own.py`, `figure_own.py`.
- Tables: `own_tables.csv`, `own_mc_series.csv`, `own_checks.csv`, `own_units.csv`, `own_record.csv`, `own_scores.csv`, `own_boot.npz`, `hazard_own.csv`; log `ownfits.log`.
- Sources and job: `sources/own_margin_<msr>.xml`, `sources/own_auto_<msr>.xml` (Strasser, Allen–Hayes), `jobs/row_if_master_own` (calc 769, local), `queue_local.log`.

### Figures to look at
- `trials/master_segments/fmd_own.png`: the MFDs of the six units with their own fits, top row the margin's table, bottom row the automatic tables (panels of figure 28; compare with `fmd_master.png`, the same units with the margin's b and rate).
- `trials/master_segments/own.png`: a) to c) expected (band) and observed events per unit at Mw ≥ 7, 7.5 and 8.5 for both fits; d) total PGA 475 yr at the coastal sites under the four trees (compare with `master.png` and `pga_coast.png`).

### Decisions with Pablo
- 5 Dec, on the master segments with the margin's b and rate (dictated): "the feeds by master segments really fucking suck, because we cannot really put the p-value of the margin towards them." Read as: that model is out.
- 5 Dec: "try both fits, please" (the margin's table; an automatic table per segment "using whatever criteria you consider"). Done as above.

### Defaults taken
- **Units:** the six master units with the limit at 25.5° S (Pablo, 5 Dec: the Chañaral change is okay); the two events on the line counted south as in IF_07, and checked counted north.
- **Mmax:** the rule of IF_07, so that only the rate law changes against it.
- **"The completeness table from the global catalog":** the table of the whole margin of stats-11 (its measured instrumental steps and the historical steps of D-STA-03).
- **The automatic criterion:** the rules stats already has, unchanged and with no guard added, on the events inside each unit's footprint; the two published checks written beside them. No new rule was invented.
- **Scores** on the seven-segment partition and its tables, as every model of the audit; the fits before 1990 use the same tables cut at 1990.
- **Hazard:** not asked for; run because the fits cannot be judged without it (4 paths, under 3 minutes). Trees put together in rate space as in IF_07; `if-07` gives the exact numbers.
- **Figures:** the MFD figure is two rows of six panels of figure 28 without the map (it is in `geometry.png`).

### Questions for Pablo
1. **The interface tree.** Two candidates are left; the master segments with the margin's b and rate are out.
   - **(a) Full margin alone** (seismic / moment-constrained 0.5 / 0.5). Recommended. Why: one rate law forecasts the large events of 1990–2026 better than six (+7.3 against +3.1), the own rates carry the cycle effect (too low in the northern gap by 0.6–0.7), and the tree is simpler. The master segments with their own fits become a tornado row.
   - **(b) Full margin 0.5 + master segments with their own fits on the margin's table 0.5**, in place of the seven segments. Defensible: published limits, every unit inside the band, the moderate events of each stretch honoured, hazard close to the tree now with Fray Jorge coast at 1.49 g. Against the full margin alone it lowers Mejillones and Valdivia by 9 % and Arica to Antofagasta by 5–6 %.
   - Either way the automatic per-unit tables are not used.

### Requests for other sessions
- Orchestrator: record the answer. With (a): as in Report IF_07 (D-IF-03 without a geometry level, D-IF-09, D-IF-12, D-IF-14, D-IF-15, Q-93), and tornado rows `master_own` and `seg7_own`. With (b): D-IF-03 with the six master units and the limit at 25.5° S; DATA draws the footprints (seg2 and seg3 joined, the limit at 25.5° S, drawn perpendicular to the trench as the others); STATS fits the six units on the margin's table; then a brief for `if-07`.
- STATS (only with (b)): the fits of the six units belong in a stats run; this trial used `stats.run.fit` on `cat-23` with pooled weights.

### Learnings
- A completeness rule that asks "are the counts consistent with the line?" needs counts. On six units it returns the start of its search for the large bands and earlier years than the whole margin gives for the moderate ones; parts cannot be complete before the whole.
- A band check on a model fitted to the same units is weak: the seven segments' own fits pass it too. Use the scores, above all the ones fitted before 1990.
- Larger units shrink the misfit of own fits at Mw ≥ 7 (from 0.66–2.32 to 0.61–1.41) but keep its sign: too many where recent sequences were rich, too few in the gap.

### Left to do
- `if-07` after Pablo's answer to question 1.
- The Antarctic plane (question 2 of Report IF_06).

## Brief IF_09 (5 Dec): the moment-constrained model on the master segments; what the 1.5 g at Fray Jorge and Huasco holds
Pablo, in the chat, after Report IF_08: "Look. I'm inclined to leave the full-margin alone,  But need to exhaust any other plausible alternative related to segmentation.   For now, fix the master own fits and will be discussed with coauthors (sergio ruiz in particular). I have two last missions:  Can you try the exact geodetic approach we used for the full margin, and show me the fits on the lastly defined segments? Dont run hazard, just show me the fits.   ALSO, while running, Im baffled that fray jorge coast and huasco coast says hazard 1.47-1.52 with the full margin alone.  Is that interface+inslab? or only the full margin interface model?"

## Report IF_09 (5 Dec)

### Done
Trial, not used (`trials/master_segments/`). No hazard was run; nothing in `runs/` or `config/` changed.

**Result.**
- **The moment-constrained lists on the six master units over-predict the great events.** Summed over the units they expect 23.2 events of Mw ≥ 8 inside the windows against 14.1 observed (outside the band); the full margin's list expects 11.9. Their yearly rate of Mw ≥ 8 is 0.078 (one every 13 years) against 0.040 for the full margin's list.
- **Why:** each unit has to release its own plate budget inside its limits. Where the unit's own fit releases only 22–39 % of it, the rest becomes a frequent characteristic earthquake: Mw 8.3 every 59 years on 25.5–23.3° S, Mw 8.6 every 91 years on 29.9–25.5° S, Mw 8.9 every 199 years on 23.3–19.1° S.
- It is the failure of the seven segments (D-IF-14), weaker: one summed check outside instead of three, and that one by 0.4 events (14.1 observed, the band starts at 15 and the tolerance is 0.5).
- **Added after Pablo's question "Nothing else we can try to have a segmented geodetic?" (section 6): there is.** At χ 0.7, or with the leftover budget in whole-unit ruptures, every unit check and every sum is inside the band. My first reading above ("it does not work") was too strong.
- **The 1.47–1.52 g at Huasco and Fray Jorge is the total** (interface, in-slab and crustal). The full-margin interface alone gives 1.19 and 1.10 g; the in-slab tree alone gives 0.98 and 1.13 g.

**1. The method** (`geofits.py`). Rule H as on the full margin (D-IF-01, D-IF-02, D-IF-13; `interface.mfd.rule_h`):
- the unit's own seismic fit is kept below the largest events (the fits of Report IF_08 on the margin's table, fixed);
- the cap is the larger of the fitted corner and Strasser's magnitude of the unit's surface (Mw = 4.441 + 0.846 log10 A);
- the rest of the budget (χ 0.8, μ 30 GPa, 6.6 cm/yr, the surface to 50 km) goes into a Gaussian on the cap, σ 0.286, cut at − 2 σ and + 0.5 σ.
- Check: the same code on the full margin gives the list of `if-06` bin by bin (largest difference 4 × 10⁻⁶).

**2. The lists** (`geo_units.csv`; rates of the own fit → of the moment-constrained list):

| unit, ° S | surface, km² | budget, 10²⁰ N m / yr | budget in the characteristic part | fitted corner | Mw of the surface | cap | characteristic event every, yr | N(≥ 7) / yr | N(≥ 8) / yr | N(≥ 8.5) / yr |
|---|---|---|---|---|---|---|---|---|---|---|
| 45.55–37 | 147 250 | 2.33 | 52 % | 9.46 | 8.81 | 9.46 | 1 195 | 0.050 → 0.051 | 0.0065 → 0.0074 | 0.0023 → 0.0032 |
| 37–29.9 | 126 050 | 2.00 | 45 % | 9.00 | 8.76 | 9.00 | 304 | 0.135 → 0.138 | 0.0130 → 0.0163 | 0.0036 → 0.0069 |
| 29.9–25.5 | 73 154 | 1.16 | 61 % | 8.56 | 8.56 | 8.56 | 91 | 0.072 → 0.083 | 0.0084 → 0.0195 | 0.0017 → 0.0078 |
| 25.5–23.3 | 36 090 | 0.57 | 72 % | 8.14 | 8.30 | 8.30 | 59 | 0.035 → 0.053 | 0.0033 → 0.0189 | 0.0001 → 0.0000 |
| 23.3–19.1 | 79 334 | 1.26 | 78 % | 8.90 | 8.59 | 8.90 | 199 | 0.039 → 0.044 | 0.0037 → 0.0088 | 0.0010 → 0.0058 |
| 19.1–15.5 | 76 862 | 1.22 | 73 % | 8.98 | 8.57 | 8.98 | 302 | 0.036 → 0.039 | 0.0038 → 0.0072 | 0.0011 → 0.0044 |

- The budgets add up to the margin's (8.53 × 10²⁰ N m / yr). On the full margin 30 % of the budget is in the characteristic part, Mw 9.5 every 596 years.
- The list of 25.5–23.3° S ends at Mw 8.4 (cap + 0.5 σ), so it has no Mw 8.5; its characteristic event of Mw 7.7 to 8.4 comes every 59 years.
- Summed over the units: N(≥ 8) 0.078 / yr and N(≥ 8.5) 0.028 / yr, against 0.040 and 0.014 for the full margin's list and 0.039 and 0.010 for the units' own fits.

**3. The record** (`geo_record.csv`). Expected / observed events inside the completeness windows; **out** is outside the 5–95 % band:

| unit, ° S | Mw ≥ 7 | Mw ≥ 7.5 | Mw ≥ 8 | Mw ≥ 8.5 |
|---|---|---|---|---|
| 45.55–37 | 8.5 / 10.8 | 4.6 / 5.0 | 2.3 / 2.3 | 1.5 / 1.4 |
| 37–29.9 | 22.2 / 14.6 | 10.9 / 10.6 | 5.2 / 5.0 | 3.3 / 2.6 |
| 29.9–25.5 | 15.0 / 8.0 **out** | 9.4 / 5.7 | 6.0 / 1.7 | 3.7 / 1.7 |
| 25.5–23.3 | 8.7 / 5.8 | 6.0 / 2.0 | 3.7 / 1.0 | 0.0 / 0.0 |
| 23.3–19.1 | 8.3 / 8.6 | 5.0 / 4.8 | 3.3 / 1.9 | 2.8 / 0.9 |
| 19.1–15.5 | 7.2 / 9.2 | 4.2 / 3.8 | 2.6 / 2.3 | 2.1 / 1.3 |
| six units, summed | 69.9 / 57.0 | 40.1 / 31.9 | 23.2 / 14.1 **out** | 13.4 / 7.8 |
| full margin, one unit | 56.2 / 56.7 | 27.4 / 31.8 | 11.9 / 14.0 | 6.8 / 7.7 |
| seven segments, summed | 76.2 / 57.2 **out** | 44.7 / 32.0 **out** | 26.3 / 14.1 **out** | 14.0 / 7.9 |

- One of the 24 unit checks is outside (29.9–25.5° S at Mw ≥ 7); by whole sequences none.
- The sum is outside at Mw ≥ 8 and at the edge of its band at Mw ≥ 8.5 (13.4 expected, 7.8 observed, band from 8). Each unit from 29.9 to 19.1° S is inside its own wide band, but all three are on the high side.
- South of 29.9° S (two units) the lists follow the record (Mw ≥ 8: 5.2 / 5.0 and 2.3 / 2.3).
- Where the budget is far above the own fit, the record does not follow: on 29.9–25.5° S the list expects 3.7 events of Mw ≥ 8.5 since 1550 and the record has two (1819 and 1922, a century apart); on 25.5–23.3° S nothing known matches an event of Mw 7.7 to 8.4 every 59 years (6.0 expected at Mw ≥ 7.5 since 1830, 2.0 observed).

**4. The scores of the audit** (gain against the seven own fits; `geo_scores.csv`):

| model | events | clusters | sequences | events, fit < 1990 | sequences, fit < 1990 | mean |
|---|---|---|---|---|---|---|
| seven segments, moment-constrained | −1.7 | −4.7 | −3.7 | +6.1 | +6.3 | +0.5 |
| master segments, moment-constrained | −1.1 | −2.1 | −1.0 | +5.8 | +5.8 | +1.5 |
| master segments, own fits (IF_08, fixed) | −0.0 | +0.8 | +1.2 | +3.1 | +3.1 | +1.6 |
| full margin, seismic | +1.4 | +3.9 | −0.8 | +7.3 | +5.5 | +3.5 |
| full margin, moment-constrained | +1.6 | +4.1 | −0.6 | +7.5 | +5.7 | +3.7 |

- On the whole record the moment-constrained units are worse than the seven own fits (three negative scores); they gain on 1990–2026, a period rich in large events.
- The full margin's moment-constrained list has the best mean of the rate models in the tree.

**5. The question on Huasco and Fray Jorge** (from `haz-07`, PGA 475 yr in g; nothing run). The numbers of the earlier tables are the total hazard:

| site | interface, full margin alone (seismic; moment-constrained) | interface, seven segments | in-slab alone | crustal alone | total, full margin alone | total, tree now |
|---|---|---|---|---|---|---|
| Huasco coast | 1.19 (1.16; 1.22) | 1.23 | 0.98 | 0.19 | 1.47 | 1.47 |
| Fray Jorge coast | 1.10 (1.07; 1.13) | 1.40 | 1.13 | 0.14 | 1.52 | 1.61 |
| La Serena | 0.72 (0.70; 0.74) | 0.72 | 0.84 | 0.17 | 1.04 | 1.03 |
| Valparaíso | 0.87 (0.85; 0.89) | 1.00 | 0.74 | 0.29 | 1.10 | 1.14 |
| Concepción | 0.84 (0.82; 0.86) | 0.86 | 0.35 | 0.19 | 0.89 | 0.90 |

- The values do not add: the yearly rates of exceedance add, and the total is read at the same probability.
- At both sites the in-slab tree alone is about as high as the interface (0.98 and 1.13 g). It is the open point of D-HAZ-11 and Q-92 (in-slab rates on 26–32° S), not an interface matter.

**6. Is anything left for a segmented moment-constrained model?** (`geo_limits.py`; `geo_limits.csv`, `geo_chi.csv`, `geo_chi_scan.csv`, `geo_variants_record.csv`, `geo_variants_scores.csv`, `geo_variants_units.csv`). Asked by Pablo after the report; no hazard run. Expected / observed events inside the windows, summed over the six units:

| model on the six units | unit checks outside, of 24 | Mw ≥ 7.5 | Mw ≥ 8 | Mw ≥ 8.5 | mean score |
|---|---|---|---|---|---|
| rule H, χ 0.8 (sections 2–4) | 1 | 40.1 / 31.9 | 23.2 / 14.1 **out** by 0.4 | 13.4 / 7.8 | +1.5 |
| rule H, χ 0.7 | 0 | 37.6 / 31.9 | 20.7 / 14.1 | 11.6 / 7.8 | +2.0 |
| χ 0.8, the leftover budget in whole-unit ruptures at Mmax | 0 | 33.0 / 31.9 | 16.4 / 14.1 | 8.8 / 7.8 | +1.0 |
| the rate scaled to the budget (construction A) | not checked | 72.7 / 31.9 | 27.3 / 14.1 | 11.6 / 7.8 | not scored |
| b lowered to the budget (construction C) | not checked | 65.4 / 31.9 | 28.3 / 14.1 | 12.8 / 7.8 | not scored |
| the corner raised to the budget (construction B) | not checked | 28.6 / 31.9 | 12.3 / 14.1 | 6.7 / 7.8 | not scored |
| full margin, rule H, χ 0.8 (the tree) | 0 | 27.4 / 31.8 | 11.9 / 14.0 | 6.8 / 7.7 | +3.7 |

- **The coupling.** Rule H on the six units passes every check at χ 0.7, one of the two tornado values of D-IF-02. The summed check at Mw ≥ 8 is inside up to χ 0.70 and on the edge at 0.75.
- **Where the leftover goes.** Rule H spreads it in a Gaussian on the area magnitude. Put whole into the largest magnitude a unit holds, it gives the fewest great events a budget released inside the unit can give, and that passes at χ 0.8: Mw 9.7 every 3 184 yr on 45.55–37° S, Mw 9.2 every 821 yr on 37–29.9° S, Mw 8.8 every 255 yr on 29.9–25.5° S, Mw 8.4 every 103 yr on 25.5–23.3° S, Mw 9.1 every 519 yr on 23.3–19.1° S, Mw 9.2 every 802 yr on 19.1–15.5° S. Its score on 0.1 bins is poor (−6.1) because the whole remainder sits in one bin; by classes and sequences it is +0.2 and +0.9.
- **The other constructions of stats** do not help: scaling the rate or lowering b doubles the great events; raising the corner passes only because it lets a unit hold magnitudes above its surface (0.9 events of Mw ≥ 8.5 on 25.5–23.3° S, whose list ends at Mw 8.4), which is the full margin under another name.
- **The coupling that the record of Mw ≥ 8 asks for, unit by unit** (the own fit alone releases 0.19 to 0.45 of μ A v):

| unit, ° S | 45.55–37 | 37–29.9 | 29.9–25.5 | 25.5–23.3 | 23.3–19.1 | 19.1–15.5 |
|---|---|---|---|---|---|---|
| χ at which expected = observed Mw ≥ 8 | 0.75 | 0.75 | 0.23 | 0.26 | 0.41 | 0.67 |

- So the misfit sits between 29.9 and 19.1° S: there the record of great events is what a coupling of 0.2–0.4 gives, and klein_2018 (p. 1925) describes 30–23° S, which holds two of the three units, as highly coupled. Either a large deficit is waiting there, or the record is too short, or less of the slip is seismic than assumed. That is a question for the coauthors, not one the catalogue settles.
- **What passing means here:** the bands are wide. At χ 0.7 the three units from 29.9 to 19.1° S still expect 5.2, 3.2 and 3.0 events of Mw ≥ 8 against 1.7, 1.0 and 1.9 observed, and the mean score (+2.0) stays below the full margin's (+3.5 seismic, +3.7 moment-constrained).
- Both variants were chosen after seeing the record. χ 0.7 would have to hold for the full margin too (D-IF-02); the whole-unit rule would replace the Gaussian of D-IF-01 and D-IF-13 on the margin as well, if one rule is kept for both.

### Outputs
- Code in `trials/master_segments/`: `geofits.py` (lists, record, scores), `fmd_geo.py` (figure), `geo_limits.py` (section 6).
- Tables: `geo_units.csv`, `geo_record.csv`, `geo_scores.csv`, `geo_lists.npz`; log `geofits.log`.
- Section 6: `geo_limits.csv`, `geo_chi.csv`, `geo_chi_scan.csv`, `geo_variants_record.csv`, `geo_variants_scores.csv`, `geo_variants_units.csv`.

### Figures to look at
- `trials/master_segments/fmd_geo.png`: the whole margin and the six units, each with its own seismic fit (blue, as figure 28) and its moment-constrained list in orange (solid cumulative, dashed per 0.1 bin), with the magnitude and recurrence of the characteristic part. Compare the margin's panel with the units from 29.9 to 19.1° S.

### Decisions with Pablo
- 5 Dec: "I'm inclined to leave the full-margin alone, But need to exhaust any other plausible alternative related to segmentation. For now, fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)."
  - Fixed as the segmentation alternative for that discussion: the six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S), own seismic fits on the margin's completeness table, Mmax as in IF_07 (`trials/master_segments/own_units.csv`, table `margin`; Report IF_08).
- 5 Dec: "Dont run hazard, just show me the fits." No hazard run.
- 5 Dec, after the report: "save state. Nothing else we can try to have a segmented geodetic? I believe you if you say no". Answered in section 6: I cannot say no; two variants pass. State saved in this report.

### Defaults taken
- **Base of rule H:** the fixed own fits of IF_08 (the margin's table, Mmax as in IF_07); the cap from the fitted corner or the surface magnitude, as D-IF-01.
- **Budgets:** the segment budgets of `stats-11` summed per unit; seg5's budget shared across 25.5° S by footprint area (20 % south).
- **Record and scores** as in IF_07 and IF_08; the full margin and the seven segments put through the same code for reference.
- **The hazard split** of section 5 reads `haz-07`; the interface values are the tree means of the GMM set fit.

### Questions for Pablo
1. **A segmented moment-constrained branch for the discussion with the coauthors?** Recommendation: take section 6 to them as a result and build nothing yet. It shows that such a branch can be made (χ 0.7, or whole-unit ruptures), that it passes only through wide bands, and where it disagrees with the record (29.9–19.1° S). My reading of the tree stays: the full margin alone; if a segmented half is wanted, the master units with their own fits. If the coauthors want the segmented half to carry both rate models as the margin does, the smaller change is χ 0.7 for margin and units alike; its figure and hazard are a short run.

### Requests for other sessions
- Orchestrator: the interface tree is open until Pablo has talked to the coauthors (Sergio Ruiz); the two candidates are in Reports IF_07 to IF_09. Q-93 and D-IF-03 stay open until then.
- HAZ, for Q-92: at Huasco coast and Fray Jorge coast the in-slab tree alone gives 0.98 and 1.13 g at PGA 475 yr, as much as the full-margin interface (1.19 and 1.10 g).

### Learnings
- A plate budget released inside each unit doubles the rate of great events against the same budget released on the whole margin (Mw ≥ 8: 0.078 against 0.040 per year). Fewer, larger units shrink the excess (seven segments 26.3 expected, six units 23.2, margin 11.9, observed 14.1) but keep its cause.
- Unit checks can all pass while their sum fails, when the misfits are on one side. Check the sum.
- When a total looks too high at a site, split it by source family before looking at one family's model.
- Say how far outside a band a miss is before calling a model failed: here it was 0.4 events, and one step of χ undid it.
- A budget released inside a unit has a floor on its great events (everything left in the unit's largest magnitude). Compute the floor first: it tells whether any construction can pass.

### Left to do
State saved on 5 Dec at Pablo's word. Where things stand:
- **The interface tree is open** until Pablo has talked to the coauthors (Sergio Ruiz). His inclination: the full margin alone (seismic / moment-constrained 0.5 / 0.5).
- **Fixed for that discussion:** the six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S) with their own seismic fits on the margin's completeness table (Report IF_08; `trials/master_segments/own_units.csv`, table `margin`).
- **On the table, not built:** a moment-constrained branch on those units (section 6: χ 0.7, or whole-unit ruptures). Figure and hazard only if Pablo asks.
- **Out:** the master units with the margin's b and rate (IF_07), automatic completeness tables per unit (IF_08), the seven segments as rate units (IF_06).
- `if-07` after the decision; nothing in `runs/` or `config/` has changed since `if-06`.
- The Antarctic plane (question 2 of Report IF_06) is still open.
- Everything of IF_07 to IF_09 is in `trials/master_segments/` (trial, not used); Pablo commits.

## Brief IF_10 (5 Dec): the reasons against segmentation, written for the manuscript
Pablo, in the chat, after section 6 of Report IF_09: "No. Write every reason why we have been avoiding using the segmentation. Why it doesnt match the segment seismicity, and the only way would be to tweak the coupling into an unreasonable way. The main message is that segmentation can only be done consistently by fitting with seismic data, it is not consistent with moment balance. This limitation is within the method of PSHA that assummes stationarity, and either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken. Annotate anything else that will help us write the manuscript about this part. What is the question of the antarctic plane"

## Report IF_10 (5 Dec)

### Done
- Wrote `docs/methods/INTERFACE_SEGMENTATION.md`: the message in Pablo's words; the two hypotheses a segmented model holds; a table of all 17 models tried with their record, score and verdict; eleven reasons with their numbers and sources; the stationarity frame; what the full margin gives up; what a reviewer can say and the answers; precedent; the figures and tables ready; a draft of three paragraphs; the questions for the coauthors; the Antarctic plane.
- Nothing computed. Every number is from Reports IF_05 to IF_09 and their files; four were re-checked against the tables while writing.
- Pablo's "No" (to section 6 of Report IF_09): no segmented moment-constrained variant is taken further. χ 0.7 and the whole-unit rule stay in the notes as what a reviewer can raise, with the answer (they pass through wide bands only).
- The Antarctic plane explained to Pablo in the chat (question 2 of Report IF_06, restated below).

### Outputs
- `docs/methods/INTERFACE_SEGMENTATION.md` (new; kept by IF).

### Figures to look at
- None new. The note lists the trial figures that can serve the manuscript (section 9); FIG ports the ones chosen.

### Decisions with Pablo
- 5 Dec: "No." A segmented moment-constrained model is not pursued.
- 5 Dec, the Antarctic plane (question 2 of Report IF_06): "no seismic fit. Keep the reasonable geodetic." It stays on its moment budget as in `if-06` (D-IF-10 stands); read as: no change to that source. The misfit against the catalogue goes into the note as a limitation (section 12).
- 5 Dec, the message for the manuscript: "segmentation can only be done consistently by fitting with seismic data, it is not consistent with moment balance. This limitation is within the method of PSHA that assummes stationarity, and either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken."

### Defaults taken
- **Place:** a note in `docs/methods/`, beside `SEGMENTATION.md` (CAT's proposal of the limits, not edited) and `CSN_COMPARISON.md`.
- **Papers:** only what Reports IF_06 to IF_09 hold as read, with their access status; the coupling maps (Métois et al. 2016) are named as to be cited, not described.
- **Honesty of the note:** it keeps the results that cut the other way (the two units score best; the six master units with own fits pass; χ 0.7 passes through wide bands), each with the answer.
- **The draft paragraphs** are a starting text, with numbers of the trials; they need the exact hazard of `if-07`.

### Questions for Pablo
- None open in this session. The Antarctic plane was answered on 5 Dec (above). The interface tree is Pablo's to settle with the coauthors.

### Requests for other sessions
- Orchestrator: the note is the record of why the interface is not segmented; D-IF-03 and Q-93 can cite it once Pablo decides the tree.
- FIG: after the decision, the figures of section 9 of the note that go to the paper or the supplement.
- CAT or the orchestrator: `docs/methods/SEGMENTATION.md` still presents the seven limits as the proposal; it needs a line pointing to the new note.

### Learnings
- Write the reasons down when a line of work closes, with the results that cut the other way beside them: the manuscript needs both, and they are scattered over five reports by then.

### Left to do
Final state of the session, 5 Dec (Pablo: "Are we ready here?"):
- **Decided:** the Antarctic plane stays on its moment budget (D-IF-10 stands). No segmented moment-constrained model.
- **Open, with Pablo:** the interface tree, after the discussion with the coauthors (Sergio Ruiz). His inclination: the full margin alone (seismic / moment-constrained 0.5 / 0.5). The alternative kept for that discussion: the full margin with the six master units on their own fits (Report IF_08).
- **Not built:** `if-07`. It needs the decision and a brief. With the full margin alone it is `if-06` without the segment branches, plus the tornado rows `master_own` and `seg7_own`.
- **In use until then:** `if-06` (full margin 0.5, seven segments 0.5). Nothing in `runs/` or `config/` changed in IF_05 to IF_10.
- **Where the work is:** `trials/segment_rule/`, `trials/interface_audit/`, `trials/master_segments/` (trials, not used); `docs/methods/INTERFACE_SEGMENTATION.md`; the section "Added by IF_07" of `docs/REFERENCES.md`; 20 PDFs in `refs/` (not in git); Reports IF_05 to IF_10 here. Pablo commits.
- **Approximate:** the hazard numbers of the trials are put together from reference paths at the 25 sites of `haz-07`; a HAZ run on `if-07` gives the exact ones, and the draft paragraphs of the note need them.
- **For the orchestrator:** the requests of Reports IF_06 to IF_10 (D-IF-03, D-IF-09, D-IF-12, D-IF-14, D-IF-15, Q-93 after the tree is decided; the `herrera_2024` row of `docs/REFERENCES.md`; a pointer from `docs/methods/SEGMENTATION.md` to the new note; Q-92 for HAZ; the seven papers not obtained).

## Brief IF_11 (5 Dec): the Antarctic plane, completeness at Mw 6 and the coupling
Pablo, in the chat, after Report IF_10: "OK!!!  lets fix antarctica. Look. Our only playable variuable is the coupling.  I cant say for sure that we are complete at M>6 from 1964, I think that actually is more recent. What do you think is the year where we would be complete at 6? Is there any way to estimate that? When was this M6 occurred?"

## Report IF_11 (5 Dec)

### Done
Trial, not used (`trials/interface_audit/antarctic_chi.py`). Nothing in `runs/` or `config/` changed; no hazard run.

**Result.**
- **The Mw 6:** 8 November 2024, Mw 6.3 (GCMT), 46.78° S, 75.64° W; a thrust on a plane dipping 28° to the east. It is the only event of Mw ≥ 6 on the plane since 1964. Just before the window there are three: 23 May 1960 (Mw 6.1), 2 June 1960 (Mw 6.6) and 19 May 1963 (Mw 6.4), all within three years of the Valdivia earthquake.
- **Completeness at Mw 6:** from 1960, and no later than 1964. It cannot be the lever: for a coupling of 0.5 to survive one event of Mw ≥ 6, the catalogue would have to be complete only since 2012.
- **The coupling the record gives:** 0.05–0.06 from the events of Mw ≥ 5 and of Mw ≥ 5.5 (95 % range 0.03–0.10); 0.03 from Mw ≥ 6 since 1964 and 0.09 since 1960 (ranges to 0.14 and 0.24).

**1. The events of the class** (`antarctic_periods.csv`; Antarctic interface, D-CLS-07, 165 events):

| period | events | smallest Mw | Mw ≥ 5 | Mw ≥ 5.5 | Mw ≥ 6 | sources of Mw |
|---|---|---|---|---|---|---|
| 1950–1963 | 6 | 5.6 | 6 | 6 | 3 | ISC-GEM, Centennial |
| 1964–1972 | 1 | 4.8 | 0 | 0 | 0 | ISC |
| 1973–1979 | 4 | 5.0 | 4 | 1 | 0 | ISC, ISC-GEM, GCMT |
| 1980–1989 | 1 | 5.7 | 1 | 1 | 0 | GCMT |
| 1990–1999 | 9 | 4.0 | 4 | 1 | 0 | ISC, GCMT |
| 2000–2009 | 14 | 4.1 | 5 | 1 | 0 | ISC, GCMT |
| 2010–2019 | 24 | 3.6 | 0 | 0 | 0 | ISC |
| 2020–2026 | 105 | 2.4 | 1 | 1 | 1 | CSN, ISC, GCMT |

- The six events of the class with a GCMT mechanism (1979, 1983, 1998, 2002, 2009, 2024) are thrusts on a plane dipping 8–28° to the east (one oblique, 46°): they are interface events.

**2. Completeness at Mw 6.**
- **By the source catalogue:** ISC-GEM took every event above Ms 5.5 from 1960, above 6¼ for 1918–1959 and above 7.5 before (storchak_2013 p. 810; digiacomo_2018 p. 1877, both *held*). So Mw 6 is above the cut-off from 1960 and below it before; the pre-1960 events of Mw 5.6–6.3 in our catalogue come from the extension of ISC-GEM, which added events only where the station data allowed (digiacomo_2018 p. 1877).
- **By what the catalogue recorded there:** around the plane (all classes, 45.5–54° S, 78.5–72° W) it lists 19 events in 1964–1972 with magnitudes down to Mw 4.4, and events of Mw ≥ 6 in every part of the record (8 in 1950–1963, 3 in 1964–1972, 3 since 1973). A catalogue that located Mw 4.4–5 events there did not miss an Mw 6.
- **What cannot be done:** measure Mc(t) there. The Mc maps of stats-11 have no node with 100 events within 250 km of the plane in any window before 2020.
- **The bound:** with the list of χ 0.5 (0.317 events of Mw ≥ 6 per year), one observed event is inside the 5 % level only for a window under 15 years.

**3. The coupling the record gives** (`antarctic_chi.csv`). The list is linear in χ (D-IF-10: b of Valdivia 0.861, Mmax 8.5); χ = 0.5 × observed ÷ expected, with the 95 % Poisson range of the count:

| events counted | magnitude, from | observed | expected at χ 0.5 | χ | 95 % range |
|---|---|---|---|---|---|
| Antarctic interface class | Mw ≥ 5, 1964 | 15 | 144.7 | 0.052 | 0.029–0.085 |
| Antarctic interface class | Mw ≥ 5, 1973 | 15 | 124.0 | 0.060 | 0.034–0.100 |
| Antarctic interface class | Mw ≥ 5, 1990 | 10 | 84.9 | 0.059 | 0.028–0.108 |
| Antarctic interface class | Mw ≥ 5.5, 1964 | 5 | 53.7 | 0.047 | 0.015–0.109 |
| Antarctic interface class | Mw ≥ 6, 1964 | 1 | 19.9 | 0.025 | 0.001–0.140 |
| Antarctic interface class | Mw ≥ 6, 1960 | 4 | 21.2 | 0.094 | 0.026–0.242 |
| every event south of 46.2° S (as if all were on the plane) | Mw ≥ 5, 1964 | 26 | 144.7 | 0.090 | 0.059–0.132 |
| every event south of 46.2° S | Mw ≥ 6, 1960 | 7 | 21.2 | 0.165 | 0.066–0.340 |
| the whole box from 45.5° S, with the triple junction | Mw ≥ 5, 1964 | 123 | 144.7 | 0.43 | 0.35–0.51 |

- The estimate does not move with the first year of the Mw ≥ 5 window (0.052, 0.060, 0.059): the rate of those events is steady, which is itself a sign that they are complete.
- The count of Mw ≥ 6 depends on four years: one event from 1964, four from 1960.
- Counting every event south of 46.2° S as an interface event, the coupling is still 0.09 (Mw ≥ 5) to 0.17 (Mw ≥ 6 from 1960).
- 0.5 is reached only by counting the events of the triple junction and the Chile Rise (45.5–46.2° S, 80 of the 123 are classed outer rise), which are not on the plane.
- **What choosing χ from the record is:** the same as fitting the rate to the catalogue with the b of Valdivia and Mmax 8.5. The form stays a moment budget; the number is the catalogue's.

**4. Pablo's rule (5 Dec, after the report): "I want the coupling for which 1 event Mw>6.0 is within the 95% tail."** The largest coupling at which the list still allows the observed count of Mw ≥ 6:

| window of Mw ≥ 6 | observed | expected at χ 0.5 | χ, the count on the 5 % tail | χ, on the 2.5 % tail |
|---|---|---|---|---|
| from 1964 | 1 | 19.9 | **0.12** (0.119) | 0.14 (0.140) |
| from 1976 | 1 | 16.1 | 0.15 | 0.17 |
| from 1990 | 1 | 11.7 | 0.20 | 0.24 |
| from 2000 | 1 | 8.5 | 0.28 | 0.33 |
| from 1960 | 4 | 21.2 | 0.22 | 0.24 |

- The 5 % tail is the lower edge of the 5–95 % band used in every record check of the project; the 2.5 % tail is the two-sided 95 % interval.
- A Poisson count of 1 sits on the 5 % tail at a mean of 4.74 events, and on the 2.5 % tail at 5.57.
- At 0.12: 0.55 events of Mw ≥ 5 per year, 0.075 of Mw ≥ 6, Mw ≥ 8 once in about 1 000 years (0.5 now: 2.3, 0.32, once in 236 years).
- **What the rule leaves out:** at 0.12 the list expects 34.4 events of Mw ≥ 5 since 1964 against 15 observed (P 0.0002) and 12.8 of Mw ≥ 5.5 against 5 (P 0.012). The rule holds only if the events below Mw 6 are taken as incomplete on the plane, against section 3 (the Mw ≥ 5 estimate does not move with the first year). At Mw ≥ 7 since 1905 it expects 1.25 against 0 (P 0.29), inside.

### Outputs
- `trials/interface_audit/antarctic_chi.py`, `antarctic_chi.csv`, `antarctic_periods.csv`.

### Figures to look at
- None.

### Decisions with Pablo
- 5 Dec: "lets fix antarctica ... Our only playable variuable is the coupling." The Antarctic plane keeps its form (a moment budget, no seismic fit, Report IF_10); its coupling is to be set.
- 5 Dec, to the recommendation of 0.05: "nono. I want the coupling for which 1 event Mw>6.0 is within the 95% tail. Which is?" The rule is his; the value is in section 4.
- **5 Dec, decided: "Yes. 0.12. Keep our reasoning to choose that coupling."** The Antarctic plane takes a coupling of 0.12 in place of 0.5 (D-IF-10); the form stays a moment budget with the b of Valdivia and Mmax 8.5. The reasoning is written out in `docs/methods/INTERFACE_SEGMENTATION.md`, section 12: the eight steps, what the value is and is not, how it moves with each choice, and what it changes.

### Defaults taken
- **Events:** the Antarctic interface class of `cat-23` (D-CLS-07, the position rule); the reclassification of D-CLS-14 is not applied in the base. Two wider counts are given as upper bounds.
- **Windows:** 1964 as the other interface units, and others to show the sensitivity.
- **Ranges:** exact Poisson, 95 %, no cluster dispersion (15 events).

### Questions for Pablo
- The coupling was decided on 5 Dec: 0.12 (above).
1. **Define the interface tree now, before the coauthors?** (Pablo, 5 Dec: "are we ready here? Or should we define the tree".) Recommendation: yes, as the working tree, with the alternative built beside it.
   - **The working tree:** the full margin alone. Rate model seismic / moment-constrained (rule H, χ 0.8) 0.5 / 0.5; the (a, b) percentiles 0.185 / 0.63 / 0.185 under the seismic model; Strasser / Allen–Hayes 0.5 / 0.5; the Antarctic plane always on at coupling 0.12. The geometry level and the b own / shared level (D-IF-09) go, and with them the seven segments and the exception of D-IF-14.
   - **Built beside it in `if-07`, outside the tree:** the six master units with their own fits on the margin's table, with their (a, b) percentiles and both scaling relations. If the coauthors want a segmented half, the change is a weight (0.5 / 0.5), not a new run. The seven segments stay as a tornado row (`seg7_own`).
   - **Why now:** everything needed is on the table and no further alternative is left to try; `if-06` keeps a segment half that the record does not support and an Antarctic coupling of 0.5; and the discussion with the coauthors is better held with the exact hazard of the proposed tree and of the alternative than with numbers put together from reference paths.
   - **Against:** if the coauthors turn it round, DECISIONS changes twice. The sources and the hazard runs do not.

### Requests for other sessions
- Orchestrator: D-IF-10 with the coupling 0.12 and its basis (Pablo, 5 Dec; section 12 of `docs/methods/INTERFACE_SEGMENTATION.md`): the largest coupling at which the one event of Mw ≥ 6 since 1964 is inside the 5–95 % band (Poisson mean 4.74 against 19.9 expected at 0.5). It replaces χ 0.5, which had no source.
- How to apply it, for the brief of `if-07`: the rates are exactly proportional to the coupling, so the Antarctic list of `stats-11` times 0.24 (0.12 / 0.5) is the new list. Either STATS writes the row (`config/stats.yaml`, `geodetic.antarctic.chi`) in a new stats run, or the interface stage scales the `stats-11` row with a setting in `config/interface.yaml`. STATS is closed for IF, so nothing was changed.
- HAZ: after `if-07`, the map south of 46° S changes (the Antarctic rates fall by a factor of 4.2).

### Learnings
- Before adjusting a parameter to a count, list the events: here the count of Mw ≥ 6 turns on four years (one event from 1964, four from 1960).
- A steady estimate over different first years is evidence of completeness that needs no Mc.

### Left to do
- **Decided, not yet applied:** the Antarctic coupling 0.12. `if-06` and `stats-11` still hold 0.5; it enters with `if-07` (see Requests).
- **Open:** the interface tree. Question 1 asks whether to define it now as the working tree (the full margin alone, the six master units built beside it) or after the discussion with the coauthors (Sergio Ruiz); `if-07` is not built.
- **For the paper:** a published coupling for the Antarctic–South America margin, not searched yet.
- The rest as in Report IF_10.

## Brief IF_12 (5 Dec): the interface tree decided; the tornado to run
Pablo, in the chat, to question 1 of Report IF_11: "Yes, margin full alone. Leave segments in the tornado. Now tell me the tornado that we will run. I need to consolidate all we've tried here, so I don't backtrack onmy self again"

## Report IF_12 (5 Dec)

### Done
A proposal on paper. Nothing in `runs/` or `config/` changed; no run.

**1. The tree (decided by Pablo, 5 Dec).**
- **Geometry:** the full margin alone. No geometry level.
- **Rate model:** seismic / moment-constrained (rule H, χ 0.8), 0.5 / 0.5.
- **(a, b)** under the seismic model: 5th percentile / fit / 95th percentile, 0.185 / 0.63 / 0.185.
- **Rupture scaling:** Strasser / Allen–Hayes, 0.5 / 0.5.
- **Antarctic plane:** always on, coupling 0.12 (Report IF_11).
- **Gone from the tree:** the seven segments, the b own / shared level (D-IF-09), and the exception of D-IF-14. Four branches in eight files are left, where `if-06` has ten in twenty.
- **Against the rules on file, to be recorded as such:** it replaces D-IF-03 (two geometries, 0.5 / 0.5), and it is an exception to D-LT-01 (a level whose options spread 10 % or more becomes a branch): the segment geometry spreads −26 to +28 %, and it leaves the tree because the record does not support it, not because it is small.

**2. The tornado** (as amended by Pablo on 6 Dec, see "Decisions with Pablo"). Interface PGA 475 yr at the 13 coastal sites, in % against the row's base. "Run" is the size measured in `haz-07`; "trial" is the size from `trials/master_segments/` (the same path and settings, put together at 25 sites).

Words: the **moment-constrained model** is the geodetic rate model of the tree, "rule H" in DECISIONS (D-IF-01, D-IF-13). It keeps the catalogue's line (rate, b, taper) and puts the plate budget that the line leaves over into a characteristic earthquake at the top: a bell of magnitudes centred on the larger of the fitted corner and the magnitude of the whole surface, σ 0.286, from 2 σ below to 0.5 σ above. The budget is coupling × rigidity × surface × convergence.

| group | row | what changes | against | size, % | state |
|---|---|---|---|---|---|
| segmentation | `master_own` | six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S), each with its own fit | reference | −27 to +17 | trial; new row |
| rate model | `geo08` | the moment-constrained model at coupling 0.8 | reference | +5 to +7 | run; tree branch |
| rate model | `geo07`, `geo09` | the same at coupling 0.7, 0.9 | coupling 0.8 | −3 to −2, +2 to +3 | run |
| rate model | `h_upper_2s` | its characteristic earthquake allowed up to 2 σ above its central magnitude (0.5 σ in the tree) | coupling 0.8 | −3 to −1 | run |
| rate model | `budget_10km` | the plate budget counted only on the surface deeper than 10 km (0.918 of it) | coupling 0.8 | −2 to −1 | run |
| fit | `ab_p05`, `ab_p95` | (a, b) at the 5th, 95th percentile, the spread from whole sequences resampled | reference | −13 to −12, +14 to +15 | run; tree branches |
| fit | `nb_p05`, `nb_p95` | the same percentiles, the spread from a negative binomial on counts in 2-year windows | reference | −14, +16 | run |
| fit | `poisson_p05`, `poisson_p95` | the same percentiles, the plain Poisson spread of the fit (every event independent) | reference | −8, +9 | run |
| fit | `decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer` | rates from declustered catalogues | reference | −16; +3 to +5; +10 to +14; −22 to −20 | run |
| fit | `cut` | GR cut at Mmax in place of the taper | reference | 0 | run |
| fit | `pad00`, `pad04` | Mmax pad 0, 0.4 | reference | −2, +2 | run |
| fit | `nll` | catalogue with NonLinLoc depths | reference | 0 | run |
| source | `z60`, `z60_geo08` | bottom at 60 km, under the seismic and the moment-constrained model | reference, coupling 0.8 | −5 to +7, −3 to +7 | run |
| source | `ar2` | aspect ratio 2 | reference | −1 to +3 | run |
| scaling | `msr_strasser`, `msr_allenhayes` | one relation alone | reference | +2 to +5, −5 to −2 | run; tree branches |
| scaling | `msr_thingbaijam` | Thingbaijam (2017) | reference | +12 to +16 | run |
| ground motion | the sets `fit65`, `1r`, `csn`, `gem` and their models | HAZ's rows | reference | +9 to +10; +13 to +21; −10 to −3; −24 to −3 | run |

- The reference path is unchanged (D-LT-06): the full margin, seismic fit, (a, b) at the fit, taper, bottom 50 km, aspect 1, pad 0.2.
- 26 rows, where `haz-07` has 29: four leave, one comes.
- **Out of the tornado, for bad fits (Pablo, 6 Dec):**
  - the seven segments with own fits (`seg`): their rates give 0.66 to 2.32 times their record of Mw ≥ 7; rank 62 of 64;
  - the seven segments, moment-constrained (`seg_geo08`): 26.3 events of Mw ≥ 8 expected against 14.1;
  - the six master units with the margin's b and rate per km² (was proposed as `master_area`): the line misses the units' Mw 5–6.5 events by × 0.35 to × 2.
- **Out with them:** `b_shared` and `b_margin`, which varied b inside the seven segments.
- Their sizes stay citable from `haz-07` and the trial: −26 to +28 (seven segments), +9 to +60 (their moment-constrained version, against them), −24 to +8 (master units with the margin's law), −17 to +26 and −27 to +15 (b).
- **New source files for `if-07`:** one row, `master_own` (the trial files exist in `trials/master_segments/sources/`; `if-07` builds them by code). All the other rows exist in `if-06`.
- **Every file is rebuilt:** the Antarctic source sits in every interface file and its coupling changes, so HAZ decides what to rerun; at the 25 sites only Puerto Aysén and Punta Arenas feel it.

**The three percentile rows** (Pablo's question, 6 Dec). Yes: they are the same 5th and 95th percentile branches, built with the spread of (a, b) measured in another way (D-STA-08, D-IF-07).
- **In the tree:** whole earthquake sequences (nearest-neighbour clusters) resampled 2 000 times, so that clustering moves both the rate and b.
- **`nb` rows:** the Poisson spread of the rate widened by the dispersion of the counts in 2-year windows, a negative binomial (kagan_2010 eq. 32, p. 1317; as New Zealand 2022, rollins_2024 pp. 155, 161–163); b keeps its Poisson spread.
- **`poisson` rows:** the covariance of the maximum-likelihood fit as it comes, every event independent.
- The resampling of sequences (−13, +14 to +15 %) comes out close to the negative binomial (−14, +16 %) and wider than the plain Poisson (−8, +9 %).

**3. Everything tried, and where it ends up** (so that nothing is reopened by accident):

| tried | ends up as | why |
|---|---|---|
| full margin, seismic fit | **tree**, 0.5 | reproduces the large events; score +3.5 |
| full margin, moment-constrained at coupling 0.8 | **tree**, 0.5 | the budget closes; score +3.7 |
| six master units, own fits, the margin's completeness table | **tornado** `master_own` | passes every check, score +1.6; the best segmented model |
| seven segments, own fits | written up only; out of the tornado (6 Dec) | bad fit: 0.66–2.32 of the Mw ≥ 7 record; rank 62 of 64 |
| seven segments, moment-constrained | written up only; out of the tornado (6 Dec) | bad fit: 26.3 against 14.1 events of Mw ≥ 8; map maximum 1.69 g (D-IF-14) |
| six master units, the margin's b and rate | written up only; out of the tornado (6 Dec) | bad fit: misses the units' Mw 5–6.5 by × 0.35 to × 2 |
| b shared or the margin's b inside the seven segments | written up only | a level of a branch that left the tree |
| six master units, automatic completeness per unit | written up only | the rule returns 1500; score −0.7 |
| six master units, moment-constrained (coupling 0.8, 0.7, whole-unit ruptures) | written up only | 23.2 against 14.1 at 0.8; the others pass through wide bands; Pablo: "No" |
| two units (Valdivia; the rest) | written up only | best score (+4.5) but a token segmentation; Pablo: "pretty silly" |
| the 64 segmentations of the six limits | written up only | the evidence that fewer rate units describe the record better |
| the margin's rate shared by area on seven segments; the switch at Mw 7; rates fitted on Mw ≥ 7 alone | written up only | rejected by Pablo (5 Dec) or over-fit |
| seven segments with other floors, declustered, partially pooled, GEM's join | written up only | do not rescue the per-segment fits |
| Taltal at 26° S in place of 25.5° S | written up only | 25.5° S used; Chañaral 14 % on the segmented path |
| Antarctic plane at coupling 0.5; a seismic fit for it | written up only | 0.12 decided (Report IF_11) |

"Written up" means `docs/methods/INTERFACE_SEGMENTATION.md` (sections 3, 12 and 13) and Reports IF_05 to IF_12; the hazard numbers of the models that were run stay in `haz-07` and in the trials.

### Outputs
- None but this report and the note (its status line and a new section 13).

### Figures to look at
- None new.

### Decisions with Pablo
- **5 Dec: "Yes, margin full alone. Leave segments in the tornado."** The interface tree is the full margin alone; the segmentations are tornado rows. This is the working tree; the coauthors (Sergio Ruiz) still see it, and `master_own` is the alternative they can ask for.
- **6 Dec, on the tornado proposed:** "remove 'segmentation seven segments, own fit", "segmentation six master units, the margin's b and rate", "segmentation seven segments, moment-constrained seven segments +9 to +60", under the reason of bad fits." Done in section 2: one segmentation row is left, the six master units with their own fits.
- 6 Dec: "YOu keep saying Rule H ... I have no fuking idea what rule H is anymore." The term is defined once in section 2 and in the note, and the rows are named in plain words.
- 6 Dec, Pablo's question on the percentile rows: answered in section 2 (yes, the same percentiles with the spread from a negative binomial or the plain Poisson fit in place of the resampled sequences).

### Defaults taken
- **No row for the Antarctic coupling:** D-IF-10 holds it out of the tornado, and at the 25 sites it would show at two only; 0.5 and 0.05 are in the note.
- **The row name** `master_own` is a proposal; `if-07` and HAZ fix it.
- **"Rule H"** is no longer used in the tables for Pablo; DECISIONS and the code keep the name.

### Questions for Pablo
- None.

### Requests for other sessions
- **Orchestrator:**
  - D-IF-03: the full margin alone, with the reasons of `docs/methods/INTERFACE_SEGMENTATION.md`; the exception to D-LT-01 stated.
  - D-IF-09 (b own / shared) and D-IF-14: no longer needed. D-IF-12: superseded by `if-07`. D-IF-15 and Q-93: closed. D-IF-10: coupling 0.12.
  - `config/model.yaml`, interface: `geometry` with the margin alone; the level `b` out; in the tornado, `b: [margin]` and `seg_rate: [geo08]` out, and one geometry row in, `master_own`.
  - A brief for `if-07`: the four branches in eight files, the 26 rows of section 2, the Antarctic list times 0.24.
- **STATS (if the orchestrator opens it):** the fits of the six master units on the margin's table as a stats table, so that `if-07` reads them from a run and not from a trial; the Antarctic row at coupling 0.12.
- **HAZ:** after `if-07`, the tree and the rows; the map south of 46° S changes with the Antarctic coupling.
- **FIG:** the figure of the tree; figure 28 goes to the supplement.

### Learnings
- When a branch leaves the tree, its sub-levels leave the tornado with it; keep their last numbers citable.
- Close an exploration with a table of every variant and where it ends up (tree, row, written up), so that nothing is reopened by accident.

### Left to do
State saved on 6 Dec at Pablo's word ("save state. are we ready here now?"). The session is closed; nothing is running.

**Decided (Pablo, 5–6 Dec)**
- The interface tree is the full margin alone: seismic / moment-constrained (coupling 0.8) 0.5 / 0.5; (a, b) percentiles 0.185 / 0.63 / 0.185; Strasser / Allen–Hayes 0.5 / 0.5.
- The tornado has 26 interface rows (section 2). One is a segmentation: the six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S) with their own fits on the margin's completeness table.
- The Antarctic plane stays a moment budget, at coupling 0.12 in place of 0.5 (Report IF_11).
- No segmented moment-constrained model; no automatic completeness per unit; no seven segments, in the tree or in the tornado.

**Not applied: all of it**
- In use: `if-06` (full margin 0.5, seven segments 0.5, Antarctic coupling 0.5), `stats-11`, and the interface block of `config/model.yaml` as `if-06` left it.
- `if-07` is not built. It needs the orchestrator's brief: four branches in eight files, the 26 rows, the Antarctic list times 0.24, and the fits of the six master units from a run instead of the trial.

**Where the work is**
- Reports IF_05 to IF_12 in this file; Report IF_12 holds the tree, the tornado and the table of everything tried.
- `docs/methods/INTERFACE_SEGMENTATION.md`: the reasons for the manuscript, the Antarctic reasoning (section 12), the tree and the tornado (section 13).
- `docs/REFERENCES.md`, section "Added by IF_07"; 20 PDFs in `refs/`.
- Trials, not used: `trials/segment_rule/`, `trials/interface_audit/`, `trials/master_segments/`.
- In git's view: `orchestration/IF.md` and `docs/REFERENCES.md` modified, the note untracked; `trials/` and `refs/` are git-ignored and exist on this disk only. Pablo commits.

**Open, outside this session**
- The coauthors' view (Sergio Ruiz). If they want a segmented half, the six master units become a second geometry by a change of weights once their branches are built.
- A published coupling for the Antarctic–South America margin, not searched.
- The in-slab at Huasco and Fray Jorge (0.98 and 1.13 g on its own), with HAZ under Q-92.
- Approximate until a HAZ run on `if-07`: every hazard number of the trials (put together from reference paths at 25 sites) and the draft paragraphs of the note.

**For the orchestrator** (from the requests of Reports IF_06 to IF_12)
- DECISIONS: D-IF-03 (the full margin alone; the exception to D-LT-01), D-IF-09 and D-IF-14 (no longer needed), D-IF-10 (coupling 0.12), D-IF-12 (superseded by `if-07`), D-IF-15 and Q-93 (closed).
- `config/model.yaml`, interface: the geometry level with the margin alone, the level `b` out, the tornado without `b: [margin]` and `seg_rate: [geo08]` and with the row of the six master units.
- The brief for `if-07`; STATS for the fits of the six units and the Antarctic row, if it is opened.
- `docs/REFERENCES.md`: the row `herrera_2024` (the PDF is `refs/herrera_etal_2025.pdf`); the seven papers not obtained.
- `docs/methods/SEGMENTATION.md` (CAT's): a pointer to the new note.


## Brief IF_13 (6 Dec): `if-07`, the interface sources of the decided tree, on the updated base

**Start after STATS_09 is reported** (`stats-13`, `stats-14`, `stats-15` in `orchestration/STATS.md`).

**Read first:** `orchestration/DECISIONS.md` (first block; D-IF-03, D-IF-10, D-IF-16, D-LT-09); your Report IF_12; Report STATS_09.

**Tasks.**
1. `config/model.yaml`, interface block: the tree of D-IF-03 (full margin alone; seismic / moment-constrained 0.5 / 0.5 at coupling 0.8; (a, b) percentiles; Strasser / Allen–Hayes); the tornado of D-IF-16 (26 rows; `master_own` reads the master-unit table of `stats-13`); add the catalogue row for the ± 20 km band (`stats-15`) beside `nll` (`stats-14`). Remove the levels and rows that left (segments, b own / shared, `seg_rate`).
2. The Antarctic coupling by Pablo's rule (D-IF-10: the largest coupling at which the list allows the observed Mw ≥ 6 since 1964 on the 5 % tail) on `stats-13`'s Antarctic plane (new class and surface, 1.76 ×). Report the value; use it.
2b. Build the Antarctic source on `stats-13/antarctic_plane_edges.csv` (the plane of D-CLS-14, 116 012 km²); DATA's `data-09` still holds the old 30° plane and is not rerun (orchestrator, 6 Dec). STATS_09's arithmetic gives coupling 0.072 by the rule; the source rate stays where it was (N(≥ 6) about 0.075 per year); check and use it.
2c. The rows `hg` and `mags` of `if-06` are not in D-IF-16: say what they are and whether they belong in the list; keep them if they are catalogue or magnitude variants of the old tornado, with a line of reason.
3. Build `runs/interface/if-07` on `stats-13`, with the usual checks (weights, moment checks, unique ids, OpenQuake parse check). Against `if-06`: the margin branches, the Antarctic lists, `master_own` against the trial.

**Report:** below this brief. Last chat line: "Report written to `orchestration/IF.md`."

## Report IF_13 (6 Dec)

### Done
**1. Settings.**
- **`config/model.yaml`, interface block.**
  - Tree (D-IF-03): the full margin alone; rate model seismic / moment-constrained 0.5 / 0.5 at coupling 0.8; (a, b) percentiles 0.185 / 0.63 / 0.185 under the seismic model; Strasser / Allen–Hayes 0.5 / 0.5. Four branches, eight files.
  - Tornado (D-IF-16): the 26 rows, plus the catalogue rows `band20` (`stats-15`) and `mags` (2c below). 28 rows in all.
  - `master_own` is built from the master-unit table of `stats-13` (`master1`–`master6`), no longer from `trials/master_segments/`.
  - Removed: the geometry level (seven segments), b per segment (`b_shared`, `b_margin`) and `seg_rate`.
- **`config/interface.yaml`.**
  - `if-07` on `stats-13`.
  - The catalogue rows, each with its STATS run: `nll` `stats-14`, `band20` `stats-15`, `mags` `stats-11`.
  - Units: the margin and the six master units.
  - The Antarctic rule: Mw 6, since 1964, 5 % tail, three decimals.
- **Code.**
  - `src/psha9/interface/build.py`:
    - `geometry`: the master surfaces;
    - `coupling`: Pablo's rule;
    - `sources`: the Antarctic lists scaled to it;
    - `tree` and `tornado`;
    - `checks`: a fit check for lists that STATS gives no moment rate, i.e. the master units.
  - `figs.py`: the master units in place of the segments; same figures, same design.
  - `mfd.py`: the b-option refits removed (no level left).
  - Test `test_antarctic_coupling_by_the_rule` added (it reproduces 0.119 on the `stats-11` numbers). 6 interface tests pass.

**2. Antarctic coupling by Pablo's rule** (D-IF-10) on `stats-13`: **0.072** (0.0718 exactly).

| | value |
|---|---|
| surface of the plane (STATS) | 116 012 km² (D-CLS-14) |
| b (seg1's, D-IF-10) | 0.844 |
| N(≥ 6) of the STATS list at coupling 0.5 | 0.525 per year |
| expected Mw ≥ 6 since 1964 at 0.5 | 33.0 |
| observed in the class since 1964 | 2 events, 1.03 weighted: 2024-11-08 Mw 6.3 (0.97), 1972-02-09 Mw 6.0 (0.07) → one event |
| Poisson mean that leaves one event on the 5 % tail | 4.744 |
| coupling | 0.5 × 4.744 / 33.0 = 0.0718 → **0.072**; P(N ≤ 1) at 0.072 = 0.0495 |
| N(≥ 6) of the Antarctic list in `if-07` | 0.0757 per year (with 0.12 on the old plane: 0.0760) |

- The rule fixes the rate, not the coupling. On a plane 1.76 times larger the coupling falls from 0.12 to 0.072 and the rate of Mw ≥ 6 stays where it was.
- Only b changes the shape: seg1's b is now 0.844 against 0.861. Against `if-06` × 0.24 (0.12), N(≥ 5) is −4 % and N(≥ 8) +7 %, and the moment +5 %.
- Had the 1972 event counted as a whole event (two events), the tail mean would be 6.30 and the coupling 0.095. With the weights the count is 1.03, i.e. one event.

**2b. The Antarctic source** is built on `stats-13/antarctic_plane_edges.csv`, the plane of D-CLS-14 (from 46.2° S, dip 15°, 5–50 km).
- **One finding.** Its deeper edges fold back on themselves where the trench bends, at 48.2–49.7° S. Offsetting a curved trench by up to 170 km down-dip makes the edge turn south for a short stretch:
  - edges at 33, 39, 44 and 50 km turn back by up to 0.02°, 0.05°, 0.09° and 0.13° of latitude;
  - the southward stretch is 2, 8, 16 and 27 km long.
  - The old 30° plane (78 km wide) has no fold.
- **Surfaces.**
  - STATS counts the plane with its folds: 116 012 km².
  - IF reads each edge sorted by latitude, as it read DATA's plane. That takes the folds out: 114 266 km² (with the folds cut back instead, 114 283).
- **Effect.** The difference (1.5 %) goes only into the stated coupling (0.073 on the surface without folds). The Antarctic rate is set by the rule and does not move.
- `trials/antarctic_plane_if07/folds.py`, `folds.png`, `folds.csv` (trial, not used).

**2c. `hg` and `mags`.** They are not `if-06` files. They were HAZ's trial rows in `haz-07`, cut from `if-05` files in `trials/tornado_rows/` (HAZ.md, Report HAZ_02, the `haz-07` section).
- **`mags`: kept**, as the catalogue row `mags` (`stats-11`). It is a magnitude variant: 1575 at Mw 9.0 and 1751 at Mw 8.5 (D-CAT-26) against the values before.
  - Since `cat-27` holds the new values, the row now carries the old ones (`cat-23`).
  - `stats-11`'s margin differs from `stats-13`'s only by these two events (N(≥ 5) within 0.04 %).
  - Pablo asked for it on 3 Dec: "one tornado row is the magnitudes of this modification, with our old table" (HAZ.md, Report HAZ_02); and on the catalogue, "Correct both" (Q13).
- **`hg`: not built; a question for Pablo (Question 1).**
  - It is a completeness-table variant (the Hakimhashemi–Grünthal years: 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step), not a catalogue or magnitude variant.
  - Pablo asked for it on 3 Dec: "The other row, is to stick faithfully to HG2012 results in the historical period" (HAZ.md, Report HAZ_02). D-IF-16 (6 Dec) does not list it, and no reason is written.
  - It moves the margin's N(≥ 7), N(≥ 8) and N(≥ 8.5) by +0.8, +1.2 and +1.4 %. In `haz-07`, `mags` and `hg` moved the hazard by +0.1 to +0.4 % (HAZ.md: "nothing").
  - D-STA-03 keeps Hakimhashemi–Grünthal as a check written in every STATS run (`historical_checks.csv`).
  - Building it needs a fit on that table, which STATS does not make.

**3. `runs/interface/if-07`** (build 19 s, parse check 3 min).
- **Files:** 26 branch files × 3 scaling relations = 78 files, 171 sources; 4 branches in the tree.
- **Weights:** the tree adds to 1 (0.0925 / 0.315 / 0.0925 / 0.5 × Strasser / Allen–Hayes 0.5 / 0.5).
- **Moment:** 42 checks, the largest difference 7.6e-5.
- **Fit check:** 19 seismic lists against their STATS N(≥ 5, 7, 8), within 0.13 %.
- **Ids:** no source id is used twice.
- **OpenQuake parse:** 50 sources of the margin job, 7 of the master job; |dN5| ≤ 4e-9, |dN8| ≤ 2.2e-6, top magnitudes equal.

Against `if-06`:
- **Margin branches** (interface N(≥ 8), `if-07` / `if-06`; `trials/base_update/compare_if_margin.csv`):

  | branch | ratio |
  |---|---|
  | seismic, 5th percentile | 1.001 |
  | seismic, fit | 1.010 |
  | seismic, 95th percentile | 1.020 |
  | moment-constrained, coupling 0.8 | 1.008 |
  | all other rows | 1.008–1.024 |

  - b 0.959 → 0.957; N(≥ 5) within 0.4 %.
  - The moment-constrained margin: characteristic earthquake one every 614 yr (was 596). Record: Mw ≥ 7.5 since 1830, 32.3 observed against 27.6 expected; Mw ≥ 8.5 since 1550, 8.3 against 6.8 (was 31.8 / 27.4 and 7.7 / 6.8).
- **Rows.** Left: `seg`, `seg_geo08`, `b_shared`, `b_margin`. Come in: `master_own`, `band20`, `mags`. 26 shared.
- **Antarctic list** (`compare_if_antarctic.csv`):

  | | N(≥ 5) | N(≥ 7) | N(≥ 8) | moment, N m/yr |
  |---|---|---|---|---|
  | `if-06`, coupling 0.5 | 2.30 | 0.0431 | 0.0042 | 1.80e19 |
  | `if-06` × 0.24 (coupling 0.12) | 0.553 | 0.0104 | 0.0010 | 4.33e18 |
  | `if-07`, 0.072 on the new plane | 0.529 | 0.0107 | 0.0011 | 4.56e18 |

- **`master_own` against the trial** (`compare_if_master.csv`):
  - 29.9–25.5, 25.5–23.3, 23.3–19.1 and 19.1–15.5° S are identical (b, Mmax, N(≥ 5), N(≥ 8)).
  - 45.55–37° S: b 0.883 → 0.864, N(≥ 8) +14 % (1575 at Mw 9.0).
  - 37–29.9° S: N(≥ 8) −2 % (1751 at Mw 8.5).
  - Surfaces: four identical to the trial's; the two split at 25.5° S within 0.2 % (the trial cut the joined surface along the parallel, `if-07` cuts the margin's edges there).
  - Mmax 9.7, 9.2, 8.8, 8.4, 9.1, 9.2 (south to north), as STATS.

### Outputs (run ids, paths)
- `runs/interface/if-07`:
  - `nrml/` (78 files, `branches.json`, `tree.json`, `tornado.json`, `source_lt_interface.xml`);
  - `tables/` (`rates`, `moment_check`, `fit_check`, `area_check`, `closure`, `record`, `upper_end`, `areas`, `antarctic_coupling`, `oqcheck`);
  - `figs/`, `oqcheck/`.
  - Logs `runs/interface/if-07.log`, `if-07_oqcheck.log`.
- Settings: `config/model.yaml` (interface block), `config/interface.yaml`.
- Code: `src/psha9/interface/build.py`, `figs.py`, `mfd.py`; `tests/test_interface.py`.
- Trial, not used:
  - `trials/base_update/compare_if.py` → `compare_if_margin.csv`, `compare_if_antarctic.csv`, `compare_if_master.csv`, `compare_if.log`;
  - `trials/antarctic_plane_if07/folds.py` → `folds.png`, `folds.csv`, `folds_surface.csv`.

### Figures to look at
- `runs/interface/if-07/figs/geometry.png` against `if-06`'s: the master units with their limit lines (25.5° S along the parallel) and the new Antarctic plane from 46.2° S.
- `runs/interface/if-07/figs/mfds.png`: the margin (fit, (a, b) range, rate branches) and each master unit's own fit over its record.
- `runs/interface/if-07/figs/n8_branches.png`: N(≥ 8) by factor, the catalogue rows included.
- `trials/antarctic_plane_if07/folds.png`: the folds of the Antarctic plane's deeper edges at 48.2–49.7° S.

### Decisions with Pablo (in his words)
- None new. The brief carries D-IF-03, D-IF-10 and D-IF-16. On `mags` and `hg`, Pablo, 3 Dec: "one tornado row is the magnitudes of this modification, with our old table. The other row, is to stick faithfully to HG2012 results in the historical period" (HAZ.md, Report HAZ_02).

### Defaults taken
- **The Antarctic plane and list are the same in every branch and row**, from `stats-13`. `if-06` took them from each catalogue row's own STATS run. So a catalogue row now changes only the margin.
- **The Antarctic coupling** is given to three decimals (0.072, the brief's number). The observed count is the weighted count rounded to an event (1.03 → 1).
- **The Antarctic edges are read sorted by latitude**, as DATA's plane was. On the new plane this takes the folds out (114 266 km² against STATS's 116 012).
- **`mags`** reads `stats-11`, the previous base; its Antarctic list is `stats-13`'s.
- **`master_own` surfaces** are cut from the margin's edges at DATA's limit lines and along the 25.5° S parallel, as the trial cut.
- **Branch ids keep their old pattern** (with `own`), so the branches kept from `if-06` have the same ids.
- **`hg`** is not built until Pablo answers Question 1 (2c).
- **Check figures:** the segment panels are replaced by the master units; nothing else changed.

### Questions for Pablo
1. **The `hg` row** (completeness of the historical period by Hakimhashemi–Grünthal: 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step). **Answered 6 Dec: built (Addendum to IF_13 below).**
   - You asked for it on 3 Dec; D-IF-16 left it out without a reason.
   - It moves the margin's N(≥ 7–8.5) by +0.8 to +1.4 %. In `haz-07` the hazard moved by +0.1 to +0.4 %.
   - Recommendation: leave it out and cite the `haz-07` size in the paper. If you want it in the final tornado, STATS fits the margin on that table (a short run) and IF adds the row.

The Antarctic folds change only the stated coupling (0.072 against 0.073), not a rate, so they are not a question.

### Requests for other sessions
- **Orchestrator.**
  - D-IF-10: the coupling 0.072 by the rule on the plane of D-CLS-14 (`stats-13`; N(≥ 6) 0.076 per year, as under 0.12 on the old plane).
  - D-IF-12: `if-07` built.
  - D-IF-16 and D-LT-09: the rows `band20` and `mags` added; `hg` waits for Question 1.
  - STATUS: `if-07` is the interface source run.
- **HAZ.**
  - `if-07` for the next runs: `tree.json` with 4 branches, `tornado.json` with 28 rows.
  - `master_own` is now built by code; `band20` and `mags` are new.
  - Every file changed (the Antarctic list), so every interface job is new.
- **DATA / CAT.**
  - The plane builder (`data_processing.build.plane`) folds the deeper edges of the 15° Antarctic plane at the trench bend of 48.2–49.7° S (`trials/antarctic_plane_if07/folds.png`).
  - At the next DATA or CAT run, consider cutting the folds when the plane is built. STATS's surface then becomes about 114 300 km².
  - The classification uses the plane's footprint, which `buffer(0)` cleans; not checked here.

### Learnings (proposed lines)
- A plane built by offsetting a curved trench a fixed distance down-dip folds at concave bends once it is wide: the 15° plane (174 km) does, the 30° plane (78 km) did not. Check that each edge keeps its direction.
- Under a rule that fixes the rate from the record (D-IF-10), a plane's surface only sets the stated coupling, not the source's rate.

### Left to do
- Nothing for this brief. State saved on 6 Dec: `if-07` is built and checked; no job of this session is running (the IS and CR builds running now are theirs); nothing is committed (Pablo commits).
- **Open outside this session:**
  - the hazard runs on `if-07` (HAZ);
  - the folds of the Antarctic plane, at the next DATA or CAT run (request above);
  - the co-authors' view on `master_own`;
  - the in-slab at Huasco and Fray Jorge (Q-92).

## Report METHODS_02 (6 Dec): the interface method note

**Written:** `docs/methods/INTERFACE.md` (new), in the format of the brief.
- Method: geometry, the seismic fits of `stats-13`, the moment-constrained model, the (a, b) branches, Mmax and lists, scaling and rupture placement, the Antarctic plane and its coupling rule, sources and files, the tree, the 28 tornado rows and why each, and `master_own`.
- Flags; 27 rules; tried and not used (pointers to `TRIED_AND_DROPPED.md`); an empty review section.
- `INTERFACE_SEGMENTATION.md` is kept as the record of the segmentation, linked both ways.

**Flags found** (details in the note, section 2):
1. D-IF-01 says the Gaussian is cut at ± 2σ; D-IF-13 and the code cut it at −2σ / +0.5σ.
2. D-IF-10 and D-IF-12 still describe the old Antarctic plane: dip 30°, 66 065 km², coupling 0.12, lists × 0.24. `if-07` uses the D-CLS-14 plane, 0.072 and × 0.144.
3. The Antarctic plane's deeper edges fold at 48.2–49.7° S: STATS 116 012 km² against IF 114 266 km².
4. D-IF-04 says the sources start at Mw 5.5; the files start at 5.0 (D-HAZ-03).
5. The margin's source surface (532 944 km²) and the budget's surface (538 743 km²) differ by 1.1 %.
6. D-IF-16 lists 26 rows, `if-07` has 28; `hg` is in neither (IF_13, Question 1).
7. The Antarctic b is still seg1's, from a unit no source uses.
8. Numbers not reproduced: D-IF-07 (the seg1 ratios), D-IF-13 (the `if-04` record check), D-STA-17 (0.70 → 0.711).
9. allen_hayes_2017, leonard_2014, thingbaijam, kagan_2010 and ucerf2_2007 have no row in `docs/REFERENCES.md`.

**A correction to Report IF_13.**
- The line "the mags row stays as the measure of the change" is HAZ's wording, not Pablo's. Pablo asked for both rows on 3 Dec: "one tornado row is the magnitudes of this modification, with our old table. The other row, is to stick faithfully to HG2012 results in the historical period".
- So `hg` is a question for him, not a default: IF_13 now has Question 1, and its 2c, Decisions and Requests are corrected.
- The size of both rows in `haz-07` was +0.1 to +0.4 % of the hazard.

**Requests for other sessions.** Orchestrator: the wording of D-IF-01, D-IF-04, D-IF-07, D-IF-10, D-IF-12, D-IF-13 and D-IF-16 as in the flags; the five missing REFERENCES rows.

## Addendum to IF_13 (6 Dec): the `hg` row, `stats-16` and `if-08`

**Pablo, 6 Dec** (answering Question 1): "leave th HG for the tornado, but the method was still used for other boundaries right? for the main tree".

**Done.**
- **`stats-16`** on `cat-27` (overlay `config/stats_hg.yaml`, 9 min): the historical steps of Hakimhashemi–Grünthal, as Pablo chose them on 3 Dec. These are 7.0 from 1904, 7.5 from 1834 and 8.0 from 1730, with no 8.5 step (too few events above 8.5 for the method, hakimhashemi_2012 Table 1, p. 2539). The instrumental tables are those of `stats-13`.
  - Margin: b 0.957 → 0.958; N(≥ 5) −0.03 %, N(≥ 7) −0.4 %, N(≥ 8) −0.5 %.
  - Why so small: without the 1550 step the margin loses its events before 1730 (1513, 1575, 1604), but it counts Mw 8.0–8.4 from 1730 instead of 1830.
  - Largest moves: master1 N(≥ 8) −11 % (1575 out), master6 −8 % (1513, 1604 out), master2 +2 %; all inside the spread.
  - The margin passes the large-event checks (Mw ≥ 8: 11.5 expected, 14.3 observed).
  - In-slab and crustal units are unchanged.
- **`if-08`** = `if-07` plus the row `hg` (level "completeness", against the reference), read from `stats-16` as the catalogue rows are.
  - The 78 files of `if-07` are byte-identical in `if-08`; 3 files are new.
  - 30 rows in `tornado.json` (the reference and 29).
  - Checks: 44 moment checks within 7.6 × 10⁻⁵, 20 lists within 0.13 % of STATS, ids unique, OpenQuake parse check passed.
- **Settings:** `config/interface.yaml` (run `if-08`; `catalogues.hg` with its level), `config/model.yaml` (`tornado.catalogue` with `hg`), `interface/build.py:tornado` (a row's level from the settings).
- **Notes updated:** `docs/methods/INTERFACE.md` (now on `if-08`, 29 rows) and `docs/methods/STATS.md` (`stats-16`).

**The answer to the second part.** No: Hakimhashemi–Grünthal never set a boundary of the tree. D-STA-03 runs it as a check only (Pablo, 20 Nov: "Yes, check only").
- **Instrumental steps** come from Mc(t) (b-stability and KS).
- **Historical steps** come from the automatic rule (5-year blocks against the instrumental line, BIC), read as 7.0 from 1905, 7.5 from 1830 and 8.5 from 1550.
- **Where Hakimhashemi–Grünthal agrees:** at 7.0 (1904 against 1905) and at 7.5 (1834 against 1830). At 7.5 it is the reason 1830 was kept over the automatic rule's 1845, which would have left out 1833 and 1835.
- **Where the tree and the `hg` row differ:** at the top.
  - The tree has no 8.0 step: Mw 8.0–8.4 is complete from 1830, and Mw ≥ 8.5 from 1550, the start of the historical record.
  - `hg` puts 8.0 at 1730 and has no 8.5 step.

**Requests for other sessions.**
- HAZ: `if-08` is the interface run (`config/hazard.yaml` still names `if-06`).
- Orchestrator: D-IF-16 and D-LT-09 with `band20`, `mags` and `hg` (29 rows); D-IF-12 `if-08`.
