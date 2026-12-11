# WORKLOG

The record of how the model got here: sessions, runs and where the reasoning is kept. Nothing here is a rule; rules are in `DECISIONS.md`.

## Where the history is
- Full decisions with reasons, numbers, Pablo's words and dates, as of 23 Nov: `orchestration/archive/DECISIONS_full_2026-11-23.md`.
- Replaced rules: `orchestration/DECISIONS_history.md`.
- Briefs and reports: `orchestration/archive/` (DATA_1–4, CAT_1–4, STATS_1–5).
- Trials, not used by the pipeline: `trials/<topic>/`.

## Sessions and runs
| date | session | run | result |
|---|---|---|---|
| 18 Nov | design | – | psha_chile9 set up; DECISIONS consolidated from psha_chile8 |
| 19 Nov | SETUP_01 | – | references, environment `psha9`, porting map |
| 19 Nov | DATA_01 | `data-07` | geometry frozen in `data/raw/shapes/` |
| 20 Nov | CAT_01 | `cat-02` | sources, matching, magnitudes |
| 20 Nov | CAT_02 | `cat-04` / `cat-05` | classification, Mw ≥ 8 rule, 30 literature rows |
| 20 Nov | CAT_03 | `cat-06` / `cat-07` | Pica 1768, 1821; seven segments |
| 20 Nov | STATS_01–03 | `stats-01` to `stats-04` | completeness, fits, declustering, planes, depth model |
| 21 Nov | DATA_03 | `data-08` | seven segments, all families to 15.5° S, arc and backarc edge, basemaps |
| 21–22 Nov | CAT_04 | `cat-08` … `cat-15` / `cat-16` | class calibration (± 15 km band, near-pass rule, no rounding), reported depth errors |
| 22 Nov | STATS_04–05 | `stats-05`, `stats-06` | everything on the final catalogue |
| 22 Nov | DATA_02 | – | publication records, A on CHAF for San Ramón, restricted data |
| 22 Nov | – | – | freeze point; DATA_04 first deferred |
| 23 Nov | DATA_04 | `data-09`, `cat-17` | Vs30 800, Natural Earth outline, data audit; `cat-17` = `cat-16` |
| 23 Nov | STATS_06 | `stats-07` (A, B, C), `stats-08` (H, box), `stats-09` (H, Gaussian) | moment budget; moment-constrained branch on both geometries |
| 23 Nov | orchestrator | – | documents cleaned to the final rules |
| 23–24 Nov | METHODS_01 | – | four method notes; every rule reviewed with Pablo; fixes into DECISIONS, changes into the final-run list |
| 24 Nov | FIG_01 | – | plotting module and 47 figures; rejected: the brief had the figures redesigned from old scripts |
| 24–26 Nov | FIG_02 part A | – | figure audit: 820 images in 63 topics, picks by Pablo; a few figures redrawn on request |
| 26–27 Nov | STATS_07 | `stats-10` | uncertainty of the fits: three methods as tornado rows, whole sequences the reference |
| 26 Nov | CAT_5 | `cat-18`–`cat-21` | alternative catalogue with NonLinLoc depths (superseded by `cat-24` / `cat-25`) |
| 26–30 Nov | CR_01 | `cr-01`–`cr-20` | crustal sources published: multi-fault by the original SHERIFS and by a UCERF3-form inversion (audited blind, annealed, implied coupling) |
| 27 Nov | CAT_06 | `cat-22` / `cat-23`, `cat-24` / `cat-25` | final catalogue and its NonLinLoc row |
| 27 Nov | STATS_08 | `stats-11`, `stats-12` | final fits and the NonLinLoc row; base closed |
| 27–28 Nov | IF_01 | `if-01` (failed), `if-02`, `if-03` | interface sources published |
| 27 Nov | IS_01 | `is-01`, `is-02`, `is-03` | in-slab sources published; n = 3 |
| 27–29 Nov | FIG_03 | – | base figures final, 63 approved, registry |
| 29 Nov | CAT_08 | – (trial, overlay) | Antarctic interface against a plane, for the next base update |
| 30 Nov | IF_02 | `if-04` | moment-constrained lists cut at cap + 0.5 σ (GEM); segments fail the Mw ≥ 7.5 record on 32–23.3° S, kept as a limitation |
| 30 Nov–1 Dec | HAZ_01 | `haz-01`, `haz-02` | hazard harness on rs1 and rs28; tornado at 21 sites; the tree pruned by its verdicts (D-LT-08) |
| 1 Dec | review (project conversation) | – | declustering: literature review; rates from the full catalogue, declustering for the pattern only |
| 1 Dec | IS_02, IS_03 | – (trials) | spatial patterns tested on later events: nearest neighbour alone in both families |
| 1 Dec | IF_03, IS_04, CR_02 | `if-05`, `is-04`, `cr-21` | the trees after the tornado; coupling analysis and single-fault rows |
| 1 Dec | HAZ_02 | `haz-03`, `haz-04`, `haz-05` | the model at 21 sites for three ground-motion sets; strip timing; the PGA grid started |
| 1 Dec | CR_03 | – (trial) | slip rate partitioned across all faults by orientation: 1.40 of the fit at 3 mm/yr |
| 2 Dec | HAZ_02 (grid) | `haz-05` | the PGA grid for three sets, maps; the maximum traced to the moment-constrained segments |
| 2 Dec | GMM_01 | `gmm-01` | the ground-motion fit on the final catalogue |
| 2 Dec | BEM_01 | – (trial; data in `data/raw/faults/bem/`) | BEM slip rates with kinematic loading as partition weights; unspent share rises; class rates kept |
| 2 Dec | CSN_01 | `runs/compare/csn-01` | the CSN model downloaded and run on our setup; ours 1.6–1.9 × theirs on the coast, from the sources |
| 2–3 Dec | HAZ (comparison) | – (trials `interface_bridge`, `pruned_tree`, `inslab_coast`, `scaling_chile`) | the interface against the CSN factor by factor; scaling relations tested on Chilean slip models; interface pruned (D-IF-05, D-IF-14); in-slab above 50 km as a row |
| 3 Dec | CAT (CSN magnitudes) | – (report) | their magnitudes lower our rates through conversions near Mw 5; 1751 entry error found |
| 3 Dec | IF_04 | `if-06` | the interface tree pruned |
| 3 Dec | CAT (dossier) | – (`docs/methods/CATALOGUE.md` §4) | four homogenisations compared; 1730 checked; overrides prepared |
| 3–4 Dec | HAZ | `haz-06`, `haz-07` | the pruned model at the sites and its tornado; seg3 analysed; rs80 environment built |
| 4 Dec | CSN (addendum) | – | the largest limits of CSN_01: their model has no in-slab below the interface |
| 2–3 Dec | FIG | – | crustal block closed with the figures as drawn |
| 4–5 Dec | IS_05 | `is-05` | the kernel calibrated on Mw ≥ 5.5–6.5 targets; n 7, power 2.0, floor 2.5 km |
| 4–6 Dec | IF_05 to IF_12 | – (trials `segment_rule`, `interface_audit`, `master_segments`) | segmentation explored and closed; full margin alone; Antarctic coupling 0.12 |
| 5 Dec | GMM_02 | `gmm-03` | Contreras & Boroschek 2015 implemented; residual decomposition; sets `proposed`, `csn_exact` |
| 5 Dec | CAT (note) | – | 1647 rows; coarse historical points; references |
| 6 Dec | CAT_09, STATS_09 | `cat-26` / `cat-27`, `cat-28` / `cat-29`, `stats-13`, `stats-14` | base update: overrides 1751, 1575, 1647; Antarctic class; NonLinLoc twins |
| 6 Dec | CAT_10 | `cat-30`, `stats-15` | interface band ± 20 km, a bound: shallow in-slab −24 % at Mw ≥ 5 |
| 6 Dec | CAT_11 | – (trial `class_certainty`) | NonLinLoc does not make the shallow in-slab or forearc weights firmer (Q-99 closed) |
| 6 Dec | IF_13 | `if-07`, then `stats-16`, `if-08` | interface on the new base; Antarctic coupling 0.072; the `hg` row added (`if-08`) |
| 6 Dec | IS_06 | `is-06` | in-slab on the new base; rows `crop_from50`, `cat_nll`, `cat_band20` |
| 6 Dec | CR_04 | `cr-22` | crustal on the new base; fits within their spread |
| 6 Dec | METHODS_02 (in each session) | – | method notes of the interface, in-slab, crustal and ground motion; base notes updated |
| 6 Dec | HAZ_03 | `haz-08` | trees and tornado at 25 sites; Huasco coast 1.54 g, Fray Jorge coast 1.46 g (PGA 475 yr) |
| 6–7 Dec | HAZ_03 addendum | `haz-09` | the grid, three IMTs, 475 and 2475 yr; datastores on rs80 |
| 7 Dec | HAZ (trial) | – (`trials/nov2025_model/`) | Nov 2025 model exported to grids; faults add +19 to +49 % now against +45 to +126 % then |
| 9 Dec | Pablo with Sergio Ruiz | – | outcomes in DECISIONS (9 Dec block) |
| 9 Dec | HAZ | `haz-10` (rs80) | crustal background without faults on the grid |
| 9 Dec | HAZ_04 | `haz-11` (rs28, overnight) | disaggregation at the 25 sites and key rows |
| 9 Dec | orchestrator | – | DECISIONS, QUESTIONS, PLAN, STATUS, WORKLOG brought to 9 Dec; current runs listed in STATUS |

## Lessons about the way of working (23 Nov)
- Going back upstream after each finding cost more than the findings were worth once the fits were stable; the freeze point ended it.
- Big science questions and small housekeeping points were brought to Pablo with the same weight. Now: science questions to Pablo, housekeeping decided with defaults and listed.
- Reports given only in a session's chat were lost to the orchestrator; reports go in the session file.
- No figure registry existed: figures were settled inside many sessions and recorded nowhere, so FIG_01 redrew old versions. A decision made in a session is written into a file when it is made.
- The orchestrator reads what changed in the repository at every turn, not only the reports it is told about.
