# REVIEW_SRC: interface and in-slab sources

## Report REVIEW_01 REV_SRC (11 Dec)

### Main result: what has no source, and what does not match

The table is `docs/review/SRC_provenance.csv` (111 rows). Nothing in the two packages was found to be made up: no coefficient table or relation is typed by hand (the scaling relations are OpenQuake's classes; the fits, planes and depth events come from STATS). Four things do not match their source, and two numbers of the in-slab have no source.

**Does not match**

| # | what | where | what the source says | size |
|---|---|---|---|---|
| 1 | Lower cut of the characteristic Gaussian, cap − 2σ | `config/interface.yaml` `rule_h.lower`; `config/stats.yaml` `mw_area.cut` | D-IF-01 cites pagani_etal_2021 p. 230 for "± 2σ". Page read: it says "double-truncated Gaussian" and gives no cut. The only cut in the paper is the upper one, Mchar + 0.5σ (p. 235, read). `stats.yaml` names GEM's toolkit function (`get_dt_gaussian`), code that is not in `refs/`. | value not in doubt; the citation is |
| 2 | The tapered in-slab list ends 0.2 above Mmax | `config/inslab.yaml` `fits.taper_end`; `inslab/common.py:127` | D-STA-11 says only "the tail lumped in the last bin". The interface lists end at Mmax. Inherited from psha_chile8, no decision. | table in Question 1 |
| 3 | In-slab (a, b) percentiles | `inslab/common.py:114` | The same rule as STATS (`stats/run.py` `pairs`), but computed again from the covariance as rounded in `fits.csv` (5 decimals; var_b has two digits). On the interface row, where both exist: a within 0.0015, b within 0.00005 of STATS. | about 0.4 % in the rate at the controlling magnitude (my estimate from the interface row) |
| 4 | Plate rate of the Antarctic plane | `config/stats.yaml` `geodetic.antarctic.v` (STATS's file) | D-IF-10 says 1.80 cm/yr on the new trench; `stats-13` used 1.82, and its own PB2002 column on the plane gives 1.804. INTERFACE.md says 1.82. | none on the source: the rule fixes the rate. Stated coupling 0.0718 → 0.0725, still 0.072 |

**No source ("none" in the table, 34 rows)**

- Two that touch the model: `taper_end` 0.2 (row 2 above) and the kernel's reach, 500 km (`pattern.kernel.dmax_km`): INSLAB.md states it, no decision holds it for the in-slab (D-CR-03 has it for the crustal kernel).
- Already declared in INTERFACE.md as inherited or session defaults: edge nodes every 0.25°, nine edges, rows not reaching 20 km left out; the master cut along the parallel; the Antarctic edges read sorted by latitude; the end of a moment-constrained list; the Gaussian taken at the bin centres.
- The rest are not model numbers: check thresholds, search ranges, number formats, the parse-check job, the Earth radius, figure constants, the S-test calibration settings (a dropped method, still scored).

**References opened at the page (11 rows, 10 agree):** strasser_etal_2010 p. 944 Table 1 (σ 0.286; OpenQuake's `StrasserInterface` gives the table's area at Mw 8.0); pagani_etal_2021 p. 235 (+ 0.5σ) and p. 230 (row 1); keefer_bodily_1983 p. 598 eq. 15 (0.185 / 0.630 / 0.185); helmstetter_2007 preprint p. 4 eq. 1 (kernel, exponent 1.5 there, n-th neighbour, 0.5 km floor); helmstetter_2006 p. 91 and werner_2011 p. 1631 (floor for the location accuracy); bravo_2026 p. 38 (in-slab zones from 50 to 160 km); hanks_1979 p. 2348 (the constant 9.05).

**Method notes against the code.** Every rule of the two rules tables is in the function or config key the note names, except two in INSLAB.md: rule 6 (`sources.msr`, `msr_alt`) and rule 14 (`fits.ab`) point at keys of `config/inslab.yaml` that the code never read; the relation and the weights come from `config/model.yaml`. The 29 tornado rows of D-IF-16 are exactly the rows of `tornado.json`; the in-slab has its 22.

### Done
- Provenance: 111 rows; 74 checked (11 at the page of the PDF, of which 10 agree; the others against the decision text or by reproduction), 3 "no" (rows 1–3 above), 34 "none" (not possible to check).
- Code: 171 lines removed, 79 added, 14 files (`inslab/compare.py` deleted, 62 lines). The two packages hold 1 850 lines.
- Reproduction: **identical.**
  - `if-09` against `if-08`: 101 of 105 files byte-identical (85 XML, 10 tables, 4 figures, 2 jobs); the four others differ only in the date, the run id and the removed key `mu`.
  - `is-07` against `is-06`: 75 of 78 byte-identical (51 XML, 16 tables, 7 figures); the three others differ only in the date, the run id and the removed keys.
  - OpenQuake read-back: the same numbers as before (interface 4 × 10⁻⁹ at N(≥ 5), 2.2 × 10⁻⁶ at N(≥ 8); in-slab 1.2 × 10⁻⁷, 2.8 × 10⁻⁷; all weights sum to 1).
  - One caution: REV_STATS changed nine files of `src/psha9/stats/` and `config/stats.yaml` while the reruns ran (the two packages import them). The outputs are identical all the same, but I cannot say which state of the STATS code they ran on.
- Tests: `tests/test_interface.py` and `tests/test_inslab.py`, 10 passed. None added: no routine with a silent error was rewritten, and the outputs are byte-identical.
- Removed (not called by the pipeline, no trial imports it):
  - `inslab/compare.py`, the comparison with psha_chile8 (last run for `is-03`), with its config key;
  - config keys nothing read: `mu` (interface); `fits.ab`, `fits.pad_rows`, `depth.lsd_alt`, `sources.msr`, `sources.msr_alt` (in-slab);
  - the fallback to DATA's old Antarctic plane; a loop over one geometry in the record check; figure branches for tree options that no longer exist (coupling 0.7 / 0.9 and declustered rates in the tree); unused imports and arguments; default arguments that repeated the config (`geom.edges`, `geom.limits`).
- Settings typed in the code, now read from the config: the coupling 0.8 and the bottom 50 km (`model.yaml`), the rake (`interface.yaml`), the 600 km (`hazard.yaml`), and a second copy of the moment constant 9.05 (now `gr.moment`).
- Style: port histories taken out of the module docstrings (they are in `docs/PORTING_MAP.md`); two stale docstrings corrected (seven segments; "the tree crosses the rate convention"); one one-line helper inlined (`nest_r`).

### Outputs
- `docs/review/SRC_provenance.csv`
- `runs/interface/if-09/` (logs `if-09.log`, `if-09_oqcheck.log`); `runs/inslab/is-07/` (logs `is-07.log`, `is-07_oqcheck.log`, `is-07_figs.log`)
- Changed: `src/psha9/interface/` (build, mfd, geom, nrml, oqcheck, figs), `src/psha9/inslab/` (build, common, smooth, oqcheck, figs; compare deleted), `config/interface.yaml`, `config/inslab.yaml`. Tests unchanged.

### Figures to look at
None: the 11 check figures of `if-09` and `is-07` are byte-identical to those of `if-08` and `is-06`.

### Decisions with Pablo
None in this session. (Pablo, 11 Dec, on the way of working: "You are giving me an insane amount of prompts for permissions. Please reduce them".)

### Defaults taken
- New run ids `if-09` and `is-07`; the configs now name them.
- The provenance file is `docs/review/SRC_provenance.csv`, with one more column, "note".
- Figure constants are one row per figure module, not one per number.
- Kept, although the model does not use it: the S-test calibration of the kernel n (TRIED_AND_DROPPED 65). Two trials import it, and its tables and the figure `kernel_loglik.png` are part of every run; removing it changes the set of files of a run.
- Kept: the field `b_option` (one option left, D-IF-09 superseded): it is in every file name the hazard jobs read.
- Kept: `inslab/common.py` `cities` (four trials import it; the pipeline does not call it).
- Kept: the labels "rule H" inside `tornado.json`; changing them changes the manifests.
- No change to `config/model.yaml`, to STATS, or to `common/`.

### Questions for Pablo
1. **Where the tapered in-slab list ends.** Now: the list runs two bins above Mmax and the tail sits in the last one; the interface list ends at Mmax. No decision says so.

   | sub-class | Mmax | list ends at | rate above Mmax, per yr | share of N(≥ 7) | moment above Mmax |
   |---|---|---|---|---|---|
   | shallow | 7.9 | 8.1 | 4.1 × 10⁻⁴ | 0.9 % | 5.6 % |
   | intermediate | 8.2 | 8.4 | 4.3 × 10⁻⁴ | 0.4 % | 5.3 % |
   | Jujuy nest | 7.4 | 7.6 | 4.6 × 10⁻⁴ | 4.9 % | 5.6 % |

   A list ending at Mmax, with the same total rate, holds 2.0–2.1 % less moment. The effect on the hazard is not measured; I expect it well below 1 %.
   Recommendation: end the in-slab list at Mmax, as the interface does, in the final run: one rule for both, and no source magnitude above the stated Mmax.
2. **The lower cut of the characteristic Gaussian (− 2σ).** The paper cited does not give it. Recommendation: keep 2σ and say in the text that it is GEM's toolkit default (after someone reads that function), or that it is ours; not "pagani_etal_2021 p. 230".

### Requests for other sessions
- **REV_STATS**
  - `geodetic.antarctic.v` 0.0182 against D-IF-10's 1.80 cm/yr (row 4): correct the config or the decision text; the source does not change.
  - Write the (a, b) percentile columns for every unit, so the in-slab reads them as the interface does (row 3): one routine instead of two.
  - `inslab/build.py` `depth` sets the kernel of the depth model by overwriting `stats.depth.K` in memory; an argument of `depth.model` would be cleaner.
  - The interface reads only three kinds of rows of `fits_geodetic.csv`: the moment-constrained ones, the seismic Antarctic row (for its count) and the scaled truncated Antarctic row (for the row `cut`). The other constructions are free to go as far as the interface is concerned.
- **REV_HAZ (`common/`)**: the in-slab check figures import pituPLOTS from an absolute path (`config/inslab.yaml` `figs.pituplots`), so they do not run on another machine; the interface figures do not need it. Either pituPLOTS goes into `environment.yml`, or the three functions used move to `common/plots.py`.
- **METHODS**
  - INTERFACE.md: Keefer and Bodily is held and read (p. 598); the flags on missing REFERENCES rows are stale; the + 0.5σ is on p. 235; the lower cut (row 1); v 1.82 against 1.80.
  - INSLAB.md: rules 6 and 14 name config keys that are gone (now `model.yaml` `inslab.reference.msr`, `tornado.msr`, `tree.ab`); the 500 km reach and `taper_end` have no decision id.
- **Orchestrator**
  - DECISIONS: the citation of D-IF-01 (row 1); the 500 km in D-IS-01, if it stays.
  - `if-09` and `is-07` equal `if-08` and `is-06` in every source file, so the hazard runs hold; name the runs the final run reads.
  - The reproduction should be repeated once the five reviews are done, since they edit modules the others import; I ask that the pipeline brief includes it.

### Learnings (proposed lines)
- After a clean-up, the proof is the byte comparison of the rerun with the reference run, not the tests.
- A config key nobody reads looks like a setting: two rules of a method note pointed at such keys. Check that every key is read.
- Review sessions that run at the same time change the modules the others import; a reproduction made meanwhile holds only for that moment.
- Shell work in one script with a log, launched once: Pablo approves each command.

### Left to do
State saved 11 Dec, on Pablo's "save state". The five steps of the brief are finished; nothing is half done.
- Where things stand: the code and config edits are in the working tree, not committed (Pablo commits); `if-09` and `is-07` are written and compared; the provenance table is written; `inslab/compare.py` is deleted (it is in git history).
- The configs now name `if-09` and `is-07` as the run; the next build of either stage needs the next id.
- The scripts of the comparison and of the provenance table are not in the repository (session scratch folder); the comparison is a byte comparison of the two run folders, the table is the CSV itself.
- Pablo's answers to the two questions.
- If agreed: take the S-test calibration out of the in-slab build (about 60 lines, the `calibration*.csv` and `kernel_n*.csv` tables, the figure `kernel_loglik.png`), keeping n 7 in the config.
- The pituPLOTS dependency of the in-slab figures.
- The reproduction once more, after the other four reviews.

## Report REVIEW_02 REV_SRC (11 Dec)

Read: the code and configs of the two packages; `INTERFACE.md`, `INSLAB.md` and section 12 of `INTERFACE_SEGMENTATION.md`; DECISIONS and the archive `DECISIONS_full_2026-11-23.md`; the session files `IF.md` and `IS.md` (the briefs, decisions and defaults of every report; IF_05 to IF_10 by section, not line by line); Q7 and Q8 of `HAZ.md`; psha_chile8's DECISIONS, `REPORT_S2.md` and `REPORT_C15.md` by search, for the origin of inherited values. The cited pages were opened again today. The steps the two stages read from STATS (the fits, the budget and its cap, the Antarctic rows, the depth events, the planes) are in `STATS_methods.csv` and are not repeated here. No code, config or run changed.

### (a) Ours, not approved
Steps with no decision, or with one that is only a session's default.

Touch a source:
1. **The tapered in-slab list ends 0.2 above Mmax** (`inslab/common.py:mfd`, `fits.taper_end`). A psha_chile8 rule of 15 Nov that `DECISIONS_history.md` marks as replaced by D-STA-11. The interface port dropped it (an IF_01 default); the in-slab port kept it. 0.4–4.9 % of N(≥ 7) and 5–6 % of the moment sit above the stated Mmax (REVIEW_01, question 1, still open).
2. **The kernel's reach and its normalisation** (`inslab/smooth.py:field`). Cells beyond 500 km get nothing, and each event's weight stays inside the in-slab cells, so an event at the edge of the area loses nothing outside it. psha_chile7 code; neither is in a decision. Not measured.
3. **The discretisation of the interface surface** (`interface/geom.py:edges`): a node every 0.25°, nine edges, rows whose slab does not reach 20 km left out. From psha_chile8. The margin starts at 45.1° S, not 45.55° S, and the source surface is 1.1 % smaller than the surface that sets the budget.
4. **Two details of the Antarctic rule** (`interface/build.py:coupling`), both IF_13 defaults. The weighted count of 1.03 is counted as one event; counted as two, the coupling is 0.095 and the rates +32 %. And 0.0718 is used as 0.072, where P is 0.0495, just under the 5 % the rule names.
5. **The Antarctic edges read sorted by latitude** (the folds out: 114 266 against 116 012 km²) and **the same Antarctic list in every row** (IF_13 defaults). Under the rule they move only the stated coupling.
6. **The in-slab (a, b) pairs are computed a second time** (`inslab/common.py:ab_variant`) from the covariance printed in `fits.csv`: the rule of STATS, in a second copy (REVIEW_01, row 3).

Do not touch a source of the tree:
- in the moment-constrained list (`mfd.rule_h`): the corner lowered where the catalogue line alone holds the budget (never reached: the margin's line holds 0.711), the end of the list, and the Gaussian taken at the bin centres;
- the cut of `master_own` along the 25.5° S parallel (a row only);
- the plain discretisation of D-STA-11, a decision carried from psha_chile8 for which I found no words of Pablo;
- the S-test choice of n, still computed and written, not used;
- the checks.

One citation does not hold (REVIEW_01, question 2): the lower cut of the Gaussian, − 2σ, is not on the page D-IF-01 cites.

### (b) Ours, approved by Pablo without a reference (to state as our choice in the paper)
- **The moment-constrained model as built**: the catalogue line kept, the rest of the budget in a Gaussian on the cap, rescaled to the budget. "the geodetic branch is an alternative, physics-informed branch ... with one rule"; "im trusting with you on this one, even if we tornado the differences". It is not GEM's hybrid, which takes the higher of two rates in each bin (pagani_etal_2021 p. 230); only the + 0.5σ cut comes from that paper (p. 235).
- **Seismic and moment-constrained at 0.5 / 0.5, coupling 0.8 only**: "The decision was to keep both, until otherwise"; "The coupling can be trimmed then"; "Equal weights, exactly".
- **The full margin alone**: "Yes, margin full alone. Leave segments in the tornado".
- **The Antarctic plane**: a budget and no fit, the coupling by his rule. "Keep the reasonable geodetic"; "I want the coupling for which 1 event Mw>6.0 is within the 95% tail"; "Yes. 0.12. Keep our reasoning to choose that coupling."
- **The (a, b) branches.** The weights are published (keefer_bodily_1983 p. 598), for the 5th percentile, the median and the 95th of one variable. Ours are the 5th, the fit and the 95th of the rate at a controlling magnitude, moved along the covariance of (a, b). Approval is attributed in psha_chile8's DECISIONS (15 Nov), not quoted. In the in-slab the controlling magnitude is always Mmax − 0.3 (7.6, 7.9, 7.1); 0.3 has no reference.
- **Two scaling relations at 0.5 / 0.5, Thingbaijam out**: "Keep str and ah, and remove thing". The relations are published and are OpenQuake's; the choice rests on our test with 24 slip models.
- **The in-slab kernel.** The form is published (helmstetter_2007: exponent 1.5, floor 0.5 km, n fitted on later events). Ours: n 7, power 2.0, floor 2.5 km. "build the map using n=7 and p=2"; "the floor (dist_min) is just a way to avoid singularities".
- **Pattern events as rates over their completeness years, historical events included**: "Keep them".
- **Shallow and intermediate each scaled to its own fit, then added.** Attributed; no sentence of his says "keep together".
- **The depth model smoothed with the pattern kernel**: "goes in as depth distribution, no other alternatives".
- **In-slab above 50 km kept, the CSN's crop a row**: "Inslab goes yes or yes under the coast like we are developing. The CSN crop is only for coauthors tornado."
- **One relation in the in-slab tree** (Strasser): "choose one for LT, keep the exploriung for the tornado".
- **One floor of Mw 5.0**: "Im a fan of having a single rule of 5 for all".
- **Attributed to Pablo in psha_chile8 or the archive, no quote found:** the drop rule for near-empty cells (16 Nov; no cell is dropped), planes by the cell's sub-class (Q-29), aspect ratio 1 (18 Nov), the row at 0.65 of the thickness (16 Nov), the top and bottom of the interface surface (19 Nov).

### (c) Possible tuning to a result
1. **The Antarctic coupling is fitted to the record by design, and to one event.** 0.5 became 0.12, then 0.072 on the new plane: the rates fell by a factor of 4.2.
   - The session had recommended 0.05, from the Mw ≥ 5 events. Pablo set his own rule and took the value from a table where the window changed it from 0.12 (from 1964) to 0.28 (from 2000).
   - At 0.072 the list still expects 33 events of Mw ≥ 5 since 1964; the class holds 14 (10.9 weighted). My arithmetic from `stats-13` and `if-09`.
   - `INTERFACE_SEGMENTATION.md` section 12 says this with the old plane's numbers (34.4 against 15). `INTERFACE.md` does not say it.
2. **The interface tree was pruned after the hazard map.** 2 Dec: the grid's 1.69 g at 30.6° S, "insanely high", and the comparison with the CSN. 3 Dec: the segments' moment-constrained rates and Thingbaijam out, with the effect previewed before the decision (coastal interface −7 to −17 % north of 30° S). 5 Dec: the segments out ("esta limitación me está dando un hazard obsceno").
   - Each step was decided on data, not on the hazard: the record checks (segments moment-constrained 46.7 expected against 32.0 observed at Mw ≥ 7.5, P 0.015; seg3 2.3 × its Mw ≥ 7 record) and the slip models (Thingbaijam −1.15σ, the other two −0.05 and +0.13).
   - Against tuning: the verdict rule of the last segmentation trial was agreed before its run; "If we remove strasser too?" (−0.7 to −3.8 % more) was not followed; dropping the segments raised Antofagasta by 9 % and Valdivia by 5 %.
   - For it: every pruning was opened by a hazard value, and by the rule set before the slip-model test (a miss of more than 1σ on average) Thingbaijam was at the edge, −0.8 to −1.0σ on the first eight models.
3. **The in-slab kernel changed three times by looking.** n 5 by the S-test with a floor of five (27 Nov); n 3 after Pablo looked at the fields; n 7 with power 2.0 after IS_05, which opened because the pattern was found too sharp, with the in-slab at 1.13 g of Fray Jorge's 1.60 g.
   - The change did not go the wished way: within 50 km of the coastal sites the in-slab rate is +0 to +6 %.
   - The surface does not separate the powers 1.5 to 10, and its grid near the peak is coarse (the finer run was stopped). `INSLAB.md` says the first.
   - The first proposal of IS_05, a 20 km floor chosen by the score, was withdrawn and is not in the model.
4. **Two patterns, not one pooled.** The one that matches the observed share of the shallow area was kept (25.3 % against 22.4 %); it is also the one with 11 % more rate under the coast.
5. **The + 0.5σ cut** came after the lists were seen to reach Mw 10.0. It raised the rates (hazard +1 to +3 %) and made the seven segments fail the record; it was kept.
6. **Smaller, after a result was seen:** coupling 0.8 fixed once the tornado showed ± 2.4 %; the historical events kept in the pattern once their share was seen (36 events, 0.7 % of each pattern's weight).

What I did not find:
- a factor, shift or cap that moves a rate toward a hazard level, the CSN map or psha_chile8. The one comparison with psha_chile8 (Concepción, −21 %, 30 Nov) ended in "not an error" and changed nothing;
- a branch on a named event, an id or a fault;
- a total forced without a stated target. Three totals are forced: the moment-constrained list to the budget, the Antarctic list to the rule, each in-slab pattern to its fit (factors 1.12, 0.93, 0.91 on the pattern's own events);
- a trial's number typed into a config, except the kernel (n 7, power 2.0, floor 2.5 km) and the pair of scaling relations. The Antarctic coupling is computed by the code in every run.

### Done
- `docs/review/SRC_methods.csv`: 32 steps from the STATS tables to the source files.
  - 2 published and used as published (the interface and intraslab scaling relations; OpenQuake returns the coefficients of the pages).
  - 3 published with differences, each stated (the + 0.5σ cut, the Pearson–Tukey weights, the kernel).
  - 21 ours and approved; 5 of them hold a detail that is not (list (a) 4 to 6, and the 25.5° S cut).
  - 6 ours and not approved: list (a) 1 and 3, the details of the moment-constrained list, the plain discretisation, the unused calibration, the checks.
- `docs/review/SRC_adjustments.csv`: 39 cases, each with its size, who set it and Pablo's words.
  - 8 chosen after a result, 3 fixed numbers (one from a trial, two without a source), 4 forced totals, 2 factors, 2 cuts, 2 caps, 3 floors, 1 clip, 3 roundings, 3 named regions, 1 year, 7 fallbacks.
  - Fallbacks: none puts a silent value into a source of the tree. Four are reached: two in the geometry (the 25.5° S parallel; skipped Slab2 rows), the Antarctic rows, which have no cap and so no Gaussian, and the check tables. The three in-slab ones are never reached, or belong to the unused calibration, in `is-07`.
- Pages opened again (11 Dec): pagani_etal_2021 pp. 230, 235; keefer_bodily_1983 pp. 596, 598; helmstetter_2007 preprint, PDF p. 4 (printed 3); helmstetter_2006 p. 91; werner_2011 p. 1631; strasser_etal_2010 pp. 944, 945; allen_hayes_2017 p. 1245; bravo_2026 p. 38. They say what REVIEW_01 reported.
- One new slip: `INSLAB.md` cites strasser_etal_2010 p. 944 Table 1 for the intraslab relation. That is the interface table; the intraslab one is Table 2, p. 945 (log A = −3.225 + 0.890 Mw), and it is what OpenQuake's `StrasserIntraslab` returns.
- Not compared with a page: Allen–Hayes intraslab (a tornado row), and the rate weighting of the pattern against helmstetter_2007 beyond PDF p. 4.

### Outputs
- `docs/review/SRC_methods.csv`, `docs/review/SRC_adjustments.csv`.
- No run. The counts marked "my count" were read from `stats-13`, `if-09` and `is-07` by one script in the session's scratch folder; nothing was written to `runs/`.

### Figures to look at
None made. For (c) 3: `trials/pattern_large/surface.png`. For (c) 2: `figures/supplement/59_if_scaling.png`.

### Decisions with Pablo
- **11 Dec, the Antarctic coupling (question 2): fixed at 0.1.** "Just leave coupling 0.1. It looks better. I know that it's not rigorous, but like, which it doesn't matter that I'm trying to do this. when we cite the complete 0.1, the 0.1 value is more reasonable than the other. Probably there must be more events."
  - It replaces the rule of D-IF-10 (one Mw ≥ 6 since 1964 on the 5 % tail, 0.072). The value is his choice, not the result of a rule, and is to be stated so.
  - What it changes, on the plane of `stats-13` (my arithmetic, nothing run): the Antarctic rates × 1.39 (0.1 / 0.0718); N(≥ 6) 0.076 → 0.105 per year; 6.6 events of Mw ≥ 6 expected since 1964 against the one observed (P 0.010, outside the 5 % tail of the old rule); 46 of Mw ≥ 5 expected against 14 events. The hazard effect is not measured; at the 25 sites the Antarctic plane shows at two (IF_12).
  - **Not applied:** this brief changes no code and no run. `if-09` and every hazard run still hold 0.072.
  - **When (Pablo, 11 Dec): "With the final run".** The config change and the new interface run go into the brief of the final run, not before.

### Defaults taken
- "Approved" needs Pablo's words. Where a decision names him without a quote, the row says "attributed".
- A rule that is approved with a detail that is not stays one row; its kind names both.
- STATS's steps are not repeated; rule H's cap and the budget's values are in `STATS_methods.csv`.
- Sizes are those of the session reports; my own counts and estimates are marked.
- The second table is `SRC_adjustments.csv`, as CAT and CR made theirs.
- The session files were read by section and by search; a step set in a passage I did not open would be missed.

### Questions for Pablo
1. **REVIEW_01's two questions stand** and cover the two main items here: where the tapered in-slab list ends (recommendation: at Mmax, as the interface), and the citation of the − 2σ cut (recommendation: keep 2σ, call it ours or GEM's code default once someone has read that function).
2. **The count in the Antarctic rule.** Now: the weighted count 1.03 is taken as one event, which gives 0.072. With the 1972 event (Mw 6.0, weight 0.07) as a second event it would be 0.095, rates +32 %. Recommendation: keep one event, the reading of your rule ("1 event Mw>6.0"), and say it in the note. **Answered 11 Dec: neither; the coupling is fixed at 0.1 (Decisions above).**

Nothing else in (a) is a science question: each is small or moves only a stated number. Recommendation: accept them as ours and write them into the notes (requests below).

### Requests for other sessions
- **METHODS, `INTERFACE.md`:**
  - the Antarctic section: what the rule leaves out on the new plane (33 expected against 14 events of Mw ≥ 5 since 1964), the window as one row of a table (0.12 to 0.28 on the old plane), and the two defaults (one event; three decimals);
  - the (a, b) branches: the middle point is the fit, not the median of Keefer and Bodily;
  - the moment-constrained model: "as GEM's lists" holds for the + 0.5σ cut only.
- **METHODS, `INSLAB.md`:** Strasser intraslab is Table 2, p. 945; the 500 km reach and the normalisation inside the area, as ours; one line with the kernel's history (n 5, n 3, n 7); rule 10 has no words of Pablo for "together".
- **Orchestrator, DECISIONS:** D-IS-01 with the 500 km, if it stays; an entry for the end of the in-slab list once question 1 is answered.
- **Orchestrator, the Antarctic coupling 0.1 (Pablo, 11 Dec):**
  - D-IF-10 and the first block of DECISIONS: the coupling is 0.1, Pablo's choice; the rule of 5 Dec goes to `DECISIONS_history.md` and `TRIED_AND_DROPPED.md`, and its number (0.072) stays citable as what the record of Mw ≥ 6 allows.
  - To apply it, in the brief of the final run: `config/interface.yaml` `antarctic` holds the coupling (0.1) instead of the rule's settings; `interface/build.py:coupling` then only reports what the rule would give; `test_antarctic_coupling_by_the_rule` changes with it; a new interface run. Every interface file holds the Antarctic list, so every interface hazard job is new.
  - With a fixed coupling the surface matters again: 0.1 on STATS's 116 012 km² (the budget STATS computes) is 1.5 % more moment than on the 114 266 km² the source has. Default to state: the budget of STATS.
  - METHODS: the Antarctic section of `INTERFACE.md` and section 12 of `INTERFACE_SEGMENTATION.md`.
  - This removes the two details of list (a) 4.
- **REV_STATS:** `fits.csv` of `stats-13` has the columns `a_p05`, `b_p05`, `a_p95`, `b_p95` for every row; if the in-slab rows are filled, IS can read them and drop its second copy (list (a) 6). I did not check their values.

### Learnings (proposed lines)
- A value set by a rule on a count is written with its events and its roundings (one event, or 1.03).
- When a hazard value opens a change, the report says so and names the data test that decided it and the option not taken.
- A port from an older version can carry a rule the new DECISIONS dropped (the + 0.2 list end): compare the port with `DECISIONS_history.md`.
- Cite the table of the right class: Strasser's Table 1 is the interface, Table 2 the intraslab.

### Left to do
- Pablo's answer to question 1 (REVIEW_01's two questions).
- The Antarctic coupling 0.1 is decided and not applied (Requests, orchestrator).
- Not measured, because the brief was reading only: the effect of the 500 km reach and of the normalisation inside the area.
- IF_05 to IF_10 were read by section; their trials (`trials/segment_rule/`, `interface_audit/`, `master_segments/`) hold no setting of the model, and I did not open their scripts.
- Nothing is half done. REVIEW_01's "Left to do" is unchanged.
