# SEGMENTATION: the interface segment limits (the record)

**Status (6 Dec 2026).** The model is the full margin alone (D-IF-03; Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado").
- **The seven segments** below were the geometry branch of the interface tree from 20 Nov to 5 Dec (full margin / seven segments, 0.5 / 0.5). They are now the record:
  - STATS still fits them (`stats-13`, units seg1–seg7) for the large-event checks of D-STA-16;
  - DATA keeps their footprints and limit lines (`data/raw/shapes/`, `data-09`);
  - no source reads them.
- **The seven segments left the tornado** on 6 Dec for bad fits (D-IF-16), with their moment-constrained version and the b options inside them.
- **The only segmented model left** is the tornado row `master_own`: six master units cut at five of these limits (19.1, 23.3, 29.9, 37° S) and at Taltal, 25.5° S, in place of 26° S. Each has its own fit on the margin's completeness table (`stats-13` units `master1`–`master6`, `if-07`; `docs/methods/INTERFACE.md`).
- **Why the segments are not in the model** (eleven reasons, the 17 models tried, the frame for the manuscript): `docs/methods/INTERFACE_SEGMENTATION.md`.

This note keeps what the limits are and why they were drawn where they are (CAT_03, 20 Nov; DATA_03, 21 Nov). Working notes and maps: `orchestration/archive/CAT_3.md` (Addenda 1–5) and `trials/segment_limits/`.

## 1. Method

### Why two branches were kept until 5 Dec (as written on 20 Nov)
- Geometry can inhibit multisegment ruptures, but it does not prohibit them:
  - abrupt changes of dip or strike raise the chance that simulated Mw 8–9 ruptures stop (herrera_2024, abstract only);
  - ruptures still cross barriers: 1730 crossed 29.9° and 32° S (ruiz_2018 Fig. 2; molina_2021 p. 20).
- Neither model captures this behaviour on its own: the segmented model stops every rupture at a limit, and the full-margin model ignores the limits.
- So the two were kept as end-members, 0.5 / 0.5.
- PSHA could represent the behaviour with rates for each rupture extent, but those rates are hard to get without synthetic catalogues.

The test on the record replaced this argument (Reports IF_05 to IF_12):
- the seven segments' own fits expect 0.66–2.32 times their record of Mw ≥ 7 events;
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
1. **D-IF-03 has two parts.** It holds the decided geometry (the full margin alone) and keeps the segment limits only as the record. The DATA rules (D-DAT-01, D-DAT-03) still describe the seven segments' footprints and the event assignment by footprint; they now serve STATS's record units and the master units.
2. **D-STA-06** still lists seg1–seg7 as interface units (`docs/methods/STATS.md`, flag 1).

### Table
| # | id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|
| 1 | D-DAT-03 | Limits drawn perpendicular to the trench through the limit latitude at the trench, down the Slab2 dip direction | at Arica a cut along the parallel moves the down-dip end by about 120 km | Pablo, 20 Nov | `data/raw/shapes/interface_segment_limits.geojson`; `data-09` | the two ways differ by 9–28 km away from Arica and 15.5° S |
| 2 | D-DAT-01 | An interface event belongs to the segment whose edge–60 km footprint holds its epicentre; outside every footprint, the nearest | the segments add up to the margin | session default (STATS_08) | `stats/run.py:segment` | 1600, 1784 and 1913 stay in seg7 |
| 3 | D-IF-03 | The model is the full margin alone; the segments are the record; the segmented alternative is `master_own` | the record does not support the segments | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado" | `config/model.yaml` `interface` | segment geometry −26 to +28 % (`haz-07`); `master_own` −27 to +17 % |
| 4 | D-IF-16 | The seven segments, their moment-constrained version and the b options inside them are not tornado rows | bad fits | Pablo, 6 Dec (removing the rows "under the reason of bad fits") | `config/model.yaml` `interface.tornado` | sizes citable from `haz-07` |
| 5 | D-IF-03 (amended) | Master units: limits 19.1, 23.3, 25.5, 29.9, 37° S, own fits on the margin's table | the best segmented model, for the co-authors | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)" | `config/stats.yaml` `interface.master`; `stats/run.py:master` | every master-unit check inside (`stats-13`) |

## 3. Tried and not used
Entries of `docs/methods/TRIED_AND_DROPPED.md`:
- #58 Segmenting the interface (seven segments, two units, six master units, every partition).
- #59 One rule for the rate of a segment.
- #60 A moment budget inside segments.
- #3 Ending the model at 17.1° S.

The segment-limit schemes compared in CAT_03 (P1–P3, PA–PC, GEM; 23 against 26° S) are listed among the items the readers were unsure about, at the end of that file.

## 4. Review with Pablo
(empty: filled in the second step)
