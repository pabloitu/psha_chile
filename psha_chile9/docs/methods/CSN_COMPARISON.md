# CSN_COMPARISON: our model against the CSN model (MASCSN26), what we found and what we decided

**Parked (13 Dec 2026, METHODS_03).** Pablo, 11 Dec: "No need to reproduce the CSN model yet." (Q-92); the comparison is not rerun until the collaborators send their files. This note is the record as it stood on 6–10 Dec: its numbers are of the runs named in it (`haz-07` to `haz-09`, `csn-01`), not of the final run, and it was not brought in line with the reviewed code. On 14 Dec, after the audit (`runs/audit/audit-01`), the value of the final runs was added beside an old number wherever the audit could measure it: the 25 sites `haz-22` (on `if-12`, `is-09`, `cr-26`), `stats-23`, `cat-41`, and `csn-02` (the comparison rebuilt on `haz-22`, still in progress on 14 Dec). The old numbers stay, with their run. The code of the comparison (`src/psha9/compare/`, `config/compare.yaml`) is not outside the chain of the final run, as this note said until 14 Dec: `hazard/tables.py` calls `compare/csn.py`, and the chain wrote `runs/hazard/haz-22/tables/csn.csv` (our total at the 25 sites against the CSN's published values).

Running record, kept by HAZ, so the comparison can be gone through again systematically. Started 3 Dec 2026 (Pablo: "These analysis needs to be written somewhere, please keep track of what we are discovering"). The full numbers and Pablo's words are in `orchestration/HAZ.md` (Report HAZ_02), `orchestration/CSN.md` (CSN_01) and `orchestration/CAT.md` (3 Dec); the rules in `orchestration/DECISIONS.md` (D-HAZ-12 summarises). Everything below the line "trial" is outside the pipeline. PGA 475 yr, Vs30 800, unless said.

## 1. Where we stand

| comparison | ours / CSN on the coast (Arica–Concepción) | source |
|---|---|---|
| total, our GMMs, against their published total | 1.6–1.9 (`csn-01`, `haz-03`). `haz-22`: 1.54–2.02 at the 11 coast sites (Calama, inland, 2.45) | CSN_01; `runs/hazard/haz-22/tables/csn.csv` |
| total, their GMM set | about the same as with ours (CSN_01). `haz-22`: 1.23–1.79 at the 11 coast sites, no longer the same as with ours: our total with our set is 0.94–1.34 of our total with theirs (Arica 1.34, Iquique 1.23, Concepción 0.94) | CSN_01; `runs/hazard/haz-22/tables/csn.csv` |
| interface alone, same GMMs and site | 1.17–1.46 (csn set 1.14–1.41). `csn-02`, on the interface of `haz-22` with the CSN's set, Vs30 800, from Mw 5.5: 0.97–1.29 at the sites from Arica to Concepción (inland sites included), 0.97–1.01 from Huasco to Valparaíso | `trials/interface_bridge/`; `runs/compare/csn-02/tables/waterfall.csv` |
| total after the 3 Dec prunings and without in-slab above 50 km, their GMMs | 1.3–1.7 (Fray Jorge 1.42, Antofagasta 1.41, Concepción 1.68) | `trials/inslab_coast/total.png` |

The CSN's published values carry their Contreras & Boroschek (2015) branch (not in OpenQuake, about × 0.9 on theirs) and Vs30 900 (±0.2 %). Their in-slab is not in their repository and cannot be split out of their table (CSN_01).

## 2. Decided: changes to the tree

| change | rule | effect | why |
|---|---|---|---|
| no moment-constrained rates on the segments; on the full margin seismic / moment-constrained stays 0.5 / 0.5; levels kept | D-IF-14 (3 Dec) | with the next line: interface −7 to −17 % north of 30° S, −2 to −5 % from Valparaíso south; total up to −14 % (Antofagasta) | the segment lists fail the record check (Mw ≥ 7.5 since 1830: 46.7 expected, 32.0 observed); the margin list passes (27.4 against 31.8) |
| rupture scaling Strasser and Allen–Hayes 0.5 / 0.5, Thingbaijam out. Reversed on 13 Dec (DECISIONS, "One final run", item 26): Allen–Hayes alone in the tree of the final run, Strasser and Thingbaijam as tornado rows | D-IF-05 (3 Dec) | (above) | 24 slip models of seven Chilean ruptures: Strasser −0.05 σ, Allen–Hayes +0.13 σ, Thingbaijam −1.15 σ (supplement figure 59 K) |
| no declustered rates in any family | D-STA-07 (1 Dec) | (none in the tree since 1 Dec) | the target is the exceedance from any earthquake (section 3) |

Catalogue corrections for the next catalogue run (D-CAT-26; Pablo, 3 Dec: "Correct both"): 1751 to Mw 8.5 (lomnitz_2004 p. 370, an entry error in our table) and 1575 to Mw 9.0 (hocking_2021 pp. 2, 8); margin N(≥ 8) +0.9 % (row `mags`); 1730 still to be checked.

Both 3 Dec changes wait for IF's new source run (IF_04); HAZ then reruns the trees at the 21 sites and the grid. The preview is exact (the pruned tree is the same results reweighted): `trials/pruned_tree/pruned.csv`.

## 3. Kept as is: where we differ from the CSN, and why

The change is that of our interface (or total) if only that choice were theirs; median north (Arica–Antofagasta) / central (Taltal–Constitución) / Concepción.

| choice | CSN | ours | if theirs | argument to keep ours | against |
|---|---|---|---|---|---|
| declustering for rates | Gardner–Knopoff-type windows | none (D-STA-07) | −16 % everywhere; other algorithms −20 to +14 % (`trials/interface_bridge/`). Our declustering rows in `haz-22`, interface, all sites: from −19.8 % (Uhrhammer windows) to +33.2 % (Grünthal windows) | Poisson needs no declustered input; window methods lower b by construction and then give more Mw ≥ 8 mainshocks than the full catalogue gives earthquakes (× 1.15, × 1.31); they remove Iquique 1877 as an aftershock; the sign depends on the algorithm | common practice; their own fit raises their rates back (+19 to +53 %), so their MFD ends close to ours |
| magnitudes near Mw 5 | their homogenisation: mostly ISC mb converted (bravo_2026 Tables 6–7, pp. 24–25) | ours: the scale with the smallest scatter on Chilean pairs (D-MAG-02, D-MAG-07) | −7 % (stats-11 tables held), −12 % (re-measured) | our b stays within 0.031 over floors 5.0–6.0 (`stats-11`; within 0.034 in `stats-23`, 0.922–0.956); theirs on the same events drifts 1.02 → 0.91; the difference comes only from events crossing 5.0 (D-CAT-26); from floor 5.6 up both give the same Mw ≥ 8 rate within 10 % | neither side has a measured Mw for those events; the held tables were measured on our magnitudes |
| completeness | Stepp per zone (their Figs. 16, 19, 22) | measured Mc(t) and D-STA-03 (7.0 from 1905, 7.5 from 1830, 8.5 from 1550) | −5 % (margin), −1 to −14 % (segments) | Hakimhashemi–Grünthal confirms 7.0 (1904) and 7.5 (1834); every table tried moves the margin by ±5 % at most | Hakimhashemi–Grünthal cannot test Mw ≥ 8 (too few events; its "8.0 from 1570" is the method's default) |
| zoning | three separate faults, edges at 25 and 36° S | one margin, or seven segments that can link (D-IF-03) | −2 / −5 / −12 %; −26 % at Taltal | 1730 crosses two limits; edges stop every Mw ≥ 8.5 rupture at a zone limit and make the hazard dip there | none raised |
| rupture scaling | Leonard (2014) | Strasser, Allen–Hayes 0.5 / 0.5 (D-IF-05, 3 Dec); Allen–Hayes alone since 13 Dec (DECISIONS, "One final run", item 26) | −7 % (trial of 3 Dec, not measured again) | Leonard 2014 is a crustal relation (leonard_2014 p. 2953) and gives 0.65–0.8 × Strasser's area; ours fit the Chilean slip models | – |
| fit | Weichert per zone | tapered ML on the margin and segments | (inside the MFD rows) | the margin fit passes the large-event checks | – |
| MFD Mmax | theirs | D-STA-10 | −2 to −4 % | rule with a citation | – |
| MFD b | theirs (zone fits) | our fit | +2 to +8 % (theirs would raise ours) | – | – |
| fit floor | Mw 5 (their completeness bins start at 5, bravo_2026 p. 56) | 5.0 (D-STA-04) | – | on our catalogue 5.0 gives the lowest Mw ≥ 8 rate of all floors (higher floors +8 to +16 % in `stats-11`; +8.4 to +17.7 % in `stats-23`) | – |
| site and truncation | Vs30 900 | Vs30 800 (D-HAZ-01), 3 σ | ±0.2 %, ±2.5 % | not drivers; Z1.0, Z2.5 not read by any interface model | – |

### Intraslab earthquakes in the interface's footprint (for the manuscript)
Why the in-slab above 50 km stays (Pablo, 4 Dec: "hay que colocarlas. Sí o sí"): the CSN counts every event above 50 km in its interface zones as interface (bravo_2026 p. 38), so these events enter their model with the interface sources and models. Destructive intraslab earthquakes do occur inside the interface's footprint, offshore under the megathrust and at the down-dip end of the coupled interface under the coast, at 40–70 km. Found by web search on 4 Dec (HAZ.md Q17); **no paper below has been read**: depths and quotes are from abstracts and summaries, to check in the papers before citing.

| event | Mw | depth (km) | setting | source (not read) |
|---|---|---|---|---|
| Punitaqui, Chile, 1997-10-15 | 7.1 | 58–70 | under the coast, "below the deeper edge of the coupled zone"; destructive | Pardo et al. 2002, Tectonophysics 345, 199–210 ("a destructive event within the subducting Nazca plate"; also in bravo_2026's reference list) |
| Michilla, Chile, 2007-12-16 | 6.7–6.8 | ours 46 (Potin); none found in the search | "at the bottom of the seismogenic interface", slab-push | papers on the Tocopilla 2007 sequence (search results; source of the quote to find) |
| Coquimbo, Chile, 2019-01-20 | 6.7 | 53–70 | off the coast of Coquimbo, within the Nazca plate | "The January 2019 (Mw 6.7) Coquimbo earthquake: insights from a seismic sequence within the Nazca plate" |
| Taltal, Chile, 1965-02-23 | 7.0 | 33 (local network) to 52–60 (catalogues); ours 42 | under the coast, normal | a large-shallow-intraslab table quoting Utsu (1982); a local-network depth of 33 km (search results) |
| Fukushima-oki, Japan, 2021-02-13 | 7.1 | starts about 60, slip above 40 | in the slab under the 2011 Tohoku rupture; intensity 6 upper | Earth Planets Space (2023), rupture processes of the 2021 and 2022 Fukushima-oki earthquakes |
| Fukushima-oki, Japan, 2022-03-16 | 7.3 | 41 (USGS) | same slab, same footprint; damage | as above; Tectonophysics 853 (2023), the 2021–2022 doublet |
| El Salvador, 2001-01-13 | 7.7 | 39–54 (hypocentre), 60 (other) | offshore, about 40 km off the coast; about US$ 1.25 billion of damage, landslides | Vallée et al. 2003, JGR 108 (2002JB001922) |
| Chiapas, Mexico, 2017-09-08 | 8.2 | 47–59; rupture 30–70 | offshore, down-dip of the interplate contact; normal | PEPI (2018), source of the intraslab 2017 Chiapas earthquake; "energetic slab detachment" (2017) |
| Oaxaca, Mexico, 1999-09-30 | 7.5 | 40–45 (hypocentre), 59 (centroid) | almost below the coast; normal, in the subducted Cocos plate | Singh et al. 2000, BSSA; Mikumo et al. 2002, JGR |
| Oaxaca, Mexico, 1931-01-15 | Ms about 7.8 | about 40 | normal faulting in the subducted Cocos plate; destroyed Oaxaca | Singh and Suárez (Oaxaca 1931 paper) |
| Geiyo, Japan, 2001-03-24 | 6.8 | 47 | in-slab, normal; damage | listed among damaging intraslab events |
| Hokkaido-Toho-Oki, 1994-10-04 | 8.3 | 40–50 (body waves), 59 (centroid) | one of the largest shallow intraslab events | Seno and Yoshida 2004 and later papers |

- Background: Seno and Yoshida (2004, PEPI 141, 183–206) define large shallow intraslab events at 20–60 km, where the shallow slab is in down-dip tension; their Table 1 is the list to cite. A 2024 update: "Dynamic conditions for large shallow intraslab earthquakes: four categories of subduction zones" (Geoscience Letters). New Zealand: EQC report BIE 08/549 on the hazard of shallow intraslab earthquakes.
- Hypocentre and centroid depths differ by 15–20 km in several of these events, so a cut at 50 km on hypocentres is not a physical limit.
- The large damaging Chilean in-slab events further inland are deeper (Chillán 1939 and 1953, La Ligua 1965 at 60–72 km; Calama 1950 and Tarapacá 2005 at 100–115 km; memory note and lomnitz_2004 p. 374).
- Before citing: the papers into `refs/` and `docs/REFERENCES.md` (download needs Pablo's yes), the depths read from them.

## 4. Open: under analysis

| item | what we know | next | owner |
|---|---|---|---|
| in-slab shallower than 50 km (Q-90) | the CSN counts every event above 50 km in its interface zones as interface (bravo_2026 p. 38); ours splits events by class weights; those sources are 16 % of the in-slab rate and 18–57 % of the coastal in-slab hazard; total −4 to −18 % (Iquique–Valparaíso) without them. They lie inside the slab (D-IS-04 places every in-slab hypocentre at or below the Slab2 top). Decided (Pablo, 4 Dec): keep them, "hay que colocarlas. Sí o sí"; `from50` stays a tornado row (haz-07: −20 % at Fray Jorge coast). In `haz-22` (row `crop_from50`; the numbers before are of `trials/inslab_coast/`, `haz-06` and `haz-07`): these sources carry 0.6–32.2 % of the in-slab hazard at the 11 coast sites (Arica 0.6, Huasco coast 28.4, Fray Jorge coast 30.3, Concepción 32.2); the total without them is 0.0 to −9.6 % from Iquique to Valparaíso (Huasco coast −8.9, Fray Jorge coast −9.6); their share of the in-slab rate is 15.9 % in `is-09` | closed | – |
| seg3 and seg4 seismic fits (Q-92.1, HAZ Q14) | after the pruning the segment half is still 1.27 × the margin half at Fray Jorge (1.23 Constitución); seg3 expects 2.3 × its record of Mw ≥ 7 (8.7 against 3.8; Poisson 0.026, passes with cluster dispersion). Not the Illapel sequence (without its first year still × 2.1), not b (× 2.0), not the declustered pattern (× 2.2): seg3 holds 15–16 % of the margin's Mw ≥ 5 and 6 % of its Mw ≥ 7 since 1905. seg4 × 1.58 (`stats-11`; × 1.49 in `stats-23`, 10.85 against 7.27), fixed by the margin b. Bound: seg3 at its record lowers the interface at Fray Jorge 18 %, Los Vilos 14 %, La Serena 6 % | Pablo: keep (D-IF-14's rule) with a bound row, or a record-constrained rate | `trials/seg_fits/` |
| per-area segment rule (HAZ Q14) | large events follow area (r 0.88); the rule fits Mw ≥ 7 per segment better (mean \|ln\| 0.21 against 0.35) but Mw ≥ 8 worse (0.68 against 0.39); precedents in GEM, NZ NSHM 2022, USGS 2023 Alaska | tornado row `seg_area`, not in the tree (Pablo, 3 Dec) | HAZ |
| in-slab rates on 26–32° S (Q-92.2) | ours 2.1 × theirs at Mw 5, 1.5 × at Mw 6–7 (CSN_01, on `is-04`; their zone 6, about 25–31° S); on `is-09`: 1.82 × at Mw 5, 1.23 × at Mw 6, 1.08 × at Mw 6.5, 1.23 × at Mw 7; Mmax 8.2 against 7.4. Explained by choices we keep (Pablo, 4 Dec): the in-slab above 50 km and the full catalogue for rates (D-STA-07); Mmax 8.2 is Calama 1950 (Mw 8.0) plus the 0.2 pad (D-STA-10) | closed | – |
| ground motion at short distance (Q-92.3, Q4) | Montalva 2017 is the highest in-slab model on the coast in both GMM sets; the CSN set gives more in-slab than ours on the coast (× 1.05–1.26) (`haz-07`, when our set was the fit set, with Montalva 2017). In `haz-22` Montalva 2017 is not in the model's set; among the models run it is the highest in-slab model at 6 of the 11 coast sites (Mejillones, Chañaral, Huasco coast, Fray Jorge coast, Valparaíso, Concepción) and Parker 2020 at the other five; the CSN's set gives × 0.72–1.31 of the in-slab of the model's set, more at 7 of the 11 coast sites and less at Arica (0.72), Iquique (0.87), La Serena (0.97) and Antofagasta (0.99) | not started | GMM |
| in-slab scaling (Q-91) | Allen–Hayes intraslab row −2.1 % at most (haz-02); in `haz-22` −4.0 % of the total at most (Calama), −6.9 % of the in-slab at most (Huasco coast) | – | IS |
| crustal against the CSN | not compared (0.13–0.30 g alone on the coast at the time, run not stated; in `haz-22` 0.165–0.326 g with the model's set and 0.124–0.445 g with the CSN's set, at the 11 coast sites) | – | – |
| magnitude homogenisation: CSN next to Cabello and Candia | section 6 | dossier `orchestration/CAT_handoff_csn_homogenisation.md` | CAT |

## 5. Tornado rows prepared (testing, not the tree)

Pablo, 3 Dec: "this is for tornado testing, not necessarily for the logic tree". None run yet. `trials/tornado_rows/rows.csv`.

| row | change | margin rates | files |
|---|---|---|---|
| `mags` | 1575 Mw 9.0 (hocking_2021 pp. 2, 8), 1751 Mw 8.5 (lomnitz_2004 p. 370); D-STA-03 table | N(≥ 8) +0.9 % | `trials/tornado_rows/sources/mags_*.xml` |
| `hg` | Hakimhashemi–Grünthal high end: 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step. Since 11 Dec the row is "8.0 from 1570, no 8.5 step" (DECISIONS, "After the code review") | N(≥ 8) +1.2 % with 8.0 from 1730 (this trial); −5.5 % for the row as it is now (`if-12`, `tables/fit_check.csv`) | `trials/tornado_rows/sources/hg_*.xml` |
| `csn_mags` | the CSN Mw on matched events | N(≥ 8) −19 % (b 1.005) | `trials/tornado_rows/sources/csn_mags_*.xml` |
| `seg_area` (segment path) | every segment the margin's rate per unit area and b, own Mmax | seg3 N(≥ 7) −63 %, seg1 +80 % | `trials/tornado_rows/sources/seg_area_*.xml` |
| `seg3rec` (segment path) | seg3 at its own Mw ≥ 7 record (× 0.435) | interface at Fray Jorge −18 % | `trials/tornado_rows/sources/seg3rec_*.xml` |
| `from50` (in-slab) | in-slab hypocentres from 50 km down | coastal in-slab −18 to −57 % (`trials/inslab_coast/`); −0.6 to −32.2 % as the row `crop_from50` of `haz-22` | `trials/inslab_coast/` (job `row_is_from50`) |

## 6. Magnitude homogenisation: ours, Cabello, Candia, the CSN

- Ours (D-MAG-02, 07, 12), Cabello et al. 2025 and Candia and Macedo 2026 are compared by method (figures 9 G / H, 31 B, 32 G / I): our b stays near 1.0 over the floors 4.7–5.8; Cabello's swings to 1.56 near 4.8, Candia's to 1.36 near 4.6 (from 2011).
- The CSN catalogue is a fourth homogenisation, its own (bravo_2026 pp. 11–25: ComCat, ISC, ISC-GEM, Centennial, SARA pre-1964, Potin et al. 2025, CSN), not Cabello's. Its effect on our tables and its b against the floor are in section 3; CAT adds it to the comparison (dossier).

## 7. Discovery log

| date | what we learned | where |
|---|---|---|
| 2 Dec | the 1.69 g maximum (Fray Jorge coast) is interface at short distance plus Montalva 2017's in-slab (`haz-05`). In `haz-22` the highest site is Huasco coast, 1.480 g (Fray Jorge coast 1.399 g), and Montalva 2017 is not in the model's set; with the CSN's set Fray Jorge coast reads 1.447 g, 69 % of it in-slab | HAZ.md, grid section |
| 2 Dec | the CSN's in-slab is not distributed; their interface stops at 50 km and their in-slab starts there | CSN_01, HAZ.md |
| 3 Dec | first answer ("the Mw 5–7 rates drive it") was wrong: each magnitude slice moves the interface 1–4 % | HAZ.md, bridge |
| 3 Dec | the interface bridge: ranked factors per region; interactions under 2 % (Shapley) | `trials/interface_bridge/ranking_fit.png` |
| 3 Dec | Thingbaijam overstates Chilean ruptures from Mw 8.1 up; Leonard 2014 is crustal | figure 59 K, D-IF-05 |
| 3 Dec | the segment moment-constrained lists fail the record check | D-IF-13, D-IF-14 |
| 3 Dec | shallow in-slab from split events carries 18–57 % of the coastal in-slab hazard (0.6–32.2 % in `haz-22`) | `trials/inslab_coast/` |
| 3 Dec | the CSN GMM set gives more in-slab hazard on the coast than ours (ours then the fit set; in `haz-22`, against the model's set, × 0.72–1.31: more at 7 of the 11 coast sites, less at Arica, Iquique, La Serena and Antofagasta) | HAZ.md |
| 3 Dec | the CSN magnitudes act through conversions at the fit floor, not the large events; their catalogue is their own homogenisation | CAT.md, `trials/tornado_rows/floors.csv` |
| 3 Dec | Hakimhashemi–Grünthal's "8.0 from 1570" is its default when it finds no change | HAZ.md Q11 |
| 3 Dec | seg3's Mw ≥ 5 count is 40 % one aftershock year (Illapel 2015) | HAZ.md Q10 |
| 3 Dec | but that sequence is not why seg3 over-predicts its large events: seg3 has many moderate and few large events since 1905, whatever the fit | `trials/seg_fits/segfits.png`, HAZ.md Q14 |
| 3 Dec | the margin's b is stable over fit floors 5.0–6.0, but not every segment's: seg3 steepens (0.93 → 1.02 at 5.6 → 1.15 at 6.0), seg7 and seg6 flatten; part of seg3's excess is its Mw 5.0–5.5 events (about −4 to −7 % at Fray Jorge, estimated) | `runs/stats/stats-11/fits_floor.csv`, HAZ.md Q14 |
| 3 Dec | large events go by fault area, not by Mw 5 seismicity: segment shares of Mw ≥ 7 since 1905 correlate with area (r = 0.88), not with Mw ≥ 5 (r = 0.08); a rate-per-area rule fits the segments' Mw ≥ 7 records better, but their Mw ≥ 8 records worse (segments cap the large events); seg3's excess sits at Mw 7–8 | `trials/seg_fits/area_rule.csv`, HAZ.md Q14 |
| 3 Dec | precedents for putting large interface events by area or moment, not by local Mw 5 seismicity: GEM (pagani_etal_2021 p. 230), NZ NSHM 2022 (rollins_2024 pp. 151–154), USGS 2023 Alaska (petersen_2024 p. 30); Bird and Kagan 2004 (p. 2395, one b for subduction zones) | HAZ.md Q14 |
| 3 Dec | merging seg3 into seg4 does not help: the 29.9° S limit has a published basis, both segments over-predict (the merged fit × 1.85, outside the band), and rate moves from Fray Jorge to Huasco | `trials/seg_fits/merge34.csv`, HAZ.md Q14 |
| 4 Dec | the coast's excess over the CSN sits in the in-slab at short distance: no hypocentres above 50 km −17 %, no Montalva 2017 in-slab −15 %, both −20 % at Fray Jorge coast; seg3 at its record −8 % (29.9–32° S only); CSN magnitudes −1 to −4 % everywhere; the CSN GMM set raises the south through its crustal model. These are `haz-07`'s numbers, on the total; in `haz-22` the crop alone (row `crop_from50`) lowers the total by 9.6 % at Fray Jorge coast and 8.9 % at Huasco coast, and the in-slab family by 30.3 and 28.4 % | HAZ.md haz-07, `trials/tornado_rows/ingredients.png` |
| 4 Dec | the CSN uses Montalva 2017 too, with more in-slab weight than ours: 0.34 in-slab and 0.2 interface (bravo_2026 Table 27, p. 105), ours 0.25 in each (ours was then the fit set; the model's set `proposed` of the final run does not hold Montalva 2017); our `csn` set, without Contreras & Boroschek (2015), gives it 0.5 in-slab. Their in-slab starts at 50 km depth, so Montalva's short-distance values do not reach their coast: the excess is Montalva and our shallow in-slab sources together | HAZ.md Q16 |
| 4 Dec | the destructive Chilean in-slab earthquakes named in the literature lie at 55–70 km (Punitaqui 1997 58–68 km, Coquimbo 2019 53–70 km, La Ligua 1965 61 km, Chillán 1939 and 1953 60 km), just below the CSN's 50 km; large shallow intraslab events at 20–60 km exist worldwide (Seno and Yoshida 2004, not read); our catalogue holds 27 in-slab events of Mw ≥ 6.3 above 50 km (cat-23), the largest 1647 (assigned 43 km), 1913 Mw 7.7 (25 km), 1985-03-04 Mw 7.4 (41 km). In the final catalogue (`cat-41`) there are 25 such events: 1647 is at 97.3 km and 1913 at 52.6 km, both now below 50 km; 1985-03-04 stays at 41.3 km | HAZ.md Q17 |
| 4 Dec | destructive intraslab events shallower than 50 km exist elsewhere: Oaxaca 1931 and 1999 (40–45 km hypocentres), Geiyo 2001 (47 km), Hokkaido-Toho-Oki 1994 (40–50 km); none established in Chile (Taltal 1965: 33 km local, 52–60 km catalogues); web search, not read | HAZ.md Q17 |
| 4 Dec | destructive intraslab events inside the interface's footprint: Fukushima-oki 2021 and 2022 under the 2011 Tohoku rupture, El Salvador 2001 and Chiapas 2017 offshore; in Chile at the bottom of the coupled interface under the coast, Punitaqui 1997 (destructive), Michilla 2007, Coquimbo 2019; web search, not read | HAZ.md Q17 |

## 8. Trials (none read by the pipeline)

`trials/interface_bridge/` (the bridge: frames, ladder, Shapley, provenance, catalogue), `trials/scaling_chile/`, `trials/pruned_tree/`, `trials/inslab_coast/`, `trials/tornado_rows/`, `trials/fray_jorge/`, `trials/csn_magnitudes/` (CAT).
