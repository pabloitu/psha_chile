# INTERFACE: the interface sources

Method note for the interface sources, in line with the reviewed code and DECISIONS on 13 Dec 2026 (METHODS_03, second pass). **The model is frozen** (DECISIONS, "The model is frozen", Pablo, 13 Dec): every number below is of the frozen runs.
- **Runs behind the numbers:** `runs/interface/if-10` (11 Dec, tag `final-2026-12`), built on the fits `runs/stats/stats-18` (catalogue `cat-34` built, `cat-35` classified; geometry `data-11`). The catalogue rows read `stats-19` (NonLinLoc, `cat-37`), `stats-20` (band ± 20 km, `cat-38`), `stats-21` (band ± 12.5 km, `cat-39`) and `stats-22` (Hakimhashemi–Grünthal table). Hazard sizes are of `haz-18` (25 sites; its interface jobs are those of `haz-14`, its total holds the crust of `cr-25`).
- **Against the runs it replaces** (`if-08` on `stats-13`; Report FINAL_01): the fit of the margin is equal (b, a, N(≥ 5), N(≥ 7)); the intervals and the (a, b) pairs move a little (the pairs are now STATS's own, N(≥ 5) ± 0.4 % at the percentiles); the Antarctic source is −0.8 % (coupling 0.072 → 0.066); the row `hg` holds 8.0 from 1570; `band125` is in and `mags` out. Interface hazard at the 25 sites: −0.80 to +0.18 % (`haz-14` against `haz-08`).
- **The catalogue behind the fits** went through two blind audits after the final run (`orchestration/AUDIT_MATCH.md`, `AUDIT_MW.md`; not read by me, as DECISIONS reports them): no error that changes a fitted rate. The corrections they led to are in `data/raw` but not in the frozen runs; they are listed under "After the freeze".
- **Rules:** D-IF-01 to D-IF-16, D-CLS-08, D-CLS-14, D-DAT-02, the interface parts of D-LT-04, 06, 08, 09 and D-HAZ-02, 03, 06, and the top blocks of `orchestration/DECISIONS.md` (11 and 13 Dec; they win over the entries below them).
- **Settings:** `config/interface.yaml`; the tree and the tornado in `config/model.yaml` (`interface`).
- **Code:** `src/psha9/interface/` (`build`, `mfd`, `geom`, `nrml`, `oqcheck`, `figs`).
- **The fits it reads** are described in `docs/methods/STATS.md`.
- **Why the interface is not segmented:** `docs/methods/INTERFACE_SEGMENTATION.md`, the record of every segmented model tried.
- **Origin of every method.** Each rule of the table in section 2 carries one tag, and each part of section 1 ends with the same tags:
  - *published*: a paper, with key and page, and who read the page ("read" alone means read by this session, 11 Dec);
  - *ours, approved*: our choice, with Pablo's words and date;
  - *ours, not approved*: our choice with no words of Pablo. On 13 Dec Pablo went through these (DECISIONS, "The rules not yet approved"); one is left (rule 12), listed first among the flags.

## 1. Method

### Geometry
The interface is one source, the full margin from 15.5° to 45.55° S (D-IF-03). It is a complex fault on the Slab2 top.
- **Edges.** One node per Slab2 row every 0.25° of latitude, nine edges evenly spaced in depth.
  - The top edge is the western edge of the slab model (D-DAT-02: the Slab2 edge smoothed over five rows), where the slab top lies 6.5–10.8 km deep.
  - The bottom edge is at 50 km, or the deepest slab of the row.
  - Rows whose slab does not reach 20 km are left out. Because of this the surface starts at 45.1° S, not at 45.55° S.
  - The surface is cut at DATA's two end lines: 45.55° S, perpendicular to the trench, and the 15.5° S parallel.
  - On `if-10` the edges lie within 1.4 km of the Slab2 top, and the surface is 532 944 km².
- **Bottom at 60 km.** A tornado row (614 426 km²). The bottom moves ruptures only, never classes or fits (D-CLS-08): the interface class is the band from the western edge down to a slab top of 60 km, whatever the source's bottom.
- **The budget's surface is not the source's surface.** The plate budget uses STATS's surface of the edge–50 km footprint (map area divided by the cosine of the Slab2 dip): 538 743 km², 1.1 % above the source surface (flag 6).
- *Origin.* Top, bottom and the 60 km row: ours, approved (rule 1). The node spacing, the nine edges and the 20 km rule: ours, inherited from psha_chile8, approved on 13 Dec (rule 2).

### Seismic rates
The rates are the tapered maximum-likelihood fit of the margin in `stats-18` (method in `docs/methods/STATS.md`), read as parameters and turned into bin lists here (D-STA-11).
- **Events.** The Nazca interface class of `cat-35` inside the edge–60 km footprint, each at its class weight times its magnitude-error count.
- **Completeness table:** Mw 5.0 from 1990, 5.1 from 1964, 7.0 from 1905, 7.5 from 1830, 8.5 from 1550.
- **The fit** (`stats-18`; equal to `stats-13` in every digit shown, except the intervals):
  - 2 292 events, b 0.957 ± 0.026 (b-positive 0.917);
  - N(≥ 5) 29.27 per year (5–95 % 22.1–38.3), N(≥ 7) 0.356, N(≥ 8) 0.039 (5–95 % 0.028–0.052), N(≥ 9) 0.0037 (one in 270 yr);
  - Mmax 9.7 (Valdivia 1960, Mw 9.5, + 0.2; D-STA-10); corner 9.484 from Mmax and b (kagan_2002_b eq. 12, p. 733; read by REV_STATS, not by me).
- **Checks** (`stats-18`). Inside the table the fit expects 55.8 events of Mw ≥ 7 and 11.2 of Mw ≥ 8. The record holds 57.3 and 14.6, both inside the 5–95 % band with the cluster dispersion.
- **Moment** (`stats-18`, `moment_rates.csv`). The seismic fit releases 0.569 of μ A v, that is 0.711 of the budget at coupling 0.8 (5–95 % 0.50–0.99).
- *Origin.* The fit, its table and Mmax are STATS's (tags in `STATS.md`). Rates from the full catalogue: ours, approved (rule 23).

### The moment-constrained model
The second rate model (D-IF-01, D-IF-13) keeps the catalogue's line and puts the plate budget that the line leaves over into a characteristic earthquake at the top.
- **Budget:** χ μ A v, with μ 30 GPa, convergence 6.6 cm/yr, coupling χ 0.8 (D-IF-02) and A 538 743 km²: 8.53 × 10²⁰ N m per year.
  - 30 GPa is a convention (DECISIONS, 11 Dec). GEM uses 32 GPa (pagani_etal_2021 p. 230, read): + 6.7 % on the budget.
  - 6.6 cm/yr is to be cited to Angermann et al. (1999) and Quiero et al. (2022) (DECISIONS, 11 Dec). Neither is in `refs/`: **not read**. The check of the rate on our trench from Angermann's Euler vector is not done (REVIEW_03 STATS, item 7).
- **How the list is built** (`stats/geodetic.py:construct`, `interface/mfd.py:rule_h`):
  - the catalogue line (rate above 5.0, b, tapered shape) is kept;
  - the centre of the characteristic earthquake (the "cap") is the larger of the fitted corner and the median magnitude of the unit's area, Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1, read). On the margin the area gives 9.29, so the centre is the fitted corner, 9.484;
  - the budget the line does not release goes into a Gaussian on that centre, σ 0.286 (the same table), cut 2σ below and 0.5σ above; its rate is set so that the list's moment equals the budget;
  - the list runs to Mmax, Mw 9.7.
- **What it is, against the published model.** It is GEM's hybrid with the budget conserved (Pablo, 11 Dec: "leave as is, write it in the report").
  - GEM's hybrid (pagani_etal_2021 p. 230, read): a catalogue line and a "double-truncated Gaussian" on the median magnitude of the segment's area, whose moment rate comes from the area, the convergence, the shear modulus and a coupling; the hybrid takes the higher of the two rates in each bin.
  - The same parts here: the catalogue line, the Gaussian from Strasser's area relation with its σ, and the upper end at + 0.5σ (p. 235, read: lists run "from Mw 6.0 to Mchar + 0.5*σ").
  - **Two differences, stated.** (1) Our Gaussian holds only the part of the budget that the catalogue line does not release, so the list's moment equals the budget; GEM's holds the whole budget and is joined to the line bin by bin. (2) Our list runs to Mmax and so includes 1960; GEM's ends at the Gaussian's upper cut.
  - **The lower cut, − 2σ, is not in the paper** (p. 230 gives no cut). DECISIONS (11 Dec) gives it as the default of oq-mbtk's `get_dt_gaussian` (`std_factor=2`), read by the REVIEW_MOMENT session in Pablo's checkout; I have not read that function. It is stated as ours.
  - **The paper's text and its figure disagree on the upper end:** the text says + 0.5σ (p. 235); Fig. 6 (p. 237) shows the Gaussian of GEM's segment 1 from about Mw 8.6 to 9.75, about ± 0.58 around its centre (read off the plot by REVIEW_MOMENT; I have not looked at the figure).
  - GEM's centre is the area magnitude of a segment (9.17 for its southern Chile segment, Table 3, p. 236, as REVIEW_MOMENT reports), never a whole margin. Ours is the fitted corner, which follows from the largest observed event.
- **On `if-10`** (as on `if-08`):
  - the characteristic earthquake comes once per 614 yr;
  - N(≥ 8) 0.0407 (+4 % against the seismic fit) and N(≥ 9) 0.0053 (once per 188 yr).
- **The record** (D-IF-13; `if-10`, `tables/record.csv`): Mw ≥ 7.5 since 1830, 27.6 expected and 32.3 observed; Mw ≥ 8.5 since 1550, 6.8 and 8.3.
- **The spread of the characteristic rate** (`stats-18`, `fits_geodetic.csv`). STATS builds the same list on every one of the 2 000 resamples of the fit (with its cut at ± 2σ). There the characteristic rate runs from 0 (resamples whose line alone fills the budget) to once per 659 yr, around once per 1 178 yr.
- **GEM's hybrid as the paper's text has it, on our margin** (trial, `trials/review2/moment/`, not used): it is the seismic fit cut at Mw 9.4; it releases 0.63 of the budget and ends below 1960. Sizes under "The tornado".
- **Not modelled:** a characteristic earthquake above the cut.
- **The details of the list, decided on 13 Dec** (Pablo: "ocupa la solución más rigurosa y que más se atenga a la referencia"; DECISIONS, "The rules not yet approved"):
  - the Gaussian enters as its density at the bin centres, scaled to sum 1, as oq-mbtk's `get_dt_gaussian` (as DECISIONS reports that function; I have not read it). This is what `if-10` holds (`interface/mfd.py:gauss`);
  - the list end stays as decided on 11 Dec: to Mmax, including 1960;
  - where the line alone would hold the budget, the code lowers the corner and drops the Gaussian. No list of `if-10` reaches that case (the margin's line holds 0.711). At the clean-up it becomes a stop with an error: after the freeze, no number changes.
- *Origin.* The model as built: ours, approved (rule 18). The + 0.5σ: published, differs (rule 20). The − 2σ, the centre on the fitted corner and the rescaling to the budget: ours, approved on 11 Dec (rule 21). σ and the area magnitude: published (strasser_etal_2010 p. 944, read). The budget's numbers: rule 19. The details of the list: ours, decided by Pablo on 13 Dec (rule 14).

### The (a, b) branches
Under the seismic model the rate enters as three (a, b) pairs (D-IF-07).
- **The pairs:** the 5th percentile, the fit and the 95th percentile of N(≥ 8.8) (at most Mmax − 0.3), weights 0.185 / 0.63 / 0.185.
  - The weights are the extended Pearson–Tukey weights (keefer_bodily_1983 p. 598, eq. 15, read): 0.185 at the 5 % and 95 % fractiles and 0.63 at the median of one variable.
  - **Two differences.** Our middle point is the maximum-likelihood fit, not the median. And we do not move one variable but a pair (a, b), along its covariance.
  - 8.8 and 0.3 have no reference.
- **How each pair is set:** it is the (a, b) expected at that percentile under the covariance of (a, b) from 2 000 resamples of whole nearest-neighbour sequences (D-STA-08), so clustering moves both the rate and b. STATS computes the pairs and writes them into the fit table; this stage reads them.
- **On the margin** (`stats-18`, lists of `if-10`):

  | | 5th | fit | 95th |
  |---|---|---|---|
  | b | 0.988 | 0.957 | 0.927 |
  | N(≥ 8.8) | 0.0043 | 0.0062 | 0.0090 |
  | N(≥ 8) | 0.0288 | 0.0391 | 0.0532 |

  The 95th / 5th ratio of N(≥ 8.8) is 2.07.
- **The other two ways of measuring the spread** are tornado rows: a negative binomial on 2-year counts (kagan_2010 eq. 32, p. 1317, read by REV_STATS; rollins_2024 pp. 155, 161–163, not read by me) gives a ratio of 2.10, and the Poisson covariance 1.68.
- *Origin.* The weights: published, differs (rule 3). The use on (a, b): ours, approved by attribution, no quote (rule 3). The spread from whole sequences: ours, approved, no published use found (rule 22).

### Mmax, the shape and the lists
- **Mmax and shape:** Mmax 9.7, the tapered line (kagan_2002 p. 523, eqs 9 and 11; read by REV_STATS, not by me). The line cut at Mmax is the tornado row `cut`.
- **Lists:** they run from Mw 5.0 in 0.1 bins (bin centres) to Mmax. Bin rates are differences of the fitted cumulative function at the bin edges, and the taper's tail above Mmax goes into the last bin (D-STA-11). So a list holds the moment STATS reports, and no source holds a magnitude above the stated Mmax.
- **Pads:** Mmax pad 0.0 and 0.4 are tornado rows.
- *Origin.* The tapered shape: published; its choice for the tree ours, approved (rule 4). Mmax: ours, approved (rule 5). The lists and their end at Mmax: ours, approved (rule 6).

### Rupture scaling and how ruptures are placed
- **One source per surface.** Each surface is one OpenQuake `complexFaultSource`: rake 90°, aspect ratio 1 (2 a tornado row, D-IF-06), the bin list as an incremental MFD, and one magnitude–area relation per file.
  - In the tree: Strasser (`StrasserInterface`; strasser_etal_2010 p. 944, Table 1, read: log A = −3.476 + 0.952 Mw) and Allen–Hayes (`AllenHayesInterfaceBilinear`; allen_hayes_2017 p. 1245, read), 0.5 / 0.5 (D-IF-05). OpenQuake's classes return the relations of the pages (checked at Mw 7, 8, 9); no coefficient is typed in our code.
  - OpenQuake 3.26.2 accepts a scaling level (setMSRAbsolute) only for a single source. So each branch is written once per relation, and the relations are weighted in the sourceModel level of the logic tree.
- **Rupture placement.** OpenQuake places ruptures of the relation's area over the surface. Above the magnitude whose median area fills the source, it uses the whole surface (Q-88).
  - On the margin (`if-10`, `tables/area_check.csv`): Strasser fills at 9.67, above the last bin; Allen–Hayes does not fill it within the list; Thingbaijam fills at 9.50 (18 % of the seismic list's moment above, 23 % of the moment-constrained list's).
  - On the Antarctic plane: Strasser fills at 8.96, above Mmax 8.5.
  - By Strasser's median a Mw 9.5 takes about 370 000 km², about 2 300 km of the margin (arithmetic of REVIEW_MOMENT, not a run). What the bins above Mw 9.5 add to the hazard was to be measured after the final run (DECISIONS, 11 Dec: one job with the lists cut at 9.5). That job was not run before the freeze; see "After the freeze".
- **Strict check off.** The full-margin surface exceeds OpenQuake's rupture limit, so the hazard jobs run with `strict = false` (D-HAZ-06). The integration distance is 600 km (D-HAZ-02).
- **Why these two relations** (D-IF-05). They were tested on 24 slip models of seven Chilean megathrust ruptures, trimmed as Allen and Hayes do (allen_hayes_2017 p. 1241, as HAZ reports it; that page not read by me). Mean misfit: Strasser −0.05 σ, Allen–Hayes +0.13 σ, Thingbaijam −1.15 σ. Thingbaijam overstates every rupture from Mw 8.1 up, and the data cannot separate the other two. Leonard (2014), the CSN's interface relation, is a crustal relation (leonard_2014 p. 2953, read by HAZ, not by me) and is not used.
- *Origin.* The relations: published, read (rule 24). The pair and its weights: ours, approved (rule 24). Aspect ratio 1: ours, approved by attribution (rule 7).

### The Antarctic plane
The Antarctic–South America interface south of the triple junction is always on and is not a tornado factor (D-IF-10).
- **Geometry.** The plane of the Antarctic class (D-CLS-14): the PB2002 AN\SA trench from 46.2° S, dip 15°, 5 to 50 km.
  - STATS builds it with DATA's functions and writes its edges into the STATS run (`antarctic_plane_edges.csv`); the DATA run still holds the old 30° plane.
  - Surface 116 012 km² in STATS; 114 266 km² as this stage reads it (flag 4).
- **Rates: a moment budget, no seismic fit.**
  - Plate rate, trench-normal, from the PB2002 poles of AN and SA (bird_2002 p. 6, Table 1; read by REV_STATS, not by me): **1.97 cm/yr** (`stats-18`, `fits_geodetic.csv`, column `vn_pb2002`; the full rate, `v_pb2002`, is 2.02). `stats-13` and `if-08` held 1.82: the two pole longitudes were typed with the wrong sign, corrected on 11 Dec ("arregla el error de tipeo de los polos antárticos").
  - b of the southernmost segment (0.844 in `stats-18`), Mmax 8.5, corner 8.25 by the Kagan rule.
  - The lists are the two seismic rows that STATS writes for the plane (the tapered line, and the cut line for the row `cut`), each a budget at coupling 0.5. The rates are linear in the coupling.
- **The coupling, Pablo's rule.** The largest coupling at which the list still allows the observed events of Mw ≥ 6 since 1964 on the 5 % tail of a Poisson count (`interface/build.py:coupling`).

  | | the model: `if-10` (1.97 cm/yr) | before: `if-08` (1.82 cm/yr) |
  |---|---|---|
  | N(≥ 6) of the list at coupling 0.5 | 0.569 per year | 0.525 |
  | expected since 1964 at 0.5 | 35.8 | 33.0 |
  | observed in the class since 1964 | 1.03 weighted: 2024-11-08 Mw 6.3 (0.97) and 1972-02-09 Mw 6.0 (0.07), counted as one event | the same |
  | Poisson mean that leaves one event on the 5 % tail | 4.744 | 4.744 |
  | coupling, exact | 0.0663 | 0.0718 |
  | coupling used (three decimals) | **0.066** | **0.072** |
  | P(N ≤ 1) at the coupling used | 0.0510 | 0.0495 |
  | N(≥ 6) of the source | 0.0751 per year | 0.0757 |

  The first column is `if-10`'s own table (`tables/antarctic_coupling.csv`); it equals the dry test of 11 Dec.
- **The rule fixes the rate, not the coupling.** Write the coupling with its plate rate: 0.066 at 1.97 cm/yr (0.072 at 1.82; 0.12 on the old plane of 66 065 km²). The source rate is the same in the three: N(≥ 6) 0.075–0.076 per year.
  - The list of `if-10` has N(≥ 5) 0.524, N(≥ 6) 0.0751, N(≥ 7) 0.0106 and N(≥ 8) 0.00108 per year (one in about 930 yr); its moment is 4.53 × 10¹⁸ N m per year, 0.5 % of the margin's budget.
- **What the rule leaves out.**
  - It is fitted to the record by design, and to one event. The list still expects about 33 events of Mw ≥ 5 since 1964 (0.524 per year over 62.9 yr); the class holds 14 (10.9 weighted). The reading behind it: the smaller events are not taken as complete on that remote plane (the session's reading, not Pablo's words).
  - The window. Three events of Mw ≥ 6 lie just before 1964 (23 May 1960 Mw 6.1, 2 June 1960 Mw 6.6, 19 May 1963 Mw 6.4). On the old plane the rule gave 0.12 from 1964, 0.22 from 1960 (four events), 0.15 / 0.20 / 0.28 from 1976 / 1990 / 2000, and 0.14 on the 2.5 % tail. No tornado row.
  - The plain estimates on the old plane: 0.03 from the one event of Mw ≥ 6, 0.05–0.06 from Mw ≥ 5 and 5.5.
  - A published coupling for this margin: none read.
- **One plane in every file.** The same Antarctic list is in every branch and row; the row `cut` takes its cut form.
- *Origin.* The plane: ours, approved (rule 26). A budget and no fit, and the rule: ours, approved (rule 25). The count taken as one event and the three decimals: ours, approved on 13 Dec ("sí, está bien"; rule 16). The edges read sorted by latitude: ours, approved on 13 Dec with the technical rules ("the Antarctic surface"; rule 13). The same list in every row: ours, not approved; the block of 13 Dec does not name it (rule 12).

### Sources, files and checks
- **Sources in a branch:** the margin (or the six master units of `master_own`) and the Antarctic plane.
  - Bins from Mw 5.0 (D-IF-12); the tornado jobs read them from 5.5 and the final run from 5.0 (D-HAZ-03).
  - Source ids are `<source>_<branch>_<relation>`.
- **Per branch and relation** one NRML file, `nrml/if_<branch>_<relation>.xml`: 27 branches × 3 relations, 81 files in `if-10`. `if-08` had the same count (`mags` is out, `band125` is in); the first pass of this note said 28 and 84, which was wrong.
- **Manifests:**
  - `source_lt_interface.xml`: the tree, a sourceModel level of eight files;
  - `tree.json`: four branches, two relations, the sets and the fixed levels;
  - `tornado.json`: per row, its branches, its scaling weights and the row it is measured against;
  - `branches.json`: every file.
- **Checks of `if-10`** (`tables/moment_check.csv`, `fit_check.csv`, `oqcheck.csv`):
  - the tree's weights add up to 1;
  - each list's moment equals STATS's within 7.6 × 10⁻⁵ (44 checks);
  - the seismic lists give the N(≥ 5, 7, 8) of their STATS row within 0.13 % (20 lists, the master units included);
  - no source id is used twice;
  - an OpenQuake job per geometry reads every file. The rates OpenQuake stores per source agree with the build within 8 × 10⁻⁹ at N(≥ 5) and 1.5 × 10⁻⁶ at N(≥ 8), with the same top magnitude (`oqcheck.py`).
- **Settings of STATS read from the config, not from the STATS run:** σ 0.286, the ± 2σ cut of STATS's own table, the fit floor and the Slab2 dip file come from `config/stats.yaml` as it is when this stage runs. The same in one chain.
- *Origin.* The checks change no source: ours, approved on 13 Dec with the technical rules (rule 15).

### The tree
- **Rate model** (D-IF-01, D-LT-04): seismic 0.5 and moment-constrained 0.5.
  - Under the seismic model, the (a, b) percentiles 0.185 / 0.63 / 0.185.
  - Under the moment-constrained model, coupling 0.8 only.
- **Rupture scaling:** Strasser and Allen–Hayes, 0.5 / 0.5.
- **Four branches**, weights 0.0925 / 0.315 / 0.0925 (seismic, 5th / fit / 95th) and 0.5 (moment-constrained), each in two files.
- **Fixed:**
  - the full margin (D-IF-03);
  - rates from the full catalogue (D-STA-07, D-IF-08) and the margin's own b;
  - the tapered line, pad 0.2, bottom 50 km, aspect ratio 1;
  - coupling 0.8;
  - the (a, b) spread from whole sequences;
  - the Antarctic coupling by the rule.
- **Weighted N(≥ 8) of the Nazca interface** (`if-10`): 0.0403 per year (seismic 0.0391 at the fit, 0.0288 / 0.0532 at the percentiles; moment-constrained 0.0407).
- *Origin.* Ours, approved (rules 8, 17, 18, 19). Pablo, 9 Dec: "Equal weights, exactly".

### The tornado: 29 rows
One at a time against the reference path (D-LT-06): full margin, seismic, full catalogue, own b, tapered, (a, b) at the fit, bottom 50 km, aspect 1, pad 0.2, reference catalogue. A row on the moment-constrained branch is measured against that branch.

Size: PGA at 475 yr in `haz-18`, as the range over the 23 sites from Arica to Puerto Aysén (Punta Arenas and Puerto Williams see only the Antarctic plane, which only `cut`, `ar2` and the scaling rows change). Two numbers per row: the change of the interface hazard, and the change of the total of the three families (the number the 10 % line reads). All 29 rows are measured in one run against one base; the tornado jobs read the lists from Mw 5.5 (D-HAZ-03). Until `haz-07` the sizes of this table were of 13 coastal sites; the inland sites (Calama, Santiago) widen several ranges.

| row | what changes | against | why it is a row | interface, % | total, % |
|---|---|---|---|---|---|
| `master_own` | six master units (limits 19.1, 23.3, 25.5, 29.9, 37° S), each with its own fit | reference | the best segmented model; the alternative for the co-authors (D-IF-03) | −37 to +10 | −23 to +4 |
| `geo08` | moment-constrained, coupling 0.8 | reference | a tree branch, measured alone | +5 to +14 | +1 to +9 |
| `geo07`, `geo09` | coupling 0.7, 0.9 | `geo08` | χ fixed after the tornado (D-IF-02) | −6 to −2, +2 to +6 | −3.5 to −0.2, +0.2 to +3.5 |
| `h_upper_2s` | characteristic Gaussian to its centre + 2σ | `geo08` | the upper cut is the paper's text; its figure shows more | −5 to 0 | −3 to 0 |
| `budget_10km` | budget only on the surface deeper than 10 km (0.918 of it) | `geo08` | the shallowest part may not be coupled (D-IF-13) | −4 to −1 | −2 to 0 |
| `ab_p05`, `ab_p95` | (a, b) at the 5th, 95th percentile | reference | tree branches, measured alone | −18 to −13, +16 to +22 | −13 to −1, +1 to +16 |
| `nb_p05`, `nb_p95` | the same percentiles, spread from a negative binomial on 2-yr counts | reference | how the spread is measured (D-STA-08) | −19 to −14, +18 to +23 | −14 to −1, +1 to +17 |
| `poisson_p05`, `poisson_p95` | the same percentiles, the Poisson covariance of the fit | reference | as above | −13 to −9, +10 to +15 | −9 to 0, +1 to +11 |
| `decl_nn`, `decl_gk`, `decl_gruenthal`, `decl_uhrhammer` | rates from declustered catalogues | reference | no declustered rates in the tree (D-STA-07); their size shown | −16 to −15; +5 to +24; +13 to +38; −20 to −16 | −13 to 0; +1 to +13; +1 to +23; −15 to 0 |
| `cut` | the line cut at Mmax | reference | the tapered line in the tree (D-STA-09) | −0.5 to 0 (Punta Arenas −2.1) | −0.2 to +0.1 |
| `pad00`, `pad04` | Mmax pad 0.0, 0.4 | reference | the pad is a convention (D-STA-10) | −5 to −3, +3 to +4 | −3 to 0, 0 to +3 |
| `z60`, `z60_geo08` | bottom at 60 km, seismic and moment-constrained | reference, `geo08` | the class reaches 60 km; the reference source 50 km (D-CLS-08) | −6 to +15, −2 to +22 | −4 to +3, −1 to +5 |
| `ar2` | aspect ratio 2 | reference | D-IF-06 | −2 to +4 | −0.3 to +2.5 |
| `nll` | catalogue with NonLinLoc depths for Potin (`stats-19`) | reference | the depth errors of the main local catalogue (Pablo, 11 Dec: "Nonlinloc as tornado.") | +0.1 to +0.2 | 0 to +0.1 |
| `band20` | interface band at ± 20 km of the slab top (`stats-20`), a bound | reference | how much the class band could move the rates (D-LT-09) | −3.0 to −1.2 | −1.9 to −0.1 |
| `band125` | interface band at ± 12.5 km of the slab top (`stats-21`), the other bound | reference | the width that scored best in the band trials (Pablo, 11 Dec: "tiene que ir en el tornado") | +0.4 to +1.6 | +0.1 to +0.9 |
| `hg` | historical completeness of Hakimhashemi–Grünthal as the table (`stats-22`): 7.0 from 1904, 7.5 from 1834, 8.0 from 1570, no 8.5 step | reference | the published check of D-STA-03 taken as the table (Pablo, 3 and 6 Dec; 11 Dec: "cambiamos entonces el ser fiel a HG 2012") | −3.8 to −2.5 | −2.7 to −0.1 |
| `msr_strasser`, `msr_allenhayes` | one relation alone | reference | tree branches, measured alone | +2 to +5, −5 to −2 | 0 to +3.5, −3.5 to 0 |
| `msr_thingbaijam` | Thingbaijam (2017) | reference | the relation left out on the slip models (D-IF-05) | +15 to +23 | +1 to +16 |

- **What the catalogue rows change in the fit of the margin** (`stats-19` to `stats-22` against `stats-18`):

  | row | events | b | N(≥ 5) per yr | N(≥ 7) | N(≥ 8) |
  |---|---|---|---|---|---|
  | reference | 2 292 | 0.957 | 29.27 | 0.356 | 0.0391 |
  | `nll` | 2 303 | 0.956 | 29.10 (−0.6 %) | 0.356 | 0.0392 |
  | `band20` | 2 309 | 0.977 | 32.32 (+10.4 %) | 0.360 | 0.0377 (−3.5 %) |
  | `band125` | 2 269 | 0.944 | 27.02 (−7.7 %) | 0.350 | 0.0397 (+1.5 %) |
  | `hg` | 2 297 | 0.965 | 29.22 | 0.343 (−3.8 %) | 0.0370 (−5.5 %) |

  The two bands move the rate of small events one way and the rate of large events the other (b changes), so their hazard size is small.
- **Against the 10 % line** (`haz-18`, `tables/verdicts.csv`; total PGA at 475 yr, largest spread at one site): rate convention 37.9 % (Valdivia), the way the (a, b) spread is measured 31.7 %, the (a, b) percentiles 29.6 %, geometry 22.9 % (Mejillones), rupture scaling 19.4 % (with Thingbaijam), rate model 8.7 % (Concepción), coupling 7.0 %, pad 5.5 %, bottom 3.8 and 5.3 %, upper end 3.1 %, catalogue 2.8 %, `hg` 2.7 %, aspect 2.5 %, budget area 2.3 %, shape 0.2 %. Where the tree and the line disagree is item 5 of "Chosen after a result".
- **Out since 11 Dec: the row `mags`** (1575 and 1751 at their magnitudes before D-CAT-26). It read `stats-11`, the whole base of before 6 Dec, not only the two magnitudes, and the final chain cannot rebuild it (REVIEW_MODEL; Pablo: "Yes, drop it"). Its size stays citable with that note: −0.5 to 0.0 % of the total in `haz-08`.
- **The year of the `hg` row.** 1730 was the method's year for Mw ≥ 8.1 on our events; for Mw ≥ 8.0 it gives 1570 (`stats-18`, `historical_checks.csv`: 1570.1; REV_STATS). The row holds 1570. With 1730 it was −0.0 to −0.25 % of the total (`stats-16`, `haz-12`).
- **Not rows, citable from the trial of 11 Dec** (`trials/review2/moment/`, five sites, PGA 475 yr, against the moment-constrained branch): GEM's hybrid as its text has it −8.7 to −10.1 % (−4.7 to −5.3 % on the interface tree); with the whole Gaussian +3.0 to +3.5 %; our list with the Gaussian on 9.29 +2.5 to +3.8 % (+1.3 to +2.2 % on the tree).
- **Not rows:** the seven segments, their moment-constrained version, the master units with the margin's law, and b shared or the margin's b inside the segments. They left on 6 Dec; their `haz-07` sizes stay citable (D-IF-16; TRIED_AND_DROPPED #58–60). The two b rows left as a consequence of the segments leaving, not for a bad fit of their own (flag 9).
- **Hakimhashemi–Grünthal sets no step of the tree:** it is a check of D-STA-03 (it agrees at 7.0, 1904 against 1905, and at 7.5, 1834 against 1830). Only the row `hg` takes it as the table.
- *Origin.* The rows: ours, approved (rules 27, 28, 29).

### `master_own`: the segmented alternative
The margin is cut at the five limits that the published classification holds as persistent barriers and that the frozen footprints have (Reports IF_07, IF_08): 19.1, 23.3, 25.5 (Taltal), 29.9 and 37° S.
- **The fits** come from `stats-18` (units `master1`–`master6`): each unit with its own fit on the margin's completeness table.
- **Mmax** is the larger of the largest event + 0.2 and the magnitude whose median rupture fills the unit.
- **Surfaces** are cut from the margin's edges at DATA's limit lines and along the 25.5° S parallel.

Numbers of `stats-18` and `if-10` (equal to `stats-13` and `if-08` in every digit shown):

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
- In the hazard (`haz-18`, PGA at 475 yr): −37 % (Calama) to +10 % (Valparaíso) of the interface, −23 % (Mejillones) to +4 % (Valparaíso) of the total.
- *Origin.* Ours, approved (rule 31); the cut along the parallel ours, approved on 13 Dec with the technical rules ("master-unit details"; rule 11).

### Chosen after a result
A record, not a defence: where a value, rule or criterion was set or kept after a result had been seen (REVIEW_AUDIT, `docs/review/AUDIT_after_result.csv`; REVIEW_02 of this stage). Each line: what was seen, then what was chosen.

1. **The full margin alone** (5 Dec). Opened by a hazard value: the grid's 1.69 g at 30.6° S (2 Dec, "insanely high"), and on 5 Dec "esta limitación me está dando un hazard obsceno". Decided on the record, not on the hazard; how the record was read changed on the way:
   - the seven segments were inside the 5–95 % band on every check then in use. They fail on five likelihood scores written in the audit of 5 Dec (rank 62 of 64);
   - the band check was set aside for the scores once both segmentations passed it;
   - the scale that sorts the models into "holds" and "fails" was written after the results, and "what raises the hazard" is part of its worst grade;
   - the scores fitted before 1990 are the first evidence in one report (IF_08) and are set aside in the next ("a period rich in large events");
   - the best-scoring model of all, two units (+4.5 against +3.5 for the full margin), was set aside on another ground ("pretty silly");
   - the full margin is judged on its summed record. The per-unit check that failed the master segments was not applied to it: south of 39.5° S it expects 10.5 hypocentres of Mw ≥ 7 against 1.75 observed, and on 37–29.9° S 6.1 events of Mw ≥ 7.5 against 10.7 observed. Stated as a limitation: the margin spreads its rate evenly along strike.
   - Against tuning: dropping the segments raised Antofagasta by 9 % and Valdivia by 5 %.
2. **Thingbaijam out of the tree** (3 Dec). Seen: the comparison with the CSN's interface, and the slip-model test. By the rule set before the test (a miss of more than 1σ on average) it was at the edge on the first eight models (−0.8 to −1.0σ); −1.15σ on the 24. On the plain kept area all three relations come out negative (−0.42, −0.36, −1.90σ), and the trimming used is that of one of the relations under test. Chosen: Strasser and Allen–Hayes; "If we remove strasser too?" (−0.7 to −3.8 % more) was not followed.
3. **No declustered rates in the tree** (1 Dec). Seen: the tornado of `haz-02` (the level spread 29.1 % on the interface). Chosen: "It is settled no declustering for rates, yes for spatial field". Effect: interface +4.1 % at Santiago. Kept on 3–4 Dec after the CSN's declustering was measured at −16 % on our interface.
4. **Coupling 0.8 fixed** (1 Dec). Seen: 0.7 / 0.9 move the total by −2.4 to +2.4 %. Chosen: one value ("The coupling can be trimmed then").
5. **The 10 % line was left in both directions** after the spreads were seen: the way the spread of (a, b) is measured was fixed at 27.1 % (with the measure changed), the rate model kept as a branch at 6.0 %, the segment geometry taken out at −26 to +28 %.
6. **The Gaussian in place of a box** (23 Nov). Seen: a 0.5-wide box failed the record (18.1 expected against 7.9 observed at Mw ≥ 8.5, P 0.007); the Gaussian gave 11.9 (P 0.16). In the same step the magnitude that fills a unit went from Strasser's relation inverted to the direct one (0.2–0.4 lower), with no words of Pablo.
7. **The upper cut at + 0.5σ** (30 Nov). Seen: the lists reached Mw 10.0. The cut raised the rates (hazard +1 to +3 %) and made the seven segments fail the record; it was kept.
8. **The centre of the Gaussian stays on the fitted corner, 9.48** (11 Dec). Seen: with the centre on Strasser's area magnitude, 9.29, the record check is closest (8.2 against 8.3 observed at Mw ≥ 8.5) and the interface tree rises by 1.3–2.2 %. Chosen: "leave as is"; 9.29 is not GEM's value for a whole margin.
9. **The moment-constrained list on the full catalogue**, not on the declustered fit (a session default of STATS, 23 Nov). Seen: on the declustered fit the corner grows (to 10.7 on one segment) and one segment "cannot be reached".
10. **The Antarctic coupling** is set from the record, by design: 0.5 → 0.12 → 0.072 → 0.066, the rates lower by a factor of 4.2 against 0.5. The session had recommended 0.05, from the Mw ≥ 5 events; Pablo set his rule and took the value from a table in which the window changed it from 0.12 to 0.28. On 11 Dec a fixed 0.1 was decided and withdrawn the same day: "vuelva al valor original de la Antártica para que no es que estemos cocinando datos, simplemente lo discutimos".
11. **The `hg` row** moved from 8.0 from 1730 to 1570 (11 Dec) after the review showed that 1730 was the method's year for Mw ≥ 8.1.
12. **Smaller:** the check "kept files byte-identical to `if-05`" was redefined to ignore the relation suffix of the source ids when the ids changed (IF_02).

### After the freeze
The model is `final-2026-12` + `cr-25` (DECISIONS, "The model is frozen", 13 Dec). Nothing is rebuilt until the end; one rerun after the co-authors, only if the list justifies it. What is known and not in `if-10`, with its size for the interface:

| item | state | size for the interface |
|---|---|---|
| Copiapó 1859 at Mw 7.5 ± 0.5 after Lomnitz (Pablo: "Yes, 7.5 ± 0.5"); the other audit corrections (1986 and 2025-07-04 merged, 2025-05-02 uncrossed) | in `data/raw`, not in the runs (DECISIONS post-freeze list) | about +0.8 % of the interface rate at Mw ≥ 7; the rest changes no fitted rate (as DECISIONS gives it; not measured by me) |
| NEIC mb under the old agency codes (USCGS, NEIS, 1964–72) not converted | post-freeze list | 6 events at Mw ≥ 5: +0.13 % of the interface rate (as DECISIONS gives it) |
| The two matching cases of AUDIT_MW (cl20140401235758 and Potin 75761; cl19600522191045, a PAS copy of Valdivia) | post-freeze list | no counted effect |
| Effective convergence (partitioning, permanent shortening): the budget's 6.6 cm/yr would fall | secondary trial of REV_STATS, post-freeze list | partitioning about 2 % of the budget; estimated 1–2 % of the total at Huasco. Only the moment-constrained branch reads the budget |
| The corner-lowering case of the moment-constrained list replaced by a stop with an error (rule 14, Pablo 13 Dec) | at the clean-up | none: no list reaches it |
| What the bins above Mw 9.5 add (a rupture of about 2 300 km by Strasser): one job with the lists cut at 9.5 (DECISIONS, 11 Dec) | not run; not on the post-freeze list | not measured |

**Stated in the paper, no change** (DECISIONS, same block; the one catalogue item that could touch the interface fits):
- 13 events exist only in Potin's catalogue and have no Mw, so they enter no fit. Two of them are a "W" 7.5 and a 6.6 minutes after the 2014 Iquique mainshock, listed by no other catalogue; the reading in DECISIONS is that they are aftershocks measured inside the mainshock's coda. Left out by the rule. Their class is not something this stage checked; the details are CATALOGUE's (`docs/methods/CATALOGUE.md`).

## 2. Rules

### Flags
**Ours, not approved** (no words of Pablo)
1. **The same Antarctic list in every row** (rule 12): a catalogue row changes the margin only; the Antarctic source is read from the reference STATS run. The block of 13 Dec approves the other rules of this group but does not name this one. No effect on a rate of the tree.

**Approved on 13 Dec** (DECISIONS, "The rules not yet approved"; they were flags of the first pass)
2. **The technical rules, no effect on rates** ("sí, está bien"): the discretisation of the surface (rule 2: a node every 0.25°, nine edges, rows not reaching 20 km left out; the surface starts at 45.1° S and is 1.1 % smaller than the budget's); the organisation of the tree and tornado files (rule 9); the cut of `master_own` along the 25.5° S parallel (rule 11, "master-unit details"); the Antarctic surface (rule 13); the checks (rule 15).
3. **Two details of the Antarctic rule** (rule 16; "sí, está bien"): the weighted count 1.03 is taken as one event (as two, the coupling would be about a third higher); the coupling is rounded to three decimals (at 1.97 cm/yr the rounding goes down, P 0.051; N(≥ 6) −0.8 %). **The details of the moment-constrained list** (rule 14; "ocupa la solución más rigurosa y que más se atenga a la referencia"): see the method section.
4. **The Antarctic plane folds** (rule 13). STATS's surface (116 012 km²) counts the folds of the plane's deeper edges at 48.2–49.7° S. This stage reads each edge sorted by latitude, which takes the folds out: 114 266 km². Under the rule this moves only the stated coupling, not the rate.

**Note, code and DECISIONS disagree**
6. **Two surfaces for the margin.** The source surface is 532 944 km² (`interface/geom.py`, Slab2 rows); the budget's surface is STATS's 538 743 km² (footprint map area / cos dip), 1.1 % larger.
7. **Closed by the final run.** The first pass gave the numbers of `if-08` and marked what the reviewed code changed (1.97 cm/yr and coupling 0.066, `band125`, `hg` at 1570, no `mags`). `if-10` holds all of it.
8. **DECISIONS behind its own top blocks** (the top blocks win):
   - the first block ("The model as decided", 6 Dec) now gives the coupling with its rate and `band125` in place of `mags`, but still names `if-08` and the tornado table of `haz-12` as the model's; the freeze block names `if-10` and `haz-18`;
   - D-IF-12 names `if-08` on `stats-13`;
   - D-IF-10 reads 1.80 cm/yr and 0.072 (`stats-18`: 1.97 and 0.066);
   - D-IF-04 says the sources start at Mw 5.5; the files hold bins from Mw 5.0 (D-IF-12, D-HAZ-03);
   - D-IF-13 cites pagani_etal_2021 "Interface sources" for the + 0.5σ without a page (p. 235) and does not say that the paper's Fig. 6 disagrees with its text;
   - D-IF-07 gives the spread on a segment that no source uses ("28, 6.1 and 4.0 times apart"); the margin's is 2.07 / 2.10 / 1.68 (`stats-18`);
   - D-IF-13 gives the record check on `if-04` (27.4 / 31.8; 6.8 / 7.7); on `if-10` it is 27.6 / 32.3 and 6.8 / 8.3;
   - D-STA-17 gives the margin as 0.56 of μ A v and 0.70 of the budget (`stats-11`); `stats-18` gives 0.569 and 0.711.
   - D-IF-01 (read on 13 Dec) still says the Gaussian is "cut at ± 2σ (as the GEM hybrid, pagani_etal_2021 p. 230 ...)" and points to `stats-11/fits_geodetic.csv`. The upper cut is + 0.5σ (D-IF-13), p. 230 gives no cut, and the table is `stats-18`'s.
9. **D-IF-16 puts the rows "b shared" and "b of the margin" under Pablo's "bad fits" sentence**, which names three other rows. They left because the segments left (session default).
10. **The Antarctic b comes from a unit no source uses.** D-IF-10 takes the b of the southernmost of the seven segments, 0.844 in `stats-18` (the southern master unit has 0.864, the margin 0.957).
11. **Two things the decisions name and no run holds.** The job with the lists cut at Mw 9.5 (DECISIONS, 11 Dec: "measured after the final run") was not run and is not on the post-freeze list. The 6.6 cm/yr is still cited to two papers not in `refs/`.

**Citations: who read what**
- Read by this session, 11 Dec, at the page: strasser_etal_2010 pp. 944–945; pagani_etal_2021 pp. 230, 235; keefer_bodily_1983 pp. 596, 598; allen_hayes_2017 p. 1245; hanks_1979 p. 2348.
- Read by another session, not by me: pagani_etal_2021 pp. 236–237 and oq-mbtk (REVIEW_MOMENT); bird_2002 p. 6, kagan_2002 p. 523, kagan_2002_b p. 733, kagan_2010 p. 1317, hakimhashemi_2012 p. 2539 (REV_STATS); leonard_2014 p. 2953 and allen_hayes_2017 p. 1241 (HAZ).
- Not read by anyone, as far as the files say: Angermann et al. (1999) and Quiero et al. (2022) for 6.6 cm/yr (no PDF); rollins_2024 at the pages cited (I did not check); ucerf2_2007 (D-IF-13); herrera_2024 beyond its abstract (it supports the segmentation record, not a rule here).

### Table
Rows in review order, as in the first pass: first the rules that had no words of Pablo and the published parts (1–16), then his (17–31). "Origin" holds the tag; "whose call" the words. Effects are of the frozen runs: `if-10`, `stats-18`, and `haz-18` (PGA at 475 yr, the change of the interface hazard over the 23 sites from Arica to Puerto Aysén; "of the total" where said).

| # | id | rule | why | origin | whose call | implemented in | effect |
|---|---|---|---|---|---|---|---|
| 1 | D-DAT-02, D-CLS-08 | Top of the source at the western edge of the slab model; bottom 50 km; the 60 km bottom a tornado row; classes and fits never move with the bottom | the interface band is fixed from the edge to 60 km | ours, approved | Pablo: "scrap the 0/10 z0 branch" (archive DATA_1.md, as REVIEW_AUDIT quotes it; the decision is dated 19 Nov); the edge, 23 Nov: "Ok, keep" | `config/interface.yaml` `geometry`; `interface/geom.py:edges`, `cut`; `config/model.yaml` `tornado.bottom` | `z60` −6 to +15 % |
| 2 | (none) | Edges: one node per Slab2 row every 0.25°, nine edges evenly spaced in depth, rows not reaching 20 km left out, limit lines extended 1° | ported from psha_chile8 | ours, approved (13 Dec, technical rules) | inherited (psha_chile8 `if_geom`; IF_01 default); Pablo, 13 Dec, on the technical rules ("interface discretisation"): "sí, está bien" | `config/interface.yaml` `geometry`; `interface/geom.py:edges` | edges within 1.4 km of the Slab2 top; surface 1.1 % below the budget's |
| 3 | D-IF-07 | (a, b) branches: 5th / fit / 95th of N(≥ 8.8, at most Mmax − 0.3), 0.185 / 0.63 / 0.185, each the expected (a, b) at that percentile | three points carry the rate uncertainty | published, differs: keefer_bodily_1983 p. 598 eq. 15 (read); the use on (a, b) ours | attributed in psha_chile8 DECISIONS ("(6 Oct) ... (Pablo, 15 Nov)"), no quote; 8.8 and 0.3 without a reference | `config/stats.yaml` `fit.ab`; `stats/run.py:pairs`; `interface/mfd.py:fit` | `ab_p05` / `ab_p95` −18 to −13 / +16 to +22 % |
| 4 | D-IF-04, D-STA-09 | The tapered line in the tree; the line cut at Mmax a tornado row | the line is never open | published: kagan_2002 p. 523 eqs 9, 11 (read by REV_STATS); the choice ours | Pablo, 24 Nov, in a batch: "As recommended" | `config/model.yaml` `reference.shape`, `tornado.shape` | `cut` −0.5 to 0 % |
| 5 | D-STA-10 | Mmax = largest weight-1 event + 0.2; pads 0.0 / 0.4 tornado rows | one rule for every unit | ours, approved | attributed ("Pablo, 15 Nov"); 24 Nov, in a batch: "Rest items, as recommended" | `stats/run.py:top`; `config/model.yaml` `tornado.pad` | `pad00` / `pad04` −5 to −3 / +3 to +4 % |
| 6 | D-STA-11 | Bin lists from the fitted cumulative function at the bin edges, from Mw 5.0 to Mmax, the tail in the last bin | a list holds the moment STATS reports; no magnitude above Mmax | ours, approved | 24 Nov, in a batch: "Rest items, as recommended"; the end at Mmax: DECISIONS, 11 Dec ("In-slab list ends at Mmax, as the interface") | `interface/mfd.py:bins`; `stats/geodetic.py:mlist` | lists within 0.13 % of STATS's N; moment within 7.6 × 10⁻⁵ |
| 7 | D-IF-06 | Aspect ratio 1; 2 a tornado row | OpenQuake default shape | ours, approved | attributed ("Pablo, 18 Nov"), no quote | `config/model.yaml` `reference.aspect`, `tornado.aspect` | `ar2` −2 to +4 % |
| 8 | D-LT-04 | Equal weights inside a set, except the (a, b) percentiles | no reason to favour one option | ours, approved | Pablo, 9 Dec: "Equal weights, exactly" | `interface/build.py:tree` | — |
| 9 | D-LT-06 | Tree and tornado are two selections of `config/model.yaml`; a row on a non-reference branch is measured against that branch | one source of truth | ours, approved (13 Dec, technical rules; organisation, no rate) | orchestrator; Pablo, 13 Dec ("file organisation"): "sí, está bien" | `interface/build.py:tornado`, `write` (`tree.json`, `tornado.json`) | — |
| 10 | D-HAZ-02, D-HAZ-06 | Integration distance 600 km; `strict = false` | the full-margin surface exceeds OpenQuake's rupture limit | HAZ's rule: tagged in `HAZARD.md` | HAZ | `config/hazard.yaml` `families.interface.distance`, `strict`; `hazard/jobs.py` | not measured |
| 11 | (none) | `master_own` surfaces cut at DATA's limit lines and along the 25.5° S parallel | DATA has no line at 25.5° S; the trial cut there | ours, approved (13 Dec, technical rules; the limit itself is Pablo's: "we could put Tal is only 50 kilometers at 25.5", 5 Dec) | session default (IF_07, IF_13); Pablo, 13 Dec ("master-unit details"): "sí, está bien" | `interface/build.py:geometry` | surfaces within 0.2 % of the trial |
| 12 | (none) | The same Antarctic list in every branch and row, from the reference STATS run | a catalogue row should change the margin only | ours, not approved (not named in the block of 13 Dec) | session default (IF_13) | `interface/build.py:sources` | — |
| 13 | (none) | The Antarctic edges read sorted by latitude | as DATA's plane was read | ours, approved (13 Dec, technical rules) | session default (inherited code; IF_13); Pablo, 13 Dec ("the Antarctic surface"): "sí, está bien" | `interface/geom.py:antarctic` | surface 114 266 km² against STATS's 116 012 (flag 4) |
| 14 | (none) | Moment-constrained list: the Gaussian as its density at the bin centres, scaled to sum 1; the list to Mmax (the larger of Mmax and the Gaussian's last bin in the row `h_upper_2s`); the corner lowered where the line alone holds the budget (to become a stop with an error at the clean-up) | the list must hold the budget exactly; as oq-mbtk's `get_dt_gaussian` (DECISIONS; that function not read by me) | ours, decided by Pablo (13 Dec) | Pablo, 13 Dec: "ocupa la solución más rigurosa y que más se atenga a la referencia" (before: session defaults, STATS_06, IF_02) | `interface/mfd.py:rule_h`, `gauss` | none on `if-10`: the Gaussian is already built so, and no list reaches the corner case |
| 15 | (none) | Checks: list moment against STATS and the budget, list N against the fit, the filling magnitude, the record, the OpenQuake read-back | a wrong list would be silent | ours, approved (13 Dec, technical rules; no effect on a source) | session; Pablo, 13 Dec ("checks"): "sí, está bien" | `interface/build.py:checks`, `closure`, `record_check`; `oqcheck.py` | — |
| 16 | (D-IF-10) | Antarctic rule: the weighted count rounded to an event; the coupling to three decimals | the rule names "1 event" | ours, approved (13 Dec) | session defaults (IF_13); Pablo, 13 Dec: "sí, está bien" | `interface/build.py:coupling`; `config/interface.yaml` `antarctic.digits` | N(≥ 6) −0.8 % by the rounding at 1.97 cm/yr |
| 17 | D-IF-03 | The full margin alone; segments only as the tornado row `master_own` | the record does not support the segments; an exception to D-LT-01 | ours, approved; chosen after a result (1) | Pablo, 5 Dec: "Yes, margin full alone. Leave segments in the tornado"; "... either the process is not stationary or our observation time-span is limited. In any case, barriers have been broken"; 9 Dec: "We are all almost onboard of no segmentation." | `config/model.yaml` `interface.tree` (no geometry level), `tornado.geometry` | `master_own` −37 to +10 % (−23 to +4 % of the total); the seven segments spread −26 to +28 % (`haz-07`) |
| 18 | D-IF-01 | Two rate models, 0.5 / 0.5: seismic, and moment-constrained as built (GEM's hybrid with the budget conserved) | a physics-informed alternative: the budget and the rupture size constrain the distribution | ours, approved; after pagani_etal_2021 p. 230 (read), with two stated differences | Pablo, 23 Nov: "the geodetic branch is an alternative, physics-informed branch ... with one rule ..."; "The decision was to keep both, until otherwise"; 11 Dec: "leave as is, write it in the report" | `config/model.yaml` `tree.rate`; `stats/geodetic.py:construct`; `interface/mfd.py:rule_h` | `geo08` +5 to +14 % (+1 to +9 % of the total) |
| 19 | D-IF-02 | Budget χ μ A v: μ 30 GPa, v 6.6 cm/yr, χ 0.8 fixed; A the surface of the edge–50 km footprint (map area / cos dip) | the plate rate and the coupled area | ours, approved (χ); μ a convention, v cited to papers not read | Pablo, 1 Dec: "The coupling can be trimmed then"; μ and v: DECISIONS, 11 Dec, no quote | `config/stats.yaml` `geodetic`; `config/model.yaml` `tree.chi`, `tornado.chi` | `geo07` / `geo09` −6 to −2 / +2 to +6 % |
| 20 | D-IF-13 | The Gaussian cut 0.5σ above its centre | GEM's lists | published, differs: pagani_etal_2021 p. 235 (read); there the centre is a segment's area magnitude and the paper's Fig. 6 shows a wider Gaussian | Pablo, 30 Nov: "I want our treatment to be solid scientifically ... im trusting with you on this one, even if we tornado the differences" | `config/interface.yaml` `rule_h.upper`; `interface/mfd.py:rule_h` | `h_upper_2s` −5 to 0 % |
| 21 | D-IF-13 | The Gaussian cut 2σ below its centre; σ 0.286; the centre the larger of the fitted corner and the area magnitude; its rate rescaled to the budget; the row `budget_10km` | the list must hold the budget; the shallow coupling has no reference | ours, approved; σ and the area magnitude published (strasser_etal_2010 p. 944, read) | Pablo, 11 Dec: "leave as is, write it in the report"; 30 Nov: "keep it as a limitation" (the budget in segment-sized ruptures) | `config/interface.yaml` `rule_h.lower`; `config/stats.yaml` `geodetic.mw_area`; `interface/mfd.py:rule_h`, `gauss`; `interface/build.py:below` | centre on 9.29: +1.3 to +2.2 % on the tree (trial of 11 Dec); `budget_10km` −4 to −1 % |
| 22 | D-STA-08 | The (a, b) spread from whole sequences in the tree; the negative binomial and the Poisson covariance as rows | the intervals must carry the clustering | ours, approved; no published use found | Pablo, 27 Nov: "We tornado this whole stuff"; 30 Nov: "Keep it fixed to whole sequence, and store the figure against the other methods!" | `config/model.yaml` `tornado.uncertainty`; `interface/build.py` (`PRE`) | `nb` −19 to −14 / +18 to +23 %, `poisson` −13 to −9 / +10 to +15 % |
| 23 | D-STA-07, D-IF-08 | Rates from the full catalogue; declustered fits as rows | the target is the exceedance from any earthquake | ours, approved; chosen after a result (3) | Pablo, 1 Dec: "It is settled no declustering for rates, yes for spatial field" | `config/model.yaml` `reference.convention`, `tornado.convention` | `decl_*` −20 to +38 % |
| 24 | D-IF-05 | Strasser / Allen–Hayes 0.5 / 0.5; Thingbaijam a row; Leonard not used | the slip models cannot separate the two; Thingbaijam overstates from Mw 8.1 | published: strasser_etal_2010 p. 944, allen_hayes_2017 p. 1245 (read); the pair ours, approved; chosen after a result (2) | Pablo, 3 Dec: "Keep str and ah, and remove thing"; 11 Dec, on Thingbaijam staying a plain row: "nono, dont worry" | `config/interface.yaml` `msr`; `config/model.yaml` `tree.msr`; `interface/build.py:write` | `msr_strasser` / `msr_allenhayes` +2 to +5 / −5 to −2 %; `msr_thingbaijam` +15 to +23 % |
| 25 | D-IF-10 | Antarctic plane: a moment budget only, b of the southernmost segment, Mmax 8.5; coupling by the rule (one Mw ≥ 6 since 1964 on the 5 % tail) | no seismic fit is reasonable there; coupling is the one free variable | ours, approved; set from the record by design (10) | Pablo, 5 Dec: "I want the coupling for which 1 event Mw>6.0 is within the 95% tail"; "Keep the reasonable geodetic"; 11 Dec: "vuelva al valor original de la Antártica ..." | `config/interface.yaml` `antarctic`; `interface/build.py:coupling`, `sources`; `config/stats.yaml` `geodetic.antarctic` | 0.066 at 1.97 cm/yr in `if-10` (0.072 at 1.82 in `if-08`); N(≥ 6) 0.075 per yr |
| 26 | D-CLS-14 | The Antarctic plane: PB2002 AN\SA from 46.2° S, dip 15°, 5–50 km | the class and the source on one plane | ours, approved | Pablo, 29 Nov: "yes, 46.2 with 15°."; "dont model inslab, just interface / crustal" | `config/catalog.yaml` (class); `stats/geodetic.py:plane` (surface); `interface/build.py:geometry` | surface × 1.76; under the rule the rate does not move |
| 27 | D-IF-16 | The interface tornado: 29 rows | everything the reports measured, minus the bad fits | ours, approved | Pablo, 6 Dec (removing three rows "under the reason of bad fits"); 11 Dec, on `mags`: "Yes, drop it" | `config/model.yaml` `interface.tornado` | see the tornado table |
| 28 | D-LT-09 | Catalogue rows: NonLinLoc, the ± 20 km band and the ± 12.5 km band (bounds) | the depth errors and the class band | ours, approved | Pablo, 6 Dec: "20km buffer is insanely generous. Only thing it can be improved is either localization or classification method"; 11 Dec: "Nonlinloc as tornado."; "tiene que ir en el tornado" | `config/interface.yaml` `catalogues`; `config/model.yaml` `tornado.catalogue` | `nll` +0.1 to +0.2 %; `band20` −3.0 to −1.2 %; `band125` +0.4 to +1.6 % |
| 29 | D-IF-16 | The row `hg`: the Hakimhashemi–Grünthal historical table, 8.0 from 1570 | the published check of the historical steps taken as the table | ours, approved; the method published (hakimhashemi_2012, read by REV_STATS; our bands differ from the paper's, see `STATS.md`) | Pablo, 3 Dec: "The other row, is to stick faithfully to HG2012 results in the historical period"; 6 Dec: "leave th HG for the tornado"; 11 Dec: "cambiamos entonces el ser fiel a HG 2012" | `config/interface.yaml` `catalogues.hg`; `config/stats_hg.yaml` | −3.8 to −2.5 % (−2.7 to −0.1 % of the total); with 1730 it was −0.0 to −0.25 % of the total (`haz-12`) |
| 30 | D-IF-12 | One fit floor, Mw 5.0, for every unit; files from Mw 5.0 | one rule | ours, approved | Pablo, 3 Dec: "Im a fan of having a single rule of 5 for all" (HAZ.md) | `config/interface.yaml` `mmin`; `config/stats.yaml` `fit.floor` | — |
| 31 | D-IF-03 (amended) | `master_own`: six master units with own fits on the margin's table, Mmax the larger of largest + 0.2 and the filling magnitude | the best segmented model; for the co-authors (Sergio Ruiz) | ours, approved | Pablo, 5 Dec: "fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)" | `config/stats.yaml` `interface.master`; `stats/run.py:masters`, `top`; `config/model.yaml` `tornado.geometry` | −37 to +10 % (−23 to +4 % of the total) |

Count by origin: published (with or without stated differences) 4 (rules 3, 4, 20, 24); ours, approved 25 (the 18 of the first pass, and rules 2, 9, 11, 13, 14, 15, 16 by the block of 13 Dec); ours, not approved 1 (rule 12); tagged in another note 1 (rule 10).

## 3. Tried and not used
Entries of `docs/methods/TRIED_AND_DROPPED.md`:
- #58 Segmenting the interface (seven segments, two units, six master units, every partition).
- #59 One rule for the rate of a segment; #115 (added 12 Dec) three more such rules: GEM's join on the segments, sharing by seismicity, partial pooling.
- #114 Nine segments with limits at Iquique and Baranquilla (added by REV_CAT, 12 Dec).
- #60 A moment budget inside segments.
- #61 The coupling of the Antarctic plane at 0.5, and a seismic fit for it.
- #62 Leonard (2014) as the interface scaling relation.
- #63 Thingbaijam et al. (2017) on the interface (a tornado row).
- #64 One interface scaling relation only, Allen–Hayes alone.
- #46 to #50 The moment-constrained constructions A, B and C (out of the code since 11 Dec); a 0.5-wide characteristic box; the GEM hybrid as published (repeated on 11 Dec on the present base, `trials/review2/moment/`); a time-dependent moment deficit; the model on the declustered fit.
- #56 The upper cut of the characteristic Gaussian at + 2σ (a tornado row).
- #57 The fit-uncertainty method as a branch of the tree.
- #106 Declustered rates as a branch of the tree.
- #107 Coupling 0.7 / 0.8 / 0.9 as a branch.
- #111 Re-spreading the pruned interface weights, one third each.
- #110 Rates per latitude band as the reason our interface is above the CSN's.
- #1 The interface top at 10 km.
- #3 Ending the model at 17.1° S.
- Not an entry: the Antarctic coupling fixed at 0.1 (decided and withdrawn on 11 Dec; DECISIONS, block after the code review).

## 4. Review with Pablo
(empty: filled in the second step)
