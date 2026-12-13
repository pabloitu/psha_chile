# HAZARD: sites, settings, the tree and the tornado, the grid, the disaggregation

Method note for the hazard stage, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03), with the numbers of the final run.
- **Runs behind the numbers:** `haz-14` (25 sites: the trees and the tornado), `haz-16` (the grid), `haz-17` (the grid without faults), `haz-15` (the disaggregation); all on `if-10`, `is-08`, `cr-24` (11–13 Dec, tag `final-2026-12`). They replace `haz-08` with `haz-12`, `haz-09`, `haz-10` and `haz-11`; older runs are named only where a rule came from them.
- **Rules:** D-HAZ-01 to D-HAZ-08, D-LT-01, D-LT-03, D-LT-06 to D-LT-09, the ground-motion rules D-GMM-01, 03, 05, and the top blocks of `orchestration/DECISIONS.md` (they win over the entries below them).
- **Settings:** `config/hazard.yaml` and its overlays `hazard_grid.yaml`, `hazard_nofaults.yaml`, `hazard_disagg.yaml`; the ground-motion sets in `config/model.yaml` (`gmm:`); machines in `config/hosts.yaml`.
- **Code:** `src/psha9/hazard/`: `jobs.py` builds the OpenQuake jobs, `remote.py` runs them, `post.py` reads them, `combine.py` combines the families, `tables.py` the site tables and the tornado, `verdicts.py` the 10 % line, `grid.py` the grid, `disagg.py` the disaggregation, `figs.py` and `curves.py` the figures.
- **Origin of every method.** Each rule of the table in section 2 carries one tag: *published* (a paper or the engine, and whether read), *ours, approved* (our choice, with Pablo's words and date) or *ours, not approved* (our choice with no words of Pablo; listed first among the flags).

## 1. Method

### Sites and site conditions
The hazard is computed at 25 sites and on a 0.05° grid over continental Chile (34 841 points, `data/raw/grids/chile_005.csv`). The sites are:
- the 16 Chilean cities of `data/raw/shapes/cities.geojson` (Arica to Puerto Williams);
- five towns added for the interface segment limits and two historical ruptures (Mejillones, Chañaral, Los Vilos, Talca, Valdivia);
- four points added on 4 Dec to read the high coast near 30° S: the two grid maxima of `haz-05` (Huasco coast, Fray Jorge coast) and a profile east of Fray Jorge to Ovalle (Fray Jorge 24 km E, Ovalle).

Every site is rock, Vs30 800 m/s (D-HAZ-01). The depths to Vs 1.0 and 2.5 km/s are left to each model's own default for that Vs30 (−999 in the job); only the NGA-West2 crustal models read them. Idini et al. (2017), in the CSN sets only, reads its site class sI (rock, no site term).

### Settings of the OpenQuake jobs
- OpenQuake 3.26.2 (D-ENV-01), classical PSHA, investigation time 1 yr.
- IMTs PGA, SA(0.2) and SA(1.0); 45 levels log-spaced from 0.001 to 10 g.
- Return periods 475 and 2475 yr (annual probabilities 0.002105 and 0.000404; 10 % and 2 % in 50 yr).
- Integration distance 600 km for the interface, 500 km for the in-slab, 300 km for crustal sources (D-HAZ-02); `pointsource_distance` 100 km; rupture and complex-fault mesh 10 km; magnitude bins 0.1.
- `strict = false`, because the full-margin interface fault has more ruptures than OpenQuake's limit (D-HAZ-06).
- Ground motion truncated at 3σ (D-GMM-05).
- Source Mmin Mw 5.0 in the trees of every family; Mw 5.5 for interface and in-slab tornado rows; crustal rows from their files' Mmin (D-HAZ-03).

### Ground-motion sets
The model's set is `proposed` (D-GMM-01, `docs/methods/GROUND_MOTION.md`):
- interface: Parker et al. (2020, South America, SA_S), Abrahamson and Gülerce (2020, SAM), Zhao et al. (2016), one third each;
- in-slab: Parker et al. (2020), Zhao et al. (2016), one half each;
- crustal: the four NGA-West2 models (ASK14, BSSA14, CB14, CY14), one quarter each.

Beside it run `csn_exact`, the CSN's set as published (bravo_2026 Table 27 p. 105), and `csn_nga`, the CSN's subduction models with the NGA-West2 crustal models (D-GMM-03). The tree jobs run every model of these sets once (`gmm_union`); each set is read out afterwards from the realizations by its models and weights. Contreras and Boroschek (2015) is a local model (`src/psha9/gmm/gsims.py`); a job that uses it runs through `python -m psha9.gmm.oqrun`, which registers it before calling the engine.

### One job per family, combined in rate space
- Each tectonic family (interface, in-slab, crustal) is one OpenQuake job with its own source tree and its own ground-motion branch set (D-LT-03).
- The crustal tree is two jobs, its SHERIFS and inversion branches (0.5 each, `jobs.py` `parts`): in one job OpenQuake mixes the two methods' background point sources, which share their ids.
- The families share no branch, so their realizations are independent. The mean hazard of the model is the sum of the families' mean annual rates, rate = −ln(1 − mean PoE), turned back into a probability (`combine.mean`).
- The quantiles (5, 16, 50, 84, 95 %) are weighted quantiles over the joint realizations, every combination of one realization per family with the product of their weights: enumerated where the number is small, otherwise 10 000 random draws (`combine.fractiles`; the grid in blocks of 250 sites). The Monte Carlo noise, measured on 500 grid sites with two seeds: at most 3.7 %, 95 % of the sites at most 3.0 % (`haz-16`, `tables/grid_noise.csv`).

### The tornado
Each family's tornado rows (`tornado.json` of its source run, D-LT-06) are run as separate jobs at the 25 sites with the model's ground-motion set. In `haz-14` that is 29 interface rows (16 levels), 22 in-slab rows (11 levels) and 30 crustal rows (17 levels), all from this run: none is taken from an older run any more.

A row is measured against the row it names (the family's reference, or the branch it changes) in two ways:
- in its own family (`family_pct`);
- in the total of the three families, with the row in place of its family's reference and the other two references, combined in rate space (`total_pct`, the number the verdicts read).

Rules of the table (`tables.py` `tornado`):
- **One base per level.** A level with several rows also gets its average (the rows' and the base's curves, equal weights). Where the rows of a level name different bases, the rows not measured against the family's reference become a level of their own, named "<level>, under <what the base is>". In `haz-14` this splits the interface "source bottom": 60 km under the seismic rates (3.8 % at Concepción) and 60 km under the moment-constrained rates (5.4 % at Pucón). Until `haz-12` the two rows shared one level and its average was the mean of the two changes and 0.
- **Floor.** A ground motion under the lowest level (0.001 g) is set to that level and flagged in the column `below`.
- **Ground-motion rows:** the family's tree run with another set (`csn_nga`, `fit`; interface and in-slab only) and each model of `proposed` alone. No "GEM" row (Pablo, 11 Dec).

A level becomes a branch of the tree when its options spread by 10 % or more of the total PGA at 475 yr at some site (D-LT-01, `verdicts.py`). Every level was then decided by Pablo one by one; where the line and the tree disagree is listed under "Chosen after a result".

### Zero hazard and empty cells
- A job with no source within its integration distance is zero hazard, not a failure (`remote.py`, `post.py`, `disagg.py` `collect`). It happens in the disaggregation, which has one job per site: the in-slab family at Punta Arenas and Puerto Williams.
- An empty family cell in `tables/hazard.csv` means that the family's ground motion at that probability is under the lowest level (0.001 g), or that the family has no source in range. In `haz-14` the in-slab cells of Punta Arenas and Puerto Williams are empty; no tree job was without sources.

### The tree at the sites and on the grid
- `haz-14` runs the three trees at the 25 sites with all three sets (`tables/hazard.csv`: mean and quantiles per site, IMT, return period, set and family). 92 jobs with the tornado, 6.1 machine-hours.
- `haz-16` runs the same trees on the grid, PGA, SA(0.2), SA(1.0), 475 and 2475 yr, in 12 chunks per tree on one machine (Pablo, 6 Dec: "would prefer to use one machine"): 48 jobs, 16.6 machine-hours on rs28. `grid.py` combines them per chunk and set and checks the grid point nearest each site against `haz-14`: the mean within −6.1 to +6.2 % over the three sets (the model's set −2.2 to +5.0 %, the largest at Pucón, 2.1 km from its node, beside crustal faults).
- `haz-17` is the crustal background without faults and without the cut at Mw 6 on the same grid, one job, to be summed with `haz-16`'s interface and in-slab trees (D-LT-07; Pablo, 7 Dec: "1 is what I meant").

### Disaggregation (`haz-15`)
The three families add only at the same ground motion. Each family's tree is therefore disaggregated at the total model's mean ground motion of the site, IMT and return period (`iml_disagg`, read from `haz-14`; from the nearest `haz-16` grid point where `haz-14` has no value), so that the family contributions sum to the total exceedance rate.
- OpenQuake disaggregates every realization (`num_rlzs_disagg = 0`) and forms the tree's mean as the weighted sum of the realizations' rates in each bin.
- Bins: magnitude 0.25, distance (Rrup) 10 km to each family's integration distance, 12 epsilon bins from −3 to 3, one longitude–latitude bin.
- `iml_disagg` holds one level per IMT for all sites of a job, so there is one job per site, return period and family part: 585 jobs.
- Steps: PGA at 475 yr at the 11 key sites; PGA at 475 and 2475 yr at the others; SA(0.2) and SA(1.0) at the key sites; then four tornado rows at the key sites (`crop_from50`, `csn_nga`, `master_own`, `cat_band20`).
- A tornado row is disaggregated at its own total: the row's family (or the trees with another set) and the other families' trees, at the row's ground motion read as the tornado reads it (tree × row / reference).

### How the runs are made
- `python -m psha9.pipeline` runs the whole chain, the hazard steps last (`orchestration/FINAL.md`).
- One config holds one hazard run. The other three are overlays read through `PSHA9_HAZARD_ALT` (keys of the overlay replace those of `hazard.yaml`, dictionaries merged one level deep).
- `python -m psha9.hazard.remote start` deals the jobs of a run over the machines of `hosts`, pushes and starts them; `wait` fetches the finished jobs every ten minutes until all are in, and stops if a queue stopped at a failed job. On each machine a queue runs one job after another and waits while other users load the machine with more than 8 cores (D-HAZ-08).
- Results do not depend on the machine: the mean curves of two jobs rerun on another machine equal the first run's to 3 × 10⁻⁸.

### Comparison with the CSN model
Described in `docs/methods/CSN_COMPARISON.md`. Parked: Pablo, 11 Dec, "No need to reproduce the CSN model yet." (Q-92).

### Effect
PGA at 475 yr of the model (set `proposed`, `haz-14`):
- lowest: 0.05 g (Punta Arenas) and 0.10 g (Puerto Williams);
- 0.37 g (Puerto Aysén, Pucón), Santiago centro 0.67 g;
- highest: 1.45 g (Fray Jorge coast) and 1.54 g (Huasco coast).

The grid maximum is at Huasco coast (71.54° W, 28.93° S): PGA 1.55 / 2.95 g at 475 / 2475 yr, SA(0.2) 3.82 / 7.71 g, SA(1.0) 0.63 / 1.30 g (`haz-16`).

Against the runs it replaces (`orchestration/FINAL.md`, Report FINAL_01): interface and in-slab within 0.8 % at every site and 0.6 % at every grid node; the total changes by more than 1 % only around the Magallanes–Fagnano system (52.3 to 55.9° S), down to −42 % where the section CL-056d was taken out and −1.4 to −3.1 % at Puerto Williams.

Disaggregation (`haz-15`, 585 jobs, PGA at 475 yr): at the coast near 29–31° S (Huasco coast, Fray Jorge coast) the interface gives 62–64 % of the rate at a mean distance of 26 km and the in-slab 36–38 % at 46–47 km; 81 % of the rate comes from ground motions more than 1σ above the median. Against the run it replaces (`haz-11`): no family share moves by more than 0.5 points (383 shares above 1 %), no mean magnitude by more than 0.04, no mean distance by more than 0.7 km (`logs/final/compare/disagg_sum.log`).

### Chosen after a result
A record, not a defence (REVIEW_AUDIT B, C and E; REVIEW_02 (c)).
1. **The levels kept against the 10 % line.** The line (D-LT-01) says: branch at 10 % or more. Pablo decided each level after the tornado was seen (`haz-02`, 1 Dec; the final round, 5–6 Dec). Where the line and the tree disagree, with the spread of `haz-14` (largest change of the total, PGA 475 yr, and its site):

   | family | level | spread | the line says | the tree | why |
   |---|---|---|---|---|---|
   | interface | rate convention (declustered rates) | 37.9 % (Valdivia) | branch | fixed, full rates | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" |
   | interface | (a, b) uncertainty method | 31.7 % (Valdivia) | branch | fixed, whole sequences | kept fixed when it read 27.1 % in `haz-02`; the measure was changed to the matching percentile then |
   | interface | geometry (six units) | 23.0 % (Mejillones) | branch | fixed, the full margin | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado" |
   | interface | rate model | 8.7 % (Concepción) | fixed | branch, 0.5 / 0.5 | kept a branch at 6.0 % in `haz-02` |
   | in-slab | rate convention | 22.1 % (Calama) | branch | fixed, full rates | as the interface |
   | in-slab | spatial pattern | 20.2 % (Calama) | branch | fixed, nearest neighbour | the window patterns lose the test on later events (D-STA-13) |
   | crustal | with faults | 94.3 % (Puerto Williams) | branch | fixed, with faults | a comparison outside the tree (D-LT-07) |
   | crustal | single faults at a coupling | 75.2 % (Puerto Williams) | branch | fixed, linked ruptures | the single-fault system is a tornado row (D-LT-08) |
   | crustal | fault database | 61.9 % (Punta Arenas) | branch | fixed, database A | Pablo, 1 Dec: "fault database we use only ours." |
   | crustal | fault linkage | 50.9 % (Puerto Aysén) | branch | fixed, linked | as above |
   | crustal | inversion without the implied coupling | 20.8 % (Puerto Williams) | branch | fixed, tied to the catalogue | a tornado row only (Pablo, 11 Dec) |
   | crustal | single-fault Mmax pad | 18.8 % (Puerto Williams) | branch | fixed | inside the single-fault row |
   | crustal | spatial pattern | 10.7 % (Puerto Aysén) | branch | fixed, nearest neighbour | D-STA-13 |

   The other 34 levels agree with the line; four more are comparison sets, with no verdict.
2. **The verdict is read on the total, at PGA 475 yr, over all sites.** Seen in `haz-02`: the crustal background rates move the total by −4.5 to 0 % but the crustal family by up to −21 %; two verdicts would differ at SA(1.0) (crustal multi-fault thickness 11.1 % against 8.3 % at PGA; crustal spatial pattern 2.9 % against 11.2 %). Kept: the total, PGA, 475 yr.
3. **No declustered rates in any tree.** On 30 Nov the level stayed at 0.5 / 0.5; on 1 Dec, after the tornado (29.1 % interface, 19.6 % in-slab in `haz-02`), it left. Effect then: interface +4.1 % at Santiago, its 5th percentile +10 %. Kept on 3–4 Dec after the CSN's declustering was measured at −16 % on our interface.
4. **The reference accepted about 20 % below psha_chile8** (Santiago 0.50 against 0.74 g in `haz-01`; D-HAZ-09, accepted by Pablo on 1 Dec).
5. **The crustal tree as two jobs.** Seen: in one job Santiago read 0.049 g against 0.126 g for the same path alone; in two jobs the ratio is 1.00000. The interface and in-slab trees stay one job each.
6. **The levels to 10 g.** Seen in `haz-08`: SA(0.2) at 2475 yr passed 6 g on the coast. Set from `haz-09`: 0.001 to 10 g.
7. **What was examined next** in the comparison with the CSN was ordered by how far our total stood from theirs (ours 1.2–1.9 × on the coast). The trials that came out of it are tornado rows or dropped paths (TRIED_AND_DROPPED 109 to 112b), none the model.

## Tried and not used
Entries in `docs/methods/TRIED_AND_DROPPED.md`:
- 108: lighter interface settings for the grid (Mmin 6.0, 0.2 bins).
- 109: a source branch behind the Fray Jorge maximum.
- 110: rates per latitude band as the reason our interface is above the CSN's.
- 111: re-spreading the pruned interface weights.
- 112: cropping the in-slab at 50 km as the model (kept as the tornado row `crop_from50`).
- 112a: lowering the Fray Jorge coast through the segment rates (added 13 Dec).
- 112b: the stacked "ingredients" toward the CSN's value (added 13 Dec).
- 112c: a tornado level averaged over two bases (added 13 Dec).

## 2. Rules

### Flags
**Ours, not approved** (no words of Pablo; rows of the table in brackets)
1. The job settings: the integration distances, point sources collapsed beyond 100 km, the 10 km mesh, 0.1 bins, the levels; tornado rows from Mw 5.5; 475 and 2475 yr (rows 3, 4, 5, 6). D-HAZ-02, 03, 04, 06 hold them, without his words.
2. How the hazard is assembled: the crustal tree as two jobs; every model run once and each set read out by reweighting; the families added in rate space; quantiles over joint realizations (rows 9–12). These are exact or measured, but ours.
3. The tornado table: a row against the row it names, in the family and in the total (row 13); the 10 % line (row 16), on which no level was decided alone; the verdict read on the total at PGA 475 yr (row 17).
4. A tornado row disaggregated at tree × row / reference (row 22); the family shares at the total's ground motion (row 23).

**Note, code and DECISIONS disagree**
1. The first block of DECISIONS names `haz-12`'s table as the tornado of the model and the crustal rows as reused from `haz-02` / `haz-03` (also D-LT-09). In the final run every row is from `haz-14`.
2. D-HAZ-07 gives the grid as "PGA, 475 and 2475 yr"; the grid runs hold PGA, SA(0.2) and SA(1.0) since `haz-09`.
3. D-HAZ-03 says nothing of crustal tornado rows; the code runs them from their files' Mmin (`jobs.py` `rows`).
4. D-HAZ-08 says one OpenQuake job at a time per machine. In the final run two queues shared rs28 and rs80 (sites and grid; sites and the no-faults grid). Where both submitted at once, the engine ran one after the other (seen once on rs28). No result depends on it.
5. DECISIONS (11 Dec) says the mixed-base level is fixed "(all options against one base)". The code gives every level one base by splitting the level; it does not measure both rows against the reference (that would put the change of the rate model into the "source bottom" row: +25 % instead of +9.5 % in the interface at Santiago centro).
6. The three rules of 11 Dec (zero hazard with no source, the disaggregation at the total's ground motion, the tornado floor) have no decision id.
7. No row in `docs/REFERENCES.md` for the OpenQuake engine, for the four NGA-West2 crustal models, or for a disaggregation reference; they are cited here by name only.
8. Disaggregated tornado rows: for `cat_band20` and `master_own` the level read as the tornado reads it was 2–9 % (in rate) above what the row run itself gives at 475 yr, because the tornado ratio is taken from Mw 5.5 and the row is run from the trees' Mw 5.0. Measured again in `haz-15`: 1.6–8.6 % for `cat_band20`, up to 7.7 % for `master_own`, as in `haz-11`; the other five rows and the trees are within 1.2 %.

### Table
One origin tag per rule.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-HAZ-01 | Rock, Vs30 800 at every site; Z1.0, Z2.5 the models' defaults | one site condition for the paper's maps | ours, approved (Pablo's choice; no quote in the files read) | Pablo | `hazard.yaml` `site`; `jobs.py` `ini` | not measured |
| 2 | D-HAZ-05 | The 25 sites and the 0.05° grid | cities, segment limits, the coast maxima | ours, approved. Pablo, 30 Nov: "yes, talca and valdivia are super ... Add the three"; 4 Dec (the four coast points) | Pablo | `hazard.yaml` `cities`, `extra_sites`, `grid` | — |
| 3 | D-HAZ-02 | Integration distance 600 / 500 / 300 km; `pointsource_distance` 100 km; mesh 10 km; 0.1 bins; 45 levels 0.001–10 g | the families' reach; run time | ours, not approved | session | `hazard.yaml` `families`, `pointsource_distance`, `levels` | rate beyond 300 km ≤ 2 % (`haz-11`) |
| 4 | D-HAZ-03 | Mmin 5.0 in the trees; 5.5 for interface and in-slab tornado rows | run time of the tornado | ours, not approved | session | `hazard.yaml` `tornado_mmin`; `jobs.py` `rows` | 2–9 % in rate for two disaggregated rows (`haz-15`) |
| 5 | D-HAZ-04 | Return periods 475 and 2475 yr; the tornado and the verdicts at 475 yr | the design levels | ours, not approved | session | `hazard.yaml` `poes` | — |
| 6 | D-HAZ-06 | `strict = false` | the full-margin fault exceeds the rupture limit | ours, not approved | session default | `hazard.yaml` `strict` | none on the results |
| 7 | D-HAZ-07 | The grid with the full settings, in 12 chunks on one machine, checked against the sites | the lighter settings move the 5th percentile up to −8 % | ours, approved. Pablo, 1 Dec (the full settings); 6 Dec: "would prefer to use one machine" | Pablo | `hazard_grid.yaml`; `grid.py` | grid against sites −2.2 to +5.0 % (mean, the model's set) |
| 8 | D-HAZ-08 | Machines rs1, rs28, rs80; a queue per machine, one job after another | shared machines | ours, approved. Pablo, 5 Dec: "usa rs28 también para haz-08" | Pablo | `config/hosts.yaml`; `remote.py` QUEUE, `start`, `wait` | flag 4 |
| 9 | D-LT-03 | One OpenQuake job per family with its own trees; the families combined in rate space | the families share no branch | published for the job (the engine's logic-tree calculation; no REFERENCES row); the sum of rates is ours, not approved (inherited from psha_chile8), exact for independent families | inherited | `jobs.py`; `combine.py` `mean` | exact for the mean |
| 10 | (none) | The crustal tree as two jobs (SHERIFS, inversion), joined by their shares | one job mixes point sources that share ids | ours, not approved | session default (HAZ_02) | `jobs.py` `parts` | exact (a test rebuilds the tree) |
| 11 | (none) | Every model of the sets run once; each set read out by reweighting the realizations | one run for three sets | ours, not approved | orchestrator (brief HAZ_02) | `jobs.py` `specs`; `post.py` `pick` | exact (a test) |
| 12 | (none) | Quantiles over joint realizations; 10 000 draws on the grid | the families are independent | ours, not approved | session default (HAZ_02) | `combine.py` `fractiles`; `grid.py` | noise ≤ 3.7 % (`haz-16`) |
| 13 | D-LT-06 | Tree and tornado two selections of `model.yaml`; a row against the row it names, in the family and in the total | one source of truth | ours, not approved | orchestrator | `jobs.py` `rows`; `tables.py` `tornado` | — |
| 14 | (11 Dec) | Every tornado level has one base; a level whose rows name two bases is split | an average over two bases is not a size | ours, approved (DECISIONS, 11 Dec: "the mixed-base level is fixed"; no quote; flag 5) | Pablo | `tables.py` `tornado` | interface "source bottom": two levels, 3.8 % and 5.4 % |
| 15 | (11 Dec) | A ground motion under the lowest level is set to that level and flagged | the curve ends at 0.001 g | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `tables.py` `tornado` (column `below`) | far-south rows only |
| 16 | D-LT-01 | A level is a branch when its spread is ≥ 10 % of PGA 475 yr at some site | keep the tree small | ours, not approved (6 Oct, 17 Nov; no words of Pablo found). Every level was then decided by him | orchestrator | `verdicts.py`; `hazard.yaml` `branch_line` | 13 of 47 levels differ from the line ("Chosen after a result") |
| 17 | (none) | The verdict is read on the total of the three families, at PGA 475 yr, over all sites | one number per level | ours, not approved | session | `verdicts.py` | two verdicts would differ at SA(1.0) (`haz-02`) |
| 18 | D-GMM-01, D-LT-09 | The set `proposed`; `csn_exact`, `csn_nga` beside it; rows `csn_nga`, `fit`, each model alone | the choice rule R1–R3 | ours, approved (see GROUND_MOTION.md, rows 18, 23, 25, 27) | Pablo | `model.yaml` `gmm`; `hazard.yaml` `gmm_union`, `gmm_rows` | see GROUND_MOTION.md |
| 19 | D-GMM-05 | Truncation 3σ | until the co-authors set it | ours, approved. Pablo, 9 Dec: "Truncation at 3sigma" | Pablo | `model.yaml` `gmm.truncation` | not measured |
| 20 | (11 Dec) | A job with no source within its distance is zero hazard, not a failure | far south in-slab | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `remote.py` QUEUE, `pull`; `post.py`; `disagg.py` `collect` | Punta Arenas, Puerto Williams in-slab |
| 21 | (11 Dec) | Each family disaggregated at the total's mean ground motion; one job per site | the families add only at one level | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `jobs.py` `disagg_specs`; `disagg.py` | bins within 0.35 % of the curves (`haz-11`) |
| 22 | (none) | A tornado row disaggregated at tree × row / reference | the row's own total | ours, not approved | session default (HAZ_04) | `disagg.py` `row_targets` | 2–9 % off in rate for two rows (`haz-15`) |
| 23 | (none) | Family shares: each family's rate at the total's ground motion | shares that sum to one | ours, not approved (ported from psha_chile8) | session | `tables.py` `shares` | `tables/shares.csv` |
| 24 | D-LT-07 | Outside the tree: the crustal background without faults on the grid; the other ground-motion sets | comparisons | ours, approved. Pablo, 7 Dec: "1 is what I meant" | Pablo | `hazard_nofaults.yaml`; `haz-17` | — |

Count by origin: published 1, in part (row 9: the engine's calculation; its sum of rates is ours, not approved); ours, approved 11 (rows 1, 2, 7, 8, 14, 15, 18–21, 24), five of them on an attribution without a quote (rows 1, 14, 15, 20, 21); ours, not approved 12 (rows 3–6, 10–13, 16, 17, 22, 23).

## 3. Review with Pablo
