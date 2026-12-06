# BEM: Liquiñe–Ofqui slip rates from the BEM model

## Brief BEM_01 (2 Dec; given by Pablo in chat; PLAN, "Crustal fault analysis", BEM tryout)

For the Chile hazard model, the relative long-term slip rates between the faults of the Liquiñe–Ofqui region from the existing BEM scenarios, to use as partition weights (rescaled to an arc total, so absolute rates do not matter). Known limits of the model: made quickly, no control on boundary conditions, no Antarctic plate, frictionless, faults unbounded.
- **Step 1, no new run:** from the exported rates of each scenario, the slip rate per fault (strike-slip and dip-slip parts), and how stable the relative distribution is between scenarios, especially south of 45° S.
- **Step 2:** map the mesh's faults to the fault ids of the hazard model's database (the 70 faults: id, trace, strike, dip, rake).
- **Deliverable:** one CSV per scenario, a row per fault id, plus a short note on boundary conditions. Then say whether the distribution is trustworthy as it is, or which fix it needs first.

The existing BEM models are in bem_learning (`examples/lofs`, `examples/lofs_2`). The brief grew in chat into new BEM runs (kinematic loading, the hazard model's fault geometry, a rebuilt subduction mesh, a deep root), and ended with one partition trial.

## Report BEM_01 (2 Dec; trial, not used)

### Done
- **Step 1 and 2 (no new run):** the five existing scenarios read from their solved meshes (z15, z15_coarse, z15_fric3, z10 = psha_chile8's "BEM proportions", backslip). Each was reduced to the 70 database-A faults (all 70 ids are BEM strand tags). The id match was checked geometrically: BEM triangles within 0.25 km of the A trace, with three kinds of exception listed in the data README.
- **Answer to "trustworthy as it is?" No.** The stress-driven scenarios agree with each other (Spearman 0.80–0.99) only because they share one input, a uniform remote stress at the convergence azimuth. Each fault then slips like an isolated crack, at rate ≈ τ^1.05 L^0.68 (R² 0.86 in z15). This is not a kinematic partition. Backslip, the only other loading, disagrees (0.28). The first fix needed was the loading.
- **Kinematic loading** (bem_learning `examples/lofs_3`, after stanton-yonge_2016 pp. 1997–1998):
  - plate motion prescribed on a flat base of the oceanic lithosphere at 50 km (Nazca 66 mm/yr toward N78E; Antarctic from the PB2002 poles south of the Chile Rise);
  - interface locked above 45 km and free below;
  - faults frictionless.

  Rounds, each changing one thing:
  - `kin`: the old 75 BEM strands.
  - `kin_a15`: the 70 A faults as the hazard model builds them (A traces and dips, 15 km, meshed with faultmesher, tips pulled back 1.5 km where they abut). Spearman 0.97 with kin.
  - `kin_fm_free`: the subduction rebuilt with faultmesher (the locked interface meshed, Slab2 used south to 45.6° S), after Pablo found the first geometry wrong. Spearman 1.00 with kin_a15.
  - `kin_fm_plate`: the dipping base at plate speed, continuous with the flat base. Every rate ×1.4, Spearman 0.98 with free.
  - Root runs: one vertical root under the smoothed main traces, from 16.5 km to 50 km (r50) or to 5 km above the slab (rslab), each with the base free and at plate speed (four runs). With the root the main traces' share of Σ(L·rate) rises from 0.36 to 0.45 (r50) and 0.54 (rslab); Spearman with no root is 0.92 and 0.74.
- **Partition trial with the r50-plate weights** (Pablo: "use r50 plate for the partition weights"). CR_03 steps 3 and 4 with the BEM relative rates × the arc's mean class rate.
  - N(≥ 6) falls to 1.21 of the fit (1.11 at V = 3), against 1.79 for the reference and 1.40 for the class rates at V = 3.
  - But the unspent share is 0.64, against 0.42 and 0.37. The BEM moves half the budget onto the short secondary and other faults (main traces 0.87 → 0.45 of L × rate), and SHERIFS leaves 56 % and 80 % of their budgets unspent.
  - Pablo decided to keep the class rates.
- **Code in other repositories (Pablo commits):**
  - bem_learning `bem/solver.py`: `solve(..., K=None)` reuses one assembled matrix for several boundary conditions, with the test `test_solve_reuses_K` (all 19 solver tests pass).
  - faultmesher `pointcloud.py` and `gmsh_backend.py`: `PointCloudFault(boundary=...)` meshes inside a given outline instead of the convex hull, with a test in `tests/test_mesh_fault.py`.
  - bem_learning `examples/lofs_3/`: all new scripts, untracked.

### Outputs (run ids, paths)
- No pipeline run; nothing in `runs/`, `config/` or the tree changed.
- `data/raw/faults/bem/`: 13 tables `bem_<scenario>_2026-12-02.csv`, a row per database-A fault. The scenarios are z15, z15_coarse, z15_fric3, z10, backslip, kin, kin_a15, kin_fm_free, kin_fm_plate, kin_fm_r50_free, kin_fm_r50_plate, kin_fm_rslab_free and kin_fm_rslab_plate. `README.md` holds the scenarios, the columns, the boundary-condition note, the stability tables and the results.
- `trials/bem_rates/`: `bem_rates.py` (the tables), `stability.py` (`stability.txt`, `rel_all.csv`, `mapping_check.csv`) and the figure scripts. Trial, not used.
- `trials/bem_partition/`: `bem_partition.py`, `README.md`, `step4.csv`, `bem_sharing.csv`, `unspent_per_fault.csv`, SHERIFS runs in `bem/`, `bem_V3/`, `bem_V6.5/`. Trial, not used.
- bem_learning `examples/lofs_3/`:
  - meshes `faults_A15.vtu`, `subduction_fm.vtu`, `root.vtu`;
  - results `kin*_surf.vtu`, `kin*_lofs.vtu` and `.hdf5`;
  - ParaView files `model_fm.vtu`, `model_root.vtu`;
  - logs `kin.log`, `kin_a15.log`, `kin_fm.log`, `kin_fm_root.log`;
  - `README.md` with the setup and every result.

### Figures to look at (paths, and what to compare with)
- `trials/bem_rates/bem_rel_compare.png`: relative rate of database A against the existing and kinematic scenarios.
- `trials/bem_rates/bem_dip_compare.png`: dipping base free against plate speed.
- `trials/bem_rates/bem_root_compare.png`: no root, root to 50 km and root to the slab. It shows the shares, the main traces by latitude, the root slip by latitude and depth against Stanton-Yonge's LOFS-East end values, and a section along the root.
- `trials/bem_partition/bem_unspent.png`: share of the budget by group and the share left unspent, class rates (cr-20, CR_03) against the BEM weights. Compare with `trials/slip_partition/profile.png`.
- `trials/bem_partition/bem_partition.png`: margin-parallel sum per transect, class rates against BEM, and the shared rates per fault.
- bem_learning `examples/lofs_3/subduction_fm.png`, `faults_A15.png` and `root.png`: the geometry. The plan view of `subduction_fm.png` is cut at 36° S; the mesh runs from 30 to 52° S.

### Decisions with Pablo (in his words)
- Database A's rates are not a target: "Im not interested on having the same slip_rate value reported by the hazard, those were only estimates and equally assigned to every fault, it wasnt a mechanically consistent estimate. Agree on the slip sense."
- Loading after Stanton-Yonge: "Do as Stanton by adding the lower subducting surface slipping with prescribed plate motion, interface locked and LOFS freely sleeping?"
- Depth: "First the geometry as is (15km depth actually, same as our hazard model)."
- Deeper faults: "if you extend the fault to the slab, slip is gonna become huge because of the area increase." Later: "attempt a couple of full depth LOFS, but it can be weird to say they reach the subduction, and how the traces in the surface merge to a ductile surface." This became the root under the brittle faults.
- Meshing: faultmesher may be changed: "do any reasonable modification to skip singularities."
- Geometry check: "the geometry is wrong also. Faults are too elevated, and the subduction interface is too down … it doesnt look like the subduction is locked at the locking depth". The subduction was rebuilt (`subduction_fm`).
- Dipping base: "do both, to see if results change. Note that the slip must be consistgent with the flat portion below the sea".
- Northern extension of the subduction: not needed, because the mesh already reaches 30° S ("No, leave it").
- "use r50 plate for the partition weights", then "we will keep the class rate."

### Defaults taken
- The 70 faults are the 48 Liquiñe–Ofqui traces of cr-20 `mf_lofs_faults.csv` plus the 22 other arc faults south of 38° S in cr-20 `fault_sources.csv`.
- Per-fault rates are area-weighted means over the fault's triangles. `rel` is the rate over the length-weighted mean of the 70 faults.
- Slip sense is taken from the solution, not from a stated convention: in the stress runs 99.6 % of the area slips along the resolved shear.
- The BEM tables sit in `data/raw/faults/bem/` with dates of 2 Dec, as the hand-over the PLAN asked for.
- Kinematic loading: the Nazca rate 66 mm/yr toward N78E (stanton-yonge_2016 p. 1997); the Antarctic rate from the PB2002 poles in `config/stats.yaml`; locking depth 45 km; Poisson's ratio 0.25.
- Slab geometry: Slab2 to 150 km. South of Slab2 (45.6° S), the last full profile is used.
- The 15 km faults: tips pulled back 1.5 km where they abut, and the four 72° faults cut where they pierce another at depth.
- Root trace: the smoothed main traces (5 km bins, 50 km smoothing). The root starts at 16.5 km and is not joined to the strands; r50 ends at 50 km (stanton-yonge_2016 Table 1, p. 2001).
- Partition trial: rates = `rel` × 1.80 mm/yr, the length-weighted mean class rate, which keeps Σ L·rate. Then the CR_03 rule as written, reading A only.

### Questions for Pablo
- None open; the partition stays on the class rates.

### Requests for other sessions
- Orchestrator: close the PLAN line "BEM tryout" with "BEM weights tried in the CR_03 partition (r50 plate): N(≥ 6) 1.2 of the fit but 0.64 unspent; class rates kept (Pablo, 2 Dec)". The CR brief "redo steps 3 and 4 of CR_03 with it" is done in `trials/bem_partition/` and need not be issued.
- FIG: none. If the paper mentions the BEM, `bem_root_compare.png` and `bem_unspent.png` are the candidates for the supplement.

### Learnings (proposed lines)
- A uniform remote stress makes every fault slip like an isolated crack (rate ≈ τ^1.05 L^0.68). Scenarios that share that loading agree with each other for that reason alone, and their agreement says nothing about a kinematic partition.
- Under plate loading the relative rates of the 15 km faults do not depend on the fault mesh, the subduction mesh or the dipping-base condition (Spearman 0.97–1.00). They do depend on what lies below the faults (a root: 0.92 to 50 km, 0.74 to the slab).
- Mechanical weights put more of the budget on short faults than the class rates do, and SHERIFS leaves that budget unspent. A lower N(≥ 6) from such weights is unspent slip, not a better fit.
- One assembled BEM matrix serves every case that only changes which elements are locked, because a locked element is the same as no element.

### Left to do
- Nothing of the brief.
- The four new BEM tables (root runs) and the two trial folders stay as records.
- Pablo commits psha_chile9, bem_learning (`bem/solver.py`, `tests/test_solver.py`, `examples/lofs_3/`) and faultmesher (`pointcloud.py`, `gmsh_backend.py`, `tests/test_mesh_fault.py`).
