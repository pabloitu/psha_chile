# SEGMENTATION: the interface segment limits (the record)

**Status (14 Dec 2026; FIXES_01, after the audit AUDIT_01).** The model is the full margin alone (D-IF-03; Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado"). The numbers are of the final run (DECISIONS, "One final run", 13 Dec: `stats-23`, `if-12`; hazard at the 25 sites `haz-22`); where a number is of the frozen run before it (tag `final-2026-12`: `stats-18`, `if-10`, `haz-18`) or older, the run is named.
- **The seven segments** below were the geometry branch of the interface tree from 20 Nov to 5 Dec (full margin / seven segments, 0.5 / 0.5). They are now the record:
  - STATS still fits them (`stats-23`, units seg1–seg7) for the large-event checks of D-STA-16;
  - DATA keeps their footprints and limit lines (`data/raw/shapes/`, `data-12`);
  - no source reads them.
- **The seven segments left the tornado** on 6 Dec for bad fits (D-IF-16), with their moment-constrained version and the b options inside them.
- **The only segmented model left** is the tornado row `master_own`: six master units cut at four of these limits (19.1, 23.3, 29.9, 37° S) and at Taltal, 25.5° S, in place of 26° S. Each has its own fit on the margin's completeness table (`stats-23` units `master1`–`master6`, sources `if-12`; `docs/methods/INTERFACE.md`). In the hazard (`haz-22`: 25 sites, PGA, SA(0.2) and SA(1.0), 475 and 2475 years) the row changes the interface hazard by −39.2 % (Calama) to +18.2 % (Valparaíso) and the total by −28.7 % (Mejillones) to +9.6 % (Valparaíso). In `haz-18` it was −41.9 to +12.0 % and −31.9 to +5.7 %: the row is now measured against a reference with Allen–Hayes alone (DECISIONS, item 26), on the fits of `stats-23`.
- **Why the segments are not in the model** (eleven reasons, the 17 models tried, the frame for the manuscript): `docs/methods/INTERFACE_SEGMENTATION.md`.

This note keeps what the limits are and why they were drawn where they are (CAT_03, 20 Nov; DATA_03, 21 Nov). Working notes and maps: `orchestration/archive/CAT_3.md` (Addenda 1–5) and `trials/segment_limits/`.
- **METHODS_03 (12 Dec; second pass 13 Dec):** an origin tag per rule (section 2), the list "Chosen after a result", the flags. The numbers were then those of the frozen run `stats-18`, whose fits of the segments and the master units equal `stats-13`. They are now those of `stats-23` (FIXES_01, 14 Dec), which differ by the catalogue corrections of the final run (`docs/methods/STATS.md`). The pages cited for the limits are as CAT_03 read them (`orchestration/archive/CAT_3.md`); they were not opened again in the review of 11 Dec.
- **After the freeze:** nothing on the post-freeze list of DECISIONS touched the limits. Its catalogue items are in the final run (DECISIONS, "One final run", item 4). Copiapó 1859 at Mw 7.5 ± 0.5 raises the observed Mw ≥ 7 of seg4 (26–29.9° S) from 6.6 to 7.3 events and of the master unit 29.9–25.5° S from 8.0 to 8.6; every check of the segments and the master units stays inside its band (`stats-23`, `fits.csv`).

## 1. Method

### Why two branches were kept until 5 Dec (as written on 20 Nov)
- Geometry can inhibit multisegment ruptures, but it does not prohibit them:
  - abrupt changes of dip or strike raise the chance that simulated Mw 8–9 ruptures stop (herrera_2024, abstract only);
  - ruptures still cross barriers: 1730 crossed 29.9° and 32° S (ruiz_2018 Fig. 2; molina_2021 p. 20).
- Neither model captures this behaviour on its own: the segmented model stops every rupture at a limit, and the full-margin model ignores the limits.
- So the two were kept as end-members, 0.5 / 0.5.
- PSHA could represent the behaviour with rates for each rupture extent, but those rates are hard to get without synthetic catalogues.

The test on the record replaced this argument (Reports IF_05 to IF_12):
- the seven segments' own fits expect 0.66–2.32 times their record of Mw ≥ 7 events (`stats-11`, the base of the test; 0.66–2.30 in `stats-23`);
- their moment-constrained version expects 26.3 events of Mw ≥ 8 against 14.1 observed;
- of the 64 partitions of the limits, the fewer the rate units, the better the record is described.

### The seven segments (° S)
15.5 | 19.1 | 23.3 | 26 | 29.9 | 32 | 37 | 45.55

| Segment | Limits | Ruptures inside | Basis |
|---|---|---|---|
| Southern Peru–Arica | 15.5–19.1 | 1604, 1784, 1868, 2001 | 15.5° S: box edge, Ilo (contreras-reyes_carrizo_2011 p. 52). 19.1° S: barrier of molina_2021 p. 18; the 1868 / 1877 limit (comte_1991 Fig. 1; ruiz_2018 Fig. 1); the Arica bend (bejarpizarro_2013 p. 465; vigny_2022 p. 12) |
| Northern Chile (1877) | 19.1–23.3 | 1877, 2014, 2007 | 23.3° S: Mejillones (metois_2013 p. 7; victor_2011 pp. 3, 17; molina_2021 p. 18); 1877 and 2007 end there and 1995 starts there |
| Antofagasta | 23.3–26 | 1995, 1987, 1966 | 26° S: north end of 1922 and 1819 (metois_2014 p. 2; klein_2018 Fig. 1b; bravo_2026 p. 44); nishenko_1985 p. 3606; ruiz_2018 p. 43 |
| Atacama | 26–29.9 | 1819, 1918, 1922, 1946, 1983 | 29.9° S: La Serena low-coupling zone (metois_2014 p. 9; molina_2021 p. 18); Challenger fracture zone (contreras-reyes_carrizo_2011 p. 55) |
| Illapel | 29.9–32 | 1880, 1943, 2015, 1971 | 32° S: Los Vilos; Juan Fernández Ridge (contreras-reyes_carrizo_2011 p. 53; metois_2016 p. 1439) |
| Central | 32–37 | 1822, 1906, 1985, 2010 (north part) | unchanged |
| Southern | 37–45.55 | 1960, 1837, 1575 | unchanged |


The six master units of `master_own` join seg2 and seg3 (37–29.9° S) and move the 26° S limit to 25.5° S (Taltal), so seg5's footprint is shared at that parallel.
- Master limits, ° S: 15.5 | 19.1 | 23.3 | 25.5 | 29.9 | 37 | 45.55.
- 25.5° S is where klein_2018 (pp. 1930–1931) puts the stop of the Taltal coupling low (Report IF_07).

### Drawing
Each limit is a line through the limit latitude at the trench, running perpendicular to the trench, down the Slab2 dip direction to the bottom edge (Pablo, 20 Nov).
- At Arica (19.1° S) the trench strikes about N36°W, so a cut along the parallel would move the down-dip end by about 120 km. The same applies at 15.5° S.
- At the other limits the two ways differ by 9–28 km.

- The master limit at 25.5° S has no DATA line: the master units are cut along the parallel (`interface/build.py:geometry`; `stats/run.py:master` splits seg5's events by the epicentre).

### Limitations of the limits (as written on 20 Nov)
- 1730 (about 28.6–36.4° S) fits only in the full-margin branch.
- 19.1° S is the least certain limit. giovanni_2002 sees a gap at 18.1–19.9° S, and contreras-reyes_carrizo_2011 treat 15.5–23.5° S as one gap.
- 26° S lies about 70 km south of the Taltal coupling low (25.1–25.6° S; klein_2018; molina_2021). It was kept so that the Antofagasta segment is large enough to fit (Pablo).
- 1877 may be only about 20.5–22.5° S, Mw ~8.5 (vigny_2022; metois_2013) rather than about 19–23° S. That matters for Mmax, not for the limits.
- Since 5 Dec, 26° S is no longer a model limit: in `master_own` the Taltal limit is 25.5° S.

## 2. Rules

### Flags
**Ours, not approved:** none. Row 2 (an event outside every footprint goes to the nearest; a session default written into D-DAT-01) was approved with the validation of `STATS.md` (Pablo, 13 Dec: "agree with everything"; DECISIONS, "Validation of STATS.md", row 45): no source reads the segments.

**Approved on 13 Dec:** the details of the master units (the split of seg5 at the parallel, the surfaces, Mmax at least the filling magnitude; `docs/methods/STATS.md`, row 18), with the technical items: "sí, está bien" (DECISIONS, "The rules not yet approved, from METHODS_03").

**The note, the code and DECISIONS disagree**
1. **D-IF-03 has two parts.** It holds the decided geometry (the full margin alone) and keeps the segment limits only as the record. The DATA rules (D-DAT-01, D-DAT-03) still describe the seven segments' footprints and the event assignment by footprint; they now serve STATS's record units and the master units.
2. **D-STA-06** still lists seg1–seg7 as interface units (`docs/methods/STATS.md`, flag 1).
3. **The rows "b shared" and "b of the margin"** left the tornado with the segments; D-IF-16 lists them under Pablo's "bad fits" sentence, which names three other rows (REVIEW_AUDIT A 12).
4. **26° S.** The working notes of CAT_03 first say "26° S: no published basis found" (`archive/CAT_3.md`, Addendum); the table of section 1 gives one from a later addendum (the north end of 1922 and 1819). Not re-read here.

### Chosen after a result
What was seen, with the number, and what was chosen (REVIEW_AUDIT B 9 and E; `docs/review/AUDIT_after_result.csv`, rows `STATS_a-08`, `-10`, `-26`, `-27`, `STATS_b-09`).
- **The limits were reopened after a check failed.** Seen (STATS_01): 32–26° S expects 17.1 events of Mw ≥ 7 against 9.8 observed, outside the band. A trial with the limit at 23° S passes everywhere but moves the mismatch north (13.4 observed against 8.0 fitted). Chosen: the seven segments of 21 Nov, with limits added at 23.3 and 19.1° S and 32–26° S split at 29.9° S; with them the failure is gone (TRIED_AND_DROPPED #118).
- **26° S rather than the Taltal low at 25.4° S.** Seen: the Taltal low lies about 70 km north of 26° S. Chosen: 26° S kept "so that the segment is large enough to fit" (Pablo, as `archive/CAT_3.md` records it).
- **seg3 and seg4 kept as fitted.** Seen: seg3 9.6 fitted against 4.4 observed, seg4 9.9 against 5.6 at Mw ≥ 7 (`stats-05`; 8.7 / 3.8 and 10.5 / 6.6 in `stats-18`; 8.7 / 3.8 and 10.8 / 7.3 in `stats-23`, with Copiapó 1859 at Mw 7.5), about twice the record, inside the band. Chosen: kept and stated (Pablo, 22 Nov: "It is what it is.").
- **Own b in every segment.** Seen: own b 0.82–0.98 against the margin's 0.96; a b shared by neighbours was looked at "only for a test". Chosen: own b (Pablo, 22 Nov: "I agree with the b handling. ... Great the results looks good.").
- **No merged segments.** Seen: under the moment-constrained model the seven segments expect 18.1 events of Mw ≥ 8.5 since 1550 against 7.9 observed; merged pairs 14.0–18.9. Chosen: Pablo, 23 Nov: "Ok, keep the previous segments." (TRIED_AND_DROPPED #119).
- **The segments left the model on the record test** (5 Dec). How the rate models were judged, and how the criteria changed on the way, is in `docs/methods/INTERFACE.md` and `INTERFACE_SEGMENTATION.md` (REVIEW_AUDIT C 1).

### Table
Origin: one of *published*, *ours, approved* (by Pablo), *ours, not approved*. Count: 0 published, 6 ours and approved, none ours and not approved.

| # | id | rule | origin | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-DAT-03 | Limits drawn perpendicular to the trench through the limit latitude at the trench, down the Slab2 dip direction | ours, approved | at Arica a cut along the parallel moves the down-dip end by about 120 km | Pablo, 20 Nov: "ok, perpendicular to the trench" | `data/raw/shapes/interface_segment_limits.geojson`; `data-12` | the two ways differ by 9–28 km away from Arica and 15.5° S |
| 2 | D-DAT-01 | An interface event belongs to the segment whose edge–60 km footprint holds its epicentre; outside every footprint, the nearest | ours, approved (13 Dec) | the segments add up to the margin | session default (STATS_08); approved with the validation of `STATS.md` (Pablo, 13 Dec: "agree with everything") | `stats/run.py:segment` | 1600, 1784 and 1913 stay in seg7 |
| 3 | D-IF-03 | The model is the full margin alone; the segments are the record; the segmented alternative is `master_own` | ours, approved | the record does not support the segments | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado"; 9 Dec: "We are all almost onboard of no segmentation." | `config/model.yaml` `interface` | segment geometry −26 to +28 % (`haz-07`, the record); `master_own` −39.2 to +18.2 % of the interface hazard (`haz-22`; −41.9 to +12.0 % in `haz-18`) |
| 4 | D-IF-16 | The seven segments, their moment-constrained version and the b options inside them are not tornado rows | ours, approved | bad fits | Pablo, 6 Dec (removing the rows "under the reason of bad fits") | `config/model.yaml` `interface.tornado` | sizes citable from `haz-07` |
| 5 | D-IF-03 (amended) | Master units: limits 19.1, 23.3, 25.5, 29.9, 37° S, own fits on the margin's table | ours, approved. 25.5° S after klein_2018 pp. 1930–1931 (as Report IF_07 read it) | the best segmented model, for the co-authors | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)" | `config/stats.yaml` `interface.master`; `stats/run.py:master` | every master-unit check inside (`stats-23`) |
| 6 | D-IF-03 (the record) | The seven limits, ° S: 15.5, 19.1, 23.3, 26, 29.9, 32, 37, 45.55 | ours, approved. Each limit rests on published boundaries (table of section 1; pages as CAT_03 read them) | published barriers and rupture ends | DECISIONS of 23 Nov: "each with a published basis … 26° S kept rather than the Taltal low at 25.4° S so the segment is large enough to fit (Pablo)"; attributed, not quoted | `data/raw/shapes/` (footprints and limit lines); `stats/run.py:units` | the record units seg1–seg7; no source reads them |

## 3. Tried and not used
Entries of `docs/methods/TRIED_AND_DROPPED.md`:
- #58 Segmenting the interface (seven segments, two units, six master units, every partition).
- #59 One rule for the rate of a segment.
- #60 A moment budget inside segments.
- #3 Ending the model at 17.1° S.
- #114 Nine segments with limits at Iquique and Baranquilla (scheme PB).
- #115 Three more rules for the rate of a segment.
- #118 A segment limit at 23° S, and the northern end at the Arica elbow (added 12 Dec).
- #119 Merging neighbouring segments under the moment-constrained model (added 12 Dec).

The other segment-limit schemes compared in CAT_03 (P1–P3, PA, PC, GEM) are listed among the items the readers were unsure about, at the end of that file.

## 4. Review with Pablo
(empty: filled in the second step)
