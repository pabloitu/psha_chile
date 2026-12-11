# HAZARD: sites, settings, the tree and the tornado, the grid, the disaggregation

Written 10 Dec (brief HAZ_05). Describes the runs `haz-08` to `haz-12`; older runs only where a rule came from them.
Code: `src/psha9/hazard/` (`jobs.py` builds the OpenQuake jobs, `remote.py` runs them, `post.py` reads them,
`combine.py` combines the families, `tables.py` the site tables and the tornado, `grid.py` the grid, `disagg.py` the
disaggregation, `figs.py` the tornado figures); settings `config/hazard.yaml`, the ground-motion sets `config/model.yaml`
(`gmm:`), machines `config/hosts.yaml`.

## 1. Method

### Sites and site conditions
The hazard is computed at 25 sites and on a 0.05° grid over continental Chile (34 841 points, `data/raw/grids/
chile_005.csv`). The sites are the 16 Chilean cities of `data/raw/shapes/cities.geojson` (Arica to Puerto Williams),
five towns added for the interface segment limits and two historical ruptures (Mejillones, Chañaral, Los Vilos, Talca,
Valdivia), and four points added on 4 Dec to read the high coast near 30° S: the two grid maxima of `haz-05` (Huasco
coast, Fray Jorge coast) and a profile east of Fray Jorge to Ovalle (Fray Jorge 24 km E, Ovalle).

Every site is rock, Vs30 800 m/s (D-HAZ-01). The depths to Vs 1.0 and 2.5 km/s are left to each model's own default
for that Vs30 (−999 in the job); only the NGA-West2 crustal models read them. Idini et al. (2017), in the CSN set only,
reads its site class sI (rock, no site term).

### Settings of the OpenQuake jobs
OpenQuake 3.26.2 (D-ENV-01), classical PSHA, investigation time 1 yr, IMTs PGA, SA(0.2) and SA(1.0), 45 levels
log-spaced from 0.001 to 10 g (to 6 g up to `haz-08`), return periods 475 and 2475 yr (annual probabilities 0.002105
and 0.000404, 10 % and 2 % in 50 yr). The integration distance is 600 km for the interface, 500 km for the in-slab and
300 km for crustal sources (D-HAZ-02); `pointsource_distance` 100 km; rupture and complex-fault mesh 10 km; magnitude
bins 0.1. `strict = false`, because the full-margin interface fault has more ruptures than OpenQuake's limit
(D-HAZ-06). The ground-motion distribution is truncated at 3 σ (D-GMM-05; Pablo, 9 Dec: "Truncation at 3sigma").
Source Mmin is Mw 5.0 in the trees of every family and Mw 5.5 for interface and in-slab tornado rows (D-HAZ-03).

### Ground-motion sets
The model's set is `proposed` (D-GMM-01, `docs/methods/GROUND_MOTION.md`): interface Parker et al. (2020, South America,
SA_S), Abrahamson and Gülerce (2020, SAM) and Zhao et al. (2016), one third each; in-slab Parker et al. (2020) and Zhao
et al. (2016), one half each; crustal the four NGA-West2 models (ASK14, BSSA14, CB14, CY14), one quarter each. Beside it
`csn_exact`, the CSN's set as published (bravo_2026 Table 27 p. 105), and `csn_nga`, the CSN's subduction models with
the NGA-West2 crustal models (D-GMM-03). The tree jobs run every model of these sets once (`gmm_union`); each set is read
out afterwards from the realizations by its models and weights. Contreras and Boroschek (2015) is a local GSIM
(`src/psha9/gmm/gsims.py`); a job that uses it runs through `python -m psha9.gmm.oqrun`, which registers it before
calling the engine.

### One job per family, combined in rate space
Each tectonic family (interface, in-slab, crustal) is one OpenQuake job with its own source tree and its own
ground-motion branch set (D-LT-03). The crustal tree is two jobs, its SHERIFS and inversion branches (0.5 each,
`jobs.py` `parts`): in one job OpenQuake mixes the two methods' background point sources, which share their ids. The
families share no branch, so their realizations are independent. The mean hazard of the model is the sum of the
families' mean annual rates, rate = −ln(1 − mean PoE), turned back into a probability (`combine.mean`). The quantiles
(5, 16, 50, 84, 95 %) are weighted quantiles over the joint realizations, every combination of one realization per
family with the product of their weights: enumerated where the number is small, otherwise 10 000 random draws
(`combine.fractiles`; the grid in blocks of 250 sites). The Monte Carlo noise was measured on 500 grid sites with two
seeds: at most 3.7 %, 95 % of the sites at most 3.1 % (`haz-09`, `tables/grid_noise.csv`).

### The tornado
Each family's tornado rows (`tornado.json` of its source run, D-LT-06) are run as separate jobs at the 25 sites,
interface and in-slab from Mw 5.5, crustal from its files' Mmin, with the model's ground-motion set. A row is measured
against the row it names (the family's reference, or the branch it changes, D-LT-06) in two ways: the family's own
ground motion (`family_pct`), and the total of the three families with the row in place of its family's reference,
combined in rate space with the other two references (`total_pct`, the number the verdicts read). A level with several
rows also gets its average. The ground-motion rows are the family's tree run with another set (`csn_nga`, `gem`, `fit`)
and each model of `proposed` alone. A level becomes a branch of the tree when its options spread by 10 % or more of PGA
475 yr at some site (D-LT-01). `haz-08` is the tornado of the decided model (D-LT-09): 28 interface rows, the in-slab
rows with `crop_from50`, the crustal rows of `haz-02` / `haz-03` reused (their run named in the table). `haz-12` adds the
interface row `hg` (D-IF-16) on `if-08` and takes every other level from `haz-08`'s table.

### The tree at the sites and on the grid
`haz-08` runs the three trees at the 25 sites with all three sets (`tables/hazard.csv`: mean and quantiles per site,
IMT, return period, set and family). `haz-09` runs the same trees on the grid, PGA, SA(0.2), SA(1.0), 475 and 2475 yr,
in 12 chunks per tree on one machine (Pablo, 6 Dec: "would prefer to use one machine"); `grid.py` combines them per
chunk and set and checks the grid point nearest each site against `haz-08` (mean within −6.1 to +6.3 %, median −0.4 to
+0.1 %, the largest beside crustal faults). `haz-10` is the crustal background without faults and without the cut at
Mw 6 on the same grid, one job, to be summed with `haz-09`'s interface and in-slab trees (D-LT-07; Pablo, 7 Dec: "1 is
what I meant").

### Disaggregation (`haz-11`)
The three families add only at the same ground motion. Each family's tree is therefore disaggregated at the total
model's mean ground motion of the site, IMT and return period (`iml_disagg`, read from `haz-08`; SA(0.2) at 2475 yr from
the nearest `haz-09` grid point where `haz-08`'s levels stopped at 6 g), so that the family contributions sum to the
total exceedance rate. OpenQuake disaggregates every realization (`num_rlzs_disagg = 0`) and forms the tree's mean as
the weighted sum of the realizations' rates in each bin; the bins add to the job's mean curve within 0.35 % for the
totals. Bins: magnitude 0.25, distance (Rrup) 10 km to each family's integration distance, epsilon 0.5 from −3 to 3,
one longitude–latitude bin. `iml_disagg` holds one level per IMT for all sites of a job, so there is one job per site,
return period and family part (585 jobs). Tornado rows are disaggregated each at its own total: the row's family (or
the trees with another set, or the in-slab tree with one model alone) and the other families' trees, at the row's
ground motion read as the tornado reads it (tree × row / reference).

### Comparison with the CSN model
Described in `docs/methods/CSN_COMPARISON.md`; not repeated here.

### Effect
PGA 475 yr of the model (set `proposed`, `haz-08`): from 0.05 g (Punta Arenas) and 0.10 g (Puerto Williams), 0.37 g
(Puerto Aysén, Pucón), to 1.54 g (Huasco coast); Santiago centro 0.67 g. The grid maximum is at Huasco coast, 1.55 / 2.95 g at 475 / 2475 yr (`haz-09`). At the coast near 29–31°
S the interface gives about 62–64 % of the rate at 26 km and the in-slab 36–38 % at 46 km, 81 % of it from ground motions
more than 1 σ above the median (`haz-11`).

## Tried and not used
- Lighter interface settings for the grid (Mmin 6.0, 0.2 bins): TRIED_AND_DROPPED 108.
- A source branch behind the Fray Jorge maximum: TRIED_AND_DROPPED 109.
- Rates per latitude band as the reason our interface is above the CSN's: TRIED_AND_DROPPED 110.
- Re-spreading the pruned interface weights: TRIED_AND_DROPPED 111.
- Cropping the in-slab at 50 km as the model (kept as the tornado row `crop_from50`): TRIED_AND_DROPPED 112.

## 2. Rules

### Flags
1. D-HAZ-05 names 21 sites; the runs since `haz-07` use 25 (the four points of 4 Dec, `config/hazard.yaml`
   `extra_sites`). The decision text is behind the runs.
2. The level grid went from 0.001–6 g to 0.001–10 g in `haz-09` (SA(0.2) at 2475 yr passed 6 g on the coast in
   `haz-08`); no decision records it. `haz-08`'s SA(0.2) 2475-yr values above 6 g are empty, so `haz-11` took four of
   them from the grid.
3. D-HAZ-03 gives Mmin 5.5 for interface and in-slab tornado rows and says nothing of crustal rows; the code runs them
   from the files' Mmin (`jobs.py` `rows`, `mmin` None for crustal).
4. Disaggregated tornado rows (`haz-11` step 4): for `cat_band20` and `master_own` the level read as the tornado reads it
   is 2–9 % (in rate) above what the row run itself gives at 475 yr, because the tornado ratio is taken from Mw 5.5
   and the row is run from the trees' Mw 5.0; the other rows within 1 %.
5. No row in `docs/REFERENCES.md` for the OpenQuake engine, for the four NGA-West2 crustal models, or for a
   disaggregation reference; they are cited here by name only (Requests in Report HAZ_05).

### Table

| id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|
| D-HAZ-01 | Rock, Vs30 800 at every site; Z1.0, Z2.5 the models' defaults | one site condition for the paper's maps | Pablo | `hazard.yaml` `site`; `jobs.py` `ini` | not measured |
| D-HAZ-02 | Integration distance 600 / 500 / 300 km; `pointsource_distance` 100 km | the families' reach | not stated in DECISIONS | `hazard.yaml` `families`, `pointsource_distance` | rate beyond 300 km ≤ 2 % (`haz-11`) |
| D-HAZ-03 | Mmin 5.0 in the trees; 5.5 for interface and in-slab tornado rows | run time of the tornado | not stated in DECISIONS | `hazard.yaml` `tornado_mmin`; `jobs.py` `rows` | not measured (flag 4) |
| D-HAZ-04 | Working runs and the tornado at 475 yr; 2475 yr in the final runs | the verdicts read 475 yr | not stated in DECISIONS | `hazard.yaml` `poes` | — |
| D-HAZ-05 | The sites and the 0.05° grid | cities, segment limits, the coast maxima | Pablo (30 Nov, 4 Dec) | `hazard.yaml` `cities`, `extra_sites`, `grid` | flag 1 |
| D-HAZ-06 | `strict = false` | the full-margin fault exceeds the rupture limit | session default | `hazard.yaml` `strict` | none on the results |
| D-HAZ-07 | The grid with the full settings | the lighter settings move the 5th percentile up to −8 % | Pablo (1 Dec) | `hazard.yaml` `grid`; `haz-09` | −0.3 to +0.6 % on the mean (lighter) |
| D-HAZ-08 | One OpenQuake job at a time per machine; rs1, rs28, rs80 | shared machines | Pablo | `remote.py` QUEUE | — |
| D-LT-03 | One job per family, combined exactly in rate space | the families share no branch | inherited (psha_chile8) | `combine.py` `mean`, `fractiles` | exact for the mean; quantile noise ≤ 3.7 % |
| D-LT-06 | Tree and tornado two selections of `model.yaml`; a row against the row it names | one source of truth | not stated in DECISIONS | `jobs.py` `rows`, `tables.py` `tornado` | — |
| D-LT-01 | A level is a branch when its spread is ≥ 10 % of PGA 475 yr at some site | keep the tree small | not stated in DECISIONS | `verdicts.py` `LINE` | the verdicts of `haz-02`, `haz-08` |
| D-GMM-01 | The set `proposed`; `csn_exact`, `csn_nga` beside it | the choice rule R1–R3 | Pablo (5 Dec) | `model.yaml` `gmm`; `hazard.yaml` `gmm_union` | see GROUND_MOTION.md |
| D-GMM-03 | Contreras & Boroschek through `psha9.gmm.oqrun` | a local GSIM | session default | `gmm/gsims.py`, `gmm/oqrun.py`, `remote.py` QUEUE | — |
| D-GMM-05 | Truncation 3 σ | until the co-authors set it; confirmed | Pablo (9 Dec) | `model.yaml` `gmm.truncation` | not measured |
| new (proposed) | Disaggregate each family at the total's ground motion; one job per site | the families add only at one level | session (brief HAZ_04) | `jobs.py` `disagg_specs`, `disagg.py` | bins within 0.35 % of the curves |
| new (proposed) | A job with no source within its distance is zero hazard, not a failure | far south in-slab | session default | `remote.py` QUEUE, `pull`; `post.py`; `disagg.py` `collect` | Punta Arenas, Puerto Williams in-slab |

## 3. Review with Pablo
