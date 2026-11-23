# STATS session

Finished briefs and reports: `orchestration/archive/STATS_1.md` (STATS_01: `stats-01`, `stats-02`), `orchestration/archive/STATS_2.md` (STATS_02: `stats-03`, declustered fits and pads; STATS_03: `stats-04`, planes and depths).

## Brief STATS_04 (21 Nov): the whole STATS pipeline on the final catalogue and geometry

**Goal:** `runs/stats/stats-05`, one run that holds everything STATS makes, on `runs/catalog/cat-08` and `runs/data/data-08`: completeness, declustering, reference fits, declustered fits, pads, nodal planes, crustal cell classes, in-slab depth model. It brings in what was decided but not yet in the code, and the seven interface segments. A change run: the units and the classes changed, so the fits are new; compare with `stats-03` / `stats-04` and name the reasons.

**Read first:** `psha_chile9/CLAUDE.md`; in `orchestration/DECISIONS.md` the Statistics section, D-DAT-01, D-IF-03 (the seven segments), D-CLS-03 to 07, D-CR-01, D-CR-05, D-IS-04, D-IS-07, D-IS-08; the STATS_02 and STATS_03 reports (`orchestration/archive/STATS_2.md`: their decisions, the three figure fixes, the requests); the DATA_03 report's requests to STATS (`orchestration/archive/DATA_3.md`); QUESTIONS Q-15, Q-83.

**What changed upstream:**
- Catalogue `cat-08`: the CAT_04 settings (band ± 15 km, sharp end at 60 km, near-pass rule, crustal / in-slab boundary sharp at the slab top); against `cat-07` on the same geometry, Mw ≥ 4.5 interface 4 942 → 5 105, in-slab 8 844 → 8 738, crustal 1 275 → 1 217. Rounding stays as in `cat-08` (≥ 0.8 → 1); Q-83 goes into the next catalogue version, made by the CAT_04 session with the depth errors (Q-82) and the two 1918 rows, which STATS then takes as an update rerun.
- Geometry `data-08`: seven interface segments, seg1–seg7 from south to north (seg3 = 29.9–32, seg4 = 26–29.9, seg5 = 23.3–26, seg6 = 19.1–23.3, seg7 = 15.5–19.1° S); every family to 15.5° S; the crustal east side redrawn (the backarc smaller); Pablo's arc (the main cordillera).
- Decided, not yet in the code: the ESHM20 b rule (own b with ≥ 30 complete events, else the family b; D-STA-12); every crustal class adds the step 7.5 from 1905 (D-STA-05); nearest neighbour as the reference of the declustered branch (D-STA-13); the three figure fixes of STATS_02; the arc planes again (by position the arc is now mostly strike-slip).
- Basemap: `data/raw/basemaps/basemap_chile_2026-11-21/basemap_color_trench.tif` in `config/stats.yaml`.

**Tasks:**
0. Read `runs/catalog/cat-08` by name in `config/stats.yaml`, not "the newest catalogue": a CAT session may write a new catalogue run while this brief runs.
1. Code: the ESHM20 b rule, the crustal 7.5 step and the figure fixes into `run.py` / `extend.py` / `config/stats.yaml`; seven segments in the config; the completeness per segment band measured again on the new bands (D-STA-01, 02). One run folder `stats-05` for the three entry points (fits, extend, planes).
2. Run `stats-05` with every check figure of `stats-03` and `stats-04`.
3. Compare with `stats-03` / `stats-04` per unit (rate above 5.0, b, Mmax, N(≥ 7), the large-event check; planes; depth fractions): the old four segments against the new seven where they overlap, and the reason for each change larger than the bootstrap spread (geometry, classes, b rule, 7.5 step).

**Decided with Pablo in the session** (one at a time: what is done now, in plain terms; a comparison figure; a small table; the recommendation in two or three sentences; his answer under "Decisions with Pablo", in his words):
- a. Interface b with seven segments (Q-15, D-STA-12): which segments can hold their own b (the ESHM20 rule: ≥ 30 complete events), and what the small ones take (the margin b, or a b shared by neighbours). The three tree options (own / shared / margin) stay for the co-authors.
- b. The large-event checks per new segment, and any that fail.
- c. The arc planes after the redraw (D-CR-05).
- d. Anything in the comparison of task 3 that moves more than expected.

**Out of scope:** the moment rates (Q-53, Q-56) and the geodetic construction (T7): the next brief, on these fits; changes to the catalogue or the shapes; paper figures (FIG).

**Time:** `stats-01` took 16 minutes (Mc maps and declustering), the extensions 76 s, the planes and depths about 4 minutes. Estimate before the run and tell Pablo; over ten minutes in the background with a log.

**Done when:** `stats-05` exists with all its check figures and the comparison; a–d answered or listed as left to do.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report STATS_04 (22 Nov)

### Done
- Code (`src/psha9/stats/`):
  - `run.py`: the ESHM20 b rule (`rule`: own b with ≥ 30 complete events, else the family b; `n_complete`, `b_rule` in `fits.csv`) and the crustal step 7.5 from 1905 (`steps` in `table_of`). b-positive now carries a bootstrap 5–95 % interval and the pair count.
  - `extend.py`, `planes.py`: the three entry points write one run folder. A part refuses to run if its output is already there, and each adds its own `parts` entry to `run.yaml`.
  - `mech.py`: mechanism-only `parts` of a class. Events north of a latitude get their own nodal-plane table; the rates stay with the class.
  - Figures: the three STATS_02 fixes (full catalogue drawn last and listed first in `declustered_fmd`, b-positive error bars and pair counts in `declustered_scores`, pad axis 0.3–2.2). Grids sized to seven segments, maps to 15° S, the ternary grid sized to the classes.
  - Tests: `test_table_of_crustal_step`, `test_parts_split_by_latitude`. Stats tests pass (24).
- `config/stats.yaml`: cat-08 and data-08 named, seven segments, basemap of 21 Nov, `b_rule: {nmin: 30}`, crustal `steps: [[7.5, 1905]]`, arc `parts: {arc_north: -19.1}`, picks for the arc normal and for `arc_north`.
- Completeness measured again on the seven bands: seg1 5.0 from 2000, seg4 5.0 from 1980, the other segments 5.0 from 1964.
- Run `stats-05`: fits and extend took 12.5 min, planes and depths 148 s. The estimate given to Pablo was 25 min.
- Comparison with stats-03 / stats-04 per unit (task 3), and items a–d with Pablo.

**Results**
- **b rule:** every unit keeps its own b except Patagonia (9 complete events, family b). Own b seg1–7 = 0.918, 0.978, 0.915, 0.879, 0.823, 0.969, 0.940; margin 0.962.
- **Large-event checks:** every unit and every declustered branch passes at Mw ≥ 7 and ≥ 8. The stats-03 failure of 32–26° S is gone with the split into seg3 and seg4. Near the low edge: seg3 (9.6 fitted / 4.4 observed), seg4 (9.9 / 5.6), and Patagonia (passes by the half-event allowance).
- **Moves against stats-03:**

  | Unit | N≥5 | N≥7 | Reason |
  |---|---|---|---|
  | Old 26–17.1 vs seg5+6+7 | ×1.36 | ×1.26 | the area now reaches 15.5° S |
  | Interface, whole | ×1.13 | ×1.08 | the same extension |
  | In-slab intermediate | ×1.07, just outside the ±4 % band | n/a | in-slab also reaches 15.5° S |
  | Forearc | ×0.90 | n/a | redrawn classes and the CAT_04 boundary: 610 → 426 events |
  | Arc | n/a | ×0.79 | own b 1.09 (b rule) |
  | Backarc | n/a | ×1.30 | own b 0.95 (b rule) |
  | Patagonia | ×1.20 | n/a | the 7.5 step |

  Nearest neighbour moves the same way: interface ×1.18, forearc ×0.87.
- **Planes:**
  - Arc south of 19.1° S: strike-slip 0.89 (10/90/180), normal 0.11 (30/60/−125). The reverse share drops to 0.07, so reverse leaves the table.
  - `arc_north`: normal 0.53 (320/45/−75), strike-slip 0.47 (120/80/−15).
  - Forearc: normal 0.53, reverse 0.47 (was 0.38 / 0.62).
  - In-slab shallow: normal 0.55, reverse 0.45 (was 0.44 / 0.56).
- **Depths:** fractions unchanged (catalogue set 0.439, rh 0.475).

### Outputs (run ids, paths)
- `runs/stats/stats-05/` (reads cat-08, data-08): fits, declustered fits, pads, completeness, Mc, `npd*.csv`, `mech_events.csv`, `crustal_cell_class.csv`, `depth_*.csv`, `figs/`. `run.yaml` has `parts` for extend and planes.
- Logs: `runs/stats/stats-05.log`, `runs/stats/stats-05_planes.log`.
- Trials, not used:
  - `trials/stats04/quick/` (a short trial run);
  - `compare.py` with `compare_fits.csv`, `compare_npd.csv`, `compare_depth.csv`;
  - `a_bseg.py` / `.png` / `.csv`;
  - `c_arc.py` / `.png`, `c_planes.csv`, `c_fore_back.py` / `.png`, `c_balls.py` / `.png`;
  - `d_moves.py` / `.png`.

### Figures to look at
- `runs/stats/stats-05/figs/large_event_check.png` against stats-03: the 32–26° S failure is gone.
- `runs/stats/stats-05/figs/ternary.png` against stats-04: the new `arc_north` panel; the arc now strike-slip with a small normal type.
- `runs/stats/stats-05/figs/fmd_interface_segments.png`, `mc_time.png`: seven segments.
- `trials/stats04/a_bseg.png` (b per segment), `c_arc.png` (arc mechanisms, both runs), `d_moves.png` (rates against stats-03).

### Decisions with Pablo
- a. "I agree with the b handling. I understood your shared b analysis, but it is meant only for a test. It's too much of a detail. Great the results looks good."
- b. "I agree, go on with c"
- c. "Mmm, should we split the classess? (Only for the FM). It is true LOFS behave strike slip mostly, and Peru is a complete different region (by distance). Maybe same for forearc inland/offshore. It has the same logic as intraslab shallow/intermediate." After the data check: "Yes, split the arc at 19.1, keep the forearc". On the southern arc normal at 0.102: "Keep the rule! No need to change for that".
- d. "I agree"
- seg3 and seg4 near the low edge of the Mw ≥ 7 check: "It is what it is."
- Forearc and backarc picks after seeing the mean mechanisms (`trials/stats04/c_balls.png`, `c_fore_back.png`): "keep the picks as they are."

### Questions for Pablo
- None open.

### Requests for other sessions
- Source-model session: `npd.csv` has a new class `arc_north`. Arc sources north of 19.1° S take its planes, and the rest of the arc takes `arc`. The arc rates stay one class.
- CAT_04 session: the Q-83 catalogue version (rounding, depth errors Q-82, the two 1918 rows). STATS then reruns as an update.

### Learnings (proposed lines)
- A class can be split for mechanisms only (`planes.parts`), at an existing limit (here the seg6/seg7 line), when the parts differ in style and each has ≥ `min_n` by weight. Rates stay with the class.
- With one run folder for three entry points, each part refuses to run if its output exists, and adds its own `parts` entry to `run.yaml`.
- Extending the geometry north (17.1 → 15.5° S) raises the northern interface rates by about a third. Compare old and new over the same band before reading the moves as changes of method.

### Left to do
- The update rerun on the Q-83 catalogue version once CAT_04 writes it.
- Moment rates and geodetic construction (next brief, on stats-05).
