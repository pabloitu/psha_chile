# METHODS session

## Brief METHODS_01 (23 Nov): method notes and review of every decision so far

**Goal:** four method notes that describe what the frozen model does (DATA, CATALOGUE with magnitudes, CLASSIFICATION, STATS), with every rule traced to who made it and to the code that does it. Then Pablo reviews every rule, his own included, one note at a time. Nothing is rerun: this is the description and the review of what is frozen (D-ORC-05).

**Read first:**
- `psha_chile9/CLAUDE.md`.
- `orchestration/DECISIONS.md` (the current rules) and `orchestration/archive/DECISIONS_full_2026-11-23.md` (the same rules with reasons, numbers and Pablo's words); `orchestration/DECISIONS_history.md` (replaced rules).
- The session reports in `orchestration/archive/`: DATA_1–4, CAT_1–4, STATS_1–5. Use them for the numbers and for who decided what.
- Existing notes: `docs/methods/CLASSIFICATION.md` (to revise), `docs/methods/SEGMENTATION.md`, `docs/CATALOGUE_README.md`, `data/raw/README.md`, `data/raw/CHANGES.md`.
- Code and settings, to check what is implemented: `config/{data,catalog,stats}.yaml`, `src/psha9/data_processing/`, `src/psha9/catalog/`, `src/psha9/stats/`.
- For "inherited": psha_chile8 `DECISIONS.md` and its catalogue notes (read-only).
- Citations: `docs/REFERENCES.md`.

**Tasks:**
1. Write `docs/methods/DATA.md`, `CATALOGUE.md` (sources, matching, locations, depths, magnitudes), `CLASSIFICATION.md` (rewrite the existing one) and `STATS.md` (completeness, fits, declustering, nodal planes, depth model, moment budget and rule H). Each note has two parts:
   - **Method:** plain text that could become the paper's method section, with citations by key and page; the numbers from the frozen runs (`data-09`, `cat-17`, `stats-06`, `stats-09`).
   - **Rules table:** one row per rule. Columns: id (D-…), the rule in one line, why (one clause), whose call, implemented in, effect.
     - **Whose call:** "Pablo" with his words and the date where the archive or a report quotes him; "session default" where a session chose it and Pablo only accepted a report or never saw it; "inherited" where it came from psha_chile8 without being discussed again; "orchestrator" where I wrote it without a quote.
     - **Implemented in:** the config key or `file:function` that does it, or "not found" if you cannot find it in the code.
     - **Effect:** what it moves (rates, b, class totals) if a report measured it; otherwise "not measured".
2. List separately, at the top of each note's table, any rule where the description and the code disagree, any number in DECISIONS that the runs do not reproduce, and any claim that rests on a citation marked "not read".
3. Review with Pablo, one note at a time, every rule: first the rules that are not his, then his own. For each: the rule, why, what it moves, your view in one line. He answers keep, change, or science question. One rule at a time is too slow: show them in groups of about five, numbered, so he can answer by number.
4. Write his answers under "Decisions with Pablo", in his words. A change is written as a change for the source stages, unless it would move something upstream outside the bootstrap spread: then it is a science question, listed for the orchestrator, and nothing is rerun.

**Out of scope:** no code, config or data changes; no runs; no new trials. If a rule cannot be checked without running code, say so in the table.

**Time:** reading about half an hour; the notes about one to two hours (CATALOGUE and STATS are the long ones); the review as long as Pablo wants. Save state between notes.

**Done when:** the four notes exist, Pablo has gone through all four, and the report is written.

**Report:** below this brief, with the headings of CLAUDE.md. The last chat line is "Report written to `orchestration/METHODS.md`."

## Report METHODS_01 (23–24 Nov)

### Done
- Read CLAUDE.md, the brief and every file it lists (DECISIONS current, full and history; DATA_1–4, CAT_1–4, STATS_1–5; the method notes, data sheet, README, CHANGES; configs and the code of the three stages; psha_chile8 DECISIONS sections Catalog to Statistics). Numbers checked read-only against `data-09`, `cat-15`, `cat-16`, `stats-06`, `stats-09`.
- `docs/methods/DATA.md` written (method, flags, 29 rules) and reviewed with Pablo (section 3 of the note).
- `docs/methods/CATALOGUE.md` written (method, 5 flags, 40 rules) and reviewed with Pablo (section 3 of the note).
- `docs/methods/CLASSIFICATION.md` rewritten (method, 8 flags, 25 rules) and reviewed with Pablo (section 3 of the note).
- `docs/methods/STATS.md` written (method, 10 flags, 39 rules) and reviewed with Pablo (section 3 of the note), except row 30 (open). Added on Pablo's answers: the reasons each tried method failed ("Tried and not used"), the weight-1 numbers of `stats-06`, the numbers and figures behind the declustering and the historical steps, the two doubtful links.
- No code, config, data or run changed; psha_chile8 read only.

### Outputs (run ids, paths)
- `docs/methods/DATA.md`, `docs/methods/CATALOGUE.md`, `docs/methods/CLASSIFICATION.md`, `docs/methods/STATS.md`.

### Figures to look at (paths, and what to compare with)
Existing figures, registered in STATS.md as the backup of rules (none made here):
- `runs/stats/stats-06/figs/weight1.png`: fits with weight-1 events only against all weights (interface share 0.25); compare with `runs/stats/stats-01/figs/weight1.png` (0.79).
- `runs/stats/stats-06/figs/declustered_scores.png`, `declustered_fmd.png`: the four declustering methods against the full catalogue (numbers in the STATS.md declustering table).
- `runs/stats/stats-06/figs/historical.png`: the historical steps against Hakimhashemi–Grünthal and Albarello (`historical_checks.csv`).
- psha_chile8 `fits/figs/arc_regions_2026-11-16f.png`: the arc by latitude (tried, not used).
- psha_chile8 `fits/figs/2026-11-18/methods.png`, `synthetic_methods.png`: the estimators on the catalogue and on synthetic catalogues (Ogata–Katsura fails on the catalogue, works on the synthetic ones).

### Decisions with Pablo (in his words)
- General (23 Nov): "In practice, all these changes should appear in the fits when re-running the final model (repro package), since they all look like infinitesimal changes." Small changes found in the review go into the final run (the reproducibility package), not now.
- DATA flags: interface segments by footprint: "Interface should be perpendicular to the trench, not fitted by latitude band." New arc: "Yes the code now reads the new arc. THe final run (for repro) should update this, not now." Z1.0 / Z2.5: "z1.0 and z2.5 should be default values, I think only a couple GMMs use it right? PLease check." (checked: only ASK14, CY14 (Z1.0) and CB14 (Z2.5) read them; no subduction GMM of GMM-FIT or GMM-1R does for South America.)
- DATA 1 (D-DAT-01a, interface units): change, in the final run: "I think this change latitude/perpendicular could be done in the final run."
- DATA 2 (D-DAT-01d, in-slab draft north of 17.1° S): keep: "Ok. Should we leave it to the final run? It doesnt change it will change much."
- DATA 3 (D-DAT-01e): "keep". DATA 4 (D-DAT-02a): "Ok, keep". DATA 5 (D-DAT-02e): "ok keep". DATA 6 (D-DAT-03c): "keep".
- DATA 7–12: "As recommended": 7 (D-DAT-04), 8 (D-IF-03b), 10 (D-IS-11a), 11 (D-HAZ-05a) keep; 9 (D-IF-10a) keep, and the 30° dip of the Antarctic plane is stated as having no cited source (or a source is cited); 12 (D-HAZ-01a) change: Z1.0 and Z2.5 are the GMMs' own Vs30 defaults (OpenQuake −999 in the HAZ job), not values in the site files.
- DATA 13–18 (D-DAT-01b, 01c, 02b, 02d, 03, 05): "As recommended", keep.
- DATA 19–23 (D-DAT-06a, 06b, 06c, D-CR-07 data part, D-DAT-07): "As recommended", keep; maldonado_2021 (CHAF) to be read before it is cited; San Ramón's southern 17.6 km added only with a published basis; the new arc enters in the final run.
- DATA 24–29 (D-CLS-07a, D-CLS-08a, D-IF-03a, D-IF-10b, D-HAZ-01b, D-HAZ-05b): "As recommended", keep; the paper states that 19.1° S is the least certain limit and that 26° S was kept so the segment can be fitted; the Puerto Williams coordinates (entered from memory) are checked before the final run.
- CATALOGUE flags, "As recommended": (1) D-CAT-13 reworded to what the code does (the event takes the global order; the far local record stays last); (2) the conversion of the 43 Centennial untyped values (Ms − 0.2) is stated in D-MAG-04; (3) the pre-1964 depth rule and the σ per kind of Mw are added to DECISIONS; (4) the acceptance tests are drawn in the final run; (5) "49 events of Mw ≥ 7 by rule" corrected to 47 (`cat-16`).
- CATALOGUE 1–6 (D-CAT-01, 03a, 05, 06, 08a, 09): "As recommended", keep; the GCCEL paper (Bergman et al. 2023) to place in `refs/` before it is cited.
- CATALOGUE 9 (D-CAT-14a), Pablo: "Why the first source that actually solved for it? Don't we have a preference rule?" Answered: the depth follows the location's source order (D-CAT-12, with the changes of D-CAT-14b); rule 9 only skips defaults and locator-fixed depths (4 395 events of Mw ≥ 4.5 take a depth from a source lower in the order than their location). New wording: "The depth follows the location's source order (D-CAT-12, with the offshore and shallow changes of D-CAT-14b), skipping any source whose depth is an agency default or fixed by the locator; a fixed ISC-EHB L1 depth counts."
- CATALOGUE 7–12 (D-CAT-11, 13, 14a, 14f, 15b, 16): "As recommended", keep; 8 and 9 reworded, 10 added to DECISIONS.
- CATALOGUE 13–18 (D-CAT-21, D-MAG-01, 02, 03, 04, 05): "As recommended", keep; 17 reworded (Centennial untyped values), 18 reworded: surface-wave magnitudes for events "not known to be deeper than 60 km".
- CATALOGUE 19–23 (D-MAG-06, 07a, 10, 12, σ per kind): "As recommended", keep; the 0.3 of D-MAG-06 stated as a chosen value (about twice the spread between agencies); Hausman and Wise (1977) to place before it is cited; the acceptance tests drawn in the final run; the σ per kind of Mw added to DECISIONS.
- CATALOGUE 24–29 (D-CAT-02, 03b / D-MAG-11, 07, 08b, 10, 12): "As recommended", keep; the final run uses the same frozen sources (no ISC refresh).
- CATALOGUE 30–35 (D-CAT-14b, 14c, 14d, 14e, 15a, 17): "As recommended", keep.
- CATALOGUE 36–40 (D-CAT-18, 24, D-MAG-07b, 08, single-event rows): "As recommended", keep; D-CAT-24 with 47 events by rule; Stallone and Spassiani (2026) read before it is cited.
- CLASSIFICATION flags, "As recommended": (1) the Moho fade at 40 km removed in the final run (one sharp boundary at the slab top); (2) the 50 km crustal cap over the deeper slab and (3) the Antarctic interface rule added to DECISIONS; (4) D-CLS-02 reworded to 0.30 of the thickness; (5) the check figures take the seven segments in the final run; (6, 7) D-CLS-06 numbers corrected (1 429 events; the frozen shares 0.55–0.71 below Mw 5.5 and 0.44–0.82 from 5.5 over the shallow slab); the REFERENCES row of haynie_2026 fixed (file `haynie_etal_2026.pdf`) and pages added before the paper; Frohlich 1992 and 2006 to place.
- CLASSIFICATION 1–7 (D-CLS-01, 02, 06b, 06c, 06d, 07b, 09b): "As recommended", keep (2 reworded).
- CLASSIFICATION 8–14 (D-CLS-10, 11, 12, Antarctic rule, crustal cap, Moho fade, share bins): "As recommended": keep, the Antarctic rule, the crustal cap and the share bins written into DECISIONS; the Moho fade removed in the final run.
- CLASSIFICATION 15–20 (D-CLS-03a, 03b, 03c, 04, 05, 06a / 13): "As recommended", keep.
- CLASSIFICATION 21 (D-CAT-23a, Mw ≥ 8 rule): change, in the final run: "Could he just coded in the override, so we don't have an extra rule. Just own criterion, unless a reference suggest is intraslab." Only 1600-02-28 still depends on the rule (every other Mw ≥ 8 event without a depth has a literature row); it gets an "own criterion" interface row and the rule leaves DECISIONS and the code (reverses the general rule chosen on 20 Nov). Then "As recommended".
- CLASSIFICATION 24 (D-CLS-08b): "I doni't understand 24 and ghow it relates to other decisions. Can you walk me through it and tell me the imnplications?" Explained (class band to a slab top of 60 km against source bottoms of 50 / 60 km; 4.6 % of the interface weight of Mw ≥ 5, and 1922 Atacama, lie at slab tops of 50–60 km); then "As recommended": keep; D-DAT-01 says the interface fit area reaches 60 km down-dip while the reference source stops at 50 km; in the final run the segment count by footprint uses the edge–60 footprints (or the limit lines), never the edge–50 ones.
- CLASSIFICATION 22, 23, 25 (D-CAT-23b, D-CAT-22, D-CLS-09a): "As recommended", keep.
- STATS flags, "As recommended": (1) segments counted by footprint in the final run (decided in DATA); (2) D-IS-04 reworded to the fixed 25-neighbour kernel; the final run uses the pattern kernel calibrated in IS; (3) one moment constant in every stage (first 9.1; replaced at STATS 24 by 9.05, the constant of OpenQuake); (4) the Antarctic budget at 1.82 cm/yr in the final run; (5) the comparison cases of D-IS-13 and D-CR-06 dropped (native magnitudes adopted; Aysén takes its Mw by rule); (6) D-CR-16 reworded: no run checks Mw ≥ 7.5; at Mw ≥ 7 Patagonia passes by the half-event tolerance (0.09 expected, 1.4 observed); (7) D-STA-17 corrected (0.56 of μ A v; 0.70 of the budget at χ 0.8; segments 0.16–0.57); (8) 7.5 from 1830 kept (Hakimhashemi–Grünthal 1834; 1845 would leave out 1833, Mw 7.5, and 1835, Mw 8.3; 1837, Mw 8.6, stays by the 8.5 step), D-STA-03 reworded so it does not claim the automatic rule gives 1830 on every catalogue; (9) D-CR-05 backarc 0.71 / 0.29; (10) D-IS-05 one layer at 0.216. The method papers without a PDF are placed before they are cited.
- STATS 1–6 (D-STA-01b, 02, 06, 07, D-MAG-09, D-STA-09): "As recommended", keep; the short Mc(t) episodes stay an open question for later.
- STATS 7, 8, 12 (D-STA-10, D-STA-11, nodal-plane details): "Rest items, as recommended": keep; 12 (mechanisms inside each class's table; fewer than 15 weighted mechanisms take the fault system's plane) added to D-CR-05 / D-IS-07.
- STATS 9 (D-STA-14): "Inform and retrieve why they didn't worked. Important!" Retrieved from the psha_chile8 records (LEARNINGS, WORKLOG, `fits/FITS_history.md`, `fits/DECLUSTER.md`, DECISIONS) and written into STATS.md, "Tried and not used": each method with what it gave, why it was left out and where the trial is recorded.
- STATS 10 (D-STA-15): "Register any figure or number it changes nothing." Registered in STATS.md: figure `stats-06/figs/weight1.png`, numbers `stats-06/fits.csv` (`*_w1`). The row's numbers were from `stats-01`; in `stats-06` the weight-1 share of the interface rate is 0.25, not 0.79, because the class weights of `cat-16` average the band over each depth's error (453 weight-1 interface events of Mw ≥ 5 by depth, against 1 393 in `cat-05`).
- STATS 11 (D-STA-13b): "Store the numbers or trial figures proving them." Registered in STATS.md (declustering): the b and threshold in `stats-06/run.yaml`, the scores per method in `declustered_compare.csv` with `figs/declustered_scores.png` and `declustered_fmd.png`, the great events removed in `declustered_great.csv`, the check of the nearest-neighbour code against the paper's method (psha_chile8 `fits/DECLUSTER.md` section 12), and a table of b, rate ratios and great events removed per method.
- STATS 13–18 (D-IS-04b, D-IS-05, D-IF-02, D-STA-17, D-IF-01b, D-IF-07): "Yes", keep as recommended; Keefer and Bodily (1983) placed before it is cited.
- Pablo: "just a question, if all statistics of multiple branches are already built." Answered from `stats-06` and `stats-09`: built are the margin and seven segments, both shapes, pads 0.0 / 0.2 / 0.4, the full catalogue and the four declustered ones, the three (a, b) pairs of every fit (full and declustered), rule H at χ 0.7 / 0.8 / 0.9 with source bottoms 50 and 60 km, the Antarctic budget, the nodal planes and the depth model with its one-layer row; not built are the depth row with the zone limit at 0.65 of the thickness (left to IS), the binned rates (source stages) and `config/model.yaml` (D-LT-06). The final run rebuilds all of them with the changes of this review.
- STATS 19, 20, 23 (D-IF-10b, D-IS-08, D-CR-16): no comment; taken as recommended (keep; D-CR-16 with the wording of flag 6).
- STATS 21 (D-CR-06): "keep mmax 7.7, no pad. Maybe this would require a new stats re-run. If so, I'd tornado inslab mmax pad too." The arc reference takes Mmax 7.7 (Aysén 1960, pad 0.0), an exception to the one rule of D-STA-10; the Aysén comparison case is dropped. No new run is needed: `stats-06/fits_pad.csv` holds the arc at pad 0.0 (corner 7.52; N(≥ 7) 0.0094 against 0.0097 at pad 0.2), and the in-slab pad rows 0.0 / 0.4 are already built and in the tornado (D-STA-10).
- STATS 22 (D-IS-13): "I forgot about abe-converted old values, are they from GCMT pre 1964? Or just from an old catalog compilation from us? if the latter, just drop it." Answered: not GCMT (it starts in 1976); they are the Abe (1982) values that our psha_chile8 catalogue `17g` took for the deep events of 1904–1963 (0.36 high against measured Mw on 14 pairs, psha_chile8); `cat-16` uses Abe's mB − 0.08 (D-CAT-15). Dropped: D-IS-13 leaves DECISIONS.
- STATS 24 (moment constant): "Use the most used one in hazard, either 9.05 or 9.1, but harmonize it." 9.05 (Hanks and Kanamori 1979), the constant of OpenQuake (checked in the installed 3.26.2: `mfd/truncated_gr.py`, `tapered_gr_mfd.py`, `youngs_coppersmith_1985.py`), in every stage: STATS keeps it (moment rates as frozen), the catalogue's `mech_mw` (`catalog/locate.py` `NM`, now 9.1; a stored column that `catalog/magnitude.py` does not read) moves to 9.05 in the final run, and the source stages use 9.05. Replaces the answer to flag 3 (9.1). Stated in the note: GCMT defines Mw with 9.1, so the seismic moment of GCMT-based magnitudes comes out 11 % below their measured moment; that lies inside the χ spread of rule H (seismic share of the χ 0.8 budget 0.70 with 9.05, 0.79 with 9.1; 0.62–0.80 across χ).
- STATS 26 (D-STA-03): "Keep figures as backup." Registered in STATS.md (completeness) as the backup of the steps: `stats-06/figs/historical.png`, `historical_checks.csv` (the two published methods, the automatic rule and the table, per magnitude), and the synthetic test of psha_chile8 (`fits/tables/synth_table.csv`, `fits/FITS.md` section 9).
- STATS 25, 27, 28, 29 (D-STA-01a, 04, 05a, 05b): "rest, as recommended": keep; for 25, in the final run a segment's table is read inside its footprint.
- STATS 30 (D-STA-08), open: "This still bugs me. Is there any reference of the method? You were being too overly positive and compliant when we talked about this. Find exactly what it is used to show confidence bounds for cumulative MFDs in Hazard models." Found so far: the cluster bootstrap was adopted in psha_chile8 (17 Nov, FITS) with no reference ("so the intervals carry the clustering"); in `stats-06` it makes the seg1 (a, b) branches 36 times apart at N(≥ 8.8) (95th / 5th; 2.1 on the margin, 3.5–8.9 on the other segments) and the seg1 b sd 0.107. Literature search done (24 Nov): no published cluster bootstrap; what the models do is in STATS.md section 1. Then Pablo: "leave rule 30 as a stats definition to be sorted out, i think you are missing some key points. Let's keep going". Left open for STATS (Requests).
- STATS 32 (D-STA-13a): "Keep annotated the doubtful links": keep; annotated in STATS.md (declustering): 1751 takes 1657 as its parent (the same historical epicentre, so the 1 km distance floor; 94 years; log10 η −6.43 against −6.085), and Arauco 1975 takes Valdivia 1960 (15 years, about 30 km; −6.44).
- STATS 31, 33–39 (D-STA-12, 16, D-CR-05a / D-IS-07a, D-CR-05b / D-IS-07b, D-CR-05c, D-IS-04a, D-IF-01a, D-IF-11): "rest as recommended": keep.

### Defaults taken
- Review order of the tables: rules that are not Pablo's first, then his; rows numbered in that order.
- Arc pad tornado row: 0.0 / 0.4 as for every unit, so for the arc its 0.0 option equals the new reference (Mmax 7.7).
- STATS 10 ("Register any figure or number it changes nothing") and 26 ("Keep figures as backup") read as: register the existing figures and numbers in the note; nothing copied out of psha_chile8 or the runs.
- STATS 19, 20, 23: no comment; recorded as recommended.

### Questions for Pablo
1. D-STA-02, short Mc(t) episodes: a persistence rule, or the steps as measured (left for later, 24 Nov). Recommendation: as measured; the margin's 1990 step rests on one window and the fits do not depend on it.

### Requests for other sessions
Orchestrator, DECISIONS (wording and numbers, from the four reviews):
- DATA: D-DAT-01 (the interface fit area reaches a slab top of 60 km, the reference source 50 km; segments counted by the edge–60 footprints or the limit lines in the final run); D-IF-10 (the 30° dip of the Antarctic plane stated without a cited source, or one cited); D-HAZ-01 (Z1.0 and Z2.5 are the GMMs' own Vs30 defaults, −999 in the job, not values in the site files); D-DAT-07 (the new arc enters in the final run).
- CATALOGUE: D-CAT-13 (the event takes the global order; the far local record stays last); D-CAT-14a (wording under Decisions with Pablo); D-CAT-14f added; D-MAG-04 (the 43 Centennial untyped values, Ms − 0.2); D-MAG-05 ("not known to be deeper than 60 km"); D-MAG-06 (0.3 a chosen value, about twice the spread between agencies); the pre-1964 depth rule and the σ per kind of Mw added; D-CAT-24 (47 events of Mw ≥ 7 by rule, not 49).
- CLASSIFICATION: the Antarctic interface rule, the 50 km crustal cap and the share bins added; D-CLS-02 (0.30 of the thickness); D-CLS-06 (1 429 events; the frozen shares 0.55–0.71 below Mw 5.5 and 0.44–0.82 from 5.5 over the shallow slab); D-CAT-23a (the Mw ≥ 8 rule leaves; 1600-02-28 an own-criterion interface row).
- STATS: D-IS-04 (the 25-neighbour kernel now); D-MAG-02 (one moment constant, 9.05, in every stage); D-IF-10 (1.82 cm/yr in the code too); D-IS-13 removed; D-CR-06 (arc Mmax 7.7, no pad; the comparison case removed); D-CR-16 (Patagonia passes Mw ≥ 7 by the half-event tolerance; no 7.5 check); D-STA-17 (0.56 of μ A v, 0.70 of the χ 0.8 budget; segments 0.16–0.57); D-STA-03 (1830 kept; the automatic rule gives 1845 on `cat-16`, Hakimhashemi–Grünthal 1834); D-CR-05 (backarc 0.71 / 0.29; the plane details of STATS row 12); D-IS-05 (one layer 0.216).

Final run (reproducibility package), the changes of this review:
1. Interface segments counted by the edge–60 footprints (or the limit lines); their completeness tables read inside them; the check figures on the seven segments.
2. The new arc.
3. The Moho fade removed: one sharp boundary at the slab top.
4. The Mw ≥ 8 rule removed; 1600-02-28 an own-criterion row in the overrides file.
5. The acceptance tests drawn.
6. One moment constant, 9.05 (`catalog/locate.py` `NM`).
7. Antarctic v 1.82 cm/yr (`geodetic.antarctic.v`).
8. The depth model with the calibrated pattern kernel of IS.
9. Arc Mmax 7.7, no pad.
10. The same frozen sources (no ISC refresh); the Puerto Williams coordinates checked first.

Other sessions:
- STATS: sort out the uncertainty of the fits (D-STA-08) with Pablo (24 Nov: "leave rule 30 as a stats definition to be sorted out, i think you are missing some key points"). Inputs from this review: the cluster bootstrap has no reference (none found); it makes the seg1 (a, b) branches 36 times apart at N(≥ 8.8); what published models do (STATS.md section 1); the options looked at: keep it, an event bootstrap, the maximum-likelihood covariance with a negative-binomial count variance (kagan_2002_b pp. 741–742).
- HAZ: Z1.0 and Z2.5 at −999 in the job.
- IS: the depth row with the zone limit at 0.65 of the thickness (not built).
- Paper: 19.1° S the least certain segment limit, 26° S kept so the segment can be fitted; the two doubtful links; the 11 % moment gap between 9.05 and GCMT's 9.1; the methods tried and not used (supplement).
- Papers to place in `refs/` before they are cited: Bergman et al. 2023 (GCCEL), Hausman and Wise 1977, Stallone and Spassiani 2026, maldonado_2021 (read first), Frohlich 1992 and 2006, Zaliapin and Ben-Zion 2013, Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, Keefer and Bodily 1983, Helmstetter et al. 2007, van der Elst 2021, Kostrov 1974; the REFERENCES row of haynie_2026 fixed (`refs/haynie_etal_2026.pdf`) with pages.

### Learnings (proposed lines)
- Every rule the code applies goes into DECISIONS: the notes found rules that lived only in code (pre-1964 depth quality, σ per kind of Mw, the Antarctic rule, the crustal cap, the share bins, the plane details).
- Each number in DECISIONS carries its run id: numbers drift with upstream runs (the weight-1 interface share was 0.79 in `stats-01`, 0.25 in `stats-06`).
- One moment–magnitude constant across stages, checked when code is ported (9.05 in STATS against 9.1 in the catalogue gave an 11 % gap).
- A method needs its reference when it is adopted: the cluster bootstrap entered without one.

### Left to do
- Nothing for METHODS. D-STA-08 (the uncertainty of the fits) is left to STATS (Requests).

## Brief METHODS_02 (6 Dec): method notes of the final model, every step after the base, and the base notes brought up to date

**Goal (Pablo, 6 Dec: "Have we worked through the methods? ... every method step we have done (on the final run)?"; "yes please. Let's go"):** every step of the final run has a method note in `docs/methods/`, in the format of METHODS_01, describing what the final runs do. Then Pablo reviews them rule by rule, as on 24 Nov (a second step, not in this brief). Nothing is rerun.

**The final runs:** `data-09`; `cat-26` / `cat-27`; `stats-13` (twins `cat-28` / `cat-29` / `stats-14`, `cat-30` / `stats-15`); `if-07`; `is-06`; `cr-22`; `gmm-03`; `haz-08` (tornado, trees) and `haz-09` (grid).

**Format of every note (as METHODS_01):**
- **Method:** plain text that could become the paper's method section, with citations by key and page ("not read" where so), the numbers from the final runs.
- **Flags**, at the top of the rules table: any rule where the description and the code disagree; any number in DECISIONS the runs do not reproduce; any claim resting on a citation marked "not read".
- **Rules table:** one row per rule: id (D-…), the rule in one line, why (one clause), whose call ("Pablo" with his words and date; "session default"; "inherited"; "orchestrator"), implemented in (config key or `file:function`, or "not found"), effect (what it moves, if a report or tornado row measured it; else "not measured").
- **Tried and not used:** one line per path dropped, pointing to its entry in `docs/methods/TRIED_AND_DROPPED.md` (do not copy the entries).
- **Review with Pablo:** an empty section, filled in the second step.

**Read first (every session):** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (first block, then your stage); `docs/methods/TRIED_AND_DROPPED.md` (your area); METHODS_01 above and one of its notes (`docs/methods/STATS.md`) as the model of the format; your own reports in `orchestration/<SESSION>.md` and `orchestration/archive/`.

**Who writes what:**

| session | notes | what each must cover |
|---|---|---|
| IF | `docs/methods/INTERFACE.md` (new); keep `INTERFACE_SEGMENTATION.md` as the record of the segmentation, linked | the full margin geometry (footprint, top at the western edge, bottom 50 km, 60 km row); the seismic fits read from `stats-13`; the moment-constrained model (construction H, the cap, χ 0.8, the taper, the char rate spread); the (a, b) branches; Mmax; Strasser / Allen–Hayes and how ruptures are placed; the Antarctic plane and its coupling rule; how sources and files are built; the 28 tornado rows and why each; `master_own` as the segmented alternative |
| IS | `docs/methods/INSLAB.md` (new) | the area and sub-classes; rates as `w / (t_end − T_c(m))`; the kernel (n 7, power 2.0, floor 2.5 km) and how it was chosen (IS_05: learning and targets, the gain surface, the flat ridge); together against pooled; the depth model; nodal planes; Mmax; scaling; the source build; the tornado rows (with `crop_from50`) |
| CR | `docs/methods/CRUSTAL.md` (new); keep `SHERIFS_setup.md`, linked | background classes, fits, pattern, Mmax, planes; the fault databases (A; B restricted, never named in figures); slip rates and ψ; SHERIFS and the inversion; the multi-fault system and its laws; the coupling analysis of the Liquiñe–Ofqui region (D-CR-19, BEM) as analysis, not tree; the tornado rows |
| GMM | `docs/methods/GROUND_MOTION.md` (new) | the flatfile (Bastías 2026); candidates; the residual decomposition (bias, δB, δS2S, δWS); scores (LLH, EDR, bias) per Mw band; rules R1–R3; the sets `proposed` and `csn_exact`, weights; Contreras & Boroschek as a local GSIM and its soil issue at Vs30 800; the Arteta flag; Montalva 2017 out and why |
| CAT | update `docs/methods/CATALOGUE.md` and `CLASSIFICATION.md` | the four overrides applied (1751, 1575, 1647); the Antarctic plane class (D-CLS-14) replacing the 150 km rule; the class totals of `cat-27`; the twins (`cat-29` NonLinLoc, `cat-30` ± 20 km band, a bound) |
| IF session as STATS | update `docs/methods/STATS.md` and `SEGMENTATION.md` | the six master units (limits, own fits, Mmax rule); the Antarctic plane rows; the numbers of `stats-13`; the nearest-neighbour margin check at Mw ≥ 8; SEGMENTATION: the seven segments as the record and a tornado alternative only, the model is the full margin |

The hazard note (`docs/methods/HAZARD.md`: sites, Vs30, integration distance, Mmin, truncation, the tornado and the tree, the grid) is written by HAZ after `haz-09`, in a separate brief.

**Out of scope:** no code, config, data or run changes; no new trials. If a rule cannot be checked without running code, say so in the table.

**Report:** each session writes a short report (notes written, flags found) in its own `orchestration/<SESSION>.md`, under "Report METHODS_02". Last chat line: "Method note written: docs/methods/<NOTE>.md."

## Brief METHODS_03 (11 Dec): the notes brought in line with the reviewed code and DECISIONS

**Goal:** every note in `docs/methods/` describes what the reviewed code does and what DECISIONS says, and says for every method where it comes from. Then Pablo reviews the notes by hand (a second step). Pablo, 11 Dec, on "made up": "an unreferenced method (flag those I approved), or hidden calculation you made to please me".

**Who:** the five review sessions, each its own notes. They run while the final run runs (`orchestration/FINAL.md`), so: **notes only; no code, config, data or test changes, and no runs**, until the final run reports.

| session | notes |
|---|---|
| REV_CAT | `DATA.md`, `CATALOGUE.md`, `CLASSIFICATION.md`; the missing keys in `REFERENCES.md` (CSN web table, NOAA significant earthquake database, ISC Bulletin, the ISC-GEM version) |
| REV_STATS | `STATS.md`, `SEGMENTATION.md` |
| REV_SRC | `INTERFACE.md`, `INSLAB.md` (`INTERFACE_SEGMENTATION.md` only where it is now wrong) |
| REV_CR | `CRUSTAL.md`, `SHERIFS_setup.md` |
| REV_HAZ | `GROUND_MOTION.md`, `HAZARD.md`; `CSN_COMPARISON.md` only to say it is parked (Q-92) |

Each session also adds to `TRIED_AND_DROPPED.md` the dropped paths of its area that REVIEW_AUDIT lists (section D) and that are not there yet.

**Read first:** `CLAUDE.md`; DECISIONS, the top block and the two blocks of 11 Dec; in every `orchestration/REVIEW_*.md` (all eight, follow-ups included) the requests to METHODS_03 for your notes; `docs/review/AUDIT_after_result.csv`, the rows of your area; your own REVIEW_02 tables in `docs/review/`.

**What every note must have** (format of METHODS_02, kept):
- **Origin of every method**, one tag per rule in the rules table: *published* (key and page, and "read" or "not read"), *ours, approved by Pablo* (his words and date), *ours, not approved* (flagged at the top). Nothing in the method text without its tag.
- **Chosen after a result:** where a value, rule or criterion was set or kept after a result was seen (REVIEW_AUDIT, sections A to C and E, your area), one line: what was seen, with the number, and what was chosen. Not a defence, a record.
- **Numbers:** from the runs of the model now (`stats-13`, `if-08`, `is-06`, `cr-23`, `gmm-05`, `haz-08`), each with its run id. Mark every number the final run will change with `[final]`; a short second pass replaces them when FINAL_01 reports.
- **Flags** at the top: any place where the note, the code and DECISIONS disagree.

**Points the notes must carry (from the reviews; the full lists are in the reports):**
- CAT: the reverse type with its asterisk and the Frohlich table; the equal split as a safety net no event of `cat-27` takes; the matching: duplicates reviewed by Pablo on cards on 17 Nov (psha_chile8 `catalog/A6/duplicates_2026-11-17.md`, 22 pairs, largest first, sweeps from Mw 4 and of Mw ≥ 6, the wider second window), while the 7 second-pass merges and 3 same-source merges are made by the rule and not checked by hand (ISC-GEM lists each Mw ≥ 6.4 one as a single event); the 1751 reason; the band trial of 21 Nov; the polygons redrawn after the events were seen.
- STATS: no constructions A, B, C; (a, b) pairs for every unit; the window count (14 of 1 629 on b-stability alone, 171 with no Mc); the synthetic check as read on the most clustered quarter; the crustal step from 1905 and the Patagonia check; Antarctic rate 1.97 cm/yr.
- IF: the moment-constrained model as GEM's hybrid with the budget conserved and its two differences (REVIEW_MOMENT); + 0.5σ p. 235, − 2σ oq-mbtk's default, text against Fig. 6; GEM's 32 GPa against our 30; the Antarctic coupling with its rate (0.066 at 1.97 cm/yr), what the rule leaves out; the path of the rate-model judgement (AUDIT C 1); 29 rows.
- IS: lists end at Mmax; pairs read from STATS; the 18 % shortfall at Mw ≥ 6.5 (kept, Pablo 11 Dec); the north / south shift of the pattern; the kernel's history; Strasser intraslab Table 2, p. 945.
- CR: inversion top 7.7, the divisor, the three free rows and their flat result; lists end at Mmax; the gap 67 km with its two causes, the CL-056d choice (orchestrator's, as Pablo asked) with the argument against it; 1879 as a system event; Maldonado has no Magallanes–Fagnano trace; SHERIFS 9.1 against 9.05 (12 % in moment); AUDIT A 9, A 10.
- HAZ: EDR, κ and MDE gone; one base per tornado level; GMM rows `csn_nga` and `fit`; zero hazard with no source in range and what an empty family cell means; the per-model bias test that was tried (AUDIT C 2); the levels kept against the 10 % line.

**Report:** in your own `orchestration/REVIEW_<group>.md`, under "Report METHODS_03": notes changed, flags found, the count of rules per origin tag. Last chat line: "Notes updated: <list>."
