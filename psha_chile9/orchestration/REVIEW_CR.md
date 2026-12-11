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
