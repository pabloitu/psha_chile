# HAZARD: sites, settings, the tree and the tornado, the grid, the disaggregation

Method note for the hazard stage, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03). The numbers at the 25 sites are those of the final run `haz-22`, brought in on 14 Dec 2026 after the audit (`runs/audit/audit-01`).
- **Runs behind the numbers:** `haz-22` (25 sites: the trees and the tornado), on `if-12`, `is-09`, `cr-26` (13 Dec, tag `final-2026-12e`). The grid (`haz-23`) and the grid without faults (`haz-24`) of the final model are in (15 Dec, tag `final-2026-12f`; `haz-23` carries the tag with "dirty", its tables were written after the laptop went down, with the hazard code and the configs as at the tag). `haz-26` is `haz-22` again with the quantile rule of OpenQuake 3.26, the same jobs (15 Dec). The disaggregation of the final model (`haz-25`) is not run: left for later by Pablo (14 Dec). Until it is, the disaggregation numbers below are those of `haz-15`, which ran with the site run `haz-14` on `if-10`, `is-08`, `cr-24` (11–13 Dec, tag `final-2026-12`); `haz-16` and `haz-17`, the grids of that model, are named where a number is still theirs. `haz-14` to `haz-17` replaced `haz-08` with `haz-12`, `haz-09`, `haz-10` and `haz-11`; older runs are named only where a rule came from them.
- **Rules:** D-HAZ-01 to D-HAZ-08, D-LT-01, D-LT-03, D-LT-06 to D-LT-09, the ground-motion rules D-GMM-01, 03, 05, and the top blocks of `orchestration/DECISIONS.md` (they win over the entries below them).
- **Settings:** `config/hazard.yaml` and its overlays `hazard_grid.yaml`, `hazard_nofaults.yaml`, `hazard_disagg.yaml`; the ground-motion sets in `config/model.yaml` (`gmm:`); machines in `config/hosts.yaml`.
- **Code:** `src/psha9/hazard/`: `jobs.py` builds the OpenQuake jobs, `remote.py` runs them, `post.py` reads them, `combine.py` combines the families, `tables.py` the site tables and the tornado, `verdicts.py` the 10 % line, `grid.py` the grid, `disagg.py` the disaggregation, `figs.py` and `curves.py` the figures.
- **Origin of every method.** Each rule of the table in section 2 carries one tag: *published* (a paper or the engine, and whether read), *ours, approved* (our choice, with Pablo's words and date) or *ours, not approved* (our choice with no words of Pablo). Since 13 Dec no rule carries the last tag: Pablo approved them (DECISIONS, "Validation of HAZARD.md"); they are still listed first among the flags.

## 1. Method

### Sites and site conditions
The hazard is computed at 25 sites and on a 0.05° grid over continental Chile (34 841 points, `data/raw/grids/chile_005.csv`). The sites are:
- the 16 Chilean cities of `data/raw/shapes/cities.geojson` (Arica to Puerto Williams);
- five towns added for the interface segment limits and two historical ruptures (Mejillones, Chañaral, Los Vilos, Talca, Valdivia);
- four points added on 4 Dec to read the high coast near 30° S: the two grid maxima of `haz-05` (Huasco coast, Fray Jorge coast) and a profile east of Fray Jorge to Ovalle (Fray Jorge 24 km E, Ovalle).

Every site is rock, Vs30 800 m/s (D-HAZ-01). The depths to Vs 1.0 and 2.5 km/s are left to each model's own default for that Vs30 (−999 in the job); only three of the four NGA-West2 crustal models read them (ASK14 and CY14 the depth to 1.0 km/s, CB14 the depth to 2.5 km/s; BSSA14 reads neither). Idini et al. (2017), in the CSN sets only, reads its site class sI (rock, no site term).

### Settings of the OpenQuake jobs
- OpenQuake 3.26.2 (D-ENV-01), classical PSHA, investigation time 1 yr.
- IMTs PGA, SA(0.2) and SA(1.0) in every run to `haz-26`; from the next run SA(0.3) too, the short period of the CSN's published table (Pablo, 14 Dec: "add sa0.3"; `config/hazard.yaml`). Every model of the three sets has it, Contreras & Boroschek (2015) by interpolation (its table runs 0.04 to 2 s). The ranking of the ground-motion models stays on PGA, SA(0.2), SA(1.0), and so does the disaggregation. 45 levels log-spaced from 0.001 to 10 g.
- Return periods 475 and 2475 yr (annual probabilities 0.002105 and 0.000404; 10 % and 2 % in 50 yr).
- Integration distance 600 km for the interface, 500 km for the in-slab, 300 km for crustal sources (D-HAZ-02); `pointsource_distance` 100 km; rupture and complex-fault mesh 10 km; magnitude bins 0.1.
- `strict = false`, because the full-margin interface fault has more ruptures than OpenQuake's limit (D-HAZ-06).
- Ground motion truncated at 3σ (D-GMM-05).
- Smallest rupture: Mw 5.5 for the interface and the in-slab, in the trees and in the tornado rows alike; Mw 5.0 for the crustal family, trees and rows, where the crustal source files start (D-HAZ-03 as amended on 13 Dec; DECISIONS, "One final run", item 9; `hazard.yaml` `mmin`). Until `haz-20` the trees ran from the files' Mw 5.0 and only the interface and in-slab rows from 5.5.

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
- The quantiles (5, 16, 50, 84, 95 %) are weighted quantiles over the joint realizations, every combination of one realization per family with the product of their weights: enumerated where the number is small, otherwise 10 000 random draws (`combine.fractiles`; the grid in blocks of 250 sites). The rule of an enumerated quantile is that of OpenQuake 3.26 (DECISIONS item 29, 14 Dec; `hazardlib.stats.quantile_curve`, read in the installed code): the curves sorted by value and, where equal, by weight; the quantile interpolated linearly on the cumulative weight (`combine.exact`, `post.wquant`; tested against OpenQuake's function). The order of equal curves matters: without it the crustal family differed from OpenQuake by up to 2.4 %. The tables of `haz-22` were made with the rule before it, "cumulative weight minus half the weight"; `haz-26` holds the same jobs with the new rule. Its means are equal; a fractile is never higher. At PGA 475 yr the total's median falls by 6.1 % at La Serena (1.168 → 1.097 g), 0.5 to 0.7 % at Copiapó, Ovalle and Los Vilos and nothing elsewhere; the other fractiles of the total stay within 0.1 %; at 2475 yr the median falls by up to 8.1 %. In the families alone: interface to −7.9 %, in-slab median to −17.4 % and 84 % fractile −4.2 to −10.0 %, crustal median to −22.7 %. The grid's fractiles are still drawn (10 000 draws) and follow neither rule exactly (FIXES_01, open question). The Monte Carlo noise of the grid, measured on 500 sites with two seeds (`haz-23`, `tables/grid_noise.csv`): the model's set at most 2.8 %, 95 % of the sites at most 1.8 %; the two CSN sets at most 5.9 % (`haz-16`: 3.7 % over the three sets).

### The tornado
Each family's tornado rows (`tornado.json` of its source run, D-LT-06) are run as separate jobs at the 25 sites with the model's ground-motion set. In `haz-22` that is 28 interface rows (16 levels), 22 in-slab rows (11 levels) and 31 crustal rows (18 levels), all from this run: none is taken from an older run any more. In `haz-14` the interface had 29 rows and the crust 30 rows in 17 levels. The Allen–Hayes row is gone because Allen–Hayes 2017 is now the tree; Strasser 2010 and Thingbaijam 2017 stay as rows (DECISIONS, "One final run", item 26). The crust has a new row with three hypocentre depths (level "hypocentre depth", item 13).

A row is measured against the row it names (the family's reference, or the branch it changes) in two ways:
- in its own family (`family_pct`);
- in the total of the three families, with the row in place of its family's reference and the other two references, combined in rate space (`total_pct`, the number the verdicts read).

Every row is measured against its family's reference path (or the branch it changes), never against the mean of the tree, and the two differ (`haz-22`, PGA 475 yr; `runs/audit/audit-01/part3/reference_vs_tree.csv`). The interface tree is 1.7 % (Puerto Aysén) to 5.6 % (Santiago centro) above its reference path, and equal to it at Punta Arenas and Puerto Williams; the in-slab tree is 0.4 % (Pucón, Hornopirén) to 0.9 % (Huasco coast) above. The crustal tree equals its reference path within 0.2 % at 19 sites and is below it at six, most at the Liquiñe–Ofqui sites (Pucón 13.3 %, Hornopirén 13.2 %, Puerto Aysén 7.6 %). The total of the three trees runs from 8.7 % below the total of the three reference paths at Hornopirén to 3.5 % above it at Concepción; at Huasco coast the reference paths give 1.44 g and the trees 1.48 g.

Rules of the table (`tables.py` `tornado`):
- **One base per level.** A level with several rows also gets its average (the rows' and the base's curves, equal weights). Where the rows of a level name different bases, the rows not measured against the family's reference become a level of their own, named "<level>, under <what the base is>". In `haz-22` this splits the interface "source bottom": 60 km under the seismic rates (4.0 % at Mejillones) and 60 km under the moment-constrained rates (4.8 % at Pucón); in `haz-14` they read 3.8 % at Concepción and 5.4 % at Pucón. Until `haz-12` the two rows shared one level and its average was the mean of the two changes and 0.
- **Floor.** A ground motion under the lowest level (0.001 g) is set to that level and flagged in the column `below`.
- **Ground-motion rows:** the family's tree run with another set (`csn_nga`, `fit`; interface and in-slab only) and each model of `proposed` alone. No "GEM" row (Pablo, 11 Dec).

A level becomes a branch of the tree when its options spread by 10 % or more of the total PGA at 475 yr at some site (D-LT-01, `verdicts.py`). Every level was then decided by Pablo one by one; where the line and the tree disagree is listed under "Chosen after a result".

### Zero hazard and empty cells
- A job with no source within its integration distance is zero hazard, not a failure (`remote.py`, `post.py`, `disagg.py` `collect`). It happens in the disaggregation, which has one job per site: the in-slab family at Punta Arenas and Puerto Williams.
- An empty family cell in `tables/hazard.csv` means that the family's ground motion at that probability is under the lowest level (0.001 g), or that the family has no source in range. In `haz-22`, as in `haz-14`, the in-slab cells of Punta Arenas and Puerto Williams are empty; no tree job was without sources.

### The tree at the sites and on the grid
- `haz-22` runs the three trees at the 25 sites with all three sets (`tables/hazard.csv`: mean and quantiles per site, IMT, return period, set and family). 93 jobs with the tornado, 4.8 machine-hours (`haz-14`: 92 jobs, 6.1 machine-hours).
- The grid of the final model is `haz-23`: the trees of `haz-22` on the grid, PGA, SA(0.2), SA(1.0), 475 and 2475 yr, in 12 chunks per tree on one machine (Pablo, 6 Dec: "would prefer to use one machine"): 48 jobs, 13.2 machine-hours on rs28 (14 Dec, 02:13 to 15:31). `grid.py` combines them per chunk and set and checks the grid point nearest each site against `haz-22`: the mean within −6.3 to +6.7 % over the three sets (the model's set −2.7 to +5.3 %, the largest at Pucón, 2.1 km from its node, beside crustal faults). From the next run the grid goes to rs28 and rs1 and is sent together with the disaggregation (`pipeline.py`, 15 Dec).
- `haz-17` is the crustal background without faults and without the cut at Mw 6 on the same grid, one job, to be summed with `haz-16`'s interface and in-slab trees (D-LT-07; Pablo, 7 Dec: "1 is what I meant"). For the final model the same job is `haz-24`, summed with `haz-23` (trial, not used: `trials/fixes_haz/faults_in_maps/`). With the faults against without, the total mean moves by at most +4.4 % at PGA 475 yr and +11 % at SA(1.0) north of 33° S, by up to +22 % at 36–37.8° S, by up to +85 % along the Liquiñe–Ofqui system (38.0° S: 0.258 → 0.476 g) and from 0.012 to 0.358 g at the Magallanes–Fagnano system; less at 10 000 yr than at 475 yr north of 38° S. It is lower with the faults only east of the Liquiñe–Ofqui at 45.4° S (−16 % at PGA 475 yr).

### Disaggregation (`haz-15`)
The three families add only at the same ground motion. Each family's tree is therefore disaggregated at the total model's mean ground motion of the site, IMT and return period (`iml_disagg`, read from `haz-14`; from the nearest `haz-16` grid point where `haz-14` has no value), so that the family contributions sum to the total exceedance rate. The disaggregation of the final model is `haz-25` (targets from `haz-22` and the grid `haz-23`; not run yet on 14 Dec); the numbers of this note are `haz-15`'s.
- OpenQuake disaggregates every realization (`num_rlzs_disagg = 0`) and forms the tree's mean as the weighted sum of the realizations' rates in each bin.
- Bins: magnitude 0.25, distance (Rrup) 10 km to each family's integration distance, 12 epsilon bins from −3 to 3, one longitude–latitude bin.
- `iml_disagg` holds one level per IMT for all sites of a job, so there is one job per site, return period and family part: 585 jobs.
- Steps: PGA at 475 yr at the 11 key sites; PGA at 475 and 2475 yr at the others; SA(0.2) and SA(1.0) at the key sites; then seven tornado rows at the key sites (`crop_from50`, `csn_nga`, `master_own`, `cat_band20`, and the in-slab tree with one ground-motion model alone: Montalva 2017, Parker 2020, Zhao 2016). The 585 jobs count the seven.
- A tornado row is disaggregated at its own total: the row's family (or the trees with another set, or the tree with one model) and the other families' trees. For a source row the family's rate is the tree's rate times the ratio of the row's rate to the reference's rate, level by level (tree × row / reference, in rate). This is not how the tornado reads a row: the tornado compares ground motions at one probability, with the other families at their reference paths.

### How the runs are made
- `python -m psha9.pipeline` runs the whole chain, the hazard steps last (`orchestration/FINAL.md`).
- One config holds one hazard run. The other three are overlays read through `PSHA9_HAZARD_ALT` (keys of the overlay replace those of `hazard.yaml`, dictionaries merged one level deep).
- `python -m psha9.hazard.remote start` deals the jobs of a run over the machines of `hosts`, pushes and starts them; `wait` fetches the finished jobs every ten minutes until all are in, and stops if a queue stopped at a failed job. On each machine a queue runs one job after another and waits while other users load the machine with more than 8 cores (D-HAZ-08).
- Results do not depend on the machine: the mean curves of two jobs rerun on another machine equal the first run's to 3 × 10⁻⁸.

### Comparison with the CSN model
Described in `docs/methods/CSN_COMPARISON.md`. Parked: Pablo, 11 Dec, "No need to reproduce the CSN model yet." (Q-92).

### Effect
PGA at 475 yr of the model (set `proposed`, `haz-22`):
- lowest: 0.06 g (Punta Arenas) and 0.10 g (Puerto Williams);
- 0.37 g (Puerto Aysén, Pucón), Santiago centro 0.66 g;
- highest: 1.40 g (Fray Jorge coast) and 1.48 g (Huasco coast).

In `haz-14` these read 0.05, 0.10, 0.37, 0.67, 1.45 and 1.54 g.

The grid maximum is at Huasco coast (71.54° W, 28.93° S): PGA 1.49 / 2.84 g at 475 / 2475 yr, SA(0.2) 3.66 / 7.34 g, SA(1.0) 0.59 / 1.21 g (`haz-23`; in `haz-16` 1.55 / 2.95, 3.82 / 7.71 and 0.63 / 1.30 g).

`haz-22` against the site run before it, `haz-18` (`orchestration/FINAL.md`, Report FINAL_03, step 3; mean, PGA 475 yr, the model's set): interface −6.6 to +51.6 %, in-slab −11.8 to +0.2 %, total −4.2 to +20.4 %; 22 of the 25 sites move by more than 1 %. The interface falls by 3.0 to 6.6 % at the 22 sites from Arica to Hornopirén (Allen–Hayes alone, item 26 of "One final run") and rises by 48.7 and 51.6 % only where it is 0.014 and 0.002 g (Punta Arenas, Puerto Williams). The in-slab falls by 2.9 to 11.8 % at six southern sites, Concepción to Puerto Aysén (the tree from Mw 5.5, item 9), and stays within 0.3 % elsewhere. The total rises by 20.4 % at Punta Arenas; FINAL.md traces it, by elimination, to the rake of the Magallanes–Fagnano sections (item 8).

Earlier, `haz-14` and `haz-16` against the runs they replaced (`haz-08` to `haz-12`; `orchestration/FINAL.md`, Report FINAL_01): interface and in-slab within 0.8 % at every site and 0.6 % at every grid node; the total changes by more than 1 % only around the Magallanes–Fagnano system (52.3 to 55.9° S), down to −42 % where the section CL-056d was taken out and −1.4 to −3.1 % at Puerto Williams.

Family shares at the coast near 29–31° S (`haz-22`, `tables/shares.csv`, PGA at 475 yr; each family's rate at the total's ground motion, the same quantity as the disaggregation share): with the model's set the interface gives 60.7 % at Huasco coast and 58.7 % at Fray Jorge coast, the in-slab 39.2 and 41.2 %. Which family leads there depends on the ground-motion set: with the CSN's sets (`csn_exact`, `csn_nga`) the in-slab leads, 59.6 % at Huasco coast and 69.3 % at Fray Jorge coast.

Disaggregation (`haz-15`, 585 jobs, PGA at 475 yr; the model before the final run): at the coast near 29–31° S (Huasco coast, Fray Jorge coast) the interface gives 62–64 % of the rate at a mean distance of 26 km and the in-slab 36–38 % at 46–47 km; 81 % of the rate comes from ground motions more than 1σ above the median. Against the run it replaces (`haz-11`): no family share moves by more than 0.5 points (383 shares above 1 %), no mean magnitude by more than 0.04, no mean distance by more than 0.7 km (`logs/final/compare/disagg_sum.log`).

### Chosen after a result
A record, not a defence (REVIEW_AUDIT B, C and E; REVIEW_02 (c)).
1. **The levels kept against the 10 % line.** The line (D-LT-01) says: branch at 10 % or more. Pablo decided each level after the tornado was seen (`haz-02`, 1 Dec; the final round, 5–6 Dec). Where the line and the tree disagree, with the spread of `haz-22` (the largest rise minus the largest fall of the total at one site, PGA 475 yr, and that site):

   | family | level | spread | the line says | the tree | why |
   |---|---|---|---|---|---|
   | interface | rate convention (declustered rates) | 34.9 % (Valdivia) | branch | fixed, full rates | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" |
   | interface | (a, b) uncertainty method | 30.2 % (Valdivia) | branch | fixed, whole sequences | kept fixed when it read 27.1 % in `haz-02`; the measure was changed to the matching percentile then |
   | interface | geometry (six units) | 21.0 % (Mejillones) | branch | fixed, the full margin | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado" |
   | interface | rupture scaling | 19.9 % (Concepción) | branch | fixed, Allen–Hayes 2017 alone | Pablo, 13 Dec (DECISIONS, "One final run", item 26): "Allen and Hayes is consistent, contains in its confidence bands all of the earthquakes"; Strasser 2010 and Thingbaijam 2017 are tornado rows. Until `haz-18` the level was a branch (Strasser / Allen–Hayes 0.5 / 0.5; 19.4 % in `haz-14`) and agreed with the line |
   | interface | rate model | 6.1 % (Concepción) | fixed | branch, 0.5 / 0.5 | kept a branch at 6.0 % in `haz-02` |
   | in-slab | rate convention | 22.2 % (Calama) | branch | fixed, full rates | as the interface |
   | in-slab | spatial pattern | 20.2 % (Calama) | branch | fixed, nearest neighbour | the window patterns lose the test on later events (D-STA-13) |
   | crustal | with faults | 93.9 % (Puerto Williams) | branch | fixed, with faults | a comparison outside the tree (D-LT-07) |
   | crustal | single faults at a coupling | 73.0 % (Puerto Williams) | branch | fixed, linked ruptures | the single-fault system is a tornado row (D-LT-08) |
   | crustal | fault database | 40.8 % (Punta Arenas) | branch | fixed, database A | Pablo, 1 Dec: "fault database we use only ours." |
   | crustal | fault linkage | 39.9 % (Puerto Aysén) | branch | fixed, linked | as above |
   | crustal | inversion without the implied coupling | 21.5 % (Puerto Williams) | branch | fixed, tied to the catalogue | a tornado row only (Pablo, 11 Dec) |
   | crustal | single-fault Mmax pad | 18.4 % (Puerto Williams) | branch | fixed | inside the single-fault row |

   The other 35 levels agree with the line (48 levels carry a verdict); four more are comparison sets, with no verdict. Against `haz-14` (13 of 47 levels) the list is again 13 long but not the same: the interface rupture scaling came in, and the crustal spatial pattern left it (10.7 % at Puerto Aysén in `haz-14`; 9.7 % at Punta Arenas in `haz-22`, under the line, so the line and the tree now agree: fixed, nearest neighbour, D-STA-13). The largest moves of a spread since `haz-14`: the fault database 61.9 → 40.8 % and the fault linkage 50.9 → 39.9 %.
2. **The verdict is read on the total, at PGA 475 yr, over all sites.** Seen in `haz-02`: the crustal background rates move the total by −4.5 to 0 % but the crustal family by up to −21 %; two verdicts would differ at SA(1.0) (crustal multi-fault thickness 11.1 % against 8.3 % at PGA; crustal spatial pattern 2.9 % against 11.2 %). Kept: the total, PGA, 475 yr. In `haz-22` the background rates move the total by −4.1 to 0.0 % and the crustal family by up to −20.2 %; the multi-fault thickness reads 10.4 % at SA(1.0) against 7.0 % at PGA, so its verdict would still differ; the spatial pattern reads 3.0 % against 9.7 %, both under the line, so its verdict no longer differs.
3. **No declustered rates in any tree.** On 30 Nov the level stayed at 0.5 / 0.5; on 1 Dec, after the tornado (29.1 % interface, 19.6 % in-slab in `haz-02`; 34.9 % and 22.2 % in `haz-22`), it left. Effect then: interface +4.1 % at Santiago, its 5th percentile +10 %. Kept on 3–4 Dec after the CSN's declustering was measured at −16 % on our interface.
4. **The reference accepted about 20 % below psha_chile8** (Santiago 0.50 against 0.74 g in `haz-01`; D-HAZ-09, accepted by Pablo on 1 Dec). In `haz-22` the model reads 0.66 g at Santiago centro, 11 % below the 0.74 g.
5. **The crustal tree as two jobs.** Seen: in one job Santiago read 0.049 g against 0.126 g for the same path alone; in two jobs the ratio is 1.00000. The interface and in-slab trees stay one job each.
6. **The levels to 10 g.** Seen in `haz-08`: SA(0.2) at 2475 yr passed 6 g on the coast. Set from `haz-09`: 0.001 to 10 g.
7. **What was examined next** in the comparison with the CSN was ordered by how far our total stood from theirs (ours 1.2–1.9 × on the coast at the time, run not stated; in `haz-22`, `tables/csn.csv`, 1.54–2.02 × with the model's set and 1.23–1.79 × with the CSN's set at the 11 coast sites). The trials that came out of it are tornado rows or dropped paths (TRIED_AND_DROPPED 109 to 112b), none the model.
8. **Allen–Hayes 2017 alone for the rupture scaling of the interface** (DECISIONS, "One final run", item 26; Pablo, 13 Dec). Until `haz-18` the tree had Strasser / Allen–Hayes at 0.5 / 0.5 (D-IF-05). DECISIONS records it as chosen after a result. Seen before: the trial of 3 Dec gave −0.7 to −3.8 % on the coast's interface for Allen–Hayes alone. Found in `haz-22` against `haz-18`: the interface −3.0 to −6.6 % at the 22 sites from Arica to Hornopirén, the total −4.2 % (Concepción) to +2.5 % (Hornopirén) at those sites, with the other changes of the final run in it (the scaling alone, by `haz-18`'s own Allen–Hayes row, −0.2 to −3.5 % of the total) (`orchestration/FINAL.md`, Report FINAL_03, step 3). By the 10 % line the level asks for a branch (19.9 %, through the Thingbaijam row); the table of item 1 lists it.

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
**Ours, approved on 13 Dec** (DECISIONS, "Validation of HAZARD.md"; tagged "ours, not approved" until then; rows of the table in brackets)
1. The job settings: the integration distances, point sources collapsed beyond 100 km, the 10 km mesh, 0.1 bins, the levels; the smallest rupture (Mw 5.5 for the interface and the in-slab in trees and rows, 5.0 for the crust); 475 and 2475 yr (rows 3, 4, 5, 6). D-HAZ-02, 03, 04, 06 hold them. Approved as they are. Pablo's words on the collapse: "I trust you with the 100-kilometer point source collapse" (no test); on the smallest rupture: "That makes complete sense to me".
2. How the hazard is assembled: the crustal tree as two jobs; every model run once and each set read out by reweighting; the families added in rate space; quantiles over joint realizations (rows 9–12). These are exact or measured, but ours. Approved (no quote).
3. The tornado table: a row against the row it names, in the family and in the total (row 13); the 10 % line (row 16), on which no level was decided alone (Pablo: "mi decisión"); the verdict read on the total at PGA 475 yr (row 17). Approved.
4. A tornado row disaggregated at tree × row / reference (row 22); the family shares at the total's ground motion (row 23). Approved (no quote).

**Note, code and DECISIONS disagree**
1. The first block of DECISIONS names `haz-12`'s table as the tornado of the model and the crustal rows as reused from `haz-02` / `haz-03` (also D-LT-09). In the final run every row is from `haz-22`. The same block still gives the interface scaling as Strasser / Allen–Hayes 0.5 / 0.5 and 29 interface rows; item 26 of "One final run", the code and `haz-22` have Allen–Hayes alone and 28 rows.
2. Resolved on 13 Dec. D-HAZ-07 gave the grid as "PGA, 475 and 2475 yr"; the grid runs hold PGA, SA(0.2) and SA(1.0) since `haz-09`, and D-HAZ-07 now says so in a bracket.
3. Resolved on 13 Dec. D-HAZ-03 said nothing of crustal tornado rows; its bracket now says that they run from their files' Mmin, which is the Mw 5.0 of the setting (`hazard.yaml` `mmin`).
4. Resolved on 13 Dec by a bracket in D-HAZ-08, which says one OpenQuake job at a time per machine. In the runs of 11–13 Dec (`haz-14` to `haz-17`) two queues shared rs28 and rs80 (sites and grid; sites and the no-faults grid). Where both submitted at once, the engine ran one after the other (seen once on rs28). No result depends on it.
5. DECISIONS (11 Dec) says the mixed-base level is fixed "(all options against one base)". The code gives every level one base by splitting the level; it does not measure both rows against the reference (that would put the change of the rate model into the "source bottom" row: +17.3 % instead of +6.7 % in the interface at Santiago centro in `haz-22`).
6. The three rules of 11 Dec (zero hazard with no source, the disaggregation at the total's ground motion, the tornado floor) have no decision id.
7. No row in `docs/REFERENCES.md` for the OpenQuake engine, for the four NGA-West2 crustal models, or for a disaggregation reference; they are cited here by name only.
8. Disaggregated tornado rows: for `cat_band20` and `master_own` the target level (tree × row / reference) was 2–9 % (in rate) above what the row run itself gives at 475 yr, because the tornado ratio is taken from Mw 5.5 and the row is run from the trees' Mw 5.0. Measured again in `haz-15`: 1.6–8.6 % for `cat_band20`, up to 7.7 % for `master_own`, as in `haz-11`; the other five rows and the trees are within 1.2 %. Removed in the final model: since 13 Dec every interface and in-slab job, trees and rows alike, starts at Mw 5.5 (DECISIONS, "One final run", item 9), so a row and its tree start at the same magnitude and this mismatch cannot occur. The disaggregation of the final model (`haz-25`) is not run yet.

### Table
One origin tag per rule.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-HAZ-01 | Rock, Vs30 800 at every site; Z1.0, Z2.5 the models' defaults | one site condition for the paper's maps | ours, approved (Pablo's choice; no quote in the files read) | Pablo | `hazard.yaml` `site`; `jobs.py` `ini` | not measured |
| 2 | D-HAZ-05 | The 25 sites and the 0.05° grid | cities, segment limits, the coast maxima | ours, approved. Pablo, 30 Nov: "yes, talca and valdivia are super ... Add the three"; 4 Dec (the four coast points) | Pablo | `hazard.yaml` `cities`, `extra_sites`, `grid` | — |
| 3 | D-HAZ-02 | Integration distance 600 / 500 / 300 km; `pointsource_distance` 100 km; mesh 10 km; 0.1 bins; 45 levels 0.001–10 g | the families' reach; run time | ours, approved. Pablo, 13 Dec: as they are; on the collapse "I trust you with the 100-kilometer point source collapse" (no test) | session | `hazard.yaml` `families`, `pointsource_distance`, `levels` | rate beyond 300 km ≤ 2 % (`haz-11`) |
| 4 | D-HAZ-03 | Smallest rupture Mw 5.5 for the interface and the in-slab, in the trees and the tornado rows; 5.0 for the crust (until `haz-20`: the trees from 5.0, the interface and in-slab rows from 5.5) | a tree and its rows start at the same magnitude; ruptures below Mw 5.5 carry 0 % (interface) and ≤ 0.02 % (in-slab) of the total hazard at the 25 sites (`haz-15`, DECISIONS) | ours, approved. Pablo, 13 Dec: "That makes complete sense to me" | session | `hazard.yaml` `mmin`; `jobs.py` | the in-slab family −2.9 to −11.8 % at six southern sites, within 0.3 % elsewhere (PGA 475 yr, `haz-22` against `haz-18`, FINAL.md); removes the 2–9 % mismatch of two disaggregated rows (flag 8) |
| 5 | D-HAZ-04 | Return periods 475 and 2475 yr; the tornado and the verdicts at 475 yr | the design levels | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session | `hazard.yaml` `poes` | — |
| 6 | D-HAZ-06 | `strict = false` | the full-margin fault exceeds the rupture limit | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session default | `hazard.yaml` `strict` | none on the results |
| 7 | D-HAZ-07 | The grid with the full settings, in 12 chunks on one machine, checked against the sites | the lighter settings move the 5th percentile up to −8 % | ours, approved. Pablo, 1 Dec (the full settings); 6 Dec: "would prefer to use one machine" | Pablo | `hazard_grid.yaml`; `grid.py` | grid against sites −2.2 to +5.0 % (mean, the model's set; `haz-16` against `haz-14`) |
| 8 | D-HAZ-08 | Machines rs1, rs28, rs80; a queue per machine, one job after another | shared machines | ours, approved. Pablo, 5 Dec: "usa rs28 también para haz-08" | Pablo | `config/hosts.yaml`; `remote.py` QUEUE, `start`, `wait` | flag 4 |
| 9 | D-LT-03 | One OpenQuake job per family with its own trees; the families combined in rate space | the families share no branch | published for the job (the engine's logic-tree calculation; no REFERENCES row); the sum of rates is ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote), inherited from psha_chile8, exact for independent families | inherited | `jobs.py`; `combine.py` `mean` | exact for the mean |
| 10 | (none) | The crustal tree as two jobs (SHERIFS, inversion), joined by their shares | one job mixes point sources that share ids | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session default (HAZ_02) | `jobs.py` `parts` | exact (a test rebuilds the tree) |
| 11 | (none) | Every model of the sets run once; each set read out by reweighting the realizations | one run for three sets | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | orchestrator (brief HAZ_02) | `jobs.py` `specs`; `post.py` `pick` | exact (a test) |
| 12 | (none) | Quantiles over joint realizations; 10 000 draws on the grid | the families are independent | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session default (HAZ_02) | `combine.py` `fractiles`; `grid.py` | noise ≤ 3.7 % (`haz-16`) |
| 13 | D-LT-06 | Tree and tornado two selections of `model.yaml`; a row against the row it names, in the family and in the total | one source of truth | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | orchestrator | `jobs.py` `rows`; `tables.py` `tornado` | — |
| 14 | (11 Dec) | Every tornado level has one base; a level whose rows name two bases is split | an average over two bases is not a size | ours, approved (DECISIONS, 11 Dec: "the mixed-base level is fixed"; no quote; flag 5) | Pablo | `tables.py` `tornado` | interface "source bottom": two levels, 4.0 % and 4.8 % (`haz-22`) |
| 15 | (11 Dec) | A ground motion under the lowest level is set to that level and flagged | the curve ends at 0.001 g | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `tables.py` `tornado` (column `below`) | far-south rows only |
| 16 | D-LT-01 | A level is a branch when its spread is ≥ 10 % of PGA 475 yr at some site | keep the tree small | ours, approved. Pablo, 13 Dec: "mi decisión" (set on 6 Oct and 17 Nov without his words). Every level was then decided by him | orchestrator | `verdicts.py`; `hazard.yaml` `branch_line` | 13 of 48 levels differ from the line (`haz-22`; "Chosen after a result") |
| 17 | (none) | The verdict is read on the total of the three families, at PGA 475 yr, over all sites | one number per level | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session | `verdicts.py` | two verdicts would differ at SA(1.0) in `haz-02`; of the two, one still would in `haz-22` (the multi-fault thickness) |
| 18 | D-GMM-01, D-LT-09 | The set `proposed`; `csn_exact`, `csn_nga` beside it; rows `csn_nga`, `fit`, each model alone | the choice rule R1–R3 | ours, approved (see GROUND_MOTION.md, rows 18, 23, 25, 27) | Pablo | `model.yaml` `gmm`; `hazard.yaml` `gmm_union`, `gmm_rows` | see GROUND_MOTION.md |
| 19 | D-GMM-05 | Truncation 3σ | until the co-authors set it | ours, approved. Pablo, 9 Dec: "Truncation at 3sigma" | Pablo | `model.yaml` `gmm.truncation` | not measured |
| 20 | (11 Dec) | A job with no source within its distance is zero hazard, not a failure | far south in-slab | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `remote.py` QUEUE, `pull`; `post.py`; `disagg.py` `collect` | Punta Arenas, Puerto Williams in-slab |
| 21 | (11 Dec) | Each family disaggregated at the total's mean ground motion; one job per site | the families add only at one level | ours, approved (DECISIONS, 11 Dec: "Hazard rules ours"; no quote) | Pablo | `jobs.py` `disagg_specs`; `disagg.py` | bins within 0.35 % of the curves (`haz-11`) |
| 22 | (none) | A tornado row disaggregated at tree × row / reference | the row's own total | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote) | session default (HAZ_04) | `disagg.py` `row_targets` | 2–9 % off in rate for two rows (`haz-15`); removed in the final model (flag 8) |
| 23 | (none) | Family shares: each family's rate at the total's ground motion | shares that sum to one | ours, approved (DECISIONS, 13 Dec, "Validation of HAZARD.md"; no quote), ported from psha_chile8 | session | `tables.py` `shares` | `tables/shares.csv` |
| 24 | D-LT-07 | Outside the tree: the crustal background without faults on the grid; the other ground-motion sets | comparisons | ours, approved. Pablo, 7 Dec: "1 is what I meant" | Pablo | `hazard_nofaults.yaml`; `haz-17` | — |

Count by origin: published 1, in part (row 9: the engine's calculation; its sum of rates is ours, approved); ours, approved 23 (rows 1–8, 10–24): 11 before 13 Dec (rows 1, 2, 7, 8, 14, 15, 18–21, 24) and 12 on 13 Dec (rows 3–6, 10–13, 16, 17, 22, 23; DECISIONS, "Validation of HAZARD.md"), 14 of the 23 on an attribution without a quote (rows 1, 5, 6, 10–15, 17, 20–23); ours, not approved: none.

## 3. Review with Pablo
