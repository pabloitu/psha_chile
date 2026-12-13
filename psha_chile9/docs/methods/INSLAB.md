# IN-SLAB: area, rate pattern, depth model, nodal planes and the point sources

Method note for the in-slab sources, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03, second pass). **The model is frozen** (DECISIONS, "The model is frozen", Pablo, 13 Dec): every number below is of the frozen runs unless it names another run.
- **Runs behind the numbers:** `runs/inslab/is-08` (11 Dec, tag `final-2026-12`), built on `stats-18` / `cat-35` / `data-11`; the catalogue rows on `stats-19` / `cat-37` (NonLinLoc), `stats-20` / `cat-38` (band ± 20 km) and `stats-21` / `cat-39` (band ± 12.5 km). Hazard sizes are of `haz-18` (25 sites; its in-slab jobs are those of `haz-14`, its total holds the crust of `cr-25`).
- **Against the runs it replaces** (`is-06` on `stats-13`; Report FINAL_01): the fits are equal (b, a, N(≥ 5), N(≥ 7)); the lists end at Mmax, so the rates above Mmax are gone; the (a, b) pairs are read from STATS (rows within 0.12 %); the row `cat_band125` is new. In-slab hazard at the 25 sites: −0.79 to −0.03 % (`haz-14` against `haz-08`).
  - One side effect in the catalogue: the depth correction of 1936-07-13 (80 → 60 km) changed the offset of Abe's body-wave magnitudes, and 31 deep events of 1909–1971 gained 0.02 (five cross a rounding step). The fits are equal; it is inside the 0.8 % above (Report FINAL_01, item 7).
- **The catalogue behind the fits** went through two blind audits after the final run (`orchestration/AUDIT_MATCH.md`, `AUDIT_MW.md`; not read by me, as DECISIONS reports them): no error that changes a fitted rate. What they led to is under "After the freeze".
- **Rules:** D-IS-01 to D-IS-13, the in-slab parts of D-STA-05, 07, 10, 11, 13, D-LT-08, D-LT-09, and the top blocks of `orchestration/DECISIONS.md` (11 and 13 Dec; they win over the entries below them).
- **Settings:** `config/inslab.yaml` and the `inslab` block of `config/model.yaml`.
- **Code:** `src/psha9/inslab/` (`build.py`, `smooth.py`, `common.py`).
- **The fits, the depth model's events and the nodal planes** are STATS's (`docs/methods/STATS.md`).
- **Origin of every method.** Each rule of the table in section 2 carries one tag, and each part of section 1 ends with the same tags:
  - *published*: a paper, with key and page, and who read the page ("read" alone means read by this session, 11 Dec);
  - *ours, approved*: our choice, with Pablo's words and date;
  - *ours, not approved*: our choice with no words of Pablo. On 13 Dec Pablo went through these (DECISIONS, "The rules not yet approved"); none is left in this note.

## 1. Method

### Area and sub-classes
The in-slab sources sit on a 0.1° grid inside the in-slab area of DATA (D-IS-11): the Slab2 surface, including under the flat slab, and south of 44.27° S the edge–60 km band. That gives 17 890 cells (`stats-18/depth_cells.csv`). Events east of the area, and deep-focus events below 300 km, enter no fit and no source.

The catalogue gives every event a class weight and, inside the in-slab class, a sub-class (`docs/methods/CLASSIFICATION.md`):
- **shallow**: the slab top at the epicentre at most 50 km deep;
- **intermediate**: the slab top deeper than 50 km;
- **the Jujuy nest**: a region of 0.8° around 66.9° W, 24.0° S.

Each sub-class has its own fit in STATS (D-IS-08): b, the rate above Mw 5.0, and Mmax (the largest weight-1 event + 0.2, historical events included). The rates come from the full catalogue (D-IS-09, D-STA-07). In `stats-18`, tapered (equal to `stats-13` in every digit shown):

| sub-class | b | N(≥ 5) / yr | N(≥ 7) / yr | N(≥ 8) / yr | Mmax (event) | corner |
|---|---|---|---|---|---|---|
| shallow | 1.139 | 8.774 | 0.0433 | 0.0004 | 7.9 (1913, Mw 7.7) | 7.73 |
| intermediate | 1.177 | 25.499 | 0.1104 | 0.0036 | 8.2 (1950, Mw 8.0) | 8.04 |
| Jujuy nest | 1.208 | 3.460 | 0.0093 | 0 | 7.4 | 7.25 |

Mmax of the shallow sub-class fell from 8.2 to 7.9 at the base update: Santiago 1647 moved from Cabello's offshore point to Santiago and became intermediate at 97 km (D-CAT-27).

- **Completeness** is read on all events inside the in-slab area, one table for the three sub-classes: Mw 5.0 from 1990, 5.1 from 1964 (STATS's rule; Pablo, 13 Dec: "es un supuesto razonable", with his caveat to state: "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz").
- **The fits sit below the observed rate of the large events, and are kept** (Pablo, 11 Dec, on the questions of the review: "The rest yes"; DECISIONS: "fits kept, the shortfall stated in the in-slab note and the paper"). Measured in Report IS_05 on `stats-11`. The frozen runs do not repeat that measurement; the one number `stats-18` holds agrees with it: inside the table the intermediate fit expects 6.9 events of Mw ≥ 7 and the record holds 10.7 (0.110 against 0.170 per year; inside the 5–95 % band of the check). As measured on `stats-11`:
  - Mw ≥ 6.5, the whole slab: 0.606 per year fitted against 0.735 observed (−18 %), below the 90 % interval of the plain observed rate (0.736–0.908);
  - by area: slab top ≥ 50 km 0.440 against 0.538; shallow south of 30° S 0.071 against 0.105; shallow north of 30° S 0.095 against 0.092. The northern coast is the one place where the model equals the record;
  - intermediate, Mw ≥ 7: 0.110 against 0.170.
  - The reasons known: the fits start in 1964 and the record before it holds more large intermediate events (D-STA-05, D-STA-16), and one tapered line per sub-class.
  - **Stated in the paper, no change** (DECISIONS, 13 Dec, in its words): "The in-slab Mw ≥ 7 of 1971 (Astiz and Kanamori 1986 moment; Abe mB rule) against ISC-GEM proxies: kept, documented." The detail is CATALOGUE's (`docs/methods/CATALOGUE.md`, AUDIT_MW); not read by me.
- *Origin.* Area and grid: ours, approved by attribution (rule 1). The fits are STATS's (tags in `STATS.md`); Mmax and own b: ours, approved by attribution (rule 14).

### The (a, b) branches
The tree is three (a, b) pairs per sub-class (D-IS-09): the fit, and the pairs at the 5th and 95th percentile of the rate at a controlling magnitude, weights 0.185 / 0.63 / 0.185.
- **The pairs are STATS's.** STATS computes them for every unit and writes them into its fit table; this stage reads them, as the interface does (`common.ab_variant`; since 11 Dec, first in `is-08`). A STATS run of before 11 Dec has no in-slab pairs and stops the build.
- **The controlling magnitude** is 8.8, at most Mmax − 0.3 (`config/stats.yaml` `fit.ab`). For the in-slab it is always Mmax − 0.3: 7.6, 7.9 and 7.1. The 0.3 has no reference.
- **The weights** are the extended Pearson–Tukey weights (keefer_bodily_1983 p. 598, eq. 15, read), there for the 5 %, 50 % and 95 % fractiles of one variable. Ours differ: the middle point is the fit, not the median, and a pair (a, b) is moved along its covariance.
- **The pairs, tapered line** (`stats-18`, `fits.csv`; equal to the dry run of 11 Dec):

  | sub-class | controlling Mw | fit: a, b | 5th: a, b | 95th: a, b |
  |---|---|---|---|---|
  | shallow | 7.6 | 6.581, 1.139 | 6.946, 1.214 | 6.217, 1.065 |
  | intermediate | 7.9 | 7.232, 1.177 | 7.474, 1.226 | 6.990, 1.127 |
  | Jujuy nest | 7.1 | 6.521, 1.208 | 7.299, 1.367 | 5.743, 1.050 |

  In `is-06` the pairs were computed in this stage from the covariance printed at five decimals: a within 0.0010, b within 0.0001, any bin rate within 0.13 % of the table above.
  - In the lists of `is-08` (`tables/rates.csv`): N(≥ 7) of the slab (shallow + intermediate) is 0.118 / 0.154 / 0.201 per year at the 5th / fit / 95th; N(≥ 5) moves by ± 0.6 %.
- **The other two ways of measuring the spread** (negative binomial, Poisson covariance) are tornado rows.
- *Origin.* The weights: published, differs (rule 16). The use on (a, b), and the tree of three paths: ours, approved (rule 16).

### Rate pattern
The pattern is read from the complete, declustered events of Mw ≥ 5.0. Nearest-neighbour declustering is the reference (D-STA-13); the three window methods (Gardner–Knopoff, Grünthal, Uhrhammer) are tornado rows.

Each event enters with its sub-class weight w, divided by the time over which an event of its size is complete: w / (t_end − T_c(m)) (D-IS-03). T_c comes from the margin's full completeness table, historical steps included, so a large event that happened is never missing from the map. This holds although the in-slab fits themselves start in 1964 (D-STA-05). The largest single event takes at most 16 % of the in-slab rate within 100 km of a city (Pucón; Concepción 10 %; Report IS_01). The weighting by completeness years is ours: on the page of helmstetter_2007 read (preprint, PDF p. 4) completeness is handled in space, not by years.

Each event's weight is spread over the cells by the adaptive kernel of Helmstetter et al. (helmstetter_2007 preprint, PDF p. 4, eq. 1, read):
- K = 1 / (r² + h²)^p;
- h is the epicentral distance to the n-th nearest event of the same set, at least a floor;
- cells farther than 500 km get nothing;
- every event's kernel is normalised to its weight over the in-slab cells, so an event at the edge of the area loses nothing outside it.

The kernel is **n 7, power 2.0, floor 2.5 km** for every sub-class, every pattern option and the depth model (D-IS-01).
- **What the paper has, and how ours differs.** The paper: exponent 1.5, h at least 0.5 km "to account for location accuracy", n chosen by the score of the forecast on later events. Ours: the power is fitted as well (2.0); the floor is 2.5 km; the weight stays inside the in-slab cells within 500 km; the events are weighted as rates.
- **The floor** is half the epicentral error of the in-slab Mw ≥ 5 events (about 5 km, the EHB median semi-minor axis, a number of Report IS_05 that the pipeline does not recompute). It only avoids singularities between events within each other's location error; it is not fitted. helmstetter_2006 (p. 91, read) and werner_2011 (p. 1631, read) fix 0.5 km for the same reason. At n 3 it binds for 0.1 % of events.
- **n and power** come from the information gain per earthquake of the spatial forecast against a spatially uniform one, IG = (LL − LL_unif) / N_target (helmstetter_2007 eq. 9, preprint p. 5, read; werner_2011 eq. 9, p. 1634, cited from Report IS_05, that page not read by me). It is computed on one surface over n (1–300) and power (1.05–30, plus a Gaussian kernel):
  - learning on the pooled shallow and intermediate events of 1964–2010;
  - targets: the Mw ≥ 6 events from 2010, 86 targets.
- **The surface** has one maximum on its grid, at power 2.0, n 7 (IG 0.799 nats).
  - Above it a flat ridge, where the kernel tends to a Gaussian of width about h/√(2p): power 1.5 at n 3 gives 0.784, the Gaussian at n 7 0.784, power 30 at n 200 0.762.
  - Every power's best lies inside the 95 % interval of the maximum, so the data separate the kernels weakly; the peak was taken (Pablo, 5 Dec: "build the map using n=7 and p=2").
  - The grid is coarse near the peak (n 5, 7, 10; power 1.75, 2.0, 2.5; the top cells within 0.005 nats). The surface is on the pooled pattern; the model keeps two patterns.
- **Against the old kernel** (n 3, power 1.5, floor 5 km): within 50 km of the coastal sites the in-slab rate is +0–6 %, the cell-ratio median 0.97 (Report IS_05, `stats-11`).
- **The 500 km reach and the normalisation inside the area** are a modelling choice (DECISIONS, 11 Dec), inherited from the psha_chile7 code; their effect is not measured.
- **No uniform mixture** in the pattern (attributed to Pablo, 4 Dec, in IS.md; no quote).

The calibration by the S-test log-likelihood (training before 2010, test after) is still computed in `is-08` and written to `tables/calibration*.csv` and `kernel_n*.csv`, but n is fixed at 7 (`pattern.calibration.n_fixed`). It is a leftover of a dropped method. It goes out at the clean-up (Pablo, 13 Dec: "Si no se ocupa, entonces la sacamos en la limpieza"): after the freeze, no source changes.

**Shallow and intermediate together** (D-IS-02). The two sub-classes are each smoothed over all in-slab cells, each pattern is scaled to its own fit, and the two are added. The nest is smoothed over its own region and scaled to its own fit.
- Against one pooled pattern with the summed fits, the "together" model keeps the observed share of the rate over the shallow area: 25.3 % observed, 25.3 % together, 22.4 % pooled. Declustering removes 18 % of the shallow rate and only 4 % of the intermediate (`stats-11` base).
- The two score alike on large targets.
- **The pattern shifts the shallow rate north.** Against the observed rate of Mw ≥ 5 over the shallow area, the pattern holds +9 % north of 30° S (4.98 against 4.57 per year) and −10 % south of it (3.70–3.77 against 4.15). The reason given in Report IS_05, that the southern shallow area holds more aftershocks, which the declustered pattern does not see, is "likely" and was not checked. At Mw ≥ 6.5 the north equals the record (0.095 against 0.092). Numbers of `stats-11`.
  - **Checked on the frozen runs** (13 Dec; Pablo: "es un gran problema porque ese 9% al norte está inflando Huasco ... Sería bueno revisar"; DECISIONS: "the check is of the pattern against the data; the value at Huasco is not the criterion"). Trial, not used: `trials/pattern_shift/` (`shift.py`, `shift.log`, `shift.png`), read-only on `is-08`, `stats-18`, `cat-35`, `haz-18`. Observed = the full catalogue, complete from 1964, Mw ≥ 5, with the magnitude-error count of the fit; its 90 % interval from resampling whole sequences. Model = each sub-class pattern × its fitted N(≥ 5).
    - **The shift is there, as measured before.** Shallow area (Slab2 top < 50 km) north of 30° S: 4.99 per year against 4.57 observed (+9 %; observed 4.16–5.00). South: 3.74 against 4.14 (−10 %; 3.37–5.20). Deeper than 50 km: 21.28 against 21.17 north, 4.26 against 4.45 south.
    - **The cause is the declustering, as Report IS_05 supposed.** The pattern is built from the mainshocks (nearest neighbour) and scaled to the full-catalogue rate of its sub-class. So the aftershock rate (19 % of the shallow rate, 4 % of the intermediate) is spread like the mainshocks. Aftershocks are 10 % of the shallow rate north of 30° S and 28 % south of it; a place with few aftershocks receives rate from the places with many.

      | model − observed, % of the observed | shallow area, north | shallow area, south |
      |---|---|---|
      | declustering | +10.2 | −11.7 |
      | kernel, shallow rate leaving the area | −10.7 | −4.7 |
      | kernel, intermediate rate entering it | +9.9 | +5.9 |
      | magnitude-error count, historical periods, fit against data | −0.2 | +0.7 |
      | total | +9.2 | −9.8 |

      The kernel moves 0.5–0.7 events per year across the 50 km contour in each direction and nearly cancels. The fit and the historical events in the pattern are not causes.
    - **Against the data by 2° bands of the shallow area:** the model is inside the 90 % interval of the observed rate in 14 of 15 bands. The exception is 28–30° S, Huasco's band: 1.73 against 1.49 (1.26–1.73), +16 %, at the upper end. From 32 to 38° S the model is 16–36 % below the observed, inside intervals that are wide because few sequences hold most of the rate. With the three window declusterings the shift is larger (north 5.06–5.24 against 4.57).
    - **At the two sites** (in-slab N(≥ 5) per year within the distance of the site):

      | site | within | events | observed (90 %) | model | model / observed |
      |---|---|---|---|---|---|
      | Huasco coast | 30 km | 19 | 0.179 (0.106–0.261) | 0.171 | 0.96 (0.66–1.61) |
      | | 50 km | 38 | 0.367 (0.257–0.481) | 0.428 | 1.17 (0.89–1.67) |
      | | 100 km | 131 | 1.270 (1.051–1.496) | 1.436 | 1.13 (0.96–1.37) |
      | Fray Jorge coast | 30 km | 48 | 0.168 (0.103–0.237) | 0.189 | 1.13 (0.80–1.83) |
      | | 50 km | 105 | 0.443 (0.321–0.569) | 0.460 | 1.04 (0.81–1.43) |
      | | 100 km | 234 | 1.269 (1.042–1.502) | 1.331 | 1.05 (0.89–1.28) |

      Around Huasco nearly every event is a mainshock (aftershocks are 2 % of the shallow rate within 100 km), so the declustering term alone is +19 % there; within 30–50 km the kernel takes part of it back. The model is inside the observed interval at every distance.
    - **Size in the hazard, a bound** (PGA at 475 yr; the in-slab rate of the whole family scaled by observed / model of the disc). Huasco coast: in-slab −6.4 % and total −2.3 % with the 50 km disc, −5.1 % and −1.8 % with 100 km, +2.0 % and +0.7 % with 30 km; over the observed interval of the 50 km disc the total runs from −6.5 to +1.9 %. Fray Jorge coast: total −0.6 % (50 km) and −0.8 % (100 km); −5.2 to +3.8 % over the interval. Approximation: each family's hazard curve as a power law through its 475 and 2475 yr values of `haz-18`; it gives the total within 2 % (1.51 against 1.54 g at Huasco coast) and the in-slab share within 0.6 points. No hazard job was run.
    - **Decided: the pattern stays, and the shift is stated in the note and the paper** (Pablo, 13 Dec, on the question of the report: "Keep and state"). The shift is not an error of the build. It follows from two decisions taken together: rates from the full catalogue (D-STA-07) and the pattern from the declustered one (D-STA-13; Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field"). The session's reasons for keeping it: the size is under the 5 % line, and the observed rate near Huasco (38 events within 50 km) cannot tell the model from the data.

- *Origin.* The kernel's form: published, differs (rule 9). n 7, power 2.0, floor 2.5 km: ours, approved (rule 10). The reach and the normalisation: ours, approved as a modelling choice, no quote (rule 11). Events as rates over their completeness years: ours, approved (rule 13). Together: ours, approved in its outcome; no sentence of Pablo says "keep together" (rule 12). Nearest neighbour as the reference pattern: ours, approved (rule 15).

### Depth model
For each cell, the in-slab zone runs from the Slab2 top to the top + f × thickness. f is the fraction of the slab thickness that holds 95 % of the in-slab weight (D-IS-04), from our catalogue's depths since 1990: f = 0.4387 in `stats-18` (61 540 events; as in `stats-13`).
- The zone is cut into three equal slices. This is how the double seismic zone enters (Pablo, 9 Dec: "goes in as depth distribution, no other alternatives (the 3layer vs single can go in the full tornado)").
- Each slice's weight is the share of events in it, smoothed over the cells with the same kernel as the pattern (n 7, power 2.0, floor 2.5 km). This stage applies the kernel to STATS's events and grid (`build.depth`); the STATS table itself uses a fixed 25-neighbour kernel and is not what the sources read.
- Each slice's hypocentre is the median depth of its events (the slice middle with fewer than 5 events). One event is added to every slice before the shares are taken. Both are STATS's practical choices (DECISIONS, 11 Dec: "The depth-slice smoothing: practical").
- Events above the top count in the top slice.
- Riedel-Hornig et al. (2026) depths are used only for checks (Pablo, 20 Nov).
- In the catalogue rows the fraction is 0.454 (NonLinLoc, `stats-19`), 0.444 (band ± 20 km, `stats-20`) and 0.435 (band ± 12.5 km, `stats-21`). The one-layer row sits at 0.219 of the thickness.
- *Origin.* Ours, approved (rule 3).

### Nodal planes
The planes come from STATS (D-IS-07): the two largest mechanism types of each sub-class (each ≥ 10 %); one plane per type, the east-dipping plane of the best double couple of the type's summed moment tensor (the summation after Kostrov 1974: **not read**, no PDF; see `STATS.md`).

| sub-class | planes (strike/dip/rake, weight) |
|---|---|
| shallow | normal 0/65/−100 (0.51); reverse 355/35/80 (0.49) |
| intermediate | normal 350/65/−90 (0.84); strike-slip 330/80/−130 (0.16) |
| Jujuy nest | normal 350/65/−100 (1.0) |

A cell carries the shallow planes when its slab top is at most 50 km, otherwise the intermediate planes (`sources.shallow_top`). This is the boundary that defines the sub-classes. So shallow rate smoothed into deeper cells carries intermediate planes, and the reverse (flag 5).
- *Origin.* The planes are STATS's (tags in `STATS.md`). Planes by the cell's slab top: ours, approved by attribution (rule 5).

### Sources
One point source per cell carries the sum of the shallow and intermediate rates, with the cell's three hypocentres and weights (D-IS-06). The nest is a separate file of 215 point sources.
- **Magnitude lists:** 0.1 bins from Mw 5.0 (`grid`). The hazard's tornado jobs start at 5.5 through OpenQuake's `minimum_magnitude` (D-HAZ-03).
- **Upper end: the lists end at Mmax**, as the interface lists (DECISIONS, 11 Dec). The last bin, at Mmax, carries the whole rate of the tapered line from there up (D-STA-11). The top bin is 8.2 for the slab and 7.4 for the nest (`is-08`, `tables/drop.csv`).
  - In `is-06` the tapered lists still ran two bins above Mmax (to 8.4 and 7.6), a rule inherited from psha_chile8 with no decision. Against it: every rate N(≥ m) up to Mmax is unchanged; the rate that sat above Mmax (4.1–4.6 × 10⁻⁴ per year per sub-class) is now in the Mmax bin; the moment of a list falls by 2.0–2.1 % (dry test of 11 Dec, `trials/review2/src/inslab_list_end.csv`). In the hazard it is inside the −0.79 to −0.03 % of the in-slab family between `haz-08` and `haz-14` (all changes together; not measured alone).
- **Rupture size:** Strasser et al. intraslab (strasser_etal_2010 p. 945, Table 2, read: log A = −3.225 + 0.890 Mw, σ 0.184; OpenQuake's `StrasserIntraslab` returns it), aspect ratio 1 (D-IS-10).
- **Dropped cells:** a cell is dropped below 1e-8 of the branch total unless it lies within 50 km of an Mw ≥ 7 event of in-slab weight ≥ 0.5. In `is-08` no cell is dropped.
- **OpenQuake check** (`is-08`, `tables/oqcheck.csv`): all 52 files are read by OpenQuake's converter; rates agree with the tables to 2e-7, every weight sums to 1, and no hypocentre lies outside its zone.
- *Origin.* One source per cell and the drop rule: ours, approved by attribution (rule 4). The lists and their end at Mmax: ours, approved (rule 8). Strasser intraslab: published, read; one relation in the tree ours, approved (rule 6).

### Tree and tornado
**The tree** has three paths: the (a, b) percentiles 5 / fit / 95 at weights 0.185 / 0.63 / 0.185 (D-LT-08). Everything else stays at the reference: full-catalogue rates, nearest-neighbour pattern, tapered, pad 0.2, three slices, zone to the STATS fraction, Strasser, the reference catalogue.

**The tornado** has 23 rows with the base row in `is-08` (`is-06` had 22; `cat_band125` is new), each changing one option of the reference (`nrml/tornado.json`):
- the (a, b) set and its two percentiles;
- the declustered fits of the four algorithms;
- the negative binomial and Poisson uncertainty (against the (a, b) set);
- the three window patterns;
- the shape cut at Mmax;
- pad 0.0 and 0.4;
- one layer at 0.219 of the thickness;
- the lower zone limit at 0.65 of the thickness (a value of psha_chile7; no reference);
- Allen–Hayes intraslab scaling (allen_hayes_2017; OpenQuake's class, not compared with a page);
- the catalogue rows: NonLinLoc depths for Potin (`cat_nll`), and the interface band at ± 20 km (`cat_band20`) and at ± 12.5 km (`cat_band125`, new; Pablo, 11 Dec: "tiene que ir en el tornado"), the two bounds of the class band;
- `crop_from50`, the CSN's crop (bravo_2026 p. 38, read: the CSN's in-slab zones run from 50 to 160 km between 15 and 38° S; our row cuts at 50 km at every latitude and keeps our own zone bottom).

**Sizes of the rows** (`haz-18`, PGA at 475 yr, the range over the 23 sites from Arica to Puerto Aysén; Punta Arenas and Puerto Williams have no in-slab source in range). Two numbers per row: the change of the in-slab hazard, and the change of the total of the three families (the number the 10 % line reads). The tornado jobs read the lists from Mw 5.5 (D-HAZ-03).

| row | in-slab, % | total, % |
|---|---|---|
| `ab_p05`, `ab_p95` | −13 to −9, +10 to +16 | −9 to 0, 0 to +10 |
| `ab_set` (the three branches against the fit alone) | +0.4 to +0.9 | 0 to +0.6 |
| `unc_nb`, `unc_poisson` (against `ab_set`) | +0.1 to +0.2, 0 | 0 to +0.1, 0 |
| `rates_declustered` (nearest neighbour) | −2.6 to −0.5 | −0.5 to 0 |
| `rates_gk`, `rates_gk_gruenthal`, `rates_gk_uhrhammer` | +3 to +14, +8 to +23, −4 to +1 | 0 to +14, 0 to +22, 0 to +1 |
| `pattern_gk`, `pattern_gk_gruenthal`, `pattern_gk_uhrhammer` | −16 to +32, −22 to +47, −7 to +13 | −15 to +9, −20 to +6, −6 to +3 |
| `shape_trunc` | −0.1 to +0.2 | 0 to +0.2 |
| `pad_00`, `pad_04` | −3.5 to −0.7, +0.6 to +3.2 | −2.6 to −0.1, +0.1 to +2.1 |
| `layers_one` | −3.6 to +1.7 | −1.8 to +1.1 |
| `lsd_065` | −3.8 to −1.1 | −3.5 to −0.1 |
| `msr_AllenHayesIntraslab` | −6.9 to −2.2 | −4.0 to −0.1 |
| `cat_nll` | −2.6 to +6.0 (Huasco coast) | −1.3 to +2.2 |
| `cat_band20` | −13.1 (Valparaíso) to +5.1 | −3.9 to +0.4 |
| `cat_band125` | −0.5 to +8.3 (Concepción) | −0.2 to +2.9 |
| `crop_from50` | −32 (Concepción) to 0 | −9.0 (Fray Jorge coast) to 0 |

- **Against the 10 % line** (`haz-18`, `tables/verdicts.csv`; total PGA at 475 yr, largest spread at one site): rate convention 22.1 % (Calama), spatial pattern 20.2 % (Calama), the (a, b) percentiles 18.5 % (Calama), the crop 9.0 % (Fray Jorge coast), the catalogue rows 6.1 % (Fray Jorge 24 km E), pad 4.7 %, scaling 4.0 %, lower zone limit 3.5 %, one layer 1.8 %, shape 0.2 %, the way the spread is measured 0.1 %. The tree holds the (a, b) percentiles. The pattern (item 6 of "Chosen after a result") and the rate convention (D-STA-07; Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field") were fixed by Pablo above the line.
- **What the catalogue rows change in the fits** (N(≥ 5) per year of the shallow sub-class; the intermediate stays within 0.3 %): reference 8.77; NonLinLoc 8.98 (+2.4 %); band ± 20 km 6.68 (−24 %); band ± 12.5 km 10.22 (+16 %).

**The crop row** keeps only hypocentres at 50 km and deeper. Each cell's rates are multiplied by the weight left there and its weights renormalised; 2 721 of 17 890 cells are left empty (`is-08`, as `is-06`).
- Within 50 km of the coast it removes 59–64 % of the in-slab rate (Fray Jorge −64 %, Huasco −62 %, Mejillones −60 %, Valparaíso −59 %; Calama 0): measured on `is-06`, not recomputed on `is-08`.
- In the hazard (`haz-18`, in-slab PGA at 475 yr): Concepción −32 %, Fray Jorge coast −30 %, Huasco coast −28 %, Mejillones −25 %, Valparaíso −21 %, Calama 0; of the total at most −9.0 % (Fray Jorge coast; Huasco coast −8.3 %).
- The shallow sub-class falls from 8.77 to 3.66 per year at Mw ≥ 5.
- Pablo keeps the in-slab above 50 km in the model: "Lo que estamos haciendo nosotros está bien, hay que colocarlas" (D-IS-13); 11 Dec: "Inslab goes yes or yes under the coast like we are developing. The CSN crop is only for coauthors tornado."

**The catalogue rows in rates** (within 50 km of the coastal sites, measured on `is-06`, not recomputed on `is-08`): the ± 20 km band −21 to −43 % of the in-slab rate at Mw ≥ 5 (−11 to −37 % at Mw ≥ 6.5); NonLinLoc +1 to +18 % (Huasco). The ± 12.5 km row was not measured that way; its hazard size is in the table above.

No pooled-pattern row and no old-kernel row (Pablo, 5–6 Dec: "no tornado row, keep it as is").

- *Origin.* Ours, approved (rules 7, 16–19).

### Chosen after a result
A record, not a defence: where a value, rule or criterion was set or kept after a result had been seen (REVIEW_AUDIT, `docs/review/AUDIT_after_result.csv`; REVIEW_02 of this stage). Each line: what was seen, then what was chosen.

1. **The kernel changed three times by looking.**
   - 27 Nov: n 5, by the S-test with a floor of five neighbours. The floor decided n, not the data.
   - 27 Nov: n 3, after the test without the floor and after Pablo looked at the fields ("ok, lets do n=3.").
   - 5 Dec: n 7, power 2.0, after Report IS_05, which opened because the pattern was found too sharp, with the in-slab at 1.13 g of Fray Jorge coast's 1.60 g.
   - On the way: a 20 km floor chosen by the score was proposed and withdrawn (it cited papers not read). On four learning windows and leave-one-out, at three target magnitudes, the old kernel (n 3, power 1.5) was best or inside the interval of the best in 45 of 45 panels. The session recommended n 10, power 2.5. The criterion was then narrowed to one surface (pooled events, 1964–2010, Mw ≥ 6 targets). Pablo leaned to power 2 before that surface was computed ("Otherwise, I'm inclined with using p=2 and 1964-2010 just as a sensible choice"); the surface put its grid maximum there.
   - The change did not go the wished way: within 50 km of the coastal sites the in-slab rate is +0 to +6 %.
2. **The fits 18 % below the observed rate at Mw ≥ 6.5** were seen on 5 Dec and left. The stage asked for a STATS check before the next build; the build was made the same day. Kept by Pablo on 11 Dec ("The rest yes").
3. **The north / south shift of the pattern** (+9 % / −10 % at Mw ≥ 5) was seen on 5 Dec and left, with a reason that was not checked. Checked on 13 Dec, after Pablo asked, on the frozen runs: the reason holds.
4. **Two patterns, not one pooled.** Seen: together matches the observed share of the shallow area (25.3 % against 22.4 % pooled). It is also the option with 11 % more rate over the shallow slab (13 % under 26–32° S). Chosen: together, no pooled row.
5. **The historical events kept in the pattern** (27 Nov) once their share was seen: 36 events, 0.7 % of each pattern's weight; the largest single event at most 16 % near a city. "Keep them".
6. **Window-declustered patterns out of the tree** (1 Dec). Seen: in the tornado they moved Calama by −13.7, −17.5 and −5.0 %, and Pablo first said "Branch, both". Then the test of the four patterns: the windows lose to nearest neighbour on the paired information gain. The S-test, the criterion of the old calibration, was set aside for that gain in the same test (nearest neighbour fails the S-test in the windows that hold the Maule aftershocks while it scores highest on the gain).
7. **In-slab above 50 km kept** (3–4 Dec) after the rates on 26–32° S came out 2.1 times the CSN's: "obvio que tenemos mas tasas porque estamos agarrando el shallow. Y ademas no estamos declusterizando".
8. **The in-slab fits from 1964** (STATS's choice): from 1905 the intermediate sub-class fails the large-event check (14.1 fitted against 24.8 observed); "No, keep 1964". See `STATS.md`.

### After the freeze
The model is `final-2026-12` + `cr-25` (DECISIONS, "The model is frozen", 13 Dec). Nothing is rebuilt until the end; one rerun after the co-authors, only if the list justifies it. What is known and not in `is-08`, with its size for the in-slab:

| item | state | size for the in-slab |
|---|---|---|
| The north / south shift of the pattern (Pablo, 13 Dec: "Sería bueno revisar") | checked on 13 Dec (`trials/pattern_shift/`): the cause is the declustered pattern carrying full-catalogue rates. Pablo, 13 Dec: "Keep and state". No change; stated in the paper; not a post-freeze item | if the in-slab rate near the site were the observed one: about −2 % of the total PGA at 475 yr at Huasco coast (−6.5 to +1.9 % over the observed interval), −0.6 to −0.8 % at Fray Jorge coast; a bound, no hazard job |
| NEIC mb under the old agency codes (USCGS, NEIS, 1964–72) not converted | DECISIONS post-freeze list | 6 events at Mw ≥ 5: +0.11 % of the in-slab rate (as DECISIONS gives it; not measured by me) |
| The audit corrections of 13 Dec (Copiapó 1859, the 1986 and 2025-07-04 merges, 2025-05-02 uncrossed); the two matching cases of AUDIT_MW | in `data/raw`, not in the runs; post-freeze list | no fitted in-slab rate named (Copiapó is counted on the interface); no counted effect |
| The S-test calibration taken out of the build (rule 20; Pablo, 13 Dec) | at the clean-up | none on the sources; the run loses `calibration*.csv`, `kernel_n*.csv` and the figure `kernel_loglik.png` |

## 2. Rules

### Flags
**Ours, not approved** (no words of Pablo): none left.

**Approved or decided on 13 Dec** (DECISIONS, "The rules not yet approved"; they were flags 1–4 of the first pass)
1. **The organisation of the stage** (rule 2): STATS makes every table, this stage builds the sources. No method in it. Approved with the technical rules ("file organisation": "sí, está bien").
2. **The S-test calibration of n is still scored and written** (rule 20), though the model takes the fixed n. A leftover of a dropped method (TRIED_AND_DROPPED #65); two trials import it. Decided: out at the clean-up ("Si no se ocupa, entonces la sacamos en la limpieza"). Still in `is-08`.
3. **The end of the catalogue** is one day after its last event (`common.catalogue`), inherited from psha_chile8: 1 / 366 yr on every completeness period. Approved with the technical rules ("catalogue end").
4. **The north / south shift of the pattern** (above): no longer unnamed. Pablo, 13 Dec: "es un gran problema ... Sería bueno revisar". Checked on 13 Dec: the reason of Report IS_05 holds (the declustering). Closed: the pattern stays and the shift is stated (Pablo, 13 Dec: "Keep and state").

**Note, code and DECISIONS disagree**
5. **D-IS-07 says the planes are "per sub-class".** The sources take them per cell, by its slab top (≤ 50 km shallow planes, else intermediate). Not measured.
6. **D-IS-06 says the MFD runs "from Mw 5.5".** The lists start at 5.0 (`grid.mmin`); 5.5 is the tornado jobs' `minimum_magnitude` (D-HAZ-03).
7. **D-IS-04 points to "Tables `stats-11/depth_cells.csv`"** and a 25-neighbour kernel. The sources use this stage's own smoothing of the STATS events (`tables/depth_cells.csv` of the in-slab run). In `is-08` the slice weights differ by a median of −0.03 to +0.02 and at most 0.46, the slice hypocentres by at most 8.7 km (`tables/depth_vs_stats.csv`).
8. **Closed by the final run.** The first pass gave the numbers of `is-06` and marked what the reviewed code changed (the list end at Mmax, the pairs read from STATS). `is-08` holds both.
9. **DECISIONS behind its own top blocks:** D-STA-11 says only "the tail lumped in the last bin", not where the list ends (the block of 11 Dec does). D-IS-01 does not hold the 500 km reach (the block of 11 Dec calls it a modelling choice). The first block ("The model as decided", 6 Dec) still names `is-06` on `stats-13` with the rows `cat_nll` and `cat_band20`; the freeze block names `is-08`, which also holds `cat_band125`.
10. **Numbers measured on an earlier base, not rerun on the frozen runs:**
    - D-IS-13 cites 2 780 of 17 890 sources dropped by the crop and PGA changes of 18–57 %: the `is-04` trial (old kernel, `stats-11`). The `is-08` row empties 2 721 cells and lowers the coastal in-slab PGA by 21–30 % at the four sites named above (`haz-18`).
    - D-IS-02 (25.3 % / 22.4 %; 0.095 against 0.092 per year), D-IS-01 (+0–6 %), and the 18 % shortfall were measured on `stats-11` / `cat-23`. The fits of `stats-18` equal those of `stats-13`, which differ from `stats-11` only by 1647 (shallow N(≥ 5) −0.04 %), so they are expected to hold. Not checked. The north / south shift was measured again on the frozen runs (13 Dec): the same numbers.
    - The rates within 50 km of the coast for the crop and the catalogue rows are of `is-06`.
    - D-IS-07 cites `stats-11/npd.csv`; `stats-18` has the same planes and weights.

**Citations: who read what**
- Read by this session, 11 Dec, at the page: helmstetter_2007 (the HAL preprint; PDF pp. 4–5, eqs 1 and 9); helmstetter_2006 p. 91; werner_2011 p. 1631; strasser_etal_2010 p. 945, Table 2; keefer_bodily_1983 pp. 596, 598; bravo_2026 p. 38.
- Not read by me: werner_2011 p. 1634 (eq. 9; cited from Report IS_05); allen_hayes_2017 for the intraslab relation (OpenQuake's class, not compared with a page).
- Not read by anyone, as far as the files say: Kostrov (1974) (no PDF); Zaliapin and Ben-Zion (2013) for the nearest-neighbour declustering (no PDF; see `STATS.md`); the definitions of the S-test and T-test (Zechar et al. 2010, Rhoades et al. 2011), marked "not read" in Report IS_02.
- The METHODS_02 version of this note cited strasser_2010 p. 944, Table 1, for the intraslab relation. That is the interface table; corrected here to Table 2, p. 945.

### Table
Rows in review order: first the rules without words of Pablo and the published parts, then his. "Origin" holds the tag; "whose call" the words.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-IS-11 | Grid 0.1° inside the in-slab area of DATA (Slab2, flat slab included; south of 44.27° S the edge–60 km band); events east of it and deep-focus below 300 km enter nothing | the sources sit where the slab is | ours, approved | attributed ("Pablo, Q-27, Q-71, 22 Nov"), no quote | `stats-18/depth_cells.csv`; `common.domain` | 17 890 cells |
| 2 | D-IS-12 | STATS makes every table from the catalogue; this stage builds the sources | one place for each step | ours, approved (13 Dec, technical rules; organisation, no rate) | orchestrator; Pablo, 13 Dec ("file organisation"): "sí, está bien" | `common.fit`, `common.planes` | — |
| 3 | D-IS-04 | Zone top to top + 0.439 × thickness; three equal slices; shares smoothed with the pattern kernel; hypocentre the slice median; catalogue depths since 1990 | the slab's own seismogenic thickness; the double seismic zone | ours, approved | Pablo, 20 Nov: "Our catalog will be used for depths"; 9 Dec: "goes in as depth distribution, no other alternatives"; the slice smoothing "practical" (DECISIONS, 11 Dec) | `build.depth`; `stats/depth.py:model`; `config/stats.yaml` `depth` | zone fraction 0.4387 (NonLinLoc 0.4543, band ± 20 km 0.4440, band ± 12.5 km 0.4354); the one-layer row −3.6 to +1.7 % of the in-slab hazard |
| 4 | D-IS-06 | One point source per cell, shallow + intermediate summed, the cell's three hypocentres; nest separate; drop below 1e-8 of the total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5 | few sources, no loss of large-event cells | ours, approved | attributed (psha_chile8 DECISIONS: "Pablo, 16 Nov, S2"), no quote | `build.write`, `guard`; `sources.drop`, `sources.guard` | no cell dropped in `is-08` |
| 5 | D-IS-07 | Nodal planes: two largest types per sub-class (≥ 10 %), the east-dipping best double couple of the summed tensor; given to a cell by its slab top (≤ 50 km) | the mechanisms of each sub-class | ours, approved; the summation published, not read (Kostrov 1974) | attributed (Q-29: "yes, both planes for in-slab"); on the method: "no ACE, just our current method (referenced)" | `common.planes`; `build.write` (`shallow_top`) | not measured |
| 6 | D-IS-10 | Strasser intraslab, aspect 1; Allen–Hayes a tornado row | a published intraslab scaling | published: strasser_etal_2010 p. 945, Table 2 (read); one relation in the tree ours | Pablo, 11 Dec: "choose one for LT, keep the exploriung for the tornado" | `config/model.yaml` `inslab.reference.msr`, `tornado.msr`; `sources.aspect` | `msr_AllenHayesIntraslab` −6.9 to −2.2 % of the in-slab hazard (−4.0 to −0.1 % of the total) |
| 7 | D-IS-05 | Tornado rows: one layer at 0.219, lower limit 0.65 × thickness, Allen–Hayes, declustered rates | the depth and size choices measured | ours, approved | kept as rows in the tree after the tornado (D-LT-08; Pablo, 1 Dec); 0.65 a psha_chile7 value | `config/model.yaml` `inslab.tornado` | of the total (`haz-18`): one layer −1.8 to +1.1 %, lower limit −3.5 to −0.1 %, Allen–Hayes −4.0 to −0.1 %, nearest-neighbour rates −0.5 to 0 %; the window-declustered rates up to +22 % (Calama) |
| 8 | D-STA-11 | Lists in 0.1 bins from Mw 5.0 to Mmax; the tail of the tapered line in the last bin | one rule with the interface; no magnitude above the stated Mmax | ours, approved | DECISIONS, 11 Dec: "In-slab list ends at Mmax, as the interface"; the floor, 3 Dec: "Im a fan of having a single rule of 5 for all" | `grid`; `fits.taper_end` (0); `common.mfd` | slab top bin 8.2, nest 7.4; moment −2.0 to −2.1 % against `is-06` |
| 9 | D-IS-01 | The kernel 1 / (r² + h²)^p, h the distance to the n-th neighbour, at least a floor | an adaptive kernel follows the density of events | published, differs: helmstetter_2007 preprint, PDF p. 4 eq. 1 (read): exponent 1.5, floor 0.5 km, n fitted on later events | — | `smooth.field`, `bandwidth` | — |
| 10 | D-IS-01 | n 7, power 2.0, floor 2.5 km for every sub-class, pattern option and the depth model | peak of the information gain over n and power; floor half the location error | ours, approved; chosen after a result (1) | Pablo, 5 Dec: "build the map using n=7 and p=2"; the floor "is just a way to avoid singularities" | `pattern.kernel`; `pattern.calibration.n_fixed` | +0–6 % within 50 km of the coast (`stats-11`) |
| 11 | (D-IS-01) | Cells beyond 500 km get nothing; each event's weight is normalised over the in-slab cells | a finite reach; no rate lost at the edge of the area | ours, approved as a modelling choice | DECISIONS, 11 Dec ("The 500 km reach of the kernels: a modelling choice"), no quote | `pattern.kernel.dmax_km`; `smooth.field` | not measured |
| 12 | D-IS-02 | Shallow and intermediate smoothed over all in-slab cells, each scaled to its fit, added; the nest on its region | keeps each sub-class's observed share | ours, approved (the outcome); chosen after a result (4) | Pablo, 5 Dec: "Since the shallow inslab are so detrimental for the total hazard of the northern coast, I need to be sure we are not inflating anything there."; "no tornado row, keep it as is". No sentence says "keep together" | `common.domain`; `build.patterns`, `write` | pooled: −11 % of the rate off the shallow slab |
| 13 | D-IS-03 | Pattern events as w / (t_end − T_c(m)), T_c from the full table with the historical steps | a large event that happened is never missing | ours, approved | Pablo, 27 Nov: "Keep them" | `build.events`, `sel` | largest single event ≤ 16 % within 100 km of a city |
| 14 | D-IS-08 | Mmax by D-STA-10 (largest weight-1 event + 0.2), historical events included; b each sub-class's own | different stress states | ours, approved | attributed (D-STA-10, "Pablo, 15 Nov"; own b: no quote) | the fit table of STATS | shallow 7.9 (1647 moved) |
| 15 | D-STA-13 | Nearest-neighbour pattern the reference; window patterns tornado rows | the declustering that scores best on later events | ours, approved; chosen after a result (6). The method published and changed by us: Zaliapin and Ben-Zion 2013, not read | Pablo, 9 Dec: "NN is okay, can decide it for myself, as long as we have the tornado" | `pattern.patterns`, `reference` | rows `pattern_*` |
| 16 | D-IS-09 | Rates from the full catalogue only; three (a, b) branches 0.185 / 0.63 / 0.185, the pairs read from STATS, controlling magnitude Mmax − 0.3 | the covariance carries the spread | published, differs (the weights): keefer_bodily_1983 p. 598 (read); the use ours, approved | the tree after the tornado (D-LT-08; Pablo, 1 Dec); no quote for the in-slab pairs; 0.3 without a reference | `stats/run.py:pairs`; `common.ab_variant`; `config/model.yaml` `inslab.tree.ab` | `ab_p05` / `ab_p95` −13 to −9 / +10 to +16 % of the in-slab hazard; the three paths against the fit alone +0.4 to +0.9 % |
| 17 | D-IS-13 | In-slab above 50 km kept; the CSN's crop a tornado row `crop_from50` | the in-slab above 50 km is real; the row explains the CSN difference | ours, approved; the crop is the CSN's (bravo_2026 p. 38, read), applied differently | Pablo, 4 Dec: "hay que colocarlas. Sí o sí"; 11 Dec: "Inslab goes yes or yes under the coast like we are developing. The CSN crop is only for coauthors tornado." | `config/model.yaml` `inslab.tornado.crop`; `build.hypo` | coast −59 to −64 % of the in-slab rate within 50 km (`is-06`); in-slab hazard −32 % to 0, total −9.0 % to 0 (`haz-18`) |
| 18 | D-LT-09 | Catalogue rows NonLinLoc and the bands ± 20 km and ± 12.5 km (bounds) | the catalogue's open choices | ours, approved | Pablo, 6 Dec: "20km buffer is insanely generous"; 11 Dec: "Nonlinloc as tornado."; "tiene que ir en el tornado" | `config/inslab.yaml` `catalogues`; `common.runs` | in-slab hazard (`haz-18`): NonLinLoc −2.6 to +6.0 %, ± 20 km −13.1 to +5.1 %, ± 12.5 km −0.5 to +8.3 %; of the total −3.9 to +2.9 % |
| 19 | D-LT-09 | No pooled row, no old-kernel row; no uniform mixture in the pattern | both inside the noise of the surface | ours, approved | Pablo, 5–6 Dec: "no tornado row, keep it as is"; the mixture: attributed (4 Dec), no quote | `config/model.yaml` | — |
| 20 | (none) | The S-test calibration of n still scored and written; not used | a leftover | ours, decided by Pablo (13 Dec): out at the clean-up | session; Pablo, 13 Dec: "Si no se ocupa, entonces la sacamos en la limpieza" | `build.calibration`; `smooth.calibrate` | tables and one figure per run; still in `is-08` |

Count by origin: published (with or without stated differences) 3 (rules 6, 9, 16); ours, approved 17 (the 15 of the first pass, and rules 2 and 20 by the block of 13 Dec); ours, not approved 0.

## 3. Tried and not used
- The in-slab kernel n set by a floor of 5 neighbours (n 3, then n 7): `TRIED_AND_DROPPED.md` entry 65.
- Historical events left out of the pattern: entry 66.
- Window-declustered patterns as branches: entry 67.
- The one-layer depth model and the other small levels as branches: entry 68.
- The kernel n 3, power 1.5, floor 5 km (and as a tornado row): entry 69.
- A bandwidth floor chosen by the score: entry 70.
- One pooled pattern for shallow and intermediate: entry 71.
- The kernel n 10, power 2.5 (the session's recommendation of 5 Dec): entry 116 (added 12 Dec).
- Riedel-Hornig depths for the depth model: entry 45.
- In-slab rates from 1905 or over the whole table: entry 37.
- Cropping the in-slab at 50 km as the model: entry 112 (kept as a tornado row).
- The tapered list ending 0.2 above Mmax (psha_chile8's rule, in the files until `is-07`; out by the decision of 11 Dec): not an entry of its own.

## 4. Review with Pablo
(empty: filled in the second step)
