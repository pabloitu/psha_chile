# IN-SLAB: area, rate pattern, depth model, nodal planes and the point sources

Method note for the in-slab sources, in line with the code and DECISIONS on 14 Dec 2026 (FIXES_01, after the audit AUDIT_01). **Every number below is of the final run** (DECISIONS, "One final run", 13 Dec: `haz-22` and the runs it reads) unless it names another run.
- **Runs behind the numbers:** `runs/inslab/is-09` (13 Dec), built on `stats-23` / `cat-41` / `data-12`; the catalogue rows on `stats-24` / `cat-43` (NonLinLoc), `stats-25` / `cat-44` (band ± 20 km) and `stats-26` / `cat-45` (band ± 12.5 km). Hazard sizes are of `haz-22` (25 sites).
- **Against the frozen runs** (`is-08` on `stats-18` / `cat-35`, tag `final-2026-12`; this note was on them until 13 Dec): the final run took in the catalogue corrections of DECISIONS, "One final run", item 4. The shallow fit moved by +0.11 % (N(≥ 5) 8.774 → 8.783 per year); the intermediate and nest fits are equal in every digit shown. The kernel, the depth model, the planes and the lists are the same. Since item 9 every hazard job, trees included, reads the lists from Mw 5.5. The in-slab rows of the tornado moved little; their share of the total moved because the interface changed (items 17 and 26).
- **`is-08` against the runs it replaced** (`is-06` on `stats-13`; Report FINAL_01): the fits are equal (b, a, N(≥ 5), N(≥ 7)); the lists end at Mmax, so the rates above Mmax are gone; the (a, b) pairs are read from STATS (rows within 0.12 %); the row `cat_band125` is new. In-slab hazard at the 25 sites: −0.79 to −0.03 % (`haz-14` against `haz-08`).
  - One side effect in the catalogue: the depth correction of 1936-07-13 (80 → 60 km) changed the offset of Abe's body-wave magnitudes, and 31 deep events of 1909–1971 gained 0.02 (five cross a rounding step). The fits are equal; it is inside the 0.8 % above (Report FINAL_01, item 7).
- **The catalogue behind the fits** went through two blind audits before the final run (`orchestration/AUDIT_MATCH.md`, `AUDIT_MW.md`; not read by me, as DECISIONS reports them): no error that changes a fitted rate. Their corrections are in the final run (item 4); see "After the freeze".
- **The audit of the final model** (`orchestration/AUDIT_FINAL.md`, 14 Dec; its list for this note in `runs/audit/audit-01/part1/INSLAB.md`) checked this note against the papers, the code and the final run. What it found is written in below, each place marked "audit". Where a number is the audit's and I did not recompute it, the text says so.
- **Rules:** D-IS-01 to D-IS-13, the in-slab parts of D-STA-05, 07, 10, 11, 13, D-LT-08, D-LT-09, and the top blocks of `orchestration/DECISIONS.md` (11, 13 and 14 Dec; they win over the entries below them).
- **Settings:** `config/inslab.yaml` and the `inslab` block of `config/model.yaml`.
- **Code:** `src/psha9/inslab/` (`build.py`, `smooth.py`, `common.py`).
- **The fits, the depth model's events and the nodal planes** are STATS's (`docs/methods/STATS.md`).
- **Origin of every method.** Each rule of the table in section 2 carries one tag, and each part of section 1 ends with the same tags:
  - *published*: a paper, with key and page, and who read the page ("read" alone means read by this session, 11 Dec);
  - *ours, approved*: our choice, with Pablo's words and date;
  - *ours, not approved*: our choice with no words of Pablo. On 13 Dec Pablo went through these (DECISIONS, "The rules not yet approved"); none is left in this note.

## 1. Method

### Area and sub-classes
The in-slab sources sit on a 0.1° grid inside the in-slab area of DATA (D-IS-11): the Slab2 surface, including under the flat slab, and south of 44.27° S the edge–60 km band. That gives 17 890 cells (`stats-23/depth_cells.csv`). Events east of the area, and deep-focus events below 300 km, enter no fit and no source.

The catalogue gives every event a class weight and, inside the in-slab class, a sub-class (`docs/methods/CLASSIFICATION.md`):
- **shallow**: the slab top at the epicentre at most 50 km deep;
- **intermediate**: the slab top deeper than 50 km;
- **the Jujuy nest**: a region of 0.8° around 66.9° W, 24.0° S.

Each sub-class has its own fit in STATS (D-IS-08): b, the rate above Mw 5.0, and Mmax (the largest weight-1 event + 0.2, historical events included). The rates come from the full catalogue (D-IS-09, D-STA-07). In `stats-23`, tapered (the shallow row was b 1.139, N(≥ 5) 8.774 in `stats-18`; the other two rows are equal):

| sub-class | b | N(≥ 5) / yr | N(≥ 7) / yr | N(≥ 8) / yr | Mmax (event) | corner |
|---|---|---|---|---|---|---|
| shallow | 1.140 | 8.783 | 0.0432 | 0.0004 | 7.9 (1913, Mw 7.7) | 7.73 |
| intermediate | 1.177 | 25.499 | 0.1104 | 0.0036 | 8.2 (1950, Mw 8.0) | 8.04 |
| Jujuy nest | 1.208 | 3.460 | 0.0093 | 0 | 7.4 | 7.25 |

Mmax of the shallow sub-class fell from 8.2 to 7.9 at the base update: Santiago 1647 moved from Cabello's offshore point to Santiago and became intermediate at 97 km (D-CAT-27).

- **Completeness** is read on all events inside the in-slab area, one table for the three sub-classes: Mw 5.0 from 1990, 5.1 from 1964 (STATS's rule; Pablo, 13 Dec: "es un supuesto razonable", with his caveat to state: "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz").
- **The fits sit below the observed rate of the large events, inside its spread, and are kept** (Pablo, 11 Dec, on the questions of the review: "The rest yes"; DECISIONS: "fits kept, the shortfall stated in the in-slab note and the paper"; 15 Dec, on stating it as below the record and inside its spread: "State it so"). First measured in Report IS_05 on `stats-11`; measured again on the final runs on 14 Dec (trial, not used: `trials/shortfall_interval/`, with the method of the audit's `runs/audit/audit-01/work/is/shortfall.py`; the two agree). Observed = the full catalogue, complete from 1964, each event at its sub-class weight times the magnitude-error count of the fit. Model = each sub-class pattern × its fitted rate.

  | Mw ≥ 6.5, per year | events | model | observed | model against observed | 90 % interval of the observed | resamples below the model |
  |---|---|---|---|---|---|---|
  | whole slab | 72 | 0.605 | 0.735 | −18 % | 0.572–0.913 | 10 % |
  | slab top ≥ 50 km | 39 | 0.439 | 0.538 | −18 % | 0.397–0.696 | 14 % |
  | slab top < 50 km, south of 30° S | 19 | 0.072 | 0.105 | −32 % | 0.048–0.174 | 20 % |
  | slab top < 50 km, north of 30° S | 14 | 0.095 | 0.092 | +4 % | 0.040–0.153 | 55 % |

  - **The shortfall is a point estimate inside the spread of the record, not a significant one** (audit AUDIT_01; it reverses what this note said). The model lies inside the 90 % interval of the observed rate in every area; for the whole slab it sits at about the 10th percentile. The interval comes from resampling whole nearest-neighbour sequences of all Mw ≥ 5 events (2 000 times, as the pattern-shift check below), so the number of large events changes from one resample to the next.
  - **Where the earlier sentence came from.** Until 13 Dec this note said the fit was "below the 90 % interval of the plain observed rate (0.736–0.908)". That interval was Report IS_05's (`trials/pattern_large/fitcheck.py`): only the 68 sequences of the 72 large events were resampled among themselves, so every resample held the same number of sequences, and the interval was too narrow. It was also the interval of the plain rate (0.824 per year, without the magnitude-error count), while the model is compared with the counted rate (0.735). Rebuilt the same way on the final runs it is again 0.736–0.908 (0.651–0.821 with the count). The interval was a session choice of IS_05 and was never put to Pablo.
  - **Mw ≥ 7, slab top ≥ 50 km:** 0.111 against 0.184 per year (−40 %, 13 events; interval 0.103–0.273; 7 % of the resamples below the model). This is where the model is closest to the edge of the interval. STATS's own check, which also counts the years before 1964 in which Mw ≥ 7 is complete, agrees: the intermediate fit expects 6.9 events of Mw ≥ 7 and the record holds 10.7, inside the 5–95 % band (`stats-23`, `fits.csv`).
  - The northern coast is the one place where the model equals the record.
  - The reasons known: the fits start in 1964 and the record before it holds more large intermediate events (D-STA-05, D-STA-16), and one tapered line per sub-class.
  - **Stated in the paper, no change** (DECISIONS, 13 Dec, in its words): "The in-slab Mw ≥ 7 of 1971 (Astiz and Kanamori 1986 moment; Abe mB rule) against ISC-GEM proxies: kept, documented." The detail is CATALOGUE's (`docs/methods/CATALOGUE.md`, AUDIT_MW); not read by me.
- *Origin.* Area and grid: ours, approved by attribution (rule 1). The fits are STATS's (tags in `STATS.md`); Mmax and own b: ours, approved by attribution (rule 14).

### The (a, b) branches
The tree is three (a, b) pairs per sub-class (D-IS-09): the fit, and the pairs at the 5th and 95th percentile of the rate at a controlling magnitude, weights 0.185 / 0.63 / 0.185.
- **The pairs are STATS's.** STATS computes them for every unit and writes them into its fit table; this stage reads them, as the interface does (`common.ab_variant`; since 11 Dec, first in `is-08`). A STATS run of before 11 Dec has no in-slab pairs and stops the build.
- **The controlling magnitude** is 8.8, at most Mmax − 0.3 (`config/stats.yaml` `fit.ab`). For the in-slab it is always Mmax − 0.3: 7.6, 7.9 and 7.1. The 0.3 has no reference.
- **The weights** are the extended Pearson–Tukey weights (keefer_bodily_1983 p. 598, eq. 15, read), there for the 5 %, 50 % and 95 % fractiles of one variable. Ours differ: the middle point is the fit, not the median, and a pair (a, b) is moved along its covariance.
- **The pairs, tapered line** (`stats-23`, `fits.csv`; the shallow row was 6.581, 1.139 / 6.946, 1.214 / 6.217, 1.065 in `stats-18`):

  | sub-class | controlling Mw | fit: a, b | 5th: a, b | 95th: a, b |
  |---|---|---|---|---|
  | shallow | 7.6 | 6.585, 1.140 | 6.949, 1.214 | 6.222, 1.065 |
  | intermediate | 7.9 | 7.232, 1.177 | 7.474, 1.226 | 6.990, 1.127 |
  | Jujuy nest | 7.1 | 6.521, 1.208 | 7.299, 1.367 | 5.743, 1.050 |

  In `is-06` the pairs were computed in this stage from the covariance printed at five decimals: a within 0.0010, b within 0.0001, any bin rate within 0.13 % of the table above.
  - In the lists of `is-09` (`tables/rates.csv`): N(≥ 7) of the slab (shallow + intermediate) is 0.118 / 0.154 / 0.201 per year at the 5th / fit / 95th; N(≥ 5) moves by ± 0.7 %.
  - **The corner stays fixed in the three branches** while b changes (`stats/run.py:pairs`, `common.ab_variant`): a session default, not stated before (audit). D-STA-10 ties the corner to b and Mmax; the branches do not follow that.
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
- **What the paper has, and how ours differs.** The paper: exponent 1.5, h at least 0.5 km "to account for location accuracy", n chosen by the score of the forecast on later events, the kernel integrated over each cell. Ours: the power is fitted as well (2.0); the floor is 2.5 km; the weight stays inside the in-slab cells within 500 km; the events are weighted as rates; the rate of a cell is the kernel at its centre (measured by the audit: −0.3 to +0.02 % of the rate within 30 or 50 km of Huasco coast and Fray Jorge coast against a 3 × 3 mean per cell).
- **The same settings are not the same smoothing in the depth model and in the nest** (audit; `runs/audit/audit-01/work/is/pattern_checks.log`, its numbers, not recomputed by me). n and the power were chosen on the pattern's Mw ≥ 5 epicentres: there the 7th neighbour lies 22–23 km away (median) and the floor never binds. The depth model applies them to 61 540 events of every magnitude, where the 7th neighbour is close: the bandwidth sits at the 2.5 km floor for half of the events (49.7 %), so the slice weights are smoothed much less than the pattern. The nest takes n 7 and power 2.0 too, though its own S-test maximum was n 1 (`docs/review/AUDIT_after_result.csv`, IS-18). Neither was calibrated, and the effect is not measured.
- **The floor** is half the epicentral error of the in-slab Mw ≥ 5 events (about 5 km, the EHB median semi-minor axis, a number of Report IS_05 that the pipeline does not recompute). It only avoids singularities between events within each other's location error; it is not fitted. helmstetter_2006 (p. 91, read) and werner_2011 (p. 1631, read) fix 0.5 km for the same reason. At n 3 it binds for 0.1 % of events.
- **n and power** come from the information gain per earthquake of the spatial forecast against a spatially uniform one, IG = (LL − LL_unif) / N_target (helmstetter_2007 eq. 9, preprint p. 5, read; werner_2011 eq. 9, p. 1634, cited from Report IS_05 and read by the audit's reader on 14 Dec: the same gain; not read by me). It is computed on one surface over n (1–300) and power (1.05–30, plus a Gaussian kernel):
  - learning on the pooled shallow and intermediate events of 1964–2010;
  - targets: the Mw ≥ 6 events from 2010, 86 targets.
- **The surface** has one maximum on its grid, at power 2.0, n 7 (IG 0.799 nats; the audit reran it on `cat-41` / `stats-23`: the same maximum and value).
  - Above it a flat ridge, where the kernel tends to a Gaussian of width about h/√(2p): power 1.5 at n 3 gives 0.784, the Gaussian at n 7 0.784, power 30 at n 200 0.762.
  - Every power's best lies inside the 95 % interval of the maximum, so the data separate the kernels weakly; the peak was taken (Pablo, 5 Dec: "build the map using n=7 and p=2").
  - The grid is coarse near the peak (n 5, 7, 10; power 1.75, 2.0, 2.5; the top cells within 0.005 nats). The surface is on the pooled pattern; the model keeps two patterns.
- **Against the old kernel** (n 3, power 1.5, floor 5 km): within 50 km of the coastal sites the in-slab rate is +0–6 %, the cell-ratio median 0.97 (Report IS_05, `stats-11`).
- **The 500 km reach and the normalisation inside the area** are a modelling choice (DECISIONS, 11 Dec), inherited from the psha_chile7 code; their effect is not measured.
- **No uniform mixture** in the pattern (attributed to Pablo, 4 Dec, in IS.md; no quote).

The calibration by the S-test log-likelihood (training before 2010, test after) is still computed in `is-09` and written to `tables/calibration*.csv` and `kernel_n*.csv`, but n is fixed at 7 (`pattern.calibration.n_fixed`). It is a leftover of a dropped method. It goes out at the clean-up (Pablo, 13 Dec: "Si no se ocupa, entonces la sacamos en la limpieza"); the final build still runs it. No source changes with it.

**Shallow and intermediate together** (D-IS-02). The two sub-classes are each smoothed over all in-slab cells, each pattern is scaled to its own fit, and the two are added. The nest is smoothed over its own region and scaled to its own fit.
- Against one pooled pattern with the summed fits, the "together" model keeps the observed share of the rate over the shallow area: 25.3 % observed, 25.3 % together, 22.4 % pooled. Declustering removes 18 % of the shallow rate and only 4 % of the intermediate (`stats-11` base).
- The two score alike on large targets.
- **The pattern shifts the shallow rate north.** Against the observed rate of Mw ≥ 5 over the shallow area, the pattern holds +9 % north of 30° S (4.98 against 4.57 per year) and −10 % south of it (3.70–3.77 against 4.15). The reason given in Report IS_05, that the southern shallow area holds more aftershocks, which the declustered pattern does not see, is "likely" and was not checked. At Mw ≥ 6.5 the north equals the record (0.095 against 0.092). Numbers of `stats-11`.
  - **Checked on the frozen runs** (13 Dec; Pablo: "es un gran problema porque ese 9% al norte está inflando Huasco ... Sería bueno revisar"; DECISIONS: "the check is of the pattern against the data; the value at Huasco is not the criterion"). Trial, not used: `trials/pattern_shift/` (`shift.py`, `shift.log`, `shift.png`), read-only on `is-08`, `stats-18`, `cat-35`, `haz-18`. Observed = the full catalogue, complete from 1964, Mw ≥ 5, with the magnitude-error count of the fit; its 90 % interval from resampling whole sequences. Model = each sub-class pattern × its fitted N(≥ 5).
    - **The numbers below are of the final runs** (`is-09`, `stats-23`, `cat-41`, `haz-22`): the audit ran the same script on them on 14 Dec (`runs/audit/audit-01/work/is/shift09.py`, the trial's script with the run names changed; tables in `work/is/shift_out/`, read by me). Against the frozen runs they differ in the last digit, except the two places marked.
    - **The shift is there, as measured before.** Shallow area (Slab2 top < 50 km) north of 30° S: 5.00 per year against 4.58 observed (+9 %; observed 4.15–5.00). South: 3.74 against 4.14 (−10 %; 3.38–5.24). Deeper than 50 km: 21.28 against 21.17 north, 4.26 against 4.45 south.
    - **The cause is the declustering, as Report IS_05 supposed.** The pattern is built from the mainshocks (nearest neighbour) and scaled to the full-catalogue rate of its sub-class. So the aftershock rate (19 % of the shallow rate, 4 % of the intermediate) is spread like the mainshocks. Aftershocks are 10 % of the shallow rate north of 30° S and 28 % south of it; a place with few aftershocks receives rate from the places with many.

      | model − observed, % of the observed | shallow area, north | shallow area, south |
      |---|---|---|
      | declustering | +10.1 | −11.6 |
      | kernel, shallow rate leaving the area | −10.7 | −4.7 |
      | kernel, intermediate rate entering it | +9.9 | +5.9 |
      | magnitude-error count, historical periods, fit against data | −0.1 | +0.6 |
      | total | +9.2 | −9.8 |

      The kernel moves 0.5–0.7 events per year across the 50 km contour in each direction and nearly cancels. The fit and the historical events in the pattern are not causes.
    - **Against the data by 2° bands of the shallow area:** the model is inside the 90 % interval of the observed rate in 15 of 15 bands. The closest is 28–30° S, Huasco's band: 1.735 against 1.49 (1.24–1.739), +16 %, at the upper end. On the frozen runs this band was just outside (14 of 15); the difference is 0.004 events per year, the noise of the resampling. From 32 to 38° S the model is 16–36 % below the observed, inside intervals that are wide because few sequences hold most of the rate. With the three window declusterings the shift is larger (north 5.07–5.25 against 4.58).
    - **At the two sites** (in-slab N(≥ 5) per year within the distance of the site):

      | site | within | events | observed (90 %) | model | model / observed |
      |---|---|---|---|---|---|
      | Huasco coast | 30 km | 19 | 0.179 (0.105–0.262) | 0.171 | 0.96 (0.65–1.63) |
      | | 50 km | 38 | 0.367 (0.256–0.481) | 0.428 | 1.17 (0.89–1.67) |
      | | 100 km | 131 | 1.270 (1.040–1.501) | 1.437 | 1.13 (0.96–1.38) |
      | Fray Jorge coast | 30 km | 48 | 0.168 (0.109–0.237) | 0.189 | 1.13 (0.80–1.74) |
      | | 50 km | 105 | 0.443 (0.324–0.577) | 0.460 | 1.04 (0.80–1.42) |
      | | 100 km | 234 | 1.268 (1.038–1.506) | 1.331 | 1.05 (0.88–1.28) |

      Around Huasco nearly every event is a mainshock (aftershocks are 2 % of the shallow rate within 100 km), so the declustering term alone is +19 % there; within 30–50 km the kernel takes part of it back. The model is inside the observed interval at every distance.
    - **Size in the hazard, a bound** (PGA at 475 yr; the in-slab rate of the whole family scaled by observed / model of the disc). Huasco coast: in-slab −6.4 % and total −2.5 % with the 50 km disc, −5.2 % and −2.0 % with 100 km, +1.9 % and +0.8 % with 30 km; over the observed interval of the 50 km disc the total runs from −7.3 to +2.1 %. Fray Jorge coast: total −0.7 % (50 km), −0.9 % (100 km) and −2.1 % (30 km); −5.6 to +4.4 % over the interval of the 50 km disc. (On the frozen runs: −2.3 % and −6.5 to +1.9 % at Huasco coast; the total there fell from 1.54 to 1.48 g with the interface scaling, so the in-slab share rose.) Approximation: each family's hazard curve as a power law through its 475 and 2475 yr values of `haz-22`; it gives the total within 2.1 % (1.45 against 1.48 g at Huasco coast) and the in-slab share within 0.6 points. No hazard job was run.
    - **Decided: the pattern stays, and the shift is stated in the note and the paper** (Pablo, 13 Dec, on the question of the report: "Keep and state"). The shift is not an error of the build. It follows from two decisions taken together: rates from the full catalogue (D-STA-07) and the pattern from the declustered one (D-STA-13; Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field"). The ground for keeping it is the check as DECISIONS defines it, the pattern against the data: the model is inside the observed interval at both sites and in every 2° band, and the observed rate near Huasco (38 events within 50 km) cannot tell the model from the data. The hazard bound above gives the size; it is not a reason. Until 13 Dec this note also gave "the size is under the 5 % line" as a reason, against DECISIONS' "the value at Huasco is not the criterion" (audit); that is taken out.

- *Origin.* The kernel's form: published, differs (rule 9). n 7, power 2.0, floor 2.5 km: ours, approved (rule 10). The reach and the normalisation: ours, approved as a modelling choice, no quote (rule 11). Events as rates over their completeness years: ours, approved (rule 13). Together: ours, approved in its outcome; no sentence of Pablo says "keep together" (rule 12). Nearest neighbour as the reference pattern: ours, approved (rule 15).

### Depth model
For each cell, the in-slab zone runs from the Slab2 top to the top + f × thickness. f is the fraction of the slab thickness that holds 95 % of the in-slab weight (D-IS-04), from our catalogue's depths since 1990, events of every magnitude (no Mw cut): f = 0.4387 in `stats-23` (61 540 events; as in `stats-18` and `stats-13`).
- The zone is cut into three equal slices. This is how the double seismic zone enters (Pablo, 9 Dec: "goes in as depth distribution, no other alternatives (the 3layer vs single can go in the full tornado)").
- Each slice's weight is the share of events in it, smoothed over the cells with the kernel settings of the pattern (n 7, power 2.0, floor 2.5 km). On these 61 540 events the settings give a much narrower smoothing than on the pattern: the bandwidth is at the floor for half of them (see "Rate pattern"). This stage applies the kernel to STATS's events and grid (`build.depth`); the STATS table itself uses a fixed 25-neighbour kernel and is not what the sources read.
- Each slice's hypocentre is the median depth of its events, kept at least 0.5 km inside its slice. Below 5 effective events it is the slice middle; "effective" is the kernel-weighted count, (Σk)² / Σk² times the slice's share, not a count of events (`stats/depth.py:model`; audit). One event is added to every slice before the shares are taken. These are STATS's practical choices (DECISIONS, 11 Dec: "The depth-slice smoothing: practical").
- **The nest takes its hypocentres from this model, which is built without the nest events** (`stats/depth.py`; not stated before; audit). In the nest file the hypocentres have a median of 170 km (115–246 km); the nest events of `cat-41` have a median depth of 185 km at Mw ≥ 5 and 210 km over all events (the audit's numbers, `work/is/nest_depth.log`; not recomputed by me). No words of Pablo; not measured in the hazard (the nest is about 300 km from Calama).
- Events above the top count in the top slice.
- Riedel-Hornig et al. (2026) depths are used only for checks (Pablo, 20 Nov).
- In the catalogue rows the fraction is 0.454 (NonLinLoc, `stats-24`), 0.444 (band ± 20 km, `stats-25`) and 0.435 (band ± 12.5 km, `stats-26`). The one-layer row sits at 0.219 of the thickness.
- *Origin.* Ours, approved (rule 3).

### Nodal planes
The planes come from STATS (D-IS-07): the two largest mechanism types of each sub-class (each ≥ 10 %), one plane per type.
- **Each plane is chosen by hand, not computed** (audit; `config/stats.yaml` `planes.pick`: "one plane per type, chosen with Pablo (20 Nov)"; `stats/mech.py:pick`). It is the east-dipping plane of the type, rounded to 5°. Until 13 Dec this note, and D-IS-07 still, called it "the east-dipping plane of the best double couple of the type's summed moment tensor".
- The summed tensor is used only as a check: the run reports the Kagan angle between each chosen plane and the best double couple of the type's summed tensor, 0.0–5.8° for the five in-slab planes (`stats-23`, `npd.csv`). The summation is after Kostrov 1974: **not read**, no PDF; see `STATS.md`.
- The values below are those of the config and the run.

| sub-class | planes (strike/dip/rake, weight) |
|---|---|
| shallow | normal 0/65/−100 (0.51); reverse 355/35/80 (0.49) |
| intermediate | normal 350/65/−90 (0.84); strike-slip 330/80/−130 (0.16) |
| Jujuy nest | normal 350/65/−100 (1.0) |

A cell carries the shallow planes when its slab top is at most 50 km, otherwise the intermediate planes (`sources.shallow_top`). This is the boundary that defines the sub-classes. So shallow rate smoothed into deeper cells carries intermediate planes, and the reverse (flag 5).
- *Origin.* The planes are STATS's (tags in `STATS.md`). Planes by the cell's slab top: ours, approved by attribution (rule 5).

### Sources
One point source per cell carries the sum of the shallow and intermediate rates, with the cell's three hypocentres and weights (D-IS-06). The nest is a separate file of 215 point sources.
- **Magnitude lists:** 0.1 bins from Mw 5.0 (`grid`). Every hazard job, trees and tornado rows alike, reads them from Mw 5.5 through OpenQuake's `minimum_magnitude` (DECISIONS, "One final run", item 9; `config/hazard.yaml` `mmin`). Until `haz-20` only the tornado jobs did (D-HAZ-03).
- **Upper end: the lists end at Mmax**, as the interface lists (DECISIONS, 11 Dec). The last bin, at Mmax, carries the whole rate of the tapered line from there up (D-STA-11). The top bin is 8.2 for the slab and 7.4 for the nest (`is-09`, `tables/drop.csv`).
  - In `is-06` the tapered lists still ran two bins above Mmax (to 8.4 and 7.6), a rule inherited from psha_chile8 with no decision. Against it: every rate N(≥ m) up to Mmax is unchanged; the rate that sat above Mmax (4.1–4.6 × 10⁻⁴ per year per sub-class) is now in the Mmax bin; the moment of a list falls by 2.0–2.1 % (dry test of 11 Dec, `trials/review2/src/inslab_list_end.csv`). In the hazard it is inside the −0.79 to −0.03 % of the in-slab family between `haz-08` and `haz-14` (all changes together; not measured alone).
- **Rupture size:** Strasser et al. intraslab (strasser_etal_2010 p. 945, Table 2, read: log A = −3.225 + 0.890 Mw, σ 0.184; OpenQuake's `StrasserIntraslab` returns it), aspect ratio 1 (D-IS-10).
  - **Used outside its data** (audit): the relation was fitted on events of Mw 5.9–7.8 (strasser_etal_2010 p. 943, read by the audit's reader, not by me); the hazard uses it from Mw 5.5 to 8.2.
  - **Aspect ratio 1 has no reference** and no words of Pablo (D-IS-10 does not discuss it). The paper's own length and width relations give a length-to-width ratio of about 1.4 at Mw 7 and 2.3 at Mw 8 (the audit's arithmetic from Table 2; not checked by me). Not measured.
- **Dropped cells:** a cell is dropped below 1e-8 of the branch total unless it lies within 50 km of an Mw ≥ 7 event of in-slab weight ≥ 0.5. In `is-09` no cell is dropped.
- **OpenQuake check** (`is-09`, `tables/oqcheck.csv`): all 52 files are read by OpenQuake's converter; rates agree with the tables to 2e-7, every weight sums to 1, and no hypocentre lies outside its zone.
- *Origin.* One source per cell and the drop rule: ours, approved by attribution (rule 4). The lists and their end at Mmax: ours, approved (rule 8). Strasser intraslab: published, read; one relation in the tree ours, approved (rule 6).

### Tree and tornado
**The tree** has three paths: the (a, b) percentiles 5 / fit / 95 at weights 0.185 / 0.63 / 0.185 (D-LT-08). Everything else stays at the reference: full-catalogue rates, nearest-neighbour pattern, tapered, pad 0.2, three slices, zone to the STATS fraction, Strasser, the reference catalogue.

**The tornado** has 23 rows with the base row in `is-09`, as in `is-08` (`is-06` had 22; `cat_band125` came with `is-08`), each changing one option of the reference (`nrml/tornado.json`):
- the (a, b) set and its two percentiles;
- the declustered fits of the four algorithms;
- the negative binomial and Poisson uncertainty (against the (a, b) set);
- the three window patterns;
- the shape cut at Mmax;
- pad 0.0 and 0.4;
- one layer at 0.219 of the thickness;
- the lower zone limit at 0.65 of the thickness (a value of psha_chile7; no reference);
- Allen–Hayes intraslab scaling (allen_hayes_2017 p. 1249, Table 5: log S = −3.89 + 0.96 Mw, σ 0.19, which OpenQuake's class returns; fitted on Mw 7.3–8.3 and used here from 5.5; page read by the audit's reader on 14 Dec, not by me);
- the catalogue rows: NonLinLoc depths for Potin (`cat_nll`), and the interface band at ± 20 km (`cat_band20`) and at ± 12.5 km (`cat_band125`, new; Pablo, 11 Dec: "tiene que ir en el tornado"), the two bounds of the class band;
- `crop_from50`, the CSN's crop (bravo_2026 p. 38, read: the CSN's in-slab zones run from 50 to 160 km between 15 and 38° S; our row cuts at 50 km at every latitude and keeps our own zone bottom).

**Sizes of the rows** (`haz-22`, `tables/tornado.csv`; PGA at 475 yr, the range over the 23 sites from Arica to Puerto Aysén; Punta Arenas and Puerto Williams have no in-slab source in range). Two numbers per row: the change of the in-slab hazard, and the change of the total of the three families (the number the 10 % line reads). Each row is measured against the reference path, not against the tree mean (`docs/methods/HAZARD.md`). Every job reads the lists from Mw 5.5. Against `haz-18` the in-slab column is equal within 0.1 point; the total column moved by less than 1 point because the interface changed.

| row | in-slab, % | total, % |
|---|---|---|
| `ab_p05`, `ab_p95` | −13 to −9, +10 to +16 | −9 to 0, 0 to +10.5 |
| `ab_set` (the three branches against the fit alone) | +0.4 to +0.9 | 0 to +0.6 |
| `unc_nb`, `unc_poisson` (against `ab_set`) | +0.1 to +0.2, 0 | 0 to +0.1, 0 |
| `rates_declustered` (nearest neighbour) | −2.6 to −0.5 | −0.5 to 0 |
| `rates_gk`, `rates_gk_gruenthal`, `rates_gk_uhrhammer` | +3 to +14, +8 to +23, −4 to +1 | 0 to +14, 0 to +22, 0 to +1 |
| `pattern_gk`, `pattern_gk_gruenthal`, `pattern_gk_uhrhammer` | −16 to +32, −22 to +47, −7 to +13 | −15 to +9, −20 to +7, −6 to +4 |
| `shape_trunc` | −0.1 to +0.2 | 0 to +0.2 |
| `pad_00`, `pad_04` | −3.5 to −0.7, +0.6 to +3.2 | −2.6 to 0, +0.1 to +2.1 |
| `layers_one` | −3.6 to +1.7 | −1.9 to +1.1 |
| `lsd_065` | −3.8 to −1.1 | −3.5 to −0.1 |
| `msr_AllenHayesIntraslab` | −6.9 to −2.2 | −4.0 to −0.1 |
| `cat_nll` | −2.5 to +6.0 (Huasco coast) | −1.3 to +2.3 |
| `cat_band20` | −13.1 (Valparaíso) to +5.1 | −4.2 to +0.4 |
| `cat_band125` | −0.5 to +8.2 (Concepción) | −0.1 to +3.1 |
| `crop_from50` | −32 (Concepción) to 0 | −9.6 (Fray Jorge coast) to 0 |

- **Against the 10 % line** (`haz-22`, `tables/verdicts.csv`; total PGA at 475 yr, largest spread at one site): rate convention 22.2 % (Calama), spatial pattern 20.2 % (Calama), the (a, b) percentiles 19.1 % (La Serena), the crop 9.6 % (Fray Jorge coast), the catalogue rows 6.5 % (Fray Jorge 24 km E), pad 4.7 %, scaling 4.0 %, lower zone limit 3.5 %, one layer 1.9 %, shape 0.2 %, the way the spread is measured 0.2 %. The tree holds the (a, b) percentiles. The pattern (item 6 of "Chosen after a result") and the rate convention (D-STA-07; Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field") were fixed by Pablo above the line.
- **What the catalogue rows change in the fits** (N(≥ 5) per year of the shallow sub-class; the intermediate stays within 0.3 %): reference 8.78; NonLinLoc 8.99 (+2.4 %); band ± 20 km 6.69 (−24 %); band ± 12.5 km 10.23 (+16 %) (`stats-23` to `stats-26`).

**The crop row** keeps only hypocentres at 50 km and deeper. Each cell's rates are multiplied by the weight left there and its weights renormalised; 2 721 of 17 890 cells are left empty (`is-09`, the audit's recount; the same in `is-08` and `is-06`).
- Within 50 km of the coast it removes 59–64 % of the in-slab rate (Fray Jorge −64 %, Huasco −62 %, Mejillones −60 %, Valparaíso −59 %; Calama 0): measured on `is-06`, not recomputed since.
- In the hazard (`haz-22`, in-slab PGA at 475 yr): Concepción −32 %, Fray Jorge coast −30 %, Huasco coast −28 %, Mejillones −25 %, Valparaíso −21 %, Calama 0; of the total at most −9.6 % (Fray Jorge coast; Huasco coast −8.9 %). In `haz-18` the total was −9.0 % and −8.3 %.
- The shallow sub-class falls from 8.78 to 3.66 per year at Mw ≥ 5.
- Pablo keeps the in-slab above 50 km in the model: "Lo que estamos haciendo nosotros está bien, hay que colocarlas" (D-IS-13); 11 Dec: "Inslab goes yes or yes under the coast like we are developing. The CSN crop is only for coauthors tornado."

**The catalogue rows in rates** (within 50 km of the coastal sites, measured on `is-06`, not recomputed since): the ± 20 km band −21 to −43 % of the in-slab rate at Mw ≥ 5 (−11 to −37 % at Mw ≥ 6.5); NonLinLoc +1 to +18 % (Huasco). The ± 12.5 km row was not measured that way; its hazard size is in the table above.

No pooled-pattern row and no old-kernel row (Pablo, 5–6 Dec: "no tornado row, keep it as is").

- *Origin.* Ours, approved (rules 7, 16–19).

### Chosen after a result
A record, not a defence: where a value, rule or criterion was set or kept after a result had been seen (REVIEW_AUDIT, `docs/review/AUDIT_after_result.csv`; REVIEW_02 of this stage). Each line: what was seen, then what was chosen.

1. **The kernel changed three times by looking.**
   - 27 Nov: n 5, by the S-test with a floor of five neighbours. The floor decided n, not the data.
   - 27 Nov: n 3, after the test without the floor and after Pablo looked at the fields ("ok, lets do n=3.").
   - 5 Dec: n 7, power 2.0, after Report IS_05, which opened because the pattern was found too sharp, with the in-slab at 1.13 g of Fray Jorge coast's 1.60 g (the runs of 5 Dec, `haz-05` / `haz-07`, as seen then; in `haz-22` the in-slab alone gives 0.95 g and the total is 1.40 g).
   - On the way: a 20 km floor chosen by the score was proposed and withdrawn (it cited papers not read). On four learning windows and leave-one-out, at three target magnitudes, the old kernel (n 3, power 1.5) was best or inside the interval of the best in 45 of 45 panels. The session recommended n 10, power 2.5. The criterion was then narrowed to one surface (pooled events, 1964–2010, Mw ≥ 6 targets). Pablo leaned to power 2 before that surface was computed ("Otherwise, I'm inclined with using p=2 and 1964-2010 just as a sensible choice"); the surface put its grid maximum there.
   - The change did not go the wished way: within 50 km of the coastal sites the in-slab rate is +0 to +6 %.
2. **The fits 18 % below the observed rate at Mw ≥ 6.5** were seen on 5 Dec and left. The stage asked for a STATS check before the next build; the build was made the same day. Kept by Pablo on 11 Dec ("The rest yes"). Report IS_05 and this note carried it as lying "below the 90 % interval"; that interval was a session choice of IS_05 (the sequences of the large events resampled among themselves) and was not itself put to him (DECISIONS records only the 18 %). With the number of large events free to vary, the model is inside the interval (the table under "Area and sub-classes"; audit, 14 Dec).
3. **The north / south shift of the pattern** (+9 % / −10 % at Mw ≥ 5) was seen on 5 Dec and left, with a reason that was not checked. Checked on 13 Dec, after Pablo asked, on the frozen runs: the reason holds; the same on the final runs.
4. **Two patterns, not one pooled.** Seen: together matches the observed share of the shallow area (25.3 % against 22.4 % pooled). It is also the option with more rate over the shallow slab: the pooled pattern has 11 % less there (13 % less under 26–32° S), which is 13 % (14 %) more for "together" (`stats-11`; on the final runs the audit finds 12 % and 13 % less, `work/is/pooled.log`). Chosen: together, no pooled row.
5. **The historical events kept in the pattern** (27 Nov) once their share was seen: 36 events, 0.7 % of each pattern's weight; the largest single event at most 16 % near a city. "Keep them".
6. **Window-declustered patterns out of the tree** (1 Dec). Seen: in the tornado they moved Calama by −13.7, −17.5 and −5.0 % (`haz-02`, the numbers the decision was taken on; −15.3, −20.2 and −5.6 % of the total in `haz-22`), and Pablo first said "Branch, both". Then the test of the four patterns: the windows lose to nearest neighbour on the paired information gain. The S-test, the criterion of the old calibration, was set aside for that gain in the same test (nearest neighbour fails the S-test in the windows that hold the Maule aftershocks while it scores highest on the gain).
7. **In-slab above 50 km kept** (3–4 Dec) after the rates on 26–32° S came out 2.1 times the CSN's: "obvio que tenemos mas tasas porque estamos agarrando el shallow. Y ademas no estamos declusterizando".
8. **The in-slab fits from 1964** (STATS's choice): from 1905 the intermediate sub-class fails the large-event check (14.1 fitted against 24.8 observed); "No, keep 1964". See `STATS.md`.

### After the freeze: what the final run took in, and what is still open
The frozen model (`final-2026-12` + `cr-25`, 13 Dec) was followed by one final run (DECISIONS, "One final run", 13 Dec: `haz-22` and the runs it reads). The items this note listed as "after the freeze", with their state now:

| item | state | size for the in-slab |
|---|---|---|
| The north / south shift of the pattern (Pablo, 13 Dec: "Sería bueno revisar") | checked on 13 Dec (`trials/pattern_shift/`) and again on the final runs: the cause is the declustered pattern carrying full-catalogue rates. Pablo, 13 Dec: "Keep and state". No change; stated in the paper | if the in-slab rate near the site were the observed one: −2.5 % of the total PGA at 475 yr at Huasco coast (−7.3 to +2.1 % over the observed interval), −0.7 to −0.9 % at Fray Jorge coast (`haz-22`); a bound, no hazard job |
| NEIC mb under the old agency codes (USCGS, NEIS, 1964–72) converted | in the final run (item 4) | with the audit corrections: the shallow N(≥ 5) +0.11 % (8.774 → 8.783 per year), the intermediate and nest fits equal (`stats-18` against `stats-23`) |
| The audit corrections of 13 Dec (Copiapó 1859, the 1986 and 2025-07-04 merges, 2025-05-02 uncrossed); the two matching cases of AUDIT_MW | in the final run (item 4) | inside the +0.11 % above (Copiapó is counted on the interface) |
| The trees read the lists from Mw 5.5 | in the final run (item 9) | not measured alone |
| The S-test calibration taken out of the build (rule 20; Pablo, 13 Dec) | at the clean-up; still in `is-09` | none on the sources; the run loses `calibration*.csv`, `kernel_n*.csv` and the figure `kernel_loglik.png` |
| What the audit found and nobody decided: the kernel settings on the depth events and on the nest, the nest's hypocentres, the fixed corner in the (a, b) branches, aspect ratio 1 | open; listed in the flags | not measured |

## 2. Rules

### Flags
**Ours, not approved** (no words of Pablo). None was left after 13 Dec. The audit of 14 Dec found four session defaults that this note had not stated, so they were never put to Pablo; none is measured:
- the kernel settings of the pattern (n 7, power 2.0) used on the depth events, where the floor binds for half of them, and on the nest ("Rate pattern");
- the nest's hypocentres taken from the slab's depth model, which leaves the nest events out ("Depth model");
- the corner kept fixed in the three (a, b) branches ("The (a, b) branches");
- aspect ratio 1 of the ruptures ("Sources").

**Approved or decided on 13 Dec** (DECISIONS, "The rules not yet approved"; they were flags 1–4 of the first pass)
1. **The organisation of the stage** (rule 2): STATS makes every table, this stage builds the sources. No method in it. Approved with the technical rules ("file organisation": "sí, está bien").
2. **The S-test calibration of n is still scored and written** (rule 20), though the model takes the fixed n. A leftover of a dropped method (TRIED_AND_DROPPED #65); two trials import it. Decided: out at the clean-up ("Si no se ocupa, entonces la sacamos en la limpieza"). Still in `is-09`.
3. **The end of the catalogue** is one day after its last event (`common.catalogue`), inherited from psha_chile8: 1 / 366 yr on every completeness period. Approved with the technical rules ("catalogue end").
4. **The north / south shift of the pattern** (above): no longer unnamed. Pablo, 13 Dec: "es un gran problema ... Sería bueno revisar". Checked on 13 Dec: the reason of Report IS_05 holds (the declustering). Closed: the pattern stays and the shift is stated (Pablo, 13 Dec: "Keep and state").

**Note, code and DECISIONS disagree**
5. **D-IS-07 says the planes are "per sub-class"** and "the east-dipping plane of the best double couple of the type's summed moment tensor". The sources take them per cell, by its slab top (≤ 50 km shallow planes, else intermediate; not measured), and the planes are chosen by hand in the config, within 0–5.8° of the summed tensor ("Nodal planes").
6. **D-IS-06 says the MFD runs "from Mw 5.5".** The lists start at 5.0 (`grid.mmin`); 5.5 is the `minimum_magnitude` of every hazard job since the final run (item 9; `config/hazard.yaml`).
7. **D-IS-04 points to "Tables `stats-11/depth_cells.csv`"** and a 25-neighbour kernel. The sources use this stage's own smoothing of the STATS events (`tables/depth_cells.csv` of the in-slab run). In `is-09`, as in `is-08`, the slice weights differ by a median of −0.03 to +0.02 and at most 0.46, the slice hypocentres by at most 8.7 km (`tables/depth_vs_stats.csv`).
8. **Closed by the final run.** The first pass gave the numbers of `is-06` and marked what the reviewed code changed (the list end at Mmax, the pairs read from STATS). `is-08` holds both, and `is-09` after it.
9. **DECISIONS behind its own top blocks, and behind the final run** (for the orchestrator; listed in the report of FIXES_01):
   - D-STA-11 says only "the tail lumped in the last bin", not where the list ends (the block of 11 Dec does). D-IS-01 does not hold the 500 km reach (the block of 11 Dec calls it a modelling choice).
   - The first block ("The model as decided", 6 Dec) still names `is-06` on `stats-13` with the rows `cat_nll` and `cat_band20`; the final run is `is-09`, which also holds `cat_band125`.
   - The top blocks state the shortfall at Mw ≥ 6.5 as "18 % below the observed rate ... (0.61 against 0.74 per year, IS_05)" and "the 18 % stated". The size holds on the final runs. They do not say whether it is significant; the audit reads them as carrying this note's old "below the 90 % interval", which they do not. What to add there: the 18 % is inside the spread of the record (about its 10th percentile).
   - D-IS-13, D-HAZ-12 and D-HAZ-13 carry the crop's sizes of the `is-04` trial (18–57 % of the coastal in-slab PGA, −4 to −18 % of the total, −17 % at Fray Jorge coast); `haz-22` has 21–30 % and at most −9.6 %.
   - D-LT-08 says the in-slab levels fixed at the reference spread by "≤ 3.4 %"; in `haz-22` the crop is 9.6 %, the catalogue rows 6.5 %, the pad 4.7 % and the scaling 4.0 %, all still under the 10 % line.
10. **Numbers measured on an earlier base, not rerun on the final runs:**
    - D-IS-13 cites 2 780 of 17 890 sources dropped by the crop and PGA changes of 18–57 %: the `is-04` trial (old kernel, `stats-11`). The `is-09` row empties 2 721 cells and lowers the coastal in-slab PGA by 21–30 % at the four sites named above (`haz-22`).
    - D-IS-02 (25.3 % / 22.4 %; 0.095 against 0.092 per year) and D-IS-01 (+0–6 %) were measured on `stats-11` / `cat-23`. The shortfall at Mw ≥ 6.5 and the north / south shift were measured again on the final runs (14 Dec): the same sizes.
    - The rates within 50 km of the coast for the crop and the catalogue rows are of `is-06`.
    - D-IS-07 cites `stats-11/npd.csv`; `stats-23` has the same planes and weights.

**Citations: who read what**
- Read by this session, 11 Dec, at the page: helmstetter_2007 (the HAL preprint; PDF pp. 4–5, eqs 1 and 9); helmstetter_2006 p. 91; werner_2011 p. 1631; strasser_etal_2010 p. 945, Table 2; keefer_bodily_1983 pp. 596, 598; bravo_2026 p. 38.
- Read by the audit's reader on 14 Dec (`runs/audit/audit-01/part1/INSLAB.md`), not by me: werner_2011 p. 1634 (eq. 9: the same gain as helmstetter_2007 eq. 9; and that declustered learning catalogues score higher); allen_hayes_2017 p. 1249, Table 5 (the intraslab relation; OpenQuake's coefficients match; fitted on Mw 7.3–8.3); strasser_etal_2010 p. 943 (the data range Mw 5.9–7.8).
- Zaliapin and Ben-Zion (2013) for the nearest-neighbour declustering: the PDF is held (`refs/zaliapin_benzion_2013a.pdf`), and DECISIONS ("One final run", item 19) records that its eq. 1 was checked against the code. Not read by me; see `STATS.md`. (Until 13 Dec this note said "no PDF".)
- Not read by anyone, as far as the files say: Kostrov (1974) (no PDF); the definitions of the S-test and T-test (Zechar et al. 2010, Rhoades et al. 2011), marked "not read" in Report IS_02.
- The METHODS_02 version of this note cited strasser_2010 p. 944, Table 1, for the intraslab relation. That is the interface table; corrected here to Table 2, p. 945.

### Table
Rows in review order: first the rules without words of Pablo and the published parts, then his. "Origin" holds the tag; "whose call" the words.

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-IS-11 | Grid 0.1° inside the in-slab area of DATA (Slab2, flat slab included; south of 44.27° S the edge–60 km band); events east of it and deep-focus below 300 km enter nothing | the sources sit where the slab is | ours, approved | attributed ("Pablo, Q-27, Q-71, 22 Nov"), no quote | `stats-23/depth_cells.csv`; `common.domain` | 17 890 cells |
| 2 | D-IS-12 | STATS makes every table from the catalogue; this stage builds the sources | one place for each step | ours, approved (13 Dec, technical rules; organisation, no rate) | orchestrator; Pablo, 13 Dec ("file organisation"): "sí, está bien" | `common.fit`, `common.planes` | — |
| 3 | D-IS-04 | Zone top to top + 0.439 × thickness; three equal slices; shares smoothed with the pattern kernel; hypocentre the slice median; catalogue depths since 1990 | the slab's own seismogenic thickness; the double seismic zone | ours, approved | Pablo, 20 Nov: "Our catalog will be used for depths"; 9 Dec: "goes in as depth distribution, no other alternatives"; the slice smoothing "practical" (DECISIONS, 11 Dec) | `build.depth`; `stats/depth.py:model`; `config/stats.yaml` `depth` | zone fraction 0.4387 (NonLinLoc 0.4543, band ± 20 km 0.4440, band ± 12.5 km 0.4354); the one-layer row −3.6 to +1.7 % of the in-slab hazard |
| 4 | D-IS-06 | One point source per cell, shallow + intermediate summed, the cell's three hypocentres; nest separate; drop below 1e-8 of the total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5 | few sources, no loss of large-event cells | ours, approved | attributed (psha_chile8 DECISIONS: "Pablo, 16 Nov, S2"), no quote | `build.write`, `guard`; `sources.drop`, `sources.guard` | no cell dropped in `is-09` |
| 5 | D-IS-07 | Nodal planes: two largest types per sub-class (≥ 10 %), one east-dipping plane per type chosen by hand (within 0–5.8° of the best double couple of the type's summed tensor); given to a cell by its slab top (≤ 50 km) | the mechanisms of each sub-class | ours, approved; the summation used for the check published, not read (Kostrov 1974) | the planes: "chosen with Pablo (20 Nov)" (the config's comment, no quote); attributed (Q-29: "yes, both planes for in-slab"); on the method: "no ACE, just our current method (referenced)" | `common.planes`; `build.write` (`shallow_top`) | not measured |
| 6 | D-IS-10 | Strasser intraslab, aspect 1; Allen–Hayes a tornado row | a published intraslab scaling | published: strasser_etal_2010 p. 945, Table 2 (read); one relation in the tree ours | Pablo, 11 Dec: "choose one for LT, keep the exploriung for the tornado" | `config/model.yaml` `inslab.reference.msr`, `tornado.msr`; `sources.aspect` | `msr_AllenHayesIntraslab` −6.9 to −2.2 % of the in-slab hazard (−4.0 to −0.1 % of the total) |
| 7 | D-IS-05 | Tornado rows: one layer at 0.219, lower limit 0.65 × thickness, Allen–Hayes, declustered rates | the depth and size choices measured | ours, approved | kept as rows in the tree after the tornado (D-LT-08; Pablo, 1 Dec); 0.65 a psha_chile7 value | `config/model.yaml` `inslab.tornado` | of the total (`haz-22`): one layer −1.9 to +1.1 %, lower limit −3.5 to −0.1 %, Allen–Hayes −4.0 to −0.1 %, nearest-neighbour rates −0.5 to 0 %; the window-declustered rates up to +22 % (Calama) |
| 8 | D-STA-11 | Lists in 0.1 bins from Mw 5.0 to Mmax; the tail of the tapered line in the last bin | one rule with the interface; no magnitude above the stated Mmax | ours, approved | DECISIONS, 11 Dec: "In-slab list ends at Mmax, as the interface"; the floor, 3 Dec: "Im a fan of having a single rule of 5 for all" | `grid`; `fits.taper_end` (0); `common.mfd` | slab top bin 8.2, nest 7.4; moment −2.0 to −2.1 % against `is-06` |
| 9 | D-IS-01 | The kernel 1 / (r² + h²)^p, h the distance to the n-th neighbour, at least a floor | an adaptive kernel follows the density of events | published, differs: helmstetter_2007 preprint, PDF p. 4 eq. 1 (read): exponent 1.5, floor 0.5 km, n fitted on later events | — | `smooth.field`, `bandwidth` | — |
| 10 | D-IS-01 | n 7, power 2.0, floor 2.5 km for every sub-class, pattern option and the depth model | peak of the information gain over n and power; floor half the location error | ours, approved; chosen after a result (1) | Pablo, 5 Dec: "build the map using n=7 and p=2"; the floor "is just a way to avoid singularities" | `pattern.kernel`; `pattern.calibration.n_fixed` | +0–6 % within 50 km of the coast (`stats-11`) |
| 11 | (D-IS-01) | Cells beyond 500 km get nothing; each event's weight is normalised over the in-slab cells | a finite reach; no rate lost at the edge of the area | ours, approved as a modelling choice | DECISIONS, 11 Dec ("The 500 km reach of the kernels: a modelling choice"), no quote | `pattern.kernel.dmax_km`; `smooth.field` | not measured |
| 12 | D-IS-02 | Shallow and intermediate smoothed over all in-slab cells, each scaled to its fit, added; the nest on its region | keeps each sub-class's observed share | ours, approved (the outcome); chosen after a result (4) | Pablo, 5 Dec: "Since the shallow inslab are so detrimental for the total hazard of the northern coast, I need to be sure we are not inflating anything there."; "no tornado row, keep it as is". No sentence says "keep together" | `common.domain`; `build.patterns`, `write` | pooled: 11 % less rate over the shallow slab (`stats-11`; 12 % on the final runs, the audit's recount) |
| 13 | D-IS-03 | Pattern events as w / (t_end − T_c(m)), T_c from the full table with the historical steps | a large event that happened is never missing | ours, approved | Pablo, 27 Nov: "Keep them" | `build.events`, `sel` | largest single event ≤ 16 % within 100 km of a city |
| 14 | D-IS-08 | Mmax by D-STA-10 (largest weight-1 event + 0.2), historical events included; b each sub-class's own | different stress states | ours, approved | attributed (D-STA-10, "Pablo, 15 Nov"; own b: no quote) | the fit table of STATS | shallow 7.9 (1647 moved) |
| 15 | D-STA-13 | Nearest-neighbour pattern the reference; window patterns tornado rows | the declustering that scores best on later events | ours, approved; chosen after a result (6). The method published and changed by us: Zaliapin and Ben-Zion 2013, not read | Pablo, 9 Dec: "NN is okay, can decide it for myself, as long as we have the tornado" | `pattern.patterns`, `reference` | rows `pattern_*` |
| 16 | D-IS-09 | Rates from the full catalogue only; three (a, b) branches 0.185 / 0.63 / 0.185, the pairs read from STATS, controlling magnitude Mmax − 0.3 | the covariance carries the spread | published, differs (the weights): keefer_bodily_1983 p. 598 (read); the use ours, approved | the tree after the tornado (D-LT-08; Pablo, 1 Dec); no quote for the in-slab pairs; 0.3 without a reference | `stats/run.py:pairs`; `common.ab_variant`; `config/model.yaml` `inslab.tree.ab` | `ab_p05` / `ab_p95` −13 to −9 / +10 to +16 % of the in-slab hazard; the three paths against the fit alone +0.4 to +0.9 % |
| 17 | D-IS-13 | In-slab above 50 km kept; the CSN's crop a tornado row `crop_from50` | the in-slab above 50 km is real; the row explains the CSN difference | ours, approved; the crop is the CSN's (bravo_2026 p. 38, read), applied differently | Pablo, 4 Dec: "hay que colocarlas. Sí o sí"; 11 Dec: "Inslab goes yes or yes under the coast like we are developing. The CSN crop is only for coauthors tornado." | `config/model.yaml` `inslab.tornado.crop`; `build.hypo` | coast −59 to −64 % of the in-slab rate within 50 km (`is-06`); in-slab hazard −32 % to 0, total −9.6 % to 0 (`haz-22`) |
| 18 | D-LT-09 | Catalogue rows NonLinLoc and the bands ± 20 km and ± 12.5 km (bounds) | the catalogue's open choices | ours, approved | Pablo, 6 Dec: "20km buffer is insanely generous"; 11 Dec: "Nonlinloc as tornado."; "tiene que ir en el tornado" | `config/inslab.yaml` `catalogues`; `common.runs` | in-slab hazard (`haz-22`): NonLinLoc −2.5 to +6.0 %, ± 20 km −13.1 to +5.1 %, ± 12.5 km −0.5 to +8.2 %; of the total −4.2 to +3.1 % |
| 19 | D-LT-09 | No pooled row, no old-kernel row; no uniform mixture in the pattern | both inside the noise of the surface | ours, approved | Pablo, 5–6 Dec: "no tornado row, keep it as is"; the mixture: attributed (4 Dec), no quote | `config/model.yaml` | — |
| 20 | (none) | The S-test calibration of n still scored and written; not used | a leftover | ours, decided by Pablo (13 Dec): out at the clean-up | session; Pablo, 13 Dec: "Si no se ocupa, entonces la sacamos en la limpieza" | `build.calibration`; `smooth.calibrate` | tables and one figure per run; still in `is-09` |

Count by origin: published (with or without stated differences) 3 (rules 6, 9, 16); ours, approved 17 (the 15 of the first pass, and rules 2 and 20 by the block of 13 Dec); ours, not approved 0 among the 20 rules. The four session defaults the audit found (first flag) are parts of rules 3, 6, 10 and 16 that the rules' approvals did not name.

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
