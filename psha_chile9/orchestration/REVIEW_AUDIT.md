# REVIEW_AUDIT: values, rules and choices set after a result was seen

Brief: `orchestration/REVIEW.md`, Phase 2, "REVIEW_AUDIT (a new session)".

## Report REVIEW_03 AUDIT (11 Dec)

Reading only. No code, config, run or other session's file changed.

**In one line.** 705 entries in the table. 292 are already in REVIEW_02. 260 are there only in part: almost always the value is listed as an approved choice, but not that it followed a result, or not what was seen. 153 are not there. Of the 153, 63 are in the model or its tornado (33 without words of Pablo), 59 are trials that never reached the model, 14 were dropped later, 17 are unclear from the lines, analysis only or figure choices.

**What the audit can and cannot say.** Everything listed is written in the session files. The audit cannot see a choice that was never written down. An entry is a place in a file, not a unique value: the same choice (the ± 15 km band, the full margin alone) appears in several files and so in several rows.

Table: `docs/review/AUDIT_after_result.csv`. Columns: `id`, `listed` (no / partly / yes, against REVIEW_02), file, lines, section, what, seen, set, kind, who, Pablo's words, where REVIEW_02 lists it, live, note. The ids below (`IS-25`) are rows of that table.

### A. New, in the model, no words of Pablo
Ordered by what they reach.

1. **The in-slab fits are 18 % below the observed rate of Mw ≥ 6.5, and were left.** `IS.md` 488–497, 570; `STATS.md` 22.
   - Seen (IS_05, 5 Dec): 0.606 fitted against 0.735 per year over the whole slab, below the 90 % interval of the plain rate (0.736–0.908); intermediate Mw ≥ 7 0.110 against 0.170. Only the northern coast matches (0.095 against 0.092).
   - Set: nothing. IS asked for a STATS check before `is-05`; `is-05` was built the same day. The orchestrator closed it ("not reopened: it is the known pre-1964 / shape limitation", DECISIONS first block), without a quote. `IS-25`, `STATS_a-03`. Question 1.
2. **The crustal rows of the model's tornado come from older runs.** `CR.md` 836, 852–866; `HAZ.md` 1125, 1137, 1250.
   - The rule (orchestrator, 6 Dec, written after the base update was known): rerun only if a crustal unit moves outside its 16–84 % bootstrap spread. Patagonia moved +18 % at N(≥ 5), inside a spread a factor of three wide.
   - Set: 14 source levels from `haz-02` (sources `cr-20`, the old ground-motion set `fit`, 21 sites), the single-fault rows from `haz-03`; three crustal ground-motion levels left out; the four sites added on 4 Dec have no crustal source rows. `CR_d-20`, `HAZ_c-05`, `HAZ_c-06`. The final run rebuilds everything, so this is a request, not a question.
3. **Two moment constants inside one branch set.** `CR.md` 300, 486. SHERIFS uses log M0 = 1.5 Mw + 9.1, our code and the inversion 9.05: 12 % in moment for the same slip budget, and the two methods sit at 0.5 / 0.5. Found by the audit of 30 Nov and left ("SHERIFS runs unchanged by rule"). `CR_b-43`, `CR_c-16`. Question 2.
4. **CSN events of Mw ≥ 6 without a match were not brought in.** `CAT.md` 161–173, 218. 80 events that are in ours without an Mw (77 ISC-GEM events of 1904–1963; interface weight 9.0, of it 0.61 at Mw ≥ 7 after 1905), 86 CERESIS events of 1904–1963, and four of Mw ≥ 7 (1687 Mw 8.0, 1847, 1923; 1919 is 420 km away in ours). The table Pablo answered ("Yes to all recommendations.") has no row for them. `CAT_main-15`.
5. **Historical events on whole-degree points left where they are.** `CAT.md` 335–344. 1784 Arequipa Mw 8.4, 1520 Mw 7.4, 1817 Mw 7.0 (in-slab "by the point alone"); the check was limited to Mw ≥ 7 by the session. `CAT_main-18`.
6. **The moment-constrained interface list is built on the full catalogue, not the declustered fit.** `archive/STATS_5.md` 154–156. On the declustered fit the corner grows (seg6 10.7) and seg1 "cannot be reached". Session default. `STATS_b-15`.
7. **The in-slab pattern shifts the shallow rate north.** `IS.md` 487, 588. Against the observed rate at Mw ≥ 5 the pattern holds +9 % north of 30° S and −10 % south. The reason given is "likely", and "not checked". `IS-24`.
8. **Three depth alternatives dropped on the session's own blind tests.** `archive/CAT_4.md` 52–54, 157. No shift of Slab2 toward the regional relocation; no correction of our depths toward it (ours are 2–10 km shallower); the local slab plane with its hard tolerances (20°, 45°) kept. `CAT_arch2-13`, `-14`, `-16`.
9. **Details of the inversion found by the audit of 30 Nov and kept.** `CR.md` 244, 391, 487–488.
   - Leonard 2014 is written as the floating-rupture scaling whatever the branch's law.
   - Two Liquiñe–Ofqui traces north of 38° S are fitted against the southern target and booked to the arc north.
   - Of two solver fallbacks, the one that returned N(≥ 6) 0.032 "like the other branches" was kept, not the one that gave 0.092 (may be unused since the annealed solve).
   - `CR_c-17`, `CR_c-18`, `CR_b-26`, `CR_a-27`.
10. **"The coupling set 0.6–1.0 is not excluded by the catalogue"** rests on a 16–84 % interval of 3.79 weighted events; the level was the session's. By its own table ψ 1.0 is above the bound of one of the three laws (0.92). The reading stands in D-CR-19. `CR.md` 676–698. `CR_d-07`, `CR_d-09`.
11. **No tornado row for two crustal choices whose effect was known:** the 22 other faults as single sources (the region at 2.40 against 1.79 of the fit) and single-subsection ruptures. `CR.md` 428. `CR_b-45`.
12. **The rows "b shared" and "b of the margin" left the tornado** as a consequence of the segments leaving. DECISIONS (D-IF-16) lists them under Pablo's "bad fits" sentence, which names three other rows. `IF.md` 1701–1702. `IF_c-11`.
13. **Single events left as they are:** 1913-08-06 keeps a depth of 25 ± 20 km although in-slab by the literature; three entries for 1600-02-19 (Mw 7.9, 7.1) may be duplicates; 1946-08-02 left by rule although interface in metois_2014. The last two are attributed to Pablo (Q-80, 22 Nov) without a quote. `CAT_arch1-31`, `-35`, `-36`, `DEC_arch-22`.
14. **Seven completeness alternatives "tried and not made tornado rows"** (Stepp, change points, Ogata–Katsura, tables on declustered catalogues, and others): the archive gives no number, and the id (D-STA-14) is gone from DECISIONS. `DEC_arch-62`.
15. **Smaller.**
    - Tolerances set where the comparison passed: the 1 % of the run-14 reproduction test (`CR_a-18`); the 20 % of the Contreras & Boroschek figure readings, with Fig. 6 used because Fig. 9 reads 10–20 % high (`GMM-20`); the "byte-identical" check redefined to pass (`IF_a-21`).
    - GCMT centroid depths never used (`DEC_arch-13`).
    - The rule "a rupture is dropped only for an unreasonable length" (D-CR-12) has no code (`CR_d-25`).
    - Marga Marga's range 0.4–0.6 mm/yr has no source (`CAT_arch2-36`).

### B. New, in the model, decided by Pablo in his words
REVIEW_02 lists most of these as approved choices; what is new is that they were decided with a result in hand.

1. **No declustered rates in any tree.** `HAZ.md` 119, 206–210, 300–303, 897–898. On 30 Nov the level stayed at 0.5 / 0.5 ("keep one -level."); on 1 Dec, after the tornado (29.1 % interface, 19.6 % in-slab), it left: "It is settled no declustering for rates, yes for spatial field". Effect: interface +4.1 % at Santiago, its 5th percentile +10 %. Kept on 3–4 Dec after the CSN's declustering was measured at −16 % on our interface. `HAZ_a-14`, `HAZ_a-15`, `HAZ_b-20`.
2. **Fault database A alone**, although the level spreads 59.8 % (the 10 % line says branch): "fault database we use only ours." `HAZ.md` 74, 114. `HAZ_a-18`.
3. **Magnitudes kept after the comparison with the CSN's (3 Dec):** 1513 at 8.70 (CSN 7.7), 1877 at 8.85 (8.6), the 1960 foreshock at 7.8 (8.6); Centennial before the ISC-GEM proxy; our conversion from 1976. "Yes to all recommendations." Sizes −0.2 %, +0.4 %, N(≥ 8) −1.5 %. `CAT.md` 144–159, 179–186, 208–212. `CAT_main-13`, `-14`. (Keeping our conversions against the CSN's Mw, N(≥ 8) −19 %, is `CAT_main-09`, listed in part.)
4. **In-slab rates on 26–32° S left after they came out 2.1 × the CSN's:** "obvio que tenemos mas tasas porque estamos agarrando el shallow. Y ademas no estamos declusterizando". `HAZ.md` 850. `HAZ_b-19`.
5. **1600-02-28 Mw 8.1 stays interface** although located at Huaynaputina over a 119 km slab: "An eruption is impossible to cause an 8.1. They can be related, but an 8.1 IS an event on its own". It is now an own-criterion row, and not among the five REVIEW_02 names. `archive/CAT_4.md` 51, 133. `CAT_arch2-10`, `CAT_main-25`.
6. **The interface top at the western edge; the 0 / 10 km row scrapped** (the budget is about 10 % above a 10 km top): "scrap the 0/10 z0 branch". `archive/DATA_1.md` 57. `CAT_arch2-28`.
7. **San Ramón retraced, 44.4 → 26.8 km** (Mmax about 7.1 → 6.9): "I want the CHAF trace". `archive/DATA_2.md` 87. `CAT_arch2-34`.
8. **Other, each one line:**
   - Taitao events "keep them by the rule", triple-junction events "limitation" (`CAT_main-07`, `-08`).
   - Depths with σ ≥ 50 km still classed by depth: "Ok leave as is, you are right" (`CAT_arch2-20`).
   - The arc polygon of the depth rule: "Keep the freeze"; "But leave the arc polygon as the new" (`CAT_arch2-43`).
   - Faults compared with the whole region: "Whole region, but forearc faults against inland forearc seismicity" (`CR_a-15`).
   - The gap in the in-slab depths read as made by the band: "Yes, agree" (`CAT_arch1-24`).
   - No uniform mixture in the in-slab pattern, and own b per in-slab class: attributed, no quote (`IS-11`, `DEC_arch-75`).
9. **The segments (tornado rows now):** the limits changed after 32–26° S failed its check (17.1 fitted against 9.8 observed); seg3 and seg4 kept at twice their record ("It is what it is."); own b ("Great the results looks good"); merges not taken ("Ok, keep the previous segments."). `STATS_a-08`, `-10`, `-26`, `-27`, `STATS_b-09`.

### C. New: the criterion changed after a result
1. **How the interface rate models are judged** (`IF.md` 606–663, 734–760, 1258–1274, 1412). The decision (the full margin alone) is Pablo's and is in REVIEW_02; the path is not.
   - The seven segments were in band on every check in use. They "fail, severe" on five scores written in the audit of 5 Dec (rank 62 of 64).
   - The severity scale was written after the results, and "what raises the hazard" is part of "severe".
   - The band check was replaced by the scores once both segmentations passed it ("The scores below separate the models; the band does not").
   - The columns fitted before 1990 are the first evidence in IF_08 and are set aside in IF_09 ("a period rich in large events").
   - The best-scoring model of all (two units, +4.5 against +3.5 for the full margin) was set aside on another ground ("pretty silly").
   - Listed in part: the full margin is judged on its summed record; the per-unit check that failed the master segments was not applied to it (10.5 hypocentres of Mw ≥ 7 expected south of 39.5° S against 1.75 observed).
   - `IF_b-02`, `-03`, `-04`, `-29`, `IF_c-06`, `-23`.
2. **The bias test of the ground-motion sets is on the set, after the test per model failed.** `GMM.md` 231, 446, 530–541. Per model, one model passes per case (interface Mw ≥ 6.5: Abrahamson–Gülerce alone; Parker and Zhao 2016 would not). It was withdrawn; the set-level test came on 5 Dec, and the chosen sets pass it (in-slab SA 1.0 at −0.17 ± 0.18). Pablo's "Keep the rule" is on the rule as it stands. `GMM-10`.
3. **The synthetic check of the uncertainty methods is read on a subset.** `archive/STATS_6.md` 75, 104–113, 357. The criterion written before the run was coverage "near 90 %". On all catalogues whole sequences cover 0.28–0.83 at N(≥ 5); the conclusion and the paper draft ("84–100 % of cases") use the most clustered quarter, where the real units lie. `STATS_b-23`, `-24`.
4. **The record check was read two ways** (listed in part). `HAZ.md` 780, 804, 914–930. The moment-constrained segment lists fail at P 0.015 and leave; seg3's seismic fit at Poisson P 0.026 "passes with dispersion" and stays. `HAZ_b-11`.
5. **Smaller:**
   - The trial of 4 Dec ranked the segment rules by the likelihood when the two scores of the brief disagreed (`IF_a-24`, `-26`, `-29`).
   - The S-test set aside for the paired gain in the pattern test (`IS-07`).
   - A recommendation changed "because Pablo's criterion is now the second one, not because the numbers changed", not adopted (`STATS_b-27`).

### D. New: trials and paths dropped (never in the model)
73 rows. The ones that were aimed at a hazard value or at the CSN's total:
- **Three ways to lower Fray Jorge and Los Vilos** (`HAZ.md` 781–803), after "another elegant way to make fray jorge/los vilos hazard reasonable": the margin's rate per area on the segments (Fray Jorge −18 to −20 %), seg3's list × 0.435 (its record over its fit), the merge of seg3 into seg4. Two became tornado rows, none the model. `HAZ_b-08`, `-09`, `-21`.
- **The switch at Mw 7** (`IF.md` 432–435, 553–564): recommended by the session; it is also the rule that lowers the high coast (Fray Jorge −16 %). Rejected by Pablo ("Es horrible tu corte a la magnitud 7"). `IF_a-23`, `-27`.
- **Coupling 0.7 and whole-unit ruptures on the six units** (`IF.md` 1433–1451): the report says "Both variants were chosen after seeing the record". Pablo: "No." `IF_c-13`, `-14`.
- **The "ingredients" toward the CSN's 0.85 g** (`HAZ.md` 1214–1227) and **the backbone**, judged by whether it lowers the coast ("doesnt helps much"). `HAZ_c-12`, `GMM-27`, `-28`.
- **Crustal:** the inversion target "fit minus the other faults" ("mine and not in any published method", after "I think you are making things up"); the sharing of the arc slip rate, whose rule changed after the first trial gave 1.08 of the fit (then 1.40); the declustered target of 30 Nov (approved "Ok, go", gone later, with no line saying when). `CR_a-29`, `-30`, `CR_d-14`, `CR_c-10`.
- **Statistics:** "Year blocks" decided by Pablo on 27 Nov and reversed after the synthetic check (`STATS_b-25`).

### E. Listed in REVIEW_02 only in part: what is missing, where it matters
- **Interface band ± 15 km.** REVIEW_02 quotes the trial of 20 Nov. The trial of 21 Nov is stronger and is not quoted: 12.5 km best (Brier 0.230), chosen in six of seven folds, and a constant weight (0.226) beat every width. `archive/CAT_4.md` 45–47.
- **Arc and backarc polygons** were redrawn by hand after a map of the reverse events inside the arc (reverse weight in the arc 9.0 → 2.0; backarc Mw ≥ 4.5 weight 309.8 → 258.4). `archive/DATA_3.md` 39–40, 83–84.
- **Segment limits and the northern end:** reopened because the northern segment had 13.4 observed against 8.0 fitted at Mw ≥ 7; 26° S kept, not the 25.4° S of the papers, "so that the segment is large enough to fit". `archive/CAT_3.md` 65, 315.
- **"Mw ≥ 8 without a depth is interface"** was made from three events; 1821 went Mw 8.2 → 7.0 ± 0.3 with a σ that is the session's own. `archive/CAT_1.md` 77.
- **The moment-constrained list:** its Gaussian replaced a box that failed the record (18.1 expected against 7.9 observed at Mw ≥ 8.5, P 0.007 → 11.9, P 0.16). In the same step the filling magnitude went from Strasser inverted to direct (0.2–0.4 lower), with no words of Pablo. `archive/STATS_5.md` 61, 83–88. REVIEW_MOMENT has this.
- **Antarctic coupling:** the start in 1964 leaves out three Mw ≥ 6 events of 1960–1963 (0.22 with them); no tornado row. `IF.md` 1574–1578, 1704.
- **In-slab kernel:** the old n 3, power 1.5 was inside the interval of the best in 45 of 45 panels; the criterion was narrowed to one surface. `IS.md` 501–517.
- **The 10 % line** was left in both directions after the spreads were seen: the uncertainty method fixed at 27.1 % (with the measure changed), the rate model kept a branch at 6.0 %, the segment geometry out at −26 to +28 %. `HAZ.md` 60–65, 97–113; `IF.md` 1669.
- **Thingbaijam out:** at the edge of the session's own rule (−0.8 to −1.0σ against "more than σ"); on the plain kept area all three relations come out negative (−0.42, −0.36, −1.90); the trimming used is that of one of the relations under test. `HAZ.md` 956–979.
- **Ground-motion sets:**
  - the successor screen removes Zhao 2006 (first unscreened) hours after the session had recommended taking it, on criteria then "not read";
  - with the likelihood alone Montalva comes back, an alternative REVIEW_02 does not name;
  - trends and near-source bins were left out of the rule because every model fails them.
  - `GMM.md` 198–230, 446, 784.
- **Crustal:**
  - single-subsection ruptures were chosen because they moved the inversion from 0.76–0.80 to 1.02 of the fit (later found to be a relabelling, and replaced);
  - the class b was kept although the inland forearc fit then expects 6.5 events of Mw ≥ 6 against 2.9;
  - the CSN row "slip rates as reported": 126 of 166 are back-calculated and 33 borrowed.
  - `CR.md` 404, 590, 922–923.
- **Crustal step 7.5 from 1905:** written after the arc fit expected 0.6 old events against 1.8 observed; Patagonia then fails Mw ≥ 7.5 (0.04 against 1.42), and the override proposed for the 1949 doublet was not taken. `archive/STATS_2.md` 61–70.
- **The search itself:** what to review next was ordered by the distance to the CSN's total (`HAZ.md` 626–647, 1007–1012). The same lines keep several choices that hold the hazard up (floor 5.0, in-slab above 50 km, Strasser, no declustering).

### F. Files that disagree (noticed while reading; not asked)
- `CAT.md` 163 says the 0.61 weighted events of Mw ≥ 7 after 1905 do not touch the fit ("Mw < 7 counts only from 1964"); line 170 says Mw 7.0 counts from 1905.
- DECISIONS D-CAT-23 says "No Mw ≥ 8 rule"; D-CLS-06 and D-CAT-24 still name the rule.
- D-CAT-26 says the CSN magnitudes are a tornado row; D-IF-16 defines the row `mags` as 1575 and 1751 at their old magnitudes.
- 1751 is lomnitz_2004 p. 370 in `HAZ.md` and p. 371 in DECISIONS. For Santiago 1647, `HAZ.md` says p. 370 "gives no coordinates"; D-CAT-27 cites that page for the place.
- The `hg` row: +0.1 to +0.4 % in the trial, −0.0 to −0.25 % in `haz-12` ("I did not trace the sign"); +0.8 / +1.2 % at `IF.md` 1878, −0.4 / −0.5 % at 2016.
- Two quotes of Pablo that REVIEW_HAZ uses ("I guess we're choosing MW 6.5"; "Montalva would appear again in the mix…") stand only in `docs/methods/GROUND_MOTION.md` 261, 263, not in `GMM.md` or DECISIONS.
- The implied coupling: 0.33–0.35 at `CR.md` 410, 0.41 / 0.31 / 0.25 in the CR review table. Liquiñe–Ofqui faults over fit, same branch: 1.54, 1.76 and 1.79 on three bases (`CR.md` 681, 785).
- Sources behind values, marked in the lines as not read or from memory: Mendoza et al. 2015 (Fagnano 5.9 mm/yr, no reference row); the sliver rate 6.5 mm/yr; the reference entries bird_2003, maldonado_2021, gebco_2025; the Puerto Williams coordinates ("from memory, to check").

### Done
- Read line by line: `IF.md` (2 038 lines), `IS.md` (686), `CR.md` (954), `STATS.md` (271), `CAT.md` (757), `GMM.md` (855), `HAZ.md` (1 882) and the 17 files of `orchestration/archive/` (3 028 lines).
- How: not by me alone. I split the lines into 18 blocks and gave each to a separate reader (a Claude sub-session) with one written brief, `trials/review2/audit/READER_BRIEF.md`. Each reader read every line of its block in order, and checked each entry against the REVIEW_02 report and tables of its group and against DECISIONS. Each confirmed the lines read; none reported a line it could not read.
- I merged the 18 lists, read the 153 new entries in full and the 260 partial ones in short form, and checked eight items against the source lines myself (A 1–4, B 1, C 1–3): all matched. The other entries rest on the readers.
- Counts by file: `CR.md` 153 entries, `HAZ.md` 103, `IF.md` 94, the archived DECISIONS 94, the archived STATS files 72, the archived CAT and DATA files 96, `GMM.md` 32, `IS.md` 30, `CAT.md` 19, `STATS.md` 12.

### Outputs (run ids, paths)
- `docs/review/AUDIT_after_result.csv`: 705 rows.
- `trials/review2/audit/` (trial, not used): `READER_BRIEF.md`, `parts/*.jsonl` (the 18 lists), `merge.py`, `list_no.txt` (the 153 new entries in full), `list_partly_short.txt`.
- No run.

### Figures to look at
None.

### Decisions with Pablo (in his words)
None in this session.

### Defaults taken
- "After a result" read widely: a value kept after a comparison counts, and so does a criterion. In doubt, the entry is in, and its note says "in doubt".
- "New" means REVIEW_02 does not list it. "Partly" means REVIEW_02 names the value but not that it followed a result, or not what was seen.
- Trials, dropped paths and figure choices are listed too (the brief asks for completeness); section D separates them.
- "In the model" is what the lines read say, not the code or the configs.
- For an entry that belongs to another review group, "not listed" rests on a search of that group's report and tables, not a full read.
- The table sits in `docs/review/`, beside the other review tables.
- The reading was split among parallel readers; the brief they followed is kept.

### Questions for Pablo
1. **The in-slab shortfall at Mw ≥ 6.5 (A 1).** Now: the fits give 0.606 per year against 0.735 observed (−18 %), and the orchestrator closed it as a known limitation, without your words. Recommendation: keep the fits (their shape is set by Mw 5–6, D-STA-05 and D-STA-16) and say the 18 % in the in-slab note and the paper. The alternative is the STATS check that IS asked for on 5 Dec.
2. **The two moment constants (A 3).** Now: SHERIFS 9.1, the inversion 9.05, 12 % in moment between the two halves of the fault tree. Recommendation: leave SHERIFS as published and state the 12 % in the crustal note; it is small beside the spread of the coupling set.

Everything else in A is small, or a request below.

### Requests for other sessions
- **Orchestrator, the final-run brief:** every crustal tornado row rerun on the final sources, with the model's ground-motion set and all sites; no row reused from `haz-02` / `haz-03` (A 2).
- **Orchestrator, DECISIONS:**
  - the disagreements of F (the Mw ≥ 8 rule; the `mags` row; the page of 1751 and 1647);
  - D-IF-16, the two b rows and the reason given for them (A 12);
  - when the declustered inversion target of 30 Nov was dropped (D-CR-18);
  - what became of D-STA-14;
  - the two quotes that stand only in `GROUND_MOTION.md`.
- **REV_CAT:**
  - `CAT.md` 163 against 170: do the 0.61 weighted events of Mw ≥ 7 after 1905 count in the interface fit (A 4)?
  - the three 1600-02-19 entries (A 13);
  - 1600-02-28 among the own-criterion rows of the 39 (B 5).
- **METHODS_03, to state as chosen after a result:**
  - `CLASSIFICATION.md`: the trial of 21 Nov for the band; the polygons redrawn after the events were seen.
  - `STATS.md` note: the synthetic check as read on the most clustered quarter (C 3); the crustal step from 1905 and the Patagonia check.
  - `INTERFACE.md`: the path of C 1, and that the full margin was not put to the per-unit check; the Antarctic window.
  - `INSLAB.md`: the 18 % of A 1; the north / south shift of A 7; the 45 of 45.
  - `CRUSTAL.md`: A 3, A 9, A 10; how the CSN row's slip rates were restored.
  - `GROUND_MOTION.md`: the per-model bias test that was tried (C 2); the likelihood-alone alternative.
  - `HAZARD.md`: the levels kept against the 10 % line.

### Learnings (proposed lines)
- A report that changes a criterion says so in one line: the old one, what it gave, the new one.
- A value kept after a comparison is a decision: write "kept, after seeing X", with the number.
- "Not reopened" by the orchestrator needs Pablo's words when the gap is outside the spread.
- A tornado row taken from an older run is named as such in the table it appears in.

### Left to do
- Nothing half done.
- Not read, because the brief does not name them: `CSN.md`, `BEM.md`, `FIG.md`, `METHODS.md`, `CR_handoff_multifault.md` (the trials of 18–24 Nov that set the thickness, the jump and the filter), `CAT_handoff_csn_homogenisation.md`, `HANDOFF_part2.md`, `DECISIONS_history.md`, `WORKLOG.md`. The first report of IS_05 (the 20 km floor proposal) was replaced on 5 Dec and its numbers are in no file.
- The 705 rows are not merged into unique choices.
- The 260 partial entries were read in short form (the first lines of each); the 292 listed ones were not re-read.
