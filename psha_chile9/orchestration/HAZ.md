# HAZ session

## Brief HAZ_01 (30 Nov): GMM sets, hazard harness, reference runs at the cities, tornado

**Goal:** the hazard stage of psha_chile9, built by code from the published sources: the GMM sets, the jobs per family from each `tree.json` and `tornado.json`, the runs, the exact combination of the families, the tornado and its verdicts. One session, end to end, in two parts with a stop between them. Save state when the context runs short.

**Read first:**
- `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (GMMs, Logic tree, Hazard runs, D-ORC-05, D-IF-12, D-IF-13, D-IS-01, D-CR-14, D-CR-17, D-CR-18); `orchestration/QUESTIONS.md` (HAZ; the co-authors' table for the defaults); `docs/PORTING_MAP.md` rows G2, H1–H5; `docs/LEARNINGS.md` (Pitfalls: Hazard, Source models, Working).
- The notes for HAZ: `orchestration/IF.md` (Report IF_02, Requests), `runs/inslab/is-03/nrml/README.md`, `orchestration/CR.md` (Requests for other sessions, the HAZ line of cr-20).
- psha_chile8 (read-only): `hazard/` (`config.py`, `gmm_sets.py`, `trees.py`, `branches.py`, `jobs.py`, `build.py`, `nrml.py`, `check_tree.py`, `remote.sh`, `run_all.sh`, `combine.py`, `tables.py`, `post.py`, `shares.py`, `tornado_final.py`, `tornado_full.py`, `tornado_matrix.py`, `verdicts.py`, `curves_city.py`, `shares_bar.py`), `hazard/REPORT_S5a.md`, `gmm/REPORT_GM1.md`; project copies `docs/psha_chile8_reports/` if present.

**Inputs (published, closed):** `runs/interface/if-04/nrml/`, `runs/inslab/is-03/nrml/`, `runs/crustal/cr-20/nrml/` (each with `tree.json`, `tornado.json`); `runs/data/data-09/sites_cities.csv` (16 cities, Vs30 800).

**Rules (all decided):**
- GMMs: interface and in-slab the fitted set (set A of GM1: its top four per class, 0.25 each); crustal ASK14, BSSA14, CB14, CY14 at 0.25; truncation 3 σ. The sets "current tree" (B), CSN (C) and GEM (D) and Arteta et al. (2023) are comparisons, built as tornado rows of the GMM level, not branches (D-GMM-01 to 05). No residual analysis is rerun.
- Sites: rock, Vs30 800; Z1.0 and Z2.5 each model's default (D-HAZ-01). Distances 600 / 500 / 300 km, `pointsource_distance` 100 km (D-HAZ-02). `strict = false` (D-HAZ-06). `investigation_time` 1, bin width 0.1.
- One OpenQuake job per family, combined exactly in rate space (D-LT-03); labels written into the trees and read back from the datastore; the weighted mean of the realizations checked against the stored mean; the calculation id kept with every table.
- Tornado at 475 yr, source Mmin 5.5 for interface and in-slab by `minimum_magnitude` (D-HAZ-03, 04); a row on a non-reference branch is measured against that branch (D-LT-06). Verdict rule: a level is a branch when the spread of its options is at least 10 % of PGA 475 yr at some city (D-LT-01).
- Equal weights inside every branch set, except the (a, b) percentiles (D-LT-04, 05).
- Every string OpenQuake reads stays within latin-1 for multi-fault source names (cr-18 failed on an en dash). 66 crustal files carry an en dash in single-fault names; the cr-20 one-site jobs ran with them. If a job fails on one, stop and write the request for CR; do not edit a run.

**Part 1: port and the reference.**
1. Port into `src/psha9/gmm/` (the sets) and `src/psha9/hazard/` (jobs, remote runs, combination, tables); settings `config/hazard.yaml`, machines `config/hosts.yaml`; the GMM block of `config/model.yaml`. Tests for the silent errors: tree weights sum to 1, labels read back, the combination against a one-family job.
2. `runs/hazard/haz-01`: the reference row of each family at the 16 cities (PGA, SA(0.2), SA(1.0); 475 yr), then the full trees of the three families, combined. Before the long jobs: say how long, start in the background with a log, and stop.
3. Tables: hazard per city (mean and 5 / 16 / 50 / 84 / 95 %), family shares, the comparison with psha_chile8's last final run by eye, with what explains each large difference (catalogue, fits, sources, GMM set).
4. Check figures from the psha_chile8 code as it is (paths only; no new designs): curves per city, shares.

Stop here with the report; Pablo looks at the reference before the tornado.

**Part 2: the tornado.**
5. `runs/hazard/haz-02`: every row of the three `tornado.json` files and the GMM rows, at 475 yr, each against its reference.
6. Verdicts by D-LT-01: one table, level by level, the spread per city, the proposed verdict (branch or fixed with its range), next to what the tree holds now.
7. The tornado figures from the psha_chile8 code as it is.

**Questions for Pablo (science, one at a time, with a figure, a small table and your recommendation):**
1. After Part 1: anything in the reference outside what psha_chile8 gave that the inputs do not explain.
2. After Part 2: the verdicts where the tornado and the present tree disagree (a branch set under 10 %, or a fixed choice over it).
Everything else is a default, listed under "Defaults taken": the Puerto Williams coordinates as `data-09` has them (say which), the machines used, the periods, job splitting.

**Out of scope:** the grid maps and 2475 yr (Q-33), the comparison with the CSN and GEM maps (Q-66), paper figures, any change to a source run or upstream stage (write it under Requests).

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/HAZ.md`."

## Report HAZ_01 (30 Nov)

### Done
- Ported only the code needed (Pablo): GMM sets `src/psha9/gmm/sets.py`; `src/psha9/hazard/` `jobs.py` (trees and tornado rows from the manifests), `remote.py` (push, run, status, pull, stop on rs1 and rs28), `post.py` (read by labels, mean check), `combine.py` (rate-space combination, as psha_chile8), `tables.py`, `verdicts.py`, `figs.py` (the three tornado figures). Settings: `config/hazard.yaml`, `config/hosts.yaml`, `config/openquake_remote.cfg`, the `gmm:` block of `config/model.yaml`. Tests `tests/test_hazard.py` (7 pass): weights sum to 1 (trees, rows, written XML, GMM sets), the crustal parts rebuild the tree, labels read back from OpenQuake's own reading of a job, the combination against brute-force joint realizations, the single GMMs read by label rebuild the set.
- haz-01: one city first (Pablo: "a full run on one city, then a tornado row"): the full trees of the three families at Santiago centro, combined, and the interface rows ref and seg. PGA 475 yr: interface 0.352 g, in-slab 0.392 g, crustal 0.122 g, all 0.503 g (5–95 % 0.375–0.644); SA(0.2) 1.219 g, SA(1.0) 0.299 g. Realization means match OpenQuake's means to about 6e-8.
- haz-02: the tornado, every row of the three `tornado.json` and the GMM rows, at 21 sites: 80 jobs on rs1 (interface and crustal) and rs28 (in-slab), all finished, all mean checks passed.
- The tornado table (`tables/tornado.csv`): each row's change in the family alone and in the total of the three families (the row in place of its family's reference, combined in rate space with the other two references). Plus the single GMMs of each set, read from the set jobs' realizations, and the average of each level.
- Verdicts by D-LT-01 (`tables/verdicts.csv`, `tables/spread.csv`) and the tornado figures from the psha_chile8 code.
- Not done: the full trees at the 21 sites, the shares table, the psha8 comparison at every city, the curves and shares figures. They wait for the verdicts (Pablo: "Won't the tornado determine the tree also?? Shouldn't we wait?").

Verdicts, total PGA 475 yr. Spread = range over the level's options with its base at 0, largest over the 21 sites:

| family | level | spread (%) | site | sites ≥ 10 % | tree now | rule says |
|---|---|---|---|---|---|---|
| interface | GMM-FIT (the four models) | 55.2 | Concepción | 17 | branch | branch |
| interface | rate convention | 29.1 | Valdivia | 15 | branch (full / NN) | branch |
| interface | (a, b) uncertainty | 27.1 | Valdivia | 14 | fixed (whole sequences) | branch (see Q2) |
| interface | (a, b) | 24.4 | Valdivia | 14 | branch | branch |
| interface | b per segment | 21.1 | Talca | 9 | branch | branch |
| interface | geometry | 19.6 | Mejillones | 5 | branch | branch |
| interface | rupture scaling | 15.3 | Concepción | 9 | branch | branch |
| interface | rate model | 6.0 | Copiapó | 0 | branch (seismic / moment-constrained) | fixed, 0 to +6 % |
| interface | coupling χ | 4.8 | Copiapó | 0 | branch (0.7 / 0.8 / 0.9) | fixed, −2.4 to +2.4 % |
| interface | source bottom, Mmax pad, rule H upper end, aspect ratio, budget area, MFD shape, catalogue | ≤ 5.2 | | 0 | fixed | fixed |
| in-slab | GMM-FIT | 62.1 | Calama | 14 | branch | branch |
| in-slab | rate convention | 19.6 | Calama | 2 | branch (full / NN) | branch |
| in-slab | spatial pattern | 17.5 | Calama | 1 | fixed (NN) | branch |
| in-slab | (a, b) percentile | 16.3 | Calama | 2 | branch | branch |
| in-slab | hypocentres, Mmax pad, rupture scaling, catalogue, lower zone limit, uncertainty of the fits, MFD shape | ≤ 3.4 | | 0 | fixed | fixed |
| crustal | with faults | 95.2 | Puerto Williams | 5 | fixed (D-CR-13) | branch |
| crustal | fault database, single-fault | 59.8 | Punta Arenas | 5 | fixed (A) | branch |
| crustal | fault linkage | 51.4 | Puerto Aysén | 4 | multi-fault alone (Pablo, 29 Nov) | branch |
| crustal | aseismic coefficient ψ | 21.8 | Puerto Williams | 5 | branch | branch |
| crustal | single-fault Mmax pad | 19.9 | Puerto Williams | 5 | fixed (segmented only) | branch |
| crustal | scaling law of the linked ruptures | 18.2 | Puerto Williams | 1 | branch | branch |
| crustal | GMM-FIT | 18.2 | Puerto Williams | 5 | branch | branch |
| crustal | moment partition of the linked ruptures | 15.3 | Hornopirén | 1 | branch | branch |
| crustal | spatial pattern | 11.2 | Puerto Aysén | 1 | fixed (NN) | branch |
| crustal | background rates | 4.5 | Puerto Aysén | 0 | branch (full / declustered) | fixed, −4.5 to 0 % |
| crustal | jump, multi-fault thickness, Coulomb filter, class Mmax pad, background MFD | ≤ 8.5 | | 0 | fixed | fixed |

The verdicts are read at PGA 475 yr only (D-LT-01); 2475 yr is not run (D-HAZ-04). The table also holds SA(0.2) and SA(1.0) at 475 yr. There two verdicts would differ: crustal multi-fault thickness reaches 11.1 % at SA(1.0) (8.3 % at PGA), and crustal spatial pattern drops to 2.9 % at SA(1.0) (11.2 % at PGA, 10.1 % at SA(0.2)).

The other GMM sets are comparisons (D-GMM-01 to 05). At Santiago centro they change the total by: interface 1R +14.6 %, GEM +6.1 %, CSN −1.3 %; in-slab 1R +17.4 %, CSN −2.3 %, GEM −1.0 %.

### Outputs (run ids, paths)
- `runs/hazard/haz-01/`: Santiago centro. Calcs on rs1: tree_is 1, tree_cr_A_t15 3, tree_cr_A_t15_u3 4, tree_if 5, row_if_ref 6, row_if_seg 7. `tables/hazard.csv`.
- `runs/hazard/haz-02/`: the tornado at 21 sites. Calcs on rs1 13–69 (57 jobs), on rs28 7–29 (23 jobs); datastores in `calcs/<host>/`; job folders in `jobs/`; queues `jobs_rs1.txt`, `jobs_rs28.txt`.
  - `tables/tornado.csv`: 50 levels × 21 sites × 3 IMTs; the calc ids on every line.
  - `tables/verdicts.csv`, `tables/spread.csv` (levels × sites), `figs/tornado_matrix.csv`.
- Remote: the repo copy `~/psha_chile9` and the datastores in `~/oqdata/psha9` on rs1 and rs28.

### Figures to look at (paths, and what to compare with)
- `runs/hazard/haz-02/figs/ab_uncertainty.png`: the interface (a, b) percentiles of the three uncertainty methods at the 21 sites (Q2a; for the supplement).
- `runs/hazard/haz-02/figs/rate_model.png`: the interface rate model and coupling χ at the 21 sites (Q2b; shows why χ is trimmed).
- `runs/hazard/haz-02/figs/pattern.png` (Q2c) and `background_rates.png` (Q2d): the rows of those levels at the 21 sites.
- `runs/hazard/haz-02/figs/tornado_matrix.png`: sites × levels. Compare with psha_chile8 `hazard/out/tornado_matrix/matrix.png`.
- `runs/hazard/haz-02/figs/tornado/<site>.png`: the reduced tornado per site. Compare with psha_chile8 `hazard/out/tornado_prelim/`.
- `runs/hazard/haz-02/figs/tornado_full/<site>.png`: every level per site. Mejillones, Chañaral and Los Vilos show the segment limits: seven segments −20 % at Mejillones.

### Decisions with Pablo (in his words)
- "Port only the needed code. After that, we go one by one, aiming for a full run on one city, then a tornado row. Also cool if we can work on a different station too, e.g. rs1 or rs28 for cleanness."
- "Can you set up the environments yourself? I allow you" (the psha9 environment on rs1 and rs28).
- "split it between rs1 and rs28, dont use full number of procs."
- Sites: "yes, talca and valdivia are super. But there must be cities that could be in between interface segments." Then "Add the three": Mejillones, Chañaral and Los Vilos.
- The full trees wait for the verdicts: "Won't the tornado determine the tree also?? Shouldn't we wait?"
- Q1, the reference against psha_chile8: "Accept." On the in-slab check at Concepción: "they should be ok".
- Q2a, the interface (a, b) uncertainty method: "Keep it fixed to whole sequence, and store the figure against the other methods! This will work to justify what the heck we were doing with that interval capturing in the supp material..." The figure is `runs/hazard/haz-02/figs/ab_uncertainty.png` (made by `figs.ab`).
- Q2b, the interface rate model and coupling χ: "I'd leave the geodetic as completeness merely. They are quite complementary hypotheses. […] The coupling can be trimmed then, if showjn with these results." Read as: the rate model stays a branch, seismic / moment-constrained, against D-LT-01 (6.0 %); χ is fixed at 0.8 (range −2.4 to +2.4 %), shown with `runs/hazard/haz-02/figs/rate_model.png` (made by `figs.rate`). At SA(0.2) and SA(1.0), 475 yr, the spreads are 7.9 and 8.8 % (rate model) and 6.2 and 6.8 % (χ), still below the line.
- Q2c, the spatial pattern of in-slab and crustal: "Branch, both". NN, GK74, Grünthal and Uhrhammer patterns at equal weight in both families. In-slab reaches 17.5 % at Calama, crustal 11.2 % at Puerto Aysén, one site each. Figure `runs/hazard/haz-02/figs/pattern.png` (made by `figs.level`).
- Q2e, the fault database: "fault database we use only ours." Database A stays fixed; B and B-mm stay single-fault comparison rows.
- Q2e, the single-fault system: left out of the tree; shown as the tornado row `segmented` with its count test. Pablo's reasons:
  - "About the mmax >>> that causes unrealistic ruptures, e.g. a 100km fault segment with 20m slip >>> mixing Mmax_class (aysen1960) with the geometries, is not realistic."
  - "single faults cant produce aysen 7.7, unless having an unreasonable rupture length, and accounting the reported seismogenic depth in the LOFS (10-12, 15 by stretching)."
- On the budget: "Cant we present how much "budget" are we losing with all assumptions (u3,sherifs,single fault), i.e. a "coupling level" under each assumption that makes those model consistent with the observation? With coupling i mean effective coupline as, c = phi*slip_rate .... so its either a high aseismic recorded slip, or wrong measurements". And on testing single faults at that coupling: "We can try fixing the coupling for the single-faults that matches seuismicity, and see if it is the budget or linkage. You are right. Add it" (request to CR below).
- Q2f, the declustering options: "keep one -level., We will run it like that. BUt still I need the philosophical discussion with my colleagues." One declustering-algorithm level, NN / GK74 / Grünthal / Uhrhammer at 0.25 each, sets both the declustered rates and the spatial pattern on every path (with Q2c). The rate convention stays full / declustered 0.5 / 0.5 in interface and in-slab. Crustal rates are full (Q2d), and the level sets the crustal pattern only. Figure `runs/hazard/haz-02/figs/rate_convention.png`. This changes D-STA-13 (NN the reference, the windows tornado rows) and the default of Q-14.
- Q3, the crustal CSN row (Arteta et al. 2023): "Flag it, but also check why this model is wrong." It stays a comparison row, flagged; the reasons are under Q3.
- Q2d, the crustal background rates: "Fix at full". Range −4.5 to 0 % in the total (within crustal up to −21 %). Figure `runs/hazard/haz-02/figs/background_rates.png`.

### Defaults taken
- haz-01 at Santiago centro only, then the tornado; the 16-city reference rows of item 2 are inside haz-02 (each family's reference row).
- Extra sites at the town centres: Mejillones (−70.45, −23.10), Chañaral (−70.62, −26.35), Los Vilos (−71.51, −31.91), Talca (−71.6554, −35.4264), Valdivia (−73.2459, −39.8142), in `config/hazard.yaml`.
- Puerto Williams as data-09 has it: −67.6167, −54.9333.
- Periods PGA, SA(0.2), SA(1.0). Levels 0.001–6 g, 45 log-spaced. Rupture mesh 10 km.
- Remote setup:
  - the conda environment psha9 made from `psha9-linux64.lock` on rs1 and rs28 (they had OpenQuake 3.25 and 3.24);
  - OpenQuake reads `config/openquake_remote.cfg` last, with its own sqlite database and datastores in `~/oqdata/psha9`;
  - workers: rs1 64, rs28 96 (about half of each).
- The crustal tree runs as two jobs, one per sections file (SHERIFS, u3), joined with their shares; the result is exactly the tree.
- Idini et al. 2017 reads soiltype 1 (rock), through a site model for the jobs that use it.
- The verdict uses the change in the total of the three families, as psha_chile8 `verdicts.py`; the family's own spread is in the table next to it. All 21 sites count.
- GMM levels: GMM-FIT holds the four models of the reference; each other set's models are read from its job's realizations.
- Reference labels and short branch names in the figures are written in `figs.py`; the ±5 % band is kept as in psha_chile8.
- The tables write numbers with 6 significant digits; at 4 decimals the poe 0.002105 became 0.0021.

### Questions for Pablo
1. (Answered, accepted.) **The reference is lower than psha_chile8's:** about 20 % lower at the median city, 32 % lower at Santiago (0.50 g against 0.74 g, PGA 475 yr). Both are the tornado references at the 14 psha_chile8 cities, Mw ≥ 5.5. Figure `trials/haz_psha8/compare.png`, table `trials/haz_psha8/compare.csv` (trial, not used). Median change against psha_chile8:

   | family | fitted GMMs (now) | with GMM 1R, as psha_chile8 | with 1R and the GK74 pattern, as psha_chile8 |
   |---|---|---|---|
   | interface | −19 % | −2 % (every city within ±7 %) | |
   | in-slab | −27 % | −16 % | −6 % |
   | crustal | −3 % | −3 % | |
   | all three | −20 % | −5 % | |

   - The GMM set explains the interface fully, and most of the in-slab. The in-slab pattern explains most of the rest: psha_chile8's reference used GK74, psha9's uses NN (D-STA-13).
   - Not explained by these two:
     - in-slab at Concepción, −21 % (and Puerto Aysén, −19 % at 0.02 g);
     - crustal changes from −25 % (Copiapó) to +40 % (Puerto Williams), from the new crustal sources (original SHERIFS multi-fault, Fagnano). They reach the total only from Pucón south: −12 to −20 %, Puerto Williams +40 %.
   - Not separated: the site terms (psha_chile8 Z1.0 40 m and Z2.5 0.6 km; psha9 each model's default, D-HAZ-01).
   - Recommendation: accept. The difference is the fitted GMM set (D-GMM-01) and the NN pattern (D-STA-13). Ask IS to look at the in-slab rates near Concepción against psha_chile8.
2. **Verdicts where the tornado and the present tree disagree** (table above; figure `figs/tornado_matrix.png`). Recommendation by D-LT-01, one rule:
   - (Answered: fixed.) **Interface (a, b) uncertainty:** keep fixed at whole sequences. Its 27 % is the width of the percentiles, because the rows are measured against ML. Against the matching (a, b) row, negative binomial moves the 5th and 95th by at most 1.5 %, Poisson by at most 4.2 %.
   - (Answered: rate model a branch, χ fixed at 0.8.) **Interface rate model** (6 %) **and coupling χ** (4.8 %): below the line, so fix at seismic and state the range 0 to +6 %. Keep the branch only if you want the moment-constrained model in the tree for the paper.
   - (Answered: branch, both.) **Spatial pattern, in-slab** (17.5 % at Calama, GK74) **and crustal** (11.2 % at Puerto Aysén): over the line at one site each, so branch: NN, GK74, Grünthal, Uhrhammer at equal weights, in both families. D-STA-13 has NN as the reference and the windows as tornado rows.
   - (Answered: fixed at full.) **Crustal background rates** (4.5 %): below the line, so fix at full rates.
   - (Answered: as decided; database A only; single faults out, with the CR coupling test.) **Crustal, already decided against a branch:** with faults (D-CR-13) and fault linkage, multi-fault alone (Pablo, 29 Nov: the segmented count test fails). The single-fault database and single-fault Mmax pad live only in the segmented system, so they drop with it. Recommendation: keep these as decided.
3. (Answered: flagged comparison.) **The crustal CSN row (Arteta et al. 2023 alone) looks wrong:** 0.6–0.8 g everywhere south of Talca, where the fitted set gives 0.05–0.4 g. That is +1290 % at Punta Arenas, and Punta Arenas and Puerto Williams get the same value (0.685 g). It is probably the model taken far outside its magnitude and distance range by the long LOFS and Fagnano ruptures. Evidence (`trials/haz_arteta/scaling.png`, trial, not used; the OpenQuake code of `ArtetaEtAl2023_Vs30`):
   - its distance slope at PGA is −0.79 + 0.275 (M − 6.75), with no cap: −0.45 at Mw 8;
   - the median at Mw 8 is 1.3, 1.8 and 2.6 times the fitted mean at 10, 50 and 150 km;
   - its σ is 0.88 against 0.55–0.62 for the fitted four (Mw 7.5, 50 km);
   - it uses hypocentral distance, which is not a distance to a rupture hundreds of kilometres long;
   - the Punta Arenas and Puerto Williams curves are the same above 0.3 g (PoE 1.3e-3 at 1 g), so one large rupture probably dominates both (no disaggregation run);
   - north of Talca the row stays within −35 to +16 %. psha_chile8 saw the same, about ×5 at Concepción and Puerto Montt (REPORT_S5a).
   - The paper's data range is not read.
   - Recommendation: keep it as a comparison row, flagged "out of range for long ruptures", and never use or show its southern values without that note.
   - (Answered, Pablo: "Flag it, but also check why this model is wrong. It looks like a horrible GMM right?") Why it goes wrong here: it is the model used outside its range, plus one term OpenQuake does not compute; not a faulty model.
     - **No magnitude saturation.** Above Mw 6.75 the PGA magnitude term is zero (θ3 = 0), and magnitude acts only through the distance slope, without a cap. Mw 7 to 8 multiplies PGA by 2.05, 2.95 and 3.97 at 10, 50 and 150 km, as strong as Mw 6 to 7 (1.9, 2.7, 3.7). The fitted four give 1.3, 1.9 and 2.4 (they saturate). Our Mw 7.5–8 Liquiñe–Ofqui and Fagnano ruptures sit in that extrapolation.
     - **σ 0.88, the same at every magnitude**, against 0.55–0.62.
     - **Hypocentral distance on long ruptures.** Together with the slow decay, sites 20 and 100 km from the Magallanes–Fagnano system get nearly the same motion: the identical Punta Arenas and Puerto Williams curves.
     - **OpenQuake 3.26 does not compute the volcanic path distance.** `get_rvolc` in `hazardlib/geo/surface/planar.py` returns zeros ("TODO: fix this"), so the model's volcanic-path attenuation (θ6 = −0.0055 per km, e.g. ×0.58 over 100 km) never applies, and every arc path keeps only θ5 = −0.0035 per km. Whether MASCSN26 met the same in its runs is not checked.

### Requests for other sessions
- FIG: a supplement figure from `runs/hazard/haz-02/figs/ab_uncertainty.png` (data `tables/tornado.csv`, interface rows `ab_*`, `nb_*`, `poisson_*`). It justifies the whole-sequence (a, b) interval: the other two methods change the percentiles by ≤ 4 % (Pablo, Q2a).
- IS (low priority; Pablo: "they should be ok"): a quick check of the in-slab rates near Concepción against psha_chile8. With the same GMM set and pattern, the is-03 reference is 21 % below psha_chile8's at Concepción, PGA 475 yr (0.339 g with 1R, against 0.433 g).
- CR (Pablo, Q2e): the effective coupling under each fault assumption, and single faults at that coupling.
  - (a) For the Liquiñe–Ofqui region and the arc, per method (single-fault, SHERIFS multi-fault, UCERF3-form inversion): the effective coupling c = ψ × the share of the slip budget actually spent at which the model's N(Mw ≥ 6) matches the count observed since 1976. Also P(Mw ≥ 7.7 since 1830), and the budget each method leaves unspent at ψ 0.6 / 0.8 / 1.0. One table and one figure. Reading: a low c means either a high aseismic share of the recorded slip or wrong slip rates.
  - (b) A tornado row: the single-fault system at the c of (a) that matches the Liquiñe–Ofqui count, against the multi-fault reference. Database A, Mmax from the fault geometry: no class Mmax pad on single faults (Pablo: a class Mmax on a single-fault geometry gives unrealistic ruptures, e.g. 100 km with 20 m slip).
  - HAZ runs (b) at the 21 sites and reports Pucón, Hornopirén and Puerto Aysén. Near the multi-fault model means the hazard is set by the budget; far above means it is set by linkage.
- CR (low priority): unique section ids across the SHERIFS and u3 sections files (they share the Fagnano ids), so the crustal tree can run as one OpenQuake job. The split works meanwhile.
- Orchestrator: D-HAZ-05 lists 16 cities; this run adds five sites (Pablo, 30 Nov): Mejillones, Chañaral, Los Vilos, Talca, Valdivia.
- Orchestrator (Pablo, Q2f): a discussion note on declustering for the co-authors (Q-13, Q-14), with the haz-02 numbers. Prompt given to Pablo in the chat, 1 Dec.
- IF, IS, CR, after Q2: the pruned trees as new source runs. HAZ then runs the full trees at the 21 sites.

### Learnings (proposed lines)
- OpenQuake keeps the source branch ids of the logic tree but renames the GMM branches (gA0, gB0, …); match the GMMs by their model text.
- OpenQuake merges the sections of every branch in one job: section ids must be unique across sections files, or the job fails with DuplicatedID.
- rs1 has a system OpenQuake 3.11 config in `/etc/openquake` that points to an old DbServer. Set `OQ_CONFIG_FILE` (read last) and `OQ_DATADIR` so the environment's OpenQuake uses its own database and folder.
- Remote queues: `nohup … &` inside an ssh `&&` list keeps ssh open; use `;` and redirect stdin. `pkill -f 'bash queue.sh'` kills its own ssh; write `'[b]ash queue.sh'`.
- Writing CSVs with `float_format="%.4f"` rounds the poe 0.002105 to 0.0021; use `%.6g`.
- OpenQuake 3.26 sets the volcanic path distance `rvolc` to zero for every rupture (`get_rvolc` is a stub). GMMs with a volcanic-path term (Arteta et al. 2023) run without it.
- Arteta et al. 2023 (crustal) does not saturate in magnitude above Mw 6.75 and has σ 0.88 at PGA; on Mw ≥ 7.5 multi-fault ruptures it gives several times the hazard of the NGA-West2 models far from the faults.

### Left to do
- Q1 to Q3 are answered.
- After Q2 and the pruned source runs: haz-03 with the full trees at the 21 sites (Mw 5.0, D-HAZ-03). Then the hazard table (mean and 5 / 16 / 50 / 84 / 95 %), the shares table, the psha8 comparison at the cities, and the check figures from psha_chile8 (`curves_city.py`, `shares_bar.py`), not yet ported.


## Brief HAZ_02 (1 Dec): the full trees at the 21 sites, the single-fault rows, and the PGA grid prepared

**Kind:** runs with the harness that exists. Start when the three pruned source runs exist: `runs/interface/if-05`, `runs/inslab/is-04`, `runs/crustal/cr-21` (check their `tree.json` and notes for HAZ; if one is missing, do the parts that do not need it and say so).

**Read first:** `orchestration/DECISIONS.md` (D-LT-08, D-STA-07, D-STA-13, D-IF-09, D-CR-12, GMMs, Hazard runs); `orchestration/QUESTIONS.md` (HAZ; the ground-motion questions Q-30, Q-31: use DECISIONS as it stands when you build).

**Part 1: `haz-03`, the model at the cities.**
1. The full trees of the three families at the 21 sites, source Mmin 5.0 (D-HAZ-03), PGA, SA(0.2), SA(1.0); combined exactly in rate space; mean checks.
2. Tables: hazard per site at 475 and 2475 yr (mean and 5 / 16 / 50 / 84 / 95 %), family shares, the comparison with psha_chile8 at its cities and with `haz-01` at Santiago (what the pruning changed: no declustered half, b own / shared, χ fixed).
3. Check figures from the psha_chile8 code as it is (`curves_city.py`, `shares_bar.py`; paths only, no new designs).
4. The single-fault rows of `cr-21` (assumed, fitted, as SHERIFS, as the inversion) at the 21 sites, each against the crustal reference; one table for Pucón, Hornopirén and Puerto Aysén, in the family and in the total.
Before the long jobs: say how long, start in the background with a log, and stop.

**Part 2: the grid, PGA first (Pablo: the main figure first, the spectral periods later).** Do not start it. Prepare and report:
- the job set for the 0.05° grid, PGA, 475 and 2475 yr, the full trees;
- the run time measured on a strip of the grid, with the full settings and with the lighter interface settings of D-HAZ-07 (Mmin 6.0, 0.2 bins), and how much the lighter settings change the hazard at the 21 sites (Q-33);
- the machines and the split you propose.
Pablo then says go.

**Questions for Pablo:** only Q-33 with the numbers above, and anything in `haz-03` that the pruning does not explain.

**Out of scope:** the comparison with the CSN and GEM maps (Q-66), paper figures, any change to a source run.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/HAZ.md`."

### Addendum to Brief HAZ_02 (1 Dec): every ground-motion model once, the sets assembled afterwards

Pablo wants three sets on the table for the co-authors, without choosing now (D-GMM-01): **fit-all** (the present `fit` set), **fit-6.5** (the top four by the same rule on the Mw ≥ 6.5 events) and **CSN** (the present `csn` set, with Arteta et al. 2023 for crustal).
- In each family's job the ground-motion level holds the union of the models of the three sets, each once. Read every model's realizations by its label (as you did for the single models in `haz-02`) and assemble each set afterwards with equal weights: tables and figures for the three sets, from one run. Keep the per-model results in the run, so another set or other weights need no new job.
- fit-6.5: rank the candidates on subset "Mw ≥ 6.5" of psha_chile8 `gmm/tables/scores_subsets_2026-11-15.csv` as GM1 ranks on all events (mean of the LLH and EDR ranks over PGA, SA(0.2), SA(1.0)), top four per class; where a model's global and South America versions both rank, keep one. The orchestrator's reading, to confirm: interface Parker 2020 (South America), Abrahamson–Gülerce 2020 (South America), Zhao 2016, Montalva 2017 (tied with the global Abrahamson–Gülerce); in-slab Parker 2020 (South America), Zhao 2016, Abrahamson–Gülerce 2020 (South America), Kuehn 2020 (South America). Add it to the `gmm:` block of `config/model.yaml` as a set; say in the report how many events stand behind it (36 interface, 10 in-slab).
- Crustal: the four NGA-West2 models and Arteta et al. (2023), each once; the CSN crustal result keeps its flag (out of range for long ruptures).
- `gmm.model` stays `fit` for anything that needs one default; no weights are decided here.
- Part 2 (the grid): give the run time with the union and with the fit-all models only.

## Report HAZ_02 (1 Dec)

### Done
- **Preparation, before the source runs existed:**
  - tables: family shares (port of psha8 `shares_bar.py`); the comparison with psha8 and haz-01; the lighter interface settings against the full ones; the single-fault rows;
  - check figures (`curves.py`, ported from psha8 `curves_city.py` and `shares_bar.py`);
  - grid jobs: latitude strips or equal chunks, and the interface tree with the lighter settings of D-HAZ-07 (Mmin 6.0, files rebinned to 0.2 bins in `runs/hazard/<run>/sources/`).
- **fit-6.5 set (addendum)**, ranked by the GM1 rule (mean of the LLH and EDR ranks over PGA, SA(0.2), SA(1.0)) on subset "Mw ≥ 6.5" of psha8 `gmm/tables/scores_subsets_2026-11-15.csv`. The same rule on all events gives back fit-all exactly. The orchestrator's reading is confirmed:
  - interface (36 events, 687–692 records): Parker 2020 SA 2.17, Abrahamson–Gülerce 2020 SAM 2.83, Zhao 2016 4.00, Montalva 2017 6.17. Montalva ties with the global Abrahamson–Gülerce, which goes out because its South America version is in;
  - in-slab (10 events, 132–133 records): Parker 2020 SA 2.17, Zhao 2016 3.17, Abrahamson–Gülerce 2020 SAM 4.00, Kuehn 2020 SAM 4.67;
  - written to `config/model.yaml` as set `fit65`; crustal takes the model's four NGA-West2 models.
- **Every model once (addendum):**
  - each tree job runs the union of fit, fit65 and csn: interface 6 models, in-slab 7, crustal 5 (NGA-West2 and Arteta 2023);
  - `post.gset` reads a set out of the union by the model texts, with the source weights kept and the set's models at equal weights; `post.pick` does the same for any group of models;
  - `tables/hazard_models.csv` holds every model alone per family, so another set or other weights need no new job.
- **haz-03, Part 1.** Trees from Mw 5.0, PGA, SA(0.2), SA(1.0), 475 and 2475 yr, at the 21 sites. Jobs:
  - `tree_if` (33 paths × 6 models, 224 s, rs1);
  - `tree_is` (3 × 7, 128 s, rs1);
  - `tree_cr_A_t15` (9 × 5, 65 s) and `tree_cr_A_t15_u3` (3 × 5, 110 s), on rs28;
  - `light_if` (105 s, rs1);
  - on rs28: the rows `segmented`, `single_fitted`, `single_as_sherifs`, `single_as_u3` and `method_u3`, the three references, and one check.
- **One failure found and fixed: the crustal tree as one job.** cr-21 made the section ids unique, so I ran the 12 crustal paths as one job (`tree_cr`, calc 30). The inversion paths then lost most of their background north of 39° S:
  - Santiago 0.049 g against 0.126 g for the same path alone (`row_cr_method_u3`); Copiapó below the lowest level; from Pucón south equal;
  - cause: the SHERIFS and inversion background files share all 20 725 point-source ids, 6 486 of them with other rates, and OpenQuake mixes them in one job;
  - rerun as two jobs, one per method, as in haz-01. Each path now equals the same path run alone at every site, ratio 1.00000;
  - `tree_cr` stays in the run folder, not used;
  - the interface and in-slab trees also repeat ids across branches, but their paths agree with the same paths run alone: interface to 0.1 %, and in-slab exactly (`check_is_reference`, the reference path alone from Mw 5.0).
- **Mean checks:** every job's realization mean equals OpenQuake's mean to 1e-3 (`post.load`). haz-03 at Santiago against haz-01: 1.7 %, explained by the pruning (below).
- **Part 2:** `haz-04`, two strips of the grid, PGA, 475 and 2475 yr, the full trees, with the union and with fit-all alone, full and light interface. 20 jobs, rs1 27 min, rs28 24 min. The grid is prepared, not started (below).

### Results of haz-03 (PGA, mean of the three families combined; `tables/hazard.csv`)
| site | fit 475 yr (5–95 %) | fit 2475 yr | fit-6.5 475 | CSN 475 |
|---|---|---|---|---|
| Arica | 0.54 (0.39–0.70) | 1.00 | 0.68 | 0.50 |
| Iquique | 0.86 (0.59–1.07) | 1.56 | 0.98 | 0.79 |
| Calama | 0.60 (0.45–0.87) | 1.08 | 0.86 | 0.52 |
| Mejillones | 1.15 (0.69–1.52) | 2.14 | 1.23 | 1.13 |
| Antofagasta | 1.04 (0.62–1.46) | 1.95 | 1.16 | 0.97 |
| Chañaral | 1.01 (0.62–1.40) | 1.87 | 1.12 | 0.95 |
| Copiapó | 0.69 (0.45–0.97) | 1.28 | 0.81 | 0.65 |
| La Serena | 1.09 (0.65–1.44) | 1.93 | 1.24 | 1.09 |
| Los Vilos | 1.14 (0.67–1.53) | 2.04 | 1.27 | 1.12 |
| Valparaíso | 1.16 (0.70–1.53) | 2.10 | 1.22 | 1.16 |
| Santiago centro | 0.51 (0.38–0.65) | 0.93 | 0.64 | 0.49 |
| Santiago Peñalolén | 0.49 (0.38–0.62) | 0.91 | 0.62 | 0.46 |
| Talca | 0.57 (0.40–0.73) | 1.06 | 0.67 | 0.65 |
| Concepción | 0.93 (0.60–1.21) | 1.76 | 1.00 | 1.03 |
| Pucón | 0.33 (0.27–0.40) | 0.61 | 0.37 | 0.65* |
| Valdivia | 0.59 (0.38–0.82) | 1.18 | 0.65 | 0.85* |
| Puerto Montt | 0.41 (0.28–0.56) | 0.83 | 0.47 | 0.60* |
| Hornopirén | 0.44 (0.36–0.54) | 0.85 | 0.47 | 0.51* |
| Puerto Aysén | 0.37 (0.32–0.42) | 0.70 | 0.38 | 0.41* |
| Punta Arenas | 0.05 (0.04–0.06) | 0.10 | 0.05 | 0.63* |
| Puerto Williams | 0.10 (0.08–0.11) | 0.18 | 0.10 | 0.63* |

\* CSN crustal is Arteta et al. (2023) alone, out of range for long ruptures (D-GMM-03). In the south it multiplies the crustal ground motion (Punta Arenas 0.63 against 0.05 g with NGA-West2, `hazard_models.csv`).

- **The sets:**
  - fit-6.5 is above fit at every site but the southernmost: +3 to +43 %, median +12 %, largest at Calama (+43 %), Santiago (+25 to +27 %) and Arica (+26 %), where Parker 2020 SA, the highest in-slab model (Calama 0.99 g against Montalva 2017 0.55 g alone), carries the in-slab;
  - CSN is 0–14 % below fit in the north and above it from Talca south, by the crustal flag.
- **Shares, fit, PGA 475 yr** (`tables/shares.csv`, `figs/shares/contribution_fit.png`):
  - interface leads from Mejillones to Concepción and at Valdivia and Puerto Montt (65–91 %);
  - in-slab leads at Calama (91 %) and at Santiago (51 %);
  - crustal leads at Pucón (57 %), Hornopirén (73 %), Puerto Aysén (95 %), Punta Arenas (89 %) and Puerto Williams (100 %).
- **Against haz-01 at Santiago centro, fit** (`tables/compare.csv`): all three +1.7 % (0.503 → 0.512 g). What the pruning explains:
  - interface +4.1 % (5th percentile +10 %): the nearest-neighbour declustered paths left, the low end of the tree; whole-margin b and χ 0.7 / 0.9 left as rows;
  - crustal +3.7 %: the declustered background and inversion paths left;
  - in-slab +0.4 %: the two declustered paths left.
  
  Nothing in haz-03 is unexplained by the pruning, once the one-job failure above is fixed.
- **Against psha8 at its 14 cities, median change:**

  | | all three | interface | in-slab | crustal |
  |---|---|---|---|---|
  | fit | −19 % | −15 % | −20 % | −3 % |
  | fit-6.5 | −9 % | −6 % | −13 % | −3 % |
  | CSN | −17 % | −17 % | −15 % | −14 % |

  The fit result is haz-02's −20 % again (D-HAZ-09).
- **Single-fault rows** (`tables/single.csv`; PGA, the row, then the change in the crustal family / in the total, against the crustal reference: 0.29 / 0.43 / 0.39 g at 475 yr):

  | row (coupling c) | Pucón 475 | Hornopirén 475 | Puerto Aysén 475 | Pucón 2475 | Hornopirén 2475 | Puerto Aysén 2475 |
  |---|---|---|---|---|---|---|
  | `segmented` (ψ 0.8) | 0.46, +61 / +37 % | 0.69, +60 / +46 % | 0.59, +53 / +51 % | +39 / +27 % | +36 / +31 % | +43 / +43 % |
  | `single_as_sherifs` (0.46) | 0.38, +31 / +17 % | 0.55, +27 / +20 % | 0.48, +24 / +23 % | +20 / +13 % | +18 / +15 % | +22 / +22 % |
  | `single_as_u3` (0.26) | 0.29, +2 / +1 % | 0.42, −4 / −2 % | 0.39, +2 / +2 % | +2 / +1 % | −1 / −1 % | +3 / +3 % |
  | `single_fitted` (0.11) | 0.20, −30 / −14 % | 0.27, −38 / −24 % | 0.32, −17 / −16 % | −22 / −11 % | −25 / −18 % | −16 / −15 % |
  | `method_u3` (multi-fault, 0.26) | 0.25, −15 / −6 % | 0.33, −25 / −15 % | 0.35, −9 / −8 % | −6 / −2 % | −13 / −9 % | −6 / −6 % |

  - At equal coupling the difference is linkage alone. Single faults sit +24 to +31 % above multi-fault SHERIFS (c 0.46), and +11 to +28 % above the inversion (`single_as_u3` against `method_u3`, c 0.26).
  - `segmented` adds the unspent budget on top: +53 to +61 %.
  - Single faults on the catalogue (c 0.11) sit 17–38 % below the reference.
- **Q-33, at the 21 sites** (`tables/light.csv`): the lighter interface settings (Mmin 6.0, 0.2 bins):
  - mean of the three combined: −0.3 to +0.6 % at every site, set, IMT and return period; interface family −0.4 to +0.6 %; the median within 0.9 %;
  - the low percentiles move more: 5th and 16th percentiles in the total −8 % at Concepción (fit, PGA 475); interface 5th percentile −16 % at Mejillones;
  - run time 105 s against 224 s at the 21 sites (× 0.47; queue times). Strip times below.

### Part 2: the grid, PGA (haz-04, strip run times; queue times in s)
| strip | sites | machine | interface | light interface | in-slab | crustal (2 jobs) | total full | total light |
|---|---|---|---|---|---|---|---|---|
| Santiago −33.0/−33.25°, union | 174 | rs1 | 396 | 162 | 174 | 73 + 61 | 704 | 470 |
| Santiago, fit alone | 174 | rs1 | 300 | 144 | 137 | 70 + 62 | 569 | 413 |
| Puerto Aysén −45.0/−45.25°, union | 269 | rs28 | 289 | 131 | 98 | 60 + 105 | 552 | 394 |
| Puerto Aysén, fit alone | 269 | rs28 | 219 | 113 | 86 | 55 + 88 | 448 | 342 |

- **Load during the strips:** Pablo's vega runs shared both machines, 3 × 8 threads on rs1 (since 16:38, 64 cores, 128 threads) and 5 × 8 on rs28 (96 cores, 192 threads). The times and the estimate include that load: without vega the grid runs somewhat faster, with more vega runs slower, and the two slow each other (OQ 64 + 24 threads on rs1's 64 cores, 96 + 40 on rs28's 96).
- **Machines:** the same job (`tree_is_c01`) took 174 s on rs1 and 128 s on rs28. rs28 takes 0.74 of rs1's time (96 against 64 workers), so the two together run 2.36 times rs1 alone.
- **Per site, in rs1 seconds:** Santiago 4.05 (union, full), Puerto Aysén 2.79. The grid takes the Santiago rate north of 40° S (17 685 sites) and the Aysén rate south of it (17 156). Per-job start-up is inside these times, so the estimate is on the high side.

| grid, 34 841 sites | rs1 + rs28 | range (one rate for all sites) | rs1 alone |
|---|---|---|---|
| union, full settings | 14 h | 11–17 h | 33 h |
| union, light interface | 10 h | 8–11 h | 23 h |
| fit alone, full settings | 11 h | 9–13 h | 27 h |
| fit alone, light interface | 8 h | 7–10 h | 20 h |

- **What the choices save:** the light interface 29–33 %; fit alone instead of the union 19 %; both 38–41 %.
- **Job set, built as `runs/hazard/haz-05/`** (`config/hazard.yaml` now haz-05; not pushed):
  - `sites: grid`, `chunks: 12` of 2 903–2 904 sites, north to south: c01–c06 from 17.5 to 39.7° S, c07–c12 from 39.7 to 55.9° S;
  - 4 jobs per chunk (`tree_if`, `tree_is`, `tree_cr_A_t15`, `tree_cr_A_t15_u3`), 48 jobs: the union, full settings, PGA, 475 and 2475 yr, individual realizations kept for the exact combination;
  - split for about 14 h on each machine: rs1 c02, c04, c06, c09, c11 (3 northern chunks, 2 southern); rs28 c01, c03, c05, c07, c08, c10, c12 (3 northern, 4 southern);
  - datastores: estimated 40 GB from the strips, measured 5.9 GB (interface 2.4, in-slab 0.9, crustal 2.5). The strip estimate scaled each job's fixed part (sources, ruptures) with the sites. Each datastore holds one curve per site and realization (`hcurves-rlzs`: sites × realizations × 45 levels, 4 bytes; 575 000 curves in an interface chunk) and OpenQuake's own rate table (`_rates`), about as large again.
- **Run** (1 Dec, Pablo's go): rs1 20 jobs (c02, c04, c06, c09, c11), rs28 28 jobs (c01, c03, c05, c07, c08, c10, c12); logs `runs/hazard/haz-05/queue_rs1.log` and `queue_rs28.log` on each machine.
  - rs1 finished in 4 h 56 min (18:08–23:04). rs28 ran 25 jobs in 4 h 27 min, then stopped at `tree_is_c12`: "The sites are far from all seismic sources included in the hazard model". The southern tip (chunk c12, 53.4–55.9° S) has no in-slab source within 500 km (D-HAZ-02); its in-slab hazard is zero, as at Punta Arenas and Puerto Williams in haz-03.
  - The estimate of 14 h was 3 times too high: the strip times carried each job's start-up, which the 2 900-site chunks spread thin.
  - With Pablo's yes (2 Dec, "Yes, run them"): the two crustal jobs of c12 that the stop left out, run on rs28 (calcs 79 and 80, 78 s and 265 s); `tree_is_c12` counted as zero hazard (read back: 2 903 sites, 21 realizations, all zero). The harness now treats a job with no source in range as zero hazard: the queue records it and goes on, `pull` marks it in `build.json` (`no_sources`), `post.load` gives zero curves on the tree's labels (test).

### The grid model (haz-05; `src/psha9/hazard/grid.py`, ported from psha_chile8 `hazard/grid.py`; Pablo, 2 Dec: "yes, do it here")
- **Pull:** 5.6 GB in 15 min over the VPN (about 6 MB/s; logs `pull_rs1.log`, `pull_rs28.log`).
- **Per chunk and GMM set:** the three families combined in rate space; per site the mean PGA and the 5 / 16 / 50 / 84 / 95 % percentiles at 475 and 2475 yr, and each family's mean.
- **Percentiles by Monte Carlo:** 10 000 draws of the joint realizations, the same draws at every site, in blocks of 250 sites. The exact enumeration (76 000 combinations per site) would take about 6 h. The mean is exact.
- **Run:** 25 min on 6 processes here (log `grid.log`), slowed by another job on this machine (`run_fm.py`, about 9 of the 16 threads). A first run was lost: it computed everything, then failed to write into a missing `tables/` folder (fixed).
- **Monte Carlo noise** (`tables/grid_noise.csv`; two seeds on 500 sites of chunk c05, 33–36.5° S): the percentile PGA differs by ≤ 2 % at 95 % of the sites for every set, percentile and return period; largest 5.7 % (fit, 16th percentile, 2475 yr).
- **Against haz-03** (`tables/grid_check.csv`; the grid point nearest each of the 21 sites, 0.2–3.3 km away), mean PGA:

  | | 475 yr | 2475 yr | largest |
  |---|---|---|---|
  | fit | −2.6 to +4.7 %, median −0.1 % | −2.5 to +7.2 % | Pucón |
  | fit-6.5 | −2.0 to +4.4 % | −1.9 to +5.2 % | Pucón |
  | CSN | −4.8 to +3.3 % | −5.3 to +3.5 % | Puerto Montt |

  The largest are where the hazard changes fastest with distance: the nearest grid point to Pucón is 2.1 km away, beside the Liquiñe–Ofqui faults. The percentiles add the Monte Carlo noise on top: up to 9 % at 2475 yr (Pucón, 5th percentile).
- **Values, fit:** mean PGA 475 yr 0.014–1.69 g (median 0.35 g) and 2475 yr 0.027–3.0 g, every site within the curves.
- **Maps** (`figs/grid/<set>_475.png/.pdf`; Pablo: three panels, PGA 475 yr only, as much width as possible):
  - Chile in three latitude bands of equal height, side by side, each cut to the grid's longitudes, the panels filling the paper width;
  - the grid as a mesh on `basemap_color_trench.tif` (D-DAT-05; Pablo: "keep d-dat-05"); no fault traces (Pablo: "Don't place faults, because the fault traces overtake the hazard value on top");
  - colours: magma, dark for low and bright for high (Pablo: "the reverse magma colormap", the first version had magma reversed); log scale from 0.02 to 2 g, the lowest value and just above the highest (Pablo: "why are you going up to 3g?"); below 0.02 g (the southern tip, fit sets) the darkest colour, the arrow on the colour bar;
  - the tag names the return period and the set; the CSN map also carries the flag of D-GMM-03 in its tag ("crustal: Arteta et al. (2023), out of range for long ruptures"; Pablo: "Keep Arteta, with note"), placed over Argentina, clear of the grid.
- **Values** (`figs/grid/hist_475.png`, mean PGA 475 yr at the grid sites):

  | set | lowest | median | 99th percentile | highest | sites above 1.5 g |
  |---|---|---|---|---|---|
  | fit | 0.014 | 0.35 | 1.21 | 1.69 | 28 |
  | fit-6.5 | 0.014 | 0.41 | 1.30 | 1.69 | 75 |
  | CSN | 0.081 | 0.50 | 1.20 | 1.78 | 29 |

  - The highest values are on the coast from Huasco to the Limarí mouth, 28.8–31° S. The maximum is 1.69 g (fit) at 30.63° S, 71.74° W: interface 1.40 g (the coast closest to the trench) and in-slab 1.13 g (the intermediate-depth seismicity of the flat-slab region) at the same site.
  - CSN's peak at 0.6 g in the histogram is Arteta's crustal term in Patagonia (the flag).
- **The circle over Magallanes in the CSN map** (Pablo: "Magallanes has a huge hazard value (like a circle) ... That can't be right"):
  - with Arteta et al. (2023) the crustal PGA 475 yr is a plateau of 0.63 g over Tierra del Fuego: 0.629 g at Punta Arenas, 0.628 at Puerto Williams and at 69° W, 55° S. Concentric arcs (steps of × 1.2–1.9) lie on it between 70 and 74.5° W;
  - with the four NGA-West2 models, the same sources give 0.05, 0.10 and 0.07 g, and the crustal hazard follows the Magallanes–Fagnano fault (0.5 g on it, at 54.4° S, 68.9° W);
  - the same artefact makes a step in the CSN map at 35.3° S (crustal 0.16 → 0.22 g in one grid row at 71° W; the fitted crustal models change by less than 1 % there);
  - so the background seismicity model fills the circle: nearly uniform rates up to the Patagonian Mmax. Arteta makes it 0.6 g: no magnitude saturation above Mw 6.75 and a slow distance decay for large events (HAZ_01, Q3), so every background event within the 300 km integration distance counts nearly as much as a nearby one. The arcs are where the edges of the source zones enter that distance. This is the behaviour D-GMM-03 flags; the seismicity model gives no circle with the fitted models.
- **Why the coast from Copiapó to the Limarí is so high** (Pablo, after proximity): the moment-constrained rate model on the segments.
  - Segment 4 (26–30° S, the 1922 Vallenar segment, own b 0.86): the geodetic budget at χ 0.8 asks for N(Mw ≥ 8) = 0.021 per yr against 0.008 from the catalogue (× 2.6), and N(≥ 8.5) 0.0066 against 0.0013 (× 5; `if-05/tables/rates.csv`).
  - Interface PGA 475 yr at Copiapó (haz-03, fit): segments moment-constrained 0.76 g, segments seismic 0.59 g (own b) and 0.51 g (shared b), full margin 0.55 g (seismic) and 0.59 g (moment-constrained). The segment's own low b adds about 16 %.
  - At Chañaral and La Serena the moment-constrained segments give 1.10 and 1.01 g against 0.68–0.77 and 0.72–0.76 g from the catalogue.
- **Against the earlier rounds** (Pablo, 2 Dec: "the hazard is indeed too high, and don't know where the diff comes from"):
  - The GMMs of fit are psha_chile8's final set A (the same 12 models); psha_chile6 ran the 1R set (Abrahamson & Gülerce 2020, Parker 2020, Kuehn 2020, Montalva 2017; NGA-West2 crustal).
  - PGA 475 yr, mean of the three families combined (g; psha_chile6 `rock800_final/_report/fr_summary.csv`, psha_chile8 from `haz-03/tables/compare.csv`):

    | site | psha6 (1R) | psha8 (fit) | psha9 fit | psha9 fit-6.5 | psha9 CSN |
    |---|---|---|---|---|---|
    | Iquique | 1.18 | 1.03 | 0.86 | 0.98 | 0.79 |
    | Antofagasta | 1.37 | 1.24 | 1.04 | 1.16 | 0.97 |
    | Copiapó | 1.03 | 0.88 | 0.69 | 0.81 | 0.65 |
    | La Serena | 1.37 | 1.29 | 1.09 | 1.24 | 1.09 |
    | Valparaíso | 1.37 | 1.28 | 1.16 | 1.22 | 1.16 |
    | Santiago centro | 0.81 | 0.74 | 0.51 | 0.64 | 0.49 |
    | Concepción | 1.22 | 1.12 | 0.93 | 1.00 | 1.03 |

  - psha9 is the lowest of the three rounds at every one of these sites. With the GMMs unchanged since psha8, the drop comes from the source models (in-slab −2 to −34 %, interface −6 to −17 %).
  - A level that looks high against an outside map is common to every round and every set. The coastal sites lie above both the interface and the in-slab seismicity, and each family alone gives 0.8–1 g (La Serena, fit: interface 0.83, in-slab 0.84).
  - Montalva et al. (2017) is the highest model in both subduction families (La Serena: interface 1.03 g, in-slab 1.15 g; `haz-03/tables/hazard_models.csv`). It is in fit and in CSN. The comparison with the CSN and GEM maps is Q-66, not done here.
- **Where the 1.69 g is** (Pablo, 2 Dec): on the coast at Bosque Fray Jorge, just north of the Limarí mouth (30.63° S, 71.74° W). The 28 grid sites above 1.5 g lie there (30.5–30.9° S) and on the coast south of Huasco (28.8–28.9° S). This coast is the westernmost on that stretch, and both subduction families peak on it: interface 1.40 g and in-slab 1.13 g, against 0.82 and 0.83 g at La Serena and 0.76 and 0.60 g at Ovalle.
  - The 1.69 g is fit's maximum. fit-6.5 also peaks at 1.69 g, but south of Huasco (28.88° S, 71.54° W; interface 1.51 g); CSN peaks at 1.77 g at Fray Jorge.
  - **The tree branches at Fray Jorge** (Pablo, 2 Dec: "an extreme high value ... Should we do a tornado in Fray Jorge maybe?"; trial, not used: `trials/fray_jorge/branches.py`, `Fray_Jorge_coast.png`, `La_Serena.png`, `branches.csv`). Read from the haz-05 datastores, no new run: each branch of a tree level with the other levels at their weights, combined with the other families' means; the branches average back to the tree mean (checked).
    - Source branches move the total by −8 to +9 % (1.56–1.81 g): segments against full margin, (a, b), rate model, rupture scaling, in-slab (a, b). None brings Fray Jorge near La Serena.
    - The GMMs move it by −30 to +28 % (1.19–2.17 g). Interface: every model rises from La Serena to Fray Jorge (× 1.45–1.8; Montalva 1.84, Zhao 1.44, AG20 1.38, Youngs 0.78 g), so the interface value is the distance. In-slab: only Montalva 2017 rises (1.15 → 1.87 g); Abrahamson 2015, AG20 and Youngs give 0.48, 0.81, 0.73 g at Fray Jorge and 0.47, 0.88, 0.60 g at La Serena.
    - fit without Montalva 2017 in the in-slab family: 1.47 g at Fray Jorge (in-slab 0.69 g), 0.98 g at La Serena; without it in both families: 1.30 and 0.92 g.
    - The levels pruned from the tree (haz-02 tornado) stay within ±13 % at Chañaral, the city most like Fray Jorge, and within ±8 % at La Serena; GMMs give the largest rows there too.
  - **Against the CSN model** (Pablo, 2 Dec: "what is the difference between our model with csn GMMs and theirs"; from Report CSN_01 in `orchestration/CSN.md`, not rerun here): ours with the CSN GMMs is 1.2–1.8 × their published PGA 475 yr from Arica to Concepción, and 2.1 × at Fray Jorge (1.77 against 0.84 g). With the same GMMs the difference is the sources:
    - interface × 1.3 at Fray Jorge (1.27 against 0.96 g, CSN GMMs). Our full margin matches their GR; our segment fits on 29.9–32° S are 2.5 × their rate from Mw 5 to 7 (the a-value, same b), the moment-constrained branch 4.4 × at Mw ≥ 8. CSN_01 also found seg3's fit expects 8.7 events of Mw ≥ 7 in the catalogue windows against 3.8 observed;
    - in-slab: ours 1.43 g at Fray Jorge with the CSN GMMs (Montalva 2017 at weight 0.5). Our rates there are 2.1 × theirs at Mw 5 and 1.5 × at Mw 6–7, reach Mw 8.2 (theirs 7.4), and 23 % lie shallower than 50 km (theirs start at 50 km). Their in-slab is not distributed;
    - small: their Contreras & Boroschek (2015) branch, not in OpenQuake, about × 0.9 on theirs at PGA; Vs30 900 against 800, 1–2 %.
    - Their in-slab (Pablo's questions, 2 Dec): not in their repository (`data/restricted/mascsn26/github_73b5a8d/Openquake/SOURCES/`: interface, faults, 4 crustal zones); `MASCSN26.csv` holds only the totals of the full model, so their in-slab is in it but cannot be split out. It is split from the interface by depth, not laid on top of it: interface zones 1–3 from the trench to 50 km (bravo_2026 p. 38), in-slab zones 4–7 point sources in a 40 km layer below Slab2 between 50 and 160 km, 15–38° S, split at 18, 25 and 31° S, dips 45° and 135° to the slab, uniform and smoothed rates (p. 125–126). So their in-slab begins where Slab2 reaches 50 km, about 71.2° W at Fray Jorge's latitude, some 50 km inland of the coast, and there is none south of 38° S.
  - **What drives our interface above theirs** (Pablo, 2 Dec: "what is the real driver of increased interface hazard?"): first answered from rates per latitude band (trial `trials/interface_drivers/`, not used). Pablo, 3 Dec: "I believe you have some data, but not a real analysis." Replaced by the bridge below; the claim that the Mw 5–7 rates drive the difference was wrong (each magnitude slice moves the hazard by 1–4 %).
  - The interface difference with La Serena is distance, not the source model. Fray Jorge's coast lies 0.5° west of La Serena, and the interface (Slab2) is 25 km below it against 43 km below La Serena. Along the 30.63° S row the interface PGA falls from 1.40 g at the coast to 0.81 g at 71.24° W (Slab2 at 47 km), the value of La Serena (0.82 g) at the same longitude.
- **Why fit-6.5 is higher than fit** (Pablo, 2 Dec): it swaps out the models that give the lowest hazard. PGA 475 yr, fit-6.5 against fit (`haz-03/tables/hazard.csv`):

  | site | interface | in-slab | all three |
  |---|---|---|---|
  | Calama | +12 % | +44 % | +42 % |
  | Santiago centro | +13 % | +29 % | +25 % |
  | Copiapó | +12 % | +18 % | +17 % |
  | La Serena | +10 % | +10 % | +14 % |
  | Valparaíso | +9 % | −11 % | +5 % |
  | Concepción | +10 % | −19 % | +8 % |

  - Interface: one model changes. Youngs 1997 (0.55 g at La Serena, the lowest) is replaced by Parker 2020 (0.88 g).
  - In-slab: three of four change. Montalva 2017, Abrahamson 2015 and Youngs 1997 are replaced by Parker 2020, Zhao 2016 and Kuehn 2020. Parker is the highest in-slab model inland (Calama 0.99 g, Santiago 0.64 g); Montalva is the highest on the coast (Valparaíso 1.13 g, Concepción 0.54 g). So fit-6.5 is higher inland and lower at Valparaíso and Concepción.
  - The records behind the in-slab pick (psha_chile8 `gmm/tables/records` and `residuals_inslab`, PGA): 10 events of Mw ≥ 6.5, 133 records, median distance 173 km, 11 records within 60 km. On these records both in-slab sets have the same mean residual (+0.15, both predict slightly low). The records do not ask for the higher values; the difference is how the models extrapolate to the distances and magnitudes that control the hazard.
  - Interface: 36 events, 693 records, 101 within 60 km. On these, fit predicts about 20 % above the records (mean residual −0.19) and fit-6.5 about 8 % (−0.08). Montalva 2017 and Youngs 1997 both predict about 45 % above these records (−0.37, −0.38), yet they give the highest and the lowest hazard. The fit to the records does not decide the hazard level; the behaviour close to large ruptures does.

### The interface against the CSN model, factor by factor (trial, not used: `trials/interface_bridge/`)
Pablo, 2–3 Dec: "I want a full tornado of multiple coastal sites, concepcion northward. Matching GMMs and site conditions ... I want to understand all the reasons why we are being so much higher than CSN model (only the subduction interface of course)"; "I also want in the tornado completeness decisions"; "You didn't try the clustering? Declustering."; "try every parameter that we use different to them, and tell me ... the factors that contributes to increase the hazard in order of relevance ... ceteris paribus"; "I also want to see the effect of our catalog change".

**Setup**
- 15 coastal sites from Arica to Concepción: the 9 coastal cities of haz-03, Tocopilla, Taltal, Caldera, Constitución, and the grid points of the two maxima (Huasco coast, 28.88° S; Fray Jorge coast, 30.63° S). Interface only.
- The same ground motion and site for both models: our sets fit and csn read out of one union run, and each model alone; Vs30 800, rock class sI, backarc off, 3 σ, 600 km. None of the interface models of either set reads Z1.0 or Z2.5 (OpenQuake's list of required site parameters), so basin depth cannot amplify either model.
- Theirs: their interface file as distributed (three complex faults, 15–25, 25–36, 36–45° S, truncated GR, Leonard 2014). Ours: the if-05 tree; our full margin (seismic, ML, the three scaling relations at 1/3) as the end of the bridge.
- 12 OpenQuake jobs on this machine (calcs 722–733), 166 source files (the 33 paths of our tree included), each with source ids of its own.
- Checks:
  - our tree reproduces haz-03 and haz-05 (Fray Jorge 1.40 g, La Serena 0.83 g); their file reproduces CSN_01 (Arica 0.323 g);
  - our refits with our own settings reproduce stats-11 and the if-05 files to 10⁻⁴;
  - the slice sources add up to the full sources within 1 %;
  - the tree's branches average back to the tree.

**The result** (GMMs fit, PGA 475 yr; the steps from their interface to our tree, each the % change at that step):

| site | theirs (g) | ours (g) | ours / theirs | scaling Leonard → ours | MFD | extent | zone edges removed | our tree over the full margin |
|---|---|---|---|---|---|---|---|---|
| Arica | 0.32 | 0.40 | 1.23 | +10 % | +9 % | +2 % | −4 % | +4 % |
| Iquique | 0.54 | 0.68 | 1.25 | +11 % | +10 % | +1 % | −2 % | +4 % |
| Tocopilla | 0.66 | 0.87 | 1.31 | +10 % | +11 % | +2 % | +3 % | +2 % |
| Mejillones | 0.76 | 0.99 | 1.31 | +11 % | +12 % | +1 % | +5 % | −1 % |
| Antofagasta | 0.67 | 0.97 | 1.44 | +9 % | +13 % | +2 % | +8 % | +6 % |
| Taltal | 0.61 | 0.89 | 1.46 | +7 % | −2 % | −1 % | +26 % | +10 % |
| Chañaral | 0.75 | 0.92 | 1.22 | +8 % | −6 % | +2 % | +11 % | +6 % |
| Caldera | 0.87 | 1.10 | 1.26 | +9 % | −6 % | +2 % | +8 % | +12 % |
| Huasco coast | 1.11 | 1.39 | 1.26 | +10 % | −7 % | +2 % | +5 % | +15 % |
| La Serena | 0.71 | 0.83 | 1.17 | +9 % | −7 % | −1 % | +4 % | +13 % |
| Fray Jorge coast | 1.06 | 1.40 | 1.32 | +9 % | −7 % | +2 % | +3 % | +24 % |
| Los Vilos | 0.78 | 0.97 | 1.24 | +8 % | −7 % | +1 % | +4 % | +17 % |
| Valparaíso | 0.83 | 0.96 | 1.17 | +10 % | −7 % | +1 % | +4 % | +9 % |
| Constitución | 0.74 | 0.99 | 1.33 | +8 % | −6 % | +0 % | +14 % | +14 % |
| Concepción | 0.69 | 0.88 | 1.28 | +9 % | +2 % | −2 % | +14 % | +4 % |

With the csn set the ratios are 1.14–1.41 and every step the same within a few %. The binning of their GR (0.1 bins on our magnitudes) changes nothing (±0.6 %).

**The answer: what makes ours higher, in order** (net, from the step table above and the Shapley table below):
- **Arica to Antofagasta (ours 1.23–1.44 × theirs):**
  1. the MFD's rate of Mw ≥ 7: +14 to +15 % (our full margin has one rate per area; their zone 1 is less active per area);
  2. the scaling relation: +9 to +11 % (ours over Leonard);
  3. our tree: +2 to +6 % (moment-constrained rates; the segments are about neutral here);
  4. Mmax: +4 to +5 %; zone edges: +3 to +8 % at Tocopilla, Mejillones and Antofagasta;
  5. against us: our steeper b, −5 to −10 %.
- **Taltal to Constitución (1.17–1.46):**
  1. our tree: +6 to +24 %, mostly the segments with their moment-constrained rates (Fray Jorge +24 %, Los Vilos +17 %, Huasco +15 %);
  2. their zone edges: +3 to +26 % (Taltal +26 %, Constitución +14 %, Chañaral +11 %);
  3. the scaling relation: +8 to +10 %;
  4. against us: the MFD, −6 to −7 % (their zone 2 has more Mw ≥ 7.5 per area than our full margin).
- **Concepción (1.28):** zone edges +14 %, scaling +9 %, our tree +4 %, MFD +2 %.

**Each choice alone, ranked** (the change of our interface PGA 475 yr if only that factor were theirs; median over Arica–Antofagasta / Taltal–Constitución / Concepción, ordered by the mean absolute change over the 15 sites; `ranking_fit.png`, `ranking_fit.csv`; the csn set gives the same order with changes 5–15 % smaller):

| factor | kind | north | central | Concepción |
|---|---|---|---|---|
| declustering: the CSN's windows | catalogue treatment | −16 % | −16 % | −16 % |
| MFD rate of Mw ≥ 7: theirs | MFD (Shapley, their faults) | −12 % | +9 % | −8 % |
| their catalogue (our fit, our classes, our completeness) | catalogue | −8 % | −8 % | −8 % |
| moment-constrained rates: none (seismic only) | structure | −9 % | −10 % | −1 % |
| scaling relation: Leonard 2014 | rupture | −7 % | −7 % | −7 % |
| their magnitudes on our events (our fit, our completeness) | catalogue | −7 % | −7 % | −7 % |
| zone edges at 25 and 36° S | structure | −2 % | −5 % | −12 % |
| segments: none (our full margin only) | structure | 0 % | −8 % | 0 % |
| completeness: the CSN's Stepp tables | catalogue treatment | −5 % | −5 % | −5 % |
| MFD b-value: theirs | MFD (Shapley, their faults) | +7 % | +2 % | +8 % |
| MFD Mmax: theirs | MFD (Shapley, their faults) | −4 % | −3 % | −2 % |
| extent of their three faults | structure | −2 % | −1 % | +2 % |
| MFD shape (truncated / tapered): theirs | MFD (Shapley, their faults) | 0 % | 0 % | 0 % |
| their GR as written (bins) | other | 0 % | 0 % | 0 % |

- The rows are single swaps, not shares of one total. The catalogue rows (declustering, completeness, catalogue, magnitudes) are reasons why our MFD differs from theirs; the MFD rows are the net of all of them. Their declustering would lower ours by 16 %, yet their own fit undoes it (the provenance table below), so their published MFD ends close to ours.
- The settings both models share and the GMMs are not factors of the difference: Vs30 900 ±0.2 %, truncation ±2.5 %, Z1.0 and Z2.5 not read.

**What each factor is, and why it raises ours**
1. **Our tree.** On the central coast it is the largest single cause; in the north it adds little.
   - Segments: the segment half of the tree is 1.34 × the full-margin half at Fray Jorge, 1.09–1.23 × from Caldera to Constitución (Valparaíso 1.09), about 1.0 north of Antofagasta and at Concepción. Our seg2–seg4 own rates are high there (seg3 2.5 × the CSN rate at Mw 5–7, CSN_01).
   - Moment-constrained rates: +3 % on the full margin, about +10 % with the segments (seg3–seg5 budgets, D-HAZ-11); nothing from Valparaíso south.
   - The (a, b) percentiles: +1 %. Shared b on the segments: ±4 %.
2. **Their zone edges.** Their interface is three separate faults, so no rupture crosses 25° or 36° S, and the hazard dips near those latitudes. Removing the edges raises ours by 26 % at Taltal, 14 % at Constitución and Concepción, 11 % at Chañaral, 8 % at Antofagasta and Caldera; elsewhere ±5 %. Most of this comes from Mw ≥ 8.5 ruptures, which in their model cannot be longer than a zone.
3. **The scaling relation.** Leonard (2014, interplate) gives ruptures 0.65–0.8 × the area of Strasser's at Mw 7–9. Taking Strasser raises theirs by 5–8 %; our three relations at 1/3 add 1.5–2 % more; Thingbaijam alone would add 14–20 %. Larger ruptures put more sites above a rupture.
4. **The MFD on their faults** (Shapley decomposition over all 32 combinations of rate, b, Mmax, shape and scaling; `shapley_fit.png`):

   | ingredient, ours instead of theirs | Arica–Antofagasta | Taltal–Constitución | Concepción |
   |---|---|---|---|
   | rate of Mw ≥ 7 | +14 to +15 % | −5 to −8 % | +9 % |
   | b-value (ours 0.959; theirs 0.84, 0.92, 0.78) | −5 to −10 % | −1 to −2 % | −7 % |
   | Mmax (ours 9.75; theirs 9.3, 9.3, 9.6) | +4 to +5 % | +3 to +6 % | +2 % |
   | shape (tapered against truncated) | 0 | 0 | 0 |
   | scaling (Strasser against Leonard) | +7 to +8 % | +5 to +8 % | +7 % |
   | all five | +17 to +21 % | 0 to +3 % | +10 % |

   - North: our full margin has one rate per area along the margin; their zone 1 (15–25° S) is less active per area than our average, so ours has 15 % more of the Mw ≥ 7 that control the hazard there.
   - Central: their zone 2 has more Mw ≥ 7.5 per area than our full margin; on these sites our MFD is the lower one.
   - The b-value works against us everywhere: our steeper b gives fewer great events at the same rate of Mw ≥ 7.
5. **Extent of their faults** (their zone 1 to 15° S, ours to 15.5° S): ±2.5 %.

**Where the MFD difference comes from: the catalogue and its treatment.** One step of their treatment at a time, from our MFD to theirs, on their three faults with Leonard (`provenance_fit.png`; their method reimplemented from bravo_2026 pp. 30–38, 55, see the limits below):

| step | Arica–Antofagasta | Taltal–Constitución | Concepción |
|---|---|---|---|
| their declustering windows (100 km, 130 days × 3^(Mw−7)) | −16 to −19 % | −17 to −19 % | −19 % |
| their completeness (Stepp per zone) | −5 to −7 % | −4 to −6 % | −5 % |
| their zoning and Weichert fit (on our catalogue, our classes) | +19 to +23 % | +35 to +53 % | +9 % |
| their catalogue (our classes) | −2 to −4 % | −2 to −4 % | 0 |
| their Slab2 classes and what the reimplementation misses | −1.5 to −3 % | −2 to −6 % | +15 % |
| theirs / ours, all | −9 to −12 % | +1 to +7 % | −3 % |

- Their declustering and completeness alone would lower our rates by about a fifth. Their own fit (a GR line per zone, Weichert, no magnitude-error weights) then gives many more great events than our fit does on the same declustered catalogue: zone 2 b 0.82 against our 0.89 on that catalogue, and a zone 2 rate per area above the margin's.
- So their published GR is close to ours in the north (−9 to −12 %) and slightly above ours on the central coast (+1 to +7 %): their declustering lowers it, their fit raises it.
- On our own model, each of their choices alone (`tornado_fit.csv`, groups declustering, completeness, catalogue):
  - declustering of our catalogue: their windows −16 %; nearest neighbour −15 %; Uhrhammer −20 %; Gardner–Knopoff +5 %; Grünthal +14 % (the window methods with a flat b raise the great-event rates, as the tornado showed); their windows and their completeness −21 %; on the segments −11 to −31 %;
  - completeness: their Stepp tables −5 %; Hakimhashemi–Grünthal −2 % (its 8.0 year, 1570, is the method's default, not a detection: Q11); the automatic rule −3 %; Albarello −1 %; instrumental only +2 %; on the segments −14 to +5 % (their tables −6 to −14 %);
  - the catalogue, under our fit with our completeness tables held: their catalogue (our classes for the matched events) −8 %; their magnitudes on our events alone −7 %. So the magnitudes are nearly all of it: with them our margin b goes from 0.959 to 1.005, fewer great events at the same rate of small ones. Matched interface events of Mw 6–7 are 0.03 lower in theirs on average (17 % lower, 6 % higher); the great events mostly agree, and those that differ by 0.3–1.0 are 1513 (theirs 7.7, ours 8.7), 1575 (9.0, 8.3), 1751 (8.5, 9.0), 1877 (8.6, 8.9) and the 1960 foreshock (8.6, 7.8). The match covers 83 % of their Mw ≥ 7 and 29 of their 34 Mw ≥ 8; of our interface Mw ≥ 7.5 only 1615 is not in theirs. Re-measuring Mc(t) on the mixed catalogue moved the margin's table (5.1 from 1991 instead of 1964) and made the magnitude effect −12 %; the held tables are the clean comparison. Under their fit the catalogue moves their interface by −2 to −4.5 % (their magnitudes alone −2 to −10 %, the most in the north). On our segments: −14 to +1.5 %;
  - our Mmax pad: +0 instead of +0.2, −2.5 %; +0.4, +2 %.

**Disaggregation by magnitude** (their 475 yr level, rate per Mw slice from slice-only sources, `disagg_fit.png`):
- Mw 7–8.5 carries about half in both models: theirs 48–65 %, ours (full margin) 46–53 %. Pablo's reading holds.
- Ours has the heavier tail: Mw ≥ 8.5 carries 32–43 % of ours and 15–45 % of theirs (mostly 15–30 %); Mw ≥ 9 20–30 % against 9–21 %. Our margin runs to Mw 9.7 on a continuous surface; theirs stops at 9.3 (zones 1, 2) and inside a zone.
- An earlier claim of mine, that the Mw 5–7 rates drive the difference, was wrong: each magnitude slice of the MFD moves the hazard by 1–4 %.

**Interactions.** The steps compound very little. The ladder run in the opposite order gives the same factors within a few %; the largest gap is Taltal's zone edges (× 1.27 one way, × 1.23 the other). In the Shapley decomposition every factor alone, from either end, is within 2 % of its Shapley share.

**Ground motion and site, for both models together** (change of ours / theirs): Vs30 900 ±0.2 %; truncation 2.5 σ or 4 σ ±2.5 %. Per GMM, AG20 and Zhao 2016 widen the gap (up to +15 % at Taltal), Youngs 1997 narrows it (to −19 %); Montalva 2017 and Idini 2017 are within ±7 % of the set (`gmms.png`).

**Limits**
- Their classification, completeness and fit are reimplemented from their report, not run: the completeness years are read off their Figures 16, 19 and 22; a strict Slab2 buffer on their depths misses great events their report counts as interface (1868, 1922, 1995, 2001, 2010), so their classes are not reproduced. On their catalogue my fit gives their Table 16 rate of Mw ≥ 8 within 2 % in zone 1, +23 % in zone 2 and −20 % in zone 3; the last row of the provenance table holds that residual.
- Their in-slab is not distributed and is not part of this comparison.
- Their published values also carry their Contreras & Boroschek (2015) branch, not in OpenQuake (about × 0.9 on their PGA, CSN_01), and Vs30 900; neither is in the comparisons here.

### haz-06: the pruned interface at the 21 sites (3 Dec; step 1 of the work order)
Pablo, 3 Dec: "Run the first for sure, lets see it and then we evaluate the grid/tornado".
- Run: `runs/hazard/haz-06`, the three trees at the 21 sites (PGA, SA(0.2), SA(1.0); 475 and 2475 yr; union of fit, fit65, csn): interface from `if-06` (10 branches, 20 files, 120 realizations), in-slab `is-04` and crustal `cr-21` as in haz-03. On this machine (rs1 and rs28 did not resolve, 3 Dec): calcs 737 (interface, 1 037 s), 738 (in-slab, 576 s), 739 and 740 (crustal, 242 and 525 s).
- Checks: the in-slab and crustal curves equal haz-03's (relative difference ≤ 1e-4); the interface and the total equal the reweighting preview (`trials/pruned_tree/pruned.csv`) at every site to 0.1 %. Tests pass (11).
- PGA 475 yr, set fit (`tables/hazard.csv`, `compare.csv` against haz-03):

  | site | interface haz-03 → haz-06 (g) | change | three families (g) | change |
  |---|---|---|---|---|
  | Arica | 0.40 → 0.35 | −12 % | 0.54 → 0.51 | −6 % |
  | Iquique | 0.68 → 0.63 | −7 % | 0.86 → 0.83 | −4 % |
  | Mejillones | 0.99 → 0.87 | −12 % | 1.15 → 1.06 | −7 % |
  | Antofagasta | 0.97 → 0.80 | −17 % | 1.04 → 0.90 | −13 % |
  | Chañaral | 0.92 → 0.78 | −15 % | 1.01 → 0.89 | −12 % |
  | Copiapó | 0.63 → 0.54 | −14 % | 0.69 → 0.62 | −10 % |
  | La Serena | 0.83 → 0.72 | −13 % | 1.09 → 1.03 | −6 % |
  | Los Vilos | 0.97 → 0.88 | −10 % | 1.14 → 1.07 | −6 % |
  | Valparaíso | 0.97 → 0.94 | −3 % | 1.16 → 1.14 | −2 % |
  | Santiago centro | 0.37 → 0.35 | −4 % | 0.51 → 0.50 | −2 % |
  | Concepción | 0.88 → 0.85 | −4 % | 0.93 → 0.90 | −3 % |
  | Valdivia | 0.56 → 0.54 | −5 % | 0.59 → 0.57 | −4 % |
  | Puerto Montt | 0.38 → 0.36 | −5 % | 0.41 → 0.40 | −4 % |

  Median over the sites: interface −5.9 % (mean), −8.8 % (median of the tree); in-slab and crustal 0.
- Two fixes in `src/psha9/hazard/tables.py` found on this run: `compare` read every GMM set of the earlier run against this run's model set (it showed in-slab and crustal changes of −30 to +55 % that do not exist; haz-03 compared with haz-01, which held one set, so it did not show there); `tornado` now returns nothing when the run has no tornado rows (it stopped on the missing reference row). `tests/test_hazard.py::test_labels_read_back` counted 12 realizations, the three scaling relations of if-05; it now counts paths × GMMs.
- Fray Jorge coast and Huasco coast (the grid's two maxima) are not in haz-06: it ran the 21 sites of haz-03 (`sites: null`, the cities and the extra towns) to compare one to one. Their pruned values come from the preview (`trials/pruned_tree/pruned.csv`, the bridge's tree job at the 15 coastal sites, reweighted), which haz-06 reproduces at every shared site: Fray Jorge coast interface 1.40 → 1.28 g (−9 %), total 1.69 → 1.61 g (−5 %); Huasco coast 1.39 → 1.21 g (−13 %), 1.61 → 1.47 g (−8 %). Fray Jorge drops least because what makes it high is untouched by the pruning: 25 km above the interface, seg3's seismic fit (2.3 × its Mw ≥ 7 record) and the in-slab with Montalva 2017 (1.13 g of in-slab at haz-05).
- The grid and the tornado (steps 1b and 2): the interface grid is 12 jobs that took 2.9 h and 2.8 h on rs1 and rs28 together (haz-05); on this machine (8 cores against 64 and 96) it would take days, so it waits for rs1 / rs28. The tornado rows (about 36 jobs, fit, Mw ≥ 5.5) would take about 2 h here.

### haz-07: the tornado of the pruned model at 25 sites (4 Dec)
Pablo, 4 Dec: "Add both, and something else you consider worth to put in the coast to settle the interface/inslab scenario soon. We can go with the tornado, and please keep extra clarity on what will be the ingredient combination that is kicking hazard so high."
- Sites: the 21 of haz-06 and four on the coast of 28.9–30.6° S (config `extra_sites`): the grid's two maxima, Huasco coast and Fray Jorge coast, and a profile east of Fray Jorge on its latitude, Fray Jorge 24 km E and Ovalle. On the profile the interface lies 25 km below the coast and about 47–50 km below Ovalle, where the CSN's in-slab starts (bravo_2026 p. 38); it separates distance from source.
- Jobs (`runs/hazard/haz-07/jobs`, 63): the three trees (if-06, is-04, cr-21; union fit, fit65, csn), every interface row of if-06 (30) and in-slab row of is-04 (19) with the GMM rows (4 each), the crustal reference for the totals. The crustal rows are not rerun (haz-02 has them; crustal is not the coastal question).
- Trial rows (trial, not used: `trials/tornado_rows/run.py`, jobs in `trials/tornado_rows/jobs/`): mags, hg, csn_mags (against row_if_ref), seg_area, seg3rec (against row_if_seg), from50 (against row_is_reference), at the same sites and settings, measured as `tables.tornado` measures the run's rows. The if-05 files they were cut from equal if-06's except for the source ids (checked).
- Not started (4 Dec, 20:00): Pablo asked for rs1 and rs28, but the VPN cannot be brought up from here: `gfzvpn status` and `forticlient-cli vpn list` answer "FortiClient VPN trial has expired. Please contact your administrator or connect to EMS for license activation." The message is misleading: the FortiClient service (`forticlient.service`, fctsched) on pansito stopped at 13:40 and the CLI answers this way without it; it needs `sudo systemctl start forticlient` (Pablo). On this machine the 69 jobs take about 4–5 h (haz-06's trees 40 min at 21 sites; about 3–4 min per row job).
- Started (4 Dec, 20:26) on rs1 after the VPN came up from the iPad (`sudo -n systemctl start forticlient` by a sudo rule Pablo added; FortiClient set to the external browser for the login): the trees, the interface rows and the crustal reference (39 jobs, `jobs_rs1.txt`; `tree_if` 203 s). rs28 not used (Pablo: "Don't use RS28"): another user's jobs hold it (load 161 of 192 cores, 393 GB of memory; ours 0.1 GB). rs80 has no conda, OpenQuake or repo copy. The 24 in-slab rows (`jobs_rs1_inslab.txt`) and the six trial rows follow on rs1 in that order (Pablo: "just send them to Ares 1"), each queue started when the one before reports done.
- rs80 (Pablo's desktop, 24 cores, 125 GB; Pablo: "try to build the PSHA 9 environment ... get Ares 80 ready"): `/opt/miniforge3` (mamba 2.9.0) already holds an env `psha9` of 25 Nov with OpenQuake 3.26.2, but 33 packages differ from `psha9-linux64.lock`, among them the BLAS (MKL instead of OpenBLAS); left as it is. A second env `psha9_lock` was built from the lock (`~/psha_chile9/env_build.log` on rs80): identical to it (`conda list --explicit --md5` against the lock, 0 differences), OpenQuake 3.26.2. rs80 added to `config/hosts.yaml` (12 of 24 cores, half the machine as the others); `remote check --host rs80` passes. Not used by haz-07.
- The ingredients: at the coastal sites, the tornado (one at a time) and the combination of the candidates together (in-slab from 50 km, in-slab without Montalva 2017, seg3 at its record, the CSN magnitudes, the CSN GMMs), with each family's share.
- Ran: the 63 jobs on rs1 20:26–22:13 (interface 20:26–21:38, in-slab 21:39–22:13), the six trial rows 22:13–22:22 (calcs 166–171, 61–107 s each); pulled (833 MB, `calcs/rs1`), tables and check figures made. The trees equal haz-06 at the 21 shared sites (`compare.csv`, 0.0 %), and the new sites equal the preview (Fray Jorge coast 1.60 against 1.61 g, Huasco coast 1.47 g).
- The four new sites, PGA 475 yr, set fit (total / interface / in-slab / crustal, g): Huasco coast 1.47 / 1.21 / 0.98 / 0.19; Fray Jorge coast 1.60 / 1.28 / 1.13 / 0.14; Fray Jorge 24 km E 1.20 / 0.97 / 0.84 / 0.13; Ovalle 0.86 / 0.70 / 0.60 / 0.14. Over the 50 km of the profile both subduction families fall alike (interface −45 %, in-slab −47 %): the peak on this coast is distance to both, not one family.
- The tornado (`tables/tornado.csv`; the trial rows in `trials/tornado_rows/tornado_trial.csv`; PGA 475 yr, total of the three families):
  - single GMMs are the largest rows everywhere: the in-slab Montalva 2017 alone +37 % at Fray Jorge coast, +25 % at Huasco coast, +23 % at Valparaíso; the interface Youngs 1997 alone −25 to −30 %, Idini 2017 alone −21 to −29 %;
  - source rows: `seg_geo08` (the segment moment-constrained rates, out of the tree since D-IF-14) +15 to +46 %; `from50` −20 % at Fray Jorge coast, −14 % Huasco coast, −12 % Valparaíso, −10 % La Serena, −9 % Mejillones; `seg_area` −20 % and `seg3rec` −17 % at Fray Jorge coast (both against the segment path, which has weight 0.5 in the tree, so about half that on the tree); `b_shared` +16 to +20 % at Valparaíso and Concepción; `decl_uhrhammer` −9 to −17 %; `csn_mags` −2 to −6 %; `mags` and `hg` +0.1 to +0.4 % (nothing).
- The ingredients (trial, not used: `trials/tornado_rows/ingredients.py`, `ingredients.csv`, `ingredients.png`; ratios of the rows put on the trees, PGA 475 yr, total): the model is 1.2–1.9 × the CSN's published total on the coast (Fray Jorge coast 1.60 against 0.85 g, 1.89 ×).
  - Alone, at Fray Jorge coast: in-slab from 50 km −17 %, in-slab without Montalva 2017 −15 %, seg3 at its record −8 %, CSN magnitudes −1 %, CSN GMM set +7 % (the CSN set gives Montalva 2017 half the in-slab weight). The two in-slab changes together −20 %.
  - Added one after another (in-slab from 50 km, seg3 at its record, CSN magnitudes, CSN GMM set): Fray Jorge coast 1.60 → 1.33 → 1.13 → 1.10 → 1.01 g; Huasco coast 1.47 → 1.12; Mejillones 1.06 → 0.84; La Serena 1.03 → 0.87; Valparaíso 1.14 → 0.91. Still 1.1–1.4 × the CSN north of 34° S (Fray Jorge coast 1.20 ×).
  - The same three source changes with our GMMs and Montalva 2017 out of the in-slab set: Fray Jorge coast 1.04 g, 1.2–1.5 × the CSN.
  - South of 35° S the CSN set raises the total (Talca +16 %, Concepción +13 %, Valdivia +48 %), through its crustal model (Arteta 2023); the CSN GMMs do not explain the south.
- What holds the coast up, in order: (1) the in-slab at short distance, its sources above 50 km and Montalva 2017, which overlap (each about −15 %, both −20 % at Fray Jorge coast; −13 to −16 % at Huasco coast, Mejillones, Valparaíso); (2) seg3's fit, only 29.9–32° S (−8 % at Fray Jorge coast, −7 % Los Vilos); (3) the CSN magnitudes, small (−1 to −3 %). The remaining 1.1–1.4 × is not one of these levers; the interface GMMs at short distance (Youngs and Idini alone −21 to −30 %) and the site (Vs30 800 against their 900) are not separated here.

### Work order after IF_04 and CAT (3 Dec)
Pablo, 3 Dec: "IF is ready, CAT is ready. I'm not understanding very well what we just did. Please write a summary of what we will be trying now."

**What we learned today, in short**
- Our coastal hazard is 1.3–1.9 × the CSN's. Two of the reasons were choices we have now dropped: moment-constrained rates on the segments and the Thingbaijam scaling. IF has built the pruned interface (`if-06`).
- Our catalogue choices hold: our b is the most stable over fit floors of four homogenisations (ours, CSN, Candia, Cabello; CAT, `docs/methods/CATALOGUE.md` section 4), and the catalogues agree on Mw ≥ 6 within 3 %. Corrections of 1751 and 1575 are prepared for the next catalogue run (+1 % at Mw ≥ 8).
- Fray Jorge and Los Vilos stand out because of one segment (29.9–32° S). It has many Mw 5–6 earthquakes but few large ones, and its fit, which extrapolates from the small ones, expects 2.3 × the Mw ≥ 7 of its history. Not the Illapel aftershocks, not b, not the floor alone, and merging it with the segment to the north does not help.
- Along the margin the large earthquakes follow fault area, not the count of small ones (r 0.88 against 0.08). GEM, New Zealand 2022 and USGS 2023 Alaska place large interface events by area, moment or paleoseismology. So a test row gives every segment the margin's rate per unit area. It fits the Mw ≥ 7 history better and the Mw ≥ 8 history worse.
- In-slab: the CSN starts its in-slab at 50 km depth; we split uncertain events between classes. Our in-slab above 50 km is 16 % of the rate and 18–57 % of the coastal in-slab hazard.

**What we do now, in order**
1. **The official hazard with the pruned interface** (`if-06`): the three family trees at the 21 sites, then the PGA grid, on rs1 and rs28 as haz-03 / haz-05. Check against the preview (`trials/pruned_tree/pruned.csv`: coastal interface −7 to −17 % north of 30° S, −2 to −5 % south of Valparaíso).
2. **The tornado, for testing (not the tree)**, against the new reference, at the 21 sites: the 30 interface rows of `if-06` (with `seg_geo08`) and the six rows prepared today (`trials/tornado_rows/rows.csv`), each one question:
   - `mags`: 1575 at 9.0 and 1751 at 8.5 (expected +1 %);
   - `hg`: the Hakimhashemi–Grünthal high end of the completeness table (+1 %);
   - `csn_mags`: the CSN's magnitude conversions near Mw 5 (−7 %);
   - `seg_area`: every segment at the margin's rate per unit area (Fray Jorge down, the south up);
   - `seg3rec`: the most seg3 can matter (Fray Jorge interface −18 %);
   - `from50`: in-slab from 50 km down, as the CSN (total −4 to −18 % on the coast).
3. **Decisions with the tornado in hand** (D-LT-01: a level becomes a branch at ≥ 10 % at some city): Q-90 (in-slab above 50 km), Q14 (segment rates).
4. **The remaining factors, one at a time:** in-slab rates on 26–32° S (2.1 × the CSN at Mw 5); ground motion at short distance (Montalva 2017 in both sets); the in-slab scaling (Q-91); the crustal model against the CSN (not compared yet).
5. **One catalogue run when the changes are gathered** (the 1751 and 1575 overrides, and whatever steps 3–4 decide), then STATS, IF, IS, CR and the final hazard.

### The pruned interface tree and the shallow in-slab at the control sites (trial, not used: `trials/pruned_tree/`, `trials/inslab_coast/`)
Pablo, 3 Dec: "i believe our classification/catalog should best for intraslab as theirs (eg csn just crop it and assign seismicity ro interface right?). Could be we are adding too mcuh through werights? About Montalva, did we ovserved a subszantial difference with their gmm set?" and "we should rerun, but for the coastal cities (maybe all controls)".

**Pruned interface tree** (`trials/pruned_tree/pruned.py`, `pruned.csv`). The prunings of Q7 and Q8 (no moment-constrained rates on the segments, levels kept, Thingbaijam out) only remove branches, so the pruned tree is the haz-03 / haz-05 results with new path weights; no rerun is needed for these numbers. The official run waits for IF's new source tree. 21 sites of haz-03 (PGA, SA(0.2), SA(1.0), 475 and 2475 yr) and six grid points of haz-05 (PGA); GMM set fit; in-slab and crustal unchanged.

| site | interface now → pruned (g) | change | three families now → pruned (g) | change |
|---|---|---|---|---|
| Arica | 0.40 → 0.35 | −12 % | 0.54 → 0.51 | −6 % |
| Iquique | 0.68 → 0.63 | −7 % | 0.86 → 0.83 | −4 % |
| Tocopilla (grid) | 0.85 → 0.79 | −7 % | 0.94 → 0.88 | −6 % |
| Mejillones | 0.99 → 0.87 | −12 % | 1.15 → 1.06 | −7 % |
| Antofagasta | 0.97 → 0.80 | −17 % | 1.04 → 0.90 | −14 % |
| Taltal (grid) | 0.88 → 0.74 | −17 % | 0.96 → 0.83 | −13 % |
| Chañaral | 0.92 → 0.78 | −15 % | 1.01 → 0.89 | −12 % |
| Caldera (grid) | 1.11 → 0.97 | −13 % | 1.19 → 1.07 | −10 % |
| Huasco coast (grid) | 1.39 → 1.21 | −13 % | 1.61 → 1.47 | −8 % |
| La Serena | 0.83 → 0.72 | −13 % | 1.09 → 1.03 | −6 % |
| Fray Jorge coast (grid) | 1.40 → 1.28 | −9 % | 1.69 → 1.61 | −5 % |
| Los Vilos | 0.97 → 0.88 | −10 % | 1.14 → 1.07 | −6 % |
| Valparaíso | 0.96 → 0.94 | −3 % | 1.16 → 1.14 | −2 % |
| Santiago centro | 0.37 → 0.35 | −4 % | 0.51 → 0.50 | −2 % |
| Constitución (grid) | 0.97 → 0.95 | −2 % | 1.01 → 0.99 | −2 % |
| Concepción | 0.88 → 0.85 | −4 % | 0.93 → 0.90 | −3 % |
| Valdivia | 0.56 → 0.54 | −5 % | 0.59 → 0.56 | −4 % |
| Puerto Montt | 0.38 → 0.36 | −5 % | 0.41 → 0.40 | −4 % |

South of Puerto Montt the interface drops 2–7 % and the total under 1.5 %. SA(0.2) and SA(1.0) drop about 1.2 × as much as PGA (Antofagasta total −17 and −16 %); 2475 yr about as much as 475 yr (Antofagasta −13 %). Pruning takes most north of 30° S (interface −7 to −17 %); from Valparaíso south 2–5 %.

**The CSN's in-slab is a crop.** Their interface zones run from the trench to 50 km and their in-slab zones from 50 to 160 km (bravo_2026 pp. 38, 125): every earthquake shallower than 50 km in the interface zones counts as interface, whole zones and no weights. Ours splits an event by its class weights: on 26–32° S, Mw ≥ 5, 19 % of the in-slab weight lies shallower than 50 km (123.6 of 639), 90 % of it from split events (396 events, mean w_interface 0.69, so each gives about a third to the in-slab); west of 71° W the share above 50 km is 57 %. The weights add no events (they sum to one), but they put a third of each split event into the in-slab family at shallow depth under the coast, where the in-slab models are strongest.

**The in-slab without hypocentres shallower than 50 km** (`trials/inslab_coast/cut.py`, calc 734 on this machine, 301 s; the is-04 reference path; every point source's rates times its probability at 50 km and deeper; 2 780 of 17 890 sources dropped, the in-slab N(Mw ≥ 5) 34.3 → 28.8 per year). The reference path reproduces the in-slab tree of haz-03 within 2 % at the cities. In-slab PGA 475 yr (`inslab_cut.csv`):

| site | fit: all → from 50 km (g) | change | csn: change |
|---|---|---|---|
| Arica | 0.40 → 0.39 | −2 % | −2 % |
| Iquique | 0.55 → 0.46 | −16 % | −23 % |
| Mejillones | 0.67 → 0.37 | −44 % | −51 % |
| Antofagasta | 0.48 → 0.36 | −25 % | −31 % |
| Caldera | 0.54 → 0.38 | −30 % | −35 % |
| Huasco coast | 0.97 → 0.49 | −50 % | −56 % |
| La Serena | 0.83 → 0.68 | −18 % | −22 % |
| Fray Jorge coast | 1.13 → 0.48 | −57 % | −64 % |
| Valparaíso | 0.74 → 0.43 | −42 % | −48 % |
| Concepción | 0.35 → 0.18 | −50 % | −54 % |
| Calama, Santiago centro | 0.58, 0.39 | 0 to −1 % | 0 to −2 % |

The in-slab sources above 50 km are 16 % of the in-slab rate but 18–57 % of the in-slab hazard on the coast; inland nothing changes. The crop would move these events to the interface; that part is not run (the interface rates come from the whole margin, and a magnitude slice of Mw 5–7 moves the interface hazard by 1–4 %, bridge above).

**The three families together** (`trials/inslab_coast/total.py`, `total.csv`, `total.png`; in-slab from the reference path; interface and crustal from haz-03 at the cities, the haz-05 grid at its nearest point elsewhere), PGA 475 yr, against the CSN's published total (their GMMs, Vs30 900):

| site | fit: now / pruned / pruned + in-slab from 50 km (g) | csn set: same three (g) | CSN published (g) |
|---|---|---|---|
| Iquique | 0.86 / 0.83 / 0.78 | 0.79 / 0.77 / 0.69 | 0.53 |
| Mejillones | 1.15 / 1.06 / 0.94 | 1.13 / 1.07 / 0.86 | 0.63 |
| Antofagasta | 1.04 / 0.90 / 0.86 | 0.97 / 0.86 / 0.79 | 0.56 |
| Caldera | 1.18 / 1.06 / 1.01 | 1.11 / 1.02 / 0.93 | 0.71 |
| Huasco coast | 1.61 / 1.47 / 1.26 | 1.60 / 1.51 / 1.14 | 0.90 |
| La Serena | 1.09 / 1.02 / 0.93 | 1.09 / 1.05 / 0.90 | 0.61 |
| Fray Jorge coast | 1.69 / 1.60 / 1.32 | 1.77 / 1.72 / 1.21 | 0.85 |
| Valparaíso | 1.16 / 1.14 / 1.02 | 1.15 / 1.14 / 0.92 | 0.69 |
| Concepción | 0.93 / 0.89 / 0.86 | 1.03 / 1.01 / 0.96 | 0.57 |

- With both changes and the CSN GMMs ours is still 1.3–1.7 × their published total (Fray Jorge 1.42 ×, Antofagasta 1.41 ×, Concepción 1.68 ×). What remains: on the interface, the MFD rate, scaling and Mmax in the north and their zone edges at Taltal and Concepción (bridge above); their Contreras & Boroschek branch (about × 0.9 on theirs) and Vs30 900; the crustal family, not compared.
- The Fray Jorge and Huasco peaks are mostly the shallow in-slab: with both changes the coast from Caldera to Los Vilos falls from 1.1–1.7 g to 0.9–1.3 g, and Fray Jorge is no longer far above La Serena (1.32 against 0.93 g, fit).

**Montalva 2017 and the CSN GMM set.** No: the CSN set gives more in-slab hazard on the coast than ours, not less. Their in-slab set is Montalva 2017 and Youngs 1997 at 0.5 each (`config/model.yaml`, csn); ours (fit) holds Montalva 2017 at a quarter. In-slab PGA 475 yr, csn / fit (haz-03): 1.05–1.24 on the coast (Mejillones 1.20, Valparaíso 1.19, Concepción 1.24; Fray Jorge 1.26, Huasco 1.20 from the trial), about 1 at Arica and Santiago, 0.86 at Calama. Per model at La Serena (fit and fit-6.5 models, haz-03 `hazard_models.csv`): Parker 2020 1.32 g, Montalva 2017 1.15, AG20 0.89, Kuehn 2020 and Zhao 2016 0.70, Youngs 1997 0.60, Abrahamson 2015 0.47. The cut removes more with the csn set (−22 to −64 %), because Montalva's high values come from short distances.

### Tornado rows prepared, not run (3 Dec; trial, not used: `trials/tornado_rows/`)
Pablo, 3 Dec: "I added Hocking et al 2021. It could change a magnitude. ... Read Hocking and decide if we further change 1575 to 9.0. Therefore, one tornado row is the magnitudes of this modification, with our old table. The other row, is to stick faithfully to HG2012 results in the historical period ... You can stick with 7.0 until 1904 and 7.5 to 1834, so we only check the high earlier end of the table." And: "Cat reported about magnitude 5 to 6s. Let's check again that (dont run tornado yet, just save what will be included therein)".

**1575 after Hocking et al. (2021)** (`refs/catalogs/hocking_etal_2021.pdf`, not yet in `docs/REFERENCES.md`). The paper is about the 1737 tsunami at Chaihuín; on 1575 it summarises earlier work: the historical and geological evidence "suggest that the 1575 earthquake was similar in size and extent to that in 1960, and that both were much larger than those in 1737 and 1837" (hocking_2021 p. 2, citing Cisternas et al. 2005, Moernaut et al. 2014 and others), and it speaks of "the 1575 and 1960 Mw > 9 earthquakes" (p. 8). With cisternas_2005 p. 404 and ruiz_2018 p. 48 (CAT, 3 Dec), the sources agree on a 1960-like giant. Decision: 1575 to Mw 9.0, the lower end of "Mw > 9", as the CSN has it (CAT2025). Hocking gives no magnitude for 1737 ("not the magnitude", p. 7): 1737 stays 7.5.

**The rows** (`rows.py`, `rows.csv`, `fits.csv`; each refits the margin and the seven segments as stats-11 does, tapered ML, own b, cat-23, the stats-11 Mc(t) steps; the margin source files of the reference path, Strasser and Allen–Hayes, are `sources/<row>_<msr>.xml`, if-05's files with the refitted MFD):

| row | change | margin b | N(≥ 7) | N(≥ 8) | N(≥ 8.5) | segments, N(≥ 8) |
|---|---|---|---|---|---|---|
| reference | cat-23, D-STA-03 (7.0 from 1905, 7.5 from 1830, 8.5 from 1550) | 0.959 | 0.354 | 0.0387 | 0.0125 | |
| `mags` | 1575 Mw 9.0, 1751 Mw 8.5 (lomnitz_2004 p. 370, D-CAT-26); D-STA-03 | 0.958 | +0.6 % | +0.9 % | +1.0 % | seg1 +9 % (1575), seg2 −1 % (1751), others 0 |
| `hg` | 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step | 0.957 | +0.8 % | +1.2 % | +1.4 % | seg7 −7 % (1513, 1604 out), seg3 −4 %, seg5 −3 %, seg1, seg2 +2 to +3 % |
| `csn_mags` | the CSN Mw on matched events, stats-11 tables held (the bridge's fit, HAZ_02 Q6) | 1.005 | −10.5 % | −19.4 % | −23.0 % | not written (margin row) |
| `seg_area` (segment path) | every segment the margin's rate per unit area and b, own Mmax and corner (Q14) | 0.959 | seg3 −63 %, seg4 −39 %, seg1 +80 %, seg7 +29 % | seg3 −65 %, seg1 +45 % | | expected / observed Mw ≥ 7: 0.58–1.43, all inside the band |
| `seg3rec` (segment path) | seg3's MFD × 0.435, its record of Mw ≥ 7 (Q14 bound) | – | seg3 −56 % | seg3 −56 % | | interface at Fray Jorge −18 %, Los Vilos −14 %, La Serena −6 % (`trials/seg_fits/hazard.csv`) |

- `hg`, why 8.0 from 1730 and no 8.5 step. Hakimhashemi–Grünthal with enough events above Mw 8 gives the 1730s in each grouping that can be tested: Mw ≥ 8.0 as one class (26 events) 1730; the paper's classes, [M − 0.25, M + 0.25] (hakimhashemi_2012 p. 2536), with its rule that a class cannot be complete later than a smaller one (Fig. 8 caption, p. 2537), give 7.5 and 8.0 from 1738 (the 8.0 class alone 1878). Mw ≥ 8.5 has 11 events: "data are too scarce; the new method cannot be applied" (Table 1, p. 2539), so no 8.5 step, and the 1550 step goes. The row counts the Mw ≥ 8 events from 1730 (1730 itself included) and none before.
- The method is unstable with so few events: moving the class limits by 0.25 moves the 7.5 year from 1834 to 1738, the 8.0 year from 1570 (the default, Q11) to 1878 or 1730. The row follows Pablo's choice (7.0 and 7.5 as stats-11, the high end from 1730).
- Both new rows move the margin rates by about 1 % at Mw ≥ 8, inside the bootstrap spread (b_sd 0.026); expected hazard change under 1 %.
- `csn_mags` has one more bin than if-05 (their 1960 at 9.55 rounds to 9.6).
- What `seg_area` is (Pablo, 3 Dec: "i dont get what you did to partition the margin rate by the area. So then what is the model of the segments?"). The same seven segment faults as the tree's segment branch, ruptures still stopping at the limits, each with its own Mmax and corner (seg1 9.7, seg2 9.2, seg3 8.5, seg4 8.7, seg5 8.2, seg6 9.1, seg7 9.2). Only the MFD's level and slope change: b is the margin's (0.959) and the rate of Mw ≥ 5 is the margin's (29.26 / yr) times the segment's share of the fault area. seg3: 6.26 % of the area, so 1.83 / yr of Mw ≥ 5 (its own fit: 4.28); seg1: 27.3 %, 8.00 / yr (own 2.83). The seven together carry the margin's Mw ≥ 5 (29.26); at Mw ≥ 8 they carry 0.035 against the margin's 0.039, because each tapers at its own corner. It is the full-margin branch's rate density with the segment branch's rupture limits.
- The in-slab row `from50` (D-IS-13) is in `rows.csv` too: `trials/inslab_coast/jobs/row_is_from50`, stopped on 3 Dec.

**The Mw 5–6 magnitudes (CAT, D-CAT-26), checked against the fit floor** (`rows.py floors`, `floors.csv`; margin, stats-11 tables held, tapered ML):

| floor | b, ours | b, CSN Mw | N(≥ 8), ours | N(≥ 8), CSN Mw | CSN / ours |
|---|---|---|---|---|---|
| 5.0 (D-STA-04) | 0.959 | 1.005 | 0.0387 | 0.0312 | 0.81 |
| 5.2 | 0.944 | 1.023 | 0.0419 | 0.0282 | 0.67 |
| 5.4 | 0.939 | 0.979 | 0.0430 | 0.0350 | 0.81 |
| 5.6 | 0.928 | 0.944 | 0.0450 | 0.0408 | 0.91 |
| 5.8 | 0.931 | 0.921 | 0.0446 | 0.0444 | 1.00 |
| 6.0 | 0.939 | 0.906 | 0.0433 | 0.0463 | 1.07 |

- CAT's finding holds: the CSN magnitudes lower our large-event rates only while the fit starts at Mw 5.0–5.4, where the two conversions (we convert ISC MS, they ISC mb) move events across the floor. From a floor of 5.6 up the two catalogues give the same rates of Mw ≥ 8 within 10 %.
- On our own catalogue the floor of 5.0 gives the lowest rates of Mw ≥ 8 of all floors (0.0387 against 0.042–0.045 from 5.2 up); b over 5.0–5.8 stays within 0.031, about one b_sd (D-MAG-12). The floor is set by criteria (D-STA-04, D-LT-02), so this is stated, not a row.
- Stability: ours keeps b within 0.031 from 5.0 to 6.0; the CSN magnitudes on the same events drift from 1.023 to 0.906. A b that holds when the floor moves is what homogeneous magnitudes down to 5.0 give (D-MAG-12), so the `csn_mags` row measures a conversion choice at Mw 5, not our large-event rates. Arithmetic of the −19 %: the CSN magnitudes put 10.5 % more events above 5.0 and raise b by 0.046; over the three units from 5 to 8, 1.105 × 10^(−0.046 × 3) = 0.80.
- The CSN's completeness analysis groups events in 1-unit bins above Mw 5 (bravo_2026 p. 56); I found no stated minimum magnitude of their Weichert fit.
- Which catalogue (Pablo, 3 Dec: "The csn magnitudes are from cabello, which are also homogenized. Its not csn native mw. Confirm"). Half confirmed. MWconv is not a native Mw: it is the CSN's own homogenised Mw, converted by their orthogonal regressions per scale and agency (bravo_2026 Table 6 p. 24) under their hierarchy (Table 7 p. 25). It is not Cabello et al. (2025): their catalogue is their own compilation of ComCat, ISC, ISC-GEM, Centennial, SARA pre-1964 (CERESIS), Potin et al. (2025) and the CSN catalogue (bravo_2026 pp. 11–25); Cabello is not cited in the report and no record of `CAT_MASCSN26.csv` names it. Cabello 2025 is our pre-1904 source (D-CAT-02). Near Mw 5 since 1990 their value comes mostly from ISC mb (1 243 events with MWconv 4.8–5.2), then ISC-GEM Mw (768), GUC Mw (473), NEIC Mw (195), GCMT (116). So the comparison is two homogenisations that pick different source scales for the same event of about Mw 5.
- Caveat on the floor test: the completeness tables held there were measured on our magnitudes; with re-measured tables the CSN magnitudes lowered our interface by 12 % instead of 7 % (bridge), the same direction.

**Set into the tree, and still explored** (3 Dec):
- Set (DECISIONS): D-IF-14 no moment-constrained rates on the segments, levels kept; D-IF-05 Strasser and Allen–Hayes 0.5 / 0.5, Thingbaijam out; from 1 Dec, D-STA-07 (no declustered rates) and D-LT-08 (the tree). They wait for IF's new source run (IF_04); then the hazard is rerun. Their effect, previewed by reweighting: coastal interface −7 to −17 % north of 30° S, −2 to −5 % from Valparaíso south.
- Decided for the next catalogue run (D-CAT-26): 1751 to Mw 8.5; 1575 to Mw 9.0 (Hocking now read, above); 1730 to be checked.
- Explored, rows prepared and not run: interface `mags`, `hg`, `csn_mags`; in-slab `from50` (Q-90, waiting for CAT).
- Explored, open: Q-92 (seg3 and seg4 seismic fits, in-slab rates on 26–32° S, ground motion at short distance), Q-91 (the in-slab scaling relation), Q4 (Montalva 2017 at short distance).

### The segment fits: why seg3 expects more large events than its record (trial, not used: `trials/seg_fits/`)
Pablo, 3 Dec: "Yes, seg3 trial" (Q10.1, Q-92.1). `segfits.py` refits the seven segments as stats-11 does (tapered ML, cat-23, the stats-11 tables) four ways and applies stats' large-event check (expected and observed Mw ≥ 7 inside the table, the band with the cluster dispersion); `hazard.py` measures the hazard (calc 736 on this machine, 125 s); `segfits.png`.

| segment | own b (tree) | margin b (tree) | own b, first year after each Mw ≥ 7.5 out | margin MFD × declustered share |
|---|---|---|---|---|
| seg1 45.6–37° | 0.80 | 0.51 (out of band) | 0.83 | 0.41 (out) |
| seg2 37–32° | 1.17 | 1.55 | 0.86 | 1.18 |
| **seg3 32–29.9°** | **2.30** | **1.98** | **2.09** | **2.17** |
| seg4 29.9–26° | 1.58 | 1.03 | 1.55 | 1.37 |
| seg5 26–23.3° | 0.87 | 0.45 (out) | 0.69 | 0.73 |
| seg6 23.3–19.1° | 0.78 | 0.83 | 0.65 | 0.75 |
| seg7 19.1–15.5° | 0.66 | 0.58 | 0.65 | 0.80 |
| margin | 0.98 | | | |

(expected / observed Mw ≥ 7 inside the table.)

- **The Illapel sequence is not the cause.** Its first year is 40 % of seg3's Mw ≥ 5 weight since 1964. Without it, N(≥ 5) falls 40 % and N(≥ 7) 33 %, but the fit still expects 2.1 × the record (1.6 × if the Mw 7.1 aftershock of 2015 stays in the record). Neither the margin b (× 2.0) nor the margin's MFD shared out by the declustered pattern (× 2.2) fixes it: seg3 keeps its share of Mw 5 after declustering (16 %).
- **What it is.** seg3 holds 15–16 % of the margin's Mw ≥ 5 but 6 % of its Mw ≥ 7 since 1905. Its large events: 1880 (7.5), 1943 (7.9), 2015 (8.3 and its 7.1 aftershock); 1730 lies in seg2 and 1849 just north, in seg4. The own fit makes one Mw ≥ 7 every 17 years on 29.9–32° S; the record about one in 40 inside the table. Poisson gives 3 or fewer events against 8.7 expected a probability of 0.026; with the cluster dispersion stats uses, seg3 passes. The seven segments together pass (59.8 expected, 57.2 observed); seg7, seg6, seg5 and seg1 expect fewer than their record (× 0.66–0.87), seg4 more (× 1.58, fixed by the margin b).
- **The bound in hazard** (seg3's MFD × 0.435, its record; the rate ratio put on the segment half of the pruned tree): interface PGA 475 yr at Fray Jorge coast 1.29 → 1.06 g (−18 %), Los Vilos −14 %, La Serena −6 %, nothing elsewhere (fit set, 15 coastal sites).
  - Check (Pablo, 3 Dec: "Really? ... So big just because of a fit?"): at Fray Jorge the segment path's curve falls with slope 2.6 around 475 yr, so rates × 0.435 give PGA × 0.435^(1/2.6) = 0.72 (1.40 → 1.00 g, as run). The pruned tree's segment half there is 1.43 g, its margin half 1.09 g; with seg3 at its record the segment half falls to about the margin half, and the mix from 1.29 to 1.06 g. The site lies over seg3, so seg3's rate is the rate of the source that controls it; the bound scales every magnitude of seg3.
  - Check (Pablo, 3 Dec: "We are fitting everything at mw5, because our entire margin shown it was stable (within error). Is that true for all segments?"; `runs/stats/stats-11/fits_floor.csv`, truncated line, own b). Not for all. The margin's b stays within about one σ from 5.0 to 6.0 (0.958 → 0.926–0.944). The segments' errors grow fast with the floor (seg3: 369 events at 5.0, 106 at 5.6, 48 at 6.0), and most changes are within 1–2 σ, but two move one way:
    - seg3 steepens: b 0.925 (5.0), 0.971 (5.4), 1.015 (5.6), 1.148 (6.0; σ 0.04 → 0.17); its N(≥ 7) falls 16 % at 5.6 and 28 % at 6.0, and its expected / observed Mw ≥ 7 from 2.3 to 1.9 and 1.6. seg3 is rich in Mw 5.0–5.5 compared with its larger events, so part of its excess comes from the floor, not all.
    - seg7 and seg6 flatten: seg7 0.933 → 0.861 (5.6) → 0.720 (6.0), seg6 0.972 → 0.858–0.896; their large-event rates rise by up to 18–22 % and their under-prediction shrinks (seg7 0.65 → 0.81).
    - seg4 and seg1 are steady; seg2 and seg5 move both ways within their errors.
    - Estimate, not run: seg3 at floor 5.6 would lower Fray Jorge's interface by about 4 %, at 6.0 by about 7 % (its N(≥ 7) change through the curve slope of 2.6, on the segment half).
    - A floor per segment would be a tuned parameter per unit; D-STA-04 and D-LT-02 set one floor by a criterion (the catalogue's magnitudes homogeneous down to 5.0). Recommendation: keep 5.0 everywhere and state that seg3's b depends on the floor; the seg3 bound row of Q14 (−18 %) covers this −4 to −7 %.
  - A rule for all segments (Pablo, 3 Dec: "Im a fan of having a single rule of 5 for all. BUT, do you know another elegant way to make fray jorge/los vilos hazard reasonable?"; `trials/seg_fits/area_rule.csv`, from stats-11 areas and the segment checks, no run). Where the large events happen follows fault area, not the Mw 5 seismicity: the segments' shares of the margin's Mw ≥ 7 since 1905 correlate with their shares of fault area (r = 0.88), not with their shares of Mw ≥ 5 (r = 0.08; declustered −0.27). seg3 is 6.3 % of the area, 5.8 % of the Mw ≥ 7 record and 15–16 % of the Mw ≥ 5.
    - The rule: each segment takes the full margin's rate per unit area and its b (the margin's fit shared out by area, as a uniform coupling shares out the moment budget, D-IF-02), with its own Mmax. Expected / observed Mw ≥ 7 per segment becomes 0.58–1.43 (own fits 0.66–2.30); mean |ln| 0.21 against 0.35. No parameter is set: the areas are those of the sources.
    - Correction (3 Dec, after the exact check, `trials/tornado_rows/segs.csv`): at Mw ≥ 8 the rule fits worse, mean |ln| 0.68 against 0.39 for the own fits (I first wrote 0.31, an estimate that gave each segment the margin's shape; with its own Mmax and corner a segment holds fewer Mw ≥ 8). seg3: the own fit expects 1.05 events of Mw ≥ 8 against 0.99 observed (2015), the rule 0.36. So seg3's excess lies at Mw 7–8 (7.7 expected, 2.8 observed), not at Mw ≥ 8; all the segment fits under-predict Mw ≥ 8 summed (own 10.1, rule 9.3, against 14.0; the margin 11.1).
    - What it changes: seg3's rates × about 0.4 (Fray Jorge and Los Vilos about as the −18 % and −14 % bound); seg1 (45.6–37° S, 27 % of the area, 10 % of the Mw ≥ 5) rises about × 1.8 at Mw 7, so the segment half rises in the south; the geometry level becomes a question of rupture extent only (do ruptures stop at the limits?), and the own / shared b level (D-IF-09) has no own b left. Not run.
  - Precedents (Pablo, 3 Dec: "can you check the if there is a precedent of this in other shm?"; from the papers in `refs/`, read for this):
    - GEM, the global subduction workflow used in six regional models (pagani_etal_2021 p. 226, p. 230): each interface segment's MFD is the larger, bin by bin, of a GR fit to its declustered seismicity and a characteristic part whose moment rate and median magnitude come from the segment's area, convergence rate, μ 32 GPa and coupling. The large magnitudes are set by area and moment, the moderate ones by seismicity.
    - New Zealand NSHM 2022 (rollins_2024 pp. 151–154): one catalogue MFD for the whole Hikurangi–Kermadec interface; how that rate is spread over the interface is set separately, by an inversion with geodetic slip-deficit constraints (the inversion itself, Van Dissen et al. 2023, not read). The catalogue gives the total, not the place.
    - USGS 2023, Alaska–Aleutian (petersen_2024 p. 30): M8+ megathrust ruptures on segments with geologic and geodetic recurrence rates (Briggs et al. 2023, not read; geodetic branch 20 %, "very high rates of M8 earthquakes which are plausible but are only rarely observed"); the M5–7 interface events from gridded seismicity, that grid limited to depths shallower than 50 km.
    - Bird and Kagan (2004): no compelling reason to subdivide subduction zones by b (95 % of them include a universal b, p. 2395); coupling cannot be measured from a single subduction zone's catalogue (p. 2398).
    - None of the four extrapolates a segment's own Mw 5 seismicity to its large-event rate, as our seg fits do; all four put the large events where the area, the moment budget or the paleoseismic record put them. Our rule (the margin's fit shared out by area) is the simplest form of that: no coupling map and no moment budget, only the margin's observed MFD and the areas. It differs from GEM and USGS in not keeping local seismicity for the moderate events; at Mw 5–7 those matter little to the hazard at 475 yr (a magnitude slice moves the interface by 1–4 %, bridge).
  - Merging seg3 into seg4, 32–26° S (Pablo, 3 Dec: "check if it would make sense to merge illapel to the segment north of it"; `trials/seg_fits/merge34.csv`, fits only, no run). It does not:
    - the 29.9° S limit has a published basis: the La Serena low-coupling zone (metois_2014 p. 9; molina_2021 p. 18) and the Challenger fracture zone (contreras-reyes_carrizo_2011 p. 55) (`docs/methods/SEGMENTATION.md`); the ruptures of 1922 (north) and 1943, 2015 (south) end near it; only 1730 crossed it, and the full-margin branch holds that rupture;
    - both segments over-predict their record (seg3 × 2.30, seg4 × 1.58), so pooling them does not cancel it: the merged fit (b 0.899) expects 1.85 × its record of Mw ≥ 7 and falls outside the band, where each segment alone stays inside it (margin b: × 1.40, inside);
    - it moves rate rather than removing it: N(≥ 7) on the seg3 area −27 % (own b) or −45 % (margin b), on the seg4 area +20 % (own b), so Huasco and Caldera would rise as Fray Jorge falls; Mmax of the merged unit 8.7 (seg3 alone 8.5).
    - The per-area rule fixes both segments where they are (× 0.91 and × 0.99) without moving the limit.
- **The rule that removed the moment-constrained lists (D-IF-14)** was the record check: a list that fails it leaves. The seismic seg3 fit passes it (with dispersion), so by the same rule it stays.

### Outputs (run ids, paths)
- `runs/hazard/haz-07` (4 Dec): the trees and the tornado at 25 sites, rs1 (calcs 103–165), `tables/` (hazard.csv, tornado.csv, compare.csv against haz-06), `figs/curves`, `figs/shares`.
- Trial, not used: `trials/tornado_rows/run.py` (the six prepared rows as jobs, calcs 166–171 on rs1, `tornado_trial.csv`), `ingredients.py` (`ingredients.csv`, `ingredients.png`).
- `config/hosts.yaml`: rs80 added.
- `runs/hazard/haz-03/`: `run.yaml` (final settings), `jobs/` (14 used, plus `tree_cr` not used), `calcs/rs1/` (calcs 70–72), `calcs/rs28/` (31–41; 30 not used), `sources/interface/` (33 rebinned files), `tables/` (`hazard.csv`, `hazard_models.csv`, `shares.csv`, `compare.csv`, `light.csv`, `single.csv`, `tornado.csv`), `figs/curves/<set>/`, `figs/shares/contribution_<set>.png/.pdf`, `tables.log`, `curves.log`.
- `runs/hazard/haz-04/`: the 20 strip jobs with their times in `build.json`, `calcs/rs1/` (73–82), `calcs/rs28/` (42–51); the calibration job `tree_is_c01` on rs28 (calc 52, 128 s) is in rs28's queue log only.
- Code: `src/psha9/gmm/sets.py`; `src/psha9/hazard/jobs.py`, `post.py`, `tables.py`, `curves.py` (new); `tests/test_hazard.py` (10 pass).
- `runs/hazard/haz-05/`:
  - the 48 grid jobs (47 run, `tree_is_c12` zero hazard) and their datastores (5.6 GB) in `calcs/rs1/` and `calcs/rs28/`;
  - `tables/grid_fit.csv`, `grid_fit65.csv`, `grid_csn.csv` (34 841 sites each), `grid_noise.csv`, `grid_check.csv`;
  - `figs/grid/fit_475`, `fit65_475`, `csn_475` (.png, .pdf);
  - logs `pull_rs1.log`, `pull_rs28.log`, `grid.log`, `grid_check.log`, `grid_noise.log`.
- Settings: `config/model.yaml` (set `fit65`); `config/hazard.yaml` (now haz-05; the settings of haz-03 and haz-04 in their `run.yaml` and in the comments).

- `trials/interface_bridge/` (trial, not used; from `bridge.py`, `complete.py`, `decluster.py`, `params.py`, `catalogue.py`, `provenance.py`, `analysis.py`, `figure.py`):
  - jobs `frame_t`, `frame_o`, `slices`, `tree`, `vs900`, `trunc25`, `trunc40`, `complete`, `decluster`, `params`, `catalog`, `catalog2` (calcs 722–733, this machine); sources in `sources/`;
  - tables `values.csv` (every variant, both sets and each model, PGA, SA(0.2), SA(1.0), 475 and 2475 yr), `tornado_<set>.csv`, `ladder_<set>_fwd.csv`, `_rev.csv`, `shapley_<set>.csv`, `ranking_<set>.csv`, `provenance_<set>.csv`, `disagg.csv`, `tree_steps_<set>.csv`, `complete.csv`, `decluster.csv`, `catalogue.csv`, `catalogue_T11.csv`, `catalogue_match.csv`, `frames.csv`, `params.csv`.

- `runs/hazard/haz-06/` (3 Dec): `run.yaml`, `jobs/` (tree_if, tree_is, tree_cr_A_t15, tree_cr_A_t15_u3), calcs 737–740 in `~/oqdata` (this machine), `queue_local.log`, `tables/` (hazard, hazard_models, shares, compare against haz-03), `figs/curves/{fit,fit65,csn}`, `figs/shares/`. Settings: `config/hazard.yaml` (run haz-06, if-06, the 21 sites, three IMTs, host local, compare haz-03; the haz-05 settings in the comments).
- Code: `src/psha9/hazard/tables.py` (compare by the model's set; tornado without rows), `tests/test_hazard.py` (realization count).
- `trials/seg_fits/` (trial, not used): `segfits.py` → `segfits.csv`, `shares.csv`, `years.csv`; `figure.py` → `segfits.png`; `hazard.py` (job `jobs/segs`, calc 736 on this machine, 125 s; sources in `sources/`) → `hazard.csv`.
- `trials/tornado_rows/` (trial, not used): `rows.py` (`build`, `floors`), `rows.csv` (the rows prepared: interface `mags`, `hg`, `csn_mags`; in-slab `from50`), `fits.csv`, `floors.csv`, `sources/{mags,hg,csn_mags}_{strasser,allenhayes}.xml`. No hazard run.
- `trials/pruned_tree/` (trial, not used): `pruned.py`, `pruned.csv` (the pruned interface tree at the 21 sites of haz-03 and six haz-05 grid points; interface and the three families; PGA, SA(0.2), SA(1.0); 475 and 2475 yr).
- `trials/inslab_coast/` (trial, not used): `cut.py` (job `jobs/inslab`, calc 734 on this machine, 301 s; sources in `sources/`), `inslab_cut.csv`; `total.py`, `total.csv`, `total.png`.
- `data/raw/slip_models/` (24 slip models; README, SHA256SUMS); `figures/interface/if_scaling.py` → `figures/out/interface/if_scaling.png/.pdf`, `figures/supplement/59_if_scaling.png/.pdf`; trials `trials/scaling_chile/` (scaling.py, the downloads, `scaling.csv`, `models.csv`, `events.csv`, two figures; trial, not used).

### Figures to look at (paths, and what to compare with)
- `trials/tornado_rows/ingredients.png`: the model, the ingredients added one after another, and the CSN's published total at 17 coastal and central sites (PGA 475 yr).
- `trials/seg_fits/segfits.png` (Q14): a) expected / observed Mw ≥ 7 per segment for four fits; b) each segment's share of Mw ≥ 5 (all, declustered) against its share of Mw ≥ 7 since 1905; c) Mw ≥ 5 weight per year on seg3 and seg2 (Illapel 2015, Maule 2010).
- `trials/inslab_coast/total.png` (Q9): PGA 475 yr, three families, at 17 sites: our tree now, the interface tree pruned, and pruned without in-slab above 50 km, against the CSN's published total; left with our GMM set fit, right with the csn set.
- `figures/supplement/59_if_scaling.png` (supplement, topic 59 K): the interface scaling relations against 24 slip models of seven Chilean megathrust earthquakes (Q8); replaces the two trial figures of `trials/scaling_chile/`.
- `trials/scaling_chile/scaling_independent.png`: every slip model (independent and USGS) and the event medians over independent papers, against the scaling relations (Q8).
- `trials/scaling_chile/scaling.png`: rupture area of eight Chilean megathrust ruptures (USGS and published slip models, Allen–Hayes trimming) against the four scaling relations (Q8).
- `trials/interface_bridge/ranking_fit.png`: every factor alone, ordered; each site a dot (north, central, Concepción).
- `trials/interface_bridge/ladder_fit.png`: the steps from their interface to our tree, both orders; `provenance_fit.png`: from our MFD to theirs, one step of their catalogue treatment at a time; `shapley_fit.png`: the MFD parameters and the scaling.
- `trials/interface_bridge/tornado/fit_<site>.png`: the full tornado per site; `matrix_fit.png`: every row at every site.
- `trials/interface_bridge/disagg_fit.png`: exceedance rate by Mw slice at their 475 yr level, both models; `gmms.png`: ours / theirs per model.
- `runs/hazard/haz-05/figs/grid/fit_475_lin1.1.png` (Pablo, 2 Dec: "non re-scaled, and max 1.1 pga"): fit on a linear scale from 0 to 1.1 g; the 686 sites above 1.1 g (2 %, coast between 23.0 and 44.9° S) in the top colour (`python -m psha9.hazard.grid lin`).
- `runs/hazard/haz-05/figs/grid/fit_475.png` (and `fit65_475`, `csn_475`): the mean PGA 475 yr on the grid; against the city values of haz-03 (`tables/grid_check.csv`) and, later, the CSN and GEM maps (Q-66, out of scope here).
- `runs/hazard/haz-03/figs/curves/fit/all.png` (and `fit65/`, `csn/`): the 21 sites, the families and the total with the 5–95 % band; against psha8 `hazard/out/curves/all.png`.
- `runs/hazard/haz-03/figs/shares/contribution_fit.png` (and `_fit65`, `_csn`): against psha8 `hazard/out/shares/contribution.png`.

### Decisions with Pablo (in his words)
- Q-90, the in-slab above 50 km (4 Dec): "ese es un error del CSN. Lo que estamos haciendo nosotros está bien, hay que colocarlas. Sí o sí. No podemos sacarla, eso sería ser falso". Kept; `from50` stays a tornado row only.
- The in-slab rates on 26–32° S (4 Dec): "obvio que tenemos más tasas porque estamos agarrando el shallow. Y además no estamos declusterizando"; Mmax 8.2 is Calama 1950 (Mw 8.0) plus the 0.2 pad. Closed, not a modification.
- What we change next (4 Dec): the in-slab smoothing for the whole model (IS), seg3 (IF), Contreras & Boroschek in the `csn` set (after the paper); Pablo asked whether to do them here or through the coordinator; HAZ proposed the coordinator (requests below).
- (3 Dec) Q14: "Ok. Agreed, add it to the tornado analysis we are doing": the per-area rule and the seg3 bound as tornado rows against the segment path (`trials/tornado_rows/`, rows `seg_area`, `seg3rec`; prepared, not run); the tree unchanged; one floor, Mw 5.0, for every unit ("Im a fan of having a single rule of 5 for all").
- (3 Dec) Q13: "Correct both": 1751 to Mw 8.5 and 1575 to Mw 9.0 in the catalogue at the next catalogue run (D-CAT-26 stands); the `mags` row stays as the measure of the change.
- (3 Dec) "We have been doing a comparison of catalogs homogenization, with cabello and candia. Can we send a dossier to CAT, so he can write on top the CSN homogenizations analysis as well? Then also record that the effect on the tables. These analysis needs to be written somewhere, please keep track of what we are discovering to go through that again in the future a little more systematic." Done: `orchestration/CAT_handoff_csn_homogenisation.md` (the dossier) and `docs/methods/CSN_COMPARISON.md` (the running record: decided, kept with arguments, open, rows, discovery log). "I need to inform IF to get new source with the pruning": the IF_04 prompt is under Requests. "The next catalog row yes, with changes, but remember this is for tornado testing, not necessarily for the logic tree right." (Q13.)
- (3 Dec) Tornado rows: "one tornado row is the magnitudes of this modification, with our old table. The other row, is to stick faithfully to HG2012 results in the historical period (e.g., ~1730s above 8, or you can choose 8.5, and go further back, as you wish). You can stick with 7.0 until 1904 and 7.5 to 1834"; "dont run tornado yet, just save what will be included therein". Prepared in `trials/tornado_rows/`, not run.
- (3 Dec) Q9: "We can try the IS tornado row", then "wait dont tornado yet. Info coming from cat." The row job (`trials/inslab_coast/jobs/row_is_from50`, calc 735) was stopped before it finished; `cut.py row`, `rowrun`, `rowpull`, `rowtable` are ready for when Pablo says. Q6: "I asked catalog" (the CAT prompt below given to CAT by Pablo).
- (3 Dec) Interface rupture scaling (Q8): "Keep str and ah, and remove thing": Strasser 2010 and Allen–Hayes 2017 at 0.5 / 0.5, Thingbaijam 2017 out (changes D-IF-05). "Write the figure for SM, leave the data in data/raw and consolidate the plot figures."
- (3 Dec) "ok remove segments only": no moment-constrained rates on the segments; on the full margin they stay (Q7). Weights: "Keep the levels" (geometry 0.5 / 0.5; full margin seismic / moment-constrained 0.5 / 0.5; segments seismic alone).
- (3 Dec) "Ok, lets prune a little bit. Let's remove the moment-constrained branch, with data and arguments" (Q7: on the segments only, or on both geometries, to confirm).
- (2–3 Dec) The interface against the CSN model: "I want a full tornado of multiple coastal sites, concepcion northward. Matching GMMs and site conditions." "I also want in the tornado completeness decisions." "You didn't try the clustering? Declustering." "I need you to try every parameter that we use different to them ... ceteris paribus ... I also want to see the effect of our catalog change ... everything of this goes to trial and do not mess with the main code."
- (2 Dec) The CSN map: "Keep Arteta, with note" (the note in the map's tag).
- (2 Dec) Grid maps: "Do a 3 panel figure. Only with PGA 475 years. Try as using as much width possible for the panels." "keep d-dat-05" (the basemap). "I prefer also to have the reverse magma colormap. Just one collaborator likes it like now, but its confusing for me." On the 3 g top of the scale: changed to the data's range (0.02–2 g). No fault traces: "Don't place faults, because the fault traces overtake the hazard value on top".
- (1 Dec) The grid: "run it in rs80", then, rs80 not being set up for psha9 (no repo copy, no environment, not in `config/hosts.yaml`; 16 cores): "run it in rs1 and rs28 then". Run as prepared: the full settings (Q-33, the recommendation), the union of the three sets, beside his vega runs.

### Defaults taken
- rs80 in `config/hosts.yaml` with 12 cores (half its 24) and the new env `psha9_lock`; its env `psha9` of 25 Nov kept as it is.
- The in-slab rows of haz-07 on rs1 after its first queue, the trial rows after them (one OpenQuake job at a time).
- haz-06 at the 21 sites of haz-03, without the grid maxima (Fray Jorge coast, Huasco coast); their pruned values from the preview (Q15).
- haz-06 on this machine (`host: local`): rs1 and rs28 did not resolve on 3 Dec; datastores in `~/oqdata` (calcs 737–740), not copied into the run folder. haz-06 compares with haz-03 (config `compare.run`).
- The running record of the CSN comparison in `docs/methods/CSN_COMPARISON.md`, kept by HAZ (a method note beside CATALOGUE and STATS); the CAT dossier as `orchestration/CAT_handoff_csn_homogenisation.md`, in the form of `CR_handoff_multifault.md`.
- Slip models in `data/raw/slip_models/` (Pablo, 3 Dec: "leave the data in data/raw"): files unchanged, renamed with the copy date. The three published grids (Moreno 2009, Bravo 2019, Moreno 2012) are Pablo's copies of 25 Sep 2025 with no recorded origin or terms: to check before the data release, or move to `data/restricted/`.
- Data audit after adding them (`trials/data_audit/audit.py`, `audit.txt` overwritten): 0 FAIL, 5 WARN of 60; the new files appear in the existing WARN that `data/raw/README.md` does not name every file (they are named in `slip_models/README.md`, as the BEM files in `faults/bem/README.md`); the other four WARN are the older fault shapefiles.
- The supplement figure measures every slip model as a cloud of subfaults (the USGS ones too): on Maule it gives 76 000 km² against 87 000 km² from the structured measure of the USGS file (its two blocks have different strikes); the trial's tables keep both.
- Curves, band: 5 to 95 % of each family's tree and of the combined tree. In psha8 it was the envelope of the tornado branches; haz-03 runs only the single-fault rows.
- Curves, `all.png`: 4 columns, as many rows as 21 sites need; the legend in the empty panels names the set. CSN figures carry the flag.
- Shares at the mean of the three combined, per set, as psha8 did at its total.
- The union covers the tree jobs only. The rows (single faults, references) run fit, because the tornado is measured on the model (D-LT-06).
- Single-fault rows against the crustal reference, as the brief and `tornado.json` say. `method_u3` runs too, so `single_as_u3` can be set against the inversion, as CR's note suggests.
- psha8 comparison for every set; haz-01 comparison for fit, the set haz-01 ran.
- The crustal tree runs as two jobs, one per method (above). One check job was added (`check_is_reference`) to test the in-slab tree the same way.
- Rebin: from the bin centred at 6.0, pairs (6.0, 6.1) → 6.05; the top magnitude drops by 0.05.
- 2475 yr: poe 0.000404 (1 − exp(−1/2475)).
- haz-04 strips: 0.25° wide at Santiago (−33.0/−33.25°, 174 sites, rs1) and Puerto Aysén (−45.0/−45.25°, 269 sites, rs28), PGA only, as the grid; `tree_is_c01` also on rs28, to compare the two machines.

### Questions for Pablo
1. **Q-33: run the grid with the full settings, or the interface at Mmin 6.0 and 0.2 bins?** Answered: the full settings (Pablo started the grid as prepared, Decisions above).
   - At the 21 sites the lighter settings change the mean of the three combined by −0.3 to +0.6 % and the median by at most 0.9 % (every set, IMT and return period). The low percentiles move more: the 5th and 16th percentiles in the total −8 % at Concepción.
   - They save 4 h of 14 (union, rs1 + rs28; the grid then took 5 h, so about 1.5 h of 5).
   - Recommendation: the full settings, with the union of the three sets. 14 h is one night and a morning on the two machines; it keeps the percentiles exact and needs no second run if the co-authors pick another set.

2. **Basemap of the hazard maps:** answered, D-DAT-05's `basemap_color_trench.tif` (Pablo, 2 Dec: "keep d-dat-05").

3. **The CSN map in the south:** answered, CSN with Arteta and its note (Pablo, 2 Dec: "Keep Arteta, with note"). The recommendation was CSN's interface and in-slab models with the fitted crustal models.

4. **The 1.69 g at Fray Jorge: a tornado there?** The tree branches (above) show the source model moves it by ±9 % and the GMMs by −30 to +28 %; Montalva 2017 alone lifts the in-slab family there from 0.69 to 1.13 g. Recommendation: no tornado run at Fray Jorge; instead a GMM check of the in-slab models at short distance (median PGA against distance for the in-slab sources under the Fray Jorge coast, with the near-source records), to decide whether Montalva 2017's in-slab values there are within its data. Open.

5. **Declustering for the rates (D-STA-07), against the CSN.** It is the largest single choice: their windows on our catalogue lower our interface by 16 % at every coastal site, nearest neighbour by 15 %, Uhrhammer by 20 %; Gardner–Knopoff and Grünthal raise it by 5 and 14 %. Their published MFD still ends close to ours because their zoned Weichert fit raises it again. Recommendation: keep D-STA-07 as decided (1 Dec), and say in the paper that declustering and the fit per zone are the two largest method differences with the CSN and pull in opposite directions.
   - Pablo, 3 Dec: "what is d sta 07?" Answered in chat: D-STA-07 (DECISIONS, 1 Dec) is the rule that rates and b come from the full catalogue in every family, without declustering; declustering acts only on the spatial pattern of in-slab and crustal, and the declustered fits are tornado rows. The CSN declusters (Gardner–Knopoff-type windows, 100 km × 3^(m−7) and 130 days × 3^(m−7)); their windows on our catalogue lower our interface by 16 %.

6. **Magnitudes.** Their Mw on our events, everything else ours, lowers our interface by 7 % (margin b 0.959 → 1.005), nearly all of the catalogue effect; five great events differ by 0.3–1.0 (1513, 1575, 1751, 1877, the 1960 foreshock), and their Mw of our interface events of Mw 6–7 are 0.03 lower on average. Recommendation: no change now; ask CAT to compare the two magnitudes event by event for the matched interface events of Mw ≥ 6 and those five, with their sources, before anything moves.

7. **Remove the moment-constrained rates, and Leonard 2014?** (Pablo, 3 Dec: "I'm thinking of either removing the moment-constrained rates, and removing Leonard 2014 (is this really for subduction interface?)"; `trials/interface_bridge/tree_options.csv`, `tree_options_total.csv`, fit, PGA 475 yr)
   - Leonard 2014 is not in our model: our interface tree uses Strasser 2010, Thingbaijam 2017 and Allen–Hayes 2017, all relations for the subduction interface. Leonard 2014 is the CSN's. Its title ("... update and extension to stable continental strike-slip faults") and OpenQuake's two classes (interplate, stable continental) make it a crustal-fault relation, "interplate" meaning crustal faults in active regions, not the megathrust (paper not read; not in `refs/`). We use it in the crustal model (D-CR-10, D-MF-03).
   - The options on our interface tree, at the 15 coastal sites:

     | option | interface, north | interface, central | interface, Concepción | ours / theirs (now 1.17–1.46) |
     |---|---|---|---|---|
     | no moment-constrained rates | −4.5 to −15 % | +1 to −15 % | −1 % | 1.04–1.34 |
     | moment-constrained on the full margin only | −3 to −13.5 % | +2 to −13 % | 0 | 1.05–1.36 |
     | no Thingbaijam | −3.5 to −4.5 % | −3 to −4 % | −4 % | 1.12–1.41 |
     | no moment-constrained, no Thingbaijam | −8 to −18 % | −3 to −18 % | −5 % | 1.00–1.29 |

   - Total of the three families (g): Antofagasta 1.04 → 0.92 without the moment-constrained rates, 0.93 with them on the margin only; Chañaral 1.01 → 0.90, 0.92; La Serena 1.09 → 1.04; Fray Jorge coast 1.69 → 1.63, 1.64; Huasco coast 1.61 → 1.50, 1.51; Valparaíso and Concepción within 2 %.
   - The record check of D-IF-13: the full margin's moment-constrained rates pass (Mw ≥ 7.5 since 1830: 27.4 expected, 31.8 observed), the seven segments summed fail at Mw ≥ 7.5 (46.7 against 32.0, P 0.015), from seg3–seg5 (32–23.3° S: 24.7 against 10.5); Pablo then: "keep it as a limitation".
   - Recommendation: keep the moment-constrained rates on the full margin and drop them on the segments: it removes the part that fails the record, and does nearly all of what removing them everywhere does (−13.5 against −15 % at most). Keep the three interface scaling relations; do not take Leonard 2014.
   - Pablo, 3 Dec: "Ok, lets prune a little bit. Let's remove the moment-constrained branch, with data and arguments/ Fit is not correct in segments right? What is the argument and the counter-argument for removing segment moment-constrained".
   - Which fit fails (stats-11 `fits.csv`, if-05 `tables/record.csv`, `closure.csv`):
     - the seismic segment fits pass their record checks at Mw ≥ 7 and ≥ 8 (all seven within their dispersion band); seg3 and seg4 sit low at Mw ≥ 7 (3.8 observed against 8.7 expected, 6.6 against 10.5) but pass at Mw ≥ 8 (1.0 against 1.0, 1.7 against 1.9);
     - the moment-constrained segment lists fail: the seven segments summed expect 46.7 events of Mw ≥ 7.5 since 1830 against 32.0 observed (probability of so few 0.015), and 14.0 of Mw ≥ 8.5 since 1550 against 7.9 (0.063). The shortfall is seg3–seg5: seg3 6.5 against 2.8 (0.12), seg4 9.2 against 4.8 (0.11), seg5 9.1 against 2.9 (0.02); seg1, seg2, seg6, seg7 pass (0.5–0.7);
     - the full margin's moment-constrained list passes: 27.4 against 31.8 at Mw ≥ 7.5, 6.8 against 7.7 at Mw ≥ 8.5.
   - For removing the segment moment-constrained rates:
     1. They fail the only independent test, the historical record, and the failure is where they raise our hazard most (23–32° S).
     2. The cause is structural, not a bad fit: on seg3–seg5 the seismic fits release 13–35 % of the full-coupling budget (χ_seismic 0.35, 0.30, 0.13), so χ 0.8 asks for 2.3–6 × their seismic moment; with ruptures held inside a segment (Mmax 8.2–8.7) the rest must come from a characteristic Mw 8.3–8.5 every 69–81 yr on each of the three segments.
     3. The same budget on the full margin passes the record: there it is released by rare margin-scale ruptures (the cap at Mw 9.5, once in about 600 yr). Keeping the margin's moment-constrained rates keeps the geodetic information where it agrees with the record; what goes is only "segment boundaries plus the full budget".
     4. Our seg3 and seg4 rates of Mw ≥ 8 under this branch are 4.4 and 3.6 × the CSN's (CSN_01); it is the largest single source of our excess on 23–32° S after the segments themselves.
     5. It resolves the limitation of D-IF-13 (Pablo, 30 Nov: "keep it as a limitation") instead of stating it.
   - Against (to keep them):
     1. The windows are short for great events: 196 yr for Mw ≥ 7.5; the Mw ≥ 8.5 window from 1550 rests on sparse colonial reports for 23–32° S, thinly settled before about 1850. Per segment only seg5 is below 0.05; the summed 0.015 treats the segments as independent.
     2. A deficit where coupling is high is what a seismic gap looks like (seg5: 1995 only; seg4: since 1922). A moment budget is meant to carry what a short record misses; without it 23–32° S rests on the catalogue alone.
     3. The failure depends on the upper-end choice of D-IF-13 (cap + 0.5 σ, GEM): with the old + 2 σ cut (UCERF2) the segments pass (39.8 against 32.0, 0.12), with fewer, larger characteristic events. Changing the upper end on the segments, or a lower χ there, would keep the branch.
     4. D-LT-08 kept the two rate models as complementary hypotheses (Pablo, 1 Dec: "I'd leave the geodetic as completeness merely").
   - Effect (`tree_options.csv`, `tree_options_total.csv`): without the segment moment-constrained rates the interface drops by up to 13.5 % (Antofagasta 0.97 → 0.84 g, Chañaral 0.92 → 0.81, Huasco coast 1.39 → 1.27, Fray Jorge coast 1.40 → 1.33); the total by up to 11 % (Antofagasta 1.04 → 0.93, Huasco coast 1.61 → 1.51, Fray Jorge coast 1.69 → 1.64, La Serena 1.09 → 1.04); Valparaíso south unchanged. Removing the margin's as well takes 1–2 % more.
   - Recommendation: remove the moment-constrained rates on the segments (the segments then run on the seismic fits alone), keep them on the full margin, which passes the record. Open: Pablo's "remove the moment-constrained branch" may mean both geometries; the data argue only against the segments.
   - Answered (Pablo, 3 Dec): "ok remove segments only".
   - The weights after the pruning (`trials/interface_bridge/tree_weights.csv`, fit, PGA 475 yr):

     | site | now | levels kept (g) | one third each (g) |
     |---|---|---|---|
     | Antofagasta, interface / total | 0.97 / 1.04 | 0.84 / 0.93 | 0.87 / 0.96 |
     | Chañaral | 0.92 / 1.01 | 0.81 / 0.92 | 0.84 / 0.94 |
     | La Serena | 0.83 / 1.09 | 0.75 / 1.04 | 0.75 / 1.05 |
     | Huasco coast | 1.39 / 1.61 | 1.27 / 1.51 | 1.26 / 1.51 |
     | Fray Jorge coast | 1.40 / 1.69 | 1.33 / 1.64 | 1.28 / 1.61 |
     | Valparaíso, Concepción | 0.96, 0.88 / 1.16, 0.93 | unchanged | unchanged |

     - Levels kept: geometry full margin / segments 0.5 / 0.5 (D-IF-03); on the full margin seismic / moment-constrained 0.5 / 0.5; on the segments the seismic fits alone. One third each: full margin seismic, full margin moment-constrained, segments seismic; the full margin then weighs 2/3 and the moment-constrained rates 1/3.
     - The two differ by at most 4 % on the interface (Fray Jorge coast 1.33 against 1.28 g) and 3 % on the total.
     - Recommendation: keep the levels. A pruned branch gives its weight to its siblings under the same node; the geometry weights are a separate hypothesis (D-IF-03) with no new evidence, and one third each would move weight to the full margin and to the moment-constrained rates without a reason.
   - Leonard 2014 (`refs/leonard_2014.pdf`, now held, read): the relations are for "four fault types (interplate dip slip, interplate strike slip, and SCR/intraplate dip slip and strike slip)" (p. 2953); "interplate" is set against stable-continental faults, not the subduction interface. The interplate coefficients come from Leonard (2010), built on crustal compilations (Wells and Coppersmith 1994, Johnston 1994, Henry and Das 2001 and others, p. 2953; Leonard 2010 not read, so whether some megathrust events are in those sets is not checked). The paper's only word on subduction is that the relations of Blaser et al. (2010), Leonard (2010) and Strasser et al. (2010) give similar results at Mw 7.0–8.0 in subduction zones, within their scatter (p. 2959). For the great events that control the coast it gives 0.77–0.81 × Strasser's interface area at Mw 8.5–9; on the CSN's interface it lowers the hazard by 5–9 % against Strasser. Not an interface relation; ours stay Strasser, Thingbaijam and Allen–Hayes.

8. **Which rupture scaling fits Chile?** (Pablo, 3 Dec: "Should we decide which scaling is better for chile? I guess we have rupture extent data from valdivia, valparaiso, (antofagasta?), maule, illapel, iquique.")
   - What is at stake: the three relations of D-IF-05 at 1/3 each; one of them alone moves our interface PGA 475 yr by −7 to +8 % at the coastal sites (tree rows: Strasser −0 to −5 %, Allen–Hayes −4 to −7 %, Thingbaijam +6 to +8 %).
   - What a Chilean test can decide: in OpenQuake only the median area of each relation matters; ruptures float with aspect 1 until they fill the 10–50 km width of our surface (about 150 km down dip), then grow along strike. So the test is the observed rupture area (or, for the great events, the along-strike length at full width) against each relation's area at the event's Mw, in units of its σ.
   - What we hold: rupture lengths in the text of ruiz_2018 (1960 about 1000 km, 2010 about 500 km, 1922 at least 300 km, 1730 more than 600 km; its Tables 1 and 2 give magnitudes and the down-dip domain, not dimensions), cifuentes_1989 and barrientos_1990 (1960), comte_1986 (1985), strasser_etal_2010 (read, the relation only). Not held: finite-fault models with length and width for 1995, 2007, 2010, 2014, 2015, and the Thingbaijam (2017) and Allen and Hayes (2017) papers themselves (D-IF-05 cites them; only Strasser is read).
   - Limits: 6–9 events; rupture areas depend on how a finite-fault model is trimmed (the three relations use different conventions); Maule, Iquique and Illapel are already in the global data of Allen and Hayes and Thingbaijam, so the test checks that a relation is not off for Chile more than it picks a winner. ruiz_2018 (p. 52) adds a Chilean point: the Mw ≈ 8 events break only the middle or the bottom of the plate interface, the giants all of it; a relation fitted on full-width ruptures may overstate the width and understate the length of the Mw 8 events.
   - Recommendation: run the test as a trial, as a check on the weights rather than a choice of one relation: change the 1/3 only if a relation misses the Chilean events by more than its σ on average. It needs the finite-fault papers above in `refs/` (or the USGS finite-fault models with their trimming) and the two relation papers.
   - Pablo, 3 Dec: "For harmonization, should we use USGS finite-fault for all earthquakes? and don't rely on different studies?"; my answer: USGS for every event since 1990 (one method, and the models Allen and Hayes measured), the published grids for 1960 and 1985 with the same trimming, Maule in both as a check. "Yes, download."
   - Done (trial, not used: `trials/scaling_chile/scaling.py`, `scaling.csv`, `scaling.png`):
     - data: the USGS finite-fault models (`complete_inversion.fsp`, Hayes, NEIC; usp000714t, usp000fshy, usp000h7rf, usc000nzvd, us20003k7a; 164 KB, fetched 3 Dec from earthquake.usgs.gov into `trials/scaling_chile/usgs_ffm/`) for Antofagasta 1995, Tocopilla 2007, Maule 2010, Iquique 2014, Illapel 2015; the slip grids held in `../data/slip_major_earthquakes/` for Valdivia 1960 (Moreno et al. 2009), Valparaíso 1985 (Bravo et al. 2019) and Maule 2010 (Moreno et al. 2012). The contours of Antofagasta, Illapel and Iquique in `../results/figures/fig1_newcat/layers/` have no grid and no source and are not used;
     - measure: Allen and Hayes's trimming (allen_hayes_2017 p. 1241): subfaults below 0.15 Dmax dropped, W the 75th percentile of the column widths, L of the row lengths, S = L W, stacked segments joined down dip; on the grids the area on the fault from the map area and the Slab2 dip, L and W on 10 km bins along and across strike (N10°E);
     - relations: Strasser log A = −3.476 + 0.952 Mw, σ 0.304 (strasser_etal_2010 p. 944, Table 1); Thingbaijam −3.292 + 0.949 Mw, σ 0.150, data Mw 6.68–9.19 (thingbaijam_etal_2017 Table 1); Allen–Hayes −5.62 + 1.22 Mw to Mw 8.63, 2.23 + 0.31 Mw above, σ 0.256 (allen_hayes_2017 Table 2); as OpenQuake implements them.

     | event | model | Mw (cat.) | L (km) | W (km) | S (km²) | z Strasser | z Thingbaijam | z Allen–Hayes |
     |---|---|---|---|---|---|---|---|---|
     | Tocopilla 2007 | USGS | 7.7 | 133 | 79 | 10 400 | +0.54 | +0.02 | +0.95 |
     | Valparaíso 1985 | Bravo 2019 | 7.9 | 123 | 90 | 11 100 | +0.01 | −1.06 | +0.11 |
     | Antofagasta 1995 | USGS | 8.0 | 184 | 100 | 18 400 | +0.41 | −0.24 | +0.49 |
     | Iquique 2014 | USGS | 8.1 | 168 | 140 | 23 500 | +0.45 | −0.16 | +0.43 |
     | Illapel 2015 | USGS | 8.3 | 192 | 141 | 27 000 | +0.02 | −1.02 | −0.29 |
     | Maule 2010 | USGS | 8.8 | 575 | 151 | 87 000 | +0.12 | −0.80 | −0.07 |
     | Maule 2010 | Moreno 2012 | 8.8 | 489 | 153 | 75 000 | −0.09 | −1.23 | −0.32 |
     | Valdivia 1960 | Moreno 2009 | 9.5 | 889 | 161 | 143 000 | −1.36 | −3.79 | −0.08 |

     - z: (log S − the relation's log A) / its σ. Mean over the eight: Strasser +0.01, Allen–Hayes +0.15, Thingbaijam −1.03 (observed areas 0.70 × Thingbaijam's); with the 1960 model's own moment (Mw 9.2 at μ 30 GPa) +0.13, +0.20, −0.80; on the plain kept area (sum of the kept subfaults) −0.42, −0.36, −1.90. Events beyond 1 σ: Strasser 0–1 of 8, Allen–Hayes 0, Thingbaijam 4.
     - The pattern: Thingbaijam fits the Mw 7.7–8.1 events (within 0.25 σ) and overstates the larger ones, more so as Mw grows (Illapel −1.0 σ, Maule −0.8 to −1.2 σ, Valdivia −1.9 to −3.8 σ; 1960 lies above its data). Allen–Hayes's flattening above Mw 8.6 and Strasser both pass through the great events, the ones that carry a third of the coastal hazard above Mw 8.5.
     - The two Maule models give 87 000 and 75 000 km² (× 1.16, 0.06 in log10, well inside every σ): the choice of slip model moves the area much less than the relations differ.
     - Limits: eight events; Allen and Hayes measured the USGS models themselves, so for them the five USGS events are their own convention and partly their own data; Thingbaijam's dimensions are defined otherwise (effective dimensions from SRCMOD models), which may account for part of its offset. The three published grids are independent of all three relations and say the same (Thingbaijam −1.06, −1.23, −1.9 to −3.8 σ).
   - Effect on our interface tree (`trials/interface_bridge/tree_options.csv`): without Thingbaijam, Strasser and Allen–Hayes at 0.5 / 0.5, −3 to −4.5 % at the coastal sites (Fray Jorge coast 1.40 → 1.35 g, Antofagasta 0.97 → 0.93 g before the pruning of Q7).
   - Recommendation: drop Thingbaijam 2017 from the interface tree and keep Strasser 2010 and Allen–Hayes 2017 at 0.5 / 0.5. By the rule set above (change the 1/3 only if a relation misses by more than its σ on average) it is at the edge (−0.8 to −1.0 σ), but its misfit sits at the magnitudes that control the coast and beyond its own data, and the independent grids agree. Counter-argument: its offset may partly be a difference of definition, and dropping a relation narrows the tree; keeping it at a lower weight (0.2) would be the cautious middle.
   - Pablo, 3 Dec: "If we remove strasser too?" On the pruned tree (Q7: no segment moment-constrained rates; `trials/interface_bridge/tree_scaling.csv`, fit, PGA 475 yr): Strasser and Allen–Hayes against the three, −3.6 to −4.5 %; Allen–Hayes alone, −4.7 to −8.2 %; so Allen–Hayes alone against the two, −0.7 to −3.8 % more (Huasco coast 1.21 → 1.16 g, Fray Jorge coast 1.28 → 1.23 g, Antofagasta 0.80 → 0.78 g).
     - For keeping Allen–Hayes alone: the best fit to the eight ruptures (mean +0.15 σ, none beyond 1 σ); its flattening above Mw 8.6 follows the width limit of the great ruptures (Maule −0.07 to −0.32 σ, Valdivia −0.08 σ); fitted on one consistent set of finite-fault models that includes megathrust events like Chile's.
     - Against: the eight ruptures do not reject Strasser (mean +0.01 σ; 7 of 8 within ±0.6 σ; only 1960 at Mw 9.5 beyond 1 σ, −1.36 σ, and −0.41 σ at the model's own Mw 9.2). Five of the eight are USGS models, the data and the convention of Allen and Hayes, so the test favours them partly by construction; on the three independent grids the two are equal (Strasser −0.09, +0.01, −1.36 / −0.41 σ; Allen–Hayes −0.32, +0.11, −0.08 σ). One relation would leave the tree without any uncertainty on rupture size, and Strasser's larger great ruptures (no width limit) are a hypothesis the data cannot exclude.
     - Recommendation: keep Strasser and Allen–Hayes at 0.5 / 0.5. The data separate Thingbaijam from the other two, not the other two from each other.
   - Independent slip models (Pablo, 3 Dec: "I'm pretty sure there are slip models for all earthquakes that are not ffm from usgs. Can you search?"; "Download yes"):
     - fetched 3 Dec into `trials/scaling_chile/models/` (1.17 MB, 16 FSP files): from SRCMOD (equake-rc.info) Mendoza et al. 1994 (1985); Béjar-Pizarro et al. 2010 (three models), Motagh et al. 2010, Sladen (Caltech), Zeng et al. 2007 (2007); Delouis et al. 2010, Lorito et al. 2011 (two), Luttrell et al. 2011, Pollitz et al. 2011, Shao et al. (UCSB), Sladen (Caltech) (2010); Okuwaki et al. 2016 (2015); from Caltech's slip-history page Wei (preliminary, 2014). With the grids held, Moreno et al. 2009 (1960), Bravo et al. 2019 (1985), Moreno et al. 2012 (2010). None for 1995 (Delouis 1997, Ihmlé and Ruegg 1997 and Pritchard et al. 2002 exist as figures only; Antofagasta keeps its USGS model, flagged). Jara et al. 2018 (Iquique) is not on disk: the only Jara file is a slow-slip catalogue (`global_SSE/.../jara2023.txt`).
     - Measure: the same trimming on every model read as a cloud of subfaults (along strike and along dip on the model's mean plane); on the five USGS files it gives the structured result within 2 % (Maule −13 %, its two blocks have different strikes). Each paper counted once (a paper's several models reduced to their median), the event the median over its papers.

     | event | Mw | papers | S, median (km²) | range over papers (km²) | z Strasser | z Thingbaijam | z Allen–Hayes |
     |---|---|---|---|---|---|---|---|
     | Tocopilla 2007 | 7.7 | 4 | 15 200 | 12 100–20 700 | +1.08 | +1.11 | +1.59 |
     | Valparaíso 1985 | 7.9 | 2 | 17 800 | 11 100–28 600 | +0.68 | +0.31 | +0.91 |
     | Antofagasta 1995 (USGS only) | 8.0 | 0 | 18 000 | – | +0.38 | −0.30 | +0.45 |
     | Iquique 2014 | 8.1 | 1 | 11 800 | – | −0.53 | −2.14 | −0.74 |
     | Illapel 2015 | 8.3 | 1 | 20 900 | – | −0.35 | −1.76 | −0.73 |
     | Maule 2010 | 8.8 | 7 | 72 600 | 47 100–97 700 | −0.13 | −1.32 | −0.38 |
     | Valdivia 1960 | 9.5 | 1 | 142 900 | – | −1.36 | −3.79 | −0.08 |

     - Mean z over the six events with independent models: Strasser −0.10 (+0.05 with 1960 at its model's Mw 9.2), Allen–Hayes +0.10 (+0.16), Thingbaijam −1.27 (−0.95); beyond 1 σ: Strasser 2 of 6, Allen–Hayes 1, Thingbaijam 5.
     - The independent models give the same verdict as the USGS ones, firmer for Thingbaijam: it overstates the Chilean ruptures from Mw 8.1 up (Iquique −2.1, Illapel −1.8, Maule −1.3, Valdivia −3.8 / −1.9 σ). Strasser and Allen–Hayes cannot be told apart: both within about 1 σ everywhere except Tocopilla, whose geodetic models (Béjar-Pizarro, Motagh) are larger than every relation, and 1960 for Strasser at Mw 9.5.
     - The spread between papers for one event is large (Maule × 2.1, Valparaíso × 2.6, Tocopilla × 1.7): the same order as the σ of the relations, so one model per event would not do; the medians over papers are the fair measure.
     - Recommendation unchanged: drop Thingbaijam, keep Strasser and Allen–Hayes at 0.5 / 0.5.
   - Answered (Pablo, 3 Dec): "Ok. Keep str and ah, and remove thing. Write the figure for SM, leave the data in data/raw and consolidate the plot figures." Done: the 24 slip models in `data/raw/slip_models/` (README, checksums; `data/raw/README.md`, `CHANGES.md` section 10); one script, `figures/interface/if_scaling.py`, reads them and draws `figures/supplement/59_if_scaling.png` / `.pdf` (registry topic 59 K): a, area against Mw with the four relations and every model; b, each event's misfit per relation. Over the seven events (Antofagasta on its USGS model): Strasser −0.05 σ, Allen–Hayes +0.13 σ, Thingbaijam −1.15 σ.

9. **In-slab shallower than 50 km: crop it as the CSN does?** (Pablo, 3 Dec, the section "The pruned interface tree and the shallow in-slab" above.) Removing the in-slab hypocentres shallower than 50 km lowers the in-slab hazard on the coast by 18–57 % and the total, after the interface pruning, by 4–18 % from Iquique to Valparaíso (Fray Jorge 1.60 → 1.32 g, Huasco 1.47 → 1.26, Mejillones 1.06 → 0.94, fit). 90 % of that shallow in-slab weight comes from split events. Options: (a) keep the weights and state it; (b) the CSN's rule as a single referenced rule (bravo_2026 p. 38): in-slab from 50 km, the shallower part of each split event to the interface; (c) a rule from the slab depth model: an event's in-slab share placed no shallower than the slab top under it. Recommendation: (b) as a tornado row now, and ask IS (request below) how much of the in-slab weight above 50 km lies above the slab top of the slab depth model; if most does, (c) in the model, else (a). Open.
   - Correction (3 Dec): (c) is already the model. The slab depth model puts every in-slab hypocentre between the Slab2 top and top + 0.439 × thickness (D-IS-04), so none lies above the slab top; the in-slab sources shallower than 50 km are inside the slab where its top is shallower than 50 km, under the coast. The choice is (a) or (b), and the IS request below is withdrawn.

10. **What else to look at?** (Pablo, 3 Dec: "What else should should be taken a look?") After the interface pruning and the in-slab from 50 km, ours with the CSN GMMs is still 1.3–1.7 × the CSN's published total on the coast. In order of what they can still move:
    1. **seg3 and seg4, seismic fits** (IF / STATS; request below). In the pruned tree the segment half is still 1.27 × the full-margin half at Fray Jorge (interface 1.40 against 1.10 g), 1.23 × at Constitución, 1.13–1.15 × at Los Vilos and Valparaíso, about 1.0 at Caldera, Huasco and Concepción, below 1 north of Caldera (`trials/pruned_tree/`, reweighting). seg3's fit expects 8.7 events of Mw ≥ 7 in its catalogue windows against 3.8 observed, seg4 10.5 against 6.6 (they pass the dispersion test, but both sit low). Added 3 Dec: 40 % of seg3's Mw ≥ 5 weight since 1964 (117 of 291) falls in the first year after Illapel 2015, and 35 % of seg2's (207 of 593) in the first year after Maule 2010 (margin 8 % and 16 %); with no declustering (D-STA-07) one aftershock sequence sets a segment's a-value. Next to look at (Pablo, 3 Dec: "If settled, what is next?").
    2. **In-slab rates on 26–32° S** (IS). Ours is 2.1 × the CSN's at Mw 5 and 1.5 × at Mw 6–7 (CSN_01); the cut at 50 km removes 16 % of the rate. The rest: their declustering (D-STA-07 keeps ours on the full catalogue) and the zone fits; not measured.
    3. **Ground motion at short distance** (GMM; Q4 request). Near-source interface records: fit predicts about 20 % above them, Montalva 2017 and Youngs 1997 about 45 % (above); Montalva 2017 SSlab is the highest in-slab model on the coast in both sets. Out of the source comparison by Pablo's choice; listed because it acts on the same coastal sites.
    4. **Crustal against the CSN**, not compared: 0.13–0.30 g of PGA 475 yr alone on the coast (Mejillones, Iquique and Valparaíso 0.29–0.30 g), a small part of the coastal totals.
    Recommendation: 1 first (largest at the 1.69 g site, and a record check already flags it), then 2.

11. **Completeness again** (Pablo, 3 Dec: "so you already tried using our 8.5 at 1500s against the real table that Grünthal gave?", then "So 8.0 is given 1570? are you sure, i though it was much more recent that thing"). Pablo was right: the 1570 is not a result of the method.
    - The table (`stats-11/historical_checks.csv`, `src/psha9/stats/table.py` `hg2012`, `checks`) runs Hakimhashemi–Grünthal per 0.5 band on all events in the area. The 8.0–8.4 band has 15 events (1570 to 2015). The method does not test the first 10 intervals back from the present (nmin 10, hakimhashemi_2012 p. 2533), so it tests only the 4 oldest; it finds no change and returns the oldest event, 1570 (Concepción), by default. The 127-yr gap 1657–1784 is inside the untested part. Mw ≥ 8.5 has 11 events, too few to run (no year). The 7.0 (1904) and 7.5 (1834) years are real detections.
    - Rerun on the same events (scratch, not kept): with the gap tested (nmin 3 to 7) the 8.0 band gives 1784; Mw ≥ 8.0 as one class (26 events) gives 1730; Mw ≥ 7.5 as one class 1730.
    - Ours (D-STA-03): Mw 8.0–8.4 count from 1830 (the 7.5 step), Mw ≥ 8.5 from 1550, read where the band counts join the GR line. Hakimhashemi–Grünthal cannot check the 1550 step: the method has too few events above Mw 8.
    - The bridge row "Hakimhashemi–Grünthal" (−2 % on the margin) is therefore our table with Mw 8.0–8.4 counted from 1570, not Grünthal's answer. 8.0 from 1784 would be close to ours: 9 interface events of Mw 8.0–8.4 in 241 years against our 7 in 195 (from 1570: 13 in 455, the lower rate behind the −2 %).
    - Recommendation: say in the paper that Hakimhashemi–Grünthal confirms the 7.0 and 7.5 steps and has too few events for Mw ≥ 8; ask STATS to mark a year equal to the band's oldest event as "no change found" in `historical_checks.csv` (request below).

12. **1575 to Mw 9.0?** (Pablo, 3 Dec: "Read Hocking and decide if we further change 1575 to 9.0"). Hocking et al. (2021) call 1575 and 1960 the "Mw > 9 earthquakes" (p. 8) and 1575 "similar in size and extent" to 1960 (p. 2). Recommendation: yes, Mw 9.0 at the next catalogue run (D-CAT-26 waited for this paper); margin N(≥ 8) +0.9 % with 1751 at 8.5 (row `mags`). Decided by HAZ on Pablo's instruction; CAT applies it.

13. **1751 and 1575: tornado only, or also the catalogue?** (Pablo, 3 Dec: "this is for tornado testing, not necessarily for the logic tree right"). Right for the rows (`mags`, `hg`, `csn_mags`): they test, they do not change the tree. But D-CAT-26 (Pablo, 3 Dec: "Yes to all recommendations") already puts 1751 to Mw 8.5 and 1575 to Mw 9.0 into the next catalogue run, and 1751 is the correction of an entry error (our "~9" is not on the cited pages of ruiz_2018). Recommendation: keep D-CAT-26 (correct both in the catalogue; margin N(≥ 8) +0.9 %, so the tree moves under 1 %) and keep the `mags` row to show the size. Answered (Pablo, 3 Dec): "Correct both".

14. **seg3's seismic fit** (the section "The segment fits" above). It expects 2.3 × its own record of Mw ≥ 7, for no reason we can remove: not the Illapel sequence, not b, not the declustered pattern. Options: (a) keep it, as D-IF-14's rule keeps every list that passes the record check, state the 2.3 × and the Poisson 0.026, and carry the bound (seg3 at its record) as a tornado row; (b) a record-constrained segment rate (the segment's MFD scaled to its own large-event record): one rule for all seven, but the records of single segments are 4–11 events, so it moves the noise from Mw 5 to Mw 7. Recommendation: (a). Bound: Fray Jorge interface −18 %, Los Vilos −14 %, La Serena −6 %. Answered (Pablo, 3 Dec, after the per-area rule, its precedents and the merge check): "Agreed, add it to the tornado analysis": rows `seg_area` and `seg3rec`, prepared, not run; the tree and the floor unchanged.

15. **Fray Jorge in the tornado** (Pablo, 4 Dec: "Why didnt we run fray jorge? it was the highest pga of the mdoel, so we could check that higher limit"). It is a grid point, not one of the 21 sites; haz-06 kept haz-03's list. Recommendation: add Fray Jorge coast and Huasco coast to `extra_sites` for the tornado run (23 sites, about 10 % more run time); no rerun of haz-06, the preview gives their pruned values.

16. **The next factor after haz-07** (Pablo, 4 Dec: "keep extra clarity on what will be the ingredient combination that is kicking hazard so high"). On the coast the largest levers are both in the in-slab at short distance: its sources above 50 km (Q-90) and Montalva 2017. They overlap, so they should be decided together, not one at a time. Recommendation: take them next (step 4, GMM at short distance), with the residuals of Montalva 2017 in-slab at short distance from psha_chile8's GMM scoring, before deciding Q-90; seg3 (Q14) stays a tornado row.
    Pablo, 4 Dec: "El Ground Motion de Montalva 2017 también fue utilizado en el CSN, ¿cierto?" Yes, in both families: in-slab 0.34 (with Contreras & Boroschek 2015 0.34 and Youngs 1997 0.32), interface 0.2 of five (bravo_2026 Table 27, p. 105). Ours gives it 0.25 in each; our `csn` set 0.5 in-slab, as Contreras & Boroschek is not in OpenQuake, so the `gmm_csn` ingredient overstates Montalva against their tree. Their in-slab sources start at 50 km depth, about 50 km inland at Fray Jorge's latitude, so the model's high values at short distance do not reach their coast. The excess is the pair, Montalva 2017 on our in-slab sources above 50 km.
    Pablo, 4 Dec: "hay dos cosas acá que tenemos que limpiar y ser un poco más consistentes ... el smoothing de Fray Jorge. Yo creo que hay que colocar a Contreras y Borosek. Pero existe Contreras y Borosek de Intraslav, ¿cierto? ... y el segmento 3 que no se nos olvide." Contreras & Boroschek (2015) as the CSN cites it: "Curvas de Atenuación Espectrales para sismos Chilenos", XI Congreso Chileno de Sismología e Ingeniería Sísmica (bravo_2026 reference list); selected for "sismos interplaca e intraplaca" and weighted 0.2 interface, 0.34 in-slab (Table 27, p. 105); periods to 2 s only (not used for SA(3.0)). The paper is not held here (not read), so whether it has its own in-slab equation is open; the 2012 version (15 WCEE) is interface only, and Idini et al. 2017 say it leaves out intraslab events (web search, not read). Not in OpenQuake: to use it, the coefficients from the paper and our own implementation with a test. A congress paper fails criterion 2 of the Cotton et al. (2006) list the CSN quotes (peer review). Recommendation: in the `csn` comparison set only, with their weights, to reproduce their tree; not in ours.

17. **Destructive shallow in-slab earthquakes** (Pablo, 4 Dec: "me gustaría que buscases qué terremotos destructivos han ocurrido en la intraslab somera"). Web search, papers not read:
    - Chile: the destructive in-slab events named in the literature lie at 55–70 km, just below 50 km: Punitaqui 1997 Mw 7.1, 58–68 km (Pardo et al. 2002, "a destructive event within the subducting Nazca plate"); Coquimbo 2019 Mw 6.7, 53–70 km; La Ligua 1965 Mw 7.4, 61 km (A88); Chillán 1939 Mw 7.8 and 1953 Mw 7.5, 60 km (lomnitz_2004 p. 374); Calama 1950 and Tarapacá 2005 deeper (100–115 km).
    - Worldwide: Seno and Yoshida (2004, PEPI 141, 183–206) study large shallow intraslab earthquakes at 20–60 km, where the shallow slab is in down-dip tension; their Table 1 is the list to read (a 2024 update in Geoscience Letters). Named in the results: Oaxaca 1999 (about 40 km), Chiapas 2017, Ancash 1970 (depth 45 to 114 km by source).
    - Our catalogue (cat-23): 27 in-slab events of Mw ≥ 6.3 above 50 km; the largest 1647 Mw 8.0 (assigned 43 km), 1913 southern Peru Mw 7.7 (25 km), 1985-03-04 Mw 7.4 under Valparaíso (41 km, EHB; depth rule), 1920 and 1922 Mw 7.3 and 7.1 (25 km, split), 1965-02-23 Taltal Mw 7.0 (42 km). The search found no paper calling the 1985-03-04 event intraslab; a check by depth and mechanism would settle its class.
    - Shallower than 50 km, as Pablo asked ("Estoy preguntando por los sismos intraslab más someros que 50 kilómetros"; web search, papers not read): Oaxaca 1931 (Ms about 7.8, about 40 km, normal faulting in the subducted Cocos plate, Singh and Suárez); Oaxaca 1999 (Mw 7.5, hypocentre 40–45 km from local data, centroid 59 km, almost below the coast; Singh et al. 2000, Mikumo et al. 2002); Geiyo, Japan 2001 (Mw 6.8, 47 km, normal); Hokkaido-Toho-Oki 1994 (Mw 8.3, 40–50 km from body waves, centroid 59 km). In Chile no destructive one is established below 50 km: Taltal 1965 (Mw 7.0) is 33 km from a local network but 52–60 km in catalogues (ours 42 km). Hypocentre and centroid depths differ by 15–20 km in these events, so a 50 km cut on hypocentres is not a sharp physical limit. Also: the NZ EQC report on the hazard of shallow intraslab earthquakes (BIE 08/549).
    - The question as Pablo put it next ("¿hay terremotos intraslab que ocurren en la huella de la interfaz que sean destructivos? Pueden ser a 60 kilómetros"; web search, papers not read). Yes:
      - offshore, under the megathrust: Fukushima-oki 2021 (Mw 7.1, starts at about 60 km, slip above 40 km, intensity 6 upper) and 2022 (Mw 7.3, USGS 41 km), both in the slab under the 2011 Tohoku rupture; El Salvador 2001 (Mw 7.7, about 40 km off the coast, hypocentre 39–54 km, about US$ 1.25 billion of damage); Chiapas 2017 (Mw 8.2, offshore, hypocentre 47–59 km, rupture 30–70 km, downdip of the interplate contact);
      - in Chile at the bottom of the coupled interface, under the coast: Punitaqui 1997 (Mw 7.1, 58–70 km, "below the deeper edge of the coupled zone", destructive; Pardo et al. 2002); Michilla 2007 (Mw 6.7–6.8, "at the bottom of the seismogenic interface", slab-push); Coquimbo 2019 (Mw 6.7, about 70 km); Taltal 1965 (Mw 7.0, 33–60 km).
      The Chilean ones sit where our in-slab sources above about 60 km sit: under the coast, at the down-dip end of the interface.
    Recommendation: Seno and Yoshida (2004) as the reference for the argument (download needs Pablo's yes); the argument in the paper: the CSN counts these events as interface (their interface zones run to 50 km, bravo_2026 p. 38), so they are in their rates but with the interface models.

18. **Santiago 1647 in the shallow in-slab** (Pablo, 4 Dec: "¿El terremoto de Santiago de 1647 es un 8 y lo marcaron como intraslab, está asignado? Pero Santiago en latitud y longitud está en la zona intermediate ... está jugando en el Mmax de los shallow"). cat-23: Mw 8.0 (Cabello), in-slab by the literature hint (overrides_A6, accepted 13 Nov; ruiz_2018 p. 52: "the most probable" historical intermediate-depth intraplate event, citing Lomnitz 2004, Cisternas et al. 2012, Udías et al. 2012). Its location is Cabello's coarse 72.0° W, 33.0° S, offshore west of Valparaíso, where the slab top is 22 km: depth assigned 43 km and the sub-class rule (slab top under the epicentre < 50 km) puts it in the shallow in-slab, against the intermediate depth of the source that classes it. Effect: outside the fit, so no rate; it sets the shallow Mmax, 8.0 + 0.2 = 8.2; without it 7.9 (1913, Mw 7.7). The in-slab Mmax rows of haz-07 (pad 0.0 and 0.4) move the coast by −0.7 to +0.5 %, so a consistency fix, not a hazard lever. Same rule: La Ligua 1965 (68 km) and Chillán 1953 (66 km) are shallow by their slab top. Recommendation: CAT places 1647 at its damage centre (Santiago) from a source with coordinates, through the overrides file; it then falls in the intermediate sub-class.

### Requests for other sessions
- GMM: Montalva 2017 in-slab at short distance (Pablo, 5 Dec: "agrega el punto 3 de los residuos de Montalva"). On the coast it is the model that lifts the in-slab most: alone +37 % on the total at Fray Jorge coast, +23 to +25 % at Huasco coast and Valparaíso; out of the set −15 % at Fray Jorge coast (haz-07). With the in-slab under the coast kept, the question is whether it predicts the near-source records: its residuals against distance (hypocentral or rupture, below about 80 km) and magnitude for the Chilean in-slab records of psha_chile8's GMM scoring (read only), next to the other in-slab models of the sets; whether its fit weight (0.25) holds at short distance. The CSN gives it 0.34 (bravo_2026 Table 27).
- CAT: Santiago 1647, a location override at Santiago (HAZ_02 Q18; Pablo, 4 Dec: "Hay que sacar a Santiago de ese lugar ... déjalo para pedido para Cat"). Sources with coordinates (web search, not read): 33.4° S, 70.6° W in Utsu's Catalog of Damaging Earthquakes in the World (IISEE) and in NOAA NCEI (via a secondary page), both M 8.5; Udías et al. 2012 (BSSA 102, 1639–1653, free on Madariaga's page) place the epicentre near Santiago, damage reported only there; Lomnitz 1983 (BSSA 73, 885, "On the epicenter of the great Santiago earthquake of 1647"). lomnitz_2004 p. 370 gives no coordinates ("The controversy about the epicenter of this earthquake remains unresolved"). Every catalogue we hold (Cabello, the CSN's, from CERESIS / SARA) has 72.0° W, 33.0° S. With the override the event falls in the intermediate sub-class; shallow in-slab Mmax then 7.9.
- Docs / Pablo: the papers of the table "Intraslab earthquakes in the interface's footprint" (`docs/methods/CSN_COMPARISON.md`, section 3; Pablo, 4 Dec: "Registra esos sismos destructivos ... para tenerlo a la mano cuando haya que escribir el manuscrito") into `refs/` and `docs/REFERENCES.md`, first Seno and Yoshida 2004 and Pardo et al. 2002; for the catalogue, Udías et al. 2012 (BSSA 102, 1639–1653) and Lomnitz 1983 (BSSA 73, 885) on the 1647 epicentre, and Utsu's Catalog of Damaging Earthquakes in the World (IISEE); downloads wait for Pablo's yes. None is read yet.
- **IS: a smoother in-slab pattern, for the whole model** (Pablo, 4 Dec: "suavizar el smoothing del Adaptive Smooth Seismicity Model. Es decir, las tasas de Inslab ... Creo que estamos haciendo tasas muy sharp. Yo entiendo que es lo que mejor fitea, pero también tiene que haber un criterio más razonable ... es tan grande Chile que no vamos a estar colocando la sismicidad estacionaria que ocurre en el mismo punto donde ya ocurrió. Así que habría que repartirla ... del modelo entero, no de Fray Jorge en particular"). Now (D-IS-01): Helmstetter et al. 2007 kernel, power 1.5, bandwidth the distance to the 3rd neighbour, at least 5 km, n = 3 from the S-test (`config/inslab.yaml` pattern). Asked: a referenced criterion for a broader pattern (neighbour count, bandwidth floor, or another rule with a source), one rule for every sub-class; the current and proposed maps; the S-test cost; the rates in the cells under Fray Jorge coast, Huasco coast, Mejillones and Valparaíso; whether the depth smoothing (D-IS-04, same kernel) changes the share above 50 km. Then a new in-slab run for HAZ (the current pattern as a tornado row). For scale (haz-07): the in-slab gives 1.13 of Fray Jorge coast's 1.60 g; Pablo hopes for about 0.1 g less.
  Also (Pablo, 5 Dec: "hacer el modelo de smoothing de slab junto. Todo junto. No hacer dos distintos y sumarlos ... No sé si quizás eso nos está inflando la tasa"): the shallow and intermediate sub-classes smoothed as one pattern with one MFD, against the present sum of two. What HAZ checked (cat-23, stats-11): every event's class weights sum to 1 (0.9999–1.0001, rounding) and each in-slab event has one sub-class, so no event counts twice; the two fits add (N5 8.8 + 25.5 = 34.3 per year, N7 0.045 + 0.110 = 0.155; one fit with b about 1.17 gives about the same) and together expect 9.7 Mw ≥ 7 in the window against 13.3 observed. So the sum does not inflate the totals; what can differ is where the rate goes. With the adaptive kernel a joint set gives each event an equal or smaller bandwidth (more neighbours), so the joint pattern may be sharper, not smoother; the maps and the coastal cells will show it.
- **IF: seg3** (Pablo, 4 Dec: "y el segmento 3 que no se nos olvide", "hacer el segmento 3"). seg3's seismic fit expects 2.3 × its Mw ≥ 7 record (HAZ_02 Q14); in haz-07, against the segment path at PGA 475 yr: seg3 at its record −17 % at Fray Jorge coast, −15 % Ovalle, −12 % Los Vilos; every segment at the margin's rate per area −20 % at Fray Jorge coast but +20 % at Valdivia, +17 % Puerto Montt (`trials/tornado_rows/tornado_trial.csv`, `rows.csv`; on the tree about half, the segment path has weight 0.5). Asked: a proposal for the segment rates with figures, one rule for all seven segments (D-IF-14), between these two and the present fit; the per-area rule's precedents are in CSN_COMPARISON.md section 7.
- **GMM (or HAZ): Contreras & Boroschek (2015) in the `csn` set** with the CSN's weights (0.2 interface, 0.34 in-slab), once the paper is read: ACHISINA XI Congreso, paper 188 (boroschek.com, 3.75 MB; download waits for Pablo); no journal version found; periods to 2 s.
- Pablo / Docs: the paper Contreras & Boroschek (2015), XI Congreso Chileno de Sismología e Ingeniería Sísmica (key contreras_boroschek_2015), with its coefficients, to implement it for the `csn` set (HAZ_02 Q16).
- GMM (if Pablo agrees, Q4): Montalva 2017 SSlab at short distance on the Fray Jorge coast (1.87 g in-slab PGA 475 yr, the other three fit models 0.48–0.81 g); median against distance for the in-slab sources there, with the near-source records.
- IF / STATS (if Pablo agrees): seg3 (29.9–32° S, the 1.69 g site), whose seismic fit expects 8.7 events of Mw ≥ 7 in the catalogue windows against 3.8 observed (CSN_01) and is 2.5 × the CSN rate from Mw 5 to 7.
- IS (if Pablo agrees): the in-slab sources shallower than 50 km under the coast of 26–32° S (23 % of the rate there, CSN_01), which the in-slab models see at short distance. Updated 3 Dec (Q9): removing them lowers the coastal in-slab by 18–57 % (`trials/inslab_coast/inslab_cut.csv`); 90 % of their weight comes from split events. The question for IS: how much of the in-slab weight shallower than 50 km lies above the slab top of the slab depth model under it, per latitude band. Withdrawn 3 Dec: by D-IS-04 none does (Q9).
- CR: give the inversion's background point sources their own ids (they share all 20 725 with SHERIFS's background), if the crustal tree should ever run as one job. Low priority: two jobs work.

- CAT (if Pablo agrees, Q6): our Mw against the CSN's MWconv for the matched interface events of Mw ≥ 6 (`trials/interface_bridge/catalogue.py`, `match`), and the five great events 1513, 1575, 1751, 1877 and the 1960 foreshock, with the source of each value. Pablo, 3 Dec: "we can ask cat, gimme the prompt"; the prompt given in chat is the brief below (for the orchestrator to place in `CAT.md`):
  > HAZ found that the CSN's magnitudes, put on our events (everything else ours), lower our interface hazard by 7 % on the coast (margin b 0.959 → 1.005; HAZ_02 Q6, `trials/interface_bridge/catalogue.py`, function `match`: nearest in time within 60 s from 1900, the same day before; within 150 km, 400 km before 1900; |ΔMw| ≤ 1). Their catalogue: `data/restricted/mascsn26/github_73b5a8d/CATALOG/CAT_MASCSN26.csv` (version 3, header "12/03/2026"), column `MWconv`; ours cat-23. Report only, no change to the catalogue.
  > 1. For the matched events of Mw ≥ 6 that are interface in ours (838 of their 1 165 events of Mw ≥ 6 match): ΔMw = their MWconv − our mw, by period and by our `mw_kind` / `mw_src` and their `mag_type` / `mag_agency`, with one figure. Where does a difference come from (native Mw on both sides, or a conversion, and which)? Their Mw 6–7 are 0.03 lower on average.
  > 2. The five great events, with the source of each value and which is better supported in the literature:
  >    - 1513: both 8.69 (Cabello / CERESIS95), yet their MWconv is 7.7; why does their conversion change a value already in Mw?
  >    - 1575: ours 8.25 (Cabello), theirs 9.0 (agency CAT2025);
  >    - 1751: ours 9.00 (Ruiz & Madariaga 2018), theirs 8.49 (SARAPRE64);
  >    - 1877: ours 8.85 (Ruiz & Madariaga 2018), theirs 8.6 (CAT2025);
  >    - 22 May 1960 18:56, the foreshock: ours 7.8 (Ruiz & Madariaga 2018), theirs 8.6 (ISC-GEM).
  > 3. Why 327 of their 1 165 events of Mw ≥ 6 have no match in ours (outside our domain, a time or location difference beyond the windows, or missing).
  > 4. Per event of point 2 and per group of point 1: keep, override through the overrides file with its citation, or state as a limitation. Recommendation with the effect expected on the interface rates.
- IF (IF_04, Pablo, 3 Dec: "I need to inform IF to get new source with the pruning"). Prompt given in chat:
  > IF_04: the interface tree pruned (D-IF-05, D-IF-14, D-LT-08). Update, a new selection from files that exist; no method change. Tree: geometry full margin / seven segments 0.5 / 0.5; under the full margin the rate model seismic / moment-constrained 0.5 / 0.5 (χ 0.8); under the segments the seismic fits only (no moment-constrained rates), b own / shared 0.5 / 0.5; (a, b) percentiles under the seismic model 0.185 / 0.63 / 0.185; rupture scaling Strasser / Allen–Hayes 0.5 / 0.5 (Thingbaijam out). Tornado rows: all of if-05, plus what left the tree (the segments with moment-constrained rates; Thingbaijam). Write `runs/interface/if-06` with `tree.json`, `tornado.json`, `source_lt_interface.xml` and the note for HAZ; kept files byte-identical to if-05 (say so, with the check); weights sum to 1 at every level; source ids unique across branches; parse check. HAZ then reruns the trees at the 21 sites and the grid; the expected change is the reweighting preview in `trials/pruned_tree/pruned.csv` (coastal interface −7 to −17 % north of 30° S, −2 to −5 % south of Valparaíso).
- CAT: the dossier `orchestration/CAT_handoff_csn_homogenisation.md` (Pablo, 3 Dec): the CSN homogenisation next to ours, Cabello and Candia, with the effect on our tables. Prompt given in chat (3 Dec, Pablo: "Shouldn't I ask CAT also something"):
  > CAT: (1) the dossier `orchestration/CAT_handoff_csn_homogenisation.md`: add the CSN's homogenisation to our comparison with Cabello and Candia, with the effect on our tables; write it into `docs/methods/CATALOGUE.md`, figures through FIG. (2) 1730: check our "> 9.0" (rm2018 table) against its source as for 1751 (the CSN has 9.2 from Carvajal 2017 and Udías 2012). (3) Prepare the overrides of 1751 (Mw 8.5, lomnitz_2004 p. 370), 1575 (Mw 9.0, hocking_2021 pp. 2, 8) and 1730 (after the check) for the next catalogue run (D-CAT-26, Pablo: "Correct both"); do not run the catalogue now: +1 % at Mw ≥ 8 does not justify a new pass through STATS, IF, IS and HAZ on its own. Report only.
- IS: nothing for now. The in-slab row `from50` is built and run by HAZ from the is-04 files (`trials/inslab_coast/`); the question of in-slab weight above the slab top is withdrawn (D-IS-04: none). IS acts only if Pablo takes the crop into the model (Q-90 b): then CAT (the shallow share of split events to the interface), STATS (refits) and IS (sources).
- CAT (next catalogue run, D-CAT-26; Pablo, 3 Dec, Q13: "Correct both"): 1751 to Mw 8.5 (lomnitz_2004 p. 370) and 1575 to Mw 9.0 through the overrides file, citing hocking_2021 p. 8 ("the 1575 and 1960 Mw > 9 earthquakes") and p. 2; Hocking read by HAZ on 3 Dec (Q12). 1737 unchanged (no magnitude in the paper).
- Docs: `hocking_2021` (Hocking, E.P., Garrett, E., Aedo, D., Carvajal, M., Melnick, D. (2021). Geological evidence of an unreported historical Chilean tsunami reveals more frequent inundation. Communications Earth & Environment 2, 245. doi:10.1038/s43247-021-00319-z), PDF in `refs/catalogs/hocking_etal_2021.pdf`; add it to `docs/REFERENCES.md`.
- STATS: in `historical_checks.csv`, mark a Hakimhashemi–Grünthal year equal to the band's oldest event as "no change found" (the 8.0 band's 1570 in stats-11, Q11); D-STA-03 cites only the 7.5 year (1834), which is a real detection.
- IF / STATS (extends the seg3 request): seg2–seg4 own rates, the largest cause of our excess over the CSN on the central coast (the segment half of the tree 1.09–1.34 × the full-margin half from Caldera to Constitución).

- IF: a new interface run with two prunings (`config/model.yaml`, interface `tree`): the rate model under the full margin only (`rate` applies to `margin`; the segments on their seismic fits alone, the full margin seismic / moment-constrained 0.5 / 0.5, the geometry 0.5 / 0.5; Q7, Pablo 3 Dec: "ok remove segments only", "Keep the levels"), and the scaling relations Strasser and Allen–Hayes at 0.5 / 0.5 (`msr` without `thingbaijam`; Q8, "Keep str and ah, and remove thing"); then HAZ reruns the trees at the sites and the grid.
- FIG: `figures/interface/if_scaling.py` and its registry row (topic 59 K, `figures/supplement/59_if_scaling`) were written by HAZ at Pablo's request (3 Dec); review against FIGURE_STYLE when convenient.
- Docs: `leonard_2014` (Leonard, M. (2014). Self-consistent earthquake fault-scaling relations: update and extension to stable continental strike-slip faults. BSSA 104(6), 2953–2965) is now in `refs/`; add it to `docs/REFERENCES.md`.

- Docs: add `udias_2012`, `pardo_2002` and `seno_yoshida_2004` (now in `refs/`) to `docs/REFERENCES.md` and `lomnitz_1983`.

### Learnings (proposed lines)
- OpenQuake mixes sources that share an id across the branches of one job: cr-21's two backgrounds (20 725 shared point-source ids) lost the inversion's background north of 39° S. Test a tree job by setting one of its paths against the same path run alone.
- One job per family can hold several GMM sets: run their union and read each set out by its model text. A model in two sets runs once.
- OpenQuake's `width_of_mfd_bin` acts only on parametric MFDs. The interface files are incremental, so the 0.2 bins of D-HAZ-07 need rebinned copies.
- `np.array_split` on a DataFrame returns arrays here; split the row index instead.
- On a grid some chunks have no source of a family within the integration distance (in-slab south of 53.4° S). OpenQuake stops with "far from all seismic sources"; that is zero hazard, not a failure.
- Size a grid from per-job start-up plus per-site cost, not from a strip's total per site: the strip estimate gave 14 h and 40 GB; the grid took 5 h and 5.6 GB.
- Grid percentiles by Monte Carlo (10 000 draws) are within 2 % of a second seed at 95 % of the sites; enough for maps, and the cities keep the exact values.

- To compare two source models: put both on one frame and swap one ingredient at a time from both ends; with five binary ingredients all 32 combinations are one job, and the Shapley shares show the interactions (here under 2 %).
- A waiter `pgrep -f <script>` matches its own command line and never ends; wait on the process id.
- Two magnitude sets that agree on the large events can still give different large-event rates: the conversions at the fit floor set b, and b carries the change to Mw 8–9. Compare b over several floors: a set whose b drifts with the floor is not homogeneous there.
- A comparison table that keys on one GMM set must filter the old table by that set: with three sets in the old run, `compare` mixed them and showed changes in families that had not changed. Check a rerun with unchanged families first: they must come out at 0 %.
- A refit on a changed catalogue re-measures Mc(t); to isolate the catalogue, hold the completeness tables (here the re-measured tables doubled the magnitude effect).

### Left to do
State saved 5 Dec (Pablo: "guarda el estado"). haz-07 and the six trial rows are done and pulled; nothing of HAZ runs anywhere. Waiting (Pablo, 5 Dec: "Esperemos un poco, que vendrá una actualización de tornados y hazard final dentro de pronto"): haz-08 starts when the new brief comes, on rs1, rs28 and rs80.
1. haz-08 at the 25 sites of haz-07 once the new sources arrive: IS (the smoother in-slab pattern and the joint shallow + intermediate smoothing), IF (seg3), and, if Pablo takes them, CAT (1647 at Santiago, then STATS and IS) and GMM (Montalva in-slab weight; Contreras & Boroschek in the `csn` set). The current pattern and seg3 fit become tornado rows. Then `trials/tornado_rows/ingredients.py` again, to see how much of Fray Jorge coast's 1.60 g is left against the CSN's 0.85 g.
2. The grid (haz-05) again with the official model, after haz-08; the other maps (2475 yr, percentiles, family shares, spectral periods) when asked.
3. Papers (Pablo, 5 Dec: "Sí, descarga los papers pendientes"): `refs/udias_2012.pdf` (BSSA 102, 1639–1653, from Madariaga's page), `refs/pardo_2002.pdf` (Tectonophysics 345, 199–210, from csn.uchile.cl), `refs/seno_yoshida_2004.pdf` (PEPI 141, 183–206, from INGEMMET's library); first pages checked, none read yet. Contreras & Boroschek 2015 was already in `refs/` (GMM_02). Lomnitz 1983 (BSSA 73, 885–886) placed by Pablo in `refs/lomnitz_1983.pdf` (2 pages, first page checked, not read).
4. Offered, not asked: FIG relabels "Chillán 1953" in figure 27 (the 1939 event is a different one).
5. A colour scale for the co-authors: Pablo prefers magma (dark low), one collaborator magma reversed; the maps follow Pablo.

Machines, 5 Dec 23:20 (`python -m psha9.hazard.remote check --host <h>`), ready for the next run:
- VPN: connected from pansito (`gfzvpn status`, 10.17.200.18).
- rs1: OpenQuake 3.26.2, no job executing, 64 of 128 threads for OpenQuake; load 30 from 8 `vega` processes of the user pciturri running for a day (not HAZ's), so about 100 threads free; 972 GB memory available; /home 1.6 TB free (83 % used); HAZ holds 5.7 GB in `~/oqdata/psha9` and 1.6 GB in `~/psha_chile9`.
- rs80: OpenQuake 3.26.2 (`psha9_lock`), idle (load 0.3), 12 cores for OpenQuake, 115 GB memory available, /home 2.3 TB free; `~/psha_chile9` still empty, the first push copies what a job needs.
- rs28: for haz-08 too (Pablo, 5 Dec: "usa rs28 también para haz-08"; before, 4 Dec: "Don't use RS28"). At 23:27 it was free: load 0.1, nobody logged in, no other user's processes, 741 GB memory available, /home 6.2 TB free; ours 6.3 GB in `~/oqdata` and 1.1 GB in `~/psha_chile9`.


## Brief HAZ_03 (6 Dec): `haz-08`, the tornado and the trees of the decided model, 25 sites

**Start after IF_13, IS_06 and CR_04 are reported** (`if-07`, `is-06`, `cr-22`).

**Read first:** `orchestration/DECISIONS.md` (first block; D-LT-09, D-GMM-01, D-GMM-03, D-HAZ-*); GMM.md Addendum 4 (your three requests); your Left to do of 5 Dec.

**Tasks.**
1. Settings: `gmm.model: proposed`; the union of the trees covers `proposed`, `csn_exact`, `gem`, the old `fit`, and the CSN subduction models with NGA-West2 crustal; Contreras & Boroschek jobs through `python -m psha9.gmm.oqrun` on every machine (push `src/psha9/gmm/`); `post.pick` with the set weights (`gmm.sets.weights`).
2. Rows (D-LT-09), PGA 475 yr at the 25 sites of `haz-07`, from Mw 5.5: every interface row of `if-07`; every in-slab row of `is-06` (with `from50`, `nll`, the ± 20 km band); crustal rows only if CR_04 says the fits moved, else the `haz-02` / `haz-03` rows reused and named as such; the ground-motion rows: the sets above against `proposed`, and each model of `proposed` alone.
3. Trees: the three family trees with `proposed` and the union, Mw ≥ 5.0, PGA, SA 0.2, SA 1.0, 475 and 2475 yr.
4. The table and figure of the tornado as in `haz-07`; the CSN comparison read twice (exact, and with NGA-West2 crustal; D-GMM-03 flag on southern values); Fray Jorge coast's ingredients again (`trials/tornado_rows/ingredients.py`) against the CSN's 0.85 g.
5. Machines rs1, rs28, rs80 (D-HAZ-08; check rs28 is free before each job). The grid comes after this run, in a separate brief.

**Report:** below this brief. Last chat line: "Report written to `orchestration/HAZ.md`."

## Report HAZ_03 (6 Dec)

### Done
**1. Settings and code** (the three requests of GMM.md Addendum 4).
- `config/model.yaml`: `gmm.model: proposed` (D-GMM-01); a new set `csn_nga`, the CSN's interface and in-slab models with their Table 27 weights (bravo_2026 p. 105) and our four NGA-West2 crustal models (the model's), for the ground-motion row of D-LT-09 and the second reading of the CSN comparison (D-GMM-03).
- `config/hazard.yaml`: `haz-08` on `if-07`, `is-06`, `cr-22`; `gmm_union: [proposed, csn_exact, csn_nga, gem, fit]` (every model once: interface 10, in-slab 8, crustal 7); `gmm_rows: [csn_nga, gem, fit]` (new key; the dropped sets fit65, 1r and csn no longer make rows); rows `{interface: all, inslab: all, crustal: [reference, cat_nll, cat_band20]}`; `reuse: {crustal: [haz-02, haz-03]}` (new key); `compare: {run: haz-07, gmm: fit}`.
- `src/psha9/hazard/remote.py`: a job whose GMM tree holds Contreras & Boroschek runs through `PYTHONPATH=<repo>/src python -m psha9.gmm.oqrun job.ini`; push copies `src/psha9/__init__.py` and `src/psha9/gmm/*.py`; before each job the queue waits while other users load the machine with more than 8 cores (D-HAZ-08).
- `src/psha9/hazard/jobs.py`: imports `psha9.gmm.gsims` (CB15 registered for building and reading); `gmm_rows` reads `gmm_rows`.
- `src/psha9/hazard/post.py`: `pick(r, ids, ws)` takes per-model weights; `gset` reads a set with its own weights (`gmm.sets.weights`).
- `src/psha9/hazard/tables.py`: `compare` on the set `compare.gmm`; `tornado` appends the reused levels (column `run`); `csn`, the CSN comparison read twice (`tables/csn.csv`).
- `src/psha9/hazard/figs.py`: labels of the new rows and of CB15.
- Tests: `tests/test_hazard.py` (weighted `pick` against the weighted sum of single models; the label test on `master_own`, since `seg` left the interface rows); 35 pass in `test_hazard`, `test_gmm`, `test_gsims`.

**2. Jobs** (`runs/hazard/haz-08/jobs`, 64): the three trees (4 jobs: the crustal tree in two parts, `jobs.parts`), 32 interface rows (29 of `if-07` with the GMM rows csn_nga, gem, fit), 25 in-slab rows (22 of `is-06` with the three GMM rows), 3 crustal rows. Started 6 Dec 14:49–14:53: rs1 the interface rows (`jobs_rs1.txt`), rs28 the trees, the crustal rows and 18 in-slab rows (`jobs_rs28.txt`), rs80 7 in-slab rows (`jobs_rs80.txt`). rs28 free before the start (load 0.1, no other user's process). The pushes needed two tries: the VPN dropped twice and left an rsync hanging (`push.log`).
- Rescheduled 6 Dec 15:35: rs28 finished its 25 jobs in 24 min (14:52–15:16; in-slab rows about 40 s each), rs1 only 9 of its 32 in 45 min (interface rows about 290 s each beside Pablo's `vega` processes, load 42). The rs1 queue was stopped after `row_if_nb_p05` (calc 180, finished and recorded); the other 23 interface rows went to rs28 (15, `jobs_rs28b.txt`), rs1 (5, `jobs_rs1b.txt`) and rs80 (3, `jobs_rs80b.txt`). rs80's 7 in-slab rows ran 14:52–14:58 (calcs 1–7).
- Ran: the 64 jobs 6 Dec 14:49–16:01 (rs28 calcs 81–113, rs1 172–185, rs80 1–17), pulled (874 MB, `calcs/`), tables and figures made. Two queues were stopped by HAZ to move jobs (rs1 at 15:35 after calc 180; rs28 at 14:44 rs28 time during calc 108, which finished and was recorded from its log, `queue_rs28.log`). No job failed.

**3. The trees, set `proposed`** (`tables/hazard.csv`; PGA 475 yr, mean of the three families, g; 5–95 % across the tree; shares of the three families at that motion, `tables/shares.csv`):

| site | total | 5–95 % | interface | in-slab | crustal | shares if / is / cr (%) |
|---|---|---|---|---|---|---|
| Arica | 0.69 | 0.59–0.80 | 0.40 | 0.57 | 0.12 | 35 / 64 / 1 |
| Calama | 0.94 | 0.80–1.11 | 0.24 | 0.92 | 0.06 | 5 / 95 / 0 |
| Mejillones | 1.21 | 1.00–1.40 | 1.03 | 0.66 | 0.30 | 72 / 26 / 2 |
| Antofagasta | 1.08 | 0.89–1.26 | 0.94 | 0.54 | 0.23 | 77 / 22 / 1 |
| Huasco coast | **1.54** | 1.19–1.87 | 1.24 | 0.98 | 0.19 | 64 / 36 / 0 |
| La Serena | 1.27 | 0.91–1.64 | 0.78 | 1.03 | 0.17 | 37 / 63 / 0 |
| Fray Jorge coast | 1.46 | 1.14–1.75 | 1.15 | 0.96 | 0.14 | 62 / 38 / 0 |
| Ovalle | 0.99 | 0.74–1.25 | 0.68 | 0.74 | 0.14 | 48 / 52 / 0 |
| Valparaíso | 1.16 | 0.96–1.36 | 0.92 | 0.72 | 0.29 | 63 / 34 / 3 |
| Santiago centro | 0.67 | 0.53–0.84 | 0.37 | 0.56 | 0.13 | 33 / 66 / 1 |
| Concepción | 0.92 | 0.77–1.07 | 0.87 | 0.30 | 0.19 | 90 / 9 / 1 |
| Valdivia | 0.64 | 0.53–0.74 | 0.61 | 0.19 | 0.11 | 91 / 8 / 1 |
| Puerto Aysén | 0.37 | 0.32–0.42 | 0.09 | 0.02 | 0.36 | 6 / 1 / 94 |
| Punta Arenas | 0.05 | 0.04–0.05 | 0.01 | – | 0.05 | 3 / 0 / 97 |

- The highest of the 25 sites is Huasco coast, 1.54 g (Fray Jorge coast 1.46 g). At 2475 yr PGA reaches 2.94 g (Huasco coast); SA(0.2) at 475 yr 3.82 g there.
- **SA(0.2) at 2475 yr is above the top level (6 g) at Mejillones, Huasco coast, Fray Jorge coast and Fray Jorge 24 km E**: the mean is not read there (NaN in `hazard.csv`); the 5th percentile is 4.3–5.2 g. The spectral ratio is ordinary (SA(0.2) / PGA 2.3–2.5 at 475 yr); it follows from PGA near 2.9 g. PGA and SA(1.0) close within the levels everywhere.
- **Against `haz-07` on the set both ran (fit; `tables/compare.csv`): the sources alone.** Total −6.4 to +9.0 % (median +0.1 %). Interface: Arica to Chañaral +8 to +13 % (Mejillones +12.9, Antofagasta +11.9, Calama +11.2; Iquique +2.9), Fray Jorge coast to Talca (30.6–35.4° S) −5 to −13 % (Fray Jorge coast −13.4, Fray Jorge 24 km E −11.8, Ovalle −9.9, Talca −9.3; La Serena +0.7, Huasco coast −1.5), Pucón to Hornopirén +5 to +10 %: the full margin alone replaces the segment half of the haz-07 tree (D-IF-03); Punta Arenas −37 % on 0.01 g (the Antarctic plane, D-IF-10). In-slab −4.4 to +5.1 % (the kernel of D-IS-01 and 1647 at Santiago, D-CAT-27). Crustal within −0.9 to +2.2 %.
- **Against the `proposed` readout of haz-07** (GMM_02 Addendum 2): Fray Jorge coast 1.49 → 1.46, Huasco coast 1.51 → 1.54, La Serena 1.22 → 1.27, Calama 0.92 → 0.94, Arica 0.67 → 0.69, Santiago centro 0.67 → 0.67, Concepción 0.90 → 0.92 g.

**4. The tornado** (`tables/tornado.csv`, 51 levels, PGA, SA(0.2), SA(1.0), 475 and 2475 yr; figures `figs/tornado/`, `figs/tornado_full/`, `figs/tornado_matrix.png`; PGA 475 yr, change of the total of the three families against each row's base):
- **Ground motion, the sets against `proposed`:**

  | set | Arica | Calama | Mejillones | Huasco coast | La Serena | Fray Jorge coast | Valparaíso | Santiago centro | Concepción | Valdivia |
  |---|---|---|---|---|---|---|---|---|---|---|
  | CSN subduction models, interface | −5 | −1 | −13 | −12 | −8 | −11 | −12 | −5 | −15 | −12 |
  | CSN subduction models, in-slab | −21 | −35 | +5 | +4 | −4 | +13 | +6 | −18 | +3 | +1 |
  | GEM, interface | −2 | 0 | −14 | −14 | −5 | −13 | −11 | −1 | −16 | −11 |
  | GEM, in-slab | −23 | −39 | +2 | 0 | −9 | +10 | +3 | −22 | +1 | 0 |
  | old fit, interface | −3 | −1 | −2 | −2 | −3 | −2 | −3 | −5 | −2 | −2 |
  | old fit, in-slab | −21 | −34 | −2 | −4 | −13 | +3 | −2 | −21 | −1 | −1 |

  Crustal: the CSN's subduction set and the old fit carry NGA-West2 crustal, the model's, so no row; GEM crustal from `haz-02` (+0.1 to +0.9 %, Puerto Aysén −4 %).
- **Each model alone** (the largest): in-slab Youngs 1997 −49 % at Calama, −31 % Santiago centro and La Serena; Montalva 2017 +39 % at Fray Jorge coast, +21 % Valparaíso, +20 % Huasco coast, −37 % Calama; interface Contreras & Boroschek −24 to −36 % on the coast (Concepción −36, Mejillones −32), Youngs 1997 and Idini 2017 −22 to −33 %. Inside `proposed`: in-slab Zhao 2016 alone −22 % and Parker 2020 alone +18 % at La Serena; interface models alone within ±8 %.
- **Source rows** (largest | change |): interface `master_own` (the six master units, own fits) −23 % Mejillones, −13 to −14 % Concepción and Valdivia, −8 % Fray Jorge coast, +4 % Valparaíso; interface rate convention `decl_gruenthal` +10 to +23 % (Concepción, Valdivia +23), `decl_uhrhammer` −3 to −15 %; interface (a, b) uncertainty NB 95th +10 to +17 %; Thingbaijam +11 to +16 %; in-slab `rates_gk_gruenthal` +22 % Calama; in-slab pattern GK–Grünthal −20 % Calama; interface (a, b) 95th / 5th +10 to +17 / −8 to −14 %.
- **`crop_from50`** (the in-slab from 50 km down, D-IS-13): Fray Jorge coast −9.1 %, Huasco coast −8.3 %, Valparaíso −5.8 %, Mejillones −5.7 %, La Serena −5.6 %, Concepción −2.4 %, Calama 0 %. In `haz-07` (is-04, the old kernel, Montalva in the set) the same crop gave −20 % at Fray Jorge coast; the broader kernel (D-IS-01) and Parker 2020 / Zhao 2016 in place of Montalva 2017 halve it.
- **Catalogue rows** (D-LT-09): interface `nll` ≤ 0.1 %, `band20` −0.8 to −1.9 % (a bound), `mags` ≤ 0.5 %; in-slab `cat_nll` −1.3 to +2.1 %, `cat_band20` up to −3.9 % (Valparaíso), −2.7 % Fray Jorge coast; crustal `cat_nll` ≤ 1.4 % (Puerto Aysén), `cat_band20` ≤ 0.2 %. The catalogue variants do not move the hazard.
- **Crustal rows reused** (column `run`): from `haz-02` (cr-20, set fit = NGA-West2) the 14 source levels and GMM-GEM, from `haz-03` (cr-21) the single faults at a coupling; 21 sites, none at the four sites added in `haz-07`. At Puerto Aysén: single-fault linkage +51 %, CSN fault database +40 %, single faults at SHERIFS' coupling +23 %, no faults −16 %, single-fault Mmax pad +0.4 −17 %; at Hornopirén single-fault linkage +46 %, no faults −38 %; at Pucón +38 % and −27 %; north of 39° S every crustal row ≤ 4.6 %.

**5. The CSN comparison, read twice** (`tables/csn.csv`; their published total, Vs30 900, at the nearest point of their grid, 0.3–3.2 km; PGA 475 yr, ours / theirs):

| site | CSN (g) | proposed | CSN GMMs exact (Arteta crustal) | CSN subduction GMMs, NGA-West2 crustal |
|---|---|---|---|---|
| Arica | 0.41 | 1.68 | 1.25 | 1.26 |
| Calama | 0.38 | 2.46 | 1.59 | 1.59 |
| Mejillones | 0.63 | 1.92 | 1.76 | 1.77 |
| Huasco coast | 0.90 | 1.72 | 1.61 | 1.62 |
| La Serena | 0.61 | 2.07 | 1.82 | 1.82 |
| Fray Jorge coast | 0.85 | 1.72 | 1.81 | 1.81 |
| Valparaíso | 0.69 | 1.68 | 1.58 | 1.60 |
| Santiago centro | 0.37 | 1.82 | 1.41 | 1.41 |
| Talca | 0.40 | 1.63 | 1.60 † | 1.31 |
| Concepción | 0.57 | 1.61 | 1.68 † | 1.40 |
| Valdivia | 0.48 | 1.32 | 1.74 † | 1.16 |
| Puerto Montt | 0.35 | 1.28 | 1.70 † | 1.17 |
| Punta Arenas | 0.06 | 0.86 | 11.0 † | 0.88 |

† Arteta et al. (2023) out of range for long ruptures (D-GMM-03): it raises the total by more than 5 % against NGA-West2 at Talca and every site south of it (+9 % Puerto Aysén to +1144 % Punta Arenas).
- North of 34° S the two readings agree (Arteta within ±4 %): with the CSN's ground-motion models our sources give 1.25–1.82 × their published total at PGA 475 yr, 1.2–1.6 × at SA(1.0). The difference is in the sources and the site: Contreras & Boroschek at our Vs30 800 is soil by its own rule (× 1.6–2.2 against their 900, D-GMM-03), with weight 0.2 interface and 0.34 in-slab; not separated here.
- At 2475 yr their PGA is at the top of their levels (1.40 g) at Huasco coast and Fray Jorge coast, so the ratios there (2.10, 1.98 with `proposed`) overstate the difference.

**6. The ingredients at the coast** (trial, not used: `trials/tornado_rows/ingredients.py`, `ingredients_haz-08.csv`, `ingredients_haz-08.png`; the haz-07 version kept as `ingredients_haz07.py`). Each a change of one family's rates on the trees: in-slab from 50 km (`row_is_crop_from50` / `row_is_reference`), the CSN magnitudes (haz-07's trial row on the if-06 margin), the CSN's subduction GMMs with NGA-West2 crustal (`csn_nga`); PGA 475 yr, total:

| site | model | + in-slab from 50 km | + CSN magnitudes | + CSN subduction GMMs | CSN published | last / CSN |
|---|---|---|---|---|---|---|
| Fray Jorge coast | 1.46 | 1.33 | 1.24 | 1.28 | 0.85 | 1.51 |
| Huasco coast | 1.54 | 1.42 | 1.32 | 1.24 | 0.90 | 1.38 |
| Mejillones | 1.21 | 1.14 | 1.06 | 0.97 | 0.63 | 1.54 |
| La Serena | 1.27 | 1.20 | 1.15 | 1.03 | 0.61 | 1.69 |
| Valparaíso | 1.16 | 1.10 | 1.03 | 0.99 | 0.69 | 1.43 |
| Santiago centro | 0.67 | 0.67 | 0.65 | 0.51 | 0.37 | 1.38 |
| Concepción | 0.92 | 0.90 | 0.82 | 0.72 | 0.57 | 1.26 |

- Alone at Fray Jorge coast: in-slab from 50 km −8.6 %, CSN magnitudes −5.4 %, CSN subduction GMMs +5.6 % (Montalva 2017 at 0.34 in-slab lifts the coast; inland the same set lowers: Santiago −23 %, Calama −35 %).
- All three: 1.46 → 1.28 g at Fray Jorge coast, still 1.5 × the CSN's 0.85 g; north of 34° S 1.2–1.7 ×. The levers left are the site (Vs30 800 against 900, and CB15 as soil at 800) and the source rates; the in-slab crop and the magnitudes, alone −17 % and −1 % at Fray Jorge coast in haz-07, are now −9 % and −5 % (the magnitudes now act on the whole interface tree, not on its margin half).

**7. Truncation** (Pablo, 6 Dec: "mantén 3σ"; papers placed by Pablo, read for this point only): bommer_abrahamson_2006 p. 1972: truncation is common "often as low as 2 or 3", but residual studies give no basis in strong-motion data for truncating below ε = 3, since some residuals exceed it; truncating above 3 changes little at engineering return periods, perhaps except in very active regions (their Fig. 4, p. 1973). strasser_etal_2009 p. 41: the level is difficult to justify; p. 43: no physical basis yet for a deviation beyond which motions may be dismissed, though a physical limit on absolute amplitudes is likely. psha_chile8 measured 2.5σ at −1 to −5 % and 4σ at 0 to +3 % of PGA 475 yr (`../psha_chile8/hazard/REPORT_S5a.md`). D-GMM-05 unchanged.

### Outputs (run ids, paths)
- `runs/hazard/haz-08/`: `jobs/` (64), `calcs/rs1`, `calcs/rs28`, `calcs/rs80`, `tables/` (`hazard.csv`, `hazard_models.csv`, `shares.csv`, `compare.csv`, `csn.csv`, `tornado.csv`, `single.csv`), `figs/` (`tornado/`, `tornado_full/`, `tornado_matrix.png`, `curves/<set>/`, `shares/`, the level figures), `run.yaml`; job lists `jobs_rs1.txt`, `jobs_rs28.txt`, `jobs_rs80.txt`, `jobs_*b.txt`, `jobs_*c.txt`; logs `push*.log`, `pull_rs80.log`, `tables.log`, `figs.log`; on each machine `queue_<host>.log`.
- Settings: `config/hazard.yaml`, `config/model.yaml` (gmm block).
- Code: `src/psha9/hazard/remote.py`, `jobs.py`, `post.py`, `tables.py`, `figs.py`; `tests/test_hazard.py`.
- Trial, not used: `trials/tornado_rows/ingredients.py` (haz-08), `ingredients_haz07.py` (the record of haz-07), `ingredients_haz-08.csv`, `ingredients_haz-08.png`, `ingredients_haz-08.log`.

### Figures to look at (paths, and what to compare with)
- `runs/hazard/haz-08/figs/tornado/Fray_Jorge_coast.png`, `Huasco_coast.png`, `Calama.png`, `Concepción.png`: the GMM levels lead; `crop_from50` at −9 % (haz-07 had no tornado figures; compare with `tables/tornado.csv` of haz-07).
- `runs/hazard/haz-08/figs/tornado_matrix.png`: sites by levels.
- `runs/hazard/haz-08/figs/curves/proposed/` against `curves/csn_nga/` and `curves/csn_exact/`: the three readings; Arteta's southern curves under the D-GMM-03 flag.
- `runs/hazard/haz-08/figs/shares/contribution_proposed.png` against haz-07's `contribution_fit.png`.
- `trials/tornado_rows/ingredients_haz-08.png` against `ingredients.png` (haz-07).

### Decisions with Pablo (in his words)
- 6 Dec, on the ground-motion truncation: "ok, mantén 3σ y sigue con el tornado. Pondré las referencias para saber porqué" (D-GMM-05 kept; the two papers are in `refs/`, section 7).
- 5 Dec, carried by D-HAZ-08: "usa rs28 también para haz-08".

### Defaults taken
- `gmm_rows` (new key in `hazard.yaml`) lists the GMM rows; before, every set of `model.yaml` made one.
- `reuse` (new key) brings the crustal levels this run does not hold from `haz-02`, then `haz-03`; GMM levels only for the sets that are rows here (GEM); haz-02's GMM-FIT, GMM-CSN (Arteta) and GMM-ARTETA left out (the four NGA-West2 alone come from this run's reference).
- The CSN comparison flags a value when Arteta moves the total by more than 5 % against NGA-West2 (the "noticeable" threshold of CLAUDE.md).
- The queue waits before each job while other users load the machine with more than 8 cores (D-HAZ-08's check made per job).
- Jobs moved between machines twice to finish sooner; calc 108's `calc.txt` written by HAZ from its log (the job finished after its queue was stopped).
- `compare` against haz-07 on the set `fit`, the one both runs hold, so it shows the sources alone.
- The label test now reads `master_own` (`seg` left the interface rows with if-07).
- `figs.level` takes the sites a row has (the reused crustal rows lack the four haz-07 sites).
- Ingredients: the CSN magnitudes from haz-07's trial row on the if-06 margin (if-07 matches it within 1–2 % at Mw ≥ 8, Report IF_13); a ratio on all the row's models when it shares none with the set (from50 under the CSN's in-slab set).
- SA(0.2) at 2475 yr left unread above 6 g at four coastal sites; not rerun.
- `runs/hazard/haz-08/run.yaml` was written at the push (14:29) and holds the settings then, without `reuse` (added afterwards for the tables); the key is in `config/hazard.yaml`.

### Questions for Pablo
- None. (For the grid brief, housekeeping: raise `levels.max` from 6 to 10 g if SA(0.2) is mapped at 2475 yr; PGA tops at 2.94 g.)

### Requests for other sessions
- **Orchestrator:** D-HAZ: `haz-08` (6 Dec), the decided model at 25 sites (numbers in sections 3–6); D-GMM-05 kept (Pablo, 6 Dec: "mantén 3σ"); STATUS: the grid brief next (`levels.max` 10 g if SA is mapped).
- **FIG:** the tornado for the paper from `runs/hazard/haz-08/tables/tornado.csv` (the agreed style, `tornado-figure-style`); the CSN comparison figure twice from `tables/csn.csv` (exact with the D-GMM-03 flag on †, and with NGA-West2 crustal).
- **Docs:** add `bommer_abrahamson_2006` (BSSA 96(6), 1967–1977, doi:10.1785/0120060043; read pp. 1972–1973) and `strasser_etal_2009` (SRL 80(1), 40–56, doi:10.1785/gssrl.80.1.40; read pp. 41, 43) to `docs/REFERENCES.md`; and from 5 Dec `udias_2012`, `pardo_2002`, `seno_yoshida_2004`, `lomnitz_1983`.
- **GMM (if Pablo wants it):** Contreras & Boroschek as soil at our Vs30 800 is the one piece of the CSN comparison not separated; a reading of `csn_nga` with CB15 on its rock class would give the site share of the remaining 1.3–1.8 ×.

### Learnings (proposed lines)
- At 25 sites a job's start-up outweighs its cores: interface rows took 2 min on rs80 (12 cores), 3.5 min on rs28 (96) and 5 min on rs1 beside other load. Spread row jobs by count over machines.
- Killing a HAZ queue (`pkill -f '[b]ash queue.sh'`) leaves the running OpenQuake job alive; write its `calc.txt` from the log before pulling.
- A VPN drop hangs rsync without an error; `RSYNC_RSH="ssh -o ServerAliveInterval=15 -o ServerAliveCountMax=4"` makes it fail within a minute so a retry works.
- A set with its own weights read out of a union job needs those weights in `post.pick`; equal shares would give `csn_exact` a different in-slab mean.
- A config key added to `hazard.yaml` must sit at the top level or inside its block: a top-level key between two keys of `jobs:` breaks the YAML.

### Left to do
- Nothing of this brief. The grid of the decided model comes in a separate brief.
- Not run: SA(0.2) at 2475 yr above 6 g at four sites; the CB15 site share of the CSN comparison (request above).
- Nothing committed (Pablo commits).

## Addendum HAZ_03 (6 Dec, evening): `haz-09`, the decided model on the grid

### Done
- Pablo, 6 Dec: "just 1. Should we run it full, with some SAs? We have until tomorrow morning. Would prefer to use one machine to avoid confusion"; then "Proposed + CSN, start".
- `config/hazard.yaml`: `run: haz-09`, `sites: grid` (the 0.05° grid, 12 chunks of 2904 sites), `levels.max` 10 g (was 6), `gmm_union: [proposed, csn_exact, csn_nga]`, `jobs.rows: {}` (trees only), `host: rs28`. Sources as haz-08 (if-07, is-06, cr-22); full settings (Mmin 5.0, 0.1 bins, as haz-05); PGA, SA(0.2), SA(1.0); 475 and 2475 yr; 3σ; Vs30 800.
- 48 jobs (12 chunks × interface, in-slab, crustal parts A and B): interface 8 paths × 7 models, in-slab 3 × 5, crustal 12 × 5; CB15 in the 24 subduction jobs (through `psha9.gmm.oqrun`).
- rs28 checked free (load 0.08, no other user), pushed, queue started 18:12 on rs28 alone.
- Estimate from haz-05's run times on rs28: about 8 h (±50 %; the two extra IMTs counted as doubling the PGA time), so done between about 01:00 and 04:00.

### Outputs (run ids, paths)
- `runs/hazard/haz-09/jobs/` (48 jobs), `push_rs28.log`; queue log `psha_chile9/runs/hazard/haz-09/queue_rs28.log` on rs28 (`python -m psha9.hazard.remote status --host rs28`).

### Defaults taken
- GEM and the old fit left off the grid: comparisons only, already at the 25 sites in haz-08.
- `levels.max` 10 g (asked in Report HAZ_03 as housekeeping).
- One machine, rs28 (the fastest free one).

### Left to do (morning)
- On rs80 already (6 Dec, 21:20; Pablo works from rs80 on 7 Dec): `src/`, `config/` (run haz-09), `tests/`, `pyproject.toml`, the grid file, `runs/data/data-09`, `runs/hazard/haz-08` (tables and datastores; loads with `PYTHONPATH=src` in `psha9_lock`) and the source manifests of if-07, is-06, cr-22. Not there: `orchestration/`, `docs/`.
- haz-09 finished on rs28, 7 Dec 02:41 (8.5 h; interface 4.3 h, in-slab 2.9 h, crustal 1.0 h): 48 jobs, calcs 114–161, none failed; `tree_is_c12` zero hazard (no in-slab source within 500 km of the southern chunk); datastores about 7.8 GB in `~/oqdata/psha9` on rs28.
- 7 Dec 13:43–14:40: pulled from rs28 straight to rs80 (`remote pull --host rs28` run on rs80; log `runs/hazard/haz-09/pull_rs80.log` there): 48 build.json with their datastore, 47 datastores (7.3 GB) in `~/psha_chile9/runs/hazard/haz-09/calcs/rs28/`; not on this laptop.
- `grid.py` extended to the three IMTs (one row per site and IMT, column `imt`; Monte Carlo per IMT, memory per block as before; noise and check per IMT; check against haz-08 on the sets both runs hold; maps per set and IMT, colours on the 1-2-5 values around the lowest and highest mean of the IMT over the sets; `lin` on the model's PGA). Pushed to rs80.
- 7 Dec 14:41: `python -m psha9.hazard.grid table noise check maps` started on rs80 under nohup (6 workers, `PYTHONPATH=src`, env `psha9_lock`); log `~/psha_chile9/runs/hazard/haz-09/grid.log` on rs80. Outputs there: `tables/grid_<set>.csv`, `grid_noise.csv`, `grid_check.csv`, `figs/grid/<set>_<imt>_475.png/.pdf`. Ends with "wrote …/figs/grid".
- 15:27: table, noise and check done; the maps stopped on the missing basemap rasters on rs80 (`data/raw/basemaps/basemap_chile_2026-11-21/basemap_color*.tif`, `data/raw/outlines/` pushed, copies of the raw files, not edited); maps rerun alone (`grid_maps.log`), 9 maps written. Tables, figures and logs copied back to `runs/hazard/haz-09/` here (tables 62 MB, figs 86 MB); datastores stay on rs80.

### Result haz-09
- Monte Carlo noise (two seeds, 500 sites of chunk 5, 10 000 draws): at most 3.7 % (csn_exact SA(1.0) 475 yr q16), 95th percentile over the sites at most 3.1 %; most below 2 % (`tables/grid_noise.csv`).
- Check against haz-08 at the grid point nearest each of the 25 sites (0.4–3.0 km away): the mean within −6.1 to +6.3 % over the three sets, IMTs and both return periods, median −0.4 to +0.1 %; the quantiles within −11.1 to +9.4 % (Monte Carlo noise on top). The largest at Puerto Montt (1.5 km) and Pucón (2.1 km), beside crustal faults where the hazard changes over a few km. 84 check rows without a value: haz-08's SA(0.2) at 2475 yr above its 6 g top; the grid holds them (up to 9.9 g) (`tables/grid_check.csv`).
- Maxima of the model (set proposed), mean, Huasco coast (71.54° W, 28.93° S): PGA 1.55 / 2.95 g, SA(0.2) 3.83 / 7.72 g, SA(1.0) 0.63 / 1.30 g at 475 / 2475 yr. q95 at 2475 yr: PGA 3.52 g, SA(0.2) 9.89 g.
- csn_exact: its SA(0.2) maximum at 2475 yr is 7.6 g at 73.94° W, 38.33° S (Arauco), where Arteta 2023 gives crustal 5.5 g against 1.05 g with NGA-West2 (the D-GMM-03 flag); there 11 grid points have q95 at 2475 yr above 10 g (empty).
- Empty family columns in the tables: a family below 0.001 g at the return period (interface at the far south-east, in-slab south of about 49° S); the totals there are filled.

### Figures to look at
- `runs/hazard/haz-09/figs/grid/<set>_<PGA|SA02|SA10>_475.png` (proposed, csn_exact, csn_nga): against haz-05's `fit_475.png`; csn_exact against csn_nga for the Arteta flag in the south.

### Defaults taken (addendum)
- grid.py tables in long form (column `imt`); haz-05's tables keep their PGA-only form, and `compare/csn.py` still reads haz-05.
- Map colours on the 1-2-5 values around the lowest and highest mean per IMT over the sets (PGA 0.01–2 g, SA(0.2) 0.02–5 g, SA(1.0) 0.01–1 g), one rule in place of the fixed 0.02–2 g.
- `grid.py` reads PGA only and checks against the cities of haz-03: extend it to the three IMTs and point the check at haz-08, then the quantile tables, the checks against the 25 sites, and the maps per set.
- Nothing committed (Pablo commits).

### 7 Dec: classed maps and the Nov 2025 model (trial, not used)
- `grid.py classes`: the haz-09 maps in 12 colour classes of about equal grid area (turbo), `figs/grid/*_475_classes.png`; the top PGA class lumps 0.87–1.6 g along the northern coast. Changed here only, not on rs80.
- Pablo: "I need to have a gridded data of this model" (the Nov 2025 maps `results/figures/fig3_results/hazardmap_faults`, `_nofaults`, `_absdiff`). Source: psha_chile2 `model_faults` = `~/oqdata/old_runs/calc_64.hdf5`, `model_nofaults` = `calc_1633.hdf5` (PGA only, Vs30 380, 24 realizations); each reproduces its map GeoJSON within 4e-7.
- `trials/nov2025_model/`: `export.py` writes `grid_with_faults.csv`, `grid_without_faults.csv` (`grid_center_lon, grid_center_lat, pga_10%-50yr, pga_2%-50yr`, 34 841 points) and `curve_<town>.csv` (`PGA, poe_with, poe_without`, mean annual PoE) at Pucón, Hornopirén, Puerto Aysén (nearest grid point, 2.0–2.7 km); `figs.py` draws the maps (as the haz-09 maps, on `basemap_color_trench.tif`) and the curves in `figs/`.
- Defaults taken: exact 10 % and 2 % in 50 yr (annual 0.002105, 0.000404); the Nov 2025 maps used 0.002103 and 0.0004, so the grid sits 0.04 % (median) / ≤ 1 % and 0.3 % / ≤ 2.4 % below them. Colours linear 0–1.1 g (10 %), 0–2 g (2 %), difference 0–0.5 g (turbo), as the Nov 2025 maps. The export was first written in psha_chile2 and moved here (older folders stay unchanged).
- Pablo: "now do the same, but with the latest model. Wanna compare". `trials/nov2025_model/latest.py`: `latest_grid_with_faults.csv` (haz-09, GMM set of the model, PGA of the mean curve; the same 34 841 points) and `latest_curve_<town>.csv` (town centres, Vs30 800): with faults the three haz-08 trees; without faults the crustal tree times the rate ratio of the cr-22 tornado row `no_faults` to its reference, both run here at the three towns with haz-08's settings (local calcs 771, 772; the reference matches haz-08's within 0.1 %). `figs.py compare`: `figs/latest_pga_10pc50`, `latest_pga_2pc50` (Nov 2025 colours), `figs/compare_curves`.
- Result, PGA 10 % in 50 yr with / without faults: Pucón Nov 2025 0.74 / 0.51 g, latest 0.37 / 0.30 g; Hornopirén 0.86 / 0.38, 0.47 / 0.31; Puerto Aysén 0.79 / 0.35, 0.37 / 0.31. Faults add +45 to +126 % in Nov 2025, +19 to +49 % in the latest model. Nov 2025 is at Vs30 380, the latest at 800, so the absolute levels do not compare directly.
- Defaults taken: the Nov 2025 grid is the mean of the branch maps (as its map), the latest the PGA of the mean curve (as haz-09); on Nov 2025 the two readings differ by a median 0.0 % / 0.2 % (max 2.2 % / 3.8 %). No grid without faults for the latest model: it needs the two crustal rows on the grid and the haz-09 curves (on rs80).

### 9 Dec: haz-10, the crustal background without faults on the grid
- Pablo: "the no_faults would mean just run the crustal seismicity without faults and without the cap?", then "yes, 1 is what I meant. COuld you run it and put it next it to the existing files for future analysis?"
- `config/hazard.yaml`: `run: haz-10`, `host: rs80`, no trees, no rows, `checks: {crustal: [no_faults]}`; levels, IMTs and grid as haz-09. One job, `check_cr_no_faults`: `cr_bg_full_nn_taper_nofaults.xml` (cr-22; the full regional fit, no faults, no cut at Mw 6; N(≥5) 7.11/yr), GMM set of the model (4 realizations), the whole grid (34 841 sites), PGA, SA(0.2), SA(1.0).
- VPN: two `gfzvpn up` gave no login link ("SAML login was cancelled"); Pablo connected it himself.
- 9 Dec 17:22: pushed and started on rs80 (`remote run --host rs80`); log `~/psha_chile9/runs/hazard/haz-10/queue_rs80.log` there, next to haz-09 (`runs/hazard/haz-09/calcs/rs28/`).
- 9 Dec 18:43: done on rs80, calc 18, 4816 s; datastore (200 MB) copied beside haz-09 on rs80, `~/psha_chile9/runs/hazard/haz-10/calcs/rs80/calc_18.hdf5` (Pablo: "Yes, pull it"), build.json here and there; reads back with post.load (34 841 sites, 4 realizations, 3 IMTs; realization mean against OpenQuake's 1e-7). Not on this laptop.
- Use: IF + IS + CR seismicity on the grid = haz-09's interface and in-slab trees plus this job, summed in rate space (`combine.rate`). Not done now (Pablo: "not now").
- Defaults taken: the GMM set of the model only, not the three sets of haz-09 (the union would add Arteta 2023 for csn_exact); the whole grid in one job through `checks` (no chunks); the tornado reference row not run (haz-09's crustal tree is the with-faults counterpart).


## Brief HAZ_04 (9 Dec, evening): disaggregation of the decided model, results by tomorrow morning

**Why (Pablo, 9 Dec):** Huasco coast and Fray Jorge coast are too high to be believed as they stand (PGA 475 yr 1.54 and 1.46 g; the CSN 0.90 and 0.85). Before reproducing the CSN model factor by factor, we need the magnitude–distance–epsilon mix behind the values. "Let's disaggregate as much as we can, sites and tornado rows, considering that I want the results by tomorrow morning."

**Run:** `haz-11`, on `if-07`, `is-06`, `cr-22`, set `proposed`, the 25 sites of `haz-08`. Machines rs1, rs28, rs80 (D-HAZ-08; check rs28 is free before each job). Nothing else changes.

**Method.**
- The three families add only if they are disaggregated at the same ground motion. Disaggregate each family's tree at the total model's mean ground motion of that site, IMT and return period, read from `runs/hazard/haz-08/tables/hazard.csv` (`iml_disagg`, one job per site if OpenQuake takes one level per job), so that the family contributions sum to the total exceedance rate. State how OpenQuake combines the realizations of a tree (mean over the realizations with their weights) and use that.
- Bins: magnitude 0.25, distance 10 km (to 300 km), epsilon 0.5 (−3 to 3), and the tectonic region type. Outputs per site: magnitude–distance–epsilon, magnitude, distance, epsilon; the family shares at that ground motion; the modal and mean magnitude, distance and epsilon per family and in total; the share of the exceedance rate with epsilon above 1 and above 2.

**Before starting:** `haz-10` (the no-faults crustal grid) was started on rs80 at 17:22 on 9 Dec; keep one job per machine (D-HAZ-08), so queue behind it there. Where the total ground motion of `haz-08` is not read (SA(0.2) at 2475 yr above 6 g at Mejillones, Huasco coast, Fray Jorge coast and Fray Jorge 24 km E), take it from the nearest grid point of `haz-09` (levels to 10 g) and say so.

**Order of priority** (estimate the run time first, from the haz-08 job times; run in this order and stop what cannot finish by about 08:00; say what was left):
1. PGA 475 yr, the reference trees, at Huasco coast, Fray Jorge coast, Fray Jorge 24 km E, Ovalle, La Serena, Mejillones, Antofagasta, Valparaíso, Calama, Santiago centro, Concepción.
2. The same at the other sites of `haz-08`; PGA 2475 yr at all sites.
3. SA(0.2) and SA(1.0), 475 and 2475 yr, at the sites of step 1.
4. Tornado rows at the sites of step 1, PGA 475 yr, disaggregated the same way at each row's own total: `crop_from50`, the CSN subduction set with NGA-West2 crustal (`csn_nga`, through `psha9.gmm.oqrun`), `master_own`, `cat_band20`, Montalva 2017 in-slab alone, Parker 2020 and Zhao 2016 in-slab alone.

**Report:** one table per step (site × family: share, modal and mean Mw, distance, epsilon, share above epsilon 1 and 2); figures `figs/disagg/<site>_<imt>_<rp>.png` (magnitude–distance bars coloured by epsilon, one panel per family and the total); three lines on what drives Huasco and Fray Jorge. No question for Pablo expected; anything left undone listed. Last chat line: "Report written to `orchestration/HAZ.md`."


## Report HAZ_04 (9–10 Dec): `haz-11`, disaggregation

### Done
- All 585 jobs ran, nothing was cut by the 07:45 stop: rs80 done at 01:24, rs28 at 02:16, rs1 at 03:03 (10 Dec); no job failed. Eight in-slab jobs (Punta Arenas and Puerto Williams, 475 and 2475 yr, with their crustal parts) have no in-slab source within 500 km: zero hazard, no datastore; `collect` now counts such a family as zero instead of dropping the site (fixed 10 Dec, the tables rebuilt).
- Method, as OpenQuake 3.26 does it (read in `calculators/disaggregation.py` and `hazardlib/calc/disagg.py`): with `num_rlzs_disagg = 0` every realization of a job is disaggregated, each bin's probability turned into a rate, and the tree's mean is the weighted sum of the realizations' rates per bin (`disagg_by_magi`: `mean += rates × weight`), stored as 1 − exp(−rate) (`disagg-stats`); read back as −ln(1 − p). A family is its tree job, the crustal tree its two parts (A_t15, A_t15_u3) with their shares (0.5, 0.5); the total is the sum of the three families at the same ground motion.
- Checks (`tables/disagg.csv`): the bins add to the job's mean curve within 0.35 % for the totals and 1.4 % for every family above 1 % share (more only for crustal shares under 1 %, where both numbers are tiny); the model's totals reach the target rate (1/475, 1/2475 in one year) within 1.2 %; the rate beyond 300 km is at most 2 % (Punta Arenas).
- `iml_disagg` takes one level per IMT for all sites of a job, so one job per site, return period and family part: steps 1–3 288 jobs, step 4 297 jobs.
- Code: `jobs.py` `targets`, `disagg_specs` (steps and rows of config `disagg`), `ini(..., iml)` (calculation_mode disaggregation, `iml_disagg`, bins; the classical job.ini text unchanged, checked against haz-08's `tree_is` and `row_if_ref`); `disagg.py` `row_targets`, `load`, `collect`, `table`, `figs`, `gather`; `remote.py` queue: no job starts after the time in `stop_at`.
- Run: test at Huasco coast on rs28 first (interface 278 s, in-slab 379 s, crustal 133 + 124 s; haz-08's job times are classical runs of 25 sites and do not carry over); rs1 about the same, rs80 about three times faster. Started 9 Dec 18:25; at 19:28 the queues were stopped after their running job and the 518 jobs left split again by the measured times, steps 1 to 4 in one queue per machine (`jobs_<host>.txt`, `new_<host>.txt`). A loop on rs80 gathered the finished jobs of the three machines every 20 min.
- Copy to pansito: the tables and figures are here; the job folders and datastores (about 57 GB: `calcs/rs1`, `calcs/rs28` from the haz-11 folder on rs80, rs80's own 245 datastores from `~/oqdata/psha9` there into `calcs/rs80`) were copied over the VPN (about 5.5 MB/s, logs `pull_local.log`, `pull_rs80_own.log`; the VPN dropped once at 18:22 on 10 Dec and the copy resumed at 23:14), done 11 Dec 00:33. All 245 rs80 datastores match rs80's sizes; rs80's 245 jobs now name `../../calcs/rs80/calc_N.hdf5` in build.json (was `/home/pciturri/oqdata/psha9/…`), like the rs1 and rs28 jobs. The disaggregation table rebuilt here from the local copies (171 groups, 684 rows) is byte-identical to rs80's. Collecting on rs80 was not needed: pansito's /data has room; I checked the wrong disk on 9 Dec.

### What drives Huasco coast and Fray Jorge coast (PGA 475 yr, 1.54 and 1.46 g)
1. Both subduction families at short distance: interface 64 % and 62 % at a mean 26 km (the interface lies about 25 km below the coast), mean Mw 8.7, the largest magnitude–distance bin Mw 9.25–9.5 at 20–30 km (the full-margin ruptures); in-slab 36 % and 38 % at a mean 46–47 km, mean Mw 7.2; crustal 0.1 %.
2. High epsilon: 81 % of the exceedance rate comes from ground motions more than 1 σ above the median and 26–27 % from more than 2 σ (mean ε 1.57); at Concepción, by comparison, 69 % and 20 %, at Valdivia 66 % and 20 %.
3. The in-slab ground-motion model moves these sites most (step 4): Montalva 2017 alone 1.87 and 2.07 g (+21 %, +42 %; in-slab 58 % and 73 %, mean Mw 6.2–6.3 at 31–33 km, ε > 2 51–52 %), Parker 2020 alone 1.69 and 1.59 g, Zhao 2016 alone 1.38 and 1.30 g (about −11 % each); the in-slab cut at 50 km 1.42 and 1.33 g; the CSN set (`csn_nga`) 1.45 and 1.54 g, with the in-slab dominant (59 %, 70 %).

### Step 1: PGA 475 yr, key sites (site × family)
| Site | PGA [g] | Family | Share % | Mean Mw | Mean R km | Mean ε | Modal Mw | Modal R km | Modal ε | ε>1 % | ε>2 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Calama | 0.94 | Interface | 5 | 9.13 | 107 | 2.05 | 9.375 | 105 | 2.25 | 100 | 54 |
|  |  | In-slab | 95 | 7.33 | 100 | 1.78 | 7.375 | 85 | 1.75 | 91 | 36 |
|  |  | Crustal | 0 | 5.57 | 7 | 2.46 | 5.875 | 5 | 2.75 | 100 | 88 |
|  |  | Total | 100 | 7.43 | 100 | 1.79 | 7.375 | 85 | 1.75 | 92 | 37 |
| Mejillones | 1.21 | Interface | 72 | 8.64 | 27 | 1.45 | 9.375 | 25 | 1.25 | 74 | 20 |
|  |  | In-slab | 26 | 7.11 | 53 | 1.65 | 7.375 | 35 | 1.75 | 82 | 33 |
|  |  | Crustal | 2 | 6.42 | 6 | 2.27 | 6.375 | 5 | 2.25 | 100 | 75 |
|  |  | Total | 100 | 8.20 | 34 | 1.52 | 9.375 | 25 | 1.25 | 77 | 24 |
| Antofagasta | 1.08 | Interface | 77 | 8.65 | 36 | 1.43 | 9.375 | 35 | 1.25 | 72 | 19 |
|  |  | In-slab | 22 | 7.18 | 65 | 1.64 | 6.875 | 45 | 1.75 | 81 | 33 |
|  |  | Crustal | 1 | 6.31 | 8 | 2.20 | 5.875 | 5 | 2.75 | 99 | 68 |
|  |  | Total | 100 | 8.31 | 43 | 1.48 | 9.375 | 35 | 1.25 | 74 | 23 |
| Huasco coast | 1.54 | Interface | 64 | 8.66 | 26 | 1.50 | 9.375 | 25 | 1.25 | 79 | 21 |
|  |  | In-slab | 36 | 7.18 | 46 | 1.68 | 7.375 | 35 | 1.75 | 84 | 34 |
|  |  | Crustal | 0 | 6.74 | 8 | 2.26 | 6.875 | 5 | 2.25 | 100 | 72 |
|  |  | Total | 100 | 8.13 | 33 | 1.57 | 9.375 | 25 | 1.25 | 81 | 26 |
| La Serena | 1.27 | Interface | 37 | 8.87 | 37 | 1.65 | 9.375 | 35 | 1.25 | 91 | 25 |
|  |  | In-slab | 63 | 7.09 | 56 | 1.64 | 6.875 | 55 | 1.75 | 81 | 32 |
|  |  | Crustal | 0 | 6.35 | 11 | 2.30 | 6.875 | 15 | 2.75 | 100 | 76 |
|  |  | Total | 100 | 7.74 | 49 | 1.64 | 9.375 | 35 | 1.75 | 85 | 30 |
| Ovalle | 0.99 | Interface | 48 | 8.85 | 47 | 1.54 | 9.375 | 45 | 1.25 | 82 | 22 |
|  |  | In-slab | 52 | 7.14 | 68 | 1.61 | 6.875 | 55 | 1.75 | 80 | 32 |
|  |  | Crustal | 0 | 5.54 | 6 | 2.45 | 5.375 | 5 | 2.75 | 100 | 86 |
|  |  | Total | 100 | 7.96 | 58 | 1.58 | 9.375 | 45 | 1.25 | 81 | 27 |
| Fray Jorge coast | 1.46 | Interface | 62 | 8.68 | 26 | 1.50 | 9.375 | 25 | 1.25 | 79 | 21 |
|  |  | In-slab | 38 | 7.16 | 47 | 1.70 | 7.375 | 35 | 1.75 | 84 | 35 |
|  |  | Crustal | 0 | 6.58 | 11 | 2.35 | 6.875 | 15 | 2.75 | 100 | 80 |
|  |  | Total | 100 | 8.10 | 34 | 1.57 | 9.375 | 25 | 1.25 | 81 | 27 |
| Fray Jorge 24 km E | 1.24 | Interface | 54 | 8.77 | 36 | 1.53 | 9.375 | 35 | 1.25 | 81 | 22 |
|  |  | In-slab | 46 | 7.15 | 56 | 1.63 | 6.875 | 45 | 1.75 | 81 | 32 |
|  |  | Crustal | 0 | 5.64 | 7 | 2.58 | 5.875 | 5 | 2.75 | 100 | 99 |
|  |  | Total | 100 | 8.02 | 45 | 1.58 | 9.375 | 35 | 1.25 | 81 | 27 |
| Valparaíso | 1.16 | Interface | 63 | 8.72 | 36 | 1.48 | 9.375 | 35 | 1.25 | 77 | 21 |
|  |  | In-slab | 34 | 7.17 | 57 | 1.66 | 6.875 | 45 | 1.75 | 82 | 34 |
|  |  | Crustal | 3 | 6.50 | 5 | 1.97 | 6.625 | 5 | 1.75 | 100 | 45 |
|  |  | Total | 100 | 8.12 | 42 | 1.56 | 9.375 | 35 | 1.25 | 79 | 26 |
| Santiago centro | 0.67 | Interface | 33 | 8.97 | 78 | 1.57 | 9.375 | 75 | 1.25 | 84 | 23 |
|  |  | In-slab | 66 | 7.13 | 94 | 1.60 | 6.875 | 75 | 1.75 | 80 | 30 |
|  |  | Crustal | 1 | 5.84 | 12 | 2.29 | 5.375 | 15 | 2.25 | 100 | 76 |
|  |  | Total | 100 | 7.73 | 88 | 1.59 | 9.375 | 75 | 1.25 | 81 | 28 |
| Concepción | 0.92 | Interface | 90 | 8.58 | 37 | 1.37 | 9.375 | 35 | 1.25 | 68 | 18 |
|  |  | In-slab | 9 | 7.10 | 60 | 1.62 | 6.875 | 45 | 1.75 | 79 | 33 |
|  |  | Crustal | 1 | 6.14 | 14 | 2.15 | 5.875 | 5 | 2.75 | 95 | 67 |
|  |  | Total | 100 | 8.43 | 39 | 1.40 | 9.375 | 35 | 1.25 | 69 | 20 |

### Step 2: PGA 475 yr at the other sites, PGA 2475 yr at all sites (total; shares by family)
| rp | site | Level [g] | Interface % | In-slab % | Crustal % | Mean Mw | Mean R km | Mean ε | Modal Mw, R km | ε>1 % | ε>2 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 475 yr | Arica | 0.69 | 35 | 64 | 1 | 7.82 | 95 | 1.65 | 9.375, 65 | 84 | 31 |
| 475 yr | Iquique | 0.96 | 49 | 43 | 8 | 7.89 | 60 | 1.64 | 9.375, 45 | 83 | 30 |
| 475 yr | Chañaral | 1.07 | 73 | 27 | 0 | 8.26 | 42 | 1.46 | 9.375, 35 | 74 | 22 |
| 475 yr | Copiapó | 0.76 | 64 | 36 | 0 | 8.23 | 67 | 1.48 | 9.375, 55 | 75 | 23 |
| 475 yr | Los Vilos | 1.20 | 52 | 48 | 0 | 7.97 | 46 | 1.57 | 9.375, 35 | 80 | 26 |
| 475 yr | Santiago Peñalolén | 0.66 | 25 | 67 | 8 | 7.54 | 88 | 1.59 | 9.375, 85 | 81 | 28 |
| 475 yr | Talca | 0.66 | 57 | 42 | 1 | 8.08 | 72 | 1.48 | 9.375, 55 | 74 | 23 |
| 475 yr | Pucón | 0.37 | 36 | 20 | 45 | 7.36 | 71 | 1.44 | 6.375, 5 | 73 | 21 |
| 475 yr | Valdivia | 0.64 | 91 | 8 | 1 | 8.42 | 51 | 1.36 | 8.875, 45 | 66 | 20 |
| 475 yr | Puerto Montt | 0.45 | 82 | 15 | 3 | 8.24 | 72 | 1.34 | 8.375, 65 | 65 | 20 |
| 475 yr | Hornopirén | 0.47 | 26 | 9 | 65 | 7.08 | 41 | 1.30 | 6.375, 5 | 63 | 17 |
| 475 yr | Puerto Aysén | 0.37 | 6 | 1 | 94 | 6.22 | 19 | 1.36 | 6.875, 5 | 67 | 24 |
| 475 yr | Punta Arenas | 0.05 | 3 | 0 | 97 | 6.33 | 76 | 1.27 | 7.625, 95 | 63 | 21 |
| 475 yr | Puerto Williams | 0.10 | 0 | 0 | 100 | 6.80 | 49 | 1.31 | 6.875, 45 | 67 | 15 |
| 2475 yr | Arica | 1.29 | 40 | 60 | 0 | 8.07 | 86 | 1.99 | 9.375, 65 | 96 | 51 |
| 2475 yr | Iquique | 1.79 | 55 | 41 | 4 | 8.20 | 55 | 1.99 | 9.375, 45 | 97 | 50 |
| 2475 yr | Calama | 1.67 | 4 | 96 | 0 | 7.56 | 95 | 2.15 | 7.375, 85 | 100 | 63 |
| 2475 yr | Mejillones | 2.35 | 75 | 25 | 0 | 8.51 | 31 | 1.97 | 9.375, 25 | 98 | 46 |
| 2475 yr | Antofagasta | 2.12 | 79 | 20 | 0 | 8.60 | 40 | 1.95 | 9.375, 35 | 98 | 44 |
| 2475 yr | Chañaral | 2.14 | 73 | 27 | 0 | 8.50 | 40 | 1.94 | 9.375, 35 | 97 | 43 |
| 2475 yr | Copiapó | 1.52 | 67 | 33 | 0 | 8.47 | 63 | 1.93 | 9.375, 55 | 97 | 43 |
| 2475 yr | Huasco coast | 2.94 | 66 | 34 | 0 | 8.40 | 31 | 2.01 | 9.375, 25 | 99 | 49 |
| 2475 yr | La Serena | 2.39 | 34 | 66 | 0 | 7.88 | 47 | 2.01 | 9.375, 35 | 97 | 53 |
| 2475 yr | Ovalle | 1.92 | 48 | 52 | 0 | 8.14 | 54 | 1.97 | 9.375, 45 | 96 | 49 |
| 2475 yr | Fray Jorge coast | 2.78 | 64 | 36 | 0 | 8.38 | 32 | 2.01 | 9.375, 25 | 99 | 49 |
| 2475 yr | Fray Jorge 24 km E | 2.37 | 53 | 47 | 0 | 8.22 | 43 | 1.99 | 9.375, 35 | 97 | 49 |
| 2475 yr | Los Vilos | 2.32 | 50 | 50 | 0 | 8.15 | 43 | 1.98 | 9.375, 35 | 96 | 48 |
| 2475 yr | Valparaíso | 2.23 | 66 | 33 | 1 | 8.41 | 41 | 1.98 | 9.375, 35 | 98 | 47 |
| 2475 yr | Santiago centro | 1.30 | 34 | 66 | 0 | 7.93 | 84 | 1.96 | 9.375, 75 | 96 | 49 |
| 2475 yr | Santiago Peñalolén | 1.25 | 25 | 69 | 6 | 7.74 | 85 | 1.97 | 9.375, 85 | 97 | 49 |
| 2475 yr | Talca | 1.32 | 59 | 41 | 0 | 8.33 | 67 | 1.91 | 9.375, 55 | 97 | 42 |
| 2475 yr | Concepción | 1.88 | 92 | 8 | 0 | 8.75 | 37 | 1.90 | 9.375, 35 | 99 | 40 |
| 2475 yr | Pucón | 0.71 | 42 | 23 | 35 | 7.70 | 78 | 1.91 | 9.375, 115 | 96 | 44 |
| 2475 yr | Valdivia | 1.35 | 93 | 7 | 0 | 8.76 | 48 | 1.83 | 9.375, 45 | 97 | 36 |
| 2475 yr | Puerto Montt | 0.96 | 85 | 14 | 1 | 8.62 | 69 | 1.76 | 9.375, 65 | 92 | 33 |
| 2475 yr | Hornopirén | 0.91 | 27 | 11 | 63 | 7.25 | 42 | 1.88 | 6.375, 5 | 98 | 38 |
| 2475 yr | Puerto Aysén | 0.71 | 5 | 1 | 94 | 6.45 | 16 | 1.67 | 6.875, 5 | 84 | 33 |
| 2475 yr | Punta Arenas | 0.10 | 2 | 0 | 98 | 6.01 | 46 | 1.36 | 5.125, 15 | 67 | 25 |
| 2475 yr | Puerto Williams | 0.18 | 0 | 0 | 100 | 6.97 | 46 | 1.88 | 7.375, 45 | 96 | 41 |

### Step 3: SA(0.2) and SA(1.0), 475 and 2475 yr, key sites
| imt | rp | site | Level [g] | Interface % | In-slab % | Crustal % | Mean Mw | Mean R km | Mean ε | Modal Mw, R km | ε>1 % | ε>2 % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SA(0.2) | 475 yr | Calama | 2.17 | 6 | 94 | 0 | 7.44 | 101 | 1.82 | 7.375, 85 | 92 | 39 |
| SA(0.2) | 475 yr | Mejillones | 2.99 | 78 | 20 | 2 | 8.23 | 33 | 1.52 | 9.375, 25 | 77 | 25 |
| SA(0.2) | 475 yr | Antofagasta | 2.67 | 82 | 18 | 1 | 8.32 | 42 | 1.48 | 9.375, 35 | 75 | 23 |
| SA(0.2) | 475 yr | Huasco coast | 3.82 | 71 | 29 | 0 | 8.16 | 32 | 1.56 | 9.375, 25 | 80 | 27 |
| SA(0.2) | 475 yr | La Serena | 3.00 | 44 | 55 | 0 | 7.86 | 48 | 1.65 | 9.375, 35 | 85 | 30 |
| SA(0.2) | 475 yr | Ovalle | 2.38 | 55 | 45 | 0 | 8.05 | 57 | 1.59 | 9.375, 45 | 81 | 27 |
| SA(0.2) | 475 yr | Fray Jorge coast | 3.59 | 70 | 30 | 0 | 8.14 | 33 | 1.57 | 9.375, 25 | 80 | 27 |
| SA(0.2) | 475 yr | Fray Jorge 24 km E | 3.00 | 61 | 39 | 0 | 8.10 | 44 | 1.57 | 9.375, 35 | 80 | 27 |
| SA(0.2) | 475 yr | Valparaíso | 2.86 | 69 | 28 | 3 | 8.16 | 41 | 1.56 | 9.375, 35 | 79 | 26 |
| SA(0.2) | 475 yr | Santiago centro | 1.56 | 37 | 62 | 1 | 7.80 | 88 | 1.63 | 9.375, 75 | 84 | 29 |
| SA(0.2) | 475 yr | Concepción | 2.31 | 92 | 7 | 1 | 8.41 | 39 | 1.42 | 9.375, 35 | 70 | 21 |
| SA(1.0) | 475 yr | Calama | 0.35 | 33 | 67 | 0 | 7.97 | 106 | 1.74 | 9.375, 105 | 88 | 34 |
| SA(1.0) | 475 yr | Mejillones | 0.55 | 84 | 8 | 8 | 8.46 | 30 | 1.42 | 9.375, 25 | 70 | 21 |
| SA(1.0) | 475 yr | Antofagasta | 0.50 | 91 | 7 | 2 | 8.61 | 40 | 1.37 | 9.375, 35 | 66 | 20 |
| SA(1.0) | 475 yr | Huasco coast | 0.63 | 85 | 14 | 1 | 8.54 | 30 | 1.41 | 9.375, 25 | 70 | 21 |
| SA(1.0) | 475 yr | La Serena | 0.50 | 74 | 25 | 1 | 8.44 | 44 | 1.49 | 9.375, 35 | 74 | 24 |
| SA(1.0) | 475 yr | Ovalle | 0.44 | 81 | 19 | 0 | 8.57 | 54 | 1.42 | 9.375, 45 | 69 | 22 |
| SA(1.0) | 475 yr | Fray Jorge coast | 0.60 | 85 | 15 | 0 | 8.55 | 31 | 1.41 | 9.375, 25 | 69 | 21 |
| SA(1.0) | 475 yr | Fray Jorge 24 km E | 0.52 | 82 | 17 | 0 | 8.55 | 42 | 1.42 | 9.375, 35 | 69 | 22 |
| SA(1.0) | 475 yr | Valparaíso | 0.54 | 78 | 11 | 11 | 8.40 | 37 | 1.44 | 9.375, 35 | 71 | 22 |
| SA(1.0) | 475 yr | Santiago centro | 0.31 | 73 | 26 | 2 | 8.47 | 87 | 1.44 | 9.375, 75 | 71 | 23 |
| SA(1.0) | 475 yr | Concepción | 0.46 | 96 | 3 | 1 | 8.64 | 40 | 1.31 | 9.375, 35 | 63 | 18 |
| SA(0.2) | 2475 yr | Calama | 3.97 | 4 | 96 | 0 | 7.58 | 96 | 2.16 | 7.375, 85 | 100 | 64 |
| SA(0.2) | 2475 yr | Mejillones | 6.12 | 82 | 17 | 0 | 8.59 | 30 | 1.95 | 9.375, 25 | 98 | 45 |
| SA(0.2) | 2475 yr | Antofagasta | 5.55 | 85 | 15 | 0 | 8.65 | 38 | 1.94 | 9.375, 35 | 98 | 44 |
| SA(0.2) | 2475 yr | Huasco coast | 7.70 | 75 | 25 | 0 | 8.52 | 30 | 1.97 | 9.375, 25 | 98 | 48 |
| SA(0.2) | 2475 yr | La Serena | 5.88 | 45 | 55 | 0 | 8.06 | 46 | 2.03 | 9.375, 35 | 98 | 53 |
| SA(0.2) | 2475 yr | Ovalle | 4.76 | 57 | 43 | 0 | 8.29 | 53 | 1.99 | 9.375, 45 | 97 | 49 |
| SA(0.2) | 2475 yr | Fray Jorge coast | 7.22 | 74 | 26 | 0 | 8.50 | 30 | 1.97 | 9.375, 25 | 98 | 48 |
| SA(0.2) | 2475 yr | Fray Jorge 24 km E | 6.03 | 64 | 36 | 0 | 8.38 | 41 | 1.99 | 9.375, 35 | 98 | 48 |
| SA(0.2) | 2475 yr | Valparaíso | 5.75 | 75 | 25 | 1 | 8.52 | 39 | 1.97 | 9.375, 35 | 98 | 47 |
| SA(0.2) | 2475 yr | Santiago centro | 3.08 | 38 | 62 | 0 | 8.02 | 84 | 2.01 | 9.375, 75 | 97 | 52 |
| SA(0.2) | 2475 yr | Concepción | 4.97 | 94 | 6 | 0 | 8.76 | 37 | 1.90 | 9.375, 35 | 97 | 40 |
| SA(1.0) | 2475 yr | Calama | 0.65 | 40 | 60 | 0 | 8.26 | 102 | 2.09 | 9.375, 105 | 99 | 58 |
| SA(1.0) | 2475 yr | Mejillones | 1.13 | 92 | 5 | 3 | 8.86 | 27 | 1.88 | 9.375, 25 | 98 | 39 |
| SA(1.0) | 2475 yr | Antofagasta | 1.06 | 95 | 4 | 1 | 8.95 | 37 | 1.85 | 9.375, 35 | 98 | 37 |
| SA(1.0) | 2475 yr | Huasco coast | 1.30 | 92 | 8 | 0 | 8.91 | 27 | 1.88 | 9.375, 25 | 98 | 39 |
| SA(1.0) | 2475 yr | La Serena | 1.01 | 83 | 16 | 0 | 8.81 | 40 | 1.92 | 9.375, 35 | 98 | 43 |
| SA(1.0) | 2475 yr | Ovalle | 0.91 | 89 | 11 | 0 | 8.91 | 49 | 1.86 | 9.375, 45 | 97 | 39 |
| SA(1.0) | 2475 yr | Fray Jorge coast | 1.24 | 92 | 8 | 0 | 8.92 | 27 | 1.88 | 9.375, 25 | 98 | 39 |
| SA(1.0) | 2475 yr | Fray Jorge 24 km E | 1.08 | 90 | 10 | 0 | 8.91 | 38 | 1.88 | 9.375, 35 | 99 | 39 |
| SA(1.0) | 2475 yr | Valparaíso | 1.09 | 87 | 6 | 7 | 8.80 | 35 | 1.90 | 9.375, 35 | 99 | 40 |
| SA(1.0) | 2475 yr | Santiago centro | 0.65 | 83 | 17 | 0 | 8.85 | 81 | 1.84 | 9.375, 75 | 93 | 39 |
| SA(1.0) | 2475 yr | Concepción | 0.99 | 98 | 1 | 1 | 8.98 | 37 | 1.81 | 9.375, 35 | 96 | 34 |

### Step 4: tornado rows, PGA 475 yr, key sites, each at its own total
| Row | Site | Level [g] | vs target rate % | Interface % | In-slab % | Crustal % | Mean Mw | Mean R km | Mean ε | ε>1 % | ε>2 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cat_band20 | Calama | 0.94 | -1.6 | 4 | 96 | 0 | 7.40 | 100 | 1.80 | 91 | 37 |
| cat_band20 | Mejillones | 1.19 | -7.6 | 70 | 28 | 2 | 8.09 | 35 | 1.53 | 78 | 25 |
| cat_band20 | Antofagasta | 1.06 | -8.2 | 75 | 25 | 1 | 8.19 | 44 | 1.50 | 76 | 24 |
| cat_band20 | Huasco coast | 1.52 | -7.7 | 61 | 39 | 0 | 8.02 | 34 | 1.57 | 81 | 26 |
| cat_band20 | La Serena | 1.26 | -5.9 | 32 | 68 | 0 | 7.64 | 50 | 1.62 | 83 | 29 |
| cat_band20 | Ovalle | 0.96 | -7.2 | 46 | 54 | 0 | 7.89 | 59 | 1.56 | 80 | 27 |
| cat_band20 | Fray Jorge coast | 1.40 | -7.7 | 62 | 38 | 0 | 8.04 | 35 | 1.56 | 80 | 26 |
| cat_band20 | Fray Jorge 24 km E | 1.19 | -7.5 | 53 | 47 | 0 | 7.96 | 47 | 1.56 | 80 | 26 |
| cat_band20 | Valparaíso | 1.10 | -7.9 | 64 | 31 | 4 | 8.06 | 43 | 1.55 | 79 | 26 |
| cat_band20 | Santiago centro | 0.66 | -5.4 | 29 | 70 | 1 | 7.62 | 89 | 1.60 | 81 | 29 |
| cat_band20 | Concepción | 0.90 | -8.7 | 90 | 10 | 0 | 8.32 | 40 | 1.43 | 71 | 21 |
| crop_from50 | Calama | 0.94 | -0.7 | 5 | 95 | 0 | 7.43 | 100 | 1.80 | 92 | 37 |
| crop_from50 | Mejillones | 1.14 | +0.1 | 81 | 17 | 2 | 8.32 | 33 | 1.46 | 73 | 22 |
| crop_from50 | Antofagasta | 1.05 | -0.1 | 82 | 17 | 1 | 8.37 | 42 | 1.45 | 72 | 22 |
| crop_from50 | Huasco coast | 1.42 | -0.2 | 76 | 24 | 0 | 8.29 | 33 | 1.47 | 75 | 22 |
| crop_from50 | La Serena | 1.20 | -0.9 | 42 | 58 | 0 | 7.81 | 49 | 1.58 | 82 | 27 |
| crop_from50 | Ovalle | 0.96 | -0.7 | 52 | 48 | 0 | 8.01 | 58 | 1.53 | 78 | 25 |
| crop_from50 | Fray Jorge coast | 1.33 | -0.1 | 75 | 25 | 0 | 8.28 | 34 | 1.46 | 74 | 22 |
| crop_from50 | Fray Jorge 24 km E | 1.16 | -0.5 | 62 | 38 | 0 | 8.13 | 45 | 1.50 | 76 | 23 |
| crop_from50 | Valparaíso | 1.10 | -0.1 | 71 | 25 | 4 | 8.22 | 42 | 1.49 | 75 | 23 |
| crop_from50 | Santiago centro | 0.67 | -0.6 | 33 | 66 | 1 | 7.73 | 88 | 1.59 | 81 | 28 |
| crop_from50 | Concepción | 0.90 | +0.3 | 94 | 5 | 1 | 8.48 | 39 | 1.37 | 68 | 19 |
| csn_nga | Calama | 0.61 | +0.7 | 12 | 88 | 0 | 7.45 | 99 | 1.74 | 83 | 40 |
| csn_nga | Mejillones | 1.11 | +0.4 | 50 | 47 | 3 | 7.33 | 34 | 1.65 | 83 | 33 |
| csn_nga | Antofagasta | 0.90 | +0.3 | 68 | 31 | 2 | 7.69 | 42 | 1.60 | 80 | 30 |
| csn_nga | Huasco coast | 1.45 | +0.3 | 41 | 59 | 0 | 7.21 | 32 | 1.69 | 84 | 34 |
| csn_nga | La Serena | 1.11 | +0.5 | 24 | 76 | 0 | 7.20 | 50 | 1.80 | 89 | 40 |
| csn_nga | Ovalle | 0.85 | +0.2 | 36 | 63 | 0 | 7.47 | 58 | 1.72 | 86 | 36 |
| csn_nga | Fray Jorge coast | 1.54 | +0.2 | 30 | 70 | 0 | 6.91 | 32 | 1.75 | 87 | 37 |
| csn_nga | Fray Jorge 24 km E | 1.17 | +0.4 | 32 | 68 | 0 | 7.15 | 43 | 1.74 | 86 | 37 |
| csn_nga | Valparaíso | 1.11 | +0.4 | 38 | 58 | 4 | 7.23 | 41 | 1.71 | 85 | 35 |
| csn_nga | Santiago centro | 0.52 | +0.5 | 39 | 59 | 3 | 7.67 | 86 | 1.67 | 83 | 34 |
| csn_nga | Concepción | 0.80 | +0.2 | 77 | 22 | 1 | 7.74 | 41 | 1.57 | 78 | 29 |
| is_montalva2017 | Calama | 0.59 | +0.4 | 17 | 82 | 0 | 7.24 | 99 | 2.09 | 98 | 57 |
| is_montalva2017 | Mejillones | 1.43 | +0.3 | 51 | 48 | 1 | 7.53 | 33 | 1.75 | 89 | 36 |
| is_montalva2017 | Antofagasta | 1.11 | +0.4 | 73 | 27 | 1 | 8.06 | 39 | 1.59 | 79 | 28 |
| is_montalva2017 | Huasco coast | 1.87 | +0.2 | 42 | 58 | 0 | 7.32 | 30 | 1.84 | 92 | 41 |
| is_montalva2017 | La Serena | 1.38 | +0.5 | 30 | 70 | 0 | 7.31 | 48 | 1.97 | 97 | 48 |
| is_montalva2017 | Ovalle | 1.02 | +0.0 | 46 | 54 | 0 | 7.65 | 54 | 1.82 | 91 | 40 |
| is_montalva2017 | Fray Jorge coast | 2.07 | +0.5 | 27 | 73 | 0 | 6.92 | 30 | 1.91 | 94 | 46 |
| is_montalva2017 | Fray Jorge 24 km E | 1.50 | +0.0 | 35 | 65 | 0 | 7.23 | 40 | 1.88 | 93 | 44 |
| is_montalva2017 | Valparaíso | 1.41 | +0.4 | 41 | 57 | 2 | 7.37 | 39 | 1.83 | 92 | 40 |
| is_montalva2017 | Santiago centro | 0.57 | +0.1 | 47 | 51 | 2 | 7.73 | 82 | 1.75 | 87 | 37 |
| is_montalva2017 | Concepción | 1.00 | +0.1 | 78 | 22 | 1 | 8.10 | 39 | 1.52 | 76 | 25 |
| is_parker2020 | Calama | 1.02 | +0.0 | 4 | 96 | 0 | 7.43 | 99 | 1.76 | 90 | 36 |
| is_parker2020 | Mejillones | 1.29 | +0.3 | 64 | 35 | 1 | 8.09 | 37 | 1.55 | 79 | 25 |
| is_parker2020 | Antofagasta | 1.14 | +0.4 | 68 | 31 | 1 | 8.20 | 46 | 1.51 | 77 | 24 |
| is_parker2020 | Huasco coast | 1.69 | +0.4 | 53 | 47 | 0 | 7.99 | 36 | 1.61 | 84 | 28 |
| is_parker2020 | La Serena | 1.49 | +0.1 | 25 | 75 | 0 | 7.57 | 51 | 1.68 | 86 | 31 |
| is_parker2020 | Ovalle | 1.13 | +0.4 | 36 | 64 | 0 | 7.78 | 60 | 1.61 | 83 | 28 |
| is_parker2020 | Fray Jorge coast | 1.59 | +0.4 | 51 | 49 | 0 | 7.97 | 37 | 1.61 | 83 | 28 |
| is_parker2020 | Fray Jorge 24 km E | 1.39 | +0.4 | 41 | 59 | 0 | 7.85 | 48 | 1.61 | 83 | 28 |
| is_parker2020 | Valparaíso | 1.26 | +0.2 | 53 | 45 | 2 | 7.99 | 45 | 1.59 | 81 | 27 |
| is_parker2020 | Santiago centro | 0.74 | +0.3 | 27 | 72 | 1 | 7.62 | 88 | 1.60 | 81 | 28 |
| is_parker2020 | Concepción | 0.95 | +0.4 | 86 | 13 | 1 | 8.38 | 40 | 1.42 | 70 | 21 |
| is_zhao2016 | Calama | 0.87 | +0.4 | 7 | 93 | 0 | 7.43 | 103 | 1.85 | 96 | 39 |
| is_zhao2016 | Mejillones | 1.12 | +0.4 | 84 | 14 | 2 | 8.35 | 29 | 1.48 | 74 | 23 |
| is_zhao2016 | Antofagasta | 1.00 | +0.1 | 89 | 10 | 1 | 8.45 | 38 | 1.44 | 71 | 21 |
| is_zhao2016 | Huasco coast | 1.38 | +0.4 | 81 | 19 | 0 | 8.33 | 28 | 1.51 | 77 | 24 |
| is_zhao2016 | La Serena | 1.00 | +0.1 | 61 | 38 | 1 | 8.15 | 44 | 1.64 | 84 | 29 |
| is_zhao2016 | Ovalle | 0.83 | +0.0 | 69 | 30 | 0 | 8.30 | 53 | 1.55 | 78 | 26 |
| is_zhao2016 | Fray Jorge coast | 1.30 | +0.3 | 78 | 22 | 0 | 8.30 | 29 | 1.53 | 77 | 25 |
| is_zhao2016 | Fray Jorge 24 km E | 1.06 | +0.3 | 74 | 26 | 0 | 8.31 | 40 | 1.54 | 77 | 25 |
| is_zhao2016 | Valparaíso | 1.06 | +0.3 | 76 | 20 | 5 | 8.29 | 38 | 1.53 | 77 | 25 |
| is_zhao2016 | Santiago centro | 0.61 | +0.3 | 41 | 58 | 1 | 7.88 | 89 | 1.60 | 82 | 28 |
| is_zhao2016 | Concepción | 0.90 | +0.4 | 94 | 5 | 1 | 8.48 | 38 | 1.39 | 68 | 20 |
| master_own | Calama | 0.93 | +0.3 | 1 | 99 | 0 | 7.34 | 100 | 1.77 | 91 | 36 |
| master_own | Mejillones | 0.91 | -3.8 | 44 | 51 | 6 | 7.41 | 44 | 1.61 | 80 | 31 |
| master_own | Antofagasta | 0.89 | -5.8 | 62 | 36 | 2 | 7.56 | 49 | 1.67 | 86 | 32 |
| master_own | Huasco coast | 1.49 | -6.7 | 58 | 42 | 0 | 7.66 | 34 | 1.73 | 91 | 33 |
| master_own | La Serena | 1.16 | -2.8 | 21 | 79 | 0 | 7.34 | 54 | 1.66 | 83 | 33 |
| master_own | Ovalle | 0.90 | -4.2 | 32 | 68 | 0 | 7.50 | 63 | 1.65 | 82 | 33 |
| master_own | Fray Jorge coast | 1.32 | -5.4 | 49 | 51 | 0 | 7.57 | 38 | 1.71 | 86 | 35 |
| master_own | Fray Jorge 24 km E | 1.12 | -4.7 | 39 | 61 | 0 | 7.53 | 49 | 1.67 | 84 | 33 |
| master_own | Valparaíso | 1.20 | -7.7 | 63 | 34 | 3 | 7.85 | 42 | 1.71 | 90 | 32 |
| master_own | Santiago centro | 0.66 | -4.5 | 28 | 71 | 1 | 7.50 | 89 | 1.66 | 84 | 31 |
| master_own | Concepción | 0.79 | -7.5 | 84 | 14 | 2 | 7.94 | 44 | 1.57 | 78 | 29 |

### Outputs (run ids, paths)
- `runs/hazard/haz-11/tables/disagg.csv`: every site, IMT, return period and row × family (share, rate, mean and modal Mw, R, ε, ε > 1, ε > 2, beyond 300 km, the two checks); `disagg_step<n>.csv` the same per step; `disagg_bins.csv` the magnitude–distance–epsilon rates.
- `runs/hazard/haz-11/figs/disagg/<site>_<IMT>_<rp>.png` (94) and `figs/disagg/rows/<row>_<site>_PGA_475.png` (77).
- `runs/hazard/haz-11/row_targets.csv`: the ground motion of each step-4 row.
- `runs/hazard/haz-11/jobs/` (585 jobs), `calcs/rs1`, `calcs/rs28`, `calcs/rs80` (all 581 datastores here, 56 GB); the full set also on rs80 (`~/psha_chile9/runs/hazard/haz-11/`, rs80's own datastores in `~/oqdata/psha9`).

### Figures to look at (paths, and what to compare with)
- `figs/disagg/huasco_coast_PGA_475.png`, `fray_jorge_coast_PGA_475.png` against `concepción_PGA_475.png` and `valdivia_PGA_475.png` (interface-dominated sites with lower ε).
- `figs/disagg/rows/is_montalva2017_fray_jorge_coast_PGA_475.png` against `rows/is_zhao2016_fray_jorge_coast_PGA_475.png`: the in-slab model's weight on the coast.
- `figs/disagg/huasco_coast_SA10_2475.png`: interface 92 %, mean Mw 9.0 at 26 km.

### Decisions with Pablo
- None in this brief.

### Defaults taken
- Distance bins of 10 km to each family's integration distance (600, 500, 300 km), not cut at 300 km, so no rate is lost; the share beyond 300 km in column `r_gt300`; figures drawn to 300 km.
- One longitude-latitude bin (coordinate_bin_width 100°); only magnitude-distance-epsilon kept (`disagg_outputs = Mag_Dist_Eps`); magnitude, distance and epsilon alone are its sums.
- Modal magnitude and distance: the largest magnitude-distance bin (bin centre); modal epsilon: the largest epsilon bin; means over bin centres weighted by rate; "ε above 1 (2)": the bins from 1 (2) up.
- SA(0.2) 2475 yr from haz-09's grid (mean of the set proposed) at Mejillones (6.12 g, grid point 2.5 km away), Huasco coast (7.70 g), Fray Jorge coast (7.22 g), Fray Jorge 24 km E (6.03 g; the last three 0.1 km).
- Step 4: a source row is run as the family's tornado row from the trees' Mmin (5.0), at the row's total read as the tornado reads it (tree × row / reference, haz-08). For `cat_band20` and `master_own` that level is 2–9 % (in rate) above what the run itself gives (column `total_vs_target`, −1.6 to −8.7 % and −2.8 to −7.7 %), because the tornado ratio is taken from Mw 5.5; the mix is read at that level. The other rows within 1 %.
- `cat_band20` is the catalogue level of all three families (interface `band20`, in-slab and crustal `cat_band20`); `csn_nga` the three trees with that set; Montalva 2017, Parker 2020, Zhao 2016 in-slab alone the in-slab tree with that model only (weight 1); in each row the other families' trees at the row's total.
- Report tables: step 1 site × family; steps 2–4 one line per site with the family shares and the total's mix (the per-family lines are in `disagg_step<n>.csv`).
- rs1 and rs28 held Pablo's own `vega` runs (about 22 and 90 cores); no other user; OpenQuake ran beside them with its configured cores (64, 96).
- Figure: 3-D bars, % of the total rate, epsilon in 12 colours (blue negative, red positive); cells under 0.1 % of the total not drawn.

### Questions for Pablo
- None.

### Requests for other sessions
- None.

### Learnings (proposed lines)
- OpenQuake's `iml_disagg` is one level per IMT for all sites of a job: disaggregating several sites at their own levels means one job per site.
- A job whose sites have no source within the integration distance writes no datastore; the readers must count it as zero, not as missing.
- Check free space on the disk the files go to (`/data` on pansito), not on `~/oqdata`.

### Left to do
- Nothing.


## Brief HAZ_05 (9 Dec; start after the HAZ_04 report): the hazard method note, and the `hg` row

**Read first:** `orchestration/STATUS.md` (current runs, 9 Dec) and the first two blocks of `DECISIONS.md`.

**1. `docs/methods/HAZARD.md`**, as the other method notes of METHODS_02 (brief in `orchestration/METHODS.md`): the method of the hazard runs in plain text, then a table of the rules in review order (Pablo's or not), flags where the description and the code disagree, an empty review section.
- Cover: sites and grid, Vs30 800 and the basin terms; integration distances, Mmin, bins, mesh, `pointsource_distance`, `strict`; the ground-motion sets (`proposed`, `csn_exact`, `csn_nga`) and how Contreras & Boroschek runs (`psha9.gmm.oqrun`); truncation 3σ; how the trees are combined (families in rate space, quantiles by Monte Carlo, the noise check); the tornado (rows, levels, how a row is measured); the grid (`haz-09`), the no-faults grid (`haz-10`); the disaggregation (`haz-11`: why each family is disaggregated at the total's ground motion); the comparison with the CSN model (point to `CSN_COMPARISON.md`, do not repeat it).
- The runs it describes: `haz-08` to `haz-11`. Older runs only where a rule came from them (D-HAZ-xx).
- Every published method with its reference key from `docs/REFERENCES.md`; anything without a row goes under "Requests" for CAT_12.

**2. The `hg` interface row.** `if-08` = `if-07` plus the row `hg` (Hakimhashemi–Grünthal historical completeness, `stats-16`; D-IF-16, Pablo: "leave th HG for the tornado"). Run it at the 25 sites, PGA 475 yr, as the other interface rows of `haz-08` (from Mw 5.5, set `proposed`), and append it to the `haz-08` tornado table and figure. One job; any free machine after `haz-11`, one job per machine (D-HAZ-08). Expected size +0.1 to +0.4 % (the `haz-07` trial).

**3. Config housekeeping:** `config/hazard.yaml` should name `if-08` as the interface run from now on (the tree files are byte-identical to `if-07`, so no rerun).

**Report** under this brief: what was written, the flags, the `hg` result in one line, requests.


## Report HAZ_05 (10 Dec): the hazard method note, and the `hg` row (`haz-12`)

### Done
- `docs/methods/HAZARD.md` written in the METHODS_02 format: method (sites and site conditions; the OpenQuake settings; the ground-motion sets and how Contreras & Boroschek runs; one job per family and the rate-space combination with Monte Carlo quantiles; the tornado; the tree at the sites and on the grid, `haz-10`; the disaggregation; the CSN comparison by pointer), tried and not used (TRIED_AND_DROPPED 108–112), five flags, the rules table (16 rules; every "implemented in" checked against `config/` and `src/psha9/hazard/`), an empty review section.
- `hg` run as `haz-12` (rs80, 10 Dec 17:04–17:10; rs80 free before the start): `row_if_hg` (calc 267) with the three references it is measured with (`row_if_ref` 268, `row_is_reference` 269, `row_cr_reference` 270), the 25 sites, PGA, SA(0.2), SA(1.0), 475 and 2475 yr, interface from Mw 5.5, set `proposed`. The tornado table takes every other level from `haz-08`'s (`reuse`), the crustal lines keeping their run (haz-02, haz-03, haz-08). The figures redrawn.
- **`hg` result:** PGA 475 yr total −0.0 to −0.25 % at the 25 sites (interface alone −0.23 to −0.35 %); over the three IMTs and both return periods at most −0.30 %. The brief expected +0.1 to +0.4 % (the `haz-07` trial, on the base before the update and the earlier interface tree); same size, opposite sign; I did not trace the sign.
- Checks: `haz-12`'s interface reference against `haz-08`'s within 0.23 % (the level grid now runs to 10 g, `haz-08`'s to 6 g); the tornado matrix holds `haz-08`'s 1 211 lines plus the 25 of the new level `completeness`; the shared lines move at most 0.4 % (the GMM-PROPOSED level, read from the rerun references).
- `config/hazard.yaml`: the interface run is `if-08` from now on; `run: haz-12`, `host: rs80`, rows `{interface: [hg], inslab: [reference], crustal: [reference]}`, `reuse` from `haz-08`; the `disagg` block marked `run: haz-11` so that only haz-11 builds those jobs.
- Code: `jobs.py` `disagg_specs` builds its jobs only in the run its block names; `tables.py` `tornado` creates `tables/` and keeps the run of reused lines; `figs.py` base label of the level `completeness` ("reference") and the short label of `hg` ("Hakimhashemi–Grünthal").

### Outputs (run ids, paths)
- `runs/hazard/haz-12/`: `jobs/` (4), `calcs/rs80/calc_267–270.hdf5`, `tables/tornado.csv` (20 724 lines), `figs/tornado/`, `figs/tornado_full/`, `figs/tornado_matrix.png` and `.csv`, the level figures.
- `docs/methods/HAZARD.md`.

### Figures to look at (paths, and what to compare with)
- `runs/hazard/haz-12/figs/tornado_full/Huasco_coast.png` (the new row "completeness", last of the interface) against `runs/hazard/haz-08/figs/tornado_full/Huasco_coast.png`.
- `runs/hazard/haz-12/figs/tornado_matrix.png` against `haz-08`'s.

### Decisions with Pablo
- None in this brief.

### Defaults taken
- `hg` as a new run, `haz-12`, not written into `haz-08` (CLAUDE.md: a run is never edited); `haz-12`'s table is `haz-08`'s with the new level, so it replaces `haz-08`'s as the tornado of the model.
- The three references run again beside `hg` (3 extra jobs, 3 min): the tornado code measures every row against the references of its own run.
- Rule ids for the two new rules (disaggregation at the total's ground motion; zero hazard when no source is within the distance) left to the orchestrator ("new (proposed)" in the table).
- "Whose call" written as "not stated in DECISIONS" where DECISIONS gives no name (D-HAZ-02, 03, 04, D-LT-01, 06).
- The `hg` label sits close to the label "reference" on its row, as the labels of the catalogue row do; the figure layout left as approved.

### Questions for Pablo
- None.

### Requests for other sessions
- Orchestrator (DECISIONS): D-HAZ-05 to name 25 sites (the four of 4 Dec); the level grid 0.001–10 g from `haz-09`; Mmin of the crustal tornado rows (the files' Mmin); the two new rules of the HAZARD table; D-IF-16 / D-LT-09: `hg` ran in `haz-12` (−0.0 to −0.25 %).
- CAT_12 (`docs/REFERENCES.md`): rows for the OpenQuake engine, the four NGA-West2 crustal models (ASK14, BSSA14, CB14, CY14) and a disaggregation reference; HAZARD.md cites them by name only until then.

### Learnings (proposed lines)
- A tornado row added later is a new run that reuses the earlier table's other levels (`reuse`), with its references run again.

### Left to do
- Nothing.


## Addendum HAZ_05 (11 Dec): the tornado with the model in bold, read site by site; what makes the tree's 5–95 %

Pablo's requests after the HAZ_05 report, in this session: the haz-11 copy back to pansito; the tornado for Huasco, La Serena and Fray Jorge coast; the logic-tree levels and the model's choices in bold; whether Thingbaijam is in the results; every site's tornado with a short reading and the main factors; and whether Zhao16 and Parker alone make La Serena's 0.91–1.64 g, then the same split at every site.

### Done
- **haz-11 on pansito:** the copy finished on 11 Dec at 00:33 (recorded in Report HAZ_04).
- **The tornado figures mark the model in bold** (`src/psha9/hazard/figs.py`, functions `tree`, `fixed`, `picked`, `bold`, `mark`):
  - level names in bold: the branch sets of the tree now (each family's `tree.json`, read by `verdicts.tree`) and the model's GMM set. These are interface rate model, (a, b) and rupture scaling; in-slab (a, b) percentile; crustal moment partition, ψ and scaling law; and GMM-PROPOSED in each family;
  - on those levels, the options that are branches are in bold: a row whose source files are those of tree paths (so Thingbaijam stays plain), every model of the set, and the base at 0. The in-slab "(a, b) set" is bold: it is the tree's three percentiles together;
  - on every other source level, the option the model fixes (the base at 0) is in bold when the level is measured against the reference or a tree branch. The two crustal single-fault rows ("fault database, single-fault", "single-fault Mmax pad") are measured against the single-fault system, which is outside the model, and get no bold option; the GMM comparison levels get none;
  - legend entry "bold: tree level or model option"; the matrix figure sets the tree levels' names in bold;
  - drawn for haz-12 into `trials/tornado_tree_levels/`, all 25 sites, reduced and full, and the matrix. haz-12's own figures stay as written; the next HAZ run draws the bold by default.
- **Thingbaijam in the results** (Pablo asked): out of the tree everywhere.
  - `if-08` `tree.json`: rupture scaling Strasser / Allen–Hayes 0.5 / 0.5 only;
  - no interface tree job of haz-08 (sites), haz-09 (grid) or haz-11 (disaggregation) reads a Thingbaijam file;
  - the tornado's interface reference and every interface row run Strasser / Allen–Hayes 0.5 / 0.5; only the row `msr_thingbaijam` runs Thingbaijam, alone;
  - `if-08` also writes 27 `*_thingbaijam.xml` files (every relation is written into every source file); no other job reads them.
- **Each site's tornado, read** (PGA 475 yr). Tree mean and 5–95 % are from haz-08 `hazard.csv` and the shares from haz-08 `shares.csv`. The changes are of the total, in %, from haz-12 `tornado.csv`, against the row each level is measured with. "Declustered" means the declustered rates of the rate-convention level (Grünthal or Uhrhammer window); "master units" means the six master units of the interface geometry level.

| Site | PGA 475 yr, mean (5–95 %) | IF / IS / CR share (%) | Largest in the model (%) | Largest outside the model (%) |
|---|---|---|---|---|
| Arica | 0.69 (0.59–0.80) | 35 / 64 / 1 | in-slab GMMs −6 / +6; in-slab (a, b) −7 / +7 | other in-slab GMM sets to −32; in-slab declustered +16 |
| Iquique | 0.96 (0.81–1.12) | 49 / 43 / 8 | in-slab GMMs −10 / +9; interface (a, b) −6 / +8 | Youngs97 −18 to −20; master units −11; interface declustered +12 |
| Calama | 0.94 (0.80–1.11) | 5 / 95 / 0 | in-slab (a, b) −9 / +10; in-slab GMMs −8 / +8 | other in-slab GMM sets −43 to −49; window patterns −15 (GK74), −20 (Grünthal); declustered +22 |
| Mejillones | 1.21 (1.00–1.40) | 72 / 26 / 2 | interface (a, b) −10 / +12 | master units −23; CB15 −32; Montalva17 +14; Thingbaijam +11; declustered +18 |
| Antofagasta | 1.08 (0.89–1.26) | 77 / 22 / 1 | interface (a, b) −11 / +13 | master units −16; CB15 −32; Thingbaijam +12; declustered +20 |
| Chañaral | 1.07 (0.87–1.27) | 73 / 27 / 0 | interface (a, b) −10 / +13; in-slab GMMs −9 / +8 | CSN_NGA and FIT sets −31; declustered +20; master units −7 |
| Copiapó | 0.76 (0.59–0.93) | 64 / 36 / 0 | interface (a, b) −9 / +12; in-slab GMMs −10 / +10 | Youngs97 −24; declustered +20; master units −3 |
| Huasco coast | 1.54 (1.19–1.87) | 64 / 36 / 0 | in-slab GMMs −11 / +10; interface GMMs −6 / +7; interface (a, b) −8 / +10 | interface CB15 −32; in-slab Montalva17 +20; in-slab from 50 km −8 |
| La Serena | 1.27 (0.91–1.64) | 37 / 63 / 0 | in-slab GMMs −22 / +18 (the largest in-model spread) | BCHydro −32; window patterns −7 to −9; in-slab from 50 km −6 |
| Ovalle | 0.99 (0.74–1.25) | 48 / 52 / 0 | in-slab GMMs −17 / +15; in-slab (a, b) −7 / +9 | BCHydro −27; master units −9 |
| Fray Jorge coast | 1.46 (1.14–1.75) | 62 / 38 / 0 | in-slab GMMs −11 / +10 | in-slab Montalva17 +39 (the largest increase of any GMM row); interface CB15 −30; in-slab from 50 km −9; master units −8 |
| Fray Jorge 24 km E | 1.24 (0.96–1.51) | 54 / 46 / 0 | in-slab GMMs −15 / +13 | Montalva17 +21; BCHydro −24; in-slab from 50 km −7 |
| Los Vilos | 1.20 (0.92–1.47) | 52 / 48 / 0 | in-slab GMMs −16 / +14; interface (a, b) −7 / +9 | other GMM sets −22 to −25; master units −1 (not explained) |
| Valparaíso | 1.16 (0.96–1.36) | 63 / 34 / 3 | interface (a, b) −8 / +10; in-slab GMMs −9 / +9 | in-slab Montalva17 +21; CB15 −26; master units +4 (the only site where they raise) |
| Santiago centro | 0.67 (0.53–0.84) | 33 / 66 / 1 | in-slab GMMs −10 / +10; interface GMMs −8 / +7; in-slab (a, b) −7 / +8 | other in-slab GMM sets −31; in-slab declustered +15; window patterns +7 to +9; no faults +1 |
| Santiago Peñalolén | 0.66 (0.53–0.79) | 25 / 67 / 8 | in-slab GMMs −9 / +8 | other in-slab GMM sets −31; no faults −4; single-fault system 0 |
| Talca | 0.66 (0.52–0.80) | 57 / 42 / 1 | interface (a, b) −8 / +10; interface GMMs −9 / +8; moment-constrained +7 | Youngs97 −21; interface declustered +18 |
| Concepción | 0.92 (0.77–1.07) | 90 / 9 / 1 | interface (a, b) −13 / +16; moment-constrained +9 | CB15 −36; Montalva17 +20; declustered −14 / +23; master units −13; Thingbaijam +16 |
| Pucón | 0.37 (0.30–0.45) | 36 / 20 / 45 | interface GMMs −11 / +9; crustal GMMs −5 / +8 | single-fault system +38; no faults −27; single faults at a fixed coupling −15 / +17 |
| Valdivia | 0.64 (0.53–0.74) | 91 / 8 / 1 | interface (a, b) −14 / +17 (the largest in-model source spread) | declustered −15 / +23; master units −14; Thingbaijam +15; Youngs97 −27; Montalva17 +20 |
| Puerto Montt | 0.45 (0.36–0.55) | 82 / 15 / 3 | interface (a, b) −12 / +15; interface GMMs −12 / +9; moment-constrained +7 | declustered −13 / +21; Thingbaijam +15 |
| Hornopirén | 0.47 (0.37–0.57); the reference path 0.51 | 26 / 9 / 65 | U3 −15; ψ 0.6 −11, 1.0 +7; crustal GMMs −6 / +7 | single-fault system +46; no faults −38; CSN fault database +21 (within the single-fault system) |
| Puerto Aysén | 0.37 (0.32–0.42) | 6 / 1 / 94 | ψ −6 / +8; crustal GMMs −8 / +4 | single-fault system +51; CSN fault database +40 (within the single-fault system); no faults −16; window patterns −11 |
| Punta Arenas | 0.05 (0.04–0.05) | 3 / 0 / 97 | crustal GMMs −9 / +5; ψ −5 / +6; HB08 −8 | CSN fault database +60 (within the single-fault system); single faults at a fixed coupling −26; no faults −21 |
| Puerto Williams | 0.10 (0.08–0.11) | 0 / 0 / 100 | HB08 −18; ψ −12 / +10; crustal GMMs −10 / +8 | no faults −95; single faults at a fixed coupling −76; single-fault system −13 |

  The four sites added on 4 Dec (Huasco coast, Ovalle, Fray Jorge coast, Fray Jorge 24 km E) have only the crustal catalogue and GMM rows: the other crustal rows are reused from haz-02 and haz-03 (21 sites). Crustal is 0 % of their hazard.
- **Main factors** (all 25 sites):
  1. Ground motion is the largest factor north of about 38° S.
     - Inside the model, the PROPOSED models spread ±6–22 %, most for the in-slab models between 29° and 33° S (Zhao16 low, Parker high).
     - Outside the model, the other sets change hazard far more, mostly downward: Youngs97, BCHydro and CB15 give −20 to −49 %; Montalva17 gives up to +39 % (in-slab, Fray Jorge coast).
  2. Interface (a, b) is the largest source branch in the model: ±7–17 %, growing southwards where the interface dominates. The other uncertainty methods (NB, Poisson) give nearly the same spread.
  3. Full against declustered rates is the largest fixed source choice: +10 to +23 % (Grünthal) or down to −15 % (Uhrhammer), interface and in-slab. Full rates are the model (D-STA-07).
  4. Interface geometry: six master units instead of the full margin lower hazard by 8–23 % from Arica to Antofagasta and by 13–14 % at Concepción and Valdivia; small elsewhere (Valparaíso +4 %).
  5. Smaller:
     - the moment-constrained branch adds 3–9 %;
     - Strasser and Allen–Hayes differ by a few %;
     - Thingbaijam would add 5–16 % (out of the model).
  6. In-slab spatial pattern and depth, at certain sites:
     - window patterns instead of NN give −20 % at Calama and +7 to +9 % in Santiago;
     - in-slab sources from 50 km down only give −5 to −9 % on the coast from Huasco to Valparaíso.
  7. The catalogue is not a main factor. NonLinLoc, the ± 20 km band, the old magnitudes and the Hakimhashemi–Grünthal completeness each move hazard by at most 4 % at any site.
  8. South of about 39° S the crustal fault model decides the hazard.
     - Outside the model: single-fault system +38 to +51 %, no faults −16 to −95 %, the CSN fault database up to +60 % within the single-fault system.
     - Inside the model the crustal branches are smaller: ψ ±5–12 %, U3 −15 %, HB08 −8 to −18 %, crustal GMMs ±5–10 %.
- **What makes the tree's 5–95 %** (the haz-08 trees, set `proposed`, PGA 475 yr; script `trials/tree_range_split/split.py`).
  - Method: each family's tree is varied alone, the other two at their mean curve, combined in rate space with exact quantiles (`combine.quantiles`). Inside a family, its GMMs alone (source branches averaged with their weights) and its source branches alone (GMMs averaged).
  - The recomputed full-tree means and 5–95 % match `hazard.csv` within 0.01 g.
  - La Serena:

    | What varies | PGA 475 yr |
    |---|---|
    | full tree | 0.91–1.64 g (mean 1.27, median 1.21) |
    | only the in-slab GMM, the rest at the mean | Zhao16 1.00 g, Parker 1.49 g |
    | full tree, in-slab GMM fixed at Zhao16 | 0.89–1.11 g |
    | full tree, in-slab GMM fixed at Parker | 1.30–1.67 g |
    | only the in-slab tree | 0.95–1.65 g |
    | only the interface tree | 1.18–1.37 g |

    The two equally weighted in-slab models, about 50 % apart, split the tree into two clusters. The other branches widen each cluster; the 5–95 % brackets both, and the median falls between them.
  - Every site, % of the tree mean. "GMMs" and "sources" are the lowest and highest values over that family's GMMs or source branches. The last column is the width of the 5–95 % with only that family's tree varying, as % of the full tree's width (widths add roughly in quadrature, so the three can sum to more than 100).

| Site | Mean (g) | Tree 5–95 % | In-slab GMMs | In-slab sources | Interface GMMs | Interface sources | Crustal GMMs | Crustal sources | Family tree alone, % of width (IS / IF / CR) |
|---|---|---|---|---|---|---|---|---|---|
| Arica | 0.69 | −15 / +17 | −6 / +6 | −7 / +7 | −7 / +5 | −6 / +5 | 0 | 0 | 81 / 62 / 1 |
| Iquique | 0.96 | −16 / +17 | −10 / +9 | −5 / +5 | −2 / +2 | −8 / +7 | −1 / +1 | −1 / +1 | 88 / 45 / 7 |
| Calama | 0.94 | −15 / +18 | −8 / +8 | −9 / +9 | −2 / +2 | −1 / +1 | 0 | 0 | 99 / 18 / 0 |
| Mejillones | 1.21 | −17 / +16 | −7 / +6 | −3 / +4 | −4 / +5 | −14 / +10 | −1 / +0 | 0 | 64 / 81 / 3 |
| Antofagasta | 1.07 | −17 / +17 | −7 / +6 | −3 / +3 | −3 / +3 | −16 / +12 | 0 | 0 | 57 / 80 / 1 |
| Chañaral | 1.07 | −18 / +19 | −9 / +8 | −4 / +4 | −1 / +2 | −16 / +12 | 0 | 0 | 67 / 71 / 1 |
| Copiapó | 0.76 | −22 / +23 | −10 / +9 | −4 / +5 | −7 / +7 | −14 / +11 | 0 | 0 | 63 / 71 / 1 |
| Huasco coast | 1.54 | −23 / +21 | −11 / +9 | −5 / +6 | −6 / +8 | −13 / +10 | 0 | 0 | 70 / 72 / 0 |
| La Serena | 1.27 | −28 / +30 | −21 / +18 | −8 / +9 | −2 / +2 | −8 / +6 | 0 | 0 | 95 / 26 / 0 |
| Ovalle | 0.99 | −26 / +25 | −17 / +14 | −7 / +8 | −4 / +4 | −10 / +8 | 0 | 0 | 89 / 43 / 0 |
| Fray Jorge coast | 1.46 | −22 / +20 | −11 / +9 | −5 / +6 | −5 / +6 | −13 / +10 | 0 | 0 | 73 / 66 / 0 |
| Fray Jorge 24 km E | 1.24 | −22 / +22 | −14 / +12 | −7 / +7 | −1 / +1 | −11 / +9 | 0 | 0 | 91 / 41 / 0 |
| Los Vilos | 1.20 | −23 / +23 | −15 / +13 | −6 / +7 | 0 | −11 / +9 | 0 | 0 | 91 / 38 / 0 |
| Valparaíso | 1.16 | −18 / +17 | −9 / +8 | −4 / +5 | −1 / +2 | −13 / +10 | 0 | 0 | 76 / 62 / 3 |
| Santiago centro | 0.67 | −21 / +24 | −10 / +10 | −7 / +7 | −9 / +8 | −7 / +5 | 0 | 0 | 73 / 61 / 1 |
| Santiago Peñalolén | 0.66 | −19 / +21 | −9 / +8 | −7 / +7 | −8 / +7 | −6 / +4 | −1 / +1 | −1 / +1 | 75 / 60 / 5 |
| Talca | 0.66 | −20 / +22 | −7 / +7 | −4 / +5 | −10 / +9 | −13 / +10 | 0 | 0 | 58 / 83 / 1 |
| Concepción | 0.92 | −17 / +16 | −2 / +2 | −1 / +2 | −3 / +3 | −20 / +15 | 0 | 0 | 24 / 98 / 1 |
| Pucón | 0.37 | −20 / +19 | −1 / +1 | −2 / +2 | −14 / +11 | −7 / +5 | −5 / +7 | −6 / +10 | 14 / 88 / 39 |
| Valdivia | 0.64 | −17 / +16 | −2 / +2 | −1 / +1 | −6 / +4 | −19 / +15 | 0 | 0 | 16 / 97 / 1 |
| Puerto Montt | 0.45 | −19 / +23 | −2 / +2 | −2 / +2 | −13 / +10 | −17 / +15 | −1 / +1 | 0 | 20 / 97 / 4 |
| Hornopirén | 0.47 | −20 / +21 | −1 / +1 | −1 / +1 | −10 / +8 | −6 / +5 | −5 / +6 | −8 / +20 | 9 / 62 / 71 |
| Puerto Aysén | 0.37 | −13 / +14 | 0 | 0 | −2 / +2 | −1 / +1 | −8 / +3 | −6 / +15 | 1 / 26 / 101 |
| Punta Arenas | 0.05 | −12 / +12 | 0 | 0 | +0 / +2 | 0 | −8 / +6 | −12 / +10 | 0 / 8 / 100 |
| Puerto Williams | 0.10 | −22 / +16 | 0 | 0 | 0 | 0 | −9 / +9 | −24 / +18 | 0 / 0 / 100 |

  - Reading:
    - 29°–33° S (La Serena, Ovalle, Fray Jorge 24 km E, Los Vilos): the two in-slab GMMs make most of the range (−14 to −21 / +12 to +18 %); the in-slab tree alone covers 89–95 % of the width. The three interface GMMs barely differ there (0 to ±4 %).
    - Interface sites (Mejillones to Copiapó, Huasco and Fray Jorge coast, Valparaíso, Talca, Concepción, Valdivia, Puerto Montt): the interface source branches drive the range (−13 to −20 / +10 to +15 %). These are the (a, b) percentiles, the rate model and the scaling together. The interface GMMs are small on the northern coast (±1–5 %) and grow inland and in the south (±9–14 % at Talca, Puerto Montt, Pucón).
    - Arica, Iquique, Calama, Santiago: in-slab and interface share the range; at Calama the in-slab GMMs and in-slab (a, b) are about equal (±8–9 %).
    - Hornopirén to Puerto Williams: the crustal source branches (method, ψ, scaling: −6 to −24 / +10 to +20 %) are larger than the crustal GMMs (±5–9 %).
  - Why the three interface GMMs agree at Los Vilos and Fray Jorge 24 km E (checked 11 Dec, Pablo asked):
    - Zhao16 decays faster with distance than Parker20 and AG20, so the models cross.
    - Interface hazard alone, PGA 475 yr (haz-08 interface tree, each GMM alone; `trials/tree_range_split/if_gmm.py`), against the interface mean distance of haz-11:

      | Interface mean distance | Sites | Zhao16 against Parker20 |
      |---|---|---|
      | 26–27 km | Huasco coast, Fray Jorge coast, Mejillones | +17 to +29 % |
      | 36–37 km | Los Vilos, Fray Jorge 24 km E, Chañaral, Valparaíso, Antofagasta, Concepción, La Serena | +5 to +11 % (La Serena, Mw 8.87: −2 %) |
      | 47–49 km | Iquique, Ovalle, Valdivia | −3 to −9 % |
      | 57–71 km | Copiapó, Talca, Arica, Puerto Montt | −16 to −25 % |
      | 78–121 km | Santiago, Hornopirén, Calama, Pucón | −36 to −49 % |

    - At Los Vilos the interface hazard comes from about Mw 8.8 at 37 km, near the crossing. The three models give 0.84 (Parker20), 0.85 (AG20) and 0.89 g (Zhao16), a 5 % spread. With the in-slab carrying half the hazard, the total moves less than 1 %. Fray Jorge 24 km E: 36 km, 8 %.
    - The models alone (`trials/tree_range_split/if_gmm_distance.py`, Mw 8.75, Vs30 800, a simple rupture geometry): the Zhao16 / Parker20 median ratio is 1.26 at 26 km, 1 at 40 km and 0.52 at 110 km. Zhao16's σ is smaller (0.67 against 0.79 at 37 km), so at 1.5 σ the crossing moves to 29 km. The hazard, over all magnitudes, distances and ε, crosses at about 40–45 km.
    - The same crossing makes the interface GMM branch large where the distance is far from about 40 km: on the coast (Zhao16 high) and inland and in the south (Zhao16 low: Santiago, Talca, Puerto Montt, Pucón).
  - Not checked: why the master units move Los Vilos by only −1 %.

### Outputs (run ids, paths)
- `src/psha9/hazard/figs.py` (the bold marking).
- `trials/tornado_tree_levels/`: `tornado/`, `tornado_full/` (25 sites, png and pdf), `tornado_matrix.png`, `.pdf` and `.csv`, from haz-12's table (trial, not used).
- `trials/tree_range_split/`: `split.py`, `split.csv`, `fig.py`, `split.png`; `if_gmm.py`, `if_gmm.csv`, `if_gmm_distance.py`, `if_gmm_distance.csv`, `if_gmm_distance.png` (trial, not used).

### Figures to look at (paths, and what to compare with)
- `trials/tornado_tree_levels/tornado_full/<site>.png` against `runs/hazard/haz-12/figs/tornado_full/<site>.png` (the same numbers, the model in bold).
- `trials/tree_range_split/split.png`: per site, the tree 5–95 % (grey) against each family's GMMs alone (left) and source branches alone (right).

### Decisions with Pablo
- "I want the tornado bolded by the choices we made and those contained in the LT" (11 Dec).
- Thingbaijam stays a tornado row, not bold (11 Dec: "nono, dont worry", after the check that it is out of the tree in every result; D-IF-05, D-IF-16 unchanged).

### Defaults taken
- Bold drawn as a stroke in the text colour: matplotlib on pansito registers every Ubuntu file at weight 400, so `fontweight="bold"` draws regular (the family headers the ported code sets in bold were never bold either).
- A tree level's option is a branch when its source files are those of tree paths (crustal rows and tree paths have different ids, the same files).
- The in-slab "(a, b) set" in bold (it is the tree's three percentiles).
- The figures redrawn into `trials/`, not into haz-12 (a run is not edited).
- The range split on haz-08's trees (the decided model; haz-12 ran rows only); "the rest at the mean" = each other family's mean curve.

### Questions for Pablo
- None.

### Requests for other sessions
- FIG: the bold rule for the paper and supplement tornado; `docs/FIGURE_STYLE.md`, full and reduced tornado: "bold: logic-tree levels, their branches, and the option the model fixes on the other source levels".
- Orchestrator (DECISIONS, D-IF-16): Thingbaijam kept as a plain tornado row (Pablo, 11 Dec).

### Learnings (proposed lines)
- matplotlib on pansito finds no bold Ubuntu weight (every file at 400): `fontweight="bold"` draws regular without a warning in the figure; check `font_manager.findfont` or use a stroke.
- A tornado level of the tree can hold options outside the tree (Thingbaijam, the (a, b) set); mark the branches by their source files, not by the level.
- With two equally weighted models far apart, the tree's fractiles are two clusters: the 5–95 % brackets them and the median falls between.

### Wrap-up (11 Dec, Pablo: "you can start copying ... After tests are done for disagg, we can start commiting. We can also delete unused/old/stale oq databases in rs80")
- Hazard tests: `tests/test_hazard.py` 11 passed; new `tests/test_disagg.py`, 4 tests:
  - bins placed on the common grid keep their rates and centres;
  - edges off the grid are refused;
  - the summary statistics of a known matrix;
  - `collect` adds the crustal parts by their shares, reads an in-slab job with no source in range as zero, sums the total, and leaves out a site with a job not pulled.

  All 15 pass.
- `disagg.place` now refuses a load whose bin edges are not on the common grid (before, it would have shifted it without warning). haz-11 passes the check: 171 groups, 684 rows, as before.
- Copied to pansito: haz-10's datastore (200 MB; log `runs/hazard/haz-10/pull_rs80_calcs.log`) and haz-09's 47 grid datastores (7.5 GB, from rs28 via rs80; log `runs/hazard/haz-09/pull_rs80_calcs.log`), with rs80's finished `build.json`. Their datastore paths are relative (`../../calcs/<host>/`) and resolve here.
- rs80 inventory:
  - `~/oqdata/psha9`: 270 datastores, 31.9 GB. 267 are on pansito at the same size (haz-08 17, haz-10 1, haz-11 245, haz-12 4). The other 3 are haz-11 in-slab jobs at Punta Arenas and Puerto Williams (calcs 75, 110, 112) that no job uses: those jobs count as no source in range. There are also 40 leftover `_tmp.hdf5` files (0.35 GB).
  - `~/psha_chile9/runs/hazard/haz-11` (27 GB) is the same as pansito's apart from table timestamps.
  - The top-level `~/oqdata` (calc_32, calc_34 and its db) belongs to other projects (Lacq, ESHM20, the NB research, pattern sensitivity) and is not touched.

- rs80 clean-up (Pablo, 11 Dec: "Yes, delete them"), after checking that no OpenQuake job ran there: the 310 `calc_*.hdf5` of `~/oqdata/psha9` (32.2 GB with the temporary files) and `~/psha_chile9/runs/hazard/haz-11` (27 GB) deleted; `~/oqdata/psha9/db.sqlite3` kept, so calculation numbers keep rising. pansito now holds the only copy of rs80's psha9 datastores; rs1 and rs28 keep the ones they ran.

- haz-09's copy finished at 16:12 (47 datastores, 7.8 GB). It has no size differences against rs80, and every job finds its datastore here; `tree_is_c12` has none because no in-slab source is in range (zero hazard). After that check, `~/psha_chile9/runs/hazard/haz-09` was deleted on rs80. Left on rs80: the haz-08, haz-10 and haz-12 folders (1.1 GB) and the source runs.

### Left to do
- Nothing.
