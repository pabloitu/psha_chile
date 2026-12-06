# IN-SLAB: area, rate pattern, depth model, nodal planes and the point sources

Method note for the final in-slab sources `runs/inslab/is-06` (6 Dec 2026), built on `stats-13` / `cat-27` / `data-09`. The NonLinLoc and ± 20 km band rows are built from `stats-14` / `cat-29` and `stats-15` / `cat-30`. Rules: D-IS-01 to D-IS-13 and the in-slab parts of D-STA-05, 07, 10, 13, D-LT-08, D-LT-09 in `orchestration/DECISIONS.md`. Settings: `config/inslab.yaml` and the `inslab` block of `config/model.yaml`. Code: `src/psha9/inslab/` (`build.py`, `smooth.py`, `common.py`). The fits, the depth model's events and the nodal planes are STATS's (`docs/methods/STATS.md`).

## 1. Method

### Area and sub-classes
The in-slab sources sit on a 0.1° grid inside the in-slab area of DATA (D-IS-11): the Slab2 surface, including under the flat slab, and south of 44.27° S the edge–60 km band. That gives 17 890 cells (`stats-13/depth_cells.csv`). Events east of the area, and deep-focus events below 300 km, enter no fit and no source.

The catalogue gives every event a class weight and, inside the in-slab class, a sub-class (`docs/methods/CLASSIFICATION.md`):
- **shallow**: the slab top at the epicentre at most 50 km deep;
- **intermediate**: the slab top deeper than 50 km;
- **the Jujuy nest**: a region of 0.8° around 66.9° W, 24.0° S.

Each sub-class has its own fit in STATS (D-IS-08): b, the rate above Mw 5.0, and Mmax (the largest weight-1 event + 0.2, historical events included). The rates come from the full catalogue, with the three (a, b) branches of the covariance of whole sequences (D-IS-09, D-STA-07). In `stats-13`, tapered:

| sub-class | b | N(≥ 5) / yr | N(≥ 7) / yr | N(≥ 8) / yr | Mmax (event) | corner |
|---|---|---|---|---|---|---|
| shallow | 1.139 | 8.774 | 0.0433 | 0.0004 | 7.9 (1913, Mw 7.7) | 7.73 |
| intermediate | 1.177 | 25.499 | 0.1104 | 0.0036 | 8.2 (1950, Mw 8.0) | 8.04 |
| Jujuy nest | 1.208 | 3.460 | 0.0093 | 0 | 7.4 | 7.25 |

Mmax of the shallow sub-class fell from 8.2 to 7.9 at the base update: Santiago 1647 moved from Cabello's offshore point to Santiago and became intermediate at 97 km (D-CAT-27).

### Rate pattern
The pattern is read from the complete, declustered events of Mw ≥ 5.0. Nearest-neighbour declustering is the reference (D-STA-13); the three window methods (Gardner–Knopoff, Grünthal, Uhrhammer) are tornado rows.

Each event enters with its sub-class weight w, divided by the time over which an event of its size is complete: w / (t_end − T_c(m)) (D-IS-03). T_c comes from the margin's full completeness table, historical steps included, so a large event that happened is never missing from the map. This holds although the in-slab fits themselves start in 1964 (D-STA-05). The largest single event takes at most 16 % of the in-slab rate within 100 km of a city (Pucón; Concepción 10 %; Report IS_01).

Each event's weight is spread over the cells by the adaptive kernel of Helmstetter et al. (helmstetter_2007):
- K = 1 / (r² + h²)^p;
- h is the epicentral distance to the n-th nearest event of the same set, at least a floor;
- cells farther than 500 km get nothing;
- every event's kernel is normalised to its weight.

The kernel is **n 7, power 2.0, floor 2.5 km** for every sub-class, every pattern option and the depth model (D-IS-01).
- **The floor** is half the epicentral error of the in-slab Mw ≥ 5 events (about 5 km, the EHB median semi-minor axis). It only avoids singularities between events within each other's location error; it is not fitted. This is how helmstetter_2006 (p. 91) and werner_2011 (p. 1631) use it. At n 3 it binds for 0.1 % of events.
- **n and power** come from the information gain per earthquake of the spatial forecast against a spatially uniform one, IG = (LL − LL_unif) / N_target (helmstetter_2007 eq. 9; werner_2011 eq. 9, p. 1634). It is computed on one surface over n (1–300) and power (1.05–30, plus a Gaussian kernel):
  - learning on the pooled shallow and intermediate events of 1964–2010;
  - targets: the Mw ≥ 6 events from 2010, 86 targets.
- **The surface** has one maximum, at power 2.0, n 7 (IG 0.799 nats).
  - Above it a flat ridge, where the kernel tends to a Gaussian of width about h/√(2p): power 1.5 at n 3 gives 0.784, the Gaussian at n 7 0.784, power 30 at n 200 0.762.
  - Every power's best lies inside the 95 % interval of the maximum, so the data separate the kernels weakly; the peak was taken (Pablo, 5 Dec: "build the map using n=7 and p=2").
- **Against the old kernel** (n 3, power 1.5, floor 5 km): within 50 km of the coastal sites the in-slab rate is +0–6 %, the cell-ratio median 0.97 (Report IS_05).

The calibration by the S-test log-likelihood (training before 2010, test after) is still computed and written to `tables/calibration.csv`, but n is fixed at 7 (`pattern.calibration.n_fixed`).

**Shallow and intermediate together** (D-IS-02). The two sub-classes are each smoothed over all in-slab cells, each pattern is scaled to its own fit, and the two are added. The nest is smoothed over its own region and scaled to its own fit.
- Against one pooled pattern with the summed fits, the "together" model keeps the observed share of the rate over the shallow area: 25.3 % observed, 25.3 % together, 22.4 % pooled. Declustering removes 18 % of the shallow rate and only 4 % of the intermediate (stats-11 base).
- The two score alike on large targets.
- North of 30° S the model's rate of Mw ≥ 6.5 equals the observed one: 0.095 against 0.092 per year.
- Over the whole slab the fits sit about 18 % below the observed rate at Mw ≥ 6.5. This is the known pre-1964 and shape limitation (D-STA-05, D-STA-16), not reopened.

### Depth model
For each cell, the in-slab zone runs from the Slab2 top to the top + f × thickness. f is the fraction of the slab thickness that holds 95 % of the in-slab weight (D-IS-04), from our catalogue's depths since 1990: f = 0.4387 in `stats-13`.
- The zone is cut into three equal slices.
- Each slice's weight is the share of events in it, smoothed over the cells with the same kernel as the pattern (n 7, power 2.0, floor 2.5 km). IS applies the kernel to STATS's events and grid (`build.depth`); the STATS table itself uses a fixed 25-neighbour kernel and is not what the sources read.
- Each slice's hypocentre is the median depth of its events (the slice middle with fewer than 5 events).
- Events above the top count in the top slice.
- Riedel-Hornig et al. (2026) depths are used only for checks (Pablo, 20 Nov).
- In the NonLinLoc and band rows the fraction is 0.454 and 0.444.

### Nodal planes
The planes come from STATS (D-IS-07): the two largest mechanism types of each sub-class (each ≥ 10 %); one plane per type, the east-dipping plane of the best double couple of the type's summed moment tensor.

| sub-class | planes (strike/dip/rake, weight) |
|---|---|
| shallow | normal 0/65/−100 (0.51); reverse 355/35/80 (0.49) |
| intermediate | normal 350/65/−90 (0.84); strike-slip 330/80/−130 (0.16) |
| Jujuy nest | normal 350/65/−100 (1.0) |

A cell carries the shallow planes when its slab top is at most 50 km, otherwise the intermediate planes (`sources.shallow_top`). This is the boundary that defines the sub-classes.

### Sources
One point source per cell carries the sum of the shallow and intermediate rates, with the cell's three hypocentres and weights (D-IS-06). The nest is a separate file of 215 point sources.
- **Magnitude lists:** 0.1 bins from Mw 5.0 (`grid`). The hazard's tornado jobs start at 5.5 through OpenQuake's `minimum_magnitude` (D-HAZ-03).
- **Upper end:** the tapered list ends 0.2 above Mmax, its last bin carrying the rate of the line from there up (D-STA-11). The top bin is 8.4 for the slab and 7.6 for the nest.
- **Rupture size:** Strasser et al. (strasser_2010, p. 944, Table 1) intraslab, aspect ratio 1 (D-IS-10).
- **Dropped cells:** a cell is dropped below 1e-8 of the branch total unless it lies within 50 km of an Mw ≥ 7 event of in-slab weight ≥ 0.5. In `is-06` no cell is dropped.
- **OpenQuake check:** all 50 files are read by OpenQuake's converter; rates agree with the tables to 3e-7, every weight sums to 1, and no hypocentre lies outside its zone (`is-06_oqcheck.log`).

### Tree and tornado
**The tree** has three paths: the (a, b) percentiles 5 / fit / 95 at weights 0.185 / 0.63 / 0.185 (D-LT-08). Everything else stays at the reference: full-catalogue rates, nearest-neighbour pattern, tapered, pad 0.2, three slices, zone to the STATS fraction, Strasser, the reference catalogue.

**The tornado** has 22 rows, each changing one option of the reference (`nrml/tornado.json`):
- the (a, b) set and its two percentiles;
- the declustered fits of the four algorithms;
- the negative binomial and Poisson uncertainty (against the (a, b) set);
- the three window patterns;
- the shape cut at Mmax;
- pad 0.0 and 0.4;
- one layer at 0.219 of the thickness;
- the lower zone limit at 0.65 of the thickness;
- Allen–Hayes intraslab scaling (allen_hayes_2017);
- the catalogue rows: NonLinLoc depths for Potin (`cat_nll`) and the interface band at ± 20 km (`cat_band20`, a bound);
- `crop_from50`, the CSN's crop (bravo_2026 p. 38).

**The crop row** keeps only hypocentres at 50 km and deeper. Each cell's rates are multiplied by the weight left there and its weights renormalised; 2 721 of 17 890 cells are left empty.
- Within 50 km of the coast it removes 59–64 % of the in-slab rate (Fray Jorge −64 %, Huasco −62 %, Mejillones −60 %, Valparaíso −59 %; Calama 0).
- The shallow sub-class falls from 8.77 to 3.66 per year at Mw ≥ 5.
- Pablo keeps the in-slab above 50 km in the model: "Lo que estamos haciendo nosotros está bien, hay que colocarlas" (D-IS-13). The row shows what the CSN's choice does: "This helps to explain why the huge difference with CSN" (D-LT-09).

**The ± 20 km band row:** −21 to −43 % of the coastal in-slab rate at Mw ≥ 5 (−11 to −37 % at Mw ≥ 6.5). NonLinLoc moves it by +1 to +18 % (Huasco).

No pooled-pattern row and no old-kernel row (Pablo, 5–6 Dec: "no tornado row, keep it as is").

## 2. Rules

### Flags
**Description and code disagree**
1. D-IS-06 says the MFD runs "from Mw 5.5". The `is-06` lists start at 5.0 (`grid.mmin`); 5.5 is the tornado jobs' `minimum_magnitude` (D-HAZ-03), not the source files.
2. D-IS-07 says the planes are "per sub-class". The sources take them per cell, by its slab top (≤ 50 km shallow planes, else intermediate). The shallow rate smoothed into cells deeper than 50 km therefore carries intermediate planes, and the reverse. Not measured.
3. D-IS-04 points to "Tables `stats-11/depth_cells.csv`". The sources use IS's own smoothing of the STATS events (`is-06/tables/depth_cells.csv`). STATS's table, with the 25-neighbour kernel, is a check only; the slice weights differ by a median 0.03, at most 0.38 (`tables/depth_vs_stats.csv`).

**Numbers in DECISIONS that the runs do not reproduce, or that were measured on an earlier base**
4. D-IS-13 cites 2 780 of 17 890 sources dropped by the crop, and the PGA changes of 18–57 %. Those are the `is-04` trial (old kernel, `stats-11`). The `is-06` row empties 2 721 cells; its PGA effect is HAZ's to measure on `haz-08`.
5. D-IS-02 (25.3 % / 22.4 %; 0.095 against 0.092 per year) and D-IS-01 (+0–6 %) were measured on `stats-11` / `cat-23`, not rerun on `stats-13`. The class rates moved only by 1647 (shallow N(≥ 5) −0.04 %), so they are expected to hold. Not checked.
6. D-IS-07 cites `stats-11/npd.csv`. `stats-13` has the same planes and weights.

**Claims resting on citations not read**
- bravo_2026 p. 38 (the CSN's in-slab from 50 km) is read and cited by HAZ and CSN_COMPARISON.
- helmstetter_2007 is held as the HAL preprint (pages are the preprint's); helmstetter_2006 and werner_2011 are held. I did not re-read them for this note: the pages cited are those of Report IS_05.
- strasser_2010 p. 944 Table 1 is marked read in REFERENCES. For allen_hayes_2017 the PDF is held, and no page is cited.

### Table
Rows in review order: first the rules that are not Pablo's (1–8), then his (9–17).

| # | id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|
| 1 | D-IS-11 | Grid 0.1° inside the in-slab area of DATA (Slab2, flat slab included; south of 44.27° S the edge–60 km band); events east of it and deep-focus below 300 km enter nothing | the sources sit where the slab is | inherited (DATA) | `stats-13/depth_cells.csv`; `common.domain` | 17 890 cells |
| 2 | D-IS-12 | STATS makes every table from the catalogue; IS builds the sources | one place for each step | orchestrator | `common.fit`, `common.planes`; `stats-13` | not measured |
| 3 | D-IS-04 | Zone top to top + 0.439 × thickness; three equal slices; shares smoothed with the pattern kernel; hypocentre the slice median; catalogue depths since 1990 | the slab's own seismogenic thickness | inherited (psha_chile8); catalogue only Pablo (20 Nov: "Our catalog will be used for depths") | `build.depth`; `stats/depth.py:model`; `config/stats.yaml` `depth` | zone fraction 0.4387 (NonLinLoc 0.4543) |
| 4 | D-IS-06 | One point source per cell, shallow + intermediate summed, the cell's three hypocentres; nest separate; drop below 1e-8 of the total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5 | few sources, no loss of large-event cells | session default (IS_01) | `build.write`; `sources.drop`, `sources.guard` | no cell dropped in `is-06` |
| 5 | D-IS-07 | Nodal planes: two largest types per sub-class (≥ 10 %), the east-dipping best double couple of the summed tensor; per cell by slab top ≤ 50 km | the mechanisms of each sub-class | STATS rule, Pablo on the method ("no ACE, just our current method (referenced)") | `common.planes`; `build.write` (`shallow_top`) | not measured |
| 6 | D-IS-10 | Strasser intraslab, aspect 1; Allen–Hayes a tornado row | the published intraslab scaling | session default | `sources.msr`, `msr_alt`, `aspect` | tornado row `msr_AllenHayesIntraslab` |
| 7 | D-IS-05 | Tornado rows: one layer at 0.219, lower limit 0.65 × thickness, Allen–Hayes, declustered rates | the depth and size choices measured | session default; kept as rows (D-LT-08) | `config/model.yaml` `inslab.tornado` | HAZ, `haz-02` / `haz-08` |
| 8 | — | Lists in 0.1 bins from Mw 5.0; tapered list ends Mmax + 0.2 with the tail rate in its last bin | the shape of D-STA-11 | inherited (STATS) | `grid`; `fits.taper_end`; `common.mfd` | slab top bin 8.4, nest 7.6 |
| 9 | D-IS-01 | Kernel n 7, power 2.0, floor 2.5 km for every sub-class, pattern option and the depth model | peak of the information gain over n and power; floor half the location error | Pablo, 5 Dec: "build the map using n=7 and p=2"; floor "just a way to avoid singularities" | `pattern.kernel`; `pattern.calibration.n_fixed`; `smooth.field`, `bandwidth` | +0–6 % within 50 km of the coast (stats-11) |
| 10 | D-IS-02 | Shallow and intermediate smoothed over all in-slab cells, each scaled to its fit, added; the nest on its region | keeps each sub-class's observed share | Pablo, 5 Dec (together kept; pooled not a row) | `common.domain`; `build.patterns`, `write` | pooled: −11 % of the rate off the shallow slab |
| 11 | D-IS-03 | Pattern events as w / (t_end − T_c(m)), T_c from the full table with the historical steps | a large event that happened is never missing | Pablo, 27 Nov: "Keep them" | `build.events`, `sel` | largest single event ≤ 16 % within 100 km of a city |
| 12 | D-STA-13 | Nearest-neighbour pattern the reference; window patterns tornado rows | the declustering of the rate convention | Pablo, 1 Dec (no verbatim words for the in-slab) | `pattern.patterns`, `reference` | HAZ rows `pattern_*` |
| 13 | D-IS-08 | Mmax by D-STA-10 (largest weight-1 event + 0.2), historical events included; b each sub-class's own | different stress states | STATS rule (Pablo, D-STA-10) | `stats-13/fits.csv` | shallow 7.9 (1647 moved) |
| 14 | D-IS-09 | Rates from the full catalogue only; the three (a, b) branches 0.185 / 0.63 / 0.185 the tree | χ μ A v counts all slip; the covariance carries the spread | Pablo (D-STA-07, D-LT-08) | `fits.ab`; `config/model.yaml` `inslab.tree` | tree of three paths |
| 15 | D-IS-13 | In-slab above 50 km kept; the CSN's crop a tornado row `crop_from50` | the in-slab above 50 km is real; the row explains the CSN difference | Pablo, 4 Dec: "hay que colocarlas. Sí o sí"; 6 Dec: "This helps to explain why the huge difference with CSN" | `config/model.yaml` `inslab.tornado.crop`; `build.hypo` | coast −59 to −64 % of the in-slab rate within 50 km |
| 16 | D-LT-09 | Catalogue rows NonLinLoc (`stats-14`) and band ± 20 km (`stats-15`, a bound) | the catalogue's two open choices | Pablo, 6 Dec: "20km buffer is insanely generous" (row as a bound) | `config/inslab.yaml` `catalogues`; `common.runs` | coast +1 to +18 % (NonLinLoc), −21 to −43 % (band) |
| 17 | D-LT-09 | No pooled row, no old-kernel row | both inside the noise of the surface | Pablo, 5–6 Dec: "no tornado row, keep it as is" | `config/model.yaml` | — |

## 3. Tried and not used
- The in-slab kernel n set by a floor of 5 neighbours (n 3, then n 7): `TRIED_AND_DROPPED.md` entry 65.
- Historical events left out of the pattern: entry 66.
- Window-declustered patterns as branches: entry 67.
- The one-layer depth model and the other small levels as branches: entry 68.
- The kernel n 3, power 1.5, floor 5 km (and as a tornado row): entry 69.
- A bandwidth floor chosen by the score: entry 70.
- One pooled pattern for shallow and intermediate: entry 71.
- Riedel-Hornig depths for the depth model: entry 45.
- In-slab rates from 1905 or over the whole table: entry 37.
- Cropping the in-slab at 50 km as the model: entry 112 (kept as a tornado row).

## 4. Review with Pablo
