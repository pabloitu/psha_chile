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

## Check (30 Nov): in-slab at Concepción against psha_chile8

Asked by HAZ: is-03 reference gives PGA 475 yr 0.339 g at Concepción (-73.0503, -36.8269), psha_chile8 0.433 g (-21 %), same GMMs, Mmin 5.5. Compared `runs/inslab/is-03/nrml/is_slab_ref.xml` with `psha_chile8/model/inslab/nrml/2026-11-18i/is_slab_nn_taper_ml_l3.xml` (both full rates, NN pattern, tapered, ML (a, b)). Scripts in the scratchpad, nothing rebuilt.

### Done
- Rate of Mw ≥ 5.5 per year, is-03 against psha_chile8:

  | Within | Shallow | Intermediate | Total (NRML) |
  |---|---|---|---|
  | 100 km | 0.046 / 0.060 (0.76) | 0.010 / 0.017 (0.60) | 0.056 / 0.078 (0.73) |
  | 200 km | 0.128 / 0.197 (0.65) | 0.084 / 0.093 (0.91) | 0.212 / 0.290 (0.73) |

- The fits do not explain it: N5.5 for the whole margin is 2.36 / 2.44 (shallow) and 6.58 / 6.26 (intermediate), within −3 % and +5 %. Spreading over the larger grid (is-03 goes north to 15.5° S, 8 % of the shallow pattern north of 17° S) takes about 8 % off.
- The pattern share near Concepción drops: 0.019 against 0.025 (shallow, 100 km) and 0.054 against 0.081 (shallow, 200 km). The input behind this is the catalogue. The in-slab weight of Mw ≥ 5, 1964 on, within 100 km is 19.0 in cat-23 against 22.7 in psha_chile8 17g; within 200 km it is 66.9 against 84.1. Over the whole domain it is 2765 against 2820 (−2 %). The deep events near Concepción that psha_chile8 had as in-slab are gone in cat-23. Their new depths put them on the interface, or their new Mw is below 5:
  - 2015-06-20, Mw 6.4 and Mw 5.4: depth 72 and 63 km in psha8, 17 and 11 km in cat-23, now interface.
  - 2013-09-29, Mw 5.3 and Mw 5.6: depth 54 and 45 km, now 14 and 16 km.
  - 2005-08-17: Mw 5.5 → 4.6. 2005-11-23: Mw 5.2 → 4.9. 2010-05-08: Mw 5.0 → 4.5.
  - 1969-09-16, Mw 5.1 at 55 km: now 0.98 interface.
- The n = 3 pattern and the depth model do not explain it. The NN pattern correlates 0.99 with psha8 (log). The rate-weighted hypocentre depth within 100 km is 44 km in is-03 and 47 km in psha8 (median 40 against 44 km). That is slightly shallower, which raises the hazard rather than lowering it.
- In one line: the catalogue (cat-23 depths and Mw) explains the −21 % at Concepción. A few deep events near the city that psha8 counted as in-slab are now shallow interface events or below Mw 5. This is not an error in is-03.

### Outputs (run ids, paths)
- None (no run). Scripts: `/tmp/claude-1000/-data-PyCharmProjects-psha-chile/2a23c56d-c476-4751-a716-6134fbacecc0/scratchpad/conc.py`, `ev.py`, `ev2.py`.

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None.

### Defaults taken
- psha8 reference taken as `nn_taper_ml_l3` (its tornado reference). For the per-slice split, the psha8 pattern is taken from `tables/pattern_2026-11-18.csv`.

### Questions for Pablo
- None.

### Requests for other sessions
- HAZ: none. The difference is the catalogue, so the HAZ note can say "cat-23 relocations near Concepción (2013, 2015 events now interface)".

### Learnings
- A city-level in-slab change between model versions can come from a handful of relocated events (deep → interface), even when the margin-wide rates agree within 5 %.

### Left to do
- Nothing.

## Brief IS_02 (1 Dec): test the four spatial patterns against later events

**Kind:** trial, quick. No source run changes; everything in `trials/inslab_pattern_test/`. Pablo decides the pattern level of the tree from its table, with the orchestrator.

**Why:** rates now come from the full catalogue in every family (D-STA-07, 1 Dec); declustering acts on the spatial pattern only. The tree can carry one pattern or several (nearest neighbour, Gardner–Knopoff, Grünthal, Uhrhammer). In the tornado only Calama passes 10 % (Gardner–Knopoff −13.7 %, Grünthal −17.5 %, Uhrhammer −5.0 % against nearest neighbour). The question: do later events tell the four patterns apart?

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (D-IS-01 to D-IS-03, D-STA-07, D-STA-13); this file's Report IS_01 (the calibration and `trials/inslab_q57/`).

**The test (the code of the kernel calibration, `inslab/smooth.py`, as it is):**
- For each test window, build the four patterns from the events before the window only (each algorithm's declustered catalogue cut at the window start, n = 3, events as rates over their complete period ending at the window start, D-IS-03), normalised over the in-slab cells.
- Score each pattern on the events inside the window: the joint log-likelihood of their locations (per event, each at its in-slab weight), and the CSEP S-test.
- Target events: the **full** catalogue (the model's rates are full), Mw ≥ 5.0 and, for more events, Mw ≥ 4.5; shallow and intermediate separately and together; the nest left out (its own source).
- Test windows: (i) the four splits of Q-57 (training before the split, test after); (ii) non-overlapping five-year windows from 2000 (2000–04, 2005–09, 2010–14, 2015–19, 2020 to the end), each trained on everything before it.
- For each pattern against nearest neighbour: the information gain per event with its 95 % interval (paired, from the per-event differences, as the CSEP T-test), per window and pooled over the five-year windows. Also against a uniform pattern, to show the scale.
- As a second target, the same on the nearest-neighbour declustered events of each window, marked as favouring that pattern.

**Report (short):** one table (pattern × window: events, log-likelihood per event, gain against nearest neighbour with its interval, S-test pass or fail) and one figure (gain per window with intervals, the four patterns). Then three lines: which patterns the data separate, which they do not, and what happens near Calama (the test events within 200 km and each pattern's score there). No recommendation on the tree beyond what the numbers say; list any default taken.

**Out of scope:** new source runs, the crustal patterns (CR's), any change to n or to the completeness table.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/IS.md`."

## Report IS_02 (1 Dec)

### Done
- `trials/inslab_pattern_test/` (trial, not used). `test.py` builds the four patterns (nearest neighbour, Gardner–Knopoff, Grünthal, Uhrhammer) as the model does (`inslab/build.py` `sel`, `smooth.py` `field`, n = 3, D-IS-03 rates ending at the window start). For each window they use only the events before it and are normalised over the in-slab cells. Each pattern is scored on the events inside the window. `figs.py` draws the figure.
- Score per event: log of the pattern in the event's cell, weighted by the event's in-slab weight. The gain is the weighted mean difference against nearest neighbour, with a paired 95 % interval (t with the effective number of events), as the T-test. S-test: 1000 catalogues with the same weighted events drawn from the pattern; a pattern fails if fewer than 2.5 % of them score at or below the observed log-likelihood.
- Windows: the four Q-57 splits (after 2000, 2005, 2010, 2015) and five-year windows from 2000. Targets: the full catalogue, plus nearest-neighbour declustered events as a second target that favours that pattern.
- Main table: shallow and intermediate together, full catalogue, Mw ≥ 5.0. Each entry is the gain against nearest neighbour (95 % interval), with the S-test (✓ pass, ✗ fail):

  | Window | Events (weight) | NN log-lik per event | NN S-test | Gardner–Knopoff | Grünthal | Uhrhammer | Uniform |
  |---|---|---|---|---|---|---|---|
  | after 2000 | 1733 (1098) | -8.98 | pass | -0.073 (-0.100, -0.046) ✓ | -0.104 (-0.134, -0.073) ✓ | -0.009 (-0.018, -0.000) ✓ | -0.768 |
  | after 2005 | 1501 (928) | -8.97 | pass | -0.074 (-0.101, -0.047) ✓ | -0.125 (-0.157, -0.093) ✓ | -0.009 (-0.019, +0.001) ✓ | -0.786 |
  | after 2010 | 1187 (694) | -9.02 | fail | -0.069 (-0.099, -0.039) ✓ | -0.118 (-0.155, -0.082) ✓ | -0.021 (-0.034, -0.008) ✓ | -0.738 |
  | after 2015 | 622 (411) | -8.77 | pass | -0.117 (-0.161, -0.073) ✓ | -0.183 (-0.235, -0.130) ✓ | -0.010 (-0.027, +0.007) ✓ | -0.973 |
  | 2000–2004 | 232 (171) | -8.99 | pass | -0.034 (-0.094, +0.026) ✓ | -0.045 (-0.114, +0.025) ✓ | +0.001 (-0.021, +0.022) ✓ | -0.763 |
  | 2005–2009 | 314 (234) | -8.72 | pass | -0.114 (-0.176, -0.053) ✓ | -0.189 (-0.258, -0.120) ✓ | -0.009 (-0.029, +0.011) ✓ | -1.027 |
  | 2010–2014 | 565 (282) | -9.29 | fail | -0.038 (-0.086, +0.009) ✗ | -0.067 (-0.124, -0.009) ✗ | -0.039 (-0.060, -0.017) ✗ | -0.469 |
  | 2015–2019 | 310 (181) | -8.66 | pass | -0.162 (-0.238, -0.086) ✓ | -0.233 (-0.319, -0.146) ✓ | -0.003 (-0.030, +0.024) ✓ | -1.088 |
  | 2020–end | 312 (231) | -8.82 | pass | -0.092 (-0.145, -0.038) ✓ | -0.164 (-0.233, -0.095) ✓ | -0.023 (-0.046, -0.001) ✓ | -0.922 |
  | five-year pooled | 1733 (1098) | -8.92 | | -0.085 (-0.112, -0.059) | -0.137 (-0.168, -0.106) | -0.017 (-0.027, -0.007) | -0.831 |

- Five-year windows pooled, per sub-class (gain against nearest neighbour, 95 % interval):

  | Sub-class | Mw | Target | Events | Gardner–Knopoff | Grünthal | Uhrhammer | Uniform |
  |---|---|---|---|---|---|---|---|
  | shallow | ≥ 5.0 | full | 891 | +0.005 (-0.024, +0.035) | -0.009 (-0.049, +0.030) | -0.062 (-0.085, -0.040) | -1.31 |
  | shallow | ≥ 4.5 | full | 2148 | +0.019 (+0.001, +0.037) | +0.006 (-0.017, +0.029) | -0.052 (-0.066, -0.037) | -1.27 |
  | shallow | ≥ 5.0 | NN-declustered | 463 | -0.024 (-0.060, +0.012) | -0.053 (-0.101, -0.005) | -0.037 (-0.062, -0.013) | -1.56 |
  | intermediate | ≥ 5.0 | full | 842 | -0.122 (-0.157, -0.088) | -0.193 (-0.234, -0.153) | -0.012 (-0.024, +0.000) | -1.30 |
  | intermediate | ≥ 4.5 | full | 2470 | -0.136 (-0.157, -0.116) | -0.196 (-0.220, -0.172) | -0.015 (-0.023, -0.008) | -1.31 |
  | together | ≥ 4.5 | full | 4618 | -0.098 (-0.114, -0.082) | -0.143 (-0.162, -0.124) | -0.017 (-0.024, -0.011) | -0.85 |
  | together | ≥ 5.0 | NN-declustered | 1278 | -0.101 (-0.129, -0.073) | -0.155 (-0.188, -0.122) | -0.014 (-0.024, -0.003) | -0.91 |

  How to read the gains: a gain of −0.085 means the pattern gives the place of the next event, on average, exp(−0.085) = 0.92 times the probability nearest neighbour gives. The uniform pattern gives 0.43 times (−0.83).
- S-test: every pattern passes on intermediate events in every window. On shallow events every pattern fails in the window that holds the 2010 Maule aftershocks (2010–2014, and the splits that include it), on both targets. The four patterns pass or fail together, apart from a few cases where nearest neighbour alone fails: it is the sharpest pattern, so it fails the S-test first, even though it scores highest. The full cases are in `table.csv`.
- Which patterns the data separate:
  - Gardner–Knopoff and Grünthal are worse than nearest neighbour on every intermediate window. The intervals exclude zero in 7 of 9 windows, and in every one for Grünthal at Mw ≥ 4.5. This holds on both targets. Pooled over the five-year windows (shallow and intermediate together), they lose 0.085 and 0.137 per event, about a tenth and a sixth of the uniform pattern's loss.
  - Uhrhammer is close to nearest neighbour: −0.017 per event pooled, interval −0.027 to −0.007, about 2 % of the uniform pattern's loss.
- Which they do not separate: the shallow patterns. Pooled, Gardner–Knopoff and Grünthal are within ±0.02 of nearest neighbour. The sign changes from window to window: they lead in 2010–2014 (the Maule aftershocks) and lose in 2005–2009 and 2015 onwards. Only Uhrhammer loses consistently on shallow events (−0.05 to −0.06 pooled).
- Near Calama (five-year windows pooled, events within 200 km): shallow and intermediate together, Mw ≥ 5.0, 261 events, 223 of them intermediate. Against nearest neighbour, Gardner–Knopoff loses 0.33 per event (interval 0.27–0.39), Grünthal 0.47 (0.40–0.54) and Uhrhammer 0.08 (0.05–0.10). At Mw ≥ 4.5 (719 events) the losses are 0.37, 0.53 and 0.10. The NN-declustered target gives the same. The few shallow events near Calama (38) do not separate the patterns. The later intermediate events near Calama fall where nearest neighbour puts more rate than the window patterns, which removed that persistent cluster as aftershocks. That is the side of the tornado row (Gardner–Knopoff −13.7 %, Grünthal −17.5 %, Uhrhammer −5.0 % at Calama).

### Outputs (run ids, paths)
- No run. `trials/inslab_pattern_test/` (trial, not used):
  - `test.py`, `figs.py`, log `test.log`.
  - `table.csv`: every window × sub-class × Mw × target × pattern.
  - `events_scored.csv`: per-event log-likelihoods.
  - `calama.csv`.
  - `gain_windows.png`.

### Figures to look at
- `trials/inslab_pattern_test/gain_windows.png`: gain per window against nearest neighbour (the zero line), with 95 % intervals. Filled markers are full targets, open markers NN-declustered targets. The last point in each panel is Calama. Compare with the tornado rows at Calama.

### Decisions with Pablo (in his words)
- None yet; Pablo decides the pattern level with the orchestrator.

### Defaults taken
- Training as the model: complete events from Mw 5.0 (`pattern.mlow`), completeness from the pattern's table (margin, fit floor 5.0). The mainshock flags come from the STATS declustering of the whole catalogue (`stats-11/declustered_<method>.csv`), cut at the window start, not declustered again per window.
- Targets complete in the margin steps without the fit floor: Mw 4.5–4.7 counts only from 2011, Mw 4.8–5.0 from 1990. Target magnitude is Mw ≥ mmin − 0.05 on the rounded Mw.
- The combined pattern adds the shallow and intermediate patterns with the full fits' rates at Mw 5 (as the sources). The nest's events and cells are not targets; the nest-region cells stay in the shallow/intermediate domain, as in the model (D-IS-02).
- Uniform pattern: proportional to cell area (cos latitude) over the in-slab cells.
- Interval: weighted paired differences, t with the effective number of events (Σw)² / Σw². S-test with 1000 draws, failing below 0.025, one-sided. The T-test and S-test definitions (Rhoades et al. 2011, Zechar et al. 2010) are not in `docs/REFERENCES.md`: not read.
- Calama: events within 200 km, five-year windows pooled.

### Questions for Pablo
- None from the brief; the pattern level is Pablo's decision with the orchestrator.

### Requests for other sessions
- None.

### Learnings
- On later events, window declustering costs most at the persistent intermediate-depth clusters (Calama). Those clusters are not aftershock sequences, but the windows remove them as if they were.
- The S-test fails first for the sharpest pattern. On these data it says less than the paired gain does.

### Left to do
- Nothing for this brief. Missing papers: Zechar et al. 2010 and Rhoades et al. 2011 (CSEP tests), not in `docs/REFERENCES.md`.


## Brief IS_03 (1 Dec): the same pattern test on the crustal seismicity model

**Kind:** trial, quick, the test of IS_02 as it is, on the crustal patterns. Everything in `trials/crustal_pattern_test/`. You read the crustal code and runs; you change nothing in them.

**Why:** in the tornado the three window patterns of the crustal seismicity model give the same change, −11 % at Puerto Aysén against nearest neighbour, and under 4 % elsewhere. In-slab the test settled the level (nearest neighbour alone, D-STA-13). Crustal may be the opposite case: at Puerto Aysén the difference is probably one swarm (2007), not a persistent cluster.

**Read first:** `orchestration/DECISIONS.md` (D-CR-01 to D-CR-04, D-CR-13, D-STA-13); `src/psha9/crustal/smooth.py`, `background.py` and `config/crustal.yaml` (how the four patterns are built: classes, n per class, events as rates); `runs/crustal/cr-20/tables/pattern_<option>.csv`.

**The test:** as IS_02 (same windows, same scores, gain against nearest neighbour with its 95 % interval, uniform for scale, full catalogue as the target, the nearest-neighbour declustered target second and marked), with the patterns built as the crustal model builds them. Targets Mw ≥ 5.0 and Mw ≥ 4.5, crustal weight; per class (forearc, arc, backarc, Patagonia) and together; say where the events are too few to tell.
- The Puerto Aysén look: test events within 150 km, each pattern's score there, and the same with the 2007 sequence left out of the targets and, separately, out of the training.

**Report (short):** the table and figure of IS_02's form; three lines: which patterns the data separate, which not, and what happens at Puerto Aysén. No recommendation beyond the numbers.

**Report:** below this brief. Last chat line: "Report written to `orchestration/IS.md`."

## Report IS_03 (1 Dec)

### Done
- `trials/crustal_pattern_test/` (trial, not used): IS_02's test, with the patterns built as `crustal/background.py` builds them.
  - Complete declustered events from Mw 5.0 enter as rates ending at the window start (D-IS-03).
  - n is the cr-20 value (5 for every class and pattern, `kernel_n.csv`); each class is smoothed over the whole crustal grid.
  - "All classes" adds the four class patterns, weighted by the full fits' rates at Mw 4.95.
  - Targets are the full catalogue (and the NN-declustered events) at their crustal weight, Mw ≥ 5.0 and ≥ 4.5, and the same nine windows. No target event falls in a cell where a pattern is zero.
- All classes, full catalogue, Mw ≥ 5.0. Each entry is the gain per event against nearest neighbour (95 % interval), with the S-test (✓ pass, ✗ fail):

  | Window | Events (weight) | NN log-lik per event | NN S-test | Gardner–Knopoff | Grünthal | Uhrhammer | Uniform |
  |---|---|---|---|---|---|---|---|
  | after 2000 | 757 (226) | -9.66 | fail | +0.039 (-0.000, +0.078) ✗ | +0.017 (-0.026, +0.060) ✗ | -0.009 (-0.047, +0.028) ✗ | -0.202 |
  | after 2005 | 647 (182) | -9.78 | fail | +0.087 (+0.058, +0.117) ✗ | +0.072 (+0.040, +0.104) ✗ | +0.006 (-0.024, +0.036) ✗ | -0.084 |
  | after 2010 | 566 (145) | -9.81 | fail | +0.096 (+0.059, +0.132) ✗ | +0.076 (+0.035, +0.117) ✗ | +0.031 (+0.002, +0.059) ✗ | -0.052 |
  | after 2015 | 223 (58) | -9.48 | pass | +0.006 (-0.048, +0.060) ✓ | -0.026 (-0.090, +0.039) ✓ | +0.065 (+0.030, +0.101) ✓ | -0.364 |
  | 2000–2004 | 110 (44) | -9.09 | pass | -0.031 (-0.124, +0.062) ✓ | -0.024 (-0.118, +0.070) ✓ | -0.002 (-0.081, +0.077) ✓ | -0.752 |
  | 2005–2009 | 81 (37) | -9.61 | pass | -0.075 (-0.188, +0.037) ✓ | -0.098 (-0.219, +0.023) ✗ | -0.116 (-0.237, +0.005) ✗ | -0.265 |
  | 2010–2014 | 343 (87) | -9.93 | fail | +0.100 (+0.050, +0.150) ✗ | +0.108 (+0.058, +0.158) ✗ | +0.004 (-0.037, +0.045) ✗ | +0.056 |
  | 2015–2019 | 137 (32) | -9.61 | pass | -0.003 (-0.071, +0.065) ✓ | -0.036 (-0.127, +0.054) ✓ | +0.067 (+0.021, +0.112) ✓ | -0.239 |
  | 2020–end | 86 (26) | -9.23 | pass | +0.059 (-0.011, +0.128) ✓ | +0.024 (-0.063, +0.110) ✓ | +0.044 (-0.015, +0.102) ✓ | -0.620 |
  | five-year pooled | 757 (226) | -9.59 | | +0.026 (-0.008, +0.061) | +0.018 (-0.019, +0.055) | -0.004 (-0.034, +0.027) | -0.273 |

- Five-year windows pooled, per class, full catalogue (gain against nearest neighbour, 95 % interval; the NN-declustered target is in `table.csv`, with the same picture):

  | Class | Mw | Events (weight) | Gardner–Knopoff | Grünthal | Uhrhammer | Uniform |
  |---|---|---|---|---|---|---|
  | forearc | ≥ 5.0 | 648 (130) | +0.011 (-0.022, +0.043) | -0.009 (-0.049, +0.030) | -0.037 (-0.066, -0.008) | -0.54 |
  | forearc | ≥ 4.5 | 1573 (311) | -0.031 (-0.053, -0.008) | -0.075 (-0.103, -0.046) | -0.062 (-0.082, -0.042) | -0.55 |
  | arc | ≥ 5.0 | 62 (55) | -0.084 (-0.223, +0.055) | -0.097 (-0.237, +0.044) | -0.075 (-0.214, +0.065) | -1.25 |
  | arc | ≥ 4.5 | 147 (117) | -0.083 (-0.181, +0.015) | -0.105 (-0.203, -0.008) | -0.080 (-0.179, +0.018) | -1.31 |
  | backarc | ≥ 5.0 | 42 (36) | -0.061 (-0.144, +0.021) | -0.010 (-0.088, +0.068) | -0.066 (-0.119, -0.012) | -2.12 |
  | backarc | ≥ 4.5 | 108 (89) | -0.075 (-0.133, -0.017) | -0.039 (-0.094, +0.016) | -0.073 (-0.113, -0.034) | -1.96 |
  | Patagonia | ≥ 5.0 | 5 (5) | -0.093 (-0.363, +0.178) | -0.093 (-0.363, +0.178) | +0.052 (-0.036, +0.141) | -2.10 |
  | Patagonia | ≥ 4.5 | 14 (14) | -0.015 (-0.121, +0.091) | -0.015 (-0.121, +0.091) | +0.058 (+0.019, +0.097) | -2.00 |
  | all classes | ≥ 4.5 | 1842 (532) | +0.004 (-0.018, +0.027) | -0.013 (-0.038, +0.012) | -0.020 (-0.040, +0.001) | -0.26 |

- S-test: arc, backarc and Patagonia pass in every window, all four patterns. The forearc fails in 10 of 18 cases (the windows after 2005 and after 2010, and 2010–2014: the Maule-related crustal sequences), and all four patterns fail together. The S-test does not tell the patterns apart.
- Which patterns the data separate: none over the whole crustal model. All classes pooled, the three window patterns are within ±0.03 per event of nearest neighbour, and every interval includes zero. That is a tenth of the uniform pattern's loss (−0.27). By class, the separations are small:
  - forearc at Mw ≥ 4.5: the windows lose 0.03–0.075;
  - backarc: Gardner–Knopoff and Uhrhammer lose about 0.07;
  - arc: the windows lose 0.08–0.10, but all of it comes from Puerto Aysén. Outside 150 km of it, the window patterns do better than nearest neighbour: +0.10 to +0.16 per event at Mw ≥ 5.0 (51 events), intervals above zero.
- Which they do not: the sign changes from window to window. The window patterns lead in the Maule windows (2005 to 2014) and lose in 2005–2009. Patagonia (5 and 14 events) and the backarc at Mw ≥ 5.0 (42) have too few events to tell.
- Puerto Aysén (target events within 150 km, five-year windows pooled, full catalogue): nearest neighbour wins clearly.

  | Case | Mw | Events | Gardner–Knopoff | Grünthal | Uhrhammer | Uniform |
  |---|---|---|---|---|---|---|
  | all | ≥ 5.0 | 12 | -0.67 (-0.97, -0.38) | -0.76 (-1.07, -0.45) | -0.76 (-1.06, -0.47) | -0.67 |
  | all | ≥ 4.5 | 23 | -0.79 (-0.99, -0.58) | -0.87 (-1.09, -0.65) | -0.87 (-1.08, -0.67) | -0.84 |
  | 2007 out of the targets | ≥ 4.5 | 9 | -0.91 (-1.47, -0.35) | -1.01 (-1.62, -0.39) | -0.98 (-1.55, -0.42) | -0.84 |
  | 2007 out of the training | ≥ 4.5 | 6 | -0.46 (-1.31, +0.40) | -0.50 (-1.35, +0.35) | -0.53 (-1.39, +0.33) | -0.34 |

  Near Puerto Aysén the window patterns score no better than a uniform pattern. The reason is in the declustering of two swarms:
  - Of the eight Mw ≥ 5 events of the 2007 Aysén swarm, nearest neighbour keeps all eight as mainshocks; the window methods keep only the Mw 6.2 of 21 April.
  - Of the twelve Mw ≥ 5 events of August–September 1991, nearest neighbour keeps three; the windows keep one or two.

  Leaving the 2007 swarm out of the targets does not change the result (the later events and those of 2000–2004 still land where the NN pattern holds the 1991 and 2007 events). Leaving it out of the training removes most of the difference, and with 6 events the interval includes zero. So the −11 % at Puerto Aysén comes from how the methods treat the swarms. The swarms have no single large mainshock: nearest neighbour keeps them as independent events, the windows remove them as aftershocks.

### Outputs (run ids, paths)
- No run. `trials/crustal_pattern_test/` (trial, not used):
  - `test.py`, `figs.py`, log `test.log`.
  - `table.csv`, `aysen.csv` (three cases), `events_scored.csv`.
  - `gain_windows.png`.

### Figures to look at
- `trials/crustal_pattern_test/gain_windows.png`: the same layout as `trials/inslab_pattern_test/gain_windows.png`. Columns are the four classes and all classes; the last point in each panel is Puerto Aysén (all events). Compare with the tornado row at Puerto Aysén (−11 %).

### Decisions with Pablo (in his words)
- None yet; the crustal pattern level is Pablo's with the orchestrator.

### Defaults taken
- Everything as IS_02 (targets complete in the margin steps without the fit floor, the paired interval, S-test 1000 draws at 0.025, uniform by cell area). Target events outside the crustal grid are left out.
- The 2007 sequence: every event of 2007 within 150 km of Puerto Aysén (21 events from Mw 4.5, all arc), left out of the targets or, for patterns trained after 2008, of the training.
- The arc split at 150 km of Puerto Aysén (outside the circle) is computed from `events_scored.csv`, to locate the arc loss. It is not a separate test.

### Questions for Pablo
- None from the brief.

### Requests for other sessions
- None.

### Learnings
- The window methods remove swarms as aftershocks (Aysén 2007: 1 of 8 Mw ≥ 5 events kept), while nearest neighbour keeps them. Where a swarm recurs (Aysén 1991 and 2007), the later events favour nearest neighbour. Elsewhere in the crustal model, later events favour the window patterns slightly.

### Left to do
- Nothing for this brief.

## Brief IS_04 (1 Dec): the in-slab tree after the tornado

**Kind:** Update, a new selection from files that exist. No method changes. Do it after IS_03.

**The tree (D-LT-08, D-STA-07, D-STA-13):** rates from the full catalogue only; the three (a, b) branches, 0.185 / 0.63 / 0.185; the nearest-neighbour pattern; everything else as `is-03`. Ground-motion models are HAZ's.
**Tornado rows:** all of `is-03`, with the declustered fits (four algorithms) and the three window patterns now rows against the reference.

**Tasks:** `config/model.yaml` (in-slab block); `runs/inslab/is-04` with `tree.json`, `tornado.json`, the note for HAZ; the kept branch files identical to `is-03` (say so, with the check); weights sum to 1; parse check. One line in the report per check.

**Report:** below this brief. Last chat line: "Report written to `orchestration/IS.md`."

## Report IS_04 (1 Dec)

### Done
- `config/model.yaml`, in-slab block: the tree is the (a, b) set alone, 0.185 / 0.63 / 0.185. The rate-convention set is gone (D-STA-07); the pattern stays at nearest neighbour (D-STA-13). The tornado rows are unchanged from is-03, including the four declustered fits (`rates_*`) and the three window patterns (`pattern_*`). `config/inslab.yaml`: `run: is-04`; the stale setting `fits.rates` (full / declustered 0.5 / 0.5, read by nothing) is removed, with its comment.
- `runs/inslab/is-04` built with the same code and inputs: 23 branches, 46 files (is-03: 25 and 50).
- Checks, one line each:
  - Kept files: all 46 are byte-identical (`cmp`) to the is-03 files of the same name. Only the two declustered tree paths (`rates-declustered_ab-p05`, `rates-declustered_ab-p95`) are left out.
  - Tables: `calibration`, `kernel_n`, `pattern`, `depth_cells`, `depth_vs_stats` (and `_nll`) are identical to is-03. In `rates.csv` (69 rows) and `drop.csv` (46 rows), every row matches is-03 exactly; only the rows of the two dropped branches are missing.
  - Tree: three paths `ab-p05` 0.185, `ref` 0.63, `ab-p95` 0.185, summing to 1. `source_lt_inslab.xml` has the same three branches.
  - Tornado: the same 20 rows as is-03, each with the same branches and weights; every row sums to 1.
  - Rate check: the summed reference sources equal the fits at Mw 5, 6, 7 (shallow 8.777 / 0.634 / 0.0448, intermediate 25.50 / 1.696 / 0.110, nest 3.460 / 0.212 / 0.0093), and no cell is dropped.
  - Parse check (OpenQuake converter): 46 files, |dN(≥ 5.5)| ≤ 1.2e-7 and |dN(≥ 7)| ≤ 1.4e-7 against `rates.csv`, hypocentre weights all summing to 1, no hypocentre outside its zone, first magnitude 5.0.
- Note for HAZ: `runs/inslab/is-04/nrml/README.md`.

### Outputs (run ids, paths)
- `runs/inslab/is-04/` (`run.yaml`, `tables/`, `nrml/` with `tree.json`, `tornado.json`, `branches.json`, `source_lt_inslab.xml`, `README.md`). Logs `runs/inslab/is-04.log`, `is-04_oqcheck.log`.

### Figures to look at
- None new: the files are the is-03 files, so `runs/inslab/is-03/figs/` stands. No check figures were made for is-04.

### Decisions with Pablo (in his words)
- None in this brief (D-LT-08, D-STA-07, D-STA-13 as given).

### Defaults taken
- Built by running the build again rather than copying files, so the manifests and `run.yaml` come from the code. The byte compare shows the result is the same as copying.
- `fits.rates` removed from `config/inslab.yaml`: the build no longer read it.

### Questions for Pablo
- None.

### Requests for other sessions
- HAZ: point the in-slab paths to `runs/inslab/is-04/nrml/tree.json` (three paths); the tornado rows are unchanged from is-03.

### Learnings
- None new.

### Left to do
- Nothing.


## Brief IS_05 (4 Dec): the patterns judged on the events they must forecast

**Kind:** trial, then a proposal. Everything in `trials/pattern_large/`. Nothing in `runs/` or `config/` changes in this brief; the new run follows Pablo's choice.

**Why (Pablo, 4 Dec):** n = 3 (D-IS-01) was chosen by the S-test on targets of Mw ≥ 5, the same small events the pattern is built from. The hazard comes from the large events. The pattern should be built from the small events and judged on whether it forecasts the large ones: Mw ≥ 6.5 at the least. Pablo expects a smoother pattern. He also finds the present rates too sharp for a country this size: stationary seismicity should not be put back only where it already happened (HAZ request, 4 Dec, whole model, not Fray Jorge in particular). For scale (haz-07): the in-slab gives 1.13 g of Fray Jorge coast's 1.60 g.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (D-IS-01 to D-IS-04, D-IS-13, D-STA-07, D-STA-13, D-HAZ-13); this file's IS_02 and IS_03 reports (the test code, `trials/inslab_pattern_test/`, `trials/crustal_pattern_test/`); `config/inslab.yaml` (pattern, depth); `src/psha9/inslab/smooth.py`.

**Part A, in-slab.**
- **Learning events:** as now: the nearest-neighbour declustered complete events as rates (D-IS-03), Mw ≥ 5.0 (`mlow`); Mw ≥ 4.5 as a second option.
- **Targets:** the full catalogue (the rates are full), in-slab weight, Mw ≥ 6.0 the reference (Pablo, 4 Dec: "we can try 6"), Mw ≥ 6.5 and Mw ≥ 7.0 as checks; shallow and intermediate together and apart; the nest apart. Say how many targets each set has, with their years and location quality; historical events only where their location is good enough to score a cell (state the rule).
- **Designs** (large targets are few, so more than one):
  1. Prospective: train on events before T, score the targets after T, for several T (1964, 1980, 1990, 2000, 2010), pooled.
  2. Leave one target out: the pattern from all learning events except the target's own sequence (its nearest-neighbour cluster), scored at the target; summed over targets. Not prospective; it measures where large events occur relative to the small ones.
- **Candidates, one rule for every sub-class:** n from 1 to 200 (log steps) and the bandwidth floor 5, 10, 20, 30, 50 km, chosen by the likelihood of the large targets, as the published smoothed-seismicity models do; the learning threshold 4.5, 5.0, 5.5 (as Werner et al. 2011, Table 1). No uniform mixture (Pablo, 4 Dec). Keep the kernel (Helmstetter et al. 2007, power 1.5) unless the literature gives a reason to change it.
- **Scores:** log-likelihood per target and the probability gain per target over a uniform pattern (Werner et al. 2011, eq. 9), against the present pattern (n = 3, floor 5 km), with a 95 % interval from resampling targets; the S-test as a second line. Report how flat the likelihood is around its maximum and how the best n moves between test windows.
- **Literature (read before choosing; cite pages):** the published models learn from small events and choose the smoothing on larger targets: Helmstetter et al. (2007, SRL 78, 78–86); Werner et al. (2011, BSSA 101, 1630–1648: learning m ≥ 2 to 5.5, n chosen on m ≥ 4.95 targets, Table 1; best n 1–9 across target periods, n = 6 taken as slightly smoother, section 3.5); Werner et al. (2010, Italy, arXiv 1003.4374: targets m ≥ 4.95, sections 3.3–3.5, and their caution on few targets, section 5); Kagan & Jackson (2010, Pure Appl. Geophys., doi 10.1007/s00024-010-0074-4: kernel optimised on a learning set, scored on a control set); Helmstetter & Werner (2012, BSSA 102, 2518–2529); Moschetti (2015, BSSA, central and eastern US: optimised on M ≥ 2.7, checked on M ≥ 4.0); Rastin et al. (2022, GNS SR 2021/51) and Gerstenberger et al. (2024, BSSA 114, 182 ff.), NZ 2022, hybrid fitted to 350 targets M > 4.95; Iturrieta et al. (2024, BSSA 114, 244–257: how much training data a smoothed model needs to beat a uniform rate zone model, bootstrap of training and forecast windows). State which design each used and follow the closest; mark anything not read.
- **Report:** the score against n, floor and ε for each design and target set; the rule you propose, with its reason and what the data cannot decide; maps of the present and proposed pattern; the rates in the cells under Fray Jorge coast, Huasco coast, Mejillones, Valparaíso and Calama, and the in-slab N(Mw ≥ 5) above 50 km under 26–32° S; whether the depth smoothing (D-IS-04, same kernel) changes the share above 50 km. Also, as a check, the four declustering patterns (D-STA-13) scored on the large targets: does nearest neighbour still lead?

**Part B, crustal (report only; CR builds later).** The same test on the crustal seismicity model's patterns (`src/psha9/crustal/smooth.py`, `config/crustal.yaml`), targets crustal Mw ≥ 6.0 (fewer large events; 6.5 if enough), per class and pooled; say where the events are too few to decide.

**Questions for Pablo:** one, at the end: the rule for the in-slab pattern (and whether crustal follows), with the table, two maps and your recommendation. Everything else is a default, listed.

**Out of scope:** new source runs (after Pablo's choice: a new `is-05` with the present pattern as a tornado row), the shallow in-slab crop (Q-90), ground-motion models, the interface.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/IS.md`."


### Addendum to IS_05 (5 Dec): one pattern for shallow and intermediate together

Pablo, 5 Dec: smooth the shallow and intermediate in-slab events of the catalogue as one pattern, and give it the sum of the two Gutenberg–Richter fits already made (stats-11; no new fit). See whether this makes the pattern smoother.
- **Part C (trial, in `trials/pattern_large/`):** the pooled pattern from the shallow and intermediate learning events together; the nest stays its own region and source (default, state it). The rate in each cell is the summed MFD shared by the pooled pattern; the depth by the D-IS-04 model with the pooled events. Score it on the large targets exactly as Part A (same designs, same n and floor search), next to the present two patterns.
- Note (HAZ, 4 Dec): with the adaptive kernel a pooled set gives each event an equal or smaller bandwidth (more neighbours nearby), so at fixed n it may come out sharper, not smoother; with n chosen on the large targets this can change. Show both.
- Report: the maps of the two patterns and the pooled one; how the rate moves between the shallow and intermediate areas (above and below 50 km under 26–32° S); the coastal cells of Part A.
- After Pablo's choice it goes into `is-05` as a tornado row (`pooled`), or as the reference if it wins.


## Report IS_05 (4–5 Dec, rewritten 5 Dec): the in-slab pattern calibrated on larger targets

This replaces the first IS_05 report. That report cited papers that had not been read and recommended a 20 km bandwidth floor chosen by the score; both are withdrawn. The floor is a location-error setting, not a free parameter (Pablo, 5 Dec). The calibration was rerun as Pablo asked on 5 Dec.

### Done
- **What the papers do** (read; `docs/REFERENCES.md`):
  - helmstetter_2006 p. 91: minimum bandwidth fixed at 0.5 km, "current location accuracy". p. 92: the smoothing parameter is fitted by likelihood on a later period (learning 1932–1995, target 1996–2003); without a separate target period every bandwidth goes to the minimum. The target catalogue is not declustered (p. 91).
  - helmstetter_2007 (preprint pp. 4–5, Table 1 p. 9): n_v fitted by likelihood, d_i > 0.5 km for location accuracy; learning m ≥ 2, 1981–1996; targets 1996–2005 at m ≥ 3 to 5.5; best n_v = 2 for every target threshold; the gain does not change much with the target threshold. Gain G = exp((L − L_unif)/N_t), eq. 9. The final model (all data) uses n_v = 6.
  - werner_2011 p. 1631: d_i ≥ 0.5 km for location uncertainty; p. 1634: learning 1981–2004, non-declustered targets 2005–2009 at M ≥ 3.5 and M ≥ 4.95, gain eq. 9; the 22 targets of M ≥ 4.95 give strongly fluctuating gains; p. 1635: best k from 1 to 51 across target periods and thresholds; with learning M ≥ 2, k 3–15 over target periods; final k = 10, the rounded average.
  - woessner_2013 (BEE 13, 2015) pp. 3580–3581: SHARE's adaptive kernels were optimised on 5- and 10-year tests, "more representative for these periods"; that model's weight is lowered at long return periods.
  - danciu_2021 p. 53 (ESHM20): penalised maximum likelihood on the training set; pseudo-prospective test, training to 2006, validation 2007–2015.
  - petersen_2024 p. 27 (NSHM 2023): neighbour numbers re-optimised by likelihood tests, similar to the 2014 values.
  - Read in extracts found by a web search (not in `refs/`): UCERF3 Appendix M (USGS OFR 2013-1165): best gain at n = 3, n = 8 chosen as the largest n that still scores well, because "a smoother map may be better for a longer forecast"; USGS OFR 2014-1091: completeness level and n fitted together by likelihood (central and eastern US Mw 3.2, n 4); Griffin et al. 2017 (AEES, Australia): train 1964–2003, target 2004–2010, same threshold for learning and targets, K = 3.
  - Not read: Werner et al. 2010 (Italy; seen only through the preprint by the search), Kagan & Jackson 2010 (the file under that key is a different paper), Helmstetter & Werner 2012, Moschetti 2015, Rastin et al. 2022, Gerstenberger et al. 2024, Iturrieta et al. 2024, ESHM20 and NZ 2022 calibration details.
  - In every model read, the floor is the location error and only n (or k) is fitted; the best n moves a lot between target periods; where a final value was chosen against the score, it was smoother than the optimum (UCERF3 8 against 3; werner_2011 10 as an average).
- **Floor.** Epicentral error of the in-slab Mw ≥ 5 events: median semi-major / semi-minor axis of the ISC error ellipse 6.0 / 5.0 km (EHB), 8.3 / 6.7 km (EHB2), 12.3 / 7.7 km (ISC); Potin and CSN carry none. Taken as 5 km, so the floor is 2.5 km. It almost never binds: at n 3 the 10 % quantile of the bandwidths is 6 km, and 0.1 % of events sit at the floor.
- **Design** (`trials/pattern_large/calib2.py`, `calib2_scores.py`; trial, not used):
  - Learning: nearest-neighbour declustered complete events as rates (D-IS-03), Mw ≥ 5.0, from 1964 (Mw 5.0 is complete from 1990, Mw ≥ 5.1 from 1964).
  - Targets: the full catalogue (not declustered, as helmstetter_2006 p. 91 and werner_2011 p. 1634), instrumental, complete, from 1964, Mw ≥ 5.5, 6.0, 6.5, at in-slab weight. Sources: EHB 576, Potin 166, ISC 135, CSN 58, GCMT 11.
  - Prospective: learn 1964 to T, score from T; T = 2000, 2005, 2010, 2015 (445, 392, 307, 181 targets of Mw ≥ 5.5); scored per T and pooled.
  - Leave one out: learn 1964 to the end without the target's own cluster, bandwidths recomputed; 946 targets of Mw ≥ 5.5.
  - Patterns: shallow, intermediate, the two summed with their stats-11 rates ("together"), and one pattern of both ("pooled", addendum).
  - Candidates: n 1–200 (14 values) and kernel power 1.5, 2.0, 2.5; floor fixed at 2.5 km.
  - Score: log-likelihood per target and the gain over uniform (helmstetter_2007 eq. 9; werner_2011 eq. 9, p. 1634); each candidate's difference to the best with a 95 % interval from resampling target events.
- **Results** (pooled windows; `calib2_scores.csv`):

  | design | pattern | Mw ≥ | targets (events) | best n, power | G | n 3, power 1.5: difference [95 %] |
  |---|---|---|---|---|---|---|
  | prospective | together | 5.5 | 1325 (445) | 10, 2.5 | 2.22 | −0.023 [−0.044, 0.000] |
  | prospective | together | 6.0 | 371 (119) | 15, 2.5 | 2.13 | −0.031 [−0.076, +0.019] |
  | prospective | together | 6.5 | 86 (28) | 15, 2.5 | 2.40 | −0.040 [−0.110, +0.044] |
  | prospective | pooled | 5.5 / 6.0 / 6.5 | as together | 10 / 15 / 15, 2.5 | 2.21 / 2.12 / 2.37 | −0.022 / −0.030 / −0.038 |
  | prospective | shallow | 5.5 / 6.0 / 6.5 | 754 / 214 / 57 | 5 / 10 / 3, 2.5 | 4.16 / 3.61 / 5.91 | −0.047 / −0.046 / −0.115 |
  | prospective | intermediate | 5.5 / 6.0 / 6.5 | 571 / 157 / 29 | 10 / 10 / 15, 2.5 | 3.68 / 3.65 / 4.08 | −0.049 / −0.056 / −0.069 |
  | leave one out | together | 5.5 | 946 | 10, 2.5 | 2.49 | −0.019 [−0.038, −0.001] |
  | leave one out | together | 6.0 | 245 | 10, 2.5 | 2.24 | −0.005 [−0.038, +0.035] |
  | leave one out | together | 6.5 | 72 | 15, 2.5 | 2.06 | −0.024 [−0.075, +0.030] |
  | leave one out | pooled | 5.5 / 6.0 / 6.5 | as together | 10 / 10 / 15, 2.5 | 2.48 / 2.22 / 2.07 | −0.019 / −0.004 / −0.034 |
  | leave one out | shallow | 5.5 / 6.0 / 6.5 | 481 / 131 / 34 | 3 / 3 / 10, 2.0–2.5 | 5.14 / 4.65 / 5.92 | −0.028 / −0.005 / −0.045 |
  | leave one out | intermediate | 5.5 / 6.0 / 6.5 | 465 / 114 / 38 | 10 / 10 / 5, 2.5 / 2.5 / 1.5 | 3.96 / 3.56 / 2.69 | −0.039 / −0.025 / −0.010 |

  - **n and power trade off.** The best n rises with the power: about 3 at power 1.5, 5–10 at 2.0, 10–15 at 2.5. At its own best n, power 2.0 is within 0.03 per target of power 2.5 everywhere and inside the interval except intermediate, prospective, Mw ≥ 5.5 (−0.012). Power 1.5 at its best n is 0.005–0.09 below: at or outside the interval at Mw ≥ 5.5 (together, pooled, intermediate), inside it at Mw ≥ 6 and 6.5.
  - **Powers 3.0 and 3.5** (Pablo, 5 Dec: check the edge; `calib2.py 3.0 3.5`): the best moves to power 3.0–3.5 with n 10–20 in most sets, but the gain flattens. Together: power 2.5 at its best n is 0.001–0.008 per target below the best, inside the 95 % interval in every set; power 3.0 is 0.000–0.003 below. Shallow and intermediate alone: power 2.5 is 0.006–0.022 below, outside the interval only in shallow leave one out Mw ≥ 6 (−0.022 [−0.041, −0.001]) and intermediate prospective Mw ≥ 5.5 (−0.010 [−0.019, −0.000]). No optimum appears inside 1.5–3.5: the score rises ever more slowly with the power while n rises with it (a plateau along the n–power trade-off, not a peak).
  - **n 10, power 2.5 lies inside the 95 % interval of the best for every pattern, design and target magnitude.**
  - Between the prospective windows the best together n is 10–20 at power 2.0–2.5 (T 2000 to 2015, Mw ≥ 6: 15, 15, 7, 15); shallow alone takes n 3–15.
  - Pooled and together score the same within 0.03 per target in every set, but their maps differ (below).
- **Together against pooled, and against the observed rate** (`edge50.py`, `frayjorge.py`, `observed.py`; trial, not used). Both are built from the same declustered in-slab events (shallow and intermediate are declustered as one family, `stats/decluster.py`, D-STA-13). They differ in how the total rate is split:
  - together: each class pattern × its full-catalogue rate (stats-11, Mw ≥ 5: shallow 8.78, intermediate 25.50 per year; shallow 25.6 %);
  - pooled: one pattern × the sum; the split follows the declustered events (declustered rates 7.21 and 24.58; shallow 22.7 %). Declustering removes 18 % of the shallow rate and 4 % of the intermediate: the shallow class has proportionally more aftershocks.
  - Ratio together / pooled: about 1.14–1.16 where the Slab2 top is < 50 km, 0.94–0.98 just below 50 km, 0.96 deeper; a step at 50 km, no peak at the boundary (both kernel rules).
  - Fray Jorge (cells within 30 km, Slab2 20–41 km), Mw ≥ 5 per year: shallow 0.187 / 0.209, intermediate 0.007 / 0.006 (n 3 power 1.5 / n 10 power 2.5); pooled 0.169 / 0.185. The intermediate class adds almost nothing there.
  - Observed (full catalogue, complete, Mw ≥ 5, from 1964, in-slab weight in the nearest cell; 90 % interval from resampling whole clusters), per year:

    | area (Slab2 top) | observed [90 %] | together n 3 / n 10 | pooled n 3 / n 10 |
    |---|---|---|---|
    | < 50 km, north of 30° S | 5.00 [4.52, 5.47] | 4.98 / 4.98 | 4.44 / 4.38 |
    | < 50 km, south of 30° S | 4.61 [3.71, 5.75] | 3.70 / 3.77 | 3.27 / 3.30 |
    | < 50 km | 9.61 [8.57, 10.77] | 8.68 / 8.75 | 7.71 / 7.68 |
    | ≥ 50 km | 28.31 [27.34, 29.34] | 25.60 / 25.53 | 26.57 / 26.60 |
    | whole slab | 37.92 [36.72, 39.29] | 34.28 | 34.28 |

  - **Why the fitted total (34.28) is 10 % below the plain observed sum (37.92)** (`fitcheck.py`; trial, not used): the magnitude-error count of the fit, exp(−β²σ²/2) per event (`stats/gr.py` `magw`, CEUS-SSC 2012 eq. 3.3.1-1, D-MAG-09). Refitted here on the same events and table: without the count shallow 9.69, intermediate 28.19 per year at Mw ≥ 5 (observed 9.67, 28.26); with it 8.78, 25.50, as stats-11. The observed sum with the count is 8.76 and 25.57. The fit is consistent with the data; the plain observed sum is the wrong reference.
  - With the count, Mw ≥ 5, observed against together (n 3 / n 10): Slab2 top < 50 km north of 30° S 4.57 against 4.98 / 4.98 (+9 %); south 4.15 against 3.70 / 3.77 (−10 %); ≥ 50 km 25.62 against 25.60 / 25.53. The pattern, built from declustered events, shifts about 0.4 per year of Mw ≥ 5 from the southern to the northern shallow area against the full catalogue; that the southern shallow area holds more aftershocks is the likely reason, not checked.
  - **Mw ≥ 6.5** (per year; observed plain [90 %, whole clusters], with the count; model = each class pattern × its fitted N(≥ 6.5)):

    | area (Slab2 top) | events | observed [90 %] | with count | together n 3 / n 10 |
    |---|---|---|---|---|
    | < 50 km, north of 30° S | 14 | 0.102 [0.049, 0.166] | 0.092 | 0.095 / 0.096 |
    | < 50 km, south of 30° S | 19 | 0.112 [0.053, 0.179] | 0.105 | 0.071 / 0.072 |
    | ≥ 50 km | 39 | 0.610 [0.502, 0.713] | 0.538 | 0.440 / 0.438 |
    | whole slab | 72 | 0.824 [0.736, 0.908] | 0.735 | 0.606 |

    On the northern coast the model at Mw ≥ 6.5 equals the observed rate (0.095 against 0.092); nothing is inflated there. Elsewhere the model is below: the class fits give fewer Mw ≥ 6.5 than observed (shallow 0.170 against 0.211 with the count; intermediate 0.436 against 0.524; intermediate Mw ≥ 7 0.110 against 0.170). Over the whole slab the model is 18 % below the observed Mw ≥ 6.5 rate with the count, and below the 90 % interval of the plain rate. This is the fit (b and shape set mostly by Mw 5–6), not the pattern; not for IS to change. As shares: the observed shallow area holds 25.3 %, together 25.3–25.5 %, pooled 22.4 %. Together reproduces the observed split; pooled puts 11 % less in the shallow area. North of 30° S together equals the observed rate as it is (4.98 against 5.00) and is about 10 % above it when the observed rate is scaled to the fitted total (4.52, interval 4.09–4.94); pooled equals the scaled value. No excess from adding two patterns was found; the 10 % in the north follows the fitted total, not the pattern.
  - n 10 at power 2.5 has a wider core than n 3 at power 1.5 (median bandwidth 27 against 14 km) and a faster tail (r⁻⁵ against r⁻³). Whether the map is smoother overall is not yet shown (maps are left to do).
- **Information gain per earthquake per partition** (`igpe.py`, `igpe_{together,shallow,intermediate}.png`; trial, not used). IG = (LL − LL_unif) / N_t = ln G over a spatially uniform pattern (helmstetter_2007 eq. 9; werner_2011 eq. 9, p. 1634), one panel per partition (T 2000, 2005, 2010, 2015, leave one out) and target Mw (5.5, 6, 6.5), power 1.5 and 2.0. The two powers peak within 0.03 nats of each other in every panel; the bands from resampling targets are ±0.1 nats at Mw ≥ 5.5 and ±0.5 or more at Mw ≥ 6.5. Together, peak IG 0.72–0.84 nats prospective, 0.89–0.91 leave one out.
- **n 3 at power 1.5** (`n3check.py`, `n3check.csv`): best or inside the paired 95 % interval of the best n in 45 of 45 panels (together, shallow, intermediate; four prospective partitions and leave one out; Mw ≥ 5.5, 6, 6.5); best in 7 of 12 prospective together panels, otherwise at most 0.028 nats below.
- **The n–power surface** (Pablo, 5 Dec: pooled, learn 1964–2010, Mw ≥ 6 targets from 2010; `surface.py`, `surface.csv`, `surface.png`): 1732 learning events, 86 targets (in-slab weight 47.8); n 1–300, power 1.05–30 and a Gaussian kernel (helmstetter_2007 eq. 2); the kernel in log space in double precision (single precision underflowed above power 8). One maximum on the grid, power 2.0, n 7, IG 0.799 nats; best n per power: 1.05 n 2 (0.697), 1.5 n 3 (0.784), 1.75 n 7 (0.794), 2.5 n 10 (0.792), 3 n 15 (0.792), 5 n 30 (0.792), 10 n 50 (0.783), 30 n 200 (0.762); Gaussian n 7 (0.784). The surface falls fast below power 1.5 and slowly along a ridge above 2, where a steeper power needs more neighbours for the same width; for large power the kernel tends to a Gaussian of width about h / √(2 power). Every power's best is inside the 95 % interval of the maximum: the shape has one peak, the data do not separate powers 1.5–10. The grid is coarse near the peak (n 5, 7, 10; power 1.75, 2.0, 2.5; the top cells within 0.005 nats); a finer grid was started and stopped by Pablo.
- **Maps, n 7, power 2.0, floor 2.5 km** (`maps_n7p2.py`, `maps_n7p2.png`, `maps_n7p2.csv`): all declustered complete Mw ≥ 5.0 events 1964 to the end, each class its own pattern × its fitted rate, against the present n 3, power 1.5, floor 5 km. Cell ratio new / present: median 0.97, 5–95 % 0.63–1.19; isolated events spread more (lower peaks), the sparse south of 41° S gains; Mw ≥ 5 above the 50 km slab depth 8.73 against 8.68 per year, below 25.55 against 25.60.
- **Site rates, n 7, power 2.0 against the present kernel** (`sites_n7p2.py`, `sites_n7p2.csv`; the five sites of the first run), in-slab Mw ≥ 5 per year within 50 km (cell under the site per 1000 km² in brackets); Mw ≥ 6.5 with each class's fitted N(≥ 6.5) / N(≥ 5) (shallow 0.0193, intermediate 0.0171):

  | site (Slab2 top) | present | n 7, power 2 | ratio | Mw ≥ 6.5 present / new |
  |---|---|---|---|---|
  | Fray Jorge coast (27 km) | 0.453 (0.076) | 0.463 (0.080) | 1.02 (1.04) | 0.0087 / 0.0089 |
  | Huasco coast (25 km) | 0.412 (0.062) | 0.428 (0.072) | 1.04 (1.15) | 0.0079 / 0.0083 |
  | Mejillones (31 km) | 0.221 (0.023) | 0.222 (0.026) | 1.00 (1.13) | 0.0042 / 0.0043 |
  | Valparaíso (35 km) | 0.272 (0.024) | 0.285 (0.024) | 1.05 (1.00) | 0.0052 / 0.0054 |
  | Calama (80 km) | 0.960 (0.113) | 1.021 (0.104) | 1.06 (0.92) | 0.0164 / 0.0175 |

  Within 50 km the new kernel raises the in-slab rate by 0–6 % at every site, nearly all from the shallow class at the coastal sites; in the cell under the site −8 % to +15 %.
- **Depth model (D-IS-04) and the nest with n 7, power 2.0, floor 2.5 km** (`depth_nest_n7p2.py`, `depth_n7p2.csv`, `nest_n7p2.csv`, `depth_nest_n7p2.png`; against the present n 3, power 1.5, floor 5 km, as `build.depth` and `build.patterns` do):
  - Depth: slice hypocentres change by a median 0.2–0.3 km (95 % within 3–4 km, at most 8.5 km, one patch near 24–25° S, 66–67° W in the upper slice); slice weights by a median 0.03 (95 % within 0.11–0.21). Share of in-slab Mw ≥ 5 with hypocentres above 50 km under 26–32° S: 0.235 present, 0.239 new; over the whole slab 0.159 both.
  - Nest (211 events, N(≥ 5) 3.46 per year, 215 cells): more concentrated on the events; peak cell 0.143 → 0.203 per year (+42 %); within 25 km of the centre 1.49 → 1.67, within 50 km 2.68 → 2.81; the cell ratio new / present median 0.68 (5–95 % 0.44–1.12), lower at the edges of the region.
- **is-05 built** (Pablo, 5 Dec: "Yes, build is-05"): is-04 with the kernel n 7, power 2.0, floor 2.5 km for every sub-class, pattern option and the depth model; nothing else changed (stats-11, cat-23, the same tree and tornado rows; the NonLinLoc row reads stats-12). 23 branches, 46 NRML files; OpenQuake parse check clean (max |ΔN(≥ 5.5)| 1.2e-7, |ΔN(≥ 7)| 2.8e-7, no hypocentre weight off 1, none outside the zone). Class rates as is-04 (Mw ≥ 5: shallow 8.777, intermediate 25.499, nest 3.460). Against is-04: cell ratio of the patterns, median (5–95 %), shallow 0.55 (0.15–1.20), intermediate 0.93 (0.54–1.15), nest 0.68 (0.44–1.12) — the steeper tail lowers the far, low-rate cells, the cells near events gain (largest cell: shallow +15 %, intermediate +44 %, nest +42 %); depth slice hypocentres median change 0.2–0.3 km (95 % within 3–4 km), weights 0.03; zone and one-layer fractions unchanged. The site rates of `sites_n7p2.csv` apply (in-slab within 50 km +0–6 %).
- **Still valid from the first IS_05 run** (present kernel; unaffected by the floor question):
  - Declustering patterns scored on Mw ≥ 6 targets: nearest neighbour leads; GK −0.065 prospective, −0.119 leave one out; Grünthal −0.088 / −0.137; Uhrhammer −0.013 / −0.016, not distinguishable.
  - Pooling with the summed fits moves rate from the shallow area to the intermediate one: −11 % over the whole slab top ≤ 50 km, −13 % under 26–32° S (pooled n 3, 10 km floor; `areas.csv`).
  - Depth smoothing (D-IS-04) with either kernel changes the share of hypocentres above 50 km under 26–32° S by less than 0.1 point.
  - Crustal (Part B): too few large events to decide; not rerun.
- **Withdrawn from the first IS_05 run:** the n 2 / 20 km proposal, its site and area numbers (`sites.csv`, `above50.csv`, `maps_n2_f20_pooled_n3_f10.png`) and its S-test (`stest.csv`); the floor scan (`scores.csv`, `scores_n.png`).

### Outputs (run ids, paths)
- `runs/inslab/is-05/` (tables/, nrml/, figs/, run.yaml); logs `runs/inslab/is-05.log`, `is-05_oqcheck.log`, `is-05_figs.log`.
- `config/inslab.yaml`: `run: is-05`; `pattern.kernel` power 2.0, floor_km 2.5; `calibration.n_fixed` 7.
- `src/psha9/inslab/build.py` `depth()`: the depth kernel takes the power and floor of the pattern kernel as well as its n (before only n; power 1.5 and floor 5 km came from `config/stats.yaml`, equal to the old pattern kernel).
- In `trials/pattern_large/`, trial, not used:
  - `calib2.py` → `calib2_prospective.csv.gz`, `calib2_loo.csv.gz`, `calib2.log`;
  - `calib2.py 3.0 3.5` → `calib2_prospective_p3.0_3.5.csv.gz`, `calib2_loo_p3.0_3.5.csv.gz`, `calib2_p3.log`;
  - `calib2_scores.py` (all five powers) → `calib2_scores.csv`, `calib2_scores.log`, `calib2_{shallow,intermediate,together,pooled}.png`;
  - `edge50.py` → `edge50.csv`, `edge50.png`; `frayjorge.py`; `observed.py` → `observed.csv`;
  - `fitcheck.py` → `fitcheck_classes.csv`, `fitcheck_areas.csv`, `fitcheck_events.csv`;
  - `igpe.py` → `igpe.csv`, `igpe_{together,shallow,intermediate}.png`; `n3check.py` → `n3check.csv`;
  - `surface.py` → `surface.csv`, `surface.png`, `surface.log` (`surface_fine.log` empty, the fine run stopped);
  - `maps_n7p2.py` → `maps_n7p2.png`, `maps_n7p2.csv`; `sites_n7p2.py` → `sites_n7p2.csv`; `depth_nest_n7p2.py` → `depth_n7p2.csv`, `nest_n7p2.csv`, `depth_nest_n7p2.png`;
  - `ll_pooled.py`, `ll_floor5.py` → `ll_pooled_n.png`, `ll_floor5_n.png` (first run, floor scan);
  - first run, kept for the record: `inslab.py`, `analyse.py`, `crustal.py`, `proposed.py`, `stest.py`, `figs.py` and their outputs.
- `docs/REFERENCES.md`: rows helmstetter_2006, helmstetter_2007, werner_2011 added.

### Figures to look at
- `trials/pattern_large/calib2_together.png` (and `_pooled`, `_shallow`, `_intermediate`): log-likelihood per target against n, one line per power; columns prospective Mw ≥ 5.5, 6, 6.5, then leave one out. Compare the peaks of the five powers: similar heights, the steeper power peaks at larger n.
- `runs/inslab/is-05/figs/pattern_nn.png` and `sections_sources.png` against `runs/inslab/is-03/figs/` (is-04 has no figures): sharper near events, lower far tails; sections unchanged to the eye.
- `trials/pattern_large/surface.png`: information gain over n and power (pooled, 1964–2010, Mw ≥ 6); one peak at power 2, n 7, a flat ridge above.
- `trials/pattern_large/maps_n7p2.png`: in-slab rates with n 7, power 2 against the present kernel, and their ratio.
- `trials/pattern_large/igpe_together.png`: information gain per partition and target Mw, power 1.5 and 2.
- `trials/pattern_large/edge50.png`: rate together / pooled per cell and against the Slab2 depth; read with the observed table above.

### Decisions with Pablo (in his words)
- 5 Dec: "the floor (dist_min) is just a way to avoid singularities when two events are close, within the location uncertainties, it is not a real physical description."
- 5 Dec: prospective splits from 2000 onwards (1964–2000, 1964–2005, 1964–2010, 1964–2015); targets 5.5, 6, 6.5; the same for leave one out; d_min = epicentral error / 2; power 1.5, 2, 2.5 only.
- 5 Dec: "check power 3, 3.5? to see if it diverges or 2.5 is the optimal"; on together: "Since the shallow inslab are so detrimental for the total hazard of the northern coast, I need to be sure we are not inflating anything there."
- 5 Dec: "let's stay with testing mags > 6. 1964=2010 training period. I want the Max IG (or LL) surface across n and power ... Try pooled only for now"; "Otherwise, I'm inclined with using p=2 and 1964-2010 just as a sensible choice"; then "build the map using n=7 and p=2".
- 5 Dec, after is-05: "no tornado row, keep it as is" (the old kernel n 3, power 1.5 is not a tornado row).
- 4 Dec: no uniform mixture. 5 Dec (addendum): one pattern for shallow and intermediate with the sum of the two fits.

### Defaults taken
- Epicentral error 5 km (EHB median semi-minor 5.0, semi-major 6.0 km; other sources larger), so the floor is 2.5 km.
- is-05: the depth model smoothed with the pattern kernel's power and floor too (D-IS-04 says "the calibrated pattern kernel"); the nest takes n 7 like the other sub-classes (n_fixed applies to all).
- Learning from 1964, also for leave one out; events before 1964 (historical Mw ≥ 7) are not learnt from.
- Targets not declustered, instrumental, complete, from 1964.
- No half/half split added: T = 2000 already leaves 27 of the 63 years as targets.
- The nest is left out (the brief named shallow, intermediate and all together).
- Kernel evaluated at cell centres as `smooth.field` does; with n ≥ 3 the bandwidths are mostly larger than half a 0.1° cell.

### Questions for Pablo
1. **The in-slab kernel** (answered by Pablo, 5 Dec: power 2, n 7, from the surface on 1964–2010; kept here for the record). On larger targets the score prefers a steeper kernel with more neighbours: power 2.5 with n 10–15 is best, power 2.0 with n 5–10 is as good, and n 3 with power 1.5 (the present rule, floor aside) is 0.005–0.12 per target below (at or outside the interval at Mw ≥ 5.5, inside at Mw ≥ 6 and 6.5). Powers 3.0 and 3.5 score at most 0.008 per target better than 2.5 for the together pattern (inside the interval everywhere): a plateau, no peak. The score measures a 10–25 year forecast; the published models that chose against it went smoother (UCERF3 Appendix M; werner_2011 p. 1635), and woessner_2013 pp. 3580–3581 treat short-test kernels as less representative at long return periods. Options: (a) n 10, power 2.5, one rule for shallow, intermediate and the pooled pattern; (b) n 5–10, power 2.0; (c) keep n 3, power 1.5. **Recommendation: (a)**, as it lies within the interval of the best for every pattern, design and magnitude; the maps and the coastal rates should be seen before it is fixed.
2. **Together or pooled.** Together (each class pattern × its full-catalogue rate) reproduces the observed share of the shallow area (25.3 % against 25.3 % observed); pooled gives it 22.4 %, because the split then follows the declustered events and the shallow class loses more to declustering (18 % against 4 %). **Recommendation: keep together** (the present structure); pooled as a tornado row if wanted. At Mw ≥ 6.5 the northern shallow area matches the observed rate (0.095 against 0.092 per year).
3. **In-slab fits below the observed Mw ≥ 6.5 rate.** With the magnitude-error count, the observed in-slab Mw ≥ 6.5 rate is 0.735 per year, the fits give 0.606 (−18 %; intermediate Mw ≥ 7 0.110 against 0.170). **Recommendation:** STATS checks the in-slab fits at Mw ≥ 6.5 and 7 against the counts (as D-STA-16 does for the interface at Mw ≥ 7 and 8) before is-05; IS does not change the rates.

### Requests for other sessions
- SETUP: PDFs of Werner et al. 2010 (Annals of Geophysics 53(3)), Kagan & Jackson 2010 (PAGEOPH, doi 10.1007/s00024-010-0074-4), Helmstetter & Werner 2012, Moschetti 2015, Rastin et al. 2022 (GNS SR 2021/51), Gerstenberger et al. 2024, Iturrieta et al. 2024, Field et al. 2013 UCERF3 Appendix M (USGS OFR 2013-1165), Petersen et al. 2014 (USGS OFR 2014-1091).
- HAZ: is-05 replaces is-04 as the in-slab sources (kernel n 7, power 2.0, floor 2.5 km).
- STATS: the in-slab fits against the observed Mw ≥ 6.5 and ≥ 7 counts with the magnitude-error count (question 3; numbers in `trials/pattern_large/fitcheck_classes.csv`).
- CAT (from the CAT note of 5 Dec): 1647 moves to the intermediate in-slab at cat-24; the shallow Mmax goes from 8.2 to 7.9.

### Learnings
- The kernel floor is the location error (helmstetter_2006 p. 91; helmstetter_2007 preprint p. 4; werner_2011 p. 1631); only n, and here the power, are fitted.
- n and power trade off: a steeper kernel wants more neighbours, and the peaks are close in height.
- A likelihood score on a 10–25 year target period favours patterns tuned to that period; published models chose smoother values for long-term use.
- The n–power likelihood surface of an adaptive power-law kernel has one peak and a long flat ridge toward large power (the Gaussian limit); fix the power and fit n, or read the peak off the surface.
- Steep kernel powers underflow in single precision; evaluate the kernel in log space.

### Left to do
- is-05 is built; HAZ reruns the in-slab hazard on it.
- The exact peak of the n–power surface (fine grid n 3–15, power 1.5–2.8) if wanted; stopped on 5 Dec.
- Whether the southern shallow area holds more aftershocks than the northern one (the likely reason for the ±10 % at Mw ≥ 5); not checked.
- After Pablo's choice: is-05 with the chosen rule and the present pattern as a tornado row.


## Brief IS_06 (6 Dec): `is-06`, the in-slab sources on the updated base

**Start after STATS_09 is reported.**

**Read first:** `orchestration/DECISIONS.md` (first block; D-IS-01, D-IS-02, D-IS-13, D-LT-09); Report STATS_09.

**Tasks.**
1. `is-05` rebuilt on `stats-13` as `runs/inslab/is-06`: the same kernel (n 7, power 2.0, floor 2.5 km), tree and rows.
2. Tornado rows (D-LT-09): add `from50` (the in-slab from 50 km down, D-IS-13; as the haz-07 trial row) and the catalogue row for the ± 20 km band (`stats-15`) beside `nll` (`stats-14`). No pooled row, no old-kernel row.
3. Checks as is-05; against is-05: class rates, the shallow Mmax (7.9 now, 1647 moved), the coastal cells of IS_05.

**Report:** below this brief. Last chat line: "Report written to `orchestration/IS.md`."

## Report IS_06 (6 Dec): `is-06` on the updated base

### Done
- **1. `is-06`**, built on `stats-13` / `cat-27` with the same kernel (n 7, power 2.0, floor 2.5 km), tree and rows as is-05.
  - 3 tree paths and 22 tornado rows, 25 branches and 50 files in all.
  - OpenQuake check clean: rates agree to 3e-7; every weight sums to 1; no hypocentre lies outside its zone; first magnitude 5.0.
  - The depth model is unchanged: zone fraction 0.4387, one layer 0.2193.
- **2. Tornado rows (D-LT-09).**
  - **`crop_from50`, the in-slab from 50 km down (D-IS-13).** The new option `crop` in `config/model.yaml`, reference `none`.
    - Each cell keeps its hypocentres at 50 km and deeper, its rates are multiplied by the weight left there, and its weights are renormalised. Cells with nothing left are dropped: 17 890 → 15 169.
    - This is the haz-07 trial (`trials/inslab_coast/cut.py`), now built inside `build.py`.
  - **`cat_band20`, the ± 20 km band:** `stats-15` / `cat-30`, next to `cat_nll` (`stats-14` / `cat-29`).
    - `config/inslab.yaml`: the old `nll:` entry is now `catalogues: {nll, band20}`.
    - `common.runs` reads any row named there.
  - No pooled row and no old-kernel row.
- **3. Checks against is-05** (the reference branch). Only the shallow in-slab moves, by 1647 (now intermediate):

  | class | b | Mmax | N(≥ 5) | N(≥ 6) | N(≥ 7) | N(≥ 8) |
  |---|---|---|---|---|---|---|
  | shallow | 1.141 → 1.139 | **8.2 → 7.9** | −0.04 % | +0.3 % | −3.3 % | **−74 %** |
  | intermediate | 1.177 | 8.2 | 0 | 0 | 0 | 0 |
  | Jujuy nest | 1.209 | 7.4 | 0 | 0 | 0 | |

  **In-slab rate within 50 km of the coastal sites of IS_05**, from the source files:

  | site | Mw ≥ 5, is-05 → is-06 | `from50` | `nll` | `band20` |
  |---|---|---|---|---|
  | Fray Jorge coast | 0.460 → 0.460 (+0.1 %) | −64 % | +2 % | −36 % |
  | Huasco coast | 0.428 → 0.428 (+0.1 %) | −62 % | +18 % | −21 % |
  | Mejillones | 0.221 → 0.221 (+0.1 %) | −60 % | +4 % | −24 % |
  | Valparaíso | 0.277 → 0.277 (+0.1 %) | −59 % | +1 % | −43 % |
  | Calama | 1.024 → 1.024 (0 %) | 0 | 0 | 0 |

  - At Mw ≥ 6.5 the changes are the same, except `band20`: −11 to −37 %.
  - Class totals of the rows, N(≥ 5) per year:
    - shallow: reference 8.77, `from50` 3.66, `band20` 6.68, `nll` 8.98;
    - intermediate: 25.50, `from50` 25.17, `band20` 25.42, `nll` 25.51.
- **Tests:** `tests/test_inslab.py` passes (4). New test `test_crop_keeps_the_rate_below_the_cut`: the rate kept and the renormalised weights of the crop.

### Outputs (run ids, paths)
- `runs/inslab/is-06/` (tables/, nrml/, figs/, run.yaml). Logs `runs/inslab/is-06.log`, `is-06_oqcheck.log`, `is-06_figs.log`.
- Code: `src/psha9/inslab/build.py` (`hypo` returns the fraction kept; the crop; labels), `src/psha9/inslab/common.py` (`runs`).
- Config: `config/inslab.yaml` (is-06, stats-13, cat-27, `catalogues`), `config/model.yaml` (`crop`, `cat: [nll, band20]`).
- Test: `tests/test_inslab.py`.
- `trials/base_update/check_is06.py` → `check_is06_classes.csv`, `check_is06_sites.csv`, `check_is06.log` (trial, not used).

### Figures to look at
- `runs/inslab/is-06/figs/mfd_sources.png` against is-05's: the shallow MFD now ends at 7.9. The other figures should match is-05.

### Decisions with Pablo (in his words)
- D-LT-09 (6 Dec): `from50` added, "This helps to explain why the huge difference with CSN". No pooled row; no old-kernel row ("no tornado row, keep it as is").

### Defaults taken
- The crop applies to the nest file too, as the trial did. Nothing there is shallower than 50 km, so the nest is unchanged.
- The tornado row id is `crop_from50`: the build names rows by option and value.
- The `nll` entry of `config/inslab.yaml` became `catalogues: {nll, band20}`. The run.yaml key `reads_nll` became `reads_rows`.

### Questions for Pablo
- None.

### Requests for other sessions
- HAZ: run the in-slab on `is-06`: the tree, and the tornado rows from `nrml/tornado.json`, including `crop_from50` and `cat_band20`.

### Learnings
- On the coast, 59–64 % of the in-slab rate within 50 km sits above 50 km, and the ± 20 km band takes 21–43 % of it. The coastal in-slab hazard depends mostly on how the band around the slab top is split.

### Left to do
- Nothing in IS. HAZ runs next on is-06.

## Report METHODS_02 (6 Dec): the in-slab method note
- **Written:** `docs/methods/INSLAB.md`, for `is-06`, with four parts:
  - the method: area and sub-classes, rates w / (t_end − T_c(m)), the kernel and its choice (IS_05 surface), together against pooled, the depth model, nodal planes, Mmax, scaling, sources, tree and tornado with `crop_from50`;
  - the flags;
  - a rules table of 17 rows;
  - the tried-and-dropped pointers (entries 37, 45, 65–71, 112).
- **Flags found:**
  1. D-IS-06 says the lists start at "Mw 5.5"; `is-06` starts them at 5.0. The 5.5 is the tornado jobs' `minimum_magnitude`.
  2. The nodal planes are assigned per cell by its slab top (≤ 50 km shallow planes), not per sub-class's rate share. Not measured.
  3. D-IS-04 points to `stats-11/depth_cells.csv`; the sources use IS's own smoothing of the STATS events. The slice weights differ by a median 0.03, at most 0.38.
  4. D-IS-13's numbers (2 780 sources, PGA −18 to −57 %) come from the `is-04` trial. In `is-06` the crop empties 2 721 cells, and its PGA effect is for HAZ.
  5. The D-IS-01 and D-IS-02 effects were measured on `stats-11`, not rerun. Expected to hold: the class rates moved only by 1647.
- **Nothing rerun.** No code, config or data changed.
