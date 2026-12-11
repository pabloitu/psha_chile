# REVIEW: the final repository (orchestrator, 11 Dec)

Pablo, 11 Dec: the final run goes "with the final repository (e.g., cleaning all code, make it reproducible, review all the code, fit the code to my coding style, and being sure that you didn't made up anything along the way --- those usually deserve a longer look)".

Five review sessions, each a **new** Claude Code session (not the session that wrote the code), one package group each; they can run at the same time because they edit different folders.

| session | code | runs it reproduces |
|---|---|---|
| REV_CAT | `src/psha9/data_processing/`, `src/psha9/catalog/` | `data-09`, `cat-26`, `cat-27` |
| REV_STATS | `src/psha9/stats/` | `stats-13` |
| REV_SRC | `src/psha9/interface/`, `src/psha9/inslab/` | `if-08`, `is-06` |
| REV_CR | `src/psha9/crustal/` (also: the OpenQuake read-back tolerance in `tests/test_crustal.py` to 1e-4, CR_05) | `cr-22` |
| REV_HAZ | `src/psha9/gmm/`, `src/psha9/hazard/`, `src/psha9/compare/`, `src/psha9/common/`, `sync.sh` | `gmm-04` (after GMM_03), a few jobs of `haz-08` |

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
