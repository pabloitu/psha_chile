# INTERFACE_SEGMENTATION: why the interface is not segmented (notes for the manuscript)

The method note of the interface sources, the decided tree and its tornado is `docs/methods/INTERFACE.md`; this note stays the record of the segmentation.

Kept by IF. Written 5 Dec 2026 at Pablo's request ("Write every reason why we have been avoiding using the segmentation ... Annotate anything else that will help us write the manuscript about this part").

- **Status:** decided by Pablo on 5 Dec: "Yes, margin full alone. Leave segments in the tornado." On 6 Dec he took three of the four segmentation rows out "under the reason of bad fits". The interface tree is the full margin alone, with one segmentation row in the tornado, the six master units with their own fits (section 13). The coauthors (Sergio Ruiz) still see it. Applied since `if-07` (6 Dec). The final run is `if-12` on `stats-23`, with the hazard of `haz-22` (DECISIONS, "One final run", 13 Dec).
- **Where the numbers come from:** trials, not used by the pipeline, on `cat-23`, `stats-11`, `if-06` and `haz-07`. The full records are Reports IF_05 to IF_09 in `orchestration/IF.md`; the files are in `trials/segment_rule/`, `trials/interface_audit/` and `trials/master_segments/`.
- **The final run (FIXES_01, 14 Dec, after the audit AUDIT_01).** This note is the record of the trials, so its numbers stay those of the trials, each with its run. Where the final run (`stats-23`, `if-12`, `haz-22`) holds a counterpart that moved, it is given beside the trial number, and all of them are in section 14. Three things changed in the model after the trials and are marked where they appear: the convergence rate is 6.7 cm/yr (DECISIONS item 12; 6.6 in the trials), the interface scaling is Allen–Hayes alone (item 26; Strasser / Allen–Hayes 0.5 / 0.5 in the trials), and the Antarctic coupling is 0.138 (item 17; 0.12, then 0.066).
- **Papers:** cited by key and page. *held* = in `refs/`, the pages read. *online* = read on the web, the pages not checked in a held copy. Nothing here describes a paper that was not read.
- **Yardstick used everywhere:** the record of interface events of Mw ≥ 7 inside the completeness windows (Mw 7.0 from 1905, 7.5 from 1830, 8.5 from 1550; D-STA-03), counted as events and as whole sequences. "Expected / observed" is what a model expects in those windows against what the catalogue holds. "Score" is the gain in log-likelihood on that record against the seven segments, the mean of five scores, two of them with every model fitted before 1990 and tested on 1990–2026.

## 1. The message

Pablo, 5 Dec, in his words: "segmentation can only be done consistently by fitting with seismic data, it is not consistent with moment balance. This limitation is within the method of PSHA that assummes stationarity, and either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken."

Spelled out:
- A segmented interface agrees with the catalogue only if every segment is fitted to its own seismicity.
- The same segments do not close the moment balance. Their plate budgets, released inside their limits, give about twice the great earthquakes of the record. Agreement would need the coupling lowered to 0.2–0.4 between 29.9 and 19.1° S, where geodesy finds the interface highly coupled.
- The cause lies in the method. A time-independent hazard model needs rates that are stationary and a record long enough to show them. On one segment neither holds: its 62 years of moderate events are one or two sequences, and its great earthquakes return in centuries. Either the process is not stationary at that scale or the record is too short; the data do not say which.
- The limits themselves are not fixed: large ruptures have crossed them.
- The whole margin does not have these problems. Its fit reproduces the large events, and its moment budget closes at the coupling the geodesy gives.

## 2. What "segmented" claims

A segmented source model makes two claims at once (section 12.2 of Report IF_06):
- **Ruptures stop at the limits.** It sets the rupture extent and the Mmax of each unit.
- **Each segment has its own statistics** (rate and b).

They are separate hypotheses, and published models treat them apart: UCERF3 lists persistent rupture ends and a raised rate of large events as two parts of characteristic behaviour (field_2014 p. 1147, *held*); the USGS 2023 fault tree has b and segmentation as separate nodes (petersen_2024 pp. 23–24, *held*). In our hazard they act in opposite directions: at Fray Jorge coast (interface PGA 475 yr, seismic path) the full margin gives 1.07 g, confined ruptures with the margin's rate 0.90 g, and own fits on top 1.36 g.

## 3. Everything tried

| # | model | expected / observed and score | hazard and verdict |
|---|---|---|---|
| 1 | Seven segments, own fits (the tree now, `if-06`) | every check in band; expected ÷ observed Mw ≥ 7 from 0.66 to 2.32 (Illapel 8.8 / 3.8); score 0, rank 62 of 64 | the segment half gives 1.40 g at Fray Jorge coast against 1.10 g for the margin half. Not supported for the large events |
| 2 | Seven, own rate with the margin's b; b own / shared (D-IF-09) | −0.8 to −3.4 on all five scores | b per segment moves the hazard by −27 to +31 % |
| 3 | Seven, fits from Mw 5.5 or 6.0 | +0.5 to +1.4 | N(≥ 7) of Illapel falls 28 %, of the two northern segments rises 19–25 %: the fits move with the floor |
| 4 | Seven, declustered catalogues (four methods) | Illapel stays at 1.8–2.2 × its record, the north at 0.53–0.74 | declustering does not rescue them |
| 5 | Seven, the margin's rate shared by area | +2.6 on events, −1.9 on sequences; outside the band at Mw 5–6.9 in three segments (Valdivia 497 / 172) | Pablo: "está terrible, la data no está colaborando" |
| 6 | Seven, own fit below Mw 7 and the area rule above | the MFD steps at Mw 7.0 by × 0.38 to × 1.99 | Pablo: "Es horrible tu corte a la magnitud 7" |
| 7 | Seven, each rate fitted on its own Mw ≥ 7 | +4.4 in sample, +1.8 fitted before 1990 | over-fit |
| 8 | Seven, moment-constrained (coupling 0.8) | summed 44.7 / 32.0 (Mw ≥ 7.5), 26.3 / 14.1 (Mw ≥ 8), both outside the band | map maximum 1.69 g at 30.6° S (D-HAZ-11). Removed on 3 Dec (D-IF-14) |
| 9 | All 64 segmentations of the six limits, own fits | best: the limit at 37° S alone, +4.5; full margin +3.4; seven 0. Only 37° S has any support, on one score of five | the fewer the rate units, the better the record is described |
| 10 | Two units (Valdivia; 37–15.5° S), own fits | all in band to Mw ≥ 8.5; +4.5; moment-constrained passes too | Concepción −12 % at the sharp limit. Pablo: "pretty silly .... why segmenting at all then" |
| 11 | Six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S), the margin's b and rate per km², own Mmax | 1 of 24 unit checks outside (2 with Taltal at 26° S); Mw ≥ 8.5: 4.8 / 7.7; +3.3 | 3–24 % below the margin from Arica to Concepción on the seismic path; the line misses the units' Mw 5–6.5 events by × 0.35 to × 2. Pablo: the fits "suck" |
| 12 | Six master units, own fits, the margin's completeness table | 24 of 24 inside; expected ÷ observed Mw ≥ 7 from 0.61 to 1.41; +1.6 | within 4 % of the tree now at 12 of 15 coastal sites; Fray Jorge coast 1.61 to 1.49 g (total; in `haz-22` the reference path gives 1.36 g and the row 1.28 g). **Kept as the segmentation alternative for the coauthors** |
| 13 | Six master units, own fits, an automatic completeness table per unit | the rule returns 1500 (the start of its search) for Mw ≥ 7.5 in five units and for Mw ≥ 8 in the sixth; −0.7 | not usable |
| 14 | Six master units, moment-constrained (coupling 0.8) | summed 23.2 / 14.1 at Mw ≥ 8, outside the band by 0.4 events; +1.5 | no hazard run |
| 15 | The same at χ 0.7, or with the leftover budget in whole-unit ruptures | every check inside, through wide bands (20.7 / 14.1 and 16.4 / 14.1); +2.0 and +1.0 | Pablo, 5 Dec: "No" |
| 16 | **Full margin, seismic fit** | 55.4 / 56.7, 26.6 / 31.8, 11.1 / 14.0, 6.0 / 7.7 (Mw ≥ 7, 7.5, 8, 8.5); +3.5. In `stats-23`: 56.0 / 57.8, 27.0 / 32.9, 11.3 / 14.6, 6.1 / 8.3 | N(≥ 7) stays within 8 % up to a fit floor of Mw 6.5 (trial; in `stats-23` up to +9.1 %, at a floor of 5.6, with floors tabulated to 6.0) |
| 17 | **Full margin, moment-constrained (coupling 0.8)** | 56.2 / 56.7, 27.4 / 31.8, 11.9 / 14.0, 6.8 / 7.7; +3.7. In `if-12`: 27.8 / 32.9 at Mw ≥ 7.5 and 6.9 / 8.3 at Mw ≥ 8.5 | +5 to +9 % against the seismic fit (`haz-07`; +2.6 to +9.9 % in `haz-22`) |

## 4. The reasons, one by one

### 4.1 The hazard is set by magnitudes that a segment's fit barely sees
- Mw ≥ 7 gives about 90 % of the exceedance rate of PGA 475 yr at the coast, and Mw ≥ 8 about half (`trials/interface_bridge/disagg.csv`).
- In a segment's fit from Mw 5.0 the events of Mw ≥ 7 are 1.4–5.9 % of the fitted events. The fit is set by the Mw 5.0–6.9 events of 1964–2026.

### 4.2 A segment's own fit does not forecast its large events
- The Mw 5.0–6.9 events alone expect 0.36 to 3.6 times the segments' record of Mw ≥ 7; the full fits 0.66 to 2.3 times. On the full margin: 0.92 and 0.98 (`trials/interface_audit/windows.csv`).
- The six master units keep the pattern, weaker: 1.41 and 1.40 between 37 and 25.5° S, 0.61 and 0.70 between 23.3 and 15.5° S, 0.75 south of 37° S (in `stats-23`: 1.41 and 1.33, 0.61 and 0.70, 0.77).
- Mmax as the largest observed + 0.2 was exceeded twice in 36 years on small segments when fitted before 1990: Antofagasta 1995 (Mw 8.0 against 7.9) and Illapel 2015 (8.3 against 8.1).
- Fitted before 1990 and tested on 1990–2026, the full margin scores +7.3 (events) and +5.5 (sequences), the six master units with own fits +3.1 and +3.1, the seven segments 0.

### 4.3 The more rate units, the worse the description of the large events
- Of the 64 ways of keeping or dropping the six limits, the best have one to three units. The seven segments rank 62nd.
- Support per limit (the 32 segmentations with it against the 32 without): only 37° S has any, +2.4 on the sequence score; 26° and 23.3° S lose 2.0 and 3.3 log units when fitted before 1990.
- By AIC on events the full margin is the best of the 64.

### 4.4 Moderate and large events do not share one pattern along the margin
- The background rate of moderate events per unit area differs by a factor of 8 between Valdivia and Illapel. The counts of Mw ≥ 7 are compatible with one rate per unit area (χ² p 0.88 on events, 0.32 on sequences).
- On the six master units the own rate of Mw ≥ 5 is 0.35 to 2.0 times the margin's rate per km²; the observed Mw ≥ 7 are 0.7 to 1.7 times what the margin's rate gives, and within 0.7–1.2 in five of the six (`fmd_master.csv`, `master_record.csv`).
- So a segment curve tied to its Mw 5 count misses its large events, and one tied to area misses its Mw 5 count. No single law per segment does both.

### 4.5 The moment balance does not close inside segments
The budget is coupling × rigidity × surface × convergence (χ μ A v; μ 30 GPa, 6.6 cm/yr in these trials and 6.7 since the final run, the surface to 50 km; D-IF-02). The moment-constrained model ("rule H" in DECISIONS) keeps the seismic fit and puts the rest of the budget into a characteristic earthquake at the top (D-IF-01, D-IF-13; defined in section 13).
- **On the full margin it closes.** The seismic fit releases 0.56 of μ A v (`docs/methods/STATS.md`). At χ 0.8, 30 % of the budget goes into a characteristic Mw 9.5 every 596 years, and the list follows the record (11.9 / 14.0 at Mw ≥ 8).
- **Inside the units it does not.** Their own fits release 0.19 to 0.45 of μ A v, so 45–78 % of each budget becomes a characteristic earthquake of the unit's size (`geo_units.csv`):

| unit, ° S | own fit, share of μ A v | characteristic event at χ 0.8 | Mw ≥ 8, expected / observed |
|---|---|---|---|
| 19.1–15.5 | 0.22 | Mw 9.0 every 302 yr | 2.6 / 2.3 |
| 23.3–19.1 | 0.19 | Mw 8.9 every 199 yr | 3.3 / 1.9 |
| 25.5–23.3 | 0.19 | Mw 8.3 every 59 yr | 3.7 / 1.0 |
| 29.9–25.5 | 0.32 | Mw 8.6 every 91 yr | 6.0 / 1.7 |
| 37–29.9 | 0.45 | Mw 9.0 every 304 yr | 5.2 / 5.0 |
| 45.55–37 | 0.37 | Mw 9.5 every 1 195 yr | 2.3 / 2.3 |
| six units, summed | | one Mw ≥ 8 every 13 yr | 23.2 / 14.1 |
| full margin | 0.56 | Mw 9.5 every 596 yr; one Mw ≥ 8 every 25 yr | 11.9 / 14.0 |

- The seven segments were worse: 26.3 / 14.1 at Mw ≥ 8, with a characteristic Mw 8.3–8.5 every 69–81 years on each segment between 23 and 32° S (D-IF-14).
- No way of spending the budget inside the units avoids it (`geo_limits.csv`). Scaling the rate or lowering b gives 27–28 expected. Even the limit case, everything left in the largest magnitude each unit holds, gives 16.4. Raising the corner gives 12.3 only by letting a unit hold magnitudes above its own surface, which is the full margin under another name.
- The reason is simple: the same slip deficit released in ruptures of unit size needs more earthquakes than when released in margin-scale ruptures.

### 4.6 The only fix is a coupling that the geodesy does not support
The coupling at which each unit's list expects the observed number of Mw ≥ 8 (`geo_chi.csv`):

| unit, ° S | 45.55–37 | 37–29.9 | 29.9–25.5 | 25.5–23.3 | 23.3–19.1 | 19.1–15.5 |
|---|---|---|---|---|---|---|
| χ | 0.75 | 0.75 | 0.23 | 0.26 | 0.41 | 0.67 |

- South of 29.9° S and in the far north the units close at about the coupling used for the margin.
- Between 29.9 and 19.1° S they close only at 0.2–0.4. klein_2018 (p. 1925, *held*) reports high coupling between 30 and 23° S. The published coupling maps (Métois et al. 2016 and others) should be cited here; they were not re-read for this note.
- A uniform cut to χ 0.7 brings every check inside the 5–95 % band, but only because the bands are wide: the three units still expect 5.2, 3.2 and 3.0 events of Mw ≥ 8 against 1.7, 1.0 and 1.9.

### 4.7 Barriers alone do not work either
Keeping only "ruptures stop at the limits", with the margin's b and rate per km² in every unit (row 11):
- the line misses the units' own Mw 5–6.5 events by a factor of 2 (37–29.9° S, too low) to 3 (45.55–37° S, too high) (`fmd_master.png`);
- fewer great events than observed: 4.8 of Mw ≥ 8.5 expected since 1550 against 7.7 observed (the margin 6.0; in `stats-23` the record holds 8.3 and the margin expects 6.1, the units with the margin's law were not rebuilt), because each unit's Mmax and corner are capped by its size;
- the hazard falls 3–24 % below the margin from Arica to Concepción on that path, and depends on where a limit is drawn (4.9).

### 4.8 Barriers have been broken
The classification used: a barrier is persistent only if no known rupture crossed it (Philibosian and Meltzner 2020 pp. 7, 10, held as `philibosian_2020`, the pages read *online*; taken up for Chile by molina_2021 pp. 19–20, *held*).

| limit, ° S | barrier and class | ruptures across it |
|---|---|---|
| 19.1 | Arica, persistent | none of M 8+; 1868 and 1877 meet there within 0.3° (ruiz_2018 Fig. 1) |
| 23.3 | Mejillones, persistent, short record | none known; 1877 and 2007 end there, 1995 starts there |
| 25.5 | Taltal, persistent, weaker evidence | 1966 (Mw 7.7); 1819 and 1922 stopped there, and a rupture across it is held possible (klein_2018 pp. 1930–1931, *held*) |
| 29.9 | Tongoy / La Serena, persistent | 1730 in ruiz_2018 Fig. 2 (28.6–36.4° S); other sources end 1730 near 30° S (metois_2016 p. 1442; herrera_2024 p. 783) |
| 32 | Juan Fernández Ridge, frequent (not persistent) | 1730 in every source; 1971 (Mw 7.8) by 0.4° |
| 37 | Arauco, persistent, broad | 2010 reached 37.6–38.4° S and 1751 37.5° S; about 150 km of overlap with 1960 (molina_2021 p. 19) |

- Barriers are partial in the physics too: in the models of herrera_2024 (p. 780, *held* as `refs/herrera_etal_2025.pdf`) ruptures pass the geometric complexity in about 25–30 % of the cycles.
- Of the historical ruptures, over 60 % start or stop near a low-coupling zone and no more than 15 % went through one, mostly the giant ones (metois_2016 p. 1440, *held*). The giant ones are the ones that set the hazard.
- Historical source lengths cannot be tied to the structural features with confidence (ruiz_2018 p. 51, *held*).
- A segmented model stops every rupture at every limit; the full-margin model lets every rupture pass. The record sits in between, and the rates of each rupture extent cannot be had without synthetic catalogues (`docs/methods/SEGMENTATION.md`).

### 4.9 The limits are uncertain, and the hazard next to a limit follows its position
- Taltal: the barrier is at 25.2–25.5° S; our frozen limit is at 26° S, kept only so that the Antofagasta segment had enough events to fit (`docs/methods/SEGMENTATION.md`). klein_2018 (p. 1925) calls the boundary not clearly identified.
- Moving it by 50 km changes Chañaral by 14 % on the segmented path (4 % in the total). A site near a hard limit sees different ruptures on each side of it (field_2014 p. 1162, *held*).
- A sharp limit at 37° S lowers Concepción by 12 % in the two-unit model, on a barrier that is about 150 km broad.
- Published models disagree on the units: one tapered law for Andean South America (rong_2014 p. 2364, *held*); three segments with limits near 32.5° and 21.7° S (pagani_etal_2021 pp. 232–233, *held*); three zones (poulos_2019 p. 68, *held*); the CSN's three faults, 15–25, 25–36 and 36–45° S (as HAZ read their input). None uses seven rate units. GEM names the segmentation as the main uncertainty of its own Nazca model (pagani_etal_2021 p. 240).

### 4.10 Completeness and b cannot be established per segment
- **Completeness.** The automatic rules of stats, run on each of the six units, return 1500 for the large events (the start of the search, before any written record: Mw ≥ 7.5 in five units, Mw ≥ 8 in the sixth) and earlier years than the whole margin gets for Mw 6–6.9. Parts cannot be complete before the whole: with few events the test cannot tell a quiet century from an unrecorded one. The two published checks do no better (Hakimhashemi and Grünthal 2012 returns no year for 26 of 36 unit bands). So every unit has to borrow the margin's table (`own_tables.csv`, `own_checks.csv`).
- **b.** The six units have 113–1 064 events and b from 0.81 ± 0.08 to 1.01 ± 0.07; the margin 0.96 ± 0.03.
  - Among 125 circum-Pacific zones the regional variations of β are not significant (kagan_2002_b p. 739, *held*).
  - There is no compelling reason to subdivide subduction zones; the null hypothesis is one b (bird_2004 pp. 2395, 2398, *held*).
  - By Utsu's test (1966, *online*) two zones of about 230 events need a 20 % difference in b to be told apart.
- **Selection.** Limits drawn from the seismicity bias the statistics of the zones they make (kagan_2002_b p. 738, *held*).

### 4.11 Segmentation was the largest and least supported lever of the source model
In the tornado of `haz-07` the two largest levers of the interface are the two that come from fitting per segment: geometry (segments against margin) −26 to +28 %, and b per segment −27 to +31 %. Everything else is smaller: the (a, b) percentiles −14 to +16 %, the moment-constrained model on the margin +5 to +9 %, the bottom at 60 km −5 to +17 %, scaling ±5 %. In `haz-22` (23 sites; section 13): the (a, b) percentiles −17 to +21 %, the moment-constrained model +3 to +10 %, the bottom at 60 km −7 to +15 %, Strasser against Allen–Hayes +4 to +11 %.

## 5. Stationarity: the frame for the manuscript

- A Poisson hazard model takes rates that do not change in time, measured on a record that is long against the process.
- **The moderate events of a segment are not a stationary sample.** Their window is 62 years (1964–2026). In four of the seven segments 44–59 % of the Mw ≥ 5.1 weight falls in the three years after their Mw ≥ 7.5 events, and one single year holds 30–38 % in four. Valdivia's own sequence lies before the window: 25 events of Mw ≥ 6 in the 1960s against 0–2 per decade afterwards (`cycle.csv`, `decades.csv`).
- **The large events of a segment are too few.** Each of the seven segments holds 3.8 to 10.9 events of Mw ≥ 7 in its windows (`stats-11`; 3.8 to 11.8 in `stats-23`). The characteristic earthquakes that close a unit's budget return every 59 to 1 195 years, against windows of 196 years (Mw ≥ 7.5) and 476 years (Mw ≥ 8.5).
- **Published observations of rates that change with the cycle:** the rate inside a rupture zone was back at its earlier level about 1.5 years after Iquique (sippl_2023 p. 32, *held*) and 3 years after Maule (Derode et al. 2021, *online*); around a rupture the change lasts decades (Toda and Stein 2022, *online*); b fell from 0.75 to below 0.6 before Iquique (sippl_2023 p. 14); a regional rate changed by a factor of about 3 between two catalogue windows through the 2004 Sumatra earthquake (Kagan and Jackson 2013, *online*, preprint).
- **The published answer is to pool in space.** Data collected widely in space stand in for a long local record (bird_2004 p. 2380, *held*). New Zealand 2022 uses one b for the whole Hikurangi–Kermadec interface and takes the uncertainty of its rate from global data, because its own 54 years hold no M ≥ 8 (rollins_2024 pp. 167–168, *held*).
- **What we can and cannot say.** The cycle is not shown to be the cause. The two northern segments had their great earthquakes inside the window and still expect 0.56 and 0.36 of their record from their moderate events; Atacama had no dominant sequence and expects 2.3 times. What is shown is that few and clustered events, extrapolated over two magnitude units, miss the long record in both directions. Sampling or a real change in time: the data do not separate them, which is exactly the message.
- **The moment balance says the same.** South of 29.9° S, where 1960 and 2010 are in the record, the units close at χ about 0.75. Between 29.9 and 19.1° S the record holds what a coupling of 0.2–0.4 gives. Either a deficit is waiting there, or the 196 to 476 years are too short, or less of the slip is seismic than assumed. A time-independent model cannot choose; summed over the margin the question averages out.

## 6. What the full margin gives up (limitations to state)

- **One rate per km² along the whole margin.** It is twice too low for the Mw 5–6.5 events between 37 and 29.9° S and three times too high south of 37° S. Spreading the Mw 5.0–6.9 events evenly costs 10–11 % of the interface PGA 475 yr at Fray Jorge coast, Ovalle and Los Vilos, and under 6 % elsewhere.
- (A point on hypocentres in the south, the 2° band check of Report IF_08, stood here until 13 Dec. It is dropped from the note and the paper: the bands are narrower than the great ruptures and the count is by hypocentre; DECISIONS, "Validation of INTERFACE.md".)
- **Great ruptures anywhere.** A rupture of any size can sit anywhere, also where none is known: ruiz_2018 (p. 45, *held*) holds the Antofagasta segment to be the only part of continental Chile with no known giant earthquake.
- **The fit runs low from Mw 7.5 up** (6–34 %, inside the band): 11.1 expected at Mw ≥ 8 against 14.0. The moment-constrained branch is closer (11.9).
- **The gap.** If the deficit between 29.9 and 19.1° S is real, a time-dependent model would raise the hazard there. Ours does not; the moment-constrained branch carries the deficit for the margin as a whole.
- **Against the tree now** (total PGA 475 yr): Mejillones +8 %, Antofagasta +9 %, Chañaral +7 %, Valdivia +7 %, Fray Jorge coast −6 % (1.61 to 1.52 g in the trial; the tree of `haz-22` gives 1.40 g there); the other coastal sites within 4 %.

## 7. What a reviewer can say, and what we answer

- **"Your record check passes for the segmented models too."** True. A fit made on a unit's own events passes a band check on those events, and the seven segments pass it. The models are separated by the likelihood scores, above all the ones fitted before 1990, not by the band.
- **"The fit before 1990 validates nothing."** True in absolute terms: every model expects 0.9–1.4 events of Mw ≥ 8 in 1990–2026 against 5.0 observed. It ranks the models; it does not validate any.
- **"A uniform coupling of 0.7 makes the segmented moment balance pass."** Through wide bands only; the stretch 29.9–19.1° S stays at 1.6 to 3.2 times its record of Mw ≥ 8 (4.6).
- **"Two units scored better than one."** The support for the limit at 37° S is +2.4 on one score of five, it rests on how the 1960 sequence is counted, and a hard limit there lowers Concepción by 12 % on a barrier 150 km broad.
- **"You tried many models and kept the one you liked."** All of them are listed in section 3 with their scores, including the ones that score better than the choice (two units) and the ones that pass (master units with own fits). Options tried and discarded bias a test if they are not reported (Mulargia 2001, *online*).
- **"The low-coupling zones are real."** Yes, and over 60 % of the ruptures start or stop at them (metois_2016 p. 1440). The model does not deny barriers; it declines to turn partial barriers into hard limits and separate statistics.
- **"Local practice uses zones."** The three published zonations of Chile fit a and b in three zones each: bravo_2026 p. 56 (b 0.84, 0.92, 0.78), poulos_2019 p. 69 (0.87, 0.88, 0.77; pooled 0.86), both *held*. candia_2026 (p. 21, *held*) finds the interface b stable along most of the margin.

## 8. Precedent

- **Unsegmented or pooled interface rates:** one tapered law for Andean South America (rong_2014 p. 2364); one b for the Hikurangi–Kermadec interface (rollins_2024 pp. 167–168); the b of the tectonic superzone where a zone has few events (danciu_2021 p. 46, *held*; our D-STA-12).
- **Merging zones whose own fit is not supported:** France (drouet_etal_2020 p. 1881, *held*); CEUS-SSC superdomains, with the split and the merged models both kept because the separation is not statistically strong (epri_2012_b, section 5, *held*; the page as the search gave it, 5-13); ESHM13 (woessner_2015 p. 3566, *held*).
- **A segmented and an unsegmented branch together:** UCERF2, 0.9 / 0.1, with the statement that neither is fully right (ucerf2_2007 p. 41, *held*); the USGS model of South America, its zones 0.5 and a margin-wide tapered law 0.5 (Petersen et al. 2018, *online*).
- **Segments for the largest events only:** USGS Alaska 2023, gridded seismicity for M 5–7 and a fault model for M 7+ (petersen_2024 p. 30, *held*).
- **Not found:** a published model whose segments only limit the rupture extent while one catalogue (a, b) is pooled over the margin; a paper that moves limits until the fits match the record of large events.

## 9. Material ready for the manuscript

Trial figures; a figure for the paper or the supplement has to be ported by FIG.
- **Figure 28** (FIG): the MFDs of the margin and the seven segments. It can stay as the documentation of how b and the moderate rates vary along the margin.
- `trials/interface_audit/audit.png`: the 64 segmentations scored on the record; expected and observed per segment.
- `trials/master_segments/geometry.png`: the seven segments and the six master units against the rupture extents.
- `trials/master_segments/fmd_master.png`: the six units with the margin's law (why barriers alone fail).
- `trials/master_segments/fmd_own.png`: the six units with their own fits; the bottom row shows the automatic completeness tables (the 1500).
- `trials/master_segments/fmd_geo.png`: the moment-constrained lists on the margin and on the six units (why the moment balance does not close inside units).
- `trials/master_segments/own.png`, `pga_coast.png`: expected and observed per unit; total PGA 475 yr at the coastal sites under the candidate trees.
- **Tables:** `own_units.csv`, `own_record.csv`, `geo_units.csv`, `geo_record.csv`, `geo_chi.csv`, `geo_limits.csv`, `master_scores.csv`, `own_scores.csv`, `geo_scores.csv` in `trials/master_segments/`; `segmentations.csv`, `audit_scores.csv` in `trials/interface_audit/`.
- **Sensitivity row to show** (tornado, after `if-07`): the six master units with own fits. The seven segments are out of the tornado (section 13); their `haz-07` numbers can be cited.
- The hazard numbers of the trials are put together from reference paths at 25 sites; `if-07` and a HAZ run give the exact ones.

## 10. Draft wording (to edit)

> The interface is modelled as one source along the whole margin. We tested whether it should be divided into segments, in two senses: limits that stop ruptures, and separate recurrence statistics. Seven segments with their own fits reproduce the moderate seismicity of each segment but not its large earthquakes: the rates, set by 62 years of Mw 5–6.9 events, give between 0.7 and 2.3 times the observed number of Mw ≥ 7, and the model ranks 62nd of the 64 combinations of its limits on the record of large events. Merging the segments into six units bounded by barriers held as persistent reduces the misfit (0.6–1.4) without removing it, and one recurrence law for the whole margin forecasts the large earthquakes of 1990–2026 better than any division of it.
>
> The moment balance points the same way. On the whole margin the catalogue releases 0.56 of the plate-convergence moment, and the budget at a coupling of 0.8 is closed by rare margin-scale ruptures, in agreement with the record of Mw ≥ 8. Released inside each unit, the same budget requires a great earthquake of the unit's size every 60 to 200 years between 30 and 19° S, about three times what the historical record holds there; agreement would need a coupling of 0.2–0.4 there, where geodetic models find the interface highly coupled.
>
> We read this as a limit of time-independent hazard analysis rather than as evidence against segmentation. A segment's record is one or two aftershock sequences and a handful of large events: either its rates change through the seismic cycle or the observation span is too short to show them. Along the whole margin, segments at different stages stand in for the missing time. Barriers exist, and most ruptures start or stop at them, but the largest ruptures have crossed them (1730, 2010), so we do not impose them as hard limits. The price is a uniform rate along the margin, which misses the along-strike contrast of the moderate seismicity and leaves any slip deficit of individual segments to the moment-constrained branch of the whole margin.

## 11. For the coauthors

- **The stretch 29.9–19.1° S.** Its record of great events is what a coupling of 0.2–0.4 gives. Is that a deficit waiting, a short record, or aseismic slip? What do we say about it in the paper?
- **1730.** Does it cross 29.9° S (28.6° S in ruiz_2018 Fig. 2) or end near 30° S?
- **Taltal.** 25.5° S (the barrier) or 26° S (the north ends of 1819 and 1922 in klein_2018 Fig. 1b)?
- **Antofagasta.** No giant earthquake is known there. Is a full-margin Mmax of 9.7, available everywhere, acceptable?
- **The tree.** Decided as the full margin alone (section 13). The alternative they can ask for is the full margin with the six master units on their own fits as a second geometry (row 12): it keeps the hazard close to the `if-06` tree and lowers Mejillones and Valdivia by 9 % against the full margin alone.

## 12. Related: the coupling of the Antarctic plane (decided 5 Dec)

South of the triple junction the Antarctic plate subducts under South America at 1.82 cm/yr (PB2002 poles; bird_2002 p. 6). The source is a plane of 66 065 km² (D-IF-10).

**Since this section was written (note of 12 Dec).** The section is the record of the decision of 5 Dec, on the plane and the numbers of that day. Three things changed after it; the rule did not.
- The plane is now that of D-CLS-14 (dip 15°, 116 012 km² in `stats-13`), and the class is counted against it.
- The plate rate was typed from poles with the wrong sign of longitude (bird_2002 p. 6, Table 1, read by REV_STATS). With the signs of the table it is 1.97 cm/yr trench-normal, not 1.82.
- The same rule therefore gives 0.072 at 1.82 cm/yr on the new plane (`if-08`) and 0.066 at 1.97 (`if-10` on `stats-18`, the frozen model: N(≥ 6) 0.0751 per year against 0.0757 in `if-08`). The rule fixes the rate of the list, N(≥ 6) 0.075 per year, so the coupling is written with its plate rate, never alone (DECISIONS, block after phase 2 of the review).
- **The final run changed the count, and with it the rate** (DECISIONS, "One final run", item 17, 13 Dec; Pablo: "we should get all events within the footprint for safety"). The rule now counts every Mw ≥ 6 with its epicentre in the surface footprint of the plane, whatever its class, from 1960: five events (23 May 1960 Mw 6.1, 2 June 1960 Mw 6.6, 19 May 1963 Mw 6.4, 9 February 1972 Mw 6.0, 8 November 2024 Mw 6.3). The coupling is **0.138 at 1.97 cm/yr** and N(≥ 6) 0.157 per year (`if-12`), 2.1 times the 0.075 that the rule gave until `if-10`. From 1964 the footprint holds two events (0.088). So "the rule fixes the rate of the list, N(≥ 6) 0.075 per year" holds only to `if-10`.
  - It is a choice made after a result: the table "How the number moves" below already showed that a window from 1960 raises the coupling (0.22 on the old plane).
  - At 0.138 the list expects 68.9 events of Mw ≥ 5 since 1964 against 14 in the class, and 2.7 of Mw ≥ 7 since 1905 (the chance of none 0.066; none is known on the old plane, and the years before 1960 were not recounted on the new footprint).
  - The rates are 3.6 times below those of 0.5 (4.2 in this section): 1.10 events of Mw ≥ 5 per year, 0.157 of Mw ≥ 6, an Mw ≥ 8 once in 443 years. The interface gives 0.090 g of 0.371 g at Puerto Aysén and 0.014 g of 0.059 g at Punta Arenas (PGA 475 yr, `haz-22`).
  - b is that of the southernmost segment, 0.844 in `stats-23` ("the b of Valdivia (0.861)" of step 1 is the value of `cat-23`); the class holds 14 events of Mw ≥ 5 since 1964 (15 then).
- Present numbers and the table of the rule: `docs/methods/INTERFACE.md`, "The Antarctic plane".

**Decision (Pablo, 5 Dec): coupling 0.12**, in place of 0.5. "Yes. 0.12. Keep our reasoning to choose that coupling."

**The reasoning, step by step**
1. **Why a budget and not a fit.** The plane has too few events for a fit of its own: 165 in the class, 15 of Mw ≥ 5 since 1964. Its rates therefore come from a moment budget, χ μ A v, with the b of Valdivia (0.861) and Mmax 8.5 (D-IF-10). Pablo, 5 Dec: "no seismic fit. Keep the reasonable geodetic."
2. **The only free quantity is the coupling.** Pablo: "Our only playable variuable is the coupling." The rates are proportional to it; b, Mmax and the corner do not change.
3. **The old value did not hold.** 0.5 had no source, and it expected 19.9 events of Mw ≥ 6 since 1964 where one occurred, and 145 of Mw ≥ 5 where 15 occurred.
4. **Which events to use.** Those of Mw ≥ 6, the magnitude of Pablo's rule (step 7). He doubted the completeness even there: "I cant say for sure that we are complete at M>6 from 1964, I think that actually is more recent." My reading, not his words: the smaller events are not taken as complete on that remote plane.
5. **From when they are complete.** From 1964 at the latest, the window of every other interface unit.
   - ISC-GEM took every event above Ms 5.5 from 1960, and only above 6¼ for 1918–1959 (storchak_2013 p. 810; digiacomo_2018 p. 1877, both *held*).
   - Around the plane the catalogue lists 19 events in 1964–1972 with magnitudes down to Mw 4.4; a catalogue that located those did not miss an Mw 6.
   - A local Mc cannot be measured: no node of the Mc maps has 100 events within 250 km of the plane before 2020.
   - Completeness cannot explain the old misfit: 0.5 would need the catalogue to be complete at Mw 6 only since 2012.
6. **The count.** One event: 8 November 2024, Mw 6.3 (GCMT), 46.78° S, 75.64° W, a thrust on a plane dipping 28° to the east. The six events of the class with a mechanism are thrusts on an east-dipping plane (dips 8–28°; one oblique, 46°), so the class does hold interface events.
7. **The rule (Pablo).** "I want the coupling for which 1 event Mw>6.0 is within the 95% tail": the largest coupling at which the observed count is still inside the 5–95 % band of the model, the band of every record check in this project.
8. **The number.** A Poisson count of 1 sits on the 5 % tail at a mean of 4.74 events. At 0.5 the list expects 19.9 since 1964, so χ = 0.5 × 4.74 / 19.9 = 0.119, rounded to 0.12.

**What 0.12 is and is not**
- It is the upper limit that the record of Mw ≥ 6 allows, on the safe side for the hazard. It is not the best estimate: the one event of Mw ≥ 6 gives 0.03, and the events of Mw ≥ 5 give 0.05 (95 % range 0.03–0.09).
- It over-predicts the smaller events: 34.4 of Mw ≥ 5 expected since 1964 against 15, and 12.8 of Mw ≥ 5.5 against 5. It is accepted on the reading that those events are not complete there (my reading of the rule, step 4). Against that reading: the Mw ≥ 5 estimate does not move with the first year of the window (0.052, 0.060, 0.059 from 1964, 1973, 1990).
- At Mw ≥ 7 it expects 1.25 events since 1905 against none (P 0.29), inside the band.

**How the number moves**

| choice | coupling |
|---|---|
| as decided: Mw ≥ 6 from 1964, one event, the 5 % tail | **0.12** |
| the two-sided 95 % interval (2.5 % tail) | 0.14 |
| complete at Mw 6 only from 1976 / 1990 / 2000 | 0.15 / 0.20 / 0.28 |
| window from 1960, four events (three of them within three years of the Valdivia earthquake) | 0.22 |
| every event south of 46.2° S counted as if on the plane, best estimate from Mw ≥ 5 / from Mw ≥ 6 since 1960 | 0.09 / 0.17 |

**What it changes**
- The rates fall by a factor of 4.2: 0.55 events of Mw ≥ 5 per year (2.3 before), 0.075 of Mw ≥ 6 (0.32), and an Mw ≥ 8 once in about 1 000 years (236).
- At the cities, little: the whole interface gives 0.10 g at Puerto Aysén where the total is 0.37 g, and 0.02 g at Punta Arenas where it is 0.05 g (PGA 475 yr, with the old coupling). On the map it lowers the outer coast south of 46° S, where the plane is the nearest source. The new hazard has not been run.
- It ties this plane to the message of the note: a moment budget is kept only as far as the record allows.

**Still to find for the paper:** a published coupling for the Antarctic–South America margin. None was read for this.

Files: `trials/interface_audit/antarctic.py`, `antarctic_chi.py`, `antarctic_chi.csv`, `antarctic_periods.csv`; Reports IF_06 (section 9), IF_10 and IF_11 in `orchestration/IF.md`.

## 13. The tree and the tornado (decided 5 and 6 Dec)

**The tree.** The full margin alone; rate model seismic / moment-constrained (coupling 0.8) 0.5 / 0.5; (a, b) at the 5th percentile, the fit and the 95th percentile 0.185 / 0.63 / 0.185 under the seismic model; Strasser / Allen–Hayes 0.5 / 0.5; the Antarctic plane always on at coupling 0.12 (the value of 5 Dec on the old plane; by the same rule 0.066 at 1.97 cm/yr on the present plane, section 12). **In the final run two of these fixed levels differ:** the scaling is Allen–Hayes alone (DECISIONS item 26, 13 Dec, chosen after a result; Strasser and Thingbaijam are tornado rows), and the Antarctic coupling is 0.138 at 1.97 cm/yr (item 17). It replaces the two geometries of D-IF-03, and it is an exception to D-LT-01: the segment geometry spreads −26 to +28 %, and it leaves the tree because the record does not support it, not because it is small.

**Words.** The moment-constrained model ("rule H" in DECISIONS and in the code) keeps the catalogue's line and puts the plate budget that the line leaves over into a characteristic earthquake at the top: a bell of magnitudes centred on the larger of the fitted corner and the magnitude of the whole surface, σ 0.286, from 2 σ below to 0.5 σ above (D-IF-01, D-IF-13).

**The tornado.** Interface PGA 475 yr, in % against the row's base: as measured in `haz-07` at the 13 coastal sites (the six master units from the trial `trials/master_segments/`), and in the final run:

| group | row | against | size, % (`haz-07`, 13 coastal sites; "trial" where said) | final run (`haz-22`, 23 sites) | state |
|---|---|---|---|---|---|
| segmentation | six master units, each with its own fit | reference | −27 to +17 (trial) | −36 to +16 | tornado row `master_own` |
| rate model | moment-constrained, coupling 0.8 | reference | +5 to +7 | +2.6 to +9.9 | tree branch |
| rate model | coupling 0.7, 0.9 | coupling 0.8 | −3 to −2, +2 to +3 | −3.8 to −1.1, +1.1 to +3.9 | row |
| rate model | the characteristic earthquake allowed up to 2 σ above its central magnitude (0.5 σ in the tree) | coupling 0.8 | −3 to −1 | −3.5 to −1.1 | row |
| rate model | the plate budget counted only on the surface deeper than 10 km | coupling 0.8 | −2 to −1 | −2.5 to −0.7 | row |
| fit | (a, b) at the 5th, 95th percentile, the spread from whole sequences resampled | reference | −13 to −12, +14 to +15 | −17 to −11, +14 to +21 | tree branches |
| fit | the same percentiles, the spread from a negative binomial on 2-year counts | reference | −14, +16 | −19 to −12, +15 to +22 | rows |
| fit | the same percentiles, the plain Poisson spread of the fit | reference | −8, +9 | −12 to −7, +9 to +14 | rows |
| fit | declustered rates: nearest neighbour; Gardner–Knopoff; Grünthal; Uhrhammer | reference | −16; +3 to +5; +10 to +14; −22 to −20 | −16 to −13; +3 to +20; +9 to +33; −20 to −17 | rows |
| fit | cut at Mmax; Mmax pad 0, 0.4; NonLinLoc catalogue | reference | 0; −2, +2; 0 | −0.9 to −0.5; −3.2 to −0.5, +0.5 to +2.8; +0.1 to +0.2 | rows |
| source | bottom at 60 km (also under the moment-constrained model); aspect ratio 2 | reference | −5 to +7 (−3 to +7); −1 to +3 | −7 to +15 (−5 to +20); −2 to +3 | rows |
| scaling | Strasser, Allen–Hayes alone; Thingbaijam | reference | +2 to +5, −5 to −2; +12 to +16 (against Strasser / Allen–Hayes 0.5 / 0.5) | against Allen–Hayes alone, the tree's relation since item 26: Strasser +4 to +11; Thingbaijam +19 to +30; no Allen–Hayes row | rows |
| ground motion | the other GMM sets (HAZ) | reference | −24 to +21 | HAZ's: `docs/methods/GROUND_MOTION.md` | rows |

The ranges of the final run are wider mostly because its 23 sites include the inland ones (Calama, Santiago); the 13 coastal sites of `haz-07` did not.

- **Out of the tornado for bad fits (Pablo, 6 Dec):** the seven segments with own fits (0.66–2.32 of their Mw ≥ 7 record), the seven segments moment-constrained (26.3 against 14.1 events of Mw ≥ 8), and the six master units with the margin's b and rate (they miss the units' Mw 5–6.5 events by × 0.35 to × 2). With them go b shared and the margin's b inside the seven segments.
- **Their sizes stay citable** from `haz-07` and the trial: −26 to +28 % (seven segments), +9 to +60 % (their moment-constrained version, against them), −24 to +8 % (master units with the margin's law), −17 to +26 % and −27 to +15 % (b).
- **The three percentile rows** differ only in how the spread of (a, b) is measured (D-STA-08): whole sequences resampled 2 000 times in the tree; a negative binomial on the counts in 2-year windows (kagan_2010 eq. 32, p. 1317; rollins_2024 pp. 155, 161–163); the covariance of the fit with every event independent.
- **Everything else that was tried** is written up only (section 3): the two units, the 64 segmentations, area sharing and the switch at Mw 7 on seven segments, automatic completeness per unit, every segmented moment-constrained model on the six units, Taltal at 26° S, the Antarctic plane at 0.5.
- The full record of this decision is Report IF_12 in `orchestration/IF.md`.
- **Since 6 Dec (note of 12 Dec):** the table above is the tornado as measured in `haz-07`. The rows of the model now, with the catalogue rows added and dropped since (the ± 20 km and ± 12.5 km bands, the Hakimhashemi–Grünthal table, the old magnitudes out), are in `docs/methods/INTERFACE.md`, "The tornado" (28 rows since `if-12`).
- **How the judgement was reached** (the criteria changed while the models were compared) is recorded in `docs/methods/INTERFACE.md`, "Chosen after a result".

## 14. The trial numbers in the final run (FIXES_01, 14 Dec)

The audit of the final model (`orchestration/AUDIT_FINAL.md`; `runs/audit/audit-01/numbers.csv`) compared every number of this note with the final run: 42 hold, 40 moved, 64 are trial numbers that no final run rebuilds. The numbers that moved, with their run (recomputed by me from `stats-23`, `if-12` and `haz-22`, except where the audit is named):

| section | claim | in the trials | final run |
|---|---|---|---|
| 3, row 12 | Fray Jorge coast, total PGA 475 yr, without and with the master units | 1.61 → 1.49 g (trial) | reference path 1.363 g → `master_own` 1.282 g (−5.9 %); the tree 1.399 g (`haz-22`) |
| 3, row 16 | full margin, seismic: expected / observed at Mw ≥ 7, 7.5, 8, 8.5 | 55.4 / 56.7, 26.6 / 31.8, 11.1 / 14.0, 6.0 / 7.7 (`stats-11`) | 56.0 / 57.8, 27.0 / 32.9, 11.3 / 14.6, 6.1 / 8.3 (`stats-23`) |
| 3, row 16 | N(≥ 7) of the margin against the fit floor | within 8 % up to a floor of Mw 6.5 (trial) | up to +9.1 % (floor 5.6); floors tabulated to 6.0 (`stats-23`, `fits_floor.csv`) |
| 3, row 17 | full margin, moment-constrained: expected / observed | 27.4 / 31.8 at Mw ≥ 7.5, 6.8 / 7.7 at Mw ≥ 8.5 | 27.8 / 32.9, 6.9 / 8.3 (`if-12`, `record.csv`) |
| 4.2 | master units, expected ÷ observed at Mw ≥ 7 | 1.41, 1.40; 0.61, 0.70; 0.75 (`stats-13`) | 1.41, 1.33; 0.61, 0.70; 0.77 (`stats-23`) |
| 4.5 | convergence rate of the budget | 6.6 cm/yr | 6.7 cm/yr (item 12); the margin's fit releases 0.564 of μ A v, the characteristic event returns every 592 yr (`stats-23`, `if-12`) |
| 4.7 | Mw ≥ 8.5 since 1550, the margin's fit and the record | 6.0 expected, 7.7 observed | 6.1 and 8.3 (`stats-23`) |
| 4.11, 13 | the tornado | `haz-07`, 13 coastal sites | the column "final run" of the table in section 13 |
| 5 | events of Mw ≥ 7 per segment in its windows | 3.8–10.9 (`stats-11`) | 3.8–11.8 (`stats-23`) |
| 6 | Fray Jorge coast, total, full margin alone | 1.52 g (trial) | 1.399 g (`haz-22`) |
| 6 | the 2° band check of hypocentres south of 39.5° S | 10.5 against 1.75 | dropped from the note and the paper (DECISIONS, "Validation of INTERFACE.md") |
| 12 | Antarctic plate rate, trench-normal | 1.82 cm/yr (`if-06`) | 1.97 cm/yr (`stats-23`) |
| 12 | Antarctic coupling and N(≥ 6) | 0.12 (old plane), 0.066 at 1.97 cm/yr; 0.075 per yr | 0.138 at 1.97 cm/yr; 0.157 per yr (`if-12`, item 17) |
| 12 | Antarctic b; class events of Mw ≥ 5 since 1964 | 0.861; 15 (`cat-23`) | 0.844; 14 (`stats-23`) |
| 12 | expected against observed, Mw ≥ 5 since 1964 | 34.4 against 15 (at 0.12) | 68.9 against 14 (at 0.138) |
| 12 | Mw ≥ 7 since 1905: expected, chance of none | 1.25, 0.29 | 2.71, 0.066 |
| 12 | rates against those of coupling 0.5; Mw ≥ 5, ≥ 6 per yr; an Mw ≥ 8 once in | 4.2 times lower; 0.55, 0.075; about 1 000 yr | 3.6 times lower; 1.10, 0.157; 443 yr |
| 12 | interface / total PGA 475 yr at Punta Arenas; Puerto Aysén | 0.02 / 0.05 g; 0.10 / 0.37 g (old coupling) | 0.014 / 0.059 g; 0.090 / 0.371 g (`haz-22`) |
| 13 | scaling in the tree | Strasser / Allen–Hayes 0.5 / 0.5 | Allen–Hayes alone (item 26) |
