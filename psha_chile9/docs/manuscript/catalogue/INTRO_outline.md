# Paper C: introduction outline (17 Dec, current)

Five paragraphs, narrowing from subduction earthquakes to this catalog (CARS: territory ¶1–2, niche ¶3, Chile ¶4, occupying the niche ¶5).
Each paragraph: opening (context) → content → takeaway. One term for the categories: "type". Spelling: catalog, modeled. Magnitudes: $\rm{M_w}$, M≥7 (Seismica style).
Keys are in catalogue.bib; pages are journal pages [PDF page in brackets]. All read in full from refs/ unless marked.

## ¶1. Subduction margins host several types of earthquake
- Opening: subduction margins (plates converge, one sinks) host megathrust earthquakes above M 8. pacheco_1992 (p. 1306: subduction zones released 90% of the moment of large shallow earthquakes, 1900–1989).
- Content:
  - Other types coexist: in the slab, in the upper-plate crust, in the outer rise seaward of the trench. isacks_1968 (abstract only).
  - They differ physically: in-slab events radiate more energy for their moment. choy_kirby_2004 (abstract only); leyton_2009_b (p. 37: apparent stress ~90 vs ~30 bar, Chile).
  - At the same distance from the rupture, in-slab events shake harder than interface events of equal magnitude, and the excess grows with depth. youngs_1997 (p. 58: ~50 % larger, increasing with depth); atkinson_boore_2003 (pp. 1703, 1708: larger within ~100 km, faster decay).
- Takeaway: the type of an earthquake conditions the hazard it implies.

## ¶2. What hazard needs from a catalog
- Opening: PSHA estimates exceedance probabilities at a site from all sources. cornell_1968 (p. 1583: sources with activity rates, magnitude distribution, attenuation).
- Content:
  - Each source: rate and frequency–magnitude distribution from the catalog (gutenberg_richter_1944, abstract not read), ground motion from a GMM.
  - In subduction margins interface and in-slab sources are modeled apart (youngs_1997), so each earthquake needs its type (location, depth relative to the slab) and its size on one Mw scale (hanks_1979), the scale of rates and GMMs.
- Takeaway: a poor depth changes the type; a poor magnitude homogenization changes the counts of each type.

## ¶3. No single catalog gives this; merging, and how types are usually assigned
- Opening: no single catalog provides these properties over a long period.
- Content:
  - (i) local networks: small events, good locations, limited coverage in space and time, mixed magnitude scales; (ii) global: long coverage, larger events, lower accuracy (engdahl_2002; storchak_2013; digiacomo_2018); (iii) historical: centuries, large events, magnitudes and locations from felt reports and damage (lomnitz_2004; cabello_2025).
  - Depths weakest: defaults; good depths (depth phases, calibrated locations) for a subset (weston_2018 p. 474; bergman_2023 p. 485).
  - Merging combines strengths and homogenizes Mw (lolli_2014; lolli_2023), but inherits uneven depths and completeness varying in time and space (woessner_wiemer_2005 p. 684).
  - Usual practice: one depth, one magnitude without error, one type by a fixed rule — depth cut (youngs_1997 p. 59: below 50 km where no mechanism) or band around a slab model (hayes_2018; riedelhornig_2026 p. 4; haynie_2026 [PDF p. 2]).
  - Some hazard models keep part of the uncertainty: partial type likelihoods (rollins_2024 p. 163), random depths (danciu_2021 p. 114).
- Takeaway: most catalogs drop the uncertainty, which passes unseen into the rates of each type.
- Possible split: start a new paragraph at "usual practice".

## ¶4. Chile
- Opening: Chile hosts all these types.
- Content:
  - Megathrust: Valdivia 1960 (Mw 9.5), Maule 2010 (Mw 8.8) (ruiz_2018 p. 39 [3]; santibanez_2019 p. 32). Crustal: Aysén Fjord 2007 on the Liquiñe–Ofqui Fault Zone (Mw 6.1, 6.2) (legrand_2011 p. 154).
  - The most damaging earthquakes are often in-slab: Santiago 1647, probably in-slab (ruiz_2018 p. 52 [16]), practically destroyed the city, killing a fifth of its inhabitants (udias_2012 p. 1640 [2]); Chillán 1939 (Mw 7.8), the most destructive in Chile (ruiz_2018 p. 45 [9]); Punitaqui 1997 (Mw 7.1, 68 km) collapsed adobe houses (pardo_2002 p. 199); Tarapacá 2005 (Mw 7.8, ~100 km) destroyed almost all adobe houses nearby (ruiz_2018 p. 41 [5]).
- Takeaway: most of Chile's more destructive earthquakes occurred within the subducted plate (pardo_2002 p. 199).
- Not here (decided 17 Dec): long-record argument, double seismic zone, crustal maximum magnitudes, existing Chilean catalogs (they go to the data section), CSN catalog.

## ¶5. This study
- Opening: we present a catalog of Chile designed for hazard that keeps, for every earthquake, the uncertainty in its magnitude, depth and type (the gap stated positively, no comparison).
- Content:
  - [N] global, regional and historical catalogs merged; [N] earthquakes, [first year]–2026, 15.5–58° S.
  - Each earthquake: (i) Mw with its uncertainty, from relations derived on Chilean data (confirm against AUDIT_MW); (ii) hypocenter with depth uncertainty; (iii) a weight per type (interface, in-slab, crustal, outer rise) from depth, depth uncertainty relative to the slab and mechanism, summing to one.
  - Completeness in time; versions that bound the classification (± 12.5 / ± 20 km bands, NonLinLoc depths).
- Takeaway (the answer, from cat-46): how earthquakes are shared among types at Mw ≥ 5, 6, 7; how many cannot be assigned to one type, and where; how much this changes between versions. Record level only, no rates (paper A).
- Close: input of the companion hazard and fault studies; open data and code (Zenodo DOIs).

## Rewrite procedure (17 Dec)
1. Reverse outline by hand: one sentence per paragraph, without the draft.
2. Write each paragraph's opening and takeaway first.
3. Fill the middle from this sheet, with the draft closed.
4. Sentence pass: link to previous sentence first, new point last; split sentences with two new points (Gopen and Swan 1990).
5. Consistency pass: "type", catalog/modeled, $\rm{M_w}$.
6. Citation pass. 7. Feedback (Mensh and Kording 2017, rule 10).

## Notes
- Pablo's note on single catalogs (16 Dec): local networks have azimuthal gaps; global lack location accuracy; depth varies with wave type; the best catalogs lack coverage in time.
- AI-detector concern (17 Dec): rewrite from ideas in Pablo's words once the five paragraphs are settled. Style reference: floatCSEP JOSS paper; Italy SRL 2024 and NZ BSSA 2024 PDFs to add.
- REFERENCES.md fixes: add DOIs for astiz_1988, lomnitz_2004, hanks_1979, youngs_1997, idini_2017; mark PDFs held for youngs_1997, idini_2017, woessner_wiemer_2005; petersen_2024 p. 30 does not support the classifier claim (also in CLASSIFICATION.md).
