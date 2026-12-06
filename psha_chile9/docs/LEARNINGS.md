# LEARNINGS

What earlier rounds (psha_chile4–8) taught us: methods tried and why they were kept or dropped, and pitfalls to avoid. Lessons only; the rules are in `orchestration/DECISIONS.md`, the open points in `QUESTIONS.md`. Reviewed with Pablo on 18 Nov; numbers are from psha_chile8 unless said otherwise.

## Methods tried

### Catalogue and magnitudes
- Deduplication with a magnitude criterion (|dM| ≤ 0.8) and fixed windows: dropped. The magnitude criterion biased the later calibration pairs, and fixed windows missed large duplicates (Arauco 2011 twice, CSN and GCMT 6 s and 59 km apart).
- Constant agency offsets (ISC +0.3, CSN +0.1, USGS −0.1): dropped. The offset grows with magnitude (mb saturates above about 5.2), so one shift over-corrects small events and under-corrects large ones, and b comes to depend on the floor. A full reverse-regression re-homogenization on top over-corrected ML.
- The A2 correction (published NEIC mb relation, a hinge on ISC mb above 5.2, offsets for Md and others, dithering) made b stop depending on the floor. It was a patch on Cabello's conversions; the rebuild replaced it with one relation per agency and scale, fitted against one reference Mw.
- Hand classes for unknown-depth events: withdrawn, chosen by hazard relevance instead of evidence. A neighbour vote for unknown depths: removed. Unknown depths now take the local class shares.

- With regional and W-phase Mw as the reference down to Mw 4, least squares, orthogonal and inverse fits on Chilean pairs convert within about 0.1 of the regional Mw at 4.5–5.5: the reference data carry most of the gain; the inverse fit adds a smaller one at the small end and keeps the mb saturation. Relations fitted on a reference that reaches less far down read +0.1 to +0.3 high at native 4–5.
- Abe's (1982) conversion reads 0.3–0.4 high for deep events; Abe's mB itself is within 0.1 of a measured Mw (median −0.08, 10 deep pairs). A fit of mB on Mw with shallow pairs is driven by the 1960 sequence (mB saturates) and is unusable.
- An event without a depth needs the all-depth conversion: the shallow relation lowered 1964–1975 events by 0.13, and a raw reference-origin depth is often a locator default.
- A random dither drawn per array changes every converted Mw when the event set changes; draw it per event (hash of seed, scale and id).
- Ruiz and Madariaga (2018) Mw after 1976 is the GCMT value rounded, mostly upward (7.62 → 7.7): a measurement goes before a compilation of it.
- Sources barely flag mining (6 events in the box); only 28 shallow events of Mw ≥ 3 lie within 10 km of the eight largest mines.
- Potin against GCCEL / ISC-EHB L1: 18–36° S below 30 km sd 4.9 km; south of 36° S sd 9.6; backarc sd 12.9; above 30 km −9.9 km; flat slab at ≥ 70 km +16.9 km, sd 27.5. Moving Potin out of those regions shifted 52 events of Mw ≥ 5.5 by more than 10 km (median 25 km).

- Interface-type thrusts with the best depths sit on Slab2 (median 1 km below; segments −1 to +4 km) and scatter 7 km, no more than their depth errors: the data give no offset and cannot resolve a width; ± 15 km holds 95 % of them. Offshore they read 4 km below, the known one-sided depth bias.
- Depth alone hardly beats a constant interface share with our depths (Brier 0.218 against 0.223) and clearly does with the depths of Riedel-Hornig et al. (2026) (0.18 against 0.25); the width matters mostly through the interface total.
- The gap in the in-slab depths just below a shallow slab top is made by the interface band and by counting weight-1 events only; with weights the distribution is continuous.
- Moving the band's limit from a slab top of 50 to 60 km turns historical events without a depth near Copiapó (slab top 55 km) from in-slab into split.
- For the historical events of southern Peru and northern Chile, Comte and Pardo (1991) and Dorbath et al. (1990) state classes with reasons (tsunami, inland damage); Tabla A1 of Bravo Sagua et al. (2026) gives classes without a basis and disagrees for 1878.
- Tuning run ahead of the brief that owns it was stopped: a parameter is tested where its effect can be seen (the band width after the fits), and the method stays simple and explainable.
- The classification of 200 000 events takes 9 s; estimates from psha_chile8 run times were far too high.

- A band narrower than the depth errors moves interface events into crustal and shallow in-slab by the error alone; judge the width by how the interface total changes when sharper depths replace ours, not by scores against withheld mechanisms (they could not tell 10–15 km apart).
- The interface mechanism test's hard cut at m = 1 removed the whole interface share of near-passes and poorly determined planes; clearly non-interface mechanisms (normal, strike-slip, m > 2) must keep the power to remove interface weight, above all near the band's down-dip end.
- A crustal fade to 20 km below the slab top gave about a third crustal to in-slab normal events near the trench, where only 7 km of upper plate lies above the slab; with our scores averaged over the depth error, the fade counted the error twice.
- Timing relative to a large interface event is not evidence of a class: in-slab and crustal events occur in the same sequences (Pichilemu 2010, Michilla 2007, Iquique foreshock 2014).
- Single depth outliers can decide a large event's class (Acarí 2013: EHB L1 17–25 km deeper than four other agencies); compare the agencies before trusting the depth order for Mw ≥ 7.
- A regional relocated catalogue (Riedel-Hornig) is a good control but not a correction: shifting Slab2 or our depths towards it made blind scores worse.
- The FDSN QuakeML of the ISC Bulletin and ISC-EHB carries no depth errors; the ISF format does. Potin publishes rms only (a fit quality, not a depth error); formal errors underestimate true errors (sippl_2018 p. 5).

- Reported depth errors are formal and too small (50–65 % within 1σ against GCCEL); a 5 km minimum brings them to 68–76 %. With them, class totals moved by < 1 %; the events that move are the ones with reported errors.
- A reported σ in the hundreds of km (ISC, CSN in ISC, 1999–2001) means the source does not know the depth: treat σ > 20 km as low quality and take the next source.
- Potin's thesis: LOCIN gives a posterior density per event but only seven reference events show its contours; Insight assesses only the velocity model, so the catalogue has no per-event error.

### Old classifier (cat_handler_2)
- First-match rules (position against Slab2, arc polygon, trench, mechanism) plus 18 hand overrides: neither checkable nor reproducible. Hence class weights.
- Its weak spots: many events were interface only because the depth was unknown and the slab shallow; many unknown depths over the deep slab stayed unresolved; sub-slab events clustered under the flat slab and next to Jujuy. Unknown depths need a rule of their own.
- Code names and display names differed, and "intraslab" meant both a family and a class. One name per class, the same in code and figures.

### Completeness
- Tables read by hand (KS in 10-year windows, edited): defensible, not reproducible. The table must come from a rule in code.
- Shape-based Mc needs the small events: on a set cut near the fit floor every method reads the cut back. Read Mc with events from Mw 3.5. Maximum curvature reads too low everywhere: not used.
- Completeness belongs to place and time, not to the class. One Mc for the whole margin reads too high (regions with different b add up to a curved distribution), and a class-only series in a quiet segment cannot see its own history. Read Mc on all events, region by region.
- Mc by b-stability or KS reads too low in small samples (about 2 000 events needed); Mc maps with few events per cell are biased low.
- Rules that compare rates between periods (Stepp, change points, a joint likelihood) take the sequences of 2010–2015 as the normal level and call earlier periods incomplete. They work on stationary synthetic catalogues: the problem is the rate change, not the code.
- The rate rule is one-sided: it objects to too few events, never to too many, so it cannot see an excess (old in-slab magnitudes). On synthetic catalogues it puts historical steps decades early. Call it cautious, not validated.
- Tried and dropped: an ensemble of perturbed tables; a stationarity audit; a network-history table; a change-point table; a table read on crustal events alone. Each moved the table without good reason or failed the large-event check.

### b-value and rates
- Weichert on the completeness table is the reference: on synthetic catalogues built like ours it recovers b and rates and its intervals hold the truth about as often as they should. Aki–Utsu and least squares scatter much more.
- Kijko–Smit agrees with Weichert when the table fits: a check of the table, not a second b. b-positive needs no table: a cross-check, noisy for small classes.
- Converted magnitudes overcount (their errors push events above any threshold). The weight exp(−β²σ²/2) per event brings converted and measured counts together. Weight every event the same way; never move magnitudes.
- Tapered and truncated lines give the same b and rates up to about Mw 7 and part only above. A corner at the observed maximum gives the moment of a line truncated 0.2 above it.
- A small class cannot hold its own b; with the family b each crustal class reproduces its old large events. Borrow b, keep the local rate (rechecked in Q-61).
- In-slab classes keep separate b: their mechanisms and stress states differ (shallow mostly reverse, intermediate mostly normal). That the data could not tell them apart only says pooling is allowed, not that it is right.
- The large-event check (fitted against observed counts at Mw ≥ 7 and 8) is the most convincing test of b. Keep it on every run.
- Split events (weights between 0 and 1) change the rates, hardly b: weight-1 events alone give about 0.4 of the forearc rate, 0.5 of shallow in-slab, 0.75 of the interface.
- Over the shallow slab the crustal rate is mostly fractions of split events; check it against weight-1 events and hidden mechanisms (Q-68) before trusting it.
- Tried and dropped: the joint fit of b and detection (Ogata–Katsura; below Mw 5 the catalogue mixes regions and agencies); random-effects pooling; b averaged over floors. Kept as diagnostics: fits per epoch, b against the fit floor.

- On cat-05 the three completeness choices (the unit's own region, the margin table for all, each event by its latitude band) give the same fits within the bootstrap spread: the choice is one of wording.
- The Abe rule of D-CAT-15 removed the in-slab excess before 1964 at Mw ≥ 7.5 but moved it to Mw 7.0–7.4 (12.6 observed against 4.4); 13 of the 20 intermediate events of Mw ≥ 7 in 1905–1963 are still Abe mB values.
- Below a floor of 5.0, b moves by more than its spread and in opposite directions per family (interface up, shallow in-slab and crustal down): the magnitudes below 5, not the seismicity.
- Keeping the empty bins above Mmax in the tapered likelihood moves b by ≤ 0.001; the effect found for the open line (B11) does not come back.
- Lowering the magnitude until Hakimhashemi–Grünthal returns a year gives the year of the smaller events; the year jumps by a century per 0.1.
- The Mw 7.0 step at 1905 or 1920 changes the interface N(≥ 7) by 1 %.
- Moving an interface segment limit (26 → 23° S) moves a large-event mismatch from one segment to the next; the fits alone cannot choose a segmentation.

### Declustering
- Window methods (Gardner–Knopoff and its variants) and nearest neighbour give very different catalogues: GK removes most interface events and lowers b strongly; NN removes fewer and keeps b. The algorithm matters for rates, b and patterns.
- The full catalogue is strongly clustered: bootstrap whole clusters, not single events.
- Keep the largest event of a cluster, not the first: keeping the first dropped great mainshocks for their foreshocks (Valdivia 1960, Iquique 2014).
- Decluster per family: run on all classes together, both methods remove crustal and in-slab events as interface aftershocks.
- Nearest neighbour with the threshold set on the modern record links great historical events decades apart, and its two-Gaussian threshold counts some background events as clustered. State both as limits.
- The GK hazard increase is a b pivot (b about 0.94 → 0.74 on the margin), not evidence. b-positive, insensitive to clustering, gives about 0.88, near NN: the full-catalogue b may be slightly raised by aftershock sequences.

- Uhrhammer's windows remove Iquique 1877 (Mw 8.9) and 1869 as aftershocks of 1868, and 1971 and 1975 into 1960: at Mw 9 its distance window covers half the margin.
- The window methods raise in-slab N(≥ 7) by × 1.4–1.9 (b pivots down); nearest neighbour leaves it within 7 %.
- ESHM13 used penalised likelihood and replaced many results by expert judgement; ESHM20 uses own b with ≥ 30 complete events, else the super-zone b (danciu_2021 p. 46–47). The penalised b with EPRI prior widths is practically the own b.
- The arc's own b from 1976 (1.09) rests on events below Mw 6.5; with Aysén 1960 in the table it is 1.03.
- A completeness step is justified when the events it brings in were observed and the margin table supports the year; the crustal area alone cannot test it.

- A representative plane from separate medians of strike, dip and rake falls outside its cluster for scattered types; the summed moment tensor of the type sits in it. For small scattered groups its best double couple can be far from any event (in-slab shallow strike-slip 75° on average): keep only the two largest types.
- For dip-slip mechanisms both nodal planes strike the same way; a "trench-parallel" rule does not pick a plane, the dip direction does.
- The catalogue alone puts the 95 % in-slab zone at 0.439 of the Slab2 thickness, Riedel-Hornig at 0.475; the catalogue shows the double seismic zone as two peaks at 0.12 and 0.30.

- A class can be split for mechanisms only, at an existing limit (the arc at 19.1° S), when the parts differ in style and each has enough weight; the rates stay with the class.
- Extending the geometry north (17.1 → 15.5° S) raised the northern interface rates by about a third: compare old and new over the same band before reading moves as changes of method.

- Unrounded class weights doubled the rows with weight > 0 in the mixed classes (forearc 426 → 896) and raised the forearc rate by about 16 %, inside the bootstrap band; the other units moved by less than 4 %.
- The in-slab depth model reads each event's depth as a point; the depth σ reaches it only through the in-slab weight, so new depth errors left the 95 % fraction unchanged.

### Clustering in the hazard (spin-off)
- A negative binomial with one dispersion α for all magnitudes, applied per source, makes great earthquakes bursty: on the margin fit, 8–10 M ≥ 8 in some 50-year windows. Applied per rupture, the sum over many ruptures collapses to Poisson. α must fall with magnitude and be applied at source level; stochastic event sets bypass the occurrence model entirely.

### Spatial pattern
- Weighting pattern events by their completeness period let single early events dominate a city's rate (one event made most of Concepción's in-slab rate). Check the share of each city's rate from its largest single event whenever old events enter the map (Q-58).
- A calibrated Gaussian kernel and the power-law kernel gave nearly the same result; the number of neighbours matters more than the shape.
- Zoning by latitude: rejected. Masking or clipping the grid under the coast moves or deletes rate: neither adopted.

### Interface
- A time-dependent moment-deficit branch was rejected; the geodetic branch is a moment balance (revisit with Q-11).
- Mmax by moment closure (northern segments would need 9.2–9.4): a diagnostic only.
- Old tornado: aspect ratio, Allen–Hayes, top and bottom depth each moved the hazard by up to 5–10 %; tapered against truncated about 3 %.
- Classification tolerance and default-depth events moved the hazard by ≤ 5 % (Puerto Montt 9 %).

- The northern Chile gap is two or three pieces, not one: 1877 was probably only 20.5–22.5° S (vigny_2022, metois_2013), and the Arica bend has not broken since 1868 (giovanni_2002).
- Segment limits from coupling, structure and rupture ends agree within about 0.5° at Mejillones, Taltal and La Serena; Arica is the least certain.
- At Arica the trench strikes about N36°W: a segment limit along the parallel puts its down-dip end about 120 km off; draw limits perpendicular to the trench.

### In-slab
- Old intermediate events of Mw ≥ 7 are almost three times as frequent before 1976 as after. Completeness cannot make an excess. Measured cause: the deep Abe (1982) values read about 0.36 high and are most of the old Mw ≥ 7. Ruled out: deep-focus events, class weights, merging shallow and intermediate, an in-slab-only completeness table. What remains is a bend of b below about Mw 5.8.
- One fraction of the Slab2 thickness (0.475) holds along the margin, across magnitudes and in both depth sets; a 95 % depth per place follows the worst depths instead.
- Old depth rule (top + 7.5 km) against thickness fractions, separate against pooled b, Mmax pad: each ≤ 4–7 % of the hazard.

### Crustal and faults
- The first multi-fault attempt (moment partition, pairs at fault ends within 5 km) was aborted; hence the SHERIFS route.
- Fault depth from crustal seismicity (D90) piled up at 30 km because the old classifier capped crustal depths there. Take D90 from clearly crustal events with good depths, away from the slab (Q-20).
- The fault count test: full coupling over-predicts the observed Mw ≥ 6 near faults, mostly at Liquiñe–Ofqui; the data pull ψ down (Q-22).
- FaultQuake's length cap cuts long faults far more than short ones (it halves Ushuaia's hazard) and is not a coupling. If fault moment must fall, cut it evenly with ψ and say why.
- Faults carried about a fifth of the crustal rate at Mw ≥ 6 in an earlier round; recompute.

### GMMs and sites
- A GMM that needs inputs we do not have cannot be in the tree (Idini et al. 2017 needs a soil class).
- A soil series at Vs30 380 squeezed the in-slab GMM spread through the nonlinear site term: compare models on rock (Vs30 800); comparisons with other maps use their Vs30.
- GMM choice is the largest epistemic term everywhere (in-slab most).
- On Chilean records the global NGA-Sub models predict too low at short periods; their South America versions halve that.
- Interface event terms rise with depth and events at 40–60 km are underpredicted, possibly partly the interface / in-slab boundary of the classification.
- LLH weights over many GMMs come out nearly flat; rank shares from the bootstrap separate the models better. LLH weights alone cannot justify the tree.

### Sensitivity
- Integration distance 400 against 500 km: little difference.
- The family split is exact (proven) and within about 1 % by sampling.
- Single-GMM results need no jobs of their own: each model's curve is in the realizations of the set job.
- A geodetic branch copies the b of the seismic fit; under a declustered b the same moment moves into large events (Q-56).

- Interface (STATS_06): a moment budget per segment must be checked against the summed record of large events; each segment can pass alone while the sum fails (rule H with a 0.5 box: 18 Mw ≥ 8.5 since 1550 expected against 8).
- Interface (STATS_06): moment budgets use the fault surface (map area / cos dip), 4–6 % above the footprint map areas.
- Interface (STATS_06): the magnitude a unit's area holds comes from Strasser's direct Mw(A) regression (p. 944), not the inverted log A(Mw), which reads 0.2–0.4 higher.
- Interface (STATS_06): GEM's published hybrid (whole budget in the characteristic part, higher bin wins, list cut at Mchar + 0.5σ) releases only 40–60 % of χμAv and can end below observed events; keep the GR moment and put only the rest in the characteristic part.
- Interface (STATS_06): raising the corner alone (Rong et al. 2014) to fill a segment's budget gives earthquakes larger than the segment (Mw 9.8–10.1); a corner must be capped by the area.

- Process (METHODS_01): every rule the code applies goes into DECISIONS; the review found rules that lived only in code (pre-1964 depth quality, σ per kind of Mw, the Antarctic rule, the crustal cap, the share bins).
- Process (METHODS_01): a number in DECISIONS carries its run id; numbers drift with upstream runs (weight-1 interface share 0.79 in `stats-01`, 0.25 in `stats-06`).
- Process (METHODS_01): one moment–magnitude constant across stages, checked when code is ported (9.05 in STATS against 9.1 in the catalogue gave an 11 % gap).
- Process (METHODS_01): a method needs its reference when it is adopted; the cluster bootstrap entered without one.
- Figures (FIG): a figure Pablo settled is never redesigned; a redraw changes the data and what he wrote, nothing else, and is shown next to the version it replaces.
- Figures (FIG): the basemaps have content only to 65.1° W; STATS runs keep fit summaries only, so a figure with bootstrap bands cannot be redrawn from a run.
- Fits (STATS_07): resampling whole sequences leaves a dominant sequence out of 37 % of the resamples; on seg1 that sets the lower branch. A negative binomial widens the count, not b; at the branch magnitude the band is set mostly by b. Year blocks undercover where sequences outlast the block.
- Fits (STATS_08): reading a segment's Mc(t) on its footprint instead of its latitude band moved its Mw 5.0 step by up to 36 years and its b by up to 0.05; moving the events alone moved b by 0.01. A footprint rule needs a nearest-footprint fallback (1600, 1784 lie outside every footprint).
- Catalogue (CAT_06, STATS_08): NonLinLoc depths for Potin move the class totals by ≤ 1.5 % and the fits by under their spread; their effect is on the in-slab depth model (zone fraction 0.439 → 0.454).
- Crustal (CR_01): SHERIFS as published spends 50–63 % of a slip budget on the Liquiñe–Ofqui at 15 km; the unspent share, not ψ, sets the seismic slip. The Patagonia model above Mw 6 is the Magallanes–Fagnano system alone.
- Crustal (CR_01): UCERF3's inversion weights do not make the slip rates win when the budget holds several times the moment of the target: the MFD rows win and the slow faults are fed first. The remedy UCERF3 names is one coupling coefficient on every fault (field_2014 p. 1149); with it, ψ no longer moves the result.
- Crustal (CR_01): the Liquiñe–Ofqui budget is three times the catalogue's moment and the database rate (3 mm/yr) is below the published ones (6.5–25): a low seismic fraction or a short catalogue, not slip counted twice.
- Crustal (CR_01): the original SHERIFS never seeds its sampler; identical inputs differ by a few per cent to ± 10 %. Average several runs.
- Hazard (CR_01): OpenQuake 3.26.2 recurses without end on a multi-fault source name with a character beyond latin-1 (an en dash).
- Process (CR_01): a blind audit by readers without the session's conclusions found three wrong statements in the report; do one before a method is published.
- Interface (IF_02): cutting the characteristic Gaussian lower while holding the budget moves moment into smaller, more frequent events; check the record at Mw ≥ 7.5, not only at the top. A tail above what a surface holds can hide a budget too high for the record.
- Interface (IF_02): a budget "from 10 km" removes only about 8 % of the interface surface (the western edge is 6.5–11 km deep); the 23 % growth against psha_chile8 was mostly the extension to 15.5° S.
- Hazard (HAZ_01): OpenQuake keeps the source branch ids but renames the GMM branches; match GMMs by their model text. Section ids must be unique across sections files in one job.
- Hazard (HAZ_01): writing poes with four decimals turns 0.002105 into 0.0021; write six significant digits.
- Hazard (HAZ_01): Arteta et al. (2023) does not saturate above Mw 6.75 (σ 0.88): on long multi-fault ruptures it gives several times the NGA-West2 hazard far from the faults. OpenQuake 3.26 sets the volcanic path distance to zero.
- Hazard (HAZ_01): a row measured against the ML fit shows the width of the percentiles, not the effect of the method; measure a method against its matching row.
- In-slab (check, 30 Nov): a city-level change between versions can come from a handful of relocated events (deep to interface at Concepción, −21 %) while the margin rates agree within 5 %.
- Pattern (IS_02, IS_03): window declustering removes persistent intermediate-depth clusters (Calama) and recurring swarms (Aysén 1991, 2007) as aftershocks; later events land there, so nearest neighbour scores better where the choice matters. The S-test fails first for the sharpest pattern; the paired gain per event says more.
- Crustal (CR_02): the coupling at which a fault model meets the catalogue is a property of the region (the fit's moment over the budget's), not of the method; the methods differ in what they leave unspent. SHERIFS's unspent share does not move with ψ and sits on the fast traces that join few ruptures.
- Crustal (CR_02): with four observed events the 16–84 % interval of the count spans a factor of 3.5; say what it excludes and what it does not.
- Hazard (HAZ_02): OpenQuake's `width_of_mfd_bin` acts only on parametric MFDs; incremental lists need rebinned files.
- Process: a tree trimmed after the tornado is a selection; rebuild it from the same fits and check the kept files byte for byte.
- Comparison (HAZ, 3 Dec): to compare two source models, put both on one frame (same GMMs, site, settings) and swap one ingredient at a time from both ends; five binary ingredients are 32 combinations in one job, and the Shapley shares show the interactions.
- Comparison (HAZ, 3 Dec): a refit on a changed catalogue re-measures Mc(t); to isolate the catalogue, hold the completeness tables.
- Catalogue (CAT, 3 Dec): another catalogue's magnitudes can move the interface rates through the events at the fit floor (conversions near Mw 5), not the great events. Compare conversions at Mw 4.5–5.5 first.
- Catalogue (CAT, 3 Dec): a value in a raw literature table needs its page; our `rm2018` table carried values for 1751 and 1730 that the paper does not give.
- Classification (HAZ, 3 Dec): class weights put a third of each split event into the in-slab at shallow depth under the coast, where the in-slab GMMs are strongest: 16 % of the in-slab rate carried 18–57 % of the coastal in-slab hazard. Check where a family's rate sits against the sites before reading its share.
- Interface (HAZ, 3 Dec): Leonard (2014) is a crustal relation ("interplate" means crustal faults in active regions); on 24 Chilean slip models Thingbaijam (2017) overstates the ruptures from Mw 8.1 up, Strasser (2010) and Allen–Hayes (2017) cannot be told apart.
- Hazard (HAZ): OpenQuake mixes sources that share an id across the branches of one job; test a tree job by setting one of its paths against the same path run alone.
- Hazard (HAZ): size a grid from per-job start-up plus per-site cost; the strip estimate gave 14 h, the grid took 5 h.
- CSN model (CSN_01): its OpenQuake input is `github.com/frabravo/MASCSN26` (interface, faults, 4 of 7 background zones; no in-slab, no logic trees); `MASCSN26.csv` stops at the top of their levels, so it is a lower bound where it shows that value.
- Process: a tornado row of an upstream stage is built in the same pass as the reference, or it forces a return to that stage.

## Pitfalls

### Magnitudes
- Cabello's file relation differs from its paper, and several native scales enter as Mw unchanged. Convert from native magnitudes only, and validate every relation against GCMT on pairs matched by time and distance alone.
- Forward fits (Mw on the native magnitude) are biased: GCMT has few small events, so at low native values only events with a high Mw are paired; small events are pushed up, the catalogue heaps, b comes out high. Regress the native magnitude on Mw and invert; this needs a scale reported at every size (mb, ML; not Ms).
- ISC mb and NEIC mb errors are strongly correlated: averaging them does not halve σ.
- Potin's magnitudes are the CSN bulletin values; its early coda values are unreliable.
- Heaping and combs: a conversion with slope below 1 plus rounding puts two native values in one bin and leaves the next empty; step offsets leave gaps. Dither within the native bin (uniform, or the truncated exponential of Stallone and Spassiani 2026) and use continuous corrections.
- A magnitude limit on a converted value is a cut on a noisy value and biases the count; a test that passes is not proof: check against withheld measured Mw.
- Converted mb reads about 0.1 high against regional Mw at 5.0–5.5; cause not found.
- Agency-dependent magnitudes show up as completeness steps and a floor-dependent b, not as an obvious error.
- Converting every ISC agency costs homogeneity and adds little.
- After any change of a magnitude rule, look at the largest events one by one: rate, b and histogram tests do not see a few large events moving by 0.5.

### Locations and depths
- Each agency has its own default-depth spikes (not only 0 / 10 / 33 / 35 km); ISC fixed depths at odd values are its locator's regional grid, ISC-EHB L1 fixed depths are depth-phase depths. Find defaults as histogram spikes per agency, and use the catalogues' own quality flags.
- ISC-GEM depths are ISC-EHB copies; GCMT centroids are about 12 km deeper than hypocentres.
- Potin is excellent at 18–36° S but poor south of 36° S, in the backarc, above 30 km, and 25–60 km too deep under the flat slab; distant CSN events can be off by 100 s and 900 km.
- GCCEL is a shallow benchmark and one-sided offshore (depths there 5–12 km shallower); teleseismic locations sit about 20 km east of GCCEL in the far south.
- A cut on depth σ is a cut on depth (σ is set per source and depth range): select depth sources, not σ values.
- Riedel-Hornig and Potin agree under the flat slab because both use Chilean stations only; their agreement is no test there.

### Matching
- A magnitude criterion makes calibration pairs circular: match by time and distance only, wider windows for large events, check new large pairs by eye.
- Sources list events twice (the unreviewed ISC Bulletin, Potin, ComCat).
- Before 1964 the same event differs by up to 13 s and 260 km between catalogues.
- Cut the domain on the final location (relocation moved events across the border).
- Dates and times can be wrong in a source (local time, swapped day and month): check large events against two sources.
- The legacy USGS moment tensors of 2010–2011 in ComCat carry wrong moments.

### Classification
- Depth against Slab2 hardly beats one constant weight per place; test a rule against withheld mechanisms before tuning its inputs.
- The number of split events is not a quality measure: a sharp band edge inside a continuous depth error splits every event near the edge.
- With our depth errors no rule classes more than about two thirds of the shallow-slab events right.
- Misfit plots against one mechanism hide the other mechanism families; the Kagan angle mixes plane and slip.
- Per-cell in-slab depth statistics jump at the 50 km slab-top line because of the interface band (Q-46).
- In Riedel-Hornig thrusts form a layer about 5 km below Slab2: most likely the interface with Slab2 slightly shallow, not in-slab thrusts (Q-69).

### Large events
- Split events without depth leak great events into small classes; list the split events behind any crustal Mmax or N(≥ 7).
- A literature class reaches the classification only through a row of the overrides file.
- Count independent determinations, not catalogues: every Mw 7.7 of Aysén 1960 traces back to one paper.
- A converted magnitude depends on the depth: rerun the magnitude step after depth hints.
- Tsunami validity grades the tsunami, not the earthquake.
- Large historical events north of 17° S carry unchecked classes (southern Peru giants; two 1600 events may be volcanic): check them before moving the domain north (Q-55).
- Withdrawn claims (so they do not return): "Cabello Mw 0.4 too high at M 4–4.5" was a binning artefact.

### Fits
- Say which question a test answers: "does the correction make the fit pass?" and "is the rate constant?" can answer differently.
- A count ratio without the magnitude-error weight overstates a rate change; a weight on part of the events makes results depend on the rest. One rule for all events.
- Empty bins between the largest event and Mmax raise b in small classes; an open line above Mmax adds too many large events.
- A cumulative plot carries an excess at large magnitudes down into every point below it: judge the fit bin by bin, period by period.
- An Mmax set by a split event is set by its weakest property: use weight-1 events.
- For small classes the table moves the result more than the estimator; the bootstrap does not contain the table. A fit that leaves out the old large events can be tested against them.
- Completeness steps too close together make the fit swing; a table read as a lookup gives nonsense b.
- Anchor the rate at the first complete magnitude; never change b without refitting the rate; b/√N is too optimistic.
- Sequence-rich short windows raise b; Mc and rates must use one basis (full or declustered).
- Snap magnitudes to the 0.1 grid before binned methods; check what a loader keeps before calling a method blind.
- Moving magnitudes for the error correction biases them: weight the counts.

### Source models
- Magnitudes are bin centres and OpenQuake's `min_mag` is the first centre; edges shifted every source 0.05 low, and mixed conventions once gave faults half their rate. One convention, in one place, with a moment-balance test per source.
- Zero or missing fields in fault files fall back silently (13 Fagnano segments had max_mag 0); the same trace can appear in two databases.
- The no-fault baseline must use the uncapped background grid.
- Trimmed point-source MFDs drop trailing zero bins: compare with ≤, not ==.
- The fault–background join must meet in the same bin: the first fault bin is the first lowered background bin.
- UCERF3 thresholds alone make branching chains that drain slip; SHERIFS keeps one slip budget per fault, so a partly ruptured fault cannot be represented.
- OpenQuake 3.27 multi-fault files: comma-separated section ids, one planar surface per section, ids unique across files.
- Classes on the same cells: write one point source per cell with the summed MFD (same hazard, about half the run time).
- Key caches by their inputs, not by a date.

### Hazard
- Realization order is not the tree order: write labels into the tree and read them from the datastore; sortable ids; check that the weighted mean of the realizations equals the stored mean; a physical guard (no-fault branch lowest).
- Keep the calculation id and build with every result table.
- Different Mmin across families in one job is fine; Mmin must meet at joins, and runs that are compared must share it.
- Fault sources above 52 000 ruptures need `strict = false`.
- Check for stale jobs before a batch (rows "executing" with no live process); know whether a job is in preclassical or classical.
- Sites come back sorted by longitude: match by coordinates.
- hazard2csep: mesh, precision and depth-factor traps; compare projected rates with the source totals.

### Working
- A check that finds a problem tends to produce a patch rule for a few events. Before adding one, ask whether it has a citation or whether a stated limitation would do.
- Pablo does git by hand; an automated commit script once deleted working files.
- The file bridge sometimes writes the old version: re-read and compare after every write.
- Code tested without OpenQuake or Slab2 is untested for those parts; say so.
- A process pool with numpy needs `OMP_NUM_THREADS=1`.
- Old folders hold stray copies of files: check which copy is imported before editing.
- A lookup of "the newest run" must skip unfinished runs: another session may be writing one.
- A shapefile's `.cpg` carries its encoding; readers that ignore it show UTF-8 as "Ã" mojibake. Check with GDAL before calling a file broken.
- A statement that a trace lies on given strands needs a distance check: the MASCSN San Ramón trace ran 17.6 km past them.
- `.gitignore` entries without a leading slash match at every level (`archive/` would hide `orchestration/archive/`).
- Shapes rebuilt by scripts pick up float noise (8e-12°) on straight sides, and a grid rule "inside or on the boundary" then drops a row: count boundary centres within a tolerance and check boundary rows after every rebuild.
- A rebuild script that writes `data/raw/shapes/` overwrites an unsaved QGIS edit: copy Pablo's saved file aside first.
- `tidy_classes.py` needs the arc to reach past the area's sides, or forearc and backarc join through a hairline.
- Trial classifications on a trial DATA build take 12 s, and E–W sections show at once which side a sequence falls: check class lines that way, not on maps.
- PyQGIS renders a QGIS project headless; at 96 dpi a 0.26 mm line falls under a pixel on a 0.004° grid, so render at about 200 dpi; check symbol opacity too.
- Shapes edited in QGIS: draw one polygon and derive its neighbours from it; drawing shared borders twice leaves invalid geometry and slivers. Shapes made by sweeping (union of shifted copies) leave repeated nodes and a sawtooth; build them as single polygons.
- `conda run` does not pass a heredoc on stdin: write scripts to files.
- psha_chile8 `data/SHA256SUMS` no longer matches its fault files (`faults_gem_extra_*`); the copies in `data/raw` are the current files.

## Why the psha_chile9 design is this way
- Four generations of fit code and hand edits left no reproducible path: one builder per stage.
- Hard-coded dates went stale: settings in config, a stage reads the newest run before it.
- A shared input published five times a day meant five rebuilds: update against change reruns.
- Decisions lagged in session logs: sessions report, the orchestrator writes DECISIONS.
