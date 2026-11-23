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

## Lessons about the way of working (23 Nov)
- Going back upstream after each finding cost more than the findings were worth once the fits were stable; the freeze point ended it.
- Big science questions and small housekeeping points were brought to Pablo with the same weight. Now: science questions to Pablo, housekeeping decided with defaults and listed.
- Reports given only in a session's chat were lost to the orchestrator; reports go in the session file.
