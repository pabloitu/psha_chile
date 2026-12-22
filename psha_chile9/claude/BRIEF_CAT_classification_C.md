# Brief for the catalogue session: the classification of paper C

Written 19 Dec 2026 from the design chat with Pablo. Not yet copied into `orchestration/CAT.md`: Pablo or the orchestrator does that.

## Brief
**Task.** Implement the mechanism step of `claude/METHOD_classification_C.md` as a trial, run its tests, and report. Nothing enters the pipeline in this brief.

**Read:** `claude/METHOD_classification_C.md` (all); `src/psha9/catalog/classify.py` (`nu`, `skew`, `by_depth`, `lift`, `classify`); `trials/method_review/REVIEW.md` and `review.py` (the literature test and the bootstrap); `trials/type_check/README.md`. The PDF `trials/classification_C/method_classification_C_final.pdf` explains the math if needed.

**Do, in this order. Stop after step 1 and after step 4 and report.**
1. **Count before any fit:** of the 110 literature events, how many have a mechanism inside the footprint. Write it in the report. Stop if it is below 30 and ask Pablo.
2. **Code, in `trials/classification_C/`** (trial, not used): the two angles, the densities, the weights (METHOD 4.3) and the fit (4.4). Tests for the silent errors: `psi` = 0 and `theta` inside the range for the reference mechanism and its conjugate plane; the weights add up to 1; with `pi` = 1 and no mechanism the weights equal `by_depth`; `g` integrates to the expected share over `psi` ≤ 45°.
3. **Fit** the four numbers on the newest classified build, without the literature events. Report them with bootstrap intervals, and the four assumption checks (METHOD 8).
4. **Tests 2, 3 and 4**, then **test 1 once**. Report the flags as METHOD 8 defines them. Do not retune anything after test 1.

**Do not:** change `classify.py`, the config or any run; make a catalogue run with the new weights; switch to another method on a test result: there is no fallback ladder; a much better simpler or earlier method is a flag for Pablo (METHOD 8).

**Report** (the usual headings), with: the count of step 1; the four numbers; the table of test 1 (four rows); the block table of test 2; the calibration tables of test 3; the two contrasts of test 4 on the new weights; the class totals at Mw ≥ 4.5, 5, 6, 7 against `cat-47`; the events of Mw ≥ 6.5 whose weight changes by more than 0.1; the three defaults of METHOD 4.6 as you took them.

**Questions for Pablo to expect:** any flag of METHOD 8; the three defaults of METHOD 4.6; whether the summed weights move a rate by more than 5 %.
