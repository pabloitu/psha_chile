# STATUS (13 Dec)

**Nothing runs until every note is validated** (DECISIONS, "One final run, after every note is validated", 13 Dec). Present results (`final-2026-12` + `cr-25`; `haz-18`, `haz-19`, `haz-20`) are for drafting only. Changes are collected in that block (first: crustal buffers); then all are implemented with tests and the model runs once.

## Current runs: the model (final run, tag `final-2026-12`, plus the crust again)
| stage | run | note |
|---|---|---|
| DATA | `data-11` | |
| catalogue | `cat-34` (built), `cat-35` (classified) | twins `cat-37` (NonLinLoc), `cat-38` (± 20 km), `cat-39` (± 12.5 km) |
| statistics | `stats-18` | rows `stats-19` (NonLinLoc), `-20` (± 20 km), `-21` (± 12.5 km), `-22` (Hakimhashemi–Grünthal, 8.0 from 1570) |
| interface | `if-10` | |
| in-slab | `is-08` | |
| crustal | `cr-25` (building 13 Dec 00:37) | thickness by fault group (arc 15, forearc 30 capped by Slab2, backarc 20, Fagnano 15 km); replaces `cr-24` |
| ground motion | `gmm-06` | sets as `config/model.yaml` |
| hazard, 25 sites | `haz-18` (crustal jobs, rs80) + interface and in-slab jobs of `haz-14` | replaces `haz-14` once combined |
| hazard, grid | `haz-19` (crustal jobs, rs1 and rs28) + interface and in-slab jobs of `haz-16` | replaces `haz-16` once combined |
| hazard, disaggregation | `haz-20` (to send, after `haz-18`) | `haz-15` (old crust) still running, fetched for the record |
| grid without faults | `haz-17` | not rerun |

Superseded and kept: `cr-24`, `haz-14`, `haz-16` (their interface and in-slab jobs are reused, checksums in `logs/final2/checksums.log`), everything before the final run.

## Running tonight
- `cr-25`, then `logs/final2/send.sh` sends `haz-18` and `haz-19` by itself when the crust is done and the VPN is up. If pansito disconnects, the jobs keep running on the servers.
- `haz-15` on the servers (69 of 585 jobs left at 00:27).
- AUDIT_MATCH_01 (blind audit of the merged catalogue), if started: `orchestration/AUDIT_MATCH.md`.

## Tomorrow (FINAL_02, "Left to do")
1. Fetch `haz-15`, `haz-18`, `haz-19`; combine; compare with `haz-14` / `haz-16`; `cr-25` against `cr-24`.
2. Send the disaggregation `haz-20`.
3. Second pass of METHODS_03: the `[final]` numbers in every note; REV_HAZ writes GROUND_MOTION.md and HAZARD.md.
4. Pablo: commit and tag (`final-2026-12b`).

## Writing (Pablo)
- The introductions of the methods paper and the faults paper. They depend on nothing pending.
- Method notes for his hand review: `docs/methods/`. Decisions in `orchestration/DECISIONS.md`, the blocks of 11–13 Dec at the top.

## Open, not blocking
- Effective convergence (secondary trial, REV_STATS): partitioning measured in Cembrano et al. 2026 (slip vector N89°E against N78°E, about 2 % of the budget); permanent shortening by latitude from the literature.
- Papers to download: `refs/TO_DOWNLOAD.md`; also Farías et al. 2011, the Bishop paper, Vega-Ruiz et al. 2025 (Mesamávida; not in the CSN, so not added; for the faults paper).
- Tanda 3 of the not-approved rules (catalogue events left as they were).
- Future tornado row: crustal hypocentre-depth distribution.
