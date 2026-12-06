# STATS session

Closed (D-ORC-05). Final run `stats-11`; NonLinLoc tornado row `stats-12`. Briefs and reports in `orchestration/archive/`: STATS_1 to STATS_5, STATS_6 (STATS_07, the uncertainty of the fits, `stats-10`; STATS_08, the final fits).

Left for the paper: the uncertainty paragraph in plain words (drafts in `archive/STATS_6.md`).


## Brief STATS_09 (6 Dec): the base update, statistics part

**Kind:** two statistics runs on the new catalogue, after CAT_09. Pablo, 6 Dec: "Let's update then."

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (first block; Statistics, D-STA-*; D-IF-03, D-IF-10, D-IF-16); `orchestration/CAT.md` Report CAT_09; `orchestration/IF.md` Reports IF_08 and IF_12 (the six master units); `orchestration/archive/STATS_6.md` (the final run of 27 Nov).

**Tasks.**
1. `stats-13` on `cat-27` with the settings of `stats-11`, nothing else changed (same completeness rules, periods, fit floors, uncertainty methods).
2. Add one table: the seismic fits of the six master units of the interface (limits 19.1, 23.3, 25.5, 29.9, 37° S), each on the margin's completeness table, Mmax as in IF_07, with the same outputs as the other units (so `if-07` reads `master_own` from this run, not from `trials/master_segments/`). The seven old segments are no longer read by any source; keep or drop their tables, state which.
3. The Antarctic plane: its unit's rows on the new class and surface (D-CLS-14), so IF can recompute the coupling by Pablo's rule (D-IF-10).
4. `stats-14` on `cat-29`: the NonLinLoc twin, the same settings.
4b. `stats-15` on `cat-30` (CAT_10, the interface band at ± 20 km; a tornado row, a bound): the same settings. If `cat-30` is not there yet, do 1–4 and add this when it is.
5. Checks against `stats-11`: per unit N(≥ 5), N(≥ 7), N(≥ 8), b, Mmax; the effects CAT expected (interface N(≥ 8) about +0.9 %; shallow in-slab Mmax 7.9, its N(≥ 8) about −74 %); the Mw ≥ 7 and ≥ 8 checks of D-STA-16 on the margin and the six master units. Anything that moves outside its bootstrap spread is reported.

**Out of scope:** reopening any rule. The in-slab shortfall at Mw ≥ 6.5 found in IS_05 is already stated in the paper (D-STA-05, D-STA-16); not reopened.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/STATS.md`."

## Report STATS_09 (6 Dec)

### Done
- **Code** for tasks 2 and 3. Every other setting of `stats-11` is kept.
  - **Six master units of the interface**, `master1` (45.55–37° S) to `master6` (19.1–15.5° S), numbered south to north like the segments.
    - Limits are set in `config/stats.yaml`, `interface.master`: 37, 29.9, 25.5, 23.3, 19.1° S.
    - An interface event goes to the unit that holds its segment. seg5 is the only segment a limit cuts (at 25.5° S); its events go by the epicentre, an event on the limit to the south, as in IF_07.
    - Each unit has the margin's completeness table and its own fit, with the same outputs as every other unit: both shapes, the whole-sequence bootstrap, the Mw ≥ 7 and ≥ 8 checks, declustered and pad fits, the three uncertainty methods and their (a, b) branches.
  - **Mmax as in IF_07**: the larger of the largest weight-1 event + 0.2 and the magnitude whose median rupture fills the unit.
    - The filling magnitude inverts OpenQuake's `StrasserInterface` and is rounded to 0.1, as IF's area check does.
    - The surface is that of the segments' edge–50 km footprints, the same surface as the budget (D-IF-02). seg5 is shared by the map area of its footprint on each side of 25.5° S.
    - Filling magnitudes, south to north: 9.1, 9.0, 8.8, 8.4, 8.8, 8.8, the same as IF_07.
    - The master rows carry two new columns, `area_km2` and `m_fill`.
  - **Antarctic plane.** Its surface is now the plane of the catalogue's Antarctic class: read from the catalogue run's settings, built with DATA's own functions and edge spacing (D-CLS-14: from 46.2° S, dip 15°, 5–50 km).
    - 116 012 km², as CAT_08.
    - The edges are written into the run (`antarctic_plane_edges.csv`).
    - On `cat-23` the same code gives DATA's old plane, 66 065 km².
    - The Antarctic rows now also carry the events of the class since 1964 (`antarctic.count` in the settings).
  - **Check figure** `fmd_interface_master.png`: the segment figure, drawn for the master units.
  - **Test** `test_master_unit_of_segment_and_split` added; 34 statistics tests pass.
- **Check before the runs.** I ran the first stage on `cat-23` with 100 resamples, in the scratchpad, not kept.
  - The six master units reproduce the IF_08 trial (`trials/master_segments/own_units.csv`) exactly: events, b, Mmax, corner, N(≥ 5), N(≥ 7).
  - Every other unit equals `stats-11`.
- **Runs.**
  - `stats-13` on `cat-27`: 01:46–02:09.
  - `stats-14` on `cat-29`: 02:09–02:28.
  - `stats-15` on `cat-30`: 02:28–02:47.
  - The two twins take the completeness tables, Mc series and Mc map of `stats-13`, as `stats-12` took those of `stats-11`.
- **The seven segments: kept**, with their fits, Mc series, moment rates and moment-constrained rows.
  - No source reads them any more.
  - D-STA-16 and Report IF_12 cite them, and keeping them keeps the comparison with `stats-11` one to one.
  - Dropping them is one line of the settings.

**`stats-13` against `stats-11`** (full catalogue, tapered line). Only the two changes CAT expected leave the bootstrap spread.

| unit | b (sd) | N(≥ 5) | N(≥ 7) | N(≥ 8) | Mmax | outside the spread |
|---|---|---|---|---|---|---|
| margin | 0.959 → 0.957 (0.026) | 0.0 % | +0.7 % | **+1.0 %** (CAT: about +0.9 %) | 9.7 | no |
| seg1 | 0.861 → 0.844 (0.089) | +0.6 % | +8.9 % | +13 % | 9.7 | no |
| seg2 | 1.021 → 1.025 (0.058) | −0.1 % | −2.2 % | −3.2 % | 9.2 | no |
| seg3–seg7 | unchanged | | | | | |
| in-slab shallow | 1.141 → 1.139 (0.047) | 0.0 % | −3.3 % | **−74 %** (CAT: about −74 %) | **8.2 → 7.9** | Mmax, N(≥ 8), as expected |
| in-slab intermediate, Jujuy nest | unchanged | | | | 8.2, 7.4 | |
| crustal, all classes | 1.019 → 1.022 (0.075) | +0.8 % | −0.4 % | | 7.9 | no |
| forearc | 1.033 → 1.036 (0.078) | +0.6 % | −0.7 % | | 7.3 | no |
| arc | 1.083 → 1.094 (0.143) | +0.4 % | −4.3 % | | 7.7 | no |
| backarc | unchanged | | | | 7.7 | |
| Patagonia (crustal b) | 1.019 → 1.022 | +18 % | +17 % | | 7.9 | no |
| arc south of 38° S / forearc inland | 1.094 / 1.036 | +1.0 / 0.0 % | −3.6 / −1.2 % | | 7.7 / 7.3 | no |

Why each moves:
- **seg1 and the margin** gain from 1575 at Mw 9.0 (was 8.3).
- **seg2** loses from 1751 at Mw 8.5 (was 9.0). Its Mmax stays 9.2 because 1730 is Mw 9.0.
- **Shallow in-slab** loses 1647 (Mw 8.0), now intermediate at 97 km, so its largest weight-1 event is 1913 (Mw 7.7).
- **Intermediate in-slab** is unchanged. 1647 is before 1964, so it is outside the fit's table, and its Mmax was already 8.2 (1950, Mw 8.0).
- **Patagonia** gains the southern events that the plane class moved to crustal (CAT_09: +13 % at Mw ≥ 4.5). It is inside its spread.

**The six master units in `stats-13`** (tapered; checks inside the margin's table):

| unit | limits (° S) | events | b (sd) | Mmax: largest + 0.2 / filling | N(≥ 5) | N(≥ 7) | N(≥ 8) | Mw ≥ 7 expected / observed | Mw ≥ 8 expected / observed | (a, b) 95th / 5th |
|---|---|---|---|---|---|---|---|---|---|---|
| master1 | 45.55–37 | 233 | 0.864 (0.095) | **9.7** / 9.1 | 2.95 | 0.055 | 0.0075 | 9.0 / 11.7 | 2.2 / 3.1 | 23.6 |
| master2 | 37–29.9 | 1064 | 1.005 (0.037) | **9.2** / 9.0 | 13.64 | 0.133 | 0.0128 | 20.3 / 14.4 | 3.5 / 4.7 | 3.1 |
| master3 | 29.9–25.5 | 342 | 0.879 (0.040) | 8.7 / **8.8** | 4.11 | 0.072 | 0.0084 | 11.1 / 8.0 | 2.1 / 1.7 | 3.4 |
| master4 | 25.5–23.3 | 113 | 0.815 (0.082) | 8.2 / **8.4** | 1.54 | 0.035 | 0.0033 | 5.3 / 5.8 | 0.6 / 1.0 | 10.6 |
| master5 | 23.3–19.1 | 300 | 1.008 (0.065) | **9.1** / 8.8 | 4.07 | 0.039 | 0.0037 | 6.0 / 8.6 | 1.0 / 1.9 | 10.6 |
| master6 | 19.1–15.5 | 240 | 0.959 (0.063) | **9.2** / 8.8 | 2.98 | 0.036 | 0.0038 | 5.6 / 9.2 | 1.1 / 2.3 | 9.2 |

- Against the trial on `cat-23`, only two units move: master1, b 0.883 → 0.864 (1575), and master2, b 1.003 → 1.005 (1751).
- The last column is the whole-sequence branch width. The other two methods give 6.7 / 4.3 on master1 and 3.1–7.9 / 2.3–5.6 on the others.

**Large-event checks (D-STA-16).**
- The margin and the six master units pass at Mw ≥ 7 and ≥ 8 in all three runs. Margin in `stats-13`: Mw ≥ 7, 55.8 expected and 57.3 observed; Mw ≥ 8, 11.2 and 14.6.
- The seven segments pass as before (seg3 3.8 observed / 8.7 expected, seg4 6.6 / 10.5).
- **One check that passed now fails: the nearest-neighbour declustered margin at Mw ≥ 8, both shapes.** 8.5 / 8.3 events expected, 14.0 observed; the band reaches 13, and the check allows half an event, so 13.5.
  - It sat at the edge in `stats-11` (13.4).
  - **Cause, one event.** The margin's table counts Mw ≥ 8.5 from 1550 but Mw 7.5–8.4 only from 1830. At Mw 9.0, 1575 now enters the 1550 window with a magnitude-error weight of 0.83. 1751's weight falls from 0.83 to 0.59 (σ 0.3 → 0.5). Net +0.59 observed.
  - The Uhrhammer margin, which failed in `stats-11` (cut shape), now passes at the edge: 13.4 observed against 13.5.
  - The full-catalogue fits pass (14.6 against 6–17).
  - The nearest-neighbour row is a tornado row (`decl_nn`). I report the failure and change nothing.

**Interface numbers that `if-07` reads:**
- **Moment-constrained margin (coupling 0.8):** cap 9.484, unchanged; characteristic rate one per 1 140 yr → one per 1 178 yr; N(≥ 8) 0.0396 → 0.0400.
  - Record check: Mw ≥ 7.5 since 1830, 32.3 observed against 27.2 expected; Mw ≥ 8.5 since 1550, 8.3 against 6.5. In `stats-11`: 31.8 / 27.0 and 7.7 / 6.4.
- **Seismic margin fit:** releases 0.711 of the budget at coupling 0.8 (was 0.703), that is 0.569 of μ A v.
- **(a, b) branches of the margin:** 95th / 5th of N(≥ 8.8) is 2.10 (whole sequences; was 2.06), 2.10 (negative binomial), 1.68 (Poisson).

**Nodal planes and depth model:** no type weight moves by more than 0.005. The depth model is unchanged (fraction 0.4387, one layer 0.2193): it reads depths since 1990, which this update does not touch.

**Antarctic plane (task 3).** All rate values are at coupling 0.5; the 0.5 is only the reference value for the rule below.

| | `stats-11` | `stats-13` |
|---|---|---|
| plane | DATA, dip 30°, from 45.55° S | the class's, dip 15°, from 46.2° S |
| surface | 66 065 km² | **116 012 km²** (× 1.756) |
| budget at coupling 0.5 | 1.80e19 N m/yr | 3.17e19 N m/yr |
| b (seg1's, D-IF-10) | 0.861 | 0.844 |
| N(≥ 5) / N(≥ 6) / N(≥ 8) per year | 2.30 / 0.317 / 0.0042 | 3.67 / 0.525 / 0.0076 |
| trench-normal PB2002 rate on its trench | 1.82 cm/yr | 1.80 cm/yr (the setting 1.82 is kept) |
| class since 1964, Mw ≥ 5 | | 14 events, 10.9 weighted |
| class since 1964, Mw ≥ 6 | 1 event (2024-11-08) | 2 events, **1.03 weighted** |

- **The two Mw ≥ 6 events** in the class since 1964:
  - 2024-11-08, Mw 6.3: interface weight 0.97;
  - 1972-02-09, Mw 6.0, 27 km at 51.8° S: interface 0.07, crustal 0.93. It had no interface weight in `cat-23`.
- **For IF, arithmetic only.** D-IF-10's rule is one event of Mw ≥ 6 since 1964 on the 5 % tail, a Poisson mean of 4.74.
  - On these rows it gives a coupling of **0.072**. On the `stats-11` rows it gives 0.119, the 0.12 of D-IF-10.
  - The rule fixes the rate, not the coupling. So the larger plane lowers the coupling in proportion, and the Antarctic rate stays where it was: N(≥ 6) 0.075 per year on both bases.

**The twins.**
- **`stats-14` (NonLinLoc)**
  - Against `stats-12` (its old twin): the same moves as the reference, unit by unit.
  - Against `stats-13`: every unit stays inside its spread. The largest moves: master3 b −0.011 (sd 0.040) and N(≥ 5) −2.8 %; forearc b −0.008, N(≥ 5) −2.2 %; shallow in-slab +2.4 %.
  - The depth fraction is 0.4387 → 0.4543 and the shallow in-slab normal / reverse weights 0.51 / 0.49 → 0.50 / 0.50, both as in `stats-12`.
  - Every check of the margin, the master units and the segments passes; the nearest-neighbour margin, cut shape, fails at Mw ≥ 8 (8.4 expected, 14.0 observed), as in the reference.
- **`stats-15` (band ± 20 km)** against `stats-13`. It is a bound, so larger moves are expected.
  - **Interface:** b rises by 0.015–0.031 on every unit, inside the spread (sd 0.026–0.095); N(≥ 5) +6 to +13 %; N(≥ 7) −2 to +5 %; N(≥ 8) −8 to +2 %.
  - Margin: b 0.957 → 0.977, N(≥ 5) +10 %, N(≥ 7) +0.9 %, N(≥ 8) −3.5 %.
  - **Outside the spread:** shallow in-slab N(≥ 5) −24 % (b 1.139 → 1.102) and forearc N(≥ 5) −26 % (N(≥ 7) −22 %), as CAT_10's class totals.
  - Every Mw ≥ 7 and ≥ 8 check of the margin, the master units and the segments passes. Further moves:
    - Declustered margin at Mw ≥ 8: the nearest-neighbour row fails in both shapes (8.0 / 7.8 expected, 13.9 observed), and the Uhrhammer row, cut shape, fails too (7.4 / 13.3).
    - Moment-constrained margin: cap 9.484 → 9.489; characteristic rate one per 1 178 yr → one per 1 029 yr; N(≥ 8) −3 %.
    - Antarctic class (the band also applies on its plane): Mw ≥ 6 since 1964 weighs 1.25 (1972-02-09: 0.28). Its b (seg1's) is 0.868; N(≥ 6) is 0.569 per year at coupling 0.5.
    - Nodal planes: forearc normal / reverse 0.46 / 0.54 → 0.56 / 0.44; shallow in-slab 0.51 / 0.49 → 0.60 / 0.40. The band takes reverse events near the plate contact out of both classes.
    - Depth fraction 0.4387 → 0.4440.

### Outputs (run ids, paths)
- **Runs:**
  - `runs/stats/stats-13`: the reference; every source stage reads it.
  - `runs/stats/stats-14`: the NonLinLoc row.
  - `runs/stats/stats-15`: the ± 20 km band row.
  - Logs `runs/stats/stats-13.log`, `stats-14.log`, `stats-15.log`.
- **New in each run:** the master rows in every fit table (`fits.csv`, `fits_declustered.csv`, `fits_pad.csv`, the uncertainty columns, `fmd_counts.csv`, `fmd_bands.csv`, `fits_boot.npz`, `fits_cov.csv`); `antarctic_plane_edges.csv`; `figs/fmd_interface_master.png`. `if-07` reads `master_own` from `fits.csv`, units `master1`–`master6`.
- **Code:** `src/psha9/stats/run.py` (`master`, `masters`, `fills`, `units`, `load`, `top`, `row`), `geodetic.py` (`plane`; the class counts in `antarctic`), `figs.py` (`fig_segments` for any list of units); `tests/test_stats.py`.
- **Settings:** `config/stats.yaml` (run ids, `cat-27`, `interface.master`, `antarctic.count`), `config/stats_nll.yaml` (stats-14 on cat-29), `config/stats_band20.yaml` (new: stats-15 on cat-30).
- **Trial, not used** (`trials/base_update/`):
  - `run_stats.sh`, the runner of the three runs;
  - `compare_stats.py` → `compare_<new>_<old>.csv`, `checks_<run>.csv`, `failing_<run>.csv`, `compare_stats_*.log`.

### Figures to look at
- `runs/stats/stats-13/figs/fmd_interface_master.png`: the six master units. Compare with `trials/master_segments/fmd_own.png` (IF_08); only master1 and master2 move.
- `runs/stats/stats-13/figs/large_event_check.png` against `stats-11`'s: the master units, and the shallow in-slab without an expected Mw ≥ 8.
- `runs/stats/stats-13/figs/fmd_classes.png` against `stats-11`'s: shallow in-slab Mmax 7.9; Patagonia.
- `runs/stats/stats-13/figs/declustered_scores.png`: the nearest-neighbour margin at Mw ≥ 8.

### Decisions with Pablo (in his words)
- 6 Dec, in the brief: "Let's update then."
- 6 Dec, in the chat: "Keep every setting of stats-11; the only changes are the new catalogues and the master-unit table."

### Defaults taken
- The master-unit surfaces are STATS's own (the edge–50 km footprints of the budget), not IF's source meshes. The filling magnitudes are the same; the surfaces are within 2.5 % of IF_07's (147 250 against 143 803 km² for 45.55–37° S).
- seg5 is shared at 25.5° S by its footprint's map area (as IF_07's `strip`); its events go by the epicentre, an event on the limit to the south (as IF_07).
- Unit ids `master1`–`master6`, south to north.
- The master Mmax rule also applies to the pad rows: the larger of largest + pad and the filling magnitude.
- The seven segments are kept.
- The Antarctic surface is built from the catalogue run's plane, because DATA's `data-09` still holds the 30° plane. The edges go into the stats run.
- The Antarctic b stays seg1's (D-IF-10): 0.844 now.
- The Antarctic counts are events with an Antarctic interface weight, Mw ≥ 5 and ≥ 6, since 1964, weighted and in number.
- `stats-15` takes the completeness of `stats-13`, as the NonLinLoc row does. Completeness does not depend on the class (D-STA-01), so measuring again would give the same tables.
- The failing nearest-neighbour check is reported, not acted on, because it is a tornado row.

### Questions for Pablo
- None.
- Nothing in `stats-13` leaves its spread except the two changes CAT expected.
- The one check that flips (nearest-neighbour margin, Mw ≥ 8) is a tornado row moving half an event at its band edge.

### Requests for other sessions
- **Orchestrator.**
  - STATUS: `stats-13` replaces `stats-11` for every source stage; `stats-14` is the NonLinLoc row, `stats-15` the ± 20 km band row. D-IF-16 lists no band row yet; `stats-15` is ready for one.
  - DECISIONS, proposed (run `stats-13`):
    - D-STA-06: add "six master units of the interface (limits 37, 29.9, 25.5, 23.3, 19.1° S), own fits on the margin's table, Mmax the larger of the largest event + 0.2 and the magnitude that fills the unit; for the tornado row `master_own` (D-IF-03)".
    - D-STA-12, b:
      - margin 0.957;
      - master units 0.864, 1.005, 0.879, 0.815, 1.008, 0.959 (south to north);
      - seg1–seg7 0.844, 1.025, 0.927, 0.863, 0.818, 0.971, 0.932;
      - in-slab shallow 1.139, intermediate 1.177, nest 1.208;
      - forearc 1.036, arc 1.094, backarc 0.949, crustal family 1.022.
    - D-STA-16: "the margin and the six master units pass the Mw ≥ 7 and ≥ 8 checks; of the declustered rows only the nearest-neighbour margin fails at Mw ≥ 8, by half an event (8.5 expected, 14.0 observed), since 1575 at Mw 9.0 entered the 1550 window". The seg3 / seg4 sentence is unchanged.
    - D-STA-17: the margin releases 0.711 of the budget at coupling 0.8 (0.569 of μ A v).
    - D-IF-07: the margin's 95th / 5th is 2.10 / 2.10 / 1.68.
    - D-IF-10: surface 116 012 km², dip 15°, from 46.2° S (the plane of D-CLS-14); b of seg1 0.844; the coupling to recompute by its rule (the arithmetic above gives 0.072).
  - DATA's `data-09` still has the 30° plane. Either IF builds the Antarctic source on `stats-13/antarctic_plane_edges.csv`, or DATA writes the plane into a new run; the orchestrator chooses.
- **IF.** `if-07` reads `stats-13`:
  - the margin's fits and moment-constrained rows;
  - `master_own` from `master1`–`master6` (fits, declustered, pads, branches);
  - the Antarctic rows and edges, and the coupling by D-IF-10's rule;
  - `nll` from `stats-14`; the band row from `stats-15` if it is listed.
- **IS:** `stats-13` (shallow in-slab Mmax 7.9; depth model unchanged); the NonLinLoc depth model in `stats-14`; the band row in `stats-15`.
- **CR:** the `stats-13` crustal fits and regional units (Patagonia +18 %).
- **FIG:** the fit tables have six more interface units and two more columns; figure scripts that loop over every unit draw six more panels.

### Learnings (proposed lines)
- An override that moves a great historical event across the 8.5 step changes the Mw ≥ 8 record by a whole event (1575 at Mw 9.0 enters the 1550 window). A large-event check at its band edge flips with it.
- Pablo's rule for the Antarctic coupling fixes the rate, not the coupling: a 1.76 times larger plane lowers the coupling to about 0.07 and leaves the source rate where it was.

### Left to do
- Nothing for this brief.

## Note (6 Dec): the record of paths tried and dropped (Pablo's request in the chat, not a brief)

Pablo, 6 Dec: "There were some things that we tried out so hard and it led us to a negative results. So these are the things that are worth taking care of, just to be sure that we don't backtrack again on the same path, or that we have as a justification for criticisms from co-authors, or why have we taken the path we have chosen." His choices: all sessions; the code kept in git in place.

- **`docs/methods/TRIED_AND_DROPPED.md`** (new): 112 entries in ten areas, with an index.
  - Each entry gives the question, what was tried, the numbers that decided it, the rule instead (DECISIONS id) with Pablo's words where a report quotes them, and where the report, the scripts, the tables and the figures are. Each ends with a hidden source comment (file and line).
  - It was written from the session reports, DECISIONS and its history, the method notes and the trial docstrings, by four readers plus mine for the interface. Quotes and a sample of numbers were checked against the sources. 42 items the readers were unsure of are listed at the end.
- **`.gitignore`**: `trials/` replaced by rules that keep the 54 trial folders the record cites. Git keeps their scripts and notes and the 144 tables and figures the record names under 2 MB: 409 files, 27 MB.
  - Stays on this disk: OpenQuake jobs and source files, SHERIFS copies, catalogue builds, downloads, NonLinLoc data, and every output of the seven trials that read `data/restricted/`.
  - Only three arc drafts of `data_shapes` enter (D-DAT-04).
  - The old rule is in the history of `.gitignore`. Nothing is committed (Pablo commits).
- **Gaps found** (for the orchestrator; listed at the top of the record):
  - `DECLUSTERING_review.md` (cited by D-STA-07) is not on disk.
  - D-STA-14 has dropped out of `DECISIONS.md`.
  - `docs/methods/STATS.md` reads Albarello two ways.
  - Q-90 is still open in `QUESTIONS.md` although Pablo answered it (HAZ.md:849).
  - The `hg` and `mags` rows are not in D-IF-16, with no reason written.
- **Requests.** Orchestrator: add the record to the read-first lists of the briefs that propose alternatives, and keep it current when a path is dropped (one entry per decision).

## Report METHODS_02 (6 Dec): STATS part (by the IF session)

**Written.**
- **`docs/methods/STATS.md`**, brought up to date for `stats-13` and its twins, in the format of the brief:
  - Method: units with the six master units, completeness, fits (a table of every unit), the master units, declustering with the nearest-neighbour margin check, planes, depth model, moment budget, the Antarctic plane rows, (a, b) branches, the twins;
  - Flags; 40 rules; tried and not used (pointers #29–#57); an empty review section;
  - the review of 23–24 Nov and the final run of 27 Nov kept as the record (section 5).
- **`docs/methods/SEGMENTATION.md`**, rewritten as the record of the limits: the model is the full margin; the seven segments are kept as the record (STATS still fits them for D-STA-16); the segmented alternative is `master_own` (Taltal at 25.5° S); short rules table.

**Flags found** (details in the note, section 2):
1. D-STA-06 lists seg1–seg7 as the interface units; `stats-13` adds the six master units, and no source reads seg1–seg7.
2. D-STA-16 says only the Uhrhammer margin fails at Mw ≥ 8; in `stats-13` the nearest-neighbour margin fails and the Uhrhammer one passes.
3. D-STA-07 cites `DECLUSTERING_review.md`, which is not on disk.
4. The Antarctic surface counts the folds of the D-CLS-14 plane.
5. `STATS.md` read Albarello two ways (early by 53–123 years, and "late"); the psha_chile8 source was not checked.
6. D-STA-14 has dropped out of `DECISIONS.md`.
7. Numbers not reproduced: D-STA-12 (b values of `stats-11`), D-STA-17 (0.711, segments to 0.65), D-IF-07 (seg1 22.5 / 6.0 / 3.9), D-IF-10 (the old plane and b).

**Requests for other sessions.** Orchestrator: the wording of D-STA-06, D-STA-07, D-STA-12, D-STA-14 (restore, or point to `TRIED_AND_DROPPED.md`), D-STA-16 and D-STA-17 as in the flags.

## Addendum (6 Dec): `stats-16`, the historical completeness of Hakimhashemi–Grünthal (a tornado row)

Pablo, 6 Dec: "leave th HG for the tornado". Details in `orchestration/IF.md`, "Addendum to IF_13".
- **The run.** `runs/stats/stats-16` on `cat-27` (overlay `config/stats_hg.yaml`; log `runs/stats/stats-16.log`, 9 min).
  - Historical steps 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step.
  - The instrumental tables of `stats-13`.
- **Margin:** b 0.958 (was 0.957), N(≥ 8) −0.5 %.
- **Master units:** N(≥ 8) −11 % to +2 %, inside the spread.
- In-slab and crustal unchanged; every check of the margin passes.
