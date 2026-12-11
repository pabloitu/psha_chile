# REVIEW: the final repository (orchestrator, 11 Dec)

Pablo, 11 Dec: the final run goes "with the final repository (e.g., cleaning all code, make it reproducible, review all the code, fit the code to my coding style, and being sure that you didn't made up anything along the way --- those usually deserve a longer look)".

Five review sessions, each a **new** Claude Code session (not the session that wrote the code), one package group each; they can run at the same time because they edit different folders.

| session | code | runs it reproduces |
|---|---|---|
| REV_CAT | `src/psha9/data_processing/`, `src/psha9/catalog/` | `data-09`, `cat-26`, `cat-27` |
| REV_STATS | `src/psha9/stats/` | `stats-13` |
| REV_SRC | `src/psha9/interface/`, `src/psha9/inslab/` | `if-08`, `is-06` |
| REV_CR | `src/psha9/crustal/` (also: the OpenQuake read-back tolerance in `tests/test_crustal.py` to 1e-4, CR_05) | `cr-22` |
| REV_HAZ | `src/psha9/gmm/` (including the hand-typed Contreras & Boroschek 2015 coefficients in `gsims.py`, checked entry by entry against its Tables 1–4), `src/psha9/hazard/`, `src/psha9/compare/`, `src/psha9/common/`, `sync.sh` | `gmm-04` (after GMM_03), a few jobs of `haz-08` |

REV_HAZ starts after GMM_03 (it edits `src/psha9/gmm/` now). After the five reports: one brief for the pipeline script and the final run (overnight), from a tagged commit.

## Brief REVIEW_01 (11 Dec): review of one package group

**Your group** is the one named in your first message (the table above). Touch only its code, its tests (`tests/test_<stage>.py`) and its config (`config/<stage>.yaml`); anything outside goes under "Requests".

**Read first.** `CLAUDE.md`; `orchestration/DECISIONS.md` (the sections of your stage and the first two blocks); `docs/methods/<STAGE>.md`; `docs/REFERENCES.md`. Not the session files of other stages.

**1. Provenance: nothing made up.** Go through every function the pipeline calls (start from each module's `__main__` and the config) and list, in `docs/review/<group>_provenance.csv`, every number, coefficient, table, threshold, magnitude conversion, weight and rule that is not plain arithmetic:
- columns: file, line, what it is, value, source (a decision id `D-xx-nn`, a reference `key p. n`, a config key, or "none"), checked (yes / no / not possible);
- a reference is **checked** only if you open the PDF in `refs/` at that page and see the value or the equation (say "not possible" if there is no PDF); read every coefficient table and equation that a GSIM or a relation in your code types in by hand, not a sample;
- "none" and any mismatch are the main result: list them at the top of the report. Do not fix a number; a wrong or unsourced value is a question for Pablo with your recommendation.
- Also check that every rule of your stage's method note (its rules table) is in the code where the note says, and that the code holds no rule the note and DECISIONS do not have (dead options, leftovers of tried-and-dropped methods).

**2. Clean.** Remove code the pipeline does not call (functions, branches, options for dropped methods, ported psha_chile8 leftovers); if a trial still imports it, leave it and say so. Dropped methods stay described in `docs/methods/TRIED_AND_DROPPED.md`, not in code.

**3. Style** (CLAUDE.md "Code style", Pablo's rules): minimal inline comments, section comments only as `# text` with no separators; short variable names; few private helpers (inline the one-line ones); NumPy-style docstrings for the important functions only; nothing that reads like generated code (no defensive boilerplate, no restating comments, no over-general abstractions). Settings in `config/`, none hard-coded.

**4. Reproduce.** After 1–3, rerun your stage from the same upstream runs into a new run id (the next in sequence; `run.yaml` names the code as reviewed) and compare every output table and source file with the run in the table above: identical, or every difference listed with its size and cause. A difference that is not rounding stops the brief: report it, do not adjust code to make it match. Check figures: regenerate and say if any changed. Long runs in the background with a log (CLAUDE.md "Running").

**5. Tests.** Run your stage's tests; add one only where step 2 or 3 rewrote a routine whose error would be silent.

**Out of scope.** No change to the model (methods, weights, settings in `config/model.yaml`), no new features, no git commands. If the review finds something that should change the model, it is a question.

**Report** in your own file, `orchestration/REVIEW_<group>.md` (e.g. `REVIEW_CAT.md`; five sessions write at the same time, so not in this file), under `## Report REVIEW_01 <group>`, with the headings of `CLAUDE.md`; at the top of "Done": the count of provenance rows, how many checked against the page, how many "none", how many mismatches; lines removed and added; the reproduction verdict.

## Brief REVIEW_02 (11 Dec): methods without a reference, and hidden adjustments

**What Pablo means by "made up"** (11 Dec): "an unreferenced method (flag those I approved), or hidden calculation you made to please me". REVIEW_01 checked numbers; this brief checks **methods and adjustments**. Same group, same session. No rerun: this is reading code, configs, the method note, DECISIONS and your stage's session file (`orchestration/<STAGE>.md`, to see when and why a step came in).

**1. Every step is a method from a paper, or ours.** Walk your stage from its inputs to its outputs and write one row per step in `docs/review/<group>_methods.csv`: file and function; what it does, in one plain line; then one of:
- **published**: the paper key and page, and whether you opened that page (a method "as in X" where the code differs from X is not published: say how it differs);
- **ours, approved**: the decision id and Pablo's words from DECISIONS or the session file, quoted;
- **ours, not approved**: no decision, or a decision that is only a session's default. These are the main result.

**2. Hidden adjustments.** Search the code and configs for anything that moves a result toward an expected value without a stated rule. List every case, approved or not:
- factors, scalings, shifts, caps, floors, clips, minimum or maximum counts, "fix" or "correction" terms;
- branches for named events, years, regions or faults (`if` on a name, an id, a year, a box), and lookup tables of special cases;
- fallbacks that put a default value in silently when data are missing or a fit fails;
- values chosen after looking at a result (a hazard level, the CSN map, psha_chile8, a check figure): find in the session file when the value was set and what it was compared with;
- normalisations that force a total (rates, weights, moment) to a target, and where the target comes from;
- anything a trial computed and a config now holds as a fixed number.

For each: where; what it does; its size on the output (from the session file or your estimate, marked as such); who set it and why (the report or decision that introduced it); and whether Pablo approved it in his words.

**3. Report** under `## Report REVIEW_02 <group>` in your file `orchestration/REVIEW_<group>.md`, starting with three short lists: (a) ours, not approved; (b) ours, approved by Pablo without a reference (to state as our choice in the paper); (c) possible tuning to a result. Then the usual headings. No code changes; anything to change is a question for Pablo.

## Phase 2 (11 Dec): the review answered; what is left before the final run

Pablo's answers to REVIEW_01 and REVIEW_02 are in DECISIONS, block "After the code review (Pablo, 11 Dec)". Read it first: it says what is kept, what changes, and what goes to review.

**One rule for every brief below:** change code, configs and tests; do not rebuild the model's runs. The final run rebuilds everything, in one chain, from `data/raw/`. Measurements on existing runs (counts, dry tests) go in `trials/review2/<session>/`, read-only on `runs/`. No git commands. Report in your own file `orchestration/REVIEW_<group>.md` under `## Report REVIEW_03 <group>`, with the headings of `CLAUDE.md`.

### REVIEW_03 CAT (the REV_CAT session)
1. The pole longitude sign: done in the catalogue configs; nothing more here.
2. The 39 value rows of `overrides_A6.csv` (Mw, coordinates, depths, mechanism angles) and the class hints of Mw ≥ 7.5: re-read each against its source page; list any that differs. The five reference strings that are not keys of `REFERENCES.md`.
3. The equal split (`classify.py:classify`, events with no share left): count the events and the summed weight per class on `cat-27`, and say what the alternative would be. A flag column in the output.
4. The second pass of the matching: find in CAT.md and the archive which events Pablo checked by hand (he recalls Mw > 6, and down to 5.5 with the second window) and state it in `CATALOGUE.md`.
5. The reverse type: a switch for Frohlich's classical classes (frohlich_1992 p. 195: T plunge > 50°; strike-slip B > 60°; normal P > 60°; the rest "odd"), off in the model; measure on `cat-27` how many events and how much class weight change with it on (trial).
6. The psha_chile8 comparisons out of the pipeline (17g acceptance tables and figures); `data_processing/figs.py` reads no trial folder and picks the catalogue by the config, not by folder name.

### REVIEW_03 STATS (the REV_STATS session)
1. Pole signs in `config/stats.yaml` (−83.984, −85.752) and the typed Antarctic rate from them; check the rate on the trench of D-CLS-14.
2. `config/stats_hg.yaml`: 8.0 from 1570 (the method's own year).
3. An overlay `config/stats_band125.yaml` for the catalogue twin `cat-33` (as `stats_band20.yaml`), for the tornado row.
4. Constructions A, B, C and their likelihood-ratio test out of `geodetic.py` and `fits_geodetic.csv` (the figure scripts that call them: say which break).
5. The psha_chile8 comparisons out of the pipeline.
6. One output line per run: how many completeness windows took one estimate because the other failed.
7. The convergence: from Angermann et al. (1999)'s Euler vector (and Quiero et al. 2022), the trench-normal rate on our margin; compare with 6.6 cm/yr. Needs the PDFs (Pablo puts them in `refs/`); if missing, stop at a request. Kostrov (1974) cannot be had (Izv. Acad. Sci. USSR, Phys. Solid Earth 1, 23–40; no DOI). Check `mech.py` against the formula as later papers quote it: the average strain rate is the sum of the moment tensors, ε̇ij = 1 / (2 μ V T) Σk Mij(k) (Kostrov 1974, as quoted in "On the determination of a global strain rate model", Earth Planets Space, doi 10.1186/BF03352279, eq. 2); the "average shape tensor" is the mean of the normalised tensors (Papazachos & Kiratzi 1992). Say which one the code does (moment-weighted sum, dominated by the largest event, or mean of normalised tensors), and cite accordingly; add the reference used to `docs/REFERENCES.md` as "formula as quoted by".

### REVIEW_03 SRC (the REV_SRC session; after REVIEW_03 STATS)
1. The in-slab list ends at Mmax (`fits.taper_end` 0), as the interface; one routine for the (a, b) percentiles if STATS writes them for every unit.
2. The Antarctic coupling stays by the rule (0.072); nothing changes.
3. Interface and in-slab configs for the tornado rows `hg` (8.0 from 1570) and `cat_band125`.
4. Notes requests of REVIEW_01 and REVIEW_02 listed for METHODS_03 (do not edit the notes).

### REVIEW_03 CR (the REV_CR session)
1. Inversion top at the class Mmax (`mtop` from the arc row, 7.7), not 7.85.
2. Slip-row divisor 0.1 mm/yr (page_2014 eq. 1).
3. A tornado row: the inversion without the implied coupling, at ψ 0.6 / 0.8 / 1.0 on the class rates, as SHERIFS; it reports the coupling that would match the catalogue.
4. `class_mfd.csv` without the stale columns; `cat_band125` row config.
5. Magallanes–Fagnano: the traces of Maldonado et al. (2021) and of the CSN report against ours (the 114 km gap); a table.
6. Punta Arenas: which 19th-century event Pablo means, whether it is in the catalogue, its class, and why it does not reach the crustal rates (completeness, no fault source); what it would take to count it. A question for Pablo, no change.

### REVIEW_03 HAZ (the REV_HAZ session)
1. EDR, κ and MDE out of the ground-motion runs.
2. The tornado level with mixed bases: every option measured against one base.
3. The tornado rows of the next run: `hg` (new), `cat_band125` (new), the inversion without implied coupling (new), `db_Bmm` and the "GEM" set out. Do not edit `config/model.yaml` (REVIEW_MODEL does); say what it should hold.
4. Zero hazard with no source in range: say how the grid (`haz-09`) handled it and whether the final run needs anything.

### REVIEW_MODEL (a new session)
Read `config/model.yaml`, every `config/*.yaml` and the first three blocks of DECISIONS. (1) Every branch, weight, set and tornado row in the config against DECISIONS: a table, row by row; anything in one and not the other. (2) Follow the model end to end across the joins: what each stage reads from the one before (files, columns, run ids, units) and whether it reads the right thing: STATS → IF / IS / CR, the sources → `tree.json` and `tornado.json` → the OpenQuake logic trees of HAZ, the weights in rate space. A short script per join is fine (in `trials/review2/model/`). (3) Then edit `config/model.yaml`: the stale keys the reviews list, the "GEM" set out, the new rows of REVIEW_03 HAZ 3. Report: mismatches first.

### REVIEW_AUDIT (a new session)
Read line by line, not by search: `orchestration/IF.md`, `IS.md`, `CR.md`, `STATS.md`, `CAT.md`, `GMM.md`, `HAZ.md` and `orchestration/archive/`. List every value, rule or choice that was set after a result was seen (a hazard level, a figure, the CSN map, psha_chile8, a check), with: where in the file, what was seen, what was set, whether Pablo decided it in his words, and whether REVIEW_02 already lists it. The point is completeness, not judgement. Report: the new ones first.

### REVIEW_MOMENT (a new session)
The moment-constrained interface model (Q-102). Pablo: "La regla H al final la vamos a tener que reemplazar por lo que haga gem. No quiero inventar una regla para los geodes".
1. Read pagani_etal_2021 pp. 229–235 and the oq-mbtk functions GEM uses for the hybrid (`get_dt_gaussian` and the combination). oq-mbtk is cloned by Pablo under PyCharmProjects (look in `/data/PyCharmProjects/oq-mbtk` or `~/PycharmProjects/oq-mbtk`; read it there or import it with `PYTHONPATH`, do not install or download).
2. Dry test in `trials/review2/moment/`: GEM's hybrid on our margin (the GR fit of `stats-13`, a double-truncated Gaussian on Mchar from the area with Strasser 2010 interface, not Thingbaijam; its rate from μ A v χ at χ 0.8; the higher rate per bin; Mw 6.0 to Mchar + 0.5σ), against rule H of `if-08`: the lists side by side, the record checks, and the interface hazard at Huasco coast, Fray Jorge coast, La Serena, Antofagasta and Concepción (one OpenQuake job, more than ten sites).
3. The cap: Strasser Mw on area (9.29) against area on Mw inverted (9.67) against the fitted corner (9.48): what each gives, and which GEM's rule implies. The budget area as map area / cos(dip) (+ 4–6 %): what GEM uses.
4. A recommendation; no change to the model.

### Order
Now, in parallel: CAT, STATS, CR, HAZ (existing sessions), MODEL, AUDIT, MOMENT (new). After STATS: SRC. After all: METHODS_03 (the notes) and the final-run brief.
