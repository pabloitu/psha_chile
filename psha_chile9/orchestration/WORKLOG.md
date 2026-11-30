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

## Lessons about the way of working (23 Nov)
- Going back upstream after each finding cost more than the findings were worth once the fits were stable; the freeze point ended it.
- Big science questions and small housekeeping points were brought to Pablo with the same weight. Now: science questions to Pablo, housekeeping decided with defaults and listed.
- Reports given only in a session's chat were lost to the orchestrator; reports go in the session file.
- No figure registry existed: figures were settled inside many sessions and recorded nowhere, so FIG_01 redrew old versions. A decision made in a session is written into a file when it is made.
- The orchestrator reads what changed in the repository at every turn, not only the reports it is told about.
