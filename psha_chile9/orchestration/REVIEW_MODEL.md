# REVIEW_MODEL: the model config against DECISIONS, and the joins between the stages

A new session (11 Dec); it wrote none of the code. Brief: `orchestration/REVIEW.md`, Phase 2, REVIEW_MODEL. Read: `config/model.yaml`, every `config/*.yaml`, DECISIONS (the four blocks at the top and the sections of the stages), the builders of the three source stages, the hazard job, read-out and combination code. The other Phase 2 sessions were editing configs and code while this one ran; what they had changed by 19:45 is taken into account and named.

## Report REVIEW_03 MODEL

### Mismatches (the main result)

Nothing found changes the hazard of the model: the trees, their weights, the ground-motion set and the combination are what DECISIONS says, and every number passed from one stage to the next arrives unchanged (the joins, below). The mismatches are a tornado row that is not what its name says, one join that breaks with today's STATS edit, a number in DECISIONS that the final run will not give, and settings kept in two files.

1. **The interface tornado row `mags` is not only the two magnitudes, and the final chain cannot rebuild it.** It is the reference branch on `stats-11`, which was fitted on `cat-23`, the base before 6 Dec. Against `cat-27`: Mw differs in 2 events (1575: 8.3 → 9.0; 1751: 9.0 → 8.5), and the interface weight differs by more than 0.01 in 150 events (39 of Mw ≥ 5, 3 of Mw ≥ 7): the four overrides and the Antarctic plane class are in the row too. No config builds a catalogue with the two old magnitudes from `data/raw/`, so a final run "from `data/raw/`" has nothing to read for this row. Its size in `haz-08`: −0.5 to 0.0 % of the total, PGA 475 yr, 25 sites. **Decided by Pablo (11 Dec): out of the final tornado**; removed from `config/model.yaml`.
2. **The Antarctic coupling will not read 0.072 in the final run.** Pablo's rule fixes the product coupling × plate rate (0.0718 × 1.82 = 0.131 cm/yr), not the coupling. `config/stats.yaml` now holds 1.97 cm/yr (the poles corrected today), so the rule gives 0.066. The source is the same: N(≥ 6) 0.0757 per year (0.0751 with the coupling rounded to 0.066), moment 4.56 × 10¹⁸ N m/yr. DECISIONS writes 0.072 in three places (the block of 6 Dec, D-IF-10, the block of 11 Dec: "stays by the rule (0.072)"). No model change; the text should give the coupling with its rate, or the rate N(≥ 6) alone.
3. **A join that breaks with today's STATS edit.** `interface/build.py` line 153 reads the Antarctic list of the row `cut` (the line cut at Mmax) from the rows "construction A" of `fits_geodetic.csv`. REVIEW_03 STATS item 4 takes A, B and C out of that table (done in `stats/geodetic.py` at 19:31). The "seismic" row of the Antarctic holds the same list (b 0.844278, rate 3.601905 on `stats-13`), so the interface build should read that one. Request to SRC.
4. **Stage configs behind the model config.** `config/interface.yaml` points the `hg` row to `stats-16` (8.0 from 1730); the STATS overlay now writes `stats-18` (8.0 from 1570, the decision of 11 Dec). `band125` has no entry under `catalogues` in `interface.yaml`, `inslab.yaml` and `crustal.yaml` (the STATS overlay `stats_band125.yaml`, `stats-19` on `cat-33`, exists). With `config/model.yaml` as edited, each of the three builds stops at `band125` until its entry is there; the tests pass. Requests to SRC and CR.
5. **One setting in two files, nothing checks that they agree** (they do today):
   - crustal ψ options: `model.yaml` `tree.psi` gives the weights, `crustal.yaml` `faults.psi` the branches built;
   - the three scaling laws: `tree.scaling` and `multifault.scaling`;
   - jump rows: `tornado.jump` (the rows) and `multifault.jump_rows` (the rupture sets built);
   - the 20 km thickness row: `tornado.mf_thickness` in `model.yaml` is read by nothing; the row comes from `multifault.thickness_rows`;
   - database rows: `tornado.db` and `faults.rows`; single-fault pads: `tornado.fault_pad` and `faults.pads`;
   - in-slab window patterns: `tornado.pattern` and `inslab.yaml` `pattern.patterns`.
6. **Tornado rows that no config holds.** D-LT-06 says the tornado is a selection from `config/model.yaml`. Eight crustal rows are written by the build alone: `rates_declustered`, `segmented`, `single_fitted`, `single_as_sherifs`, `single_as_u3`, `method_u3`, `scaling_WC1994`, `scaling_HB08`; on the interface `geo08`, `z60_geo08` and the three scaling rows (from `interface.yaml`). Nothing is wrong in them; they are now named in a comment of `model.yaml`.
7. **D-CR-13: "the offshore forearc ... keeps its fit".** The files hold its fit minus three faults whose midpoint lies off the land polygon (Falla Chacao, Mejillones northern section, Santa María): 0.1683 against 0.1728 per year at Mw ≥ 6 (−2.6 %). The faults carry the difference, so no rate is lost or doubled. Text only.
8. **Where the lists end.** Interface lists end at Mmax (9.7). In-slab lists end at Mmax + 0.2 (8.4 in `is-06`); the decision of 11 Dec ends them at Mmax (REVIEW_03 SRC item 1, pending). The crustal class lists also run to Mmax + 0.2 (`crustal.yaml` `fits.taper_end`), which the decision does not name. The rate is the same either way (the tail sits in the last bin).
9. **The tornado table of the model (`haz-12`) mixes runs**: 25 of its 27 crustal rows come from `haz-02` and `haz-03` (sources `cr-20` / `cr-21`, 21 sites), and `db_Bmm` is still in it and in `cr-22`'s `tornado.json`. Known (D-LT-09, REVIEW_03 HAZ item 2); the final run replaces them.
10. **DECISIONS lines now behind the config** (for the orchestrator): D-GMM-03 names `fit65`, `1r`, `gem` as comparisons (out); D-LT-09 keeps "the GEM set" as a ground-motion row (out, 11 Dec); D-IF-16 gives `hg` as 8.0 from 1730; D-IF-10 and the two blocks give 0.072 and 1.80 cm/yr (item 2).
11. **Outside `model.yaml`, in configs I do not edit:**
   - `config/hazard.yaml` `compare.psha8` still reads `../psha_chile8/hazard/out/ref_pga475.csv` (`hazard/tables.py` `compare`); the decision of 11 Dec takes the psha_chile8 comparisons out of the pipeline, and the Phase 2 briefs name only CAT and STATS;
   - `config/fig.yaml` freezes the runs of 1 Dec (`cat-22` / `cat-23`, `stats-11`, `if-05`, `is-04`, `cr-21`), not the model's;
   - `config/compare.yaml` reads `if-05`, `is-04`, `haz-03`, `haz-05` (parked, Q-92);
   - `config/data.yaml` still describes the Antarctic plane at dip 30°; the model's plane (D-CLS-14, dip 15°) is in `catalog.yaml`, DATA's is only the fallback;
   - paths of this machine: SHERIFS and its Python (`crustal.yaml`), pituPLOTS (`inslab.yaml`).

### Done

**1. `config/model.yaml` against DECISIONS, row by row.** "ok" means the config, DECISIONS and the manifests of the model's runs (`if-08`, `is-06`, `cr-22`) agree. Weights are equal inside a set unless given.

| family | key | config | DECISIONS | verdict |
|---|---|---|---|---|
| interface | tree: rate model | seismic / moment-constrained, 0.5 / 0.5 | D-IF-01 | ok |
| interface | tree: coupling | 0.8, fixed | D-IF-02 | ok |
| interface | tree: (a, b) under seismic | 5th / fit / 95th at 0.185 / 0.63 / 0.185 | D-IF-07, D-LT-04 | ok |
| interface | tree: scaling | Strasser / Allen–Hayes, 0.5 / 0.5 | D-IF-05 | ok |
| interface | tree as built | 4 branches (0.0925, 0.315, 0.0925, 0.5) × 2 relations, 8 files | D-IF-03, D-IF-12 | ok |
| interface | reference path | full margin, seismic, full catalogue, own b, tapered, fit, whole sequences, bottom 50 km, aspect 1, pad 0.2 | D-IF-03, 04, 06, 08, D-STA-08, 10 | ok |
| interface | row: six master units | `master_own` | D-IF-03, D-IF-16 | ok |
| interface | rows: coupling 0.7, 0.9 | `geo07`, `geo09` against `geo08` | D-IF-02 | ok |
| interface | row: cut at Mmax | `cut` | D-IF-04 | ok; join 3 above |
| interface | rows: other uncertainty methods | `nb_p05/p95`, `poisson_p05/p95` | D-STA-08 | ok |
| interface | rows: declustered fits | `decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer` | D-STA-07, D-IF-08 | ok |
| interface | rows: Mmax pad 0, 0.4 | `pad00`, `pad04` | D-STA-10 | ok |
| interface | rows: bottom 60 km | `z60`, `z60_geo08` | D-IF-16 | ok |
| interface | row: aspect 2 | `ar2` | D-IF-06 | ok |
| interface | rows: upper end + 2 σ, budget from 10 km | `h_upper_2s`, `budget_10km` | D-IF-13 | ok |
| interface | rows: scaling | Strasser, Allen–Hayes, Thingbaijam (from `interface.yaml`) | D-IF-05, 11 Dec | ok |
| interface | row: NonLinLoc | `nll` | D-LT-09, 11 Dec | ok |
| interface | row: band ± 20 km | `band20` | D-LT-09 | ok |
| interface | row: band ± 12.5 km | `band125` | 11 Dec | **added**; needs `interface.yaml` |
| interface | row: old magnitudes | `mags` **removed** | D-IF-16; out (Pablo, 11 Dec) | mismatch 1, settled |
| interface | row: Hakimhashemi–Grünthal | `hg` | D-IF-16; 11 Dec: 8.0 from 1570 | ok in `model.yaml`; `interface.yaml` behind (4) |
| interface | count | 29 rows in `if-08`; 29 after the edit (`band125` in, `mags` out) | 29 (D-IF-16) + 1 − 1 | ok |
| interface | Antarctic coupling | not in `model.yaml`; by the rule in `interface.yaml` | D-IF-10, 11 Dec | **mismatch 2** (the number) |
| in-slab | tree: (a, b) | 5th / fit / 95th at 0.185 / 0.63 / 0.185; 3 paths | D-IS-09, D-LT-08 | ok |
| in-slab | reference path | full rates, whole sequences, nearest-neighbour pattern, tapered, pad 0.2, three slices, zone to the STATS fraction, Strasser intraslab, no crop | D-IS-01 to 10, D-STA-13 | ok |
| in-slab | rows: (a, b) 5th, 95th | `ab_p05`, `ab_p95` (and `ab_set`) | D-IS-09 | ok |
| in-slab | rows: declustered rates | nearest neighbour and the three windows | D-IS-05, D-STA-07 | ok |
| in-slab | rows: uncertainty methods | `unc_nb`, `unc_poisson` against `ab_set` | D-STA-08 | ok |
| in-slab | rows: window patterns | three | D-STA-13 | ok |
| in-slab | rows: cut, pad 0 / 0.4 | `shape_trunc`, `pad_00`, `pad_04` | D-STA-09, 10 | ok |
| in-slab | rows: one layer, zone limit 0.65 | `layers_one`, `lsd_065` | D-IS-05, 9 Dec | ok |
| in-slab | row: Allen–Hayes intraslab | `msr_AllenHayesIntraslab` | D-IS-10, 11 Dec | ok |
| in-slab | row: from 50 km down | `crop_from50` | D-IS-13, 11 Dec | ok |
| in-slab | rows: catalogue | `cat_nll`, `cat_band20`; `cat_band125` **added** | D-LT-09, 11 Dec | needs `inslab.yaml` |
| in-slab | count | 22 in `is-06` (with the base row and `ab_set`); 23 with `band125` | D-LT-09 | ok |
| crustal | tree: linkage | multi-fault alone | D-CR-11 | ok |
| crustal | tree: method | SHERIFS / inversion, 0.5 / 0.5 | D-CR-17, 9 Dec | ok |
| crustal | tree: ψ under SHERIFS | 0.6 / 0.8 / 1.0 | D-CR-12 | ok |
| crustal | tree: scaling | Le2010 / WC1994 / HB08 | D-CR-17 | ok |
| crustal | tree as built | 12 paths: SHERIFS 9 × 1/18, inversion 3 × 1/6 | D-CR-14 | ok |
| crustal | tree sets `fault_pad`, `fshape` (single faults) | **removed** | D-CR-11: single faults are a row | were stale |
| crustal | reference path | full rates, nearest-neighbour pattern, SHERIFS, ψ 0.8, Le2010, 15 km, jump 15 km with the Coulomb filter | D-CR-12, D-CR-17, D-STA-13 | ok |
| crustal | reference keys `shape`, `pad`, `system`, `db`, `thickness` | **removed** (read by nothing; fixed in `crustal.yaml`) | D-STA-09, 10, D-CR-07, 11, 12 | were stale |
| crustal | rows: window patterns, cut, class pad 0 / 0.4 | 3 + 1 + 2 | D-STA-13, 09, 10 | ok |
| crustal | rows: ψ 0.6, 1.0 | `psi060`, `psi100` | D-CR-12 | ok |
| crustal | rows: single-fault pad 0.2, 0.4 | against `segmented` | D-CR-11 | ok |
| crustal | row: database B ("CSN") | `db_B`; `Bmm` out | D-CR-07, 9 Dec | ok in config; `cr-22` still holds `db_Bmm` |
| crustal | row: no faults | `no_faults` | D-CR-13, D-LT-07 | ok |
| crustal | rows: thickness 20 km, jump 10 / 20 km, no filter | 4 rows | D-CR-12, D-CR-17 | ok; `mf_thickness` not read (5) |
| crustal | rows: catalogue | `cat_nll`, `cat_band20`; `cat_band125` **added** | D-LT-09, 11 Dec | needs `crustal.yaml` |
| crustal | rows: inversion without the implied coupling, ψ 0.6 / 0.8 / 1.0 | `u3_free` **added** | 11 Dec | the build does not read it yet (CR) |
| crustal | rows written by the build alone | 8 rows (mismatch 6) | D-CR-02, 11, 14, 19 | in DECISIONS, not in config |
| crustal | kernel n = 5 | no row | 11 Dec: "no tornado row" | ok |
| ground motion | the model | `proposed` | D-GMM-01 | ok |
| ground motion | `proposed` | interface Parker SA (SA_S), Abrahamson–Gülerce SAM, Zhao 2016, 1/3; in-slab Parker SA (SA_S), Zhao 2016, 1/2; crustal four NGA-West2, 1/4 | D-GMM-01, 02 | ok; the rule's run `gmm-05` gives the same sets |
| ground motion | `csn_exact` | Table 27: interface five at 0.2; in-slab 0.34 / 0.34 / 0.32; crustal Arteta | D-GMM-03 | ok |
| ground motion | `csn_nga` | the CSN's subduction models, our crustal | D-LT-09 | ok; a GMM row |
| ground motion | `fit` | the old fitted set | D-LT-09 "for the record" | ok; a GMM row |
| ground motion | `csn` | the CSN's set without Contreras & Boroschek | dropped as a row (D-LT-09) | kept: `config/compare.yaml` and `compare/csn.py` read it |
| ground motion | `fit65`, `1r` | **removed** | dropped (D-LT-09) | were stale |
| ground motion | `arteta` | **removed** | Q-32; read by no run | was stale |
| ground motion | `gem` | **removed** | out (11 Dec) | done; `hazard.yaml` `gmm_rows` already `[csn_nga, fit]` |
| ground motion | truncation | 3 σ | D-GMM-05, 9 Dec | ok |

Other configs against DECISIONS, the values the joins depend on: distances 600 / 500 / 300 km, point-source distance 100 km, Vs30 800, levels 0.001–10 g, `strict` false, tornado Mmin 5.5 for interface and in-slab, the 10 % line (`hazard.yaml`; D-HAZ-01 to 06, D-LT-01): ok. Historical steps, fit floor 5.0, pad 0.2 and the arc's 0, (a, b) at Mw 8.8 or Mmax − 0.3, in-slab from 1964, crustal from 1976 with 7.5 from 1905, the 30-event rule for b, master limits, μ 30 GPa, 6.6 cm/yr, couplings 0.7 / 0.8 / 0.9, σ 0.286 (`stats.yaml`; D-STA-03 to 12, D-IF-01, 02): ok.

**2. The joins**, measured on the runs of the model (`trials/review2/model/joins.py`, `extra.py`; logs beside them). Read-only on `runs/`.

- **Which run read which.** `cat-27` ← `cat-26`, `data-09`; `stats-13` ← `cat-27`; `if-08`, `is-06`, `cr-22` ← `stats-13` (and `cat-27`, `data-09`); the catalogue rows ← `stats-14` (`cat-29`), `stats-15` (`cat-30`), `stats-16` (`cat-27`); `gmm-04` ← `cat-27`; `haz-08` ← `if-07`, `is-06`, `cr-22`; `haz-12` ← `if-08`. The eight tree files of `if-07` and `if-08` are byte-identical. One exception: `mags` ← `stats-11` ← `cat-23` (mismatch 1).
- **STATS → interface.** The margin list in the file against `fits.csv`: N(≥ 5) 29.27452, N(≥ 6) 3.22967, N(≥ 7) 0.35626, N(≥ 8) 0.03911, equal to the last digit; the list ends at Mmax 9.7. The 5th and 95th pairs: N(≥ 8.8) 0.004294 and 0.009029 against 0.004290 and 0.009030. Moment of the seismic list 6.0709 × 10²⁰ N m/yr (STATS 6.0710). The moment-constrained list: 8.5337 × 10²⁰ = 0.8 × 30 GPa × 538 743 km² × 6.6 cm/yr, the budget of STATS; below Mw 8.5 it is the seismic list (to 7 × 10⁻⁶). Units: Pa, m², m/yr, N m; rates per year; bin centres from 5.0. The Antarctic list: 0.072 × μ A v with A 116 012 km² and v 1.82 cm/yr, N(≥ 6) 0.0757, the same in the four branches. Relation, rake 90° and aspect 1 are in every file.
  - The budget's area (538 743 km²) is 1.1 % above the surface of the complex fault as built (532 944 km²). Rates do not depend on it.
  - The Antarctic rows of `fits_geodetic.csv` carry a column `chi` of 0.7 / 0.8 / 0.9 that does not apply to them (one budget, at the placeholder 0.5); the interface build picks the row labelled 0.8 and rescales it, which is right.
  - `interface/mfd.py` and `build.py` take σ 0.286, the ± 2 σ cut, the fit floor and the Slab2 dip file from `config/stats.yaml` as it is now, not from the settings copied into the STATS run. The same in one chain; different if `stats.yaml` is edited between the two stages.
- **STATS → in-slab.** The 17 890 point sources summed against the two fits: N(≥ 5) 34.27261 / 34.27261, N(≥ 6) 2.33159 / 2.33158, N(≥ 7) 0.15367 / 0.15366; the nest (215 sources) 3.46017, 0.21182, 0.00934, equal. Hypocentre weights and nodal-plane weights add up to 1 in every source; every hypocentre lies between the upper and lower depth. The in-slab weights of the events are computed the same way in STATS and in IS (class weight × sub-class × inside the area).
  - The (a, b) pairs of the in-slab come from a routine in IS; STATS writes pairs for the interface only. On the margin row the two routines give a 6.3152 / 6.3137 and b 0.98812 / 0.98816 (5th): close, not the same. REVIEW_03 SRC item 1 (one routine) covers it.
- **STATS → crustal.** Background of a tree path, 20 725 sources: Mw 5.0–5.9 6.44069 against the four class fits 6.44068; from Mw 6 only the offshore forearc is left, its fit minus three faults (mismatch 7). On the inversion paths the Liquiñe–Ofqui region keeps the Mw 6.0 bin (D-CR-18): 0.0128 per year more in that bin. The no-faults row holds the four fits (0.66777 / 0.66778 at Mw ≥ 6).
- **Sources → `tree.json` / `tornado.json` → OpenQuake.** The trees of `haz-08`: 8, 3 and 12 source paths with the weights of `tree.json`; the crustal tree runs as two jobs (SHERIFS paths, inversion paths), each a share 0.5, and the joined weights are those of `tree.json`. The 60 row jobs hold the paths and weights of `tornado.json`. Job files: distances 600 / 500 / 300 km, truncation 3, investigation time 1 yr, Mmin 5.5 in the interface and in-slab rows and none in the trees and the crustal rows (the files start at 5.0), as D-HAZ-02 and 03.
- **Ground motion.** The set in the row jobs is `proposed` with 1/3, 1/2, 1/4; the trees ran the union of the sets with each model once and the set is read out by its models. The rule's run (`gmm-05`) gives the same sets as the config (`sets.csv`, `same_as_model` true in the three lines).
- **Weights in rate space.** From the datastores of `haz-08` I read the realizations of `proposed` (24, 6 and 48), checked their source-path weights against `tree.json`, and combined them with my own lines: the mean of the three families, 1 − Π(1 − mean PoE), is within 4 × 10⁻⁶ of `tables/hazard.csv` at 50 site-periods (PGA, 475 and 2475 yr). At Santiago, Antofagasta and Concepción the 6 912 joint realizations give the table's mean, 5 % and 95 % (0.6732, 0.5301, 0.8368 g at Santiago), and the mean over the joint tree equals the product of the family means to 10⁻¹⁴.

**3. `config/model.yaml` edited.**
- crustal: tree sets `fault_pad` and `fshape` out; reference keys `shape`, `pad`, `system`, `db`, `thickness` out (a comment says where those fixed choices live); tornado: `cat` + `band125`, new `u3_free: [0.6, 0.8, 1.0]`; comments.
- in-slab: `cat` + `band125`.
- interface: `catalogue` + `band125`, − `mags` (Pablo's decision, below); the comment of the catalogue rows without run ids, `hg` as 8.0 from 1570.
- ground motion: sets `fit65`, `1r`, `gem`, `arteta` out; the header says what each remaining set is for.
- After the edit (`trials/review2/model/after_edit.py`): interface tree and in-slab tree unchanged; in-slab 23 rows; ground-motion sets `fit`, `csn`, `proposed`, `csn_exact`, `csn_nga`; GMM rows `csn_nga` and `fit` for interface and in-slab, none for crustal; `band125` missing in the three stage configs.
- Tests of the five stages that read the file: 62 pass, 2 fail in `tests/test_crustal.py` (`u3.system()` has a new argument `mtop` from the CR session's edit in progress; not from the config).

### Outputs (run ids, paths)
- `config/model.yaml` (edited). No run.
- `trials/review2/model/joins.py`, `joins.log`; `extra.py`, `extra.log`; `after_edit.py`, `after_edit.log`; `tests.log`. Trial, not used by the pipeline.

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- The interface tornado row `mags` (1575 and 1751 at their magnitudes before D-CAT-26) leaves the final tornado. Asked: drop it, or build a catalogue twin for it? Pablo, 11 Dec: "Yes, drop it". Its size stays citable from `haz-08` (−0.5 to 0.0 % of the total, PGA 475 yr), with the note that the row was the whole base of before 6 Dec.

### Defaults taken
- `hg` stays an interface row only (D-IF-16); not added to the in-slab and crustal catalogue rows.
- `band125` is a catalogue row in the three families, as `band20`.
- The key of the new crustal rows is `u3_free`, after the `_free` tag that `crustal/u3.py` now puts in the name of such a branch.
- `mf_thickness` left in the crustal rows though nothing reads it (mismatch 5).
- Sets `fit` and `csn` kept: a GMM row and the COMPARE stage read them.
- No run ids in the comments of `model.yaml`; they belong to the stage configs.
- I ran the tests of the stages that read `model.yaml`, once, after the edit.

### Questions for Pablo
- None open. The one question (the row `mags`) is answered: see "Decisions with Pablo".

### Requests for other sessions
- **SRC** (`config/interface.yaml`, `config/inslab.yaml`, `src/psha9/interface/`, `src/psha9/inslab/`):
  - `interface.yaml` `catalogues`: `hg` to the new STATS run of `stats_hg.yaml` (`stats-18`) with the name "8.0 from 1570"; a new `band125` (`stats-19`, name as `band20`'s with ± 12.5 km); the entry `mags` out (no row reads it now; it points to `stats-11`);
  - `inslab.yaml` `catalogues`: `band125: {stats: runs/stats/stats-19, catalog: runs/catalog/cat-33}`; a label for `band125` in `inslab/build.py` `VALUE` (else the row's value reads "band125");
  - `interface/build.py` line 153: the Antarctic list of the cut shape from the "seismic" row, not "construction A" (mismatch 3);
  - the settings of STATS that IF reads from `config/stats.yaml` (σ, cut, floor, dip file): read them from the STATS run's `run.yaml`, or leave and say so.
- **CR** (`config/crustal.yaml`, `src/psha9/crustal/build.py`): `catalogues.band125` (`stats-19`, `cat-33`, a label); the rows of `tornado.u3_free`, measured against `method_u3`; read the thickness row, the jump rows, ψ and the laws from `model.yaml` or drop the copies in `crustal.yaml` (mismatch 5); say whether the class lists should end at Mmax as the other two families (mismatch 8); the two failing tests.
- **STATS**: blank the `chi` column on the Antarctic rows of `fits_geodetic.csv`; write the (a, b) pairs for every unit if SRC is to use one routine.
- **HAZ**: `hazard.yaml` `compare.psha8` and `tables.compare` (mismatch 11); the label of `mags` in `hazard/figs.py` line 80 can go; the rows of the next run from `model.yaml` as edited: interface 29 (`band125` in, `mags` out) and the two GMM rows, in-slab 22 besides the base row and the two GMM rows, crustal 30 besides the base row (27 of `cr-22` less `db_Bmm`, plus `cat_band125` and three `u3_free`).
- **Orchestrator, DECISIONS**: `mags` out of D-IF-16 and of the 29 rows of the model block (Pablo, 11 Dec: "Yes, drop it"; with `band125` the count stays 29); the lines of mismatch 10; the Antarctic coupling written with its plate rate (0.072 at 1.82 cm/yr is 0.066 at 1.97) or as N(≥ 6) 0.076 per year; D-CR-13's offshore forearc (fit minus three coastal faults); D-LT-06 (some rows come from the build, mismatch 6).
- **Orchestrator, final-run brief**: the order of the catalogue rows: the twins `cat-29`, `cat-30`, `cat-33` and their STATS overlays (`stats_nll`, `stats_band20`, `stats_band125`, `stats_hg`) before the three source builds; `crustal.build --cat <row>` for `nll`, `band20`, `band125` before the crustal run; no `mags` row.
- **FIG**: `config/fig.yaml` freezes the runs of 1 Dec.

### Learnings (proposed lines)
- A tornado row is the reference rebuilt with one setting changed, in the same chain. A row that reads an old run carries every change since that run.
- A number that a rule gives (the Antarctic coupling) is written in DECISIONS with the input it depends on, or not at all; the rule is the decision.
- A setting has one file. Where a stage config repeats a list of `model.yaml`, the build should read one and check the other.
- A stage that imports another stage's module reads that stage's config as it is now, not the settings of the run it reads.

### Left to do
- When SRC and CR have added their entries: run `trials/review2/model/after_edit.py` again; it prints the rows of each family and any catalogue row still missing in a stage config.
- Nothing else for this brief.
