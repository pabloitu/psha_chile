# CAT session

Final catalogue `cat-22` / `cat-23`; NonLinLoc tornado row `cat-24` / `cat-25` (D-ORC-05). Briefs and reports in `orchestration/archive/`: CAT_1 to CAT_4, CAT_5 (NonLinLoc alternative, first build), CAT_6 (CAT_06, the final catalogue, and the NonLinLoc row on the final recipe).

## Brief CAT_08 (29 Nov): the Antarctic interface, classified against a plane. Prepared now, applied at the next base update

**Goal:** replace the position-only rule of the Antarctic interface by the same kind of rule as the Nazca interface: an event is interface when its depth agrees with the plane. Prepare the plane, the rule and the numbers now, as a trial and a settings overlay, so that the next base update (DATA, CAT, STATS in one pass; not now) only switches it on. `cat-22` / `cat-23` and every run stay as they are.

**What was found (figure 39 N of the audit, 29 Nov).** The rule in `config/catalog.yaml` (`classify.interface.antarctic`) makes an event Antarctic interface, weight 1, if it lies south of 45.55° S, within 150 km east of the AN\SA trench, is not deeper than 60 km or has no depth, and has no mechanism other than reverse. It runs before the crustal rule and never compares the depth with a plane. The Antarctic plane of DATA dips 30° from 5 to 50 km and reaches only about 80 km from the trench. So 22 of the 47 events of the class (Mw ≥ 4.5) lie beyond the plane; on or near the Taitao peninsula: 1959-09-04 Mw 5.8 (no depth, 108 km from the trench), 1960-06-02 Mw 6.6 (18 km deep, 131 km), 1960-07-02 Mw 5.6 (no depth, 117 km), 1999-05-01 Mw 5.0 (24 km, 147 km). The rule came from psha_chile8 (there from 46.15° S) and was never decided by Pablo. The Antarctic source takes its rate from the plate budget, not from these events (D-IF-10); what is wrong is the label in the published catalogue, and the crustal class loses the events.

**Pablo's direction (29 Nov), in his words:**
- "I just need to make a rule consistent with the observation."
- "The antarctic subduction plane is mysterious, im just making an educated guess. The same goes with the geometry with the Triple Junction, and how the slabs connect to it. It's a science question im not answering."
- "I would be completely okay with starting the ant. interface more south than it is actually."
- "We could do it less steep (similar dip angle to nazca), and not go so deep (e.g., only until 50km depth)."
- "Forget about the 150km-inland rule."
- "Probably we change almost nothing, but we might wanna be thorough with the classifications therein."

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (D-ORC-05, D-DAT-02, D-CLS-01, 03, 04, 06, 07, 09, 12, D-IF-10); `docs/methods/CLASSIFICATION.md` (rules 1–2, row 11, the limitation on the Antarctic band); `src/psha9/catalog/classify.py` (`geometry`, `classify`, `subs`); `config/catalog.yaml`; how DATA builds the Antarctic plane (`src/psha9/data_processing/`, `runs/data/data-09`); `orchestration/CAT_5.md` for the overlay mechanism (`PSHA9_CATALOG_ALT`).

**Design to build (the simplest consistent one):** treat the Antarctic plane as the slab top south of the Nazca interface, so every existing rule applies to it unchanged and the special rule disappears.
1. Plane: on the PB2002 AN\SA trench, top at the trench at 5 km as now, bottom at 50 km, dip like the southern Nazca interface: the mean dip of the Slab2 top between the edge and 50 km over the southernmost rows of seg1 (report the value and the rows). Its downdip limit is the 50 km contour; there is no slab east of it.
2. Classification on that plane, as for Nazca: interface within ± 15 km of the plane with the depth error (D-CLS-03); crustal above; the mechanism test of D-CLS-04 with the plane's own strike and dip and the AN–SA convergence direction of PB2002 (bird_2002 p. 6) in place of 257°; events without a usable depth by the shares rule of D-CLS-06 with the southern bins; events east of the plane's footprint have no slab under them and are crustal by the existing rule; the outer-rise and Scotia rules of D-CLS-09 unchanged. The settings `width`, `z` and `rake` of `classify.interface.antarctic` go away; `south_lat` only names the sub-class (D-CLS-07).
3. Northern start of the plane: build and compare three cases: 45.55° S (as now, where Slab2 and the Nazca footprints end), 46.2° S (about the triple junction), and south of the Taitao peninsula (about 47.0° S). North of the start and south of 45.55° S there is no slab surface: events there are crustal or outer rise by the existing rules.

**Tasks (all in `trials/antarctic_rule/`; trial, not used):**
1. Build the three trial planes (a geojson and the surface each; not in `data/raw/shapes/`). Report per case: dip, downdip width, fault-surface area, against the current plane (30°, about 80 km, 66 065 km²).
2. Classify `cat-22` with the new rule for each case, through a settings overlay (`config/catalog_antarctic.yaml`, read with `PSHA9_CATALOG_ALT`) and a switch in `classify.py` that is off by default, so `cat-23` is reproduced exactly when it is off (check it).
3. Table of every event of Mw ≥ 4.5 south of 45.0° S whose class weights change in any case: date, Mw, depth and its error, distance to the trench, depth of the plane under it, old weights, new weights and rule, mechanism if any, and the crustal sub-class it lands in. Mark the events that fall inside a fit window (crustal Mw ≥ 5 from 1976, Mw ≥ 7.5 from 1905; in-slab from 1964) or the crustal pattern.
4. Class totals south of 45° S per case, and the crustal units that gain events: how many weighted events enter each fit.
5. One map per case in the frame of figure 39 N (events by new class, the plane's footprint and its 50 km contour, the western edge, on `basemap_gray.tif` without the drawn trench), next to the current one; and one section across Taitao (about 46.4° S) with the events, their depth errors, the current 30° plane and the new plane.
6. Consequences downstream, as numbers only (nothing rerun): the Antarctic budget χ μ A v with each case's area against the current one (χ 0.5, 1.82 cm/yr; a gentler dip widens the plane, so the area and the rate of the Antarctic source rise in proportion), and the Mmax the new area holds (Strasser) against 8.5.

**Questions for Pablo (after the tables and maps exist; one at a time, each with your recommendation and where it is weak):**
1. The northern start: 45.55° S, 46.2° S or about 47.0° S.
2. The dip: the southern-Nazca value, or another.
3. Events below the band (deeper than the plane + 15 km), if there are any: in-slab with no source, or crustal. Show them first.
4. The 1960-06-02 Mw 6.6 and the other Taitao events: what the rule gives them, and whether any needs an own-criterion row in the overrides file.

**Defaults (list under "Defaults taken"):** band ± 15 km and every other number as for Nazca; top at the trench at 5 km; the three start latitudes above; the overlay and the switch as the way to keep it ready.

**For the next base update (write it under Requests, do not do it):** DATA builds the chosen plane in place of the 30° one (`data/raw/shapes` and the run), CAT switches the rule on, STATS recomputes the Antarctic budget rows and the crustal fits, IF rebuilds the Antarctic source; DECISIONS D-IF-10, D-CLS-07, D-CLS-13 and the method note get the new wording.

**Out of scope:** any change to `cat-22` / `cat-23`, `data/raw`, the runs, or another rule of the classification; the tectonic question of how the slabs connect at the triple junction.

**Time:** minutes per classification; no long run.

**Report:** below this brief, with the headings of CLAUDE.md; Pablo's answers in his words as he gives them. Last chat line: "Report written to `orchestration/CAT.md`."

## Report CAT_08 (29 Nov)

### Done
- Switch in `src/psha9/catalog/classify.py`, off by default: with `classify.interface.antarctic.plane` set, the Antarctic plane is the slab top where Slab2 has none south of 45.55° S (`an_plane`, `an_at`: PB2002 AN\SA from `lat_north` south, top `z0` on the trench, dip, bottom 50 km, built with the DATA functions `trench` and `plane`); the mechanism test takes the plane's strike and dip and the slip of SA relative to AN from the PB2002 poles (`skew` takes an azimuth per event); the position rule (`an`) is off. Every other rule runs unchanged, except that on the plane no in-slab weight is given (Q3): what the depth or the shares put below the plane goes to interface, or to crustal where the mechanism rules the interface out. Overlay `config/catalog_antarctic.yaml` (`PSHA9_CATALOG_ALT`).
- Switch off: `cat-22` classified again equals `cat-23/classes.csv` byte for byte (200 400 events).
- Dip: the mean Slab2 dip from the edge to 50 km on seg1 44.10–43.10° S, the southernmost 21 rows where the Slab2 top reaches 50 km: 15.0° (secant 15.3°; 44.10–43.60° S 14.8°, 44.10–42.10° S 15.2°). South of 44.10° S Slab2 stops short of 50 km (at 45.55° S it reaches 11 km), so those rows cannot give a dip to 50 km.
- Three cases, dip 15°, top 5 km on the trench, bottom 50 km, start 45.55 / 46.2 / 47.0° S, classified from `cat-22`.

| | current | 45.55° S | 46.2° S | 47.0° S |
|---|---|---|---|---|
| dip | 30° | 15° | 15° | 15° |
| downdip width (map) | 90 km (78) | 174 km (168) | 174 km (168) | 174 km (168) |
| fault surface | 66 065 km² | 128 662 | 116 012 | 98 822 |
| area and budget against current | 1 | 1.95 | 1.76 | 1.50 |
| budget χ μ A v (χ 0.5, 1.82 cm/yr) | 1.80e19 N m/yr | 3.51e19 | 3.17e19 | 2.70e19 |
| Mmax the area holds (Strasser interface) | 8.52 | 8.76 | 8.73 | 8.67 |
| Mw ≥ 4.5 south of 45° S: Antarctic interface / in-slab / crustal (weights; no in-slab on the plane, Q3) | 47.0 / 0.8 / 105.2 | 37.6 / 0.8 / 114.7 | 30.3 / 0.8 / 121.9 | 24.5 / 0.8 / 127.8 |
| events Mw ≥ 4.5 south of 45° S whose weights change | | see `events_changed.csv` | | |
| crustal Mw ≥ 4.5 south of 45° S inside the fit tables (weighted; forearc + arc + backarc + Patagonia) | 37.2 | 39.2 | 40.2 | 41.8 |

- North of 45° S: the Antarctic events now count in the shares of the southern bin (38–58° S, slab top 0–60 km), so 108 events of Mw ≥ 4.5 without a depth change by at most 0.04 in a class weight (net 2.2 from interface to crustal).
- Outer rise unchanged (269.0) in every case.

### Outputs (run ids, paths)
- No run. Trial (trial, not used): `trials/antarctic_rule/`: `classify_cases.py` (off: the cat-23 check; on: the three cases), `analyse.py`, `figs.py`; `classes_<case>.csv`, `geometry_<case>.csv`, `class_shares_<case>.csv`; `planes.csv`, `planes.geojson` (footprint and 50 km contour per case), `plane_<case>_edges.csv` (the surface, 9 edges as DATA); `events_changed.csv` (every Mw ≥ 4.5 event south of 45° S whose weights change in any case, with the fit-window marks), `totals_south45.csv`, `crustal_fit_south45.csv`.
- Code: `src/psha9/catalog/classify.py` (switch), `config/catalog_antarctic.yaml` (overlay).

### Figures to look at
- `trials/antarctic_rule/maps_cases.png`: current rule and the three planes, frame of figure 39 N extended to 52.5° S, gray basemap without the trench; compare with `figures/analysis/39_zoom_45_47S.png`.
- `trials/antarctic_rule/section_taitao.png`: events within 0.25° of 46.4° S, depth errors, the 30° and 15° planes, the ± 15 km band.

### Decisions with Pablo (in his words)
- Q1 and Q2, start and dip: "yes, 46.2 with 15°." The plane starts at 46.2° S (about the triple junction) with the southern-Nazca dip of 15°. Asked first whether the offshore events at 30–43 km were west of the trench: no, they lie 26–73 km landward of it, between the western edge and Taitao, at the triple junction; three have E–W strike-slip mechanisms about parallel to the Chile Rise transforms (2008-04-11, 2010-07-09, 2013-04-13). Asked whether 15° is too steep: the Slab2 dip from the edge to 50 km is 14.0° at Concepción and Arauco, 14.8–15.5° from Valparaíso to seg1, so 15° is the margin's value (14° would widen the plane by 7 %). Pablo noted the 1960-06-02 Mw 6.6 inside Taitao on the footprint (0.44 interface, 0.56 crustal at 46.2° S; also 1977-05-12 Mw 5.4, the same): left for Q4, not a change of the plane.

- Redraw the Slab2 tip or enlarge the Chile Rise inset for the triple-junction events (asked by Pablo, then): "limitation". Stated: the events at the triple junction with ridge-like E–W strike-slip mechanisms (2008-04-11, 2010-07-09, 2013-04-13; also 2007-10-15, 2011-10-07) stay forearc crustal (about 4 enter the forearc fit, about 2.4 % of its 164 weighted events); Slab2 ends short of 50 km south of 44.1° S (11 km at 45.55° S), so deeper events landward of it have no slab under them.
- Q3, events below the band: shown the in-slab weight under the plane (7.6 weighted events of Mw ≥ 4.5 at 46.2° S: 1.4 from two depths below the band, 2016-12-05 Mw 5.2 and 2011-09-05 Mw 4.6; 1.9 from depth errors; 4.3 from the shares of the southern bin). Pablo: "dont model inslab, just interface / crustal"; "below the interface should be just interface. Above, crustal". On the plane the in-slab part goes to interface; where the mechanism rules the interface out (D-CLS-04), to crustal (2016-12-05, strike-slip 307/41/−4, stays crustal as in cat-23). Switch off still equals cat-23 byte for byte.
- Q4, the Taitao events: "keep them by the rule". No own-criterion rows. At 46.2° S: 1960-06-02 Mw 6.6 interface 0.44 / crustal 0.56 (18 ± 20 km over the plane at 40 km; cifuentes_1989 p. 677 relocates it to 46.22° S, 74.22° W, M 6.1, no depth, no mechanism); 1977-05-12 Mw 5.4 0.44 / 0.56; 1999-05-01 Mw 5.0 0.16 / 0.84; 1963-05-19 Mw 6.4 and 1959-09-04 Mw 5.8 (no depth) 0.93 / 0.07 by the shares; 1960-07-02 Mw 5.6 crustal (north of the plane). None of the 1959–1963 events is inside a fit window or the crustal pattern.

### Defaults taken
- Band ± 15 km, interface top 60 km, mechanism tolerances and lift as for Nazca; top 5 km on the trench (brief).
- Dip rows: seg1 44.10–43.10° S (the southernmost rows where Slab2 reaches 50 km); 15.0°.
- The Antarctic events enter the shares base like every classified event (the rule unchanged), so the southern bin moves a little north of 45° S (above).
- Plane where Slab2 has no top; the plane has no thickness and no uncertainty (only the assigned depth of a hinted in-slab event would use them; none here).
- Mechanism slip: SA relative to AN, as 257° is SA relative to Nazca.
- Q3: the in-slab part of an event on the plane goes to crustal, not interface, where its mechanism rules the interface out.
- Fit windows marked by the STATS completeness tables (crustal units: Mw 5.0 from 1990, 5.1 from 1976, 7.5 from 1905; pattern: the margin table; in-slab from 1964).
- Overlay `classify.run: cat-26` (nothing written; the next base update names its run).

### Questions for Pablo
None: Q1–Q4 settled (above).

### Requests for other sessions
- Next base update (not done now): DATA builds the chosen plane (PB2002 AN\SA from 46.2° S, dip 15°, 5 to 50 km; surface 116 012 km², 1.76 × the current) in place of the 30° one (`data/raw/shapes` and the run; `config/data.yaml` `interface.antarctic`: lat_north −46.2, dip 15); CAT sets `classify.interface.antarctic` as in `config/catalog_antarctic.yaml` in `catalog.yaml`; STATS recomputes the Antarctic budget rows (area above) and the crustal fits; IF rebuilds the Antarctic source (budget 3.17e19 N m/yr against 1.80e19; the area holds Mw 8.73 by Strasser against Mmax 8.5); DECISIONS D-IF-10, D-CLS-07, D-CLS-13 and `docs/methods/CLASSIFICATION.md` (rule 2, row 11, the limitation) get the new wording, with two limitations: the triple-junction events with ridge-like strike-slip mechanisms stay forearc crustal; Slab2 ends short of 50 km south of 44.1° S.

### Learnings
- A rule by position (distance to the trench) labels events the geometry does not hold; classifying against a plane reuses every Nazca rule and leaves only the plane to choose.
- The Slab2 dip from the edge to 50 km is 14–15.5° along the whole margin; 15° is the margin's value, not a guess for the south.

### Left to do
- Nothing for this brief. Applying it is the next base update (Requests).
