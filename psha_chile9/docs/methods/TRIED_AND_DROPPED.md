# TRIED_AND_DROPPED: the paths the model tried and left

**What this is.** Every alternative that was built, tested and then dropped, with the numbers that decided it and Pablo's call. It is written for two uses: not to try the same path again, and to answer co-authors and reviewers who ask why the model is not built another way. The rules themselves are in `orchestration/DECISIONS.md` and the method notes in `docs/methods/`; each entry here points to them. An entry marked "tornado row" was taken out of the tree on its evidence but is still run as a sensitivity.

**How it was made** (6 Dec): from the session reports (`orchestration/*.md` and `orchestration/archive/`), DECISIONS and its history, the method notes and the trial scripts. Every number and quotation is copied from those files; each entry ends with a hidden comment that gives its sources by file and line, for checking. Where a report and a later run disagree, the later run and DECISIONS hold. Entries tried in psha_chile8 have their code there (read-only).

**Where the code is.** The trial folders named under "Where" are kept in git as they are (see the `trials` lines of `.gitignore`): their scripts, notes, and small tables and figures. On this disk only: large outputs, OpenQuake jobs, copies of third-party code (SHERIFS), downloads now in `data/raw/`, and every table or figure of a trial that reads `data/restricted/` (database B, MASCSN26, the CSN catalogue). A rerun needs `runs/` and `data/`, which are not in git.

**Gaps found while writing** (for the orchestrator; nothing was changed):
- D-STA-07 cites `psha_chile9/methods/DECLUSTERING_review.md`; it is not on disk, and the source of its × 1.15 and × 1.31 was not found.
- D-STA-14 (the completeness and fit rules not used) has dropped out of `DECISIONS.md` (it goes from D-STA-13 to D-STA-15); it survives in `archive/DECISIONS_full_2026-11-23.md` and `DECISIONS_history.md`.
- `docs/methods/STATS.md` reads Albarello two ways: "places completeness late" on synthetic catalogues (line 110) and "53–123 years early at 7.5" (line 15). Resolved on 13 Dec (FINAL_03): early on synthetic catalogues, late on the real one; entry #30.
- Q-90 (the in-slab above 50 km) is still listed open in `QUESTIONS.md`, though Pablo answered it (HAZ.md:849; entry on the crop below).
- The `hg` and `mags` rows ran in `haz-07` but are not among the 26 interface rows of D-IF-16, with no written reason.

## Index

| # | area | tried and dropped | when | the rule instead |
|---|---|---|---|---|
| 1 | Data and geometry | The interface top at 10 km | 19 Nov | D-CLS-08, D-DAT-03 |
| 2 | Data and geometry | A Scotia–Antarctic source | 19 Nov | D-CLS-09, D-CLS-12 |
| 3 | Data and geometry | Ending the model at 17.1° S | 20 Nov | D-DAT-01 |
| 4 | Data and geometry | The arc drawn by a rule | 21 Nov | D-CLS-07 |
| 5 | Magnitudes | Truncated-exponential dithering | 20 Nov | D-MAG-08 |
| 6 | Magnitudes | Forward fits and the published conversion relations | 20 Nov | D-MAG-07 |
| 7 | Magnitudes | A conversion reference of GCMT pairs only | 20 Nov | D-MAG-07, D-CAT-24 |
| 8 | Magnitudes | Removing the converted-mb bias at Mw 5.0–5.5 | 20 Nov | D-CAT-24, D-MAG-07 |
| 9 | Magnitudes | The shallow relation for events without a depth | 20 Nov | D-MAG-07 |
| 10 | Magnitudes | Ruiz and Madariaga's Mw before a measured Mw | 20 Nov | D-CAT-18, D-MAG-02 |
| 11 | Magnitudes | Abe's (1982) converted Mw for deep events | 20 Nov | D-CAT-15 |
| 12 | Magnitudes | Another catalogue's magnitudes: the CSN's, Cabello's, Candia's | 3 Dec | D-MAG-07, D-CAT-26, D-CAT-02, D-CAT-03 |
| 13 | Magnitudes | The CSN's sizes for great historical events | 3 Dec | D-CAT-26 |
| 14 | Depths and locations | An own mining flag | 20 Nov | D-CAT-10 |
| 15 | Depths and locations | Depth errors per source measured against Riedel-Hornig | 21 Nov | D-CAT-14 |
| 16 | Depths and locations | Potin depth errors from the rms, a linearized error or a bootstrap | 21–22 Nov | D-CAT-14 |
| 17 | Depths and locations | Depth errors: the table for every source, reported errors with no minimum, very large reported errors | 22 Nov | D-CAT-14 |
| 18 | Depths and locations | NonLinLoc depths for Potin in the reference catalogue | 27 Nov | D-CAT-01, D-ORC-05 |
| 19 | Depths and locations | Aysén 1960 at the ISC-GEM epicentre | 27 Nov | D-CAT-25 |
| 20 | Classification | An offset band, a shifted Slab2, or our depths moved to Riedel-Hornig | 21 Nov | D-CLS-03 |
| 21 | Classification | Narrower or wider interface bands: ± 10, ± 12.5, ± 20 km | 21 Nov; ± 20 km twin 6 Dec | D-CLS-03 |
| 22 | Classification | A fade at the lower end of the band | 21 Nov | D-CLS-03, D-CLS-08 |
| 23 | Classification | A hard cut in the mechanism test, and other mechanism factors | 21 Nov | D-CLS-04 |
| 24 | Classification | A default depth for events without a usable depth | 21 Nov | D-CLS-06 |
| 25 | Classification | Fades at the crustal / in-slab boundary | 21 Nov; Moho fade removed 27 Nov | D-CLS-03 |
| 26 | Classification | Rounding class weights of 0.8 or more to 1 | 22 Nov | D-CLS-05 |
| 27 | Classification | A rule making every Mw ≥ 8 event without a depth interface | 23 Nov | D-CAT-23 |
| 28 | Classification | The Antarctic interface by distance to the trench | 29 Nov | D-CLS-14 |
| 29 | Statistics | Completeness rules that compare rates between periods | 15 Nov, psha_chile8 | D-STA-02, D-STA-14 |
| 30 | Statistics | Later historical steps | 15 Nov, psha_chile8 | D-STA-03 |
| 31 | Statistics | Arc split by latitude for its b | 16 Nov, psha_chile8 | D-STA-06, D-CR-05 |
| 32 | Statistics | A completeness step at Mw 8.0 from 1500 | 17 Nov, psha_chile8 | D-STA-03 |
| 33 | Statistics | Joint fit of b and a detection curve, Ogata–Katsura | 18 Nov, psha_chile8 | D-STA-04, D-STA-08, D-STA-14 |
| 34 | Statistics | Completeness tables read on declustered catalogues | 18 Nov, psha_chile8 | D-STA-13, D-STA-14 |
| 35 | Statistics | A completeness table read on crustal events alone | 18 Nov, psha_chile8 | D-STA-01, D-STA-14 |
| 36 | Statistics | Which completeness table a unit takes | 20 Nov | D-STA-01 |
| 37 | Statistics | In-slab rates from 1905 or over the whole table | 20 Nov | D-STA-05, D-STA-16 |
| 38 | Statistics | Fit floors other than Mw 5.0 | 20 Nov; again 3 Dec | D-STA-04, D-IF-12 |
| 39 | Statistics | Empty bins above Mmax in the likelihood, and other bands for the large-event check | 20 Nov | D-STA-08 |
| 40 | Statistics | Hakimhashemi–Grünthal with the magnitude lowered to set the steps | 20 Nov | D-STA-03 |
| 41 | Statistics | Window declustering as the reference declustering | 20 Nov | D-STA-13, D-IF-16 |
| 42 | Statistics | A b shared by the crustal classes | 20 Nov | D-STA-12 |
| 43 | Statistics | Crustal tables from 1976 only, or the arc step from 1960 | 20 Nov | D-STA-05 |
| 44 | Statistics | Mechanism tables: oblique as a type, more types, other representative planes | 20 Nov; forearc 22 Nov | D-CR-05, D-IS-07 |
| 45 | Statistics | Riedel-Hornig depths for the in-slab depth model | 20 Nov | D-IS-04 |
| 46 | Statistics | Moment-constrained constructions A, B and C | 23 Nov | D-IF-01 |
| 47 | Statistics | A 0.5-wide characteristic box in the moment-constrained model | 23 Nov | D-IF-01 |
| 48 | Statistics | The GEM hybrid as published | 23 Nov | D-IF-01 |
| 49 | Statistics | A time-dependent moment deficit | 23 Nov | D-IF-01 |
| 50 | Statistics | The moment-constrained model on the declustered fit | 23 Nov | D-IF-01, D-STA-07 |
| 51 | Statistics | The automatic 7.5 step at 1845 | 24 Nov | D-STA-03 |
| 52 | Statistics | A bootstrap of single events for the fit uncertainty | 27 Nov | D-STA-08, D-IF-16 |
| 53 | Statistics | The Poisson band of the declustered fit, put around the full fit | 27 Nov | D-STA-08 |
| 54 | Statistics | Whole calendar-year blocks resampled | 27 Nov | D-STA-08 |
| 55 | Statistics | Negative binomial with the cluster dispersion, and with 1-yr or 5-yr windows | 27 Nov | D-STA-08, D-IF-16 |
| 56 | Statistics | The upper cut of the characteristic Gaussian at + 2σ | 30 Nov | D-IF-13, D-IF-16 |
| 57 | Statistics | The fit-uncertainty method as a branch of the tree | 30 Nov | D-LT-08, D-IF-16 |
| 58 | Interface | Segmenting the interface: seven segments, two units, six master units, every partition | 5 Dec | D-IF-03, D-LT-01 |
| 59 | Interface | One rule for the rate of a segment | 30 Nov to 5 Dec | D-IF-15, D-IF-09 |
| 60 | Interface | A moment budget inside segments | 30 Nov, 3 and 5 Dec | D-IF-14, D-IF-13 |
| 61 | Interface | The coupling of the Antarctic plane, and a seismic fit for it | 5 Dec | D-IF-10 |
| 62 | Interface | Leonard (2014) as the interface scaling relation | 3 Dec | D-IF-05, D-CR-10, D-MF-03 |
| 63 | Interface | Thingbaijam et al. (2017) rupture scaling on the interface | 3 Dec | D-IF-05, D-IF-16 |
| 64 | Interface | One interface scaling relation only, Allen–Hayes alone | 3 Dec | D-IF-05, D-IF-16 |
| 65 | In-slab | In-slab kernel n set by a floor of 5 neighbours | 27 Nov | D-IS-01 |
| 66 | In-slab | Historical events left out of the in-slab pattern | 27 Nov | D-IS-03 |
| 67 | In-slab | Window-declustered spatial patterns for the in-slab | 1 Dec | D-STA-13 |
| 68 | In-slab | One-layer depth model and the other small in-slab levels | 1 Dec | D-LT-01, D-LT-08, D-IS-05 |
| 69 | In-slab | The kernel n 3, power 1.5, floor 5 km | 5 Dec | D-IS-01, D-LT-09 |
| 70 | In-slab | A bandwidth floor chosen by the score | 5 Dec | D-IS-01 |
| 71 | In-slab | One pooled pattern for shallow and intermediate in-slab | 5 Dec | D-IS-02, D-LT-09 |
| 72 | Crustal and faults | The psha_chile8 re-coding of SHERIFS | 24 Nov | D-CR-17 |
| 73 | Crustal and faults | The NSHM23-form inversion | 24 Nov | D-CR-17, D-CR-18 |
| 74 | Crustal and faults | Multi-fault thickness of 20 km | 27 Nov | D-CR-12 |
| 75 | Crustal and faults | Faults joined to the seismicity fit, and a seismicity-only branch | 27 Nov | D-CR-13 |
| 76 | Crustal and faults | Own b for the fault-comparison regions | 27 Nov | D-STA-06, D-STA-12 |
| 77 | Crustal and faults | Region-wise ψ, or measured LOFS slip rates with a low ψ | 27 Nov | D-CR-08, D-CR-12 |
| 78 | Crustal and faults | Other jump distances and rupture sets for the LOFS | 27 Nov | D-CR-17 |
| 79 | Crustal and faults | Only the main LOFS traces link | 27 Nov | D-CR-17 |
| 80 | Crustal and faults | Inversion on whole-fault scenarios, and smoothness rows | 27 Nov | D-CR-18 |
| 81 | Crustal and faults | The hybrid single-fault MFD shape | 28 Nov |  |
| 82 | Crustal and faults | The SHERIFS on-fault share table BG_1 | 28 Nov |  |
| 83 | Crustal and faults | Class Mmax cap on the linked ruptures | 29 Nov | D-CR-17 |
| 84 | Crustal and faults | The 22 off-system faults as separate single sources | 29 Nov | D-CR-17 |
| 85 | Crustal and faults | The single-fault (segmented) system in the tree | 29 Nov | D-CR-11 |
| 86 | Crustal and faults | SHERIFS alone in the tree, the inversion only a tornado row | 29 Nov | D-CR-17 |
| 87 | Crustal and faults | Single-subsection ruptures to fill the inversion's Mw 6.0 bin | 30 Nov | D-CR-18 |
| 88 | Crustal and faults | The exact bounded least-squares solve | 30 Nov | D-CR-18 |
| 89 | Crustal and faults | No moment-rate fix in the inversion ("do nothing") | 30 Nov | D-CR-18, D-CR-12 |
| 90 | Crustal and faults | Window-declustered spatial patterns for the crustal background | 1 Dec | D-STA-13 |
| 91 | Crustal and faults | Missing Mw 6 events as the cause of the fault excess | 1 Dec | D-CR-19 |
| 92 | Crustal and faults | Partitioning the arc slip rate among the LOFS strands | 1 Dec | D-CR-19 |
| 93 | Crustal and faults | Stress-driven BEM scenarios as relative slip rates | 2 Dec |  |
| 94 | Crustal and faults | BEM relative rates as partition weights | 2 Dec | D-CR-19 |
| 94a | Crustal and faults | The inversion's target as a share of the fit, and as the fit minus the other faults | 28 Nov | D-CR-18 |
| 94b | Crustal and faults | The declustered fit as the inversion's target | 1 Dec | D-CR-18, D-STA-07 |
| 94c | Crustal and faults | The CSN faults on the CSN's moment budget (row `Bmm`) | 9 Dec | D-CR-07 |
| 94d | Crustal and faults | The inversion top at UCERF3's Mw 7.85 | 11 Dec | D-CR-18 |
| 94e | Crustal and faults | Crustal class lists to 0.2 above Mmax | 11 Dec | D-STA-11 |
| 94f | Crustal and faults | CL-056d as a second Magallanes–Fagnano strand | 11 Dec | D-MF-01 |
| 95 | Ground motion | Equal-weight subduction set chosen without residuals, "1R" | 15–17 Nov in psha_chile8; tornado row dropped 6 Dec | D-GMM-01, D-GMM-03, D-LT-09 |
| 96 | Ground motion | Arteta et al. (2023) as the crustal ground-motion model | 1 Dec; confirmed 5 Dec | D-GMM-02, D-GMM-03 |
| 97 | Ground motion | A bias limit on each model | proposed and withdrawn 2 Dec; replaced 5 Dec | D-GMM-01 |
| 98 | Ground motion | Superseded and congress-paper models in the sets | 5 Dec | D-GMM-01, D-GMM-04 |
| 99 | Ground motion | The old fitted set: ranked on all events by LLH and EDR | 5 Dec | D-GMM-01, D-LT-09 |
| 100 | Ground motion | The fit-6.5 set: ranked on Mw ≥ 6.5 without a bias score | 5 Dec; tornado row dropped 6 Dec | D-GMM-01, D-LT-09 |
| 101 | Ground motion | Montalva et al. (2017) in the subduction sets | 5 Dec | D-GMM-01 |
| 102 | Ground motion | The in-slab set chosen on Mw ≥ 6.0, with Idini 2017 | 5 Dec | D-GMM-01 |
| 103 | Ground motion | Parker 2020 with the northern South America constants, SA_N | 5 Dec | D-GMM-01 |
| 104 | Ground motion | The CSN's ground-motion set as the model's set | 5 Dec | D-GMM-03, D-LT-09 |
| 105 | Ground motion | Ranking the crustal models on Chilean records | 5 Dec | D-GMM-02 |
| 105a | Ground motion | EDR as a score of the choice rule | 11 Dec | D-GMM-01 |
| 105b | Ground motion | A distance band in the bias test | 11 Dec | D-GMM-06 |
| 105c | Ground motion | A backbone for the interface ground motion | 11 Dec | D-GMM-01 |
| 105d | Ground motion | Epistemic σμ branches inside each model | 11 Dec | D-GMM-01 |
| 105e | Ground motion | The "GEM" set as a tornado row | 11 Dec | D-LT-09 |
| 106 | Logic tree and hazard | Declustered rates as a branch of the tree | 1 Dec | D-STA-07, D-IF-08, D-IS-09, D-CR-02, D-IF-16 |
| 107 | Logic tree and hazard | Interface coupling 0.7 / 0.8 / 0.9 as a branch | 1 Dec | D-IF-02, D-IF-16 |
| 108 | Logic tree and hazard | Lighter interface settings for the hazard grid | 1 Dec | D-HAZ-07, D-HAZ-10 |
| 109 | Logic tree and hazard | A source branch behind the Fray Jorge maximum | 2 Dec |  |
| 110 | Logic tree and hazard | Rates per latitude band as the reason our interface is above the CSN's | 3 Dec | D-HAZ-12 |
| 111 | Logic tree and hazard | Re-spreading the pruned interface weights, one third each | 3 Dec | D-IF-03 |
| 112 | Logic tree and hazard | Cropping the in-slab at 50 km depth, as the CSN does | 4 Dec | D-IS-13, D-LT-09 |
| 112a | Logic tree and hazard | Lowering the Fray Jorge coast through the segment rates | 4 Dec | D-IF-03, D-IF-15 |
| 112b | Logic tree and hazard | The stacked "ingredients" toward the CSN's value | 6 Dec | D-HAZ-12 |
| 112c | Logic tree and hazard | A tornado level averaged over two bases | 11 Dec | DECISIONS, block of 11 Dec |
| 113 | Classification | A regional slab plane in the mechanism test | 21 Nov | D-CLS-04 |
| 114 | Interface | Nine segments with limits at Iquique and Baranquilla (scheme PB) | 20 Nov | D-IF-03 |
| 115 | Interface | Three more rules for the rate of a segment: GEM's join, sharing by seismicity, partial pooling | 4–5 Dec | D-IF-15, D-IF-03 |
| 116 | In-slab | The kernel n 10, power 2.5 | 5 Dec | D-IS-01 |
| 117 | Statistics | The Kagan–Jackson plate budget as the budget | 23 Nov | D-IF-02 |
| 118 | Statistics | A segment limit at 23° S, and the northern end at the Arica elbow | 20 Nov | D-IF-03, D-DAT-01 |
| 119 | Statistics | Merging neighbouring segments under the moment-constrained model | 23 Nov | D-IF-01, D-IF-03 |

## Data and geometry

### 1. The interface top at 10 km (Data, decided 19 Nov)
- **Question.** Should the interface sources start at 10 km depth (psha_chile8's top, with a 0 / 10 km tornado row), or at the western edge of Slab2?
- **Tried.** The psha_chile8 setting (top 10 km, tornado rows top 0 / 10 km) against the Slab2 top measured along the western edge (DATA_01).
- **Result.** The slab top at the edge is 6.5–10.8 km deep (median 8.6), so a 10 km top differs by 1–4 km. With the top at the edge the margin footprint is 479,700 km² against 434,700 km² for a 10–50 km band: the moment budget is about 10 % higher.
- **Decision.** One top, the western edge; bottoms 50 km (reference) and 60 km (tornado row), which move ruptures only, never classes or fits (D-CLS-08, D-DAT-03). Pablo: "scrap the 0/10 z0 branch, and just use the full interface now drawn for 0/60 and 0/50" (`orchestration/archive/DATA_1.md`).
- **Where.** `orchestration/archive/DATA_1.md`, "Report DATA_01 (19 Nov)", Decisions with Pablo; `docs/methods/DATA.md`, table row 25. No trial folder.
<!-- src: orchestration/archive/DATA_1.md:57, 70; docs/methods/DATA.md:74; orchestration/DECISIONS.md:85; orchestration/DECISIONS_history.md:44, 86 -->

### 2. A Scotia–Antarctic source (Data, decided 19 Nov)
- **Question.** Does the Scotia–Antarctic plate boundary south of Tierra del Fuego need a source of its own (Q-54)?
- **Tried.** A map of the SC/AN boundary with its PB2002 rates against the model area and Ushuaia (DATA_01, choice d).
- **Result.** PB2002 gives SC/AN 12–15 mm/yr, convergence 15 mm/yr in the west to 4 mm/yr in the east; the nearest point is 236 km from Ushuaia.
- **Decision.** No Scotia–Antarctic source; events nearest that boundary are outer rise and enter no source (D-CLS-09, D-CLS-12). Pablo: "No source for now" (`orchestration/archive/DATA_1.md`).
- **Where.** `orchestration/archive/DATA_1.md`, "Report DATA_01 (19 Nov)", choice d; `docs/methods/CLASSIFICATION.md`, table rows 7 and 10; `trials/data_choices/fig_d.py`, `trials/data_choices/d_scotia_antarctic.png`.
<!-- src: orchestration/archive/DATA_1.md:60; orchestration/DECISIONS.md:86, 91; docs/methods/CLASSIFICATION.md:79, 82 -->

### 3. Ending the model at 17.1° S (Data, decided 20 Nov)
- **Question.** Should the interface, in-slab and crustal areas end at 17.1° S (chosen on 19 Nov), or at 15.5° S, the edge of the box the source catalogues were queried with (Q-55, Q-72)?
- **Tried.** `data-01` to `data-07` ended every family at 17.1° S. CAT_03 listed three ways to keep a source at Arica (the stretch in the northern Chilean segment; a southern Peru segment fitted over 15.5–19° S; the interface extended to 15.5° S). DATA_03 built the extension (`data-08`).
- **Result.** With the end at 17.1° S, three Mw ≥ 8.7 epicentres of the Peruvian segment fell just south of it and were counted in full: the northern segment had 13.4 observed against 8.0 fitted at Mw ≥ 7, and 3.2 against 1.6 at Mw ≥ 8. North of 17.1° S `cat-07` holds 435 intermediate in-slab events of Mw ≥ 4.5 (9 of Mw ≥ 7), 133 shallow (3), 306 interface (5), 67 crustal. The 15.5° S end moved interface N(≥ 5) × 1.13, N(≥ 7) × 1.08, in-slab intermediate × 1.07 (STATS_04).
- **Decision.** Every family ends at the 15.5° S parallel; seg7 is cut there (D-DAT-01). The first call had been "End at 17.1° S" (`orchestration/archive/DATA_1.md`); then Pablo: "Yes, 15.5 parallel for all three, cut seg7 there. Shame, but ok." (`orchestration/archive/DATA_3.md`).
- **Where.** `orchestration/archive/DATA_1.md`, "Report DATA_01 (19 Nov)", choice a; `orchestration/archive/CAT_3.md`, "Addendum: interface segment limits, the literature", item 3; `orchestration/archive/DATA_3.md`, "Report DATA_03 (20–21 Nov)", decision a; `docs/methods/DATA.md`, table row 13; `trials/data_choices/a_northern_end.png`, `trials/data_choices/a03_northern_end.png`, `trials/data_choices/fig_a03.py`.
<!-- src: orchestration/archive/DATA_1.md:54; orchestration/archive/CAT_3.md:114-118; orchestration/archive/DATA_3.md:82; docs/methods/DATA.md:62; orchestration/DECISIONS.md:29; orchestration/DECISIONS_history.md:136 -->

### 4. The arc drawn by a rule (Data and Classification, decided 21 Nov)
- **Question.** Can the crustal arc polygon, which sorts crustal events into forearc, arc and backarc, be drawn by a reproducible rule (Q-79)?
- **Tried.** Three drafts: the arc's eastern edge moved 20 km west at 30–35° S, so that the reverse events there fall in the backarc; a volcanic-front band from the GVP Holocene volcanoes; the main range at half its height from topography. Trial classifications with E–W sections: t1 the volcanic-front draft, t2 Pablo's arc, t3 Pablo's arc and backarc edge.
- **Result.** Only 3 of the 9 reverse events inside the arc lie on its eastern edge. With Pablo's arc the arc mechanisms by position are strike-slip 17.0, oblique 12.6, reverse 2.0, normal 1.0 (weights; 9.0 reverse before).
- **Decision.** The arc is Pablo's hand drawing of the main cordillera (D-CLS-07). Pablo: "nono, not half height. Doesn't look well. The FM prior is nice, to delimitate arc and back arc I'd rather redraw it." (`orchestration/archive/DATA_3.md`).
- **Where.** `orchestration/archive/DATA_3.md`, "Report DATA_03 (20–21 Nov)", Done task 4 and decision b; `docs/methods/DATA.md`, table row 24; `trials/data_shapes/arc_east_30_35.py`, `trials/data_shapes/arc_north.py`, `trials/data_shapes/arc_fwhm.py`; `trials/data_choices/arc_fwhm.png`, `trials/data_choices/arc_north.png`, `trials/data_choices/b03_arc_backarc.png`; `trials/data_classify/run_trial.py`, `trials/data_classify/t1/sections/`.
<!-- src: orchestration/archive/DATA_3.md:39, 40, 83; docs/methods/DATA.md:73; orchestration/DECISIONS.md:84; orchestration/DECISIONS_history.md:139 -->


## Magnitudes

### 5. Truncated-exponential dithering (Magnitudes, decided 20 Nov)
- **Question.** Should magnitudes given to 0.1 be spread within their bin by a truncated exponential (Stallone and Spassiani 2026) instead of uniformly?
- **Tried.** The catalogue built twice, once with each dither (two builds).
- **Result.** The truncated exponential changes counts by < 0.3 % and b by < 0.002.
- **Decision.** Uniform dither, the draw fixed per event (D-MAG-08); the paper cites Stallone and Spassiani (2026) with this result (the paper is marked "not read" in the method note). Pablo: "yes, agree" (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions with Pablo, h; `docs/methods/CATALOGUE.md`, table row 39; `trials/dither/run.py`, `trials/dither/texp/`, `trials/dither/uniform/`.
<!-- src: orchestration/archive/CAT_1.md:81; docs/methods/CATALOGUE.md:29, 104; orchestration/DECISIONS.md:71 -->

### 6. Forward fits and the published conversion relations (Magnitudes, decided 20 Nov)
- **Question.** Would the usual forward regression (Mw on the native magnitude), or the published Chilean relations (Cabello et al. 2025; Candia and Macedo 2026), convert as well as our inverse fits?
- **Tried.** On exactly our pairs and depth groups, for ISC mb, NEIC mb and CSN ML: a least-squares and an orthogonal (Deming) forward fit, our inverse fit, and the published relations (as transcribed in psha_chile8, not re-read), all against the regional Mw on the same events.
- **Result.** Our three fits stay within about 0.1 (least squares +0.09 to −0.11, orthogonal +0.01 to +0.14, inverse −0.02 to +0.12); the published relations read +0.08 to +0.30, highest at native 4–5. Most of the gain is the reference data (regional and W-phase Mw down to Mw 4), not the method; the inverse fit adds a smaller gain at the small end (ISC mb +0.05 against +0.09 at 4.5) and keeps the mb saturation above 5.5.
- **Decision.** Our own inverse fits on Chilean pairs; published relations are checks only (D-MAG-07). Pablo: "we can rephrase instead of criticizing their papers so much, that our compilation has new data and deserves a new Mw fit" (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Figures to look at; `docs/methods/CATALOGUE.md`, § 1 Magnitudes; `trials/reference/forward.py`, `trials/reference/mb_others.py`, `trials/reference/fig_others.py`; `trials/reference/forward.csv`, `trials/reference/forward.png`, `trials/reference/relations_others.png`.
<!-- src: orchestration/archive/CAT_1.md:69, 70, 84; docs/methods/CATALOGUE.md:33; orchestration/DECISIONS.md:70 -->

### 7. A conversion reference of GCMT pairs only (Magnitudes, decided 20 Nov)
- **Question.** Should the conversions be fitted on GCMT pairs only, or on W-phase and regional pairs only, instead of the combined reference (Q-67)?
- **Tried.** Each conversion fitted on the two subsets; converted Mw compared at 4.5–6.
- **Result.** Shallow mb fitted on GCMT pairs only reads 0.11–0.14 higher at 4.7–5.4 than on W-phase / regional pairs only (deep mb ≤ 0.09, surface waves ≤ 0.05).
- **Decision.** The combined reference is kept; converted mb about 0.1 high at 5.0–5.5 is a stated limitation (D-MAG-07, D-CAT-24). Pablo: "yes, agree" (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions with Pablo, i; `docs/methods/CATALOGUE.md`, table row 38; `trials/reference/run.py`, `trials/reference/compare.csv`.
<!-- src: orchestration/archive/CAT_1.md:83, 100; docs/methods/CATALOGUE.md:103; orchestration/DECISIONS.md:58 -->

### 8. Removing the converted-mb bias at Mw 5.0–5.5 (Magnitudes, decided 20 Nov)
- **Question.** Converted mb reads about 0.1 high against the regional Mw at 5.0–5.5. Should it be corrected?
- **Tried.** The remaining bias removed from the converted-mb events at 5.0–5.5 and the rate and b checks rerun; Cabello and Candia on the same events.
- **Result.** Our converted mb reads +0.02 to +0.12 (ISC mb +0.04 to +0.09; NEIC mb +0.11 / +0.12 at 5.0–5.5). Removing the bias makes the declustered Mw ≥ 5 rates less steady (largest drift 15 % → 19 %; 1976–1989 45.5 → 36.7 per year), and b from 1976 moves 1.08 → 1.03.
- **Decision.** The bias is kept and stated as a limitation (D-CAT-24, D-MAG-07).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions with Pablo (the check after h); `docs/methods/CATALOGUE.md`, table row 38; `trials/reference/mb_check.py`, `trials/reference/mb_others.py`, `trials/reference/mb_others.csv`.
<!-- src: orchestration/archive/CAT_1.md:82; docs/methods/CATALOGUE.md:103; orchestration/DECISIONS.md:58 -->

### 9. The shallow relation for events without a depth (Magnitudes, decided 20 Nov)
- **Question.** Which conversion should an event without a depth take?
- **Tried.** `cat-01` converted such events with the shallow relation; psha_chile8's 17g used the raw depth of the reference origin.
- **Result.** The shallow relation lowered 1964–1975 converted events by 0.13; a raw reference-origin depth is often a locator default. The declustered Mw ≥ 5.5 rate drifted 16.6 % in `cat-01`, against 13.7 % in `cat-02` with the all-depth relation (17g 13.6 %).
- **Decision.** An event without a depth takes the relation fitted on all depths (D-MAG-07; a session default of CAT_01).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions c and Learnings; `docs/methods/CATALOGUE.md`, table row 20; `runs/catalog/cat-01/`, `runs/catalog/cat-02/acceptance.csv`. No trial folder.
<!-- src: orchestration/archive/CAT_1.md:52, 76, 102; docs/methods/CATALOGUE.md:85 -->

### 10. Ruiz and Madariaga's Mw before a measured Mw (Magnitudes, decided 20 Nov)
- **Question.** For the events Ruiz and Madariaga (2018) name, should their Mw come before GCMT, as D-CAT-18 first said (Q-44)?
- **Tried.** Their Mw against GCMT for the 10 events after 1976; the magnitude rules shown to Pablo as a table.
- **Result.** They differed by 0.1–0.3: from 1976 their Mw is the GCMT value rounded, mostly upward (7.62 → 7.7).
- **Decision.** A measured Mw first wherever it exists; Ruiz and Madariaga before 1976 and where no measured Mw exists (D-CAT-18, D-MAG-02). Pablo: "Are we trying to get the rules general and not hand picked? It feels we are hand picking now", then "yes, go ahead" (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions with Pablo, c; `docs/methods/CATALOGUE.md`, table row 36. No trial folder.
<!-- src: orchestration/archive/CAT_1.md:76, 104; docs/methods/CATALOGUE.md:101; orchestration/DECISIONS_history.md:109; orchestration/DECISIONS.md:54 -->

### 11. Abe's (1982) converted Mw for deep events (Magnitudes, decided 20 Nov)
- **Question.** Should the deep events of 1904–1975 keep the Mw that Abe (1982) converted from his mB, as psha_chile8's 17g did (Q-43)?
- **Tried.** Measured Mw against Abe's mB on deep pairs; old and new Mw of the 1915–1971 in-slab and nest events of Mw ≥ 7.
- **Result.** Abe's conversion reads 0.3–0.4 high for deep events; his mB itself is within 0.1 of a measured Mw (median −0.08, 10 deep pairs). A fit of mB on Mw with shallow pairs is driven by the 1960 sequence (mB saturates) and is unusable. With the new rule 22 events of Mw ≥ 7 fall by 0.1–0.5; with the Pacheco–Sykes change the 1904–1963 count of Mw ≥ 7 goes 68 → 58.
- **Decision.** Mw is converted only from native magnitudes; Abe's mB deeper than 60 km gives Mw = mB − 0.08, σ 0.3 (D-CAT-15). The 17g values were named "the in-slab Mmax comparison case"; whether that case was built is not recorded in the files read here. Pablo: "Yes, agree." (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions b and Figures; `docs/methods/CATALOGUE.md`, table row 34; `runs/catalog/cat-02/abe_pairs.csv`; `trials/compare/compare_17g_m7_changed_cat-02.png`.
<!-- src: orchestration/archive/CAT_1.md:61, 67, 68, 75, 101; docs/methods/CATALOGUE.md:99; orchestration/DECISIONS.md:51 -->

### 12. Another catalogue's magnitudes: the CSN's, Cabello's, Candia's (Magnitudes, decided 3 Dec)
- **Question.** The magnitudes of the CSN hazard model's catalogue (MWconv, `CAT_MASCSN26.csv` version 3) lowered our coastal interface hazard (HAZ_02 Q6). Should our homogenisation give way to theirs, or to Cabello et al. (2025) or Candia and Macedo (2026)?
- **Tried.** Each catalogue's Mw put on our matched events (our classes, our margin fit, the `stats-11` completeness tables held): on all events, on Mw < 6 only, on Mw ≥ 6 only, on the five great events; Aki b over fit floors 4.7–5.8, each catalogue on its own events; what lies behind Mw 4.8–5.2 in each.
- **Result.** CSN Mw on all matched events: b 0.959 → 1.005, N(≥ 8) −19.4 %; on Mw < 6 only −18.1 %; on Mw ≥ 6 only −1.5 %. The change comes from events crossing the fit floor: for an event with an ISC mb and an ISC MS we convert the MS, the CSN the mb. Cabello: b 1.035, N(≥ 8) −25 %; Candia: b 1.107, −53 %; on Mw ≥ 6 the four agree within 3 %. Spread of b over the floors from 1976: ours 0.08, CSN 0.17, Candia 0.14, Cabello 0.24. Interface PGA 475 yr on the coast with the CSN Mw: −7 % (−12 % with Mc(t) re-measured).
- **Decision.** Our conversions are kept (D-MAG-07); the CSN magnitudes are a catalogue tornado row (D-CAT-26); Cabello stays the source before 1904 only and Candia a comparison (D-CAT-02, D-CAT-03). Compared by method, not criticised. Pablo: "Yes to all recommendations." (`orchestration/CAT.md`).
- **Where.** `orchestration/CAT.md`, "Report (3 Dec): the CSN's magnitudes against ours" and "Report (3 Dec, later): the CSN homogenisation dossier, 1730, the overrides of 1751 and 1575"; `orchestration/CAT_handoff_csn_homogenisation.md`; `docs/methods/CATALOGUE.md`, § 4; `docs/methods/CSN_COMPARISON.md`, § 6; `trials/csn_magnitudes/compare.py`, `trials/csn_magnitudes/effect.py`, `trials/csn_magnitudes/dmw.png`; `trials/csn_homogenisation/compare.py`, `trials/csn_homogenisation/b_floor.csv`, `trials/csn_homogenisation/effect.csv`, `trials/csn_homogenisation/compare.png`.
<!-- src: orchestration/CAT.md:113, 118-124, 126, 135, 187, 208-209; docs/methods/CATALOGUE.md:146-151, 158-167; orchestration/CAT_handoff_csn_homogenisation.md:37-38; orchestration/DECISIONS.md:40, 60 -->

### 13. The CSN's sizes for great historical events (Magnitudes, decided 3 Dec)
- **Question.** Where the CSN catalogue gives another Mw for a great historical event, should we take theirs?
- **Tried.** The five events where the two differ (1513, 1575, 1751, 1877, the 1960-05-22 foreshock), and 1730, each traced to its source as the project files read it; the effect of each on the margin rates.
- **Result.** Taken: 1575 (8.25 → 9.0; N(≥ 8) +1.2 %) and 1751 (our "~9" was an entry error; 8.5; −0.3 %). Not taken: 1513 (their 7.7 is Comte and Pardo's lower bound, ours 8.70 from CERESIS; outside every fit window, no effect); 1877 (theirs 8.6 ± 0.2; 8.6 would give −0.2 %); the 1960 foreshock (theirs 8.6, an ISC-GEM proxy, 8.72 ± 0.44 in our download; the only published size is Ms 7.8; 8.6 would give +0.4 %); 1730 (theirs 9.2, the middle of Carvajal et al. 2017a, not read; ours 9.0, the bound of ruiz_2018 p. 47; 9.2 would change Mw ≥ 8 by below 0.5 %).
- **Decision.** 1513, 1877 and the 1960 foreshock kept and stated as limitations; 1730 stays 9.0 (D-CAT-26). Pablo: "Yes to all recommendations." and "1. ok. 2. ok. 3. ok thanks" (`orchestration/CAT.md`).
- **Where.** `orchestration/CAT.md`, "Report (3 Dec): the CSN's magnitudes against ours" (points 2 and 4) and "Report (3 Dec, later) …", item (2); `docs/methods/CATALOGUE.md`, § 4 "The great events"; `trials/csn_magnitudes/matched.csv`, `trials/csn_magnitudes/effect.csv`.
<!-- src: orchestration/CAT.md:153-159, 182-186, 260, 281; orchestration/DECISIONS.md:60 -->


## Depths and locations

### 14. An own mining flag (Catalogue, decided 20 Nov)
- **Question.** Do events near the large mines need a mining flag of our own (Q-39)?
- **Tried.** Events counted near the eight large mines; the source flags listed.
- **Result.** 28 shallow events of Mw ≥ 3 lie within 10 km of the eight large mines, one of Mw ≥ 4.5; the sources flag 6 events in the box, the probable mis-flag of 2010-07-30 Arauco (Mw 5.1) among them.
- **Decision.** No mining flag of our own; flagged events kept in the class `non-earthquake`, which enters nothing; stated as a limitation (D-CAT-10). Pablo: "yes, agree" (`orchestration/archive/CAT_1.md`).
- **Where.** `orchestration/archive/CAT_1.md`, "Report CAT_01 (20 Nov)", Decisions with Pablo, f; `docs/methods/CATALOGUE.md`, table row 28. No trial folder.
<!-- src: orchestration/archive/CAT_1.md:79, 105; docs/methods/CATALOGUE.md:93; orchestration/DECISIONS.md:46 -->

### 15. Depth errors per source measured against Riedel-Hornig (Catalogue, decided 21 Nov)
- **Question.** Should each source's depth σ be set from its bias and spread against the Riedel-Hornig relocation, in place of the floors?
- **Tried.** Total error² = bias² + spread² per source, onshore and offshore; scored blind; refits.
- **Result.** ISC 15 km, CSN offshore 10 km, Potin 4–6 km. A small gain on the mechanisms (−0.005), neutral on the literature classes; fits move ≤ 2 % beyond the rounding change.
- **Decision.** Not adopted, an extra step (D-CAT-14; the σ rule was later rebuilt on the reported errors, see "Depth errors: the table for every source …"). The comparison stays as a check: 4–15 km by source. Pablo: "Remember im leaning towards simple and defendable. If 8 changes nothing, is this an extra step? Dont every event comes with the error that its source already assigned them?" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Questions for Pablo 8; `trials/method_review/REVIEW.md`, suggestion 2; `trials/method_review/fits.py`, `trials/method_review/depth_error_by_source.csv`, `trials/method_review/fits.csv`.
<!-- src: trials/method_review/REVIEW.md:32; orchestration/archive/CAT_4.md:94, 108, 120 -->

### 16. Potin depth errors from the rms, a linearized error or a bootstrap (Catalogue, decided 21–22 Nov)
- **Question.** Potin et al. (2024) publish no depth error per event, only the rms of the arrival times. Can a usable error come from the rms, from a linearized (formal) error on the published picks, or from a bootstrap of the picks?
- **Tried.** On Potin's published picks and 3-D models (118 004 events): rms and normalized rms as error rankers; linearized errors a priori and a posteriori; a bootstrap of the picks relocated with NonLinLoc (599 events, 30 resamples); NonLinLoc passes p1–p4. Scored against GCCEL (611 events, independent), Riedel-Hornig (22 111) and Sippl et al. 2018 (13 221).
- **Result.** rms: Spearman with |dz| 0.19 (GCCEL), 0.06 (Riedel-Hornig): not a depth error. Linearized: median σ 1.6–1.8 km, 45–48 % within 1σ on GCCEL, log-likelihood −7.43 / −8.12; bootstrap 2.0 km, 47 %. These formal errors give about 2–3 km where 5–6 km is needed. For comparison, the table (`cat-08`): 5.0 km, 66 %, −5.13; NonLinLoc p2: 4.9 km, 66 %, −3.92.
- **Decision.** Formal errors and the rms dropped; Potin keeps the table σ in the reference catalogue (D-CAT-14); NonLinLoc became the tornado row (see "NonLinLoc depths for Potin in the reference catalogue"). On calibrating the rms Pablo said "only if it has a reference of being used" (`orchestration/archive/CAT_4.md`); none was found.
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Questions for Pablo 9; `trials/depth_error/RESULTS.md`; `trials/depth_error/nonlinloc/linear.py`, `trials/depth_error/nonlinloc/bootstrap.py`, `trials/depth_error/nonlinloc/compare.py`, `trials/depth_error/nonlinloc/compare_scores.csv`.
<!-- src: trials/depth_error/RESULTS.md:7, 9-16, 19, 35, 44; orchestration/archive/CAT_4.md:127, 128, 130; docs/methods/CATALOGUE.md:21; orchestration/DECISIONS.md:50 -->

### 17. Depth errors: the table for every source, reported errors with no minimum, very large reported errors (Catalogue, decided 22 Nov)
- **Question.** Which depth σ should an event carry: the per-source table of psha_chile8, or the error the source reports for that origin (as given, or with a minimum)? And what of reported errors of hundreds of km?
- **Tried.** A first comparison of reported against table errors on events matched to Riedel-Hornig. The ISC Bulletin refetched in ISF to get each agency's depth errors; `cat-09` / `cat-10` with reported errors as given; minimum σ of 0, 3 and 5 km and the best per source, scored on GCCEL and on Sippl et al. 2018; a reported σ > 20 km made low quality (`cat-13` / `cat-14`).
- **Result.** First test: of 12 702 matched events only 33 had a reported error; reported errors held 52 % within 1σ, the table 61 %, log-likelihood −4.13 against −3.71 for the table, too few for a verdict. On GCCEL, reported errors as given are too small (within 1σ: ISC 63 %, ISC-EHB 58 %, GUC 50 %, NEIC 65 %, ComCat 61 %); 3 km is not enough; 5 km gives 68–76 % with the best or near-best likelihood (GUC 60 %). Against Sippl 2018 every source would need 10 km or more, but its own error is unknown and local and global depths differ there, so it was not used for the size. Class totals moved by < 1 %. 369 depths carried a reported σ ≥ 50 km, up to 1000 km.
- **Decision.** σ = the reported error, at least 5 km; the table where none is reported (Potin, CSN web, fixed depths, older USGS origins); a reported σ above 20 km makes the depth low quality, last in the depth order (D-CAT-14). Pablo: "of course I want the source errors." and "Yes, adopt and rebuild" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Done (reported depth errors, minimum) and Questions 9–12; `docs/methods/CATALOGUE.md`, § Depths and table row 32; `trials/depth_error/floors.py`, `trials/depth_error/floors.csv`, `trials/depth_error/RESULTS.md` ("Floors on the reported errors"); `trials/method_review/reported_err.py`, `trials/method_review/reported_vs_table.csv`; `trials/depth_error/sections_sigma.py`.
<!-- src: orchestration/archive/CAT_4.md:57, 58, 60, 62, 110, 121, 134, 136; trials/depth_error/RESULTS.md:79-87; docs/methods/CATALOGUE.md:21, 97; orchestration/DECISIONS.md:50 -->

### 18. NonLinLoc depths for Potin in the reference catalogue (Catalogue, decided 27 Nov)
- **Question.** Should the reference catalogue take Potin's events relocated with NonLinLoc on Potin's own picks and 3-D model, with the NonLinLoc depth error, instead of Potin's depths and the table σ?
- **Tried.** NonLinLoc v7.1.07 run on the Potin events (passes p1–p4; p4 the Lomax and Savvaidis 2022 setting with station corrections); 117 421 of 118 003 events take a NonLinLoc depth and σ. The alternative catalogue as a settings overlay: `cat-19` / `cat-21` (CAT_5), rebuilt on the final recipe as `cat-24` / `cat-25`, and on the base update as `cat-28` / `cat-29`.
- **Result.** Against GCCEL, NonLinLoc is as well calibrated as the table (66 % within 1σ both) with the higher log-likelihood (−3.9 against −5.1); against Riedel-Hornig its advantage is not a fair test (same locator and model). NonLinLoc depths are a median 2.3–3.2 km deeper than Potin's (passes p1–p3), growing from 1.5 km before 1995 to 3.2 km after 2012; the tomography release is "version 2019" and the catalogue of 2024, so the model may differ (not checked). Class totals `cat-25` against `cat-23`, Mw ≥ 4.5: interface −1.5 %, in-slab +1.0 %, crustal −1.5 %; at Mw ≥ 7 within 0.1 %. The band needs no recalibration (best depths within ± 15 km: 95 % in both).
- **Decision.** The reference keeps Potin's depths with the table σ; NonLinLoc is the catalogue tornado row (D-CAT-01, D-ORC-05; `config/catalog_nll.yaml`); Q-84 (Sergio Ruiz's answer on Potin's depths) is open. Pablo: "use the catalog as defined. But create the side results of the NonLinLoc >> to ask Sergio Ruiz why was this not done in the time" (`orchestration/archive/CAT_4.md`); "I will leave it in tornado row ... Build the nonlinloc catalog stuff." (`orchestration/archive/CAT_6.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Decisions and Requests; `orchestration/archive/CAT_5.md`; `orchestration/archive/CAT_6.md`, "Addendum (27 Nov): the NonLinLoc catalogue is a tornado row"; `trials/depth_error/RESULTS.md`; `trials/depth_error/nonlinloc/README.md`, `trials/depth_error/nonlinloc/potin_nll_events.py`, `trials/depth_error/nonlinloc/note_sergio.md`, `trials/depth_error/nonlinloc/rates_cat20_cat21.png`; `config/catalog_nll.yaml`; `runs/catalog/cat-25/`.
<!-- src: orchestration/archive/CAT_4.md:98, 146; orchestration/archive/CAT_5.md:7, 14-17, 20; orchestration/archive/CAT_6.md:126-135, 137; trials/depth_error/RESULTS.md:23, 28, 30, 34, 41; orchestration/DECISIONS.md:17, 38 -->

### 19. Aysén 1960 at the ISC-GEM epicentre (Catalogue, decided 27 Nov)
- **Question.** Which epicentre should Aysén 1960 (Mw 7.7, crustal) take: ISC-GEM, used until `cat-20`, or the Centennial (EHB) relocation?
- **Tried.** The distances of each position to the Liquiñe–Ofqui traces of fault database A.
- **Result.** Centennial: 3.2 km from Canal Costa (western master trace), 31.8 km from Río Cuervo (eastern master). ISC-GEM: 48.8 km from Canal Costa, 4.9 km from Riesco–Mañihuales, 12.6 km from Río Cuervo. Its class (crustal, arc sub-class) is the same either way.
- **Decision.** The Centennial epicentre, through the overrides file (D-CAT-25). Pablo: "Centennial" (`orchestration/archive/CAT_6.md`).
- **Where.** `orchestration/archive/CAT_6.md`, "Report CAT_06 (27 Nov)", Done 4; `docs/methods/CATALOGUE.md`, "Final run (27 Nov, cat-22)"; `data/raw/catalog/manual/overrides_A6.csv`. No trial folder.
<!-- src: orchestration/archive/CAT_6.md:45-49, 74, 95; docs/methods/CATALOGUE.md:119; orchestration/DECISIONS.md:59 -->


## Classification

### 20. An offset band, a shifted Slab2, or our depths moved to Riedel-Hornig (Classification, decided 21 Nov)
- **Question.** Should the interface band sit off the Slab2 top (Q-69), should Slab2 be shifted locally to a regional relocation (Riedel-Hornig et al. 2026), or should our depths be debiased to it?
- **Tried.** CAT_02: interface-type thrusts with the best depths against Slab2. CAT_04 method review: Slab2 shifted to the mode of the Riedel-Hornig interface seismicity, and our depths debiased per source to Riedel-Hornig, each scored blind on 110 literature classes and 1 490 withheld mechanisms (paired bootstrap against `cat-08`).
- **Result.** The 349 interface-type thrusts with the best depths lie a median 1.1 km below Slab2, scatter 6.7 km, 95 % within ± 15 km: no offset. The shift (0–6 km deeper in most bands, 12–17 km at 23–26° S) makes both blind tests clearly worse (+0.067, +0.021 Brier). Our depths are shallower than Riedel-Hornig's (ISC 6–10 km, Potin 2–4 km), but debiasing them makes both tests worse (+0.022, +0.017).
- **Decision.** The band is centred on Slab2, no offset; Slab2 is not moved; our depths are kept; Riedel-Hornig is a control, not a correction (D-CLS-03). Pablo: "FIRST, we dont move the slab2 data." (`orchestration/archive/CAT_2.md`).
- **Where.** `orchestration/archive/CAT_2.md`, "Report CAT_02 (20 Nov)", decision a; `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Done (method review); `docs/methods/CLASSIFICATION.md`, "Tests"; `trials/method_review/REVIEW.md`, `trials/method_review/review.py`, `trials/method_review/bias.py`, `trials/method_review/bootstrap_vs_chosen.csv`, `trials/method_review/depth_bias_by_source.csv`, `trials/method_review/rh_offset.csv`, `trials/method_review/fig_review.png`; `runs/catalog/cat-05/class_band.csv`.
<!-- src: orchestration/archive/CAT_2.md:74, 81; orchestration/archive/CAT_4.md:54; trials/method_review/REVIEW.md:22, 27, 35; docs/methods/CLASSIFICATION.md:34, 41 -->

### 21. Narrower or wider interface bands: ± 10, ± 12.5, ± 20 km (Classification, decided 21 Nov; ± 20 km twin 6 Dec)
- **Question.** Is ± 15 km around Slab2 the right half-width of the interface band (Q-68, Q-69)?
- **Tried.** CAT_02: withheld mechanisms by latitude block, and the depths of Riedel-Hornig on 107 matched events. CAT_04: withheld mechanisms (1 490 events, one of seven segments left out at a time), the Riedel-Hornig check (12 609 matched events over the shallow slab), a refit with the STATS code per width. Method review: blind tests with ± 20 km added. CAT_10: the base update classified at ± 20 km (`cat-30`).
- **Result.** Brier 0.240 / 0.230 / 0.234 at ± 10 / 12.5 / 15 km, and one constant weight (0.226) beats all three; 12.5 km is chosen six times of seven with one segment left out; interface weight over the thrust count 0.87 / 1.03 / 1.18. With the sharper Riedel-Hornig depths the interface total holds only at ± 15 km (0.97, against 0.82–0.88 at ± 10–12.5 km). Against ± 15 km, N(≥ 5) at 12.5 / 10 km: interface −8 % / −17 %, shallow in-slab +15 % / +31 %, forearc crustal +20 % / +47 %; N(≥ 7) and b nearly unchanged. Blind: ± 10 and ± 12.5 km worse on the literature classes (+0.034, +0.018), ± 20 km worse on the mechanisms (+0.024). At ± 20 km (`cat-30` against `cat-27`, Mw ≥ 4.5): interface +14.5 %, shallow in-slab −26.4 %, forearc crustal −38.8 %.
- **Decision.** Slab2 ± 15 km, the same everywhere (D-CLS-03); ± 20 km is a tornado row, a bound (`cat-30`). Pablo: "keep 15 km, add that to the report. We will try after fits so we see how much everything changes." (`orchestration/archive/CAT_2.md`); "Yes, leaning towards 15." (`orchestration/archive/CAT_4.md`); on ± 20 km: "I agree the 20km twin just to test, but TBH, 20km buffer is insanely generous. Only thing it can be improved is either localization or classification method." (`orchestration/CAT.md`).
- **Where.** `orchestration/archive/CAT_2.md`, "Report CAT_02 (20 Nov)", decision a; `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", decision a; `orchestration/CAT.md`, "Report (6 Dec): CAT_10, the interface band at ± 20 km (cat-30)"; `docs/methods/CLASSIFICATION.md`, "Why ± 15 km"; `trials/band_width/run.py`; `trials/calibration/withheld.py`, `trials/calibration/refit.py`, `trials/calibration/refit_compare.csv`, `trials/calibration/fig_why15.png`, `trials/calibration/fig_width.png`; `trials/method_review/fig_review.png`; `trials/base_update/check_cat.py`, `trials/base_update/check_cat-30_totals.csv`; `config/catalog_band20.yaml`.
<!-- src: orchestration/archive/CAT_2.md:81; orchestration/archive/CAT_4.md:45, 47, 50, 87; trials/method_review/REVIEW.md:21; docs/methods/CLASSIFICATION.md:34; orchestration/CAT.md:510, 526-535; orchestration/DECISIONS.md:80 -->

### 22. A fade at the lower end of the band (Classification, decided 21 Nov)
- **Question.** Should the interface band end sharply at a slab top of 60 km, or fade out (psha_chile8 faded at 50–65 km; tested as 55–65 km)?
- **Tried.** Withheld-mechanism scores and refits with a short fade (55–65 km) against the sharp end.
- **Result.** The fade changes the scores in the third decimal; fade and sharp fits agree within 0.1 %; 81 events change by ≥ 0.1 and rates by < 0.5 %.
- **Decision.** The band ends sharply at a slab top of 60 km (D-CLS-03, D-CLS-08). Pablo: "keep sharp" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", decision b; `docs/methods/CLASSIFICATION.md`, table row 16; `trials/calibration/fig_end60.py`, `trials/calibration/fig_end60.png`, `trials/calibration/refit_w15_fade.csv`.
<!-- src: orchestration/archive/CAT_2.md:42; orchestration/archive/CAT_4.md:45, 50, 88; docs/methods/CLASSIFICATION.md:88 -->

### 23. A hard cut in the mechanism test, and other mechanism factors (Classification, decided 21 Nov)
- **Question.** Should any mechanism with a misfit m > 1 to the interface mechanism remove the interface share (psha_chile8's hard cut), and is the factor 3.9 right?
- **Tried.** The factor measured again with the present band; the ratio per misfit range; fits with the hard cut against a near-pass rule; blind tests of no mechanism, the hard cut, factor 2 and factor 8; synthetic mechanisms, and 8 chosen plus 29 random events of Mw ≥ 6.5 reviewed one by one.
- **Result.** Factor 4.0 (bootstrap 5–95 %: 2.9–6.3). Reverse mechanisms with 1 < m ≤ 2 carry no information (ratio 0.99, 0.58–2.0); other mechanisms with m > 1 do (0.13–0.14). Blind literature test against the chosen rule: no mechanism +0.067, hard cut +0.029 (borderline), factor 2 +0.015 worse; factor 8 −0.007 (small); a mixture correction gives about 4.9. The near-pass rule moves N(≥ 5): interface +6 %, shallow in-slab −12 %, forearc crustal −18 %; forearc reverse weight at or below the slab top 19.9 → 3.9.
- **Decision.** m ≤ 1 multiplies the interface odds by 3.9; a reverse mechanism with 1 < m ≤ 2 leaves the depth's share; any other m > 1 removes it (D-CLS-04). Pablo: "Adopt near-pass" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", decision c; `docs/methods/CLASSIFICATION.md`, table row 18; `trials/method_review/REVIEW.md`; `trials/calibration/withheld.py`, `trials/calibration/fig_mech.py`, `trials/calibration/mech_check.py`; `trials/calibration/mech_factor.csv`, `trials/calibration/mech_factor_ranges_type.csv`, `trials/calibration/fig_mech.png`, `trials/calibration/cases/index.csv`.
<!-- src: orchestration/archive/CAT_4.md:46, 52, 89; trials/method_review/REVIEW.md:23, 34; docs/methods/CLASSIFICATION.md:90; orchestration/DECISIONS.md:81; orchestration/DECISIONS_history.md:143 -->

### 24. A default depth for events without a usable depth (Classification, decided 21 Nov)
- **Question.** Should an event without a usable depth take a default depth with a large σ, instead of the class shares of the classified events nearby (Q-60)?
- **Tried.** 11 736 events with good depths (σ ≤ 10 km, Mw ≥ 4.5, from 1976), depth withheld in five folds, classified by the shares and by default depths of 33 ± 25 and 10 ± 25 km; how NZ NSHM 2022, ESHM20 and the USGS NSHM 2023 handle such events (as the project files quote them).
- **Result.** Three-class Brier 0.20 with the shares, 1.15 with 33 ± 25 km, 1.18 with 10 ± 25 km: a default depth makes every event over the deep slab crustal. The shares keep the class totals within 1–7 % (interface 3 561 against 3 657 true).
- **Decision.** Shares (D-CLS-06). Pablo: "Keep shares" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", decision d; `docs/methods/CLASSIFICATION.md`, "Tests"; `trials/calibration/nodepth.py`, `trials/calibration/nodepth_trial.csv`, `trials/calibration/fig_nodepth.png`.
<!-- src: orchestration/archive/CAT_4.md:49, 90; docs/methods/CLASSIFICATION.md:39; orchestration/DECISIONS.md:83 -->

### 25. Fades at the crustal / in-slab boundary (Classification, decided 21 Nov; Moho fade removed 27 Nov)
- **Question.** Over the shallow slab, should the crustal and in-slab scores fade into each other (a ± 20 km ramp around the slab top, attributed to Haynie et al. 2026; a crustal fade from a Moho at 40 km), or meet sharply at the slab top?
- **Tried.** Three options with the near-pass rule: the ± 20 km fade, a fade ending at the slab top, a sharp boundary. Blind tests, and a Moho at 30 or 50 km, in the method review. In the final run the Moho fade was removed and its effect separated by classifying the previous build with the new code.
- **Result.** The ± 20 km fade counted the depth uncertainty twice (our scores are already averaged over each event's depth error) and gave about a third crustal to in-slab normal events near the trench. Sharp: forearc reverse weight at or below the slab top 1.1 (3.9 of 25.5 with the fade); forearc crustal N(≥ 5) −2 %, shallow in-slab +1 %. The blind tests cannot tell sharp from the ramp (−0.002 / 0.000); a Moho at 30 or 50 km changes nothing measurable (≤ 0.001). Removing the Moho fade changes 663 events of Mw ≥ 4.5: crustal +8.6, in-slab −8.8 summed weights.
- **Decision.** Crustal above the slab top, in-slab below, one sharp boundary averaged over the depth error (D-CLS-03). Pablo: "Sharp at the top" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", decision e; `orchestration/archive/CAT_6.md`, "Report CAT_06 (27 Nov)"; `docs/methods/CLASSIFICATION.md`, table rows 13 and 17 and "Final run"; `trials/calibration/fig_fade.py`, `trials/calibration/fig_fade.png`, `trials/calibration/refit_w15_near2_sharp.csv`; `trials/method_review/REVIEW.md`; `trials/final_run/compare.py`, `trials/final_run/compare.md`.
<!-- src: orchestration/archive/CAT_4.md:91, 153; trials/method_review/REVIEW.md:24, 25; orchestration/archive/CAT_6.md:41, 72; docs/methods/CLASSIFICATION.md:85, 89, 107; orchestration/METHODS.md:77, 119; orchestration/DECISIONS.md:80 -->

### 26. Rounding class weights of 0.8 or more to 1 (Classification, decided 22 Nov)
- **Question.** psha_chile8 rounded a class weight ≥ 0.8 to 1 for the rates (D-CLS-05, Q-83). Should it?
- **Tried.** Reliability of the weights against withheld mechanisms; fits with and without rounding.
- **Result.** Of the events whose interface weight from depth is 0.9–1, 75 % have an interface-like mechanism: rounded weights are over-confident. Without rounding the withheld-mechanism Brier improves by 0.017; forearc crustal N(≥ 5) +24 % (2.63 → 3.26), N(≥ 7) +31 %, shallow in-slab +8 %, interface −4 % (method-review fits). In the runs: forearc crustal Mw ≥ 5 events 190 → 220 (+16 %); forearc N(≥ 5) × 1.16, N(≥ 7) × 1.18 (`stats-06` against `stats-05`).
- **Decision.** Weights are used as computed; a weight ≥ 0.8 only names the label (D-CLS-05). Pablo: "of course dont round" (`orchestration/archive/CAT_4.md`).
- **Where.** `orchestration/archive/CAT_4.md`, "Report CAT_04 (21 Nov)", Questions for Pablo 7; `trials/method_review/REVIEW.md`, suggestion 1; `docs/methods/CLASSIFICATION.md`, table row 19; `trials/method_review/fits.py`, `trials/method_review/fits.csv`; `trials/calibration/withheld_reliability.csv`.
<!-- src: trials/method_review/REVIEW.md:31; orchestration/archive/CAT_4.md:62, 99, 107; docs/methods/CLASSIFICATION.md:91; orchestration/DECISIONS_history.md:146; orchestration/DECISIONS.md:82 -->

### 27. A rule making every Mw ≥ 8 event without a depth interface (Classification, decided 23 Nov)
- **Question.** Should a general rule class every event of Mw ≥ 8 without a measured depth as interface (chosen on 20 Nov, D-CAT-23a)?
- **Tried.** The rule ran from `cat-03` to `cat-21`; the literature rows of CAT_02 and CAT_03 took over the other great events; in the final run the rule was removed and its effect separated.
- **Result.** In `cat-16` one event still depended on it: 1600-02-28, Mw 8.1, at Huaynaputina, probably volcanic. The rule had also made 1821 interface at Mw 8.2, a value with no basis (Ms 7.0 in comte_1991 p. 34; now Mw 7.0 and in-slab by the shares). Removing it, with an own-criterion row for 1600-02-28, changes no class total.
- **Decision.** No Mw ≥ 8 rule; 1600-02-28 is interface by an "own criterion" row of the overrides file (D-CAT-23). Pablo: "Could he just coded in the override, so we don't have an extra rule. Just own criterion, unless a reference suggest is intraslab" (`docs/methods/CLASSIFICATION.md`).
- **Where.** `docs/methods/CLASSIFICATION.md`, "3. Review with Pablo (23 Nov)" and table row 21; `orchestration/archive/CAT_6.md`, "Report CAT_06 (27 Nov)", per-change table; `orchestration/METHODS.md`; `trials/final_run/compare.md`.
<!-- src: orchestration/archive/CAT_1.md:77; orchestration/archive/CAT_2.md:44; orchestration/archive/CAT_3.md:39; docs/methods/CATALOGUE.md:44, 105; docs/methods/CLASSIFICATION.md:44, 93, 101, 108; orchestration/archive/CAT_6.md:42, 73; orchestration/METHODS.md:79; orchestration/DECISIONS.md:57 -->

### 28. The Antarctic interface by distance to the trench (Classification, decided 29 Nov)
- **Question.** South of 45.55° S, psha_chile8's rule made an event Antarctic interface if it lay within 150 km of the AN\SA trench, not deeper than 60 km, without a non-reverse mechanism; it never compared the depth with a plane. Does that agree with the geometry?
- **Tried.** A plane classified like the Nazca interface (± 15 km band, mechanism test, shares): dip 15° (the mean Slab2 dip from the edge to 50 km on seg1, 44.10–43.10° S), top 5 km, bottom 50 km, from three northern starts (45.55, 46.2, 47.0° S), against the current 30° plane; in-slab weight under the plane tested and removed.
- **Result.** 22 of the 47 events of the class (Mw ≥ 4.5) lay beyond the 30° plane, which reaches only about 80 km from the trench. Antarctic interface / crustal south of 45° S, Mw ≥ 4.5: current 47.0 / 105.2; 45.55° S 37.6 / 114.7; 46.2° S 30.3 / 121.9; 47.0° S 24.5 / 127.8. Fault surface: current 66 065 km²; the three planes 128 662, 116 012, 98 822 km² (1.95, 1.76, 1.50 × the current); the 46.2° S plane holds Mw 8.73 against Mmax 8.5. Applied in `cat-27`: Antarctic interface 47.0 → 30.3 (−35.5 %); all lost weight goes to crustal (17.2 events).
- **Decision.** The plane from 46.2° S, dip 15°, 5–50 km, no in-slab under it; the 150 km rule is removed (D-CLS-14). Pablo: "Forget about the 150km-inland rule."; "yes, 46.2 with 15°."; "dont model inslab, just interface / crustal"; enlarging the Chile Rise inset or redrawing the Slab2 tip for the triple-junction events: "limitation" (`orchestration/CAT.md`).
- **Where.** `orchestration/CAT.md`, "Report CAT_08 (29 Nov)" and "Report (6 Dec): CAT_09, the base update, catalogue part"; `trials/antarctic_rule/classify_cases.py`, `trials/antarctic_rule/analyse.py`, `trials/antarctic_rule/figs.py`; `trials/antarctic_rule/totals_south45.csv`, `trials/antarctic_rule/events_changed.csv`, `trials/antarctic_rule/maps_cases.png`, `trials/antarctic_rule/section_taitao.png`; `config/catalog_antarctic.yaml`.
<!-- src: orchestration/CAT.md:9, 16, 55, 58-68, 82, 84, 85, 435, 461; orchestration/DECISIONS.md:90 -->


## Statistics

### 29. Completeness rules that compare rates between periods (completeness, decided 15 Nov, psha_chile8)
- **Question.** Can the instrumental completeness steps be read by a rule that compares event counts between periods: Stepp (1972), change points of yearly counts, or one joint likelihood of all bands and periods (BIC)?
- **Tried.** Three rules on the catalogue of the day; the joint rule also on stationary synthetic catalogues. A network-history table is named with them.
- **Result.** Interface b 1.04–1.08; 9.6 events of Mw ≥ 8 expected against 19 observed. The change-point and network-history tables fail the large-event check (29 fitted, 44 observed at Mw ≥ 7). Stepp reads "complete from 2000" at every magnitude. On stationary synthetic catalogues the joint rule recovers the table (b within 0.01), so the failure is the rate change, not the code: the sequences of 2010–2015 set the "complete" level and earlier periods read as incomplete.
- **Decision.** Steps are measured on Mc(t) in moving windows of 250 events and used as measured (D-STA-02); these rules are recorded as tried, not used (D-STA-14, see the note above). Pablo, at the method review: "Inform and retrieve why they didn't worked. Important!" (`orchestration/METHODS.md`).
- **Where.** `docs/methods/STATS.md`, section "Tried and not used (D-STA-14)", first row; `docs/LEARNINGS.md`, Completeness; psha_chile8 records `../psha_chile8/WORKLOG.md` (15 Nov, B9) and `../psha_chile8/fits/FITS_history.md`. No trial folder in psha_chile9.
<!-- src: docs/methods/STATS.md:101,105; docs/LEARNINGS.md:51,53; orchestration/archive/DECISIONS_full_2026-11-23.md:131,143; orchestration/DECISIONS_history.md:36; orchestration/METHODS.md:85 -->

### 30. Later historical steps (completeness, decided 15 Nov, psha_chile8)
- **Question.** Should the historical steps start later than the table's, as other rules suggest (Albarello's table; 7.0 from 1920; 7.5 from 1907)?
- **Tried.** Three later tables, each refitted.
- **Result.** Albarello's table (7.0 and 7.5 from 1907, 8.5 from 1747): b moves by 0.01 and the fit runs under the great events. 7.0 from 1920 instead of 1905: interface N(≥ 7) 1 % (confirmed in psha_chile9 STATS_01: "the Mw 7.0 step at 1905 or 1920 changes the interface N(≥ 7) by 1 %"). 7.5 from 1907 instead of 1834: interface N(≥ 8) about 10 %, inside the fit's uncertainty. The note gives two readings of Albarello on synthetic catalogues that do not agree: "places completeness late" (its reason column) and "53–123 years early at 7.5" (its completeness section). Resolved on 13 Dec (FINAL_03): psha_chile8 `fits/FITS.md` says early on synthetic catalogues and late on the real one (1907 then, 1927 in `stats-18`, for Mw ≥ 7.5); "late on synthetic catalogues" was a shortening in psha_chile8 DECISIONS. A check with our code agrees (`trials/review2/stats/albarello_synth.py`: a median of 23 years early at 7.5 where three in ten of the earlier events survive).
- **Decision.** Historical steps 7.0 from 1905, 7.5 from 1830, 8.5 from 1550; Hakimhashemi–Grünthal and Albarello run as checks only (D-STA-03). No sensitivity fit (Pablo, 15 Nov, as the note reports it, no verbatim quote). The paper states instead that on synthetic catalogues the automatic rule puts the steps 30–75 years early (N(≥ 7) 6–14 % low).
- **Where.** `docs/methods/STATS.md`, "Tried and not used", last row, and Completeness; `orchestration/archive/STATS_1.md`, Report STATS_01, Learnings; check outputs `runs/stats/stats-06/historical_checks.csv`, `runs/stats/stats-06/figs/historical.png`; psha_chile8 `../psha_chile8/fits/FITS.md` (historical steps), `../psha_chile8/fits/tables/synth_table.csv`.
<!-- src: docs/methods/STATS.md:13,15,110; orchestration/archive/STATS_1.md:118; orchestration/DECISIONS.md:96; orchestration/archive/DECISIONS_full_2026-11-23.md:145 -->

### 31. Arc split by latitude for its b (b-value, decided 16 Nov, psha_chile8)
- **Question.** Does the crustal arc need different b values along its length (north of 32° S, 32–38° S, Liquiñe–Ofqui)?
- **Tried.** Three arc regions, each with its own b.
- **Result.** Own b 1.07 ± 0.29, 0.77 ± 0.27, 1.09 ± 0.18, none different from the family b within its error. 18 of the 31 Liquiñe–Ofqui events of Mw ≥ 5 belong to two swarms (Hudson 1991, Aysén 2007–2008). The gap between the Liquiñe–Ofqui faults and the seismicity (fault rate 0.447 at Mw ≥ 6, which would need b about 0.5) lies in the fault moment, not in the background b.
- **Decision.** The arc stays one rate unit (D-STA-06). Later the arc was split at 19.1° S for its mechanisms only, its rates staying one class (D-CR-05), and the arc south of 38° S became a comparison unit with the class b (D-STA-06).
- **Where.** `docs/methods/STATS.md`, "Tried and not used"; psha_chile8 `../psha_chile8/WORKLOG.md` (16 Nov, "arc class by latitude"), `../psha_chile8/fits/figs/arc_regions_2026-11-16f.png`.
<!-- src: docs/methods/STATS.md:109; orchestration/DECISIONS.md:99,153; orchestration/archive/DECISIONS_full_2026-11-23.md:135 -->

### 32. A completeness step at Mw 8.0 from 1500 (completeness, decided 17 Nov, psha_chile8)
- **Question.** Is the margin complete for Mw ≥ 8.0 from 1500?
- **Tried.** Completeness tables of 15 and 17 Nov carried the step; checked against the published methods.
- **Result.** Dropped on 17 Nov because "two methods do not support it". The current backup on `cat-16` gives, for Mw 8.0: Hakimhashemi–Grünthal 1570, Albarello 1747, the automatic rule 1500; the table uses 1830 (through the 7.5 step).
- **Decision.** 8.5 from 1550, "the start of the historical record of the margin, not an event"; Mw 8.0–8.4 complete from 1830 (D-STA-03).
- **Where.** `orchestration/DECISIONS_history.md`, "From psha_chile8, Statistics"; `docs/methods/STATS.md`, Completeness; `runs/stats/stats-06/historical_checks.csv`, `runs/stats/stats-06/figs/historical.png`.
<!-- src: orchestration/DECISIONS_history.md:29; docs/methods/STATS.md:13,15; orchestration/DECISIONS.md:96 -->

### 33. Joint fit of b and a detection curve, Ogata–Katsura (b-value, decided 18 Nov, psha_chile8)
- **Question.** Can b be fitted from the small magnitudes, below Mc, with a detection curve fitted jointly (Ogata and Katsura 1993)?
- **Tried.** The joint fit from Mw 3.5 and from Mw 4.5; also on synthetic catalogues.
- **Result.** b 1.26–1.71 from Mw 3.5 and 0.93–1.62 from Mw 4.5; detection widths 0.7–1.5 magnitude units. Below Mw 5 the catalogue mixes regions and agencies of different completeness, not one line times one detection curve. On the synthetic catalogues it works.
- **Decision.** Maximum likelihood on the completeness table from Mw 5.0 (D-STA-04, D-STA-08); D-STA-14.
- **Where.** `docs/methods/STATS.md`, "Tried and not used"; `docs/LEARNINGS.md`, b-value and rates; psha_chile8 `../psha_chile8/fits/FITS_history.md` (estimators), `../psha_chile8/fits/figs/2026-11-18/methods.png`, `synthetic_methods.png`.
<!-- src: docs/methods/STATS.md:106; docs/LEARNINGS.md:65; orchestration/archive/DECISIONS_full_2026-11-23.md:143 -->

### 34. Completeness tables read on declustered catalogues (completeness, decided 18 Nov, psha_chile8)
- **Question.** Should the declustered fits have their own completeness table, read on the declustered catalogue?
- **Tried.** Tables read on the declustered catalogues and refitted.
- **Result.** Historical steps up to 80 years earlier (6.0 and 6.5 complete before 1964); interface N(≥ 7) 10–14 % lower, b 0.02 higher. Declustering lowers the instrumental line and the rate rule is one-sided (it objects to too few events, never to too many), so the earlier steps come from the rule, not from a better record.
- **Decision.** Completeness belongs to the catalogue: declustered fits use the full-catalogue table and Mmax (D-STA-13 as of 23 Nov; D-STA-14).
- **Where.** `docs/methods/STATS.md`, "Tried and not used"; psha_chile8 `../psha_chile8/fits/DECLUSTER.md`, section 2.
<!-- src: docs/methods/STATS.md:107; docs/LEARNINGS.md:52; orchestration/archive/DECISIONS_full_2026-11-23.md:142,143 -->

### 35. A completeness table read on crustal events alone (completeness, decided 18 Nov, psha_chile8)
- **Question.** Should the crustal classes take a table read on crustal events only?
- **Tried.** One crustal-only table, refitted.
- **Result.** Mc 5.3 in 1976–1989 (5.0 on all events); historical steps 6.5 from 1950, 7.0 from 1860, 7.5 from 1500; b up (family 1.06, arc 1.11). The crustal events alone are too few: the historical steps rest on one or two events in regions with no early record.
- **Decision.** Completeness depends on place and time, not on the class (D-STA-01); D-STA-14.
- **Where.** `docs/methods/STATS.md`, "Tried and not used"; `docs/LEARNINGS.md`, Completeness; psha_chile8 `../psha_chile8/fits/FITS_history.md` ("Why not a crustal-only completeness table").
<!-- src: docs/methods/STATS.md:108; docs/LEARNINGS.md:49,53; orchestration/DECISIONS.md:94 -->

### 36. Which completeness table a unit takes (completeness, decided 20 Nov)
- **Question.** Should every unit take the whole margin's table, or every event be counted by the table of its own latitude band, instead of each unit taking the table of the region it covers (Q-48)?
- **Tried.** Three choices refitted on every unit (as the run; margin table for all; each event by its band). A fourth, "the latest step of the regions a unit covers", was not rerun: psha_chile8 had dropped it because it discarded about 550 complete events.
- **Result.** The three choices give fits within the bootstrap spread in every unit: "the choice is one of wording". For example, interface by band b 0.9345 against 0.9519 (N(≥ 7) 0.3498 against 0.3315); 37–32° S with the margin table b 1.0018 against 0.9685.
- **Decision.** Each unit takes the completeness of the region it covers (D-STA-01; since 27 Nov a segment reads its own footprint). Pablo: "Im confused then honestly. Why are we doing ithis by latitude band now?"; then "ok lets go" (`orchestration/archive/STATS_1.md`).
- **Where.** `orchestration/archive/STATS_1.md`, Report STATS_01, Decisions a and Question 4; `trials/stats_a_e/alt.py`, `trials/stats_a_e/fig_a.py`, `trials/stats_a_e/a_tables.csv`, `trials/stats_a_e/a_compare.png`.
<!-- src: orchestration/archive/STATS_1.md:90,102,113; trials/stats_a_e/a_tables.csv:2,4; orchestration/DECISIONS.md:94 -->

### 37. In-slab rates from 1905 or over the whole table (completeness, decided 20 Nov)
- **Question.** With the Abe values lowered (D-CAT-15), can the in-slab period start in 1905 again (D-STA-05)?
- **Tried.** In-slab units from 1964, from 1905, and on the whole table; Mw ≥ 7 fitted and observed per period.
- **Result.** From 1905 the intermediate class fails the large-event check: 14.1 fitted, 24.8 observed (whole table 15.3622 / 24.7535, also failing; from 1964 6.1165 / 9.6715, passing). b 1.19 → 1.15, N(≥ 7) +19 %. 13 of the 20 intermediate events of Mw ≥ 7 in 1905–1963 are still Abe mB values; the Abe rule moved the old excess from Mw ≥ 7.5 to Mw 7.0–7.4 (12.6 observed against 4.4).
- **Decision.** In-slab from 1964 (D-STA-05); the excess before 1964 is stated in the paper (D-STA-16). Pablo: "No, keep 1964" (`orchestration/archive/STATS_1.md`).
- **Where.** `orchestration/archive/STATS_1.md`, Report STATS_01, Decisions b; `docs/methods/STATS.md`, Completeness; `trials/stats_a_e/alt.py`, `trials/stats_a_e/fig_b.py`, `trials/stats_a_e/b_inslab.csv`, `trials/stats_a_e/b_inslab.png`.
<!-- src: orchestration/archive/STATS_1.md:91,114; trials/stats_a_e/b_inslab.csv:5,6,7; docs/methods/STATS.md:17; orchestration/DECISIONS.md:98,108 -->

### 38. Fit floors other than Mw 5.0 (fits, decided 20 Nov; again 3 Dec)
- **Question.** Should the fits start below Mw 5.0 (4.5–4.9), or above it, in some or all units (Q-50)? On 3 Dec: should a segment with a floor-dependent b (seg3) get its own floor?
- **Tried.** Every unit fitted from floors 4.5 to 6.0 (`fits_floor.csv`, every run). On 3 Dec, the segment fits of `stats-11` read over the same floors.
- **Result.** Below 5.0, b moves by more than its spread and in opposite directions per family: interface 1.02872 at 4.5 against 0.95158 at 5.0 (sd 0.02802); shallow in-slab 1.00299 against 1.12398 (sd 0.04694); crustal family 0.94012 against 1.02303 (sd 0.07974) (`stats-01`). This points to the magnitudes below 5, not the seismicity. On 3 Dec: the margin's b stays within about one σ from 5.0 to 6.0 (0.958 → 0.926–0.944); seg3 steepens (b 0.925 at 5.0, 1.015 at 5.6, 1.148 at 6.0), and its N(≥ 7) falls 16 % at 5.6 and 28 % at 6.0; estimated, not run, about −4 % (5.6) and −7 % (6.0) of Fray Jorge's interface. A floor per segment would be a tuned parameter per unit.
- **Decision.** One floor, Mw 5.0, in every unit (D-STA-04, D-IF-12). Pablo, 20 Nov: "Yes, keep 5.0" (`orchestration/archive/STATS_1.md`); 3 Dec: "Im a fan of having a single rule of 5 for all" (`orchestration/HAZ.md`, recorded there as the one floor).
- **Where.** `orchestration/archive/STATS_1.md`, Report STATS_01, Decisions c; `orchestration/HAZ.md`, Report HAZ_02, "The segment fits"; `runs/stats/stats-01/fits_floor.csv`, `runs/stats/stats-01/figs/b_floor.png`, `runs/stats/stats-11/fits_floor.csv`. No trial script (the floors are a run output).
<!-- src: runs/stats/stats-01/fits_floor.csv:2,7,57,62,90,95; orchestration/archive/STATS_1.md:92,115; orchestration/HAZ.md:783,784,787,788,852; orchestration/DECISIONS.md:97,126 -->

### 39. Empty bins above Mmax in the likelihood, and other bands for the large-event check (fits, decided 20 Nov)
- **Question.** Q-52: should the tapered likelihood keep the empty bins above Mmax (psha_chile8 left them out on 15 Nov)? Should the large-event check use a Poisson band, or a 2.5–97.5 % band, instead of the 5–95 % band with the cluster dispersion?
- **Tried.** The tapered fit with and without the bins above Mmax; the Mw ≥ 7 and ≥ 8 checks with 5–95 % and 2.5–97.5 % bands, Poisson and with the cluster dispersion.
- **Result.** Keeping the empty bins above Mmax moves b by ≤ 0.001, as the report gives it (in the trial table the largest change is the Jujuy nest, 1.2098 against 1.2110; 32–26° S 0.9173 against 0.9182). A Poisson band gives the same verdicts as the negative binomial. The only verdict the band width changes: 32–26° S (old four segments) fails at 5–95 % (9.8 observed, band 11–24) and would pass at 2.5–97.5 % (9–26). Parts not tried: declustered mainshock counts against a Poisson band, the predictive spread of the bootstrap, the M-test.
- **Decision.** The likelihood up to Mmax for both shapes; the 5–95 % band with the cluster dispersion (D-STA-08). Pablo: "Yes, keep both" (`orchestration/archive/STATS_1.md`).
- **Where.** `orchestration/archive/STATS_1.md`, Report STATS_01, Decisions d and Question 3; `trials/stats_a_e/alt.py`, `trials/stats_a_e/fig_d.py`, `trials/stats_a_e/d_likelihood.csv`, `trials/stats_a_e/d_likelihood.png`.
<!-- src: orchestration/archive/STATS_1.md:93,101,116; trials/stats_a_e/d_likelihood.csv:5,9 (= alt.log:32,36); orchestration/DECISIONS_history.md:32,34; orchestration/archive/DECISIONS_full_2026-11-23.md:137 -->

### 40. Hakimhashemi–Grünthal with the magnitude lowered to set the steps (completeness, decided 20 Nov)
- **Question.** Q-49: can Hakimhashemi and Grünthal (2012) set the historical steps, lowering the magnitude until it returns a year?
- **Tried.** The method with the magnitude lowered in 0.1 steps, for the class Mw ≥ m and for the band [m, m + 0.5), on the catalogue and on synthetic catalogues with the table as the truth.
- **Result.** Lowering the magnitude gives the year of the smaller events; on the catalogue the year jumps by a century per 0.1: 1904 at Mw 7.0, 1907 at 7.1, 1819 at 7.2; no year at 8.4 and 8.5.
- **Decision.** A check only, at Mw 7.0 and 7.5, the magnitude not lowered; 8.5 from 1550 by the historical record, 7.0 stays at 1905 (D-STA-03). Pablo: "Yes, check only" (`orchestration/archive/STATS_1.md`).
- **Where.** `orchestration/archive/STATS_1.md`, Report STATS_01, Decisions e; `trials/stats_a_e/e_hg.py`, `trials/stats_a_e/e_hg.csv`, `trials/stats_a_e/e_hg.png`.
<!-- src: orchestration/archive/STATS_1.md:94,117; trials/stats_a_e/e_hg.csv:2,3,4,16,17; orchestration/DECISIONS.md:96 -->

### 41. Window declustering as the reference declustering (declustering, decided 20 Nov)
- **Question.** Which algorithm should be the reference for declustered fits: Gardner–Knopoff, Grünthal, Uhrhammer (window methods) or nearest neighbour?
- **Tried.** Declustered fits of every unit with the four algorithms (both shapes, full-catalogue table and Mmax, cluster bootstrap), scored on b against the full catalogue's b-positive, the large-event check, and the great events each removes.
- **Result.** Interface b: full 0.95; Gardner–Knopoff 0.75, Grünthal 0.71, Uhrhammer 0.83, nearest neighbour 0.89; b-positive 0.92. Intermediate in-slab N(≥ 7) × 1.36 (GK), × 1.63 (Grünthal), × 1.00 (Uhrhammer), × 0.98 (NN): the window methods pivot b down. Uhrhammer removes Iquique 1877 (Mw 8.9) and 1869 as aftershocks of 1868, and 1971 and 1975 into 1960: "at Mw 9 its distance window covers half the margin".
- **Decision.** Nearest neighbour is the reference; the three window methods are tornado rows (D-STA-13; tornado rows `decl_gk`, `decl_gruenthal`, `decl_uhrhammer`, D-IF-16). Pablo: "Yes, nearest neighbour" (`orchestration/archive/STATS_2.md`). Its two doubtful links (1657 into 1751, 1975 into 1960) are named in the paper.
- **Where.** `orchestration/archive/STATS_2.md`, Report STATS_02, Done and Decisions a; `docs/methods/STATS.md`, Declustering; `runs/stats/stats-03/fits_declustered.csv`, `runs/stats/stats-03/declustered_compare.csv`, `runs/stats/stats-03/declustered_great.csv`, `runs/stats/stats-03/figs/declustered_scores.png`. No trial folder (the fits are a run output, `src/psha9/stats/extend.py`).
<!-- src: orchestration/archive/STATS_2.md:45,51,56,84,100,101,110; docs/methods/STATS.md:49,55-60,62-65; orchestration/DECISIONS.md:106,131 -->

### 42. A b shared by the crustal classes (b-value, decided 20 Nov)
- **Question.** Should the four crustal classes share the crustal family b (the psha_chile8 rule), take their own b, or a penalised b pulled toward the family b (ESHM13 practice)?
- **Tried.** Family b, own b, and penalised maximum likelihood with a normal prior on the family b (width the scatter of the own b, 0.16, and the EPRI widths 0.3 and 0.6); each checked against the old large events outside the table.
- **Result.** Own b from 1976: forearc 1.00 ± 0.09, arc 1.09 ± 0.13, backarc 0.96 ± 0.10, Patagonia 1.32 ± 0.46 (family 1.023 ± 0.080). The penalised b with the EPRI widths ≈ own b. The arc's own b from 1976 rests on events below Mw 6.5 and expects 0.6 old Mw ≥ 7 events against 1.8 observed; with Aysén 1960 in the table it is 1.02–1.03. In `stats-05` the own b moved arc N(≥ 7) × 0.79 and backarc × 1.30 against the family b.
- **Decision.** The ESHM20 rule: own b with at least 30 complete events, else the family b; forearc, arc and backarc own b, Patagonia borrows (D-STA-12). Pablo: "I always prefer having that they have their own b, because they are completely different tectonic regimes (ofc patagonia will have to borrow)"; after the papers: "Yes, ESHM20 rule" (`orchestration/archive/STATS_2.md`).
- **Where.** `orchestration/archive/STATS_2.md`, Report STATS_02, Done and Decisions b; `trials/crustal_b/crustal_b.py`, `trials/crustal_b/crustal_b.csv`, `trials/crustal_b/crustal_b.png`.
<!-- src: orchestration/archive/STATS_2.md:59,60,70,85,102,103; orchestration/archive/STATS_3.md:62,63; docs/LEARNINGS.md:60,85,86; orchestration/DECISIONS.md:105; orchestration/DECISIONS_history.md:127 -->

### 43. Crustal tables from 1976 only, or the arc step from 1960 (completeness, decided 20 Nov)
- **Question.** Q-51: should Aysén 1960 (Mw 7.7, arc) and the 1949 Magallanes events enter the crustal fits through an older large-magnitude step, and from which year?
- **Tried.** The arc with its 1976 table, with a step 7.5 from 1960, and from 1905; then every crustal class with the step 7.5 from 1905 and b by the ESHM20 rule, against the 1976 tables.
- **Result.** With the step from 1905: forearc b 1.005, N(≥ 7) 0.016 → 0.017; arc 1.033, 0.012 → 0.012, Mw ≥ 7.5 in the table 0.30 fitted / 0.89 observed; backarc 0.971, 0.016 → 0.020, 0.34 / 0.98; Patagonia 1.001 (family), 0.0012 → 0.0021, 0.04 / 1.42, failing (it failed already as old events). Family b with the step 1.001. The arc's own b from 1976 alone (1.09) expects 0.6 old Mw ≥ 7 against 1.8 observed.
- **Decision.** Every crustal class adds the step 7.5 from 1905 on top of its 1976 table (D-STA-05); confirmed "as frozen" on 27 Nov (Q-87). Pablo: "No, keep 7.5 under the justification of including such events -- they existed and got observed ---, acknoledgins that we prefer that number than the 7 for the complete table" (`orchestration/archive/STATS_2.md`). A 7.0 step from 1905, which the margin table allows, was not fitted.
- **Where.** `orchestration/archive/STATS_2.md`, Report STATS_02, Done and Decisions c; `trials/crustal_b/arc.py`, `trials/crustal_b/all.py`, `trials/crustal_b/all_classes.csv`, `trials/crustal_b/arc.png`.
<!-- src: orchestration/archive/STATS_2.md:63-70,86,89,104; orchestration/archive/STATS_6.md:389; orchestration/DECISIONS.md:98 -->

### 44. Mechanism tables: oblique as a type, more types, other representative planes (nodal planes, decided 20 Nov; forearc 22 Nov)
- **Question.** How to turn each class's mechanisms into planes: keep oblique as its own type; keep a third type; represent a type by separate medians of strike, dip and rake (psha_chile8) or by a medoid; give each type a plane and its auxiliary at half weight? On 22 Nov: split the forearc (inland / offshore) for mechanisms?
- **Tried.** Types with oblique as its own class and with oblique moved to the type of its largest plunge; tables with two and three types; the summed moment tensor against the Kagan-angle medoid; forearc and backarc mechanisms mapped by type.
- **Result.** With oblique as its own type it takes 0.19 (backarc) to 0.59 (intermediate in-slab) of a class. The plane from separate medians sat away from its cluster. Summed tensor and medoid are close for the large types (e.g. in-slab shallow reverse 8° apart), but for small scattered types the best double couple can be far from any event (in-slab shallow strike-slip 75° on average), so only the two largest types are kept. No numbers are reported for the forearc split.
- **Decision.** Oblique to the type of its largest plunge; the two largest types, each ≥ 10 %; one plane per type at the full type weight; the summed moment tensor; the arc split at 19.1° S for mechanisms only (D-CR-05, D-IS-07). Pablo: "No, dont want an extra class/sm."; "two representative forearcs are enough"; "no ACE, just our current method (referenced)"; on 22 Nov: "Yes, split the arc at 19.1, keep the forearc" (`orchestration/archive/STATS_2.md`, `STATS_3.md`).
- **Where.** `orchestration/archive/STATS_2.md`, Report STATS_03; `orchestration/archive/STATS_3.md`, Report STATS_04, Decisions c; `trials/stats03/items.py`, `trials/stats03/rep.py`, `trials/stats03/figs/a_oblique.csv`, `trials/stats03/figs/a_representative.csv`, `trials/stats03/NOTES.md`; `trials/stats04/c_fore_back.py`, `trials/stats04/c_fore_back.png`.
<!-- src: orchestration/archive/STATS_2.md:143,174,175,185,196; orchestration/archive/STATS_3.md:93,94; trials/stats03/figs/a_oblique.csv:3,7; trials/stats03/figs/a_representative.csv:3,4; docs/LEARNINGS.md:89; orchestration/DECISIONS_history.md:132; orchestration/DECISIONS.md:140,153 -->

### 45. Riedel-Hornig depths for the in-slab depth model (depth model, decided 20 Nov)
- **Question.** Q-59: should the in-slab depth model read our catalogue, the Riedel-Hornig et al. (2026) depths inside Chile, or both?
- **Tried.** The depth model built with the three depth sets.
- **Result.** The 95 % zone reaches 0.439 of the Slab2 thickness with the catalogue, 0.472 with both, 0.475 with Riedel-Hornig (psha_chile8 had 0.4715). The catalogue shows the double seismic zone as two peaks at 0.12 and 0.30.
- **Decision.** The catalogue only; Riedel-Hornig for testing (D-IS-04). Pablo: "no tornado row. Our catalog will be used for depths. Riedel Hornig is only for testing or calibrating models. The inslab depth and the interface buffer." (`orchestration/archive/STATS_2.md`).
- **Where.** `orchestration/archive/STATS_2.md`, Report STATS_03, Decisions d; `trials/stats03/NOTES.md`, `trials/stats03/items.py`, `trials/stats03/figs/d_depthsets.png`, `trials/stats03/run-a/depth_cells_rh.csv`; check file `runs/stats/stats-04/depth_cells_rh.csv`.
<!-- src: trials/stats03/NOTES.md:18; orchestration/archive/STATS_2.md:145,158,180,198; docs/LEARNINGS.md:91; orchestration/DECISIONS.md:137 -->

### 46. Moment-constrained constructions A, B and C (moment budget, decided 23 Nov)
- **Question.** Q-11: how to build the interface rate model that uses the plate budget χ μ A v: A, catalogue rates scaled up to the budget (psha_chile6 practice); B, the corner magnitude raised until the line meets the budget (Rong et al. 2014, eq. 7), a and b from the catalogue; C, the rate at the floor kept and b solved for the budget?
- **Tried.** The three, per unit (margin and seven segments) and χ 0.7 / 0.8 / 0.9, tested against the catalogue with a likelihood ratio divided by the cluster factor φ (1.4–5.3 per unit).
- **Result.** A rejected everywhere (LR 200–800). C rejected on most segments (p < 0.05); on the margin p 0.13. B never rejected, but the segment corners rise 0.4–1.1 above the magnitude whose rupture fills the segment, and on seg1 a third of the resamples cannot reach χ 0.8 even with the list to Mw 10.5. Raising the corner alone gives earthquakes larger than the segment (Mw 9.8–10.1). B's margin corner 9.75.
- **Decision.** The moment-constrained model: B's catalogue rates and b, the corner capped at the larger of the fitted corner and the magnitude that fills the unit, the rest of the budget in a characteristic part on the cap (D-IF-01). Pablo first: "use B. keep going"; then: "Keep the catalogue rates below the largest events (B). Cap the corner at the magnitude whose rupture fills the unit. Where the cap binds, put the remaining budget into a characteristic bump at the cap magnitude (Youngs & Coppersmith 1985)." (`orchestration/archive/STATS_5.md`).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06, Done ("Constructions A, B, C") and Decisions; `runs/stats/stats-07/fits_geodetic.csv`, `runs/stats/stats-07/figs/geodetic_mfd_chi08.png`; `src/psha9/stats/geodetic.py`; `trials/stats06_geodetic/fig_item_b.py`, `trials/stats06_geodetic/item_b_margin_segments.png`.
<!-- src: orchestration/archive/STATS_5.md:55-59,80,159,181,190,197,198; docs/LEARNINGS.md:147; orchestration/DECISIONS.md:112-116 -->

### 47. A 0.5-wide characteristic box in the moment-constrained model (moment budget, decided 23 Nov)
- **Question.** Where the cap binds, should the rest of the budget go into a box 0.5 magnitude units wide below the cap, uniform in magnitude (after Youngs and Coppersmith 1985)?
- **Tried.** The box version, written as run `stats-08`, checked per unit and summed over the seven segments against Mw ≥ 8.5 since 1550.
- **Result.** Each segment alone passes or nearly passes, but summed the seven segments expect 18.1 events of Mw ≥ 8.5 since 1550 against 7.9 observed: 2.3 times the record, Poisson P(≤ 8) 0.007 (roughly 0.05 with a cluster factor of 2). With a Gaussian on the cap instead (σ 0.286, ± 2σ) the sum is 11.9 against 7.9 (P 0.16), and 40.1 against 32.0 at Mw ≥ 7.5 since 1830 (P 0.11). The cost: seg1's Mw ≥ 9 comes once per 889 yr with the Gaussian against 430 yr with the box (about 300 yr in cisternas_2005 p. 406, as the report reads it).
- **Decision.** The Gaussian on the cap (D-IF-01; `stats-09`, `stats-08` superseded). Pablo: "OK. we keep it."; on the recurrence: "RECURRENCE problem is okay honestly, likely to the short catalog compared to the process. Im just worried of moment overshoot." (`orchestration/archive/STATS_5.md`).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06 (the two Done items on the moment-constrained model per unit, with the box and with the Gaussian); `runs/stats/stats-08/fits_geodetic.csv`, `runs/stats/stats-09/figs/geodetic_H_mfd_chi08.png`; `trials/stats06_geodetic/fig_record.py`, `trials/stats06_geodetic/record_m85.png`.
<!-- src: orchestration/archive/STATS_5.md:60-62,77,83,84-86,101,106-108,182,200,202,215; docs/LEARNINGS.md:143 -->

### 48. The GEM hybrid as published (moment budget, decided 23 Nov)
- **Question.** Is GEM's interface recipe (pagani_etal_2021, as the report reads it) a better moment-constrained model: a GR from the declustered catalogue, a characteristic Gaussian carrying the whole budget, the higher rate winning in each bin, the list cut at Mchar + 0.5σ?
- **Tried.** The recipe on our eight interface units, nearest-neighbour declustered (as GEM) and full catalogue, χ 0.8.
- **Result.** Counts pass (seven segments summed, Mw ≥ 7.5 since 1830: 30 expected against 27 observed, P 0.31; Mw ≥ 8.5 since 1550: 11 against 8, P 0.24; the margin low, 19 against 27 and 5 against 8). But the hybrid releases only 0.39–0.55 of the budget on the segments (0.44 summed) and 0.58 on the margin, and its largest magnitude lies below events that happened (seg1 8.9 against 1960 Mw 9.5; margin 9.4 against 1960), so the likelihood is zero on five of eight units. "So the GEM counts pass because about half the budget is not released, not because of a better shape."
- **Decision.** Keep the GR moment and put only the remainder in the characteristic part, so the total equals the budget; GEM's Gaussian width (σ 0.286) adopted (D-IF-01). Pablo, asked whether to take GEM's Gaussian (σ 0.286, ± 2σ) instead of the box: "OK. we keep it." (`orchestration/archive/STATS_5.md`).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06 ("GEM hybrid on our units"); `trials/stats06_geodetic/gem.py`, `trials/stats06_geodetic/gem.csv`, `trials/stats06_geodetic/gem_mfd_chi08.png`, `trials/stats06_geodetic/gem_record.png`.
<!-- src: orchestration/archive/STATS_5.md:118-130,200; docs/LEARNINGS.md:146; orchestration/DECISIONS.md:115 -->

### 49. A time-dependent moment deficit (moment budget, decided 23 Nov)
- **Question.** Pablo's moment-deficit idea (rejected in psha_chile6 as a time-dependent branch, put back on the table in D-IF-01): does a renewal model on the accumulated deficit fit the great-event times better than Poisson?
- **Tried.** Deficit D(t) = χμAv (t − t0) − the moment released since t0; renewal of the characteristic event with Brownian passage time, α 0.3 / 0.5 / 0.7; retrospective log-likelihood of the great-event times against Poisson; 50-yr probabilities.
- **Result.** At χ 0.8, α 0.5: Δ ln L (renewal − Poisson) margin −16, seg2 −699, the other segments −1.2 to +1.4 with 0–1 great events after t0 each. Seg2: 1751 came 21 yr after 1730, both whole in seg2, so the deficit goes negative and 2010 happens on a negative deficit. Deficit before each great event over its moment: 0.09–1.5 (time-predictable recurrence would put it near 1). Limits: historical events are assigned whole to one segment, and great events below Mw 8.5 are complete only from 1830.
- **Decision.** No time-dependent branch; the model stays stationary. The characteristic part is "the moment-deficit idea of D-IF-01 in its referenced form" (D-IF-01; STATS_06 default g).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06 ("Time-dependent moment deficit"); `trials/stats06_geodetic/deficit.py`, `trials/stats06_geodetic/deficit.csv`, `trials/stats06_geodetic/deficit_test.csv`, `trials/stats06_geodetic/deficit_sawtooth.png`.
<!-- src: orchestration/archive/STATS_5.md:131-149,212; orchestration/archive/DECISIONS_full_2026-11-23.md:147 -->

### 50. The moment-constrained model on the declustered fit (moment budget, decided 23 Nov)
- **Question.** Q-56: should the moment-constrained model also be built on the nearest-neighbour declustered fit?
- **Tried.** The constructions on the declustered fit against the full fit (tapered, pad 0.2, edge–50 surface areas, cluster bootstrap).
- **Result.** On the declustered fit B needs larger corners (seg6 10.7; seg1 cannot be reached), and the characteristic part grows by the same amount. The margin's seismic moment rate is 0.34 of μAv declustered (pad 0) against 0.44 on the full catalogue. A declustered b moves the same moment into large events.
- **Decision.** Built on the full catalogue, since χ μ A v counts all slip (D-IF-01, D-STA-07).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06 ("Q-56 trial", Defaults e); `trials/stats06_geodetic/q56.py`, `trials/stats06_geodetic/q56.csv`.
<!-- src: orchestration/archive/STATS_5.md:154-156,211; docs/LEARNINGS.md:141; orchestration/DECISIONS.md:116 -->

### 51. The automatic 7.5 step at 1845 (completeness, decided 24 Nov)
- **Question.** On `cat-16` the automatic historical rule gives Mw 7.5 complete from 1845, not 1830. Should the table follow it?
- **Tried.** The rule and the two published checks on `cat-16` (backup `historical_checks.csv`).
- **Result.** 1845 would leave out 1833 (Mw 7.5) and 1835 (Mw 8.3); 1837 (Mw 8.6) stays by the 8.5 step. Hakimhashemi–Grünthal gives 1834 for 7.5, supporting 1830.
- **Decision.** 7.5 from 1830 kept, and D-STA-03 reworded so it does not claim the automatic rule gives 1830 on every catalogue (D-STA-03). Pablo on the flags of the method note: "As recommended" (`orchestration/METHODS.md`).
- **Where.** `docs/methods/STATS.md`, Completeness and flag 8; `orchestration/METHODS.md`, Report METHODS_01; `runs/stats/stats-06/historical_checks.csv`, `runs/stats/stats-06/figs/historical.png`.
<!-- src: docs/methods/STATS.md:15,145,203; orchestration/METHODS.md:82; orchestration/DECISIONS.md:96; orchestration/archive/STATS_6.md:389 -->

### 52. A bootstrap of single events for the fit uncertainty (uncertainty, decided 27 Nov)
- **Question.** Can the band of each fit come from resampling single events (psha_chile8's method until 17 Nov; USGS 2023 and NZ NSHM 2022 use it for b, as the report reads them)?
- **Tried.** Single events resampled, beside four other methods, on the units of `stats-06` (2 000 resamples) and on 1 800 synthetic clustered catalogues (ETAS-like, sized and tabled like seg1, the margin and the backarc).
- **Result.** It equals the Poisson covariance of the fit everywhere (within 0.04 in coverage). Too narrow where sequences dominate: seg1 b sd 0.054 against 0.107 with whole sequences, 95th / 5th at the branch magnitude 4.7 against 32; backarc 0.089 against 0.242, 4.9 against 122. On the most clustered quarter of the synthetic catalogues it covers the truth 0.08–0.80 of the time (nominal 0.90), against 0.84–0.96 (b) and 0.87–0.99 (rates) for whole sequences.
- **Decision.** Not one of the three methods of D-STA-08. Its equivalent, the Poisson covariance of the fit, survives as tornado rows (`poisson_p05`, `poisson_p95`, D-IF-16). Pablo had asked: "is it too crazy to bootstrap the whole catalog and get a,b uncertainty from that? did we already do that?" (`orchestration/archive/STATS_6.md`).
- **Where.** `orchestration/archive/STATS_6.md`, Report STATS_07 (Task 2 and the synthetic check); `trials/stats07_uncertainty/methods.py`, `trials/stats07_uncertainty/synth.py`, `trials/stats07_uncertainty/methods.csv`, `trials/stats07_uncertainty/synth_coverage.csv`, `trials/stats07_uncertainty/figs/synth_coverage.png`.
<!-- src: orchestration/archive/STATS_6.md:65,79-82,94,98,102,113,327,338; orchestration/DECISIONS.md:101,131 -->

### 53. The Poisson band of the declustered fit, put around the full fit (uncertainty, decided 27 Nov)
- **Question.** Is the ESHM20-style band (Poisson covariance on the declustered catalogue, where its premise holds) the right band for the full-catalogue fit? The first page for Pablo leaned to it.
- **Tried.** Method (d1) on every unit and on the synthetic catalogues.
- **Result.** Close to whole sequences for b (seg1 0.099 against 0.107; margin 0.025 both) but narrow for the counts: on the synthetic catalogues it covers N(≥ 5) only 0.09–0.26 on the margin- and seg1-like cases, 0.15–0.87 for the rates on the most clustered quarter. "(d1) measures the spread of the mainshock rate, not of the full rate: it is the best band for b and among the worst for the counts." Seg6 widens from 8.6 to 13 at the branch magnitude.
- **Decision.** Dropped; whole sequences stay the reference (D-STA-08). The report's view "changed" after the synthetic check.
- **Where.** `orchestration/archive/STATS_6.md`, Report STATS_07 (page, Task 2, "My view after the check"); `trials/stats07_uncertainty/methods.py`, `trials/stats07_uncertainty/synth.py`, `trials/stats07_uncertainty/figs/interface.png`.
<!-- src: orchestration/archive/STATS_6.md:68,73,81,82,87,106-109,113,115,119 -->

### 54. Whole calendar-year blocks resampled (uncertainty, decided 27 Nov)
- **Question.** Pablo's concern: whole sequences need the nearest-neighbour links. Can resampling whole years, or blocks of 5 years, within each completeness epoch give both b and the count spread without links?
- **Tried.** Circular block bootstrap with 1-yr and 5-yr blocks on every unit; then the same blocks on the 1 800 synthetic catalogues (500 resamples).
- **Result.** On the real units the blocks reproduce whole sequences except on seg1 (14 against 32 at the branch magnitude). On the synthetic catalogues they undercover where it matters: at the branch magnitude 0.69–0.79 on seg1-like and 0.81–0.85 on margin-like catalogues, against 0.87–0.93 for whole sequences; sequences longer than a block are cut. 5 yr is not better than 1 yr. The block length is a free choice (seg5 6.1 → 9.9, arc 14 → 8.1).
- **Decision.** Pablo first decided "Year blocks"; after the check he replaced them: "We tornado this whole stuff. We use the three methods, the whole sequence you proposed, the negative binomial with 2yrs, and the traditional poisson a,b covariance estimate." (`orchestration/archive/STATS_6.md`; D-STA-08).
- **Where.** `orchestration/archive/STATS_6.md`, Report STATS_07 ("Year blocks resampled", "Synthetic check of the year blocks"); `trials/stats07_uncertainty/year_blocks.py`, `trials/stats07_uncertainty/synth_years.py`, `trials/stats07_uncertainty/years.csv`, `trials/stats07_uncertainty/synth_years.csv`, `trials/stats07_uncertainty/figs/synth_years.png`.
<!-- src: orchestration/archive/STATS_6.md:173-190,196-204,333,334,338 -->

### 55. Negative binomial with the cluster dispersion, and with 1-yr or 5-yr windows (uncertainty, decided 27 Nov)
- **Question.** Should the rate band be the Poisson band widened by an overdispersion factor (negative binomial, kagan_2010 eq. 32 as the report reads it), with the factor taken from the nearest-neighbour clusters, or from counts in 1-yr or 5-yr windows?
- **Tried.** (c2), the cluster dispersion φ; the window form with 1-yr and 5-yr windows; an Omori–Utsu fit of the ten sequences of Mw ≥ 7.7 since 1964 to choose the window.
- **Result.** Widening the count alone fixes N(≥ 5) and N(≥ 7), not b: with the cluster dispersion the band holds the true b in 0.51–0.79 of the clustered margin- and seg1-like catalogues, and the truth at the branch magnitude in 0.72–0.83 (seg1-like). The window factor depends on the window: margin 55 at 1 yr, 87 at 5 yr; backarc 12 at 1 yr, 1.5 at 5 yr (two 5-yr windows in its 1976–1990 period). 90 % of every sequence's aftershocks above the background come within 1.3 yr (fitted together), 1.7 yr for Maule alone, so 1-yr windows split sequences.
- **Decision.** The cluster form is dropped, since it needs the links (Pablo: "The issue is that we are declustering!", `orchestration/archive/STATS_6.md`). The window form is kept with 2-yr windows as a tornado row (`nb_p05`, `nb_p95`; D-STA-08, D-IF-16): seg1's branches 7.30 times apart against 36.1 with whole sequences (`stats-10`).
- **Where.** `orchestration/archive/STATS_6.md`, Report STATS_07 ("Negative binomial from counts", "A reviewer's view", "How long a sequence lasts"); `trials/stats07_uncertainty/nb_window.py`, `trials/stats07_uncertainty/omori.py`, `trials/stats07_uncertainty/widths.py`, `trials/stats07_uncertainty/nb.csv`, `trials/stats07_uncertainty/omori.csv`, `trials/stats07_uncertainty/figs/omori.png`, `trials/stats07_uncertainty/figs/widths.png`.
<!-- src: orchestration/archive/STATS_6.md:149,155,162,218,219,223,231,241,264,267,279,331,338; orchestration/DECISIONS.md:101 -->

### 56. The upper cut of the characteristic Gaussian at + 2σ (moment budget, decided 30 Nov)
- **Question.** In the moment-constrained model the Gaussian on the cap ran to + 2σ (σ 0.286, so + 0.57). Should it be cut lower?
- **Tried.** The lists rebuilt with the Gaussian cut at cap + 0.5σ (GEM's cut, as IF reads pagani_etal_2021), its rate recomputed so the moment equals the budget; the record check of both versions, margin and segments summed.
- **Result.** With + 2σ the margin and seg1 lists reach Mw 10.0, above what their surfaces hold, and 17–35 % of the margin's moment sits there; "No published model read puts a characteristic earthquake more than about 0.25 above its centre (GEM + 0.5 σ; UCERF2 + 0.24; NSHMP 2002 + 0.15)". The + 2σ lists fit the record no worse: margin, Mw ≥ 7.5 since 1830, 27.0 / 31.8 (P 0.19) against 27.4 / 31.8 (P 0.21) with + 0.5σ; segments summed 39.8 / 32.0 (P 0.12) against 46.7 / 32.0 (P 0.015).
- **Decision.** Cut at cap + 0.5σ; the segments' excess at Mw ≥ 7.5 stated as a limitation (D-IF-13). The + 2σ lists survive as tornado row `h_upper_2s` (D-IF-16). Pablo: "I want our treatment to be solid scientifically ... im trusting with you on this one, even if we tornado the differences"; on the excess: "a, keep it as a limitation." (`orchestration/IF.md`).
- **Where.** `orchestration/IF.md`, Brief and Report IF_02; `runs/interface/if-04/tables/record.csv`, `runs/interface/if-04/tables/upper_end.csv`, `runs/interface/if-04/figs/mfds.png`. No trial folder (built in `src/psha9/interface/mfd.py`).
<!-- src: orchestration/IF.md:119,141,145,151,152,154,155,189,190; orchestration/DECISIONS.md:128,131 -->

### 57. The fit-uncertainty method as a branch of the tree (uncertainty, decided 30 Nov)
- **Question.** The tornado put the interface (a, b) uncertainty level at 27.1 % (Valdivia; 14 sites ≥ 10 %), so the 10 % rule (D-LT-01) asked for a branch over the three methods. Should it be one?
- **Tried.** The three sets of (a, b) branches as hazard rows at 21 sites (`haz-02`).
- **Result.** The 27 % is the width of the percentiles, because the rows are measured against the maximum-likelihood fit. Against the matching (a, b) row, the negative binomial moves the 5th and 95th by at most 1.5 %, the Poisson covariance by at most 4.2 %.
- **Decision.** Fixed at whole sequences (D-LT-08); the other two methods stay as tornado rows (`nb_p05`, `nb_p95`, `poisson_p05`, `poisson_p95`; D-IF-16). Pablo: "Keep it fixed to whole sequence, and store the figure against the other methods! This will work to justify what the heck we were doing with that interval capturing in the supp material..." (`orchestration/HAZ.md`).
- **Where.** `orchestration/HAZ.md`, Report HAZ_01 (verdict table, Questions 2, Decisions Q2a); `runs/hazard/haz-02/figs/ab_uncertainty.png`, `runs/hazard/haz-02/tables/tornado.csv`; `runs/stats/stats-10/figs/uncertainty_widths.png`.
<!-- src: orchestration/HAZ.md:60,111,156; orchestration/DECISIONS.md:122,131,191 -->

### 117. The Kagan–Jackson plate budget as the budget (moment budget, decided 23 Nov)
- **Question.** Should the interface budget be the one of Kagan and Jackson (2013) instead of χ μ A v on our surface? The brief of STATS_06 named it "a reference point (via Rong et al.)".
- **Tried.** Their budget as the report reads it through rong_2014 (p. 2363: χ 0.85, μ 30 GPa, W 100 km), on the margin's length (3 620 km), against ours at χ 0.8 (W = A / L = 149 km). The paper of Kagan and Jackson was not read.
- **Result.** It is 0.71 of ours; it equals about χ 0.57 on our area. Our margin seismic fit releases 0.98 of it, so with that budget the moment-constrained model would be almost the seismic fit.
- **Decision.** A reference point only; the budget stays χ μ A v on the edge–50 km surface (D-IF-02). Session default (the brief delegated the budget's settings); no words of Pablo.
- **Where.** `orchestration/archive/STATS_5.md`, Brief STATS_06 item c and Report STATS_06, Defaults. No trial folder (arithmetic in the report).
<!-- src: orchestration/archive/STATS_5.md:27,209; docs/review/AUDIT_after_result.csv:STATS_b-13 -->

### 118. A segment limit at 23° S, and the northern end at the Arica elbow (segments, trials of 20 Nov)
- **Question.** Asked by Pablo after the report of STATS_01: move the 26° S limit to 23° S ("It is only a trial, dont wanna change the segments unless it has its merits"), and end the interface at the Arica elbow ("I believe seting the bend is more realistical right? even if we lose historical events").
- **Tried.** The fits of `stats-01` with only the limit moved; then the northern end at 18.5° S (the largest change of the coast's strike, the session's pick), in both combinations.
- **Result.** With 26° S the segment 32–26° S fails the Mw ≥ 7 check (17.1 fitted, 9.8 observed). With 23° S every segment passes, but the mismatch "is moved, not removed": the northern segment has 13.4 observed against 8.0 fitted at Mw ≥ 7 (3.2 against 1.6 at Mw ≥ 8), inside the band because it holds fewer events, and its N(≥ 7) interval widens from a factor 2.6 to 3.7. b does not differ between the two segments with either limit. "On the fits alone the two limits are a draw." With the elbow nine events of Mw ≥ 7 leave the fits (1513, 1604 and Arica 1868 among them), Mmax of the northern segment goes 9.2 → 9.1, and with 23° S and the elbow together the northern segment holds 242 events (b 1.00 ± 0.08, N(≥ 7) uncertain by a factor 8); no interface source would be left north of Arica.
- **Decision.** Trials only. The seven segments of 21 Nov (limits at 23.3 and 19.1° S added, 32–26° S split at 29.9° S) came from CAT_03 and DATA_03; the model ends at 15.5° S (D-DAT-01); the segments are the record since 5 Dec (D-IF-03).
- **Where.** `orchestration/archive/STATS_1.md`, Addendum and Addendum 2; `trials/segments_23/seg23.py`, `bend.py`, `seg23.csv`, `bend.csv`, `bend_lost.csv`, `seg23.png`, `bend.png`; `docs/methods/SEGMENTATION.md`.
<!-- src: orchestration/archive/STATS_1.md:125-157; orchestration/archive/STATS_3.md:13,53 (as docs/review/AUDIT_after_result.csv:STATS_a-10 reads them) -->

### 119. Merging neighbouring segments under the moment-constrained model (segments, decided 23 Nov)
- **Question.** Does fitting pairs of neighbouring segments as one unit remove the excess of great events that the moment-constrained model gives on the seven segments?
- **Tried.** Each pair of neighbours as one unit (weights added; completeness the later year of the two; area the sum), under the seismic fit and the moment-constrained model with the 0.5-wide box (#47).
- **Result.** Expected Mw ≥ 8.5 since 1550 at χ 0.8, against 7.9 observed: seven segments 18.1; one pair merged 14.7 (seg7 + seg6) to 18.9 (seg4 + seg3); every other pair merged 14.0 and 15.0; the margin 6.5. "Merging lowers the overshoot only a little": the moment is never overshot, the same moment in smaller ruptures needs more events.
- **Decision.** Pablo: "Ok, keep the previous segments." (`orchestration/archive/STATS_5.md`). The Gaussian then replaced the box (#47), and on 5 Dec the segments left the model (#58).
- **Where.** `orchestration/archive/STATS_5.md`, Report STATS_06 ("Merged neighbours"); `trials/stats06_geodetic/merge.py`, `merge.csv`, `merge_geometry.csv`.
<!-- src: orchestration/archive/STATS_5.md:109-117,201 -->


## Interface

### 58. Segmenting the interface: seven segments, two units, six master units, every partition (interface, decided 5 Dec)
- **Question.** Does a margin cut into segments, each with its own rate, describe the record of large events better than one margin? Is it worth the hazard it moves?
- **Tried.** 17 models.
  - Seven segments with own fits (the tree until 5 Dec): with the margin's or a shared b, from Mw 5.5 or 6.0, on four declustered catalogues.
  - All 64 segmentations of the six limits.
  - Two units: Valdivia, and 37–15.5° S.
  - Six master units, limits 19.1, 23.3, 25.5, 29.9, 37° S: with the margin's law; with own fits on the margin's completeness table; with own automatic completeness tables.
  - The full margin, seismic and moment-constrained.
  - Each was judged by expected against observed Mw ≥ 7, 7.5, 8 and 8.5 inside the completeness windows, and by five likelihood scores against the seven segments (two of them fitted before 1990).
- **Result.**
  - **Seven segments:** their own fits expect 0.66–2.32 times their Mw ≥ 7 record (Illapel 8.8 against 3.8), rank 62 of 64. The segment geometry moves the hazard by −26 to +28 %.
  - **Every partition:** the best is one limit at 37° S (+4.5), then the full margin (+3.5), with the seven segments at 0. The fewer the rate units, the better the record is described.
  - **Six master units with own fits:** 24 of 24 checks inside, 0.61–1.41 of the record, score +1.6, within 4 % of the old tree at 12 of 15 coastal sites.
  - **Their automatic tables:** the rule returns 1500, the start of its search, for Mw ≥ 7.5 in five units. Not usable.
  - **Six master units with the margin's law:** the line misses their Mw 5–6.5 events by × 0.35 to × 2.
- **Decision.**
  - The full margin alone (D-IF-03, replacing full margin / seven segments 0.5 / 0.5 of 1 Dec), an exception to D-LT-01.
  - The six master units with own fits are the tornado row `master_own` and the alternative for the co-authors. Since `stats-13` they are units of the STATS run (`master1`–`master6`).
  - Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado"; "... either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken" (DECISIONS.md, D-IF-03).
- **Where.**
  - `docs/methods/INTERFACE_SEGMENTATION.md`: section 3 (the 17 models), section 4 (eleven reasons), section 13 (tree and tornado).
  - `orchestration/IF.md`, Reports IF_06 to IF_08 and IF_12 (the table of everything tried).
  - `trials/interface_audit/audit.py`, `segmentations.py`, `segmentations.csv`, `audit.png`.
  - `trials/master_segments/master.py`, `ownfits.py`, `own_units.csv`, `own.png`, `geometry.png`.
<!-- src: docs/methods/INTERFACE_SEGMENTATION.md:29-49; orchestration/DECISIONS.md D-IF-03, D-IF-16; orchestration/IF.md Reports IF_06-IF_08, IF_12 -->

### 59. One rule for the rate of a segment (interface, 30 Nov to 5 Dec)
- **Question.** If segments are kept, can one rule give each segment a rate that matches its own record?
- **Tried.**
  - The margin's rate shared by area.
  - Own fit below Mw 7, the area rule above.
  - Each rate fitted on its own Mw ≥ 7 events.
  - b own, shared, or the margin's (D-IF-09).
  - seg3–seg5 merged into one unit (30 Nov, "just as a learning").
  - Fits from Mw 5.5 or 6.0.
  - Declustered catalogues.
- **Result.**
  - **Area sharing:** outside the band at Mw 5–6.9 in three segments (Valdivia 497 expected against 172 observed).
  - **Switch at Mw 7:** the frequency–magnitude curve steps at Mw 7.0 by × 0.38 to × 1.99.
  - **Own Mw ≥ 7 fits:** over-fit (+4.4 in sample, +1.8 when fitted before 1990).
  - **b per segment:** moves the hazard by −27 to +31 %.
  - **Fit floor:** the fits move with it; Illapel's N(≥ 7) falls 28 % from Mw 5.5–6.0.
  - **Declustering:** Illapel stays at 1.8–2.2 times its record.
- **Decision.**
  - No segment rule; superseded with the segments (D-IF-15, D-IF-09).
  - Pablo: "está terrible, la data no está colaborando"; "Es horrible tu corte a la magnitud 7" (INTERFACE_SEGMENTATION.md, section 3; DECISIONS.md, D-IF-15).
- **Where.**
  - `orchestration/IF.md`, Reports IF_04 to IF_06.
  - `docs/methods/INTERFACE_SEGMENTATION.md`, section 3, rows 2–7.
  - `trials/segment_rule/rules.py`, `mfd_panels.png`, `segment_rule.png`.
  - `trials/seg_fits/segfits.py`.
  - `trials/if_merge_seg345/merge.py`, `merge.png`.
  - `trials/interface_audit/floors.py`.
<!-- src: docs/methods/INTERFACE_SEGMENTATION.md:31-38; orchestration/DECISIONS.md D-IF-09, D-IF-15; trials docstrings -->

### 60. A moment budget inside segments (interface, decided 30 Nov, 3 and 5 Dec)
- **Question.** Can the moment-constrained model work inside segments? That model is the catalogue's line plus the leftover plate budget as a characteristic earthquake.
- **Tried.**
  - The seven segments at coupling 0.8 (`if-04`).
  - The six master units at 0.8, at 0.7, and with the leftover budget put whole into ruptures of the full unit.
  - The other budget constructions of STATS on the units: rate scaled, corner raised, b lowered.
- **Result.**
  - **Seven segments, summed:** Mw ≥ 7.5, 46.7 expected against 32.0 observed (P 0.015); Mw ≥ 8, 26.3 against 14.1. The excess is from 32–23.3° S (24.7 against 10.5). Map maximum 1.69 g at 30.6° S.
  - **Six master units at 0.8:** Mw ≥ 8, 23.2 against 14.1, outside the band by 0.4 events. For the same budget the margin's list gives 11.9.
  - **Variants that pass:** at 0.7 (20.7) and with whole-unit ruptures (16.4) every check is inside, but only through wide bands, and both variants were chosen after seeing the record.
  - **The coupling each unit's Mw ≥ 8 record asks for**, south to north: 0.75, 0.75, 0.23, 0.26, 0.41, 0.67. So the misfit sits at 29.9–19.1° S.
  - Raising the corner passes only by letting a unit hold magnitudes above what its surface holds.
- **Decision.**
  - No moment-constrained rates inside segments (D-IF-14, 3 Dec).
  - The master-unit variants: Pablo, 5 Dec: "No" (IF.md, Report IF_09).
  - On 32–23.3° S the budget at coupling 0.8 does not fit into segment-sized ruptures. It is stated as a limitation (D-IF-13; Pablo, 30 Nov: "keep it as a limitation").
- **Where.**
  - `orchestration/IF.md`, Reports IF_04 and IF_09 (section 6).
  - `docs/methods/INTERFACE_SEGMENTATION.md`, sections 4.5–4.7.
  - `trials/master_segments/geofits.py`, `geo_limits.py`, `geo_units.csv`, `geo_chi_scan.csv`, `fmd_geo.png`.
<!-- src: orchestration/DECISIONS.md D-IF-13, D-IF-14; orchestration/IF.md:1356, 1433-1450; docs/methods/INTERFACE_SEGMENTATION.md:40-45 -->

### 61. The coupling of the Antarctic plane, and a seismic fit for it (interface, decided 5 Dec)
- **Question.** The Antarctic plane takes its rates from a moment budget alone, at coupling 0.5. Which coupling does the catalogue allow? Should the plane get a seismic fit instead?
- **Tried.**
  - The coupling implied by each magnitude and first year.
  - When the catalogue is complete at Mw 6 (the ISC-GEM cut-offs).
  - Three sets of events: the class, everything south of 46.2° S, and the box from 45.5° S.
- **Result.**
  - **At 0.5:** the list expects 19.9 events of Mw ≥ 6 since 1964 against 1 observed (8 Nov 2024, Mw 6.3).
  - **Completeness:** the catalogue is complete at Mw 6 from 1960. For 0.5 to hold it would have to be complete only since 2012.
  - **What the record gives:** 0.05–0.06 from Mw ≥ 5 and 5.5; 0.03 from Mw ≥ 6 since 1964; 0.09 since 1960.
  - **Pablo's rule:** one Mw ≥ 6 event on the 5 % tail gives 0.12.
  - **On the new class:** on the plane class of D-CLS-14 and `stats-13`, the same rule gives 0.072 (to be recomputed by IF).
- **Decision.**
  - The coupling by Pablo's rule; no seismic fit (D-IF-10).
  - Pablo, 5 Dec: "I want the coupling for which 1 event Mw>6.0 is within the 95% tail"; "Keep the reasonable geodetic" (DECISIONS.md, D-IF-10).
  - My recommendation of 0.05 was dropped: "nono" (IF.md, Report IF_11).
- **Where.**
  - `docs/methods/INTERFACE_SEGMENTATION.md`, section 12.
  - `orchestration/IF.md`, Report IF_11.
  - `orchestration/STATS.md`, Report STATS_09 (the new rows).
  - `trials/interface_audit/antarctic_chi.py`, `antarctic_chi.csv`, `antarctic_periods.csv`.
<!-- src: orchestration/IF.md:1556-1557, 1623; orchestration/DECISIONS.md D-IF-10; docs/methods/INTERFACE_SEGMENTATION.md:211-254 -->

### 62. Leonard (2014) as the interface scaling relation (interface hazard, decided 3 Dec)
- **Question.** The CSN sizes its interface ruptures with Leonard (2014). Pablo: "I'm thinking of either removing the moment-constrained rates, and removing Leonard 2014 (is this really for subduction interface?)" (HAZ.md:902). Should we use it?
- **Tried.** Leonard was never in our tree. In the CSN comparison it was swapped into our interface (`trials/interface_bridge/`); it was drawn against the Chilean ruptures in `trials/scaling_chile/scaling.py` (no σ, so no misfit score). The paper was read by the HAZ session (`refs/leonard_2014.pdf`).
- **Result.** As HAZ reports the paper: the relations are for four fault types, interplate and stable-continental, dip-slip and strike-slip, and "interplate" is set against stable-continental faults, not the subduction interface (leonard_2014 p. 2953). It gives 0.77–0.81 × Strasser's interface area at Mw 8.5–9; on the CSN's interface it lowers the hazard by 5–9 % against Strasser; on ours, Leonard alone would lower the interface by 7 % in every region.
- **Decision.** Not used on the interface (D-IF-05); it stays the crustal fault relation (D-CR-10, D-MF-03).
- **Where.** `orchestration/HAZ.md`, Questions for Pablo Q7 (first and last bullets), and "The interface against the CSN model, factor by factor"; `docs/methods/CSN_COMPARISON.md`, section 3; `trials/scaling_chile/scaling.py`.
<!-- src: orchestration/HAZ.md:507, 902-903, 949; orchestration/DECISIONS.md:120; docs/methods/CSN_COMPARISON.md:38; docs/LEARNINGS.md:181 -->

### 63. Thingbaijam et al. (2017) rupture scaling on the interface (interface hazard, decided 3 Dec)
- **Question.** The interface tree had three rupture-scaling relations at 1/3 each (Strasser 2010, Thingbaijam 2017, Allen–Hayes 2017). Do they all fit Chilean megathrust ruptures?
- **Tried.** Rupture areas measured with Allen and Hayes's trimming: first eight models (five USGS finite-fault models and three published slip grids), then 24 slip models of seven ruptures (16 more from SRCMOD and Caltech), each event the median over its papers. Misfit z = (log observed area − the relation's log area) / its σ.
- **Result.** USGS set, mean z: Strasser +0.01, Allen–Hayes +0.15, Thingbaijam −1.03 (observed areas 0.70 × Thingbaijam's); events beyond 1 σ: 0–1, 0 and 4 of 8. Independent models: Strasser −0.10, Allen–Hayes +0.10, Thingbaijam −1.27; Thingbaijam overstates every rupture from Mw 8.1 up (Iquique −2.1, Illapel −1.8, Maule −1.3, Valdivia −3.8 / −1.9 σ). Final figure over seven events: Strasser −0.05 σ, Allen–Hayes +0.13 σ, Thingbaijam −1.15 σ. Caveat stated: Thingbaijam's dimensions are defined otherwise, which may account for part of its offset. In hazard: Thingbaijam alone +6 to +8 % at the coastal sites; without it −3 to −4.5 % (Fray Jorge coast 1.40 → 1.35 g).
- **Decision.** Strasser and Allen–Hayes at 0.5 / 0.5; Thingbaijam out of the tree (D-IF-05). Pablo: "Ok. Keep str and ah, and remove thing." (HAZ.md:1002). It survives as the tornado row `msr_thingbaijam` (D-IF-16).
- **Where.** `orchestration/HAZ.md`, Questions for Pablo Q8; `docs/methods/CSN_COMPARISON.md`, section 2; `trials/scaling_chile/scaling.py`, `scaling.csv`, `models.csv`, `scaling.png`, `scaling_independent.png`; `figures/interface/if_scaling.py` → `figures/supplement/59_if_scaling.png`; `data/raw/slip_models/`; `trials/interface_bridge/tree_options.csv`.
<!-- src: orchestration/HAZ.md:952, 961, 974-979, 985, 998-1002; orchestration/DECISIONS.md:120, 131; docs/methods/CSN_COMPARISON.md:21; docs/LEARNINGS.md:181 -->

### 64. One interface scaling relation only, Allen–Hayes alone (interface hazard, decided 3 Dec)
- **Question.** Pablo: "If we remove strasser too?" (HAZ.md:980). Can the Chilean ruptures pick one relation?
- **Tried.** The same rupture-area test; the hazard of Allen–Hayes alone on the pruned interface tree (`trials/interface_bridge/tree_scaling.csv`).
- **Result.** The data do not separate the two. USGS set: Strasser +0.01 σ (7 of 8 within ±0.6 σ; only 1960 beyond 1 σ, −1.36 σ, and −0.41 σ at the model's own Mw 9.2), Allen–Hayes +0.15 σ. On the three independent grids, Strasser −0.09, +0.01, −1.36 / −0.41 σ and Allen–Hayes −0.32, +0.11, −0.08 σ. Five of the eight are USGS models, Allen and Hayes's own data and convention, so the test favours them partly by construction. Allen–Hayes alone against the two: −0.7 to −3.8 % more (Fray Jorge coast 1.28 → 1.23 g).
- **Decision.** Both kept at 0.5 / 0.5 (D-IF-05); `msr_strasser` and `msr_allenhayes` are tornado rows (D-IF-16).
- **Where.** `orchestration/HAZ.md`, Questions for Pablo Q8; `trials/interface_bridge/tree_scaling.csv`; `trials/scaling_chile/scaling.csv`.
<!-- src: orchestration/HAZ.md:980-983, 999; orchestration/DECISIONS.md:120, 131 -->

### 115. Three more rules for the rate of a segment: GEM's join, sharing by seismicity, partial pooling (interface, 4–5 Dec)
Added on 12 Dec (METHODS_03) from REVIEW_AUDIT, section D. It completes entry 59.
- **Question.** With the seven segments kept, can another rule give each segment a rate that matches its own record of large events?
- **Tried.**
  - GEM's join on the segments: in every bin the larger of the segment's own rate and the margin's rate shared by area (pagani_etal_2021 p. 230).
  - The margin's rate shared by seismicity (declustered events of Mw ≥ 5.1 since 1964).
  - Partial pooling: each segment's rate density at Mw 5.0–6.9 pulled toward the mean of the seven (random effects, τ 0.37).
- **Result.**
  - **GEM's join:** no change from Huasco to Valparaíso (on 37–29.9° S the own rate is the larger one in every bin); +10 % at Valdivia and Puerto Montt.
  - **Sharing by seismicity:** −1.9 in log-likelihood on the Mw ≥ 7 record against the own fits; Fray Jorge coast −2 %, Valdivia and Puerto Montt −11 to −13 %.
  - **Partial pooling:** it goes halfway. Expected over observed Mw ≥ 7, segments numbered from the south: seg3 (Illapel) 2.30 → 1.53, seg1 0.80 → 1.36, seg2 1.17 → 0.85, seg4 stays at 1.57. Not run in hazard.
- **Decision.**
  - None taken. In the audit of 5 Dec each is listed as a rule that "does no harm and solves nothing".
  - Superseded with the segments (D-IF-15, D-IF-03).
  - No words of Pablo on these three. D-IF-15 names "GEM's join, pooling" among the rules he rejected, but the quotes there are about the switch at Mw 7 and the area rule (entry 59).
- **Where.**
  - `orchestration/IF.md`, lines 468–471 (pooling) and 756–758 (the three in the table of what fails).
  - The audit did not find where the first two were computed; not searched further here.
<!-- src: docs/review/AUDIT_after_result.csv rows IF_a-27, IF_a-30, IF_b-19, IF_b-20, IF_b-21 (numbers copied from the audit table, not re-read in IF.md); orchestration/DECISIONS.md D-IF-15 -->


## In-slab

### 65. In-slab kernel n set by a floor of 5 neighbours (in-slab, decided 27 Nov)
- **Question.** Q-57: does the number of neighbours n of the adaptive kernel hold on other training and test splits, without the floor n ≥ 5?
- **Tried.** The S-test calibration on four splits (after 2000, 2005, 2010, 2015), on the nearest-neighbour and the Gardner–Knopoff patterns; the fields at n 3, 4 and 5.
- **Result.** With the floor, the first maximum is n = 5 for every sub-class; without it, n = 3 (nest 1). The family maximum is n = 3 in 3 of 4 splits (nearest neighbour; 4 in 2010) and in 4 of 4 (Gardner–Knopoff). n 3 against n 5 changes cell rates by 0.77–1.17 (5–95 %) and the rates within 100 km of the cities by ≤ 3 %. Learning: "a floor of 5 decided n, not the data."
- **Decision.** n = 3 for every sub-class (`is-02`; later replaced by n 7, power 2.0, see the 5 Dec entry; D-IS-01). Pablo: "ok, lets do n=3." (`orchestration/IS.md`). The n = 5 build `is-01` is superseded.
- **Where.** `orchestration/IS.md`, Report IS_01, "Done" and "Decisions with Pablo"; `trials/inslab_q57/q57.py`, `q57_fields.py`, `q57_splits.png`, `q57_fields.png`, `q57_n.csv`; `runs/inslab/is-01/tables/calibration.csv`.
<!-- src: orchestration/IS.md:42,62,85; orchestration/DECISIONS_history.md:49 -->

### 66. Historical events left out of the in-slab pattern (in-slab, decided 27 Nov)
- **Question.** Q-58: do events before 1964 (complete only by the historical steps) let one large old event dominate a city's rate? Should the pattern windows start in 1905 only?
- **Tried.** The reference pattern with and without the events before 1964; the share of the largest single event in the in-slab N(≥ 5) within 100 km of each city. Also the calibration and fields with every window from 1905 (7.0 from 1905 in place of 7.5 from 1830 and 8.5 from 1550).
- **Result.** The largest single event takes at most 16 % (Pucón; Concepción 10 %, against 79 % in psha_chile6); the cities north of Concepción at most 5 %. Without the events before 1964 the city rates change by ≤ 9 % (Puerto Montt). Windows from 1905 change the fields by < 0.3 %. Each event counts as one per year of its completeness window, so a large old event weighs little in the map.
- **Decision.** The historical events stay, with the full completeness table (D-IS-03). Pablo: "Keep them" (`orchestration/IS.md`).
- **Where.** `orchestration/IS.md`, Report IS_01, "Decisions with Pablo"; `trials/inslab_q58/q58.py`, `q58_pattern.png`, `q58_cities.csv`; `trials/inslab_q57/q57_1905.py`, `q57_1905_fields.png`, `q57_1905_fields_summary.csv`.
<!-- src: orchestration/IS.md:62,64,86; orchestration/DECISIONS.md:136; docs/LEARNINGS.md:103 -->

### 67. Window-declustered spatial patterns for the in-slab (in-slab, decided 1 Dec)
- **Question.** Should the in-slab pattern also come from Gardner–Knopoff, Grünthal and Uhrhammer declustering, as branches beside nearest neighbour? In the tornado they moved Calama by −13.7 %, −17.5 % and −5.0 %, and Pablo first said "Branch, both" (`orchestration/HAZ.md`).
- **Tried.** The four patterns built from the events before each of nine test windows and scored on the events inside (full catalogue, Mw ≥ 5.0 and ≥ 4.5); later the same on Mw ≥ 6 targets (IS_05).
- **Result.** Gain per event against nearest neighbour, five-year windows pooled: Gardner–Knopoff −0.085 (−0.112, −0.059), Grünthal −0.137 (−0.168, −0.106), Uhrhammer −0.017 (−0.027, −0.007); a uniform map −0.831. On intermediate events the windows lose in 7 to 9 of 9 windows; on shallow events nothing separates them. Near Calama they lose 0.33, 0.47 and 0.08: they remove a persistent intermediate-depth cluster as aftershocks. On Mw ≥ 6 targets nearest neighbour still leads (Gardner–Knopoff −0.065 prospective, −0.119 leave one out; Grünthal −0.088 / −0.137; Uhrhammer −0.013 / −0.016).
- **Decision.** Nearest neighbour alone; the three window patterns are tornado rows (D-STA-13). No verbatim words of Pablo for the in-slab choice in the sources ("Pablo, 1 Dec, after the test of IS_02").
- **Where.** `orchestration/IS.md`, Report IS_02; `trials/inslab_pattern_test/test.py`, `figs.py`, `table.csv`, `calama.csv`, `gain_windows.png`; `runs/hazard/haz-02/figs/pattern.png`.
<!-- src: orchestration/IS.md:140,177,194-197,519; orchestration/DECISIONS.md:106,192; orchestration/HAZ.md:70,113 -->

### 68. One-layer depth model and the other small in-slab levels (in-slab, decided 1 Dec)
- **Question.** Should the in-slab depth layout (one layer at the median against three slices; lower zone limit 0.65 of the thickness), the Allen–Hayes scaling, the Mmax pad, the truncated shape, the NonLinLoc catalogue or the fit-uncertainty method be branches? The one-layer files were psha_chile8's model.
- **Tried.** Each as a tornado row (is-03, haz-02).
- **Result.** At PGA 475 yr each moved the total by ≤ 3.4 % at every one of the 21 sites; no site reached 10 %. In psha_chile8 the depth layout moved the hazard ≤ 3.7 %.
- **Decision.** Fixed at the reference (three slices, zone to the STATS fraction, Strasser); the rows stay (D-LT-01, D-LT-08, D-IS-05).
- **Where.** `orchestration/HAZ.md`, Report HAZ_01, verdict table; `runs/hazard/haz-02/tables/verdicts.csv`; `runs/inslab/is-05/nrml/tornado.json`.
<!-- src: orchestration/HAZ.md:72; orchestration/DECISIONS.md:138,192; orchestration/DECISIONS_history.md:50; docs/methods/STATS.md:170 -->

### 69. The kernel n 3, power 1.5, floor 5 km (in-slab, decided 5 Dec)
- **Question.** n = 3 was chosen on Mw ≥ 5 targets. Is it the right kernel for forecasting the large in-slab events that drive the hazard?
- **Tried.** Calibration on large targets: prospective splits (learning from 1964 to T = 2000, 2005, 2010, 2015) and leave one out; targets Mw ≥ 5.5, 6, 6.5; n 1–200 and powers 1.5, 2.0, 2.5 (then 3.0, 3.5), floor 2.5 km. Then the n–power surface on pooled events, learning 1964–2010, Mw ≥ 6 targets: n 1–300, power 1.05–30 and a Gaussian kernel.
- **Result.** The surface has one maximum, power 2.0, n 7, information gain 0.799 nats; power 1.5 at n 3 gives 0.784, the Gaussian at n 7 0.784; every power's best is inside the 95 % interval of the maximum. n 3 at power 1.5 is best or inside the interval of the best n in 45 of 45 panels, and 0.005–0.12 per target below the best (at or outside the interval only at Mw ≥ 5.5). So the data do not reject the old kernel strongly; the new one was chosen at the peak. Effect of n 7, power 2: in-slab rate within 50 km of the coastal sites +0–6 %; cell ratio median 0.97 (0.63–1.19).
- **Decision.** n 7, power 2.0, floor 2.5 km for every sub-class and the depth model (`is-05`, D-IS-01); the old kernel is not a tornado row (D-LT-09). Pablo: "build the map using n=7 and p=2"; "no tornado row, keep it as is" (`orchestration/IS.md`).
- **Where.** `orchestration/IS.md`, Report IS_05; `trials/pattern_large/calib2.py`, `calib2_scores.py`, `calib2_scores.csv`, `calib2_together.png`, `n3check.py`, `n3check.csv`, `surface.py`, `surface.csv`, `surface.png`, `maps_n7p2.py`, `maps_n7p2.png`, `sites_n7p2.csv`; `runs/inslab/is-05/figs/pattern_nn.png` against `runs/inslab/is-03/figs/pattern_nn.png`.
<!-- src: orchestration/IS.md:466-468,500,501,502,513,517,554,555,568; orchestration/DECISIONS.md:134,198; docs/LEARNINGS.md:104 -->

### 70. A bandwidth floor chosen by the score (in-slab, decided 5 Dec)
- **Question.** Should the kernel's minimum bandwidth (the floor) be fitted by the likelihood score, like n?
- **Tried.** The first IS_05 run scanned floors 5, 10, 20, 30 and 50 km with n and proposed n 2 with a 20 km floor (pooled: n 3, 10 km).
- **Result.** Withdrawn: that report cited papers not read, and in every model read the floor is the location error and only n is fitted. The epicentral error of the in-slab Mw ≥ 5 events is taken as 5 km (EHB median semi-minor axis 5.0 km), so the floor is 2.5 km. It almost never binds: at n 3 the 10 % quantile of the bandwidths is 6 km, and 0.1 % of events sit at the floor.
- **Decision.** Floor = half the epicentral error, 2.5 km, not a free parameter (D-IS-01). Pablo: "the floor (dist_min) is just a way to avoid singularities when two events are close, within the location uncertainties, it is not a real physical description." (`orchestration/IS.md`).
- **Where.** `orchestration/IS.md`, Report IS_05 (opening, "Floor", "Withdrawn from the first IS_05 run"); `trials/pattern_large/proposed.py`, `ll_floor5.py`, `ll_floor5_n.png`, `scores.csv`, `scores_n.png`, `maps_n2_f20_pooled_n3_f10.png`, `stest.csv`.
<!-- src: orchestration/IS.md:402,427,439,440,523,551,559; orchestration/DECISIONS.md:134 -->

### 71. One pooled pattern for shallow and intermediate in-slab (in-slab, decided 5 Dec)
- **Question.** Smooth the shallow and intermediate in-slab events as one pattern with the sum of the two fits, to make the map smoother?
- **Tried.** The pooled pattern beside "together" (each class's pattern × its own fit), scored with the same designs; the rate above and below a 50 km slab top against the observed.
- **Result.** The two score the same within 0.03 per target in every set, but split the rate differently. Observed share of the shallow area 25.3 %, together 25.3 %, pooled 22.4 %, because declustering removes 18 % of the shallow rate and 4 % of the intermediate. Pooling moves −11 % of the rate off the slab top ≤ 50 km (−13 % under 26–32° S). With together, north of 30° S the model at Mw ≥ 6.5 equals the observed rate (0.095 against 0.092 per year).
- **Decision.** Together kept (D-IS-02); no pooled tornado row (D-LT-09).
- **Where.** `orchestration/IS.md`, Addendum to IS_05 and Report IS_05; `trials/pattern_large/edge50.py`, `edge50.png`, `edge50.csv`, `observed.py`, `observed.csv`, `areas.csv`, `ll_pooled.py`, `ll_pooled_n.png`, `calib2_pooled.png`.
<!-- src: orchestration/IS.md:418,470,473,497,520,569,600; orchestration/DECISIONS.md:135,198 -->

### 116. The kernel n 10, power 2.5 (in-slab, 5 Dec)
Added on 12 Dec (METHODS_03) from REVIEW_AUDIT, section D. It belongs with entry 69.
- **Question.** Which n and power for the kernel, as one rule for the shallow, the intermediate and the pooled pattern?
- **Tried.** The calibration on large targets of entry 69: learning from 1964 to 2000, 2005, 2010 and 2015, and leave one out; targets Mw ≥ 5.5, 6 and 6.5; powers 1.5, 2.0, 2.5, then 3.0 and 3.5.
- **Result.**
  - The best n and power are 10–15 and 2.5 in most sets. n 10 at power 2.5 is inside the 95 % interval of the best for every pattern, design and target magnitude.
  - n 3 at power 1.5 is lower by 0.005–0.12 per target, and still best or inside the interval of the best in 45 of 45 panels.
  - Powers 3.0 and 3.5 score 0.000–0.008 per target above 2.5: a plateau, not a peak. The best n moves between learning windows (15, 15, 7, 15).
- **Decision.**
  - Recommended by the session; not adopted. Pablo, 5 Dec: "Otherwise, I'm inclined with using p=2 and 1964-2010 just as a sensible choice".
  - The kernel was then read from one surface (pooled events, 1964–2010, Mw ≥ 6 targets), which gave n 7, power 2.0 (entry 69, D-IS-01).
  - The recommendation leaned on a published model that had chosen a smoother kernel (UCERF3 Appendix M), read by the session only in extracts from a web search, not in `refs/`.
- **Where.** `orchestration/IS.md`, lines 451–470 and 568; `trials/pattern_large/calib2.py`, `calib2_scores.csv`.
<!-- src: docs/review/AUDIT_after_result.csv rows IS-15, IS-16 (numbers copied from the audit table, not re-read in IS.md); docs/methods/TRIED_AND_DROPPED.md entry 69 -->


## Crustal and faults

### 72. The psha_chile8 re-coding of SHERIFS (crustal faults, decided 24 Nov)
- **Question.** Can the multi-fault rates of the LOFS come from our own re-coding of SHERIFS, or must the published code run as it is?
- **Tried.** Three home-made versions in psha_chile8: a first moment partition with pairs at fault ends within 5 km (aborted); the model's port `multifault.partition`; a port of the SHERIFS 1.3 rules (`sherifs13.py`) with a 1 512-case sweep. Then the original code on the same LOFS cases.
- **Result.** The port "lacks four rules: one system, adaptive bin choice, rupture weights and target setting", and the rerun until the MFD is within `fit_quality` 10 %. On the whole LOFS, sherifs13 gives 10–50 % more large events than the original. Partial ruptures in the port did not remove the Mw 6 bulge.
- **Decision.** The original SHERIFS (commit 4c12b37), run unchanged; only the input carries workarounds (D-CR-17). Pablo: "install the original SHERIFS … your modification may have been bias to what I was asking. That is not the idea." (`orchestration/CR_handoff_multifault.md`).
- **Where.** `orchestration/CR_handoff_multifault.md`, sections 3 and 4; `docs/methods/SHERIFS_setup.md`; `../psha_chile8/drafts/crustal/overnight/sherifs13.py`, `sherifs_orig_lofs.py`, `sherifs_orig_lofs.csv`, `../psha_chile8/drafts/crustal/overnight/figs/fig15_sherifs_original.png`. No psha_chile9 trial folder.
<!-- src: orchestration/CR_handoff_multifault.md:37,44,81,96,106,127,157; docs/LEARNINGS.md:123; docs/methods/SHERIFS_setup.md:3; orchestration/DECISIONS.md:162 -->

### 73. The NSHM23-form inversion (crustal faults, decided 24 Nov)
- **Question.** Can a fault-system inversion that does not use the catalogue (our implementation of the NSHM23 form, OpenSHA defaults, not an OpenSHA run) be the second partition method?
- **Tried.** The NSHM23 form on the night-3 grid of psha_chile8 (thickness × slip budget × three scaling laws), on the plain and the Coulomb-filtered paths, beside original SHERIFS and the UCERF3 form.
- **Result.** "The NSHM23 form releases all slip and puts 1.5–3 × the fit at Mw 7." The UCERF3 form "passes almost everywhere, but its Mw 6 rate is held by its MFD rows, so it is not a test."
- **Decision.** Not ported. The second method is the UCERF3-form inversion (D-CR-17, D-CR-18). Only the NSHM23 rupture filters were copied (`src/psha9/crustal/nshm23.py`), and the pipeline does not call them.
- **Where.** `orchestration/CR_handoff_multifault.md`, section 3 ("Main result"); `orchestration/CR.md`, Report CR_01, question 4; `../psha_chile8/drafts/crustal/overnight/run13_inversion_grid.py`, `night3_cells.csv`, `../psha_chile8/drafts/crustal/overnight/figs/fig16_lofs_methods.png`.
<!-- src: orchestration/CR_handoff_multifault.md:47-48,109-111,204; orchestration/CR.md:56,391; orchestration/DECISIONS.md:162-163 -->

### 74. Multi-fault thickness of 20 km (crustal faults, decided 27 Nov)
- **Question.** Q-20: the seismogenic thickness of the LOFS multi-fault system: 12, 15 or 20 km?
- **Tried.** The psha_chile8 grid of thickness 12–25 km; the cr-02 and cr-03 branches at 15 and 20 km; a depth check of the region's crustal events (`thickness.py`).
- **Result.** Local evidence: seismicity 10–12 km, geodetic locking 14.8 ± 3.4 km, Fagnano 15 ± 3 km; "20 km has no LOFS source". Depth check: 26 crustal events of Mw ≥ 5 with a measured depth, median 12 km, 15 of 26 at ≤ 15 km; the D90 of 38 km comes from the 2007 Aysén ISC / ComCat depths (σ 5–16 km), so it does not constrain the thickness. Against the LOFS fit: 15 km N(≥ 6) 0.063 (1.76 × the fit); 20 km 0.079 (2.04 ×, top 7.8, P(7.7) 0.085). 12 km not run ("it would need f ≥ 1.35 to reach 7.7 at all"). In the tornado the thickness is fixed with the other small crustal levels (≤ 8.5 % at PGA 475 yr); it reaches 11.1 % at SA(1.0) (8.3 % at PGA).
- **Decision.** 15 km in the tree; 20 km a tornado row labelled "calibrated on 1960"; the other faults stay at 20 km (D-CR-12). Pablo: "Yes, 15 km". Earlier rule replaced: thickness 10 / 20 km at 0.5 / 0.5 (15 Nov).
- **Where.** `orchestration/CR.md`, Report CR_01, Part 2 decision 1; `trials/cr_decisions/thickness.py`, `thickness.png`, `thickness.csv`; `runs/crustal/cr-03/tables/mf_branches.csv`; `orchestration/HAZ.md`, Report HAZ_01, verdict table.
<!-- src: orchestration/CR.md:127,388; orchestration/DECISIONS.md:160; orchestration/DECISIONS_history.md:62; orchestration/HAZ.md:83,85; orchestration/CR_handoff_multifault.md:99 -->

### 75. Faults joined to the seismicity fit, and a seismicity-only branch (crustal background, decided 27 Nov)
- **Question.** Where faults are mapped, should the background keep what the fit gives beyond the faults (the US NSHM 2023 join), or stop at Mw 6 and leave everything above to the faults (ESHM20)? Should the seismicity-only model be a branch?
- **Tried.** cr-01 to cr-03 with the join (cr-03 cut only the LOFS region); cr-04 with the cut at Mw 6 in every region with mapped faults.
- **Result.** With the cut, the inland forearc sits on its observed rate. The backarc and the arc north of 38° S "lose two thirds of their observed Mw ≥ 6 rate": their faults carry 0.06–0.08 against 0.20 observed (backarc) and 0.02–0.04 against 0.08 (arc north); counts since 1976 4.2 expected against 10.9 observed, and 2.0 against 3.9. A per-region switch between join and cut "is not practice anywhere; dropped". Removing the faults altogether moves the total by up to 95.2 % (Puerto Williams).
- **Decision.** The cut at Mw 6 wherever faults are mapped; the join stays only as the check of the faults against the fit; the seismicity-only model is the tornado row `no_faults`; the backarc and arc-north shortfall is a stated limitation (D-CR-13). Pablo: "I think we should do seismicity until 6, and then only faults, to comply with ESHM20 model."; "EVERY REGION."; "no seismicity only branch. It can go to the tornado." (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, section "cr-04" and question 10; `runs/crustal/cr-04/tables/class_mfd.csv`, `runs/crustal/cr-04/figs/join_A.png`; `orchestration/HAZ.md`, verdict table.
<!-- src: orchestration/CR.md:125,126,128,208-217,398; orchestration/DECISIONS.md:161; orchestration/HAZ.md:73 -->

### 76. Own b for the fault-comparison regions (crustal background, decided 27 Nov)
- **Question.** The regions used to compare faults with seismicity (inland and offshore forearc, arc north of 38° S, LOFS region): each with its own b, or the class b?
- **Tried.** The cr-03 regional fits, with each region's own b computed as a check.
- **Result.** Own b: inland forearc 1.15 (class 1.03), offshore 0.95, LOFS 1.03, arc north 1.14. With the class b the inland fit expects twice the observed Mw ≥ 6 since 1976 (6.5 against 2.9). The class b was kept for one rule (D-STA-12), not because the own b scored worse.
- **Decision.** The class b in every region; the inland excess is stated (D-STA-06, D-STA-12). Pablo: "Yes, as built" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, question 0 and section "cr-03"; `runs/crustal/cr-03/tables/class_fits.csv`.
<!-- src: orchestration/CR.md:124,387,592,609; orchestration/DECISIONS.md:99,105 -->

### 77. Region-wise ψ, or measured LOFS slip rates with a low ψ (crustal faults, decided 27 Nov)
- **Question.** Q-22 and Q-23: the class slip rates of database A with ψ 0.6 / 0.8 / 1.0, a ψ fitted per region, or the measured LOFS rates (geodetic 6.5, Holocene 14–19 mm/yr) with a low ψ?
- **Tried.** Single-fault and multi-fault N(≥ 6) per ψ against each region's fit and observed rate, on cr-07 (`psi.py`).
- **Result.** "No psi fits every region: the inland forearc sits on the observed rate at 0.8, the backarc would need psi 2, the LOFS single faults psi 0.1 … and Patagonia 0.2". The six single-fault shapes spread a factor 2–3 either way. Only the product ψ × slip rate is constrained; "the Mw 6 rate alone cannot tell the two apart".
- **Decision.** Database slip rates and ψ 0.6 / 0.8 / 1.0 as a branch set; no region-wise ψ; the measured rates are the paper's reading of ψ 0.2–0.5, not branches (D-CR-08, D-CR-12). Pablo: "keep as branch set" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, Part 2 decision 2; `trials/cr_decisions/psi.py`, `psi.png`, `psi.csv`.
<!-- src: orchestration/CR.md:131,389; orchestration/DECISIONS.md:156,160; orchestration/CR_handoff_multifault.md:101 -->

### 78. Other jump distances and rupture sets for the LOFS (crustal faults, decided 27 Nov)
- **Question.** Q-63: which steps may a LOFS rupture cross (5, 10, 12, 15 or 20 km), with or without the Coulomb filter, and with or without the Biasi–Wesnousky passing weights?
- **Tried.** psha_chile8 cases T0–T4 (jump 5 / 10 / 15 km, tips extended across CHAF gaps, partial ruptures); the frozen 15 and 20 km sets with and without the filter; the ported path rules with a 10 km row (cr-09); all traces linking (cr-11).
- **Result.** A 5 km jump is too strict for the mapped tips (CHAF bridges many gaps of database A). The unfiltered 20 km set holds 148 chains, 42 over 300 km, 24 over 400, 13 over 500, the longest 726 km: "24 chains longer than anything observed and 13 over 500 km (Mw 8.3–8.9 by length), and should not enter the tree or the tornado" (the longest strike-slip rupture on record, per the report, is Mandalay 2025, 475 km). With the filter: 60 chains, longest 382 km. At 15 km the filter passes 52 of 75 scenarios; the 321–359 km chains through Lolco–Troyo fail. The Biasi–Wesnousky weights would give "a 300 km chain over 5–15 km steps … 0.01–0.1, which removes the Mw 7.7 class entirely". The 10 km row in cr-09: N(≥ 6) 0.090 against 0.063, top Mw 7.5, P(7.7 since 1830) 0; with all traces linking (cr-11): 0.043, top 7.7, P(7.7) 0.017. A 12 km row "adds three chains to the 10 km set". In the tornado jump and filter are fixed (≤ 8.5 %).
- **Decision.** Jump 15 km with the Coulomb filter in the tree; rows 10 km, 20 km (filtered) and 15 km unfiltered; no unfiltered 20 km set, no 5 or 12 km, no passing weights (D-CR-17). Pablo: "ok keep it" (`orchestration/CR.md`); earlier: "since we are relaxing the 5km (for fault tip covered reasons), we should havr at least the coulomb filter on right?" (`orchestration/CR_handoff_multifault.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, Part 2 decision 3 and sections "cr-09", "cr-10 / cr-11"; `trials/cr_decisions/rupture_set.csv`; `runs/crustal/cr-09/tables/mf_scenarios.csv`, `runs/crustal/cr-11/tables/mf_scenarios.csv`; `../psha_chile8/drafts/crustal/mf_tests/`.
<!-- src: orchestration/CR.md:132,157,238,244,390; orchestration/CR_handoff_multifault.md:13-18,85,97-98; orchestration/DECISIONS.md:162; orchestration/HAZ.md:83 -->

### 79. Only the main LOFS traces link (crustal faults, decided 27 Nov)
- **Question.** Should the 14 secondary (NE-striking) traces of the system join multi-fault ruptures? Should the 22 other arc faults of the region join the system?
- **Tried.** cr-02 to cr-09 with only the 34 main traces linking; cr-10 and cr-11 with all 48 traces linking.
- **Result.** With all 48 linking, the sets grow: jump 10 km 52 scenarios, 46 pass the filter, longest passing 339 km (before 25 / 20 / 229); 15 km 121 / 97 / 339 (75 / 52 / 316); 20 km 229 / 114 / 478 (148 / 60 / 382). The SHERIFS tree branches move by less than 2 % (ψ 0.8, Le2010: N(≥ 6) 0.0628 against 0.0627). Joining the 22 others (20 of them NW-striking transverse faults) was weighed as "a tectonic choice, not a geometric one" and not built.
- **Decision.** All 48 system traces link; the 22 others stay outside the rupture set (D-CR-17). Pablo: "Keep 48, all link" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, Part 2 question 13 and section "cr-10 / cr-11"; `trials/cr_decisions/lofs_map.py`, `lofs_map.png`; `runs/crustal/cr-11/tables/mf_scenarios.csv`.
<!-- src: orchestration/CR.md:133,244,401; orchestration/DECISIONS.md:162 -->

### 80. Inversion on whole-fault scenarios, and smoothness rows (crustal faults, decided 27 Nov)
- **Question.** The UCERF3-form branches of cr-11 showed a bump at Mw 6–6.5 and a pile at Mw 6.7. Can added constraints remove it?
- **Tried.** On one branch: the target as the fit minus the other faults, smoothness rows (second differences, weight 10–1000), no source above the fit's last bin, MFD weight 10–100. Then the full set of 79 000 subsection paths in place of the whole-fault scenarios.
- **Result.** "the total then sits on the fit from 6.1 to 7.6 (0.93–1.10) but the Mw 6.7 pile stays in every setting (2.1–3.5 times the fit in that bin) and the slip left rises to 67–84 %." The cause was an error of the port: the MFD rows counted only sources whose longest trace lay in the LOFS region, so two two-trace paths north of 38° S had slip rows and no MFD row. Fixed, with the subsection paths: the system sits at 1.00–1.08 of its target from Mw 6.1 to 7.8, no pile.
- **Decision.** Subsection paths of the UCERF3 path rules, every source in the MFD rows, no source above the last MFD row, no smoothness rows (`smooth: 0`; cr-12, cr-13; the form of D-CR-18).
- **Where.** `orchestration/CR.md`, Report CR_01, question 4 (27 Nov part) and "Defaults taken" (cr-10, cr-12); `runs/crustal/cr-11/figs/mf_arc.png` against `runs/crustal/cr-13/figs/mf_arc_u3.png`; `trials/cr_decisions/lofs_curves.py`, `lofs_curves.png`. The one-branch trials were in a scratchpad and are not kept.
<!-- src: orchestration/CR.md:165,167,241,391 -->

### 81. The hybrid single-fault MFD shape (crustal faults, decided 28 Nov)
- **Question.** Is the psha_chile8 hybrid shape (a Gaussian peak over a GR) defensible as one of the six single-fault shapes?
- **Tried.** The six shapes on one toy fault (100 × 15 km, 3 mm/yr, Mmax 7.2, the same moment for all).
- **Result.** Hybrid N(≥ 6) 0.0218, N(≥ 7) 0.0011, moment share at Mw ≥ 7 0.35 (truncated GR 0.0196, 0.0010, 0.38). It "is ours": HYB_R 0.5, HYB_SIG 0.12, adopted 6 Oct with no source; the peak centred 2σ below Mmax and the share 0.5 are ours alone. It was dropped for having no source, not on its numbers.
- **Decision.** Replaced by the UCERF2 Type-B form (2/3 of the moment in a Gaussian characteristic, σ 0.12, ± 2σ; 1/3 in a GR), the GR part from Mw 6.0 with the regional b (shape `u2`). Pablo: "Keep, as UCERF2" and "6.0, regional b" (`orchestration/CR.md`). The single-fault shapes now live only in the `segmented` tornado row.
- **Where.** `orchestration/CR.md`, Report CR_01, "The single-fault forms first" and question 15 (hybrid); `trials/sherifs_toy/forms.py`, `forms.png`, `forms_eq.py`, `forms_eq.png`.
<!-- src: orchestration/CR.md:298,319,324,413,415; config/model.yaml:20 -->

### 82. The SHERIFS on-fault share table BG_1 (crustal faults, decided 28 Nov)
- **Question.** Should SHERIFS shape the fault MFD by its example on-fault share table (BG_1: 0.4 at Mw 6, 0.6 at 6.5, 0.75 at 7, 0.95 at 7.5, 0.999 at 8) and build its own background, when our background stops at Mw 6?
- **Tried.** Toy SHERIFS runs: one fault without the table and with BG_1; two unequal linked faults with BG_1 and with R = 1 (case M). Then cr-14 on the LOFS with R = 1.
- **Result.** One fault: BG_1 bends the fault MFD below the truncated GR at Mw 6 (fault N(≥ 6) 0.0134 against 0.0174); the SHERIFS background adds "6.5e16 on top, 0.48 of the fault's moment, from nowhere" (sum 0.0258). Case M: with the table, faults 0.0136 plus background 0.0123; with R = 1, faults 0.0185, a straight GR; the unspent slip is "the same mechanism and nearly the same size either way; the table does not cause it". Keeping the bent fault curve without its background (cr-13) left the LOFS Mw 6–7 bins at 40–60 % of what the moment says. R = 1 lifts the LOFS system by 1.6–1.7 at Mw ≥ 6; N(≥ 7) hardly moves.
- **Decision.** R = 1 from the fault Mmin in every SHERIFS run, no SHERIFS background (cr-14; decision 14 of CR_01, not written as its own DECISIONS line). Pablo: "What you recommend with R=1." (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, "SHERIFS, step by step", "Case M with the table and with R = 1", section "cr-14"; `trials/sherifs_toy/toy.py`, `steps2.py`, `steps5.py`, `one_fault_J_background.png`, `two_faults_M_table_vs_R1.png`, `step9_unequal_M_none.log`.
<!-- src: orchestration/CR.md:278,302,331,353-356,359,368 -->

### 83. Class Mmax cap on the linked ruptures (crustal faults, decided 29 Nov)
- **Question.** Q-62: should linked LOFS ruptures be capped at the arc class Mmax (7.7)?
- **Tried.** psha_chile8 run 14 with and without the cap (SHERIFS, UCERF3 form, NSHM23 form); the psha_chile9 branches checked for where the cap binds.
- **Result.** "The cap hardly binds; the rupture set stops at Mw 7.75–8.15 (run14)." "Without the cap, SHERIFS lowers its Mw 6 rate (20 km: r6 1.06 → 0.66)." In psha_chile9 it would bind only with HB08 (top 8.0 against 7.7).
- **Decision.** No cap and no tornado row; the rupture set and the scaling law set Mmax (D-CR-17). Pablo: "OK with DECISION 6 recommendations." (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, Part 2 decision 6; `orchestration/CR_handoff_multifault.md`, section 3; `../psha_chile8/drafts/crustal/overnight/run14_mmax.csv`; `runs/crustal/cr-02/tables/mf_branches.csv`.
<!-- src: orchestration/CR_handoff_multifault.md:103; orchestration/CR.md:140,200,393; orchestration/DECISIONS.md:162 -->

### 84. The 22 off-system faults as separate single sources (crustal faults, decided 29 Nov)
- **Question.** Should the 22 slow (0.5 mm/yr) arc faults of the LOFS region outside the system stay independent single-fault sources beside the multi-fault run, with the inversion's target the fit minus them?
- **Tried.** cr-13 / cr-14 with the 22 outside (inversion target the fit minus the 22); cr-15 with the 22 inside every SHERIFS run as unlinked members; cr-16 with them inside the inversion and the regional fit itself as target.
- **Result.** Outside, the 22 alone gave 0.53 / 0.71 / 0.89 of the fit at ψ 0.6 / 0.8 / 1.0 (fault Mmin 6 puts their budget into Mw 6–6.5). Inside SHERIFS (ψ 0.8, Le2010): the 22 give N(≥ 6) 0.015 (0.036 outside), slip left 0.64; the fault model 0.104 (0.140) = 1.79 of the fit (2.40). The target "fit minus the 22" was "mine and not in any published method" and held the LOFS at zero where the 22 alone exceeded the fit.
- **Decision.** The 22 are members of every run in both methods, linked by nothing; the target is the regional fit (D-CR-17). Pablo: "oh I understand. Yes please, I want those faults inside SHERIFS." (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, "Step back", sections "cr-15" and "cr-16"; `trials/lofs_inside/compare.py`, `cr-14_vs_cr-15.png`; `runs/crustal/cr-14/figs/lofs_model.png` against `runs/crustal/cr-15/figs/lofs_model.png`.
<!-- src: orchestration/CR.md:264,268,361,380,418; orchestration/DECISIONS.md:162 -->

### 85. The single-fault (segmented) system in the tree (crustal faults, decided 29 Nov)
- **Question.** Q-18: keep the single-fault and multi-fault systems at 0.5 / 0.5?
- **Tried.** Both systems built from cr-02 on; count tests per region; in CR_02 the single faults at four couplings.
- **Result.** LOFS region at Mw ≥ 6: the segmented system is 7.1 × the fit (branches 2.7–15); its count test expects 21 events since 1976 against 3.8 observed, p 1e-5, 11 % of its branches pass. The multi-fault system is 1.2 × the fit in the tree mean. Single faults meet the fit only at ψ 0.11 (0.06–0.20); the observed count excludes them at every ψ above 0.23. P(≥ 1 Mw 7.7 since 1830) is 0.002 for single faults. In the tornado, fault linkage spreads 51.4 % at Puerto Aysén.
- **Decision.** The multi-fault system alone in the tree; the segmented system is the tornado row `segmented`, with its pads, shapes, databases B and B-mm, and the coupled rows `single_fitted`, `single_as_sherifs`, `single_as_u3` (D-CR-11). Pablo: "Yes, multi-fault." (`orchestration/CR.md`); "single faults cant produce aysen 7.7, unless having an unreasonable rupture length, and accounting the reported seismogenic depth in the LOFS (10-12, 15 by stretching)." (`orchestration/HAZ.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, question 8; Report CR_02, Parts A and B; `runs/crustal/cr-16/tables/count_test.csv`; `runs/crustal/cr-21/tables/coupling.csv`, `coupling_fit.csv`, `runs/crustal/cr-21/figs/coupling.png`.
<!-- src: orchestration/CR.md:143,395,690,696; orchestration/DECISIONS.md:159; orchestration/DECISIONS_history.md:80; orchestration/HAZ.md:75,117 -->

### 86. SHERIFS alone in the tree, the inversion only a tornado row (crustal faults, decided 29 Nov)
- **Question.** Q-18, decision 4: one partition method (SHERIFS) in the tree, or SHERIFS and the UCERF3-form inversion?
- **Tried.** cr-02 to cr-05 with SHERIFS alone; the inversion added in cr-06; the two compared over their nine branches on cr-15 and cr-16 (`sherifs_vs_u3.py`).
- **Result.** cr-15: SHERIFS N(≥ 6) 0.053–0.130 (0.91–2.24 of the fit, tree mean 1.48); the inversion 0.053–0.058 (0.92–0.99, mean 0.95). The inversion's band is a line: it returns the fit whatever ψ and law. CR recommended SHERIFS alone with the inversion as a row, because the inversion's count test is circular. Both at 0.5 / 0.5 give 1.21 of the fit.
- **Decision.** Both methods at 0.5 / 0.5, with the row `method_u3` (D-CR-17). Pablo: "Ok, all accepted. Both methods for the tree for now, but also want to check them in the tornado." (`orchestration/CR.md`). The dropped path is SHERIFS alone.
- **Where.** `orchestration/CR.md`, Report CR_01, question 4; `trials/method_branch/sherifs_vs_u3.py`, `cr-15_sherifs_vs_u3.png`, `cr-16_sherifs_vs_u3.png`.
<!-- src: orchestration/CR.md:139,391; orchestration/DECISIONS.md:162; orchestration/CR_handoff_multifault.md:110 -->

### 87. Single-subsection ruptures to fill the inversion's Mw 6.0 bin (crustal faults, decided 30 Nov)
- **Question.** The inversion's smallest rupture (two 5 km subsections) is Mw 6.1, so its Mw 6.0 bin is empty. Fill it with single-subsection ruptures (`min_subs` 1), smaller subsections or interpolation?
- **Tried.** cr-17 with single-subsection floating runs; the effect on cr-19 read rupture by rupture (`jagged.py`).
- **Result.** The bin filled (1.02 of the fit), but the blind audit found that the 606 single-subsection runs are Mw 5.80–5.95 and are floored to Mw 6.0 on the grid, with the slip per event of a 6.0; they are the only sources of the 6.0 bin, 22 % of the fault model's N(≥ 6); "the 'dropped below 6' guard … never fires". 2.5 km subsections would multiply the 79 000 paths, beyond the exact solver. Interpolation "would put events in the files whose slip is not booked anywhere, so no".
- **Decision.** At least two subsections (the UCERF3 rule): the faults start at Mw 6.1 and the background keeps the 6.0 bin on the inversion branches (D-CR-18). Pablo: "Ok, go" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, questions 15 and 17, section "cr-17", "Blind audit of the inversion"; `trials/u3_toy/jagged.py`, `cr-19_jagged.png`; `trials/anneal/rules.py`, `cr-19_rules_anneal.png`; `runs/crustal/cr-17/tables/mf_branches.csv`.
<!-- src: orchestration/CR.md:142,404,407,433,456,462,464,470,519; orchestration/DECISIONS.md:163 -->

### 88. The exact bounded least-squares solve (crustal faults, decided 30 Nov)
- **Question.** Is one exact bounded least-squares solution enough for the inversion, or does it need UCERF3's annealed, averaged solve?
- **Tried.** The exact solve (cr-06 to cr-19); simulated annealing, 10 runs × 1e8 steps averaged, on the reference branch with and without the moment-rate fix.
- **Result.** The exact solve is one corner of the solution set: of 42 649 ruptures, 42 344 (99.3 %) sit at the floor and 305 carry the rest, so the hazard along the system sits where those few happen to be. The annealed mean keeps every sum (energy 190.9 in both, bins 1.000 of the exact) and spreads the rate: ruptures above the floor 0.7 % exact against 69 % annealed (1.4 % against 68 % with the fix); largest per-fault difference 0.004 of the budget.
- **Decision.** Simulated annealing, mean of 10 runs (D-CR-18). Pablo: "Ok, go" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, "The corner solution, seen on cr-19" and "The night of 30 Nov", item 2; `trials/anneal/anneal.py`, `cr-19_nothing_anneal.png`, `cr-19_fix_anneal.png`; `trials/u3_toy/jagged.py`.
<!-- src: orchestration/CR.md:142,464,510-517; orchestration/DECISIONS.md:163 -->

### 89. No moment-rate fix in the inversion ("do nothing") (crustal faults, decided 30 Nov)
- **Question.** The slip budget holds about three times the moment of the regional fit. Let the inversion decide where slip is lost (UCERF3 "Do Nothing"), scale every fault by the implied coupling, or relax the MFD rows?
- **Tried.** cr-19 as it was; the fix with c = 6.65e17 / 1.97e18 = 0.338 on every fault, same weights and solver.
- **Result.** Do nothing: the 3 mm/yr traces release 0.14–0.29 of ψ × slip rate, the slow traces 0.67–0.71, so fast faults lose more than slow ones; slip left 0.65. With the fix: every fault 0.26–0.27, residual energy 0.24 against 190.9, the sum 1.00–1.01 of the fit, the 22 off-system faults from 36 % to 20 % of the rate. UCERF3 weighted Do Nothing alone because its lowest implied coupling was 0.86; ours is 0.34. Relaxing the MFD rows (about 3 × the catalogue) was not run.
- **Decision.** Every fault budget scaled by the implied coupling (field_2014 p. 1149): 0.26 of the slip rate on the full fit, so ψ no longer moves the inversion branches (D-CR-18; ψ sits under SHERIFS only, D-CR-12). No "do nothing" row is in `runs/crustal/cr-21/nrml/tornado.json`. Pablo asked first: "what is the moment-rate fix? is it published/references or you made up it?"; then "Ok, go" (`orchestration/CR.md`).
- **Where.** `orchestration/CR.md`, Report CR_01, question 20 and "The night of 30 Nov", item 1; `trials/moment_fix/fix.py`, `cr-19_moment_fix.png`; `trials/anneal/rules.py`; `runs/crustal/cr-20/tables/mf_branches.csv`.
<!-- src: orchestration/CR.md:142,410,501-508,532-538; orchestration/DECISIONS.md:160,163 -->

### 90. Window-declustered spatial patterns for the crustal background (crustal background, decided 1 Dec)
- **Question.** The same for the crustal pattern: the three window patterns moved Puerto Aysén by −11 % (spread 11.2 %) and other sites under 4 %.
- **Tried.** The IS_02 test on the crustal patterns as `crustal/background.py` builds them, per class and together; at Puerto Aysén with the 2007 swarm out of the targets and out of the training.
- **Result.** All classes pooled, the windows are within ± 0.03 per event of nearest neighbour (Gardner–Knopoff +0.026, Grünthal +0.018, Uhrhammer −0.004; uniform −0.273), every interval including zero. Near Puerto Aysén they lose 0.67–0.76 per event (Mw ≥ 5, 12 events) and 0.79–0.87 (Mw ≥ 4.5, 23 events), no better than a uniform map. Of the eight Mw ≥ 5 events of the 2007 Aysén swarm, nearest neighbour keeps all eight; the windows keep only the Mw 6.2. Outside 150 km of Puerto Aysén the window patterns do better on the arc (+0.10 to +0.16 per event, 51 events). Large crustal targets (IS_05 Part B) are too few to decide.
- **Decision.** Nearest neighbour alone; the windows are tornado rows (D-STA-13). Pablo: "NN for crustal yes" (`orchestration/DECISIONS.md`).
- **Where.** `orchestration/IS.md`, Report IS_03; `trials/crustal_pattern_test/test.py`, `figs.py`, `table.csv`, `aysen.csv`, `gain_windows.png`.
<!-- src: orchestration/IS.md:239,271,291,297-306,522; orchestration/DECISIONS.md:106; orchestration/HAZ.md:81 -->

### 91. Missing Mw 6 events as the cause of the fault excess (crustal faults, decided 1 Dec)
- **Question.** Could the excess of the fault models over the LOFS fit come from Mw ≥ 6 events missing from the crustal table (from 1976)? (A question the data answered no.)
- **Tried.** The Mw ≥ 6 count of the LOFS region on the longer complete periods of the margin table (Mw 6.0 from 1964, 7.0 from 1905, 7.5 from 1830); counts only, no refit.
- **Result.** 5.42 weighted events, 0.0699 per year against 0.0643 on the crustal table: +9 %, 1.20 of the fit. The events: 1927 Mw 7.0, 1960 Mw 7.7, 1965 Mw 6.2 (the only one the longer table adds at Mw 6), 1991 Mw 6.0, 2007 Mw 6.1 and 6.2. The ψ fitted to it is 0.135 for single faults and 0.55–0.82 for SHERIFS (c 0.31–0.43). Closing the gap would need "some fifteen Mw ≥ 6 events missing since 1964", and the record shows none.
- **Decision.** Stated as an argument for the paper: missing events do not explain the gap (D-CR-19).
- **Where.** `orchestration/CR.md`, Report CR_02, "The completeness counter-argument (addendum)"; `runs/crustal/cr-21/tables/lofs_counts.csv`, `lofs_events_m6.csv`. No trial folder.
<!-- src: orchestration/CR.md:650,698; orchestration/DECISIONS.md:164 -->

### 92. Partitioning the arc slip rate among the LOFS strands (crustal faults, decided 1 Dec)
- **Question.** Is the LOFS slip budget counted twice on parallel strands? Should one arc rate be shared among the faults that cross each latitude?
- **Tried.** A latitude profile of the summed slip rate (30 Nov); a SHERIFS run with 3 mm/yr shared among the 48 traces by the plain sum (CR_02 Part C); an orientation-aware sharing of the margin-parallel rate across all 70 faults at arc totals of 3 and 6.5 mm/yr, with two readings of the database slip rate (CR_03).
- **Result.** The summed rate across the arc is 3.0 mm/yr (median; 0.5–15.5), so "slip rates overestimated" and "poorly partitioned" are ruled out as far as the database goes. Plain-sum sharing: 1.54 → 1.08 of the fit, unspent 0.40 → 0.34, an artefact of the cruder rule. Orientation alone removes 20 % of the budget; shared at 3 mm/yr the model is 1.40 of the fit (unspent 0.37), at 6.5 mm/yr 1.72; the inversion's implied coupling rises from 0.32 to 0.47. The two readings differ by 1–2 %. Every dip, rake and slip rate is a class value.
- **Decision.** The class rates stay; partitioning is analysis for the paper, not a tree setting (D-CR-19). The slip rate per strand is open with the co-authors (Q-23).
- **Where.** `orchestration/CR.md`, Report CR_01, "The night of 30 Nov", item 4; Report CR_02, Part C; Report CR_03; `trials/partition/latitude.py`, `latitude.png`; `trials/sherifs_shared_rate/unspent.py`, `cr-20_unspent.png`, `cr-20_shared_rate.csv`; `trials/slip_partition/partition.py`, `profile.png`, `step4.csv`, `faults_orientation.csv`.
<!-- src: orchestration/CR.md:521,523,701,703,791,793,796,799-801; orchestration/DECISIONS.md:164; orchestration/QUESTIONS.md:35 -->

### 93. Stress-driven BEM scenarios as relative slip rates (crustal faults, decided 2 Dec)
- **Question.** Can the existing LOFS BEM scenarios (uniform remote stress) give the relative long-term slip rates of the 70 faults of the region?
- **Tried.** Five existing scenarios (z15, z15_coarse, z15_fric3, z10 = psha_chile8's "BEM proportions", backslip) reduced to the 70 faults of database A. Earlier, in psha_chile8, the z10 proportions were used as slip rates. Then new kinematic runs (plate motion on a base, interface locked, faults free), with the hazard model's geometry, a rebuilt subduction mesh and deep roots.
- **Result.** The stress-driven scenarios agree (Spearman 0.80–0.99) only because they share one uniform remote stress; each fault slips like an isolated crack, rate ≈ τ^1.05 L^0.68 (R² 0.86 in z15). Backslip disagrees (0.28). In psha_chile8 "BEM proportions make the bulge worse (they put slip on short traces)". Under kinematic loading the relative rates do not depend on fault mesh, subduction mesh or base condition (Spearman 0.97, 1.00, 0.98), but do depend on a root (0.92 to 50 km, 0.74 to the slab; main traces' share 0.36 → 0.45 → 0.54).
- **Decision.** The stress-driven scenarios are not used; the BEM tryout went on with kinematic loading. Pablo: "Do as Stanton by adding the lower subducting surface slipping with prescribed plate motion, interface locked and LOFS freely sleeping?" (`orchestration/BEM.md`).
- **Where.** `orchestration/BEM.md`, Report BEM_01; `trials/bem_rates/bem_rates.py`, `stability.py`, `stability.txt`, `fig.py`, `fig_root.py`, `bem_rel_compare.png`, `bem_root_compare.png`; `data/raw/faults/bem/README.md`.
<!-- src: orchestration/BEM.md:15-27,59,87-88; orchestration/CR_handoff_multifault.md:24,60,100 -->

### 94. BEM relative rates as partition weights (crustal faults, decided 2 Dec)
- **Question.** Do the BEM relative rates, used as sharing weights, bring the LOFS fault model onto the catalogue?
- **Tried.** CR_03 steps 3 and 4 with the kinematic weights (root to 50 km, base at plate speed), rescaled to the mean class rate 1.80 mm/yr, at arc totals 3 and 6.5 mm/yr, SHERIFS mean of five runs.
- **Result.** N(≥ 6) falls to 1.21 of the fit (1.11 at 3 mm/yr), against 1.79 for the reference and 1.40 for the class rates at 3 mm/yr. But the unspent share is 0.64, against 0.42 and 0.37: the BEM moves half the budget onto the short secondary and other faults (main traces 0.87 → 0.45 of L × rate), where SHERIFS leaves 56 % and 80 % unspent. "A lower N(≥ 6) from such weights is unspent slip, not a better fit."
- **Decision.** The class rates stay (D-CR-19). Pablo: "use r50 plate for the partition weights", then "we will keep the class rate." (`orchestration/BEM.md`).
- **Where.** `orchestration/BEM.md`, Report BEM_01; `trials/bem_partition/bem_partition.py`, `README.md`, `step4.csv`, `bem_sharing.csv`, `unspent_per_fault.csv`, `bem_unspent.png`, `bem_partition.png`.
<!-- src: orchestration/BEM.md:28-31,66,89; orchestration/DECISIONS.md:164; orchestration/PLAN.md:71 -->

### 94a. The inversion's target as a share of the fit, and as the fit minus the other faults (crustal faults, decided 28 Nov)
- **Question.** What should the magnitude rows of the inversion be held to?
- **Tried.** First the form of psha_chile8 run 14: the regional fit times SHERIFS's on-fault share (0.44–0.60 at Mw 6.1–6.5), the rest left to a background (`cr-06` to `cr-11`). Then the regional fit minus the 22 other faults of the region (`cr-12`, `cr-13`).
- **Result.** The first does not fit files whose background is cut at Mw 6: the total stepped from 0.84 to 1.27 of the fit at Mw 6.1. The second holds the system at zero where the 22 alone exceed the fit, and at ψ 1.0 it "blows up" (N(≥ 6) 0.25 with Leonard, 0.58 with Hanks–Bakun) until its rows were normalised by the fit. The session listed it as "mine and not in any published method".
- **Decision.** The target is the regional fit itself, with the 22 inside the inversion (`cr-16`; D-CR-18). Pablo, 28 Nov, on the `cr-13` figures: "Horrible figures. Please step back and rethink the implementation the way it should be. I think you are making things up."
- **Where.** `orchestration/CR.md`, Report CR_01 ("Defaults taken", "Step back"); REVIEW_AUDIT rows `CR_a-29`, `CR_a-30`, `CR_b-23`. The options left the code in REVIEW_01.
<!-- src: docs/review/AUDIT_after_result.csv rows CR_a-29, CR_a-30, CR_b-23; orchestration/REVIEW_CR.md Report REVIEW_01 "Cleaned" -->

### 94b. The declustered fit as the inversion's target (crustal faults, decided 30 Nov, gone 1 Dec)
- **Question.** On a tree path with declustered background rates, should the faults of the inversion follow the declustered fit?
- **Tried.** Decision 18 of 30 Nov (Pablo: "Ok, go"): the declustered fit as the target on the nine declustered paths, nine more solves, in `cr-20`.
- **Result.** It was built. On 1 Dec the rates were fixed at the full catalogue after the tornado (declustered rates move the total by −4.5 to 0 %, `haz-02`; D-CR-02, D-STA-07), so the declustered paths left the tree and these files with them. No line of the record says so for the inversion.
- **Decision.** One target, the full-catalogue fit (D-CR-18). The declustered background is a tornado row that keeps the faults of the reference.
- **Where.** `orchestration/CR.md` (decisions 17–21); REVIEW_AUDIT rows `CR_a-38`, `CR_b-38`, `CR_c-10`. See also entry 106.
<!-- src: docs/review/AUDIT_after_result.csv rows CR_a-38, CR_b-38, CR_c-10; orchestration/DECISIONS.md D-CR-02, D-CR-18 -->

### 94c. The CSN faults on the CSN's moment budget, row `Bmm` (crustal faults, decided 9 Dec)
- **Question.** Should the CSN fault row also be run with the moment budget of MASCSN26 (the "magnitude-corrected" form)?
- **Tried.** A second single-fault row of database B, in `cr-22` and in the hazard tornado through the reused rows of `haz-02`.
- **Result.** Its hazard was computed; it was not dropped on a result.
- **Decision.** Out. Pablo, 9 Dec: "database B can be named (csn), we dont use m-corrected, just need the slip rates as reported". The row `db_B` ("CSN") stays; the code of the moment budget left the package in REVIEW_01, and `cr-23` has no such files.
- **Where.** `orchestration/DECISIONS.md` (block of 9 Dec, D-CR-07); `orchestration/REVIEW_CR.md`, Report REVIEW_01; `runs/crustal/cr-22` (the files of the row).
<!-- src: orchestration/DECISIONS.md block "After the meeting with Sergio Ruiz", D-CR-07; docs/review/AUDIT_after_result.csv row CR_d-26 -->

### 94d. The inversion top at UCERF3's Mw 7.85 (crustal faults, decided 11 Dec)
- **Question.** Where should the magnitude rows of the inversion end?
- **Tried.** 7.85, UCERF3's value for California, with no source above the last row (from `cr-12`, 27 Nov, to `cr-23`). It came in to remove a spike at Mw 7.9–8.0 seen in a figure, and was not put to Pablo then.
- **Result.** The inversion topped at Mw 7.8 while D-CR-17 said "no class Mmax cap". With the top at the class Mmax, 7.7 (dry replay): paths kept 34 410 / 31 587 / 20 119 instead of 38 667 / 35 908 / 24 777, the implied coupling 0.238 instead of 0.249 of the slip rate, total rate of a file −0.02 to −0.08 %.
- **Decision.** 7.7, read from the fit of the region. Pablo, 11 Dec: "ponlo a 7.7 y está bien" (1960 was 7.7 on the Liquiñe–Ofqui).
- **Where.** `orchestration/REVIEW_CR.md`, Reports REVIEW_02 and REVIEW_03; `trials/review2/cr/sizes.txt`, `compare_replay.txt`.
<!-- src: orchestration/REVIEW_CR.md Report REVIEW_03 item 1; orchestration/DECISIONS.md block "After the code review" -->

### 94e. Crustal class lists to 0.2 above Mmax (crustal background, decided 11 Dec)
- **Question.** Where does the list of rates of a tapered fit end?
- **Tried.** 0.2 above Mmax, the last bin carrying the rest of the line (`fits.taper_end: 0.2`, to `cr-23`).
- **Result.** With the inversion ending at 7.7 the bins 7.8 and 7.9 of the regional list (6.9 × 10⁻⁵ events per year, 1.7 % of N(≥ 7), 6.8 % of the list's moment above Mw 6) were carried by nothing on the inversion paths. With the lists ending at Mmax (dry replay) every N is unchanged, the moment of a list is 2.2–2.3 % lower, and the inversion carries the whole regional fit (1.000 of it at Mw ≥ 7).
- **Decision.** Lists end at Mmax, as the interface and the in-slab (Pablo, 11 Dec: "The rest yes.").
- **Where.** `orchestration/REVIEW_CR.md`, Report REVIEW_03 (Question 4) and its follow-up; `trials/review2/cr/followup.txt`.
<!-- src: orchestration/REVIEW_CR.md "REVIEW_03, follow-up"; orchestration/DECISIONS.md block "After phase 2 of the review" -->

### 94f. CL-056d as a second Magallanes–Fagnano strand (crustal faults, decided 11 Dec)
- **Question.** Should two strands that run side by side both carry the GPS rate of the zone?
- **Tried.** Database A to 11 Dec: CL-056c and CL-056d, 5–8 km apart with 38 km of overlap, each at 5.9 mm/yr (seven sections, 490 km).
- **Result.** The rate of the whole zone was counted twice over 44 km (9 % of the system's moment), and the joined single-fault source doubled back 37 km (a trace of 620 km for 490 km mapped). Without CL-056d (dry replay): 446 km, a trace of 547 km with no step back, Mmax 7.9 instead of 8.0, moment −8.9 %, Fagnano N(≥ 6) −9 to −12 % on the tree branches.
- **Decision.** CL-056d out, CL-056c carries the rate: the orchestrator's choice, as Pablo asked, by the rule already applied to six strands on 15 Nov. Against it: the CSN's continuous strand to the Atlantic runs 6 km from CL-056d, and CL-056c lies on the CSN's "Deseado" fault.
- **Where.** `data/raw/faults/CHANGES_faults.csv` (row of 11 Dec); `orchestration/REVIEW_CR.md`, Report REVIEW_03 and follow-up; `trials/review2/cr/fagnano.png`, `fagnano_traces.csv`, `followup.txt`.
<!-- src: orchestration/DECISIONS.md block "After phase 2 of the review"; orchestration/REVIEW_CAT.md "REVIEW_03, follow-up" -->


## Ground motion

### 95. Equal-weight subduction set chosen without residuals, "1R" (GMM sets, decided 15–17 Nov in psha_chile8; tornado row dropped 6 Dec)
- **Question.** Can the subduction ground motion be four recent models at 0.25 each (Abrahamson–Gülerce 2020, Parker 2020, Kuehn 2020, Montalva 2017), picked without testing them on Chilean records?
- **Tried.** This was the tree of 6 Oct (psha_chile8) and the set psha_chile6 ran. In psha_chile9 it ran as a comparison set in the first tornado (`haz-02`, 21 sites) and in the comparison of our reference with psha_chile8's (`trials/haz_psha8/`).
- **Result.** At Santiago centro, 1R in place of the fitted set changed the total by +14.6 % through the interface and +17.4 % through the in-slab. Against psha_chile8 at its 14 cities, our reference was −19 % (interface), −27 % (in-slab), −20 % (all three); with 1R it became −2 % (every city within ±7 %), −16 % and −5 %. So the set alone moves the hazard by about a fifth. When the candidates were later scored on the records (gmm-03, Mw ≥ 6.5), three of 1R's members failed the choice: Kuehn 2020 interface (p_best 0.03; bias +0.18 / +0.24 / −0.01 at PGA / SA 0.2 / SA 1.0), Montalva 2017 interface (p_best 0.04; −0.33 / −0.29 / −0.36), Abrahamson–Gülerce in-slab (p_best 0.00; +0.37 / +0.29 / −0.19).
- **Decision.** Replaced in psha_chile8 by the set fitted on residuals (GMM-FIT), and in psha_chile9 by the set `proposed` (D-GMM-01). 1R stays listed as a comparison (D-GMM-03, `1r`); the "psha_chile6 set", which HAZ.md identifies as 1R, was dropped from the final tornado (D-LT-09).
- **Where.** `orchestration/HAZ.md`, Report HAZ_01 (30 Nov), Done and Questions for Pablo Q1; `orchestration/DECISIONS_history.md`, "From psha_chile8, GMMs, Logic tree, Hazard runs, Testing, Figures"; `trials/haz_psha8/compare.py`, `compare.csv`, `compare.png`; `runs/hazard/haz-02/tables/tornado.csv`.
<!-- src: orchestration/DECISIONS_history.md:70; orchestration/archive/DECISIONS_full_2026-11-23.md:196, 198; orchestration/HAZ.md:87, 140-147, 404; orchestration/GMM.md:522-523, 527; orchestration/DECISIONS.md:176, 178, 201 -->

### 96. Arteta et al. (2023) as the crustal ground-motion model (GMM sets, decided 1 Dec; confirmed 5 Dec)
- **Question.** The CSN uses Arteta et al. (2023) alone for crustal sources. Is its hazard credible on our crustal sources?
- **Tried.** It ran as the crustal model of the CSN comparison set in `haz-02`, `haz-03` and the grid `haz-05`; its median against distance next to the four NGA-West2 models (`trials/haz_arteta/scaling.py`); its bias on the 52 crustal events of `gmm-03`. The paper is not read.
- **Result.** 0.6–0.8 g PGA 475 yr everywhere south of Talca, where the fitted set gives 0.05–0.4 g: +1290 % at Punta Arenas, and Punta Arenas and Puerto Williams get the same value (0.685 g). In the OpenQuake implementation: no magnitude saturation above Mw 6.75 (Mw 7 to 8 multiplies PGA by 2.05, 2.95 and 3.97 at 10, 50 and 150 km, against 1.3, 1.9 and 2.4 for the fitted four), σ 0.88 against 0.55–0.62, hypocentral distance on ruptures hundreds of km long, and OpenQuake 3.26 sets its volcanic-path distance to zero. On the grid it makes a plateau of 0.63 g over Tierra del Fuego, where NGA-West2 gives 0.05, 0.10 and 0.07 g. On the 52 small crustal events (Mw ≤ 7) it is unbiased (+0.12 / +0.06 / −0.04), so the records cannot test the large-magnitude behaviour.
- **Decision.** Never in our tree. Kept only in the CSN's exact set as a comparison, flagged "out of range for long ruptures"; the CSN comparison is shown twice, as published and with NGA-West2 crustal (D-GMM-02, D-GMM-03). Pablo: "Flag it, but also check why this model is wrong. It looks like a horrible GMM right?" (HAZ.md:170); "the A23 model is horrible because of the decay" (GMM.md:627); for the CSN map "Keep Arteta, with note" (HAZ.md:861).
- **Where.** `orchestration/HAZ.md`, Report HAZ_01 Q3, and Report HAZ_02 "The grid model (haz-05)", bullet "The circle over Magallanes"; `orchestration/GMM.md`, Report GMM_02 Part C and Addendum 4; `trials/haz_arteta/scaling.py`, `scaling.png`; `runs/hazard/haz-05/figs/grid/csn_475.png`.
<!-- src: orchestration/HAZ.md:161-174, 394-398, 861, 893; orchestration/GMM.md:431, 461-464, 627, 641-650; orchestration/DECISIONS.md:177-178; docs/LEARNINGS.md:168 -->

### 97. A bias limit on each model (GMM sets, proposed and withdrawn 2 Dec; replaced 5 Dec)
- **Question.** Keep a model only if the 90 % interval of its bias holds zero at PGA, SA(0.2) and SA(1.0)?
- **Tried.** Applied to the `gmm-02` scores after the successor screen (`trials/gmm_graeme/screen_rank.py`, second loop).
- **Result.** On the interface one model passes on all events (Montalva 2017) and one on Mw ≥ 6.5 (Abrahamson–Gülerce SAM); in-slab none passes on all events. With hundreds of events the intervals are narrow, and most models are biased at one period at least (Parker SA: +0.35, +0.22, −0.48).
- **Decision.** Withdrawn. Bias enters as a third rank score beside LLH and EDR, and the bias test is applied to the whole equal-weight set, not to single models (rule R3 of D-GMM-01).
- **Where.** `orchestration/GMM.md`, Report GMM_01, Addendum 2, Question 6; Report GMM_02, Part D; `trials/gmm_graeme/screen_rank.py`.
<!-- src: orchestration/GMM.md:231, 441-447; orchestration/DECISIONS.md:176 -->

### 98. Superseded and congress-paper models in the sets (GMM sets, decided 5 Dec)
- **Question.** Zhao 2006 and Montalva 2016, scored as full candidates, took top places. Should earlier versions of a model family, or a paper not peer reviewed, enter our sets?
- **Tried.** 16 candidates scored in `gmm-01` / `gmm-02` (Zhao 2006 and Montalva 2016 added to the 14 of psha_chile8), 17 in `gmm-03` (plus Contreras & Boroschek 2015, coded as a local model); 1 000 event resamples.
- **Result.** Zhao 2006 is first on the interface on all events and on Mw ≥ 6.5 (share in the top four 1.00 and 0.99); Montalva 2016 scores better than Montalva 2017 (in-slab mean rank 1.17 against 4.00); together they take 2 or 3 of the 4 places in the all-event sets. Zhao 2006's interface τ (0.31–0.33) is much below the data's (0.67–0.72). In `gmm-03` Zhao 2006 still ranks first on interface Mw ≥ 6.5 (p_best 1.0). Contreras & Boroschek 2015 ranks 13th there (−0.36 / −0.51 / −0.19), and at our Vs30 800 it counts as soil by its own rule (× 1.6–2.2).
- **Decision.** A screen before ranking (rule R1 of D-GMM-01): out are models superseded by a later model of the same group (Montalva 2016, Zhao 2006, Abrahamson 2015), the global versions where the South America version is kept, and papers not peer reviewed (criteria 2 and 4 of Cotton et al. 2006 as the CSN applies them, bravo_2026 p. 88; cotton_2006 not read). Contreras & Boroschek stays only in the CSN's exact set (D-GMM-04).
- **Where.** `orchestration/GMM.md`, Report GMM_01 Result 1, Questions 1–2, Addendum 2 (Question 5); Report GMM_02 Parts A–D; `runs/gmm/gmm-01/rank_boot.csv`; `runs/gmm/gmm-03/model_table.csv`, `runs/gmm/gmm-03/figs/ranks_interface.png`; `trials/gmm_graeme/screen_rank.py`; `trials/gmm_sets/rule.py`, `screened_boot.csv`.
<!-- src: orchestration/GMM.md:56-57, 74, 126, 129, 230, 402, 415, 441-444; orchestration/DECISIONS.md:176, 179 -->

### 99. The old fitted set: ranked on all events by LLH and EDR (GMM sets, decided 5 Dec)
- **Question.** The psha_chile8 rule ranked the candidates on all recorded events by LLH and EDR and took the top four. Does that choose the right models for the hazard?
- **Tried.** The set `fit` (interface Montalva 2017, Zhao 2016, Abrahamson–Gülerce SAM, Youngs 1997; in-slab Montalva 2017, Abrahamson 2015, Abrahamson–Gülerce SAM, Youngs 1997; 0.25 each) was the model's set from `haz-02` to `haz-07`. It was re-ranked on the final catalogue (`gmm-01`, `gmm-02`), then checked by bias, by σ per magnitude band (`trials/gmm_graeme/sigma_bands.py`) and by the bias of the whole set (`trials/gmm_sets/sets.py`).
- **Result.** About 90 % of the events are Mw 5–6.5, where the data's σ is 20–35 % above the models' (the excess is in τ); from Mw 6.5 up the two agree (ratio 0.9–1.0), and Mw ≥ 6.5 drives the hazard. A rank only orders models: Youngs 1997 stays in three sets although its interface bias is −0.57. The set's interface bias on Mw ≥ 6.5 is −0.16 / −0.18 / −0.15 (predicts too high); on the near-source interface records it predicts about 20 % too high (mean residual −0.19). Pablo: "LLH is not sufficient to choose. Also residual and lack of bias is needed" (GMM.md:150).
- **Decision.** Replaced by `proposed` (D-GMM-01): screen, rank on Mw ≥ 6.5 by LLH, EDR and |bias|, keep the models with p_best ≥ 0.05, then the equal-weight set's bias must hold zero. Pablo: "this is more reasonable, way more reasonable" (GMM.md:593). PGA 475 yr, fit → proposed: Fray Jorge coast 1.61 → 1.49 g, Calama 0.60 → 0.92, Santiago centro 0.50 → 0.67. The old set stays a ground-motion tornado row "for the record" (D-LT-09).
- **Where.** `orchestration/GMM.md`, Report GMM_01 and Addenda 1–2 (Questions 3, 4); Report GMM_02 Question 1 and Addendum 2; `runs/gmm/gmm-02/figs/bias.png`; `trials/gmm_graeme/sigma_bands.py`, `sigma_bands.csv`; `trials/gmm_sets/sets.py`, `set_bias.csv`, `decision.py`, `decision.png`, `haz07_proposed.py`.
<!-- src: orchestration/GMM.md:69-70, 150, 165, 193-197, 225, 229, 533, 589-593; orchestration/HAZ.md:448; orchestration/DECISIONS.md:176, 201 -->

### 100. The fit-6.5 set: ranked on Mw ≥ 6.5 without a bias score (GMM sets, decided 5 Dec; tornado row dropped 6 Dec)
- **Question.** If large events drive the hazard, is the top four on Mw ≥ 6.5 by the same LLH and EDR rule the right set?
- **Tried.** Set `fit65`, built on 1 Dec from psha_chile8's scores: interface Parker 2020 SA, Abrahamson–Gülerce SAM, Zhao 2016, Montalva 2017 (36 events); in-slab Parker SA, Zhao 2016, Abrahamson–Gülerce SAM, Kuehn 2020 SAM (10 events). One of three sets offered to the co-authors; run with every model once in `haz-03`, `haz-05` and `haz-07`.
- **Result.** +3 to +43 % above `fit` (median +12 %; Calama +43 %, Santiago +25 %), "the largest choice in the model" at the time (GMM.md:7). It swaps out the lowest models; in-slab Parker is the highest model inland. On the in-slab Mw ≥ 6.5 records both in-slab sets had the same mean residual (+0.15): the records do not ask for the higher values. On `gmm-03`, two members fail the later rule: Montalva 2017 interface (−0.33 / −0.29 / −0.36, p_best 0.04) and Abrahamson–Gülerce SAM in-slab (+0.37 / +0.29 / −0.19, p_best 0.00). The set's in-slab bias on Mw ≥ 6.5 at PGA is +0.193 with standard error 0.091 (CSV, rounded); by the 90 % test this excludes zero (my reading, not stated in the report).
- **Decision.** Superseded by `proposed` (D-GMM-01: "Superseded: the sets fit-all / fit-6.5 of 1 Dec as the model"); dropped from the final tornado (D-LT-09).
- **Where.** `orchestration/HAZ.md`, Addendum to Brief HAZ_02 and Report HAZ_02, "The sets" and "Why fit-6.5 is higher than fit"; `orchestration/GMM.md`, Report GMM_02 Question 1; `trials/gmm_sets/set_bias.csv`, `decision.png`; `runs/hazard/haz-03/tables/hazard.csv`.
<!-- src: orchestration/HAZ.md:229-231, 244-245, 294, 434-447; orchestration/GMM.md:7, 523, 527; trials/gmm_sets/set_bias.csv:125; orchestration/DECISIONS.md:176, 201, 213 -->

### 101. Montalva et al. (2017) in the subduction sets (GMM sets, decided 5 Dec)
- **Question.** Montalva 2017, a Chilean model, was in every earlier set and is the highest model on the coast. Is it supported at the distances the coastal hazard comes from?
- **Tried.** Ranks in `gmm-02` and `gmm-03`; a point-source disaggregation of the in-slab reference at four coastal sites per model, the medians against distance and the bias on near-source in-slab records (`trials/m17_slab/`); the `haz-07` rows (Montalva alone; the set without it).
- **Result.** At Fray Jorge coast Montalva 2017 alone gives 1.87 g in-slab PGA 475 yr; 89 % of it from hypocentral distance under 50 km and 97 % from hypocentres above 50 km; no in-slab record lies closer than 31 km. On the 29 events recorded within 60 km its PGA bias is −0.63 ± 0.20 (about 1.9 × too high), while Youngs 1997 (−0.01), Zhao 2016 (+0.06) and Idini 2017 (−0.17) fit within one standard error; within 100 km it fits (−0.07 ± 0.08). In `haz-07`: Montalva 2017 alone +37 % on the total at Fray Jorge coast; the old set without it −15 %; with the in-slab cropped at 50 km, −20 % together. Interface, Mw ≥ 6.5: bias −0.33 / −0.29 / −0.36, 9th, p_best 0.04. In-slab Mw ≥ 6.0: p_best 0.00, bias +0.23 / +0.22 / +0.42 (too low there).
- **Decision.** Out of both families of `proposed` (D-GMM-01: "on the interface it predicts too high on Mw ≥ 6.5 (−0.33), in-slab near the source (< 60 km) about 1.9 × too high"). The GMM session first recommended in-slab only; the rule removed it from both. It stays in the CSN's exact set (interface 0.2, in-slab 0.34).
- **Where.** `orchestration/GMM.md`, Report GMM_01 Addendum 3; Report GMM_02 Part C, Question 1, Addendum 1; `orchestration/HAZ.md`, haz-07 section and Q16; `trials/m17_slab/near.py`, `records.py`, `medians.py`, `fig.py`, `m17_slab_coast.png`, `near_bias.csv`, `pga475.csv`; `trials/tornado_rows/ingredients.py`; `runs/hazard/haz-07/tables/tornado.csv`.
<!-- src: orchestration/GMM.md:265, 272, 289, 291, 293-294, 318, 415, 523, 573-574, 602; orchestration/HAZ.md:617, 620; orchestration/DECISIONS.md:176, 178, 221 -->

### 102. The in-slab set chosen on Mw ≥ 6.0, with Idini 2017 (GMM sets, decided 5 Dec)
- **Question.** In-slab events are smaller but can be destructive, and Mw ≥ 6.5 has only 10 in-slab events against 36 for Mw ≥ 6.0 (Pablo's question). Does the set change if chosen on Mw ≥ 6.0?
- **Tried.** The same rule on Mw ≥ 6.0 (`trials/gmm_sets/inslab_m60.py`).
- **Result.** The rank step keeps Zhao 2016 (p_best 1.00), Parker SA (0.23) and Idini 2017 (0.06). The three-model set fails the bias test at SA(0.2): −0.15 ± 0.12 (Idini predicts too high, −0.42 at SA 0.2 s). Without Idini, {Zhao 2016, Parker SA} gives +0.10 ± 0.12 / −0.01 ± 0.12 / +0.02 ± 0.09 and passes, also on Mw 6.0–6.5 and Mw ≥ 6.5. In-slab hazard over `fit`, had the three passed: PGA 1.07 (0.84–1.40), against 1.19 (0.97–1.57).
- **Decision.** The same in-slab set either way: Parker 2020 SA and Zhao 2016 at 1/2. The rule gained one step: when the set fails the bias test, drop the kept model with the lowest p_best and test again (D-GMM-01: "The in-slab set is the same chosen on Mw ≥ 6.0").
- **Where.** `orchestration/GMM.md`, Report GMM_02, Addendum 1; `trials/gmm_sets/inslab_m60.py`.
<!-- src: orchestration/GMM.md:569, 571-581; orchestration/DECISIONS.md:176 -->

### 103. Parker 2020 with the northern South America constants, SA_N (GMM sets, decided 5 Dec)
- **Question.** OpenQuake's Parker 2020 has two South America sub-regions, SA_N and SA_S; our sets use SA_S for the whole margin, carried over from psha_chile8. Should northern Chile take SA_N?
- **Tried.** The medians of both in OpenQuake 3.26; the `gmm-03` residuals; the paper, now held (`refs/parker_2020.pdf`).
- **Result.** SA_S over SA_N: in-slab 2.1–2.3 × at PGA, 1.9–2.0 × at SA 0.2 s, about 1.0 at SA 1.0 s; interface 1.00–1.01. With SA_S, Parker's in-slab bias on Mw ≥ 6.5 is +0.03 / −0.08 / −0.16; with SA_N it would be about +0.8 (far too low). As the GMM session reads the paper, Chile is the southern sub-region (parker_2020 p. 31); the exact boundary follows Campbell 2020, not read.
- **Decision.** SA_S for the whole margin (D-GMM-01: "Chile is Parker's SA_S (parker_2020 pp. 31–32)").
- **Where.** `orchestration/GMM.md`, Report GMM_02, Addendum 3.
<!-- src: orchestration/GMM.md:613-624; orchestration/DECISIONS.md:176 -->

### 104. The CSN's ground-motion set as the model's set (GMM sets, decided 5 Dec)
- **Question.** Should our model use the CSN's models and weights (bravo_2026 Table 27)?
- **Tried.** The CSN set without Contreras & Boroschek (not in OpenQuake; set `csn`) ran beside ours from `haz-02` to `haz-07` and in the CSN comparison; on 1 Dec it was one of three sets offered to the co-authors. Contreras & Boroschek 2015 was then coded and tested (`src/psha9/gmm/gsims.py`, `tests/test_gsims.py`) and the exact set (`csn_exact`) was scored on the residuals.
- **Result.** The CSN interface set's bias on Mw ≥ 6.5 is −0.34 / −0.41 / −0.21 (predicts too high; `proposed` +0.05 / −0.02 / 0.00). Its members there: Contreras & Boroschek 13th (−0.36 / −0.51 / −0.19), Idini 2017 −0.67 / −0.73 / −0.29, Youngs 1997 −0.38 / −0.32 / −0.42, Montalva 2017 −0.33 / −0.29 / −0.36. Contreras & Boroschek is a congress paper and counts as soil at our Vs30 800. Its crustal model, Arteta 2023, carries the CSN total to 13–19 times the `proposed` total at Punta Arenas and Puerto Williams. With the same sources, the CSN set against ours moves the interface by 0.89–1.11: the difference with the CSN model is in the sources.
- **Decision.** Not our set. `csn_exact` (Table 27 exact, with Contreras & Boroschek and the table's weights) is a comparison, not a branch (D-GMM-03). The approximate set without Contreras & Boroschek was dropped from the tornado; the CSN subduction models with NGA-West2 crustal stay a ground-motion tornado row; the exact set with Arteta appears only in the CSN comparison figure (D-LT-09).
- **Where.** `orchestration/GMM.md`, Report GMM_02 Parts A–D and Question 1; `orchestration/CSN.md`, Report CSN_01, "The comparison at the 21 sites"; `trials/gmm_sets/sets.py`, `set_bias.csv`, `decision.png`; `src/psha9/gmm/gsims.py`.
<!-- src: orchestration/GMM.md:387-407, 415, 534, 642; orchestration/HAZ.md:229; orchestration/CSN.md:146; orchestration/DECISIONS.md:178, 201 -->

### 105. Ranking the crustal models on Chilean records (GMM sets, decided 5 Dec)
- **Question.** Pablo: "consider crustal models too" (GMM.md:238). Can the crustal records choose among crustal models, as the subduction records do?
- **Tried.** The flatfile's crustal records counted with the same screen (`trials/gmm_graeme/crustal_count.py`); the bias of seven crustal models on them in `gmm-03`.
- **Result.** 383 records on 52 events (28 with crustal weight 1); 5 events of Mw ≥ 6.5, none with a record within 60 km; 28 records within 50 km. The crustal hazard is set within about 50 km of the faults, so a ranking on Mw ≥ 6.5 would rest on five events recorded at 60–180 km. Bias (PGA / SA 0.2 / SA 1.0): Arteta 2023 +0.12 / +0.06 / −0.04, CY14 +0.17 / +0.33 / −0.07, ASK14 +0.32 / +0.45 / −0.04, CB14 +0.20 / +0.42 / −0.08, BSSA14 +0.49 / +0.56 / +0.10: the NGA-West2 models predict too low at SA 0.2 s on these small events.
- **Decision.** No ranking. The crustal set comes from the literature: ASK14, BSSA14, CB14, CY14 at 1/4 (D-GMM-02); the records are a bias check only.
- **Where.** `orchestration/GMM.md`, Report GMM_01 Addendum 2 ("Crustal", Question 8); Report GMM_02 Part C; `trials/gmm_graeme/crustal_count.py`; `runs/gmm/gmm-03/model_table.csv`.
<!-- src: orchestration/GMM.md:238-245, 427-439, 447, 514, 544; orchestration/DECISIONS.md:177 -->


### 105a. EDR as a score of the choice rule (GMM sets, decided 11 Dec)
- **Question.** Should the Euclidean distance-based ranking of Kale and Akkar (kale_2013) stay as a third score beside the likelihood and the bias?
- **Tried.** It was in the rule from 5 Dec. On 11 Dec the review found that the code fitted its κ the wrong way round (the observations regressed on the predictions; the paper, p. 1075, does the reverse); the paper's κ was tried (`trials/gmm_sets/edr_paper.py`) and the rule without EDR (`trials/gmm_sets/no_edr.py`).
- **Result.** With the paper's κ on Mw ≥ 6.5 the interface p_best becomes Parker 1.00, Abrahamson–Gülerce 0.47, Zhao 2016 0.38, Kuehn 2020 SAM 0.11, Montalva 2017 0.01: Kuehn passes the rank step and the set of four passes the bias test. With Kuehn the coastal interface hazard is about 8 % higher (Huasco coast 1.16 → 1.25 g in a trial job). Without EDR the sets are the model's: interface Parker 1.00, Abrahamson–Gülerce 0.27, Zhao 0.20, Kuehn 0.04.
- **Decision.** EDR out of the rule and then out of the code. Pablo, 11 Dec: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice". Kuehn 2020 stays out and is shown as a bracket ("Que Kun quedara fuera del set está bien").
- **Where.** `docs/methods/GROUND_MOTION.md` ("Scores", "Chosen after a result" 4); `orchestration/REVIEW_HAZ.md`, Reports REVIEW_02 (c) 4 and REVIEW_03 item 1; `trials/gmm_sets/edr_paper.py`, `no_edr.py`.
<!-- src: orchestration/REVIEW_HAZ.md:153-163, 237-243; orchestration/DECISIONS.md:41, 56, 252 -->

### 105b. A distance band in the bias test (GMM sets, decided 11 Dec)
- **Question.** Should the bias test of the set (R3) also hold near the source, not only in magnitude bands?
- **Tried.** The residuals of the model's sets by distance bin (`gmm-04`, `tables/resid_distance.csv`); the model without Zhao 2016 on the interface (`trials/gmm_sets/without_zhao.*`).
- **Result.** Within 45 km on Mw ≥ 6.5 (14 events, 49 records) Zhao 2016 predicts about 1.7–2.1 × too high at PGA and SA 0.2 (−0.52 / −0.75 ln), the set −0.26 / −0.34. A band under 45 km would drop Zhao 2016 from the interface set at PGA and SA 0.2; at SA 1.0 no set passes there. Without Zhao the coastal hot spots fall by 3–4 % and inland sites rise by up to 7 %.
- **Decision.** No distance band. Pablo, 11 Dec: "Keep the rule". The over-prediction near the source is a stated limitation.
- **Where.** `docs/methods/GROUND_MOTION.md` ("Residuals by distance"); `orchestration/GMM.md`, Report GMM_03; D-GMM-06.
<!-- src: docs/methods/GROUND_MOTION.md "Residuals by distance"; orchestration/DECISIONS.md:253 -->

### 105c. A backbone for the interface ground motion (GMM sets, asked and dropped 11 Dec)
- **Question.** Pablo asked whether a backbone would do, and whether it would lower the hazard.
- **Tried.** A rough estimate at six sites: Parker 2020 SA as the centre, branches at ± 1.645 σμ with weights 0.185 / 0.63 / 0.185, σμ 0.15, 0.25 and 0.43.
- **Result.** PGA 475 yr at Huasco coast: 1.16 g with the set, 1.03 / 1.06 / 1.15 g with the backbone. The coast falls by 9 to 3 % at σμ 0.15–0.25 and is the same as the set at 0.43; inland sites rise (Calama 0.23 → 0.30–0.33 g).
- **Decision.** Not adopted. Pablo's verdict: it "doesnt helps much". It stays an option for a tornado row with a stated σμ.
- **Where.** `orchestration/GMM.md`, Brief GMM_03, Addenda 6 and 7.
<!-- src: orchestration/GMM.md:731-753; docs/review/AUDIT_after_result.csv GMM-27 -->

### 105d. Epistemic σμ branches inside each model (GMM sets, 11 Dec)
- **Question.** Pablo asked whether OpenQuake has options for the epistemic uncertainty inside each model.
- **Tried.** The σμ of three models was measured through OpenQuake's `sigma_mu_epsilon`: 0.12–0.21 (Parker), 0.13–0.16 (Kuehn), 0.27–0.43 (Abrahamson–Gülerce).
- **Result.** As symmetric branches they widen the fractiles and raise the mean by about 1–2 %; they do not lower it.
- **Decision.** Not added (a session default, no words of Pablo); the ergodic σ is kept. The σμ chapters of the model papers are not read.
- **Where.** `orchestration/GMM.md`, Brief GMM_03, Addendum 7.
<!-- src: orchestration/GMM.md:747-753; docs/review/AUDIT_after_result.csv GMM-28 -->

### 105e. The "GEM" set as a tornado row (logic tree, decided 11 Dec)
- **Question.** Should the tornado hold a row "the GEM South America set"?
- **Tried.** The row ran in `haz-08` (set `gem` in its `tables/hazard.csv`). The review compared its models with GEM's document.
- **Result.** The row's models came from a psha_chile8 report (REPORT_GM1, set D); the GEM document held (gem_sam_doc pp. 17–18) lists other models and weights. The row was not GEM's set.
- **Decision.** Out. The model is compared with GEM's current model directly (Q-66). The ground-motion rows are `csn_nga`, `fit` and each model of the set alone.
- **Where.** `orchestration/REVIEW_HAZ.md`, Report REVIEW_01 (mismatch 2), REVIEW_02 (a) 6; D-LT-09.
<!-- src: orchestration/DECISIONS.md:57, 278; docs/review/HAZ_methods.csv (gmm.sets.gem) -->

## Logic tree and hazard

### 106. Declustered rates as a branch of the tree (logic tree, decided 1 Dec)
- **Question.** Should the rates come half from the full catalogue and half from a declustered one (a "rate convention" level), in every family?
- **Tried.** The first tornado (`haz-02`, 80 jobs, 21 sites) ran full against declustered rates in each family. Pablo first kept the level ("keep one -level", HAZ.md:119), with four declustering algorithms at 0.25 each. The CSN comparison later put five declustering choices on our interface (`trials/interface_bridge/`, another record).
- **Result.** Spread of PGA 475 yr in the total: interface 29.1 % (Valdivia; 15 of 21 sites at 10 % or more), in-slab 19.6 % (Calama), crustal background 4.5 % (Puerto Aysén; −4.5 to 0 %). The statistics review: window methods lower b by construction (interface 0.72–0.84 against 0.96 full) and then give more Mw ≥ 8 mainshocks than the full catalogue gives earthquakes (× 1.15, × 1.31), and they remove Iquique 1877 as an aftershock. On our interface the algorithm even sets the sign: the CSN's windows −16 %, nearest neighbour −15 %, Uhrhammer −20 %, Gardner–Knopoff +5 %, Grünthal +14 %. Removing the declustered paths moved Santiago centro by +1.7 % in total (interface +4.1 %, crustal +3.7 %, in-slab +0.4 %).
- **In-slab and crustal.** In-slab N(≥ 5.5) shallow / intermediate / nest: full 2.36 / 6.58 / 0.86, nearest neighbour 2.04 / 6.38 / 0.80, Gardner–Knopoff 1.80 / 5.04 / 0.38, Grünthal 1.70 / 4.59 / 0.30, Uhrhammer 1.91 / 5.92 / 0.73. Crustal background rates moved the total by −4.5 to 0 % (within crustal up to −21 %). b-positive on the interface 0.92 (full 0.96).
- **Gap.** The review that D-STA-07 cites (`DECLUSTERING_review.md`) is not on disk, and the source of its × 1.15 and × 1.31 was not found.
- **Decision.** No declustered rates in any family (D-STA-07; D-IF-08, D-IS-09, D-CR-02). Pablo: "It is settled no declustering for rates, yes for spatial field" (DECISIONS.md:100); for the crustal background "Fix at full" (HAZ.md:121). The declustered fits survive as tornado rows (`decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer`; D-IF-16).
- **Where.** `orchestration/IS.md`, Reports IS_01 and IS_04; `orchestration/HAZ.md`, Report HAZ_01, verdict table and Decisions Q2d, Q2f; Report HAZ_02, "Against haz-01 at Santiago centro"; `runs/hazard/haz-02/tables/verdicts.csv`, `runs/hazard/haz-02/figs/rate_convention.png`, `runs/hazard/haz-02/figs/background_rates.png`. The statistical argument is STATS's (D-STA-07).
<!-- src: orchestration/IS.md:51,351; docs/methods/STATS.md:120-128; orchestration/HAZ.md:59, 69, 82, 119, 121, 300-303, 559; orchestration/DECISIONS.md:100, 123, 131, 142, 150, 194 -->

### 107. Interface coupling 0.7 / 0.8 / 0.9 as a branch (logic tree, decided 1 Dec)
- **Question.** Does the coupling coefficient χ of the interface moment budget need three branches?
- **Tried.** χ 0.7, 0.8 and 0.9 as tornado rows in `haz-02`.
- **Result.** Spread 4.8 % (Copiapó; no site at 10 %): −2.4 to +2.4 % in the total. At SA(0.2) and SA(1.0), 6.2 and 6.8 %.
- **Decision.** χ fixed at 0.8 (D-IF-02). Pablo: "The coupling can be trimmed then" (DECISIONS.md:117). χ 0.7 and 0.9 survive as tornado rows (`geo07`, `geo09`; D-IF-16). The rate model itself (seismic against moment-constrained, 6.0 %) stayed a branch by Pablo's choice, against the 10 % rule.
- **Where.** `orchestration/HAZ.md`, Report HAZ_01, verdict table and Q2b; `runs/hazard/haz-02/figs/rate_model.png`.
<!-- src: orchestration/HAZ.md:65-66, 112, 157; orchestration/DECISIONS.md:117, 131 -->

### 108. Lighter interface settings for the hazard grid (hazard runs, decided 1 Dec)
- **Question.** Can the grid run the interface from Mw 6.0 with 0.2 magnitude bins (psha_chile8's grid setting) to save time?
- **Tried.** Light against full settings at the 21 sites (`haz-03`, job `light_if`) and on two grid strips (`haz-04`, 20 jobs).
- **Result.** Mean of the three families −0.3 to +0.6 % at every site, set, period and return period; the median within 0.9 %. The low percentiles move more: the 5th and 16th percentiles of the total −8 % at Concepción; the interface 5th percentile −16 % at Mejillones. The light interface saves 29–33 % of the run time; estimated 4 h of 14 (the grid then took 5 h, so about 1.5 h of 5).
- **Decision.** Full settings on the grid (D-HAZ-07, D-HAZ-10): they keep the percentiles exact and need no second run if the co-authors pick another set.
- **Where.** `orchestration/HAZ.md`, Report HAZ_02, "Q-33, at the 21 sites", "Part 2: the grid, PGA" and Questions for Pablo Q1; `runs/hazard/haz-03/tables/light.csv`; `runs/hazard/haz-04/`.
<!-- src: orchestration/HAZ.md:328-331, 352, 886-889; orchestration/DECISIONS.md:210, 213; orchestration/archive/DECISIONS_full_2026-11-23.md:219 -->

### 109. A source branch behind the Fray Jorge maximum (hazard runs, decided 2 Dec)
- **Question.** The grid maximum, 1.69 g PGA 475 yr on the coast at Bosque Fray Jorge (30.63° S), is far above La Serena. Is it made by one branch of the source tree? (Pablo: "an extreme high value ... Should we do a tornado in Fray Jorge maybe?", HAZ.md:422.)
- **Tried.** Each tree level's branches read from the `haz-05` grid datastores at Fray Jorge coast and La Serena, no new run (`trials/fray_jorge/branches.py`).
- **Result.** Source branches move the total by −8 to +9 % (1.56–1.81 g); none brings Fray Jorge near La Serena. The ground-motion models move it by −30 to +28 % (1.19–2.17 g). Every interface model rises from La Serena to Fray Jorge (× 1.45–1.8): the interface lies 25 km below the Fray Jorge coast against 43 km below La Serena, so it is distance. In the in-slab only Montalva 2017 rises (1.15 → 1.87 g). Later, on a profile inland (`haz-07`), both subduction families fell alike over 50 km (interface −45 %, in-slab −47 %).
- **Decision.** No source-tree change; a check of Montalva 2017 at short distance was asked instead (see the Montalva entry). The recommendation not to run a tornado there was not kept: Fray Jorge coast and Huasco coast were added as tornado sites in `haz-07` (Q15).
- **Where.** `orchestration/HAZ.md`, Report HAZ_02, "The grid model (haz-05)", bullet "The tree branches at Fray Jorge"; Questions for Pablo Q4 and Q15; `trials/fray_jorge/branches.py`, `branches.csv`, `Fray_Jorge_coast.png`, `La_Serena.png`.
<!-- src: orchestration/HAZ.md:420-426, 433, 615, 895, 1027 -->

### 110. Rates per latitude band as the reason our interface is above the CSN's (hazard comparison, decided 3 Dec)
- **Question.** What drives our interface hazard above the CSN's on the coast?
- **Tried.** A first answer from rates per latitude band: our full-margin rates over the CSN interface per band at Mw ≥ 5, 6, 7, 8, and our branches over theirs at the sites (`trials/interface_drivers/drivers.py`, `figure.py`).
- **Result.** Pablo: "I believe you have some data, but not a real analysis." (HAZ.md:432). The claim that the Mw 5–7 rates drive the difference was wrong: each magnitude slice moves the hazard by 1–4 %.
- **Decision.** Replaced by the factor-by-factor comparison on one frame, one ingredient swapped at a time from both ends (`trials/interface_bridge/`, another record): ours is 1.17–1.46 × theirs; north of Antofagasta the rate of Mw ≥ 7 per area (+14 to +15 %) and the scaling relation (+9 to +11 %) lead, from Taltal to Constitución our tree and their zone edges (D-HAZ-12).
- **Where.** `orchestration/HAZ.md`, Report HAZ_02, "The grid model (haz-05)", bullet "What drives our interface above theirs", and "The interface against the CSN model, factor by factor"; `trials/interface_drivers/drivers.py`, `figure.py`, `drivers.png`; `docs/methods/CSN_COMPARISON.md`.
<!-- src: orchestration/HAZ.md:432, 486-498, 567; orchestration/DECISIONS.md:218 -->

### 111. Re-spreading the pruned interface weights, one third each (logic tree, decided 3 Dec)
- **Question.** After the segment moment-constrained branch went, should its weight go to its sibling under the same node, or be spread as one third each over the three remaining paths (full margin seismic, full margin moment-constrained, segments seismic)?
- **Tried.** Both weightings on the `haz-03` results (`trials/interface_bridge/tree_weights.csv`).
- **Result.** They differ by at most 4 % on the interface (Fray Jorge coast 1.33 against 1.28 g) and 3 % on the total. One third each would move weight to the full margin (2/3) and to the moment-constrained rates (1/3) with no new evidence.
- **Decision.** Levels kept: a pruned branch gives its weight to its siblings. Pablo: "Keep the levels" (HAZ.md:858). Superseded on 5 Dec by the full margin alone (D-IF-03).
- **Where.** `orchestration/HAZ.md`, Questions for Pablo Q7, "The weights after the pruning"; `trials/interface_bridge/tree_weights.csv`.
<!-- src: orchestration/HAZ.md:858, 935-948; orchestration/DECISIONS.md:118 -->

### 112. Cropping the in-slab at 50 km depth, as the CSN does (in-slab hazard, decided 4 Dec)
- **Question.** The CSN counts every event shallower than 50 km in its interface zones as interface; its in-slab starts at 50 km (bravo_2026 p. 38). Should our in-slab sources above 50 km go?
- **Tried.** The in-slab reference path with every hypocentre above 50 km removed (`trials/inslab_coast/cut.py`, 2 780 of 17 890 point sources dropped, N(Mw ≥ 5) 34.3 → 28.8 per year); the three families together (`total.py`); the tornado row `from50` in `haz-07` (`trials/tornado_rows/run.py`) and the coastal ingredients (`ingredients.py`).
- **Result.** On 26–32° S, 19 % of the in-slab weight lies above 50 km (123.6 of 639), 90 % of it from events split between classes; west of 71° W 57 %. These sources are 16 % of the in-slab rate but 18–57 % of the coastal in-slab hazard: Fray Jorge coast in-slab 1.13 → 0.48 g (−57 %), Huasco coast −50 %, Mejillones −44 %, Valparaíso −42 %; Calama and Santiago 0 to −1 %. In the total, after the interface pruning, −4 to −18 % from Iquique to Valparaíso (Fray Jorge coast 1.60 → 1.32 g). The `haz-07` row: −20 % at Fray Jorge coast, −14 % Huasco coast, −12 % Valparaíso. It overlaps with removing Montalva 2017 (each about −15 %, both −20 % at Fray Jorge coast). No in-slab hypocentre lies above the slab top already (D-IS-04), so the only choice was keep or crop.
- **Decision.** The in-slab above 50 km stays; the crop is the tornado row `from50` (D-IS-13, D-LT-09). Pablo: "ese es un error del CSN. Lo que estamos haciendo nosotros está bien, hay que colocarlas. Sí o sí. No podemos sacarla, eso sería ser falso" (HAZ.md:849); on the row: "This helps to explain why the huge difference with CSN" (DECISIONS.md:198).
- **Where.** `orchestration/HAZ.md`, "The pruned interface tree and the shallow in-slab at the control sites", the haz-07 section, Questions for Pablo Q9; `docs/methods/CSN_COMPARISON.md`, section 4; `trials/inslab_coast/cut.py`, `inslab_cut.csv`, `total.py`, `total.csv`, `total.png`; `trials/tornado_rows/ingredients.py`, `ingredients.png`.
<!-- src: orchestration/HAZ.md:618, 620, 624, 677-695, 849, 1004-1005; orchestration/DECISIONS.md:144, 198, 221; docs/LEARNINGS.md:180 -->

### 112a. Lowering the Fray Jorge coast through the segment rates (hazard trials, 3–4 Dec)
- **Question.** After the grid of 2 Dec, Pablo asked for "another elegant way to make fray jorge/los vilos hazard reasonable". Can the rate of the segment 29.9–32° S (seg3) be set another way?
- **Tried.** Three ways, each as a trial: every segment at the full margin's rate per unit area with its b (row `seg_area`); seg3's list times 0.435, the ratio of its record of Mw ≥ 7 to its fit (row `seg3rec`); seg3 merged into seg4 (fits only).
- **Result.** seg3's own fit expects 2.30 × its record of Mw ≥ 7 (8.7 expected, 3.8 observed). `seg_area`: Fray Jorge −18 to −20 %. `seg3rec`: −17 % on the segment path, −8 % of the total at Fray Jorge coast. The merged fit (b 0.899) still expects 1.85 × its record.
- **Decision.** None is the model. Two ran as trial tornado rows in `haz-07`; `seg_area` is recorded as rejected (D-IF-15). The segments left the tree on 5 Dec (the full margin alone, D-IF-03), which is what lowered that coast.
- **Where.** `orchestration/HAZ.md`, the `haz-07` section; `docs/review/AUDIT_after_result.csv` (HAZ_b-08, HAZ_b-09, HAZ_b-21).
<!-- src: orchestration/HAZ.md:781-803; orchestration/REVIEW_AUDIT.md:84 -->

### 112b. The stacked "ingredients" toward the CSN's value (hazard comparison, 6 Dec)
- **Question.** Which changes, stacked on the model, bring the coast to the CSN's published value?
- **Tried.** Three changes at the coast sites (`trials/tornado_rows/ingredients.py`): the in-slab from 50 km down, the CSN magnitudes, the CSN's subduction ground-motion models.
- **Result.** Fray Jorge coast 1.46 g against the CSN's 0.85 g. Each alone: −8.6 %, −5.4 %, +5.6 %. Stacked: 1.46 → 1.28 g, still 1.51 × the CSN (Huasco coast 1.38 ×, La Serena 1.69 ×).
- **Decision.** A trial table and figure only. None of the three is in the model; the first is the tornado row `crop_from50`. The comparison with the CSN is parked (Pablo, 11 Dec: "No need to reproduce the CSN model yet").
- **Where.** `orchestration/HAZ.md`, Report HAZ_03; `trials/tornado_rows/ingredients.py`.
<!-- src: orchestration/HAZ.md:1214-1227; docs/review/AUDIT_after_result.csv HAZ_c-12 -->

### 112c. A tornado level averaged over two bases (hazard tables, replaced 11 Dec)
- **Question.** One level, the interface "source bottom", held two rows with two bases (60 km under the seismic rates, against the reference; 60 km under the moment-constrained rates, against that row). How is its size given?
- **Tried.** Until `haz-12` the level's average was the mean of the two changes and 0. The review tried both rows against the reference, and the level split by base (dry test on `haz-08`).
- **Result.** Change of the total PGA 475 yr over the 25 sites: the old average −1.58 to +2.71 %; split, the average of the first level −1.89 to +1.47 % and of the second −0.54 to +2.60 %. Both rows against the reference would put the change of the rate model into the row (interface at Santiago centro +25 % instead of +9.5 %).
- **Decision.** Every level has one base; a level whose rows name two bases is split. The rows do not move, only the average; both levels stay under the 10 % line.
- **Where.** `orchestration/REVIEW_HAZ.md`, Report REVIEW_03, item 2; `src/psha9/hazard/tables.py` `tornado`.
<!-- src: orchestration/REVIEW_HAZ.md:245-262; orchestration/DECISIONS.md:56 -->

### 113. A regional slab plane in the mechanism test (Classification, decided 21 Nov)
Added 12 Dec (METHODS_03) from REVIEW_AUDIT, row `CAT_arch2-16`.
- **Question.** The mechanism test compares a mechanism with the Slab2 plane at the epicentre, with fixed tolerances (plane within 20°, slip within 45°). Are the interface thrusts it leaves out victims of local wiggles of Slab2, so that a plane fitted over a wider region would take them back?
- **Tried.** A plane fitted to Slab2 within 100 km of the event in place of the local one (`trials/calibration/regional.py`), with synthetic mechanisms and a one-by-one look at 8 chosen and 29 random events of Mw ≥ 6.5 (CAT_04).
- **Result.** The regional plane differs from the local one by −4° to +3° in dip, so it explains little. The thrusts left out are steeper than the slab by a median of 24°: they are not made by local Slab2 variability.
- **Decision.** The local Slab2 plane and its tolerances stay; the steep thrusts are handled by the near-pass rule (D-CLS-04; Pablo, 21 Nov: "Adopt near-pass"). A session default: no words of Pablo on the regional plane itself (his "not error, but variability" is a remark on the slab plane).
- **Where.** `orchestration/archive/CAT_4.md`, Done and Learnings; `trials/calibration/regional.py`, `mech_events_regional.csv`; `docs/methods/CLASSIFICATION.md`, rule 6.
<!-- src: orchestration/archive/CAT_4.md:52, 68, 95, 152; docs/review/AUDIT_after_result.csv CAT_arch2-16 -->

### 114. Nine segments with limits at Iquique and Baranquilla, scheme PB (interface segmentation, decided 20 Nov)
Added 12 Dec (METHODS_03) from REVIEW_AUDIT, row `CAT_arch1-40`.
- **Question.** North of Los Vilos the coupling studies show two more lows, at Iquique (20.5° S) and Baranquilla (27.7° S). Should the segmented interface have limits there too?
- **Tried.** Scheme PB: the adopted limits (19.1, 23.3, 26, 29.9° S) plus 20.5 and 27.7° S, seven segments north of 32° S; counted on the catalogue of 20 Nov (events of Mw ≥ 5 since 1964 / events of Mw ≥ 7). The session recommended it as a tornado row (CAT_03).
- **Result.** PB's northern segments hold 100–140 events each (177/14, 133/7, 109/5, 101/6, 139/8, 121/5, 285/6), too few for a b of their own; it fits only with one b shared across the north. 1922 and 1819 cross Baranquilla, and the older extent of 1877 crosses Iquique.
- **Decision.** Not used, not a tornado row. Pablo: "PB is most likely wrong, also we wont get statistics". The limits of D-IF-03 stayed; the segments themselves later left the tree (entry 58).
- **Where.** `orchestration/archive/CAT_3.md`, Addenda 1–5; `docs/methods/SEGMENTATION.md`.
<!-- src: orchestration/archive/CAT_3.md:65, 261, 265, 268, 271; docs/review/AUDIT_after_result.csv CAT_arch1-40 -->

## Not entered: items the readers were unsure about

These were found in the sources but are not clearly a path that was tried and dropped on evidence (asked and not built, a correction of single events, a psha_chile8 finding without numbers here, or still open). Listed so nothing is lost.

- (catalogue) **A third magnitude range in the no-depth shares** (CAT_02 e, 20 Nov): three ranges were computed (interface share 0.66 / 0.71 / 0.76), two kept by Pablo ("Yes, keep two"); no score compared them (`orchestration/archive/CAT_2.md:85`).
- (catalogue) **The Chile Rise inset left as is for 9 outer-rise events of 17g inside the crustal area** (Q-74, 20 Nov): no alternative was built (`orchestration/archive/CAT_2.md:83`, `trials/q74/`).
- (catalogue) **The in-slab area moved east to about 62.5° W** for the Santiago del Estero deep events (DATA_01, question 1): proposed, not built; 317 events stay outside (`orchestration/archive/DATA_1.md:63`, `docs/methods/DATA.md:59`).
- (catalogue) **The wider crustal area in the east** (to about 65° W, before DATA_03): narrowed by Pablo's drawing, not by a test; backarc weight 309.8 → 258.4 (`orchestration/archive/DATA_3.md:84`).
- (catalogue) **Depths with σ ≥ 20 km classified by the no-depth shares** (CAT_04, question 10): recommended, never built; left as a limitation (`orchestration/archive/CAT_4.md:134`).
- (catalogue) **Cabello events after 1904 with no instrumental match** (104 of M ≥ 6): not added because of the 1904 split, a rule, not a test (`orchestration/archive/CAT_1.md:78`).
- (catalogue) **The weighted mean of the converted scales**: scrapped on 18 Nov, never built (`orchestration/DECISIONS_history.md:21`).
- (catalogue) **Single-event corrections** (1821 Mw 8.2 → 7.0; 1751; 1575; Santiago 1647 moved inland, shallow in-slab Mmax 8.2 → 7.9; 1918 Copiapó; Acarí 2013): corrections of entries through the overrides file, not alternative methods (`orchestration/CAT.md`, `trials/cat_overrides/`, `trials/great_events/`).
- (catalogue) **Interface segment-limit schemes** (CAT_03 Addenda 1–5: P1, P2, P3, PA, PB, PC, GEM; 23 against 26° S): tried and dropped, but interface geometry; their folders `trials/segment_limits/` and `trials/segments_23/` are not in my list.
- (catalogue) **psha_chile8 paths listed in LEARNINGS and the CATALOGUE table** (deduplication with a magnitude criterion; constant agency offsets; the A2 correction; hand classes and a neighbour vote for unknown depths; forward fits; converting every ISC agency; a surface-wave limit at Mw 5; CERESIS σ for Cabello): dropped in psha_chile8, evidence there, no psha_chile9 trial (`docs/LEARNINGS.md:8-11, 191, 198`; `docs/methods/CATALOGUE.md:82-86`).
- (catalogue) **psha_chile8 trial variants left behind in the port** (GCMT-first, step and free-line variants of the GCMT lowering; the "own" and "other" surface-wave judges): evidence in psha_chile8 (`orchestration/archive/CAT_1.md:39`).
- (catalogue) **Scotia–Antarctic events moved from Antarctic interface to outer rise** (110 events, CAT_02): a rule change, not tested against an alternative (`orchestration/archive/CAT_2.md:73`).
- (catalogue) **The 52 events whose epicentre moved against 17g**: a check of the new location order, nothing dropped (`trials/compare/`, `orchestration/archive/CAT_2.md:84`).
- (statistics) **Persistence rule for short Mc(t) episodes** (Q-86, 27 Nov: no persistence rule). No rule was built in psha_chile9; the only number is that the margin's 5.0 step of 1990 rests on one window (1981 without it). Asked, not tested (`orchestration/archive/STATS_1.md:99`; `orchestration/DECISIONS.md:95`).
- (statistics) **psha_chile8 methods named as tried without numbers in psha_chile9 files:** an ensemble of perturbed tables, a stationarity audit, random-effects pooling of b, b averaged over floors (`docs/LEARNINGS.md:53,65`). Their records would be in psha_chile8 only.
- (statistics) **Fixed corner 9.6 (Bird and Kagan 2004)**, replaced by the Mmax rule and the Kagan corner in psha_chile8 (`orchestration/DECISIONS_history.md:39`); no evidence recorded here.
- (statistics) **A b shared by the interface segments** (random-effects mean, `trials/stats04/a_bseg.py`, 22 Nov: "it is meant only for a test"; later own / shared in the tree and out on 5 Dec with the segments). Segmentation record, not this one.
- (statistics) **Merging neighbouring segments under the moment-constrained model** (`trials/stats06_geodetic/merge.py`, 23 Nov: 14.0–18.9 expected Mw ≥ 8.5 against 7.9; Pablo: "Ok, keep the previous segments."). Segmentation record. Entered on 12 Dec as #119.
- (statistics) **Segment events and completeness by latitude band** (23 Nov perpendicular-limit trial `trials/stats06_geodetic/perp.py`: b ≤ 0.011; replaced on 27 Nov by the footprints, which moved the Mw 5.0 step by up to 36 years). A stated simplification replaced, and segment-related.
- (statistics) **Clipping seismic branches above the budget** (Q-16): never built; only seg1's 95th percentile is above it (1.37 times, 12 % of resamples) (`orchestration/archive/STATS_5.md:210`).
- (statistics) **One moment constant (9.1 against 9.05)**: a harmonisation with an 11 % moment effect, not a dropped modelling path (`orchestration/METHODS.md:93`).
- (statistics) **The normal distribution on the (a, b) covariance** instead of percentiles of the replicates: flagged as a weak link of whole sequences ("the replicates are lumpy"), not changed (`orchestration/archive/STATS_6.md:60`).
- (statistics) **Segment limit at 23° S and the northern end at the Arica elbow** (`trials/segments_23/`, 20 Nov): segmentation record. Entered on 12 Dec as #118.
- (in-slab and crustal) Arc nodal-plane split at 20° S instead of 19.1° S (1 Dec, `trials/arc_split/split20.py`): planes unchanged, arc-north weights ± 0.07; asked, not decided (PLAN.md:83, FIG.md:312), so not yet a dropped path.
- (in-slab and crustal) In-slab sources only from 50 km down (the CSN's crop, row `from50`): Q-90 is open with default (a), the weights as they are (QUESTIONS.md:28, DECISIONS.md:144).
- (in-slab and crustal) A separate Fagnano zone with the full Patagonia fit outside it (ESHM13 form), the only form giving 1879 Magallanes a source: recommended, not built; Pablo chose "Limitation honestly" (CR.md:396).
- (in-slab and crustal) FaultQuake length cap (MASCSN26): not used (D-CR-15); the evidence ("it halves Ushuaia's hazard", LEARNINGS.md:126) is from psha_chile8, with no date or trial found in psha_chile9.
- (in-slab and crustal) Fault database B (MASCSN26) as the model: kept as single-fault tornado rows; the reason given is ownership ("fault database we use only ours", HAZ.md:114), not evidence.
- (in-slab and crustal) NSHM23 rupture-plausibility filters (`src/psha9/crustal/nshm23.py`): copied, never called; not judged on evidence in psha_chile9 (CR.md:56, 391).
- (in-slab and crustal) Nodal-plane rules (two fixed N–S in-slab planes, planes mixed per cell, per-type medians): replaced in STATS (DECISIONS_history.md:48,131; LEARNINGS.md:89); no trial in these folders, left to the STATS record.
- (in-slab and crustal) The arc fit split by latitude (psha_chile8, D-STA-14, docs/methods/STATS.md "Tried and not used"): a crustal background question but a STATS record.
- (in-slab and crustal) Fault moment alternatives (coupled thickness per slip type, BEM block models) and LOFS chain lengths of 416 / ~850 km: not found in the files read; not entered.
- (ground motion and hazard) Branch rule at 5 % instead of 10 % (psha_chile8, 6 Oct → 17 Nov; DECISIONS_history.md:71): replaced, but no trial or numbers in psha_chile9 files.
- (ground motion and hazard) LLH-based weights for the GMMs (LEARNINGS.md:135, "come out nearly flat"): a psha_chile8 finding; no numbers here.
- (ground motion and hazard) Fixing the interface rate model at seismic (6.0 % spread, under the 10 % line; HAZ.md:65, 112): the rule proposed it, Pablo kept both rate models. An exception to the rule, not a dropped path.
- (ground motion and hazard) Tornado rows `hg` (Hakimhashemi–Grünthal completeness high end) and `mags` (1575, 1751): run as trial rows in `haz-07`, +0.1 to +0.4 % (HAZ.md:618); neither is among the 26 interface rows of D-IF-16, and no reason is written. `mags` went into the catalogue instead (D-CAT-26). Catalogue/statistics may own them.
- (ground motion and hazard) The local single-branch hazard check of GMM_02 Part D (`trials/gmm_sets/run.py`, `readout.py`): replaced by the `haz-07` readout because it ran 10–15 % below the full-tree mean (GMM.md:587). A check method, not a model alternative.
- (ground motion and hazard) The linear 0–1.1 g map (`runs/hazard/haz-05/figs/grid/fit_475_lin1.1.png`, HAZ.md:843): made on Pablo's request; not clear whether it was dropped.
- (ground motion and hazard) Single-fault system and fault database B (`haz-03` rows, `runs/hazard/haz-03/tables/single.csv`; HAZ.md:315-327): crustal fault modelling, owned by the crustal record; the hazard rows are the evidence there.
- (ground motion and hazard) Integration distance 400 against 500 km (LEARNINGS.md:138, "little difference"): psha_chile8, no numbers here.
- (ground motion and hazard) Graeme's "downscale" (GMM.md Question 7): still open, not a dropped path.
- (ground motion and hazard) The crustal tree run as one OpenQuake job (HAZ.md:257-262): a pitfall (shared source ids mixed the backgrounds), not a model choice.
