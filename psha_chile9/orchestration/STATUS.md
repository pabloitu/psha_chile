# STATUS (11 Dec)

## Current runs: the model as it stands
Everything below is what the model reads now. Any run not in this table is kept on disk as history and is not used (Pablo, 9 Dec: no clean-up of old runs; keep track of the current ones).

| stage | current run | what it holds |
|---|---|---|
| DATA | `runs/data/data-09` | geometry, Antarctic plane (15°, from 46.2° S, 114 266 km² as built), grids, site files (Vs30 800) |
| CAT | `runs/catalog/cat-26` (build), `cat-27` (classified) | the base update of 6 Dec: overrides 1751, 1575, 1647; the Antarctic class (D-CLS-14) |
| CAT, rows | `cat-28` / `cat-29` (NonLinLoc depths for Potin); `cat-30` (interface band ± 20 km, a bound) | tornado rows only |
| STATS | `runs/stats/stats-13` | fits, completeness (a staircase that only goes down in time), depth model, moment budgets, master-unit fits |
| STATS, rows | `stats-14` (NonLinLoc), `stats-15` (± 20 km band), `stats-16` (Hakimhashemi–Grünthal historical completeness), `stats-11` (old magnitudes, for `mags`) | tornado rows only |
| IF | `runs/interface/if-08` | 4 branches, 29 tornado rows; = `if-07` plus the `hg` files (tree byte-identical) |
| IS | `runs/inslab/is-06` | 3 paths, 22 rows (with `crop_from50`, `cat_nll`, `cat_band20`) |
| CR | `runs/crustal/cr-22` | 12 paths, 28 rows (with `cat_nll`, `cat_band20`); `Bmm` dropped from the tornado list (9 Dec) |
| GMM | `runs/gmm/gmm-03` | residuals of 17 candidates; sets `proposed` (the model), `csn_exact`, `csn_nga` in `config/model.yaml` |
| HAZ, sites | `runs/hazard/haz-08` | the trees and the tornado at 25 sites, PGA, SA(0.2), SA(1.0), 475 / 2475 yr (read `if-07`: the same tree) |
| HAZ, grid | `runs/hazard/haz-09` | the 0.05° grid, three IMTs, 475 / 2475 yr, sets `proposed`, `csn_exact`, `csn_nga`; datastores on pansito (rs80's deleted 11 Dec) |
| HAZ, grid check | `runs/hazard/haz-10` | the crustal background without faults on the grid, for later "seismicity only" maps |
| HAZ, disaggregation | `runs/hazard/haz-11` | HAZ_04: disaggregation of `proposed` at the 25 sites and key rows |
| HAZ, tornado | `runs/hazard/haz-12` | the tornado of the model: `haz-08`'s table plus the `hg` row |
| compare | `runs/compare/csn-01` | the CSN model on our setup |

Superseded and kept: `data-07`, `data-08`, `cat-01`…`cat-25`, `stats-01`…`stats-12`, `if-01`…`if-07` (`if-07` = `if-08` without `hg`), `is-01`…`is-05`, `cr-01`…`cr-21`, `gmm-01`, `gmm-02`, `haz-01`…`haz-07`.

## Key numbers (`haz-08`, `proposed`, PGA 475 yr)
Huasco coast 1.54 g (interface 1.24, in-slab 0.98), Fray Jorge coast 1.46 g (1.15, 0.96); the CSN 0.90 and 0.85 g. The in-slab crop at 50 km lowers the totals 8–9 %, the CSN ground-motion models raise Fray Jorge 6 %; the excess is mainly the interface (Q-92).

## Method notes (`docs/methods/`)
Written: DATA, CATALOGUE, CLASSIFICATION, STATS, SEGMENTATION, INTERFACE, INTERFACE_SEGMENTATION, INSLAB, CRUSTAL, GROUND_MOTION, CSN_COMPARISON, TRIED_AND_DROPPED. Missing: the hazard note (HAZ_05). Then Pablo reviews all of them by hand.

## Next (Pablo, 11 Dec; order in DECISIONS "Toward the final version")
1. GMM_03: the selection rule in the pipeline (`gmm-04`) and the residuals by distance; Pablo judges whether the sets change.
2. Housekeeping (below, and REV_CR).
3. REVIEW_01 in five new sessions (`orchestration/REVIEW.md`): provenance of every number, clean-up, Pablo's style, reproduction of each stage's run. REV_HAZ after GMM_03.
4. Pablo reviews the method notes (13, with HAZARD.md).
5. The pipeline script and the final run overnight, from a tagged commit; then the maps and spectra.
6. Pablo writes the introductions of the methods paper and the faults paper; the split (Q-100) judged on introduction, figures and conclusions.

## Pablo
- Commit (the four commits of 11 Dec).
- The 12 references without a PDF (`orchestration/CAT.md`, Report CAT_12); rename `refs/Toward_a_…pdf` to `refs/boyd_2008.pdf` on rs80 too, or `sync.sh pull` brings it back.
- `.gitignore`: whitelist `trials/tree_range_split/` and `trials/tornado_tree_levels/` if their scripts should be in git.
- The Liquiñe–Ofqui slip-rate question for the co-authors (Q-23).
- The original database-B slip rates, if they can be had (the "CSN" row uses the restored ones meanwhile).
