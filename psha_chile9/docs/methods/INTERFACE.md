# INTERFACE: the interface sources

Method note for the interface source run `runs/interface/if-08` (6 Dec 2026), built on the fits `runs/stats/stats-13` (catalogue `cat-27`, geometry `data-09`). `if-08` is `if-07` with the tornado row `hg` added; every other file is the same.
- **Rules:** D-IF-01 to D-IF-16, D-CLS-08, D-CLS-14, D-DAT-02, and the interface parts of D-LT-04, 06, 08, 09 and D-HAZ-02, 03, 06 in `orchestration/DECISIONS.md`.
- **Settings:** `config/interface.yaml`; the tree and tornado in `config/model.yaml` (`interface`).
- **Code:** `src/psha9/interface/` (`build`, `mfd`, `geom`, `nrml`, `oqcheck`, `figs`).
- **The fits it reads** are described in `docs/methods/STATS.md`.
- **Why the interface is not segmented:** `docs/methods/INTERFACE_SEGMENTATION.md`, the record of every segmented model tried, kept as the text for the manuscript.

## 1. Method

### Geometry
The interface is one source, the full margin from 15.5° to 45.55° S (D-IF-03). It is a complex fault on the Slab2 top.
- **Edges.** One node per Slab2 row every 0.25° of latitude, nine edges evenly spaced in depth.
  - The top edge is the western edge of the slab model (D-DAT-02: the Slab2 edge smoothed over five rows), where the slab top lies 6.5–10.8 km deep.
  - The bottom edge is at 50 km, or the deepest slab of the row.
  - Rows whose slab does not reach 20 km are left out.
  - The surface is cut at DATA's two end lines: 45.55° S, perpendicular to the trench, and the 15.5° S parallel.
  - On `if-07` the edges lie within 1.4 km of the Slab2 top, and the surface is 532 944 km².
- **Bottom at 60 km.** A tornado row (614 426 km²). The bottom moves ruptures only, never classes or fits (D-CLS-08): the interface class is the band from the western edge down to a slab top of 60 km, whatever the source's bottom.
- **The budget's surface is not the source's surface.** The plate budget uses STATS's surface of the edge–50 km footprint (map area divided by the cosine of the Slab2 dip): 538 743 km², 1.1 % above the source surface (flag 5).

### Seismic rates
The rates are the tapered maximum-likelihood fit of the margin in `stats-13` (method in `docs/methods/STATS.md`), read as parameters and turned into bin lists here (D-STA-11).
- **Events.** The Nazca interface class of `cat-27` inside the edge–60 km footprint, each at its class weight times its magnitude-error count.
- **Completeness table:** Mw 5.0 from 1990, 5.1 from 1964, 7.0 from 1905, 7.5 from 1830, 8.5 from 1550.
- **The fit:**
  - 2 292 events, b 0.957 ± 0.026 (b-positive 0.917);
  - N(≥ 5) 29.27 per year (5–95 % 22.2–38.5), N(≥ 7) 0.356, N(≥ 8) 0.039 (5–95 % 0.027–0.053), N(≥ 9) 0.0037 (one in 270 yr);
  - Mmax 9.7 (Valdivia 1960, Mw 9.5, + 0.2; D-STA-10); corner 9.484 from Mmax and b (kagan_2002_b eq. 12).
- **Checks.** Inside the table the fit expects 55.8 events of Mw ≥ 7 and 11.2 of Mw ≥ 8. The record holds 57.3 and 14.6, both inside the 5–95 % band with the cluster dispersion.
- **Moment.** The seismic fit releases 0.569 of μ A v, that is 0.711 of the budget at coupling 0.8 (5–95 % 0.48–1.00).

### The moment-constrained model
The second rate model (D-IF-01, D-IF-13) keeps the catalogue's line and puts the plate budget that the line leaves over into a characteristic earthquake at the top.
- **Budget:** χ μ A v, with μ 30 GPa, convergence 6.6 cm/yr, coupling χ 0.8 (D-IF-02) and A 538 743 km²: 8.53 × 10²⁰ N m per year.
- **Construction H** (`stats/geodetic.py:construct`, `interface/mfd.py:rule_h`):
  - the catalogue line (rate above 5.0, b, tapered shape) is kept below the largest events;
  - the cap is the larger of the fitted corner and the median magnitude of the unit's area, Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944). On the margin the area gives 9.29, so the cap is the fitted corner, 9.484;
  - the rest of the budget goes into a Gaussian on the cap, σ 0.286, cut 2σ below and 0.5σ above the cap, as GEM's lists (pagani_etal_2021, "Interface sources"); its rate is set so that the list's moment equals the budget;
  - the list runs to Mw 9.7.
- **On `if-07`:**
  - the characteristic earthquake comes once per 614 yr;
  - N(≥ 8) 0.0407 (+4 % against the seismic fit) and N(≥ 9) 0.0053 (once per 188 yr).
- **The record** (D-IF-13): Mw ≥ 7.5 since 1830, 27.6 expected and 32.3 observed; Mw ≥ 8.5 since 1550, 6.8 and 8.3.
- **The spread of the characteristic rate.** STATS builds the same construction on every one of the 2 000 resamples of the fit (with its cut at ± 2σ). There the characteristic rate runs from 0 (resamples whose line alone fills the budget) to once per 641 yr, around once per 1 178 yr.
- **Not modelled:** a characteristic earthquake above the cap.
- **Ours, without a reference** (D-IF-13): the cap at the fitted corner where it lies above the area magnitude, and the rescaling of the Gaussian to the budget.

### The (a, b) branches
Under the seismic model the rate enters as three (a, b) pairs (D-IF-07).
- **The pairs:** the 5th percentile, the fit and the 95th percentile of N(≥ 8.8) (at most Mmax − 0.3), weights 0.185 / 0.63 / 0.185 (extended Pearson–Tukey; Keefer and Bodily 1983, no PDF).
- **How each pair is set:** it is the (a, b) expected at that percentile under the covariance of (a, b) from 2 000 resamples of whole nearest-neighbour sequences (D-STA-08), so clustering moves both the rate and b.
- **On the margin:**

  | | 5th | fit | 95th |
  |---|---|---|---|
  | b | 0.988 | 0.957 | 0.926 |
  | N(≥ 8.8) | 0.0043 | 0.0062 | 0.0090 |
  | N(≥ 8) | 0.0286 | 0.0391 | 0.0536 |

  The 95th / 5th ratio of N(≥ 8.8) is 2.10.
- **The other two ways of measuring the spread** are tornado rows: a negative binomial on 2-year counts (kagan_2010 eq. 32, p. 1317; rollins_2024 pp. 155, 161–163) gives a ratio of 2.10, and the Poisson covariance 1.68.

### Mmax, the shape and the lists
- **Mmax and shape:** Mmax 9.7, the tapered line (kagan_2002). The line cut at Mmax is the tornado row `cut`.
- **Lists:** they run from Mw 5.0 in 0.1 bins (bin centres) to Mmax. Bin rates are differences of the fitted cumulative function at the bin edges, and the taper's tail above Mmax goes into the last bin (D-STA-11). So a list holds the moment STATS reports.
- **Pads:** Mmax pad 0.0 and 0.4 are tornado rows.

### Rupture scaling and how ruptures are placed
- **One source per surface.** Each surface is one OpenQuake `complexFaultSource`: rake 90°, aspect ratio 1 (2 a tornado row, D-IF-06), the bin list as an incremental MFD, and one magnitude–area relation per file.
  - In the tree: Strasser (`StrasserInterface`) and Allen–Hayes (`AllenHayesInterfaceBilinear`), 0.5 / 0.5 (D-IF-05).
  - OpenQuake 3.26.2 accepts a scaling level (setMSRAbsolute) only for a single source. So each branch is written once per relation, and the relations are weighted in the sourceModel level of the logic tree.
- **Rupture placement.** OpenQuake places ruptures of the relation's area over the surface. Above the magnitude whose median area fills the source, it uses the whole surface (Q-88).
  - On the margin: Strasser fills at 9.67, above the last bin; Allen–Hayes does not fill it within the list; Thingbaijam fills at 9.50 (18 % of the list's moment above).
  - On the Antarctic plane: Strasser fills at 8.96, above Mmax 8.5.
- **Strict check off.** The full-margin surface exceeds OpenQuake's rupture limit, so the hazard jobs run with `strict = false` (D-HAZ-06). The integration distance is 600 km (D-HAZ-02).
- **Why these two relations** (D-IF-05). They were tested on 24 slip models of seven Chilean megathrust ruptures, trimmed as Allen and Hayes do (allen_hayes_2017 p. 1241). Mean misfit: Strasser −0.05 σ, Allen–Hayes +0.13 σ, Thingbaijam −1.15 σ. Thingbaijam overstates every rupture from Mw 8.1 up, and the data cannot separate the other two. Leonard (2014), the CSN's interface relation, is a crustal relation (leonard_2014 p. 2953) and is not used.

### The Antarctic plane
The Antarctic–South America interface south of the triple junction is always on and is not a tornado factor (D-IF-10).
- **Geometry.** The plane of the Antarctic class (D-CLS-14): the PB2002 AN\SA trench from 46.2° S, dip 15°, 5 to 50 km.
  - STATS builds it with DATA's functions and writes its edges into `stats-13` (`antarctic_plane_edges.csv`); `data-09` still holds the old 30° plane.
  - Surface 116 012 km² in STATS; 114 266 km² as IF reads it (flag 3).
- **Rates: a moment budget, no seismic fit.**
  - v 1.82 cm/yr trench-normal (PB2002 poles; bird_2002 p. 6);
  - b of seg1 (0.844 in `stats-13`), Mmax 8.5, corner 8.25 by the Kagan rule;
  - the rates are linear in the coupling.
- **The coupling, Pablo's rule.** The largest coupling at which the list still allows the observed events of Mw ≥ 6 since 1964 on the 5 % tail of a Poisson count (`interface/build.py:coupling`).

  | | value |
  |---|---|
  | N(≥ 6) of the list at coupling 0.5 | 0.525 per year |
  | expected since 1964 at 0.5 | 33.0 |
  | observed in the class since 1964 | 1.03 weighted: 2024-11-08 Mw 6.3 (0.97) and 1972-02-09 Mw 6.0 (0.07), so one event |
  | Poisson mean that leaves one event on the 5 % tail | 4.744 |
  | coupling | 0.5 × 4.744 / 33.0 = 0.0718, used as **0.072** (P(N ≤ 1) = 0.0495) |

- **The rule fixes the rate, not the coupling.**
  - The list has N(≥ 5) 0.529, N(≥ 6) 0.0757, N(≥ 7) 0.0107 and N(≥ 8) 0.00109 per year (one in about 920 yr).
  - On the old plane (66 065 km²) the same rule gave 0.12 and an N(≥ 6) of 0.0760.
- **One plane in every file.** The same Antarctic list is in every branch and row; the row `cut` takes its truncated form.

### Sources, files and checks
- **Sources in a branch:** the margin (or the six master units of `master_own`) and the Antarctic plane.
  - Bins from Mw 5.0 (D-IF-12); the tornado jobs read them from 5.5 and the final run from 5.0 (D-HAZ-03).
  - Source ids are `<source>_<branch>_<relation>`.
- **Per branch and relation** one NRML file, `nrml/if_<branch>_<relation>.xml`: 27 branches × 3 relations, 81 files.
- **Manifests:**
  - `source_lt_interface.xml`: the tree, a sourceModel level of eight files;
  - `tree.json`: four branches, two relations, the sets and the fixed levels;
  - `tornado.json`: per row, its branches, its scaling weights and the row it is measured against;
  - `branches.json`: every file.
- **Checks of `if-08`:**
  - the tree's weights add up to 1;
  - each list's moment equals STATS's within 7.6 × 10⁻⁵ (44 checks);
  - the seismic lists give the N(≥ 5, 7, 8) of their STATS row within 0.13 % (20 lists, the master units included);
  - no source id is used twice;
  - an OpenQuake job per geometry reads every file. The rates OpenQuake stores per source agree with the build within 4 × 10⁻⁹ at N(≥ 5) and 2.2 × 10⁻⁶ at N(≥ 8), with the same top magnitude (`oqcheck.py`).

### The tree
- **Rate model** (D-IF-01, D-LT-04): seismic 0.5 and moment-constrained 0.5.
  - Under the seismic model, the (a, b) percentiles 0.185 / 0.63 / 0.185.
  - Under the moment-constrained model, coupling 0.8 only.
- **Rupture scaling:** Strasser and Allen–Hayes, 0.5 / 0.5.
- **Four branches**, weights 0.0925 / 0.315 / 0.0925 (seismic, 5th / fit / 95th) and 0.5 (moment-constrained), each in two files.
- **Fixed:**
  - the full margin (D-IF-03);
  - rates from the full catalogue (D-STA-07, D-IF-08) and each unit's own b;
  - the tapered line, pad 0.2, bottom 50 km, aspect ratio 1;
  - coupling 0.8;
  - the (a, b) spread from whole sequences;
  - the Antarctic coupling 0.072.
- **Weighted N(≥ 8) of the Nazca interface:** 0.0403 per year (seismic 0.0391 at the fit, 0.0286 / 0.0536 at the percentiles; moment-constrained 0.0407).

### The tornado: 29 rows
One at a time against the reference path (D-LT-06): full margin, seismic, full catalogue, own b, tapered, (a, b) at the fit, bottom 50 km, aspect 1, pad 0.2, reference catalogue. A row on the moment-constrained branch is measured against that branch.

Size: interface PGA 475 yr at the 13 coastal sites in `haz-07` (Report IF_12, section 2); "not measured" where no run holds the row.

| row | what changes | against | why it is a row | size, % |
|---|---|---|---|---|
| `master_own` | six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S), each with its own fit | reference | the best segmented model; the alternative for the co-authors (D-IF-03) | −27 to +17 (trial) |
| `geo08` | moment-constrained, coupling 0.8 | reference | a tree branch, measured alone | +5 to +7 |
| `geo07`, `geo09` | coupling 0.7, 0.9 | `geo08` | χ fixed after the tornado (D-IF-02) | −3 to −2, +2 to +3 |
| `h_upper_2s` | characteristic Gaussian to cap + 2σ | `geo08` | the upper cut has no reference (D-IF-13) | −3 to −1 |
| `budget_10km` | budget only on the surface deeper than 10 km (0.918 of it) | `geo08` | the shallowest part may not be coupled (D-IF-13) | −2 to −1 |
| `ab_p05`, `ab_p95` | (a, b) at the 5th, 95th percentile | reference | tree branches, measured alone | −13 to −12, +14 to +15 |
| `nb_p05`, `nb_p95` | the same percentiles, spread from a negative binomial on 2-yr counts | reference | how the spread is measured (D-STA-08) | −14, +16 |
| `poisson_p05`, `poisson_p95` | the same percentiles, the Poisson covariance of the fit | reference | as above | −8, +9 |
| `decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer` | rates from declustered catalogues | reference | no declustered rates in the tree (D-STA-07); their size shown | −16; +3 to +5; +10 to +14; −22 to −20 |
| `cut` | the line cut at Mmax | reference | the tapered line in the tree (D-STA-09) | 0 |
| `pad00`, `pad04` | Mmax pad 0.0, 0.4 | reference | the pad is a convention (D-STA-10) | −2, +2 |
| `z60`, `z60_geo08` | bottom at 60 km, seismic and moment-constrained | reference, `geo08` | the class reaches 60 km; the reference source 50 km (D-CLS-08) | −5 to +7, −3 to +7 |
| `ar2` | aspect ratio 2 | reference | D-IF-06 | −1 to +3 |
| `nll` | catalogue with NonLinLoc depths for Potin (`stats-14`) | reference | the depth errors of the main local catalogue (D-ORC-05) | 0 |
| `band20` | interface band at ± 20 km of the slab top (`stats-15`), a bound | reference | how much the class band could move the rates (D-LT-09) | not measured; margin N(≥ 5) +10 %, b +0.02, N(≥ 8) −3.5 % |
| `mags` | 1575 at Mw 8.25 and 1751 at Mw 9.0, the magnitudes before D-CAT-26 (`stats-11`) | reference | the measure of that correction (IF_13, 2c) | margin N(≥ 8) −1.0 %; in `haz-07` (new against old) +0.1 to +0.4 |
| `hg` | historical completeness of Hakimhashemi–Grünthal: 7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step (`stats-16`) | reference | the published check of D-STA-03 taken as the table (Pablo, 3 and 6 Dec) | margin N(≥ 8) −0.5 %; in `haz-07` (on `cat-23`) +0.1 to +0.4 |
| `msr_strasser`, `msr_allenhayes` | one relation alone | reference | tree branches, measured alone | +2 to +5, −5 to −2 |
| `msr_thingbaijam` | Thingbaijam (2017) | reference | the relation left out on the slip models (D-IF-05) | +12 to +16 |

Not rows: the seven segments, their moment-constrained version, the master units with the margin's law, and b shared or the margin's b inside the segments. They left on 6 Dec for bad fits; their `haz-07` sizes stay citable (D-IF-16; TRIED_AND_DROPPED #58–60).

Hakimhashemi–Grünthal sets no step of the tree: it is a check of D-STA-03 (it agrees at 7.0, 1904 against 1905, and at 7.5, 1834 against 1830, the reason 1830 was kept over the automatic 1845). Only the row `hg` takes it as the table.

### `master_own`: the segmented alternative
The margin is cut at the five limits that the published classification holds as persistent barriers and that the frozen footprints have (Reports IF_07, IF_08): 19.1, 23.3, 25.5 (Taltal), 29.9 and 37° S.
- **The fits** come from `stats-13` (units `master1`–`master6`): each unit with its own fit on the margin's completeness table.
- **Mmax** is the larger of the largest event + 0.2 and the magnitude whose median rupture fills the unit.
- **Surfaces** are cut from the margin's edges at DATA's limit lines and along the 25.5° S parallel.

| unit, ° S | surface, km² | b | Mmax (largest + 0.2 / filling) | N(≥ 8) per yr | Mw ≥ 7 expected / observed |
|---|---|---|---|---|---|
| 45.55–37 | 143 803 | 0.864 | 9.7 / 9.1 | 0.0075 | 9.0 / 11.7 |
| 37–29.9 | 125 134 | 1.005 | 9.2 / 9.0 | 0.0128 | 20.3 / 14.4 |
| 29.9–25.5 | 72 782 | 0.879 | 8.7 / 8.8 | 0.0084 | 11.1 / 8.0 |
| 25.5–23.3 | 35 796 | 0.815 | 8.2 / 8.4 | 0.0033 | 5.3 / 5.8 |
| 23.3–19.1 | 78 902 | 1.008 | 9.1 / 8.8 | 0.0037 | 6.0 / 8.6 |
| 19.1–15.5 | 76 530 | 0.959 | 9.2 / 8.8 | 0.0038 | 5.6 / 9.2 |

- Every unit passes the Mw ≥ 7 and ≥ 8 checks.
- Why the tree is the full margin, and everything tried on the way, is in `docs/methods/INTERFACE_SEGMENTATION.md`.

## 2. Rules

### Flags
**Description and code disagree**
1. **D-IF-01 and D-IF-13 disagree on the Gaussian's cut.** D-IF-01 says it is cut at ± 2σ; D-IF-13 and the code cut it at −2σ and +0.5σ (`config/interface.yaml` `rule_h`). STATS's `fits_geodetic.csv` holds the ± 2σ construction; IF rebuilds the Gaussian with +0.5σ (`mfd.rule_h`).
2. **D-IF-10 and D-IF-12 still describe the old plane.**
   - D-IF-10 reads dip 30°, 66 065 km² and coupling 0.12, counted on the old class. `if-07` uses the plane of D-CLS-14 and the same rule gives 0.072 (IF_13).
   - D-IF-12 reads "the Antarctic lists × 0.24"; `if-07` scales them by 0.144 (0.072 / 0.5).
3. **The Antarctic plane folds.** STATS's surface (116 012 km²) counts the folds of the plane's deeper edges at 48.2–49.7° S. IF reads each edge sorted by latitude, which takes the folds out: 114 266 km² (IF_13, 2b). This moves only the stated coupling (0.073 without the folds), not the rate, which the rule fixes.
4. **Minimum magnitude.** D-IF-04 says the sources start at Mw 5.5 (bin centre). The files hold bins from Mw 5.0 (D-IF-12); the tornado jobs read from 5.5 and the final run from 5.0 (D-HAZ-03).
5. **Two surfaces for the margin.** The source surface is 532 944 km² (`interface/geom.py`, Slab2 rows); the budget's surface is STATS's 538 743 km² (footprint map area / cos dip), 1.1 % larger.
6. **Row count.** D-IF-16 lists 26 rows; `if-08` has 29, adding `band20` (D-LT-09), `mags` (IF_13, 2c) and `hg` (Pablo, 6 Dec; Addendum to IF_13).
7. **The Antarctic b comes from a unit no source uses.** D-IF-10 takes the b of seg1, and seg1 is no longer a source. The b is still seg1's own fit: 0.844 in `stats-13` (master1 has 0.864, the margin 0.957).

**Numbers in DECISIONS the runs do not reproduce**
8. **D-IF-07** gives the seg1 branches as "28, 6.1 and 4.0 times apart (`stats-11`)". seg1 has left the model; the margin's 95th / 5th in `stats-13` is 2.10 / 2.10 / 1.68.
9. **D-IF-13** gives the record check on `if-04`: margin Mw ≥ 7.5, 27.4 expected and 31.8 observed; Mw ≥ 8.5, 6.8 and 7.7. On `if-07`: 27.6 and 32.3; 6.8 and 8.3 (1575 at Mw 9.0).
10. **D-STA-17 / D-IF-02** give the margin as 0.70 of the budget at χ 0.8; `stats-13` gives 0.711.

**Claims resting on citations not read, or without a row in `docs/REFERENCES.md`**
- allen_hayes_2017, leonard_2014, thingbaijam (`refs/thingbaijam_etal_2017.pdf`) and kagan_2010 are cited by page in DECISIONS but have no row in REFERENCES.
  - PDFs for the first three are in `refs/`.
  - For kagan_2010 the PDF in `refs/` is named `kagan_jackson_2010.pdf`; whether it is the cited paper was not checked.
- ucerf2_2007 (D-IF-13) has a PDF but no row.
- bird_2002: the citation is still to be written (REFERENCES).
- Keefer and Bodily 1983: no PDF.
- herrera_2024 is read in abstract only (it supports the segmentation record, not a rule here).

### Table
Rows in review order: the rules that are not Pablo's first (1–13), then his (14–27). Effects are from `haz-07` (interface PGA 475 yr at the 13 coastal sites), `if-07`, or the reports named.

| # | id | rule | why | whose call | implemented in | effect |
|---|---|---|---|---|---|---|
| 1 | D-DAT-02, D-CLS-08 | Top of the source at the western edge of the slab model; bottom 50 km; the 60 km bottom a tornado row; classes and fits never move with the bottom | the interface band is fixed from the edge to 60 km | Pablo, 19 Nov (no quote recorded; DECISIONS_history) | `config/interface.yaml` `geometry`; `interface/geom.py:edges`, `cut`; `config/model.yaml` `tornado.bottom` | `z60` −5 to +7 % |
| 2 | (none) | Edges: one node per Slab2 row every 0.25°, nine edges evenly spaced in depth, rows not reaching 20 km left out, limit lines extended 1° | ported from psha_chile8 | inherited (psha_chile8 `if_geom`) | `config/interface.yaml` `geometry`; `interface/geom.py:edges` | edges within 1.4 km of the Slab2 top |
| 3 | D-IF-07 | (a, b) branches: 5th / fit / 95th of N(≥ 8.8, at most Mmax − 0.3), 0.185 / 0.63 / 0.185, each the expected (a, b) at that percentile | three points carry the rate uncertainty | inherited (6 Oct–18 Nov) | `config/stats.yaml` `fit.ab`; `stats/run.py:pairs`; `interface/mfd.py:fit` | `ab_p05` / `ab_p95` −13 to −12 / +14 to +15 % |
| 4 | D-IF-04, D-STA-09 | The tapered line in the tree; the line cut at Mmax a tornado row | the line is never open | inherited | `config/model.yaml` `reference.shape`, `tornado.shape` | `cut` 0 % |
| 5 | D-STA-10 | Mmax = largest weight-1 event + 0.2; pads 0.0 / 0.4 tornado rows | one rule for every unit | inherited | `stats/run.py:top`; `config/model.yaml` `tornado.pad` | `pad00` / `pad04` −2 / +2 % |
| 6 | D-STA-11 | Bin lists from the fitted cumulative function at the bin edges, from Mw 5.0, the tail in the last bin | a list holds the moment STATS reports | inherited (psha_chile8) | `interface/mfd.py:bins`; `stats/geodetic.py:mlist` | lists within 0.13 % of STATS's N; moment within 7.6 × 10⁻⁵ |
| 7 | D-IF-06 | Aspect ratio 1; 2 a tornado row | OpenQuake default shape | inherited (15 Nov) | `config/model.yaml` `reference.aspect`, `tornado.aspect` | `ar2` −1 to +3 % |
| 8 | D-LT-04 | Equal weights inside a set, except the (a, b) percentiles | no reason to favour one option | inherited | `interface/build.py:tree` | — |
| 9 | D-LT-06 | Tree and tornado are two selections of `config/model.yaml`; a row on a non-reference branch is measured against that branch | one source of truth | orchestrator | `interface/build.py:tornado`, `write` (`tree.json`, `tornado.json`) | — |
| 10 | D-HAZ-02, D-HAZ-06 | Integration distance 600 km; `strict = false` | the full-margin surface exceeds OpenQuake's rupture limit | HAZ (inherited) | `config/hazard.yaml` `families.interface.distance`, `strict`; `hazard/jobs.py` | not measured |
| 11 | (none) | `master_own` surfaces cut at DATA's limit lines and along the 25.5° S parallel | DATA has no line at 25.5° S; the trial cut there | session default (IF_07, IF_13) | `interface/build.py:geometry` | surfaces within 0.2 % of the trial |
| 12 | (none) | The same Antarctic list in every branch and row, from the reference STATS run | a catalogue row should change the margin only | session default (IF_13) | `interface/build.py:sources` | — |
| 13 | (none) | The Antarctic edges read sorted by latitude | as DATA's plane was read | session default (inherited code; IF_13) | `interface/geom.py:antarctic` | surface 114 266 km² against STATS's 116 012 (flag 3) |
| 14 | D-IF-03 | The full margin alone; segments only as the tornado row `master_own` | the record does not support the segments; an exception to D-LT-01 | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado"; "... either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken" | `config/model.yaml` `interface.tree` (no geometry level), `tornado.geometry` | the segment geometry spread −26 to +28 %; `master_own` −27 to +17 % |
| 15 | D-IF-01 | Two rate models, 0.5 / 0.5: seismic, and moment-constrained (construction H) | a physics-informed alternative: the budget and the rupture size constrain the distribution | Pablo, 23 Nov: "the geodetic branch is an alternative, physics-informed branch ... with one rule ..."; "The decision was to keep both, until otherwise" | `config/model.yaml` `tree.rate`; `stats/geodetic.py:construct`; `interface/mfd.py:rule_h` | `geo08` +5 to +7 % |
| 16 | D-IF-02 | Budget χ μ A v: μ 30 GPa, v 6.6 cm/yr, χ 0.8 fixed; A the surface of the edge–50 km footprint | the plate rate and the coupled area | Pablo, 1 Dec: "The coupling can be trimmed then" | `config/stats.yaml` `geodetic`; `config/model.yaml` `tree.chi`, `tornado.chi` | `geo07` / `geo09` −3 to −2 / +2 to +3 % |
| 17 | D-IF-13 | The Gaussian cut at −2σ / +0.5σ; σ 0.286; the cap at the larger of the fitted corner and the area magnitude; rescaled to the budget; rows `h_upper_2s` and `budget_10km` | GEM's lists; the upper end and the shallow coupling have no reference | Pablo, 30 Nov: "I want our treatment to be solid scientifically ... im trusting with you on this one, even if we tornado the differences"; "keep it as a limitation" | `config/interface.yaml` `rule_h`; `interface/mfd.py:rule_h`, `gauss`; `interface/build.py:below` | `h_upper_2s` −3 to −1 %, `budget_10km` −2 to −1 % |
| 18 | D-STA-08 | The (a, b) spread from whole sequences in the tree; the negative binomial and the Poisson covariance as rows | the intervals must carry the clustering | Pablo, 27 Nov: "We tornado this whole stuff"; 30 Nov: "Keep it fixed to whole sequence, and store the figure against the other methods!" | `config/model.yaml` `tornado.uncertainty`; `interface/build.py` (`PRE`) | `nb` −14 / +16 %, `poisson` −8 / +9 % |
| 19 | D-STA-07, D-IF-08 | Rates from the full catalogue; declustered fits as rows | the target is the exceedance from any earthquake | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" | `config/model.yaml` `reference.convention`, `tornado.convention` | `decl_*` −22 to +14 % |
| 20 | D-IF-05 | Strasser / Allen–Hayes 0.5 / 0.5; Thingbaijam a row; Leonard not used | the slip models cannot separate the two; Thingbaijam overstates from Mw 8.1 | Pablo, 3 Dec: "Keep str and ah, and remove thing" | `config/interface.yaml` `msr`; `config/model.yaml` `tree.msr`; `interface/build.py:write` | `msr_strasser` / `msr_allenhayes` +2 to +5 / −5 to −2 %; `msr_thingbaijam` +12 to +16 % |
| 21 | D-IF-10 | Antarctic plane: moment budget only, v 1.82 cm/yr, b of seg1, Mmax 8.5; coupling by the rule (one Mw ≥ 6 since 1964 on the 5 % tail) | no seismic fit is reasonable there; coupling is the one free variable | Pablo, 5 Dec: "I want the coupling for which 1 event Mw>6.0 is within the 95% tail"; "Keep the reasonable geodetic" | `config/interface.yaml` `antarctic`; `interface/build.py:coupling`, `sources`; `config/stats.yaml` `geodetic.antarctic` | 0.072 on `stats-13`; N(≥ 6) 0.076 per yr (flags 2, 3, 7) |
| 22 | D-CLS-14 | The Antarctic plane: PB2002 AN\SA from 46.2° S, dip 15°, 5–50 km | the class and the source on one plane | Pablo, 29 Nov: "yes, 46.2 with 15°."; "dont model inslab, just interface / crustal" | `config/catalog.yaml` (class); `stats/geodetic.py:plane` (surface); `interface/build.py:geometry` | surface × 1.76; under the rule the rate does not move |
| 23 | D-IF-16 | The interface tornado (26 rows) | everything the reports measured, minus the bad fits | Pablo, 6 Dec (removing the rows "under the reason of bad fits") | `config/model.yaml` `interface.tornado` | see the tornado table |
| 24 | D-LT-09 | Catalogue rows: NonLinLoc (`stats-14`) and the ± 20 km band (`stats-15`), the second a bound | the depth errors and the class band | Pablo, 6 Dec: "20km buffer is insanely generous. Only thing it can be improved is either localization or classification method" | `config/interface.yaml` `catalogues`; `config/model.yaml` `tornado.catalogue` | `nll` 0 %; `band20` not measured |
| 25 | (IF_13) | The rows `mags` (the magnitudes of 1575 and 1751 before D-CAT-26) and `hg` (the Hakimhashemi–Grünthal historical table, `stats-16`) | measure that correction and the historical table | Pablo, 3 Dec: "one tornado row is the magnitudes of this modification, with our old table. The other row, is to stick faithfully to HG2012 results in the historical period" (HAZ.md, Report HAZ_02); 6 Dec: "leave th HG for the tornado" | `config/interface.yaml` `catalogues.mags` (`stats-11`), `catalogues.hg` (`stats-16`) | margin N(≥ 8) −1.0 % and −0.5 %; hazard +0.1 to +0.4 % each in `haz-07` |
| 26 | D-IF-12 | One fit floor, Mw 5.0, for every unit; files from Mw 5.0 | one rule | Pablo, 3 Dec: "Im a fan of having a single rule of 5 for all" (HAZ.md) | `config/interface.yaml` `mmin`; `config/stats.yaml` `fit.floor` | — |
| 27 | D-IF-03 (amended) | `master_own`: six master units with own fits on the margin's table, Mmax the larger of largest + 0.2 and the filling magnitude | the best segmented model; for the co-authors (Sergio Ruiz) | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)" | `config/stats.yaml` `interface.master`; `stats/run.py:masters`, `top`; `config/model.yaml` `tornado.geometry` | −27 to +17 % (trial, `haz-07` settings) |

## 3. Tried and not used
Entries of `docs/methods/TRIED_AND_DROPPED.md`:
- #58 Segmenting the interface (seven segments, two units, six master units, every partition).
- #59 One rule for the rate of a segment.
- #60 A moment budget inside segments.
- #61 The coupling of the Antarctic plane at 0.5, and a seismic fit for it.
- #62 Leonard (2014) as the interface scaling relation.
- #63 Thingbaijam et al. (2017) on the interface (a tornado row).
- #64 One interface scaling relation only, Allen–Hayes alone.
- #46 to #50 The moment-constrained constructions A, B and C; a 0.5-wide characteristic box; the GEM hybrid as published; a time-dependent moment deficit; the model on the declustered fit.
- #56 The upper cut of the characteristic Gaussian at + 2σ (a tornado row).
- #57 The fit-uncertainty method as a branch of the tree.
- #106 Declustered rates as a branch of the tree.
- #107 Coupling 0.7 / 0.8 / 0.9 as a branch.
- #111 Re-spreading the pruned interface weights, one third each.
- #110 Rates per latitude band as the reason our interface is above the CSN's.
- #1 The interface top at 10 km.
- #3 Ending the model at 17.1° S.

## 4. Review with Pablo
(empty: filled in the second step)
