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
