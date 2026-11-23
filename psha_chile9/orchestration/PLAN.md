# PLAN

## Part 1: how we work
- [x] Design, rev. 4 (18 Nov)
- [x] Skeleton of psha_chile9 (18 Nov)
- [x] DECISIONS consolidated with Pablo, every section (18 Nov): 135 rules, history apart
- [x] LEARNINGS cleaned with Pablo (18–19 Nov)
- [x] FIGURE_STYLE merged (18 Nov)
- [x] References merged into `refs/` and `docs/REFERENCES.md` (SETUP_01, 19 Nov; 87 PDFs, 117 keys; missing citations open)
- [x] Environment `psha9` and `config/hosts.yaml` set up by Pablo (19 Nov; D-ENV-01, D-HAZ-09)
- [x] Porting map `docs/PORTING_MAP.md` (19 Nov)
- [x] Handoff to the new orchestrator conversation: `orchestration/HANDOFF_part2.md`, project doc `claude/HANDOFF_psha_chile9_part2.md` (19 Nov)

## Part 2: methods and the step-by-step plan
- [x] Classification method note `docs/methods/CLASSIFICATION.md` (18 Nov); to revise to D-CLS-03, 06, 08, 09 (orchestrator)
- [x] DATA_01 (19 Nov): geometry frozen in `data/raw/shapes/`, run `runs/data/data-07`
- [x] Review of the input data by the orchestrator (20 Nov): findings in brief DATA_02
- [x] DATA_02 (22 Nov): README, CHANGES, CHANGES_faults, CATALOGUE_README; A on CHAF for San Ramón; B and MASCSN26 in `data/restricted/`; scripts archived
- [x] DATA_04 and data audit (23 Nov): `data-09`, `cat-17` (= cat-16), Natural Earth outline, B renamed, flatfiles in `data/raw`; DATA finished
- [ ] After STATS_06: the orchestrator cleans DECISIONS, QUESTIONS, STATUS, PLAN and writes the method notes; no sessions, no reruns
- [x] CAT_01 (20 Nov): steps C1–C6, run `cat-02`
- [x] CAT_02 (20 Nov): classification, Mw ≥ 8 rule, the 52 moved events, 30 literature rows; runs `cat-04` (build) and `cat-05` (classified)
- [x] CAT_03 (20 Nov): literature (Pica 1768, 1821 Mw 7.0, references) and the segmentation; runs `cat-06` / `cat-07`; the rest in Q-80
- [x] STATS_01 (20 Nov): declustering, completeness, reference fits; `stats-01` on `cat-05`, update `stats-02` on `cat-07` (current)
- [x] STATS_02 (20 Nov): declustered fits, pad tables → `stats-03`; nearest neighbour the declustered reference, ESHM20 b rule, crustal 7.5 step from 1905 (decided; in the code at the next update run)
- [x] STATS_03 (20 Nov): nodal planes (two types per class, one plane each), crustal cell classes, in-slab depth model (catalogue only) → `stats-04`
- [x] Segment limits decided in CAT_03 (20 Nov): 15.5 | 19.1 | 23.3 | 26 | 29.9 | 32 | 37 | 45.55° S, perpendicular to the trench (D-IF-03)
- [x] DATA_03 (21 Nov): seven segments, every family to 15.5° S, Pablo's arc and backarc edge, new basemaps → `data-08` (106 checks, no failure)
- [x] STATS_04 (22 Nov): `stats-05` on `cat-08` / `data-08`, everything in one run; all checks pass; arc planes split at 19.1° S
- [x] STATS_05 (22 Nov): `stats-06` on `cat-16`; nothing moved beyond the spread (forearc +16 %, from the unrounded weights)
- [ ] STATS_06 (written): moment rates and the geodetic branch (T7; Q-11, Q-16, Q-53, Q-56) → `stats-07`
- [x] Upstream questions closed (22 Nov): Q-27, Q-71, Q-76, Q-78, Q-80 (limitations, D-CAT-24); freeze point D-ORC-05
- [x] CAT_04 (21 Nov): calibration → `cat-08` on `data-08` (band ± 15 km, sharp end, near-pass rule, sharp crustal / in-slab boundary, shares kept); the ocean event was 1918 Copiapó (overrides rows)
- [x] Final catalogue (CAT_04, 22 Nov): `cat-15` / `cat-16`, reported depth errors, no rounding, 1918 and Acarí rows
- [ ] Method notes by the orchestrator, from the decisions and reports: DATA, CATALOGUE (sources, matching, locations and depths, magnitudes, from the rules table of CAT_01 c), STATS before STATS_02
- [ ] Then IF, IS, CR (in parallel), GMM, HAZ, FIG
- HAZ to port: a status command (job running or stale, phase preclassical / classical, progress or waiting), nothing written

## Open questions by session (QUESTIONS.md), after the freeze
- STATS_06 (running): Q-11, Q-12 (after Q-11), Q-13 (part), Q-16, Q-53, Q-56.
- IF: Q-73; the tree options of Q-15.
- IS: Q-57, Q-58.
- CR: Q-17 to Q-24, Q-28, Q-34, Q-35, Q-62 to Q-65, Q-70.
- GMM: Q-30 to Q-32 (co-authors).
- HAZ: Q-33, Q-47, Q-66.
- Catalogue: only Q-84 (Potin σ, if Sergio Ruiz answers).
- Co-authors, send early (tree weights only): Q-13, Q-14, Q-15, Q-17, Q-18, Q-30, Q-31, Q-32.
