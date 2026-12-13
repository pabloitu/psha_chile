# STATS: completeness, fits, declustering, nodal planes, depth model and moment budget

Method note for the fits of the frozen model, `runs/stats/stats-18` (11 Dec 2026; catalogue `cat-35`, geometry `data-11`; tag `final-2026-12`, frozen on 13 Dec), and the runs behind the catalogue rows of the tornado: `stats-19` (`cat-37`, NonLinLoc depths for Potin), `stats-20` (`cat-38`, the interface band at ± 20 km, a bound), `stats-21` (`cat-39`, the band at ± 12.5 km) and `stats-22` (`cat-35` with the historical completeness of Hakimhashemi–Grünthal, 8.0 from 1570). The hazard at the 25 sites is `haz-18`. The one final run (brief FINAL_03) takes a convergence of 6.7 cm/yr in the budget; the frozen runs were built with 6.6.
- **History of this note:** written for `stats-06` / `stats-09` (METHODS_01, 23–24 Nov), brought up to date for `stats-13` (METHODS_02, 6 Dec), brought in line with the reviewed code and DECISIONS (METHODS_03, 12 Dec) and put on the frozen runs (its second pass, 13 Dec). The earlier reviews and runs are kept in section 5 as the record.
- **Numbers** are those of `stats-18`, read from its tables (`trials/review2/stats/frozen.py`, `frozen2.py`, `frozen3.py`, logs beside them; trial, not used). The fits of the 24 units (b, a, rates, Mmax, the large-event checks) equal `stats-13`, the run this note was written on; what differs is in section 5, "The frozen runs". A number with another run id is the record of that run. Numbers marked "trial" come from the dry tests of the review (`trials/review2/stats/`).
- **Hazard sizes** are those of `haz-18` (`tables/tornado.csv`): the smallest and the largest change of a row against the reference over the 25 sites, PGA, SA(0.2) and SA(1.0), 475 and 2475 years, in % of the hazard of its family (interface or in-slab). Earlier versions of this note gave sizes from older hazard runs, read in other ways; the two are not comparable.
- **Not in the frozen model:** what was decided or found after the freeze, in section 1, "After the freeze".
- **Origin of every rule:** one tag per row of the rules table (section 2): *published* (key and page, "read" or "not read"), *ours, approved by Pablo* (his words and date), *ours, not approved* (listed at the top of section 2). Values and rules set or kept after a result was seen are listed in section 2, "Chosen after a result".
- **Rules:** D-STA-*, D-MAG-09, and the STATS parts of D-IF-01, 02, 03, 07, 10, 16, D-CLS-14, D-IS-04, 05, 07, D-CR-01, 05, 06, 16 in `orchestration/DECISIONS.md`, with its blocks of 9, 11 and 13 Dec.
- **Settings:** `config/stats.yaml` (rows: `config/stats_nll.yaml`, `config/stats_band20.yaml`, `config/stats_band125.yaml`, `config/stats_hg.yaml`).
- **Code:** `src/psha9/stats/`, as reviewed on 11 Dec (REVIEW_01 to REVIEW_03, `orchestration/REVIEW_STATS.md`). The chain is five stages: `run`, `extend`, `geodetic`, `uncertainty`, `planes`. It reads nothing outside the repository: the comparison tables with psha_chile8 are gone (Pablo, 11 Dec).
- **Who reads it:** IF, IS and CR read the fits, the moment-constrained rows, the (a, b) branches, the planes and the depth model (`docs/methods/INTERFACE.md` for the interface).

## 1. Method

### Units
The rates are fitted per unit. An event counts in a unit with its class weight, only inside the unit's area (D-DAT-01).
- **Interface.**
  - The **margin** (15.5–45.55° S) is the only interface unit of the model (D-IF-03).
  - The **six master units** (`master1`–`master6`, limits 37, 29.9, 25.5, 23.3, 19.1° S) serve the tornado row `master_own`.
  - The **seven segments** (seg1–seg7, limits 45.55 | 37 | 32 | 29.9 | 26 | 23.3 | 19.1 | 15.5° S) are kept as the record: no source reads them, and D-STA-16 and the segmentation record cite them.
  - An interface event belongs to the segment whose edge–60 km footprint holds its epicentre. An event outside every footprint goes to the nearest one, so 1600, 1784 and 1913 off southern Peru stay in seg7.
  - A master unit takes the segments it holds. seg5, the only segment a master limit cuts, is split at 25.5° S by the epicentre, an event on the limit going to the southern unit (`stats/run.py:master`).
- **In-slab:** the classes shallow, intermediate and the Jujuy nest, inside the in-slab area.
- **Crustal:** the classes forearc, arc, backarc and Patagonia inside the crustal area.
- **Regional units**, for the comparison of faults with seismicity only (CR): the arc south of 38° S (`arc_lofs`) and the forearc on land (`forearc_inland`), each with its class b, table and Mmax.
- **No fit:** events north of 15.5° S, east of the areas, outer rise, deep-focus and `outside` events.

### Completeness
Completeness depends on the network, so on place and time, not on the tectonic class (D-STA-01).
- **How Mc(t) is measured.** Moving windows of 250 events (step 50), 30 bootstrap resamples each, read on all events from Mw 3.5 inside the crustal or in-slab area.
  - Mc of a window is the larger of two estimates, each as its paper gives it (DECISIONS, 13 Dec, item 19; in the code since FINAL_03, in the model from the final run):
    - **b-value stability** (woessner_wiemer_2005 p. 689, read; after Cao and Gao 2002, not read). The first cutoff Mco where b differs from b_ave by no more than its Shi and Bolt error (eq. 4 of the paper; Shi and Bolt 1982 not read). b_ave is the mean b over half a magnitude from Mco: five cutoffs at 0.1 bins, Mco to Mco + 0.4.
      - The paper's formula sums from Mco = 1.5 to 2, six cutoffs at 0.1 bins, and divides by 5. Five is taken (Pablo, 13 Dec: "no sé, 5. La que tú recomiendas"). SeismoStats, the package of the Swiss Seismological Service, does the same: five cutoffs, "in line with the 5x0.1 in the orginial paper" (its `estimate_mc_b_stability`, main branch, fetched on 13 Dec; ZMAP itself not read). The frozen runs took six.
    - **The lower bound of Clauset et al.** (clauset_2009 pp. 671–672, eq. 3.9, and pp. 675–677, read). The cutoff that minimises the Kolmogorov–Smirnov distance between the events at and above it and the exponential fitted to them. Then the plausibility test: synthetic samples that draw each event from the fitted exponential with probability n_tail / n and from the events below the cutoff otherwise, each fitted again with its own cutoff; p is the share with a larger distance, and the fit is ruled out at p ≤ 0.1. The frozen runs took the lowest cutoff not rejected at 0.1 and simulated the tail only, the cutoff held.
  - Ours: the windows of 250 events; taking the larger of the two; a cutoff keeps at least 50 events and is at most Mw 7.0; the exponential in its binned form with the maximum-likelihood b of the bins (Tinti and Mulargia 1987, not read), in both estimators; 200 synthetic samples (the paper asks 1 / (4 ε²) for an accuracy ε of p: 0.035 here; it used 1 000 to 10 000). Clauset et al. find the lower bound well with about 1 000 events above it (p. 672); our windows hold 250. Woessner and Wiemer take the mean of a bootstrap as Mc (p. 689); ours takes the window's Mc and its 16th percentile (the step rule below).
  - **The two estimates are not treated alike** (as coded; Pablo, 11 Dec: the estimator stays as coded and the run counts these windows). Where the KS estimate gives none (from the final run: the exponential ruled out at its best cutoff), the window takes b-stability alone. Where b-stability finds none, the window has no Mc and does not count, whatever the KS test gives.
  - **How often** (`stats-18`: `run.yaml`, `found.mc_windows`; columns `ks_none` and `ks_none_boot` of `mc_series.csv`): of 1 629 windows (1 153 on the margin, 476 on the seven segment series), 14 took b-stability alone and 171 have no Mc (125 of them on the margin). The 14: 12 on the margin, all with Mc 3.5–4.5, below the fit floor (windows of 2005–2027); one in seg1 (Mc 5.0, 1975) and one in seg6 (Mc 4.8, 1995). The same counts as the trial of the review on the inputs of `stats-13`. With the estimators as their papers (trial on `cat-35`, the margin's 1 153 windows): 221 windows take b-stability alone and 45 have no Mc.
- **Where it is read:** once for the whole margin, and once per segment on the events inside its footprint.
- **The step rule** (ours). A magnitude is complete from the end of the last window whose Mc and its 16th bootstrap percentile lie above it; with no such window, from the first window. The steps are used as measured, with no persistence rule (D-STA-02), and a larger magnitude is never complete later than a smaller one: the table is a staircase that only goes down (Pablo, 9 Dec: "I will decide it should be monotonically decreasing").
- **On `stats-18`, from the fit floor up:**
  - the margin: Mw 5.0 from 1990 and 5.1 from 1964 (the 1990 step rests on one window, 1981 without it);
  - seg2: 5.0 from 1994, 5.1 from 1964; the other segments 5.0 from 1964.
- **For the final run** (the estimators as their papers; trial on `cat-35`, `trials/review2/stats/mc_methods.py`): the margin is complete at Mw 5.0 from 1975 instead of 1990, and 5.1 from 1964 stays. The whole change comes from b_ave over five cutoffs. Clauset's rule moves only steps below Mw 5 (4.1 from 2023, 4.2 from 2016), which no fit reads. The fits on the new table are in section 5, "FINAL_03".
- **Which table each unit takes:** the margin, the six master units, the in-slab and the crustal units take the margin's table; a segment its own.

Before 1964 the steps are Mw 7.0 from 1905, 7.5 from 1830 and 8.5 from 1550 (D-STA-03).
- **How they were read.** Where the counts of each 0.5 band stay consistent with the instrumental Gutenberg–Richter line: 5-year blocks, BIC, a step kept only if it reaches 10 years before 1964.
- **8.5 from 1550** is the start of the historical record of the margin, not an event.
- **1830 rather than 1845.** The automatic rule gives 1845 for the 7.5 step, which would leave out 1833 and 1835. 1830 is kept; Hakimhashemi–Grünthal gives 1834.
- **The automatic rule is ours** (psha_chile8; no reference). It sets no step now: the three steps are typed in, and the rule is written beside them every run.
- **The published checks.** The methods of Hakimhashemi and Grünthal (hakimhashemi_2012 pp. 2531–2533, 2539, read) and Albarello et al. (albarello_2001 pp. 1695–1697, eqs 2, 5, 6, 7, read) run as checks, written each run in `historical_checks.csv` and `figs/historical.png`.
  - Our reading of Hakimhashemi–Grünthal differs from the paper in three details: the bands are [M, M + 0.5), the paper's classes M ± 0.25 (p. 2539, Table 1); the F-test is two-sided (the paper does not say); the first 10 intervals are not tested (the paper, p. 2533, notes the instability below 10 and says it "cannot be a rule").
  - Albarello as the paper; the 10-year interval and the start in 1500 are ours.
- On `stats-18`, for Mw 6.0 / 6.5 / 7.0 / 7.5 / 8.0 / 8.5:

  | | 6.0 | 6.5 | 7.0 | 7.5 | 8.0 | 8.5 |
  |---|---|---|---|---|---|---|
  | Hakimhashemi–Grünthal | 1997 | 1970 | 1904 | 1834 | 1570 | none |
  | Albarello | 1947 | 1947 | 1927 | 1927 | 1747 | 1747 |
  | the automatic rule | 1964 | 1940 | 1905 | 1845 | 1500 | 1500 |
  | the table | 1964 | 1964 | 1905 | 1830 | 1830 | 1550 |

- **On synthetic catalogues** with a known table (psha_chile8 `fits/tables/synth_table.csv`, `fits/FITS.md` section 9):
  - the automatic rule puts the 7.0 step 30–75 years early;
  - Hakimhashemi–Grünthal has a median error of −20 to −59 years at 7.5;
  - Albarello runs early on synthetic catalogues (psha_chile8 `fits/FITS.md`: 7–38 years up to Mw 7.0, 53–123 years at 7.5), and for the classes of Mw ≥ 8 it returns a year set by the span of the record more than by the data (about 1650–1700). On the real catalogue its answer for Mw ≥ 7.5 is late: 1927 against the table's 1830. psha_chile8 read that late answer as a hint that the 19th-century record above 7.5 is short. "Places completeness late on synthetic catalogues", as an earlier version of this note had it, was wrong (flag 5).
  - **Checked with our code** on 300 synthetic catalogues from the margin fit with the table's steps (`trials/review2/stats/albarello_synth.py`; trial). Where three in ten of the earlier events survive, as in a historical record, Albarello is early: a median of 18 years at Mw ≥ 7.0, 23 at 7.5 (5–95 %: 183 early to 37 late) and 123 at 8.0. With nothing before the steps it is within 2 years at 7.0 and 17 years late at 7.5. For Mw ≥ 8.5 it returns about 1667 in both cases, against a true 1550.

**Periods per family** (D-STA-05).
- **Interface:** the whole table.
- **In-slab: from 1964.** From 1905 the intermediate class fails the large-event check (14.1 fitted, 24.8 observed), because 13 of its 20 events of Mw ≥ 7 in 1905–1963 are still Abe mB values.
- **Crustal: from 1976, plus a step at Mw 7.5 from 1905.** That brings in Aysén 1960 and the 1949 Magallanes events: those events happened and were observed.
  - With the step, the Patagonia fit expects 0.04 events of Mw ≥ 7.5 against 1.42 observed (`orchestration/archive/STATS_2.md`); the run checks Mw ≥ 7 and ≥ 8 only, and at Mw ≥ 7 Patagonia passes by the half-event tolerance (0.1 expected, 1.4 observed). Stated in the paper (D-CR-16).
- **The runs behind the catalogue rows** (`stats-19`, `stats-20`, `stats-21`) take the tables, Mc series and Mc map of the reference run, not measured again: their `completeness.csv`, `mc_series.csv` and `mc_nodes.csv` equal those of `stats-18`. Ours, a session default; approved on 13 Dec with the technical items ("sí, está bien"). The claim behind it: completeness does not depend on the class, and their catalogue builds equal the reference build. `stats-22` takes the instrumental steps of `stats-18` and its own historical steps.

### Fits
- **The floor.** Every fit starts at Mw 5.0 (D-STA-04): below it, b moves by more than its spread and in opposite directions per family, which points to the magnitudes below 5, not to the seismicity.
- **Rates and b from the full catalogue** in every family (D-STA-07).
- **The estimator.** Maximum likelihood on the completeness table (weichert_1980, not read). The counts are weighted sums, not whole events: each event counts at its class weight (the catalogue's rule; a likelihood on fractional counts has no reference in our notes) times exp(−β²σ²/2), with its own magnitude error σ and the β of the fit (CEUS-SSC, epri_2012 eqs 3.3.1-1 and 3.3.1-2, PDF p. 187, read): the net effect of magnitude errors on the rates, without moving any magnitude. It removes 7–13 % of the counted events per unit, and historical events (σ 0.5) count about 0.55 each.
  - **How ours differs from the report.** The report gives one factor for a catalogue of observed magnitudes and, in its final procedure, a count per event with the opposite sign for magnitudes that are regression estimates (eq. 3.3.1-11). We apply the factor of eq. 3.3.1-1 per event to every magnitude, converted ones included (psha_chile8 DECISIONS: "the same rule for all events, no logic-tree branch, no cap on sigma (Pablo, 15 Nov)"; attributed to him there, not quoted).
- **The catalogue ends** one day after its last event (ours, approved on 13 Dec with the technical items; 1 / 366 yr on every period).

**Shapes and Mmax** (D-STA-09, D-STA-10).
- **Two shapes,** each by its own likelihood up to Mmax: the tapered Gutenberg–Richter line (reference) and the line truncated at Mmax (a tornado row). Both forms are kagan_2002 p. 523, eqs 11 and 9 (read). Holding the corner fixed in the fit, instead of fitting it, is ours.
- **Mmax** is the largest event of class weight 1 in the unit, of any year, plus 0.2 (0.0 and 0.4 as tornado rows). Ours: the 0.2 has no reference (pagani_etal_2021 p. 230, read, speaks of "a delta (such as 0.5)"). Two exceptions:
  - the arc: 7.7 (Aysén 1960), no pad (D-CR-06);
  - a master unit: at least the magnitude whose median rupture fills it (below).
- **The corner** of the tapered line follows from Mmax and b (kagan_2002_b p. 733, eq. 12, read), so both shapes release the same moment rate. The equation is the paper's (it relates distributions of equal moment rate); using it to set the corner from our Mmax is ours.
- **Output.** The fits give parameters (rate above 5.0, b, Mmax, corner); the source stages turn them into bin lists (D-STA-11).

**b, uncertainty and checks.**
- **b** (D-STA-12). Each unit has its own b when it holds at least 30 complete events, else the b of its family (the rule of ESHM20, danciu_2021 PDF p. 47, read).
  - Ours against the report: 30 or more (the report: more than 30), and the report's other conditions (b inside 0.70–1.15, removing bins) are not applied.
  - Every unit has its own b except Patagonia and the two regional units (their class b, Pablo 27 Nov).
  - Every crustal own b lies inside ESHM20's range 0.70–1.15.
- **Uncertainty: three ways** (D-STA-08; the three are tornado rows):
  - 2 000 resamples of whole nearest-neighbour sequences (each cluster enters a Poisson(1) number of times), so clustering moves both the rate and b (the reference; ours, no published use found, see "Confidence bounds" below);
  - the Poisson band of the rate widened by the dispersion of counts in 2-year windows, a negative binomial (kagan_2010 p. 1317, eq. 32, read; rollins_2024 pp. 155, 161–163, cited in METHODS_01 and not opened again in the review), b keeping its Poisson spread. Ours: the 2-year window, the dispersion measured inside each completeness period and never below 1;
  - the Poisson covariance of the fit, H⁻¹ J H⁻¹ with the squared event weights in J (our derivation).
  - The corner stays fixed in all three. The bands of N under the two covariance methods are a normal of log N (ours; approved on 13 Dec, "sí").
  - **What supports the reference method** is a synthetic check (1 800 ETAS-like catalogues, STATS_07) read on the most clustered quarter of the catalogues, where whole sequences cover the true rate in 0.87–0.99 of cases and b in 0.84–0.96; on all catalogues they cover N(≥ 5) in 0.28–0.83 (nominal 0.90). The criterion written before the run named no subset (section 2, "Chosen after a result").
- **The large-event check.** It compares the events of Mw ≥ 7 and ≥ 8 the fit expects inside the table with the weighted count observed, in the 5–95 % band of a negative binomial with the dispersion of the clusters (Σc² / Σc over the cluster sizes, never below 1; ours), with half an event of tolerance on both sides for weighted counts. Every unit of `stats-18` passes, the six master units included.
  - The half event is ours: it was in the psha_chile8 code with no line that set it. Kept and stated (Pablo, 11 Dec: "dejémoslo así ... es fácil de explicar"). Patagonia passes Mw ≥ 7 only by it, and it sets the edge of the nearest-neighbour margin row.
- **Checks of b only:** Kijko and Smit (kijko_smit_2012), b-positive (vanderelst_2021) and the binned estimate of Tinti and Mulargia (1987, not in REFERENCES); none read.
- **The fits hold b inside 0.2–3.0** without a message (numerical; approved on 13 Dec with the technical items). In `stats-18` b is 0.81–1.21 in the fits, 0.61–1.21 in the declustered fits and up to 1.50 in the scan of the floor: none at a bound.

| unit | events | b (sd) | rate ≥ 5.0 / yr | Mmax | N(≥ 7) / yr | Mw ≥ 7 fitted / observed | Mw ≥ 8 fitted / observed |
|---|---|---|---|---|---|---|---|
| interface margin | 2 292 | 0.957 (0.026) | 29.27 | 9.7 | 0.356 | 55.8 / 57.3 | 11.2 / 14.6 |
| master1 (45.55–37° S) | 233 | 0.864 (0.095) | 2.95 | 9.7 | 0.055 | 9.0 / 11.7 | 2.2 / 3.1 |
| master2 (37–29.9° S) | 1 064 | 1.005 (0.037) | 13.64 | 9.2 | 0.133 | 20.3 / 14.4 | 3.5 / 4.7 |
| master3 (29.9–25.5° S) | 342 | 0.879 (0.040) | 4.11 | 8.8 | 0.072 | 11.1 / 8.0 | 2.1 / 1.7 |
| master4 (25.5–23.3° S) | 113 | 0.815 (0.082) | 1.54 | 8.4 | 0.035 | 5.3 / 5.8 | 0.6 / 1.0 |
| master5 (23.3–19.1° S) | 300 | 1.008 (0.065) | 4.07 | 9.1 | 0.039 | 6.0 / 8.6 | 1.0 / 1.9 |
| master6 (19.1–15.5° S) | 240 | 0.959 (0.063) | 2.98 | 9.2 | 0.036 | 5.6 / 9.2 | 1.1 / 2.3 |
| seg1 (45.55–37° S) | 244 | 0.844 (0.089) | 2.84 | 9.7 | 0.058 | 9.6 / 11.8 | 2.5 / 3.2 |
| seg2 (37–32° S) | 702 | 1.025 (0.055) | 9.16 | 9.2 | 0.082 | 12.4 / 10.5 | 2.0 / 3.7 |
| seg3 (32–29.9° S) | 369 | 0.927 (0.038) | 4.28 | 8.5 | 0.059 | 8.7 / 3.8 | 1.0 / 1.0 |
| seg4 (29.9–26° S) | 339 | 0.863 (0.041) | 3.67 | 8.7 | 0.069 | 10.5 / 6.6 | 1.9 / 1.7 |
| seg5 (26–23.3° S) | 154 | 0.818 (0.066) | 1.91 | 8.2 | 0.043 | 6.3 / 7.2 | 0.4 / 1.0 |
| seg6 (23.3–19.1° S) | 316 | 0.971 (0.059) | 3.87 | 9.1 | 0.044 | 6.8 / 8.7 | 1.2 / 1.9 |
| seg7 (19.1–15.5° S) | 260 | 0.932 (0.060) | 2.86 | 9.2 | 0.039 | 6.1 / 9.3 | 1.2 / 2.3 |
| in-slab shallow | 1 582 | 1.139 (0.047) | 8.77 | 7.9 | 0.043 | 2.7 / 2.6 | 0 / 0 |
| in-slab intermediate | 1 653 | 1.177 (0.030) | 25.50 | 8.2 | 0.110 | 6.9 / 10.7 | 0.2 / 0 |
| Jujuy nest | 225 | 1.208 (0.097) | 3.46 | 7.4 | 0.009 | 0.6 / 1.0 | – |
| crustal, all classes | 1 139 | 1.022 (0.075) | 7.08 | 7.9 | 0.059 | 3.9 / 4.7 | – |
| crustal forearc | 899 | 1.036 (0.080) | 3.44 | 7.3 | 0.016 | 0.8 / 1.3 | – |
| crustal arc | 91 | 1.094 (0.143) | 1.59 | 7.7 | 0.009 | 0.5 / 0.9 | – |
| crustal backarc | 132 | 0.949 (0.235) | 1.88 | 7.7 | 0.020 | 1.2 / 1.0 | – |
| crustal Patagonia | 15 | 1.022 (family) | 0.20 | 7.9 | 0.002 | 0.1 / 1.4 | – |
| arc south of 38° S (arc b) | 38 | 1.094 | 0.71 | 7.7 | 0.004 | 0.2 / 0.9 | – |
| forearc on land (forearc b) | 253 | 1.036 | 1.53 | 7.3 | 0.007 | 0.3 / 0 | – |

Notes on the table:
- **Events:** events with weight above 0 inside the table; tapered fits; counts inside the table, weighted.
- **Against `stats-13`:** b, a, the rates, Mmax and the checks of the 48 rows (24 units, two shapes) are equal. The standard deviations and the bands moved in the eight units whose nearest-neighbour clusters changed (section 5, "The frozen runs"); in this table seg2 (0.058 → 0.055), the forearc (0.078 → 0.080) and the backarc (0.240 → 0.235).
- **`stats-13` against `stats-11`** (Report STATS_09), only the two changes the catalogue update was expected to bring leave the bootstrap spread:
  - the margin's N(≥ 8) rises 1.0 % (1575 at Mw 9.0);
  - the shallow in-slab Mmax falls 8.2 → 7.9 and its N(≥ 8) −74 %: 1647 is now intermediate, so its largest weight-1 event is 1913 (Mw 7.7).
- **Weight-1 events** (D-STA-15, `figs/weight1.png`, columns `*_w1`): they give 0.25 of the margin's rate above Mw 5.0, 0.30 of the shallow in-slab and 0.27 of the forearc, and 0.91–1.0 of the rates of the intermediate in-slab, the nest, the arc, the backarc and Patagonia.

### The six master units
They are fitted here so that the tornado row `master_own` reads a STATS run (D-IF-03; Reports IF_07, IF_08). The row is Pablo's (5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)"); the details below (the split of seg5, the surfaces, Mmax at least the filling magnitude) are session defaults after IF's trial, approved on 13 Dec with the technical items ("sí, está bien").
- **Limits** (`config/stats.yaml` `interface.master`): 37, 29.9, 25.5, 23.3 and 19.1° S.
- **Fit:** each unit has its own fit on the margin's completeness table.
- **Mmax:** the larger of the largest weight-1 event + 0.2 and the magnitude whose median rupture fills the unit (`stats/run.py:masters`, `top`).
  - The filling magnitude inverts OpenQuake's `StrasserInterface` (area on Mw, to 0.1) on the unit's surface. The moment-constrained model reads the same table of Strasser et al. the other way (Mw on area, below); the two give different magnitudes for one surface (9.67 and 9.29 on the margin) and are not to be compared. The surface: the edge–50 km footprints of its segments as for the budget, seg5 shared by the map area of its footprint on each side of 25.5° S.
  - Surfaces 147 250, 126 051, 73 154, 36 088, 79 334 and 76 862 km²; filling magnitudes 9.1, 9.0, 8.8, 8.4, 8.8 and 8.8 (south to north), as in Report IF_07.
  - The filling magnitude sets Mmax in master3 (8.8) and master4 (8.4).
  - The rule also applies to the pad rows.
- **Against the IF_08 trial** (on `cat-23`, the same code reproduces it exactly): only master1 moves (b 0.883 → 0.864, N(≥ 8) +14 %, 1575) and master2 (N(≥ 8) −2 %, 1751).
- **(a, b) branches,** 95th / 5th of N(≥ 8.8 or Mmax − 0.3): 23.6, 3.2, 3.4, 10.6, 10.6, 9.2 (whole sequences; master2 3.1 in `stats-13`).

### Declustering
Rates do not come from declustered catalogues (D-STA-07, Pablo 1 Dec: "It is settled no declustering for rates, yes for spatial field"). Declustering serves two purposes: the spatial pattern of the in-slab and crustal sources (nearest neighbour alone, D-STA-13), and the declustered fits that are tornado rows.
- **The catalogue is declustered** per family (each event in the family of its largest class weight, never removed because of an event of another family), from Mw 4.5, over the whole span.
- **Four algorithms:**
  - nearest neighbour (zaliapin_benzion_2013, no PDF, not read, so how the code differs is known from our notes only): fractal dimension 1.6; epicentral distance; one threshold of log10 η from a two-Gaussian mixture of the events since 1964, −6.09 (`stats-18`: −6.087; −6.082 in `stats-13`).
    - Ours, as changed: run inside each family; the largest event of a cluster kept, not the first; the threshold from the events since 1964 (psha_chile8 DECISIONS, "(Pablo, 15 Nov, B12)"; Pablo, 9 Dec: "NN is okay, can decide it for myself, as long as we have the tornado").
    - Ours, session defaults, approved on 13 Dec ("sí"): distances of at least 1 km; the b given to the method is an open-line fit of all events on the margin's table, 1.050.
  - the window sets of Gardner and Knopoff (1974), Grünthal and Uhrhammer (1986), as given by van Stiphout et al. (vanstiphout_2012 pp. 9–10, eqs 1 and 3 read and equal; the originals have no PDF), with the foreshock window equal to the aftershock window (ours) and an event removing only events of its own family (ours).
    - **The Grünthal window follows OpenQuake** (`GruenthalWindow`, 3.26.2, source compared), not eq. 2 of van Stiphout et al., which is misprinted: it prints a square where the window has a square root, and the two magnitude ranges of the time window the other way round; as printed the window is about 10¹⁷ km at Mw 6. Kept (Pablo, 11 Dec; a tornado row only).
  - Reasenberg (1985) is not used: it could not be checked against the paper.
- **Declustered fits** keep the completeness table and Mmax of the full catalogue (ours, a session default; approved on 13 Dec with the nearest-neighbour details).
- **The nearest-neighbour clusters** are also what the reference bootstrap resamples whole. In `stats-18`: 15 748 events of Mw ≥ 4.5 in 12 134 clusters (12 128 in `stats-13`).

| `stats-18` | full | nearest neighbour | Gardner–Knopoff | Grünthal | Uhrhammer |
|---|---|---|---|---|---|
| interface b (b-positive of the full catalogue 0.917) | 0.957 | 0.902 | 0.762 | 0.718 | 0.839 |
| interface N(≥ 5) / N(≥ 7), × full | 1 / 1 | 0.50 / 0.65 | 0.30 / 0.74 | 0.26 / 0.77 | 0.30 / 0.52 |
| intermediate in-slab N(≥ 5) / N(≥ 7), × full | 1 / 1 | 0.96 / 0.99 | 0.63 / 1.35 | 0.53 / 1.58 | 0.86 / 1.02 |
| interface events of Mw ≥ 7.5 removed | 0 | 8 | 3 | 3 | 12 |

**What the declustered fits do.**
- **b.** The window methods put the interface b 0.08–0.20 below the b-positive of the full catalogue; nearest neighbour 0.015.
- **Large-event checks.** Every method passes them in every unit, except the nearest-neighbour margin at Mw ≥ 8 (both shapes): 8.5 / 8.3 events expected, 14.0 observed, against a band that reaches 13 plus half an event.
  - It sat at the edge in `stats-11` (13.4).
  - 1575 at Mw 9.0 (D-CAT-26) now enters the 8.5 window from 1550 at a magnitude-error weight of 0.83, and 1751's weight falls from 0.83 to 0.59 (σ 0.3 → 0.5): net +0.59.
  - The Uhrhammer margin, which failed in `stats-11` (cut shape), now passes at the edge (13.4 against 13.5).
- **The two doubtful nearest-neighbour links** (`declustered_nn.csv`, columns `parent`, `log10_eta`) are kept as the method gives them and named in the paper:
  - 1751 (Mw 8.5) takes Concepción 1657 (Mw 8.0) as its parent, log10 η −6.42 (the same historical epicentre, 94 years apart): 1657 is removed;
  - Arauco 1975 (Mw 7.7) takes Valdivia 1960 as its parent, log10 η −6.43: 1975 is removed.

### Nodal planes
Unchanged since `stats-11` (`stats-18/npd.csv`, equal to that of `stats-13`; D-CR-05, D-IS-07).
- **Typing.** Mechanisms of the events inside each class's completeness table, each at its class weight, are typed by the plunges of their P, T and B axes (frohlich_1992 p. 195, read: the limits and the 35.26°). Ours against the paper: an oblique ("odd") mechanism takes the type of its largest plunge (Pablo, 20 Nov: "No, dont want an extra class/sm.").
- **Types kept.** Each class keeps its two largest types, each at least 10 %; the weights are renormalised to 1, so the share dropped is below 10 % per type.
- **The representative mechanism** of a type is the best double couple of its summed moment tensor, each event at unit moment times its weight (kostrov_1974: no PDF, nobody has read it; Pablo approved it as "our current method (referenced)" and gets the paper, 11 Dec). It is reported beside the planes; the model uses the typed planes: one nodal plane per type, chosen with Pablo class by class, at the full type weight.
- **Too few mechanisms.** A class with fewer than 15 weighted mechanisms takes its fault system's mechanism (only Patagonia).
- **The arc** is split at 19.1° S for its mechanisms only.

| class | type, plane (strike / dip / rake), weight |
|---|---|
| in-slab shallow | normal 0/65/−100 (0.51); reverse 355/35/80 (0.49) |
| in-slab intermediate | normal 350/65/−90 (0.84); strike-slip 330/80/−130 (0.16) |
| Jujuy nest | normal 350/65/−100 (1.00) |
| forearc | normal 150/55/−90 (0.46; NW, as the Pichilemu fault); reverse 350/35/85 (0.54; N–S splays) |
| arc, south of 19.1° S | strike-slip 10/90/180 (0.89); normal 30/60/−125 (0.11) |
| arc, north of 19.1° S | normal 320/45/−75 (0.53); strike-slip 120/80/−15 (0.47) |
| backarc | reverse 10/55/95 (0.71); strike-slip 135/75/−10 (0.29) |
| Patagonia | strike-slip 110/90/0 (1.00, Magallanes–Fagnano) |

### The slab depth model
For each in-slab cell, the depth zone runs from the Slab2 top to the top plus 0.439 of the Slab2 thickness: the fraction that holds 95 % of the in-slab weight (`stats-18`: 0.4387; 61 540 events, weight 41 262).
- **Slices.** The zone is cut into three equal slices. Each slice's weight is its share of the events, spread over the cells with a fixed 25-neighbour kernel (power 1.5, floor 5 km). The hypocentre of a slice is the median depth of its events.
  - The kernel's form is helmstetter_2007 eq. 2 (read); 25 neighbours, the 5 km floor and the 500 km reach are settings carried from psha_chile7 (the reach: a modelling choice, Pablo 11 Dec). Each event's weight is spread to sum to its own weight inside the reach.
  - **Smoothing of the slices** (ours, from psha_chile8, in no decision until 11 Dec: "practical"): one event is added to each slice before the shares are taken; a slice with fewer than 5 events takes its middle as hypocentre; hypocentres are kept 0.5 km inside the slice; the zone is at least 6 km thick. Not measured; by construction small where a cell has many events, and it pulls the shares toward one third where it has few.
  - IS applies its calibrated pattern kernel to the depth model inside its own stage (D-IS-01, D-IS-04).
- **Events:** those of our catalogue from 1990 with their in-slab weight. Left out: ISC, CSN web and ComCat depths (long tails below the slab), local-network depths east of the Chile border, and the nest.
- **Riedel-Hornig et al.** (riedelhornig_2026) serves only for testing: it puts the zone at 0.475.
- **One layer at the median** (0.219 of the thickness) is a tornado row (D-IS-05).
- **In the runs behind the catalogue rows:** with NonLinLoc depths (`stats-19`) the zone fraction is 0.454; with the ± 20 km band (`stats-20`) 0.444; with the ± 12.5 km band (`stats-21`) 0.435.

### Moment budget and the moment-constrained model
**The budget** is χ μ A v (D-IF-02), the product GEM uses (pagani_etal_2021 p. 230, read): coupling χ 0.7, 0.8 and 0.9 (0.8 in the tree, the other two tornado rows), μ 30 GPa, convergence 6.7 cm/yr (6.6 in the frozen runs), and A the fault surface of the edge–50 km footprint.
- **μ 30 GPa** is a convention (Pablo, 11 Dec); carried from psha_chile7 (6 Oct) with no reference. GEM uses 32 GPa (p. 230): + 6.7 % on the budget.
- **6.7 cm/yr** is one value for the whole margin: the convergence of the Nazca and South American plates as Métois et al. give it (metois_2013 p. 1, read: "At these latitudes, the Nazca and South American plates converge at a rate of 67 mm yr⁻¹", after Angermann and Klotz 1999, Kendrick et al. 2003 and Vigny et al. 2009; "these latitudes" are 18–24° S). Decided by Pablo on 13 Dec for the final run (DECISIONS, "One final run", item 12: "ok use metois"; "I dont wanna calculate poles, just use a referenced value"). Ours: taking the value of 18–24° S for the whole margin.
  - It replaces 6.6 cm/yr, carried from psha_chile7 with no reference. The frozen runs (`stats-18`, `if-10`, `haz-18`) were built with 6.6, and the numbers of this note are theirs until the final run.
  - It is the total plate speed, not the trench-normal rate (Pablo, 13 Dec: "no hay que poner la velocidad normal a la fosa, hay que poner la total").
  - **No effective convergence** (Pablo, 13 Dec; a limitation to state). The budget takes the whole plate motion and leaves it to the coupling χ to say how much the megathrust stores. The same paper takes off the part an Andean block carries at 18–24° S, 10–12 mm/yr or 15 % of the convergence, and puts 56 mm/yr on the interface there (metois_2013 p. 1, summary). 56 against 67 mm/yr is the budget of a coupling of 0.67 instead of 0.8, just outside the row of coupling 0.7 (my arithmetic).
  - **Against Angermann's vector** (angermann_1999 p. 332, Table 2, read; trial `convergence.csv`): on our western edge, 15.5–45.55° S, it gives a speed of 6.4 cm/yr (6.1 at 15–20° S to 6.55 at 35–45° S) and a trench-normal rate of 5.9 cm/yr; the paper observes 6.6 cm/yr at Robinson Crusoe Island (p. 329). 6.7 is 4.5 % above the margin's mean speed by that vector.
  - **What 6.7 changes** (a dry check on the rows of `stats-18`, `trials/review2/stats/convergence67.py`; trial, no run): the budget + 1.5 %; the margin fit releases 0.701 of the budget at χ 0.8 (0.711 with 6.6); the characteristic earthquake of the model's list comes once per 583 yr (614); in that list N(≥ 8) + 0.2 %, N(≥ 8.5) + 0.6 %, N(≥ 9) + 1.6 %, and in the mean of the two rate models N(≥ 9) + 0.9 %. Events expected inside the table: 27.65 of Mw ≥ 7.5 (27.61) and 6.87 of Mw ≥ 8.5 (6.83), against 32.3 and 8.3 observed.
  - The Antarctic plane is built with the trench-normal rate (1.97 cm/yr; the total there is 2.02). Under the coupling rule its source rate does not depend on which of the two is typed. Flag 7.
- **The surface** is the map area of the footprint divided by the cosine of the Slab2 dip, 4–6 % above the map area (margin 538 743 km²). Ours (a session default of STATS_06), reviewed on 11 Dec and left: GEM also uses a 3-D surface, the mesh of the complex fault, and ours is 1.1 % above the mesh of `if-08` (`orchestration/REVIEW_MOMENT.md`).

**Seismic moment of each fit** (`moment_rates.csv`, D-STA-17).
- The margin fit releases 0.569 of μ A v, 0.711 of the budget at χ 0.8 (5–95 % 0.50–0.99; 0.48–1.00 in `stats-13`).
- The segments release 0.17–0.65 of their budgets (seg1 0.65).
- No seismic branch is clipped above the budget (Pablo, 13 Dec: "sí, margen completo"). In `stats-18` the 95th percentile of the margin is 0.99 of the budget at χ 0.8 (1.13 at χ 0.7) and that of seg1 1.82. A fit itself is above its budget only where the 0.4 pad and χ 0.7 are taken together (margin 1.04 tapered and 1.07 cut; seg1 1.02 cut).

**The moment-constrained model** (D-IF-01; "rule H" in the code and older notes, rows `construction` = `H` of `fits_geodetic.csv`), built for the margin and each segment, at each χ, with its bootstrap band:
- the catalogue line (rate, b, tapered shape) is kept below the largest events;
- the cap is the larger of the fitted corner and the median magnitude of the unit's area, Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1, read), so the cap never lowers a fitted corner. On the margin the area gives 9.29, so the cap is the corner, 9.484;
- the corner rises to the cap, and the rest of the budget goes into a Gaussian on the cap, σ 0.286 (the scatter of the same regression), so the total moment equals the budget.

**Where it comes from.** It is GEM's hybrid (pagani_etal_2021 pp. 230, 235, read) with the budget conserved: the same parts (a catalogue line, a Gaussian from Strasser's area relation with its σ), and two stated differences (Pablo, 11 Dec, after `orchestration/REVIEW_MOMENT.md`: "leave as is, write it in the report").
- The Gaussian holds only what the catalogue line does not release. In GEM's hybrid the Gaussian carries the whole budget and the higher of the two rates is taken in each bin, so the total is not tied to the budget (0.63 of it on our margin, trial of REVIEW_MOMENT).
- The list runs to Mmax, so it includes 1960 (Mw 9.5); GEM's ends at the characteristic magnitude + 0.5σ (9.4 on our margin).
- Ours, kept on 11 Dec: the cap at the fitted corner where it is above the area magnitude. Pablo's rule of 23 Nov reads "Cap the corner at the magnitude whose rupture fills the unit"; the session added "never below the fitted corner" (STATS_06), and on the margin that addition sets the cap (9.484, not 9.29). GEM's own rule gives 9.29; a Gaussian on 9.29 moves the interface tree by +1.3 to +2.2 % (REVIEW_MOMENT, a tornado size, not a row).
- The characteristic part after Youngs and Coppersmith (youngs_1985 pp. 953–954) is how Pablo worded the rule; the model is not theirs.

**The Gaussian's cut.** STATS writes the lists with the Gaussian cut at ± 2σ. The model cuts it at −2σ and +0.5σ, and IF rebuilds it so (D-IF-13; `docs/methods/INTERFACE.md`).
- −2σ is the default of GEM's function (oq-mbtk `get_dt_gaussian`, read in REVIEW_MOMENT; not in our environment); the paper gives no lower cut. +0.5σ is the paper's text (p. 235); its Fig. 6 (p. 237) looks like +2σ, so text and figure disagree.
- At χ 0.8 with ± 2σ, the margin's characteristic earthquake comes once per 1 178 yr (5–95 % over the resamples: 0 to once per 659 yr; 641 in `stats-13`). With IF's cut, once per 614 yr (`if-10`).
- Record: Mw ≥ 7.5 since 1830, 27.2 expected and 32.3 observed; Mw ≥ 8.5 since 1550, 6.5 and 8.3. The second window (7.5 since 1830) and reading the check from a Poisson probability of the summed count were added by the session; Pablo asked for 8.5 since 1550.

**No other construction is in the code or the table** (Pablo, 11 Dec). The constructions A (rates scaled), B (corner raised) and C (b lowered for the budget), their likelihood-ratio test and its cluster factor were removed in the review; they stay in TRIED_AND_DROPPED #46. `fits_geodetic.csv` of `stats-18` has 66 rows (324 in `stats-13`): 18 seismic fits (the margin, the seven segments and the Antarctic plane, two shapes each) and 48 moment-constrained rows (eight units, two bottoms, three χ, tapered). The 64 rows of the margin and the segments have the rates, corners and record counts of `stats-13`; their bootstrap columns (the bands, the range of the characteristic rate) moved in 10 rows, the bands by up to 3 % (the clusters, section 5). For the record, on the margin at χ 0.8 (`stats-13`): A expects 37.7 events of Mw ≥ 7.5 against 32.3 observed, C 34.5, B 26.9.

### The Antarctic plane rows
The Antarctic interface uses the budget only (D-IF-10).
- **Its surface** is the plane of the catalogue's Antarctic class (D-CLS-14): PB2002 AN\SA from 46.2° S, dip 15°, 5–50 km.
  - It is read from the catalogue run's settings and built with DATA's functions and edge spacing; DATA's `data-09` held the old 30° plane (`data-11` has the same tables, FINAL_01; its plane was not looked at again here). Ours, a session default; approved on 13 Dec with the technical items.
  - 116 012 km² (66 065 on the old plane). The edges are written into the run (`antarctic_plane_edges.csv`) for IF.
  - The plane's deeper edges fold back at 48.2–49.7° S. Counted without the folds the surface is 114 283 km² (flag 4).
- **The plate rate is 1.97 cm/yr** (`stats-18`, `run.yaml`: `pb2002_normal_cm_yr` 1.97; the total speed 2.02): the trench-normal rate of the Antarctic plate relative to South America on the plane's trench (68 points, 46.2–52.1° S), from the PB2002 poles (bird_2002 p. 6, Table 1, read: AN 64.315° N, −83.984° E; SA 54.999° N, −85.752° E).
  - `stats-13` was built with 1.82 cm/yr and with the two longitudes typed with the wrong sign (east for west); with those poles the rate on this trench is 1.80. Corrected in the config on 11 Dec (Pablo: "arregla el error de tipeo de los polos antárticos"). The run writes the computed rate (`run.yaml`, `pb2002_normal_cm_yr`); the typed value is not read from it.
- **The rows:** b of seg1 (0.844), Mmax 8.5 with its Kagan corner (8.25), the rate from the budget alone at a coupling of 0.5. Two rows in `stats-18`, the tapered and the cut list (`stats-13` has 20, one per construction and coupling label); their `chi` column is empty and the coupling of the rows is the column `chi_an`.
  - At 1.97 cm/yr (`stats-18`): N(≥ 5) 3.97 and N(≥ 6) 0.569 per year, tapered (3.90 and 0.555, cut). In `stats-13` (1.82): 3.67 and 0.525.
  - Mmax 8.5 came "from the area" of the old plane (psha_chile8); the plane is 1.76 times larger now.
- **The count of the coupling rule** (DECISIONS, 13 Dec, item 17; in the code since FINAL_03, in the model from the final run): every event of Mw ≥ 6 with its epicentre in the surface footprint of the plane, whatever its class, each as one event, from 1960, the first such event of the instrumental record. An event is left out only where a published mechanism rules out the interface. Pablo, 13 Dec: "we might be dismissing antarctica events because of the buffer classification wrong, we should get all events within the footprint for safety"; "Ok. Approved".
  - On `cat-35` and the plane of `stats-18` (trial `antarctic_count.py`): five events, 1960-05-23 (Mw 6.1), 1960-06-02 (6.6), 1963-05-19 (6.4), 1972-02-09 (6.0) and 2024-11-08 (6.3). From 1964, where Mw 6 is complete in the table: two.
  - 1970-06-14 (Mw 6.5) is 20 km outside the footprint, and on the exclude list of the config (strike-slip by its WWSSN mechanism, as DECISIONS records it; the abstract was not read here).
  - The run writes the events (`antarctic_events.csv`) and the two counts in the Antarctic rows (`footprint6_1960`, `footprint6_1964`).
- **The events of the class since 1964** (the count of the frozen runs; still written, for the record):
  - Mw ≥ 5: 14 events, 10.9 weighted;
  - Mw ≥ 6: 2 events, 1.03 weighted (2024-11-08 Mw 6.3 at 0.97; 1972-02-09 Mw 6.0 at 0.07).
- **The coupling.** IF sets it by Pablo's rule on these rows (`docs/methods/INTERFACE.md`). The rule fixes the source rate, not the coupling: 0.066 at 1.97 cm/yr (`if-10`; 0.0663 before rounding), 0.072 at 1.82 (`if-08`); N(≥ 6) of the source 0.075 per year either way (0.0751 and 0.0757, the rounding of the coupling to three decimals). The coupling is written with its rate, never alone (DECISIONS, 11 Dec).
  - **For the final run:** with five events since 1960 the rule gives 0.138 and N(≥ 6) 0.157 per year; with two since 1964, 0.088 and 0.100 (trial, on the row of `stats-18`). The rule is applied in `interface/build.py:coupling`, which has to read the new count.

### The (a, b) branches
For every unit three (a, b) pairs: the 5th, the fit and the 95th percentile of N(≥ 8.8, or Mmax − 0.3 if lower), weighted 0.185 / 0.63 / 0.185 (D-IF-07; extended Pearson–Tukey, keefer_bodily_1983 p. 597, eq. 6, read for the weights).
- Ours: the controlling magnitude (8.8 and the 0.3 have no reference; psha_chile8 DECISIONS, "(6 Oct) … (Pablo, 15 Nov)", attributed), and the pair itself: the (a, b) expected at that percentile under a normal with the covariance of (a, b) (a session default, approved on 13 Dec, "sí"; kept in STATS_07 although the replicates give 32 where the normal gives 36 on seg1).
- One set per uncertainty method (columns unprefixed, `nb_`, `poisson_`).
- **Every unit, not only the interface** (`stats-18`: 48 of 48 rows hold the three sets). `stats-13` to `stats-17` held the pairs for the interface units only. The in-slab now reads them from the fit table instead of computing them a second time from the rounded covariance (`is-08`: its (a, b) rows within 0.12 % of `is-06`, FINAL_01). In the in-slab the controlling magnitude is Mmax − 0.3: 7.6 (shallow), 7.9 (intermediate), 7.1 (nest), and the 95th and 5th are 2.5, 1.9 and 4.7 times apart (whole sequences).
  - The crustal units hold them too, and no crustal code reads them (searched in `src/psha9/crustal/`): family 5.4, forearc 3.9, arc 15, backarc 150, Patagonia 7.0 times apart under whole sequences. The backarc's 150 comes from its b (sd 0.235 on 132 events); under the other two methods it is 6.7 and 5.0.
- On the margin, 95th / 5th of N(≥ 8.8): 2.07 (whole sequences; 2.10 in `stats-13`), 2.10 (negative binomial), 1.68 (Poisson). In the hazard (`haz-18`), the 5th and 95th branches: interface −18.7 / +22.2 %, in-slab −14.0 / +17.4 %.

### The runs behind tornado rows
All four read `data-11` and the completeness of `stats-18`, and every large-event check passes in each. Changes are against `stats-18`, tapered fits; hazard sizes from `haz-18`.
- **`stats-19` (NonLinLoc depths for Potin, `cat-37`).** Every unit stays inside its spread.
  - Largest moves: master3 b −0.011, N(≥ 5) −2.8 %; forearc b −0.008, N(≥ 5) −2.2 % (on land −3.3 %); shallow in-slab N(≥ 5) +2.4 %.
  - Its effect is on the depth model (0.454).
  - Hazard: interface 0 to +0.2 %; in-slab −3.5 to +6.1 %.
- **`stats-20` (the interface band at ± 20 km, `cat-38`), a bound.**
  - Interface: b +0.015 to +0.031 and N(≥ 5) +6 to +13 % on every unit (inside the spread); margin N(≥ 8) −3.5 %.
  - Outside the spread: the shallow in-slab N(≥ 5) −24 % and the forearc −26 %, as the class totals of the catalogue.
  - Every interface check passes.
  - Hazard: interface −3.2 to 0 %; in-slab −13.1 to +7.4 %.
- **`stats-21` (the interface band at ± 12.5 km, `cat-39`)** (Pablo, 11 Dec: "tiene que ir en el tornado"; `config/stats_band125.yaml`). The mirror of the ± 20 km row.
  - Interface: b −0.010 to −0.020 and N(≥ 5) −5.5 to −9.4 % on every unit (inside the spread); margin b −0.014, N(≥ 5) −7.7 %, N(≥ 8) +1.5 %.
  - Outside the spread: the shallow in-slab N(≥ 5) +16.5 % and the forearc +23 %. Inside: the forearc on land +13 %, the crustal family +11 %.
  - Depth model: zone 0.435.
  - Hazard: interface 0 to +1.7 %; in-slab −0.8 to +8.4 %.
- **`stats-22`, the row of Hakimhashemi–Grünthal** (interface only, D-IF-16; `cat-35`, `config/stats_hg.yaml`): 7.0 from 1904, 7.5 from 1834, **8.0 from 1570**, no 8.5 step, on the instrumental steps of `stats-18`.
  - 1570 is the year our reading of the method gives for Mw ≥ 8.0 (`historical_checks.csv`, 1570.1). Pablo, 11 Dec: "cambiamos entonces el ser fiel a HG 2012".
  - Margin: b +0.008, N(≥ 5) −0.2 %, N(≥ 7) −3.8 %, N(≥ 8) −5.5 %, inside the spread. Master units: N(≥ 8) from −13.8 % (master4) to +0.5 % (master6). The in-slab and crustal fits equal `stats-18`.
  - Hazard: interface −3.8 to 0 %, total −3.2 to 0 %: negative or zero at every site.
  - **The record of 1730.** `stats-16` was built with 8.0 from 1730 (Pablo, 3 and 6 Dec), which is the method's year for Mw ≥ 8.1 to 8.3 in a trial, not for 8.0. Its numbers: margin b 0.958, N(≥ 8) −0.5 %; hazard −0.0 to −0.25 % (`haz-12`).
  - Hakimhashemi–Grünthal sets no step of the tree (a check, D-STA-03); only this row takes it as the table.

### Stated in the paper
- The excess of intermediate in-slab events of Mw ≥ 7 before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975.
- The in-slab fits are 18 % below the observed rate at Mw ≥ 6.5 (0.61 fitted against 0.74 per year over the whole slab, IS_05). Fits kept, the shortfall stated (Pablo, 11 Dec; `docs/methods/INSLAB.md`).
- The half event of tolerance in the large-event check, and that Patagonia passes Mw ≥ 7 only by it.
- The count of completeness windows that took one estimate alone.
- seg3 and seg4 near the low edge of the Mw ≥ 7 check (the record of the segments).
- On synthetic catalogues the automatic rule puts historical steps 30–75 years early and N(≥ 7) 6–14 % low (psha_chile8 results).
- The 1949 Magallanes doublet in the Patagonia fit, whose rate above Mw 6 the join gives to the Magallanes–Fagnano source.
- Of the declustered fits, the nearest-neighbour margin fails the Mw ≥ 8 check by half an event (D-STA-16, as proposed in STATS_09).
- Completeness is read on all events inside the crustal or in-slab area, whatever their class (Pablo, 13 Dec: "es un supuesto razonable"), with his caveat: "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz".
- From the audit of the magnitudes (13 Dec; DECISIONS, "Stated in the paper, no change"; `orchestration/AUDIT_MW.md`, not read by this session), where it touches the fits: 47 events after 1976 keep an Ms-based Mw of 4.3–4.9 where ISC-GEM gives mb-based values of 5.1–5.4 (with ISC-GEM's the crustal rate at Mw ≥ 5 would be 3.3 % higher); the in-slab events of Mw ≥ 7 of 1971 keep their magnitudes against ISC-GEM's.


### After the freeze (13 Dec): not in the frozen model
The model is frozen on `final-2026-12` + `cr-25` (DECISIONS, "The model is frozen"). Nothing is rebuilt until the end, and one rerun is made then only if the list justifies it. The items below touch the fits or the budget and are not in `stats-18` to `stats-22`. The sizes are those DECISIONS gives, except the convergence (a dry check of this session). On 13 Dec the items Pablo took became part of the list of the one final run (DECISIONS, "One final run, after every note is validated", items 1–16; brief FINAL_03).

| item | what it would change here | size |
|---|---|---|
| Copiapó 1859 at Mw 7.5 ± 0.5 (Pablo: "Yes, 7.5 ± 0.5") and the other corrections of the blind audit of the matching (`orchestration/AUDIT_MATCH.md`) | the catalogue the fits read; in `data/raw` already, in no run | about +0.8 % of the interface rate at Mw ≥ 7; the other corrections change no fitted rate |
| NEIC mb under the old agency codes USCGS and NEIS (1964–72) not converted (`orchestration/AUDIT_MW.md`) | 6 events of Mw ≥ 5 | interface +0.13 %, in-slab +0.11 % |
| Convergence 6.7 cm/yr in place of 6.6 (Pablo, 13 Dec: "ok use metois"; item 12 of the final run) | the budget, so the moment-constrained half of the interface tree; in `config/stats.yaml` since FINAL_03 | budget + 1.5 %; N(≥ 9) of the model's list + 1.6 % (dry check, `convergence67.py`) |
| Completeness estimators as their papers (item 19): b_ave over five cutoffs; the lower bound of Clauset et al. | the margin's table, Mw 5.0 complete from 1975 instead of 1990, and every unit on it; in the code since FINAL_03 | margin b −1.6 %, N(≥ 7) +4.9 %; forearc N(≥ 7) +11 %, backarc −14 %, Patagonia +11 %; in-slab shallow −4.8 %, intermediate −3.8 %; all inside the bootstrap spread (trial on `cat-35`) |
| The Antarctic count by the footprint (item 17) | the coupling of the Antarctic source, applied in the interface stage | 0.066 → 0.138; its rates × 2.08 (trial) |
| Effective convergence (the part of the plate motion the megathrust does not take: slip partitioning, permanent shortening): not applied (Pablo, 13 Dec, item 12); stated as a limitation | nothing | none in the model. What is left out, where a paper we hold gives it: 15 % of the convergence at 18–24° S (metois_2013 p. 1) |
| The corner-lowering branch of the moment-constrained list replaced by a stop with an error (Pablo, 13 Dec, on the details of the list: "ocupa la solución más rigurosa y que más se atenga a la referencia") | code, at the clean-up | none: the branch is never reached (the margin's line holds 0.711 of the budget) |
| The Antarctic rows on the total plate speed (2.02 cm/yr) instead of the trench-normal rate (1.97), as the margin (flag 7). Not on the list of DECISIONS: a flag of this note, not asked and not decided | the quoted coupling, 0.065 for 0.066 (my arithmetic) | none on the source rate |

- **Decided on 13 Dec and already what the frozen runs do:** the Gaussian of the moment-constrained list is its density at the bin centres, scaled to sum 1, as oq-mbtk's `get_dt_gaussian` (`stats/geodetic.py:gauss`); the list runs to Mmax, including 1960; the convergence of the budget is the total plate speed.
- **`data/raw` is ahead of the frozen runs.** The catalogue corrections of 13 Dec were copied into `data/raw` after `cat-34` was built. A catalogue built now, and the fits on it, would not reproduce `stats-18`: the frozen fits are those of the tag (DECISIONS).

### Confidence bounds in published hazard models (search, 24 Nov)
How published models bound their rates and b, for D-STA-08 (row 28; row 30 of the review of 23–24 Nov) (only sources read in full; Australia, Canada, Japan and Taiwan could not be verified):

| model | catalogue for the rates | uncertainty of rates and b, and branches | clustering | record |
|---|---|---|---|---|
| ESHM20 | declustered | Weichert; (a, b) covariance, multivariate normal, three branches (16 / 50 / 84 on p. 46; 5 / 50 / 95 at 0.2 / 0.6 / 0.2 on p. 60) | removed by declustering | danciu_2021 pp. 46–47, 60 |
| ESHM13 | declustered | Bayesian penalized maximum likelihood; percentiles of the fit; no rate branches | removed | woessner_2015 pp. 3559, 3564, 3566–3568 |
| CEUS-SSC | declustered | penalized maximum likelihood; eight equally weighted maps from the posterior; observed counts with Weichert 16–84 % bars | removed | epri_2012 p. 3-37 |
| FR2020 | declustered | penalized maximum likelihood; 100 (a, b) draws from a correlated Gaussian | removed | drouet_2020 pp. 1879–1880, 1887–1888 |
| USGS 2023 (CONUS) | full, for the total rate | Poisson likelihood per epoch, b from an event bootstrap; branches 0.025 / mean / 0.975 at 0.13 / 0.74 / 0.13 | not carried; the authors say a Poisson model cannot capture it | michael_2026 pp. 787–794, 806–807; petersen_2024 pp. 27–28 |
| UCERF2 | full and declustered | Weichert; Poisson 95 % bounds; clustering error on a from ETAS simulations (× 1.1) | yes, simulated | felzer_2008 pp. 22–32 |
| UCERF3 | full | "global analog": whole 38-year annual-count series of similar regions resampled as blocks; branches 5 / 50 / 95 % at 0.1 / 0.6 / 0.3 | yes, block resampling | felzer_2013 pp. 2–6; field_2014 p. 1146 |
| NZ NSHM 2022 | full | b by an event bootstrap (10 / 90 %); N(≥ 5) from random windows of the catalogue, widened by "N scaling" for overdispersion | yes, overdispersion | rollins_2024 pp. 155–163, 170–174 |
| Chile (Poulos et al. 2019; CSN 2026), GEM South America | declustered | Weichert, asymptotic σ; no rate branches | removed | poulos_2019 pp. 67–70; bravo_2026 pp. 30, 56, 105 |

No published use of a bootstrap of whole declustering clusters was found. Kagan (kagan_2002_b pp. 741–742) puts the σ of earthquake numbers on a negative binomial, which takes in the short-term clustering "possibly incompletely". With one dominant cluster, a bootstrap leaves it out of about 37 % of resamples ((1 − 1/n)^n), enough to place the 5th percentile of seg1's N(≥ 8.8) among resamples without the 1960 sequence. Critiques of bootstrap intervals for b (Marzocchi et al. 2020; Naylor et al. 2009: errors that assume independent events) are not in REFERENCES.

## 2. Rules

### Flags
**Ours, not approved:** none (11 rows on 12 Dec)
- Row 45 (an interface event outside every footprint goes to the nearest; 1600, 1784, 1913) was the last one. Approved with the validation of this note (Pablo, 13 Dec: "agree with everything"; DECISIONS, "Validation of STATS.md"): no source reads the segments.

**Approved on 13 Dec** (eleven rows with row 45; DECISIONS, "The rules not yet approved, from METHODS_03")
- Row 1, where Mc(t) is read (all events inside the crustal or in-slab area): "es un supuesto razonable", with a caveat to state: "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz".
- Rows 43 and 44, the details of nearest neighbour, the two covariance methods and the normal behind the (a, b) pairs: "sí".
- Row 13, no seismic branch clipped above the budget: "sí, margen completo".
- Rows 17, 18, 19 and 49, with the technical items that change no rate (the Antarctic surface, the details of the master units, the completeness of the reference for the catalogue rows, the end of the catalogue and the bounds of b): "sí, está bien".
- Rows 7 and 46 (the fits give parameters and the source stages make the bins; the automatic historical rule, a check that sets no step): tagged as approved with the same answer. The list of that batch names "file organisation" and "checks", not these rows; that they are the ones meant is my reading.
- Three of them reach the tree: row 1 (the measured steps), row 43 (the clusters behind the bootstrap and the spatial patterns) and row 44 (the normal behind the (a, b) pairs).

**Published, never opened** (the method is a paper's; whether the code follows it is not known)
- Carry the model: weichert_1980 (the likelihood) and zaliapin_benzion_2013 (nearest neighbour), not read by this session; DECISIONS (13 Dec, item 19) records the orchestrator's reading that the code matches them. woessner_wiemer_2005 and clauset_2009 are in `refs/` and read (FINAL_03); the code follows them from the final run.
- kostrov_1974 (the representative mechanism): approved by Pablo as "referenced", read by nobody; he gets the paper (11 Dec).
- Checks and figures only: kijko_smit_2012, vanderelst_2021, Tinti and Mulargia 1987, Wiemer and Wyss 2000, Shi and Bolt 1982, Cao and Gao 2002; the originals of the windows, gardner_knopoff_1974 and uhrhammer_1986 (checked through vanstiphout_2012 only).
- Not in REFERENCES: Clauset et al. 2009, Cao and Gao 2002, Shi and Bolt 1982, Tinti and Mulargia 1987, Wiemer and Wyss 2000, Kaverina et al. 1996, Aki and Richards; The convergence is cited to metois_2013 (read, p. 1); of its three sources angermann_1999 is in `refs/` and read, kendrick_2003 and vigny_2009 are not held and not read (entered in REFERENCES in FINAL_03). Quiero et al. 2022 and Cembrano et al. 2026 are no longer cited for it. `bird_2002` and `bird_2003` are one paper (Bird 2003, G-cubed).
- Out of date in the earlier version of this note, corrected: zaliapin_benzion_2013, vanderelst_2021 and kagan_2010 are in REFERENCES; frohlich_1992 and keefer_bodily_1983 have PDFs and were read; `kagan_jackson_2010.pdf` is Kagan (2010), checked on its first page.
- Quoted through pagani_etal_2021: Moernaut et al. 2018.

**The note, the code and DECISIONS disagree**
1. **D-STA-06** lists the interface units as the margin and seg1–seg7. `stats-18` also holds the six master units (`master1`–`master6`), and no source reads seg1–seg7 any more (D-IF-03).
2. **D-STA-16** says that of the declustered rows only the Uhrhammer margin (cut shape) fails at Mw ≥ 8. In `stats-18`, as in `stats-13`, the Uhrhammer margin passes and the nearest-neighbour margin fails (both shapes; section 1, Declustering).
3. **D-STA-07** cites `psha_chile9/methods/DECLUSTERING_review.md`. It is not on disk, and the source of its "× 1.15, × 1.31" was not found.
4. **The Antarctic surface counts folds.** The surface of the D-CLS-14 plane (116 012 km²) counts the folds of its deeper edges at 48.2–49.7° S; without them 114 283 km². IF reads the plane without the folds (114 266 km²). Under the coupling rule the Antarctic rate does not depend on the surface.
5. **Albarello, early or late: closed (FINAL_03, 13 Dec).** Both statements came from the psha_chile8 records. `fits/FITS.md` says Albarello runs early on synthetic catalogues and that its late answer on the real catalogue (about 1907 for Mw ≥ 7.5 then, 1927 in `stats-18`) hints at a short 19th-century record. psha_chile8 DECISIONS shortened that to "places completeness late on synthetic catalogues", which is wrong. Section 1 now says early on synthetic catalogues and late on ours, with a check by our code (`trials/review2/stats/albarello_synth.py`).
6. **D-STA-14 is gone.** The rule that listed what was tried and not used has dropped out of `DECISIONS.md` (it goes from D-STA-13 to D-STA-15). It survives in `archive/DECISIONS_full_2026-11-23.md` and `DECISIONS_history.md`; the paths are entries #29–#57 of `TRIED_AND_DROPPED.md`. For seven of the completeness alternatives the archive gives no number (REVIEW_AUDIT A 14).
7. **The margin takes the total plate speed, the Antarctic plane the trench-normal rate.** The budget takes the total speed (Pablo, 13 Dec): 6.7 cm/yr in the final run (metois_2013 p. 1), 6.6 in the frozen runs. The Antarctic rows are built with the trench-normal rate, 1.97 cm/yr; the total there is 2.02 (+ 2.6 %). No effect on the source: the coupling rule fixes its rate, and the coupling quoted would read 0.065 at 2.02 instead of 0.066 at 1.97 (my arithmetic). Not on the list of the final run, so not changed.
8. **D-IF-10** still gives the Antarctic rate as "1.80 cm/yr trench-normal on the new trench … (1.82 on the old one)". With the poles as printed it is 1.97; the first block and the blocks of 11 Dec of DECISIONS have it right.
9. **D-STA-02** names the larger of two estimates and nothing else: not the 50-event limit, the 16th-percentile rule, nor what happens when one estimate fails. The block of 11 Dec keeps the estimator "as coded".
10. **D-IF-01** still names `stats-11/fits_geodetic.csv`, "construction H". The table of `stats-18` holds no other construction, and the block of 11 Dec describes the model as GEM's hybrid with the budget conserved.
11. **The `hg` row: closed by the frozen runs.** `stats-22` is built with 8.0 from 1570 and changes the interface hazard by −3.8 to 0 % (`haz-18`), negative or zero at every site. `stats-16` and its hazard size (−0.0 to −0.25 %, `haz-12`) were made with 8.0 from 1730 and are the record. The trial before it gave the other sign (+0.1 to +0.4 %, `haz-07` on `cat-23`); that sign was not traced (REVIEW_AUDIT F).

**Numbers in DECISIONS that `stats-18` does not reproduce** (the same values as in `stats-13`, but for the margin's 2.07)

12. **D-STA-12** gives the b values of `stats-11`. In `stats-18`:
    - margin 0.957;
    - seg1–seg7 0.844, 1.025, 0.927, 0.863, 0.818, 0.971, 0.932;
    - shallow in-slab 1.139;
    - forearc 1.036, arc 1.094, crustal family 1.022;
    - master units 0.864, 1.005, 0.879, 0.815, 1.008, 0.959.
13. **D-STA-17:** "the seismic margin fit releases 0.56 of μ A v, 0.70 of the budget; the segments 0.17–0.56". In `stats-18`: 0.569, 0.711 and 0.17–0.65 (seg1).
14. **D-IF-07:** "On seg1 the 5th and 95th are 28, 6.1 and 4.0 times apart (`stats-11`)". In `stats-18`: 22.5, 6.0 and 3.9 on seg1; 2.07, 2.10 and 1.68 on the margin.

**Found in the second pass (13 Dec)**

15. **FINAL_01 names the wrong cause for one difference.** Its table of `stats-18` against `stats-13` puts the change of the standard deviations and covariances ("up to 9 % in 16 rows") on the (a, b) pairs of every unit. Writing the pairs changes no standard deviation. The 16 rows are the eight units, two shapes each, whose nearest-neighbour rows changed (margin, seg2, master2, the crustal family, forearc, backarc, Patagonia, forearc on land): the five magnitudes of `cat-34` make six more clusters, and the reference bootstrap resamples those clusters. My reading from the tables (`trials/review2/stats/frozen3.log`); the bootstrap was not run again to prove it.

### Chosen after a result
What was seen, with the number, and what was chosen. A record, from the review of 11 Dec (REVIEW_02 list (c); `docs/review/AUDIT_after_result.csv`, rows `STATS_a`, `STATS_b`).

**Completeness and periods**
- **7.5 from 1830.** Seen: the automatic rule gives 1845, which leaves out 1833 (Mw 7.5) and 1835 (Mw 8.3). Chosen: 1830 kept (Pablo, 24 Nov, "As recommended").
- **Historical steps as typed, the published method a check only.** Seen: lowering the magnitude until Hakimhashemi–Grünthal returns a year gives the year of smaller events, a century per 0.1; the 7.0 step at 1905 or 1920 changes the interface N(≥ 7) by 1 %. Chosen: the steps kept ("Yes, check only", a button).
- **In-slab from 1964.** Seen: from 1905 the intermediate class fails the large-event check (14.1 fitted, 24.8 observed); from 1905 b 1.19 → 1.15 and N(≥ 7) +19 %. Chosen: 1964 ("No, keep 1964").
- **Crustal step 7.5 from 1905.** Seen: the arc fit expected 0.6 old events against 1.8 observed (`archive/STATS_2.md`). Chosen: the step, which brings in Aysén 1960 and the 1949 Magallanes doublet. Then seen: Patagonia N(≥ 5) × 1.20 and its fit fails Mw ≥ 7.5 (0.04 against 1.42). Chosen: the events stay in the fit, the override proposed for the doublet was not taken, the failure is stated (D-CR-16); the run checks Mw ≥ 7 and ≥ 8, not 7.5.
- **Which table a unit takes.** Seen: three choices give fits within the bootstrap spread in every unit. Chosen: kept as it was ("ok lets go").
- **Segment tables on the footprints.** Seen: the Mw 5.0 step moves seg1 2000 → 1964, seg2 1964 → 1994, seg4 1980 → 1964, b by up to 0.046 (the brief expected about 0.01). Chosen: kept as measured, inside the spread, no question to Pablo.
- **The floor Mw 5.0.** Seen: b against the floor 4.5–6.0; below 5.0 b moves by more than its spread and in opposite directions per family. Chosen: 5.0 ("Yes, keep 5.0", a button; 3 Dec: "Im a fan of having a single rule of 5 for all").

**Fits**
- **Mmax from weight-1 events only.** Seen: the forearc takes 7.0 (Pichilemu) instead of 7.2 (1960-12-02, "whose class rests on one depth"). Chosen: weight 1 only (attributed to Pablo, 16 Nov).
- **The arc without a pad.** Seen: the magnitude of Aysén 1960. Chosen: Mmax 7.7, not 7.9 (Pablo, 24 Nov: "keep mmax 7.7, no pad").
- **Own b per crustal class.** Seen: own b from 1976 forearc 1.00 ± 0.09, arc 1.09 ± 0.13, backarc 0.96 ± 0.10, Patagonia 1.32 ± 0.46 (family 1.023 ± 0.080). Chosen: own b by the 30-event rule; arc N(≥ 7) × 0.79, backarc × 1.30 against the family b.
- **The half event of tolerance.** Seen: Patagonia passes Mw ≥ 7 only by it (0.09 expected, 1.4 observed). Chosen: kept (Pablo, 11 Dec).
- **The in-slab shortfall.** Seen (IS_05): 0.61 fitted against 0.74 per year at Mw ≥ 6.5, below the 90 % interval of the plain rate. Chosen: the fits kept, the 18 % stated (Pablo, 11 Dec).
- **The nearest-neighbour margin row.** Seen in `stats-13`: 8.5 expected against 14.0 observed at Mw ≥ 8, limit 13.5. Chosen: left, as a tornado row (session default).

**Uncertainty**
- **The synthetic check is read on a subset.** The criterion written before the run was coverage "near 90 %" of the true value by the 5–95 % band, on 300 ETAS-like catalogues per case. Seen on all catalogues: whole sequences cover N(≥ 5) in 0.28–0.83 of cases, the rate at the controlling magnitude in 0.68–0.86, b in 0.85–0.90. Chosen: the conclusion ("the only method that covers the true long-term rate near its stated level on catalogues as clustered as ours") and the sentence drafted for the paper ("84–100 % of cases") rest on the most clustered quarter (dispersion at Mw 5 above its 75th percentile), where the real units lie (dispersions 36, 60, 10): 0.87–0.99 for the rates, 0.84–0.96 for b. Session default; the families were known exactly in the synthetic catalogues, the best case for the method (`archive/STATS_6.md`).
- **Year blocks.** Decided by Pablo on 27 Nov ("Year blocks"), then replaced after the synthetic check (0.69–0.85 at the controlling magnitude against 0.87–0.93 for whole sequences) by the three methods as tornado rows (TRIED_AND_DROPPED #54).
- **The 2-year window.** Pablo asked for 90 % of the Omori tail. Seen: p is 1.01–1.05, so 90 % of the whole tail comes after 10¹⁶ years or more. Chosen by the session: the time for 90 % of the events above the background of one rupture length, 1.3–1.7 yr, hence 2 yr ("the negative binomial with 2yrs").
- **The normal behind the (a, b) pairs.** Seen: on seg1 the normal gives branches 36 times apart, the replicates 32, and the replicates are lumpy (37 % without the 1960 sequence). Chosen: the formula kept (session default).

**Declustering, planes, depth**
- **Nearest neighbour as the reference declustering.** Seen: a scoring table per unit (interface b 0.89 against b-positive 0.92, the windows 0.71–0.83; the windows raise in-slab N(≥ 7) × 1.4–1.9; Uhrhammer removes Iquique 1877). Chosen: nearest neighbour ("Yes, nearest neighbour").
- **The largest event of a cluster kept.** Seen: keeping the first "drop[s] great mainshocks" (psha_chile8 `fits/FITS.md`). Chosen: the largest (attributed, 15 Nov).
- **The representative mechanism.** Seen: the plane from separate medians "sat away from its cluster". Chosen: the summed tensor.
- **The forearc normal plane typed NW.** Seen: Pablo's reading of the faults ("but faults are NW or WNW (e.g. Pichilemu)"). Chosen: a plane 42° from the computed one.
- **Depth model without ISC, CSN web and ComCat depths.** Seen: with them the zone is 0.615 of the thickness and 10 km deeper (psha_chile8 `REPORT_C14.md`). Chosen: left out (attributed, 15 Nov); zone 0.44–0.475.

**Moment budget**
- **Construction B, then the cap.** Seen: a likelihood-ratio test (A rejected everywhere; C on most segments; B never). Chosen: B ("use B. keep going"). Then seen: under B the segment corners rise 0.4–1.1 above the magnitude that fills the segment. Chosen: Pablo's rule with the cap (23 Nov).
- **The Gaussian replaced a box.** Seen: with a box 0.5 wide the seven segments summed expect 18.1 events of Mw ≥ 8.5 since 1550 against 7.9 observed (Poisson P 0.007); with the Gaussian 11.9 (P 0.16). Chosen: the Gaussian ("OK. we keep it.").
- **The filling magnitude changed direction in the same step.** From Strasser's area on Mw inverted (`stats-08`) to Mw on area (`stats-09`), 0.2–0.4 lower (margin 9.67 → 9.29; seg5 8.54 → 8.38). No words of Pablo; the question he answered names the Gaussian. On the margin the cap is the fitted corner either way.
- **Built on the full catalogue.** Seen: on the declustered fit the corners grow (seg6 10.7; seg1 cannot be reached). Chosen: the full catalogue (session default; REVIEW_AUDIT A 6).
- **seg1's recurrence left.** Seen: Mw ≥ 9 once per 889 yr against about 300 yr (cisternas_2005, as the report reads it). Chosen: kept ("RECURRENCE problem is okay honestly, likely to the short catalog compared to the process. Im just worried of moment overshoot.").
- **The cap at the fitted corner.** Seen: "so the cap never lowers a fitted corner … on seg1 it reflects 1960" (STATS_06). Chosen: 9.484 on the margin, not 9.29; kept on 11 Dec.
- **Antarctic Mmax 8.5.** Seen: "from the area" of the old plane. Kept on a plane 1.76 times larger (D-CLS-14 states it).

### Table
Rows 1–40 in the order of the review of 23–24 Nov (first the rules that were not Pablo's, then his); rows 41–49 added in METHODS_03 for rules the code holds and the note did not. The numbers are those of `stats-18` and the hazard sizes those of `haz-18` (the range over the 25 sites, three periods and two return periods, in % of the family's hazard), unless a run is named. Origin: one of *published*, *ours, approved* (by Pablo), *ours, not approved*. Count: 7 published, 42 ours and approved (11 of them on 13 Dec), none ours and not approved.

| # | id | rule | origin | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-STA-01b | Mc(t) read on all events inside the crustal or in-slab area, for the margin and for each segment on its edge–60 km footprint | ours, approved (13 Dec) | the network sees all classes alike | session default (STATS_01, "my choice"; footprints STATS_08); Pablo, 13 Dec: "es un supuesto razonable", with the caveat "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz" | `stats/run.py:main`; `stats/table.py:mc_series` | the footprint series moved the Mw 5.0 step of seg1, seg2, seg4 by up to 36 yr and b by up to 0.05 (`stats-11`) |
| 2 | D-STA-02 | Instrumental steps measured: windows of 250 events, step 50, 30 bootstraps; Mc the larger of b-value stability (b_ave over five cutoffs) and the lower bound of Clauset et al. (the smallest KS distance, ruled out at p ≤ 0.1), both as their papers from the final run; b-stability alone where KS gives none, no Mc where b-stability finds none; a step from the last window whose Mc and 16th percentile are above the magnitude; used as measured, no persistence rule, a staircase that only goes down | ours, approved. The two estimators are published and read (woessner_wiemer_2005 p. 689; clauset_2009 pp. 671–672, 675–677); the frozen runs differ from both (six cutoffs; the lowest cutoff not rejected) | measured, not set | Pablo, 27 Nov (Q-86, used as measured; no quote); 9 Dec: "I will decide it should be monotonically decreasing."; 11 Dec: the estimator as coded, the final run counts the windows on one estimate (DECISIONS; no quote); 13 Dec, item 19: "Yes", and five cutoffs: "no sé, 5. La que tú recomiendas" | `config/stats.yaml` `completeness.series`, `bstab`, `ks`; `stats/table.py:mc_both`, `mc`, `steps` | the margin's 5.0 from 1990 rests on one window (1981 without it); 14 of 1 629 windows on b-stability alone, 171 with no Mc (`stats-18`); from the final run 5.0 from 1975 on the margin (trial) |
| 3 | D-STA-06 | Units: interface margin; six master units (row `master_own`); seg1–seg7 kept as the record; in-slab shallow, intermediate, nest; crustal forearc, arc, backarc, Patagonia; regional `arc_lofs`, `forearc_inland` | ours, approved | one fit per region and regime | inherited; master units Pablo 5 Dec (row 39); regional units in the brief of 27 Nov, no quote | `stats/run.py:units`, `load`, `master`; `config/stats.yaml` `interface.master`, `crustal.regions` | see the fits table (flag 1) |
| 4 | D-MAG-09 | Each event counts exp(−β²σ²/2), its own σ and the fit's β; no magnitude moved | published: epri_2012 eqs 3.3.1-1, 3.3.1-2 (PDF p. 187), read. Differs: the factor is applied per event to every magnitude, converted ones included | the net effect of magnitude errors on the rates (CEUS-SSC) | inherited (psha_chile8 DECISIONS, "(Pablo, 15 Nov)"; attributed) | `stats/gr.py:magw`, `fit` | removes 7–13 % of the counted events per unit; a historical event counts 0.55 |
| 5 | D-STA-09 | Two shapes, each by its own likelihood: tapered (reference), truncated (tornado row) | published: kagan_2002 p. 523 eqs 11, 9, read; the likelihood weichert_1980, not read. Ours: the corner held fixed in the fit | the line is never open | inherited; Pablo, 20 Nov: "Yes, keep both" (a button) | `config/stats.yaml` `fit.shapes`; `stats/gr.py:fit`, `ml_shape` | the truncated line gives b within 0.004; `cut` −3.4 to +0.8 % on the interface hazard |
| 6 | D-STA-10 | Mmax = largest weight-1 event + 0.2 (pads 0.0 / 0.4 tornado rows); corner from Mmax and b; exceptions: the arc (row 31) and the master units (row 39) | ours, approved. The corner's equation is published (kagan_2002_b p. 733 eq. 12, read); the 0.2 has no reference | one rule for every unit; both shapes release the same moment | psha_chile8 DECISIONS, "(Pablo, 15 Nov)"; weight 1 only "(Pablo, 16 Nov)"; attributed, not quoted | `config/stats.yaml` `fit.pad`, `pad_of`, `extend.pads`; `stats/run.py:top`, `masters`; `stats/gr.py:kagan_corner` | `pad00` −7.0 to 0 %, `pad04` 0 to +7.7 % on the interface hazard |
| 7 | D-STA-11 | Fits give parameters (rate above 5.0, b, Mmax, corner); the source stages make the bins | ours, approved (13 Dec; my reading of the batch) | no a or b re-entered into another formula | inherited from psha_chile8; Pablo, 13 Dec, technical items: "sí, está bien" (the batch names "file organisation", not this row) | `fits.csv`; `interface/mfd.py:bins` | IF's lists give STATS's N within 0.13 % |
| 8 | D-STA-15 | Check figure: fits with weight-1 events only | ours, approved | shows what the split events carry | orchestrator (recorded as Pablo's, 18 Nov; no quote) | `stats/run.py:fits` (`split=False`); `figs/weight1.png` | weight-1 share above 5.0: margin 0.25, shallow in-slab 0.30, forearc 0.27 |
| 9 | D-STA-13b | The algorithms: per family, Mw ≥ 4.5, whole span; nearest neighbour with d_f 1.6, one threshold from 1964, the largest event kept; three window sets, the Grünthal one as OpenQuake, foreshock = aftershock window; Reasenberg not used | published: the windows vanstiphout_2012 pp. 9–10 eqs 1, 3, read (eq. 2 misprinted; OpenQuake's `GruenthalWindow` instead); nearest neighbour zaliapin_benzion_2013, not read. Ours: inside each family, the largest event kept, the threshold from 1964, the equal foreshock window | standard, checkable algorithms | inherited (psha_chile8 DECISIONS, "(Pablo, 15 Nov, B12)"); Pablo, 9 Dec: "NN is okay, can decide it for myself, as long as we have the tornado."; the Grünthal window kept, 11 Dec | `config/stats.yaml` `decluster`; `stats/decluster.py`; `stats/extend.py` | threshold −6.09 (`run.yaml`: −6.087) |
| 10 | (none) | Nodal-plane details: mechanisms inside each class's table; below 15 weighted mechanisms the fault system's plane | ours, approved | a class needs enough mechanisms | psha_chile8 DATA: "Pablo, 16 Nov"; Patagonia's plane: "ok" (in D-CR-05 / D-IS-07 since 24 Nov) | `config/stats.yaml` `planes.min_n`, `fault`; `stats/mech.py` | only Patagonia |
| 11 | D-IS-04b | Depth-model events: from 1990, in-slab weight, no ISC, CSN web or ComCat depths, no local depths east of the border, nest out; the fixed 25-neighbour kernel in STATS | ours, approved. The kernel's form is published (helmstetter_2007 eq. 2, read); 25 neighbours, 5 km and 500 km are psha_chile7 settings | long tails below the slab; IS applies its own kernel | psha_chile8 DECISIONS, "(depth sources Pablo, 15 Nov)", attributed; 22 Nov: "keep the depth model as it is"; the 500 km reach a modelling choice (11 Dec) | `config/stats.yaml` `depth`; `stats/depth.py` | zone 0.439 (0.454 NonLinLoc, 0.444 band ± 20 km, 0.435 band ± 12.5 km) |
| 12 | D-IS-05 | Tornado rows of the depth model: one layer at the median (0.219 of the thickness), lower zone limit 0.65 | ours, approved | the depth layout moved the hazard ≤ 3.7 % | Pablo, 9 Dec: "the 3layer vs single can go in the full tornado" | `stats/depth.py:model` (`h_one`); IS | in-slab hazard: one layer −4.9 to +3.3 %, lower limit 0.65 −6.3 to 0 %; ≤ 3.7 % in psha_chile8 |
| 13 | D-STA-17 | Moment rates per unit, shape, pad and catalogue against χ μ A v; no seismic branch clipped | ours, approved (13 Dec) | only the 95th percentile of a few units exceeds it (seg1 1.37 times, 12 % of the resamples, in `stats-07`) | session default (STATS_06; delegated by Pablo, 23 Nov: "Im just worried of moment overshoot."); Pablo, 13 Dec: "sí, margen completo" | `stats/geodetic.py:moment_rates`; `moment_rates.csv` | margin 0.711 of the budget at 0.8, its 95th percentile 0.99; seg1's 1.82 (flag 13) |
| 14 | D-IF-01b | Details of the moment-constrained model: the cap never lowers a fitted corner; built on the full catalogue; the Gaussian written at ± 2σ (IF cuts it at +0.5σ, D-IF-13) | ours, approved | χ μ A v counts all slip | session defaults (STATS_06); kept by Pablo on 11 Dec after REVIEW_MOMENT: "leave as is, write it in the report" | `stats/geodetic.py:construct`, `gauss` | the cap is the fitted corner on the margin (9.484 > 9.29) |
| 15 | D-IF-07 | (a, b) branches for every unit: 5th / fit / 95th of N(≥ 8.8, at most Mmax − 0.3), 0.185 / 0.63 / 0.185, per uncertainty method | ours, approved. The weights are published (keefer_bodily_1983 p. 597 eq. 6, read); 8.8, 0.3 and the pair at a percentile are ours | three points carry the rate uncertainty | psha_chile8 DECISIONS, "(6 Oct) … (Pablo, 15 Nov)", attributed; every unit: request of REV_SRC, 11 Dec | `config/stats.yaml` `fit.ab`; `stats/run.py:pairs`; `stats/uncertainty.py:columns` | margin 2.07 / 2.10 / 1.68 (flag 14); in-slab 2.5, 1.9, 4.7; hazard of the 5th / 95th branches: interface −18.7 / +22.2 %, in-slab −14.0 / +17.4 % |
| 16 | D-IF-10b | Antarctic rows: coupling 0.5 in the rows, the trench-normal PB2002 rate, b of seg1, Mmax 8.5, Kagan corner; the events of the footprint counted from 1960 and from 1964 (item 17), the class since 1964 for the record | ours, approved. The poles are published (bird_2002 p. 6, Table 1, read) | budget only; the coupling is IF's rule | Pablo, 5 Dec: "Keep the reasonable geodetic"; 11 Dec: "arregla el error de tipeo de los polos antárticos"; the class count a session default (STATS_09); the footprint count Pablo, 13 Dec: "we should get all events within the footprint for safety", "Ok. Approved" | `config/stats.yaml` `geodetic.antarctic` (`count`); `stats/geodetic.py:antarctic`, `plate_rate`, `footprint`, `footprint_events` | 1.97 cm/yr, N(≥ 6) 0.569 per yr at 0.5 (1.82 and 0.525 in `stats-13`); IF's coupling 0.066 at 1.97 (`if-10`), 0.072 at 1.82; from the final run 0.138 (five events since 1960) |
| 17 | D-CLS-14 (surface) | The Antarctic surface built from the catalogue run's plane with DATA's functions (DATA's old plane if the catalogue run has none); edges written into the run | ours, approved (13 Dec) | the class and the source on one plane; DATA not rerun | session default (STATS_09); Pablo, 13 Dec, technical items: "sí, está bien" | `stats/geodetic.py:plane` | 116 012 km² (folds counted, flag 4) |
| 18 | (none) | Master units: events by segment, seg5 split at 25.5° S by the epicentre (to the south on the limit); surface from the segments' footprints, seg5 by map area; filling magnitude from OpenQuake's `StrasserInterface` inverted; Mmax at least that magnitude | ours, approved (13 Dec) | as the trial of IF_07 | session default (STATS_09); Pablo, 13 Dec, technical items: "sí, está bien" | `stats/run.py:master`, `masters`, `fills`, `top` | Mmax set by it in master3 (8.8) and master4 (8.4); the trial reproduced exactly on `cat-23` |
| 19 | (none) | The runs behind the catalogue rows take the completeness tables of the reference run | ours, approved (13 Dec) | completeness does not depend on the class; the builds equal | session default (STATS_08, STATS_09); Pablo, 13 Dec, technical items: "sí, está bien" | `config/stats_nll.yaml`, `stats_band20.yaml`, `stats_band125.yaml` `completeness_from` | the three runs hold the tables of `stats-18` unchanged; the size on the fits not measured |
| 20 | (none) | Mw to moment with 9.05 in every stage | published: hanks_1979 p. 2349 eq. 7, read | one constant, the one OpenQuake uses | Pablo, 24 Nov: "Use the most used one in hazard, either 9.05 or 9.1, but harmonize it." | `stats/gr.py:moment` | GCMT-based moments 11 % below their measured moment |
| 21 | D-STA-16 | Stated in the paper: in-slab Mw ≥ 7 excess before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975; the 18 % at Mw ≥ 6.5; seg3 and seg4 near the low edge; the nearest-neighbour margin at Mw ≥ 8 | ours, approved | honest about what the fits do not match | Pablo, 22 Nov: "It is what it is"; the 18 %: Pablo, 11 Dec; the nearest-neighbour margin proposed in STATS_09, no words | text of the paper | seg3 8.7 fitted / 3.8 observed; seg4 10.5 / 6.6; nearest-neighbour margin 8.5 / 14.0 (flag 2) |
| 22 | D-STA-01a | Completeness depends on place and time, not class; each unit takes the table of the region it covers | ours, approved | the options give the same fits within the spread | Pablo, 20 Nov: "Im confused then honestly. Why are we doing ithis by latitude band now?" … "ok lets go" (Q-48) | `config/stats.yaml` `interface.series`; `stats/run.py:table_of` | within the bootstrap spread (STATS_01) |
| 23 | D-STA-03 | Historical steps 7.0 from 1905, 7.5 from 1830, 8.5 from 1550; Hakimhashemi–Grünthal and Albarello as checks only | ours, approved. The two checks are published (hakimhashemi_2012 pp. 2531–2533, 2539, read, with three differences; albarello_2001 pp. 1695–1697, read) | lowering the magnitude gives the year of smaller events | Pablo, 20 Nov: "Yes, check only" (Q-49, a button); 1830 kept, Pablo 24 Nov | `config/stats.yaml` `completeness.historical`, `checks`; `stats/table.py` | 1830 against 1845: two events of Mw ≥ 7.5; the size on the fits not measured |
| 24 | D-STA-04 | Fits start at Mw 5.0 in every unit | ours, approved | below 5.0 b moves by more than its spread | Pablo, 20 Nov: "Yes, keep 5.0" (a button); 3 Dec: "Im a fan of having a single rule of 5 for all" | `config/stats.yaml` `fit.floor` | b against floor in `fits_floor.csv` |
| 25 | D-STA-05a | In-slab units from 1964 | ours, approved | from 1905 the intermediate class fails the large-event check | Pablo, 20 Nov: "No, keep 1964" (a button) | `config/stats.yaml` `inslab.since` | from 1905: b 1.19 → 1.15, N(≥ 7) +19 % (`stats-06`) |
| 26 | D-STA-05b | Crustal units from 1976 plus Mw 7.5 from 1905 | ours, approved | Aysén 1960 and the 1949 Magallanes events happened and were observed | Pablo, 20 Nov: "No, keep 7.5 under the justification of including such events -- they existed and got observed ---, ..." | `config/stats.yaml` `crustal.since`, `steps` | Patagonia N(≥ 5) × 1.20 (STATS_04) |
| 27 | D-STA-07 | Rates and b from the full catalogue in every family; declustered fits only as tornado rows | ours, approved | the target is the exceedance from any earthquake; the window methods lower b by construction | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" (after the tornado, REVIEW_AUDIT B 1) | `stats/run.py` (full); `stats/extend.py` (declustered rows) | interface hazard: nearest neighbour −16.8 to 0 %, Uhrhammer −20.6 to 0 %, Gardner–Knopoff 0 to +25.1 %, Grünthal 0 to +40.1 % (flag 3) |
| 28 | D-STA-08 | Maximum likelihood with class and magnitude-error weights, up to Mmax; the uncertainty three ways (whole sequences in the tree; negative binomial on 2-yr counts; Poisson covariance), all tornado rows; large-event check with the cluster dispersion | ours, approved. Whole sequences: no published use found. The negative binomial is published (kagan_2010 p. 1317 eq. 32, read; rollins_2024 pp. 155, 161–163); the 2-yr window is ours | the intervals must carry the clustering | Pablo, 27 Nov: "We tornado this whole stuff. We use the three methods, the whole sequence you proposed, the negative binomial with 2yrs, and the traditional poisson a,b covariance estimate."; 30 Nov: "Keep it fixed to whole sequence, and store the figure against the other methods!"; the check: "Yes, keep both" (a button) | `config/stats.yaml` `fit`, `uncertainty.window`; `stats/gr.py`; `stats/uncertainty.py` | interface hazard, 5th / 95th branch: whole sequences −18.7 / +22.2 %, negative binomial −19.6 / +23.2 %, Poisson −13.3 / +15.2 % |
| 29 | D-STA-12 | Own b with at least 30 complete events, else the family b; own b everywhere except Patagonia and the two regional units | published: danciu_2021 PDF p. 47, read. Differs: 30 or more (the report: more than 30); its other conditions are not applied | different tectonic regimes | Pablo, 20 Nov: "I always prefer having that they have their own b, because they are completely different tectonic regimes (ofc patagonia will have to borrow)"; "Yes, ESHM20 rule"; 27 Nov (regional units) | `config/stats.yaml` `crustal.b_rule`; `stats/run.py:rule` | arc N(≥ 7) × 0.79, backarc × 1.30 against the family b (STATS_04); flag 12 |
| 30 | D-STA-13a | Nearest neighbour alone for the spatial pattern of in-slab and crustal; the window patterns tornado rows | ours, approved | it wins the test on later events; the windows remove persistent clusters | Pablo, 1 Dec: "NN for crustal yes" (and the in-slab after IS_02) | `config/stats.yaml` `decluster.cluster`; IS and CR read `declustered_nn.csv` | interface N(≥ 7) × 0.65 under nearest neighbour (not a rate) |
| 31 | D-CR-06 | Arc Mmax 7.7 (Aysén 1960), no pad, in the reference, declustered and regional fits | ours, approved | the largest crustal event, a slow event on Liquiñe–Ofqui | Pablo, 24 Nov: "keep mmax 7.7, no pad." | `config/stats.yaml` `fit.pad_of` | arc Mmax 7.7, corner 7.52 |
| 32 | D-CR-16 | The 1949 doublet in the Patagonia fit; the join gives its rate above Mw 6 to Magallanes–Fagnano | ours, approved | nothing counted twice | orchestrator (recorded as Pablo's, Q-78, 22 Nov; no quote) | `stats/run.py:load`; the join in CR | Patagonia Mw ≥ 7: 0.1 fitted, 1.4 observed (half-event tolerance) |
| 33 | D-CR-05a / D-IS-07a | Mechanism types by plunges; the two largest (each ≥ 10 %); representative = best double couple of the summed tensor | published: frohlich_1992 p. 195, read (differs: an oblique mechanism goes to its largest plunge); the summed tensor kostrov_1974, not read | fewer planes | Pablo, 20 Nov: "No, dont want an extra class/sm."; "two representative forearcs are enough"; "no ACE, just our current method (referenced)" | `config/stats.yaml` `planes`; `stats/mech.py` | unchanged since `stats-11` |
| 34 | D-CR-05b / D-IS-07b | One plane per type at the full type weight, chosen by class | ours, approved | one plane per mechanism, chosen once | Pablo, 20 Nov: "Im trying to reduce the number of planes. E.g. One plane per FM. Let's go by class, so we dont come back to this"; 22 Nov: "keep the picks as they are" (no "ok" quoted for the three arc planes typed after the split) | `config/stats.yaml` `planes.pick`; `stats/mech.py:pick` | forearc normal 42° from its computed plane |
| 35 | D-CR-05c | The arc split at 19.1° S for its mechanisms only | ours, approved | southern Peru normal and strike-slip, Liquiñe–Ofqui strike-slip | Pablo, 22 Nov: "Yes, split the arc at 19.1, keep the forearc" | `config/stats.yaml` `planes.parts` | arc north: normal 0.53, strike-slip 0.47 |
| 36 | D-IS-04a | Depth model: zone to top + 0.439 × thickness (95 % of the weight); three slices; our catalogue only, Riedel-Hornig for testing | ours, approved | our catalogue is the model's own | Pablo, 20 Nov: "no tornado row. Our catalog will be used for depths. Riedel Hornig is only for testing or calibrating models"; 9 Dec: "goes in as depth distribution, no other alternatives" | `config/stats.yaml` `depth`; `stats/depth.py` | NonLinLoc depths: 0.454 (`stats-19`) |
| 37 | D-IF-01a | Two rate models, 0.5 / 0.5: the seismic fits and the moment-constrained model | ours, approved. After GEM's hybrid (pagani_etal_2021 pp. 230, 235, read), with the budget conserved and two stated differences | a physics-informed alternative | Pablo, 23 Nov: "the geodetic branch is an alternative, physics-informed branch ... with one rule: ..."; the Gaussian: "OK. we keep it."; 11 Dec: "leave as is, write it in the report" | `config/stats.yaml` `geodetic`; `stats/geodetic.py:construct` | interface hazard `geo08` 0 to +15.6 % |
| 38 | D-IF-02 | Budget χ μ A v: χ fixed at 0.8 after the tornado (0.7 / 0.9 rows); μ 30 GPa; 6.7 cm/yr (6.6 in the frozen runs); A the map area / cos(dip) | ours, approved. The product is published (pagani_etal_2021 p. 230, read; GEM 32 GPa). The convergence, 67 mm/yr, is published for 18–24° S (metois_2013 p. 1, read; after Angermann and Klotz 1999, Kendrick et al. 2003, Vigny et al. 2009). Ours: the whole margin, the total speed, no reduction | the plate rate and the coupled area | Pablo, 1 Dec: "The coupling can be trimmed then"; μ a convention and the two references, 11 Dec; the surface kept, 11 Dec; 13 Dec: "no hay que poner la velocidad normal a la fosa, hay que poner la total", "ok use metois" | `config/stats.yaml` `geodetic.chi`, `mu`, `v`, `area` | χ 0.7 / 0.9 against 0.8: interface hazard −5.8 to 0 % / 0 to +5.7 %; the surface + 4–6 % on the budget |
| 39 | D-IF-03 (amended) | Six master units with own fits on the margin's table; for the row `master_own` | ours, approved | the best segmented model, for the co-authors | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)"; 6 Dec (brief STATS_09) | `config/stats.yaml` `interface.master`; `stats/run.py:masters`, `top` | `master_own` −41.9 to +12.0 % of the interface hazard, −31.9 to +5.7 % of the total |
| 40 | D-IF-10 / D-CLS-14 | The Antarctic plane of the class (46.2° S, dip 15°, 5–50 km) as the budget's surface | ours, approved | the class and the source on one plane | Pablo, 29 Nov: "yes, 46.2 with 15°." | `stats/geodetic.py:plane` | surface × 1.76 |
| 41 | (none) | Half an event of tolerance on both sides of the band of the large-event check | ours, approved | weighted counts | in the psha_chile8 code with no line that set it; Pablo, 11 Dec: "dejémoslo así ... es fácil de explicar" | `stats/gr.py:check` | Patagonia passes Mw ≥ 7 only by it; it sets the edge of the nearest-neighbour margin row |
| 42 | (none) | Slices of the depth model: one event added to each slice; the slice middle below 5 events; hypocentres 0.5 km inside the slice; a zone of at least 6 km | ours, approved | no reason recorded | from psha_chile8 (WORKLOG: "shares (+1 event per layer)"); Pablo, 11 Dec: practical (DECISIONS; no quote) | `config/stats.yaml` `depth.min_layer`, `edge`; `stats/depth.py:zone` | not measured: small in dense cells, toward one third in sparse ones |
| 43 | (none) | Nearest neighbour: distances of at least 1 km; the b given to the method an open-line fit of all events on the margin's table. Declustered fits keep the completeness table and Mmax of the full catalogue | ours, approved (13 Dec) | no reason recorded | from psha_chile8; session defaults; Pablo, 13 Dec: "sí" | `stats/decluster.py:nearest_neighbour`; `stats/run.py:main`; `stats/extend.py:one` | b 1.050; the 1 km floor makes the link 1751 → 1657 |
| 44 | (none) | The two covariance methods: squared event weights in the Poisson covariance; the dispersion measured inside each completeness period, never below 1; bands of N and the (a, b) pair at a percentile from a normal of log N | ours, approved (13 Dec) | derivations of the session | session defaults (STATS_07); on the Poisson covariance Pablo, 27 Nov: "OK, we can do that."; the whole row, 13 Dec: "sí" | `stats/uncertainty.py:info`, `cov`, `dispersion`, `band`, `columns`; `stats/run.py:pairs` | the (a, b) branches of the tree (the normal) and the two tornado methods; on seg1 the normal gives 36 where the replicates give 32 (STATS_07) |
| 45 | D-DAT-01 (part) | An interface event outside every footprint goes to the nearest | ours, approved (13 Dec) | the segments add up to the margin | session default (STATS_08), then written into DECISIONS; approved with the validation of the note (Pablo, 13 Dec: "agree with everything") | `stats/run.py:segment` | 1600, 1784 and 1913 go to seg7; no source reads the segments |
| 46 | D-STA-03 (part) | The automatic historical rule: the first year from which 5-year counts of a 0.5 band fit the instrumental line (BIC; a step kept only if it reaches 10 years before 1964) | ours, approved (13 Dec; my reading of the batch) | our own rule (psha_chile8) | from psha_chile8; Pablo, 13 Dec, technical items: "sí, está bien" (the batch names "checks", not this row) | `stats/table.py:cells`, `cuts`, `monotone`, `historical` | it sets no step; on synthetic catalogues 30–75 years early at 7.0 (psha_chile8) |
| 47 | D-IF-16 (part) | Rows read from other STATS runs: Hakimhashemi–Grünthal as the historical table (7.0 from 1904, 7.5 from 1834, 8.0 from 1570, no 8.5 step; interface only); the interface band at ± 20 km and at ± 12.5 km; NonLinLoc depths | ours, approved | what the catalogue choices do to the fits | Pablo, 3 Dec (quoted in `config/stats_hg.yaml`); 6 Dec: "leave th HG for the tornado"; 11 Dec: "cambiamos entonces el ser fiel a HG 2012", "tiene que ir en el tornado", "Nonlinloc as tornado." | `config/stats_hg.yaml`, `stats_band20.yaml`, `stats_band125.yaml`, `stats_nll.yaml` | interface hazard: `hg` −3.8 to 0 %, band ± 20 km −3.2 to 0 %, band ± 12.5 km 0 to +1.7 %, NonLinLoc 0 to +0.2 %; in-slab hazard (no `hg` row): −13.1 to +7.4 %, −0.8 to +8.4 %, −3.5 to +6.1 %. `hg` at 1730: −0.0 to −0.25 % (`haz-12`) |
| 48 | D-IF-13 (STATS part) | The magnitude of a unit's area and the Gaussian's width from one regression, Mw = 4.441 + 0.846 log10 A, σ 0.286; the Gaussian written at ± 2σ | published: strasser_etal_2010 p. 944, Table 1, read. The − 2σ is the default of GEM's code (oq-mbtk `get_dt_gaussian`), the + 0.5σ of the model pagani_etal_2021 p. 235 | the regression GEM's recipe names | session (STATS_06, with the Gaussian); the direction of the regression changed in the same step, no words (Chosen after a result) | `config/stats.yaml` `geodetic.mw_area`; `stats/geodetic.py:gauss` | margin 9.29 (9.67 with the regression inverted); the cap is the corner, 9.484 |
| 49 | (none) | Small settings: the catalogue ends one day after its last event; b held inside 0.2–3.0 in the fits; with no window above a magnitude it is complete from the first window | ours, approved (13 Dec) | numerical | from psha_chile8; Pablo, 13 Dec, technical items: "sí, está bien" | `stats/run.py` (`te`); `stats/gr.py:ml_shape`, `weichert`; `stats/table.py:steps` | 1 / 366 yr on every period; no fit of `stats-18` near the bounds (b 0.61–1.21 with the declustered fits) |

## 3. Tried and not used
Entries #29–#57 of `docs/methods/TRIED_AND_DROPPED.md`. One line each:
- #29 Completeness rules that compare rates between periods (Stepp, change points, joint likelihood).
- #30 Later historical steps.
- #31 The arc split by latitude for its b.
- #32 A completeness step at Mw 8.0 from 1500.
- #33 A joint fit of b and a detection curve (Ogata–Katsura).
- #34 Completeness tables read on declustered catalogues.
- #35 A completeness table read on crustal events alone.
- #36 Which completeness table a unit takes.
- #37 In-slab rates from 1905 or over the whole table.
- #38 Fit floors other than Mw 5.0.
- #39 Empty bins above Mmax in the likelihood, and other bands for the large-event check.
- #40 Hakimhashemi–Grünthal with the magnitude lowered to set the steps.
- #41 Window declustering as the reference declustering.
- #42 A b shared by the crustal classes.
- #43 Crustal tables from 1976 only, or the arc step from 1960.
- #44 Mechanism tables: oblique as a type, more types, other representative planes.
- #45 Riedel-Hornig depths for the in-slab depth model.
- #46–#50 The moment-constrained constructions A, B and C; a 0.5-wide characteristic box; the GEM hybrid as published; a time-dependent moment deficit; the model on the declustered fit.
- #51 The automatic 7.5 step at 1845.
- #52–#55 A bootstrap of single events; the declustered Poisson band around the full fit; calendar-year blocks; the negative binomial with the cluster dispersion or other windows.
- #56 The characteristic Gaussian cut at + 2σ.
- #57 The fit-uncertainty method as a branch of the tree.
- #106 Declustered rates as a branch of the tree.
- #117 The Kagan–Jackson plate budget as the budget (added 12 Dec).
- #118, #119 A segment limit at 23° S and the northern end at the Arica elbow; merging neighbouring segments under the moment-constrained model (added 12 Dec; the segmentation record).

The constructions A, B and C (#46) left the code and the table on 11 Dec; until then they were written "for the record".

## 4. Review with Pablo
(empty: filled in the second step)

## 5. Record of earlier reviews

### Review of 23–24 Nov (on `stats-06` / `stats-09`), kept as the record
Every row kept, except:
- Row 30 (D-STA-08): open. Pablo asked for the reference of the cluster bootstrap and for what hazard models use to show confidence bounds on cumulative MFDs. The bootstrap was adopted without a reference (psha_chile8, 17 Nov), and in `stats-06` it makes the seg1 (a, b) branches 36 times apart at N(≥ 8.8) (2.1 on the margin, 3.5–8.9 on the other segments). What published models do is in section 1 ("Confidence bounds in published hazard models"). Left open as a STATS definition to be sorted out (Pablo: "leave rule 30 as a stats definition to be sorted out, i think you are missing some key points").
- Row 21 (D-CR-06): the arc takes Mmax 7.7 (Aysén 1960, no pad), an exception to D-STA-10; the reference takes the pad-0.0 arc fit of `fits_pad.csv` (no new run). The Aysén comparison case is dropped.
- Row 22 (D-IS-13): dropped (the Abe 1982 values of the old catalogue `17g`).
- Row 24 and flag 3: one moment constant in every stage, 9.05 (Hanks and Kanamori 1979), the one OpenQuake uses; the catalogue's `mech_mw` moves from 9.1 to 9.05 in the final run, and the STATS moment rates stand. GCMT defines Mw with 9.1, so the seismic moment of GCMT-based magnitudes is 11 % below their measured moment, inside the χ spread of rule H.
- Flags: 1, segments counted by footprint in the final run (DATA); 2, D-IS-04 says the 25-neighbour kernel, and the final run uses the calibrated pattern kernel of IS; 4, the Antarctic budget at 1.82 cm/yr in the final run; 5, the comparison cases dropped; 6–10, D-CR-16, D-STA-17, D-STA-03 (1830 kept), D-CR-05 (0.71 / 0.29) and D-IS-05 (0.216) reworded or corrected.
- Rows 9, 10, 11, 26, 32: the evidence registered in section 1 (tried and not used; the weight-1 numbers of `stats-06`; the declustering numbers and figures; the backup of the historical steps; the two doubtful links annotated). Row 12 added to D-CR-05 / D-IS-07. Row 25: in the final run a segment's table is read inside its footprint.
- References to place before they are cited: Zaliapin and Ben-Zion 2013, Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, Keefer and Bodily 1983, Frohlich 1992, Helmstetter et al. 2007, van der Elst 2021, Kostrov 1974.

### Code review of 11 Dec and METHODS_03 (12 Dec): what changed in the code and in this note
On 12 Dec the model's fits were those of `stats-13`; the reviewed code reproduces it (`stats-17`: 39 tables and the bootstrap file byte-identical). What the final run was to show against it (all of it is in `stats-18`, next section):
- the Antarctic rate 1.97 cm/yr (poles corrected) and two Antarctic rows with an empty `chi`;
- the (a, b) pairs for every unit;
- no constructions A, B, C: `fits_geodetic.csv` 324 → 66 rows, and the check figure `geodetic_mfd_chi08.png` gone; `moment_ratio.png` with two panels;
- no comparison tables with psha_chile8 (four tables and `figs/depth_vs_psha8.png` fewer);
- the count of completeness windows on one estimate in `run.yaml` and `mc_series.csv`;
- the row of Hakimhashemi–Grünthal at 8.0 from 1570, and a row for the ± 12.5 km band.

In this note, on 12 Dec: an origin tag per rule (7 published, 31 ours and approved, 11 ours and not approved); the list "Chosen after a result"; how the code differs from each published method; nine rules the code held and the note did not (rows 41–49); the flags renumbered (the earlier flags 7–9 are now 12–14, flag 10 is replaced by flag 8).

### The frozen runs (second pass of METHODS_03, 13 Dec)
The model is frozen on the tag `final-2026-12` (`data-11`, `cat-34` / `cat-35` and the twins `cat-37` to `cat-39`, `stats-18` to `stats-22`, `if-10`, `is-08`) plus the crust `cr-25`; the hazard at the 25 sites is `haz-18`. `stats-18` against `stats-13`, read from the tables (`trials/review2/stats/frozen.py`, `frozen2.py`, `frozen3.py`, logs beside them; trial, not used):
- **Equal:** b, a, the rates, Mmax, the corners and the large-event checks of the 48 fits (24 units, two shapes); the completeness tables and the historical checks; the Mc series and the counts of windows (1 629, 14, 171); the nodal planes; the depth model (0.4387); the moment ratios of the fits (0.569, 0.711).
- **The nearest-neighbour catalogue.** Five magnitudes of `cat-34` are 0.1 higher after rounding (deep events of 1909–1971; FINAL_01). The catalogue has six more clusters (12 128 → 12 134) and the threshold is −6.087 (−6.082). One event more in the nearest-neighbour rows of the margin, seg2, master2, the forearc and the backarc, two in the crustal family; the largest move is the backarc (b 1.143 → 1.146, N(≥ 5) +1.7 %).
- **Standard deviations and bands** of the eight units whose clusters changed (margin, seg2, master2, the crustal family, forearc, backarc, Patagonia, forearc on land): up to 4 % in the standard deviations and 9 % in the variances. The margin's (a, b) branches are 2.07 apart (2.10); the band of its moment ratio is 0.50–0.99 (0.48–1.00). Flag 15 for the cause.
- **As the review planned:** the (a, b) pairs on all 48 rows (28 before); `fits_geodetic.csv` with 66 rows (324), two of them Antarctic with an empty `chi`; the Antarctic rate 1.97 cm/yr (1.82 typed and 1.80 computed in `stats-13`), so N(≥ 6) at a coupling of 0.5 is 0.569 (0.525) and IF's coupling 0.066 (0.072) for the same source rate; the window counts in `run.yaml` and `mc_series.csv`; no comparison tables with psha_chile8.
- **The row runs:** `stats-19`, `stats-20` and `stats-21` hold the completeness tables of `stats-18` unchanged; `stats-22` its own historical steps. Their numbers are in section 1, "The runs behind tornado rows".
- **In this note:** every mark left on 12 Dec for the final run replaced by the number of the frozen run; ten rules approved on 13 Dec tagged so (41 ours and approved, 1 not approved); the hazard sizes read again on `haz-18`; the section "After the freeze".

### FINAL_03 (13 Dec): for the one final run
The list is DECISIONS, "One final run, after every note is validated", items 1–16; the STATS part is item 12 and flag 5 (`orchestration/REVIEW_STATS.md`, "Report FINAL_03 (REV_STATS)").
- **Convergence 6.7 cm/yr** in `config/stats.yaml` (`geodetic.v` 0.067), cited to metois_2013 p. 1. Two tests (`tests/test_geodetic.py`): the budget of the margin, and that no overlay config carries another budget.
- **What the final run changes in this note:** every number that rests on the budget, by + 1.5 % of the budget: the share the fits release (0.711 → about 0.701 on the margin), the rows of the moment-constrained model in `fits_geodetic.csv` (characteristic rate, return period, the record counts), and the hazard sizes of the rows built on it. The fits, the completeness, the declustering, the planes and the depth model do not read the convergence. The catalogue items of the list (Copiapó 1859, the NEIC mb of 1964–72 and the rest) change the catalogue the fits read; their sizes are in "After the freeze".
- **Albarello** (flag 5): closed; section 1.
- **The Antarctic count** (item 17): `footprint` and `footprint_events` in `stats/geodetic.py`; the columns `footprint6_1960` and `footprint6_1964` of the Antarctic rows and the table `antarctic_events.csv`. Five events, coupling 0.138 (two and 0.088 from 1964). The rule itself is applied in the interface stage.
- **The completeness estimators as their papers** (item 19): `mc_bstab`, `ks_scan` and `mc_ks` in `stats/table.py`. What the final run changes in the fits (trial on `cat-35`, `trials/review2/stats/mc_methods.py`; tapered fits, new against `stats-18`):

  | unit | steps | b | N(≥ 5) | N(≥ 6) | N(≥ 7) |
  |---|---|---|---|---|---|
  | interface margin | 5.0 from 1990 → 1975; 5.1 from 1964 stays | 0.957 → 0.942 (−1.6 %) | 29.27 → 28.60 (−2.3 %) | 3.230 → 3.270 (+1.2 %) | 0.356 → 0.374 (+4.9 %) |
  | in-slab shallow | the same | 1.139 → 1.152 (+1.2 %) | 8.77 → 8.87 (+1.1 %) | 0.636 → 0.624 (−1.9 %) | 0.0433 → 0.0412 (−4.8 %) |
  | in-slab intermediate | the same | 1.177 → 1.187 (+0.9 %) | 25.50 → 25.71 (+0.8 %) | 1.696 → 1.670 (−1.5 %) | 0.1104 → 0.1062 (−3.8 %) |
  | Jujuy nest | the same | 1.208 → 1.191 (−1.4 %) | 3.46 → 3.42 (−1.3 %) | 0.212 → 0.218 (+2.7 %) | 0.0093 → 0.0099 (+6.2 %) |
  | crustal, all classes | 5.0 from 1990, 5.1 from 1976 → 5.0 from 1976 | 1.022 → 1.020 (−0.2 %) | 7.08 → 7.07 (−0.2 %) | 0.672 → 0.673 (+0.2 %) | 0.0594 → 0.0598 (+0.7 %) |
  | crustal forearc | the same | 1.036 → 1.002 (−3.3 %) | 3.44 → 3.33 (−3.1 %) | 0.311 → 0.326 (+4.8 %) | 0.0163 → 0.0181 (+11.2 %) |
  | crustal arc | the same | 1.094 → 1.089 (−0.4 %) | 1.59 → 1.58 (−0.5 %) | 0.128 → 0.128 (+0.6 %) | 0.0090 → 0.0092 (+1.6 %) |
  | crustal backarc | the same | 0.949 → 0.992 (+4.5 %) | 1.88 → 1.96 (+4.1 %) | 0.210 → 0.198 (−5.7 %) | 0.0202 → 0.0174 (−14.0 %) |
  | crustal Patagonia (family b) | the same | 1.022 → 1.020 | 0.200 → 0.221 (+10.7 %) | 0.0190 → 0.0211 (+11.1 %) | 0.0017 → 0.0019 (+11.6 %) |
  | Antarctic source | none (budget only) | 0.844, unchanged | 0.527 → 1.098 | 0.0755 → 0.1572 | 0.0107 → 0.0223 |

  - Every change of the first nine rows comes from b_ave over five cutoffs. With Clauset's rule alone the steps from Mw 5.0 and the fits are those of `stats-18`; with both, the same numbers as with five cutoffs alone. The Antarctic row is the count of item 17, not a completeness method.
  - All inside the bootstrap spread of `stats-18` (b within one standard deviation in every unit), and every large-event check at Mw ≥ 7 passes. The master and regional units take the margin's table and were not fitted in the trial. No hazard was run.
  - On the margin's 1 153 windows: with five cutoffs Mc falls in 214 windows and 80 windows gain an Mc (125 → 45 without one); with Clauset's rule Mc rises in 399 windows by 0.1 on the median, and the exponential is ruled out in 183 (16 %; a test at 0.1 rules out one good window in ten by construction). The old estimators, run again in the trial, reproduce `stats-18` exactly.

### Final run of 27 Nov (`stats-11`): flags resolved and what changed
- Flag 1: interface segments by the edge–60 footprints, events and Mc(t) series (an event outside every footprint to the nearest one). seg1, seg2 and seg4 change their Mw 5.0 step (seg1 2000 → 1964, seg2 1964 → 1994, seg4 1980 → 1964) and b by up to 0.046, inside the spread.
- Flag 4: Antarctic budget at 1.82 cm/yr in the settings.
- Row 21: arc Mmax 7.7, no pad, in the reference, declustered and regional fits.
- Row 30 (D-STA-08): three uncertainty methods as tornado rows: whole sequences (reference), negative binomial from 2-yr counts, Poisson covariance.
- New units for the comparison of faults with seismicity: `arc_lofs` (arc south of 38° S) and `forearc_inland`, with their class b.
- Against `stats-10`: nothing outside its bootstrap spread; crustal rates +2 to 5 % (the Moho fade), in-slab −0.4 %.
- Tornado row `stats-12` (NonLinLoc depths): fits within their spread; depth-model zone fraction 0.439 → 0.454.
- Still to come, inside IS: the pattern kernel of the depth model.
