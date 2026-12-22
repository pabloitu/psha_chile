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

## Report REVIEW_03 REV_SRC (11 Dec)

Brief: `orchestration/REVIEW.md`, Phase 2, REVIEW_03 SRC, and the requests to SRC in `REVIEW_MODEL.md` and `REVIEW_STATS.md`. Code, configs and tests changed; no model run rebuilt. The dry test is in `trials/review2/src/` (trial, not used), read-only on `runs/`.

### Main result
- **The four items of the brief and the four requests are done**, except one part that waits for STATS: STATS writes the (a, b) pairs for the interface units only (`stats/run.py:row`), so the in-slab cannot read them from the fit table yet. The in-slab now calls STATS's own routine instead of its copy: one routine, the same numbers as before to 10⁻¹⁵.
- **Nothing in the lists moves except by decision.** On the existing STATS runs the changed interface code rebuilds the 57 lists of `if-09` that it can (26 branches) to the rounding of the stored table. The in-slab tapered lists keep every rate and lose the two bins above Mmax (−2.0 to −2.1 % of the moment).
- **The Antarctic coupling, for the record:** with the Antarctic rows at 1.97 cm/yr the rule gives 0.0664, written 0.066. The source rate is N(≥ 6) 0.0751 per year against 0.0757 before: −0.8 %, all of it the rounding to three decimals (0.0755 at the unrounded coupling in both cases).

### Done
1. **In-slab list ends at Mmax** (`config/inslab.yaml` `fits.taper_end` 0.0). On `stats-13` (`inslab_list_end.csv`):

   | sub-class | Mmax | list ended at | ends at | N(≥ 5), N(≥ 7) | last bin before → now, per yr | moment, now / before |
   |---|---|---|---|---|---|---|
   | shallow | 7.9 | 8.1 | 7.9 | unchanged | 1.3 × 10⁻⁴ → 9.8 × 10⁻⁴ | 0.979 |
   | intermediate | 8.2 | 8.4 | 8.2 | unchanged | 1.4 × 10⁻⁴ → 1.03 × 10⁻³ | 0.980 |
   | Jujuy nest | 7.4 | 7.6 | 7.4 | unchanged | 1.6 × 10⁻⁴ → 1.08 × 10⁻³ | 0.979 |

   The bins below Mmax are the same; the rate that sat above Mmax (4.1 to 4.6 × 10⁻⁴ per year) is now in the Mmax bin. The hazard effect is not measured (no run).
2. **One routine for the (a, b) pairs.** `inslab/common.py:ab_variant` now calls `stats.run.pairs` and `stats.run.branch` on the covariance columns of the fit table; its own copy of the rule is gone, and so are the two settings that repeated `stats.yaml` `fit.ab` (`inslab.yaml` `fits.ab_m`, `ab_below_mmax`). Against the routine before, on the three sub-classes, both percentiles and the three uncertainty methods (18 pairs, `inslab_ab.csv`): a and b equal to 10⁻¹⁵, bin rates to 6 × 10⁻¹⁵. What is left of REVIEW_01's row 3 is the covariance read at five decimals; it goes when STATS writes the pairs for every unit (Requests).
3. **The Antarctic list reads the seismic rows of STATS** (`interface/build.py:sources`, the line MODEL and STATS name). Both shapes now: the tapered list read the rule-H row labelled χ 0.8 and the cut list the row of construction A; on `stats-13` the seismic rows hold the same numbers in every column the build reads (largest difference 0, `antarctic_rows.csv`). The Antarctic plane has a budget and no rule H, so the χ label never applied to it (MODEL's note). `fits` keys the seismic rows without χ and bottom (they are empty there).
4. **The Antarctic coupling stays by the rule; no code change.** The config comment now says the number moves with the plate rate. From the rule's own function, on the rows of `stats-13` and on the same rows at the corrected rate (`antarctic_coupling.csv`):

   | plate rate, cm/yr | coupling, exact | coupling used | N(≥ 6), per yr | P(at most 1 event) |
   |---|---|---|---|---|
   | 1.82 | 0.0718 | 0.072 | 0.0757 | 0.0495 |
   | 1.97 | 0.0664 | 0.066 | 0.0751 | 0.0510 |

5. **Catalogue rows in the two configs.**
   - `interface.yaml` `catalogues`: `hg` → `stats-18`, named "8.0 from 1570"; `band125` → `stats-19` (new); `mags` out.
   - `inslab.yaml` `catalogues`: `band125` → `stats-19`, `cat-33` (new); its label in `inslab/build.py` `VALUE`.
   - `hg` stays an interface row only (DECISIONS).
   - Rows now, from `config/model.yaml` (`after_edit.log`, MODEL's script run again): interface 29 (`band125` in, `mags` out), in-slab 23 with the base row and `ab_set`; no catalogue row missing in the interface, in-slab or crustal config.
   - `cat-33` exists; `stats-18` and `stats-19` do not yet (the final run makes them), so neither build runs before that.
6. **The settings of STATS that the interface reads from `config/stats.yaml`** (σ 0.286, the ± 2σ cut, the fit floor, the Slab2 dip file; MODEL's request): left as they are, and the in-slab now reads `fit.ab` the same way. They sit inside STATS's own functions (`geodetic.mlist`, `gauss`, `run.pairs`), which the two builds call; reading them from the STATS run would mean passing settings into those functions. The same in one chain; `stats.yaml` must not change between STATS and the source builds.
7. **Other.** The comment of `rule_h` in `interface.yaml` gives the + 0.5σ its page (p. 235) and calls the − 2σ ours, as DECISIONS. The configs name the next run ids (`if-10`, `is-08`).
- **Dry test** (`trials/review2/src/dry.py`): the lists of every branch of `if-09` rebuilt by the changed code on `stats-13`, `stats-14`, `stats-15` and `stats-16` (`hg` as `if-09` had it): 57 lists of 26 branches, largest relative difference in b, list end, N(≥ 5, 7, 8) and moment 2.2 × 10⁻⁶, the size of the 8-decimal rounding of `rates.csv` on a rate of about 0.002 per year (I did not look up which entry). Not rebuilt: `mags` (out) and `band125` (no STATS run).
- **Tests:** 13 passed (`tests/test_interface.py`, `tests/test_inslab.py`). Three added: the Antarctic list is the seismic row times the rule's factor, for both shapes (the routine was rewritten and a wrong row would be silent); in each stage, the catalogue rows of `model.yaml` and the `catalogues` of the stage config are the same set (the join that broke today).

### Outputs
- No run. Changed: `src/psha9/interface/build.py`; `src/psha9/inslab/common.py`, `build.py`; `config/interface.yaml`, `config/inslab.yaml`; `tests/test_interface.py`, `tests/test_inslab.py`.
- `trials/review2/src/` (trial, not used): `dry.py`, `run.sh`, `dry.log`, `after_edit.log`, `tests.log`, `antarctic_rows.csv`, `interface_lists.csv`, `antarctic_coupling.csv`, `inslab_list_end.csv`, `inslab_ab.csv`.

### Figures to look at
None made.

### Decisions with Pablo
None in this session. Applied from DECISIONS, the two blocks of 11 Dec: "In-slab list ends at Mmax, as the interface"; "vuelva al valor original de la Antártica para que no es que estemos cocinando datos, simplemente lo discutimos"; "cambiamos entonces el ser fiel a HG 2012"; "tiene que ir en el tornado"; "Yes, drop it" (`mags`).

### Defaults taken
- `fits.taper_end` stays a key, at 0.0, as the brief and the crustal config have it.
- The in-slab calls STATS's routine now rather than waiting for the columns; the two repeated settings left `inslab.yaml`.
- The Antarctic tapered list also reads the seismic row, not only the cut one that was asked: same numbers, one line instead of two, no χ label.
- The coupling keeps three decimals (`antarctic.digits`). At 1.97 cm/yr the rounding goes down (P 0.051, on the allowed side); with four decimals N(≥ 6) would be 0.0755.
- `band125` is named "a bound", as `band20`.
- Run ids in the configs: `if-10`, `is-08`; `stats: runs/stats/stats-13` and the row runs `stats-14`, `stats-15`, `stats-18`, `stats-19` as the overlays name them. The final-run brief may renumber.
- The STATS settings stay read from `config/stats.yaml` (Done 6).
- `docs/review/SRC_provenance.csv` is the table of REVIEW_01 and is not updated: its rows for `taper_end` (now 0), `ab_m` and `ab_below_mmax` (gone) and the in-slab (a, b) routine (now STATS's) describe the code before today.
- I ran MODEL's `after_edit.py` (read-only), as its "Left to do" asks, with the log in my trial folder.

### Questions for Pablo
None.

### Requests for other sessions
- **METHODS_03, `docs/methods/INTERFACE.md`** (REVIEW_01, REVIEW_02 and today, in one list; I did not edit the note):
  - Antarctic plane: plate rate 1.97 cm/yr (not 1.82 or 1.80); the coupling written with its rate (0.066 at 1.97; 0.072 at 1.82), N(≥ 6) 0.075 per year; the two defaults of the rule (the weighted count 1.03 taken as one event; three decimals); what the rule leaves out (about 33 events of Mw ≥ 5 expected since 1964 against 14 in the class); the window as one row of a table (0.12 to 0.28 on the old plane); its lists are the seismic rows of STATS, a budget and no fit, the same in every branch.
  - The moment-constrained model as DECISIONS now words it (GEM's hybrid with the budget conserved, two stated differences); + 0.5σ is pagani_etal_2021 p. 235; − 2σ is ours. DECISIONS calls it the default of oq-mbtk's `get_dt_gaussian`; I have not read that function.
  - The (a, b) branches: the weights are keefer_bodily_1983 p. 598 eq. 15 (held and read); the middle point is the fit, not their median.
  - Tornado rows: `mags` out, `band125` in, `hg` at 8.0 from 1570; 29 rows.
  - Stale flags on missing REFERENCES rows.
  - Ours, to state: a node every 0.25°, nine edges, rows not reaching 20 km left out (the source surface is 1.1 % smaller than the budget surface); the master cut along the 25.5° S parallel; the end of a moment-constrained list; the Gaussian at the bin centres.
- **METHODS_03, `docs/methods/INSLAB.md`:**
  - The tapered list ends at Mmax (table in Done 1); D-STA-11's "tail lumped in the last bin" is now the Mmax bin.
  - Rules 6 and 14 name config keys that are gone: the relation and its row are `model.yaml` `inslab.reference.msr` and `tornado.msr`; the (a, b) weights `tree.ab`; the controlling magnitude `stats.yaml` `fit.ab`, by STATS's routine.
  - Strasser intraslab is Table 2, p. 945 (the note cites Table 1, p. 944, the interface).
  - The 500 km reach and the normalisation inside the in-slab area, as a modelling choice (DECISIONS, 11 Dec).
  - One line with the kernel's history (n 5, n 3, n 7 with power 2.0), each chosen after a result was seen.
  - Rule 10 ("each scaled to its own fit, then added") has no words of Pablo.
  - The fits 18 % below the observed rate at Mw ≥ 6.5 (DECISIONS).
  - Tornado rows: `cat_band125` in; 23 rows with the base row and `ab_set`.
- **REV_STATS:** write the (a, b) pairs for every unit: drop the test `s["family"] == "interface"` in `stats/run.py:row` and `stats/uncertainty.py:columns`. The in-slab then reads the columns as the interface does (two lines in `inslab/common.py`). The `chi` column on the Antarctic rows is no longer read by anyone.
- **Orchestrator, DECISIONS:** the first block still says "coupling 0.072" and "29 rows ... `band20`, `mags` and `hg`"; the later blocks are right.
- **Orchestrator, final-run brief:**
  - order: `cat-33` and the four STATS overlays (`stats_nll`, `stats_band20`, `stats_band125`, `stats_hg`) before the interface and in-slab builds; set `run`, `stats`, `catalog` and the `catalogues` ids in `config/interface.yaml` and `config/inslab.yaml` to the final ids;
  - `config/stats.yaml` unchanged between STATS and the source builds (Done 6);
  - the Antarctic coupling is in `tables/antarctic_coupling.csv` and `run.yaml` of the interface run: expect 0.066, N(≥ 6) 0.0751;
  - the interface and in-slab check figures and the OpenQuake read-back have not run on the changed code; they run with the builds.
- **Whoever adds pituPLOTS to the environment** (DECISIONS, 11 Dec): then `config/inslab.yaml` `figs.pituplots` and the path line in `inslab/figs.py` go; tell SRC or take them out with it.
- **REV_HAZ:** the label of `mags` in `hazard/figs.py` can go (MODEL's request, repeated); the interface row ids are in `after_edit.log`.

### Learnings (proposed lines)
- A row another stage reads by a label (a construction, a χ) is read by what it is: the Antarctic list was "H at χ 0.8" and "A" only by the accident of how the table was built.
- A number a rule gives is rounded by the rule too: say which way the rounding went (0.072 left P at 0.0495, just under the rule's 5 %; 0.066 leaves 0.051, just over).
- A stage config that repeats a list of `model.yaml` gets a test that the two sets are equal.

### Left to do
- Nothing of the brief is half done.
- When STATS writes the pairs for every unit: the in-slab reads them (two lines) and row 3 of REVIEW_01 closes.
- With the final run: the first full build of both stages on the changed code (figures, OpenQuake read-back, the comparison of the new runs with `if-09` and `is-07`: interface expected equal except the Antarctic list at −0.8 %, the `hg` and `band125` rows and no `mags`; in-slab equal below Mmax).
- `docs/review/SRC_provenance.csv`: four rows to bring up to date (Defaults).
- Still open from REVIEW_01: the S-test calibration in the in-slab build (kept, not used by the model), the pituPLOTS path.

## REVIEW_03, follow-up

11 Dec. Pablo: read the (a, b) pairs in `inslab/common.py` as the interface does, now that STATS writes them for every unit; update the provenance table. Code, config and a test changed; no run rebuilt. Dry test in `trials/review2/src/` (trial, not used), read-only on `runs/`.

### Main result
- **The in-slab reads the (a, b) pairs from the fit table of STATS**, as the interface does. Its own computation is gone; row 3 of REVIEW_01 (the last mismatch of the in-slab) is closed.
- **The in-slab build now needs a STATS run made by the code of 11 Dec.** `stats-13`, `stats-14` and `stats-15` have no in-slab pairs; on them the build stops with a message at the first (a, b) branch. It runs from the final run on.
- **Size of the change, tapered lists (the tree):** a within 0.0010, b within 0.0001, N at the controlling magnitude within 0.07 %, any bin rate within 0.13 %. Whole sequences only; the two other uncertainty methods have no table to test on yet.

### Done
- `inslab/common.py:ab_variant`: reads `a_p05`, `b_p05`, `a_p95`, `b_p95` (with the prefix of the uncertainty method) and the controlling magnitude `ab_M` from the row of the fit table; an empty pair stops the build.
- Dry test (`dry2.py`): the new reader on REV_STATS's dry run of the first stage (`trials/review2/stats/dry_run2/fits.csv`, inputs of `stats-13`) against the route of before (STATS's routine on the covariance printed in `fits.csv`), `inslab_ab_columns.csv`:

  | sub-class | controlling Mw | 5th: a, b before → now | 95th: a, b before → now | bin rates, largest change |
  |---|---|---|---|---|
  | shallow | 7.6 | 6.9470, 1.2136 → 6.9461, 1.2135 | 6.2157, 1.0644 → 6.2166, 1.0645 | 0.11 % |
  | intermediate | 7.9 | 7.4740, 1.2262 → 7.4740, 1.2262 | 6.9896, 1.1274 → 6.9896, 1.1274 | 0.02 % |
  | Jujuy nest | 7.1 | 7.3001, 1.3669 → 7.2991, 1.3668 | 5.7420, 1.0501 → 5.7430, 1.0502 | 0.13 % |

  The fits themselves (b, rate, Mmax) are equal in the two tables. For the cut line the pairs move more (bin rates up to 0.68 %), but no branch or row combines the cut line with a percentile.
- Tests: 13 passed. `test_ab_branches_bracket_the_fit` now fills the pairs of its row with STATS's routine, since the STATS run the config names (`stats-13`) has none for the in-slab.
- `docs/review/SRC_provenance.csv`, the four rows: `taper_end` (0.0, by the decision of 11 Dec), the controlling magnitude (now the row of `stats.yaml` `fit.ab`; the copies in `inslab.yaml` are gone), the in-slab (a, b) pairs (read from STATS; "no" → "yes"), the list end (Mmax for both shapes; "no" → "yes"). The table now has 111 rows: 77 "yes", 1 "no" (the citation of the − 2σ cut), 33 "none".

### Outputs
- Changed: `src/psha9/inslab/common.py`, `config/inslab.yaml` (a comment), `tests/test_inslab.py`, `docs/review/SRC_provenance.csv`.
- `trials/review2/src/`: `dry2.py`, `run2.sh`, `dry2.log`, `tests2.log`, `lines.log`, `inslab_ab_columns.csv` (trial, not used).

### Figures to look at
None.

### Decisions with Pablo
None.

### Defaults taken
- An empty pair stops the build with a message (one line); without it the lists would be written as "nan".
- Three more rows of the provenance table were brought up to date, because the edits of REVIEW_03 made them wrong: the STATS runs of the interface catalogue rows, those of the in-slab, and the Antarctic list (seismic rows).
- Left as written in REVIEW_01: the rows on the − 2σ citation, the Antarctic coupling (0.0718, "0.072") and the 29 rows of D-IF-16, and the line numbers of every other row.

### Questions for Pablo
None.

### Requests for other sessions
- **Orchestrator, final-run brief:** the in-slab build, and its catalogue rows `nll`, `band20` and `band125`, need STATS runs made by the code of 11 Dec (all four chains rebuilt, not only the reference).
- **METHODS_03, `INSLAB.md`:** the (a, b) pairs are read from the fit table of STATS (rule 14), not computed in the in-slab stage.

### Learnings (proposed lines)
- A reader of a new column needs a guard while old runs without it are still named in the config.

### Left to do
- With the final run: the first in-slab build on the new columns, and the pairs of the negative-binomial and Poisson rows (`unc_nb`, `unc_poisson`), which no table holds yet.
- Closed from the report above: the pairs from STATS; the provenance rows.

## Report METHODS_03 (12 Dec)

Brief: `orchestration/METHODS.md`, Brief METHODS_03, for the notes of REV_SRC. Notes only: no code, config, data, test or run was touched.

### Main result
- **`docs/methods/INTERFACE.md` and `docs/methods/INSLAB.md` are rewritten** to what the reviewed code does and what DECISIONS says on 12 Dec. Every rule has an origin tag, each part of the method text ends with its tags, and each note has a new section "Chosen after a result".
- **Rules per origin tag:**

  | note | rules | published (with or without stated differences) | ours, approved | ours, not approved | tagged in another note |
  |---|---|---|---|---|---|
  | INTERFACE | 31 | 4 | 18 | 8 | 1 (the 600 km and `strict`, HAZ's) |
  | INSLAB | 20 | 3 | 15 | 2 | 0 |

  Of the "approved" rules, 3 of the interface and 4 of the in-slab rest on an attribution without a quote (said so in the table). Where a published method is used with our own changes, the difference is written beside the tag.
- **Ours, not approved** (the list Pablo reviews first):
  - interface: the discretisation of the surface (0.25° nodes, nine edges, rows not reaching 20 km out); three details of the moment-constrained list; the Antarctic count taken as one event and the three decimals; the same Antarctic list in every row; the Antarctic edges read sorted by latitude; the cut of the master units along the 25.5° S parallel; the file organisation; the checks.
  - in-slab: the organisation of the stage; the S-test calibration still scored though not used. Also flagged, without a row of their own: the end of the catalogue one day after its last event, and the north / south shift of the pattern.
- **Flags found** (note, code and DECISIONS disagree): 5 in the interface note (flags 6–10), 6 in the in-slab note (flags 5–10). The ones that matter:
  - both notes carry the numbers of `if-08` and `is-06`, and the reviewed code differs from those runs by decision: Antarctic plate rate 1.97 cm/yr and coupling 0.066, the row `band125` in and `mags` out, `hg` at 1570, in-slab lists ending at Mmax, (a, b) pairs read from STATS;
  - DECISIONS entries behind its own top blocks: the first block ("coupling 0.072", `mags` among the 29 rows), D-IF-10 (1.80 cm/yr, 0.072), D-IF-04 and D-IS-06 (sources "from 5.5"), D-IF-13 (no page for the + 0.5σ; the figure against the text), D-IS-04 (25-neighbour kernel, `stats-11`), D-IS-07 (planes "per sub-class");
  - D-IF-16 puts the two b rows under Pablo's "bad fits" sentence, which names three other rows.
- **One correction of a citation:** the in-slab note cited Strasser's Table 1, p. 944 (the interface) for the intraslab relation; it is Table 2, p. 945.

### Done
- `INTERFACE.md`:
  - the moment-constrained model described as GEM's hybrid with the budget conserved, with its two differences; + 0.5σ at p. 235; − 2σ as ours (oq-mbtk's default by DECISIONS; that function read by REVIEW_MOMENT, not by me); the paper's text against its Fig. 6; GEM's 32 GPa against our 30;
  - 6.6 cm/yr cited to Angermann et al. (1999) and Quiero et al. (2022), marked **not read** (no PDF);
  - the Antarctic plane: the rule's table at 1.82 and at 1.97 cm/yr, the coupling always with its rate, what the rule leaves out (33 against 14 events of Mw ≥ 5; the three Mw ≥ 6 of 1960–1963; the window table), its lists as the seismic rows of STATS;
  - the tornado: `band125` in, `mags` out with its citable size, `hg` at 1570, and the three sizes of the moment trial as "not rows";
  - "Chosen after a result": 12 items, first the path of the rate-model judgement (REVIEW_AUDIT C 1), with the per-unit check that was not applied to the full margin.
- `INSLAB.md`:
  - the lists end at Mmax (with the dry-test numbers); the (a, b) pairs read from STATS, with a table of the pairs and a new subsection for the branches;
  - the 18 % shortfall at Mw ≥ 6.5 with its numbers by area, kept (Pablo, 11 Dec); the north / south shift of the pattern; the kernel's history; the 500 km reach and the normalisation inside the area as a modelling choice; how our kernel differs from the paper's;
  - Strasser intraslab at Table 2, p. 945; the row `cat_band125`;
  - "Chosen after a result": 8 items.
- `INTERFACE_SEGMENTATION.md`, only where it was wrong: a dated note at the head of section 12 (the plane, the plate rate 1.97 cm/yr, the coupling with its rate), one clause in section 13, and two pointers at its end. The record of 5 Dec is left as written.
- `TRIED_AND_DROPPED.md`: two entries added from REVIEW_AUDIT section D, #115 (three more rules for the rate of a segment: GEM's join, sharing by seismicity, partial pooling) and #116 (the kernel n 10, power 2.5). The other dropped paths of the section in my area were already there (#58–#60, #69). REV_CAT had added #113 and #114 before me.
- `[final]`: put on each block of run numbers and on each number that changes by a decision of 11 Dec, not on every single number.

### Outputs
- `docs/methods/INTERFACE.md`, `docs/methods/INSLAB.md` (rewritten); `docs/methods/INTERFACE_SEGMENTATION.md` (three small edits); `docs/methods/TRIED_AND_DROPPED.md` (two index rows, two entries).
- No run, no trial. Three read-only helper scripts in the session's scratch folder, not in the repository.

### Figures to look at
None made.

### Decisions with Pablo
None in this session.

### Defaults taken
- A rule keeps one row; where part of it is published and part ours, the tag names both and the count takes the published part.
- "Approved" needs Pablo's words or a line of DECISIONS that names him; a batch answer ("As recommended") counts and is marked as a batch.
- `[final]` at block level (a table, a list of fit numbers), so the notes stay readable.
- The code name of the moment-constrained model is kept out of the text; it appears only in function names.
- The numbers of the "Chosen after a result" sections and of the two new entries are copied from `AUDIT_after_result.csv` and from my REVIEW_02 report, not re-read in `IF.md` and `IS.md`; the two entries say so in their source comment.
- The stale flags on missing rows of `REFERENCES.md` are replaced by a list of who read which page.
- Section 4 of both notes ("Review with Pablo") stays empty for the second step.

### Questions for Pablo
None. The second step is his review of the notes, the "ours, not approved" rules first.

### Requests for other sessions
- **Orchestrator, DECISIONS** (wording only):
  - the first block: "coupling 0.072" and `mags` among the 29 rows;
  - D-IF-10: 1.97 cm/yr and the coupling with its rate; D-IF-04 and D-IS-06: lists from Mw 5.0; D-IF-13: p. 235, and the figure against the text; D-IF-07: the margin's spread in place of a segment's; D-IF-16: the two b rows left with the segments, not for bad fits;
  - D-IS-04 (the pattern kernel, not 25 neighbours; the present table), D-IS-07 (planes by the cell's slab top), D-IS-01 (the 500 km reach), D-STA-11 (the list ends at Mmax).
- **Orchestrator / Pablo, papers:** Angermann et al. (1999) and Quiero et al. (2022) are cited for 6.6 cm/yr and are not in `refs/`.
- **Second pass after FINAL_01** (this session): replace the `[final]` blocks of both notes: the fit tables, the Antarctic table, the (a, b) pairs, the tornado sizes, the file counts and checks, the master units.
- **REV_STATS:** both notes point to `STATS.md` for the tags of the fits, the depth model's slices and the nodal planes.

### Learnings (proposed lines)
- A note that says "as X's lists" needs the page and the difference; "after X" was true for one cut of four.
- A table that mixes runs and decisions needs a mark for what the next run changes, at the block, not at each digit.
- Two sessions adding entries to one numbered file at the same time: read the index again just before writing.

### Left to do
- The second pass on `[final]` when FINAL_01 reports.
- Not re-read for this pass: D-IF-01's own text in DECISIONS (METHODS_02 flagged its "± 2σ"); `IF.md` and `IS.md` themselves.
- Not checked, and said so in the notes: rollins_2024 and werner_2011 p. 1634 at the pages cited; the effects measured on `stats-11` and not rerun.

## Report METHODS_03, second pass (13 Dec)

Brief: Pablo, 13 Dec, in chat: replace every `[final]` mark with the numbers of the frozen runs, add what the DECISIONS blocks of 13 Dec decided for my area, mark the post-freeze items with their size. Notes only: no code, config, data, test or run was touched.

### Main result
- **No `[final]` mark is left** in `INTERFACE.md` and `INSLAB.md`. Every number is now of `if-10`, `is-08`, `stats-18` to `stats-22` and `haz-18`, or names the older run it comes from.
- **The frozen fits equal the ones the notes had.** `stats-18` against `stats-13`: the margin and the three in-slab sub-classes have the same events, b, rates, Mmax and corner in every digit the notes show. What moved:

  | | runs of the first pass (`stats-13`, `if-08`, `is-06`) | frozen runs |
  |---|---|---|
  | margin N(≥ 5), 5–95 % | 22.2–38.5 | 22.1–38.3 |
  | margin N(≥ 8), 5–95 % | 0.027–0.053 | 0.028–0.052 |
  | margin N(≥ 8) at the 5th / 95th (a, b) | 0.0286 / 0.0536 | 0.0288 / 0.0532 |
  | 95th / 5th of N(≥ 8.8), whole sequences | 2.10 | 2.07 |
  | budget share of the seismic fit, 5–95 % | 0.48–1.00 | 0.50–0.99 |
  | characteristic rate over the resamples, upper end | once per 641 yr | once per 659 yr |
  | Antarctic coupling (plate rate) | 0.072 (1.82 cm/yr) | 0.066 (1.97); N(≥ 6) 0.0757 → 0.0751 |
  | in-slab top bin, slab / nest | 8.4 / 7.6 | 8.2 / 7.4 |
  | in-slab files | 50 | 52 |

- **The tornado sizes are new**: all rows of both families from one run against one base (`haz-18`; the interface and in-slab jobs are those of `haz-14`), PGA at 475 yr, as the range over the 23 sites from Arica to Puerto Aysén, in the family and in the total. They are wider than the `haz-07` sizes of the first pass, which were of 13 coastal sites: e.g. the (a, b) percentiles of the interface −18 to −13 / +16 to +22 % (before −13 to −12 / +14 to +15 %), the moment-constrained branch +5 to +14 % (before +5 to +7 %). The rows that had no size now have one:

  | row | family, % | total, % |
  |---|---|---|
  | interface `band20` | −3.0 to −1.2 | −1.9 to −0.1 |
  | interface `band125` | +0.4 to +1.6 | +0.1 to +0.9 |
  | interface `hg` (8.0 from 1570) | −3.8 to −2.5 | −2.7 to −0.1 |
  | interface `master_own` | −37 to +10 | −23 to +4 |
  | in-slab `cat_band125` | −0.5 to +8.3 | −0.2 to +2.9 |
  | in-slab `cat_band20` | −13.1 to +5.1 | −3.9 to +0.4 |
  | in-slab `crop_from50` | −32 to 0 | −9.0 to 0 |

- **Rules per origin tag after the block of 13 Dec:**

  | note | rules | published | ours, approved | ours, not approved | tagged in another note |
  |---|---|---|---|---|---|
  | INTERFACE | 31 | 4 | 25 (was 18) | 1 (was 8) | 1 |
  | INSLAB | 20 | 3 | 17 (was 15) | 0 (was 2) | 0 |

  The one left is interface rule 12 (the same Antarctic list in every catalogue row): the block of 13 Dec does not name it. No effect on a rate of the tree.
- **One error of the first pass corrected:** the interface run has 27 branches and 81 files, in `if-08` as in `if-10`; the note said 28 and 84.

### Done
- `INTERFACE.md`:
  - header: the frozen runs, what changed against `if-08` (Report FINAL_01), the two blind audits as DECISIONS reports them;
  - every block of numbers reread from the runs: the fit, the checks, the moment share, the moment-constrained list and its record check, the (a, b) pairs, the Antarctic table (now `if-10`'s own `antarctic_coupling.csv`, the model in the first column), the file count and the checks, the master units, the tree's weighted N(≥ 8);
  - the tornado table with two size columns (interface, total), a table of what the four catalogue rows change in the fit of the margin, and the levels against the 10 % line (`verdicts.csv`);
  - the decisions of 13 Dec: rule 16 approved ("sí, está bien"); rule 14 decided ("ocupa la solución más rigurosa y que más se atenga a la referencia": the Gaussian as built, the list end as on 11 Dec, the corner-lowering case to become a stop with an error at the clean-up); rules 2, 9, 11, 13, 15 approved with the technical rules;
  - a new section "After the freeze" with six items and their size, and the one "stated in the paper" item that could touch the interface fits;
  - flags brought up to date against DECISIONS as it reads now (the first block was corrected for the coupling and `mags`, but still names `if-08` and `haz-12`; D-IF-01 read: still "± 2σ" and `stats-11`).
- `INSLAB.md`:
  - header: the frozen runs, what changed against `is-06`, the Abe-offset side effect of FINAL_01 (31 deep events +0.02), the audits;
  - the fits, the pairs (now `stats-18`'s own table), the zone fractions of the three catalogue rows, the top bins, the OpenQuake check, the crop row;
  - a table of the sizes of all 22 rows, the levels against the 10 % line, and what the catalogue rows change in the shallow fit;
  - the decisions of 13 Dec: rule 2 and the catalogue end approved; the S-test calibration out at the clean-up (Pablo's words); the completeness read on all events of the area (STATS's rule, his words and caveat); the pattern shift as "to check", not done;
  - "After the freeze": four items with their size; the 1971 item "stated in the paper" quoted from DECISIONS.
- `INTERFACE_SEGMENTATION.md`: one clause (section 12): the coupling 0.066 is now `if-10`'s, with the two source rates.
- `TRIED_AND_DROPPED.md`: not changed (no mark, nothing of 13 Dec for my entries).

### Outputs
- `docs/methods/INTERFACE.md`, `docs/methods/INSLAB.md`, `docs/methods/INTERFACE_SEGMENTATION.md` (one clause).
- No run, no trial. Read-only helper scripts in the session's scratch folder, not in the repository.

### Figures to look at
None made. The run's own, for the numbers above: `runs/hazard/haz-18/figs/tornado_matrix.png`; `runs/interface/if-10/figs/n8_branches.png`, `closure.png`.

### Decisions with Pablo
None in this session. Quoted in the notes from DECISIONS, 13 Dec: "sí, está bien" (interface rule 16; the technical rules); "ocupa la solución más rigurosa y que más se atenga a la referencia" (rule 14); "Si no se ocupa, entonces la sacamos en la limpieza" (the S-test calibration); "es un supuesto razonable" with "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz" (completeness on all events of the area); "es un gran problema porque ese 9% al norte está inflando Huasco ... Sería bueno revisar" (the pattern shift).

### Defaults taken
- Tornado sizes as the range over the 23 sites from Arica to Puerto Aysén (all sites with Nazca interface and in-slab hazard), not the 13 coastal sites of `haz-07`: one definition for both notes and both columns. The notes say that the inland sites widen the ranges.
- Which technical rule of the block of 13 Dec covers which rule of my tables is my reading of its list: "interface discretisation" → rule 2; "file organisation" → interface rule 9 and in-slab rule 2; "master-unit details" → rule 11; "the Antarctic surface" → rule 13; "checks" → rule 15; "catalogue end" → the in-slab flag. Rule 12 fits none, so it stays not approved.
- Sizes of post-freeze items that I did not measure are copied from the DECISIONS list and marked "as DECISIONS gives it".
- Numbers that the frozen runs do not repeat keep their old run and say so: the 18 % shortfall and the pattern shift (`stats-11`), the rates within 50 km of the coast for the crop and the catalogue rows (`is-06`), the sizes of the dropped segment rows (`haz-07`), the moment trial of 11 Dec.
- The two audit files (`AUDIT_MATCH.md`, `AUDIT_MW.md`) were not read; the notes cite DECISIONS for them and say so.

### Questions for Pablo
1. **The pattern shift of the in-slab (+9 % north of 30° S, −10 % south)** is assigned to this session in DECISIONS ("REV_SRC finds the cause and measures its size at Huasco and Fray Jorge") and is not on the post-freeze list. It needs a measurement on `is-08` and `cat-35` (no rebuild): the pattern against the observed rate by latitude band, with and without the aftershocks, and the in-slab rate within 50 km of the two sites. Recommendation: brief it now as a trial in `trials/`, read-only on the runs; its result decides whether it is a post-freeze item. Do I go ahead?

### Requests for other sessions
- **Orchestrator, DECISIONS:**
  - interface rule 12 (the same Antarctic list in every catalogue row, from the reference STATS run) is the one "ours, not approved" rule left in my notes: add it to the technical rules if Pablo's "sí, está bien" covers it;
  - the pattern-shift check and the job with the interface lists cut at Mw 9.5 (block of 11 Dec: "measured after the final run") are on no list: put them on the post-freeze list or drop them;
  - the first block still names `if-08`, `is-06` and the tornado table of `haz-12` as the model's; D-IF-12 names `if-08`; D-IF-10 reads 1.80 cm/yr and 0.072; D-IF-01 reads "± 2σ" and `stats-11`; the other wording points of the first pass stand.
- **REV_HAZ:** `HAZARD.md` still gives the tornado on `haz-14`; my two notes cite `haz-18` for the same interface and in-slab jobs (the family columns are equal, the totals hold the crust of `cr-25`).
- **Clean-up (whoever gets it):** the corner-lowering case of `interface/mfd.py:rule_h` becomes a stop with an error; `inslab/build.py:calibration` and `smooth.calibrate` go out with their tables and figure (two trials import them).

### Learnings (proposed lines)
- A size without its site set cannot be compared across runs: 13 coastal sites and 25 sites give different ranges for the same row.
- A count typed from memory (28 branches) survived a review; counts come from the run's files.
- When a decision block approves rules by a list of topics, the note should say which topic covers which rule, and which rule none covers.

### Left to do
- The pattern-shift check (question 1).
- Section 4 of both notes ("Review with Pablo") is still empty.
- At the end, if the one rerun is made: the numbers of both notes once more.

## Report: the in-slab pattern shift (13 Dec)

Asked by Pablo in chat after the second pass ("Yes, run it"); the task is in DECISIONS, "The rules not yet approved", last item: find the cause of the shift (+9 % north of 30° S, −10 % south, against the observed rate at Mw ≥ 5) and measure its size at Huasco and Fray Jorge; "the check is of the pattern against the data; the value at Huasco is not the criterion". A trial, read-only on the frozen runs; no code, config or run of the model was touched.

### Main result
- **The shift is real and its cause is the declustering.** The pattern is built from mainshocks and carries the full-catalogue rate, so the aftershock rate is spread like the mainshocks. Aftershocks are 10 % of the shallow rate north of 30° S and 28 % south of it, so rate moves north.
- **The pattern agrees with the data within the 90 % interval of the observed rate** in the four areas, in 14 of 15 two-degree bands of the shallow area, and around both sites at 30, 50 and 100 km. The one band outside is 28–30° S, Huasco's: +16 %, at the upper end of the interval.
- **Size at the sites, as a bound:** about −2 % of the total PGA at 475 yr at Huasco coast if the in-slab rate there were the observed one, −0.6 to −0.8 % at Fray Jorge coast.

| | observed (90 %) | model | model / observed |
|---|---|---|---|
| shallow area, north of 30° S | 4.57 (4.16–5.00) | 4.99 | 1.09 |
| shallow area, south of 30° S | 4.14 (3.37–5.20) | 3.74 | 0.90 |
| deeper than 50 km, north | 21.17 (20.36–21.98) | 21.28 | 1.01 |
| deeper than 50 km, south | 4.45 (3.90–5.05) | 4.26 | 0.96 |
| Huasco coast, within 50 km (38 events) | 0.367 (0.257–0.481) | 0.428 | 1.17 |
| Huasco coast, within 100 km (131 events) | 1.270 (1.051–1.496) | 1.436 | 1.13 |
| Fray Jorge coast, within 50 km (105 events) | 0.443 (0.321–0.569) | 0.460 | 1.04 |
| Fray Jorge coast, within 100 km (234 events) | 1.269 (1.042–1.502) | 1.331 | 1.05 |

N(≥ 5) per year. Observed: full catalogue (`cat-35`), complete from 1964, with the magnitude-error count of the fit; interval from resampling whole nearest-neighbour sequences. Model: each sub-class pattern of `is-08` × its fitted N(≥ 5) of `stats-18`.

### Done
- **The numbers of Report IS_05 are reproduced on the frozen runs** (4.99 against 4.57; 3.74 against 4.14). The pattern rebuilt in the trial equals the table of `is-08` to 5 × 10⁻¹⁰.
- **The difference split by cause**, in steps from the observed rate to the model, each changing one thing (% of the observed rate):

  | | shallow north | shallow south | Huasco 50 km | Huasco 100 km | Fray Jorge 50 km | Fray Jorge 100 km |
  |---|---|---|---|---|---|---|
  | declustering | +10.2 | −11.7 | +19.5 | +19.2 | +6.2 | +5.4 |
  | kernel, shallow rate leaving | −10.7 | −4.7 | −7.3 | −2.8 | −7.8 | −2.5 |
  | kernel, intermediate rate entering | +9.9 | +5.9 | +3.7 | −1.8 | +3.0 | +2.1 |
  | magnitude-error count | −0.5 | +0.5 | +1.0 | −1.6 | +2.6 | +0.7 |
  | historical periods in the pattern | +0.2 | 0.0 | −0.5 | 0.0 | −0.4 | −1.0 |
  | fit against the data | +0.1 | +0.2 | +0.2 | +0.1 | +0.2 | +0.1 |
  | total | +9.2 | −9.8 | +16.6 | +13.1 | +3.7 | +4.9 |

  - The kernel exchanges 0.5–0.7 events per year across the 50 km contour in each direction and nearly cancels over an area. It is not the cause.
  - Around Huasco nearly every event is a mainshock (aftershocks 2 % of the shallow rate within 100 km), so it receives the class's aftershock share in full: +19 %.
- **By 2° bands** (`bands_shallow.csv`, `bands_all.csv`; left and middle panels of the figure). Shallow area: north of 30° S every band is 0 to +16 % above the observed; 32–38° S is 16–36 % below, inside wide intervals. Whole slab: every band inside its interval, −18 to +15 %.
- **The other declustering patterns** shift more: shallow north 5.06 (Uhrhammer), 5.24 (Gardner–Knopoff, Grünthal) against 4.57 observed.
- **Size in the hazard** (`hazard_size.csv`): the in-slab rate of the whole family scaled by observed / model of the disc, each family's curve as a power law through its 475 and 2475 yr PGA of `haz-18`.

  | site | disc | in-slab PGA 475 yr | total PGA 475 yr | total, over the observed interval |
  |---|---|---|---|---|
  | Huasco coast | 30 km | +2.0 % | +0.7 % | −6.2 to +7.8 % |
  | | 50 km | −6.4 % | −2.3 % | −6.5 to +1.9 % |
  | | 100 km | −5.1 % | −1.8 % | −4.3 to +0.6 % |
  | Fray Jorge coast | 30 km | −4.9 % | −1.9 % | −8.0 to +4.0 % |
  | | 50 km | −1.5 % | −0.6 % | −5.2 to +3.8 % |
  | | 100 km | −2.0 % | −0.8 % | −3.7 to +2.1 % |

  The approximation gives the total within 2 % (1.51 against 1.54 g at Huasco coast; 1.43 against 1.45 g at Fray Jorge coast) and the in-slab share within 0.6 points. It is a bound: it scales every in-slab source by the local ratio.
- `docs/methods/INSLAB.md`: the result written under "Rate pattern" (the two tables, the bound, the reading), the row of "After the freeze", flag 4, item 3 of "Chosen after a result", flag 10.

### Outputs
- `trials/pattern_shift/` (trial, not used): `shift.py`, `run.sh`, `shift.log`, `shift.png`, `areas.csv`, `areas_steps.csv`, `bands_shallow.csv`, `bands_all.csv`, `patterns.csv`, `hazard_size.csv`.
- No run of the model.

### Figures to look at
- `trials/pattern_shift/shift.png`: left, the shallow area by 2° band, observed with its 90 % interval against the model; middle, the whole slab; right, the difference by cause for the two areas and the two sites. Compare the band of Huasco (28–30° S) with the bands 32–38° S.

### Decisions with Pablo
- Pablo, 13 Dec, in chat: "Yes, run it".
- Pablo, 13 Dec, on question 1 below: "Keep and state". The in-slab pattern stays as it is; the shift, its cause and its size are stated in the in-slab note and the paper. It is not a post-freeze item.

### Defaults taken
- The observed rate as Report IS_05 took it (from 1964, with the magnitude-error count, the event in its nearest cell), so the numbers can be compared.
- Discs of 30, 50 and 100 km around the two sites (the mean distance of the in-slab contribution at these sites is 46–47 km of rupture distance, `HAZARD.md`).
- The hazard size from the two tabulated return periods of `haz-18`, not from a new OpenQuake job: the model is frozen, and the bound is enough to place the size against the 5 % line.
- The intermediate and shallow sub-classes are measured together where an area is named; the Jujuy nest is left out (its own region and pattern).

### Questions for Pablo
None open. Question 1 is answered (13 Dec: "Keep and state"); it is kept here as asked.
1. **What to do with the shift.** It is the consequence of two decisions taken together: rates from the full catalogue (D-STA-07) and the pattern from the declustered one (D-STA-13; "It is settled no declustering for rates, yes for spatial field"). Options:
   - keep the model as it is and state it in the note and the paper, with the numbers above (the model inside the observed interval; about −2 % of the total PGA at Huasco coast if the local rate were the observed one);
   - put a change of the pattern on the post-freeze list (a rule would be needed for where the aftershock rate goes; none is proposed here).
   Recommendation: keep and state. The size is under the 5 % line, the observed rate near Huasco (38 events within 50 km) cannot tell the model from the data, and the 62 years without a sequence near Huasco are not evidence that it has none.

### Requests for other sessions
- **Orchestrator:** the item "the in-slab pattern shift" of DECISIONS ("To check before approving") is checked and decided: kept and stated (Pablo, 13 Dec: "Keep and state"). For DECISIONS: move it to "Stated in the paper, no change", with the cause (declustered pattern, full-catalogue rates), +9 % / −10 % in the shallow area, and the bound of about −2 % of the total PGA at 475 yr at Huasco coast.
- **REV_STATS:** the declustered share of the rate per sub-class (shallow 0.81, intermediate 0.96 at Mw ≥ 5, with the count) is a number `STATS.md` may want beside D-STA-13.

### Learnings (proposed lines)
- A pattern from declustered events scaled to full-catalogue rates moves the aftershock rate to where the mainshocks are; compare the pattern with the full catalogue by region before reading a local rate.
- A difference between a model and the data is easier to judge when it is split into steps that each change one thing and sum to the total.

### Left to do
- Nothing for this check. The sentence for the paper is Pablo's; the numbers are in `INSLAB.md` ("Rate pattern").
- Not done: a hazard job with a changed pattern (not needed for the bound; the model is frozen).

## Report FINAL_03 (REV_SRC)

13 Dec. Brief: Pablo's message of 13 Dec, for DECISIONS "One final run", item 17 (the request of REV_STATS, "Report FINAL_03 (REV_STATS), additions: items 17 and 19", Requests). Code, config and test changed; no model run; nothing written under `runs/` or `data/raw/`.

### Main result
- **The coupling rule of the Antarctic plane now reads the footprint count from 1960.** `interface/build.py:coupling` takes the column `footprint6_1960` of the Antarctic row of the STATS run's `fits_geodetic.csv` (whole events, any class) and counts the years from 1960. It writes the same rule from 1964 (`footprint6_1964`) beside it; that one is not used.
- **On the numbers of `stats-18` it gives what item 17 expects:**

  | count | events | years | Poisson mean on the 5 % tail | coupling | N(≥ 6) of the source, per yr |
  |---|---|---|---|---|---|
  | footprint, from 1960 (the model) | 5 | 66.9 | 10.513 | 0.138 | 0.157 |
  | footprint, from 1964 (written beside) | 2 | 62.9 | 6.296 | 0.088 | 0.100 |
  | before: the class, from 1964 (`if-10`) | 1 | 62.9 | 4.744 | 0.066 | 0.075 |

- **Tests: 169 passed** (the whole of `tests/`; the interface file 9).

### Done
- `src/psha9/interface/build.py`, `coupling`:
  - the count is `footprint<mw>_<since>` of the STATS row, read as it is (an integer); the weighted class count (`obs6_1964`) is no longer read or rounded;
  - the years are `end − since` with `since: 1960`;
  - the same rule for each year of `beside` (1964), written as `events_1964`, `tail_mean_1964`, `chi_1964`, `N6_1964` in `tables/antarctic_coupling.csv` and in `run.yaml` (`found.antarctic`);
  - a STATS run without the column stops the build with a message that names it ("a STATS run of before 13 Dec"). So `if-10`'s base, `stats-18`, can no longer be built on: the final run makes a new STATS run first.
- `config/interface.yaml`: `antarctic: {mw: 6.0, since: 1960, beside: [1964], tail: 0.05, digits: 3}`, with the rule and Pablo's words in the comment.
- `tests/test_interface.py`:
  - `test_antarctic_coupling_by_the_rule` rewritten on the Antarctic row of `stats-18` (N(≥ 6) 0.5687 at coupling 0.5, end 2026.859) with the counts 5 and 2: 5 events over 66.86 yr, tail mean 10.513, coupling 0.138, N(≥ 6) 0.157; from 1964 two events, 0.088. The row also holds the old class count, which must not change the answer.
  - `test_antarctic_coupling_needs_the_footprint_count` (new): a table without the column stops.
- For item 17 of DECISIONS: "The coupling rule counts every Mw ≥ 6 whose epicentre lies in the surface footprint of the Antarctic plane ..., whatever its class weight, each as one event, from the first such event of the instrumental record (1960)" is the count STATS writes (REV_STATS) and the years and the rule here; "Stated in the paper beside it: from 1964 ... two events, coupling 0.088" is the `beside` output.

### Outputs
- Changed: `src/psha9/interface/build.py`, `config/interface.yaml`, `tests/test_interface.py`.
- Trial, not used: `trials/review2/src/run3.sh`, `tests3_interface.log`, `tests3.log`.
- No run.

### Figures to look at
None.

### Decisions with Pablo
None in this brief. Implemented from item 17 (Pablo, 13 Dec: "we should get all events within the footprint for safety"; "Ok. Approved").

### Defaults taken
- The year written beside is a list in the config (`beside: [1964]`), so another year needs no code.
- The table of the run loses the columns `weighted` and `counted` (the class count) and gains `since` and the four `_1964` columns. Nothing else in `src/` reads that table.
- The coupling from 1964 is rounded to three decimals like the model's.
- No dry build on `stats-18`: it has no footprint columns. The test carries its row and the two counts of REV_STATS's trial instead.

### Questions for Pablo
None.

### Requests for other sessions
- **REV_HAZ (the chain):** the interface stage needs a STATS run made with the code of 13 Dec (the column `footprint6_1960`); on an older one it stops by design.
- **Orchestrator:** the Antarctic source doubles (N(≥ 6) 0.075 → 0.157 per year, every bin × 2.09). Where it shows is Punta Arenas and Puerto Williams; expect it in the comparison with `haz-18` (interface family) under item 17.

### Learnings (proposed lines)
- A rule applied in one stage on a count made in another needs the column named in both reports; the count changed in STATS and the model would not have.

### Left to do
- `docs/methods/INTERFACE.md` still describes the rule of `if-10` (the class count from 1964, rule 16, the table of the Antarctic plane, "After the freeze") and `INTERFACE_SEGMENTATION.md` section 12 the coupling 0.066. Not in this brief; to bring in line with the numbers of the final run.
- The numbers above are on `stats-18`'s row; the final run recomputes them on its own STATS run (the plane is rebuilt by DATA, item 6, so the surface and the count may move a little).

## Check: the depth of the interface as OpenQuake reads it (13 Dec)

Asked by Pablo in chat: is the interface at the right depth once the OpenQuake files are written. A read-only check; nothing changed.

- **Yes: the surface OpenQuake builds from the files lies on the Slab2 top.** OpenQuake's own converter reads the NRML files of `if-10` and `if-11`; the complex-fault surface is meshed at the 10 km of the hazard jobs; each mesh point is compared with Slab2 at that point (bilinear on the 0.05° grid).

  | source (file) | mesh points | top edge, km | bottom edge, km | mesh − Slab2, km: median (5–95 %) | largest |
  |---|---|---|---|---|---|
  | full margin (tree, seismic and moment-constrained) | 6 069 | 6.4–11.2 | 50 (22.8 at the southern end) | +0.08 (−0.03 to +0.37) | 1.17 |
  | full margin, row `z60` | 7 160 | 6.4–11.2 | 60 | +0.09 (−0.03 to +0.52) | 1.17 |
  | six master units (row `master_own`) | 400–1 564 each | 6.4–11.2 | 50 | +0.02 to +0.09 | 1.01 |
  | Antarctic plane | 1 273 | 5.0 | 50.0 | not on Slab2: a plane, dip 15.1° | |

  - Every mesh point is within 2 km of the slab top. The nodes written in the files are within 0.28 km of it.
  - Depths are in km, positive down, as OpenQuake expects (the Slab2 file has them negative; the sign is turned in the build).
  - The bottom edge is 50 km, or the deepest slab of the row where Slab2 does not reach 50 km (22.8 km near 45° S), as `INTERFACE.md` says.
  - `if-10` and `if-11` have the same geometry.
- **What this does not check:** whether Slab2 itself is right; the check is of the files against the model's reference surface.
- Trial, not used: `trials/review2/src/depth_check.py`, `run4.sh`, `depth_check.log`, `depth_check.csv`.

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

## Report FINAL_04, step 1 (REV_SRC)

15 Dec. The in-slab aspect-ratio row of DECISIONS item 36, with tests. No run built, no git, nothing on the servers, nothing under `data/raw/`.

### Done
- **The row `aspect_own`** (level "rupture aspect ratio") is in the in-slab tornado. In it each rupture takes the aspect ratio (length over width) that the in-slab scaling relation's own length and width give at its magnitude, instead of 1. The tree is unchanged; the reference stays at 1.
- **The relation** (strasser_etal_2010 p. 945, Table 2, intraslab events; read by me today): log10 L = −2.350 + 0.562 Mw and log10 W = −1.058 + 0.356 Mw, so L / W = 10^(−1.292 + 0.206 Mw): 0.69 at Mw 5.5, 1.0 at Mw 6.3, 1.41 at Mw 7, 2.27 at Mw 8, 2.50 at Mw 8.2.
  - The same paper (p. 948, read) says its fitted aspect-ratio relations are less well constrained than those for L, W and A, and finds it "preferable to use the well-constrained relations for L and W". So the row follows the paper's own advice.
  - The rupture area stays that of the relation's area line (OpenQuake's `StrasserIntraslab`); only the shape changes. L × W of the two lines is not exactly the area line: −6 % at Mw 5.5, +3 % at Mw 7, +10 % at Mw 8 (my arithmetic).
- **How it is written.** A point source carries one ratio. In the row, the list of a cell is cut into sources of five 0.1 bins (5.0–5.4, 5.5–5.9, …, 8.0–8.2), each with the ratio at the mean magnitude of its bins; every bin is then within 10 % of the relation's ratio (the length and width within 5 %). Every bin rate, hypocentre, plane and zone limit is the cell's own.
- **The reference is untouched:** written with the new code on the present runs, the reference files equal those of `is-09` byte for byte (slab and nest).
- **Tests** (`tests/test_inslab.py`, four new, nine in all): the ratio equals L / W of the paper's two lines; the row is in the tornado against the reference with its own files; cutting the list keeps every bin rate and gives no source to a part without rate; OpenQuake reads the row's sources back with the same magnitudes, rates and ratios. `pytest tests/test_inslab.py`: 9 passed. `pytest tests`: 182 passed, 1 skipped (the skip is not mine).
- **Dry write of the real row** (trial, not used; `trials/aspect_own/`, files outside `runs/`), on `stats-23` / `cat-41`:

  | file | sources | size | N(≥ 5.5) and N(≥ 7) against the reference, as OpenQuake reads them |
  |---|---|---|---|
  | slab, reference | 17 890 | 21 MB | — |
  | slab, row | 125 230 (7 per cell) | 106 MB | equal within 2 × 10⁻¹⁴ |
  | nest, reference | 215 | 0.2 MB | — |
  | nest, row | 1 075 (5 per cell) | 0.8 MB | equal within 2 × 10⁻¹⁵ |

  No hypocentre outside its zone, every weight sums to 1.
- **What the row changes in the ruptures OpenQuake builds** (`trials/aspect_own/sizes.py`, with OpenQuake's own rule: where the width, inclined by the dip, does not fit the zone of the cell, the width is cut to the zone and the length grows to keep the area). For the median zone of 34.4 km:

  | Mw | area, km² | reference: L × W, km (65° planes) | row: L × W, km (65°) | length, row against reference: 65° / 35° planes |
  |---|---|---|---|---|
  | 5.5 | 47 | 6.8 × 6.8 | 6.0 × 7.8 | −13 % / −13 % |
  | 6.5 | 363 | 19 × 19 | 21 × 17 | +11 % / +11 % |
  | 7.0 | 1 012 | 32 × 32 | 40 × 26 | +25 % / +25 % |
  | 7.5 | 2 818 | 74 × 38 | 74 × 38 | 0 / +40 % |
  | 8.0 | 7 852 | 207 × 38 | 207 × 38 | 0 / +5 % |
  | 8.2 | 11 830 | 311 × 38 | 311 × 38 | 0 / 0 |

  - The row acts between Mw 6.5 and 7.5. Over all zones and both dips the length changes by −13 to +40 %.
  - **To know, not changed:** on the steep planes the zone, not the aspect ratio, sets the shape from about Mw 7.2 in the reference and Mw 7.4 in the row. At Mw 8 the reference already builds 207 × 38 km ruptures (L / W 5.4) where the relation's own lines give 140 × 62 km (L / W 2.3). The zone is the depth model's (0.44 of the slab thickness), so a wider rupture cannot fit at a dip of 65°. It follows from D-IS-04 and OpenQuake's rule; it was not stated in `INSLAB.md`.
- **Pablo's answer to the FIXES_01 question** ("State it so", 15 Dec) is written into the FIXES_01 report (`FIXES.md`, `REVIEW_SRC.md`) and as one clause in `INSLAB.md`: the shortfall is stated as 18 % below the record and inside its 90 % interval, the fits kept.

### Outputs (run ids, paths)
- No run. Code: `src/psha9/inslab/build.py` (`aspect`, `bands`; `point` takes the ratio; `write` cuts the list in the row). Settings: `config/model.yaml` (`inslab.reference.aspect: 1.0`, `inslab.tornado.aspect: [own]`), `config/inslab.yaml` (`sources.aspect_own`, `sources.aspect_bins`; `sources.aspect` moved to the reference of `model.yaml`). Tests: `tests/test_inslab.py`.
- In the next in-slab run the row's files are `nrml/is_slab_aspect-own.xml` and `nrml/is_nest_aspect-own.xml`; `tornado.json` has 24 rows with the base (23 in `is-09`); `tree.json` lists `aspect: 1.0` among the fixed levels.
- Trial, not used: `trials/aspect_own/` (`dry.py`, `sizes.py`, `run.sh`, `tests.sh`, `dry.log`, `dry.csv`, `sizes.log`, `rupture_sizes.csv`, `tests_inslab.log`, `tests_all.log`). The NRML files of the dry write are in the session's scratch folder and are not kept.

### Figures to look at
None.

### Decisions with Pablo (in his words)
- On the FIXES_01 question (the wording of the in-slab shortfall), 15 Dec: "State it so".
- The row itself is DECISIONS item 36 (Pablo, 15 Dec: "Do all").

### Defaults taken
- The row is named `aspect_own`, its level "rupture aspect ratio", its value "length over width of the scaling relation".
- The list is cut every five bins (0.5 in Mw), the ratio taken at the mean magnitude of the bins. A finer cut makes the row's file larger (one source per bin would be 590 000 sources) for a change of at most 5 % in a length.
- OpenQuake 3.26.2 also has a magnitude-dependent ratio for point sources (`aspectRatioFunction`), but only as a straight line between two magnitudes. The relation's ratio is exponential in Mw; a line through its ends is 25 % above it at Mw 7. Not used; the cut list also reads in any OpenQuake version.
- The area stays the relation's area line; only the ratio comes from L and W.
- The nest takes the same row (its relation is the same).
- The row is defined for the reference relation only (`sources.aspect_own` holds Strasser's lines). The Allen–Hayes row keeps the ratio 1; a build that asks for "own" with a relation that has no lines stops with a message.
- The reference keeps its source ids and its text, so its files do not change; the row's sources are named `<cell id>m<k>`.
- `sources.aspect` left `config/inslab.yaml`: the ratio is now an option of `config/model.yaml`, like the scaling relation.
- "State it so" written into `INSLAB.md` as one clause, though FINAL_04 does not refresh the notes: it is Pablo's wording decision, not a number.

### Questions for Pablo
None for the run. One point to state in the paper, with my recommendation: the in-slab ruptures of Mw ≥ 7.5 on the steep planes are long and narrow because the depth zone cuts their width (207 × 38 km at Mw 8). Recommendation: leave it (it follows from the depth model you approved) and state it with the row's result; if the row moves the coast by more than a few percent, look at the zone cut before anything else.

### Requests for other sessions
- **REV_HAZ:** the new in-slab row is `aspect_own`, level "rupture aspect ratio", against `reference`, one branch, files `is_slab_aspect-own.xml` and `is_nest_aspect-own.xml`. `hazard/figs.py` (its table of reference labels, lines 52–53) needs `("inslab", "rupture aspect ratio"): "1"`. The slab file is 106 MB with 125 230 point sources (7 per cell): allow for it in the row job's time and in the push to the servers.
- **Readiness check (step 2):** the in-slab `tornado.json` must hold 24 rows with the base, `aspect_own` among them.
- **Orchestrator:** D-IS-10 does not name the aspect ratio; item 36 is now where it is decided as a row.

### Learnings (proposed lines)
- Before writing "OpenQuake cannot", read the installed version's code: 3.26.2 has `aspectRatioFunction` for point sources (two-point straight line only).
- OpenQuake's `get_rupdims` returns the length, the horizontal projection of the width and the height, not the width.
- A point-source rupture wider than its zone is cut to the zone and lengthened: with a thin zone the aspect ratio of the large ruptures is set by the zone, not by `ruptAspectRatio`.

### Left to do
- Nothing in step 1. The row's size in the hazard comes with step 3 (REV_HAZ's tornado).
- At the next refresh of the notes: the row, and the zone cut of the large ruptures, in `INSLAB.md`.

### Git commands for Pablo (from `/data/PyCharmProjects/psha_chile`)
```
git add psha_chile9/src/psha9/inslab/build.py psha_chile9/tests/test_inslab.py psha_chile9/config/inslab.yaml psha_chile9/config/model.yaml psha_chile9/docs/methods/INSLAB.md psha_chile9/orchestration/FINAL4.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_SRC.md
git commit -m "psha9 FINAL_04 step 1 (REV_SRC): in-slab tornado row aspect_own, the rupture aspect ratio from Strasser's own length and width (DECISIONS item 36); tests"
```
`config/model.yaml` and the three orchestration files also hold other sessions' changes of today, so this commit carries them; the brief plans one commit and the tag `final-2026-12g` when all four have reported. `trials/aspect_own/` is ignored by `psha_chile9/.gitignore`; to keep its scripts and tables: `git add -f psha_chile9/trials/aspect_own/dry.py psha_chile9/trials/aspect_own/sizes.py psha_chile9/trials/aspect_own/run.sh psha_chile9/trials/aspect_own/tests.sh psha_chile9/trials/aspect_own/dry.csv psha_chile9/trials/aspect_own/rupture_sizes.csv`.

## Trial: what the in-slab earthquakes are like, and what it says for their rate model (18 Dec, asked in chat)

Pablo, 18 Dec: "investigate an alternative way to model the seismicity rate of intraslab earthquakes that is more appropriate ... First, explore the characteristics of large intraslab earthquakes (do they occur in quiet or active zones?), are their MFD GR-like? How is the spatio-temporal clustering? Are there foreshocks?" Trial, not used: read-only on `cat-41`, `stats-23`, `is-09`. No model change, no run.

### Done
Four questions, then what they mean for the model. Classes: the largest class weight of each event; the in-slab sub-class inside the in-slab area. Completeness: the margin's table, as the in-slab fits read it (Mw 4.6 from 1996, 4.8 from 1990, 5.1 from 1964).

**1. Quiet or active places.** A pattern from the small in-slab mainshocks only (Mw 5.0–6.4, the model's kernel), and where the large events fall in it. The measure is the log of pattern over a uniform slab at each event: 0 = no better than uniform.

| events | number | mean log-ratio (5–95 %) | share of the small-event pattern in quieter cells (median; 0.5 if they follow it) |
|---|---|---|---|
| control: small events of 2010–2026 on the pattern of 1964–2009 | 802 | 0.71 (0.63–0.79) | 0.47 |
| Mw ≥ 7 since 1964 | 15 | 0.68 (0.21–1.12) | 0.41 |
| Mw ≥ 7 intermediate, north of 33° S, since 1906 | 31 | 1.05 | 0.60 |
| Mw ≥ 7 intermediate, south of 33° S, since 1906 (1934, 1939 Chillán, 1949, 1971) | 4 | −1.87 | 0.02 |
| Mw ≥ 7 shallow, since 1906 | 9 | −0.48 | 0.20 |

- In the north the large intermediate events occur where the small ones are, more so than the small ones themselves (20–24° S holds most of both).
- South of 33° S the four large intermediate events sit in cells with few small events. The south as a whole holds about its share: 4 of 35 large intermediate events against 7.4 % of the model's intermediate rate (2.6 expected).
- The shallow large events are older ones with poorer depths and classes; their result is weak.
- Mixing the small-event pattern with a uniform slab: the Mw ≥ 7 events since 1906 like a share of 0.18 uniform best, a gain of 1.6 nats over 44 events. Since 1964 the best share is 0.02, with no gain.

**2. Is the MFD Gutenberg–Richter?**
- Since 1990 (the best-recorded period), b is about the same below and above Mw 6: intermediate 1.17 ± 0.04 (Mw 5–5.9) against 1.07 ± 0.13 (Mw ≥ 6, 66 events). Over 1964–2026 it falls to 0.93 above Mw 6 (112 events), because of the large events of 1964–1989.
- Intermediate Mw ≥ 7 per year: 1906–1963, 23 events (0.40); 1964–1989, 7 (0.27); 1990–2026, 5 (0.14). The fit gives 0.11.
- So the GR line holds on the modern record; the older record holds two to three times more Mw ≥ 7. That is the excess before 1964 already stated (D-STA-16), and it reaches into 1964–1989.
- Whether it is the old magnitudes or a real change cannot be told from these data. Below Mw 6 most magnitudes are converted, above Mw 6 mostly native, so the b of each range mixes magnitude types.
- STATS's fits from a floor of Mw 6.0 (`stats-23`, `fits_floor.csv`): intermediate b 0.93 ± 0.09 and N(≥ 7) 0.185 against 0.110 per year (+69 %); shallow b 0.97 ± 0.15 and N(≥ 7) 0.066 against 0.043.

**3. Clustering in space and time.**
- Aftershocks are few. Share of the Mw ≥ 5 events since 1990 that are not mainshocks (nearest neighbour): intermediate 2.3 %, shallow 4.3 %, nest 6.7 %, crustal 17 %, interface 57 %.
- Productivity at Mw 6 (events of Mw ≥ 4.8 in the first year, N = k 10^(M − 6)): k = 0.11 intermediate and 0.13 shallow, against 0.65 interface and 0.70 crustal, about six times fewer.
- 85 % of the intermediate mainshocks of Mw 6–6.9 have no aftershock of Mw ≥ 4.8 (interface 44 %). The largest in-slab sequence is Tarapacá 2005 (Mw 7.8, 12 events of Mw ≥ 4.8 in a year).
- This agrees with astiz_1988 p. 103 (read): intermediate-depth earthquakes "tend to have far fewer aftershocks than shallow subduction events"; worldwide, about 48 % of those of M ≥ 6.5 had no aftershock reported within a week.
- The in-slab aftershocks since 1990 follow in-slab mainshocks; none follows an interface mainshock.
- Yearly counts of Mw ≥ 6 since 1964 are Poisson (variance over mean: intermediate 0.83, shallow 1.16). At Mw ≥ 5 since 1990 the ratio is 3.6, and declustering does not remove it. The cause is slow changes of the rate (25–35 per year in 1990–2004 and 2015–2024, 45–50 in 2005–2014), while the share of native Mw rose from 0.42 to 0.94: the catalogue, or real; not aftershocks.

**4. Foreshocks: none in excess.**
- Mainshocks of Mw ≥ 6 since 1997 with at least one Mw ≥ 4.6 within 50 km in the 30 days before: intermediate 9 of 58, against 9.4 by chance; shallow 2 of 19 against 2.9; interface 23 of 68 against 17.0; crustal 5 of 15 against 1.2.
- The rate before the intermediate mainshocks is the background (0.9–1.2 times; none in the last week). After them: 42 times the background in the first day, 5 in the first week, 1.1 over the rest of the year.
- Tarapacá 2005 and the Mw 7.3 of 2024 had no foreshock of Mw ≥ 4.6.

### What it means for the model
- **Time:** a time-independent Poisson model fits the in-slab better than any other family; an ETAS-type model would add nothing here.
- **Rates:** declustering hardly matters for the rates of the intermediate events (2 %).
- **Magnitudes:** GR from Mw 5 is supported by the modern record. The open part is the older record's larger number of Mw ≥ 7, already a stated limitation and a choice made twice (TRIED_AND_DROPPED #37 rates from 1905; #38 other fit floors). Nothing here overturns either.
- **Space:** smoothed small-event seismicity predicts where the large events occur in the north, where most in-slab hazard is. In the south the evidence for something else rests on four events.
- **Alternatives looked at:**
  - (a) **The in-slab pattern from all events, not declustered ones**, so rates and pattern come from one catalogue. Supported by point 3: the in-slab barely clusters, so declustering removes little real signal and is the cause of the north / south shift of the pattern (+10 / −12 % of the shallow rate; Pablo, 13 Dec: "Keep and state"). It reverses, for the in-slab only, the rule of 1 Dec ("no declustering for rates, yes for spatial field"). Size: inside the bound of the shift, about −2.5 % of the total at Huasco coast. Not in TRIED_AND_DROPPED (#67 is the window patterns).
  - (b) **A share of the large events spread uniformly along the slab.** Weak support (0.18 on all events since 1906, nothing since 1964), and the note records "no uniform mixture" (attributed to Pablo, 4 Dec). At most a tornado row.
  - (c) **The MFD from Mw 6, or the Mw ≥ 7 rate from 1906:** decided against twice (#37, #38); the modern record supports the decision.
  - (d) **A clustered (ETAS-type) model:** not warranted for the in-slab.

### Outputs (run ids, paths)
No run. Trial, not used: `trials/inslab_nature/` (`nature.py`, `more.py`, `south.py`, `run.sh`, `nature.png`, logs `run.out`, `more.out`, `south.out`, tables `A_*.csv`, `B_mfd_*.csv`, `C2_cross_class.csv`, `C3_mainshocks.csv`, `C4_dispersion.csv`, `D_stack.csv`, `D_foreshocks.csv`).

### Figures to look at
`trials/inslab_nature/nature.png`: A where the large events fall in the small-event pattern (north against south); B the MFD against the fits, Mw ≥ 7 from 1964 and from 1905; C aftershock productivity by class; D the stacked rate around mainshocks (foreshocks to the left of the dotted line).

### Defaults taken
- An event's class is its largest weight; in-slab events counted at weight ≥ 0.5 where a count by sub-class was needed.
- Aftershocks from the nearest-neighbour clusters of `stats-23`; productivity counts any class in the mainshock's cluster within one year.
- Foreshock window 50 km and 30 days; background per mainshock from the same disc outside ± 2 years.
- Large-event locations before 1964 taken as in the catalogue (the older ones poorer); historical events before 1906 left out of the north / south and mixture numbers.

### Questions for Pablo
1. **Build the in-slab pattern from all events (no declustering), so rate and pattern come from one catalogue?** The in-slab hardly clusters (2–4 % aftershocks since 1990), and the declustered pattern is what shifts the shallow rate north. Recommendation: yes, at the next quiet rebuild (item 37: a small change), with the declustered pattern kept as a tornado row; the rule of 1 Dec stays for the interface and the crust.

### Learnings (proposed lines)
- In-slab earthquakes are close to Poisson: few aftershocks, no foreshock excess; the interface is the clustered family.
- A b-value change across Mw 6 in a mixed catalogue can come from the magnitude types (converted below, native above); check it on the best-recorded period first.

### Left to do
- If Pablo says yes to question 1: the in-slab pattern option, a test, and the declustered pattern as a row, in the next rebuild.
- Pablo, 18 Dec, on question 1: "no, dont worry. Im exploring alternative models." No change.

## Trial: blind spots, non-stationary rates and uniform rate zones for the in-slab (18 Dec, asked in chat)

Pablo, 18 Dec: "did you do this pseudo-prospectively? E.g., an hypothesis is that they occur in blind spots -- which remain active afterwards. Is that the case? or still fully poisson/stationary"; then "investigate non-stationary approaches. Can try the URZs from New Zealand as well". Trial, not used: `trials/inslab_nature/` (`prospective.py`, `nonstat.py`, `zones.py`; logs `prospective.log`, `nonstat.log`, `zones.log`; figures `prospective.png`, `nonstat.png`). Read-only on `cat-41`, `stats-23`, `is-09`. Methods of the rate-variability and URZ parts after iturrieta_etal_2024a pp. 217–236 (read).

### Done
**The first test was retrospective.** Its small-event pattern used 1964–2026, including the events after each large one. Redone pseudo-prospectively for the 41 in-slab events of Mw ≥ 6.5 of 1974–2025, with the pattern from the small mainshocks before each:
- **Where they fall:** 0.66 nats per event above a uniform slab (5–95 %: 0.32 to 0.99). The small events, scored the same way, get 0.77 (0.65 to 0.88).
- **Before against after:** patterns from the small events after each large one do no better; the gain moves by +0.09 (−0.13 to 0.29) for large events and −0.06 for small ones.
- **Blind spots:** 4 of 41 large events had no in-slab event of Mw ≥ 5.1 within 50 km since 1964 (10 %; small mainshocks 2 %). Two of the four became active afterwards, one clearly (1990-10-10, Mw 6.5, 263 km deep: 0 before, 5 after, 3.0 expected).
- **Activity afterwards:** within 50 km, from one year after, own sequence left out: 1.04 times what a stationary rate gives (small mainshocks 0.97). 15 % of large events, against 9 % of small ones, are significantly more active afterwards.
- **Reading:** stationary within the noise. A weak excess of blind-spot events among the large ones, mostly deep (> 200 km) or south of 33° S.

**The next window given the last** (paper pp. 226–228; Mw ≥ 5.1 since 1964; 3 000 draws per N1):

| N1 | in-slab: mean N2 / N1, sd (Poisson about √2N1), negative-binomial α | declustered: α | interface: mean N2 / N1, median, α |
|---|---|---|---|
| 10 | 1.09, 6.1 (4.5), 0.19 | 0.11 | 1.62, 0.80, 1.00 |
| 80 | 1.06, 22.8 (12.6), 0.06 | 0.04 | 1.27, 0.79, 0.70 |
| 320 | 0.99, 78.7 (25.3), 0.06 | 0.05 | 1.29, 1.01, 0.36 |

- **In-slab:** first-order stationary (mean N2 = N1). Over-dispersed by 2–3 times in spread at large N1, and declustering does not remove it, so it is not aftershocks. At Mw ≥ 6 it is Poisson (α 0.05 or less).
- **Interface:** the non-stationary family, with its mean shifted above N1, as the paper finds for New Zealand and Japan (p. 227).

**Uniform rate zones (URZs) for the slab.**
- **The field.** The paper delineates URZs on a strain-rate field; the slab has none, so the field here is the Slab2 top depth (ours).
- **The binning.** Eq. 14 implemented as the paper words it gave one zone holding nearly every cell; the minimum-description-length step it cites (Fayyad and Irani 1993) is not read and not in the text. Used instead: 1-D K-means, which the paper reports gives similar partitions (p. 231). Zones of slab top 6–71, 71–168 and 168–349 km.
- **Smoothed seismicity (SSM: the model's kernel) against the depth URZs.** N1 consecutive in-slab events train both; the next 10 of Mw ≥ 5.5 in the region test them (gain per event, t-test, 100 draws):
  - whole slab: SSM better in 20–31 % of draws, URZ better in 0–2 %, from N1 = 25 to 400;
  - north of 33° S: SSM better 8 % at N1 = 25, rising to 44 % at N1 = 400; URZ better 0–4 %;
  - south of 33° S (low seismicity): indistinguishable in 89–99 % of draws.
- **Floor ensemble** (the larger of SSM and URZ in each cell, eq. 16) against SSM: worse in 9–46 % of draws, better in 0–3 %.
- **On the large events** (Mw ≥ 6.5 since 1974, models from the events before each), mean log of model over uniform: SSM 0.63 (0.30 to 0.98), URZ −0.18 (−0.33 to −0.04), floor 0.45. South of 33° S (5 events): SSM −0.65, URZ −0.21, floor −0.37.
- **Reading:** unlike New Zealand's crust, on the slab the smoothed seismicity is not beaten by zones even with few training events. In the south the two cannot be told apart, and the URZ does better for the five large southern events, a number too small to rest on.

**What the depth zones show instead: b changes with depth.** Weichert, Mw ≥ 5.1 since 1964:

| slab top | share of slab area | share of Mw 5.1–5.9 | share of Mw ≥ 6.5 (since 1964) | share of Mw ≥ 7 (since 1906) | b |
|---|---|---|---|---|---|
| 6–71 km | 0.36 | 0.28 | 0.39 | 0.39 | 1.14 ± 0.05 (488 events) |
| 71–168 km | 0.45 | 0.65 | 0.44 | 0.50 | 1.20 ± 0.04 (1 125) |
| 168–349 km | 0.19 | 0.07 | 0.17 | 0.11 | 0.91 ± 0.08 (144) |

- The deep slab has a lower b than the 71–168 km core, by 0.29, about 3.4 times the combined error.
- So a large event there is about twice as likely, per small event, as the core's line gives. This is why the depth URZs lose on the large events: the core holds most of the small ones.
- The model's intermediate sub-class (slab top > 50 km, b 1.18) mixes the core and the deep slab.
- **Not checked:** whether the magnitude types differ with depth (converted below Mw 6, native above), which could move b.

### What it means for the model
- **No evidence for a non-stationary in-slab model.** The rate is first-order stationary. The extra spread at Mw 5 is the catalogue's slow changes, not clustering, and it is gone at Mw ≥ 6. The large events do not prefer blind spots in a way the record can show.
- **If over-dispersion is wanted in the hazard,** the paper's negative binomial with α about 0.06 is the size for the in-slab; it is small next to the interface (0.4–1.0).
- **URZs do not improve on smoothed seismicity for the slab.**
- **The finding with a hazard consequence is the depth-dependent b:** a deep in-slab sub-class with its own fit would raise the large-event rate of the deep slab (inland north: Calama, Bolivia–Argentina) and lower it slightly in the core.

### Defaults taken
- Pseudo-prospective patterns per year (the events before 1 January of the target's year); targets 1974 to one year before the end of the catalogue.
- Blind-spot counts within 50 km, all events (not declustered), the event's own nearest-neighbour sequence left out, the first year after it left out; the stationary expectation from the slab's own counts in the same two windows.
- URZ rates with 0.001 events added to every zone (a zone without events would give zero probability).
- The 1-D K-means in place of eq. 14 (above); three zones, as the paper's NZ forecast uses three bins (p. 234).

### Questions for Pablo
1. **A deep in-slab sub-class (slab top deeper than about 170 km) with its own fit?** b 0.91 ± 0.08 against 1.20 ± 0.04 in the core, from Mw ≥ 5.1 since 1964. Recommendation: first a trial that checks the magnitude types by depth and measures the hazard at Calama and the inland sites; decide on its size.

### Learnings (proposed lines)
- Before calling large events "where the small ones are", score them on a pattern from the events before them only.
- The entropy binning of iturrieta_etal_2024a eq. 14, taken alone, keeps one zone; it needs the MDL step of its source.

### Left to do
- Question 1 above. The magnitude types by depth are not checked.
- Pablo, 18 Dec, on question 1: "It sounds a good thing to put in the hazard paper just to check out to confirm that this methodology that we're using makes sense". Read as: these checks (stationarity, clustering, blind spots, URZs, b by depth) go to the hazard paper as support for the in-slab method; no sub-class trial now.

## Check: are the large in-slab events interface events classed in-slab by error? (18 Dec, asked in chat)

Pablo, 18 Dec: "could the high events above 7 or above 6.5 ... be reviewed to determine whether they were actually intraslab and not interface earthquakes, that they were by error passed to the inslab?" Trial, not used: `trials/inslab_nature/review.py`, `review.log`, `review.csv` (every event of Mw ≥ 6.5 with an in-slab weight ≥ 0.2: 195 events). Read-only on `cat-41`.

### Done
- **Waveforms and ground motions are not in the project's data**, so they were not reviewed. What the catalogue holds for each event was: its depth with error and source, the Slab2 top at the epicentre, the depth below the top, the mechanism, and the class weights with how they were set.
- **The interface-likeness test (ours, a proxy of D-CLS-04):** a candidate lies within 20 km of a slab top of at most 60 km, the interface band of D-CLS-03 with some margin, and has no mechanism or one within 30° (Kagan) of a thrust on the Slab2 plane.

| period | events | with a mechanism | interface-like mechanism | candidates | their in-slab weight |
|---|---|---|---|---|---|
| before 1906 | 60 | 0 | 0 | 1 | 0.3 |
| 1906–1963 | 74 | 0 | 0 | 21 | 11.4 |
| 1964–1989 | 31 | 17 | 1 | 3 | 1.6 |
| 1990– | 30 | 29 | 3 | 2 | 1.1 |

- **From 1964 the large in-slab events hold up.** No event of Mw ≥ 7 since 1964 is a candidate. Of Mw ≥ 6.5 since 1964, 2.7 of 57.0 in-slab weight sits on candidates.
  - One recent case is worth a look: 2023-10-31, Mw 6.6 at 28.8° S, 42 km deep (CSN), 18 km below the slab top, with a GCMT reverse mechanism 23° from an interface thrust. It carries in-slab 0.74.
  - The others (2010-02-27 Mw 6.7, a Maule aftershock, interface 0.62; 1985-03-04 Mw 6.5; 1972, 1973) already share their weight with the interface.
- **The candidates are the old events of 1906–1963:** low-quality depths of 20–30 km from ISC-GEM, no mechanism.
  - Most were classed by the depth-split rule and already carry interface weights of 0.36–0.64, so a review could move only part of their weight.
  - Four are in-slab by the literature: 1918-05-20, 1936-07-13, Chillán 1939, 1949-04-20.
- **What a misclassification could explain of the excess.** Of the in-slab weight at Mw ≥ 7 since 1906 (45.4), 4.7 sits on candidates. Moving all of it to the interface would leave about 41, still about 2.4 times what the rate since 1990 gives for those 120 years (about 17).
  - Most of the old excess is in events below the band (slab top deeper than 60 km, or more than 20 km below the top), at 100 km and more.
  - Those cannot be interface events unless their depths are wrong by many tens of km. The excess is more likely the old magnitudes, or a real change; these data cannot separate the two.

### Defaults taken
- Interface thrust for the Kagan angle: Slab2 strike and dip at the epicentre, rake 90 (D-CLS-04 uses slip at 257°; the difference is under 15° on most of the margin).
- Band: within 20 km of a slab top of at most 60 km.

### Questions for Pablo
1. **Send the list of candidates to the co-authors for review?** 2023-10-31 and the 21 events of 1906–1963 in the band, in `review.csv` (column `candidate`). A review could move at most about 10 % of the old excess at Mw ≥ 7. Recommendation: yes, as a check for the paper, with 2023-10-31 first, since it has a modern mechanism and depth.
   - Pablo, 18 Dec: "No, I just wanted to ask if to an extreme way to validate whether a classification works is actually to see the events with the independent set of data". No list sent.

## Check: the classes against the ground motions (18 Dec, asked in chat)

Pablo, 18 Dec: "check it just with the ground motions, and then we could try with the source spectrum ... consider if we can do that the same on events after 1964 until 1990. Are there global catalogs that hold those waveforms, and the stress drop or corner frequency can be a thing?" Trial, not used: `trials/inslab_nature/gmcheck.py`, `gmcheck.log`, `gmcheck_events.csv`, `gmcheck.png`. Read-only on `gmm-07` (records of Bastías et al., matched to `cat-41`).

### Done
- **The test.** Every event of the interface and in-slab classes with at least 3 records (735 events, 1985–2024, Mw ≥ 5) is scored by the in-slab and the interface version of the same ground-motion model: Parker et al. 2020 South America, Abrahamson–Gülerce 2020 South America and Zhao et al. 2016. Two scores per event:
  - the log-likelihood ratio of its records (in-slab version minus interface version, summed over the six measures);
  - the spectral shape: the event's short-period terms (PGA, SA 0.1, 0.2 s) minus its long-period terms (SA 1.0, 2.0 s), under the interface version.
  - The ground motions "say" a class when all three models agree on the sign of the ratio.

| our class | events | ground motions say in-slab | say interface | models disagree |
|---|---|---|---|---|
| in-slab (weight ≥ 0.8) | 309 | 233 (75 %) | 11 (4 %) | 65 |
| interface (weight ≥ 0.8) | 380 | 68 (18 %) | 120 (32 %) | 192 |
| split weights | 46 | 12 | 12 | 22 |

- **Our in-slab events are confirmed.** Only 4 % are contradicted, none of Mw ≥ 6. Of the 10 in-slab events of Mw ≥ 6.5 with records, 8 are in-slab by all three models and 2 split between the models (2020-06-03 Mw 6.8, 2020-12-27 Mw 6.7); none is interface. The case flagged in the previous check, 2023-10-31 Mw 6.6, is in-slab by all three models.
- **The test cannot confirm interface events.** Only a third of ours are called interface, and Illapel 2015 (Mw 8.3), plainly an interface event, comes out "in-slab". The interface versions under-predict the short periods of many Chilean interface events, so "in-slab-like" ground motion is not proof of an in-slab event.
- **The spectral shape is mostly depth.** In-slab events have more short-period content (median shape +0.48, against +0.27 for interface events). But the shape rises with depth in both classes, and interface events at 35–50 km look like in-slab events at the same depth (`gmcheck.png`, right panel). At a given depth the two classes overlap, so these ground motions do not separate the classes independently of depth.
- **Not free of depth by construction either:** the models' inputs (Rrup, Ztor, hypocentral depth) come from the catalogue depth. The correlation between measures is not modelled in the ratio.
- **Coverage:** the records start in 1985. Events of 1964–1990 are not covered, except the last five years.

**What exists for 1964–1990 (web search, 18 Dec; pages seen only as search results, not read):**
- **Analog waveforms (WWSSN):**
  - the USGS has released digitized scans of WWSSN records for 1962–1978, about 5 % of the archive ([USGS](https://www.usgs.gov/data/world-wide-standardized-seismographic-network-film-chip-scans); [IRIS FilmChip](https://ds.iris.edu/ds/products/filmchip/));
  - the films for 1978–1990 sit as microfiche or microfilm at the BGS and the ERI Tokyo, with no public scan release confirmed ([legacy-seismic-data](https://legacy-seismic-data.github.io/organizations/wwssn); [Peterson, USGS OFR 2014-1218](https://pubs.usgs.gov/of/2014/1218/pdf/ofr2014-1218.pdf)).
  - Scans would have to be digitized; tools exist ([SKATE](https://www.researchgate.net/publication/326910432_SKATE_A_web-based_seismogram_digitization_tool)).
- **Source-parameter catalogues:** none found for the 1964–1990 events.
  - IRIS EQEnergy (radiated energy, Mw ≥ 6) covers about 1990–2019 and is listed as retired in June 2026 ([EarthScope](https://data.earthscope.org/app/products/portal/eqenergy)).
  - Allmann and Shearer 2009 give global stress drops for mb ≥ 5.5 from 1990 to 2007 ([JGR](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2008JB005821)).
  - One global set covers 111 intermediate-depth events (100–650 km, Mw 6.3–8.3; Persh, [ResearchGate](https://www.researchgate.net/scientific-contributions/Steven-E-Persh-2025502790)); its years are not checked.
- For Chile, leyton_2009_b (p. 37, abstract read) reports from waveform studies that intraslab events have larger corner frequencies and more radiated energy for a given moment than interface events (apparent stress about 90 against 30 bar). It names 1939 and 1950 among the events studied that way.

### Defaults taken
- Three models with both versions, those of the model's interface and in-slab sets where both exist; at least 3 records per event.
- "Ground motions say" only when the three models agree on the sign.

### Questions for Pablo
1. **The source-spectrum check, and how far back?** From 1990 the source parameters exist in published catalogues (energy, stress drop) and could be matched to our events quickly. For 1964–1990 it means digitizing WWSSN scans (1962–1978 available) for a chosen few events: weeks of work, not hours. Recommendation: the 1990+ check with the published catalogues now, as a second independent test of the classes; for 1964–1990 only a handful of the large events, and only if the paper needs it.

### Learnings (proposed lines)
- Ground motions confirm in-slab events but not interface ones: interface versions of the models under-predict the short periods of many Chilean interface events, so an "in-slab-like" spectrum is not proof.
- In these records the spectral shape follows depth in both classes; a ground-motion classifier free of depth is not available from them.
- Pablo, 18 Dec, on question 1: "yes, do the 1990+ source spectrum check". Done below.

## Check: the classes against the radiated energy, 1993–2026 (18 Dec, asked in chat)

Trial, not used: `trials/source_spectra/` (`fetch_lists.sh`, `fetch_plots.sh`, `chile_events.py`, `sheets.py`, `transcribed.csv`, `energy.py`, `energy.log`, `energy_events.csv`, `energy.png`; the downloaded files in `download/`).

### Done
- **The data.** EarthScope's EQEnergy product (Convers and Newman, radiated energy from teleseismic P waves; the method paper is not read) has no table to download: each event has only plots.
  - Downloaded from data.earthscope.org: the year lists (37 files, 0.8 MB) and the energy-growth plot of the 229 events in our box (15.5–56° S, 80–63° W; 21 MB). The first event is from 1993.
  - The plots print the energy magnitude Me and the rupture duration T_R. No OCR is installed, so the values were cropped into contact sheets and read by eye (`sheets/`, `transcribed.csv`). Every event matched one of `cat-41` (within 90 s and 100 km).
  - The one large outlier, 2020-09-11 (Me 6.82 against Mw 6.2), was rechecked: its printed energy (3.89e14 J) agrees with its Me.
  - Allmann and Shearer 2009 (stress drops) could not be reached (the publisher page refused, 403) and is not used.
- **The measures.** Me − Mw: radiated energy against moment, a proxy of apparent stress. Duration at a common moment: T_R / 10^(0.5 (Mw − 6)). Neither reads the event's depth or mechanism. Mw from the catalogue's moment tensor where it has one.

| our class (weight ≥ 0.8) | events | median depth | Me − Mw, median (10–90 %) | duration at Mw 6, s |
|---|---|---|---|---|
| interface | 99 | 27 km | −0.07 (−0.25 to +0.14) | 34 |
| in-slab | 81 | 118 km | +0.01 (−0.23 to +0.31) | 28 |
| deep focus (> 300 km) | 23 | 577 km | +0.08 | 13 |
| crustal | 13 | 15 km | 0.00 | 26 |

- **The in-slab events radiate more energy for their moment**, as leyton_2009_b (p. 37) reports for Chile: within 30–70 km, in-slab +0.20 against interface +0.05 (Mann–Whitney p 0.003).
- **Much of that difference goes with depth.** The interface's own Me − Mw rises with depth, by 0.0064 ± 0.0015 per km over 20–80 km. At matched depths the class term that remains is:
  - +0.17 ± 0.08 over 40–70 km (11 in-slab and 18 interface events);
  - +0.09 ± 0.06 over 20–80 km;
  - +0.18 ± 0.05 over all depths to 200 km (a single straight depth trend, which fits the interface poorly).
- **The duration does not separate the classes** (class term +0.07 ± 0.07 in log10). The plots' durations are noisy; three events show 190–213 s.
- **Single events cannot be classed this way:** the two classes overlap widely. 2023-10-31 (Mw 6.6, 42 km): Me − Mw +0.15, between the two medians of its depth band.
- **The large in-slab events since 1993** (31 of Mw ≥ 6.5) mostly radiate more than average (median +0.12); Tarapacá 2005 is +0.30.

### What it means
- The independent data agree with the classes as populations: in-slab events have more short-period ground motion and more radiated energy for their moment.
- Neither the ground motions nor the energy separate the classes at the same depth well enough to class single events. At the depths where both occur, depth explains most of the difference; the remaining class term is 1.5–2.2 standard errors.
- So this is a consistency check of the method, not proof of single events. It fits the paper as such: "independent source and ground-motion data are consistent with the classes".

### Defaults taken
- Values read from the plots by eye. No OCR was installed, and none was added: the rules ask for no installs.
- Class labels at weight ≥ 0.8; deep focus (deeper than 300 km) set apart.

### Questions for Pablo
None.

### Learnings (proposed lines)
- EarthScope's EQEnergy has no table to download; its values are printed on each event's plots under `archive/seismology/products/eqenergy/events/<year>/es-dp-eqe_eseid-<id>/`.
- The interface's Me − Mw and short-period motion both rise with depth; a class test must compare at the same depth.

### The same place, not the same depth (Pablo, 18 Dec: "for a given latlon, there is only one slab depth right?")
- **Yes.** At one epicentre the slab top has one depth, so the hypocentral depth there decides the type. Comparing the types "at the same depth" compares different places: interface events at the down-dip end with in-slab events under a shallower slab top. Trial, not used: `trials/source_spectra/energy2.py`, `energy2.log`.
- **At the same place (Slab2 top at the epicentre), in-slab events radiate more**, median Me − Mw:

  | slab top at the epicentre | in-slab | interface |
  |---|---|---|
  | 0–20 km | −0.04 (3 events, 7 km below the top) | −0.11 (19) |
  | 20–40 km | +0.26 (7, 25 km below) | −0.08 (62) |
  | 40–60 km | +0.31 (6, 14 km below) | +0.12 (17) |

- **The interface's own rise with depth is real:** it holds for the 90 events whose mechanism is a thrust on the slab plane (0.0057 per km; median −0.11 above 30 km, +0.05 deeper). It does not come from in-slab events classed as interface.
- **How much is the type, how much the depth.** If depth alone raised the energy at the interface's rate, it would explain about 0.14 of the 0.34 difference at a slab top of 20–40 km, and 0.08 of the 0.19 at 40–60 km. That leaves about 0.1–0.2 for the type. It rests on 13 in-slab events in the two bins.
- For paper C, show the check by slab position (slab top at the epicentre), not by absolute depth.

### One figure for the type check (Pablo, 18 Dec: "an elegant way to present the results")
Trial, not used: `trials/source_spectra/present.py`, `types_check.png` and `.pdf`, `present.log`. Both independent measures are drawn by place (the Slab2 top beneath the epicentre). In each place bin and type: the median (dot), its 90 % bootstrap interval (thick bar) and the interquartile range of the events (thin bar); the number of events along the bottom. The panels are split into "interface and in-slab" (slab top < 60 km) and "in-slab only".
- **a. Strong-motion records** (gmm-07, 1985–2024): the short- to long-period spectral ratio relative to an interface model.
  - At the same place in-slab events have ×1.6 the interface's ratio (×1.4–1.9, 90 %; pooled over the three shared bins, inverse-variance weights).
  - By bin: slab top 0–20 km ×2.3 against ×1.0; 20–40 km ×2.5 against ×1.4; 40–60 km ×2.2 against ×2.1.
- **b. Radiated energy** (EQEnergy, 1993–2026): at the same place in-slab Me − Mw is +0.19 above the interface (+0.13 to +0.26).
- **What it shows:** under the coast (slab top shallower than 40 km) the types separate clearly in both data sets. At the down-dip end of the interface (slab top 40–60 km) the interface events look like the in-slab events. The earlier check found those are thrusts on the slab plane, not misclassified events.
- **What it does not remove:** at the same place the in-slab events lie 14–25 km below the slab top, so they are deeper than the interface events beside them. Part of the difference may be depth itself.
- **Why depth alone does not explain the energy** (Pablo, 18 Dec: "for the energy, that information is not included ... we're separating correctly because of the depth"):
  - The energies do not come from our depths or our types.
  - Within the slab, Me − Mw does not rise with depth. It is highest just below the shallow slab (+0.26 and +0.31 with the slab top at 20–60 km) and falls to +0.04 and 0.00 under slab tops of 60–200 km.
  - So "deeper radiates more" cannot make the jump between the interface events and the in-slab events beneath them. The contrast follows the boundary the classifier draws.
  - Wording for the paper: "At the same place, events classified below the interface radiate more energy for their moment than those classified on it; within the slab the energy does not grow with depth, so the contrast follows the type rather than depth alone."
  - To check before writing: whether EQEnergy's propagation corrections use the catalogue depth (Convers and Newman 2011, not read).
- Colours: the house class colours (`psha9.common.plots`). The colour-vision check script of the plotting guide needs node, which is not installed, so it was not run; the blue and dark red also differ strongly in lightness.
- Caption draft: "Independent check of the earthquake types. Events are grouped by the depth of the slab top beneath their epicentre, so interface and in-slab events are compared at the same place. (a) Short- to long-period spectral ratio of each event's strong-motion records, relative to interface ground-motion models. (b) Energy magnitude minus moment magnitude from teleseismic P waves. Dots: medians; thick bars: 90 % intervals of the median; thin bars: interquartile range of the events; numbers: events."

### Left to do (Pablo, 18 Dec: "consolidate and we do that analysis once we have written the export of the data")
- **Port the type check into the code and rerun it on the exported catalog.**
  - Everything is consolidated in `trials/type_check/README.md`: what it shows, the order of the scripts, and what to change (inputs by run id, numeric EQEnergy values instead of values read off plots, whether EQEnergy's corrections use the catalog depth).
  - `trials/type_check/run_all.sh` reruns it from the files already downloaded.
- **Request for the orchestrator:** add this to PLAN or STATUS as a step after the catalog export, and to FIG_C for paper C's figure.

### Where these checks could go (my recommendation, 18 Dec, asked in chat; not decided)
- **Paper C (the catalog).** The ground-motion and radiated-energy checks of the types. Its introduction already says in-slab events radiate more energy and shake harder (`docs/manuscript/catalogue/main.tex`, ¶1). The checks show that the types assigned from depth and mechanism behave that way in data not used to assign them.
  - Main text: a short validation paragraph and one figure (spectral shape and Me − Mw against depth, coloured by type).
  - Supplement: the tables, the per-event lists and the method.
  - Before publishing: the energies come from values read off EQEnergy's plots; ask EarthScope or the authors for the numbers.
- **Paper A (hazard).** The in-slab rate-model checks: stationarity and dispersion, few aftershocks, no foreshock excess, no blind-spot pattern, URZ against smoothed seismicity, b by depth, and the review of the old large in-slab events behind the excess before 1990. Supplement, as support for the Poisson smoothed-seismicity model. b by depth goes to the main text only if it becomes a model change.
- **Figures for either paper are the FIG sessions' work** (`orchestration/FIG_C.md` for paper C).
