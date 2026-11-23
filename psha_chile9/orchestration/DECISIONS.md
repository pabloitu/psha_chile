# DECISIONS: the rules of the psha_chile9 model

Current rules only: what the model does, with the reason in one clause. The way each rule was reached (trials, numbers, Pablo's words, dates) is in `orchestration/archive/DECISIONS_full_2026-11-23.md` and the session archives; replaced rules are in `DECISIONS_history.md`; the run record is `WORKLOG.md`. Open points are in `QUESTIONS.md`, never here. Written by the orchestrator only.

## Orchestration
- D-ORC-01 Work organisation: `claude/DESIGN_psha_chile9_orchestration.md` (project doc), rules for sessions in `CLAUDE.md`.
- D-ORC-02 Pablo commits; sessions never change the repository with git. Work is on the branch `psha9`; `main` gets one merge when the paper's model is published.
- D-ORC-04 psha_chile8 and older folders are read-only.
- D-ORC-05 Freeze: the inputs of the source models are fixed: geometry `data-09`, catalogue `cat-17`, fits `stats-06`, moment-constrained fits `stats-09`. No stage goes back upstream. One exception: Potin's depth errors (Q-84), only if an answer moves the class totals.

## Scope
- D-SCO-01 One paper: hazard model, sensitivity (tornado), logic tree.
- D-SCO-02 Faults are always in the model, with their own terms: the paper asks how much faults raise the hazard.
- D-SCO-03 One config per stage, settings per tectonic class next to the class.

## Environment
- D-ENV-01 Conda environment `psha9`, conda-forge only: Python 3.12, OpenQuake 3.26.2; versions frozen in `psha9-linux64.lock`; a `conda-pack` archive goes to Zenodo at publication.

## Data
- D-DAT-01 One collection box (D-CAT-06). Every source area is also its fit area, so the sources cover exactly what was fitted. Areas are Pablo's drawings in `data/raw/shapes/`: crustal (upper plate, east side Pablo's backarc edge) and in-slab (Slab2, east side about 65° W) differ. All three families end in the north at the 15.5° S parallel, where the source catalogues end. Distant sources are left to the integration distances.
- D-DAT-02 One western edge for every area and source (`western_edge.geojson`): the Slab2 edge smoothed over 5 rows, then south of 45.55° S the PB2002 AN\SA trench. An event west of it is outer rise. A small inset near the Chile Rise cuts the crustal area, the in-slab area and the interface footprints (45.05–45.56° S); the Antarctic plane is not cut.
- D-DAT-03 Geometry is frozen as data in `data/raw/shapes/` (western edge, footprints of the margin and seg1–seg7 to 50 and 60 km, segment limits, the two areas, crustal classes, cities); fixes start in the shapes, never in code. The DATA run (`data-09`) cuts the areas to the edge, builds the Antarctic plane, the grids and the site files; 106 checks pass.
- D-DAT-04 Inputs are published as obtained (Zenodo), each described in `data/raw/README.md` (source, citation, version, DOI, licence, date). Every change that made our own data is described in words in `data/raw/CHANGES.md` and `faults/CHANGES_faults.csv`. Scripts that changed data are archived outside git.
- D-DAT-05 Basemaps from GEBCO_2025, extended north to 14.5° S, in `basemaps/basemap_chile_2026-11-21/` (figures use `basemap_color_trench.tif`); the QGIS project is not data.
- D-DAT-06 Origins, as cited in the paper: fault database A = Santibáñez et al. (2019) with the slip rates of Costa et al. (2020), from the SARA release (CC BY-SA 4.0), cited by its authors; four faults added from the MASCSN26 map (bravo_2026). Nazca trench = Slab2 western edge (public domain). Chile outline, borders and coastline = Natural Earth 10 m (public domain). Strong-motion flatfiles = Bastías et al. (2026), ODC Attribution. `data/restricted/` holds inputs used but not published (database B, MASCSN26).
- D-DAT-07 The frozen catalogue used the old arc outline (`intraarc`) in the Potin depth rule; the config now points to the arc of `crustal_classes.geojson`. A rebuild would change 3 events of Mw ≥ 4.5 and the fits by under 1 %; the method note states it.

## Catalogue
- D-CAT-01 The catalogue is built in psha_chile9 from the source catalogues. Two runs: the build (`cat-15`) and its classification (`cat-17`, identical to `cat-16`), which every later stage reads.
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
- D-CAT-13 A local record more than 50 km from every teleseismic and GCCEL record of the event is not used.
- D-CAT-14 Depth: the first source in the depth order whose depth was solved for (agency defaults and fixed depths carry no information; a fixed ISC-EHB L1 depth counts). Offshore, GCCEL and ISC-EHB come before the local network. Low-quality depths (ISC-GEM C, ISC-EHB L3, error > 20 km) come last. Each depth carries the error its source reports, at least 5 km; where none is reported, the error model per source and depth range. No depth is filled from Slab2; GCMT centroid depths are never used.
- D-CAT-15 Mw is converted only from native magnitudes. Abe's mB deeper than 60 km: Mw = mB − 0.08 (σ 0.3). Centennial Ms converted by Di Giacomo et al. (2015) before 1964 is kept, stated as a limitation.
- D-CAT-16 Mechanisms: GCMT, then ComCat (not the legacy 2010 USGS tensors), then before 1976 the literature mechanisms listed by ISC-GEM.
- D-CAT-17 A single value is corrected only from a source that was read, in `overrides_A6.csv` (property, value, reference, page, reason), as the last step. "Own criterion" rows are allowed, marked, for events no rule can reach.
- D-CAT-18 A measured Mw (GCMT, W-phase, regional) goes first wherever it exists; Ruiz and Madariaga before 1976 and where no measured Mw exists.
- D-CAT-21 `named_events.csv` lists every event named in the literature or the paper, with its reference.
- D-CAT-22 Every event gets a class, deep-focus and outer rise included: the catalogue is complete in itself.
- D-CAT-23 Every event of Mw ≥ 7 gets its class (and depth where given) from a source that was read; where the literature does not settle it, the rule's split stays, marked `basis` = rule (49 events). An event of Mw ≥ 8 without a measured depth is interface: no Chilean in-slab or crustal event reaches Mw 8.
- D-CAT-24 Stated limitations: Taltal 1887 and Magallanes 1907 not added; 1861 Mendoza kept on an abstract; 1600-02-28 interface by the Mw ≥ 8 rule (probably volcanic); the 1600-02-19 entries possibly duplicates; 1946-08-02 by rule; 49 events of Mw ≥ 7 by rule; converted mb about 0.1 high at Mw 5.0–5.5; 16 events with σ ≥ 50 km lean to in-slab. Pica 1768 is in (in-slab, Mw 7.7 ± 0.5). None of them sets an Mmax.

## Magnitudes
- D-MAG-01 The catalogue starts at Mw 4.5 (for the spatial pattern); fits start at 5.0; completeness is read from Mw 3.5.
- D-MAG-02 One Mw per event (Hanks and Kanamori): a measured Mw first (GCMT above 5.4; below 5.4 W-phase and regional Mw with measured offsets, GCMT lowered by 0.162 × (5.4 − GCMT)); else Ruiz and Madariaga; else one converted value from the scale with the smallest scatter.
- D-MAG-03 Before 1976: Ruiz and Madariaga > Centennial Mw > ISC-GEM direct Mw > Centennial Ms / mB converted > ISC-GEM proxy > Cabello (before 1904).
- D-MAG-04 Conversions only from ISC, NEIC, CSN / GUC, INPRES / SJA; coda, duration and untyped magnitudes are not converted.
- D-MAG-05 Surface-wave magnitudes at any size, only for events no deeper than 60 km.
- D-MAG-06 A CSN regional Mw more than 0.3 from the median of two or more other moment magnitudes is left out; GUC MW comes last and never fits a relation.
- D-MAG-07 Conversions are our own, fitted on Chilean pairs by inverse regression (unbiased where the reference is incomplete), forms chosen by time-block cross-validation; published relations are checks only.
- D-MAG-08 Each event keeps its own σ; values are dithered uniformly within the native 0.1 bin, fixed per event.
- D-MAG-09 Magnitude error enters the rates as the weight exp(−β²σ²/2) per event (CEUS-SSC 2012, eq. 3.3.1-1); no magnitude is moved.
- D-MAG-10 σ of Cabello's historical values: 0.5.
- D-MAG-11 Potin magnitudes are not read (they are the CSN values).
- D-MAG-12 Acceptance tests are CAT check figures: b steady over fit floors 4.7–5.8, the Mw ≥ 5.5 rate steady over four periods, Mw ≥ 7 counts inside the Poisson band, no heaping at 4.5–5.5.

## Classification
- D-CLS-01 Each event has a weight per class (interface, in-slab, crustal, outer rise, non-earthquake) adding up to 1; rates sum the weights. Weight 1 directly for a class from the literature, a source flag, or a position west of the western edge. Column `basis` says how the class was set.
- D-CLS-02 Events with a class from the literature and no depth get an assigned depth (interface on the slab top, in-slab inside the slab, crustal 10 km), flagged, never used to classify or test.
- D-CLS-03 Over the shallow slab (top ≤ 60 km): interface within ± 15 km of Slab2, ending sharply at a slab top of 60 km; crustal above the slab top and in-slab below, the boundary sharp; scores averaged over each event's depth error (after Haynie et al. 2026). ± 15 km is the narrowest band whose interface total holds when better depths replace ours. Over the deeper slab, depth against the slab surface; below the slab is in-slab.
- D-CLS-04 Mechanism test: misfit m to the Slab2 plane slipping at 257°; m ≤ 1 multiplies the interface odds by 3.9; a reverse mechanism with 1 < m ≤ 2 leaves the depth's share; any other mechanism with m > 1 removes the interface share. A mechanism never decides alone.
- D-CLS-05 Weights are used as computed, never rounded (rates are expected counts); a weight ≥ 0.8 only names the label.
- D-CLS-06 Events without a usable depth: no slab under them → crustal (deeper than 300 km with a measured depth → deep in-slab); slab deeper than 60 km and every rejected depth ≥ 70 km → in-slab; otherwise split by the shares of classified events at the same place, below and from Mw 5.5; before 1904 in the forearc no crustal share; Mw ≥ 8 → interface. A default depth would classify by the agency's habit; the shares keep the total rate.
- D-CLS-07 Sub-classes by position: interface Nazca, or Antarctic south of 45.55° S; in-slab shallow (slab top above 50 km) and intermediate, Jujuy nest, deep-focus; crustal forearc, arc (the main cordillera, magmatic arc where there is one), backarc, Patagonia, from `crustal_classes.geojson`; outer rise.
- D-CLS-08 Interface top at the western edge; the interface class is one band from the edge down to a slab top of 60 km. Source bottoms 50 km (reference) and 60 km (tornado row) move ruptures only, never classes or fits.
- D-CLS-09 Also outer rise and left out of the model: Chile Ridge events behind the inset, and Scotia–Antarctic boundary events (no source).
- D-CLS-10 Crustal events outside the crustal area take sub-class `outside`, read by nothing.
- D-CLS-11 The double seismic zone is not a class.
- D-CLS-12 The Antarctic interface is a class; its source is geodetic only. No Scotia–South America source (onshore it is Magallanes–Fagnano).

## Statistics
- D-STA-01 Completeness depends on place and time, not class. Each unit takes the completeness of the region it covers (a segment its latitude band; the margin, in-slab and crustal units the whole margin).
- D-STA-02 Instrumental steps are measured (Mc(t) in moving windows of 250 events with bootstrap, the larger of b-stability and KS), used as measured.
- D-STA-03 Historical steps: 7.0 from 1905, 7.5 from 1830, 8.5 from 1550, read where the 0.5-band counts join the instrumental GR line; Hakimhashemi–Grünthal and Albarello run as checks.
- D-STA-04 Fits start at Mw 5.0 in every unit (below it b moves by the magnitudes, not the seismicity).
- D-STA-05 Periods: interface the whole table; in-slab from 1964; crustal from 1976 plus a step at Mw 7.5 from 1905 (Aysén 1960, Magallanes 1949).
- D-STA-06 Units: interface margin and seg1–seg7; in-slab shallow, intermediate, Jujuy nest; crustal forearc, arc, backarc, Patagonia.
- D-STA-07 The reference rates and b come from the full catalogue; declustered rates are the other half of the rate convention (D-IF-08).
- D-STA-08 Maximum likelihood on the completeness table with class and magnitude-error weights; 2 000 bootstrap resamples of whole nearest-neighbour clusters; large-event check with the cluster dispersion.
- D-STA-09 Two shapes per unit: tapered GR (Kagan 2002a, reference) and GR truncated at Mmax (Weichert 1980, tornado row).
- D-STA-10 Mmax = the largest weight-1 event of the unit + 0.2 (pad 0 / 0.4 a tornado row); the tapered corner from Mmax and b (Kagan 2002b, eq. 12), so both shapes release the same moment.
- D-STA-11 Fits give parameters (rate above 5.0, b, Mmax, corner); the source stages turn them into OpenQuake binned lists (bin rates from the fitted cumulative function, the tail lumped in the last bin).
- D-STA-12 b by the ESHM20 rule: own b with at least 30 complete events, else the family b. Every unit has its own b except Patagonia (crustal family b).
- D-STA-13 Declustering per family, Mw ≥ 4.5: nearest neighbour (Zaliapin and Ben-Zion 2013, d_f 1.6, from 1964) is the reference; Gardner–Knopoff, Grünthal and Uhrhammer windows are tornado rows. Declustered fits keep the full-catalogue table and Mmax.
- D-STA-15 Check figure: fits with weight-1 events only against all weights.
- D-STA-16 Stated in the paper: the excess of intermediate in-slab Mw ≥ 7 before 1964; the shortfall at Mw 5.0–6.4 in 1964–1975; with seven segments every unit passes the Mw ≥ 7 and ≥ 8 checks, seg3 and seg4 near the low edge.
- D-STA-17 Moment rates per unit, shape and pad are reported against χ μ A v (`stats-09/moment_rates.csv`): the seismic margin fit releases 0.56 of the budget at χ 0.8, the segments 0.13–0.46. No seismic branch is clipped above the budget.

## Interface
- D-IF-01 Two rate models, 0.5 / 0.5: seismic (the fits) and moment-constrained (the catalogue fit plus the plate budget). The moment-constrained model is rule H, the same on the margin and on each segment:
  - the catalogue GR (rate, b, tapered shape) is kept below the largest events;
  - the cap is the larger of the fitted corner and Strasser's median Mw for the unit's area (Mw = 4.441 + 0.846 log10 A; strasser_etal_2010 p. 944);
  - the rest of the budget goes into a Gaussian on the cap, σ 0.286, cut at ± 2σ (as the GEM hybrid, pagani_etal_2021 p. 230, but holding only the remainder, so the total equals the budget);
  - built on the full catalogue (χ μ A v counts all slip). Parameters in `runs/stats/stats-09/fits_geodetic.csv`, construction H.
- D-IF-02 Budget: μ 30 GPa, convergence 6.6 cm/yr, coupling χ 0.7 / 0.8 / 0.9 at equal weights, area the fault surface of the edge–50 km footprint (map area / cos Slab2 dip, 4–6 % above the map area).
- D-IF-03 Geometry: full margin or seven segments, 0.5 / 0.5: geometry can inhibit, not prohibit, multi-segment ruptures (1730 crosses two limits). Limits, ° S: 15.5 | 19.1 | 23.3 | 26 | 29.9 | 32 | 37 | 45.55, drawn perpendicular to the trench; seg1–seg7 from south to north; each limit has a published basis (`docs/methods/SEGMENTATION.md`). Complex faults on the Slab2 top from the western edge to 50 km (60 km a tornado row).
- D-IF-04 MFD tapered in the tree, truncated a tornado row; sources from Mw 5.5 (bin centre); integration distance 600 km.
- D-IF-05 Rupture scaling Strasser (2010), Thingbaijam (2017), Allen and Hayes (2017), 1/3 each; rake 90°; above the magnitude that fills a source, OpenQuake uses the whole surface.
- D-IF-06 Aspect ratio 1; 2 a tornado row.
- D-IF-07 (a, b) branches under the seismic model: 5th / ML / 95th of N(≥ 8.8, at most Mmax − 0.3), weights 0.185 / 0.63 / 0.185 (extended Pearson–Tukey), each pair the expected (a, b) at that percentile from the bootstrap.
- D-IF-08 Rate convention of the seismic model: full / declustered (nearest neighbour) 0.5 / 0.5; the four algorithms as tornado rows. The moment-constrained model uses the full catalogue only.
- D-IF-09 b: own / shared / whole margin, 1/3 each, under the full catalogue; own / shared under declustered.
- D-IF-10 Antarctic interface: PB2002 AN\SA trench, dip 30°, top 5 km, bottom 50 km, 66 065 km² of fault surface, not cut by the inset; geodetic only: χ 0.5, 1.82 cm/yr trench-normal (PB2002 poles, bird_2002 p. 6), b of seg1, Mmax 8.5; always on, not a tornado factor. Parameters in `stats-09`, unit `antarctic`.
- D-IF-11 No segmented geodetic tornado row (`seg_geo08` dropped): the moment-constrained model runs on both geometries.

## In-slab
- D-IS-01 Pattern: 2-D adaptive kernel (Helmstetter et al. 2007), n calibrated per class by the CSEP S-test (training before 2010, test after), at least 5 km; the final pattern uses all events.
- D-IS-02 Shallow and intermediate patterns are smoothed over all in-slab cells, scaled to their own fits and added; the Jujuy nest has its own region and source.
- D-IS-03 Pattern events enter as rates w / (t_end − T_c(m)), with T_c from the full completeness table, historical steps included, so a large event that happened is never missing from the map. The same for the crustal pattern.
- D-IS-04 Depth model (STATS): zone from the Slab2 top to top + 0.439 × thickness; three equal slices weighted by the smoothed share of events, hypocentre the median of the slice; our catalogue only (Riedel-Hornig et al. 2026 for testing). Tables `stats-06/depth_cells.csv`.
- D-IS-05 Tornado rows: one layer, lower zone limit 0.65 × thickness, Allen–Hayes intraslab, declustered rates.
- D-IS-06 One point source per cell, MFD the sum of shallow and intermediate from Mw 5.5, with the cell's depth distribution; the nest separate. A cell is dropped below 1e-8 of the branch total unless within 50 km of an Mw ≥ 7 event of weight ≥ 0.5.
- D-IS-07 Nodal planes per sub-class: the two largest types (each ≥ 10 %), one plane per type, the east-dipping plane, the best double couple of the type's summed moment tensor. Shallow normal 0/65/−100 (0.51), reverse 355/35/80 (0.49); intermediate normal 350/65/−90 (0.84), strike-slip 330/80/−130 (0.16); nest normal 350/65/−100. Table `stats-06/npd.csv`.
- D-IS-08 Mmax by D-STA-10, historical events included; b each sub-class's own fit (different mechanisms and stress states).
- D-IS-09 Rate convention as the interface seismic model: full / declustered 0.5 / 0.5, each with the three (a, b) branches.
- D-IS-10 Rupture scaling Strasser intraslab; Allen–Hayes intraslab a tornado row.
- D-IS-11 Grid 0.1° inside the in-slab area (Slab2 under the flat slab included; south of 44.27° S the edge–60 km band). Events east of the area and deep-focus events below 300 km enter no fit and no source.
- D-IS-12 STATS makes every table from the catalogue; IS builds the sources.
- D-IS-13 The Abe-converted 1904–1963 values (17g) are an in-slab Mmax comparison case in the fits only.

## Crustal and faults
- D-CR-01 Background classes forearc, arc, backarc, Patagonia, each from its polygon, one fit each, no (a, b) branches, own rate, b (D-STA-12), Mmax and corner; tables from 1976 plus 7.5 from 1905. Crustal events after interface mainshocks are kept.
- D-CR-02 Rate convention as the interface: full / declustered 0.5 / 0.5; the four algorithms as tornado rows.
- D-CR-03 Kernel: Helmstetter, n per class from its S-test curve, Patagonia 5; bandwidth ≥ 5 km, cut at 500 km.
- D-CR-04 Background point sources: the four classes summed per cell; a cell's nodal planes are those of its class; hypocentre 10 km; source Mmin 5.0.
- D-CR-05 Nodal planes per class, typed by P, T, B plunges (Frohlich 1992), two largest types (each ≥ 10 %), one plane each, best double couple of the summed tensor: forearc normal 150/55/−90 (0.45) and reverse 350/35/85 (0.55); arc south of 19.1° S strike-slip 10/90/180 (0.89) and normal 30/60/−125 (0.11); arc north of 19.1° S normal 320/45/−75 (0.53) and strike-slip 120/80/−15 (0.47); backarc reverse 10/55/95 (0.74) and strike-slip 135/75/−10 (0.26); Patagonia the Magallanes–Fagnano plane 110/90/0. The arc split is for mechanisms only. Tables `stats-06/npd.csv`, `crustal_cell_class.csv`.
- D-CR-06 Mmax by D-STA-10; arc 7.9 from Aysén 1960 (Mw 7.7); Aysén at 7.2 a comparison case.
- D-CR-07 Fault database A is the model: `data/raw/faults/faults_A_2026-11-22`, 138 faults (fields `sara_id`, `sara_flt`), plus Bajo Molle, Marga Marga, Laguna Verde, Carranza, Mejillones north, Valparaíso, Quintay, Santa María; San Ramón on the 25 proved CHAF strands (26.8 km). B (MASCSN26, `data/restricted/faults/faults_B_2026-11-22`) and B-mm are single-fault tornado rows, not published.
- D-CR-08 Fault properties: one average slip rate per fault; dip from the source text (range midpoint; ">60" 72°, "<45" 37°); CHAF-added faults 72° and 0.5 mm/yr; Liquiñe–Ofqui at the release's class rates.
- D-CR-09 Fault Mmin 6.0; faults wholly outside the crustal area are not sources.
- D-CR-10 Fault Mmax: Leonard (2014) on the fault area, or the system area where faults join.
- D-CR-11 Two fault systems, 0.5 / 0.5: segmented (single-fault sources, one reference MFD shape; six shapes as a tornado row) and multi-fault (Liquiñe–Ofqui by SHERIFS on a rupture set from the UCERF3 path rules).
- D-CR-12 ψ 0.6 / 0.8 / 1.0 at equal weights; seismogenic thickness 20 km; a rupture is dropped only for an unreasonable length.
- D-CR-13 Join of faults and background as the US NSHM 2023: per class, the background above Mw 6.0 is the catalogue fit minus the summed fault MFDs, never below zero; the arc bulge is reported.
- D-CR-14 Fault tree after the CR trials; for a quick run: linkage 0.5 / 0.5, single-fault pad 1/3 each, ψ 1/3, secondary traces 0.5 / 0.5.
- D-CR-15 The FaultQuake length cap (MASCSN26) is not used; reported at Puerto Williams.
- D-CR-16 The 1949 Magallanes doublet stays in the Patagonia fit; the join gives the rate above Mw 6 to the Magallanes–Fagnano source, so nothing is counted twice; the fit's failure of the Mw ≥ 7.5 check is stated.

## Magallanes–Fagnano
- D-MF-01 One system source, the main trace joined end to end (490 km), each country's database inside its border.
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
- D-HAZ-01 Rock everywhere: Vs30 800, Z1.0 40 m, Z2.5 0.6 km (in every site file); comparisons with other maps use their Vs30.
- D-HAZ-02 Integration distance: interface 600, in-slab 500, crustal 300 km; `pointsource_distance` 100 km.
- D-HAZ-03 Source Mmin: 5.5 for interface and in-slab in the tornado; Mw 5.0 in every family in the final run.
- D-HAZ-04 Working runs and the tornado at 475 yr; 2475 yr in the final run only.
- D-HAZ-05 16 Chilean cities in `data/raw/shapes/cities.geojson`, Arica to Puerto Williams; site grid 0.05° over Chile (`data/raw/grids/chile_005.csv`).
- D-HAZ-06 `strict = false` (the full-margin complex fault exceeds OpenQuake's rupture limit).
- D-HAZ-07 Final grid 0.05°, PGA, 475 and 2475 yr; on the grid the interface with Mmin 6.0 and 0.2 bins.
- D-HAZ-08 Machines rs1, rs28, rs37, pansito (`config/hosts.yaml`), one OpenQuake job at a time per machine; sessions only run jobs and fetch results there, and stop on an error.

## Figures
- D-FIG-01 The psha_chile8 figure code is ported as code; style in `docs/FIGURE_STYLE.md`.
