# FINAL_MODEL: the final run (FINAL_04)

Written by REV_HAZ on 17 Dec, when step 4 ended. The papers are built on these runs (DECISIONS item 37, the freeze rule). Nothing named here is edited again; a change is a new run with a new id.

## Tags

| tag | commit | what ran at it |
|---|---|---|
| `final-2026-12g` | `4b5e552` | the chain from the catalogue to the 25 sites (15 Dec 23:12 to 16 Dec 02:28) |
| `final-2026-12h` | `b555498` | nothing; the step-3 report |
| `final-2026-12i` | `6a75828` | the grid, the disaggregation and the grid without faults (16 Dec 10:48 to 17 Dec 18:27) |

The code and the settings that make the model are the same at the three tags. Between `12g` and `12i` only these differ under `src` and `config`: the order of step 4 in `pipeline.py`, the machines in `config/hazard_disagg.yaml` and `hazard_nofaults.yaml`, the time estimates in `config/pipeline.yaml` (`git diff --stat final-2026-12g final-2026-12i -- psha_chile9/src psha_chile9/config`). All three are on the remote.

## Runs

| stage | run | tag in `run.yaml` | what it is |
|---|---|---|---|
| data | `data-13` | 12g | planes, grids, sites |
| catalogue | `cat-46`, `cat-47` | 12g | the catalogue and its classification |
| catalogue rows | `cat-48` / `cat-49`; `cat-50`; `cat-51` | 12g | NonLinLoc depths; interface band ± 20 km; ± 12.5 km |
| statistics | `stats-28` | 12g | the fits of the model |
| statistics rows | `stats-29`, `stats-30`, `stats-31`, `stats-32` | 12g | on the three catalogue rows; historical completeness of Hakimhashemi–Grünthal |
| interface | `if-13` | 12g | sources, tree and tornado rows |
| in-slab | `is-10` | 12g | sources, tree and tornado rows |
| crust | `cr-28` | 12g | sources, tree (single faults at 0.5) and tornado rows |
| ground motion | `gmm-08` | none | the ranking; its last line is the check against the model's sets, which fails by item 28, so the chain wrote no tag line |
| hazard, 25 sites | `haz-27` | 12g | the trees and the tornado (100 jobs) |
| hazard, grid | `haz-28` | 12i | the trees on 34 841 nodes (72 jobs) |
| hazard, disaggregation | `haz-29` | 12i | 861 jobs |
| hazard, grid without faults | `haz-30` | 12i | the crustal background alone on the grid (1 job) |

Ground-motion periods: PGA, SA(0.2), SA(0.3), SA(1.0); Vs30 800 m/s; 475 and 2475 yr.

## DECISIONS items the run implements ("One final run", items 26–37)

| item | in the run |
|---|---|
| 26, 32 | interface scaling Allen–Hayes alone in the tree, and in the statistics (the moment-constrained Gaussian, the master units' filling magnitude); Strasser and Thingbaijam as tornado rows |
| 28 | the interface keeps three ground-motion models; Kuehn 2020 alone is a tornado row |
| 29 | fractiles by OpenQuake 3.26's quantile rule, at the sites and on the grid (enumeration of the model's realizations) |
| 30, 33 | margin completeness at Mw 5.0 from 1990, by the mean of 200 bootstrap samples; no 1964 row |
| 31 | interface magnitudes above Mw 9.5 kept; the Mw 9.5 measurement job is in `haz-27` |
| 34 | single faults in the crustal tree at 0.5, three ψ, six MFD shapes, their own background |
| 35 | SHERIFS with 25 seeds; the inversion with fixed seeds, its best state, catalogue rows from the first bin enough sources reach |
| 36 | tornado rows: inversion with catalogue rows to Mw 7.2, Magallanes–Fagnano with a Youngs–Coppersmith target (kept as a row, Pablo 16 Dec), linked systems at 12 km, in-slab aspect ratio from the scaling |
| 37 | the freeze rule this file stands for |

Decided during the run: no rs80 in step 4 (Pablo, 16 Dec); the Fagnano's target shape "Keep as a row" (Pablo, 16 Dec).

## Checksums

`orchestration/FINAL_MODEL.sha256`: SHA-256 of 414 files, for every run above its `run.yaml`, its tables, its top-level data files and, for the sources, `tree.json` and `tornado.json`. Check with `sha256sum -c orchestration/FINAL_MODEL.sha256` from `psha_chile9/`. The hazard tables the papers read (first 16 hex digits):

| table | SHA-256 |
|---|---|
| `runs/hazard/haz-27/tables/hazard.csv` | `268293135313d3e8` |
| `runs/hazard/haz-27/tables/tornado.csv` | `c86fb0ffeaee879c` |
| `runs/hazard/haz-27/tables/verdicts.csv` | `542dc47e3edf12b9` |
| `runs/hazard/haz-27/tables/shares.csv` | `9a773ab2933215f4` |
| `runs/hazard/haz-28/tables/grid_proposed.csv` | `164c4816fb30335e` |
| `runs/hazard/haz-28/tables/grid_csn_exact.csv` | `e7c140d1081dfc45` |
| `runs/hazard/haz-28/tables/grid_csn_nga.csv` | `5b23aa3fc84cb67c` |
| `runs/hazard/haz-29/tables/disagg.csv` | `33289d05299dbde8` |
| `runs/hazard/haz-29/tables/disagg_bins.csv` | `75ff645761eeb325` |

`runs/` is not in git: the runs live on pansito (the OpenQuake datastores too: `haz-27` to `haz-30` hold about 105 GB of them). A copy without the datastores is on rs80.

## Not done yet

`numbers.csv` in each final run folder (brief FINAL_04, step 4): see REV_HAZ's step-4 report in `FINAL4.md`.
