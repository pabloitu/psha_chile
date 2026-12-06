# STATS: completeness, fits, declustering, nodal planes, depth model and moment budget

Method note for the final fits `runs/stats/stats-13` (6 Dec 2026; catalogue `cat-27`, geometry `data-09`) and the runs behind three tornado rows: `stats-14` (`cat-29`, NonLinLoc depths for Potin), `stats-15` (`cat-30`, the interface band at ± 20 km, a bound) and `stats-16` (`cat-27` with the historical completeness of Hakimhashemi–Grünthal).
- **History of this note:** written for `stats-06` / `stats-09` (METHODS_01, 23–24 Nov), brought up to date for `stats-13` (METHODS_02, 6 Dec). The review of 23–24 Nov and the changes of the final run of 27 Nov are kept in section 5 as the record.
- **Rules:** D-STA-*, D-MAG-09, and the STATS parts of D-IF-01, 02, 03, 07, 10, D-CLS-14, D-IS-04, 05, 07, D-CR-01, 05, 06, 16 in `orchestration/DECISIONS.md`.
- **Settings:** `config/stats.yaml` (twins: `config/stats_nll.yaml`, `config/stats_band20.yaml`).
- **Code:** `src/psha9/stats/`.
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
- **How Mc(t) is measured.** Moving windows of 250 events (step 50), 30 bootstrap resamples each. Mc is the larger of the b-stability and Kolmogorov–Smirnov estimates (Woessner and Wiemer 2005, no PDF), read on all events from Mw 3.5 inside the crustal or in-slab area.
- **Where it is read:** once for the whole margin, and once per segment on the events inside its footprint.
- **The step rule.** A magnitude is complete from the end of the last window whose Mc and its 16th percentile lie above it. The steps are used as measured, with no persistence rule (D-STA-02), and a larger magnitude is never complete later than a smaller one.
- **On `stats-13`, from the fit floor up:**
  - the margin: Mw 5.0 from 1990 and 5.1 from 1964 (the 1990 step rests on one window, 1981 without it);
  - seg2: 5.0 from 1994, 5.1 from 1964; the other segments 5.0 from 1964.
- **Which table each unit takes:** the margin, the six master units, the in-slab and the crustal units take the margin's table; a segment its own.

Before 1964 the steps are Mw 7.0 from 1905, 7.5 from 1830 and 8.5 from 1550 (D-STA-03).
- **How they were read.** Where the counts of each 0.5 band stay consistent with the instrumental Gutenberg–Richter line: 5-year blocks, BIC, a step kept only if it reaches 10 years before 1964.
- **8.5 from 1550** is the start of the historical record of the margin, not an event.
- **1830 rather than 1845.** The automatic rule gives 1845 for the 7.5 step, which would leave out 1833 and 1835. 1830 is kept; Hakimhashemi–Grünthal gives 1834.
- **The published checks.** The methods of Hakimhashemi and Grünthal (hakimhashemi_2012) and Albarello et al. (albarello_2001) run as checks, written each run in `historical_checks.csv` and `figs/historical.png`. On `stats-13`, for Mw 6.0 / 6.5 / 7.0 / 7.5 / 8.0 / 8.5:

  | | 6.0 | 6.5 | 7.0 | 7.5 | 8.0 | 8.5 |
  |---|---|---|---|---|---|---|
  | Hakimhashemi–Grünthal | 1997 | 1970 | 1904 | 1834 | 1570 | none |
  | Albarello | 1947 | 1947 | 1927 | 1927 | 1747 | 1747 |
  | the automatic rule | 1964 | 1940 | 1905 | 1845 | 1500 | 1500 |
  | the table | 1964 | 1964 | 1905 | 1830 | 1830 | 1550 |

- **On synthetic catalogues** with a known table (psha_chile8 `fits/tables/synth_table.csv`, `fits/FITS.md` section 9):
  - the automatic rule puts the 7.0 step 30–75 years early;
  - Hakimhashemi–Grünthal has a median error of −20 to −59 years at 7.5;
  - Albarello is 53–123 years early at 7.5 and returns about 1650–1700 for Mw ≥ 8 whatever the data (flag 5).

**Periods per family** (D-STA-05).
- **Interface:** the whole table.
- **In-slab: from 1964.** From 1905 the intermediate class fails the large-event check (14.1 fitted, 24.8 observed), because 13 of its 20 events of Mw ≥ 7 in 1905–1963 are still Abe mB values.
- **Crustal: from 1976, plus a step at Mw 7.5 from 1905.** That brings in Aysén 1960 and the 1949 Magallanes events: those events happened and were observed.
- **The twins** `stats-14` and `stats-15` take the tables, Mc series and Mc map of `stats-13`, not measured again. Completeness does not depend on the class, and their builds equal `cat-26`'s.

### Fits
- **The floor.** Every fit starts at Mw 5.0 (D-STA-04): below it, b moves by more than its spread and in opposite directions per family, which points to the magnitudes below 5, not to the seismicity.
- **Rates and b from the full catalogue** in every family (D-STA-07).
- **The estimator.** Maximum likelihood on the completeness table (Weichert 1980, no PDF). Each event counts at its class weight times exp(−β²σ²/2), with its own magnitude error σ and the β of the fit (CEUS-SSC, epri_2012 eq. 3.3.1-1): the net effect of magnitude errors on the rates, without moving any magnitude. It removes 7–13 % of the counted events per unit, and historical events (σ 0.5) count about 0.55 each.

**Shapes and Mmax** (D-STA-09, D-STA-10).
- **Two shapes,** each by its own likelihood up to Mmax: the tapered Gutenberg–Richter line (kagan_2002, reference) and the line truncated at Mmax (Weichert 1980; a tornado row).
- **Mmax** is the largest event of class weight 1 in the unit, of any year, plus 0.2 (0.0 and 0.4 as tornado rows). Two exceptions:
  - the arc: 7.7 (Aysén 1960), no pad (D-CR-06);
  - a master unit: at least the magnitude whose median rupture fills it (below).
- **The corner** of the tapered line follows from Mmax and b (kagan_2002_b eq. 12), so both shapes release the same moment rate.
- **Output.** The fits give parameters (rate above 5.0, b, Mmax, corner); the source stages turn them into bin lists (D-STA-11).

**b, uncertainty and checks.**
- **b** (D-STA-12). Each unit has its own b when it holds at least 30 complete events, else the b of its family (the rule of ESHM20, danciu_2021 p. 46–47).
  - Every unit has its own b except Patagonia and the two regional units (their class b, Pablo 27 Nov).
  - Every crustal own b lies inside ESHM20's range 0.70–1.15.
- **Uncertainty: three ways** (D-STA-08; the three are tornado rows):
  - 2 000 resamples of whole nearest-neighbour sequences, so clustering moves both the rate and b (the reference);
  - the Poisson band of the rate widened by the dispersion of counts in 2-year windows, a negative binomial (kagan_2010 eq. 32, p. 1317; rollins_2024 pp. 155, 161–163), b keeping its Poisson spread;
  - the Poisson covariance of the fit.
  - The corner stays fixed in all three.
- **The large-event check.** It compares the events of Mw ≥ 7 and ≥ 8 the fit expects inside the table with the weighted count observed, in the 5–95 % band of a negative binomial with the dispersion of the clusters, with half an event of tolerance for weighted counts. Every unit of `stats-13` passes, the six master units included.
- **Checks of b only:** Kijko and Smit (2012, no PDF) and b-positive (van der Elst 2021, not in REFERENCES).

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
| seg2 (37–32° S) | 702 | 1.025 (0.058) | 9.16 | 9.2 | 0.082 | 12.4 / 10.5 | 2.0 / 3.7 |
| seg3 (32–29.9° S) | 369 | 0.927 (0.038) | 4.28 | 8.5 | 0.059 | 8.7 / 3.8 | 1.0 / 1.0 |
| seg4 (29.9–26° S) | 339 | 0.863 (0.041) | 3.67 | 8.7 | 0.069 | 10.5 / 6.6 | 1.9 / 1.7 |
| seg5 (26–23.3° S) | 154 | 0.818 (0.066) | 1.91 | 8.2 | 0.043 | 6.3 / 7.2 | 0.4 / 1.0 |
| seg6 (23.3–19.1° S) | 316 | 0.971 (0.059) | 3.87 | 9.1 | 0.044 | 6.8 / 8.7 | 1.2 / 1.9 |
| seg7 (19.1–15.5° S) | 260 | 0.932 (0.060) | 2.86 | 9.2 | 0.039 | 6.1 / 9.3 | 1.2 / 2.3 |
| in-slab shallow | 1 582 | 1.139 (0.047) | 8.77 | 7.9 | 0.043 | 2.7 / 2.6 | 0 / 0 |
| in-slab intermediate | 1 653 | 1.177 (0.030) | 25.50 | 8.2 | 0.110 | 6.9 / 10.7 | 0.2 / 0 |
| Jujuy nest | 225 | 1.208 (0.097) | 3.46 | 7.4 | 0.009 | 0.6 / 1.0 | – |
| crustal, all classes | 1 139 | 1.022 (0.075) | 7.08 | 7.9 | 0.059 | 3.9 / 4.7 | – |
| crustal forearc | 899 | 1.036 (0.078) | 3.44 | 7.3 | 0.016 | 0.8 / 1.3 | – |
| crustal arc | 91 | 1.094 (0.143) | 1.59 | 7.7 | 0.009 | 0.5 / 0.9 | – |
| crustal backarc | 132 | 0.949 (0.240) | 1.88 | 7.7 | 0.020 | 1.2 / 1.0 | – |
| crustal Patagonia | 15 | 1.022 (family) | 0.20 | 7.9 | 0.002 | 0.1 / 1.4 | – |
| arc south of 38° S (arc b) | 38 | 1.094 | 0.71 | 7.7 | 0.004 | 0.2 / 0.9 | – |
| forearc on land (forearc b) | 253 | 1.036 | 1.53 | 7.3 | 0.007 | 0.3 / 0 | – |

Notes on the table:
- **Events:** events with weight above 0 inside the table; tapered fits; counts inside the table, weighted.
- **Against `stats-11`** (Report STATS_09), only the two changes the catalogue update was expected to bring leave the bootstrap spread:
  - the margin's N(≥ 8) rises 1.0 % (1575 at Mw 9.0);
  - the shallow in-slab Mmax falls 8.2 → 7.9 and its N(≥ 8) −74 %: 1647 is now intermediate, so its largest weight-1 event is 1913 (Mw 7.7).
- **Weight-1 events** (D-STA-15, `figs/weight1.png`, columns `*_w1`): they give 0.25 of the margin's rate above Mw 5.0, 0.30 of the shallow in-slab and 0.27 of the forearc, and 0.91–1.0 of the rates of the intermediate in-slab, the nest, the arc, the backarc and Patagonia.

### The six master units
They are fitted here so that the tornado row `master_own` reads a STATS run (D-IF-03; Reports IF_07, IF_08).
- **Limits** (`config/stats.yaml` `interface.master`): 37, 29.9, 25.5, 23.3 and 19.1° S.
- **Fit:** each unit has its own fit on the margin's completeness table.
- **Mmax:** the larger of the largest weight-1 event + 0.2 and the magnitude whose median rupture fills the unit (`stats/run.py:masters`, `top`).
  - The filling magnitude inverts OpenQuake's `StrasserInterface` (to 0.1) on the unit's surface: the edge–50 km footprints of its segments as for the budget, seg5 shared by the map area of its footprint on each side of 25.5° S.
  - Surfaces 147 250, 126 051, 73 154, 36 088, 79 334 and 76 862 km²; filling magnitudes 9.1, 9.0, 8.8, 8.4, 8.8 and 8.8 (south to north), as in Report IF_07.
  - The filling magnitude sets Mmax in master3 (8.8) and master4 (8.4).
  - The rule also applies to the pad rows.
- **Against the IF_08 trial** (on `cat-23`, the same code reproduces it exactly): only master1 moves (b 0.883 → 0.864, N(≥ 8) +14 %, 1575) and master2 (N(≥ 8) −2 %, 1751).
- **(a, b) branches,** 95th / 5th of N(≥ 8.8 or Mmax − 0.3): 23.6, 3.1, 3.4, 10.6, 10.6, 9.2 (whole sequences).

### Declustering
Rates do not come from declustered catalogues (D-STA-07, Pablo 1 Dec: "It is settled no declustering for rates, yes for spatial field"). Declustering serves two purposes: the spatial pattern of the in-slab and crustal sources (nearest neighbour alone, D-STA-13), and the declustered fits that are tornado rows.
- **The catalogue is declustered** per family (each event in the family of its largest class weight, never removed because of an event of another family), from Mw 4.5, over the whole span.
- **Four algorithms:**
  - nearest neighbour (Zaliapin and Ben-Zion 2013, not in REFERENCES): the b of the catalogue, 1.050; fractal dimension 1.6; epicentral distance; one threshold of log10 η from a two-Gaussian mixture of the events since 1964, −6.08; the largest event of a cluster kept;
  - the Gardner–Knopoff windows of Gardner and Knopoff (1974), Grünthal and Uhrhammer (1986), as given by van Stiphout et al. (vanstiphout_2012), with the foreshock window equal to the aftershock window.
  - Reasenberg (1985) is not used: it could not be checked against the paper.
- **Declustered fits** keep the completeness table and Mmax of the full catalogue.
- **The nearest-neighbour clusters** are also what the reference bootstrap resamples whole.

| `stats-13` | full | nearest neighbour | Gardner–Knopoff | Grünthal | Uhrhammer |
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
Unchanged since `stats-11` (`stats-13/npd.csv`; D-CR-05, D-IS-07).
- **Typing.** Mechanisms of the events inside each class's completeness table, each at its class weight, are typed by the plunges of their P, T and B axes (Frohlich 1992, no PDF); an oblique mechanism takes the type of its largest plunge.
- **Types kept.** Each class keeps its two largest types, each at least 10 %.
- **The representative mechanism** of a type is the best double couple of its summed moment tensor, each event at unit moment times its weight (Kostrov 1974, not read). One nodal plane per type, chosen with Pablo class by class, at the full type weight.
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
For each in-slab cell, the depth zone runs from the Slab2 top to the top plus 0.439 of the Slab2 thickness: the fraction that holds 95 % of the in-slab weight (`stats-13`: 0.4387; 61 540 events, weight 41 262).
- **Slices.** The zone is cut into three equal slices. Each slice's weight is its share of the events, spread over the cells with a fixed 25-neighbour kernel (power 1.5, floor 5 km). The hypocentre of a slice is the median depth of its events.
  - IS applies its calibrated pattern kernel to the depth model inside its own stage (D-IS-01, D-IS-04).
- **Events:** those of our catalogue from 1990 with their in-slab weight. Left out: ISC, CSN web and ComCat depths (long tails below the slab), local-network depths east of the Chile border, and the nest.
- **Riedel-Hornig et al.** (riedelhornig_2026) serves only for testing: it puts the zone at 0.475.
- **One layer at the median** (0.219 of the thickness) is a tornado row (D-IS-05).
- **With NonLinLoc depths** (`stats-14`) the zone fraction is 0.454; with the ± 20 km band (`stats-15`) 0.444.

### Moment budget and the moment-constrained model
**The budget** is χ μ A v (D-IF-02): μ 30 GPa, convergence 6.6 cm/yr, coupling χ 0.7, 0.8 and 0.9 (0.8 in the tree, the other two tornado rows), and A the fault surface of the edge–50 km footprint (map area divided by the cosine of the Slab2 dip, 4–6 % above the map area; margin 538 743 km²).

**Seismic moment of each fit** (`moment_rates.csv`, D-STA-17).
- The margin fit releases 0.569 of μ A v, 0.711 of the budget at χ 0.8 (5–95 % 0.48–1.00).
- The segments release 0.17–0.65 of their budgets (seg1 0.65).
- No seismic branch is clipped above the budget.

**The moment-constrained model, construction H** (D-IF-01), built for the margin and each segment, at each χ, with its bootstrap band (`fits_geodetic.csv`):
- the catalogue line (rate, b, tapered shape) is kept below the largest events;
- the cap is the larger of the fitted corner and the median magnitude of the unit's area, Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944), so the cap never lowers a fitted corner. On the margin the area gives 9.29, so the cap is the corner, 9.484;
- the corner rises to the cap, and the rest of the budget goes into a Gaussian on the cap, σ 0.286, so the total moment equals the budget. This follows the GEM hybrid (pagani_etal_2021 p. 230) and the characteristic model of Youngs and Coppersmith (youngs_1985 pp. 953–954), with one difference: the Gaussian holds only the remainder.

**The Gaussian's cut.** STATS writes the lists with the Gaussian cut at ± 2σ. The model cuts it at −2σ and +0.5σ, and IF rebuilds it so (D-IF-13; `docs/methods/INTERFACE.md`).
- At χ 0.8 with ± 2σ, the margin's characteristic earthquake comes once per 1 178 yr (5–95 % over the resamples: 0 to once per 641 yr). With IF's cut, once per 614 yr.
- Record: Mw ≥ 7.5 since 1830, 27.2 expected and 32.3 observed; Mw ≥ 8.5 since 1550, 6.5 and 8.3.

**The other constructions** stay in the table for the record (TRIED_AND_DROPPED #46): A (rates scaled), B (corner raised) and C (b lowered for the budget). On the margin at χ 0.8: A expects 37.7 events of Mw ≥ 7.5 against 32.3 observed, C 34.5, B 26.9.

### The Antarctic plane rows
The Antarctic interface uses the budget only (D-IF-10).
- **Its surface** is the plane of the catalogue's Antarctic class (D-CLS-14): PB2002 AN\SA from 46.2° S, dip 15°, 5–50 km.
  - It is read from the catalogue run's settings and built with DATA's functions and edge spacing; DATA's `data-09` still holds the old 30° plane.
  - 116 012 km² (66 065 on the old plane). The edges are written into the run (`antarctic_plane_edges.csv`) for IF.
  - The plane's deeper edges fold back at 48.2–49.7° S. Counted without the folds the surface is 114 283 km² (flag 4).
- **The rows:** v 1.82 cm/yr (the trench-normal PB2002 rate, bird_2002 p. 6; 1.80 on the new plane's trench), b of seg1 (0.844), Mmax 8.5 with its Kagan corner (8.25). At the rows' coupling of 0.5: N(≥ 5) 3.67 and N(≥ 6) 0.525 per year.
- **The events of the class since 1964:**
  - Mw ≥ 5: 14 events, 10.9 weighted;
  - Mw ≥ 6: 2 events, 1.03 weighted (2024-11-08 Mw 6.3 at 0.97; 1972-02-09 Mw 6.0 at 0.07).
- **The coupling.** IF sets it by Pablo's rule on these rows: 0.072 (`docs/methods/INTERFACE.md`).

### The (a, b) branches
For every interface unit three (a, b) pairs: the 5th, the fit and the 95th percentile of N(≥ 8.8, or Mmax − 0.3 if lower), weighted 0.185 / 0.63 / 0.185 (D-IF-07; extended Pearson–Tukey, Keefer and Bodily 1983, no PDF).
- Each pair is the (a, b) expected at that percentile under the covariance of (a, b), one set per uncertainty method (columns unprefixed, `nb_`, `poisson_`).
- On the margin, 95th / 5th of N(≥ 8.8): 2.10 (whole sequences), 2.10 (negative binomial), 1.68 (Poisson).

### The runs behind tornado rows
- **`stats-14` (NonLinLoc depths for Potin).** Every unit stays within its spread of `stats-13`.
  - Largest moves: master3 b −0.011, N(≥ 5) −2.8 %; forearc b −0.008; shallow in-slab N(≥ 5) +2.4 %.
  - Its effect is on the depth model (0.454).
- **`stats-15` (the interface band at ± 20 km), a bound.**
  - Interface: b +0.015 to +0.031 and N(≥ 5) +6 to +13 % on every unit (inside the spread); margin N(≥ 8) −3.5 %.
  - Outside the spread: the shallow in-slab N(≥ 5) −24 % and the forearc −26 %, as the class totals of `cat-30`.
  - Every interface check passes.
- **`stats-16` (the historical completeness of Hakimhashemi–Grünthal):** 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step (Pablo, 3 and 6 Dec), on the instrumental tables of `stats-13`.
  - Margin b 0.958, N(≥ 8) −0.5 %: the events before 1730 drop out while Mw 8.0–8.4 count from 1730.
  - Master units N(≥ 8) −11 to +2 %; in-slab and crustal unchanged.
  - Hakimhashemi–Grünthal sets no step of the tree (a check, D-STA-03); only this row takes it as the table.

### Stated in the paper
- The excess of intermediate in-slab events of Mw ≥ 7 before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975.
- seg3 and seg4 near the low edge of the Mw ≥ 7 check (the record of the segments).
- On synthetic catalogues the automatic rule puts historical steps 30–75 years early and N(≥ 7) 6–14 % low (psha_chile8 results).
- The 1949 Magallanes doublet in the Patagonia fit, whose rate above Mw 6 the join gives to the Magallanes–Fagnano source.
- Of the declustered fits, the nearest-neighbour margin fails the Mw ≥ 8 check by half an event (D-STA-16, as proposed in STATS_09).

### Confidence bounds in published hazard models (search, 24 Nov)
How published models bound their rates and b, for row 30 (only sources read in full; Australia, Canada, Japan and Taiwan could not be verified):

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
**Description and code disagree**
1. **D-STA-06** lists the interface units as the margin and seg1–seg7. `stats-13` adds the six master units (`master1`–`master6`), and no source reads seg1–seg7 any more (D-IF-03).
2. **D-STA-16** says that of the declustered rows only the Uhrhammer margin (cut shape) fails at Mw ≥ 8. In `stats-13` the Uhrhammer margin passes and the nearest-neighbour margin fails (both shapes; section 1, Declustering).
3. **D-STA-07** cites `psha_chile9/methods/DECLUSTERING_review.md`. It is not on disk, and the source of its "× 1.15, × 1.31" was not found.
4. **The Antarctic surface counts folds.** The surface of the D-CLS-14 plane (116 012 km²) counts the folds of its deeper edges at 48.2–49.7° S; without them 114 283 km². IF reads the plane without the folds (114 266 km²). Under the coupling rule the Antarctic rate does not depend on the surface.
5. **This note contradicts itself on Albarello** (kept from METHODS_01). Section 1 says Albarello is "53–123 years early at 7.5" on synthetic catalogues; the table of METHODS_01 (now in `TRIED_AND_DROPPED.md`, #30) says it "places completeness late". The source is psha_chile8 `fits/FITS.md` section 9, not checked here.
6. **D-STA-14 is gone.** The rule that listed what was tried and not used has dropped out of `DECISIONS.md` (it goes from D-STA-13 to D-STA-15). It survives in `archive/DECISIONS_full_2026-11-23.md` and `DECISIONS_history.md`; the paths are entries #29–#57 of `TRIED_AND_DROPPED.md`.

**Numbers in DECISIONS that `stats-13` does not reproduce**

7. **D-STA-12** gives the b values of `stats-11`. In `stats-13`:
   - margin 0.957;
   - seg1–seg7 0.844, 1.025, 0.927, 0.863, 0.818, 0.971, 0.932;
   - shallow in-slab 1.139;
   - forearc 1.036, arc 1.094, crustal family 1.022;
   - master units 0.864, 1.005, 0.879, 0.815, 1.008, 0.959.
8. **D-STA-17:** "the seismic margin fit releases 0.56 of μ A v, 0.70 of the budget; the segments 0.17–0.56". In `stats-13`: 0.569, 0.711 and 0.17–0.65 (seg1).
9. **D-IF-07:** "On seg1 the 5th and 95th are 28, 6.1 and 4.0 times apart (`stats-11`)". In `stats-13`: 22.5, 6.0 and 3.9 on seg1; 2.10, 2.10 and 1.68 on the margin.
10. **D-IF-10** (the Antarctic rows): dip 30°, 66 065 km², b of seg1 0.861. In `stats-13`: the D-CLS-14 plane, 116 012 km², b 0.844 (Report STATS_09).

**Claims resting on citations not read or without a PDF**
- Not in REFERENCES: Zaliapin and Ben-Zion 2013 (the reference declustering), b-positive (van der Elst 2021), kagan_2010 (the PDF in `refs/` is named `kagan_jackson_2010.pdf`; not checked to be the cited paper).
- No PDF: Gardner and Knopoff 1974, Uhrhammer 1986, Weichert 1980, Woessner and Wiemer 2005, Kijko and Smit 2012, Keefer and Bodily 1983, Frohlich 1992.
- Not read: Kostrov 1974.
- Quoted through pagani_etal_2021: Moernaut et al. 2018.

### Table
Rows in review order: first the rules that are not Pablo's (1–21), then his (22–40). The numbers are those of `stats-13` unless marked.

| # | id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|
| 1 | D-STA-01b | Mc(t) read on all events inside the crustal or in-slab area, for the margin and for each segment on its edge–60 km footprint | the network sees all classes alike | session default (STATS_01; footprints STATS_08) | `stats/run.py:main`; `stats/table.py:mc_series` | the footprint series moved the Mw 5.0 step of seg1, seg2, seg4 by up to 36 yr and b by up to 0.05 (`stats-11`) |
| 2 | D-STA-02 | Instrumental steps measured (windows of 250 events, step 50, 30 bootstraps; larger of b-stability and KS), used as measured, no persistence rule | measured, not set | inherited; Pablo 27 Nov (Q-86) | `config/stats.yaml` `completeness.series`, `bstab`, `ks`; `stats/table.py:steps` | the margin's 5.0 from 1990 rests on one window |
| 3 | D-STA-06 | Units: interface margin; six master units (row `master_own`); seg1–seg7 kept as the record; in-slab shallow, intermediate, nest; crustal forearc, arc, backarc, Patagonia; regional `arc_lofs`, `forearc_inland` | one fit per region and regime | inherited; master units Pablo 5 Dec (row 39); regional units Pablo 27 Nov | `stats/run.py:units`, `load`, `master`; `config/stats.yaml` `interface.master`, `crustal.regions` | see the fits table (flag 1) |
| 4 | D-MAG-09 | Each event counts exp(−β²σ²/2), its own σ and the fit's β; no magnitude moved | the net effect of magnitude errors on the rates (CEUS-SSC) | inherited (Pablo, 15 Nov, psha_chile8) | `stats/gr.py:magw`, `fit` | removes 7–13 % of the counted events per unit |
| 5 | D-STA-09 | Two shapes, each by its own likelihood: tapered (reference), truncated (tornado row) | the line is never open | inherited | `config/stats.yaml` `fit.shapes`; `stats/gr.py:fit`, `ml_shape` | the truncated line gives b within 0.004; `cut` 0 % on the interface hazard |
| 6 | D-STA-10 | Mmax = largest weight-1 event + 0.2 (pads 0.0 / 0.4 tornado rows); corner from Mmax and b (Kagan 2002b eq. 12); exceptions: the arc (row 31) and the master units (row 39) | one rule for every unit; both shapes release the same moment | inherited | `config/stats.yaml` `fit.pad`, `pad_of`, `extend.pads`; `stats/run.py:top`, `masters`; `stats/gr.py:kagan_corner` | `pad00` / `pad04` −2 / +2 % on the interface hazard |
| 7 | D-STA-11 | Fits give parameters (rate above 5.0, b, Mmax, corner); the source stages make the bins | no a or b re-entered into another formula | inherited | `fits.csv`; `interface/mfd.py:bins` | IF's lists give STATS's N within 0.13 % |
| 8 | D-STA-15 | Check figure: fits with weight-1 events only | shows what the split events carry | orchestrator (recorded as Pablo's, 18 Nov; no quote) | `stats/run.py:fits` (`split=False`); `figs/weight1.png` | weight-1 share above 5.0: margin 0.25, shallow in-slab 0.30, forearc 0.27 |
| 9 | D-STA-13b | The algorithms: per family, Mw ≥ 4.5, whole span; NN with the catalogue b, d_f 1.6, one threshold from 1964, the largest event kept; three Gardner–Knopoff window sets, foreshock = aftershock window; Reasenberg not used; declustered fits keep the full table and Mmax | standard, checkable algorithms | inherited | `config/stats.yaml` `decluster`; `stats/decluster.py`; `stats/extend.py` | NN b 1.050, threshold −6.08 (`run.yaml`) |
| 10 | (none) | Nodal-plane details: mechanisms inside each class's table; below 15 weighted mechanisms the fault system's plane | a class needs enough mechanisms | inherited (in D-CR-05 / D-IS-07 since 24 Nov) | `config/stats.yaml` `planes.min_n`, `fault`; `stats/mech.py` | only Patagonia |
| 11 | D-IS-04b | Depth-model events: from 1990, in-slab weight, no ISC, CSN web or ComCat depths, no local depths east of the border, nest out; the fixed 25-neighbour kernel in STATS | long tails below the slab; IS applies its own kernel | inherited | `config/stats.yaml` `depth`; `stats/depth.py` | zone 0.439 (0.454 NonLinLoc, 0.444 band ± 20 km) |
| 12 | D-IS-05 | Tornado rows of the depth model: one layer at the median (0.219 of the thickness), lower zone limit 0.65 | the depth layout moved the hazard ≤ 3.7 % | inherited | `stats/depth.py:model` (`h_one`); IS | ≤ 3.7 % (psha_chile8) |
| 13 | D-STA-17 | Moment rates per unit, shape, pad and catalogue against χ μ A v; no seismic branch clipped | only the 95th percentile of a few units exceeds it | session default (STATS_06) | `stats/geodetic.py:moment_rates`; `moment_rates.csv` | margin 0.711 of the budget at 0.8 (flag 8) |
| 14 | D-IF-01b | Construction H details: the cap never lowers a fitted corner; built on the full catalogue; the Gaussian written at ± 2σ (IF cuts it at +0.5σ, D-IF-13) | χ μ A v counts all slip | session defaults (STATS_06) | `stats/geodetic.py:construct`, `gauss` | the cap is the fitted corner on the margin (9.484 > 9.29) |
| 15 | D-IF-07 | (a, b) branches: 5th / fit / 95th of N(≥ 8.8, at most Mmax − 0.3), 0.185 / 0.63 / 0.185, per uncertainty method | three points carry the rate uncertainty | inherited | `config/stats.yaml` `fit.ab`; `stats/run.py:pairs`; `stats/uncertainty.py:columns` | margin 2.10 / 2.10 / 1.68 (flag 9) |
| 16 | D-IF-10b | Antarctic rows: χ 0.5 in the rows, v 1.82 cm/yr, b of seg1, Mmax 8.5, Kagan corner; the class counted since 1964 | budget only; the coupling is IF's rule | inherited; counts session default (STATS_09) | `config/stats.yaml` `geodetic.antarctic` (`count`); `stats/geodetic.py:antarctic`, `plate_rate` | N(≥ 6) 0.525 per yr at 0.5; IF's coupling 0.072 (flag 10) |
| 17 | D-CLS-14 (surface) | The Antarctic surface built from the catalogue run's plane with DATA's functions; edges written into the run | the class and the source on one plane; DATA not rerun | session default (STATS_09) | `stats/geodetic.py:plane` | 116 012 km² (folds counted, flag 4) |
| 18 | (none) | Master units: events by segment, seg5 split at 25.5° S by the epicentre (to the south on the limit); surface from the segments' footprints, seg5 by map area; filling magnitude from OpenQuake's `StrasserInterface` | as the trial of IF_07 | session default (STATS_09) | `stats/run.py:master`, `masters`, `fills` | the trial reproduced exactly on `cat-23` |
| 19 | (none) | The twins take the completeness tables of the reference run | completeness does not depend on the class; the builds equal | session default (STATS_08, STATS_09) | `config/stats_nll.yaml`, `stats_band20.yaml` `completeness_from` | — |
| 20 | (none) | Mw to moment with 9.05 (Hanks and Kanamori 1979) in every stage | one constant, the one OpenQuake uses | Pablo, 24 Nov (review row 24) | `stats/gr.py:moment` | GCMT-based moments 11 % below their measured moment |
| 21 | D-STA-16 | Stated in the paper: in-slab Mw ≥ 7 excess before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975; seg3 and seg4 near the low edge; the NN margin at Mw ≥ 8 | honest about what the fits do not match | Pablo, 22 Nov: "It is what it is"; the NN margin proposed in STATS_09 | text of the paper | seg3 8.7 fitted / 3.8 observed; seg4 10.5 / 6.6; NN margin 8.5 / 14.0 (flag 2) |
| 22 | D-STA-01a | Completeness depends on place and time, not class; each unit takes the table of the region it covers | the options give the same fits within the spread | Pablo, 20 Nov: "Im confused then honestly. Why are we doing ithis by latitude band now?" … "ok lets go" (Q-48) | `config/stats.yaml` `interface.series`; `stats/run.py:table_of` | within the bootstrap spread (STATS_01) |
| 23 | D-STA-03 | Historical steps 7.0 from 1905, 7.5 from 1830, 8.5 from 1550; Hakimhashemi–Grünthal and Albarello as checks only | lowering the magnitude gives the year of smaller events | Pablo, 20 Nov: "Yes, check only" (Q-49); 1830 kept, Pablo 24 Nov | `config/stats.yaml` `completeness.historical`, `checks`; `stats/table.py` | the row `hg` (`stats-16`, Pablo 6 Dec: "leave th HG for the tornado"): margin N(≥ 8) −0.5 %; hazard +0.1 to +0.4 % in `haz-07` (on `cat-23`) |
| 24 | D-STA-04 | Fits start at Mw 5.0 in every unit | below 5.0 b moves by more than its spread | Pablo, 20 Nov: "Yes, keep 5.0"; 3 Dec: "Im a fan of having a single rule of 5 for all" | `config/stats.yaml` `fit.floor` | b against floor in `fits_floor.csv` |
| 25 | D-STA-05a | In-slab units from 1964 | from 1905 the intermediate class fails the large-event check | Pablo, 20 Nov: "No, keep 1964" | `config/stats.yaml` `inslab.since` | from 1905: b 1.19 → 1.15, N(≥ 7) +19 % (`stats-06`) |
| 26 | D-STA-05b | Crustal units from 1976 plus Mw 7.5 from 1905 | Aysén 1960 and the 1949 Magallanes events happened and were observed | Pablo, 20 Nov: "No, keep 7.5 under the justification of including such events -- they existed and got observed ---, ..." | `config/stats.yaml` `crustal.since`, `steps` | Patagonia N(≥ 5) × 1.20 (STATS_04) |
| 27 | D-STA-07 | Rates and b from the full catalogue in every family; declustered fits only as tornado rows | the target is the exceedance from any earthquake; the window methods lower b by construction | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" | `stats/run.py` (full); `stats/extend.py` (declustered rows) | interface hazard `decl_*` −22 to +14 % (flag 3) |
| 28 | D-STA-08 | Maximum likelihood with class and magnitude-error weights, up to Mmax; the uncertainty three ways (whole sequences in the tree; negative binomial on 2-yr counts; Poisson covariance), all tornado rows; large-event check with the cluster dispersion | the intervals must carry the clustering | Pablo, 27 Nov: "We tornado this whole stuff"; 30 Nov: "Keep it fixed to whole sequence, and store the figure against the other methods!" | `config/stats.yaml` `fit`, `uncertainty.window`; `stats/gr.py`; `stats/uncertainty.py` | interface hazard: whole sequences −13 / +15 %, negative binomial −14 / +16 %, Poisson −8 / +9 % |
| 29 | D-STA-12 | Own b with at least 30 complete events, else the family b (ESHM20); own b everywhere except Patagonia and the two regional units | different tectonic regimes | Pablo, 20 Nov: "I always prefer having that they have their own b, because they are completely different tectonic regimes (ofc patagonia will have to borrow)"; "Yes, ESHM20 rule"; 27 Nov (regional units) | `config/stats.yaml` `crustal.b_rule`; `stats/run.py:rule` | arc N(≥ 7) × 0.79, backarc × 1.30 against the family b (STATS_04); flag 7 |
| 30 | D-STA-13a | Nearest neighbour alone for the spatial pattern of in-slab and crustal; the window patterns tornado rows | it wins the test on later events; the windows remove persistent clusters | Pablo, 1 Dec: "NN for crustal yes" (and the in-slab after IS_02) | `config/stats.yaml` `decluster.cluster`; IS and CR read `declustered_nn.csv` | interface N(≥ 7) × 0.65 under NN (not a rate) |
| 31 | D-CR-06 | Arc Mmax 7.7 (Aysén 1960), no pad, in the reference, declustered and regional fits | the largest crustal event, a slow event on Liquiñe–Ofqui | Pablo, 24 Nov | `config/stats.yaml` `fit.pad_of` | arc Mmax 7.7, corner 7.52 |
| 32 | D-CR-16 | The 1949 doublet in the Patagonia fit; the join gives its rate above Mw 6 to Magallanes–Fagnano | nothing counted twice | orchestrator (recorded as Pablo's, Q-78, 22 Nov; no quote) | `stats/run.py:load`; the join in CR | Patagonia Mw ≥ 7: 0.1 fitted, 1.4 observed (half-event tolerance) |
| 33 | D-CR-05a / D-IS-07a | Mechanism types by plunges; the two largest (each ≥ 10 %); representative = best double couple of the summed tensor | fewer planes | Pablo, 20 Nov: "No, dont want an extra class/sm."; "two representative forearcs are enough"; "no ACE, just our current method (referenced)" | `config/stats.yaml` `planes`; `stats/mech.py` | unchanged since `stats-11` |
| 34 | D-CR-05b / D-IS-07b | One plane per type at the full type weight, chosen by class | one plane per mechanism, chosen once | Pablo, 20 Nov: "Im trying to reduce the number of planes. E.g. One plane per FM. Let's go by class, so we dont come back to this"; 22 Nov: "keep the picks as they are" | `config/stats.yaml` `planes.pick`; `stats/mech.py:pick` | forearc normal 42° from its computed plane |
| 35 | D-CR-05c | The arc split at 19.1° S for its mechanisms only | southern Peru normal and strike-slip, Liquiñe–Ofqui strike-slip | Pablo, 22 Nov: "Yes, split the arc at 19.1, keep the forearc" | `config/stats.yaml` `planes.parts` | arc north: normal 0.53, strike-slip 0.47 |
| 36 | D-IS-04a | Depth model: zone to top + 0.439 × thickness (95 % of the weight); three slices; our catalogue only, Riedel-Hornig for testing | our catalogue is the model's own | Pablo, 20 Nov: "no tornado row. Our catalog will be used for depths. Riedel Hornig is only for testing or calibrating models" | `config/stats.yaml` `depth`; `stats/depth.py` | NonLinLoc depths: 0.454 (`stats-14`) |
| 37 | D-IF-01a | Two rate models, 0.5 / 0.5: the seismic fits and construction H | a physics-informed alternative | Pablo, 23 Nov: "the geodetic branch is an alternative, physics-informed branch ... with one rule: ..."; "The decision was to keep both, until otherwise" | `config/stats.yaml` `geodetic`; `stats/geodetic.py:construct` | interface hazard `geo08` +5 to +7 % |
| 38 | D-IF-02 | Budget χ μ A v, χ fixed at 0.8 after the tornado; 0.7 / 0.9 rows | the plate rate and the coupled area | Pablo, 1 Dec: "The coupling can be trimmed then" | `config/stats.yaml` `geodetic.chi`, `area` | interface hazard −3 to +3 % |
| 39 | D-IF-03 (amended) | Six master units with own fits on the margin's table, Mmax at least the filling magnitude; for the row `master_own` | the best segmented model, for the co-authors | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)"; 6 Dec (brief STATS_09) | `config/stats.yaml` `interface.master`; `stats/run.py:masters`, `top` | `master_own` −27 to +17 % (trial) |
| 40 | D-IF-10 / D-CLS-14 | The Antarctic plane of the class (46.2° S, dip 15°, 5–50 km) as the budget's surface | the class and the source on one plane | Pablo, 29 Nov: "yes, 46.2 with 15°." | `stats/geodetic.py:plane` | surface × 1.76 |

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

### Final run of 27 Nov (`stats-11`): flags resolved and what changed
- Flag 1: interface segments by the edge–60 footprints, events and Mc(t) series (an event outside every footprint to the nearest one). seg1, seg2 and seg4 change their Mw 5.0 step (seg1 2000 → 1964, seg2 1964 → 1994, seg4 1980 → 1964) and b by up to 0.046, inside the spread.
- Flag 4: Antarctic budget at 1.82 cm/yr in the settings.
- Row 21: arc Mmax 7.7, no pad, in the reference, declustered and regional fits.
- Row 30 (D-STA-08): three uncertainty methods as tornado rows: whole sequences (reference), negative binomial from 2-yr counts, Poisson covariance.
- New units for the comparison of faults with seismicity: `arc_lofs` (arc south of 38° S) and `forearc_inland`, with their class b.
- Against `stats-10`: nothing outside its bootstrap spread; crustal rates +2 to 5 % (the Moho fade), in-slab −0.4 %.
- Tornado row `stats-12` (NonLinLoc depths): fits within their spread; depth-model zone fraction 0.439 → 0.454.
- Still to come, inside IS: the pattern kernel of the depth model.
