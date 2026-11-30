# IS session

## Brief IS_01 (27 Nov): in-slab sources, end to end

**Goal:** the in-slab family of psha_chile9: the smoothed rate pattern, the depth model with its calibrated kernel, one point source per cell plus the Jujuy nest, as OpenQuake source files with their tree and tornado branches, built by code from the final base. One session, end to end; save state when the context runs short.

**Read first:**
- `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (In-slab, D-ORC-05, D-STA-08 to D-STA-13, Logic tree, Hazard runs); `orchestration/QUESTIONS.md` (IS: Q-57, Q-58); `docs/PORTING_MAP.md` rows N1–N3; `docs/methods/STATS.md` (nodal planes, depth model, "Final run").
- psha_chile8 (read-only): `model/inslab/` (`is_smooth.py`, `build.py`, `is_decl_rates.py`, `is_tornado.py`, `oqcheck.py`, `figs.py`, `figs_s2.py`), `REPORT_S2.md`, project reports `REPORT_C14_inslab_depth.md`, `REPORT_C15_inslab_depth_options.md`, and its last sources `model/inslab/nrml/2026-11-18i/`.
- Inputs (final, closed): `runs/data/data-09` (in-slab area and 0.1° grid), `runs/catalog/cat-23` and the declustered catalogues of `runs/stats/stats-11`; `stats-11`: `fits.csv`, `fits_declustered.csv` (nearest neighbour), `fits_pad.csv`, `npd.csv`, `depth_cells.csv`, `depth_fractions.csv`. Tornado row of the catalogue: `cat-25` / `stats-12`.

**Rules to build (all decided; DECISIONS has the detail):**
- Pattern: adaptive kernel (Helmstetter et al. 2007), n per class from the CSEP S-test (training before 2010, test after), bandwidth at least 5 km; shallow and intermediate each smoothed over all in-slab cells, scaled to their own fit and added; the nest its own region and source. Pattern events enter as rates w / (t_end − T_c(m)) with the full completeness table, historical steps included (D-IS-03).
- Rates: Mmax and b per sub-class from STATS; full / declustered 0.5 / 0.5; three (a, b) branches 0.185 / 0.63 / 0.185 from the whole-sequences columns (`nb_` and `poisson_` are tornado rows).
- Depth: zone from the Slab2 top to top + 0.439 × thickness, three equal slices, hypocentre the median of the slice. The slice weights of `stats-11` use a fixed 25-neighbour kernel: here they are smoothed again with the calibrated pattern kernel, inside this stage (D-IS-04; STATS is not rerun). Tornado rows: one layer; lower zone limit 0.65 × thickness (to build here); Allen–Hayes scaling; declustered rates.
- Sources: one point source per cell, MFD the sum of shallow and intermediate from Mw 5.5 (5.0 in the final run), bin lists as D-STA-11; nodal planes by the cell's sub-class (`npd.csv`); Strasser intraslab scaling; a cell is dropped below 1e-8 of the branch total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5.

**Tasks:**
1. Port the psha_chile8 in-slab code into `src/psha9/inslab/`, settings in `config/inslab.yaml`, options in `config/model.yaml` (add the in-slab block only).
2. Run `runs/inslab/is-01`: calibration, patterns, depth weights, sources, NRML, the OpenQuake parse check; a rate check (the summed sources against the fits per sub-class and completeness period).
3. Compare with psha_chile8 `nrml/2026-11-18i/` by eye (patterns, summed MFDs, depth weights); say which differences come from the catalogue, the fits, the area to 15.5° S or the depth model.
4. Check figures in `runs/inslab/is-01/figs/` from the psha_chile8 check-figure code as it is (paths only; no new designs).
5. The NonLinLoc row: the same build from `cat-25` / `stats-12` (its depth fraction is 0.454), as a tornado variant.
6. Publish: `tree.json` and `tornado.json`, each branch set adding up to 1; a short note for HAZ.

**Two questions for Pablo, each with one figure, a small table and your recommendation, after `is-01` exists:**
1. Q-57: does the chosen n stand with other training / test splits, without the floor n ≥ 5?
2. Q-58: a large historical event in the pattern without it dominating a cell: the pattern with and without the historical events, and the share of the largest single event in the in-slab rate at each city.
Everything else is a default, listed under "Defaults taken": how many cells are dropped and where; the grid's southern reach; the kernel reused for the crustal patterns is CR's matter, not yours.

**Out of scope:** DATA, CAT, STATS (closed; an upstream need is written under Requests as a tornado row or a limitation); hazard runs beyond the parse check; paper figures.

**Time:** the port about an hour or two; the calibration is the long step (psha_chile8: minutes to tens of minutes): say before it how long.

**Report:** below this brief, with the headings of CLAUDE.md; decisions written when Pablo makes them. Last chat line: "Report written to `orchestration/IS.md`."

## Report IS_01 (27 Nov)

### Done
- Port of the psha_chile8 in-slab code to `src/psha9/inslab/`: `common.py` (runs, events, fits, lists, planes), `smooth.py` (Helmstetter kernel, S-test; from `is_smooth.py`), `build.py` (calibration, patterns, depth, sources, manifests; from `build.py`, `is_decl_rates.py`, `is_tornado.py`), `oqcheck.py` (parse check), `figs.py` (from `figs_s2.py` with the pieces of `figs.py` it uses; paths only), `compare.py`. Settings `config/inslab.yaml`; options `config/model.yaml` (block `inslab`). Tests `tests/test_inslab.py` (bin lists hold the fit, (a, b) branches bracket it, tree and row weights sum to 1): 3 pass.
- `runs/inslab/is-01` (about 10 min): calibration, patterns, depth weights, 22 branches (44 NRML files, 454 MB), parse check, rate check, check figures, comparison with psha_chile8.
- Calibration (nearest-neighbour pattern, split 2010): the first maximum from n ≥ 5 is n = 5 for every sub-class, the family and every declustering option; without the floor the maximum is n = 3 (nest 1). The chosen n stands on the floor: Q-57.
- Depth weights smoothed again with the calibrated kernel (family n = 5 against the fixed 25 neighbours of `stats-11`): slice weights change by a median 0.00 (5–95 % −0.09 to +0.08), hypocentres by under 2.5 km at 5–95 %; zone limits unchanged (fraction 0.4387, one layer 0.2193; NonLinLoc 0.4543 / 0.2358) (`tables/depth_vs_stats.csv`).
- Rate check: the summed sources equal the fits per sub-class at Mw 5, 6, 7 to the fourth decimal (shallow 8.777 / 0.634 / 0.0448, intermediate 25.50 / 1.696 / 0.110, nest 3.460 / 0.212 / 0.0093 per yr); `mfd_sources.png` shows them over the catalogue per completeness period. No cell is dropped in any branch (none below 1e-8 of the branch total).
- Parse check (OpenQuake converter): 44 files, rates within 2e-7 of the build table, hypocentre weights all summing to 1, no hypocentre outside its zone, first magnitude 5.0 (`tables/oqcheck.csv`).
- Against psha_chile8 `nrml/2026-11-18i` (nearest-neighbour, tapered, ML): N(≥ 5.5) shallow 2.36 against 2.44, intermediate 6.58 against 6.26, nest 0.86 against 0.85; b within 0.04; Mmax unchanged. Patterns correlate 0.99 (shallow, intermediate, log rates on common cells); the nest 0.44. Cells 17 890 against 13 847: the grid now reaches 15.5° S (psha_chile8 17.2° S), 8 % of the shallow and 7 % of the intermediate pattern lie north of 17° S. Depth: zone bottom 3.4 km and hypocentres 1.6–2.9 km shallower (the STATS depth model of 20–22 Nov), slice weights unchanged in median. Differences: rates and b from the catalogue and the fits (`cat-23`, `stats-11`); the cells north of 17.2° S from the area; the depth from the depth model; the nest pattern from its events (`tables/compare_psha8.csv`, `compare_psha8_depth.csv`).
- NonLinLoc row (`cat-25` / `stats-12`): same build, own calibration (n = 5 everywhere), depth fraction 0.454; N(≥ 5) shallow 8.99 (+2.4 %), intermediate 25.51, nest 3.46.
- Published: `nrml/tree.json` (six paths), `nrml/tornado.json` (17 rows), `nrml/branches.json`, `nrml/source_lt_inslab.xml`, note for HAZ `nrml/README.md`.

### Outputs (run ids, paths)
- `runs/inslab/is-03/`: the model run. is-02 plus three tornado rows, the window declusterings as rate conventions (`rates_gk`, `rates_gk_gruenthal`, `rates_gk_uhrhammer`, D-IS-09 as D-IF-08; fits from `stats-11/fits_declustered.csv`, pattern at the reference): 25 branches, 50 files, 20 tornado rows. Every is-02 branch is identical (rates to the last digit); parse check 50 files within 1.5e-7. N(≥ 5.5) shallow / intermediate / nest: full 2.36 / 6.58 / 0.86, nearest neighbour 2.04 / 6.38 / 0.80, Gardner–Knopoff 1.80 / 5.04 / 0.38, Grünthal 1.70 / 4.59 / 0.30, Uhrhammer 1.91 / 5.92 / 0.73 (b of the nest 0.63–1.05 under the windows, 1.21 full). Logs `runs/inslab/is-03*.log`; note for HAZ `is-03/nrml/README.md`.
- `runs/inslab/is-02/`: the n = 3 build (Q-57), superseded by is-03; same layout, checks and figures as `is-01`, which stays as the n = 5 build. Logs `runs/inslab/is-02*.log`. is-02 against is-01: rates, depth zone and the parse check unchanged; the pattern correlates 0.97–0.99 with psha_chile8 (nest 0.45); slice weights change by a median < 0.01.
- `runs/inslab/is-01/` (`run.yaml`, `tables/`, `nrml/`, `figs/`); logs `runs/inslab/is-01.log`, `is-01_oqcheck.log`, `is-01_figs.log`, `is-01_compare.log`.
- Trials (trial, not used): `trials/inslab_q57/` (Q-57), `trials/inslab_q58/` (Q-58).

### Figures to look at
- `runs/inslab/is-03/figs/` (the same as is-02). `runs/inslab/is-02/figs/pattern_nn.png` (and `_gk*`) against psha_chile8 `model/inslab/figs/2026-11-18/pattern_nn.png`.
- `runs/inslab/is-02/figs/mfd_sources.png`, `sections_sources.png`, `kernel_loglik.png` against the same psha_chile8 figures.
- Q-57: `trials/inslab_q57/q57_1905_splits.png`, `q57_fields.png`; Q-58: `trials/inslab_q58/q58_pattern.png`.

### Decisions with Pablo (in his words)
- Q-57, kernel n: "Try n=4. And then show me the resulting spatial fields before deciding"; "Can you try now, as a check, with the GK declustered catalog??"; "Can we use only windows after 1905? Show me the results with this, both for GK and NN"; then "ok, lets do n=3." n = 3 for every sub-class and pattern (`calibration.n_fixed`), the historical steps of D-IS-03 kept (from 1905 changes the fields by < 0.3 %). Evidence in `trials/inslab_q57/` (trial, not used): the family maximum is n = 3 in 3 of 4 splits (nearest neighbour; 4 in 2010) and 4 of 4 (Gardner–Knopoff); n = 3 against n = 5 changes cell rates by 0.77–1.17 (5–95 %), rates within 100 km of the cities by ≤ 3 %. Rebuilt as `is-02`.
- Tornado check: "Yeah, at the three right rows for the tornado." The Gardner–Knopoff, Grünthal and Uhrhammer fits are added as rate-convention rows (D-IS-09: as the interface, whose D-IF-08 takes the four algorithms as rows); the pattern rows stay. Aspect ratio stays without a row (no decision asks for one). Built as `is-03`.
- Q-58, historical events in the pattern: "Keep them". On `is-02` (n = 3): the largest single event takes at most 16 % of the in-slab N(≥ 5) within 100 km of a city (Pucón; Concepción 10 %, against 79 % in psha_chile6), the cities north of Concepción at most 5 %; without the events before 1964 the city rates change by ≤ 9 % (Puerto Montt). An event counts as one per year of its completeness window, so a large historical event weighs little in the map; its magnitude enters through the fit. Evidence `trials/inslab_q58/` (trial, not used).

### Defaults taken
- Source lists from Mw 5.0 (final run); the tornado jobs read them from 5.5 with `minimum_magnitude` (note for HAZ).
- The depth weights use the family n of the reference pattern (one depth model for shallow and intermediate).
- Pattern tornado rows for the three window declusterings (as CR), rates full; their rate rows (is-03) keep the nearest-neighbour pattern, so each row moves one thing.
- The uncertainty rows `unc_nb`, `unc_poisson` are (a, b) sets of three branches measured against `ab_set` (the set of whole sequences).
- Nodal planes: both types of each sub-class with their weights (D-IS-07), shallow where the slab top ≤ 50 km.
- No cell dropped: nothing falls below 1e-8 of a branch total; the grid reaches 15.5° S as `data-09`.
- Figures: pituPLOTS from `/data/PyCharmProjects/pituPLOTS/src` (not in the `psha9` environment), the palette of `psha9.common.plots`, the gray basemap and Nazca trench of `data/raw`; the map frame moved north from 17° S to 15° S to show the new grid.
- `run.yaml` of is-01 holds the settings at the start of its build (the `figs` block was added after); is-02's is complete.
- `kernel_loglik.png` circles the n used (n_fixed) and drops the shading of n < n_min when n is fixed; otherwise as psha_chile8.

### Questions for Pablo
None: Q-57 and Q-58 settled (above).

### Requests for other sessions
- HAZ: in-slab sources `runs/inslab/is-03/nrml/` (`tree.json`, `tornado.json`, README with the job settings; tornado jobs at Mw 5.5 by `minimum_magnitude`).
- CR: the in-slab calibration on four splits and two declusterings puts n below the floor of 5 (Q-57); the same check may matter for the crustal kernel (CR's matter).

### Learnings
- The S-test on the in-slab events prefers n = 2–4 on every split and declustering; a floor of 5 decided n, not the data.
- Rate-weighted smoothing (one event per year of its completeness window) keeps any single large event from dominating a city's rate.

### Left to do
- Nothing for this brief. The hazard parse check beyond the OpenQuake converter (a one-site job) is HAZ's.
