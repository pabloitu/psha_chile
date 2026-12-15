# FIXES: the audit's findings, fixed in one round

Session file. Brief FIXES_01, one part per session; each session reports below under its own heading.

## Brief FIXES_01 (orchestrator, 14 Dec)

The audit (`orchestration/AUDIT_FINAL.md`, report AUDIT_01; lists in `runs/audit/audit-01/`) found the problems below. Pablo's decisions are DECISIONS items 27–32 (14 Dec). Read the audit's top ten and those items first.

**Rules for every part:**
- The grid and the disaggregation of step 4 (`haz-24`, `haz-25` and the grid without faults) are running. Nothing here may change what they read while they run: no change to `config/`, the source runs or the code the chain imports until REV_HAZ says the step-4 tables are written, except where a part says otherwise.
- The fault research (`orchestration/FAULTS_RESEARCH.md`, session FAULTS_01) is running in `runs/faults/faults-01/`. Do not touch that folder. The crustal model is not changed in this round: the fault decision waits for that research (item 27).
- Sessions never run git; give Pablo the commands at the end. Tests for every code change. New run ids for every rebuilt table. Write in your own session file and here.
- Method notes: fix every row of `runs/audit/audit-01/numbers.csv` marked "moved" or "reversed" in your notes, and every disagreement in section 4 of your `runs/audit/audit-01/part1/*.md`, to the final runs (`haz-22` and the runs it reads). Where a number is from an older run and is kept as history, say which run.

### REV_CR
1. **The double count (audit finding 5):** `src/psha9/crustal/build.py:155-160` adds a unit that is both class and region twice (every Magallanes–Fagnano rate to Patagonia). Fix it, with a test that counts each unit once. Rebuild only the crustal tables (no sources, no hazard: the hazard files are right). Give Patagonia's ratio to its fit (the audit gives 3.4, not 5.8) and the Patagonia count test again.
2. DECISIONS item 24 rests on 5.8: write the corrected numbers in your report; the orchestrator restates item 24.
3. Notes: `CRUSTAL.md` and `SHERIFS_setup.md`, as the rules say; leave the fault-model choices as they are (the research may change them).

### REV_STATS
1. **Completeness (item 30, measure only):** the margin's Mw 5.0 step with at least 200 bootstrap samples per window and 20 seed sets (the audit's script `runs/audit/audit-01/work/stats/mc_seeds.py` is a start); also a step rule that one window cannot set (state its reference). Report the years each gives, and the interface and in-slab N(≥ 5, 6, 7, 8) under each, against the final fits. Change nothing in the model.
2. The corner-lowering branch still in `stats/geodetic.py:96-97` (audit): say whether it is read by anything; remove it only if nothing reads it, with a test.
3. Notes: `STATS.md` as the rules say.

### REV_HAZ
1. **Quantiles (item 29):** `hazard/combine.py:79` to OpenQuake 3.26's rule (cumulative weight, `hazardlib/stats.py:213`), with a test against OpenQuake on one family. Only after the step-4 tables are written; then recompute the fractile tables of `haz-22` (new tables beside the old, not over them) and give the change at the 25 sites.
2. **Kuehn 2020 as a tornado row (item 28):** interface row `gmm_kuehn` (Kuehn 2020 alone in place of the three-model set) at the 25 sites. Run it after step 4 or on a machine step 4 leaves idle; do not slow the grid or the disaggregation.
3. **Tornado base (audit finding 7):** `HAZARD.md` states that the tornado rows are measured against the reference path, not the tree mean, with the difference per family (`runs/audit/audit-01/part3/reference_vs_tree.csv`).
4. **Mw above 9.5 (item 31):** in `INTERFACE.md`, the range of Allen–Hayes 2017 (Mw 7.1–9.5, p. 1245), the extrapolation above it, the share of the coast's hazard from Mw > 9.5, and that Strasser 2010 still enters the moment-constrained Gaussian (σ, area magnitude) and the master units' filling magnitude until the next rebuild, where item 32 moves both to Allen–Hayes.
5. Notes: `HAZARD.md`, `GROUND_MOTION.md` (D-GMM-06 and the Kuehn choice as "chosen after a result"), `INTERFACE.md`, `CSN_COMPARISON.md`, as the rules say.
6. The final disaggregation (`haz-25`), when in: refresh the audit's Part 5 scenarios (mean Mw, distance, ε at Huasco coast and Fray Jorge coast) in your report.

### REV_CAT
Notes only: `CATALOGUE.md` (with its magnitude sections), `CLASSIFICATION.md`, `DATA.md`, as the rules say; in particular the Centennial Ms converted up to 1975, not "before 1964" (`config/catalog.yaml:184`); the 9.1 moment constant against 9.05; `refs/weichert_1985.pdf` is Weichert 1980 (rename the reference in the notes, not the file); the classification effects chosen after a result with their final-catalogue sizes; Haynie et al.'s scores read as probabilities (state it, with pp. 1192, 1194).

### REV_SRC
Notes only: `INSLAB.md` and `INTERFACE_SEGMENTATION.md`, `SEGMENTATION.md` and the source parts of `INTERFACE.md` that REV_HAZ does not cover, as the rules say; the in-slab shortfall against the properly resampled interval (audit).

### Orchestrator (after the reports)
Item 24 restated; DECISIONS' 6 Dec block (scaling 0.5 / 0.5) marked as superseded by item 26; `SNAPSHOT_2026-12-13.md` updated from `numbers.csv`.

## Report FIXES_01 (REV_CAT)

**In one line:** the three notes (`CATALOGUE.md`, `CLASSIFICATION.md`, `DATA.md`) are brought to the final runs (`cat-40` / `cat-41`, twins `cat-43` to `cat-45`, `data-12`), every "moved" row of the audit and every disagreement of its section 4 answered; notes only, nothing the grid reads was touched.

### Done
1. **The 46 "moved" rows of `numbers.csv`** for my notes (16 CATALOGUE, 16 CLASSIFICATION, 14 DATA; none "reversed"): each number now carries the final run's value and, where the old one is kept, the run it came from. The final values were read again from the runs today (counts, kinds, depth errors, merges, acceptance tests, class totals, twins); they agree with the audit's.
2. **Section 4 of `part1/CATALOGUE.md`, `CLASSIFICATION.md`, `DATA.md`:** every row answered in the note (corrected, or stated with its reason). The ones the brief names:
   - **Centennial Ms.** The relation of Di Giacomo et al. is used for every Centennial Ms before 1976, not "before 1964" (`magnitude.pre76`). 23 events of 1964–1975 (Mw 5.7–6.9; 21 Ms and 2 untyped) take it, among them 1972-02-09 (Mw 6.0), one of the five events behind the Antarctic coupling. With our ISC MS relation they would be +0.07 to +0.18 higher (the audit's measure). Corrected in section 1, row 11 and the limitations; D-CAT-15 still says 1964 (flag 9).
   - **The moment constant.** The catalogue's reference Mw is the Mw GCMT lists, which follows 9.1; Hanks and Kanamori's constant, and D-MAG-02's "every stage", is 9.05. The catalogue's Mw sit 0.033 below the 9.05 convention (11 % in moment). Stated at the head of "Magnitudes", in the limitations and as flag 12. No number changes.
   - **Weichert.** None of my three notes cites it. `docs/REFERENCES.md`, row `weichert_1980`, said "no PDF": it now names `weichert_1985.pdf` and says the file is the 1980 paper (first page read: BSSA 70(4), 1337–1346, August 1980). The file is not renamed. The notes that cite it (STATS, CSN_COMPARISON) are REV_STATS's and REV_HAZ's.
   - **Classification effects chosen after a result, on the final catalogue** (the audit's reruns of `cat-41` in memory), now in section 0 and in rows 15–18:

     | choice | at Mw ≥ 5, forearc crustal | the note said |
     |---|---|---|
     | sharp crustal / in-slab boundary, against Haynie's ± 20 km ramp | −10.5 % (shallow in-slab +3.7 %) | −2 % (+1 %) |
     | band ends sharply at a slab top of 60 km, against a 55–65 km fade | −5.7 % (−20.5 % at Mw ≥ 7); 121 events by ≥ 0.1 | "< 0.5 %", 81 events |
     | near-pass rule, against a hard cut | −13.6 % (shallow in-slab −10.2 %, interface +5.8 %) | −18 % (−12 %, +6 %) |
     | weights not rounded | +13.8 % | +16 % |

     Three of the four lower the forearc crustal rate, the direction Pablo asked about on 21 Nov. Why the sharp boundary measured −2 % then was not found.
   - **Haynie et al.'s scores read as probabilities.** Stated in a new paragraph of section 0 and in "Idea", with what we take and what we leave out. Read on the page for this (pp. 1192–1194): they assign each event the class with the highest score (p. 1192); their intraslab score "lacks a logical framework" (p. 1194), and ours is that same remainder; their seismogenic-zone term, the Moho ramp and the Kagan-angle term (p. 1193) are not in our code; depth errors are ours.
3. **Other corrections of substance** (all in the notes now):
   - Ruiz and Madariaga's events are matched by date, latitude and magnitude (M ≥ 5.5, nearest), not by name.
   - "22 automatic merges" are the ISC copies only; the lone Potin / CSN copies are 45 records left out. By hand: 25.
   - The order "local before body-wave" is not the order by scatter on our own data (the build's own list puts mb first), and no paper held supports it; 2 477 events of Mw ≥ 4.5 depend on it. Written as chosen, not measured.
   - Abe's offset is −0.06 on 9 pairs, three of them compilation values.
   - The acceptance count: 17 of 20 conversion bins, in `cat-34` and `cat-40`. My "13 of 16" of yesterday was wrong (it left out ISC MS).
   - Two flagged non-earthquakes of Mw ≥ 4.5, not one.
   - The 257° of the mechanism test agrees with the PB2002 poles (257.0–259.8°, the audit's computation); the nearest-node rule takes 144 events of Mw ≥ 4.5.
   - DATA: the plane DATA writes is the model's since `data-12`; database A has 138 faults (Mesamávida, Fagnano rakes 0°); Puerto Williams checked; the DATA checks give 105 of 106 because the trial script still expects the old plane; flags 1, 3 and 6 closed.
4. **New closing sections** "Final run (13 Dec)" in CATALOGUE and CLASSIFICATION, with what went in, the counts against `cat-34` / `cat-35`, the class table and the three twins against `cat-41`.

### Outputs (run ids, paths)
- No run. `docs/methods/CATALOGUE.md`, `docs/methods/CLASSIFICATION.md`, `docs/methods/DATA.md`; one row of `docs/REFERENCES.md` (`weichert_1980`).
- No code, config, test or data file changed, so no test was needed.

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None in this round.

### Defaults taken
- Older sections of the notes ("Final run (6 Dec)", "Frozen runs", "After the freeze") stay as the record, each naming its run; the model's numbers are in section 1 and in the new "Final run (13 Dec)".
- What the audit's readers read in papers and I did not open again is written as "as the audit read it" (lolli_2012, lolli_2014, lolli_2023, hausman_wise_1977, weston_2018, digiacomo_2015_b pp. 39–41, bravo_2026 Tables 6–7, the PB2002 direction). Read by me today: haynie_2026 pp. 1192–1194, the first page of the Weichert PDF.
- The CSN table pages: the note now gives the audit's pages beside its own old ones, since I did not open the PDF.
- The trial script `trials/data_checks/check_data.py` (it expects the old Antarctic plane) is not changed: notes only.
- The second-pass and same-source merges (7 and 80 events) keep the count of `cat-26`; not counted again on `cat-40`.

### Questions for Pablo
1. **The four classification choices lower the forearc crustal rate by more than the note said (table above).** Each is approved and each is now stated with its final size. Recommendation: no change now; state them in the paper as written, and keep ± 20 km ramp and the 55–65 km fade in mind as candidate tornado rows at the next rebuild, since both are published or natural alternatives and both move the forearc by 6–10 % at Mw ≥ 5.
2. **Centennial Ms in 1964–1975.** The code converts 23 events with the published relation where the notes said ours. Recommendation: keep the code and state it (done); the events are Mw 5.7–6.9, the difference about 0.1, and changing it would move one of the five Antarctic coupling events. If you prefer the notes' rule (ours from 1964), it is one config value at the next rebuild.

### Requests for other sessions
- **Orchestrator, DECISIONS:** D-CAT-15 ("before 1964"; mB − 0.08), D-CAT-11 ("by name"), D-MAG-02 (9.05 "in every stage"), D-MAG-11 (the reason), D-CLS-06 ("in the forearc"; counts of `cat-23`), D-CLS-13 ("the Antarctic interface rule"), D-CLS-14 (the dip "along the margin"), D-CAT-01 (run ids) disagree with the code or the final run; each is a flag in section 0 of the notes.
- **REV_STATS / REV_HAZ:** the notes that cite Weichert should use the key `weichert_1980`; the PDF is `refs/weichert_1985.pdf`.
- **Whoever next opens DATA code:** `antarctic_plane.geojson` is written as a polygon that crosses itself (only the two check figures draw it), and `trials/data_checks/check_data.py` line 153 expects 45.55° S.
- **Next rebuild of the catalogue:** the override of 2025-05-02 carries an Mw computed with a relation of `cat-34`; it will not follow a refit.

### Learnings (proposed lines)
- An effect size written in a note belongs to the catalogue and the code of its day; when the model moves, measure it again or name the run.
- A count taken with a text filter can drop a whole group (the four ISC MS bins): count from the table's own column.
- "As" or "after" a paper is a claim about the paper; say what was taken and what was left out, with pages.

### Left to do
- Nothing from this brief. If Pablo answers question 1 or 2 with a change, it waits for the next rebuild (items 27, 30, 32).

### Git commands for Pablo (notes only; from `/data/PyCharmProjects/psha_chile`)
```
git add psha_chile9/docs/methods/CATALOGUE.md psha_chile9/docs/methods/CLASSIFICATION.md psha_chile9/docs/methods/DATA.md psha_chile9/docs/REFERENCES.md psha_chile9/orchestration/FIXES.md
git commit -m "psha9 FIXES_01 (REV_CAT): catalogue, classification and data notes brought to the final runs after the audit"
```

## Report FIXES_01 (REV_STATS)

14 Dec. Brief FIXES_01, the REV_STATS part; DECISIONS items 27–32 and the audit's top ten read first. Nothing in `config/`, in the source runs or in the code the chain imports was changed. One test added. Trials in `trials/fixes/stats/` (trial, not used), read-only on `runs/`. No git.

### Main result
- **Item 30, the margin's Mw 5.0 step: the answer depends on the rule, no longer on the seed.** With 200 bootstrap samples per window and 20 seed sets:
  - the model's own rule (the window's Mc and its 16th percentile above the magnitude) gives **1964** in 19 seed sets of 20; the 1990 of `stats-23` comes from having only 30 samples;
  - the window Mc of Woessner and Wiemer (the mean of the bootstrap) gives **1990** in 20 of 20;
  - a rule that needs two windows with no event in common gives **1964** whatever the statistic.
  - Between 1964 and 1990 the interface moves by +9 % at N(≥ 7) and +17 % at N(≥ 8); both are inside the fit's 5–95 % band. Question 1.
- **The corner branch of `stats/geodetic.py:96-97` is read, so it stays.** No central row of `stats-23` uses it, but 4 % of the margin's bootstrap replicates do (15 % at coupling 0.7), and they set the lower end of the bands of the moment-constrained rows. A test now pins what it does.
- **`STATS.md`:** see "Notes" below.

### 1. Completeness at Mw 5.0 (item 30; measured, nothing changed)
Script `trials/fixes/stats/mc_step.py` (log `fx_mc_step.log`), on the inputs of `stats-23` (`cat-41`, `data-12`), the estimators as the code has them (item 19).
- **How.** The margin has 1 160 windows of 250 events. 126 of them have an estimate of 4.7 or more before any test, the 24 windows of the run with Mc above 5.0 among them; only these can set a step at 5.0 or above. Each was run with 200 resamples under 20 seed sets (the bootstrap seed and the seed of the KS synthetic samples both changed; set 0 is the run's). The first 30 resamples of a set are those the run draws.
- **Check.** Seed set 0 with 30 resamples gives the Mc and the 16th percentile of `stats-23` in all 126 windows. With 30 samples the 20 sets give 1990 nine times, 1964 eight and 1974 three, as the audit found.
- **The KS seed matters little:** it changes the window's own Mc in 1 window of 126.

**Year from which Mw 5.0 is complete, counts over the 20 seed sets:**

| what must lie above 5.0 in a window | samples | windows in a row needed | 1964 | 1974 | 1980 | 1990 |
|---|---|---|---|---|---|---|
| the window's Mc and its 16th percentile (the model's rule) | 30 | 1 (`stats-23`) | 8 | 3 | | 9 |
| the same | 30 | 2 | 17 | | | 3 |
| the same | 200 | 1 | 19 | 1 | | |
| the same | 200 | 2, 3 or 6 | 20 | | | |
| the mean of the bootstrap (Woessner and Wiemer) | 200 | 1 or 2 | | | | 20 |
| the same | 200 | 3 | | | 2 | 18 |
| the same | 200 | 6 | 20 | | | |
| the median of the bootstrap | 200 | 1, 2 or 3 | | | | 20 |
| the same | 200 | 6 | 20 | | | |

- **Why they differ.** Four overlapping windows ending 1989.2 to 1990.5 (events of 1988.6 to 1990.5) have an Mc of 5.1. With 200 samples their 16th percentile is 4.7 to 5.0, never above 5.0; their bootstrap mean is 4.97 to 5.07, above 5.0 in two of them under every seed set. So the record shows a short stretch where Mc sits at the threshold: a rule that asks for Mc to be above 5.0 beyond its scatter says 1964, a rule that takes the mean says 1990.
- **Mw 5.1 and above:** complete from 1964 under every rule but the median (5.1 from 1974 or 1975 in some sets).

**References of the rules** (the brief asks for them):
- The mean of the bootstrap as the window's Mc, and 200 samples: woessner_wiemer_2005 p. 689 ("we use the mean values of the empirical distributions for Mc and b as final results") and p. 690 ("we choose the mean value"; "our results stabilize above N = 200"; b-value stability "underestimates Mc substantially for small sample sizes (S ≤ 250)"; "S ≥ 200 events are desirable as a minimum sample size"). Both pages read by me.
- The model's rule (Mc and its 16th percentile above the magnitude): ours, no reference.
- **A rule that one window cannot set: no published one found in the papers held.** The ones measured are ours. "Six in a row" has a reason: windows are 250 events moved by 50, so six in a row hold two windows with no event in common. "Two in a row" is the least that one window cannot meet; the two share 200 events.

**The fits under each year** (tapered, no bootstrap; % against `stats-23`, which is 5.0 from 1990, 5.1 from 1964; the trial reproduces it to 10⁻⁴ %):

| unit | Mw 5.0 from | b | N(≥ 5) | N(≥ 6) | N(≥ 7) | N(≥ 8) |
|---|---|---|---|---|---|---|
| interface margin | 1990 (`stats-23`) | 0.957 | 29.30 | 3.237 | 0.3576 | 0.0393 |
| | 1980 | 0.947 | 28.89 (−1.4 %) | 3.262 (+0.8 %) | 0.3683 (+3.0 %) | 0.0414 (+5.2 %) |
| | 1974 | 0.940 | 28.58 (−2.5 %) | 3.280 (+1.3 %) | 0.3764 (+5.3 %) | 0.0430 (+9.3 %) |
| | 1964 | 0.928 | 28.06 (−4.3 %) | 3.310 (+2.3 %) | 0.3905 (+9.2 %) | 0.0458 (+16.6 %) |
| in-slab shallow | 1990 | 1.140 | 8.78 | 0.635 | 0.0432 | 0.00041 |
| | 1980 | 1.155 | 8.90 (+1.3 %) | 0.621 (−2.2 %) | 0.0408 (−5.5 %) | −6.4 % |
| | 1974 | 1.151 | 8.86 (+0.9 %) | 0.625 (−1.6 %) | 0.0415 (−4.0 %) | −4.6 % |
| | 1964 | 1.129 | 8.70 (−0.9 %) | 0.646 (+1.6 %) | 0.0450 (+4.1 %) | +4.3 % |
| in-slab intermediate | 1990 | 1.177 | 25.50 | 1.696 | 0.1104 | 0.00365 |
| | 1980 | 1.183 | 25.63 (+0.5 %) | 1.680 (−0.9 %) | 0.1079 (−2.3 %) | −3.2 % |
| | 1974 | 1.189 | 25.74 (+1.0 %) | 1.667 (−1.7 %) | 0.1056 (−4.3 %) | −6.0 % |
| | 1964 | 1.165 | 25.24 (−1.0 %) | 1.727 (+1.8 %) | 0.1156 (+4.8 %) | +6.9 % |
| Jujuy nest (Mmax 7.4) | 1990 | 1.208 | 3.46 | 0.212 | 0.0093 | – |
| | 1980 | 1.186 | 3.40 (−1.7 %) | 0.219 (+3.5 %) | 0.0101 (+8.3 %) | – |
| | 1974 | 1.192 | 3.42 (−1.3 %) | 0.217 (+2.6 %) | 0.0099 (+6.0 %) | – |
| | 1964 | 1.156 | 3.32 (−4.0 %) | 0.229 (+8.3 %) | 0.0112 (+20.1 %) | – |

- Against the spread of `stats-23`: the interface N(≥ 7) band is 0.273 to 0.461 and N(≥ 8) 0.0286 to 0.0526, so every row is inside; b with 1964 is 1.1 standard deviations below (sd 0.026).
- The crustal units start in 1976 and move as in the trial of 13 Dec when the Mw 5.0 step is 1976 or earlier; not asked here.
- No hazard was run.

### 2. The corner branch (`stats/geodetic.py:96-97`)
- **What the two lines do.** Where the line alone would hold the budget with the corner at its cap, no Gaussian is added and the corner is solved so that the list holds the budget; "none" where a corner one magnitude lower still exceeds it.
- **Who reaches them** (`trials/fixes/stats/corner_branch.py`, on `stats-23/fits_geodetic.csv`):
  - no central row: all 48 moment-constrained rows are on the Gaussian branch;
  - the bootstrap replicates of a unit whose line alone holds the budget: 4.0 % of the margin's 2 000 at coupling 0.8, 15 % at 0.7, 0.9 % at 0.9 (23 % for 37–45.55° S). They give the band columns of those rows (`char_lo`, `corner_lo`, `b_lo` and the N bands); the "0" at the lower end of the characteristic rate at 0.7 and 0.8 comes from them;
  - one test (`test_capped_rule_meets_the_budget_with_a_gaussian`, its last two lines, where the corner is raised toward a cap above it).
- **Who reads the bands:** no source stage (`interface/`, `inslab/`, `hazard/` do not read those columns); the note quotes the characteristic rate's band; one figure script reads `unreachable`.
- **So: not removed.** A stop with an error there, as decided on 13 Dec for a branch "never reached", would stop the geodetic stage on those replicates. If the stop is still wanted, the replicates need their own rule first (Question 2).
- **Test added** (`tests/test_geodetic.py::test_a_line_above_the_budget_lowers_its_corner`): a line 10 % above its budget gets a lower corner, no Gaussian, and holds the budget; one that cannot be brought down returns none.
- The interface stage has its own copy of the branch (`interface/mfd.py:rule_h`, for the rows that scale the budget); not mine, not looked at further.

### 3. Notes
`docs/methods/STATS.md` is on the final runs (`stats-23` and its row runs `stats-24` to `stats-27`, `if-12`, `is-09`, `haz-22`). The numbers were passed by a subagent under my brief; the passages on the completeness step, the Antarctic coupling and the corner branch by me.
- **The audit's 102 rows of this note (99 moved, 3 reversed):**
  - 48 were numbers of the fits, the row runs and the hazard sizes: each checked in the run file the audit names, then written. In none did the run differ from the audit's value.
  - 54 were numbers of the trial of 13 Dec (Mw 5.0 from 1975 and the fits on it), written in the note as what the final run would do. It did not: `stats-23` measured 1990. They are kept as the trial's record and marked "did not occur", with the final values beside them (section 1, "Completeness"; "After the freeze"; section 5, "FINAL_03").
- **Beyond the 102:** 86 values the audit marked "holds" differed from `stats-23` in the last printed digit; they were brought to the final run too, so that the header ("numbers are those of `stats-23`") is true. The fits table was written again whole from `stats-23/fits.csv`.
- **The audit's section 4 (disagreements), fixed in the note:** seg2's steps (5.0 from 1964) and fit; the nearest-neighbour margin row (it fails Mw ≥ 8 only in the cut shape; the tapered shape, the tornado's row, passes: 8.54 expected, 13.97 observed); Weichert (1980) and Zaliapin and Ben-Zion (2013) held in `refs/` and read by the audit's reader, not by me; the largest event of a cluster and the equal foreshock window as the papers' and not ours; the kernel as eq. 1 of the held PDF; the regional arc unit south of 37.8° S; the forearc Mmax from the event of 1715-08-23; the angle of the forearc plane (37.3°, Kagan angle); the "1981 without it" (1964); the sample-size and bootstrap-count caveat of Woessner and Wiemer (p. 690, read by me); the corner branch.
- **Checks of the subagent's work by me:** the fits table of 13 units against `stats-23/fits.csv` (events, b, N(≥ 5), Mmax, N(≥ 7), the Mw ≥ 7 counts: none differs); the run ids of the header against each run's `run.yaml`; the rules table (49 rows, 8 cells each, tags unchanged: 7 published, 42 approved). Not checked by me one by one: the other replacements, logged in `trials/fixes/stats/notes_changes.csv` (203 rows) and `edits.txt` (119 exact replacements).
- **Section 4 items that are not in the note** (not changed):
  - `stats/table.py:6`, the docstring "both as their papers give them" while the window's Mc is the point estimate; `config/stats.yaml:203`, a comment that still describes the old Antarctic count. Both are files the chain reads: left until REV_HAZ says the step-4 tables are written (Left to do).
  - D-STA-02 (not updated to "as their papers") and FINAL.md lines 871 and 904: orchestrator.
- **Noticed and not fixed** (in neither list; line numbers of the note as it is now, about):
  - the in-slab shortfall at Mw ≥ 6.5 is 18 % in the note (IS_05) and 20 % by the audit's count on the final catalogue; which the paper states is not mine to choose (REV_SRC has the in-slab shortfall in its part);
  - "seg3 and seg4 near the low edge of the Mw ≥ 7 check": in `stats-23` seg4 is 10.8 expected against 7.3 observed and seg2 14.6 against 10.7; the bands were not computed again;
  - "13 of its 20 events are still Abe mB values" (the in-slab before 1964): not checked on `cat-41`;
  - two sentences name older runs as records (`data-09` / `data-11` for the Antarctic plane; `is-08` against `is-06`); the final runs read `data-12` and `is-09`;
  - row 21 of the rules table, D-STA-16 and DECISIONS item 25 still list the nearest-neighbour margin row among the failures to state; only its cut shape fails now.

### Outputs (run ids, paths)
- No run, no rebuilt table.
- `trials/fixes/stats/mc_step.py`, `fx_mc_step.log`, `mc_step_windows.csv` (126 windows × 20 seed sets), `mc_step_years.csv` (every rule and seed set), `mc_step_fits.csv`.
- `trials/fixes/stats/corner_branch.py`, `fx_corner_branch.log`.
- `tests/test_geodetic.py` (one test added).

### Tests
- STATS tests (`tests/test_stats.py`, `test_extend.py`, `test_geodetic.py`, `test_planes.py`, `test_uncertainty.py`): 41 passed.

### Figures to look at
None made. `mc_step_windows.csv` holds what a figure of Mc(t) with its bootstrap around 1985–1992 would need.

### Decisions with Pablo (in his words)
- Item 30: "Measure first".
- Question 1 (14 Dec, in chat, after the two choices "Keep 1990 (mean)" and "Move to 1964"): "Keep 1990 (mean)". Before it he asked "that doesnt change the fits does it?": it does not; the fits of `stats-23` stay.
- **Said in the REV_STATS chat on other sessions' questions (14 Dec; for the orchestrator, each belongs to the session named):**
  - REV_HAZ, question 2 (Allen–Hayes below Mw 7.1): "AH used bwlow, it absolutely doesn't matter. What is the range of others? Not stated? because it is likely the same, since not many sub eq below 7.1 gets finite faults." The ranges, read by me on 14 Dec: Strasser's interface data are 95 events of Mw 6.3 to 9.4 and its intraslab data 20 events of Mw 5.9 to 7.8 (strasser_etal_2010 p. 943); Thingbaijam's interface relations give Mw 6.68 to 9.19 as their data range (thingbaijam_etal_2017 p. 2231, Table 1). So all three are extrapolated from about Mw 6.5 down to our 5.5.
  - REV_SRC, question 1 (the in-slab shortfall): "Can be stated, even though hazard is already high."
  - REV_SRC, question 2 (the four session defaults): "Aspect ratio can be easily a tornado row." On the other three he asked what they are; no answer yet.
  - REV_CAT, questions 1 and 2: he asked which choices and why the published relation; answered below.
- **Second round, same chat (14 Dec):**
  - Completeness, reopening Question 1: "Im up to get the analysis right, and use the Mc table that corresponds (send me the table and previous values, e.g. Mc vs its time range). In this I prefer consistency, and just use the values the results give. Now, I'm open to run the models again. WOn't need them today, but prefer not to backtrack ever again." So "Keep 1990 (mean)" is no longer a choice of a year: the estimator is applied to every series and the table it gives is taken, with a rebuild. Trial `trials/fixes/stats/mc_table.py` (below).
  - REV_CAT, question 1 (the four classification choices): "just choose what requires the least assumptions (as long as you are talking of forearc ease if interface footprint/intraarc/backarc vs intraslab)". My reading, for REV_CAT to confirm (the code is REV_CAT's and I have not read it): the sharp crustal / in-slab boundary, the sharp end of the band and the weights not rounded are each the choice with fewer parameters, so they stay; the near-pass rule is a rule added to a hard cut, so by Pablo's words it is the one that would go. That is a change of the catalogue's classes (forearc crustal +14 %, shallow in-slab +10 %, interface −6 % at Mw ≥ 5 by REV_CAT's table), at the next rebuild.
  - REV_CAT, question 1 again, after my reading above (Pablo, 14 Dec): "For the classification, needs to be rigorous since its new method. Perhaps my criteria doesnt apply, but a thorough exploration and testing." So "least assumptions" does not settle the four choices: each is to be explored and tested by REV_CAT (a brief of its own from the orchestrator; nothing is changed on my reading).
  - REV_CAT, question 2 (Centennial Ms): "again choose the alternative that requires the least assumptions and lezss extra rules". My reading, for REV_CAT to confirm: the code as it is (one published relation for every Centennial Ms before 1976) has one rule fewer than the note's version (published before 1964, ours from 1964); no change.
  - REV_SRC, question 2, the four session defaults: "1. Is okay. 2. Is okay. 3. Is okay." (the kernel settings on the depth events and the nest; the nest's hypocentres from the slab's depth model; the corner fixed in the three (a, b) branches). On 3 he asked whether the Mmax and corner pads are tornado rows: they are, `pad00` / `pad04` on the interface (−3.2 to +2.8 % of the interface hazard) and `pad_00` / `pad_04` on the in-slab (−3.5 to +3.2 %), `haz-22`; the corner follows Mmax in them (`stats/run.py:fit`, the corner from Mmax and b by Kagan 2002b eq. 12).
  - REV_SRC, the fourth (aspect ratio 1): "Yes they are square, but they become rectangular as they approach the itnraslab seismogenic width (~30km), right?" Yes: OpenQuake's `get_rupdims` (`hazardlib/source/point.py`, read on 14 Dec) cuts the width at (lower − upper seismogenic depth) / sin(dip) and lengthens the rupture to keep the area. In `is-09` (`tables/depth_cells.csv`) the zone is 34 km thick on the median (21–38 km for 90 % of the cells), 38 km down a 65° plane; a square rupture of Strasser's area fills it at Mw 7.2 (6.7–7.3). Above that the ruptures are long: at the median width, length to width 2.0 at Mw 7.5, 5.4 at Mw 8.0, 8.2 at Mw 8.2 (my arithmetic). So the aspect-ratio setting acts only below about Mw 7.2, and the large in-slab ruptures are longer than Strasser's own 2.3 at Mw 8. The zone's lower limit, which sets it, already has a row (`lsd_065`).

### Defaults taken
- A seed set changes both seeds (the bootstrap of each window and the KS synthetic samples); set 0 is the run's.
- Only the 126 windows that can set a step at 5.0 or above were resampled; the other 1 034 have both estimates below 4.7 before any test.
- The rules "n windows in a row" count consecutive windows of the series; the year is the end of the last such run.
- The fits are point fits without bootstrap, as in the audit's script.
- The test for the corner branch was added although the branch was not removed: it records why.

### Questions for Pablo (science; each with a recommendation)
1. **Which rule sets the margin's Mw 5.0 step.** The measurement leaves two defensible answers:
   - **1990, the model as it is.** Rule: the window's Mc is the mean of 200 bootstrap samples, as Woessner and Wiemer define it, and a magnitude is complete from the end of the last two windows in a row above it. 20 seed sets of 20. No rebuild for this item.
   - **1964.** Rule: the model's own (Mc and its 16th percentile above the magnitude) with 200 samples, 19 seed sets of 20; or any statistic with two windows that share no event. Interface N(≥ 7) +9 %, N(≥ 8) +17 %, b 0.928; a rebuild of statistics and sources.
   - Recommendation: the first. It follows the paper for the window's Mc (item 19 asked for the papers; the audit flagged the 30 samples and the point estimate), it does not hang on a seed, and one window cannot set it. It is chosen after seeing that it keeps 1990, and the note would say so. I would add the 1964 table as one tornado row of the interface at the next rebuild, so the paper can give its size in hazard; today I can only give it in rates.
   - What speaks for 1964: Mc is above 5.0 only by 0.01 to 0.07 in the mean, in windows that overlap, and the model's first rule was written to ask for more than that.
   - **Answered (Pablo, 14 Dec): "Keep 1990 (mean)".** The rule of the paper: the window's Mc is the mean of 200 bootstrap samples (woessner_wiemer_2005 pp. 689–690), and a magnitude is complete from the end of the last two windows in a row above it. The table and the fits of `stats-23` stay; no rebuild. The note says the rule was chosen after its result was seen.
   - Not measured: the steps of the other magnitudes and of the other units under this rule. The measurement covered the margin's Mw 5.0 step only, so "the table of `stats-23` is what the rule gives" is shown for that step and not for the rest. It is checked when the rule goes into the code (Left to do).
   - The 1964 table as one interface tornado row at the next rebuild is my proposal; Pablo's answer did not speak of it.
2. **The replicates whose line already holds the budget** (4 % of the margin's at coupling 0.8). Today their corner is lowered until the list holds the budget. The 13 Dec decision was a stop with an error for a branch thought never reached. Recommendation: keep the branch as it is and say in the note what it does; it touches only the bands, not the model's lists.

### Requests for other sessions
- **REV_HAZ:** nothing of STATS changed, so nothing for step 4. If Pablo takes the 1964 row of Question 1, it is one overlay config of STATS (a typed table) and one interface row at the next rebuild.
- **Orchestrator:** FINAL.md lines 871 and 904 ("the 1990 step rests on five windows") are the audit's finding 2; with 200 samples no window meets the model's rule at 5.0.

### Learnings (proposed lines)
- A threshold rule on a bootstrap percentile needs enough samples to place the percentile: with 30, the 16th percentile is the fifth smallest value, and one seed moved a completeness step by 26 years.
- "Never reached" is checked on the bootstrap replicates too, not only on the central fit.

### Left to do
- Question 1 is answered (keep 1990, the mean of 200 samples, two windows in a row). The rule goes into `stats/table.py` and `config/stats.yaml` (samples, the window statistic, the run length), with tests, at the next rebuild and not before REV_HAZ says the step-4 tables are written. Until then the code holds the old rule (30 samples, Mc and its 16th percentile).
- With that change, as a trial first: every step of every unit under the new rule against the table of `stats-23`. Only the margin's Mw 5.0 step is measured today.
- With that change, the two small ones held back today: the docstring of `stats/table.py:6` and the comment of `config/stats.yaml:203`.
- Item 32 (Allen–Hayes in the Gaussian's σ and area magnitude, and in the master units' filling magnitude): at the next rebuild, as the item says; not started.

### How the work was run (for Pablo)
- Every command of mine went through one runner (`do.py` in the session's scratch folder). The subagent that passed the numbers ran a few plain read-only commands of its own (inline Python, `ls`, `grep`, `sed`) before my instruction to use the runner reached it; after that, only the runner.
- The subagent edited `docs/methods/STATS.md` only and wrote its logs in `trials/fixes/stats/`.

### Git commands (Pablo runs them; from `/data/PyCharmProjects/psha_chile`)
```bash
git add psha_chile9/docs/methods/STATS.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_STATS.md psha_chile9/tests/test_geodetic.py psha_chile9/trials/fixes/stats
```
```bash
git commit -m "psha9 FIXES_01 (REV_STATS): Mw 5.0 completeness step measured (item 30), STATS.md on the final runs, test for the corner branch"
```
If `trials/` is not tracked, git says so for that path; the other four are enough. `orchestration/FIXES.md` holds the other sessions' reports too.

Done by Pablo on 14 Dec: commit `3fda7ac` (the note, `REVIEW_STATS.md`, the test); this report was already in `dba1357`. `trials/fixes/` is ignored by `psha_chile9/.gitignore` (only the trial folders that `docs/methods/TRIED_AND_DROPPED.md` cites are kept in git), so the measurement's scripts and tables stay on this disk. For the answer to Question 1, written after that commit:
```bash
git add psha_chile9/docs/methods/STATS.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_STATS.md
```
```bash
git commit -m "psha9 FIXES_01 (REV_STATS): Mw 5.0 step kept at 1990, window Mc as the mean of 200 samples (Pablo, 14 Dec)"
```

### Addition (14 Dec): the completeness table of every unit under each estimator
Pablo reopened Question 1: do the analysis right and take the table it gives, with a rebuild if needed. Trial `trials/fixes/stats/mc_table.py` (trial, not used; 27 min): all 1 639 windows of the 8 series of `stats-23` (the margin and the seven segments), 200 resamples per window, 5 seed sets. Seed set 0 reproduces the run's Mc and its 16th percentile in every window, the run's rule with 30 samples gives the run's tables, and the fits rebuilt under the run's table equal `fits.csv` within 1.6 × 10⁻⁴ (24 units).

**The margin's table, the year from which each magnitude is complete** (seed set 0; the fits read it from Mw 5.0):

| Mw | `stats-23` (run's rule, 30 samples) | window Mc = mean of 200 samples | run's rule, 200 samples |
|---|---|---|---|
| 4.1 | 2024 | not complete | 2022 |
| 4.2 | 2024 | 2023 | 2016 |
| 4.3 | 2016 | 2016 | 2016 |
| 4.4 | 2011 | 2016 | 2011 |
| 4.5 | 2011 | 2016 | 2011 |
| 4.6 | 1996 | 2016 | 1996 |
| 4.7 | 1995 | 2011 | 1994 |
| 4.8 | 1990 | 1996 | 1990 |
| 4.9 | 1990 | 1994 | 1980 |
| 5.0 | 1990 | 1990 | 1964 |
| 5.1 and above | 1964 | 1964 | 1964 |

- Over the 5 seed sets the rows below Mw 4.8 move by a step of 0.1 or a few years under every rule; the rows of Mw 5.0 and 5.1, the ones the fits read, are the same in 5 of 5 under the mean (1990, 1964) and under the run's rule with 200 samples (1964, 1964). Under the run's rule with 30 samples Mw 5.0 is 1990 in 3, 1964 in 1 and 1974 in 1.
- The mean is compared with the magnitude as it is (a mean of 5.03 leaves the 5.0 bin incomplete). Rounded to 0.1 first, the margin's Mw 5.0 step is 1979, 1982 and 1990 (three times) over the seed sets: not stable, not proposed.
- Asking for two windows in a row changes nothing on the margin and makes segment 2 unstable (1964 twice, 1997 three times): not proposed, and one parameter less.

**The segments, Mw 5.0 complete from** (the other steps in `mc_table.txt`):

| series | `stats-23` | mean of 200 | run's rule, 200 |
|---|---|---|---|
| segments 1, 3, 5, 6, 7 | 1964 | 1964 | 1964 |
| segment 2 | 1964 | 1995 (1997 in 4 of the 5 seed sets) | 1964 |
| segment 4 | 1964 | 2000 (5 of 5), then 5.1 from 1964 | 1964 |

**Fits under each table against `stats-23`** (tapered; N per year; seed set 0; every unit in `mc_table_fits.csv`):

| unit | `stats-23`: b, N(≥ 7) | mean of 200 | run's rule, 200 |
|---|---|---|---|
| interface, full margin | 0.957, 0.358 | equal | b 0.928, N(≥ 7) +9.2 %, N(≥ 8) +16.6 % |
| master units 1 to 6 | (six fits) | equal | N(≥ 7) +2.0 to +13.9 % |
| in-slab, shallow / intermediate | 1.140, 0.0432 / 1.177, 0.1104 | equal | +4.1 % / +4.8 % |
| Jujuy nest | 1.208, 0.0093 | equal | +20 % |
| crustal: forearc / arc / backarc | 1.036 / 1.094 / 0.949 | equal | forearc +11 %, arc +1.7 %, backarc −14 % |
| segment 2 | 0.979, 0.0949 | b 1.025, N(≥ 7) −14 % | equal |
| segment 4 | 0.857, 0.0706 | b 0.877, N(≥ 7) −5.6 % | equal |

- **With the window's Mc as the mean of 200 samples every unit of the tree keeps its fit**: the interface margin, the master units, the in-slab and the crust all read the margin's series, and its table from Mw 5.0 is the run's. Only the own fits of segments 2 and 4 move; they are in the supplementary comparison of the segments, not in the tree. A rebuild of the statistics under this rule would give the sources of today (by this trial; the rebuild itself would confirm it).
- **With the run's rule and 200 samples** the whole model moves as in the table of part 1 (interface +9 % at N(≥ 7)).
- **Recommendation: the mean of 200 samples, compared as it is, one window, no percentile and no run length.** It is the estimator of the paper (woessner_wiemer_2005 p. 690, read) with nothing of ours added; it gives one table over the seed sets where the fits read it; and it errs towards calling a magnitude incomplete, which costs events and no bias. The run's rule calls a window incomplete only when its Mc is above the magnitude by one bootstrap deviation, so it leans towards completeness. My reading, not a test: adding the Mw 5.0 events of 1964–1990 lowers the interface b from 0.957 to 0.928, the direction that missing small events would give.
- It is again the rule under which the model stays, and the note must say that both were measured and why this one was taken.
- Left open by the trial: segment 2's year changes by two years with the seed (1995, 1997) under the mean; with the rule in the code the run's own seed fixes it.

## Report FIXES_01 (REV_HAZ)

*Started 14 Dec, 02:40. Note for REV_SRC while this is in work: REV_HAZ takes every row of `numbers.csv` for `INTERFACE.md` (all 81 moved rows, lines 125–352: the Antarctic numbers of `if-12`, the tornado effects of `haz-22`, the scaling of items 26, 31, 32) and section 4 of `part1/INTERFACE.md`. Nothing of `INTERFACE.md` is left for REV_SRC unless this report says so below.*

### Done (14 Dec, 02:40 to 03:00; step 4 is running, so nothing in `config/`, `src/` or the runs was changed)

**1. Quantiles (item 29): measured and prepared; the code change waits for the step-4 tables.**
- The change is ready as a patch, `trials/fixes_haz/quantile_rule.patch` (`git apply --check` passes): `hazard/combine.py` `exact()` and `hazard/post.py` `wquant()` to OpenQuake 3.26's rule, and two tests in `tests/test_hazard.py` (`test_quantiles_are_openquakes`, synthetic with equal curves; `test_family_quantiles_against_openquake`, the in-slab tree of the run against `hazardlib.stats.quantile_curve`). Run in memory against the patched functions, without touching `src/`: 20 passed, 1 skipped.
- **The rule has a second half the audit did not name.** OpenQuake reads the quantile on the cumulative weight of the sorted curves, and it sorts by curve and then by weight, so equal curves enter in the order of their weights. With equal curves of unequal weight the result depends on that order (the crustal tree has many: its paths differ only near the two linked systems). With the order ignored our numbers differed from OpenQuake's function by up to 2.4 % in the crustal family; with it they agree exactly (largest relative difference 0.0 on the three families of `haz-22`; 1e-7 where two realizations are equal only to the single precision of the stored curves).
- **Change at the 25 sites** (trial `trials/fixes_haz/quantiles.py`, tables `hazard_oq_rule.csv`, `quantile_change.csv` there; the model's sets; the old rule recomputed here equals `haz-22/tables/hazard.csv` within 5e-6). New against old, per fractile, smallest and largest change over the sites, in %; the new rule never gives a higher value:

  | PGA 475 yr | 5 % | 16 % | 50 % | 84 % | 95 % |
  |---|---|---|---|---|---|
  | total | 0.0 | 0.0 | −6.1 to 0.0 | 0.0 | −0.1 to 0.0 |
  | interface | −4.8 to 0.0 | −4.9 to 0.0 | −3.2 to 0.0 | −4.8 to 0.0 | −7.9 to 0.0 |
  | in-slab | −0.3 to −0.2 | −4.4 to −1.7 | −17.4 to −0.9 | −10.0 to −4.2 | −7.5 to −0.6 |
  | crustal | −4.9 to 0.0 | −1.8 to 0.0 | −22.7 to 0.0 | −1.0 to 0.0 | −3.4 to 0.0 |

  Total median at the other measures: PGA 2475 yr −8.1 to 0.0 %, SA(0.2) 475 yr −1.3 to 0.0 %, SA(1.0) 475 yr −2.4 to 0.0 %; the other four fractiles of the total within 0.3 % everywhere. The means do not change.
- **In the total only the median moves, at four sites** (PGA 475 yr): La Serena 1.168 → 1.097 g (−6.1 %), Los Vilos −0.7 %, Ovalle −0.6 %, Copiapó −0.5 %; every other site within 0.03 %. La Serena's total is led by the in-slab family with two ground-motion models far apart, so its median falls in the gap between two groups of realizations, where the rule decides the value.
- **The grid does not follow either rule.** The grid tables draw 10 000 joint realizations per point (`hazard/grid.py`, `combine.fractiles`); draws give the value of the realization where the cumulative weight crosses the quantile, with no interpolation. At the 25 sites the drawn median of the total is 0.0 to +14.7 % above the new rule (La Serena 1.257 against 1.097 g; Ovalle +3.8 %, Los Vilos +3.0 %; the other 22 sites within 1 %) and up to +7.7 % above the old one; the other fractiles of the total within 2.2 %. See Question 1.

**2. Kuehn 2020 as a row (item 28): measured in a trial on this machine; the row of the tornado itself waits for step 4.**
- A row `gmm_kuehn` needs a set in `config/model.yaml` and a run of its own, both changes the rules forbid while step 4 runs. The number was measured meanwhile on pansito, which step 4 leaves idle: the interface reference path of `haz-22` at the 25 sites with Kuehn et al. 2020 (South America version) alone, the job written by the hazard's own job writer with the set added at run time (`trials/fixes_haz/kuehn/build.py`, `job/`, calc 822, 308 s; trial, not used). Its job.ini and sites are those of `row_if_ref` of `haz-22`; the base recomputed here equals the tornado's base within 4e-6.
- **Kuehn 2020 alone against the model's three interface models** (`trials/fixes_haz/kuehn/kuehn_row.csv`; Punta Arenas and Puerto Williams left out of the ranges, their interface is 0.014 and 0.002 g):

  | | interface | total | largest total at |
  |---|---|---|---|
  | PGA 475 yr | +6.2 to +41.4 % (median +33.6) | +0.5 to +32.9 % (median +18.2) | Concepción +32.9, Antofagasta +30.9, Valdivia +29.1, Mejillones +28.5 |
  | PGA 2475 yr | +12.2 to +46.4 % (median +39.6) | +0.3 to +38.3 % (median +22.7) | Concepción |
  | SA(0.2) 475 yr | −0.1 to +45.4 % (median +34.2) | +0.6 to +37.2 % (median +20.6) | Concepción |
  | SA(1.0) 475 yr | +54.9 to +90.2 % (median +81.3) | +14.3 to +74.2 % (median +61.7) | Antofagasta |

  Huasco coast, PGA 475 yr: interface 1.111 → 1.470 g (+32.3 %), total 1.440 → 1.740 g (+20.9 %). Santiago centro: +32.0 % and +9.7 %.
- For scale, the three models of the set alone move the interface by −20 to +18 % at these sites (`haz-22`, level of the model's set), so Kuehn 2020 lies above all three everywhere. The trial of 11 Dec (Kuehn as a fourth model, about +8 % on the coastal interface) agrees with it: a quarter of +32 %.
- Not explained here: on the records of Mw ≥ 6.5 Kuehn's bias is +0.15 / +0.20 / −0.06 (PGA / SA 0.2 / SA 1.0; `gmm-07`), that is it predicts a little low at short periods and fits at 1 s, yet it gives the highest hazard, most of all at 1 s. The difference has to come from where the hazard is and the records are not (magnitudes above the data, short distances) or from its variability; I did not look into it and have not read the paper.

**3 to 5. Notes.** Done by three helper agents from `numbers.csv` and section 4 of the audit's lists, each on one note, and read by me afterwards; see "Notes" below.

**6. Disaggregation scenarios:** waits for `haz-25`.

### Notes (items 3, 4, 5)
Every edit is a targeted replacement; old numbers that are history stay, named with their run, and the final value stands beside them. The full lists of edits are long; the points that matter:

**`HAZARD.md`** (27 rows of `numbers.csv`, section A4 of the audit's list):
- Header and every table to `haz-22` on `if-12`, `is-09`, `cr-26`. The grid, the grid without faults and the disaggregation keep the numbers of `haz-16`, `haz-17`, `haz-15`, each named and marked "final run not in yet" (`haz-23`, `haz-24`, `haz-25`).
- **Item 3, the tornado's base** (new paragraph beside "One base per level"): every row is measured against the family's reference path, not the tree mean. From `part3/reference_vs_tree.csv`, PGA 475 yr: the interface tree is 1.7 % (Puerto Aysén) to 5.6 % (Santiago centro) above its reference path; the in-slab 0.4 to 0.9 % above; the crustal tree equal within 0.2 % at 19 sites and below at six (Pucón 13.3 %, Hornopirén 13.2 %, Puerto Aysén 7.6 %); the total from −8.7 % (Hornopirén) to +3.5 % (Concepción); Huasco coast 1.44 g base against 1.48 g tree.
- Trees and rows from Mw 5.5 (item 9), 28 / 22 / 31 rows, 93 jobs; seven disaggregated rows, not four; the spread defined as largest rise minus largest fall at a site; three of the four crustal models read the basin depths, not all four.
- The table of levels against the 10 % line redone from `haz-22/tables/verdicts.csv`: the interface rupture scaling added (19.9 %, branch by the line, fixed by item 26), the crustal spatial pattern out (9.7 %, agrees now); 35 of 48 levels agree. Item 26 added to "chosen after a result" with the trial's −0.7 to −3.8 % against the −3.0 to −6.6 % found.
- The quantile sentence: the tables of `haz-22` use "cumulative weight minus half the weight"; item 29 moves them to OpenQuake's rule. The claim that the two agree is gone.
- The rules tagged "ours, not approved" are tagged approved (DECISIONS, Validation of HAZARD.md, 13 Dec); flags 2, 3, 4 resolved; flags 1, 5, 7 kept (they still hold).

**`CSN_COMPARISON.md`** (23 rows, section B4): each old number kept with its run and the final beside it. Our total against the CSN's published total on the coast: 1.6–1.9 (`csn-01`, `haz-03`) and 1.54–2.02 in `haz-22`; with their ground-motion set 1.23–1.79. The crop of the in-slab above 50 km: −17 to −20 % of the total then (`haz-07`), −8.9 % (Huasco coast) and −9.6 % (Fray Jorge coast) in `haz-22`. The tree's scaling stated as Allen–Hayes alone since 13 Dec. One value (interface alone against theirs, 0.97–1.29) is from `csn-02`, a run of the COMPARE session still open: to be read again when it closes.

**`GROUND_MOTION.md`** (28 rows, section 4): every number to `gmm-07` (final catalogue; 38 events and 736 records of Mw ≥ 6.5 on the interface) and `haz-22`.
- **The Kuehn choice as "chosen after a result"** (new paragraph after the rule's result, new item 15 of the list, D-GMM-06's flag rewritten): the rule keeps four interface models on the final catalogue (Kuehn 2020 at p_best 0.065; 0.065–0.086 over five seeds; 0.04 in `gmm-06`), the four pass the bias test, the model keeps three by Pablo's decision of 13 Dec (item 28). The in-slab pair passes its bias test at SA(1.0) by 0.003.
- The trial number of part 2 above is in the note, named as a trial; the row `gmm_kuehn` is written as not yet run.
- Four values of the audit's list differ from the final tables; the tables were used: near-source bias range −0.07 to −0.75 (audit −0.17); the four-model set at PGA +0.04 ± 0.14 (audit +0.05 ± 0.13); the in-slab SA(1.0) margin by a direct fit fails by 0.001 (audit 0.002); the crustal models' PGA 0.05–0.30 g (audit 0.052–0.292).
- Also corrected from section 4: the record widths still use Thingbaijam while the model uses Allen–Hayes (stated, effect not measured); the ranked |bias| is the event-weighted mean; 15 of 17 candidates, not "every model", are too high near the source.

**`INTERFACE.md`** (all 81 rows, section 4; nothing left for REV_SRC):
- Runs: `if-12`, `stats-23`, `haz-22`; the frozen runs kept in a sub-line where a held number names them.
- **Item 26 everywhere:** Allen–Hayes 2017 alone in the tree, four source paths and one relation, 28 tornado rows; Strasser and Thingbaijam as rows against Allen–Hayes (+4.2 to +11.0 % and +18.5 to +29.6 % on the interface; up to +7.2 % and +19.9 % on the total); "Why Allen–Hayes alone" with Pablo's words and DECISIONS' reasons; a new item in "chosen after a result"; the effect against `haz-18` (interface −3.0 to −6.6 %; the trial −0.7 to −3.8 %).
- **Item 4, magnitudes above Mw 9.5** (new bullet "Magnitudes above Mw 9.5"): the range of Allen and Hayes 2017, Mw 7.1 to 9.5 and areas to 137 000 km² (allen_hayes_2017 p. 1245, Table 2 and its footnote; **read on 14 Dec by the helper agent, the audit's reading confirmed**; 137 000 km² is reached at Mw 9.38 on the relation); our lists run from Mw 5.5 to 9.7, extrapolated above 9.5 along the relation's own line, with Pablo's words of item 31; what the bins above 9.5 carry (`haz-22/tables/mmax.csv`, 23 sites): interface −0.9 to −3.9 % and total −0.1 to −2.2 % at PGA 475 yr, total to −2.9 % at PGA 2475 yr (Concepción), −2.3 % at SA(0.2) (Concepción), −3.3 % at SA(1.0) (Copiapó); and Strasser's remaining role until the next rebuild: the σ 0.286 and the area magnitude of the moment-constrained model's bell (9.29 on the margin, below the fitted corner 9.48, so the corner sets the centre) and the filling magnitude of the six master units (item 32).
- **Antarctic plane (item 17):** five events in the footprint since 1960, coupling 0.138 (0.066), N(≥ 6) 0.157 per year (0.075), N(≥ 8) once in 443 years (930), 1.09 % of the margin's budget (0.5 %).
- Convergence 6.7 cm/yr, budget 8.66 × 10²⁰ N m/yr (item 12; metois_2013 p. 1 read by the agent). Every hazard number of the tornado table and of the rules table to `haz-22`. Hazard jobs from Mw 5.5.
- **Found by the agent, stated in the note, for a decision:** Allen–Hayes is also used below its range (Mw 5.5 to 7.1); item 31 names only the part above 9.5. And the "stop with an error" that the note promised for the case where the moment-constrained model would have to lower its corner is not in the code (`interface/mfd.py:50-51`, `stats/geodetic.py:96-97`): no source list reaches the case, the statistics reach it in 4 % of the resamples (REV_STATS, part 2 of its brief, is on that branch).
- Left as printed, with the frozen run named beside each: about 150 numbers the audit marks "holds" (geometry, seismic rates, the moment-constrained lists of `if-10`, the (a, b) table). The moment-constrained numbers of `if-10` were built with 6.6 cm/yr while the budget line above them now reads 6.7 (`if-12`: N(≥ 8) 0.0410 against 0.0407).

**A correction to my own report of step 3** (found by the INTERFACE agent): `FINAL.md` said the total changed by "−1.3 to −4.2 %" at the 22 sites with item 26. The table in the same report gives −4.2 % (Concepción) to +2.5 % (Hornopirén), with the other changes in it; the scaling alone, by `haz-18`'s own Allen–Hayes row, is −0.2 to −3.5 % of the total. Corrected in `FINAL.md` (both places, marked) and in `HAZARD.md`.

### Outputs (run ids, paths)
- No run made, no table rebuilt (step 4 is running).
- `trials/fixes_haz/` (trial, not used; `trials/` is not in git): `quantile_rule.patch`, `quantiles.py`, `quantiles.log`, `hazard_oq_rule.csv`, `quantile_change.csv`; `kuehn/build.py`, `kuehn/job/` (calc 822 on pansito), `kuehn/compare.py`, `kuehn/kuehn_row.csv`.
- Notes changed: `docs/methods/HAZARD.md`, `CSN_COMPARISON.md`, `GROUND_MOTION.md`, `INTERFACE.md`. Reports: this file, `orchestration/FINAL.md` (the correction above and the record of the start of step 4), `orchestration/REVIEW_HAZ.md` (a pointer here).

### Figures to look at
- None new. `runs/hazard/haz-22/figs/tornado/` stands; the Kuehn row will add a line to the interface ground-motion level when it is run.

### Decisions with Pablo (in his words)
- None in this brief. DECISIONS items 28, 29, 31, 32 are quoted in the notes as DECISIONS has them.

### Defaults taken
- The brief names the step-4 runs "`haz-24`, `haz-25` and the grid without faults"; by the configs they are `haz-23` (grid), `haz-24` (grid without faults), `haz-25` (disaggregation). Used so here and in the notes.
- The quantile change covers `post.wquant` too (the single-job twin of `combine.exact`, read by a test), and the order of equal curves by weight, without which the rule is not OpenQuake's. `combine.fractiles` (the draws) is left as it is (Question 1).
- Kuehn measured now as a trial on pansito in place of waiting: one job of five minutes on a machine step 4 does not use; the tornado row itself still to be run under a run id.
- The three notes were edited by helper agents, one note each, from the audit's lists; I read their reports, checked the added lines for code names (none) and the key paragraphs, and corrected one line (what the row `gmm_kuehn` measures).
- Numbers the audit marks "holds" were also moved to the final run where their table or sentence now names `haz-22` or `gmm-07` (otherwise the label would be false): the hazard tables of `INTERFACE.md` and `HAZARD.md`, the record counts of `GROUND_MOTION.md`.
- All of `INTERFACE.md` taken by REV_HAZ (said at the top of this report at 02:40).

### Questions for Pablo
1. **The fractile maps of the grid.** With item 29 the tables at the 25 sites follow OpenQuake's rule; the grid draws its realizations and follows neither rule. At La Serena the drawn median of the total is 15 % above the rule's (1.26 against 1.10 g, PGA 475 yr); at 22 of the 25 sites the two agree within 1 %, and the mean maps are not touched. Recommendation: after step 4, compute the grid fractiles by the same rule from the jobs already fetched (the model has 3 456 joint realizations per point, fewer than the 10 000 draws; no new job on the servers), as new tables beside the drawn ones, and state in the paper that the median map is sensitive where two ground-motion models split the in-slab hazard.
2. **Allen–Hayes below Mw 7.1** (its stated range starts there; our lists start at Mw 5.5). Recommendation: state it with item 31, no change: at those magnitudes the ruptures are small against the distances and the choice of relation moves little; not measured.

### Requests for other sessions
- Orchestrator, DECISIONS (found by the agents, none changed by us): the 6 Dec block that "wins" (0.5 / 0.5 scaling, coupling 0.066, 29 rows, `haz-12`'s tornado); D-IF-02 (6.6 cm/yr), D-IF-05 and D-IF-10 (no bracket for items 26 and 17), D-IF-16 (names `msr_allenhayes`; its bracket says the nearest-neighbour row leaves, item 25 says it stays); D-GMM-06 ("the same sets") and item 7 ("Ground motion: no change", true for code and config, not for the rule's result); D-HAZ-05 (Puerto Williams' coordinates against item 6); D-LT-01 ("at some city"; the code reads the 25 sites); item 26's trial range beside the −3.0 to −6.6 % found. `docs/methods/TRIED_AND_DROPPED.md` entry 64 still lists Allen–Hayes alone as dropped. `docs/REFERENCES.md`: idini_2017 "no PDF" (it is held), abrahamson_1992 and al_atik_2010 "not read" (pages read on 14 Dec are listed in `GROUND_MOTION.md`).
- REV_SRC: `INTERFACE.md` is done here, whole.
- COMPARE: `CSN_COMPARISON.md` line 13 now quotes `csn-02` (0.97–1.29) while that run is open; confirm or correct when it closes.
- REV_STATS: the stop with an error named above (`stats/geodetic.py:96-97`), with your part 2.

### Learnings (proposed lines)
- OpenQuake's weighted quantile depends on the order of equal curves; it sorts by curve, then by weight. A copy of the rule has to do the same.
- Fractiles drawn at random follow no interpolation rule; where a family has few realizations far apart, the median can differ by 15 % from the enumerated one.
- A range written in a summary sentence must be read off the table beside it: "−1.3 to −4.2 %" stood under a table that showed +2.5 %.
- A trial on an idle machine gives the number while the chain runs; the row of record still needs its run.

### Left to do (in order; each waits for the step named)
- **When the step-4 tables are written** (the grid first, then the disaggregation; REV_HAZ says so here): apply `trials/fixes_haz/quantile_rule.patch`, run the tests, recompute the fractile tables of `haz-22` as new tables beside the old, and write the rule into `HAZARD.md`.
- **Then:** the set of Kuehn 2020 alone in `config/model.yaml`, the row `gmm_kuehn` in a run of its own at the 25 sites (rs80 or pansito), its line in the tornado table and in `GROUND_MOTION.md` in place of the trial's.
- `HAZARD.md` to `haz-23`, `haz-24`, `haz-25` when they are in (the sections now marked "final run not in yet").
- **Part 6:** the audit's Part 5 scenarios (mean Mw, distance, ε at Huasco coast and Fray Jorge coast) from `haz-25`.
- Step 4 itself: the grid `haz-23` on rs28 and the grid without faults `haz-24` on rs80 since 02:13; the disaggregation `haz-25` follows the grid's tables.

### Git commands for Pablo (nothing here touches what step 4 reads)
```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/docs/methods/HAZARD.md psha_chile9/docs/methods/CSN_COMPARISON.md psha_chile9/docs/methods/GROUND_MOTION.md psha_chile9/docs/methods/INTERFACE.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/FINAL.md psha_chile9/orchestration/REVIEW_HAZ.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FIXES_01 (REV_HAZ): notes HAZARD, CSN_COMPARISON, GROUND_MOTION, INTERFACE to the final run; report"
```
`FIXES.md` is shared: the other sessions' reports are in the same file and go in with it. No tag: no chain start follows.

### Addendum, 14 Dec 13:30: the next full run, faster (asked by Pablo in chat; prepared, not applied)
**Pablo's words:** "What do you think will be the fastest and most optimal way to run the full run again, once model is settled?"; "confirm point 2 in the code. I can ask my vega code to stop in the meantime, so machines are free. I also prefer a clean final run end to end."; "Prepare it."

**Confirmed in the code:** the disaggregation takes its ground motions from the 25-site run (`hazard/jobs.py`, `targets()`: `tables/hazard.csv` of `haz-22`); the grid is read only where that table has no value, and `haz-22` has all 150 (25 sites, three periods, two return periods). It waits for the grid today only through the order of the steps in `pipeline.py`.

**Prepared: `trials/fixes_haz/chain/chain_order.patch`** (trial, not used; nothing in `src/`, `config/` or `tests/` changed; `git apply --check` passes on today's files). Three changes:
- `pipeline.py`: after the stop, the three runs are sent first (grid without faults, grid, disaggregation) and waited for after; the start command stays `--from haz_nofaults_start`.
- `hazard/remote.py`, the queue script: a lock per machine (`runs/hazard/queue.lock`, `flock`), held from the wait to the end of each job, so that two queues on one machine take turns job by job. Without it two queues that look at the same moment both start: the new test fails on today's script with two jobs running at once.
- machine lists: grid `[rs28, rs28, rs28, rs1, rs1]` (was rs28 alone), disaggregation `[rs80, rs80, rs80, rs1, rs28]` (was two shares for rs80).

**Tests** (on a copy of the code with the patch, `trials/fixes_haz/chain/check.log`): `tests/test_pipeline.py` and `tests/test_hazard.py` 24 passed, 1 skipped; two new tests (the three runs are sent before any is waited for; two queues on one machine never run two jobs at once and every job ends); the dry chain of step 4 prints with every run made by a step.

**Not tested:** the lock on the servers themselves (`flock` is there on pansito; not looked for on rs1, rs28, rs80); the interface and in-slab chunks of the grid on rs1 (only its crustal chunks ran there, `haz-19`). **Estimate, not measured:** about 11 to 13 h for the three runs on free machines, against 20 to 29 h now (33 machine-hours of the earlier runs over three machines). A queue that stops at a failed job of the disaggregation is seen only when the grid's wait has ended.

**Defaults taken:** the shares of the machine lists (grid three to two from the machine-hours of `haz-19`; disaggregation three shares to rs80 because the grid now loads rs1 and rs28); the lock file under `runs/hazard/` (in the repo's folder on each machine, outside git).

**Question for Pablo (asked by him in chat, open): SA(0.3) to match the CSN.** The CSN's table holds PGA, SA(0.3), SA(1.0), SA(3.0) at 10 % and 2 % in 50 yr on Vs30 900 (`data/restricted/mascsn26/README.md`); ours PGA, SA(0.2), SA(1.0) on Vs30 800, so only PGA and SA(1.0) meet. Checked on OpenQuake's tables: every model of `proposed` and `csn_exact` has SA(0.3) (Contreras & Boroschek 2015 by interpolation, its table runs 0.04 to 2 s); at 3 s that model has nothing. The ranking of the ground-motion models uses PGA, SA(0.2), SA(1.0) (`config/gmm.yaml` `map_imts`); the record table's periods there are 0.1, 0.2, 0.5, 1, 2 s, no 0.3. Recommendation: add SA(0.3) as a fourth period of the clean final run for the comparison, keep SA(0.2) and the ranking as they are; not SA(3.0). Cost: about a third more time in the classical jobs (estimate).

**Step 4, state at 13:25:** the VPN dropped at about 04:10; four of the 48 grid jobs were fetched before (interface chunks, 26 to 30 min each). The jobs run on rs28 without it; the fetching waits for the login.

**Left to do:** apply the patch with the other pending changes when the step-4 tables are written and before the clean run; new run ids then.

### Addendum, 14 Dec 13:50: SA(0.3) decided (prepared, not applied; no run started)
**Pablo's words:** "add sa0.3 dont start the final run yet".

**Why it is a patch and not in `config/` yet:** the disaggregation step of the running chain builds its jobs from `config/hazard.yaml` when the grid's tables are written; a fourth period there now would enter `haz-25`.

**Prepared: `trials/fixes_haz/sa03/sa03.patch`** (trial, not used; `git apply --check` passes):
- `config/hazard.yaml`: `imts: [PGA, SA(0.2), SA(0.3), SA(1.0)]`, for the 25 sites and the grid. The disaggregation steps keep PGA, SA(0.2), SA(1.0); the ranking of the ground-motion models keeps PGA, SA(0.2), SA(1.0) (`config/gmm.yaml`, not touched).
- `hazard/tables.py`, the table against the CSN's published values (`tables/csn.csv`): the periods are those both models hold, read from the two configs, in place of the list PGA, SA(1.0) written in the code; with the patch PGA, SA(0.3), SA(1.0).
- two tests: every model of the three sets the trees run has every period of the run in its coefficient table (a missing one would stop a job on the server); the CSN table holds PGA, SA(0.3), SA(1.0) with a published value at every site.

**Tests** (`trials/fixes_haz/sa03/check.log`): on a copy with this patch alone `test_hazard.py`, `test_pipeline.py`, `test_gsims.py` 35 passed, 1 skipped; on a copy with the three waiting patches applied one after another (quantile rule, chain order, SA(0.3)) 39 passed, 1 skipped.

**Not done, stated:** the stage that reruns the CSN's own input (`config/compare.yaml`, `ours.imts`) is not in the chain and keeps its three periods; the maps of the grid are drawn per period of the config, so SA(0.3) maps come by themselves. No job with four periods has run: the third more time is an estimate.

**Order when the step-4 tables are written:** the three patches (`quantile_rule.patch`, `chain/chain_order.patch`, `sa03/sa03.patch`), the Kuehn set, new run ids, tests, then Pablo's commit and tag; the clean run starts on his word only.

**Step 4, 13:44:** VPN back (Pablo's login at about 13:35); 13 of the 48 grid jobs left on rs28.

### Addendum, 14 Dec 23:15: step 4 taken up after the laptop went down; the forearc fault depth (asked by Pablo in chat)
**Pablo's words:** "are we ready with the grid? or did we canceled? Also, I want to check if the hazard in coastal faults increased because of the increased depth we gave the forearc faults".

**Step 4.** Nothing was cancelled. All 48 grid jobs of `haz-23` finished on rs28 ("queue done" 14:31 there, 15:31 here: 13.3 h from the sending) and the grid without faults `haz-24` on rs80 at 03:14. The chain on pansito stopped between 14:53 and 15:04 with 13 jobs not fetched (its last line is 14:53:50; the laptop was booted again at 18:53). Taken up at 23:11 with `logs/final3/start6.sh`: `python -m psha9.pipeline --no-tag --from haz_grid:2 --to haz_nofaults` (the grid's fetch, its tables, noise, check and maps, then the fetch of `haz-24`); nothing is sent to a server. `--no-tag` because HEAD is five commits of notes after `final-2026-12f` and `crustal/build.py` is changed in the working tree (REV_CR); `src/psha9/hazard` and `config/` are as at the tag (`git diff --stat final-2026-12f`: that one file). `run.yaml` of `haz-23` will carry `final-2026-12f-5-gfef68d5-dirty`. **The disaggregation `haz-25` is not started**: question to Pablo, below.

**Forearc faults at 30 km: the hazard at the faults** (trial, not used: `trials/fixes_haz/forearc_depth/at_faults.py`, `.csv`, `.log`, `.png`). The pair of runs that differs by the thickness alone is the grid of `haz-19` (`cr-25`, thickness by class) against `haz-16` (`cr-24`, every single fault at 20 km); read at the grid node nearest to the midpoint of each forearc fault, the 26 faults inside the grid (the nine sections in Peru lie 17 to 110 km off it). Mean of the model's set:

| | crustal family alone | total |
|---|---|---|
| PGA, 475 yr | −3.8 to +10.8 %, median +4.4 % (up at 22 faults, down at one) | −0.2 to +0.5 %, median +0.1 % |
| SA(1.0), 475 yr | −3.2 to +14.8 %, median +5.0 % | −0.3 to +1.3 %, median +0.4 % |
| PGA, 2475 yr | −3.5 to +6.1 %, median +1.9 % | 0.0 to +1.4 % |
| SA(1.0), 2475 yr | −5.0 to +9.6 %, median +2.7 % | −0.1 to +1.9 % |

- Largest: Paranal +10.8 % (0.176 → 0.195 g), Salar Grande +9.7 % (0.292 → 0.320 g), Chomache +7.6 %, Chuculay 3 +7.1 %, Marga Marga +6.6 %; Mejillones +4.3 %, Valparaíso +4.8 %. Down: Zofri −3.8 % (0.264 → 0.254 g). The four faults cut by the slab top (24 to 28 km) rise by 1.7 to 4.9 %.
- The crust at these faults is 0.16 to 0.35 g of a total of 0.37 to 1.25 g at PGA 475 yr, so the total moves by half a percent at most.
- In the sources the same step was +49 % moment rate, +16 % N(≥ 6) and Mmax +0.1 to +0.2 on the forearc faults (`CRUSTAL.md`). My reading of why the hazard moves less, not tested: the slip rate is the same, the added area goes mostly into larger and deeper ruptures, and the background around the faults is equal in the two runs.
- These are the runs of 13 Dec, one step before the final model; `haz-22` and `haz-23` keep the 30 km and have no 20 km twin.

**Question for Pablo:** send the disaggregation `haz-25` (585 jobs on rs80, rs1, rs28; 9 to 14 h) when the grid's tables are written, or leave it to the clean final run? Recommendation: send it; it was part of step 4, it gives the scenarios the audit asks for (part 6), and the three patches wait half a day longer.

**THE STEP-4 TABLES ARE WRITTEN (REV_HAZ, 15 Dec, 00:13).** The grid `haz-23` has its tables, noise, check and 18 maps (`18 haz_grid: done`, 00:12:07) and the grid without faults `haz-24` is fetched (00:12:53); the disaggregation `haz-25` is left for later by Pablo and is not part of this run. The chain is not running any more: `config/`, the source runs and the code may change from here on, by the brief's rule.
- `haz-23`: 34 841 nodes, three periods, no empty value. Maximum at Huasco coast (71.54° W, 28.93° S): PGA 1.488 / 2.838 g at 475 / 2475 yr, SA(0.2) 3.658 / 7.337 g, SA(1.0) 0.593 / 1.214 g.
- Against the 25 sites (`haz-22`, the nearest node, up to 3.3 km away), mean of the model's set: −2.7 to +5.3 %; above 3 % only at Pucón (+3.8 to +5.3 %, the node 2.1 km from the site, beside the Liquiñe–Ofqui).
- Monte Carlo noise of the fractiles (two seeds, 500 sites): the model's set at most 2.8 % (2.3 % in `haz-19`); the two CSN sets at most 5.9 % (84 % fractile of SA(1.0) at 475 yr; 3.7 % in `haz-19`). Larger than before in the CSN sets; it bears on the open question of the grid fractiles by the rule.
- Against the grid before it (`haz-19`), PGA 475 yr: within 4 % north of 33° S; −8 to +12 % at 33–38° S (10 nodes beyond 10 %); −5 to +44 % at 38–47° S; +24 to +91 % at 47–51° S and +1 to +84 % south of it, every node of 47–51° S beyond 10 %. By family it is what the 25 sites showed between `haz-18` and `haz-22` (step 3 of FINAL_03): interface −2 to −7 % north of 47° S and about +50 % south of it, crust +14 to +54 % in the median, in-slab −10 % in the median at 38–47° S (to −41 % at single nodes). Not traced node by node.
- `run.yaml` of `haz-23` carries `tag: final-2026-12f-5-gfef68d5-dirty` (the take-up with `--no-tag`, above); `haz-24` carries `final-2026-12f`.

**Do the faults show in the hazard maps?** (Pablo, 14 Dec: "I want to check if we can distinguish the faults in the spatial hazard, at any RP or SA."; trial, not used: `trials/fixes_haz/faults_in_maps/with_without.py`, `maps.py`, `with_without_haz19.csv`, `.log`, `maps_haz19.png`, `zoom_haz19.png`.) The grid of the model against the same grid with the crust as background alone (no fault sources, no cut at Mw 6; interface and in-slab the same), mean of the model's set, from the hazard curves at 475, 2475 and 10 000 yr. Done on the pair of 13 Dec (`haz-19` with `cr-25` against the no-faults grid `haz-17` with `cr-24`), because `haz-24` is not fetched yet. Change of the total, largest node per stretch:

| stretch | PGA 475 yr | PGA 10 000 yr | SA(1.0) 475 yr | SA(1.0) 10 000 yr |
|---|---|---|---|---|
| 17–27° S | +4.1 % (Salar Grande: 0.926 → 0.964 g) | +0.6 % | +10.1 % | +4.5 % |
| 27–33° S | +0.3 % | 0.0 % | +2.5 % | +0.2 % |
| 33–37.8° S (Valparaíso to Santiago: San Ramón) | about +5 % | – | – | – |
| Liquiñe–Ofqui, 38–47° S | +90 % (38.2° S: 0.253 → 0.481 g) | +66 % | +92 % | +108 % |
| Magallanes–Fagnano | 0.012 → 0.340 g | 0.104 → 1.202 g | 0.008 → 0.214 g | 0.050 → 1.009 g |

- North of the Liquiñe–Ofqui system the faults do not show in the total at any period or return period, and less at long return periods than at 475 yr; in the crustal family alone they do (Salar Grande: crust 0.155 → 0.339 g at PGA 475 yr). SA(0.2) follows PGA.
- South of 38° S the two linked systems are the map. Beside them the total is lower with the faults than without: to −16 % at PGA 475 yr and −37 % at SA(1.0) 10 000 yr east of the Liquiñe–Ofqui at 45–46° S, to −20 % north of the Fagnano: the background there is cut at Mw 6 and the faults are far.
- Not the final pair: in `cr-26` the Liquiñe–Ofqui region starts at 37.8° S and the cut outside it is by buffers. To be run again on `haz-23` against `haz-24` when both are in (the same script, `PSHA9_HAZARD_ALT=hazard_grid.yaml`, `haz-24`).

**The same on the final pair, `haz-23` against `haz-24`** (15 Dec, 00:25; `with_without_haz23.csv`, `.log`, `maps_haz23.png`, `zoom_haz23.png`). The reading stands; largest node per stretch, change of the total:

| stretch | PGA 475 yr | PGA 10 000 yr | SA(1.0) 475 yr | SA(1.0) 10 000 yr | nodes above +10 % (PGA 475 yr) |
|---|---|---|---|---|---|
| 17–27° S | +4.4 % (Salar Grande: 0.908 → 0.948 g) | +0.7 % | +11.0 % | +5.7 % | 0 |
| 27–33° S | +0.4 % | 0.0 % | +2.9 % | +0.3 % | 0 |
| 33–36° S | +11.0 % (35.98° S, 71.39° W: 0.490 → 0.544 g) | +5.9 % | +13.8 % | +12.8 % | 2 |
| 36–37.8° S | +21.9 % (at the edge of the Liquiñe–Ofqui region) | +11.6 % | +24.0 % | +19.3 % | 29 |
| Liquiñe–Ofqui, 37.8–47° S | +84.5 % (38.0° S: 0.258 → 0.476 g) | +66.4 % | +91.2 % | +103 % | 1510 |
| south of 47° S | 0.012 → 0.358 g | 0.105 → 1.263 g | – | 0.047 → 1.056 g | 4524 |

- Valparaíso to Santiago: −1 to +6 % at PGA 475 yr; the +6 % is the San Ramón fault. The node at 35.98° S is where the Mesamávida fault was added in `cr-26` (my reading from the place, not checked against the trace).
- Lower with the faults than without only east of the Liquiñe–Ofqui at 45.4° S: −15.7 % at PGA 475 yr, −45 % at SA(1.0) 10 000 yr (829 nodes below −10 % at PGA 475 yr; 2939 in the pair of 13 Dec). South of 47° S none below −8.4 %: the cut by buffers.
- SA(0.2) follows PGA (36–37.8° S: +24.7 % at 475 yr).

**Answer (Pablo, 14 Dec, 23:20):** "Leave it for later". `haz-25` is not sent; the id stays free. Consequences: part 6 (the audit's Part 5 scenarios at Huasco coast and Fray Jorge coast) waits for a disaggregation; step 4 of this run ends with the tables of the grid `haz-23` and the fetch of `haz-24`, and "the step-4 tables are written" of the brief's rule then means those. Default taken: the three waiting patches and the Kuehn set go in after that, as the brief orders; a disaggregation sent afterwards is then one of the changed code and config (new run ids), not the twin of `haz-22`.

### Addendum, 15 Dec 00:30: after the step-4 tables, the changes applied (REV_HAZ)
**Done, in this order** (each from its script and log in `logs/fixes/`; no job was sent to a server):
1. **Quantile rule (part 1, item 29)** into `hazard/combine.py` and `hazard/post.py` from `trials/fixes_haz/quantile_rule.patch`, with its two tests (`apply_quant.sh`, `.log`): `test_hazard.py`, `test_pipeline.py` 24 passed, 1 skipped.
2. **`haz-26`: the tables of `haz-22` with the new rule**, beside the old (`config/hazard_quant.yaml`, `logs/fixes/take_all.py`, `quant_run.sh`, `.log`): the 93 jobs of `haz-22` taken over, each built again and taken only with the same hash; its records point to the datastores of `haz-22` (`from_run`). Tables only (`hazard.csv`, `hazard_models.csv`, `shares.csv`, `tornado.csv`, `single.csv`, `mmax.csv`, `csn.csv`, `compare.csv` against `haz-22`); no figures, the means are equal (largest change of a mean 0.0). The change is the trial's to the digit: total median at PGA 475 yr −6.1 % at La Serena (1.168 → 1.097 g), −0.5 to −0.7 % at Copiapó, Ovalle, Los Vilos, nothing elsewhere; other fractiles of the total within 0.1 % (0.3 % at SA(0.2)); median at 2475 yr to −8.1 %, SA(0.2) −1.3 %, SA(1.0) −2.4 %; interface to −7.9 % (to −9.0 % at SA(0.2)); in-slab median to −17.4 % (−24.9 % at 2475 yr), 84 % fractile −4.2 to −10.0 %; crustal median to −22.7 %.
3. **Chain order with the lock of the queue, and SA(0.3)** from `trials/fixes_haz/chain/chain_order.patch` and `trials/fixes_haz/sa03/sa03.patch` (`apply_chain_sa03.sh`, `.log`), after `haz-26` was written so that its jobs keep the three periods: `test_hazard.py`, `test_pipeline.py`, `test_gsims.py`, `test_disagg.py` 43 passed, 1 skipped; the chain prints dry.
4. **`HAZARD.md`** to `haz-23`, `haz-24`, `haz-26`: the runs behind the numbers, the quantile rule and what it moves, the grid's check, noise and maximum, the faults in the maps, SA(0.3).

**Outputs:** `runs/hazard/haz-23` (grid: tables, 18 maps), `runs/hazard/haz-24` (grid without faults), `runs/hazard/haz-26` (25 sites, new rule); `config/hazard_quant.yaml`; trials `trials/fixes_haz/forearc_depth/`, `trials/fixes_haz/faults_in_maps/` (trial, not used).

**Changed files:** `src/psha9/hazard/combine.py`, `post.py`, `remote.py`, `tables.py`, `src/psha9/pipeline.py`, `config/hazard.yaml`, `hazard_grid.yaml`, `hazard_disagg.yaml`, `hazard_quant.yaml` (new), `tests/test_hazard.py`, `tests/test_pipeline.py`, `docs/methods/HAZARD.md`, this file. Not mine and still uncommitted in the tree: `src/psha9/crustal/build.py`, `tests/test_crustal.py` (REV_CR).

**Defaults taken:** `haz-26` holds tables only, no figures; `config/hazard.yaml` still names `haz-22` to `haz-25` as its runs, the ids of the clean run are set when it is prepared with the other stages'; the copies of code under `trials/fixes_haz/chain/` and `trials/fixes_haz/sa03/` (a, b, c) stay on disk, outside git.

**Left to do:**
- **Kuehn 2020 as the tornado row `gmm_kuehn` (part 2):** not done. It needs the set in `config/model.yaml` and jobs of its own at the 25 sites (the interface tree with that model; about five minutes on pansito for the reference path in the trial, the tree on rs80). The trial's numbers stand in `GROUND_MOTION.md` until then. Recommendation: put the set into the trees of the clean run, where the row then costs one more model in the interface jobs, instead of a run of its own now.
  **Answer (Pablo, 15 Dec, 00:35): "No, kuhn no ira".** Kuehn 2020 goes neither into the trees of the clean run nor into a run of its own: part 2 of this brief is closed without the row. **For the orchestrator: this takes back the row of DECISIONS item 28** (the three interface models stay; the row `gmm_kuehn` is not made). `GROUND_MOTION.md` says so in its four places (the tornado list, "The rule keeps four", item 15 of "chosen after a result", row 16 of the table) and keeps the trial's numbers marked as a trial.
- **Part 6**, the audit's Part 5 scenarios: waits for a disaggregation (Pablo, 14 Dec: "Leave it for later").
- **Grid fractiles by the rule** (question 1 above, open): the drawn median of the total was 15 % above the rule's at La Serena in the trial; the CSN sets' noise rose to 5.9 % in `haz-23`.
- **Not tested:** the lock on the servers (`flock` there), the grid's interface and in-slab chunks on rs1, a job with four periods.
- The run ids and the tag of the clean final run; it starts on Pablo's word only.

**Git commands for Pablo** (from `/data/PyCharmProjects/psha_chile`; the two files of REV_CR are left out):
```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/src/psha9/hazard/combine.py psha_chile9/src/psha9/hazard/post.py psha_chile9/src/psha9/hazard/remote.py psha_chile9/src/psha9/hazard/tables.py psha_chile9/src/psha9/pipeline.py psha_chile9/config/hazard.yaml psha_chile9/config/hazard_grid.yaml psha_chile9/config/hazard_disagg.yaml psha_chile9/config/hazard_quant.yaml psha_chile9/tests/test_hazard.py psha_chile9/tests/test_pipeline.py psha_chile9/docs/methods/HAZARD.md psha_chile9/docs/methods/GROUND_MOTION.md psha_chile9/orchestration/FIXES.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FIXES_01 (REV_HAZ): quantile rule of OpenQuake 3.26 (item 29, haz-26), chain sends grid and disaggregation together with a queue lock, SA(0.3) as fourth period; no Kuehn row (Pablo, 15 Dec); HAZARD.md on haz-23, haz-24"
```

## Report FIXES_01 (REV_SRC)

14 Dec. Notes only: no code, no config, no run touched; nothing the grid or the disaggregation reads. No git.

### Done
- Read first: the audit's top ten (`AUDIT_FINAL.md`), DECISIONS items 27–32, then the audit's lists for my notes (`runs/audit/audit-01/part1/INSLAB.md`, `part1/INTERFACE.md` parts B and C, and my rows of `numbers.csv`).
- **`INSLAB.md` brought to the final runs** (`is-09` on `stats-23` / `cat-41` / `data-12`, rows `stats-24` to `-26`, hazard `haz-22`). All 7 rows of `numbers.csv` marked moved or reversed and all 18 disagreements of section 4 of the audit's list are fixed or, where they are DECISIONS's own lines, listed below for the orchestrator. Every number I wrote was read from the runs by me, except the audit's own measurements, which the note names as the audit's.
- **The in-slab shortfall against the properly resampled interval** (the audit's reversed row). Rerun as a trial on the final runs (`trials/shortfall_interval/`, trial, not used); it reproduces the audit:

  | Mw ≥ 6.5, per year | events | model | observed | model against observed | 90 % interval of the observed | resamples below the model |
  |---|---|---|---|---|---|---|
  | whole slab | 72 | 0.605 | 0.735 | −18 % | 0.572–0.913 | 10 % |
  | slab top ≥ 50 km | 39 | 0.439 | 0.538 | −18 % | 0.397–0.696 | 14 % |
  | slab top < 50 km, south of 30° S | 19 | 0.072 | 0.105 | −32 % | 0.048–0.174 | 20 % |
  | slab top < 50 km, north of 30° S | 14 | 0.095 | 0.092 | +4 % | 0.040–0.153 | 55 % |

  - The 18 % holds; it is inside the spread of the record, at about its 10th percentile. The note said "below the 90 % interval (0.736–0.908)": that interval was Report IS_05's, made by resampling only the 68 sequences of the 72 large events among themselves (the count cannot vary), and of the plain rate, not of the rate with the magnitude-error count that the model is compared with. Rebuilt that way on the final runs it is again 0.736–0.908.
  - The closest to the edge: Mw ≥ 7 under the slab top ≥ 50 km, 0.111 against 0.184 per year (13 events; interval 0.103–0.273; 7 % of the resamples below the model).
  - The note now says: the fits sit below the observed rate of the large events, inside its spread, and are kept.
- **Other changes in `INSLAB.md`:**
  - the fits, the pairs, the lists, the tornado table, the verdicts, the crop and the catalogue rows on `stats-23` / `is-09` / `haz-22` (the shallow fit +0.11 %, the rest equal; the in-slab column of the tornado within 0.1 point of `haz-18`, the total column within 1 point);
  - the pattern shift on the final runs, from the audit's rerun of my script (`work/is/shift09.py`, the trial's script with the run names changed; tables read by me): +9.2 % north, −9.8 % south; 15 of 15 bands inside (14 on the frozen runs, a difference of 0.004 per year); the bound at Huasco coast −2.5 % of the total (−7.3 to +2.1 %). "The size is under the 5 % line" is taken out as a reason for keeping the shift (DECISIONS: "the value at Huasco is not the criterion");
  - the nodal planes are chosen by hand in the config ("chosen with Pablo (20 Nov)"), not computed from the summed tensor; the tensor is only a check (Kagan angle 0–5.8°);
  - the pattern's kernel settings on the depth events give another smoothing (the floor binds for half of the 61 540 events); the slice hypocentre rule counts effective events and keeps 0.5 km inside the slice; the nest's hypocentres come from the slab's depth model, built without the nest events (median 170 km against 185 km for its Mw ≥ 5 events);
  - every hazard job reads the lists from Mw 5.5 (item 9), not only the tornado jobs; the S-test calibration is still in `is-09`; "After the freeze" rewritten as what the final run took in;
  - Strasser's and Allen–Hayes's intraslab relations used outside their data ranges (5.9–7.8 and 7.3–8.3), aspect ratio 1 without a reference: stated;
  - citations: Zaliapin and Ben-Zion is held in `refs/`; werner_2011 p. 1634, allen_hayes_2017 p. 1249 and strasser_etal_2010 p. 943 marked as read by the audit's reader, not by me;
  - a first flag with four session defaults the audit found and nobody decided (Questions below).
- **`SEGMENTATION.md`** on `stats-23`, `if-12`, `haz-22`: the 4 moved rows and both disagreements. `master_own` over the 25 sites, three measures and two return periods: −39.2 to +18.2 % of the interface, −28.7 to +9.6 % of the total (it was −41.9 to +12.0 and −31.9 to +5.7 % in `haz-18`). seg4 10.8 expected against 7.3 observed at Mw ≥ 7 (Copiapó 1859 at Mw 7.5); every segment and master-unit check stays inside.
- **`INTERFACE_SEGMENTATION.md`**: it is the record of the trials, so the trial numbers stay, each with its run. The 40 moved rows and the 7 disagreements are fixed by: the status line (applied since `if-07`, final run `if-12`); the final-run number beside each trial number that has a counterpart; a column "final run (`haz-22`, 23 sites)" in the tornado table of section 13; a note in section 12 that item 17 changed the Antarctic count and with it the rate (0.138 at 1.97 cm/yr, N(≥ 6) 0.157 per year, 2.1 times before; chosen after a result); 6.7 cm/yr and Allen–Hayes alone marked; the 2° band check dropped (DECISIONS, "Validation of INTERFACE.md"); a new section 14 with every moved number, trial against final run.
- **`INTERFACE.md`: not touched.** REV_HAZ wrote in this file at 02:40 that it takes every row of `numbers.csv` for `INTERFACE.md` and section 4 of the audit's list, and was already writing in the note. Two sessions in one file would overwrite each other, so I left all of it (Defaults taken).

### Outputs (run ids, paths)
- No run. Notes: `docs/methods/INSLAB.md`, `docs/methods/SEGMENTATION.md`, `docs/methods/INTERFACE_SEGMENTATION.md`.
- Trial, not used: `trials/shortfall_interval/` (`interval.py`, `run.sh`, `interval.log`, `interval.csv`); read-only on `is-09`, `stats-23`, `cat-41`.

### Figures to look at
None new. The table above is the result.

### Decisions with Pablo (in his words)
- Question 1 below, the wording of the in-slab shortfall (15 Dec): "State it so". The paper states the fits as 18 % below the record at Mw ≥ 6.5 and inside its 90 % interval, kept as decided on 11 Dec. No model change.

### Defaults taken
- `INTERFACE.md` left whole to REV_HAZ, on its note in this file; the brief gave me only what REV_HAZ does not cover.
- "Final runs" = `haz-22` and what its `run.yaml` reads: `if-12`, `is-09`, `stats-23` (rows `stats-24` to `-27`), `cat-41`, `data-12`.
- `INTERFACE_SEGMENTATION.md` keeps its trial numbers as history with the run named, and gains the final-run numbers beside them and in section 14, instead of being rewritten on the final run.
- The pattern-shift numbers of the final runs are taken from the audit's rerun of my own script (I compared the two scripts: only the run names differ) and its tables, not rerun by me.
- The audit's measurements that I did not recompute (the floor binding for 49.7 % of the depth events, the nest's depths, the pooled pattern at −12 %, the kernel at the cell centre, the 2 721 cells of the crop) are in the note as the audit's.
- The shortfall rerun is a trial in `trials/`, needed because the audit's script printed its interval to the screen and saved no log.
- One number of `numbers.csv` not followed: the in-slab at Fray Jorge coast "0.942 g" is the reference path of the tornado; the tree's in-slab mean in `hazard.csv` is 0.950 g, and the note gives that (0.95 of 1.40 g).
- The audit says DECISIONS (lines 11 and 85) carries "below the 90 % interval". It does not: both lines give only the 18 %. The note says so.

### Questions for Pablo
1. **The in-slab shortfall, how to word it.** *Answered on 15 Dec: "State it so".* With the interval done properly the fits are 18 % below the record at Mw ≥ 6.5 and inside its 90 % interval (10th percentile), not below it. Recommendation: keep the fits (as decided on 11 Dec) and state it in the paper as a shortfall inside the spread of the record, with the one place near the edge (Mw ≥ 7 below 50 km, 7th percentile). No model change.
2. **Four session defaults the audit found, never put to you** (none measured): the pattern's kernel settings used on the depth events and on the Jujuy nest; the nest's hypocentres from the slab's depth model (median 170 km against 185 km for its events); the corner kept fixed in the three (a, b) branches; aspect ratio 1 of the in-slab ruptures (Strasser's own length and width give about 1.4 at Mw 7 and 2.3 at Mw 8). Recommendation: approve them as they are and state them; if one is to be measured, the aspect ratio (a tornado row at the next rebuild), since it is the only one that acts on the large ruptures under the coast.

### Requests for other sessions
- **Orchestrator, DECISIONS lines behind the final run** (the notes flag them; I do not write DECISIONS):
  - D-IS-07: the planes are "the east-dipping plane of the best double couple of the summed tensor" → chosen by hand in `config/stats.yaml`, within 0–5.8° of it.
  - D-IS-13, D-HAZ-12, D-HAZ-13: the crop's sizes of the `is-04` trial (18–57 %, −4 to −18 %, −17 %) → 21–30 % of the coastal in-slab PGA, at most −9.6 % of the total (`haz-22`).
  - D-LT-08: in-slab levels "≤ 3.4 %" → crop 9.6 %, catalogue rows 6.5 %, pad 4.7 %, scaling 4.0 %, all under the 10 % line.
  - The first block (6 Dec) names `is-06` on `stats-13`; D-IS-06 says the lists run "from Mw 5.5" (they start at 5.0 and are read from 5.5).
  - Lines 11 and 85 (the 18 % shortfall): add that it is inside the spread of the record.
  - "Validation of INTERFACE.md" says the Antarctic b is "from seg7 (0.844)"; in `stats-23` the unit is seg1, the southernmost (`config/stats.yaml`: `b_from: seg1`).
- **REV_HAZ (`INTERFACE.md`)**, numbers I read from `if-12` / `stats-23` while doing the segmentation note, in case they help the check: the margin's fit 2 295 events, b 0.957, N(≥ 5) 29.30 (22.3–38.9), N(≥ 7) 0.358, N(≥ 8) 0.0393; the seismic fit 0.564 of μ A v and 0.705 of the budget (0.50–0.98); characteristic event once per 592 yr; the pairs' ratio 2.06 (negative binomial 2.10, Poisson 1.68); weighted N(≥ 8) of the tree 0.0405; checks: moment within 2.7 × 10⁻⁵ (44), list N within 0.12 % (20 lists), OpenQuake 5 × 10⁻⁹ and 1.8 × 10⁻⁶; 81 source files, 4 in the tree, 28 tornado rows; Antarctic from 1964: 2 events, tail mean 6.296, 0.088.
- **REV_STATS / the clean-up:** the corner-lowering case is also in `interface/mfd.py:50-51` (my code). No list of `if-12` reaches it, but STATS reaches it in 3.95 % of its resamples, so "a stop with an error" there needs the resamples exempted. Not changed here (notes only; code waits for the step-4 tables).

### Learnings (proposed lines)
- An interval of an observed rate of large events must let their number vary: resample the sequences of all events, not only those of the large ones.
- A script that prints its result saves it too (log beside the script); a number that exists only on a screen cannot be checked later.
- When two sessions share a note, the first to start claims it in the brief's file; the other leaves it.

### Left to do
- `INTERFACE.md`: with REV_HAZ. When its report is in, I can read the source parts of the note against `if-12` if wanted.
- Section 4 ("Review with Pablo") of `INSLAB.md` and `SEGMENTATION.md` is still empty.
- The code items waiting for the next rebuild, outside this brief: the corner-lowering case in `interface/mfd.py`; the S-test calibration out of the in-slab build.

### Git commands for Pablo (notes only; from `/data/PyCharmProjects/psha_chile`)
```
git add psha_chile9/docs/methods/INSLAB.md psha_chile9/docs/methods/SEGMENTATION.md psha_chile9/docs/methods/INTERFACE_SEGMENTATION.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_SRC.md
git commit -m "psha9 FIXES_01 (REV_SRC): in-slab and segmentation notes brought to the final runs after the audit; the in-slab shortfall inside its interval"
```
`trials/shortfall_interval/` is ignored by `psha_chile9/.gitignore` (as `trials/pattern_shift/`); to keep it in git: `git add -f psha_chile9/trials/shortfall_interval/interval.py psha_chile9/trials/shortfall_interval/run.sh psha_chile9/trials/shortfall_interval/interval.csv psha_chile9/trials/shortfall_interval/interval.log` before the commit.

## Report FIXES_01 (REV_CR)

14 Dec, pansito. State: **done**, except one stale comment in `config/model.yaml` that waits for REV_HAZ's word (no `config/` change while the grid runs).

**In short.** The double count is fixed and tested. Patagonia's faults plus background are **3.41** times its fit at Mw ≥ 6, not 5.82, and its count test passes (**p 0.150**, not 0.021). The rebuilt source files are byte-identical to `cr-26`'s (137 of 137), so the hazard was right, as the audit said. The two notes are on the final run.

### Done

**1. The double count (audit finding 5).**
- **Cause.** `build.mf_cls` added every rate of a linked system to its class and to its region. Where a unit is both (Patagonia, backarc: `region_of` returns the class where no region applies), the same unit received the rate twice. Only Patagonia has a linked system, so only Patagonia was wrong, and the row "all" with it.
- **Fix.** `src/psha9/crustal/build.py`, `mf_cls`: the three loops add to the set of the two names, so a unit is counted once. Nothing else changed.
- **Test.** `tests/test_crustal.py`, `test_multifault_unit_rates_count_each_unit_once`: a toy system with two Patagonia sections, one linked rupture and one arc section; Patagonia must hold each rate once, the arc section must appear in its class and in its region, the other units nothing. 38 tests pass (`trials/fixes/cr/tests.log`).
- **Tables.** `runs/crustal/cr-27`, tables only. The whole build ran into a trial folder with the settings and inputs of `cr-26` (its SHERIFS outputs reused); the source files it wrote were compared with `cr-26`'s and not kept. Of the 38 tables 34 are byte-identical to `cr-26`'s; four differ (`class_mfd.csv`, `hist_checks.csv`, `join.csv`, `jump.csv`), only in the Patagonia and "all" rows of the multi-fault model (`trials/fixes/cr/compare.txt`).
- **The same error is in the tables of every earlier run with regions** (`cr-25`: 4.87). Those runs are not edited.

**Patagonia, multi-fault model (the tree's mean), `cr-27` against `cr-26`'s tables:**

| | as written (`cr-26`) | corrected (`cr-27`) |
|---|---|---|
| faults, N(≥ 6) per year (range over the branches) | 0.092 (0.053–0.137) | 0.046 (0.026–0.068) |
| faults / fit at Mw ≥ 6 | 4.83 | 2.42 |
| faults + background / fit at Mw ≥ 6 | 5.82 | 3.41 |
| the same at Mw ≥ 6.5 and ≥ 7.0 | 5.77, 5.74 | 3.38, 3.37 |
| count test, Mw ≥ 6 since 1976: expected against 1.40 observed (p) | 5.77 (0.021, fails) | 3.37 (0.150, passes) |
| Mw ≥ 7 since 1905: expected against 1.40 observed (p) | 1.17 (0.69) | 0.69 (0.50) |
| Mw ≥ 7.5 since 1830: expected against 1.40 observed (p) | 0.44 (0.35) | 0.25 (0.22) |
| all classes, faults + background / fit at Mw ≥ 6 | 1.27 | 1.20 |

Not changed, never doubled: the single joined Fagnano source of the tornado rows (0.048 per year, 2.56 times the fit, 3.54 expected, p 0.13) and Patagonia's fit (0.019 per year; 15 events).

**2. Item 24, the corrected numbers** (faults + background outside the buffers against the fit at Mw ≥ 6; `cr-26`, Patagonia `cr-27`): inland forearc **1.30**, backarc **1.14**, arc north **1.11**, Patagonia **3.41**, all classes 1.20. Item 24 has 1.31, 1.15, 1.14 and 5.8: the first three are the dry build of 13 Dec (before the final statistics), the fourth the double count. What stays true of item 24: Patagonia is the largest by far, it is the Magallanes–Fagnano slip rate, and the large Patagonia events lie off the fault. What changes: the excess is 3.4, not 5.8, and the multi-fault count test no longer fails.

**3. Notes.** `docs/methods/CRUSTAL.md` and `docs/methods/SHERIFS_setup.md` set to the final run (`cr-26`; Patagonia `cr-27`): the 21 rows of `numbers.csv` marked moved or reversed in CRUSTAL.md and the 3 in SHERIFS_setup.md, and the disagreements of section 4 of `part1/CRUSTAL.md`. Numbers of older runs kept as history name their run. The fault-model choices are left as they are.
- CRUSTAL.md, by subject: the run header; kernel n = 3; one hypocentre depth per class (new paragraph); the limit at 37.8° S and the fits table (`stats-23`); the completeness steps as the fits have them; 138 faults, 133 sources, Mesamávida; 71 faults of the region (34 / 37), 23 others; 28 of 133 and 42 of 133; the Fagnano rate, its bounds and its rake; the SHERIFS and inversion numbers; the join rewritten as buffers with the Liquiñe–Ofqui region cut whole, with a table per region; tree and tornado (31 rows); the parse check; the post-freeze items as done; "chosen after a result" items 1, 4, 5, 6, 9, 13 and new 5a, 5b, 5c; rules table (rows 2, 13, 16, 22, 26, 31, 32, 34, 37, 42, 43, 45, 47, 49, 61, 65, 66, 67 changed; rows 10a, 16a, 31a, 45a, 47a, 65a, 65b new).
- Flags added to the note: the DECISIONS entries that disagree with the code (below, under Requests), and the audit's list of choices that are ours and were never asked (density at cell centres, the stand-ins for two shapes on small faults, SHERIFS sections as whole traces).
- Where a statement rests on the audit's reading of a paper I did not open, the note says "by the audit's reading".

### Outputs (run ids, paths)
- `runs/crustal/cr-27/` (`tables/`, `run.yaml`): tables only; `run.yaml` says so and names `cr-26` as the sources. No source files, no figures, no `oqcheck.csv`.
- Code: `src/psha9/crustal/build.py` (`mf_cls`); `tests/test_crustal.py` (one test).
- Notes: `docs/methods/CRUSTAL.md`, `docs/methods/SHERIFS_setup.md`.
- Trial, not used (`trials/fixes/cr/`, not in git): `tables.py` and `tables.log` (the rebuild), `status.txt`, `tests.log`, `compare.py` and `compare.txt` (`cr-27` against `cr-26`), `cr_numbers.py` and `numbers_cr26.txt` (the numbers of the notes), `build/` (the whole build; can be deleted).

### Figures to look at
None made. The check figures of `cr-26` that draw Patagonia's multi-fault curve from these tables still carry the doubled curve; a run is not edited, so they were not redrawn.

### Decisions with Pablo (in his words)
None in this round.

### Defaults taken
- The fix went in while the grid runs. Checked first: the chain's remaining steps and `src/psha9/hazard/` import nothing from `psha9.crustal`, and `config/hazard.yaml` names `runs/crustal/cr-26`, so neither the fix nor the new folder is read by them. `config/` and `cr-26` were not touched.
- The tables were made by the whole build in a trial folder, not by a shortcut: it is the same code path as the run, and it gives the comparison of the source files for free.
- `cr-27` is a tables-only run. The next full crustal build takes `cr-28`.
- A helper script of mine was named `numbers.py` for about a minute, a name of Python's own library, in the folder the rebuild runs from; renamed before the rebuild started (it ran after, exit 0).
- New row numbers in the rules table carry a letter (10a, 65b), so the old numbers quoted in DECISIONS and the audit still point to the same rows.

### Questions for Pablo
None. The science questions here are the audit's and wait for the fault research (item 27).

### Requests for other sessions
- **Orchestrator.** Item 24 restated with the numbers above. Audit finding 10 quotes "2.9 times the region's N(≥ 6)" for the Fagnano: that is the reference branch (0.055 / 0.019); the tree's mean is 2.4. DECISIONS entries that disagree with the code: D-CR-03's bracket (n = 5; it is 3), D-CR-04 (no bracket for the depth per class), D-CR-13's bracket (no word of the Liquiñe–Ofqui region cut whole), D-CR-18's bracket (the in-buffer target, reversed by item 22), D-MF-02 (4.4–6.8 given as Mendoza 2015), D-MF-03 (Mmax 7.9; it is 7.8), item 15 (pp. 22–23, not "p. ~20"), item 21 ("38 below 30 km": 36 below, 2 above).
- **REV_HAZ.** Tell me when the step-4 tables are written: `config/model.yaml` lines 6–8 still say "single-fault thickness 20 km" in a comment. If `HAZARD.md` or `CSN_COMPARISON.md` quote Patagonia at 5.8 or its count test at p 0.021, the corrected values are 3.41 and 0.150.
- **FIG.** Any figure that draws Patagonia's fault curve or total from `class_mfd.csv` or `join.csv` of `cr-26` should read `cr-27`.

### Learnings (proposed lines)
- Where rates are added "to the class and to the region", a unit that is both must be counted once; test it with a toy case.
- A number in a note names its run, or it cannot be checked later.
- A helper script must not carry the name of a Python library module.

### Left to do
- The comment in `config/model.yaml` (after step 4).
- The 24 rows of `numbers.csv` marked "cannot check" in my two notes were left as they are.
- The check figures of the crust with the corrected Patagonia curve come with the next crustal build.

### Git commands
```
git add psha_chile9/src/psha9/crustal/build.py psha_chile9/tests/test_crustal.py psha_chile9/docs/methods/CRUSTAL.md psha_chile9/docs/methods/SHERIFS_setup.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_CR.md
git commit -m "psha9 FIXES_01 (REV_CR): a unit that is class and region counted once in the multi-fault tables (Patagonia 3.4, not 5.8); crustal notes on the final run"
```
`runs/` and `trials/` are ignored by `psha_chile9/.gitignore`, so `runs/crustal/cr-27` and `trials/fixes/cr/` stay out of git, as every run.
