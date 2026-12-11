# REVIEW_CAT: review of `data_processing/` and `catalog/`

## Report REVIEW_01 REV_CAT (11 Dec)

### Done

**The numbers first**
- Provenance: 126 rows in `docs/review/CAT_provenance.csv`.
  - 8 checked against the PDF page: 6 agree, 2 do not (below).
  - 60 traced to a decision or a method note and equal to its text.
  - 32 "none", plus 10 where the rule has a source and its numbers do not.
  - 8 standard constants or formulas with no key in `REFERENCES.md`.
  - 4 data files listed as one row each, not read again (overrides, duplicates, the Ruiz and Madariaga table, the depth-error tables); 2 references not checked (the psha_chile8 note behind the six date fixes; Hausman and Wise 1977).
  - "not possible" (no PDF): abe_1982 and Frohlich 2006, both inside rows that a decision covers.
- Mismatches: 4.
- Lines: 63 removed, 55 added in 9 files of the group (`git diff --numstat`); new files `docs/review/CAT_provenance.csv`, `docs/review/CAT_reproduction.txt`, `trials/review/cat_compare.py`.
- Reproduction: **identical**. Every table and source file of `data-10`, `cat-31` and `cat-32` is byte-identical to `data-09`, `cat-26` and `cat-27`, except three comparison tables whose column headers carry the run name. Four figures differ: three carry the run name, one draws another catalogue (below).
- Tests: 16 of 16 pass (`test_catalog.py`, `test_classify.py`, `test_data_grid.py`); none added.

**The four mismatches**

| # | where | the code has | the source has | effect |
|---|---|---|---|---|
| 1 | `config/catalog.yaml` `classify.interface.antarctic.plane.poles` (the same in `catalog_band20.yaml`, `catalog_antarctic.yaml` and `config/stats.yaml`) | PB2002 pole longitudes +83.984 (AN) and +85.752 (SA) | bird_2002 p. 6, Table 1: −83.984 and −85.752 (degrees east; read on the page image) | Classes: none. The slip azimuth on the Antarctic plane is 274.9° instead of 272.9°; the mechanism misfit changes by 0.04 at most; no event changes weight (133 events on the plane, 8 with a mechanism). Plate rate at 76° W, 48° S: 19.0 mm/yr with the config sign, 20.6 mm/yr with the table sign (+8 %); whether the Antarctic budget of STATS uses it is for REV_STATS. |
| 2 | `config/catalog.yaml` `magnitude.priority` | a typed order: surface-wave scales, then GUC ML, CSN Ml, CSN Mlv, then ISC mb, NEIC mb, SJA ML | D-MAG-02 and the method note: "one converted value from the scale with the smallest scatter" | The run's own order by σ puts ISC mb and NEIC mb before GUC ML, by a tie: σ 0.230 (NEIC mb), 0.232 (ISC mb), 0.232 (GUC ML). With the order by σ, 2 477 events of Mw ≥ 4.5 would be converted from mb instead of a local magnitude (461 of Mw ≥ 5.0, 48 of Mw ≥ 5.5, 4 of Mw ≥ 6.0). The new Mw of these events was not computed. |
| 3 | `config/data.yaml` `interface.antarctic` and the files `antarctic_plane*.{csv,geojson}` of `data-09` | the old Antarctic plane: from 45.55° S, dip 30° | D-CLS-14: from 46.2° S, dip 15° | None on the model: CAT builds the plane of D-CLS-14 from `catalog.yaml`, and IF reads the plane of STATS. `interface/build.py` falls back to the DATA file if the STATS file is missing. `DATA.md` still describes the 30° plane. |
| 4 | `catalog/classify.py:reverse` (line 168) | reverse = the T axis plunges more than the P and B axes | frohlich_1992 p. 195: thrust if the T axis plunges more than 50°, strike-slip if B > 60°, normal if P > 60°, the rest "odd" | The code has no "odd" class. The docstring says so; the method note does not, and marks the paper "not read". The near-pass rule of D-CLS-04 was measured with the code's rule. |

**The values with no source ("none")**
All 32 are inherited from psha_chile8 with no decision, reference or line in a method note. Those that can move the catalogue:
- Matching: the 99th percentile of the same-event offsets that sets each window (`match.py` 337); the second-pass window 10 s / 50 km and the 2 s for two records of one source; the default 20 s / 100 km for a pair with no shared source; the five source pairs whose nearest pairs count as known pairs.
- Depths: the years in which a Centennial EHB location is its own slot (1918–1942, from 1956); the periods and the ten "documented" default depths (no document cited); a Centennial depth of 0 km is not measured; an ISC-EHB record without a quality class counts as L3; the limits of the depth-error table; the 3 km of a GCCEL depth without a reported error (below the 5 km floor of D-CAT-14; not used, all 489 GCCEL depths carry a reported error).
- Magnitudes: σ of a measured Mw (GCMT 0.08, W-phase and regional 0.10); the 0.2 taken off an untyped Centennial value (D-MAG-04 states it, no reason recorded); the settings of the relation fits (pairs, 5 time blocks, knots, slope above the knot ≥ 0.3, smallest λ 0.5); the fitted range as the 1st to 99th percentile; the σ of a relation read 0.5 below its hinge value; CSN web Ml takes the GUC ML relation and CSN Mlv the same shifted.
- Partly sourced (rule yes, numbers no): σ of Ruiz and Madariaga 0.2 (+ 0.1 for a bound), Centennial 0.25, ISC-GEM 0.2 without a listed error; the spike rule of the default depths; the offsets to NEIC Mww; the limits of the acceptance tests.
The rest are numerical details (tolerances, projections, steps); all are in the CSV.

**Checked on the page and found right**
- Centennial Ms to Mw: digiacomo_2015_b p. 40, eq. 1 (`magnitude.py` 32).
- Moment to Mw with 9.05: hanks_1979 p. 2348 and eq. 7 (M = 2/3 log M0 − 10.7 in dyne cm).
- Gardner–Knopoff windows of the acceptance tests: vanstiphout_2012 p. 9, eq. 1.
- haynie_2026 p. 1192 (their ± 15 km zone around the slab surface) and p. 1193 (their ± 20 km, not used here).
- sippl_2018 p. 5 and potin_2024 p. 486, behind the 5 km floor of the depth error.

**Method notes against the code**
- Every rule of the three rules tables (DATA 29 rows, CATALOGUE 40, CLASSIFICATION 25) is in the code or config where the note says, with these exceptions, all already recorded as resolved in the notes' "Final run" sections: the Moho fade and the Mw ≥ 8 rule are gone from the code; the 150 km Antarctic rule was still in the code as a dead branch (removed now).
- Rules in the code that no note or decision states: the "none" list above (Centennial depth 0, ISC-EHB without class, the CSN web Ml relations, the 99th percentile), and the event M ≥ 5.5 in the Ruiz and Madariaga match.
- Options of dropped methods still in `classify.classify` (`w`, `off`, `fade`, `near`, `mech`, `hard`) and in `crustal.diff`: kept, see "Clean".

**Clean (step 2)**
Removed:
- `catalog/classify.py`: the 150 km Antarctic position rule (its branch in `geometry`, the rule `antarctic` in `classify`). Its config keys were already gone, so the branch could not run.
- `catalog/magnitude.py`: the option `abe: abe1982` and the hand-typed relation of Abe (1982), the 17g method. No Centennial record reaches it (the only preferred mB values are Abe's, 47). With it go `magnitude.abe` and `magnitude.sigma.mb` in the config and the flag `converted_from_mb` (0 events).
- `catalog/magnitude.py`: the unused argument `floor` of `relations`.
- `data_processing/figs.py`: the one-use helper `layers`; `data_processing/build.py`: the test whether `crustal_classes.geojson` exists.
Kept because a trial or a figure script still imports it:
- `data_processing/build.py:slab_grid` (four scripts in `trials/data_shapes`, `trials/data_checks`).
- The arguments `w`, `off`, `fade`, `near`, `mech` of `classify.classify` (`trials/calibration`, `trials/method_review`, `figures/catalog/class_sensitivity.py`); `hard` (STATS reads the config key); `ref_scales` and `boot` of `magnitude.relations` (`trials/reference`).
- The column `an` of `class_geometry.csv`, now always False (`figures/stats/mech_common.py` and several trials read it).
- `trials/antarctic_rule/classify_cases.py` could already not run (it asserts that the config has no plane); it still cannot.

**Style (step 3)**
- The code was close to the rules already: few comments, short names, NumPy docstrings on the main functions only.
- Changed: two spacing slips (`match.py`, `locate.py`), `__import__("re")` in `catalog/figs.py`, a `dict` comprehension that copied a dict.
- Three model numbers moved from the code to `config/catalog.yaml`: `magnitude.cent_untyped` 0.2, `magnitude.sigma.rm_flag` 0.1, `magnitude.lam_min` 0.5.
- Left in the code and listed in the CSV: the 99th percentile of the windows, the 5 km window of the spike test, the 10 km step of the Antarctic plane in `classify.py` (moving it needs the same key in three overlay configs).

**Reproduce (step 4)**
- `data-10` against `data-09`: 13 of 13 tables and shapes byte-identical; 3 of 4 figures identical.
- `cat-31` against `cat-26`: 23 of 24 tables byte-identical, `catalog.csv`, `links.csv`, `relations.json` and `magnitudes.csv` among them; 5 of 7 figures identical.
- `cat-32` against `cat-27`: 7 of 9 tables byte-identical, `catalog.csv` and `classes.csv` among them; 18 of 19 figures identical. 15 748 events of Mw ≥ 4.5, 2 798 split, the same rule counts.
- The three tables that differ (`compare_17g_counts.csv`, `compare_17g_classes.csv`, `compare_17g_classes_same_events.csv`) differ in their column headers, which are the run name. The script stops at the header, so their cells were not compared one by one; they are computed from `catalog.csv`, which is identical.
- The four figures that differ: `compare_17g_counts.png`, `compare_17g_m7_changed.png` and `compare_17g_classes.png` (the run name in their labels; 0.02–0.05 % of pixels), and `data-10/figs/crustal_classes.png` (0.23 % of pixels), which draws the crustal events of the newest classified catalogue, `cat-32` now; which catalogue the figure of `data-09` used is not recorded.
- `run.yaml`: the date, the new key `code`, and in `cat-31` the five settings changed above (`abe`, `sigma.mb` gone; `cent_untyped`, `lam_min`, `sigma.rm_flag` new).

### Outputs
- `docs/review/CAT_provenance.csv` (126 rows).
- `docs/review/CAT_reproduction.txt` (the comparison file by file, the pole and scale-order checks, tests, line counts).
- Runs: `runs/data/data-10`, `runs/catalog/cat-31` (build), `runs/catalog/cat-32` (classified, on `cat-31` and `data-09`). Logs `runs/catalog/cat-31.log`, `cat-32.log`, `cat-31_figs.log`, `cat-32_figs.log`, `runs/data/data-10_figs.log`.
- `run.yaml` of `data-10` names the code `1e42ce6-dirty`, those of `cat-31` and `cat-32` `940b0bd-dirty`: a commit landed between the two runs; "dirty" is this review, not committed.
- `trials/review/cat_compare.py`: trial, not used.

### Figures to look at
- Nothing new to judge: the check figures of `cat-31` and `cat-32` are those of `cat-26` and `cat-27`.
- `runs/data/data-10/figs/crustal_classes.png` against `runs/data/data-09/figs/crustal_classes.png`: the only figure with other content (the events drawn).

### Decisions with Pablo
- Pole longitudes (question 1), 11 Dec: "Yes, correct". Done after the reruns: `config/catalog.yaml`, `config/catalog_band20.yaml` and `config/catalog_antarctic.yaml` now hold −83.984 (AN) and −85.752 (SA). `config/stats.yaml` is not corrected (REV_STATS). No run was made with the corrected sign: `cat-31` and `cat-32` carry the old one. In the next catalogue run the weights stay as they are and `mech_m` moves by up to 0.04 for the 8 events with a mechanism on the Antarctic plane (computed in memory, `docs/review/CAT_reproduction.txt`).
- On the way of working: "You are giving me an insane amount of prompts for permissions. Please reduce them". From then on the reruns, comparisons and tests ran as one script.

### Defaults taken
- Run ids by the output argument; the `run:` keys of `config/data.yaml` and `config/catalog.yaml` still name `data-09`, `cat-26`, `cat-27`, the model's runs.
- `cat-32` was classified with `classify.catalog` set to `cat-31` in memory (recorded in its `run.yaml`); no new overlay file.
- `run.yaml` now carries `code`, the output of `git describe --always --dirty` (read-only).
- The Abe (1982) option removed although its relation could still be reached by a non-Abe Centennial mB: the frozen tables have none.
- The column `an` kept, always False.
- The 17g comparisons and the column `in_domain_17g` kept, so the check tables stay identical (see Requests).
- Three numbers moved to the config; the others left in the code and listed.
- Data files are one provenance row each; their rows were not read again.
- Line numbers in the CSV are those of the files after this review; for `config/catalog.yaml` they can be off by one.
- The effect of the pole sign and the count behind the scale order were computed in memory inside the comparison script; no run was written for them.

### Questions for Pablo
1. **Pole longitudes.** Answered ("Yes, correct"), see Decisions. Open part: `config/stats.yaml`, where REV_STATS says what the sign does to the Antarctic rate (the plate speed rises 8 % at 48° S).
2. **Order of the converted scales.** The config puts the local magnitudes before mb; by scatter they tie (0.232 against 0.230–0.232), and the note says "smallest scatter". Recommendation: keep the order as it is, and say in D-MAG-02 that the order is fixed (surface-wave, local, body-wave) because local and body-wave tie and converted mb reads about 0.1 high at Mw 5.0–5.5 (D-CAT-24). Changing it moves 461 events of Mw ≥ 5.0 to another conversion and needs a trial first.
3. **The inherited numbers.** 32 settings have no source beyond psha_chile8. Recommendation: accept them as chosen values and list them in one table of `CATALOGUE.md` ("settings inherited without a reference"), with the σ of a measured Mw and the 0.2 of the untyped Centennial values named in the paper as chosen.

### Requests for other sessions
- **REV_STATS:** `config/stats.yaml` `antarctic.poles` has the same sign error (mismatch 1), which Pablo decided to correct ("Yes, correct", 11 Dec); check whether `v: 0.0182` comes from it.
- **Orchestrator, references:** `bird_2002.pdf` is Bird (2003), G-cubed 4(3), 1027, the paper of key `bird_2003` ("not read, no PDF"): one key, read at p. 6. frohlich_1992 read at p. 195. Pages to add: digiacomo_2015_b p. 40, hanks_1979 p. 2348, vanstiphout_2012 p. 9, haynie_2026 pp. 1192–1193. `hausman_wise_1977.pdf` and `pacheco_1992.pdf` are in `refs/` and still not read.
- **Orchestrator, notes:** `CLASSIFICATION.md` rule 6: the reverse type is "T axis with the largest plunge", not Frohlich's 50° (mismatch 4). `CATALOGUE.md`: state the 99th percentile of the windows, the Centennial depth of 0 km, the ISC-EHB records without a class, the CSN web Ml relations; row 34 names `magnitude.abe`, which is gone; the counts of depth-error kinds in "Depths" are those of `cat-15` (`cat-27`: 9 857 reported, 3 620 table, 204 low quality, 6 literature at Mw ≥ 4.5). `DATA.md` and `config/data.yaml` describe the old Antarctic plane (mismatch 3): either DATA builds the plane of D-CLS-14 in the final run or it builds none.
- **Orchestrator, reproducibility:** the pipeline's check figures read files outside the published model: `catalog/figs.py` and `class_figs.py` read `../psha_chile8/catalog/frozen/2026-11-17g/` (the acceptance tests run inside the 17g domain); `data_processing/figs.py` reads `trials/data_qgis/` and picks the catalogue by the highest `cat-*` folder name, which fails if that folder is a build. Recommendation: in the final run drop the 17g comparisons and run the acceptance tests on the collection box; this changes `acceptance.csv`, so it was not done here.
- **A brief for the overrides:** the 164 accepted rows of `overrides_A6.csv` were not read again against their pages. Recommendation: one short session re-reads the 39 value rows (14 Mw, 13 lon / lat, 6 depths, 6 mechanism angles) and the class hints of Mw ≥ 7.5. Five class hints rest on Pablo's own criterion (1513, 1926, 1960-12-02, 2001, 2015); five reference strings are not keys of `REFERENCES.md` ("Giesecki et al. (2004)" is `giesecke_2004`).
- **FIG / REV_STATS:** `figures/stats/mech_common.py` reads the column `an`, always False now.

### Learnings (proposed lines)
- `pdftotext` drops minus signs in tables and equations (PB2002 Table 1, Di Giacomo eq. 1): a sign is read on the page image.
- A review session runs its reruns, comparisons and tests as one script with a log; many single commands mean many permission prompts for Pablo.
- `python -m psha9...` needs the activated `psha9` environment (PROJ data are not found with the bare interpreter path).
- A number typed from a table gets its key, page and table in the config comment at once; the pole sign and the 1751 magnitude were both entry errors.

### Left to do
- The answers to questions 2 and 3; the pole sign in `config/stats.yaml` (REV_STATS) and D-CLS-14 / D-IF-10 in DECISIONS (orchestrator).
- The re-reading of the override rows.
- The 17g comparisons and the DATA plane, before the pipeline script of the final run.
- The cells of the three `compare_17g_*` tables were not compared one by one.

## Report REVIEW_02 REV_CAT (11 Dec)

Read: the code and configs of the group, `DATA.md`, `CATALOGUE.md`, `CLASSIFICATION.md`, DECISIONS, the session files `CAT.md`, `CAT_5.md`, `METHODS.md` and the archived `CAT_1` to `CAT_6` and `DATA_1` to `DATA_4` (by section and by search, not line by line), and `MAGNITUDES.md` of psha_chile8 for the origin of inherited values. No code, config or run changed.

### (a) Ours, not approved
Steps that no decision, no row of a method note and no words of Pablo cover.

Whole steps (4):
1. **Second pass and same-source merges in the matching** (`match.py:second_pass`, `same_source`): groups within 10 s / 50 km that share no source are merged; two records of one source within 2 s are one earthquake. From psha_chile8, in no note.
2. **The CSN web magnitudes borrow a relation** (`magnitude.py:relations`): CSN web Ml is converted with the GUC ML relation, CSN Mlv with the same relation shifted by its median residual. In psha_chile8's `MAGNITUDES.md`, not in ours.
3. **The reverse type of a mechanism** (`classify.py:reverse`): the T axis has the largest plunge. The note calls it "Frohlich 1992 type"; the paper uses plunges of 50° and 60° and an "odd" class. It decides which mechanisms get the near-pass rule.
4. **Equal split when no share is left** (`classify.py:classify`, line 436): an event without a depth whose bin's shares are all removed by the mechanism or the 1904 rule is split equally among the classes still allowed. Not flagged in the output; not counted.

Details inside approved rules that were never shown (10 steps of the table):
- Matching: the 99th percentile that sets each window; the default for a pair without data; the five source pairs whose nearest pairs count as known; the numbers of the lone-copy rule; the event M ≥ 5.5 and the six corrected dates of the Ruiz and Madariaga match.
- Depths: the thresholds of the spike test and the ten listed default depths; a Centennial depth of 0 km counted as unknown; an ISC-EHB record without a class counted as L3; the nearest Slab2 node within 15 km.
- Magnitudes: CSN coda magnitudes dropped only before 1990; in the conversions the smallest slope correction (0.5), the smallest slope above the hinge (0.3) and the rule that keeps a hinge only where the slope drops; a Ruiz and Madariaga range read as its middle with half the range as σ.
- Classification: on the Antarctic plane the in-slab weight goes to crustal where the mechanism rules the interface out (a session default of CAT_08; one event, 2016-12-05); the Antarctic events enter the shares of the southern bin (CAT_08 default; 108 events change by at most 0.04).

### (b) Ours, approved by Pablo without a reference (to state as our choice in the paper)
Approved in his own words:
- The interface band of ± 15 km, its sharp end at a slab top of 60 km, the sharp crustal / in-slab boundary, the near-pass rule and the factor 3.9: "keep 15 km, add that to the report"; "keep sharp"; "Sharp at the top"; "Adopt near-pass".
- Shares for events without a depth, in two magnitude ranges: "Keep shares"; "Yes, keep two". Weights not rounded: "of course dont round".
- Depth errors: the reported error with a floor of 5 km, the table where none is reported, low-quality depths last at 20 km or more: "Yes, adopt and rebuild"; "yes, apply the 20 km low-quality fix".
- The local network first only where it locates well, and the offshore and shallow exceptions: "ok" (Q-42).
- Abe's mB − 0.08 for deep events: "Yes, agree." A measured Mw first, Ruiz and Madariaga before 1976: "yes, go ahead".
- The combined reference with converted mb left 0.1 high, and the uniform dither: "yes, agree" (both).
- Agencies read, CSN magnitudes from the ISC Bulletin and the web, no mining flag, Cabello only before 1904: "yes, agree with both"; "yes, agree"; "Sure".
- The Antarctic plane (from 46.2° S, dip 15°) with no in-slab on it: "yes, 46.2 with 15°."; "dont model inslab, just interface / crustal".
- The single-event rows and the five class hints on his own criterion: "Yes, accept all"; "Correct both"; "Hay que sacar a Santiago de ese lugar"; "Centennial".
- The geometry: edge, areas, crustal classes, segment limits, inset, Vs30 800 (quotes in `DATA.md`).

Approved only in a batch on 23 Nov, with "As recommended" to a group of rows whose recommendation was "keep" (19 of the 57 steps; none was discussed singly):
- matching windows and their factors; duplicates; default depths by histogram spikes; the 50 km rule for a far local record; the order of mechanisms;
- the lowering of a lone GCMT Mw below 5.4 and the offsets to NEIC Mww; the 0.3 that leaves a CSN regional Mw out; the form of our conversions; the all-depth relation for events without a depth; the fixed order of the converted scales; surface-wave scales only to 60 km; the σ of each kind of Mw; the 0.2 taken off untyped Centennial values;
- the acceptance tests and their limits; the 50 km crustal cap; no crustal share before 1904; the Jujuy nest; the outer-rise rules; assigned depths; the DATA plane at 30° (superseded).

### (c) Possible tuning to a result
1. **The ± 15 km band.** The blind tests of CAT_02 (20 Nov) preferred 12.5 km: best score, four of five latitude blocks, and a summed interface weight of 0.99 of the mechanism count against 1.11 at 15 km, on a curve that is "flat between 10 and 15 km". Pablo kept 15 km ("We will try after fits so we see how much everything changes"), then "Yes, leaning towards 15." The argument now in the note (the interface total holds at 0.97 with the Riedel-Hornig depths) was written after that, at his request for "a simple answer of why we choose 15km". The note gives the three scores (0.240, 0.230, 0.234) and says they "cannot tell 10–15 km apart"; it does not say that 12.5 km scored best, nor the 1.11. Size: at 12.5 km interface N(≥ 5) −8 %, shallow in-slab +15 %, forearc crustal +20 %.
2. **The near-pass rule and the sharp boundary** came in the session where Pablo said "Im afraid we are overburden forearc and intraslab rates because of its weights", and both lower those rates: interface N(≥ 5) +6 %, shallow in-slab −12 %, forearc crustal −18 % (near-pass); forearc −2 % (sharp boundary). The near-pass rests on a measured ratio of 0.99 whose range is 0.58–2.0; the note gives the 0.99 without the range.
3. **The all-depth relation** (a session default of CAT_01) took the test of the Mw ≥ 5.5 rate from 16.6 % (`cat-01`, above the 15 % limit) to 13.7 % (pass). Its stated reason is sound (no depth is not shallow), and the report says the 16.6 % in one clause.
4. **The mb bias is kept because the rates are steadier with it** (D-MAG-07): removing it takes the drift from 15 % to 19 %. The judge is our own acceptance test, whose limits come from psha_chile8.
5. **The order of the converted scales** is the order by scatter measured in psha_chile8 (11–13 Nov), typed into the config; in the final run the scatters tie (REVIEW_01, mismatch 2).
6. **σ of a measured Mw**: psha_chile8 measured 0.059 (GCMT), 0.047 (NEIC Mww) and 0.11 (CSN regional) and kept 0.08 and 0.10 ("The settings stay"). My estimate of the effect on the rates: under 1 %.
7. **The 5 km floor of the depth error** is the value that puts 68 % of the differences to GCCEL within 1σ: a calibration, stated in the note.
8. **No crustal share before 1904** was made in psha_chile8 after the crustal shares of great interface events "had made most of the forearc's Mw ≥ 7".
9. **Single events that move an Mmax or a rate**, each from a read source: 1647 to Santiago (shallow in-slab Mmax 8.2 → 7.9), raised in the hazard review; 1751 and 1575, found while comparing with the CSN's magnitudes (seg1 N(≥ 8) +13 %); Aysén 1960 on the epicentre 3.2 km from the fault instead of 49 km; 1715 on the Purgatorio fault (largest weight-1 forearc event 7.0 → 7.1).
10. **Agencies and scales converted** (D-MAG-04, D-MAG-05) were chosen in psha_chile8 by looking at the heap at Mw 5.0–5.1 and the count of Mw ≥ 5.

What I did not find: a factor, shift or normalisation that forces a rate, a moment or a class total to a target; a branch in the code on a named event, id or fault (single events go through `overrides_A6.csv`, `duplicates.csv` and the six dates in the config); a value compared with a hazard level or the CSN map before it was set. The class weights of an event add up to 1 by construction and nothing else is normalised.

### Done
- `docs/review/CAT_methods.csv`: 57 steps from the inputs to the outputs. 3 published and used as published (the moment constant, the Centennial Ms relation, the Gardner–Knopoff windows of the tests; pages opened). 4 ours and not approved. 10 approved as rules with details never shown. 40 ours and approved. 19 of the 57 rest only on the batch of 23 Nov (15 of the 40 and 4 of the 10).
- Four methods are described "as" or "after" a paper and were not compared with it, so they count as ours: the offsets and the GCMT lowering (lolli_2023), the fixed order of scales (Allen et al. 2018; Christophersen et al. 2024), the inverse regression (Hausman and Wise 1977; lolli_2014), the uniform dither (Stallone and Spassiani 2026). The depth scores "after Haynie et al. 2026" share their ± 15 km zone and differ in the rest.
- `docs/review/CAT_adjustments.csv`: 52 cases. 15 chosen after a result, 5 shifts, 1 cut, 7 caps, floors or clips, 5 lookup tables or named events, 6 region or year rules, 9 fallbacks, 1 normalisation, 3 fixed numbers from a trial. Each with its size (from the session files, or "not measured"), who set it and Pablo's words.
- Of the 9 fallbacks, 3 are written in a flag or a table (the borrowed CSN web relation, the largest σ of a depth range, the borrowed share bins) and 6 are silent: no offset under 30 pairs; an ISC-EHB record without a class and a Centennial depth of 0 km; σ 0.2 for an ISC-GEM Mw without a listed error; the nearest Slab2 node; a missing depth error set to 5 km; the equal split of (a) 4.

### Outputs
- `docs/review/CAT_methods.csv`, `docs/review/CAT_adjustments.csv`. No run for the brief itself.
- After Pablo's answer to question 1: `config/catalog_band125.yaml` and the run `runs/catalog/cat-33` (addendum below).

### Figures to look at
- None made. For (c) 1: `trials/calibration/fig_why15.png` and `fig_width.png` (CAT_04), and `trials/band_width/band_width.png` with `scores.csv` (CAT_02).

### Decisions with Pablo
- Question 1, the band (11 Dec): "Yes, add twin". 15 km stays in the model; the ± 12.5 km catalogue twin is a tornado row beside the ± 20 km one. Made as `cat-33` (addendum below).

### Defaults taken
- "Approved" needs Pablo's words. A batch answer "As recommended" counts as approved and is marked as a batch, so the rows can be told apart.
- A method the note gives "as" or "after" a paper that I did not open, or that differs, counts as ours.
- Sizes are taken from the session reports as written; my own estimates are marked.
- The session files were read by section and by search; a step set in a passage I did not open would be missed.

### Questions for Pablo
1. **The band.** Answered ("Yes, add twin"), see Decisions and the addendum. As asked: the blind tests of 20 Nov favoured 12.5 km slightly, and 15 km was kept. Recommendation: keep 15 km, say in the note that 12.5 km scored best and why 15 km was kept, and add a ± 12.5 km catalogue twin as a tornado row beside the ± 20 km one (`cat-30`), so the paper shows both sides (interface N(≥ 5) −8 % at 12.5 km; interface events of Mw ≥ 4.5 +14.5 % at 20 km).
2. **The near-pass rule.** Recommendation: keep it, give the range 0.58–2.0 of the measured ratio in the note, and name the hard cut at m = 1 as the alternative (it is already a row of `figures/catalog/class_sensitivity.py`).
3. **The four steps of (a) and the details under them.** Recommendation: accept them as ours, write them into `CATALOGUE.md` and `CLASSIFICATION.md`, and count the events behind the equal split and the borrowed CSN web relations in the final run. The reverse type gets its own sentence: ours, after Frohlich's triangle, without the "odd" class.

### Requests for other sessions
- **Orchestrator, notes:** `CLASSIFICATION.md`, "Why ± 15 km": add that the best blind score was at 12.5 km and the 1.11 of CAT_02; rule 6: the range of the near-pass ratio. `CATALOGUE.md`: the all-depth relation with the 16.6 % → 13.7 %; the four papers of "as in" marked as not compared; the measured σ of GCMT and NEIC Mww beside the 0.08 and 0.10.
- **Orchestrator, DECISIONS:** D-MAG-02 does not hold the order of the scales any more (it was in `DECISIONS_full_2026-11-23.md`); D-CLS-04 does not say how "reverse" is decided.
- **REV_STATS:** `stats/depth.py` reads `classify.hard`; nothing to change.

### Learnings (proposed lines)
- A reason written after a value was chosen is recorded as such, with the test results that pointed elsewhere.
- A batch approval ("As recommended") is recorded as a batch; a row that changes a rate by more than 5 % is put to Pablo singly.
- When a default makes a failing check pass, the report says so in its own line.

### Left to do
- The counts marked "not counted" in `CAT_adjustments.csv` (they need the run tables, so a script; the brief was reading only).
- The four "as in" papers opened and compared with the code.

## Addendum (11 Dec): the interface band at ± 12.5 km, `cat-33`

Pablo, 11 Dec: "Yes, add twin". A tornado row, not the model.

### Done
- **Run.** I classified the build `cat-26` with the interface band at ± 12.5 km of the slab top instead of ± 15 km, on `data-09`. Everything else is as `cat-27`: the end at a slab top of 60 km, the mechanism rule, depth errors, the Antarctic plane. Settings overlay `config/catalog_band125.yaml`, made as `catalog_band20.yaml` was for `cat-30`.
- **Two things differ from `cat-27` besides the band**, neither changes a weight: the code is the reviewed code (REVIEW_01: outputs byte-identical), and the pole longitudes have the corrected sign (REVIEW_01: no event changes weight).
- **Class totals** (summed weights, `cat-27` → `cat-33`), with the ± 20 km twin `cat-30` beside it:

| class | Mw ≥ 4.5 | Mw ≥ 5 | Mw ≥ 6 | Mw ≥ 6.5 | Mw ≥ 7 | `cat-30` at Mw ≥ 4.5 / ≥ 6 |
|---|---|---|---|---|---|---|
| interface (all) | 4 957.2 → 4 465.0 (−9.9 %) | 2 125.9 → 1 958.4 (−7.9 %) | 398.4 → 376.4 (−5.5 %) | 183.1 → 175.5 (−4.2 %) | 88.6 → 87.0 (−1.8 %) | +14.5 % / +7.0 % |
| in-slab, shallow | 1 744.7 → 2 036.2 (+16.7 %) | 661.6 → 769.5 (+16.3 %) | 89.6 → 101.8 (+13.7 %) | 38.6 → 42.7 (+10.6 %) | 13.9 → 14.9 (+6.9 %) | −26.4 % / −18.2 % |
| in-slab, intermediate | 5 740.0 → 5 756.5 (+0.3 %) | +0.3 % | +0.3 % | +0.5 % | 0 | −0.5 % / −0.4 % |
| crustal, forearc | 588.6 → 771.6 (+31.1 %) | 232.2 → 286.2 (+23.3 %) | 39.9 → 48.7 (+22.1 %) | 14.6 → 17.5 (+20.4 %) | 3.5 → 4.2 (+19.0 %) | −38.8 % / −25.9 % |
| crustal, Patagonia | 47.6 → 48.6 (+1.9 %) | +2.1 % | +1.2 % | 0 | 0 | −2.9 % / −3.6 % |

- Arc, backarc, `outside`, the Jujuy nest, deep focus and the outer rise do not change (arc +0.2 % at Mw ≥ 4.5).
- **Events.** Every change is away from the interface. Weights change by more than 0.1 in 1 512 of 15 748 events of Mw ≥ 4.5, 50 of 986 of Mw ≥ 6, 11 of 429 of Mw ≥ 6.5 and one of Mw ≥ 7: 2024-06-28, Mw 7.1, 15.9° S (depth 19.6 ± 5 km over a slab top at 35.6 km), interface 0.74 → 0.56, crustal 0.26 → 0.44. Split events of Mw ≥ 4.5: 2 798 → 3 308. Events of Mw ≥ 7 by rule: 46, unchanged.
- Under 26–34° S the shallow in-slab weight rises by 18.5 % at Mw ≥ 5 and 13.2 % at Mw ≥ 6.5 (`cat-30`: −27.7 % and −18.1 %).
- The same script gives the numbers of Report CAT_10 for `cat-30` (+14.5 %, −26.4 %, −38.8 %, 33 of 429), so the two twins are measured the same way.

### Outputs
- `runs/catalog/cat-33` (`catalog.csv`, `classes.csv`, `class_geometry.csv`, `class_shares.csv`, `m7_by_rule.csv`, `run.yaml`; code `940b0bd-dirty`), log `runs/catalog/cat-33.log`. No check figures, as for `cat-30`.
- `config/catalog_band125.yaml`.
- The comparison ran in memory from a scratch script that is not kept (trial, not used).

### Figures to look at
- None made.

### Decisions with Pablo
- "Yes, add twin" (11 Dec).

### Defaults taken
- Run id `cat-33`, the next in sequence; on the build `cat-26`, as `cat-30`.
- The twin was made with the reviewed, uncommitted code and the corrected pole sign.
- Row name proposed for the tornado: `cat_band125`, beside `cat_band20`.

### Questions for Pablo
None.

### Requests for other sessions
- **Orchestrator:** the row needs its fits and sources before it can be a hazard row, as `band20` did: STATS on `cat-33` (an overlay like `config/stats_band20.yaml`), the interface, in-slab and crustal rows, then the hazard job. The tornado of D-IF-16 goes from 29 to 30 rows. D-CLS-03 and `CLASSIFICATION.md` (twins) get one line.
- The sizes are as large as the ± 20 km row with the other sign (forearc crustal +23 % at Mw ≥ 5, shallow in-slab +16 %, interface −8 %), so the row is worth a hazard job.

### Learnings (proposed lines)
- A bound shown on one side only reads as the limit of the choice; the twin on the other side costs one classification run.

### Left to do
- The STATS, source and hazard parts of the row (not this group).
