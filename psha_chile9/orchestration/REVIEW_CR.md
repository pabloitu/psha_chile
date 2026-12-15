# REVIEW_CR: review of the crustal package (REV_CR, Brief REVIEW_01 of `orchestration/REVIEW.md`)

## Report REVIEW_01 REV_CR (11 Dec)

### Done

**Counts.** Provenance table `docs/review/REV_CR_provenance.csv`: 121 rows; 85 checked (35 of them on the page of the PDF, the rest against the text of DECISIONS or a named file), 3 with a source named and not opened, 33 not possible (no PDF or no source); 32 "none"; 1 mismatch. Code: 830 lines removed, 495 added (15 files; `nshm23.py` deleted). Tests: 29 of 29 pass, on `cr-22` and on `cr-23`.

**Reproduction verdict.** The reviewed code reproduces `cr-22` exactly wherever the run is deterministic, and within SHERIFS's own sampling elsewhere; no difference comes from the review.
- *Replay* (the reviewed code on the raw SHERIFS outputs of `cr-22`, `trials/review_cr/replay/`): every table equal, all 131 source files byte-identical, the nine inversion solutions bit for bit, `tornado.json` and `branches.json` equal.
- *Fresh run* `cr-23` (SHERIFS run again): 101 of 131 source files byte-identical (every background, every single-fault file, the sections); 30 differ, all through SHERIFS, which never applies its seed: the 15 SHERIFS fault files, the 9 inversion files (only their Magallanes–Fagnano part, which is SHERIFS in both methods; the Liquiñe–Ofqui part is bit for bit) and the 6 single-fault files at the coupling of the SHERIFS reference branch (0.465 against 0.469).
- *Size of the sampling difference:* N(≥ 6) of the Liquiñe–Ofqui on the nine SHERIFS tree branches −1.4 to +0.7 %, Fagnano −0.7 to +1.7 %, unspent slip within 0.7 points, no top magnitude moves, the total rate of a file within 0.4 % on the tree (1.4 % at most, the 10 km row). The rows move more: jump 10 km −4.2 % in N(≥ 6) (its five runs spread by 11 % in `cr-23`, 1 % in `cr-22`), jump 20 km −1.8 %, 20 km thickness −1.2 %. The fitted ψ of `coupling_fit.csv` moves by up to 7 % at the low end of its interval.
- *Differences from the cleaning, all intended:* no `Bmm` files, rows or columns (126 files, 27 tornado rows); the columns `rates` (`mf_branches.csv`, `mf_reference.csv`) and `L_other`, `sr_other`, `budget_mascsn` (`mf_*_faults.csv`) gone; `tree.json` without `fixed.multifault.cap`; the settings text inside `u3/*.npz`.
- *Parse check of `cr-23`:* 126 files, 511 218 sources, none missing, rates within 6.2 × 10⁻⁵, top magnitudes equal (the same 6.2 × 10⁻⁵ as `cr-22`).
- *Figures:* 21 (no `join_Bmm`). 10 identical pixel for pixel (the four patterns, `mfd_classes`, `kernel_loglik`, `grid_events`, `join_A`, `lofs_model_u3`, `mf_arc_u3`); 7 changed only by the dropped `Bmm` panel or the "CSN" label (`check_counts`, `check_moments`, `check_near_share`, `check_fault_share_map`, `count_test`, `lofs_join_leonard`, `join_B`); 4 by SHERIFS sampling, under 1 % of their pixels (`lofs_model`, `mf_arc_sherifs`, `mf_map`, `coupling`).

**The mismatch.**
1. `u3.py` `system`: the slip rows of a subsection slower than 0.1 mm/yr are divided by 1.0; UCERF3 divides them by 0.1 mm/yr (page_2014 p. 1182, eq. 1: v' = max(v, 0.1 mm/yr)). No effect in `cr-22`: the slowest budget of the inversion is 0.124 mm/yr on every branch (0.5 mm/yr × ψ × implied coupling = 0.5 × 0.249). It would act if the slip rates or the coupling fell by a fifth. Not changed (Question 4).

**Where the code differs from the paper it cites** (each seen on the page; none changed):
2. The three scaling laws are not the same law inside SHERIFS and in the inversion. SHERIFS (`lib/core/scalling_laws.py`, read): WC1994 by mechanism (all 70 faults of the region and the Fagnano sections are "strike-slip" by its rake rule, so 3.98 + 1.02 log A) **minus 0.13 on every single fault** and nothing off the linked scenarios; Le2010 is the mid-range of Leonard (2010), Mw = log A + 3.983 for strike-slip; magnitudes rounded to 0.1. The inversion and the single faults (`u3.area_mag`, `faults.leonard`): WC1994 3.98 + 1.02 log A with no 0.13; Leonard (2014) interplate as OpenQuake has it, Mw = log A + 3.99 (leonard_2014 pp. 2957–2958, Table 3: log M0 = 6.087 + 1.5 log A). So under "WC1994" a single trace is one 0.1 bin smaller in SHERIFS than in the inversion (a 100 km trace at 15 km: 7.1 against 7.2); under "Le2010" the two are 0.007 apart before rounding. `SHERIFS_setup.md` says the 0.13; `CRUSTAL.md` and DECISIONS do not (Question 2).
3. The inversion keeps a path only if its magnitude is at least one 0.1 bin above the magnitude of its largest single-trace part (`u3.sources`, ported from psha_chile8). Not in `CRUSTAL.md`, DECISIONS or UCERF3. It removes little: of the 79 352 paths at 15 km, 40 414 are distinct sets of subsections (a path walked both ways is one set); the rule takes out 147 of them with Leonard, 153 with Wells–Coppersmith, 74 with Hanks–Bakun (under 0.4 %); the cap at the last MFD row (Mw 7.8) then takes out 1 600, 4 353 and 15 563, which leaves the 38 667, 35 908 and 24 777 linked sources of the three laws (Question 3).
4. The single-fault shape `u2` (UCERF2 Type-B): the 0.67 / 0.12 / 2 σ are UCERF2's (ucerf2_2007 p. 41). Its GR part uses the class b (about 1.0–1.1) from Mw 6.0; UCERF2 has b 0.8 and 0.0 at 50 % each from Mw 6.5 (same page). Pablo decided both on 28 Nov ("6.0, regional b", `CR.md` question 16); it is not in DECISIONS or `CRUSTAL.md`. Single faults are tornado rows, and in the tree's files the faults outside the linked systems carry the mean of the six shapes.
5. Path rules (milner_2013 p. 2, Table T1: 60°, 60°, 560°, 180°, two subsections: all as in the code). Ours and not UCERF3's: the 15 km jump (5 km there) and the Coulomb filter (both said in the note); subsections of 5 km (about half the seismogenic thickness there, p. 1; 7 km in page_2014 p. 1182); azimuths of single subsections (of the midpoints of two there, p. 3, Fig. T1); no single-subsection connector (p. 5).
6. Annealing (page_2014 pp. 1187–1188; zero start, T = 1 / step, Metropolis acceptance: as in the code). Ours: the size of a step (100 × the water level × 10^(−3…1); UCERF3 uses 0.001 × (rand − 0.5) per year, Fig. 7), a run returns its last state (UCERF3 its best, p. 1188), a fixed 10⁸ steps (UCERF3 stops on run time). The module text cited pp. 1184–1186 for the annealing; those pages hold the water level and the MFD rows. Corrected in the text.
7. The implied-coupling option applied to the inversion (field_2014 p. 1149) is described there exactly as coded; the same page says UCERF3 itself gives it zero weight ("only the Do Nothing option is given nonzero weight"). Worth one sentence in the paper.
8. Kernel (helmstetter_2007 p. 3, eq. 1, exponent 1.5: as coded). Ours: the smallest bandwidth 5 km (0.5 km there), the kernel normalised over the cells within 500 km.

**The 32 "none"** (no decision id and no reference gives the value; all inherited or session defaults).
- In the files of the tree: the rupture scaling and aspect ratio of the background point sources (OpenQuake `WC1994`, aspect 1.0) and the aspect ratio 2.0 of the fault sources, in no decision and not in `CRUSTAL.md`; the shear modulus 3 × 10¹⁰ Pa (`CRUSTAL.md` cites D-CR-08, which does not give it); the pattern floor Mw 5.0; the split year 2010 and the candidate n of the kernel test; the kernel normalised within its cut; the SHERIFS increment `dsr` 0.005 mm/yr (the Example file has 0.0001), its `fit_quality` 10 and every SHERIFS setting we do not write (they are the Example file's: uniform spending, geometry resampling 3 / 10 / 15, 33 rupture weightings); the 10⁸ annealing steps and the step size; the path magnitude rule (3 above); the cutting of traces into round(L / 5 km) pieces; UTM zone 19 S for the Liquiñe–Ofqui; the catalogue end as the last event plus one day.
- In the single-fault rates (the tornado rows, and in the tree's files the faults outside the two linked systems, which carry the mean of the six shapes): the shape constants (tapered line to 0.5 above Mmax; `al2` in place of `yc` / `tap` on short magnitude ranges). In tornado rows only: `same_coupling` 0.015, which decides whether two single-fault coupling rows merge.
- In check tables and figures only: the box of `grid_outside.csv`, the distances of the event / city / near-fault checks, the bands and the 0.05 of the count test, the historical windows (7.0 from 1905, 7.5 from 1830), the effective ψ of the count test, the chi-square interval of the observed count, the straight line through the three ψ, the Earth radius, the two file formats (4 decimals for plane probabilities, 10 for rupture probabilities), the site of the one-site job.
- A leftover that is neither: in `class_mfd.csv` the column `total` still averages full and declustered rates at 0.5 / 0.5 and the `seg` columns average the three single-fault pads, both from branch sets no longer in the tree (D-CR-02, D-CR-11). Nothing reads the table. Left as it is so the table reproduces; to drop at the final run (Requests).

**Rules of the method note against the code.** The 40 rows of the rules table of `CRUSTAL.md` are all in the code where the note says (after the cleaning six pointers name keys that no longer exist, Requests). Rules in the code that the note and DECISIONS do not have: items 3 and 4 above, the point-source and fault aspect settings, `same_coupling`. Errors in the note found on the way: the pattern grid is 0.1°, not 0.05° (`data-09/crustal_grid.csv`, `smooth.cells`); Helmstetter et al. 2007, Frohlich 1992 and Leonard 2014 are called "no PDF" or "not in REFERENCES" but are in `refs/` with rows; the kernel calibration (flag 4 of the note) is confirmed: the test's own best is n = 3 in forearc, arc and backarc, and the floor n = 5 costs the arc 14 log-likelihood units (Question 1).

**Cleaned** (step 2; nothing of the model changed).
- Deleted `nshm23.py` (the NSHM23 filters; imported a module `harness` that does not exist, called by nothing; TRIED 73).
- `faults.py`: the MASCSN moment budget (`budget`, the FaultQuake aspect-ratio table, the `mm` switch, `fixed` / `Lsr`), the row dropped on 9 Dec (D-CR-07); the unused `mmax` and `split_system` options of `load`.
- `u3.py`: the options of dropped methods: target as a share of the fit (TRIED 82), whole-fault scenarios and the frozen file as path sets (TRIED 80), no moment fix (TRIED 89), the class cap (TRIED 83), the other faults outside the inversion (TRIED 84), the declustered target; `branch` always anneals. The frozen psha_chile8 paths are now read by the test that needs them.
- `build.py`: the switch for a run without the multi-fault system and the segmented system as a tree branch (TRIED 85), the other faults as separate sources, the declustered inversion; the two copies of the branch loop are one function (`mf_branch`), `seg_at_coupling` is `seg_files(scale=…)`.
- `smooth.py`: the Gaussian kernel. `common.py`: `class_mmax`, the second copy of the region fit. Config: the keys of all the above, `compare`, `procs`, and the history in the comments.
- Left because trials or tests still use it: `u3.solve` (exact solver; 4 trials, 2 tests), the `mask` / `smooth` arguments of `u3.system` and `oth` of `u3.target` (trials `u3_toy`, `moment_fix`, `anneal`; the run-14 test), `figs.old_events` (4 trials), the column `sr_used` (trials `bem_partition`, `slip_partition`), `main_sr` (the frozen-set test and the names of the rupture-set cache). Trials `moment_fix/fix.py` and `anneal/*.py` read config keys that are gone and will not run as they are.

**Style** (step 3). Port history out of the module texts; settings out of the code into `config/crustal.yaml` (grid cell, box of the outside check, Youngs–Coppersmith constants, `same_coupling`, SHERIFS `mmax_range` / `nb_sample`; the SHERIFS shear modulus and the Coulomb pair distance now follow `mu` and `sub_km`; the effective ψ of the count test follows the reference ψ); one-line helpers inlined (`cell_regions`, `nofaults`, `segcls`, `db_note`); the `__import__` call in `build.coupling` replaced by an import. Left: the long lines of `build.py` and `figs.py`, and the constants inside the annealing loop (changing compiled code risks the bit-for-bit reproduction).

**Tests** (step 5). 29 of 29 pass (231 s). The OpenQuake read-back tolerance is 1e-4 (CR_05). Two tests rewritten to carry what was removed from the package (the frozen paths, the whole-fault scenarios as paths); no new test.

### Outputs
- `runs/crustal/cr-23/` (11 Dec; reads `stats-13`, `cat-27`, `data-09`; `run.yaml` names the code as reviewed, working tree on commit 1e42ce6, not committed). Logs `runs/crustal/cr-23.log`, `cr-23_cat_nll.log`, `cr-23_cat_band20.log`, `cr-23_sherifs.log`, `cr-23_oqcheck.log`, `cr-23_figs.log`, `cr-23_tests.log`. `config/crustal.yaml` now names `cr-23`.
- `docs/review/REV_CR_provenance.csv` (written by `trials/review_cr/provenance.py`, which finds each line from the code, so it can be rerun).
- Code: `src/psha9/crustal/` (all modules), `tests/test_crustal.py`, `config/crustal.yaml`.
- `trials/review_cr/` (trial, not used): `replay.py` and `replay/` (the replay, 1.1 GB, can be deleted), `compare.py` with `compare_replay.txt` and `compare_cr-23.txt` (the full lists), `sampling.py`, `figs_compare.py`, `run_stage.py`, `small_numbers.py`.

### Figures to look at
- `runs/crustal/cr-23/figs/lofs_model.png` against `cr-22/figs/lofs_model.png`: the same picture, the SHERIFS lines moved by less than their width.
- `runs/crustal/cr-23/figs/count_test.png`, `check_counts.png`: two databases now (A and "CSN"), where `cr-22` had three.

### Decisions with Pablo (in his words)
- None on the model. (On the way of working: "You are asking an insane amount of prompts" — single plain commands from then on.)

### Defaults taken
- "Checked" in the table means seen on the PDF page for a reference, read in the text of DECISIONS for a decision id, or seen in the named file.
- The OpenQuake Leonard and Wells–Coppersmith classes were read in the installed package, SHERIFS in the copy inside `runs/crustal/cr-22/sherifs/`.
- `class_mfd.csv` left with its two stale columns (see above) so the table reproduces.
- The constants of the annealing loop left in the code.
- The provenance file is named after the session (`REV_CR_provenance.csv`).
- The reproduction in two parts: a replay on `cr-22`'s raw SHERIFS outputs (a trial folder, not a run) to test the code alone, then the fresh run `cr-23`. The SHERIFS sampling difference is reported, not treated as a stop: the replay shows it is not the code.
- `cr-23` is the run the config now names; `cr-22` stays the run of the hazard results (`haz-08` to `haz-12`). The state of the code is a line in `config/crustal.yaml` (`code:`), copied into `run.yaml`.
- The one-site OpenQuake job at Puerto Aysén was not run (not in the brief; the folder is prepared in `cr-23/oqcheck/`).

### Questions for Pablo
1. **Kernel n.** The split test prefers n = 3 in three of four classes; the floor of 5 decides (arc: 14 log-likelihood units worse). Recommendation: keep 5 for the final run, write it as a fixed choice and not as "calibrated", and add n = 3 as one tornado row so the effect is on the table.
2. **The three laws in SHERIFS and in the inversion** (item 2). Recommendation: no change; say in the method note that SHERIFS runs its own Leonard (2010) and Wells–Coppersmith (with its 0.13 on single faults) and the inversion the OpenQuake forms, a difference of one 0.1 bin on single traces under one of three laws.
3. **The path magnitude rule of the inversion** (item 3). Recommendation: keep it and write it in the note; it removes under 0.4 % of the paths.
4. **Slip rows below 0.1 mm/yr** (the mismatch). Recommendation: set the divisor to 0.1 as in page_2014 eq. 1 at the final run; the results of `cr-22` do not move.
5. **SHERIFS cannot be reproduced bit for bit** (it never applies its seed, `lib/file_writer/Source_Model.py` line 74): a fresh run moves the tree's SHERIFS branches by about 1 % in N(≥ 6) and one tornado row (jump 10 km) by 4 %. Recommendation: for the final run keep the raw SHERIFS outputs (`runs/crustal/<id>/sherifs/`) with the tagged commit, since a replay of them gives the same files byte for byte; do not patch SHERIFS. And say which run the paper's crustal numbers come from: `cr-22` (the hazard runs) or the final run.

### Requests for other sessions
- **Orchestrator / METHODS, `docs/methods/CRUSTAL.md`:** grid 0.1° (not 0.05°); "no PDF" off Helmstetter 2007 (`helmstetter_etal_2007.pdf`, pages of the preprint), Frohlich 1992, Leonard 2014; rows exist for page_2014, ucerf2_2007, wells_coppersmith_1994, hanks_bakun_2008, mendoza_2015, zaliapin_benzion_2013; items 2 to 8 above as one sentence each where the note says "UCERF3" or names a law; rules table pointers to update: row 12 (`u3.moment_fix`), 13 (`u3.solver`), 17 (`faults.py budget`), 34 (`others_inside`), 37 (`multifault.cap`, `u3.cap_fit`) are gone, the rules they name are now unconditional in `u3.branch` and `build.mf_branch`. `SHERIFS_setup.md` line 26 still says the on-fault share `BG_1` (it is 1 everywhere, D-CR-17) and does not list the Example-file settings we inherit.
- **Orchestrator, DECISIONS:** give an id to the values that are in the tree's files and in no decision: point-source scaling `WC1994` and aspect 1.0, fault aspect 2.0, shear modulus 3 × 10¹⁰ Pa, 0–30 km for the background, SHERIFS `dsr` 0.005, 10⁸ annealing steps.
- **Orchestrator, `config/model.yaml`** (not mine to edit): the tree sets `fault_pad` and `fshape` (`applies: seg`) and the reference keys `system`, `db`, `shape`, `pad`, `thickness` are no longer read by the crustal code.
- **Final-run brief:** drop `total` and the pad average from `class_mfd.csv`; decide Questions 1 and 4 before it.
- **REFERENCES / Pablo, missing papers:** Wells and Coppersmith (1994), Hanks and Bakun (2008) and Leonard (2010) are typed in by hand (ours or SHERIFS's) and have no PDF: the three laws of the tree could only be checked against the SHERIFS and OpenQuake code. Not opened: kagan_2002 (the tapered form was checked on helmstetter_2007 eq. 10), petersen_2024 and danciu_2021 (the join forms).
- **HAZ:** the next crustal run has no `db_Bmm` files (27 tornado rows).

### Learnings (proposed lines)
- A stage that runs an unseeded outside code cannot be reproduced bit for bit: keep its raw outputs and test code changes by replaying them.
- A page citation in a module text needs the PDF open: the annealing was cited three pages off.
- A helper script must not carry the name of a standard-library module (`numbers.py` in a trial folder broke every Python started there).

### Left to do
- Nothing for this brief. For the final-run brief: the one-site OpenQuake job on `cr-23` or its successor; Questions 1, 4 and 5.

## Report REVIEW_02 REV_CR (11 Dec): methods without a reference, and hidden adjustments

Tables: `docs/review/REV_CR_methods.csv` (41 steps: 7 published as coded, 22 ours and approved, 12 ours and not approved) and `docs/review/REV_CR_adjustments.csv` (35 cases, 19 without words of Pablo). Read: the code and configs, `CRUSTAL.md`, DECISIONS, `orchestration/CR.md`. No code changed.

**In one line.** I found no factor, shift or special case in the crustal code that `CR.md` does not record; nothing is hidden. What the record shows is that several choices were judged against the catalogue fit or the 1960 Aysén event, and that a number of small rules never reached Pablo.

### (a) Ours, not approved (no decision, or only a session default)
In the tree's files:
1. **Kernel n: the floor of 5.** The rule "first local maximum from n = 5" comes from psha_chile8 (CR_01, 26 Nov). The test's own best is n = 3 in forearc, arc and backarc; the floor decides. Effect on hazard not measured.
2. **The kernel as coded** is not Helmstetter et al.'s: bandwidth at least 5 km (0.5 km in helmstetter_2007 p. 3), cut at 500 km and normalised within it. D-CR-03 lists the values; no words of Pablo for it.
3. **No inversion source above Mw 7.8** (`u3.branch`, the last MFD row; the 7.85 is UCERF3's California value). It came in on 27 Nov (cr-12) to remove a spike at Mw 7.9–8.0 seen in a figure. D-CR-17 says "no class Mmax cap on linked ruptures", and SHERIFS with Hanks–Bakun reaches 8.0; the inversion cannot. It removes 1 600 to 15 563 of about 40 300 paths, by law.
4. **Point sources:** OpenQuake `WC1994`, aspect 1, 0–30 km (CR_01 default); fault aspect ratio 2; shear modulus 3 × 10¹⁰ Pa.
5. **Path rules where they are not UCERF3's:** 5 km subsections, azimuths of single subsections, the 45° test for left-lateral traces, no connector exception; the strict whole-trace rule is marked "Pablo, 16 Nov" but his words are not in `CR.md`.
6. **Magallanes–Fagnano scenarios:** every contiguous run of its seven sections, the 114 km and 16 km gaps crossed, no Coulomb filter (cr-05 default). Pablo approved the linking ("Fagnano gets multi-ruptures"), not the rule. Also: Fagnano by SHERIFS on the inversion branches (cr-06 default).
7. **SHERIFS inputs:** increment `dsr` 0.005 mm/yr (Example 0.0001), `fit_quality` 10, and every Example-file setting we do not write. Inside SHERIFS itself, its own 0.13 subtraction on Wells–Coppersmith single faults.
8. **Annealing details:** step size, last state instead of the best, 10⁸ steps (Pablo approved the annealed solve, not these).
9. **Small rules:** the path magnitude rule (under 0.4 % of paths); slow slip rows divided by 1.0 (no effect); a fault's class from the cell nearest its midpoint; arc north and offshore forearc as class minus region; the faults outside the linked systems at the mean of six shapes and 20 km; `al2` standing in for `yc` on 24 of 132 faults; the tapered single-fault shape with its corner at Mmax.
In tornado rows or checks only: `same_coupling` 0.015, the straight-line fit of ψ, the check windows.
Decision ids for which I found no words of Pablo in DECISIONS or `CR.md` (the archive may hold them): D-CR-03, D-CR-06 ("Pablo, 24 Nov"), D-CR-10, D-MF-01, D-IS-03 ("kept, Pablo 27 Nov"), the 20 km of D-CR-12, the single-fault coupling rows of D-CR-14.

### (b) Ours, approved by Pablo, without a reference (to state as our choice in the paper)
1. The seismicity model ends at Mw 6 wherever faults are mapped: "I think we should do seismicity until 6, and then only faults, to comply with ESHM20 model"; "EVERY REGION." The 6.0 is ours: ESHM20's own value was not read (`CR.md` recalls about 6.5, from memory).
2. Regions: "remember we gotta fit only LOFS seismicity (south of ~38S) for the multi faults ... forearc inland (its b val can be of the entire forearc)"; "Yes, as built".
3. Thickness 15 km for the linked system: "Yes, 15 km". ψ 0.6 / 0.8 / 1.0 on the class rates: "keep as branch set".
4. Jump 15 km with our own Coulomb filter: "ok keep it". All traces link, the 22 others inside: "Keep 48, all link"; "Yes please, I want those faults inside SHERIFS."
5. SHERIFS with no background of its own (R = 1): "What you recommend with R=1. Now, build the lofs model." Mean of five unseeded runs: "Average 5 runs".
6. Both methods at 0.5 / 0.5: "Both methods for the tree for now, but also want to check them in the tornado"; three laws: "Yes, three laws."; no class cap: "OK with DECISION 6 recommendations."; the multi-fault system alone: "Yes, multi-fault."
7. The inversion as built on 30 Nov ("Ok, go"): two subsections at least and the background keeping the 6.0 bin; all Mw ≥ 6.1 of the region on mapped faults (a stated limitation); linked ruptures on their own subsections; the implied coupling on every budget; the annealed mean. The coupling option is published (field_2014 p. 1149) but UCERF3 itself gives it zero weight.
8. The UCERF2 shape with a GR from 6.0 and the regional b: "Keep, as UCERF2"; "6.0, regional b".
9. Patagonia events off the Fagnano system have no source: "Limitation honestly."
10. Full-catalogue rates ("Fix at full"), equal weights ("Equal weights, exactly"), the CSN row with restored slip rates (9 Dec).

### (c) Possible tuning to a result (all in the record; approved unless said)
1. **The implied coupling** makes the inversion return the catalogue fit by construction (the faults release 0.25 of the slip rate; N(≥ 6.1) is the fit whatever ψ and law). It is half of the fault tree. `CR.md` itself calls the inversion "circular with the test". Approved ("Ok, go"), after Pablo asked "is it published/references or you made up it?".
2. **The Mw 7.8 top of the inversion** (a 3): set to remove a spike in a figure; not put to Pablo.
3. **The jump of 15 km** (UCERF3: 5 km): the record judges the sets by whether they reach the Mw 7.7 of 1960 (the 10 km set "drops the Mw 7.7 class", the Biasi–Wesnousky weights were not applied because that "removes the Mw 7.7 class entirely"). Approved ("ok keep it"; earlier: "It is not a problem we dont reach 7.7, but 7.5 or something like that").
4. **Thickness:** 20 km is labelled "calibrated on 1960"; 12 km was not run because "it would need f ≥ 1.35 to reach 7.7 at all". 15 km approved on depth evidence.
5. **R = 1 and the 22 inside SHERIFS:** each chosen on a figure against the fit (R = 1 lifts the system's N(≥ 6) by 1.6–1.7; the 22 inside lower the region from 2.40 to 1.79 of the fit). Approved; the second was Pablo's own idea.
6. **The single-fault system out of the tree:** dropped because it gives seven times the catalogue. Approved.
7. **The kernel floor n = 5** (a 1): overrides the test; from psha_chile8, reason not in the record.
8. **The single-fault rows at ψ 0.11 / 0.25 / 0.46:** fitted by design and labelled so; tornado only.
Not tuned: ψ itself (the catalogue would need 0.11 for single faults, 0.43–0.64 for SHERIFS; the set stayed 0.6–1.0), the slip rates, the weights.

### Done
- Walked the stage from inputs to files; one row per step and per adjustment in the two tables; sizes from `CR.md`, `CRUSTAL.md` and the tables of `cr-22` (`trials/review_cr/adjust_numbers.py`, read-only).
- Checked the floors and fallbacks on `cr-22`: the Mmax floor at 6.0 binds no fault of A or B; `yc` falls back to `al2` on 24 of 132 faults of A (22 of 160 of the CSN row), `tap` on none; no Liquiñe–Ofqui jump lacks a stiffness value; every crustal event has a magnitude error.
- Special cases by name, year or box in the crustal code and config: arc Mmax 7.7; Patagonia n 5; the splits at 38° S and 19.1° S; the five cut regions; the Magallanes–Fagnano system (joined, no filter, gaps crossed); the check windows (1905, 1830) and the split year 2010. No rule for a single event, and no lookup table of faults (the edits of the fault database are DATA's `CHANGES_faults.csv`).
- Corrected in the REVIEW_01 report above: the b of the UCERF2 shape was approved by Pablo (28 Nov), and the single-fault shapes are also in the tree's files for the faults outside the linked systems.

### Outputs
- `docs/review/REV_CR_methods.csv`, `docs/review/REV_CR_adjustments.csv` (written by `trials/review_cr/methods.py`).

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None.

### Defaults taken
- A step that follows a paper but differs from it is listed as ours, with the difference.
- A decision id with no words of Pablo in DECISIONS or `CR.md` is listed as not approved and named in (a); the archive of DECISIONS was not read.
- Other stages' session files were not read: where a brief of the orchestrator rests on HAZ_01 (the coupling rows), Pablo's words are marked "not in `CR.md`".

### Questions for Pablo
1. **The Mw 7.8 top of the inversion** (a 3 / c 2). Recommendation: keep it for the final run and say it plainly (the inversion has no rupture above the last row of its target), or let the rows run to the fit's last bin (7.9); both are small in rate. I would keep it and document it.
2. **The implied coupling** (c 1). No change recommended; the paper should say that this branch equals the seismicity fit by construction and that UCERF3 gave the option zero weight.
3. **Kernel n** is Question 1 of REVIEW_01.
4. **The Fagnano scenarios** (a 6): crossing a 114 km unmapped gap gives a 490 km system and Mw 7.8. Recommendation: keep (D-MF-01 already joins the trace), and state the gap in the paper.

### Requests for other sessions
- Orchestrator: record in DECISIONS, with Pablo's words where he gives them, the items of (a) that stay; add to D-CR-11 or D-CR-08 the UCERF2 shape decision of 28 Nov ("6.0, regional b"), which is only in `CR.md`.
- Orchestrator / METHODS: `CRUSTAL.md` says the cut is "as ESHM20" and the join "as US NSHM 2023"; neither report was read for it (`danciu_2021`, `petersen_2024`). Either someone reads them, or the note says "ours, of the same kind as".

### Learnings (proposed lines)
- "As in X" needs the page: three steps named after a paper (kernel, path rules, annealing) differ from it in ways only the PDF shows.
- A value that came from a figure (a spike removed, a class of magnitudes kept) should be written in DECISIONS with that reason, even when Pablo approved the result.

### Left to do
- Nothing for this brief.

## Report REVIEW_03 REV_CR (11 Dec): phase 2, the crustal items

Six items done. Code, config and tests changed; no run rebuilt. The changed code was tried in a dry replay (trial, not used): the whole crustal build on the raw SHERIFS outputs of `cr-23`, so everything that is not the inversion must come out as in `cr-23`. It does: 116 source files byte-identical, the 9 inversion files changed, 3 new files for the new rows, and the six single-fault files "at the coupling of the inversion" renamed for its new value. Tests: 31 pass (29 before, 2 new).

Four things found on the way that Pablo should see first:
1. **The inversion without the implied coupling does not behave like SHERIFS.** Its rate does not follow ψ: N(≥ 6) of the region's faults is 0.78 of the fit at ψ 0.6, 0.8 and 1.0 alike (0.73 with the implied coupling). The magnitude rows hold the solution at the catalogue and the slip that does not fit is simply left unspent (61 / 72 / 79 % of the traces' slip). The three rows will be nearly flat in the tornado (Question 1).
2. **"The 114 km gap" is 67 km.** The unmapped stretch of the Magallanes–Fagnano trace in database A is 67 km (between CL-056b and CL-056c). The 114 km and 16 km of CR_01 are, by my arithmetic, distances between sections that are not neighbours.
3. **Two parallel strands both carry the full GPS rate.** CL-056c and CL-056d run side by side (5–8 km apart, 38 km of overlap), each at 5.9 mm/yr; six other side strands were removed on 15 Nov for exactly that reason. The joined single-fault source doubles back 38 km between them (Question 3).
4. **1879 is in no part of the crustal model**, not even the pattern: D-MF-04 says "the Patagonia background takes it through the pattern", but at Mw 7.0 it is older than the pattern's table (7.0 from 1905). And the CSN report puts it on the Magallanes–Fagnano fault, not at Punta Arenas (Question 2).

### Done

**1. Inversion top at the class Mmax.** `mtop: 7.85` is out of `config/crustal.yaml`. `u3.branch` reads the Mmax of the region's fit (`C.unit_fit("lofs")["mmax_bin"]`, 7.7, the arc row of STATS, `fits.mmax_fixed`); the magnitude rows and the path cap end there, and an assert stops the run if any source lies above. `run.yaml` records it (`found.inversion_top`).

Measured (`trials/review2/cr/sizes.txt`, the replay):

| | `cr-23` (top 7.85) | after (top 7.7) |
|---|---|---|
| paths kept, Leonard / WC / HB | 38 667 / 35 908 / 24 777 | 34 410 / 31 587 / 20 119 |
| largest single-trace magnitude | 7.2 / 7.3 / 7.4 | same (no trace touched) |
| top magnitude of the branch | 7.8 | 7.7 |
| implied coupling (share of the database slip rate) | 0.249 | 0.238 |
| moment of the region's faults (N m / yr) | 6.07 × 10¹⁷ | 5.80 × 10¹⁷ (−4.4 %) |
| N(≥ 6) of the traces | 0.0363 / 0.0368 / 0.0353 | 0.0363 / 0.0367 / 0.0356 |
| N(≥ 7), region's faults over the fit | 0.995 | 0.983 |
| P(one Mw ≥ 7.7 since 1830) | 0.028 | 0.019 (the fit: 0.033; SHERIFS reference: 0.044) |
| total rate of an inversion file | | −0.02 to −0.08 % |

The single-fault row "at the coupling of the inversion" follows: c 0.25 → 0.24.

One consequence to know: the fit list of the region runs to 7.9 (Mmax + 0.2, `fits.taper_end`). Its bins 7.8 and 7.9 hold 6.9 × 10⁻⁵ events / yr (1.7 % of N(≥ 7)) and 6.8 % of the fit's moment above Mw 6. On the inversion paths nothing carries them now (before, only the 7.9 bin was left out). See Question 4.

**2. Slip-row divisor 0.1 mm/yr** (page_2014 eq. 1). New key `multifault.u3.sr_min: 0.1`; a slip row is divided by its rate, by 0.1 where the rate is lower. No subsection is that slow in any branch (slowest budget 0.12 mm/yr with the implied coupling, 0.30 without at ψ 0.6), so the change moves nothing; a test now holds the rule.

**3. Tornado rows: the inversion without the implied coupling.** `u3.branch(..., implied=False)`: the budget of every trace is ψ times its slip rate, as in SHERIFS; the coupling coefficient is still computed and reported, not applied. Three rows, `u3_free_psi060`, `u3_free_psi080`, `u3_free_psi100` (the key `tornado.u3_free` that REVIEW_MODEL put in `model.yaml`), each measured against the row `method_u3`; Leonard law, 15 km, jump 15 km with the filter; the background of the inversion paths. Files `cr_mf_A_u3_free_j15c_psi0XX_t15_Le2010.xml`.

What the replay gives (Leonard):

| | tied (tree) | free, ψ 0.6 | ψ 0.8 | ψ 1.0 | SHERIFS ψ 0.6 / 0.8 / 1.0 |
|---|---|---|---|---|---|
| N(≥ 6), 48 traces | 0.0363 | 0.0297 | 0.0258 | 0.0225 | 0.069 / 0.092 / 0.117 |
| N(≥ 6), 22 other faults | 0.0081 | 0.0164 | 0.0201 | 0.0233 | 0.012 / 0.016 / 0.019 |
| region's faults over the fit, Mw ≥ 6 | 0.73 | 0.78 | 0.78 | 0.78 | 1.38 / 1.84 / 2.33 |
| the same, Mw ≥ 7 | 0.98 | 1.06 | 1.05 | 1.04 | 1.39 / 1.86 / 2.36 |
| moment (10¹⁷ N m / yr) | 5.80 | 6.19 | 6.16 | 6.13 | 8.5 / 11.4 / 14.4 |
| slip left on the traces | 0.60–0.76 of ψ × rate | 0.61 | 0.72 | 0.79 | 0.40 |
| slip left on the 22 others | as the traces | 0.11 | 0.14 | 0.16 | 0.62 |
| effective coupling (share of the database rate spent) | 0.238 | 0.261 | 0.263 | 0.265 | 0.35 / 0.47 / 0.59 |
| total rate of the file against the tied file of the same ψ | | +0.8 % | +0.6 % | +0.5 % | |

- **The coupling that would match the catalogue:** 0.24 of the database slip rate (0.40 of ψ 0.6, 0.30 of ψ 0.8, 0.24 of ψ 1.0; column `coupling` of `mf_branches.csv`). The free solutions spend 0.26 (`coupling.csv`, column `c`).
- **Why it is flat:** the budget is 2.5 to 4 times the moment the catalogue asks for. The magnitude rows (weight 10) win, the slip rows cannot be met, and the surplus stays as unspent slip. What changes is who spends: the 22 small faults spend nearly all of theirs (they have few ruptures to share it), the traces less.
- `coupling_fit.csv` gives "the ψ at which N(≥ 6) meets the fit" by a line through three ψ. For the inversion (tied or free) there is no such ψ; those rows are now left empty instead of holding an extrapolation.
- The rows at ψ 0.6 and 1.0 also change ψ on every single fault outside the linked systems and on Fagnano (as the rows `psi060` / `psi100` do), so away from the Liquiñe–Ofqui they repeat those rows.

**4. `class_mfd.csv` and the ± 12.5 km band.** The column `total` (an average of full and declustered rates from a branch set that left the tree) is gone; the single-fault columns are at the reference pad (the row `segmented`), no longer an average over three pads. `catalogues.band125` added to `config/crustal.yaml` (`stats-19`, `cat-33`); it cannot be built until the final run makes `stats-19` (`crustal.build --cat band125`).

**5. Magallanes–Fagnano traces** (`trials/review2/cr/fagnano_traces.csv`, `fagnano_csn.csv`, `fagnano.png`).

- **Maldonado et al. (2021):** no trace to compare. Read: pp. 1–7. None of its 17 fault systems (Table 1, p. 6) is the Magallanes–Fagnano, and its maps stop at 50° S (Fig. 4, p. 7); the data file (`chaf_pangea_v1`, 958 strands) ends at 47.9° S, 573 km from our nearest section.
- **CSN report** (bravo_2026 pp. 75–77): the CSN took Maldonado's database as its base and added the Magallanes–Fagnano faults itself (it cites Aguilera-Cortés et al. 2024 and Sandoval & De Pascale 2020, neither held). Table 17 (p. 77): sinistral, WNW / 90°, length 100–150 km, width 8–12 km, 6–7 mm/yr, "Mw 7.4–7.8 every 1000 years". Ours: 5.9 mm/yr, 15 km thick in the tree, top 7.8, one Mw ≥ 7.5 per 1200–1400 years at ψ 0.6: the same order.
- **Ours** (database A): seven sections of the SARA release, 490 km mapped.

Our trace, west to east, against the others:

| piece | longitudes | km | in database A | SARA release | CSN faults within 10 km |
|---|---|---|---|---|---|
| CL-056b | −73.68 to −70.96 | 224 | mapped | the same strand | 726 and 721 along 90 % of it, 1 km away |
| **gap** | −70.96 to −69.93 | **67** | no trace | strands CL-056e, f, g, removed 15 Nov ("beside the main trace"); and 119 km of the Argentine trace AR-0056a that lie in Chile, cut at the border | covered: 721, 722 and 720 pass through it (all of it within 10 km, 68 % within 5 km) |
| CL-056c | −69.93 to −68.68 | 85 | mapped | the same | 720 "Deseado", 2 km away |
| CL-056d | −69.26 to −68.61 | 44 | mapped, **beside CL-056c** (5–8 km south, 38 km of overlap) | the same | 722, 6 km away |
| AR-0056a | −68.61 to −67.79 | 55 | mapped (Argentine part only) | 174 km in the release | 722, 1 km away |
| AR-0056b, d, g | −67.63 to −66.31 | 82 | mapped, gaps of 10, 3 and 5 km | the same | 722, 1–2 km away |

The CSN faults (MASCSN26 source file, whole traces; restricted, not published):

| id | name | km (in Chile) | mm/yr | Mmax | against ours |
|---|---|---|---|---|---|
| 726 | – | 79 | 6.5 | 7.1 | on CL-056b |
| 721 | – | 186 | 6.5 | 7.4 | on CL-056b, then on into our gap, to −70.22 |
| 722 | – | 311 (162) | 6.5 | 7.6 | from inside our gap to the Atlantic end, the southern strand |
| 720 | Deseado | 136 (93) | 6.5 | 7.3 | on CL-056c, on into Argentina |
| 727 | Bahía Indio | 68 | 1.0 | 7.0 | 33 km north of our trace; nothing in A |
| 728 | Río San Juan | 29 | 1.0 | 6.6 | 46 km north; nothing in A; the 1950 Mw 6.9 epicentre is 6 km from it; 37 km from Punta Arenas |

So the 67 km without a trace are not unmapped ground: the SARA release and the CSN both have traces there. The gap comes from two curation rules of database A (side strands out; each country's database inside its border). The CSN model also runs two strands side by side at the full rate (720 and 722).

**6. Punta Arenas: the 19th-century event.**
- **Which:** 2 February 1879, "Magallanes" (`cl18790202103000`). Read today: bravo_2026 p. 121: Ms between 7 and 7.5, intensity VII in Punta Arenas (after Lomnitz 2004); attributed to the Magallanes–Fagnano fault, its hypocentre "similar" to 1949, in western Tierra del Fuego, from few testimonies (after Martinic 1988). ammirati_2020 p. 1: felt VII in Punta Arenas and VIII in Ushuaia (after Cisternas and Vera 2008; the paper dates it 1 February). Not held: Martinic 1988, Cisternas and Vera 2008. Lomnitz 2004 not opened in this session.
- **In the catalogue (`cat-27`):** yes. Mw 7.0 ± 0.5 (Cabello), at 70.67° W, 53.00° S, 25 km from Punta Arenas and 115 km from our nearest fault section; depth 10 km assigned; crustal, Patagonia, weight 1.
- **Why it does not reach the rates:**
  1. The rate fit counts Mw 5.1–7.4 from 1976 and Mw ≥ 7.5 from 1905. An Mw 7.0 of 1879 is 97 years too early. Of Patagonia's Mw ≥ 6 events only the 1949 pair is counted (15 events in the fit).
  2. The pattern uses the margin table with the historical steps: 7.0 from 1905, 7.5 from 1830. Mw 7.0 in 1879 is outside, so the event is not in the pattern either. It would be at Mw ≥ 7.5.
  3. Above Mw 6 the Patagonia background is cut and only the Magallanes–Fagnano source carries rate (D-CR-13). Punta Arenas is 92 km from it. Near the catalogue's epicentre there is no source above Mw 6.
  4. The historical checks count Mw ≥ 7 from 1905 and Mw ≥ 7.5 from 1830: 1879 is in neither.
- **What it would take:** Question 2.

**Also (asked by REVIEW_MODEL, mismatch 5):** the build now stops if the options named in both `model.yaml` and `crustal.yaml` differ (ψ, scaling laws, jump rows, the 20 km row, database rows, single-fault pads). The two tests it reported failing pass.

### Outputs
- Code: `src/psha9/crustal/u3.py`, `build.py`, `figs.py`, `common.py` (a docstring); `config/crustal.yaml`; `tests/test_crustal.py` (31 tests, log `trials/review2/cr/tests.log`).
- No run. Trial, not used, in `trials/review2/cr/`: `sizes.py`, `sizes.txt`; `replay.py`, `replay/` (about 1 GB), `replay.log`, `compare.py`, `compare_replay.txt`; `magallanes.py`, `magallanes.txt`, `fagnano_traces.csv`, `fagnano_csn.csv`, `patagonia_events.csv`, `fagnano.png`; `job.py`.

### Figures to look at
- `trials/review2/cr/fagnano.png`: our seven sections (black), the bridges of the joined source (dashed), the SARA strands left out (grey), the CSN faults (orange), the Mw ≥ 6 events and Punta Arenas.
- `trials/review2/cr/replay/figs/coupling.png` against `runs/crustal/cr-23/figs/coupling.png`: the new green line (inversion without the implied coupling) lies flat on the red ones.
- `trials/review2/cr/replay/figs/lofs_model_u3.png` against `cr-23`'s: the model line now ends at 7.7; the dotted fit goes on to 7.9.

### Decisions with Pablo (in his words)
- None in this session. Applied from DECISIONS (11 Dec): "ponlo a 7.7 y está bien"; "Sí lo puedes cambiar" (the 0.1 mm/yr divisor); the inversion without the implied coupling "as a tornado row only"; the ± 12.5 km band "tiene que ir en el tornado".

### Defaults taken
- The top is read from the STATS fit of the region, not typed in the config.
- New config key `u3.sr_min` for the 0.1 mm/yr.
- The free inversion is three rows (one per ψ), as `model.yaml` has them, each against `method_u3`; Leonard law only; method name `u3_free` in tables and file names; it shares the sections file and the background of the inversion paths.
- `coupling_fit.csv`: the inversion rows left empty.
- `class_mfd.csv`: single-fault columns at the reference pad.
- Label of the row: "interface band at +/- 12.5 km (cat-33, stats-19)".
- Figures: `mf_arc` draws the two methods of the tree only; `coupling` gains one line for the free inversion.
- `run:` stays `cr-23` in the config (the tests read that run); the final-run brief sets the next id. The `code:` line names REVIEW_03.
- A saved inversion solution now records every inversion setting, the top and the coupling switch; `cr-23`'s solutions are refused by design.
- The asserts between `model.yaml` and `crustal.yaml` (above).
- Two tests added: the rows end at the top and slow rows divide by 0.1; the budget with and without the implied coupling.

### Questions for Pablo
1. **The free inversion is flat in ψ. Keep the rows as built?** Recommendation: yes. They show honestly that this inversion is set by the catalogue, whatever slip is offered, and they give the coupling (0.24–0.26). An inversion that spends ψ × slip rate "as SHERIFS" would need the magnitude rows taken out; that is another method, not this one.
2. **1879: on the Magallanes–Fagnano system, or at Punta Arenas?** Recommendation: treat it as an event of the system, as the CSN report does (VIII in Ushuaia against VII in Punta Arenas points the same way). Then the model already carries it: the system gives one Mw ≥ 7 per 110–250 years, and three have happened in 147 years (1879 and the 1949 pair). D-MF-04 would be reversed and the epicentre corrected through the overrides once Martinic (1988) or Cisternas and Vera (2008) is in `refs/`. If it stays at Punta Arenas, counting it needs a source there, and A has none: either the two CSN faults south-west of the city (Bahía Indio, Río San Juan; CSN only), or the Patagonia background kept above Mw 6 away from the system (a change to D-CR-13). A completeness step alone would change almost nothing, because the background is cut at Mw 6.
3. **CL-056c and CL-056d both at 5.9 mm/yr.** Recommendation: one of the two carries the rate and the other leaves database A, as the six side strands did (a single-entry correction by DATA; which strand is the main one is yours). Effect: the system's moment −9 %; the joined single-fault source no longer doubles back. The tree is touched only through that 9 %.
4. **Crustal class lists to Mmax, as the interface and now the in-slab?** (REVIEW_MODEL mismatch 8.) Recommendation: yes, `fits.taper_end: 0`. The tail then sits in the 7.7 bin and the inversion carries the whole regional fit, instead of leaving 1.7 % of N(≥ 7) to nobody. It touches the offshore forearc background and the rows `no_faults` and `fit_cut`; for the final-run brief.

### Requests for other sessions
- **Orchestrator, DECISIONS:** D-MF-04, second half ("the Patagonia background takes it through the pattern") does not hold in the runs; "the 114 km gap" (block of 11 Dec, and my REVIEW_02 a 6 and Question 4) is 67 km; D-CR-18 top 7.7 and the divisor.
- **METHODS_03 (`CRUSTAL.md`):** inversion top 7.7 and what it leaves out; the divisor; the three free rows and their result; the gap as 67 km with its two causes; Maldonado et al. (2021) has no Magallanes–Fagnano trace (p. 6, Table 1); the CSN added its own.
- **REV_HAZ:** the crustal rows of the next run are 30 besides the base row; new ids `u3_free_psi060`, `u3_free_psi080`, `u3_free_psi100` (against `method_u3`) and `cat_band125`. Expect the three free rows near zero.
- **Final-run brief:** `stats-19` before `crustal.build --cat band125`; the 12 inversions are solved again (about 2 minutes each); Questions 3 and 4 before it; the one-site OpenQuake job is still not run.
- **DATA / CAT:** Question 3 (database A), and the 1879 epicentre if Pablo decides for the fault.
- **Papers missing:** Martinic (1988), Cisternas and Vera (2008), Sandoval and De Pascale (2020), Aguilera-Cortés et al. (2024), Mendoza et al. (2015, the 5.9 mm/yr; no PDF).

### Learnings (proposed lines)
- A number quoted from an old report (the "114 km gap") should be measured again before it goes into DECISIONS.
- When a rule removes side strands of a fault zone, check the ones that stay for the same case.
- An inversion with magnitude rows cannot be used to test the slip budget: the rows decide.

### Left to do
- Nothing for this brief.

## REVIEW_03, follow-up (11 Dec): the decisions after phase 2, crustal

Task (Pablo, chat, after the DECISIONS block "After phase 2 of the review (Pablo, 11 Dec)"): lists end at Mmax; the three `u3_free` rows stay as built, with ids and labels for FIG and HAZ; `db_Bmm` out of the build's `tornado.json`; check the joined Fagnano source without CL-056d in a dry replay; 1879 without code change. No rebuild.

All applied and checked. One number in DECISIONS to correct: **CL-056c ends 16 km from AR-0056a, not "about 5 km"** (5 km was its distance to CL-056d; CL-056d was 7.6 km from AR-0056a). The choice of strand stands by its rule; the Fagnano scenarios use no jump distance, so nothing in the model depends on it. The bridged stretches of the system are now 67 km and 16 km.

### Done

**1. Class lists end at Mmax.** `fits.taper_end: 0.0` in `config/crustal.yaml`; no code change. In the dry replay (`replay2` against the replay of REVIEW_03):
- The lists end at 7.3 (forearc), 7.7 (arc, backarc) and 7.9 (Patagonia), two bins lower than before. N(≥ 5), N(≥ 6) and N(≥ 7) of every list are unchanged (the tail sits in the last bin); the moment of a list is 2.2–2.3 % lower. Total rate of every background file unchanged.
- The inversion now carries the whole regional fit: faults over the fit at Mw ≥ 7 is 1.000 (was 0.983), P(one Mw ≥ 7.7 since 1830) is 0.033, the fit's own value (was 0.019). Implied coupling 0.249 of the database slip rate (0.238 with the lists to 7.9); the single-fault row "at the coupling of the inversion" is back at c 0.25.

**2. The rows of the inversion without the implied coupling: as built.** No change. With the new lists: N(≥ 6) of the region's faults 0.78 of the fit at the three ψ, Mw ≥ 7 at 1.06–1.07, slip left on the traces 0.59 / 0.71 / 0.78, coupling spent 0.27–0.28 (implied 0.25).

For FIG and HAZ (`tornado.json` of the next crustal run; none of these ids is in `hazard/figs.py` `SHORT` yet):

| id | level in `tornado.json` | value | against | short label |
|---|---|---|---|---|
| `u3_free_psi060` | inversion without the implied coupling, psi | 0.6 | `method_u3` | ψ 0.6 |
| `u3_free_psi080` | same | 0.8 | `method_u3` | ψ 0.8 |
| `u3_free_psi100` | same | 1.0 | `method_u3` | ψ 1.0 |

- One level, three rows. Proposed name of the level in a figure: "inversion, slip budget ψ × rate"; its base at 0 (the row `method_u3`): "tied to the catalogue".
- Each row is one branch of three files: `cr_bg_full_nn_taper_mfA_u3_m61.xml`, `cr_mf_A_u3_free_j15c_psi0XX_t15_Le2010.xml` (XX = 60, 80, 100), `cr_sections_A_t15_u3.xml`.
- Not branches of the tree: never bold.
- The other new id, `cat_band125`, already has its label in `hazard/figs.py`.

**3. `db_Bmm`.** Already out of the build since REVIEW_01: no "Bmm" is left in `src/psha9/crustal/`, the tests or the configs; `cr-23`'s `tornado.json` and both replays have no such row or file (`cr-22` has `db_Bmm`). The CSN row is `db_B` alone, from `tornado.db: [B]`. Nothing to change.

**4. Database A without CL-056d.** REV_CAT edited the database in place at 21:05 (137 faults, same file name); the dry replay started after it and read the edited file. The joined single-fault source of the system:

| | with CL-056d (to 11 Dec) | now |
|---|---|---|
| members | 7 | 6: CL-056b, CL-056c, AR-0056a, b, d, g |
| mapped length | 489.6 km | 446.1 km |
| trace of the source, bridges included | 620 km | 547 km |
| steps back along strike | one, 37 km | **none** |
| straight bridges over 15 km | 67 km, and 38 km backwards | 67 km (CL-056b to CL-056c), 16 km (CL-056c to AR-0056a) |
| Mmax (Leonard, 20 km) | 8.0 | 7.9 |
| moment rate (N m / yr) | 1.39 × 10¹⁸ | 1.26 × 10¹⁸ (−8.9 %) |
| N(≥ 6) of the single source | 0.0554 | 0.0571 (+3 %: the lower Mmax puts the moment in more, smaller events) |

In the tree (Fagnano by SHERIFS, six sections, 15 contiguous scenarios instead of 21):
- N(≥ 6) −9 to −12 % over the nine branches (reference 0.0634 → 0.0564), N(≥ 7) −9 to −13 %, tops unchanged (7.8 / 7.9 / 8.2), slip left 0.04–0.12 (was 0.04–0.10).
- Patagonia faults, mean of the tree: N(≥ 6) 0.103 → 0.092 (4.9 times the fit's bin, was 5.4), N(≥ 7) 0.0089 → 0.0080.
- The 20 km row goes the other way (+6.5 % in N(≥ 6), top 8.0 → 7.9): the same Mmax effect, within what one bin of Mmax does.
- Total rate per file: multi-fault files down by up to 2.8 % (the 20 km row +1.2 %), single-fault files of database A +0.2 %.

**5. 1879.** No code change. Nothing in the crustal code names the event; it enters through the catalogue once its epicentre is corrected.

**Tests:** 31 pass on the edited database and the new list end (`trials/review2/cr/tests.log`).

### Outputs
- `config/crustal.yaml`: `fits.taper_end: 0.0`; the `code:` line.
- No run. Trial, not used, in `trials/review2/cr/`: `replay2.py`, `replay2/` (about 1 GB), `replay2.log`, `compare_replay2.txt` (in it "cr-23" and "replay" head the tables of `replay` and `replay2`), `followup.py`, `followup.txt`. `replay/` (REVIEW_03) is kept as the base of the comparison; both can be deleted after the final run.

### Figures to look at
- None new. `trials/review2/cr/fagnano.png` still shows CL-056d (the second black strand south of CL-056c): that is the strand now out.

### Decisions with Pablo (in his words)
- None in this session. Applied from DECISIONS, block "After phase 2 of the review (Pablo, 11 Dec)": "The rest yes."

### Defaults taken
- `taper_end` stays as a key at 0.0 (the code is unchanged), with the date of the change in its comment.
- The level text of the three rows is left as built; a shorter name is only proposed above.
- The dry replay reused `cr-23`'s SHERIFS outputs for the Liquiñe–Ofqui, ran SHERIFS again for the Fagnano (one section less) and solved the 12 inversions again (their target changed).

### Questions for Pablo
- None.

### Requests for other sessions
- **Orchestrator, DECISIONS (block "After phase 2", Fagnano line):** "ends about 5 km from AR-0056a (inside the 15 km jump)" → 16 km; the bridged stretches are 67 km and 16 km. D-MF-01: 446 km mapped, six sections; D-MF-03: Mmax 7.9 on the single source.
- **REV_HAZ, FIG:** the ids and labels above.
- **FIG:** `fagnano.png` is a trial figure of mine; if it is wanted in the supplement it should be redrawn from the edited database.
- **METHODS_03 (`CRUSTAL.md`):** lists end at Mmax (and the inversion then carries the whole fit, implied coupling 0.25); 137 faults in A, still 132 sources (the system is one source); the Fagnano numbers after the final run.
- **Final-run brief:** as in REVIEW_03 (`stats-19` before `--cat band125`; the one-site OpenQuake job).

### Learnings (proposed lines)
- When two sessions work on the same input in parallel, a dry test should print the state of the input it read (here the replay happened to start two minutes after the database was edited).

### Left to do
- Nothing for this brief.

## Report METHODS_03 (12 Dec): the crustal notes

Notes only; no code, config, data, test or run touched.

### Done
- **`docs/methods/CRUSTAL.md`: rewritten.** Same format as METHODS_02, with three things added: the flags moved to the top, a section "Chosen after a result" (22 lines), and an origin tag on every rule. A new section on the Magallanes–Fagnano system holds the 67 km stretch and its two causes, the CL-056d choice with the argument against it, 1879 as an event of the system, and that Maldonado et al. (2021) has no trace of it.
- **`docs/methods/SHERIFS_setup.md`: updated.** The on-fault share is 1 (it still said `BG_1`); the input also holds the 22 other faults and the Fagnano system; a new section on what SHERIFS does its own way (its two law forms, its moment constant 9.1 against our 9.05, the seed it never applies) and one on the settings inherited from its Example file.
- **`docs/methods/TRIED_AND_DROPPED.md`: six entries added**, 94a to 94f (letters, so that no number collides with the other sessions writing the file now): the two dropped targets of the inversion and its declustered target (REVIEW_AUDIT, section D); the CSN moment row; the inversion top at 7.85; the lists to Mmax + 0.2; CL-056d. Index rows added. The third crustal item of section D, the sharing rule that changed after its first trial, is already entry 92.

**Rules per origin** (73 rows in the table of `CRUSTAL.md`):

| origin | rows |
|---|---|
| published (key and page) | 13 (10 read by the crustal review; 3 not: Frohlich 1992 read by CAT, Mendoza et al. 2015 no PDF, the OpenQuake file form) |
| ours, approved by Pablo | 46 (8 of them named in DECISIONS without his words: the classes, arc Mmax 7.7, the 1976 tables, the pattern events, the fault properties, the 20 km, the single-fault coupling rows, μ) |
| ours, not approved | 14 |

The 14 not approved: class minus region for the two rest regions; the kernel's 5 km smallest bandwidth and its normalisation; the point-source settings; the rule for the nodal planes; fault Mmin 6.0 and a fault's class from its midpoint; the tapered single-fault shape; where the path rules leave UCERF3; the SHERIFS inputs; Fagnano by SHERIFS on the inversion branches; the annealing details; the other faults at the mean of six shapes; the fit-minus-faults join as the check; the 1949 doublet in the Patagonia fit; the check windows and tolerances.

**Flags found** (note, code and DECISIONS disagree; all nine are at the top of the note):
1. D-CR-03 words n as calibrated; it is the fixed 5.
2. D-CR-17 "no class Mmax cap" holds for SHERIFS only; the inversion ends at 7.7 and D-CR-18 does not name the top.
3. D-CR-07 still says 138 faults (137).
4. D-CR-13: the offshore forearc keeps its fit minus three coastal faults (0.168 against 0.173 per year at Mw ≥ 6).
5. D-CR-13 and D-MF-01 still list 1879 as "away from the system"; D-MF-04 says it is of the system.
6. The block "After phase 2": CL-056c is 16 km from AR-0056a, not "about 5 km".
7. D-CR-16 "no run checks Mw ≥ 7.5": every run writes that check.
8. D-CR-14, D-CR-11, D-CR-05 and D-CR-19 carry old run ids and numbers.
9. The length rule in the history of D-CR-12 has no code.

**Numbers.** From `cr-23` with its id; 18 places marked `[final]`, most with the value of the dry replay beside them. A few are still `cr-22`'s where I did not read them again on `cr-23` (the Mw 7.7 test, the join shares, two row effects); they say so.

**Points of the brief, where they are:** inversion top 7.7, the divisor, the three free rows and their flat result (section "The UCERF3-form inversion"); lists end at Mmax (first section); the gap, CL-056d, 1879, Maldonado (the Magallanes–Fagnano section); SHERIFS 9.1 against 9.05 (SHERIFS section and `SHERIFS_setup.md`); AUDIT A 9 and A 10 (items 13 and 15 of "Chosen after a result"); how the CSN row's slip rates were restored (the databases section, item 17).

### Outputs
- `docs/methods/CRUSTAL.md`, `docs/methods/SHERIFS_setup.md`, `docs/methods/TRIED_AND_DROPPED.md` (entries 94a–94f and their index rows).
- Trial, not used: `trials/review2/cr/audit_cr.txt`, `audit_cr_short.txt` (the crustal rows of the audit table, read-only listings).

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None in this session.

### Defaults taken
- A rule that follows a paper but leaves it in places is split in two rows: the published part, and our part.
- "Approved" includes the lines of the two blocks of 11 Dec that give no quote ("a modelling choice", "documented", "left as published", "Rigidity 30 GPa (convention)"); they are tagged with those words.
- A decision that names Pablo without his words is tagged "ours, approved (no quote)", and counted apart above.
- The audit table has 153 crustal rows; I read the 39 of the first report in full and the rest as a short listing (id, what, seen, set). Section 2 of the note holds the ones where a result came first and the choice is in the model.
- New entries of `TRIED_AND_DROPPED.md` take letters after 94.
- The dry-replay values are given in brackets as "replay", never as numbers of the model.

### Questions for Pablo
- None. For the second step (your review of the note): the 14 rules not approved are the list to go through.

### Requests for other sessions
- **Orchestrator, DECISIONS:** flags 1 to 9 above.
- **Orchestrator, second pass after FINAL_01:** the 18 `[final]` marks of `CRUSTAL.md`; the numbers still read on `cr-22`.
- **REFERENCES:** PDFs still missing for Wells and Coppersmith (1994), Hanks and Bakun (2008), Leonard (2010), Mendoza et al. (2015), Martinic (1988), Cisternas and Vera (2008).

### Learnings (proposed lines)
- A note that tags the origin of every rule shows at once what was never put to Pablo: 14 of 73 here, none of them large.

### Left to do
- The second pass on the `[final]` numbers when the final run reports.

## Seismogenic thickness (13 Dec): a check of the proposal by fault group

Task (Pablo, chat, 13 Dec): thickness by fault group, single and linked alike: arc 15 km, forearc 30 km but not below the slab top, backarc 20 km. A check only: no model change, no rebuild. Trial, not used: `trials/review2/cr/thickness.py`.

**In one line.** The proposal can be built as one rule per class. In the tree it moves two groups: the forearc faults (N(≥ 6) +16 %, N(≥ 7) doubled) and the ten arc faults outside the Liquiñe–Ofqui region (−8 %). The Liquiñe–Ofqui region, Fagnano and the backarc do not move.

### What is done now
- Every single-fault source: 20 km (`faults.thickness`).
- In the files of the tree: the members of the two linked systems 15 km (the 48 Liquiñe–Ofqui traces, the 22 other faults of its region, the Fagnano sections); every other fault 20 km.
- The width is thickness / sin(dip), so the dip already gives the width.

### The proposal, per group
ψ 0.8, mean of the six shapes; "now" is what the files of the tree hold.

| group | faults | now (km) | proposed (km) | width | moment rate | Mmax | N(≥ 6) |
|---|---|---|---|---|---|---|---|
| Liquiñe–Ofqui traces | 48 | 15 | 15 | same | same | same | same |
| other faults of its region | 22 | 15 | 15 | same | same | same | same |
| arc, outside that region | 10 | 20 | 15 | −25 % | −25 % | −0.1 to −0.2 | 0.0154 → 0.0141 (−8 %) |
| forearc | 35 | 20 | 24 to 30 | +20 to +50 % | +49 % | +0.1 to +0.2 (one fault unchanged) | 0.0589 → 0.0683 (+16 %) |
| backarc | 16 | 20 | 20 | same | same | same | same |
| Magallanes–Fagnano | 1 system | 15 linked, 20 single | 15 for both (Pablo, 13 Dec) | single source −25 % | single source −25 % | single source 7.9 → 7.8 | single source 0.0571 → 0.0484 (−15 %); the tree unchanged |

The table per fault is `trials/review2/cr/thickness_faults.csv` (132 sources: group, slab top under the trace, thickness now and proposed, width, moment rate, Mmax, N(≥ 6), for the tree's files and for the single-fault rows).

- **Arc, 15 km.** San Ramón (dip 47.5°): width 27.1 → 20.4 km, Mmax 6.9 → 6.7. The others are Toquepala, Callaqui and seven traces of Antiñir–Copahue (widths 15–21 km at dips of 90–45°).
- **Forearc, 30 km under the cap.** The slab top (Slab2, the shallowest value under the trace) is above 30 km under four faults only: Santa María 24 km, Caleta Herradura 25, Mejillones north 27, Mejillones 28. No forearc fault gets thinner than now. Under the central Chile coast faults Slab2 gives 30–37 km (Pichilemu 32, Topocalma 30–31, Quintay 31, Laguna Verde 33, Valparaíso 35), so the cap does not act there.
- **Largest forearc sources at 30 km:** the Atacama trace of 256 km Mmax 7.7 → 7.9; Lanalhue 7.4 → 7.6; Sama–Calientes 7.3 → 7.5. The forearc class Mmax of the background is 7.3.
- **Backarc, 20 km, the 16 faults:** Pismanta–Las Flores, El Tigre (two), La Cantera, Las Tapias–Villicum, Las Chacras (two), Zonda, Niquizanga, Maradona–Acequión, Rinconada, Los Berros, Cerro Salinas, Cerro La Cal (30.2–32.5° S; reverse or oblique, one strike-slip trace of El Tigre), and two normal traces of Antiñir–Copahue at 37.5° S.
- **Single-fault rows** (tornado only): the 68 faults of the Liquiñe–Ofqui region also go 20 → 15 km: N(≥ 6) 0.418 → 0.379 (−9 %), still 6.6 times the regional fit.

### The regions against the fits and the record
Faults alone (they carry everything above Mw 6 where the seismicity model is cut). "Expected" and "observed" are events of Mw ≥ 6 inside the crustal table (since 1976).

| region | fit N(≥ 6) | faults now | faults proposed | expected now → proposed | observed | N(≥ 7) now → proposed |
|---|---|---|---|---|---|---|
| inland forearc (32 faults) | 0.138 | 0.054 (0.39 of the fit) | 0.063 (0.46) | 2.8 → 3.2 | 3.3 | 0.0016 → 0.0033 |
| offshore forearc (3 faults; keeps its fit) | 0.173 | 0.0045 | 0.0052 | 8.8 → 8.8 | 10.5 | – |
| arc north of 38° S (10 faults) | 0.070 | 0.0154 (0.22) | 0.0141 (0.20) | 0.78 → 0.72 | 3.9 | 0.0003 → 0.0001 |
| Liquiñe–Ofqui region | 0.057 | unchanged (SHERIFS, inversion) | unchanged | – | 3.8 | – |
| backarc (16 faults) | 0.210 | 0.069 (0.33) | same | 3.6 | 10.9 | same |
| Patagonia | 0.019 | unchanged | unchanged | – | 1.4 | – |

- **The forearc check:** with 30 km the inland forearc faults expect 3.2 events of Mw ≥ 6 since 1976 against 3.3 observed (2.8 now). The model moves toward the record, not away. At ψ 0.6 / 1.0: 0.047 / 0.079 per year (0.041 / 0.068 now). Mw ≥ 7 since 1905: 0.40 expected against 0.45 observed (0.20 now).
- **The arc north** was already short of its record (the known limitation of the cut); 15 km makes it slightly shorter.

### References for the depths
- **Liquiñe–Ofqui.** Read (text of the pages): Pérez-Estay et al. (2020, Tectonics; `refs/perez-estay_2020.pdf`) at 44° S: 81 events at 0.7–12.5 km (p. 13 of 27); the brittle–ductile transition "at a depth of ~10–12 km, according to the depth of seismicity" (p. 17); events of the 2007 Aysén sequence "within the upper 10 km" (p. 5, citing Agurto et al. 2012, Legrand et al. 2011, Mora et al. 2010). Lange et al. (2008; lange_2008): 75 events shallower than 25 km (p. 14); near Hornopirén a cluster at 5–8 km, "a minimum depth extent of ~8 km" (p. 19); hypocentres under the fault shallower than 10 km (p. 21). **None of the two gives 12–15 km: they give 10–12 km.** 15 km is ours, a round upper value (Pablo, 27 Nov: "Yes, 15 km"). The CSN's table has a "width" of 5–12 km for the Liquiñe–Ofqui and 8–12 km for Magallanes (bravo_2026 p. 77, read; the report does not say how the width is measured).
- **Forearc.** Farías et al. (2011): not read, no PDF. Bishop et al.: not read, no PDF (I do not know which paper is meant). So the two statements of the proposal (Pichilemu down to the interplate contact; the contact at 15–20 km under the central Chile coast) are not checked. Slab2 (hayes_2018, held) puts the slab top at 32–40 km under the Pichilemu trace.
- **Backarc.** Nothing read.

### Done
- The trial: slab top under every trace from the Slab2 depth grid; width, moment rate, Mmax (Leonard) and the six shapes per fault at the present and the proposed thickness, with the model's own functions; region totals against the fits and the counts. SHERIFS and the inversion were not run: at 15 km nothing in them changes.
- The two Liquiñe–Ofqui papers held were searched for depth statements and those pages read.

### Outputs
- Trial, not used, in `trials/review2/cr/`: `thickness.py`, `thickness_faults.csv`, `thickness_regions.csv`, `thickness.txt`, `thickness.png`, `thickness_look.txt` (the page extracts).

### Figures to look at
- `trials/review2/cr/thickness.png`. Left: thickness per fault along the margin, now (open) and proposed (filled), with the slab top under the forearc traces. Right: single-fault N(≥ 6) per region, now and proposed, against the fit and the record.

### Decisions with Pablo (in his words)
Asked one at a time in chat on 13 Dec; Pablo picked an option each time (the option's text is quoted, he added no words).
1. The slab top of the forearc cap: "Slab2". The cap acts on four faults (Santa María 24 km, Caleta Herradura 25, Mejillones north 27, Mejillones 28); the central Chile coastal faults get 30 km.
2. Liquiñe–Ofqui: "Keep 15 km". The two papers read (10–12 km) are cited as showing it is an upper value; the 20 km row stays; no 12 km row.
3. Magallanes–Fagnano: "15 km, as linked" for the single joined source too.
4. Low-dip faults: "Leave it, state it". No cap on the width; the note names La Cantera, Cerro Salinas and Bajo Molle.

With these the proposal stands as checked: arc 15 km, forearc 30 km under the Slab2 top, backarc 20 km, Fagnano 15 km, single and linked alike. It is not built: a model change for after the final run.

### Defaults taken
- "Under the fault" is the shallowest slab top under the trace, not under the plane's down-dip end.
- The slab cap is rounded down to the whole kilometre.
- The group is the fault's class (the cell nearest its midpoint), so San Ramón, Toquepala and Antiñir–Copahue's western traces are arc; two Antiñir–Copahue traces fall in the backarc.
- In the trial's tables Magallanes–Fagnano is left as now (the proposal did not name it); its single source at 15 km was decided afterwards and its numbers above come from the same trial (the 15 km column).
- N(≥ 6) is the mean of the six shapes at ψ 0.8, as in the files of the tree for faults outside the linked systems.

### Questions for Pablo
None open. The four below were answered in chat on 13 Dec, each with the recommendation (see "Decisions with Pablo"); kept as they were asked.
1. **Which surface is "the slab top"?** Slab2 has it at 30–37 km under the central Chile coastal faults, so the cap acts on four faults only (Mejillones peninsula and Santa María). If the contact is at 15–20 km under that coast, those faults would be far thinner than 30 km and the forearc would go down, not up. Recommendation: Slab2 (the model's own surface, one rule), and put Farías et al. (2011) and the Bishop paper in `refs/` so the two statements can be checked.
2. **Liquiñe–Ofqui: 15 km against the 10–12 km of the papers read.** Recommendation: keep 15 km (your decision of 27 Nov), cite Pérez-Estay et al. (2020) and Lange et al. (2008) as the evidence that it is an upper value, keep the 20 km row. A 12 km row would need SHERIFS and the inversion run again.
3. **Magallanes–Fagnano.** Recommendation: 15 km for the single source too (it is 20 now), so that single and linked are alike; Mmax of the single source then drops by about 0.1.
4. **Low dips.** With thickness / sin(dip) a fault dipping 20° is 58 km wide: La Cantera and Cerro Salinas (backarc, 22 and 33 km long) already are, and Bajo Molle (31°, 8 km long) becomes so at 30 km. Recommendation: leave it, and say it; a cap of the width at the length would be a new rule and needs a reference.

### Requests for other sessions
- **Orchestrator, DECISIONS (D-CR-12) and a brief for after the final run:** thickness by class, single and linked alike (Pablo, 13 Dec): arc 15 km, forearc 30 km but not below the Slab2 top under the trace, backarc 20 km, Magallanes–Fagnano 15 km. To build: `faults.thickness` becomes one value per class plus the slab cap (code, config, tests, the notes). What moves: the forearc fault files (N(≥ 6) +16 %), the ten arc faults outside the Liquiñe–Ofqui region (−8 %), and every single-fault row; the Liquiñe–Ofqui region, the Fagnano system in the tree and the backarc do not.
- **REFERENCES:** Farías et al. (2011, Tectonics, 10.1029/2011TC002888) and the Bishop paper: PDFs needed. `refs/perez-estay_2020.pdf` has no row in `REFERENCES.md` that I found.

### Learnings (proposed lines)
- A cap by the slab top is only as good as the slab surface: say which one, and where it acts.

### Left to do
- Nothing for this check.

## Thickness and Mesamávida (13 Dec)

Task (Pablo, chat, 13 Dec; DECISIONS block "The rules not yet approved, from METHODS_03"): (1) is the Mesamávida fault in the CSN's database, and if so its entry for database A; (2) the thickness rule in code, config and tests. No rebuild.

**In two lines.** The CSN does not hold the Mesamávida fault, so by your rule ("Si la incluyó, debemos ponerla también") nothing is added and no database file was prepared. The thickness rule is in the code, the config and the tests (32 pass); the build has not been run end to end with it.

### Done

**1. Mesamávida fault.**

| database | holds it? | nearest fault to its trace |
|---|---|---|
| A (the model, 137 faults) | no | Antiñir–Copahue, 64 km |
| SARA release (437) | no | Antiñir–Copahue, 64 km |
| B, the CSN (166 rows; restricted) | no, by name or by place | Antiñir–Copahue 64 km; the nearest CSN fault is Pelluhue, 78 km |
| the CSN's published source file (130 faults) | no | Pelluhue 78 km, Carranza 86 km, El Yolki 92 km |
| CHAF, Maldonado et al. (2021) | **yes**, three strands | – |

- Searched by name in every field and by distance (nothing within 15 km of the CHAF strands in A, SARA, B or the CSN's file).
- **CHAF's entry:** system WATF, three strands of 12.3, 8.9 and 5.8 km (26.0 km in all, 35.91–36.13° S, 71.48–71.55° W), reverse, dipping east. One strand is "observed" with activity "Probable" (Holocene; "Marked scarp with frontal colluvial wedge"; "Has generated at least two events not yet dated."; reference "Sepulveda (2019)"); the other two are "inferred", "Possible". CHAF gives no dip angle, rake or slip rate.
- **The paper** (Vega-Ruiz et al. 2025): **not read**. `refs/vega-ruiz_2025.pdf` is not there, and I did not download it. So no dip, slip rate or length from the paper, and no entry.
- **Why the CSN lacks it,** as far as I can see: the CSN took the CHAF faults classed "proved" or "probable" (bravo_2026 p. 75, read); one Mesamávida strand is "Probable", so by that rule it could be there, and it is not. I do not know why.
- **What it would be as a source** (for scale only; values of the faults added from CHAF, D-CR-08: dip 72°, 0.5 mm/yr; reverse; arc, 15 km; the three strands as one fault of 26 km): Mmax 6.6, moment rate 4.9 × 10¹⁵ N m per year at ψ 0.8 (3.7 to 6.2 at ψ 0.6 to 1.0), N(≥ 6) 0.0014 per year (0.0011 to 0.0018). That is a tenth of what the ten arc faults north of 38° S carry together (0.0141). The abstract of the paper speaks of magnitudes up to about 7.1 (search result, not read); with these values the source stops at 6.6.

**2. The thickness rule, built.**
- `config/crustal.yaml`: `faults.thickness` is now one value per class, `{forearc: 30, arc: 15, backarc: 20, patagonia: 15}`, and `faults.slab` names the Slab2 depth grid, the classes under the cap (forearc) and the spacing of the points checked along a trace (2 km).
- `faults.py`: `thickness(s)` gives every source its thickness: the value of its class; for the forearc not below the shallowest Slab2 node under its trace, in whole kilometres. `load` uses it for the width, the moment rate and Mmax. The table of sources has the columns `z` and `mmax` (was `mmax20`).
- `build.py`: every single-fault source is written to its own depth; the linked systems run at the thickness of their class, and the build stops if `multifault.thickness` (15 km) is not the arc's and Patagonia's value; `tree.json` records the four values and the capped class. `figs.py`, `join.py`: the places that named the 20 km.
- **Low-dip widths, stated** (config comment and the docstring of `thickness`): the width is thickness / sin(dip), not capped. 41 of the 132 sources are wider than long. The large cases: La Cantera and Cerro Salinas (dip 20°, 58 km wide, 22 and 33 km long), Bajo Molle (31°, 58 km wide, 8 km long); 14 are short vertical faults of the arc (10–15 km long, 15 km wide).
- **What the rule gives** (database A as it is, ψ-weighted mean of the six shapes; `trials/review2/cr/thickness_rule.txt`): the same as the trial of this morning.

| class | sources | thickness (km) | N(≥ 6) as single faults |
|---|---|---|---|
| forearc | 35 | 24 to 30 | 0.0683 (0.0589 at 20 km) |
| arc | 80 | 15 | 0.410 |
| backarc | 16 | 20 | 0.0695 |
| Magallanes–Fagnano | 1 | 15 | 0.0484, Mmax 7.8 (0.0571 and 7.9 at 20 km) |

  Capped by the slab: Santa María 24 km, Caleta Herradura 25, Mejillones north 27, Mejillones 28.
- **Tests:** 32 pass (31 before). New: thickness by class, the cap equal to the slab top under each forearc trace, the linked systems at their class value, and width and moment rate following the dip on the lowest-dip fault.

### Outputs
- Code: `src/psha9/crustal/faults.py`, `build.py`, `figs.py`, `join.py`; `config/crustal.yaml`; `tests/test_crustal.py`. No run.
- No database file prepared (nothing to add).
- Trial, not used, in `trials/review2/cr/`: `mesamavida.txt`, `thickness_rule.txt`, `job.py` (the patch that made the code changes, kept as the record), `tests.log`.

### Figures to look at
- None new. `trials/review2/cr/thickness.png` (this morning) is what the rule does.

### Decisions with Pablo (in his words)
- None in this session. Applied: "Si la incluyó, debemos ponerla también" (it is not included); the thickness lines of the block, "Sí, a las 4".

### Defaults taken
- "Under the trace" is checked on points every 2 km (the trial used the trace's own points); the four capped values came out the same.
- File names: single-fault files carry `tcls` where they had `t20` (`cr_seg_A_psi080_tcls_al1_fpad00.xml`); in `branches.json` their `thickness` is "class"; the branch labels of `fault_rates_*.npz` lose the `_z20`.
- `multifault.thickness: [15.0]` and its 20 km row are left as they are; an assert ties the 15 to the class values.
- For the Mesamávida numbers I joined the three CHAF strands into one fault; the longest strand alone (12 km) gives Mmax 6.3 and N(≥ 6) 0.0011.

### Questions for Pablo
- None. One thing for you to know, not to decide now: the Mesamávida fault is a mapped Holocene fault of central Chile that neither the CSN nor we carry. If you want it whatever the CSN did, I need the paper in `refs/` for its dip and slip rate.

### Requests for other sessions
- **Final-run session (the crustal rebuild):** the build chain has not run end to end with this rule (no rebuild allowed; the tests cover `faults.load`, not the writing of the files). Run the dry replay first (`trials/review2/cr/replay2.py`, about 45 minutes; it reuses the SHERIFS outputs, which do not change at 15 km) or expect the first rebuild to be that test.
- **REV_HAZ, FIG:** the new file names (`tcls`), the `thickness` field of `branches.json`, the columns `z` and `mmax` of `fault_sources.csv`, `fixed.thickness_km` of `tree.json` now four values.
- **Notes (second pass of METHODS_03):** `CRUSTAL.md` still says 20 km for single faults; the forearc numbers of this report; the 41 wide sources.
- **REFERENCES / Pablo:** `vega-ruiz_2025.pdf`, and Sepúlveda (2019), which CHAF cites for the fault (I do not know what it is).

### Learnings (proposed lines)
- "Add it if the other model has it" needs the check by place as well as by name: here both say no.

### Left to do
- Nothing for this brief. The dry replay with the thickness rule, if the final-run session wants it before the rebuild.

## Report METHODS_03, second pass (13 Dec): the crustal notes on the frozen model

Notes only. The numbers are read from `runs/crustal/cr-25` (13 Dec; `stats-18`, `cat-35`, `data-11`) and, for the effect of the thickness rule, from `cr-24` beside it.

### Done
- **`docs/methods/CRUSTAL.md`.**
  - All 18 `[final]` marks replaced with the numbers of `cr-25`; none is left. The head of the note now names the frozen run and the three earlier runs it still quotes (`cr-22`, `cr-23`, `cr-24`).
  - The fits table is relabelled `stats-18`; its values are those of `stats-13`, unchanged.
  - New section **"Seismogenic thickness by fault group"**: the rule of 13 Dec with your words, the evidence read (10–12 km for the Liquiñe–Ofqui; Farías and Bishop not read), the four faults under the slab cap, the low-dip widths, and its effect.
  - New section **"Post-freeze items"**: SHERIFS's seed, the Mesamávida fault, the hypocentre-depth row, the epicentre of 1879, each with its size.
  - Rule 27 rewritten for the thickness by class. Eleven rows that were "ours, not approved" are tagged approved with your words of 13 Dec.
- **`docs/methods/SHERIFS_setup.md`.** State line; the inputs now tagged as approved on 13 Dec; the seed as a post-freeze item with its size; the thickness of a system is its class value; the spread of the five runs from `cr-25`.

**What `cr-25` gives** (the numbers that replaced the marks):

| | `cr-23` (the note before) | `cr-25` (frozen) |
|---|---|---|
| SHERIFS reference, region's faults over the fit at Mw ≥ 6 | 1.84 | 1.87 (0.94–2.29 over the nine branches) |
| Fagnano by SHERIFS, N(≥ 6) | 0.063 (seven sections) | 0.057 (six sections) |
| inversion: top, P(one Mw ≥ 7.7 since 1830) | 7.8, 0.028 | 7.7, 0.033 (the fit's own value) |
| inversion: implied coupling, share of the slip rate | 0.249 | 0.249 |
| inversion without the implied coupling, over the fit at Mw ≥ 6 | not built | 0.78 at ψ 0.6, 0.8 and 1.0 |
| single faults meet the regional fit at ψ | 0.11 | 0.12 |
| Fagnano single source, Mmax | 8.0 | 7.8 |
| tornado rows besides the reference | 26 | 30 |
| OpenQuake parse check | 126 files, 6.2 × 10⁻⁵ | 131 files, 532 475 sources, 3.3 × 10⁻⁵ |

**Effect of the thickness by fault group** (`cr-24` → `cr-25`, nothing else differs):
- Forearc faults: moment rate +49 %, N(≥ 6) +16 % (0.059 → 0.068 per year). Inland forearc: 3.2 events of Mw ≥ 6 expected since 1976 against 3.3 observed (2.8 before).
- Arc single faults: moment rate −25 %, N(≥ 6) −9 %. Arc north of 38° S: 0.81 expected against 3.9 observed (0.88 before).
- Fagnano single source: Mmax 7.9 → 7.8, N(≥ 6) −15 %. Backarc, SHERIFS and the inversion: unchanged.
- The fault files of the tree: +1.8 to +3.6 % in total rate. The hazard effect is HAZ's (`haz-18`); I did not read it.

**Rules per origin now** (73 rows): 13 published, 57 ours and approved (11 of them on 13 Dec), 3 ours and not approved.

### Outputs
- `docs/methods/CRUSTAL.md`, `docs/methods/SHERIFS_setup.md`.
- Trial, not used: `trials/review2/cr/cr25.txt` (the numbers read), `job.py` (the replacements, kept as the record).

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None in this session. Written into the note from DECISIONS (13 Dec): the thickness ("Sí, a las 4"; "yo le pondría 30 kilómetros nomás, parejo a todas las del antearco"; "15 kilómetros ya es caleta para una falla de bajo ángulo"), the approvals ("sí"; "sí, está bien"), Mesamávida ("Si la incluyó, debemos ponerla también").

### Defaults taken
- Three rows stay "ours, not approved" because the lists you answered on 13 Dec do not name them: the tapered single-fault shape (32), the faults outside the linked systems at the mean of six shapes (61), the fit-minus-faults join as the check (66). If your "sí" covered them, they only need the tag.
- The nine flags at the top of the note are kept as found on 12 Dec and say so; I did not check DECISIONS again line by line.
- The join shares are now given as the faults' N(≥ 6) over the fit's (Liquiñe–Ofqui 1.14, arc north 0.23, inland forearc 0.46, backarc 0.33, Patagonia 4.9); the old wording "of the fit's bin" was not what the table holds.
- The source counts of the inversion (37 786 / 34 963 / 23 495) come from the trial count of 11 Dec, not from a table of `cr-25`; the database of the Liquiñe–Ofqui did not change since.
- The counts of Liquiñe–Ofqui scenarios per jump (97 / 46 / 114, and 121 unfiltered) were not read again; `cr-25` confirms the 121.

### Questions for Pablo
- None.

### Requests for other sessions
- **Orchestrator:** rows 32, 61 and 66 of the crustal note, for the next round of approvals; the nine flags, if DECISIONS has not taken them yet.
- **REV_HAZ:** the hazard effect of the thickness rule (`haz-18` against the sites of `haz-14`) belongs in the hazard note; the crustal note points to it.

### Learnings (proposed lines)
- A mark in the text for every number a coming run will change made the second pass a list of replacements, with a check that none is left.

### Left to do
- Nothing for this brief.

## Report FINAL_03 (REV_CR)

**State (13 Dec): done.** Every item of my part is in code, config and tests (36 pass); no model run. A dry replay of the whole build (a trial) ran end to end. The depth table was shown to Pablo first and decided by him before anything was built with it.

**What Pablo should see before the run** (from the dry replay, `trials/review2/cr/replay3_summary.txt`):
1. **The buffers hold little of the seismicity.** Share of each region's smoothed rate outside the buffers: Liquiñe–Ofqui 0.75, inland forearc 0.83, backarc 0.82, arc north 0.92, offshore forearc 0.97, Patagonia 0.98 (1 514 of 20 725 cells are inside). So above Mw 6 the background keeps most of the fit and the faults come on top. Faults + background outside the buffers over the fit at Mw ≥ 6 (mean of the tree): Liquiñe–Ofqui 1.62, inland forearc 1.31, backarc 1.15, arc north 1.14, offshore forearc 1.00, Patagonia 5.8; all classes 1.31. In `cr-25` the faults alone were 0.47 of the fit over all classes. The crustal hazard above Mw 6 will rise.
2. **The inversion becomes small.** Its target is now the in-buffer quarter of the regional fit: the traces give N(≥ 6) 0.009 per year (0.036 in `cr-25`), the region's faults 0.18 of the fit (0.74), the implied coupling 0.06 of the database slip rate (0.25), P(one Mw ≥ 7.7 since 1830) 0.008 from the faults (0.033). The background outside the buffers carries the rest. SHERIFS is unchanged (1.87 of the fit), so the two methods are now a factor 10 apart on the faults.
3. **Mesamávida is a forearc fault by its position:** 30 km thick, 52 km wide at 35°, Mmax 7.1, N(≥ 6) 0.0025 per year.

### The depth table per class (item 13 of "One final run")
Crustal events of `cat-35` whose depth is measured and comes from GCCEL, ISC-EHB level 1 or Potin (2 649 events; `trials/review2/cr/depth_table.csv`). Depths in km, weighted by the class weight. "Three depths" are the medians of the three tertiles (the 1/6, 1/2 and 5/6 points), 1/3 each. Now: 10 km in every class.

Only the depths inside the 0–30 km layer of the point sources:

| events from | class | events | median | three depths | EHB / GCCEL / Potin |
|---|---|---|---|---|---|
| all magnitudes | forearc | 1 295 | 16.0 | 5.0 / 16.0 / 25.0 | 201 / 118 / 976 |
| | arc | 147 | 6.7 | 2.0 / 6.7 / 13.2 | 5 / 1 / 141 |
| | backarc | 148 | 18.0 | 7.2 / 18.0 / 25.1 | 57 / 37 / 54 |
| | Patagonia | 4 | 17.5 | 16.2 / 17.5 / 17.5 | 4 / 0 / 0 |
| Mw ≥ 4 | forearc | 529 | 17.5 | 4.5 / 17.5 / 25.0 | 201 / 98 / 230 |
| | arc | 13 | 12.3 | 1.6 / 12.3 / 18.2 | 5 / 0 / 8 |
| | backarc | 85 | 20.6 | 13.8 / 20.6 / 25.8 | 57 / 21 / 7 |
| | Patagonia | 4 | 17.5 | 16.2 / 17.5 / 17.5 | 4 / 0 / 0 |
| Mw ≥ 5 | forearc | 182 | 21.0 | 11.8 / 21.0 / 26.8 | 128 / 27 / 27 |
| | arc | 4 | 12.3 | 9.0 / 12.3 / 30.0 | 4 / 0 / 0 |
| | backarc | 49 | 20.9 | 15.5 / 20.9 / 25.4 | 43 / 6 / 0 |
| | Patagonia | 4 | 17.5 | 16.2 / 17.5 / 17.5 | 4 / 0 / 0 |

With every depth kept (not only 0–30 km) the forearc is deeper: median 23.6 km (all magnitudes), 25.3 (Mw ≥ 4), 27.5 (Mw ≥ 5), and 36 to 44 % of its weight lies below 30 km; its third depth would be 38 to 43 km, below the bottom of the sources.

What the table shows:
- Every class is deeper than the 10 km of today, except the arc when small events are counted.
- The forearc's "crustal" events with good depths reach 46 km: they share their weight with the interface. A hypocentre below the 30 km bottom of the sources cannot be given to OpenQuake, so either the events below 30 km are left out (the table above) or the bottom of the forearc sources moves.
- The arc rests on Potin's small events (141 of 147; median 6.7 km); from Mw 4 it has 13 events, from Mw 5 four.
- Patagonia has four events in all (EHB).
- The magnitude floor moves the arc from 6.7 to 12.3 km and the forearc from 16 to 21 km.

### Pablo on the table (chat, 13 Dec)
- "MW >4 IS OKAY. Are you using events with sure class )e.g. not weighted across classes?).."
- Answer: no. The table above counts every event with a class weight above zero, weighted by it; in the forearc most are shared with the interface (529 events from Mw 4 carry a weight of 130). With only the events of a sure class (class weight 1), Mw ≥ 4, inside 0–30 km (`trials/review2/cr/depth_table_sure.csv`):

| class | events | median | three depths | EHB / GCCEL / Potin |
|---|---|---|---|---|
| forearc | 29 | 19.7 | 10.0 / 19.7 / 26.0 | 11 / 12 / 6 |
| arc | 13 | 12.3 | 1.6 / 12.3 / 18.2 | 5 / 0 / 8 |
| backarc | 85 | 20.6 | 13.8 / 20.6 / 25.8 | 57 / 21 / 7 |
| Patagonia | 2 | 16.2 | 16.2 / 16.2 / 17.5 | 2 / 0 / 0 |

- The arc and the backarc do not change (their events already had weight 1). The forearc goes from 17.5 to 19.7 km on 29 events. To know: of the 67 sure forearc events from Mw 4 with a good depth, 38 lie below 30 km (median of all 67: 32.8 km); they are left out here because the sources end at 30 km.

- Pablo then: "You can retrieve the deeper events, and show me the statistics that comes out." With the events below 30 km back in (sure class, Mw ≥ 4, every depth):

| class | events | below 30 km | median | three depths |
|---|---|---|---|---|
| forearc | 67 | 38 | 32.8 | 15.8 / 32.8 / 45.0 |
| arc | 19 | 6 | 12.6 | 1.3 / 12.6 / 35.4 |
| backarc | 102 | 17 | 21.2 | 13.7 / 21.2 / 29.3 |
| Patagonia | 2 | 0 | 16.2 | 16.2 / 16.2 / 17.5 |

- Consequence: the forearc median (32.8 km) and the third depths of the forearc (45.0) and the arc (35.4) lie below the 30 km bottom of the point sources. OpenQuake needs the hypocentre inside the source's depth range, so these depths can only be used if the bottom of the sources moves down (forearc to about 50 km), which is not in the list of FINAL_03.
- **Decided (Pablo, chat, 13 Dec): "Inside 0–30 km".** The depths to build with: events of a sure class, Mw ≥ 4, depth from GCCEL, ISC-EHB level 1 or Potin, inside the 0–30 km layer. One depth (the reference): forearc 19.7 km, arc 12.3, backarc 20.6, Patagonia 16.2. Three depths at 1/3 each (the tornado row `depth3`): forearc 10.0 / 19.7 / 26.0; arc 1.6 / 12.3 / 18.2; backarc 13.8 / 20.6 / 25.8; Patagonia 16.2 / 16.2 / 17.5. The values are computed by the build from the catalogue of the run (they may move a little with the final catalogue). Limitation to state: 38 of the 67 sure forearc events lie below 30 km.

### Done so far (13 Dec, in progress; no model run)
- **Hypocentre depths (item 13).** `background.depths()` computes them from the run's catalogue with the rule decided above (`config/crustal.yaml` `background.hypo`); every point source takes the one depth of its cell's class; a second background file with the three depths and the tornado row `depth3` (against the reference) are written by the build; `tables/hypo_depths.csv`. On `cat-35` the function returns the table above. Test added.
- **Database A for the final run, prepared beside `data/raw/` (items 8, 10, 15):** `data/for_raw/faults/` holds `faults_A_2026-11-22.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`, `.csv` and `CHANGES_faults.csv` (three rows added). **Pablo copies these seven files over those of `data/raw/faults/`.** 138 faults, 133 sources.
  - Fagnano: rake 0 on CL-056b and CL-056c (they were −45); the four Argentine sections already were 0; all vertical, 5.9 mm/yr.
  - Mesamávida (`CHAF-390601`): the three CHAF strands joined south to north (26.0 km), reverse, dip 35° E, 0.58 mm/yr. Read: vegaruiz_etal_2025.pdf p. 23 of 27 ("a simplified fault dip of 35°E ... a slip rate of approximately 0.58 m/ka", from a scarp of about 4.7 m and the OSL age).
  - **To know:** by its position the fault falls in the **forearc** class (inland forearc), so it gets 30 km: width 52 km at 35°, Mmax 7.1 (the paper's top is about 7.06), moment rate 1.9 × 10¹⁶ N m per year and N(≥ 6) 0.0025 per year at ψ 0.8 (0.0019 to 0.0031). As an arc fault at 15 km it would be about half of that.
  - Test added (reads the prepared file until it is copied).
- **SHERIFS seed (item 11).** `multifault.run` seeds Python's and numpy's generators before the published code starts (run i with `seed + i`); the code itself is unchanged; a branch is still the mean of five runs. Test: two builds of the Fagnano branch give identical rates, and the five runs differ among themselves.
- Tests so far: 36 (33 before the two last ones were added; the full file is run again at the end).

- **Buffers (item 1; D-CR-13 reversed).** `background.buffers(db)`: per fault the surface projection of its plane down to the thickness of its class (to the right of the trace, thickness / tan(dip); nothing for a vertical fault), plus `join.buffer_km` (10 km) each side, all merged; the sections of the Fagnano system one by one, not its bridges. A cell is cut at Mw 6 if its centre is inside (`build.bgfile`); outside, it keeps the list of its class to Mmax. The run writes `buffers.geojson`, `tables/buffer_faults.csv`, `tables/buffer_shares.csv` (per unit the share of its pattern outside the buffers) and `figs/buffers.png`.
- **The check against the fit (join.csv).** `join.model_bg` now returns the fit below Mw 6 plus, above it, the share of the unit outside the buffers; `join.csv` (`background`, `total`, `ratio`), `hist_checks.csv`, the count tests and `class_mfd.csv` all use it, so every check is faults + background outside the buffers against the fit. The shares are those of database A's buffers, also in the rows of the CSN database.
- **The inversion's target (items 2, 14).** In the Liquiñe–Ofqui region the inversion fits the regional fit times the in-buffer share (1 − the share outside); the background outside the buffers carries the rest, so nothing above Mw 6.1 is counted twice. The share is in `buffer_shares.csv` and `run.yaml` (`found.buffer_share_outside`).
- Tests: 36 pass (`trials/review2/cr/tests.log`); the new ones: hypocentre depths, the prepared database, the seeded SHERIFS runs, the buffers and the background rule.

- **Dry replay** (`trials/review2/cr/replay3.py`; a trial, not a model run): the whole build with the code above and the prepared database, on `stats-18` / `cat-35`, reusing `cr-25`'s Liquiñe–Ofqui SHERIFS outputs; exit 0; 32 tornado rows (the 31 of `cr-25` plus `depth3`); the three catalogue rows, the buffers file and map, the depth table, `join.csv` written. Its numbers are in the three points at the top.

**Each item and its line of DECISIONS**

| item of the brief | DECISIONS | where |
|---|---|---|
| buffers, cells cut inside | "Validation of CRUSTAL.md", the D-CR-13 line; "One final run" 1 | `background.buffers`, `inside`; `build.bgfile`, `joined`; `join.buffer_km` |
| check: faults + background outside the buffers against the fit | the same line ("The comparison domain stays the whole region") | `join.model_bg`, `join.tables`; `background.outside_share` |
| inversion target = in-buffer share | "One final run" 2 and 14 | `build.mf_branch` |
| Mesamávida into database A | "One final run" 10 and 15 | `data/for_raw/faults/` (Pablo copies) |
| Fagnano rake 0, vertical, 5.9 mm/yr | "One final run" 8 | the same prepared database |
| SHERIFS seed in the wrapper, mean of 5 runs | "One final run" 11 | `multifault.run`, `SEEDED` |
| hypocentre depth, one and three per class, row `depth3` | "One final run" 13; Pablo in chat on the table | `background.depths`; `build.hypo`, `bgfile`; `background.hypo` in the config |

### Outputs
- Code: `src/psha9/crustal/background.py`, `build.py`, `join.py`, `multifault.py`, `nrml.py`; `config/crustal.yaml`; `tests/test_crustal.py` (36 tests, `trials/review2/cr/tests.log`).
- **For Pablo to copy:** the seven files of `data/for_raw/faults/` over those of `data/raw/faults/` (`faults_A_2026-11-22.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`, `.csv`, `CHANGES_faults.csv`). Until then the build reads the old database (137 faults, Fagnano rakes −45, no Mesamávida).
- Trial, not used, in `trials/review2/cr/`: `depth_table.csv`, `depth_table_sure.csv`, `final03_db.txt`, `vega.txt`, `replay3.py`, `replay3/` (about 1 GB), `replay3.log`, `replay3_summary.txt`, `job.py`.

### Figures to look at
- `trials/review2/cr/replay3/figs/buffers.png`: the buffers (orange cells inside, grey outside) with the traces. The run writes the same figure as `figs/buffers.png`.

### Decisions with Pablo (in his words)
- Depths: "MW >4 IS OKAY. Are you using events with sure class )e.g. not weighted across classes?).."; "You can retrieve the deeper events, and show me the statistics that comes out."; "Inside 0–30 km".

### Defaults taken
- Depths: events of a sure class are those with a class weight of at least 0.99; the three depths are the medians of the tertiles; equal depths are merged in the file (Patagonia: 16.2 at 2/3, 17.5 at 1/3); the probabilities are written 0.3334 / 0.3333 / 0.3333.
- The row `depth3` is always built (no key in `model.yaml`); its background is the reference's with three depths.
- Buffers: built in UTM 19 S; the plane's projection goes to the right of the trace; each Fagnano section has its own buffer, the bridges none; the buffers of database A are used for every row but the CSN row's own background.
- The shares outside the buffers come from the nearest-neighbour pattern of the run (of the row's own base for a catalogue row).
- `join.cut_regions` stays in the config for the old rule; the build no longer uses it.
- Mesamávida: the three CHAF strands joined south to north into one trace; rake 90; fid `CHAF-390601`.
- The seed of run i is `sherifs.seed + i`; `PYTHONHASHSEED` is fixed too.
- The dry replay reused unseeded SHERIFS outputs for the Liquiñe–Ofqui; the final run makes them again, seeded.

### Questions for Pablo
1. **The total above the fit.** With the buffers the crustal model holds 1.31 times the fits at Mw ≥ 6 (the background outside the buffers keeps 75 to 98 % of each fit, the faults add theirs). Recommendation: accept it and say it; it is what the rule means, and it answers your concern that no Mw > 6 could happen off the mapped faults. The other way would be to lower the background outside the buffers by the faults' rate, which is the join you set aside.
2. **The inversion at a quarter of the fit.** Recommendation: keep it as decided (item 14), and read the row `method_u3` in the tornado before the grid goes out: the two methods now differ by a factor 10 on the faults.

### Requests for other sessions
- **Pablo:** copy the seven database files (above) before the chain starts.
- **REV_HAZ:** the new crustal row `depth3` (level "hypocentre depth of the background", against the reference); 32 crustal rows with the base; expect the crustal hazard above Mw 6 to rise (point 1).
- **REV_CAT / DATA:** `data/raw/README.md` and `CHANGES.md`: database A has 138 faults after the copy.
- **Readiness check:** the build was exercised end to end only in the dry replay; the two prepared-database tests read `data/for_raw` until the copy.
- **Notes (after the run):** `CRUSTAL.md`: the buffers, the shares, the inversion's target, the depths, Mesamávida, the seed.

### Learnings (proposed lines)
- A rule on where the background ends should be shown with the share it leaves before it is adopted: 10 km buffers hold a quarter or less of the smoothed rate.

### Open after the report (13 Dec, chat): the budget between faults and background
State written down so that the session can go on after its context is cut.
- Pablo on point 1 of the top ("the crust at 1.31 times the fits"): "this is the most important question of the paper"; it must not be treated as a side effect. He asked to see the MFDs and the geometries.
- The point, per method in the Liquiñe–Ofqui region at Mw ≥ 6 (dry replay): inversion, faults 0.18 of the fit + background outside the buffers 0.75 = about 1.0 (the catalogue is the total); SHERIFS, faults 1.87 + background 0.75 = about 2.6 (the faults add to the catalogue); mean of the tree 1.62.
- Three options to put to him with figures, no model change yet: (1) the catalogue limits the total in every branch; (2) the faults are independent evidence and the total may exceed the fit; (3) both stay as two hypotheses, the background made consistent with each.
- Figures made for him (trial, from `replay3`): `trials/review2/cr/final03_mfds.png` (MFD per region: fit, observed, background, faults, total) and `trials/review2/cr/final03_buffers.png` (the buffers, the cells cut, the traces, four windows). Script: `trials/review2/cr/job.py` as last written.
- Nothing of this is decided. The code of FINAL_03 implements the rule as DECISIONS has it (option 3 without a consistent background under SHERIFS).
- **Walk-through with Pablo, step by step** (he found the two figures above confusing; one simple figure per step, cumulative rates, catalogue in blue; scripts were each written as `trials/review2/cr/job.py` and overwritten, the figures and numbers stay):
  - Step 1, done: single faults against the catalogue, `step1_single_vs_catalogue.png`, `step1.txt`. At Mw ≥ 6: inland forearc 0.066 against a fit of 0.138 (0.5 ×), arc north 0.032 against 0.070 (0.5 ×), Liquiñe–Ofqui 0.379 against 0.057 (6.6 ×), backarc 0.069 against 0.210 (0.3 ×), Fagnano 0.048 against 0.019 (2.6 ×).
  - Step 2, done: SHERIFS with the single-fault range behind, `step2_sherifs_vs_catalogue.png`, `step2.txt`. Liquiñe–Ofqui 0.109 (1.9 × the fit; branches 0.055–0.134; tops 7.7–8.0; 0.39–0.44 unspent); Fagnano 0.055 (2.9 ×; 0.026–0.068; tops 7.8–8.2).
  - Step 3, done: the inversion of `cr-25` (target: the whole regional fit) on the same picture, `step3_inversion_vs_catalogue.png`, `step3.txt`. It lies on the catalogue fit by construction (0.044 per year at Mw ≥ 6.1, top 7.7).
  - The share of the slip rate that must become earthquakes for the faults to agree with the catalogue (Liquiñe–Ofqui, Mw ≥ 6; Pablo asked for it at each step; he finds "coupling" a poor name, "seismic fraction" used): single faults 0.12 (fit) / 0.14 (observed); SHERIFS ψ 0.42–0.64 (fit) / 0.48–0.72 (observed), of which 0.25–0.34 / 0.28–0.39 is really spent; inversion 0.25 (the moment of the fit over the moment of the slip budget).
  - Next, not asked yet: the background and the buffers, one at a time.
- **Decided (Pablo, chat, 13 Dec): the Liquiñe–Ofqui region is cut whole.** His words: "en la Liquiñovsky toda la sismicidad está al lado de la falla. No debiese haber sismicidad fuera de la falla, es decir, en el intraarco fuera de un buffer" and "en la Liquiñovsky ocupamos toda la región y hasta el norte, hasta donde corresponda. No sé si es 38 o quizá un poco más al norte." Rule: where a linked fault system has a region of its own and is built against that region's catalogue, the background ends at Mw 6 in the whole region and the system carries everything above; elsewhere the 10 km buffers decide. It amends D-CR-13 as reversed on 13 Dec and item 14 of "One final run" (the inversion's target is again the whole regional fit). Done: `config/crustal.yaml` `join.whole_regions: [lofs]` (`cut_regions` untouched); `join.WHOLE`; `build.bgfile` cuts every cell of such a region; `background.outside_share` gives the region 0, so `J.OUT["lofs"] = 0` and the inversion gets the whole fit with no other change; one assertion added to the buffer test; 36 tests pass. No model run. Budget of the region at Mw ≥ 6 (`trials/review2/cr/lofs_whole.txt`): background 0; inversion 1.00 × the catalogue, SHERIFS 1.90 × (before, with buffers: 1.00 and 2.66). Shares left in the background above Mw 6 elsewhere: inland forearc 0.82, arc north 0.93, backarc 0.82, Patagonia 0.99, offshore forearc 0.97.
- **Northern limit decided (Pablo, chat, 13 Dec): 37.8° S.** His words: "Sí, a 37,8, está bien. Para que contenga todas las fallas del leaking off, que si quieres puedes volver a correr lo que sea necesario para ir cerrando ya el modelo por fin." Done: `config/crustal.yaml` `regions.lofs_lat: -37.8`. **The same limit is a setting of STATS** (`config/stats.yaml`, crustal regions, `arc_lofs.lat_max`): I changed that one line too (−38.0 → −37.8, and its name), because the two must agree or the region's fit and its cells differ without a sign; a new test compares them and checks that every trace of the system lies south of the limit. **Request to REV_STATS / the orchestrator:** confirm the line; the row at 37.8° S exists only after the chain's STATS run, and the two catalogue rows of the tornado (`band20`, `band125`: stats-20, stats-19) need their STATS runs made again with it. Dry replay of the crustal build with the three changes of this chat (n from 3, region cut whole, 37.8° S): `trials/review2/cr/replay4/`, log `replay4.log`, state `job_status.txt` (trial, not used; it still reads the regional fit of stats-18, at 38° S).
- **Database A copied into `data/raw/faults/` by me, with Pablo's word (chat, 13 Dec): "¿Puedes copiarlo tú, por favor? Te doy permiso."** An exception to "nothing written under `data/raw/`", for these seven files only. The seven files of `data/for_raw/faults/` now stand in `data/raw/faults/` (hashes equal; `trials/review2/cr/copy_to_raw.txt`); the files they replaced are kept in `archive/faults_A_before_2026-12-13/`. As the model reads it: 138 faults, the six Fagnano traces at rake 0, Mesamávida (26.0 km, dip 35°, rake 90, 0.58 mm/yr); `CHANGES_faults.csv` 500 → 503 rows. `data/for_raw/faults/` is left in place (identical; it can go). Tests after the limit change and before the copy: 37 pass.
- **Dry replay after the three decisions of this chat (`trials/review2/cr/replay4/`, exit 0 after 33 min with the tests; `replay4_summary.txt`, `replay4_summary2.txt`; trial, not used):** 12 tree paths, 32 tornado rows, 132 files; kernel n = 3 in the four classes; inversion top 7.7. Mw ≥ 6, database A with the systems, tree mean (fit / faults / background / total over fit):

  | region | fit | faults | background | total / fit | `cr-25` | buffers everywhere (replay3) |
  |---|---|---|---|---|---|---|
  | Liquiñe–Ofqui region | 0.057 | 0.067 | 0.000 | 1.18 | 1.19 | 1.62 |
  | arc north | 0.070 | 0.013 | 0.065 | 1.11 | 1.00 | 1.14 |
  | inland forearc | 0.138 | 0.066 | 0.113 | 1.29 | 1.00 | 1.31 |
  | offshore forearc | 0.173 | 0.005 | 0.167 | 1.00 | 1.00 | 1.00 |
  | backarc | 0.210 | 0.069 | 0.172 | 1.15 | 1.00 | 1.15 |
  | Patagonia | 0.019 | 0.092 | 0.019 | 5.82 | 4.87 | 5.82 |
  | all | 0.668 | 0.312 | 0.538 | 1.27 | 1.11 | 1.31 |

  The inversion is that of `cr-25` again: seismic fraction 0.248 (0.310 at ψ 0.8, 0.413 at ψ 0.6), traces 0.035 per year at Mw ≥ 6, whole region 0.76–0.78 of the fit at Mw ≥ 6 and 1.00 at Mw ≥ 7; SHERIFS 0.95–2.41 of the fit. The set of other faults of the region has 23 members (22 before: one more by the limit). The regional fit is still the row at 38° S.
- **What the readiness check (step 2) should know, the changes after "Report FINAL_03 (REV_CR)":** `background.calibration.n_min: 3` and `n_fixed.patagonia: 3` (reverses n = 5 of D-CR-03); `join.whole_regions: [lofs]` (amends items 13–14: buffers everywhere but the Liquiñe–Ofqui region, inversion target the whole regional fit); `regions.lofs_lat: -37.8` with `config/stats.yaml` `arc_lofs.lat_max: -37.8`; database A copied into `data/raw/faults/`; tests 37.
- **Northern limit of the region, the facts:** the system's northernmost traces end at 37.87° S (Lomin, Ralco; `trials/review2/cr/lofs_north.txt`); Callaqui (37.9° S, not in the system) is the only other arc fault there; the next arc faults north are the Antiñir–Copahue zone, 37.6–36.8° S. One sure arc event of Mw 5.5 (31 Dec 2006) lies at 37.97° S, 3 km north of the limit. My proposal: move `regions.lofs_lat` from 38.0 to 37.8° S.
- **Aysén, the two clusters outside the buffers (Pablo asked whether a fault of Maldonado or the CSN is missing; `trials/review2/cr/aysen_faults.txt`, `aysen_faults.png`, `aysen_clusters.txt`, `lofs_map_buffers_events.png`, `lofs_events_distance.txt`):** no fault is missing: no strand of CHAF, the CSN's file or the SARA release lies under either cluster (of the 34 events outside the buffers, 4 are within 10 km of a CHAF strand not in A, none of a CSN or SARA one). North-east cluster (45.2–45.3° S, 72.4–72.0° W): 9 events of Mw 4.2–5.7, all of January–February 2007, located by ISC: the start of the 2007 Aysén swarm, placed about 40 km east of the fjord. South-east cluster (45.75–46.0° S): 25 events, 11 of them of August–September 1991 with the Mw 6.0, the rest spread over 1997–2021: around Hudson volcano. So neither is seismicity of an unmapped intra-arc fault.
- **Kernel n = 3 (Pablo, chat, 13 Dec):** "thenw e gotta use 3. I took a wrong practical decision (that decsion was meant for the intraslab, but here n=3 means a huge distance)". It reverses the n = 5 of 11 Dec for the crust. Done: `config/crustal.yaml` `background.calibration.n_min: 3`, `n_fixed: {patagonia: 3}`; 36 tests pass. Tried in a trial (`trials/review2/cr/n3/`, `n3.txt`): the split test now sets n = 3 in forearc, arc and backarc (its own best); median bandwidth arc 89 → 47 km, forearc 44 → 32, backarc 51 → 33, Patagonia 141 → 116. One window pattern (Grünthal, backarc) takes 5. **It does not change the buffer result:** the share of the Liquiñe–Ofqui region's smoothed rate outside the buffers goes from 0.75 to 0.73 (inland forearc 0.83 → 0.82, backarc 0.82 → 0.82). For DECISIONS (D-CR-03) and the note.
- **Events against the buffers in the Liquiñe–Ofqui region** (`trials/review2/cr/lofs_events_buffers.txt`): of 50 crustal events of Mw ≥ 5, 25 are inside the buffers (46 % of the weight); of the 9 of Mw ≥ 6, 6 are inside (1907, 1927, 1960, 1965, the two of 2007, all 3–7 km from a trace); outside are 1955 (11 km), 1956 (33 km), 1991 (25 km). So the smoothed share (25 % inside) understates what the events say. My proposal to Pablo, not decided: in this region keep the cut at Mw 6 over the whole region (as `cr-25`), buffers elsewhere.
  - How to draw them: database A from `data/for_raw` (patch `F.read`), `F.load("A")`, `J.unit_masks`, `J.observed`, `J.fits("full")`; SHERIFS and inversion rates from `replay3/tables/mf_rates.npz` (`LOFS_z15_psi{0.6,0.8,1}_{law}_j15c_x22` plus `_x`; `FAG_z15_psi…`; `U3_z15_psi…_rules_j15c_x22`).

### Left to do
- The decision above, with Pablo. Then the notes after the final run.

## FIXES_01 (14 Dec): the REV_CR part

Brief and full report: `orchestration/FIXES.md`, "Report FIXES_01 (REV_CR)". In short:
- **The double count** (audit finding 5) is fixed in `build.mf_cls` (a unit that is class and region is counted once) with a test; 38 tests pass.
- **Tables:** `runs/crustal/cr-27`, tables only; the rebuilt source files are byte-identical to `cr-26`'s (137 of 137). Four tables differ, only in Patagonia and "all" of the multi-fault model.
- **Patagonia, corrected:** faults + background 3.41 times the fit at Mw ≥ 6 (5.82 as written); faults alone 2.42 (4.83); count test since 1976: 3.37 expected against 1.40 observed, p 0.150 (5.77, p 0.021). All classes 1.20 (1.27). For item 24 also: inland forearc 1.30, backarc 1.14, arc north 1.11 (`cr-26`).
- **Notes:** `CRUSTAL.md` and `SHERIFS_setup.md` set to the final run.
- **Left:** the stale comment in `config/model.yaml` lines 6–8, after REV_HAZ says the step-4 tables are written (corrected on 15 Dec with FINAL_04).

## FINAL_04, step 1 (15 Dec): the REV_CR part

Brief and full report: `orchestration/FINAL4.md`, "Report FINAL_04, step 1 (REV_CR)". In short:
- **Item 34:** single faults in the tree at 0.5 (ψ 0.6 / 0.8 / 1.0 × six shapes, 18 paths of 1/36); the multi-fault half as before (9 SHERIFS paths of 1/36, 3 inversion paths of 1/12). 30 paths.
- **Item 35:** SHERIFS with 25 seeds (805–829), eight at a time; the inversion keeps the best state of each run (seeds were already fixed); its catalogue rows start at the first bin 30 sources reach (Wells–Coppersmith 6.2, the others 6.1).
- **Item 36:** rows `LOFS_z12_…` (12 km; top Mw 7.6, no Mw 7.7), `u3_free_m72`, `fagnano_yc`. 35 tornado rows.
- Tests 42 pass, 1 skipped; dry build in `trials/final4/cr/build` (trial, not used), parse check clean.
