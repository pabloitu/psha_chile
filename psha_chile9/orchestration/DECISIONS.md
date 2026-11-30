# DECISIONS: the rules of the psha_chile9 model

Current rules only: what the model does, with the reason in one clause. The way each rule was reached (trials, numbers, Pablo's words, dates) is in `orchestration/archive/DECISIONS_full_2026-11-23.md` and the session archives; replaced rules are in `DECISIONS_history.md`; the run record is `WORKLOG.md`. Open points are in `QUESTIONS.md`, never here. Written by the orchestrator only.

## Orchestration
- D-ORC-01 Work organisation: `claude/DESIGN_psha_chile9_orchestration.md` (project doc), rules for sessions in `CLAUDE.md`.
- D-ORC-02 Pablo commits; sessions never change the repository with git. Work is on the branch `psha9`; `main` gets one merge when the paper's model is published.
- D-ORC-04 psha_chile8 and older folders are read-only.
- D-ORC-05 The base is final and closed (27 Nov): geometry `data-09`; catalogue `cat-22` (build) / `cat-23` (classified); fits, planes, depth model, moment-constrained fits and uncertainty `stats-11`. Tornado row of the catalogue: NonLinLoc depths for Potin, `cat-24` / `cat-25`, fits `stats-12`. DATA, CAT and STATS are not rerun: a later finding becomes a tornado row built from the same base, a stated limitation, or work inside the source stage that needs it (Pablo, 27 Nov). Potin's depth errors (Q-84) are carried by the NonLinLoc row. One more update of the base is foreseen, probably as the final run (Pablo, 29 Nov); what it changes is collected in `PLAN.md`, "Next base update", and prepared beforehand as trials and overlays, never applied one by one.
- D-ORC-06 The changes collected after the first freeze (METHODS review, figure audit, CR) were applied together in the final run of 27 Nov (CAT_06, STATS_08); nothing moved outside its bootstrap spread. Numbers in this file are those of the final runs.

## Scope
- D-SCO-01 One paper: hazard model, sensitivity (tornado), logic tree.
- D-SCO-02 Faults are always in the model, with their own terms: the paper asks how much faults raise the hazard.
- D-SCO-03 One config per stage, settings per tectonic class next to the class.

## Environment
- D-ENV-01 Conda environment `psha9`, conda-forge only: Python 3.12, OpenQuake 3.26.2; versions frozen in `psha9-linux64.lock`; a `conda-pack` archive goes to Zenodo at publication.

## Data
- D-DAT-01 One collection box (D-CAT-06). Every source area is also its fit area, so the sources cover exactly what was fitted. Areas are Pablo's drawings in `data/raw/shapes/`: crustal (upper plate, east side Pablo's backarc edge) and in-slab (Slab2, east side about 65° W) differ. All three families end in the north at the 15.5° S parallel, where the source catalogues end. The interface class and fits reach a slab top of 60 km, the reference source 50 km. Interface events are assigned to the segment whose edge–60 footprint holds the epicentre (an event outside every footprint, to the nearest: 1600, 1784 and 1913 off southern Peru go to seg7). Distant sources are left to the integration distances.
- D-DAT-02 One western edge for every area and source (`western_edge.geojson`): the Slab2 edge smoothed over 5 rows, then south of 45.55° S the PB2002 AN\SA trench. An event west of it is outer rise. A small inset near the Chile Rise cuts the crustal area, the in-slab area and the interface footprints (45.05–45.56° S); the Antarctic plane is not cut.
- D-DAT-03 Geometry is frozen as data in `data/raw/shapes/` (western edge, footprints of the margin and seg1–seg7 to 50 and 60 km, segment limits, the two areas, crustal classes, cities); fixes start in the shapes, never in code. The DATA run (`data-09`) cuts the areas to the edge, builds the Antarctic plane, the grids and the site files; 106 checks pass.
- D-DAT-04 Inputs are published as obtained (Zenodo), each described in `data/raw/README.md` (source, citation, version, DOI, licence, date). Every change that made our own data is described in words in `data/raw/CHANGES.md` and `faults/CHANGES_faults.csv`. Scripts that changed data are archived outside git.
- D-DAT-05 Basemaps from GEBCO_2025, extended north to 14.5° S, in `basemaps/basemap_chile_2026-11-21/` (figures use `basemap_color_trench.tif`); the QGIS project is not data.
- D-DAT-06 Origins, as cited in the paper: fault database A = Santibáñez et al. (2019) with the slip rates of Costa et al. (2020), from the SARA release (CC BY-SA 4.0), cited by its authors; four faults added from the MASCSN26 map (bravo_2026). Nazca trench = Slab2 western edge (public domain). Chile outline, borders and coastline = Natural Earth 10 m (public domain). Strong-motion flatfiles = Bastías et al. (2026), ODC Attribution. `data/restricted/` holds inputs used but not published (database B, MASCSN26).
- D-DAT-07 The Potin depth rule uses the arc of `crustal_classes.geojson` (the old `intraarc` outline is archived). The final catalogue uses the new arc.

## Catalogue
- D-CAT-01 The catalogue is built in psha_chile9 from the source catalogues. Two runs: the build (`cat-22`) and its classification (`cat-23`), which every later stage reads (class totals within 1 % of `cat-16`). Tornado row: the same catalogue with NonLinLoc depths and errors for the Potin events (CAT_5; a settings overlay, `config/catalog_nll.yaml`), built on the final recipe and fitted by STATS like the reference; class totals move by ≤ 1.5 %.
- D-CAT-02 Historical before 1904, instrumental from 1904 (start of ISC-GEM). Cabello et al. (2025) is the source before 1904 only; after 1904 it is a check list.
- D-CAT-03 Sources: Centennial, ISC-GEM, ISC Bulletin (with ISC-EHB L1–L3), GCCEL, Potin et al. (to 2020-07-16), CSN web (from 2020); GCMT and ComCat for mechanisms and the Mw reference; Ruiz and Madariaga (2018) the authority for class and Mw of the events it names. CSN magnitudes from the ISC Bulletin (to 2019) and CSN web (from 2020). Candia and Macedo (2026) is compared, not a source.
- D-CAT-05 Each property (location, depth, magnitude, mechanism) has its own source order, set in the catalogue config.
- D-CAT-06 Collection box 58–15.5° S, 80–60° W; an event is kept if any origin is inside, cut on the chosen location.
- D-CAT-07 Sources as downloaded on 10–11 Nov 2026 (ISF depth errors 22 Nov); nothing is downloaded again.
- D-CAT-08 Matching: identity links first (ISC event ids, agency solutions within 1.5 s and 10 km), then time and distance windows per source pair measured on known pairs (at least 10 s / 50 km; 60 s / 300 km before 1964, reviewed). Magnitude never decides a match. Only the agencies in the config are used.
- D-CAT-09 Duplicates are merged into one event: automatically where clear, by hand otherwise (`duplicates.csv` with the reason).
- D-CAT-10 Events flagged by a source as non-earthquakes are kept in class `non-earthquake` and enter nothing. No mining flag of our own.
- D-CAT-11 Ruiz and Madariaga events are matched by date, place and name; they lend class and Mw, never coordinates.
- D-CAT-12 Location order: where the local network is reliable (18–36° S, not backarc, not deep under the flat slab) local → GCCEL → ISC-EHB L1/L2 → ISC → ComCat; elsewhere and 1964–1981 the global sources first; 1904–1963 Centennial, ISC-GEM, ISC.
- D-CAT-13 An event whose local record lies more than 50 km from every teleseismic and GCCEL record takes the global source order; the far local record stays last.
- D-CAT-14 Depth: the depth follows the location's source order (D-CAT-12, with the offshore and shallow changes below), skipping any source whose depth is an agency default or fixed by the locator; a fixed ISC-EHB L1 depth counts. Offshore, GCCEL and ISC-EHB come before the local network. Low-quality depths (ISC-GEM C, ISC-EHB L3, error > 20 km) come last. Each depth carries the error its source reports, at least 5 km; where none is reported, the error model per source and depth range. No depth is filled from Slab2; GCMT centroid depths are never used. The pre-1964 depth-quality rule and the σ per kind of Mw are stated in `docs/methods/CATALOGUE.md` (they lived only in the code).
- D-CAT-15 Mw is converted only from native magnitudes. Abe's mB deeper than 60 km: Mw = mB − 0.08 (σ 0.3). Centennial Ms converted by Di Giacomo et al. (2015) before 1964 is kept, stated as a limitation.
- D-CAT-16 Mechanisms: GCMT, then ComCat (not the legacy 2010 USGS tensors), then before 1976 the literature mechanisms listed by ISC-GEM.
- D-CAT-17 A single value is corrected only from a source that was read, in `overrides_A6.csv` (property, value, reference, page, reason), as the last step. "Own criterion" rows are allowed, marked, for events no rule can reach.
- D-CAT-18 A measured Mw (GCMT, W-phase, regional) goes first wherever it exists; Ruiz and Madariaga before 1976 and where no measured Mw exists.
- D-CAT-21 `named_events.csv` lists every event named in the literature or the paper, with its reference.
- D-CAT-22 Every event gets a class, deep-focus and outer rise included: the catalogue is complete in itself.
- D-CAT-23 Every event of Mw ≥ 7 gets its class (and depth where given) from a source that was read; where the literature does not settle it, the rule's split stays, marked `basis` = rule (46 events). No Mw ≥ 8 rule: 1600-02-28 is interface by an "own criterion" row of the overrides file.
- D-CAT-24 Stated limitations: Taltal 1887 and Magallanes 1907 not added; 1861 Mendoza kept on an abstract; 1600-02-28 interface by the Mw ≥ 8 rule (probably volcanic); the 1600-02-19 entries possibly duplicates; 1946-08-02 by rule; 46 events of Mw ≥ 7 by rule; converted mb about 0.1 high at Mw 5.0–5.5; 16 events with σ ≥ 50 km lean to in-slab. Pica 1768 is in (in-slab, Mw 7.7 ± 0.5). None of them sets an Mmax.
- D-CAT-25 Aysén 1960 (Mw 7.7) is placed on the western trace of the Liquiñe–Ofqui duplex by an override row: the Centennial epicentre (73.502° W, 45.700° S), 3.2 km from Canal Costa; ISC-GEM lies 49 km east (Pablo, 26–27 Nov: "Centennial").

## Magnitudes
- D-MAG-01 The catalogue starts at Mw 4.5 (for the spatial pattern); fits start at 5.0; completeness is read from Mw 3.5.
- D-MAG-02 One Mw per event (Hanks and Kanamori 1979; one moment constant in every stage, Mw = (log10 M0 − 9.05) / 1.5, the constant of OpenQuake; GCMT's 9.1 gives an 11 % moment gap, inside the χ spread): a measured Mw first (GCMT above 5.4; below 5.4 W-phase and regional Mw with measured offsets, GCMT lowered by 0.162 × (5.4 − GCMT)); else Ruiz and Madariaga; else one converted value from the scale with the smallest scatter.
- D-MAG-03 Before 1976: Ruiz and Madariaga > Centennial Mw > ISC-GEM direct Mw > Centennial Ms / mB converted > ISC-GEM proxy > Cabello (before 1904).
- D-MAG-04 Conversions only from ISC, NEIC, CSN / GUC, INPRES / SJA; coda, duration and untyped magnitudes are not converted, except the 43 Centennial untyped values (taken as Ms − 0.2).
- D-MAG-05 Surface-wave magnitudes at any size, only for events not known to be deeper than 60 km.
- D-MAG-06 A CSN regional Mw more than 0.3 from the median of two or more other moment magnitudes is left out (0.3 is a chosen value, about twice the spread between agencies); GUC MW comes last and never fits a relation.
- D-MAG-07 Conversions are our own, fitted on Chilean pairs by inverse regression (unbiased where the reference is incomplete), forms chosen by time-block cross-validation; published relations are checks only.
- D-MAG-08 Each event keeps its own σ; values are dithered uniformly within the native 0.1 bin, fixed per event.
- D-MAG-09 Magnitude error enters the rates as the weight exp(−β²σ²/2) per event (CEUS-SSC 2012, eq. 3.3.1-1); no magnitude is moved.
- D-MAG-10 σ of Cabello's historical values: 0.5.
- D-MAG-11 Potin magnitudes are not read (they are the CSN values).
- D-MAG-12 Acceptance tests are CAT check figures: b steady over fit floors 4.7–5.8, the Mw ≥ 5.5 rate steady over four periods, Mw ≥ 7 counts inside the Poisson band, no heaping at 4.5–5.5.

## Classification
- D-CLS-01 Each event has a weight per class (interface, in-slab, crustal, outer rise, non-earthquake) adding up to 1; rates sum the weights. Weight 1 directly for a class from the literature, a source flag, or a position west of the western edge. Column `basis` says how the class was set.
- D-CLS-02 Events with a class from the literature and no depth get an assigned depth (interface on the slab top, in-slab at 0.30 of the slab thickness, crustal 10 km), flagged, never used to classify or test.
- D-CLS-03 Over the shallow slab (top ≤ 60 km): interface within ± 15 km of Slab2, ending sharply at a slab top of 60 km; crustal above the slab top and in-slab below, the boundary sharp; scores averaged over each event's depth error (after Haynie et al. 2026). ± 15 km is the narrowest band whose interface total holds when better depths replace ours. Over the deeper slab, depth against the slab surface; below the slab is in-slab.
- D-CLS-04 Mechanism test: misfit m to the Slab2 plane slipping at 257°; m ≤ 1 multiplies the interface odds by 3.9; a reverse mechanism with 1 < m ≤ 2 leaves the depth's share; any other mechanism with m > 1 removes the interface share. A mechanism never decides alone.
- D-CLS-05 Weights are used as computed, never rounded (rates are expected counts); a weight ≥ 0.8 only names the label.
- D-CLS-06 Events without a usable depth: no slab under them → crustal (deeper than 300 km with a measured depth → deep in-slab); slab deeper than 60 km and every rejected depth ≥ 70 km → in-slab; otherwise split by the shares of classified events at the same place, below and from Mw 5.5; before 1904 in the forearc no crustal share; Mw ≥ 8 → interface. A default depth would classify by the agency's habit; the shares keep the total rate. 1 429 events of Mw ≥ 4.5 take shares; over the shallow slab the interface share is 0.55–0.71 below Mw 5.5 and 0.44–0.82 from 5.5 (`cat-23`).
- D-CLS-07 Sub-classes by position: interface Nazca, or Antarctic south of 45.55° S; in-slab shallow (slab top above 50 km) and intermediate, Jujuy nest, deep-focus; crustal forearc, arc (the main cordillera, magmatic arc where there is one), backarc, Patagonia, from `crustal_classes.geojson`; outer rise.
- D-CLS-08 Interface top at the western edge; the interface class is one band from the edge down to a slab top of 60 km. Source bottoms 50 km (reference) and 60 km (tornado row) move ruptures only, never classes or fits.
- D-CLS-09 Also outer rise and left out of the model: Chile Ridge events behind the inset, and Scotia–Antarctic boundary events (no source).
- D-CLS-10 Crustal events outside the crustal area take sub-class `outside`, read by nothing.
- D-CLS-11 The double seismic zone is not a class.
- D-CLS-13 Rules found in the code and now stated in `docs/methods/CLASSIFICATION.md`: the Antarctic interface rule, the 50 km crustal cap over the deeper slab, the bins of the shares.
- D-CLS-14 Decided for the next base update, not in the current catalogue (Pablo, 29 Nov, CAT_08; ready as the overlay `config/catalog_antarctic.yaml`): the Antarctic interface is classified against a plane, as the Nazca interface, and the position rule (150 km from the trench) goes. Plane on the PB2002 AN\SA trench from 46.2° S (about the triple junction), dip 15° (the Slab2 dip from the edge to 50 km along the margin, 14–15.5°), top 5 km, bottom 50 km; interface within ± 15 km, crustal above; no in-slab under the plane ("dont model inslab, just interface / crustal"); the Taitao events by the rule (1960-06-02 Mw 6.6: interface 0.44, crustal 0.56). Antarctic interface south of 45° S 47.0 → 30.3 weighted events of Mw ≥ 4.5. The plane's surface is 116 012 km², 1.76 × the current, so the Antarctic budget and source rate rise by that factor; the area holds Mw 8.73 against Mmax 8.5. Limitations: the triple-junction events with ridge-like strike-slip mechanisms stay forearc crustal; Slab2 ends short of 50 km south of 44.1° S.
- D-CLS-12 The Antarctic interface is a class; its source is geodetic only. No Scotia–South America source (onshore it is Magallanes–Fagnano).

## Statistics
- D-STA-01 Completeness depends on place and time, not class. Each unit takes the completeness of the region it covers: a segment its edge–60 footprint, with its Mc(t) series read on the events of the footprint; the margin, in-slab and crustal units the whole margin.
- D-STA-02 Instrumental steps are measured (Mc(t) in moving windows of 250 events with bootstrap, the larger of b-stability and KS), used as measured, short episodes included, with no persistence rule (Pablo, 27 Nov).
- D-STA-03 Historical steps: 7.0 from 1905, 7.5 from 1830, 8.5 from 1550, read where the 0.5-band counts join the instrumental GR line (1830 is kept: the automatic rule gives 1845 on `cat-16`, which would leave out 1833 and 1835; Hakimhashemi–Grünthal gives 1834); Hakimhashemi–Grünthal and Albarello run as checks.
- D-STA-04 Fits start at Mw 5.0 in every unit (below it b moves by the magnitudes, not the seismicity).
- D-STA-05 Periods: interface the whole table; in-slab from 1964; crustal from 1976 plus a step at Mw 7.5 from 1905 (Aysén 1960, Magallanes 1949); the large events stay in the fits (Pablo, 27 Nov).
- D-STA-06 Units: interface margin and seg1–seg7; in-slab shallow, intermediate, Jujuy nest; crustal forearc, arc, backarc, Patagonia; and, for the comparison of faults with seismicity only, the arc south of 38° S and the inland forearc, each with its class b, Mmax and corner (`arc_lofs`, `forearc_inland` in `stats-11`).
- D-STA-07 The reference rates and b come from the full catalogue; declustered rates are the other half of the rate convention (D-IF-08).
- D-STA-08 Maximum likelihood on the completeness table with class and magnitude-error weights. The uncertainty of every fit is measured three ways, and the three are tornado rows (Pablo, 27 Nov: "We tornado this whole stuff"): (1) whole earthquake sequences (nearest-neighbour clusters) resampled 2 000 times, so clustering moves the rate and b; the reference ("Whole sequences"); no published use in a hazard model; (2) the Poisson band of the rate widened by the dispersion of counts in 2-yr windows, the negative binomial of kagan_2010 (eq. 32, p. 1317), as NZ NSHM 2022 widens its rates (rollins_2024 pp. 155, 161–163); b keeps its Poisson spread; 2 yr holds 90 % of the largest sequence above its background (Maule 2010); (3) the Poisson covariance of the fit. The corner stays fixed in all three. Columns in `stats-11`: unprefixed (whole sequences), `nb_`, `poisson_`. Large-event check with the cluster dispersion.
- D-STA-09 Two shapes per unit: tapered GR (Kagan 2002a, reference) and GR truncated at Mmax (Weichert 1980, tornado row).
- D-STA-10 Mmax = the largest weight-1 event of the unit + 0.2 (pad 0 / 0.4 a tornado row; exception: the arc, D-CR-06); the tapered corner from Mmax and b (Kagan 2002b, eq. 12), so both shapes release the same moment.
- D-STA-11 Fits give parameters (rate above 5.0, b, Mmax, corner); the source stages turn them into OpenQuake binned lists (bin rates from the fitted cumulative function, the tail lumped in the last bin).
- D-STA-12 b by the ESHM20 rule: own b with at least 30 complete events, else the family b. Every unit has its own b except Patagonia (crustal family b) and the two regional units (their class b). `stats-11`: margin 0.959; seg1–seg7 0.861, 1.021, 0.927, 0.863, 0.818, 0.971, 0.932; in-slab shallow 1.141, intermediate 1.177, nest 1.208; forearc 1.033, arc 1.083, backarc 0.949, crustal family 1.019.
- D-STA-13 Declustering per family, Mw ≥ 4.5: nearest neighbour (Zaliapin and Ben-Zion 2013, d_f 1.6, from 1964) is the reference; Gardner–Knopoff, Grünthal and Uhrhammer windows are tornado rows. Declustered fits keep the full-catalogue table and Mmax.
- D-STA-15 Check figure: fits with weight-1 events only against all weights.
- D-STA-16 Stated in the paper: the excess of intermediate in-slab Mw ≥ 7 before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975; with seven segments every unit passes the Mw ≥ 7 and ≥ 8 checks, seg3 (3.8 observed, 8.7 expected) and seg4 (6.6, 10.5) near the low edge; of the declustered rows only the Uhrhammer margin, cut shape, fails at Mw ≥ 8. The segment tables read on the footprints move the Mw 5.0 step of seg1, seg2 and seg4 by up to 36 years and their b by up to 0.05, inside the spread.
- D-STA-17 Moment rates per unit, shape and pad are reported against χ μ A v (`stats-11/moment_rates.csv`): the seismic margin fit releases 0.56 of μ A v, that is 0.70 of the budget at χ 0.8; the segments 0.17–0.56 of theirs. No seismic branch is clipped above the budget.

## Interface
- D-IF-01 Two rate models, 0.5 / 0.5: seismic (the fits) and moment-constrained (the catalogue fit plus the plate budget). The moment-constrained model is rule H, the same on the margin and on each segment:
  - the catalogue GR (rate, b, tapered shape) is kept below the largest events;
  - the cap is the larger of the fitted corner and Strasser's median Mw for the unit's area (Mw = 4.441 + 0.846 log10 A; strasser_etal_2010 p. 944);
  - the rest of the budget goes into a Gaussian on the cap, σ 0.286, cut at ± 2σ (as the GEM hybrid, pagani_etal_2021 p. 230, but holding only the remainder, so the total equals the budget);
  - built on the full catalogue (χ μ A v counts all slip). Parameters in `runs/stats/stats-11/fits_geodetic.csv`, construction H.
- D-IF-02 Budget: μ 30 GPa, convergence 6.6 cm/yr, coupling χ 0.7 / 0.8 / 0.9 at equal weights, area the fault surface of the edge–50 km footprint (map area / cos Slab2 dip, 4–6 % above the map area).
- D-IF-03 Geometry: full margin or seven segments, 0.5 / 0.5: geometry can inhibit, not prohibit, multi-segment ruptures (1730 crosses two limits). Limits, ° S: 15.5 | 19.1 | 23.3 | 26 | 29.9 | 32 | 37 | 45.55, drawn perpendicular to the trench; seg1–seg7 from south to north; each limit has a published basis (`docs/methods/SEGMENTATION.md`). Complex faults on the Slab2 top from the western edge to 50 km (60 km a tornado row).
- D-IF-04 MFD tapered in the tree, truncated a tornado row; sources from Mw 5.5 (bin centre); integration distance 600 km.
- D-IF-05 Rupture scaling Strasser (2010), Thingbaijam (2017), Allen and Hayes (2017), 1/3 each, the relation written into each source file and weighted in the source-model level (OpenQuake 3.26.2 accepts a scaling level only for a single source); rake 90°; above the magnitude that fills a source, OpenQuake uses the whole surface (Q-88).
- D-IF-06 Aspect ratio 1; 2 a tornado row.
- D-IF-07 (a, b) branches under the seismic model: the 5th percentile, the fit and the 95th percentile of N(≥ 8.8, at most Mmax − 0.3), weights 0.185 / 0.63 / 0.185 (extended Pearson–Tukey); each pair the (a, b) expected at that percentile under the covariance of (a, b). One set per uncertainty method of D-STA-08; whole sequences in the tree, the other two tornado rows. On seg1 the 5th and 95th are 28, 6.1 and 4.0 times apart (`stats-11`).
- D-IF-08 Rate convention of the seismic model: full / declustered (nearest neighbour) 0.5 / 0.5; the four algorithms as tornado rows. The moment-constrained model uses the full catalogue only.
- D-IF-09 b: own / shared / whole margin, 1/3 each, under the full catalogue; own / shared under declustered. Shared b is the random-effects mean of the segments' b (0.918 full, 0.876 declustered), whole-margin b 0.958; each segment's rate refitted at that b inside IF (`if-02/tables/fits_boptions.csv`).
- D-IF-10 Antarctic interface: PB2002 AN\SA trench, dip 30°, top 5 km, bottom 50 km, 66 065 km² of fault surface, not cut by the inset (the 30° dip has no cited source); geodetic only: χ 0.5, 1.82 cm/yr trench-normal (PB2002 poles, bird_2002 p. 6), b of seg1 (0.861), Mmax 8.5; always on, not a tornado factor. Parameters in `stats-11`, unit `antarctic`.
- D-IF-12 Interface sources: `runs/interface/if-03` (28 Nov; `if-02` with one label fixed, files identical): 27 tree branches and the tornado rows, three files per branch (one per scaling relation); seismic lists end at Mmax with the tapered tail in the last bin; rule H lists run to the cap's last bin (margin and seg1 to Mw 10.0); every list's moment equals the STATS moment or the budget within 0.05 %. seg1's surface ends at 45.1° S (rows where the slab does not reach 20 km are left out), 0.45° short of the Antarctic plane.
- D-IF-11 No segmented geodetic tornado row (`seg_geo08` dropped): the moment-constrained model runs on both geometries.

## In-slab
- D-IS-01 Pattern: 2-D adaptive kernel (Helmstetter et al. 2007), bandwidth the distance to the n-th neighbour, at least 5 km, n = 3 for every sub-class and pattern (Pablo, 27 Nov: "ok, lets do n=3"): the CSEP S-test prefers n = 2–4 on four training / test splits and two declusterings, and the old floor of 5 decided n, not the data; n = 3 against 5 changes the rates within 100 km of the cities by ≤ 3 %. The final pattern uses all events. Sources: `runs/inslab/is-03` (25 branches, 20 tornado rows, among them the three window declusterings as rate conventions).
- D-IS-02 Shallow and intermediate patterns are smoothed over all in-slab cells, scaled to their own fits and added; the Jujuy nest has its own region and source.
- D-IS-03 Pattern events enter as rates w / (t_end − T_c(m)), with T_c from the full completeness table, historical steps included, so a large event that happened is never missing from the map (kept, Pablo 27 Nov: the largest single event takes at most 16 % of the in-slab rate within 100 km of a city, Pucón; Concepción 10 %). The same for the crustal pattern.
- D-IS-04 Depth model (STATS): zone from the Slab2 top to top + 0.439 × thickness; three equal slices weighted by the share of events smoothed with a fixed 25-neighbour kernel (IS calibrates the pattern kernel and applies it to the depth model inside its own stage); with NonLinLoc depths the zone fraction is 0.454 (`stats-12`), hypocentre the median of the slice; our catalogue only (Riedel-Hornig et al. 2026 for testing). Tables `stats-11/depth_cells.csv`.
- D-IS-05 Tornado rows: one layer (at 0.219 of the thickness), lower zone limit 0.65 × thickness, Allen–Hayes intraslab, declustered rates.
- D-IS-06 One point source per cell, MFD the sum of shallow and intermediate from Mw 5.5, with the cell's depth distribution; the nest separate. A cell is dropped below 1e-8 of the branch total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5.
- D-IS-07 Nodal planes per sub-class: the two largest types (each ≥ 10 %), one plane per type, the east-dipping plane, the best double couple of the type's summed moment tensor. Shallow normal 0/65/−100 (0.51), reverse 355/35/80 (0.49); intermediate normal 350/65/−90 (0.84), strike-slip 330/80/−130 (0.16); nest normal 350/65/−100. Table `stats-11/npd.csv`.
- D-IS-08 Mmax by D-STA-10, historical events included; b each sub-class's own fit (different mechanisms and stress states).
- D-IS-09 Rate convention as the interface seismic model: full / declustered 0.5 / 0.5, each with the three (a, b) branches.
- D-IS-10 Rupture scaling Strasser intraslab; Allen–Hayes intraslab a tornado row.
- D-IS-11 Grid 0.1° inside the in-slab area (Slab2 under the flat slab included; south of 44.27° S the edge–60 km band). Events east of the area and deep-focus events below 300 km enter no fit and no source.
- D-IS-12 STATS makes every table from the catalogue; IS builds the sources.

## Crustal and faults
- D-CR-01 Background classes forearc, arc, backarc, Patagonia, each from its polygon, one fit each, no (a, b) branches, own rate, b (D-STA-12), Mmax and corner; tables from 1976 plus 7.5 from 1905. Crustal events after interface mainshocks are kept.
- D-CR-02 Rate convention as the interface: full / declustered 0.5 / 0.5; the four algorithms as tornado rows.
- D-CR-03 Kernel: Helmstetter, n per class from its S-test curve, Patagonia 5; bandwidth ≥ 5 km, cut at 500 km.
- D-CR-04 Background point sources: the four classes summed per cell; a cell's nodal planes are those of its class; hypocentre 10 km; source Mmin 5.0.
- D-CR-05 Nodal planes per class, typed by P, T, B plunges (Frohlich 1992), two largest types (each ≥ 10 %), one plane each, best double couple of the summed tensor: forearc normal 150/55/−90 (0.46) and reverse 350/35/85 (0.54); arc south of 19.1° S strike-slip 10/90/180 (0.89) and normal 30/60/−125 (0.11); arc north of 19.1° S normal 320/45/−75 (0.53) and strike-slip 120/80/−15 (0.47); backarc reverse 10/55/95 (0.71) and strike-slip 135/75/−10 (0.29); Patagonia the Magallanes–Fagnano plane 110/90/0. The arc split is for mechanisms only. Mechanisms are taken inside each class's completeness table; a class with fewer than 15 weighted mechanisms takes its fault system's plane (also in-slab, D-IS-07). Tables `stats-11/npd.csv`, `crustal_cell_class.csv`.
- D-CR-06 Mmax by D-STA-10, except the arc: Mmax 7.7 (Aysén 1960), no pad (Pablo, 24 Nov): the arc's reference, declustered and regional fits have Mmax 7.7, corner 7.52, in `stats-11`; the pad table keeps its rows.
- D-CR-07 Fault database A is the model: `data/raw/faults/faults_A_2026-11-22`, 138 faults (fields `sara_id`, `sara_flt`), plus Bajo Molle, Marga Marga, Laguna Verde, Carranza, Mejillones north, Valparaíso, Quintay, Santa María; San Ramón on the 25 proved CHAF strands (26.8 km). B (MASCSN26, `data/restricted/faults/faults_B_2026-11-22`) and B-mm are single-fault tornado rows, not published.
- D-CR-08 Fault properties: one average slip rate per fault; dip from the source text (range midpoint; ">60" 72°, "<45" 37°); CHAF-added faults 72° and 0.5 mm/yr; Liquiñe–Ofqui at the release's class rates.
- D-CR-09 Fault Mmin 6.0; faults wholly outside the crustal area are not sources.
- D-CR-10 Fault Mmax: Leonard (2014) on the fault area, or the system area where faults join.
- D-CR-11 The multi-fault system alone is in the tree (Pablo, 29 Nov: "Yes, multi-fault"); the segmented system (single-fault sources, with its pads and databases B, B-mm) is the tornado row `segmented`. The remaining excess of the multi-fault system over the fit (SHERIFS 0.9–2.2 of the fit at Mw 6, `cr-20`) is accepted and discussed as the slip budget.
- D-CR-12 ψ 0.6 / 0.8 / 1.0 at equal weights; seismogenic thickness 20 km, except the multi-fault system: 15 km in the tree, 20 km a tornado row labelled "calibrated on 1960" (Pablo, 27 Nov: "Yes, 15 km"); a rupture is dropped only for an unreasonable length.
- D-CR-13 Faults and seismicity (Pablo, 27 Nov, in CR): in every region with mapped faults (inland forearc, arc north of 38° S, Liquiñe–Ofqui region, backarc, Patagonia) the seismicity model ends at Mw 6 and the faults carry everything above, as ESHM20; the offshore forearc has no mapped faults and keeps its fit. No seismicity-only branch; it is the `no_faults` tornado row. The US NSHM 2023 join (fit minus faults) stays as the check of the faults against the fit. Faults are compared with the seismicity of their whole region; forearc faults with the inland forearc only (class b). The Liquiñe–Ofqui region is the arc south of 38.0° S. Patagonia Mw ≥ 6 events away from the Fagnano system (1879, 1950 and four others) have no source: a stated limitation of the fault database.
- D-CR-17 Multi-fault systems (Liquiñe–Ofqui, all 48 traces link; Magallanes–Fagnano), two methods at 0.5 / 0.5 (Pablo, 29 Nov: "Both methods for the tree for now, but also want to check them in the tornado"): the original SHERIFS (tomchartier/SHERIFS, commit 4c12b37, unchanged; mean of five runs; the 22 other faults of the region inside the run) and a UCERF3-form inversion (D-CR-18). Rupture set from the UCERF3 path rules: jump 15 km with the Coulomb filter in the tree; 10 km, 20 km and unfiltered as rows. ψ 0.6 / 0.8 / 1.0 on the database-A rates ("keep as branch set"); scaling Le2010 / WC1994 / HB08 at 1/3 ("Yes, three laws"); no class Mmax cap on linked ruptures. Fagnano is SHERIFS in both methods.
- D-CR-18 The inversion (Pablo, 30 Nov, after a blind audit: "Ok, go"): UCERF3 weights (page_2014 Table 1); ruptures of at least two 5 km subsections, so the faults start at Mw 6.1 and the seismicity model keeps the 6.0 bin in the Liquiñe–Ofqui region on these branches; the target is the fit of the path (full or declustered); every fault budget scaled by the implied coupling (target moment / budget moment, field_2014 p. 1149): 0.26 of the slip rate on the full fit, 0.22 declustered, so ψ does not move these branches; simulated annealing, mean of 10 runs; linked ruptures written on their own subsections; no off-fault share above Mw 6, a stated limitation. The jump and the Coulomb filter are ours, not UCERF3's, and are described so. Run `cr-20`.
- D-CR-14 Fault tree as built in `cr-20`: rates full / declustered, ψ (3), scaling (3), method (2): 36 paths, equal weights (D-LT-04); 23 tornado rows, on the SHERIFS reference, with `method_u3` and `segmented` among them.
- D-CR-15 The FaultQuake length cap (MASCSN26) is not used; reported at Puerto Williams.
- D-CR-16 The 1949 Magallanes doublet stays in the Patagonia fit; the join gives the rate above Mw 6 to the Magallanes–Fagnano source, so nothing is counted twice; at Mw ≥ 7 Patagonia passes only by the half-event tolerance (0.09 expected, 1.4 observed), which is stated; no run checks Mw ≥ 7.5.

## Magallanes–Fagnano
- D-MF-01 One system source, the main trace joined end to end (490 km), each country's database inside its border, in the single-fault system; in the multi-fault system the Magallanes–Fagnano traces are linked by SHERIFS, as the Liquiñe–Ofqui (Pablo, 27 Nov: "Fagnano gets multi-ruptures"). The Patagonia Mw ≥ 6 events away from the system (1879, 1950, 1959, 1960, 1970, 1972) have no source above Mw 6: a limitation of the fault database, stated in the paper.
- D-MF-02 Slip rate 5.9 mm/yr (4.4–6.8) from GPS (Mendoza et al. 2015).
- D-MF-03 Mmax by Leonard on the system area, about 8.0.
- D-MF-04 1879 Magallanes is not a Magallanes–Fagnano event; the Patagonia background takes it through the pattern.

## GMMs
- D-GMM-01 Interface and in-slab: the fitted set GMM-FIT (top four of the GM1 residuals on the Bastías et al. 2026 records); weights with the co-authors.
- D-GMM-02 Crustal: ASK14, BSSA14, CB14, CY14, 0.25 each; Patagonia as active crust.
- D-GMM-03 Comparisons, not branches: GMM-1R, GMM-CSN, GMM-GEM, Arteta et al. (2023).
- D-GMM-04 Not used: Idini et al. (2017), BC Hydro.
- D-GMM-05 Truncation 3σ until the co-authors set it.

## Logic tree
- D-LT-01 A level becomes a branch when the spread of its options is ≥ 10 % of PGA 475 yr at some city; otherwise it is fixed and its range stated.
- D-LT-02 Fit parameters (floor, Mc, Mmax) are set by statistical or physical criteria, not by the tornado.
- D-LT-03 One OpenQuake job per family, combined exactly in rate space.
- D-LT-04 Equal weights inside every branch set, except the (a, b) percentiles 0.185 / 0.63 / 0.185.
- D-LT-05 Levels for the co-authors stay at equal weight until they answer.
- D-LT-06 Tree and tornado are two selections from `config/model.yaml` (`tree.json`, `tornado.json`); a row on a non-reference branch is measured against that branch.
- D-LT-07 Comparisons outside the tree: crustal without faults, the other GMM sets.

## Hazard runs
- D-HAZ-01 Rock everywhere: Vs30 800 (in every site file); Z1.0 and Z2.5 are each GMM's own default for that Vs30 (−999 in the job; only ASK14, CY14 and CB14 read them); comparisons with other maps use their Vs30.
- D-HAZ-02 Integration distance: interface 600, in-slab 500, crustal 300 km; `pointsource_distance` 100 km.
- D-HAZ-03 Source Mmin: 5.5 for interface and in-slab in the tornado; Mw 5.0 in every family in the final run.
- D-HAZ-04 Working runs and the tornado at 475 yr; 2475 yr in the final run only.
- D-HAZ-05 16 Chilean cities in `data/raw/shapes/cities.geojson`, Arica to Puerto Williams; site grid 0.05° over Chile (`data/raw/grids/chile_005.csv`).
- D-HAZ-06 `strict = false` (the full-margin complex fault exceeds OpenQuake's rupture limit).
- D-HAZ-07 Final grid 0.05°, PGA, 475 and 2475 yr; on the grid the interface with Mmin 6.0 and 0.2 bins.
- D-HAZ-08 Machines rs1, rs28, rs37, pansito (`config/hosts.yaml`), one OpenQuake job at a time per machine; sessions only run jobs and fetch results there, and stop on an error.

## Figures
- D-FIG-01 Style in `docs/FIGURE_STYLE.md`.
- D-FIG-02 Figures: every existing version was collected and picked in the audit (`docs/FIGURES_audit_picks_2026-11-26.md`). A stage's kept figures are made final when the stage closes: the kept version with the final data and Pablo's notes, shown next to the kept version, approved by him. `docs/FIGURES.md` is the registry (script, runs read, his note, approval date); approved files in `figures/paper`, `supplement`, `presentation`, `analysis`, `backup`; `figures/make_all.py` redraws them. Base figures (topics 1–44): 63 approved by 29 Nov. A session never redesigns an approved figure; a change Pablo asks for is a new approval date.
