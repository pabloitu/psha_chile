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

## Report (3 Dec): the CSN's magnitudes against ours (HAZ_02 Q6, brief in `HAZ.md` "Requests", Pablo 3 Dec)

Report only; nothing in the catalogue changed. Their catalogue: `CAT_MASCSN26.csv` version 3, column `MWconv`. Ours: cat-23. Matching as `trials/interface_bridge/catalogue.py` `match`.

### Done
- **The 7 % does not come from the Mw ≥ 6 events.** In our margin fit (stats-11 completeness tables held, as HAZ ran it), the CSN Mw was put on one subset of the matched events at a time (`effect.csv`, figure panel c):

  | CSN Mw on | b | N(≥ 7) | N(≥ 8) | N(≥ 8.5) |
  |---|---|---|---|---|
  | none (cat-23) | 0.959 | 1 | 1 | 1 |
  | all matched (HAZ) | 1.005 | −10.5 % | −19.4 % | −23.0 % |
  | Mw < 6 only | 1.002 | −9.5 % | −18.1 % | −22.0 % |
  | Mw ≥ 6 only | 0.961 | −1.1 % | −1.5 % | −1.1 % |
  | the five great events only | 0.957 | +0.7 % | +1.1 % | +1.3 % |

  The change comes from events near the fit floor (Mw 5.0, complete from 1990). Among the matched interface events since 1990, 345 (weight 268) are below 5.0 in ours and at or above 5.0 in theirs; 191 (weight 136) cross the other way. Net, about +130 weighted events join the fit at Mw 5.0–5.1, so N(≥ 5) rises 11 % and b steepens. The crossings are between two conversions of non-moment magnitudes:

  | Ours → theirs | Up across 5.0 (weight, mean ΔMw) | Down across 5.0 (weight, mean ΔMw) |
  |---|---|---|
  | ISC MS → ISC mb (their Table 6) | 68, +0.29 | 49, −0.34 |
  | ISC mb → ISC mb | 43, +0.09 | |
  | ISC MS → ISC-GEM Mw (proxy) | 38, +0.47 | |
  | GUC ML → ISC mb | 34, +0.39 | 59, −0.55 |

  Ours: measured Mw first, else one value converted from the scale with the smallest scatter, using our own inverse regressions on Chilean pairs (D-MAG-02, D-MAG-07). Theirs: a hierarchy by agency and scale (Mw ISC-GEM / GCMT / GUC / NEIC, then Ms, then mb ISC, …) with orthogonal regressions (bravo_2026 p. 23, Table 6 p. 25, Table 7 p. 26). For an event of about Mw 5 with an ISC mb and an ISC MS, we convert the MS and they convert the mb. Above Mw 5 the two sides agree on average (Mw 5.0–5.9, both sides at or above 5.0: 1 199 events, mean ΔMw +0.02).

- **Point 1, the matched interface events of Mw ≥ 6** (435 events of interface weight > 0, sum 364; `groups.csv`, figure panels a, b). Mean ΔMw = their MWconv − our mw, weighted by interface weight:
  - By size: Mw 6–7: −0.016 (342 events); 7–8: −0.006 (66); ≥ 8: +0.054 (27). The −0.03 of HAZ is a mean over all matched events; on the interface events it is −0.016.
  - By period: before 1900 −0.004; 1900–1963 −0.009; 1964–1975 −0.001; 1976–1999 −0.011; 2000 on −0.014.
  - By group, from the same native value to different choices:

    | Ours × theirs | Events | Mean ΔMw | Where the difference comes from |
    |---|---|---|---|
    | measured (GCMT) × ISC-GEM / GCMT | 165 | +0.004 | none: the same moment (ISC-GEM takes GCMT), rounding |
    | ISC-GEM × ISC-GEM | 111 | −0.013 | none in general (24 % identical); version differences of ISC-GEM, up to ±0.2 |
    | Cabello (CERESIS) × SARAPRE64 | 56 | +0.005 | none: the same CERESIS value (70 % identical); two outliers (1831 6.52 → 7.37, 1575) |
    | Centennial × ISC-GEM | 40 | −0.056 | 1904–1975. Ours: a Centennial Ms or untyped value converted by Di Giacomo et al. 2015 (D-MAG-03 puts Centennial above an ISC-GEM proxy). Theirs: the ISC-GEM Mw, mostly a proxy. Scatter ±0.4, extremes 1925-05-15 7.1 → 6.31 and 1969-07-19 5.7 → 6.39 |
    | our conversion × ISC-GEM | 18 | −0.173 | From 1976. Ours: ISC mb or MS converted by our relations (D-MAG-02; ISC-GEM proxies are used only before 1976). Theirs: the ISC-GEM proxy Mw first (their Table 7). The 2010 Maule aftershocks dominate: ISC mb 6.22 → ours 6.9, ISC-GEM 6.51 |
    | Ruiz & Madariaga × ISC-GEM / CAT2025 / SARAPRE64 | 21 | +0.055 | Different literature values for historical and early events (1730, 1837, 1859, 1909, 1918, 1943, 1975 and the five below) |

- **Point 2, the five great events** (each value with its source; `matched.csv`):

  | Event | Ours | Theirs | Better supported |
  |---|---|---|---|
  | 1513 | 8.70 (Cabello 2025 from CERESIS-GEM; year only) | 7.7 | Neither number is measured. Comte & Pardo (comte_1991 pp. 30–31, Table I p. 39) give only a lower bound, Ms(l) > 7.7, from a rupture of at least 100 km; CERESIS gives 8.7 (Tavera et al. 2001, not read). Their MWconv is not a conversion: their `mag` keeps CERESIS 8.69 Mw, and MWconv carries their revision CAT2025, "Mw 7.7 … según Comte & Pardo (1991)" (bravo_2026 p. 26, item 1). They took the lower bound as the value. |
  | 1575 | 8.30 (Cabello, from Lomnitz's "8 to 8.5", lomnitz_2004 p. 370) | 9.0 (CAT2025, Hocking et al. 2021, not read; bravo_2026 p. 26 item 2, p. 48) | **Theirs.** Cisternas et al. find the 1575 effects "most nearly resemble those from 1960" (cisternas_2005 p. 404). Ruiz & Madariaga call it "a giant event similar to 1960" (ruiz_2018 p. 48), and their giants are at least 8.4 (p. 52). Ours, 8.25 dithered, is the old intensity estimate. |
  | 1751 | 9.00 (our `rm2018` table, note "~9", cited as "text 5.1; fig 2 bar") | 8.49 (SARA pre-1964) | **Theirs.** Ruiz & Madariaga give no magnitude for 1751: the text says only a rupture over 600 km (ruiz_2018 p. 47), and Fig. 2 (p. 39) draws it as a giant, at least 8.4 (p. 52). Our "~9" is not on those pages: an entry error in `data/raw/catalog/rm2018_2026-11-10_mags.csv`. Lomnitz gives 8.5 (lomnitz_2004 p. 371); the CSN text also uses M 8.5 (bravo_2026 p. 47). |
  | 1877 | 8.85 (the middle of "8.7–9.0", the estimates Ruiz & Madariaga review: Comte & Pardo 8.7, Kausel 8.9, Abe Mt 9.0; ruiz_2018 p. 43) | 8.6 ± 0.2 (CAT2025, "conciliación" of Carvajal et al. 2025 8.8–8.9 (not read) and Vigny & Klein 2022 ~8.5; bravo_2026 p. 27 item 8, p. 42) | **Split.** Vigny & Klein argue for about 8.5 from a rupture of about 250 km (vigny_2022 p. 1). The tide-gauge study (Carvajal 2025, not read) gives 8.8–8.9. Neither value is a measurement; ours is the middle of the older range. |
  | 1960-05-22 18:56, foreshock | 7.80 (Ruiz & Madariaga "7.8 (Ms)", taken as Mw, flag `rm18_ms`) | 8.6 (ISC-GEM; our ISC-GEM download has 8.72 ± 0.44, quality C, proxy `s=p`) | **Ours, with the larger σ.** The only published size is Ms 7.8 (cifuentes_1989 p. 668 and Table 1 p. 669; ruiz_2018 p. 50, citing Duda 1963 and Kanamori & Cipar 1974). No moment exists for this event. Kanamori & Cipar give a moment of 3.5 × 10^30 dyn cm for a slow precursor that starts at the foreshock time; it is not the foreshock itself (kanamori_1974 pp. 128, 133). The ISC-GEM value is a proxy from amplitudes taken during that precursor, with a ±0.44 error. |

- **Point 3, the 327 of their 1 165 events of Mw ≥ 6 without a match** (`unmatched.csv`):
  - 139 lie outside our box, all north of 15.5° S (Peru).
  - 80 are the same event in ours (same time, under 1 km apart) but without an Mw in ours, so the match, which needs a magnitude, cannot pair them. 77 are ISC-GEM supplementary events of 1904–1963: in our ISC-GEM download their Mw is blank, quality D, while the CSN gives them Mw 6–7. Two are Potin events of April 2014; one is CERESIS. Their interface weight in ours is 9.0, of which 0.61 is at Mw ≥ 7 after 1905. Mw < 7 counts only from 1964, so the fit is not touched.
  - 97 have no event in ours. 86 are CERESIS events of 1904–1963 (Mw 6.0–6.2 mostly): we read Cabello / CERESIS only before 1904 (D-CAT-02). Of Mw ≥ 7 there are four:
    - 1687-10-20, Mw 8.0 at 17° S 72° W: a CSN addition (bravo_2026 p. 26 item 3, from Comte & Pardo 1991 and Dorbath et al. 1990);
    - 1847-10-08, Mw 7.0 (CERESIS);
    - 1923-09-02, Mw 7.0 at 155 km depth (in-slab);
    - 1919-03-02 11:45, Mw 7.2: this one is in ours, at the Centennial epicentre 420 km away.

    None falls in a fit window: 7.5 counts from 1830, 8.5 from 1550, and 7.0 from 1905 needs the event to be interface.
  - 5 are duplicates in theirs: a second CSN row for one of our events (1821, 1831, 1868 twice, 1877).
  - 5 are beyond the windows: 1615 by one day; 1920, 1922, 1926 and 1931 by 400–800 km.
  - 1 other.

- **Point 4, recommendation per item, with the effect on our margin rates** (from `effect.csv`; the great events one at a time):

  | Item | Recommendation | Effect |
  |---|---|---|
  | Mw ≥ 6, same native value (GCMT, ISC-GEM, CERESIS groups) | keep | none |
  | Mw ≥ 6, Centennial × ISC-GEM proxy (1904–1975) | keep (D-MAG-03); the choice is a limitation | within the "Mw ≥ 6 only" row: N(≥ 8) −1.5 % for all Mw ≥ 6 together |
  | Mw ≥ 6, our conversion × ISC-GEM proxy (from 1976) | keep (D-MAG-02, 07); limitation | as above |
  | 1513 | keep 8.70; state as a limitation (no measured size; Comte & Pardo a lower bound) | none: before 1550, outside every fit window |
  | 1575 | override to Mw 9.0 with Hocking et al. 2021 once read (missing paper); until then keep and state | N(≥ 7) +0.8 %, N(≥ 8) +1.2 %, N(≥ 8.5) +1.4 % |
  | 1751 | override to Mw 8.5, lomnitz_2004 p. 371: our 9.0 is not in Ruiz & Madariaga | N(≥ 8) −0.3 %, N(≥ 8.5) −0.3 % |
  | 1877 | keep 8.85; state Vigny & Klein (~8.5) as a limitation | 8.6 would give −0.2 % |
  | 1960 foreshock | keep 7.8 (Ms) with its flag; state the ISC-GEM proxy 8.72 ± 0.44 | 8.6 would give +0.4 % |
  | Mw < 6, conversions at the fit floor | keep ours (a method decision, D-MAG-07). The CSN magnitudes are the −7 % of HAZ, so they are a row, not a correction: question 1 | the HAZ row: b 1.005, N(≥ 8) −19 % |

  With the two overrides (1575, 1751) the margin rates move by about +1 % at Mw ≥ 8, within the bootstrap spread.

### Outputs (run ids, paths)
- No run. `trials/csn_magnitudes/` (trial, not used):
  - `compare.py` → `matched.csv` (every CSN event of Mw ≥ 6 with its match), `groups.csv`;
  - `unmatched.py` → `unmatched.csv` (with `reason2`);
  - `below6.py` → `below6.csv`, `cross5.csv`;
  - `effect.py` → `effect.csv`;
  - `figs.py` → `dmw.png`.

### Figures to look at
- `trials/csn_magnitudes/dmw.png`:
  - a) ΔMw against time, by the source of our Mw, with the five great events labelled;
  - b) ΔMw by our source × their agency;
  - c) the change of our margin rates with the CSN Mw on each subset.

  Compare panel c with HAZ_02 Q6 (−7 % on the coast).

### Decisions with Pablo (in his words)
- 3 Dec, on all four points and the three questions: "Yes to all recommendations." So:
  - Q1: keep our conversions (D-MAG-07); the CSN magnitudes are a catalogue tornado row (HAZ_02 Q6 is that row).
  - Q2: 1751 to Mw 8.5 (lomnitz_2004 p. 371) through the overrides file; 1730 ("> 9.0", not in ruiz_2018) to be checked the same way.
  - Q3: 1575 to Mw 9.0 once Hocking et al. 2021 is read; until then 8.25 stays and is stated.
  - Keep the Mw ≥ 6 groups, 1513, 1877 and the 1960 foreshock, each stated as a limitation.

### Defaults taken
- Page numbers corrected later on 3 Dec, when the pages were checked for the 1730 work (journal pages, not PDF pages): ruiz_2018 pp. 43, 47, 50; lomnitz_2004 pp. 370 (1575), 371 (1751); cifuentes_1989 pp. 668–669; kanamori_1974 p. 133.
- "Interface in ours": interface weight > 0 in sub-class `interface`, weighted by that weight. Matching on Mw rounded to 0.1, as HAZ did; ΔMw on the unrounded values (ours dithered within the bin, D-MAG-08).
- The effect runs hold the stats-11 completeness tables, as `catalogue.py fixed` (HAZ's b 1.005 is reproduced).
- The CSN's ISC-GEM supplementary Mw (77 events) were not traced to an ISC-GEM version; our download has no Mw for them.

### Questions for Pablo
1. The CSN magnitudes move our interface rates through the conversions at Mw 4.5–5.1, not through the large events. Keep ours (D-MAG-07, our own relations on Chilean pairs) and carry the CSN magnitudes as a catalogue tornado row (HAZ's run is that row)? Recommendation: yes. Where it is weak: neither side has a measured Mw for these events. Our relations passed our acceptance tests (D-MAG-12), but that does not show theirs are wrong.
2. 1751 to Mw 8.5 (lomnitz_2004 p. 371) through the overrides file, as the correction of an entry not in its cited source? Recommendation: yes. The same check is needed for 1730: our table has "> 9.0" from Ruiz & Madariaga (CSN: 9.2, Carvajal 2017 and Udías 2012, not read). Corrected by the check of 3 Dec below: the paper does give "larger than M 9.0" for 1730 (ruiz_2018 p. 47).
3. 1575 to Mw 9.0 once Hocking et al. 2021 is read? Recommendation: yes. Until then, keep 8.25 and state it.

### Requests for other sessions
- SETUP or Pablo: the PDF of Hocking et al. 2021 (1575) and of Carvajal et al. 2025 (1877, 1868); both are cited by bravo_2026 pp. 26–27.
- HAZ: the −7 % of Q6 is the conversions near Mw 5. The great events and the Mw ≥ 6 differences change the margin rates by 1.5 % or less.

### Learnings
- A catalogue's magnitudes can move the interface rates through the events at the fit floor, not the large events. Compare conversions at Mw 4.5–5.5 before comparing great events.
- A value in a raw literature table needs its page. Our `rm2018` table carries "~9" for 1751, which the paper does not give; its "> 9.0" for 1730 is on ruiz_2018 p. 47.

### Left to do
- For the next catalogue run (a new cat run, not done here): the 1751 override row; the 1730 check; the 1575 override once Hocking et al. 2021 is in `refs/`. Expected effect on the margin rates about +1 % at Mw ≥ 8. For DECISIONS: the CSN-magnitudes tornado row and the stated limitations.

## Report (3 Dec, later): the CSN homogenisation dossier, 1730, the overrides of 1751 and 1575

Tasks from the orchestrator: (1) the dossier `orchestration/CAT_handoff_csn_homogenisation.md`; (2) 1730 against its source; (3) the overrides for the next catalogue run (D-CAT-26). Report only; no catalogue run.

### Done
- **(1) The CSN's homogenisation next to ours, Cabello and Candia.** Written into `docs/methods/CATALOGUE.md`, new section 4, with sources (`trials/csn_homogenisation/`):
  - Near Mw 5 (Mw 4.8–5.2, 1990 on), the value behind the Mw:
    - ours: GUC ML converted 23 %, ISC mb 19 %, GCMT 16 %, NEIC Mww 13 %, ISC MS 12 %;
    - CSN: ISC mb converted 49 %, ISC-GEM Mw 22 %, GUC Mw 12 %;
    - Candia: ComCat mb converted 62 %;
    - Cabello: not recorded per event in our copy.
  - An mb of 4.8 becomes Mw 4.79–4.95 by the published relations: CSN ISC 4.88, CSN NEIC 4.79, Candia 4.95, Cabello 4.93.
  - b over fit floors 4.7–5.8 (spread), each catalogue on its own events, 1976 on (2011 on): ours 0.08 (0.13), CSN 0.17 (0.18), Candia 0.14 (0.42), Cabello 0.24 (0.55).
  - The effect on our tables, each catalogue's Mw on our matched events (our classes, our margin fit, stats-11 tables held):

    | Mw of | b | N(≥ 8) | the same, Mw ≥ 6 only |
    |---|---|---|---|
    | ours | 0.959 | – | – |
    | Cabello | 1.035 | −25 % | −1 % |
    | Candia | 1.107 | −53 % | +2 % |
    | CSN | 1.005 | −19 % | −1.5 % |

    All three reach our rates through the events below Mw 6; on Mw ≥ 6 the four agree within 3 %.
  - The text is framed by method, as for Cabello and Candia; no catalogue is called wrong. The section says where no test decides: events near Mw 5 have no measured Mw.
- **(2) 1730.** Our "> 9.0" is in its source: "The inferred magnitude, for the modern authors, is larger than M 9.0 (Udías et al., 2012; Carvajal et al., 2017a)" (ruiz_2018 p. 47, section 5.1). The rm18 rule takes a bound as the value (flag `rm18_bound`, σ 0.3), so the catalogue has 9.0. The CSN's 9.2 is the middle of Carvajal et al. 2017a, 9.1–9.3 (bravo_2026 p. 26 item 5 and p. 46; Carvajal 2017a and Udías 2012 not read, not in `refs/`). Lomnitz gives 8.5 to 9 (lomnitz_2004 p. 371). Recommendation: no override; 9.0 is the stated bound, by the same rule as 1575 ("Mw > 9" → 9.0). Effect of 9.2 instead: below 0.5 % at Mw ≥ 8, as 1575 alone gives +1.2 % for a change of 0.75.
- **(3) Overrides prepared.** Two rows were added to `data/raw/catalog/manual/overrides_A6.csv` with status `proposed`. The build applies only `accepted` rows (`catalog/build.py` lines 29, 53; `match.py` 623), so cat-23 and every run are unchanged; `tests/test_catalog.py` passes. At the next catalogue run, set both to `accepted`.
  - `cl17510525053000` mw 9.0 → 8.5, σ 0.5 (historical value, D-MAG-10), Lomnitz (2004) p. 371, Table 1.
  - `cl15751216183000` mw 8.25 → 9.0, σ 0.3 (a stated bound, as the 1543 row), Hocking et al. (2021) p. 2 ("similar in size and extent to that in 1960") and p. 8 ("the 1575 and 1960 Mw > 9 earthquakes").

  Expected effect, from `trials/csn_magnitudes/effect.csv`: about +1 % at Mw ≥ 8 (1575 +1.2 %, 1751 −0.3 %).
- **Page corrections** in my report of 3 Dec (journal pages, now checked page by page): lomnitz_2004 1751 p. 371 (not 370), 1575 p. 370; ruiz_2018 1751 / 1730 p. 47, 1877 p. 43, foreshock p. 50; cifuentes_1989 pp. 668–669; kanamori_1974 p. 133. The 1730 claim of that report ("the paper gives no number either") is corrected there.

### Outputs (run ids, paths)
- No run. `trials/csn_homogenisation/` (trial, not used):
  - `compare.py` → `b_floor.csv`, `scale_near5.csv`, `effect.csv`, log `compare.log`;
  - `figs.py` → `compare.png`, a draft for FIG.
- `docs/methods/CATALOGUE.md` section 4.
- `data/raw/catalog/manual/overrides_A6.csv`: two `proposed` rows (the file's own record of changes).

### Figures to look at
- `trials/csn_homogenisation/compare.png`: b against the floor for the four catalogues, 1976 and 2011 on, and the change of N(≥ 8) with each catalogue's Mw on our events. Compare with topic 9 (`figures/catalog/mw_b_floor.py`, set aside by Pablo on 1 Dec in favour of 31 B / 32 G / 32 I).
- `trials/csn_magnitudes/dmw.png` (3 Dec).

### Decisions with Pablo (in his words)
- D-CAT-26 (3 Dec): "Correct both" (1751, 1575); the overrides are prepared and not run: +1 % at Mw ≥ 8 does not justify a new pass through STATS, IF, IS and HAZ on its own.
- 3 Dec, on the three parts of this report: "1. ok. 2. ok. 3. ok thanks". So: the comparison stands as written in CATALOGUE.md section 4; 1730 stays at Mw 9.0 (the bound of ruiz_2018 p. 47, the same rule as 1575; question 1 answered); the two override rows stay `proposed` until the next catalogue run.

### Defaults taken
- The overrides go into the overrides file as `proposed`, rather than into a separate file, so the next run only switches the status.
- σ of the two rows: 0.5 for 1751 (a historical intensity value, D-MAG-10), 0.3 for 1575 (a stated bound, as the 1543 row).
- Section 4 of CATALOGUE.md uses cat-23. The rest of the note describes cat-15 / cat-16; a sentence says so.
- The test "their Mw on our events" was run for all three catalogues, since Cabello and Candia match ours event by event (40 594 and 32 893 matched).

### Questions for Pablo
1. 1730: keep 9.0, the bound of ruiz_2018 p. 47 by the same rule as 1575? Or 9.2 (Carvajal et al. 2017a, to read first)? Recommendation: keep 9.0, one rule for bounds. Where it is weak: the CSN's 9.2 is the middle of a published range, and ours is the low end.

### Requests for other sessions
- FIG: register the comparison figure (draft `trials/csn_homogenisation/compare.png`; data `b_floor.csv`, `effect.csv`), with topic 9 or with 31 B / 32 G, as Pablo chooses. Also `trials/csn_magnitudes/dmw.png` if wanted for the supplement.
- Orchestrator: D-CAT-26 cites lomnitz_2004 p. 370 for 1751; the page is 371 (p. 370 is 1575). 1730: the decision text should read "in its source (ruiz_2018 p. 47, '> 9.0'), kept" if Pablo agrees to question 1.
- SETUP: add hocking_2021 to `docs/REFERENCES.md` and copy the PDF from `../refs/catalogs/hocking_etal_2021.pdf` to `refs/hocking_2021.pdf` (Hocking, E.P., Garrett, E., Aedo, D., Carvajal, M., Melnick, D. (2021). Communications Earth & Environment 2, 245; doi 10.1038/s43247-021-00319-z). Missing, cited through bravo_2026: Carvajal et al. 2017a (1730), Carvajal et al. 2025 (1877, 1868), Udías et al. 2012.

### Learnings
- On events of Mw ≥ 6, four independent homogenisations give our fit the same rates within 3 %. Below Mw 6, the choice of scale and relation moves the Mw ≥ 8 rate by 19–53 %. The fit floor, not the great events, is where catalogue choices matter.

### Left to do
- At the next catalogue run: set the two override rows to `accepted`. 1730: no row (kept at 9.0).


## Note (5 Dec): Santiago 1647, and the overrides for the next catalogue run

**Kind:** overrides prepared, no catalogue run.

1. **Santiago 1647** (HAZ_02 Q18; Pablo, 4 Dec: "Hay que sacar a Santiago de ese lugar"). In cat-23 it sits at Cabello's coarse 72.0° W, 33.0° S, offshore of Valparaíso, so its assigned depth (43 km) and the sub-class rule put it in the shallow in-slab and set the shallow Mmax (8.0 + 0.2). It is classed as an intermediate-depth in-slab event by ruiz_2018 p. 52. Prepare a `proposed` row in `overrides_A6.csv` placing it at its damage centre, Santiago, from a source that gives coordinates, with page; the depth by our rule for historical in-slab events at that place (state it); class unchanged. Candidate sources (HAZ, not read): Udías et al. 2012 (BSSA 102, 1639–1653; epicentre near Santiago); Lomnitz 1983 (BSSA 73, 885); Utsu's Catalog of Damaging Earthquakes (IISEE) and NOAA NCEI, 33.4° S, 70.6° W. lomnitz_2004 p. 370 gives no coordinates. Use what is held; downloads wait for Pablo, list them under Requests. Give the shallow and intermediate in-slab Mmax before and after.
2. **The same fault elsewhere.** List the historical events whose location is coarse (whole or half degrees, or a catalogue's default) and whose class, sub-class, segment or Mmax depends on that location. For each: the source of the location, a better one if held, and what would move. Recommend; prepare only rows with a read source.
3. **References.** In each override row and in `docs/methods/CATALOGUE.md`, the source cited is the one read, with page (D-CAT-26 for 1751: lomnitz_2004 p. 371). Add the catalogue references read and not yet listed (hocking_2021, and those of item 1 once read) to `docs/REFERENCES.md`.
4. **The list for the next run.** All `proposed` rows (1751, 1575, 1647, any from item 2), each with its expected effect on the tables of stats-11 (N(≥ 5), N(≥ 8) per class, the Mmax rows). The run itself (cat-24, then stats-12) waits for the orchestrator.

**Report:** below this note, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/CAT.md`."


## Report (5 Dec): Santiago 1647, coarse historical locations, the list for the next run

### Done
- **1. Santiago 1647.** Two `proposed` rows in `overrides_A6.csv` (lon, lat):
  - From cat-23: 72.0° W, 33.0° S (Cabello, CERESIS row), offshore of Valparaíso. The slab top there is 22 km, the assigned depth 43 km, so the event is shallow in-slab and sets the shallow Mmax (8.0 + 0.2).
  - To: 70.65° W, 33.44° S, Santiago, the place of the damage. lomnitz_2004 p. 370, Table 1: "about a thousand" killed in Santiago, rocks off Santa Lucía Hill, fissures in the main square; he also says the epicentre "remains unresolved". This is the 1768 precedent (Pica, place of the damage, not an epicentre).
  - Depth: no row. The rule for historical in-slab events with a literature class (`classify.assigned`: slab top + 0.30 of the thickness) gives 75.7 + 0.30 × 71.8 = **97 km** at Santiago. The rule recomputes this from the new position, and a depth row would wrongly mark it as measured.
  - Class: unchanged (in-slab, the existing `class_hint` row). The sub-class follows from the slab top (75.7 km > 50 km): **intermediate**, as ruiz_2018 p. 52 calls it.
  - The coordinates are of Santiago's main square. Udías et al. 2012, Lomnitz 1983, Utsu's catalogue and NOAA NCEI were **not read**: none is held, and the bravo_2026 report and the CSN catalogue have the same coarse point as ours. No held source gives coordinates for 1647.
  - **Mmax**, by the fit on cat-23 with the rows applied (`trials/cat_overrides/effect.py`):

    | | shallow in-slab | intermediate in-slab |
    |---|---|---|
    | Mmax now | 8.2 (1647, 8.0) | 8.2 (1950, 8.0) |
    | Mmax after | **7.9** (1913, 7.7) | 8.2 (1950 and 1647, 8.0) |
    | N(≥ 5) | +0.02 % | 0 |
    | N(≥ 8) | **−74 %** (0.0016 → 0.0004 per yr) | 0 |

    The intermediate N(≥ 5) does not move: 1647 is historical (complete only for Mw ≥ 8.5 from 1550), so it changes only which event sets the Mmax.
- **2. The same problem elsewhere.** cat-23 has 166 events before 1904 (164 Cabello, 2 overrides). 16 events sit on whole- or half-degree points (10 Cabello). Events of Mw ≥ 7 whose class, sub-class, segment or Mmax depends on such a point:

  | event | location (source) | what depends on it | better source held | recommendation |
  |---|---|---|---|---|
  | 1647 Santiago, 8.0 | 72.0 W 33.0 S (Cabello) | sub-class, shallow Mmax | lomnitz_2004 p. 370 (place) | row prepared (item 1) |
  | 1784 Arequipa, 8.4 | 72.0 W 16.5 S (Cabello) | segment (seg7); class is a hint | none | no row: well inside seg7, whose Mmax is set by 1868 (9.0) |
  | 1520, 7.4 | 74.0 W 40.0 S (Cabello) | class split (interface 0.48, shallow in-slab 0.52) by the depth-free share | none | no row; historical, below every Mmax and outside the fit windows |
  | 1817, 7.0 | 64.5 W 28.0 S (Cabello) | class (in-slab intermediate by the depth-free share under a 285 km slab top; the point alone decides) | none | no row; stated as a limitation |

  Checked and not coarse: the events that set the segment Mmax (1730 seg2, 1868 seg7, 1877 seg6) have Cabello points of two decimals, 0.5–1.5° from the segment borders. No other Mmax depends on a historical point.
- **3. References.**
  - `docs/REFERENCES.md`: hocking_2021 added; the PDF was copied from `../refs/catalogs/hocking_etal_2021.pdf` to `refs/hocking_2021.pdf`.
  - lomnitz_2004 and ruiz_2018 were already listed.
  - Override rows: 1751 cites lomnitz_2004 p. 371 (as D-CAT-26, corrected), 1575 hocking_2021 pp. 2, 8, and 1647 lomnitz_2004 p. 370.
  - The accepted 1647 `class_hint` row cited ruiz_2018 "p. 16", a PDF page; it now reads p. 52, the journal page. The value did not change.
  - `docs/methods/CATALOGUE.md` section 4 ("The great events"): a paragraph on 1647.
- **4. The list for the next run (cat-24, then stats-12).** All `proposed` rows, with their effect on the stats-11 fits (tapered; stats-11 completeness and b rules; no bootstrap; the cat-23 case reproduces stats-11 to the last digit):

  | row | interface N(≥ 8) | seg1 N(≥ 8) | seg2 N(≥ 8) | shallow in-slab N(≥ 8), Mmax | N(≥ 5), any unit |
  |---|---|---|---|---|---|
  | 1751 Mw 9.0 → 8.5 (lomnitz_2004 p. 371) | −0.3 % | 0 | −1.2 % | 0, 8.2 | 0 |
  | 1575 Mw 8.25 → 9.0 (hocking_2021 pp. 2, 8) | +1.2 % | +9.5 % (b 0.861 → 0.849) | 0 | 0, 8.2 | +0.3 % (seg1) |
  | 1647 to Santiago (lomnitz_2004 p. 370) | 0 | 0 | 0 | −74 %, 8.2 → 7.9 | 0 |
  | all three | +0.9 % | +9.5 % | −1.2 % | −74 %, 7.9 | +0.3 % (seg1) |

  Every Mmax not in the table is unchanged (interface 9.7, seg1 9.7, seg2 9.2, intermediate 8.2). For the run, set the four rows to `accepted`. `tests/test_catalog.py` passes with the new rows (they are not applied while `proposed`).

### Outputs (run ids, paths)
- No run.
- `data/raw/catalog/manual/overrides_A6.csv`: two `proposed` rows (1647 lon, lat), and the page of the 1647 `class_hint` row.
- `trials/cat_overrides/effect.py` → `effect.csv`, `effect.log` (trial, not used).
- `docs/REFERENCES.md` (hocking_2021); `refs/hocking_2021.pdf`; `docs/methods/CATALOGUE.md` section 4.

### Figures to look at
- None new. For the shallow Mmax, compare the stats-11 shallow in-slab FMD (`runs/stats/stats-11/figs/`) with 1647 removed from its tail.

### Decisions with Pablo (in his words)
- 4 Dec (HAZ_02 Q18): "Hay que sacar a Santiago de ese lugar." The row follows this; the run waits for the orchestrator.

### Defaults taken
- 1647 placed at Santiago's main square (70.65° W, 33.44° S), the place of the damage in lomnitz_2004 p. 370. This is the 1768 precedent; no held source gives an epicentre.
- No depth row for 1647. The depth rule gives 97 km at the new place.
- The 1647 `class_hint` row's page changed from 16 (PDF) to 52 (journal); the value is unchanged.
- hocking_2021 PDF copied into `refs/` (this was asked of SETUP on 3 Dec; done here because the brief asks to list it).
- Item 2 limited to Mw ≥ 7, where a class or an Mmax can matter.

### Questions for Pablo
- None. The shallow in-slab N(≥ 8) falls by 74 % with 1647 moved. This follows from Pablo's 4 Dec decision; the hazard effect shows at the next IS and HAZ runs.

### Requests for other sessions
- Orchestrator: four `proposed` rows wait for cat-24: 1751, 1575, 1647 lon and 1647 lat. The shallow in-slab Mmax goes from 8.2 to 7.9.
- SETUP (downloads, when Pablo agrees): Udías et al. 2012 (BSSA 102, 1639–1653; 1647, 1657, 1730, 1751), Lomnitz 1983 (BSSA 73, 885), Cisternas 2012 (XIII Congreso Geológico Chileno, 1647 as intraplate, pp. 1037–1039). If Udías et al. give an epicentre, it replaces the place of the damage.
- IS: the shallow in-slab Mmax becomes 7.9 at the next run, and 1647 moves to the intermediate set.

### Learnings
- A historical event on a coarse catalogue point can set an Mmax: 1647 at Cabello's offshore point set the shallow in-slab Mmax and four times its N(≥ 8). Check the event that sets each Mmax for its location source.

### Left to do
- At cat-24: set the four rows to `accepted`; then stats-12.
- 1647: replace the place of the damage with an epicentre if Udías et al. 2012 gives one.


## Brief CAT_09 (6 Dec): the base update, catalogue part

**Kind:** two catalogue runs, then their NonLinLoc twins. Pablo, 6 Dec: "Let's update then."

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (first block; D-ORC-05, D-CAT-26, D-CAT-27, D-CLS-14); your reports of 3 and 5 Dec above.

**Tasks.**
1. In `data/raw/catalog/manual/overrides_A6.csv` set the four `proposed` rows to `accepted`: 1751 (Mw 8.5), 1575 (Mw 9.0), 1647 lon and lat (Santiago).
2. Apply the Antarctic plane class decided on 29 Nov (D-CLS-14; the overlay `config/catalog_antarctic.yaml`) to the reference settings, so it is the rule and not an overlay.
3. Run the build and the classification on the next free ids: `cat-26` (build) and `cat-27` (classified). `cat-24` / `cat-25` stay as they are (the NonLinLoc row of the old base).
4. The NonLinLoc twin on the same recipe: `cat-28` / `cat-29` (the settings overlay `config/catalog_nll.yaml`, as CAT_06 did).
5. Checks against `cat-23`: class totals at Mw ≥ 4.5, 5, 6, 7 per class and sub-class; the events that change class or sub-class by more than 0.1 (list them); the Antarctic interface count and the events that leave it; 1647's sub-class (intermediate) and depth (97 km). Tests pass.

**Out of scope:** any other change; fits (STATS reads `cat-27` and `cat-29`).

**Questions for Pablo:** none expected; anything unexpected (a class total moving by more than about 2 % outside the south) is reported, not decided.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/CAT.md`."

## Report (6 Dec): CAT_09, the base update, catalogue part

### Done
- **1. Overrides.** The four `proposed` rows of `data/raw/catalog/manual/overrides_A6.csv` are now `accepted`: 1751 Mw 8.5, 1575 Mw 9.0, 1647 lon and lat. No `proposed` row is left. In cat-27:
  - 1751: Mw 9.0 → 8.5 (σ 0.3 → 0.5);
  - 1575: Mw 8.25 → 9.0 (σ 0.5 → 0.3);
  - 1647: at 70.65° W, 33.44° S, depth 97.3 km (the historical in-slab rule; slab top 75.8 km), sub-class **intermediate**, as asked. It was shallow at 43 km in cat-23.
- **2. Antarctic plane class (D-CLS-14) in the reference settings.**
  - In `config/catalog.yaml` (classify, interface), the `antarctic` entry is now the plane of `config/catalog_antarctic.yaml`: lat_north 46.2° S, dip 15°, top 5 km, bottom 50 km, PB2002 poles.
  - The position rule (width 150 km, z 60 km, rake) is removed.
  - The rule `antarctic` no longer appears in the run's rule counts; those events now go through the depth, share and no-slab rules on the plane.
- **3. Runs.** `cat-26` (build) and `cat-27` (classified). `cat-24` and `cat-25` are untouched.
- **4. NonLinLoc twin.** `cat-28` and `cat-29`, through `config/catalog_nll.yaml` with only its run ids moved to 28 / 29.
- **5. Checks.** `tests/test_catalog.py` (4) and `tests/test_classify.py` (9) pass.
  - **cat-27 against cat-23, summed class weights:**

    | class / sub-class | Mw ≥ 4.5 | Mw ≥ 5 | Mw ≥ 6 | Mw ≥ 7 |
    |---|---|---|---|---|
    | interface (Nazca) | 4925.6 → 4926.9 (0.0 %) | 2110.1 → 2111.0 | 394.7 → 395.2 | 88.5 → 88.6 |
    | Antarctic interface | **47.0 → 30.3 (−35.5 %)** | 21.0 → 14.9 (−29 %) | 4.0 → 3.2 (−19 %) | 0 → 0 |
    | in-slab, shallow | 1747.9 → 1744.7 (−0.2 %) | 663.6 → 661.6 | 90.9 → 89.6 (−1.5 %) | **15.0 → 13.9 (−7.4 %)** |
    | in-slab, intermediate | 5739.1 → 5740.0 | 1961.2 → 1962.2 | 263.9 → 264.9 (+0.4 %) | **49.8 → 50.8 (+2.0 %)** |
    | in-slab, Jujuy nest / deep focus | unchanged | unchanged | unchanged | unchanged |
    | crustal, forearc | 579.0 → 588.6 (+1.7 %) | 228.3 → 232.2 | 39.3 → 39.9 | 3.5 → 3.5 |
    | crustal, Patagonia | **42.0 → 47.6 (+13.4 %)** | 20.0 → 21.9 (+9.3 %) | 8.0 → 8.1 | 3.0 → 3.0 |
    | crustal, arc | 232.3 → 234.7 (+1.0 %) | 98.6 → 99.1 | 13.8 → 13.8 | 2.1 → 2.1 |
    | crustal, backarc / outside | unchanged | unchanged | unchanged | unchanged |
    | outer rise | unchanged | unchanged | unchanged | unchanged |
    | **all interface / in-slab / crustal** | −0.3 % / −0.0 % / +1.4 % | −0.2 / −0.0 / +1.1 % | −0.1 / −0.1 / +0.8 % | +0.1 / −0.2 / −0.0 % |

  - **Outside the south, a single event moves by more than 2 %: 1647**, Mw 8.0, from shallow to intermediate in-slab. This is the expected consequence of D-CAT-27, so I report it and do not decide anything on it.
  - The crustal forearc, Patagonia and arc gains all come from events south of 45.8° S. The tables `trials/base_update/check_cat-27_changed.csv` and `check_cat-27_totals.csv` list them.
  - **Events changing class or sub-class weight by more than 0.1 (Mw ≥ 4.5): 29.** 28 are south of 45° S; the other is 1647. The 28 southern events:
    - **Antarctic interface → crustal (weight 1.0):**
      - forearc crustal, 45.8–46.2° S: 1960-07-02 Mw 5.6, 1975-08-11 Mw 5.3, 2001-07-08 Mw 4.5, 2006-05-29 Mw 4.8, 2007-10-15 Mw 5.2, 2010-10-17 Mw 4.8, 2011-10-07 Mw 4.5, 2013-01-15 Mw 4.8. All lie north of 46.2° S, outside the plane (no-slab rules).
      - Patagonia crustal, near 52–53° S: 1970-07-26 Mw 4.8, 1979-06-06 Mw 5.6, 2014-07-26 Mw 4.5.
    - **Antarctic interface → mostly crustal, by depth on the plane:** 1999-05-01 Mw 5.0 (0.84), 2015-02-17 Mw 4.6 (0.85), 2019-02-17 Mw 4.6 (0.93), 2023-08-01 Mw 4.5 (0.80).
    - **Taitao, 1960-06-02 Mw 6.6:** interface 0.44, crustal 0.56, as D-CLS-14.
    - **Partial moves of 0.12–0.20 to crustal:**
      - by depth: 1960-05-23 Mw 6.1, 2019-05-31, 2023-07-31, 2026-02-14;
      - by the no-depth share: 1975-04-25, 1995-02-07, 2003-09-12, 2003-10-24, 2003-12-26, 2009-04-23, 2010-01-15.
    - **The other way:** 1977-05-12 Mw 5.4, arc crustal → Antarctic interface 0.44.
  - **Antarctic interface count:**
    - Mw ≥ 4.5: 47.0 → **30.3** weighted events, the number in D-CLS-14;
    - Mw ≥ 5: 21.0 → 14.9.
    - 38 events lose weight. Everything they lose goes to crustal (17.2 events); none goes to the Nazca interface, in-slab or outer rise.
    - Every Mw ≥ 6 event keeps most of its weight except Taitao:
      - 1959-09-04, 1960-05-25 and 1963-05-19: 0.93 each;
      - 1960-05-23: 0.84;
      - 2024-11-08 (Mw 6.3): **0.97**.
  - **cat-29 against cat-25** (the twin against the old twin): the same 29 events and the same Antarctic numbers (47.0 → 30.3). Every class total changes by the same percentage as above; 1647 is intermediate at 97.3 km.
  - **Magnitude sources at Mw ≥ 4.5:** `a6` 12 → 14 and `rm18` 26 → 25 (1751); `cabello` 152 → 151 (1575).

### Outputs (run ids, paths)
- `runs/catalog/cat-26/` (build) and `runs/catalog/cat-27/` (classified): the model catalogue. Logs `runs/catalog/cat-26.log`, `cat-27.log`, `cat-26_figs.log`, `cat-27_figs.log`.
- `runs/catalog/cat-28/` and `runs/catalog/cat-29/`: the NonLinLoc tornado row on the same recipe. Logs alongside.
- Settings:
  - `config/catalog.yaml`: run ids cat-26 / cat-27, the Antarctic plane;
  - `config/catalog_nll.yaml`: run ids cat-28 / cat-29;
  - `config/catalog_antarctic.yaml`: a first line saying it is applied and must not be run.
- `data/raw/catalog/manual/overrides_A6.csv`: four rows accepted.
- `trials/base_update/check_cat.py` → `check_cat-27*.csv/.log`, `check_cat-29*.csv/.log` (trial, not used).

### Figures to look at
- `runs/catalog/cat-27/figs/class_map.png` and `class_shares.png`, against cat-23's. Compare south of 45° S: the Antarctic band now follows the plane; the forearc events north of 46.2° S and the eastern Patagonia events are crustal. 1647 moves inland.
- `runs/catalog/cat-26/figs/`: should match cat-22 except for the three historical magnitudes. I did not open them for a pixel comparison.

### Decisions with Pablo (in his words)
- 6 Dec: "Let's update then."

### Defaults taken
- cat-29 is checked against cat-25, its old twin, rather than against cat-23. Comparing the twin with cat-23 would mix the NonLinLoc depths with this update.
- `config/catalog_antarctic.yaml` is kept as the record of CAT_08, with a first line saying it is applied. Its run id `cat-26` is now taken, so running it would overwrite the new build.
- The settings comment in `catalog.yaml` now cites D-CLS-14 and the same plane sources as the overlay.

### Questions for Pablo
- None.
- The only class total outside the south that moves by more than 2 % is in-slab at Mw ≥ 7: shallow −7.4 %, intermediate +2.0 %. This is 1647 alone, as D-CAT-27 decided.

### Requests for other sessions
- **STATS:** fit on `cat-27` (stats-13) and `cat-29` (stats-14).
  - The Antarctic interface now has 30.3 weighted events of Mw ≥ 4.5. The plane's surface is 1.76 × the old one (D-CLS-14), and the coupling 0.12 is recomputed by the rule of D-IF-10.
  - The shallow in-slab Mmax is now 7.9 (1913).
- **Orchestrator:** D-CLS-14 and D-CAT-26 / 27 are applied from cat-27.

### Learnings
- The plane class of the Antarctic interface moves weight only to crustal and keeps every Mw ≥ 6 event at ≥ 0.84 interface except Taitao. The interface count falls by a third, all of it at Mw < 6.

### Left to do
- Nothing in CAT. STATS runs next on cat-27 / cat-29.


## Brief CAT_10 (6 Dec): one more classification twin, the interface band at ± 20 km

**Kind:** one classification run, a tornado row (a bound). Pablo, 6 Dec: "I agree the 20km twin just to test, but TBH, 20km buffer is insanely generous. Only thing it can be improved is either localization or classification method."

**Task.** Classify the `cat-26` build with the interface band at ± 20 km of Slab2 in place of ± 15 km (D-CLS-03); everything else as `cat-27` (the end at a slab top of 60 km, the mechanism rule, depth errors, the Antarctic plane). Run id `cat-30`, as a settings overlay (as `config/catalog_nll.yaml`), not a change to the reference. Checks against `cat-27`: class totals per class and sub-class at Mw ≥ 4.5, 5, 6, 7; the shallow in-slab under 26–34° S at Mw ≥ 5 and ≥ 6.5; the Mw ≥ 6.5 events that change by more than 0.1.

**Report:** below this brief, short. Last chat line: "Report written to `orchestration/CAT.md`."

## Report (6 Dec): CAT_10, the interface band at ± 20 km (cat-30)

### Done
- **Run.** I classified `cat-26` with the interface band at ± 20 km of the slab top instead of ± 15 km. Everything else is as `cat-27`: the end at a slab top of 60 km, the mechanism rule, depth errors and the Antarctic plane.
  - The run id is `cat-30`, made with a settings overlay, `config/catalog_band20.yaml` (`PSHA9_CATALOG_ALT`). The reference settings are unchanged.
  - Split events at Mw ≥ 4.5: 2798 → 1838.
- **Class totals (summed weights), cat-27 → cat-30:**

  | class / sub-class | Mw ≥ 4.5 | Mw ≥ 5 | Mw ≥ 6 | Mw ≥ 7 |
  |---|---|---|---|---|
  | interface (Nazca) | 4927 → 5642 (**+14.5 %**) | 2111 → 2342 (+10.9 %) | 395.2 → 422.7 (+7.0 %) | 88.6 → 90.6 (+2.3 %) |
  | Antarctic interface | 30.3 → 33.1 (+9.1 %) | 14.9 → 16.1 (+8.2 %) | 3.2 → 3.7 | 0 → 0 |
  | in-slab, shallow | 1745 → 1284 (**−26.4 %**) | 662 → 502 (−24.1 %) | 89.6 → 73.3 (−18.2 %) | 13.9 → 12.6 (−9.4 %) |
  | in-slab, intermediate | 5740 → 5714 (−0.5 %) | 1962 → 1955 (−0.4 %) | 264.9 → 263.9 (−0.4 %) | 50.8 → 50.8 |
  | in-slab, Jujuy nest / deep focus | unchanged | unchanged | unchanged | unchanged |
  | crustal, forearc | 589 → 360 (**−38.8 %**) | 232 → 168 (−27.7 %) | 39.9 → 29.6 (−25.9 %) | 3.5 → 2.8 (−20.8 %) |
  | crustal, arc | 234.7 → 233.4 (−0.5 %) | 99.1 → 98.7 (−0.4 %) | 13.8 → 13.8 | 2.1 → 2.1 |
  | crustal, Patagonia | 47.6 → 46.3 (−2.9 %) | 21.9 → 21.2 (−3.1 %) | 8.1 → 7.8 (−3.6 %) | 3.0 → 3.0 |
  | crustal, backarc / outside; outer rise | unchanged | unchanged | unchanged | unchanged |
  | **all interface / in-slab / crustal** | +14.5 / −5.5 / −17.5 % | +10.9 / −5.5 / −11.3 % | +7.0 / −4.0 / −11.2 % | +2.3 / −1.8 / −6.2 % |

  All the change sits in the band around the slab top: the wider band takes weight from the shallow in-slab below it and from the forearc crustal above it. 3328 events of Mw ≥ 4.5 move by more than 0.1 (8 of them south of 45° S); the list is in `trials/base_update/check_cat-30_changed.csv`.
- **Shallow in-slab under 26–34° S:**
  - Mw ≥ 5: 340.4 → 246.2 weighted events (−27.7 %);
  - Mw ≥ 6.5: 17.3 → 14.1 (−18.1 %).
- **Mw ≥ 6.5: 33 of 429 events move by more than 0.1**, all towards interface. The list is in `trials/base_update/check_band20_m65.csv`.
  - 24 have no measured depth error (σ 20–25 km, mostly before 1965), so their shares come from the depth error, not the band edge.
  - Those with σ of 5–10 km and the largest moves:
    - 1973-10-05, Mw 6.5, 32.9° S, 42.6 km: interface 0.34 → 0.74;
    - 1985-03-04, Mw 6.5, 34.1° S: 0.43 → 0.79;
    - 1972-06-08, Mw 6.6, 30.4° S: 0.62 → 0.90;
    - 2023-10-31, Mw 6.6, 28.8° S: 0.26 → 0.57;
    - 2010-02-27 10:30, Mw 6.7, 33.4° S: 0.62 → 0.80;
    - 1955-11-17, Mw 6.5, 26.4° S: crustal 0.95 → 0.74.

### Outputs (run ids, paths)
- `runs/catalog/cat-30/`, log `runs/catalog/cat-30.log`. Overlay `config/catalog_band20.yaml`.
- `trials/base_update/check_cat-30*.csv/.log`, `check_band20.py` → `check_band20.log`, `check_band20_m65.csv` (trial, not used).

### Defaults taken
- The ± 20 km band also applies on the Antarctic plane, which is a slab top for the classifier, as in cat-27. Antarctic interface: 30.3 → 33.1.
- No check figures for cat-30 (a tornado row; the tables above are the check).

### Questions for Pablo
- None.
- The moves exceed 2 % outside the south, as a bound should: interface +14.5 % at Mw ≥ 4.5 and +7 % at Mw ≥ 6; shallow in-slab −26 %; forearc crustal −39 %.

### Requests for other sessions
- STATS: fit on `cat-30` as a tornado row (stats-15).

## Report METHODS_02 (6 Dec): the catalogue and classification notes brought up to date
- **`docs/methods/CATALOGUE.md`:**
  - the header names the final run (`cat-26` / `cat-27`);
  - section 4, "The great events": the rows for 1751, 1575 and 1647 are now `accepted`, not `proposed`;
  - new section "Final run (6 Dec, `cat-26`)": the four overrides with their sources and decisions, 1647's depth and sub-class, the magnitude kinds, the overrides file (172 rows: 164 accepted, 8 superseded, none proposed), the effect on the `stats-13` fits, the NonLinLoc twin, and the limitations kept.
- **`docs/methods/CLASSIFICATION.md`:**
  - the header names the final run;
  - rule 2 is now the Antarctic plane (D-CLS-14), with the old 150 km rule noted as "until `cat-23`";
  - the sub-class line and the limitations are updated;
  - new section "Final run (6 Dec, `cat-27`)": the class totals per class and sub-class at Mw ≥ 4.5, 5, 6, 7, the rule counts, the 29 events that change, the Antarctic count, and the twins (`cat-29` NonLinLoc; `cat-30` ± 20 km band, a bound, with Pablo's words).
- **Flags found:**
  1. D-CLS-14 still reads "Decided for the next base update, not in the current catalogue". It is applied from `cat-27`.
  2. D-IF-10 still describes the old Antarctic plane (dip 30°, 66 065 km²). IF replaces it in `if-07`.
  3. `cat-29` was checked against `cat-25` only, not against `cat-27`. The note gives the NonLinLoc effect from `cat-25` against `cat-23` (CAT_06).
  4. The "Single events" paragraph still counts 167 override rows, as for `cat-15`. The file now holds 172; the new section says so.
- **Nothing rerun.** No code, config or data changed.

## Brief CAT_11 (6 Dec): how firm the shallow in-slab and forearc crustal weights are, with NonLinLoc (Q-99)

**Kind:** trial, a table and a figure, in `trials/class_certainty/`. Nothing in `runs/` or `config/` changes.

**Why (Pablo, 6 Dec):** "I'm looking to see how the weighted-events contribution to in-slab shallow and forearc changes with the NonLinLoc work"; earlier: "Maybe hazard doesn't change, but our certainty will." The NonLinLoc twin moves the class totals little, but most of the shallow in-slab under the coast comes from events split between classes by their depth error.

**Catalogues:** `cat-27` (reference), `cat-29` (NonLinLoc depths for Potin), `cat-30` (± 20 km band, a bound).

**Tasks.**
1. For the shallow in-slab and the forearc crustal, Mw ≥ 4.5, ≥ 5 and ≥ 6.5, whole margin and the coastal strip 26–34° S: the summed class weight split by how certain each event's class is (its weight in that class ≥ 0.9; 0.1–0.9; < 0.1), for the three catalogues.
2. The same split by depth source (Potin, GCCEL, ISC-EHB, ISC, CSN web, other, no usable depth) and by why the source was chosen (offshore rule, years outside Potin's 1982–2020, outside Potin's area, Potin first).
3. Event by event, `cat-27` against `cat-29`: how much split weight NonLinLoc turns into a clear class (≥ 0.9 or < 0.1), and in which direction (towards interface, in-slab, crustal); the depth σ before and after for those events.
4. One figure: for each class (shallow in-slab, forearc crustal), stacked bars of the weight by certainty for the three catalogues, coast and margin side by side, Mw ≥ 5; a second panel or figure the same by depth source.

**Out of scope:** any rule change; fits; hazard.

**Report:** below this brief, short: the table, the figure, and three lines on what NonLinLoc does to the certainty. Last chat line: "Report written to `orchestration/CAT.md`."

## Report CAT_11 (6 Dec)

### Done
Trial, not used: `trials/class_certainty/certainty.py` (log `certainty.log`). The shallow in-slab and forearc crustal weights of `cat-27`, `cat-29` and `cat-30` are split by how certain each event's class is, by depth source and by why that source was chosen. The script also compares `cat-27` with `cat-29` event by event. Nothing in `runs/` or `config/` changed.

Summed weight, Mw ≥ 5 (full table at Mw ≥ 4.5, 5 and 6.5: `certainty.csv`). Each event is sorted by its weight in the class: ≥ 0.9 firm, 0.1–0.9 split, < 0.1 minor.

| class | area | catalogue | total | firm | split | minor | firm share |
|---|---|---|---|---|---|---|---|
| shallow in-slab | margin | cat-27 | 661.5 | 285.5 | 354.0 | 22.0 | 43 % |
| | | cat-29 (NonLinLoc) | 678.7 | 281.2 | 374.5 | 23.0 | 41 % |
| | | cat-30 (band 20) | 502.2 | 236.9 | 245.3 | 20.0 | 47 % |
| | coast 26–34° S | cat-27 | 340.4 | 147.2 | 181.6 | 11.6 | 43 % |
| | | cat-29 | 352.9 | 148.8 | 191.6 | 12.5 | 42 % |
| | | cat-30 | 246.2 | 111.2 | 124.3 | 10.7 | 45 % |
| forearc crustal | margin | cat-27 | 232.2 | 88.3 | 108.6 | 35.3 | 38 % |
| | | cat-29 | 227.5 | 84.4 | 107.5 | 35.6 | 37 % |
| | | cat-30 | 167.8 | 72.2 | 70.9 | 24.7 | 43 % |
| | coast 26–34° S | cat-27 | 49.0 | 13.8 | 23.1 | 12.1 | 28 % |
| | | cat-29 | 46.0 | 11.8 | 22.2 | 12.0 | 26 % |
| | | cat-30 | 31.6 | 10.9 | 13.5 | 7.2 | 34 % |

By depth source (`by_source.csv`): at Mw ≥ 5, Potin gives only 15 % of the shallow in-slab weight on the margin (19 % on the coast) and 7 % of the forearc weight (12 % on the coast). ISC-EHB gives the largest part of the shallow in-slab weight (36 %, 38 % on the coast). For the forearc, ISC-EHB and ISC give 27 % and 26 % (ISC 30 % on the coast). Events without a usable depth give 14 % of the shallow in-slab weight and 13 % of the forearc weight. The split by why the source was chosen is in `by_reason.csv`. At Mw ≥ 5, "Potin first" gives 11 % of the shallow in-slab weight and 3 % of the forearc weight. The rest comes from years outside 1982–2020, events outside Potin's area, the offshore rule, and Potin depths shallower than 30 km.

NonLinLoc event by event, Mw ≥ 5, margin (`nll_moves.csv`, events in `nll_events.csv`):
- Shallow in-slab:
  - 30 events go from split to firm (16.4 split weight; 15 become clearly in-slab, 15 clearly interface);
  - 80 go from firm to split (28.9 weight; 63 of them were clearly interface before).
  - Net, the shallow in-slab weight rises by 17 (+2.6 %).
- Forearc: 16 events go from split to firm (5.3; 12 to interface, 4 to in-slab), 13 from firm to split (3.8).
- Why: the Potin depth σ changes from the floor in the table (median 5.0 km, 90 % 10.4) to the errors NonLinLoc reports (median 7.1 km, 90 % 16.5). Also, events whose NonLinLoc depth is above 30 km leave Potin for the global order, usually for a source with a larger σ.

What NonLinLoc does to the certainty:
1. It does not make the shallow in-slab or forearc weights firmer. Their firm shares stay within 2 points (43 → 41 % in-slab, 38 → 37 % forearc, margin; the same on the coast).
2. NonLinLoc reports larger depth errors than the table floor gave Potin. More events are split, mostly between interface and shallow in-slab; this adds 2–4 % to the shallow in-slab weight and removes 2–6 % from the forearc.
3. It cannot do much: at Mw ≥ 5 Potin gives only 15 % of the shallow in-slab and 7 % of the forearc weight. Most split weight comes from ISC-EHB, ISC, other global sources and events without a depth. The ± 20 km band moves the totals 5–10 times more than NonLinLoc.

### Outputs
`trials/class_certainty/`: `certainty.py`, `certainty.log`, `certainty.csv`, `by_source.csv`, `by_reason.csv`, `nll_events.csv`, `nll_moves.csv`, `certainty.png` / `.pdf`. Trial, not used.

### Figures to look at
`trials/class_certainty/certainty.png`, Mw ≥ 5:
- top row: the weight by certainty; bottom row: the weight by depth source;
- left column: shallow in-slab; right column: forearc;
- in each panel: margin then coast, three catalogues each.

### Decisions with Pablo
None.

### Defaults taken
- Coast = latitude 26–34° S at all longitudes.
- Certainty is read from the event's whole class weight (`w_inslab`, `w_crustal`); only events in the sub-class count.
- "Firm" for the event-by-event moves means ≥ 0.9 or < 0.1 in the class. The class named for a move is the event's largest class on the firm side.
- Low-quality depths are counted with "other"; "no usable depth" means no depth source.
- The reason a depth source was chosen is rebuilt from the catalogue columns. The checks run in this order: years before 1982 or after 2020 (after 2020 inside the network, CSN comes first); offshore inside the network; outside the network; a local depth above 30 km; the rest is "Potin first".
- ISC-EHB is levels 1 and 2. Centennial-EHB, ComCat, CSN-in-ISC, ISC-GEM, GCMT, A6 and assigned depths go under "other".

### Questions for Pablo
None.

### Requests for other sessions
- FIG (Pablo, 6 Dec): keep `trials/class_certainty/certainty.png` to present to Sergio later. Do not delete it with the trials.

### Learnings
- The NonLinLoc catalogue changes the certainty little because Potin sets few of the shallow in-slab and forearc depths at Mw ≥ 5. Its reported errors are larger than the table floor, so it splits more events than it settles.

### Left to do
Nothing.


## Brief CAT_12 (9 Dec): `docs/REFERENCES.md` in step with `refs/`

Housekeeping; decide everything yourself with defaults and list them.

1. **PDFs in `refs/` without a row** (29, found by the orchestrator on 9 Dec): allen_hayes_2017, biasi_wesnousky_2017, biasi_wesnousky_2021, biasi_wiesnousky_2016, bommer_abrahamson_2006, drouet_etal_2020, haynie_etal_2026, herrera_etal_2025, kagan_jackson_2010, kanamori_stewart_1979, lange_etal_2008, legrand_etal_2011, leonard_2014, lomnitz_1983, pagani_etal_2021, page_etal_2014, pardo_2002, parker_2020, perez-estay_2020, reitman_etal_2026, seno_yoshida_2004, stanton-yonge_etal_2016, strasser_etal_2009, strasser_etal_2010, thingbaijam_etal_2017, ucerf2_2007, udias_2012, wills_etal_2018, and `Toward_a_Time-Dependent_Probabilistic_Seismic_Haza.pdf` (identify it and give it a key name; rename the file only if no note cites the old name). A row each: key, full citation and DOI read from page 1 of the PDF, file, the notes or decisions that cite it.
2. **Duplicates:** `drouet_2020.pdf` and `drouet_etal_2020.pdf` are the same size; check they are the same file and keep one key (the one the notes use).
3. **Cited without a row**, from the METHODS_02 reports (CR.md, IF.md, IS.md, GMM.md, STATS.md, CAT.md): among them Wells and Coppersmith 1994, Hanks and Bakun 2008, Mendoza et al. 2015, Zaliapin and Ben-Zion 2013, Maldonado et al. 2021, Frohlich 1992 and 2006, and the list Pablo was asked for in STATUS (6 Dec): Bergman et al. 2023, Hausman and Wise 1977, Kostrov 1974, Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, van der Elst 2021, Keefer and Bodily 1983. Pablo says he has added the requested papers, but on 9 Dec they are not in `psha_chile9/refs/` on pansito: check again (they may arrive with `sync.sh pull rs80`); for any still missing, write the row with "no PDF" and the DOI from the publisher's page, and list them for Pablo.
4. Do not download anything (Pablo's OK needed). Do not commit (Pablo commits). PDFs stay out of git.

**Report** under this brief: rows added, duplicates, keys renamed, papers still missing as PDFs.

## Report CAT_12 (9 Dec)

### Done
`docs/REFERENCES.md` now has a row for every PDF in `refs/`; the check finds no file without a row.
- A new section, "Added by CAT_12 (9 Dec)", holds 29 rows with a PDF and 12 rows without one.
- Five existing rows are updated:
  - `strasser_etal_2010` and `pagani_etal_2021`: file "to add" replaced by the file name; their DOIs now come from page 1, so "to check" is gone;
  - `maldonado_2021`: now has its PDF;
  - `stallone_2026`: citation written from page 1, and its preprint is named;
  - `drouet_2020`: the duplicate copy is named.
- No paper was read for this; every citation is from page 1, or from Crossref where there is no PDF.

**Rows added, with a PDF (29):**
- 25 rows for the PDFs in the list (with boyd_2008): allen_hayes_2017, biasi_wesnousky_2016, biasi_wesnousky_2017, biasi_wesnousky_2021, bommer_abrahamson_2006, boyd_2008, haynie_2026, herrera_2024, kagan_2010, kanamori_stewart_1979, lange_2008, legrand_2011, leonard_2014, lomnitz_1983, page_2014, pardo_2002, perez-estay_2020, reitman_2026, seno_yoshida_2004, stanton-yonge_2016, strasser_etal_2009, thingbaijam_2017, ucerf2_2007, udias_2012, wils_2018.
- Of the rest of the list: pagani_etal_2021 and strasser_etal_2010 already had rows, now updated; parker_2020 already had a row, unchanged; drouet_etal_2020 is a duplicate (below).
- Rows for 4 PDFs that arrived from rs80 today: bergman_2023, frohlich_1992, hausman_wise_1977, keefer_bodily_1983.

**Duplicates:**
- `drouet_2020.pdf` and `drouet_etal_2020.pdf` are byte-identical (`cmp`). I kept the key `drouet_2020`: the notes use each name once, and `drouet_2020` already had the row. Both files stay; the row names the copy.
- `stallone_spassiani_2025.pdf` (from rs80) is the arXiv preprint (2512.13599v2) of `stallone_2026` (Seismica). It is named in that row, with no key of its own.

**Keys renamed:**
- `Toward_a_Time-Dependent_Probabilistic_Seismic_Haza.pdf` is Boyd et al. (2008), AGU Geophysical Monograph 179, pp. 399–416, doi 10.1029/179GM23. Only this brief cites the old name, so I renamed the file to `refs/boyd_2008.pdf`. rs80 still has the old name, and `sync.sh pull` will bring it back.
- Where the notes use a key other than the file name, the row uses the notes' key and gives the real file:
  - kagan_2010 (`kagan_jackson_2010.pdf`; the paper is by Kagan alone);
  - page_2014 (`page_etal_2014.pdf`);
  - herrera_2024 (`herrera_etal_2025.pdf`; printed 2024);
  - haynie_2026, thingbaijam_2017, lange_2008, legrand_2011, reitman_2026, stanton-yonge_2016, bergman_2023 (the same pattern);
  - wils_2018 (`wills_etal_2018.pdf`; the author is Wils);
  - biasi_wesnousky_2016 (`biasi_wiesnousky_2016.pdf`).
- No other PDF was renamed.

**Papers still missing as PDFs.** `sync.sh` pull of `refs/` only from rs80 brought six: bergman_etal_2023, frohlich_1992, hausman_wise_1977, keefer_bodily_1983, maldonado_etal_2021, stallone_spassiani_2025. Still missing, written as "no PDF" rows:
- Wells and Coppersmith 1994: 10.1785/BSSA0840040974
- Hanks and Bakun 2008: 10.1785/0120070174
- Mendoza et al. 2015: 10.1016/j.tecto.2015.03.013 (Tectonophysics block model; to check that this is the paper meant)
- Zaliapin and Ben-Zion 2013: 10.1002/jgrb.50179
- Frohlich 2006, *Deep Earthquakes*, CUP: 10.1017/CBO9781107297562
- Kostrov 1974: no DOI found; citation to check
- Gardner and Knopoff 1974: 10.1785/BSSA0640051363
- Uhrhammer 1986: no DOI found; citation to check
- Weichert 1980: 10.1785/BSSA0700041337
- Woessner and Wiemer 2005: 10.1785/0120040007
- Kijko and Smit 2012: 10.1785/0120110226
- van der Elst 2021: 10.1029/2020JB021027

### Outputs
- `docs/REFERENCES.md` (5 rows updated; new section "Added by CAT_12 (9 Dec)").
- `refs/`: `boyd_2008.pdf` (renamed); six PDFs pulled from rs80.

### Figures to look at
None.

### Decisions with Pablo
None.

### Defaults taken
- I pulled only `refs/` from rs80 (`rsync -au`, as `sync.sh` does), not the whole `sync.sh pull` (data, runs, trials).
- DOIs for papers without a PDF come from Crossref's records, not the publishers' pages. Nothing was downloaded.
- Where no DOI is on page 1, the DOI cell says so. Pardo 2002's DOI is built from the PII on page 1. The two JSTOR papers carry the JSTOR stable id.
- Issue numbers and pages not seen on page 1 or in the Crossref record are left out.
- The duplicate `drouet_etal_2020.pdf` is not deleted. Pablo can delete it, also on rs80.
- "Supports" lists the method notes, LEARNINGS and DECISIONS that cite the paper, found by author and year. Older reports are not listed.
- The 19 Nov "Mismatches" lists in REFERENCES.md are left as they were. Their entries for these papers are now out of date.

### Questions for Pablo
None.

### Requests for other sessions
- Pablo: the 12 papers without a PDF listed above. Rename `Toward_a_…pdf` to `boyd_2008.pdf` on rs80 too.

### Learnings
- `sync.sh pull` copies only new and newer files and never deletes. A file renamed on one machine comes back under its old name on the next pull, unless it is renamed on both.

### Left to do
Nothing.
