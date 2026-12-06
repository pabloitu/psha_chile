# PLAN

One session per stage, end to end. Each brief lists its stage's questions from `QUESTIONS.md`; everything else the session decides with the stated default and lists under "Defaults taken".

## Done
- [x] Setup: design, environment, references, porting map
- [x] DATA: frozen geometry and documented inputs → `data-09`
- [x] CAT: catalogue, magnitudes, classification → `cat-15` / `cat-17`
- [x] STATS: completeness, fits, declustering, planes, depth model → `stats-06`; moment budget and rule H → `stats-09`

- [x] METHODS_01 (24 Nov): method notes DATA, CATALOGUE, CLASSIFICATION, STATS in `docs/methods/`, every rule reviewed by Pablo
- [x] FIG_01 (rejected) and FIG_02 part A (24–26 Nov): figure audit and picks, `docs/FIGURES_audit_picks_2026-11-26.md`

## Next
- [x] STATS_07 (27 Nov): three uncertainty methods as tornado rows, whole sequences the reference → `stats-10` (with the files FIG needs)
- [x] CAT_5 (26 Nov): alternative catalogue with NonLinLoc depths (`cat-18`–`cat-21`), a tornado candidate
- [x] CR_01 (26–30 Nov): crustal sources `cr-20`: seismicity to Mw 6 where faults are mapped, multi-fault systems by SHERIFS and by the inversion; published for HAZ
- [x] CAT_06 (27 Nov): final catalogue `cat-22` / `cat-23` (every class total within 1 % of before)
- [x] NonLinLoc catalogue on the final recipe (27 Nov): `cat-24` / `cat-25`, tornado row
- [x] STATS_08 (27 Nov): final fits `stats-11` on `cat-23`; NonLinLoc row `stats-12`; nothing outside its spread. **Base closed (D-ORC-05).**
- [ ] Source method notes (interface, in-slab, crustal) in `docs/methods/`, reviewed rule by rule as the base
- [x] IF_01 (27 Nov): interface sources `if-02`, published for HAZ (Q-88 open: the largest rupture)
- [x] IS_01 (27 Nov): in-slab sources `is-03` (n = 3, historical events kept), published for HAZ
- [x] FIG_03 (27–29 Nov): the base figures final, 63 approved; registry `docs/FIGURES.md`
- [ ] FIG: interface (topic 59, `if-04`), in-slab (topic 58, `is-03`) and crustal (`cr-20`; list in CR.md, Requests) figures
- [x] HAZ_01 (30 Nov–1 Dec): GMM sets, hazard harness, `haz-01` (Santiago), `haz-02` (tornado, 21 sites), verdicts → D-LT-08
- [x] Declustering (1 Dec): rates from the full catalogue, declustering for the spatial pattern only (D-STA-07); review in the project document `psha_chile9/methods/DECLUSTERING_review.md` (not yet copied into `docs/methods/`)
- [x] CR_02 (1 Dec): effective coupling per method, single-fault rows at four couplings, shared-rate trial, completeness check (D-CR-19)
- [x] IS_02 (1 Dec): the four in-slab patterns tested on later events; nearest neighbour alone (D-STA-13)
- [x] IS_03 (1 Dec): the crustal patterns tested; nearest neighbour alone (D-STA-13)
- [x] Pruned trees (1 Dec): `if-05` (11 branches), `is-04` (3 paths), `cr-21` (12 paths), all published for HAZ
- [x] HAZ_02 part 1 (1 Dec): `haz-03`, the model at the 21 sites for three ground-motion sets, single-fault rows; `haz-04`, strip timing
- [x] `haz-05` (2 Dec): the PGA grid, three sets; maps drawn (D-HAZ-11)
- [x] CSN_01 (2 Dec): the CSN model run on our setup (`runs/compare/csn-01`); HAZ's factor-by-factor comparison of the interface (D-HAZ-12)
- [x] CAT (3 Dec): the CSN's magnitudes against ours (D-CAT-26)
- [x] BEM_01 (2 Dec): BEM relative rates as partition weights; class rates kept (D-CR-19)
- [x] IF_04 (3 Dec): the pruned interface, `if-06` (D-IF-12)
- [x] HAZ: `haz-06` (pruned model, 21 sites), `haz-07` (its tornado, 25 sites, with the trial rows) (D-HAZ-13)
- [x] CAT (3 Dec): homogenisation dossier in `docs/methods/CATALOGUE.md` section 4; 1730 kept; overrides of 1751 and 1575 prepared (D-CAT-26)
- [x] IS_05 (5 Dec): kernel n 7, power 2.0, floor 2.5 km; `is-05` (D-IS-01); together kept (D-IS-02)
- [x] IF_05 to IF_12 (4–6 Dec): the interface tree is the full margin alone; 26 tornado rows; Antarctic coupling 0.12 (D-IF-03, D-IF-10, D-IF-16)
- [x] GMM_02 (5 Dec): `gmm-03`; the set `proposed` and `csn_exact` (D-GMM-01, D-GMM-03)
- [x] CAT (5 Dec): 1647 rows prepared (D-CAT-27); four `proposed` rows wait
- [ ] Base update (6 Dec): CAT_09 (`cat-26` / `cat-27`, NonLinLoc `cat-28` / `cat-29`), STATS_09 (`stats-13`, `stats-14`); then `if-07`, `is-06`, `cr-22` on it
- [ ] Final round: the tornado rows to run; then `if-07`, `haz-08` (25 sites, `proposed` and `csn_exact`, rs1 / rs28 / rs80), the grid, 2475 yr, spectral periods
- [ ] GMM, open: Q-98 (Graeme's "downscale"); papers Al Atik 2010, Bommer 2010, Cotton 2006, Montalva 2017, Arteta 2023 (its range first)
- [ ] IS, open: Q-91 (in-slab scaling at the coast); the fine n–power grid (stopped by Pablo; not needed)
- [ ] IS: the in-slab scaling at the coastal sites (Q-91); `from50` ran as a trial row in haz-07
- [ ] References: add hocking_2021 and leonard_2014 to `docs/REFERENCES.md` (both read); still to fetch: Carvajal et al. 2017a (1730), 2025 (1877, 1868), Udías et al. 2012, Contreras & Boroschek 2015
- [ ] STATS, small: in `historical_checks.csv` mark a Hakimhashemi–Grünthal year equal to the band's oldest event as "no change found" (the 8.0 band's 1570)
- [x] GMM_01 (2 Dec): the fit redone on `cat-23` (`gmm-01`); the sets hold among the old candidates, Zhao 2006 and Montalva 2016 would enter as full candidates (Q-30)
- [x] CR_03 (1 Dec): the arc slip rate partitioned across all faults by orientation (trial; D-CR-19)
- [x] IF_02 (30 Nov): moment-constrained lists cut at cap + 0.5 σ → `if-04`; rows + 2 σ and budget from 10 km; the segmented branch's excess on 32–23.3° S a stated limitation
- [ ] HAZ, later: grid runs and 2475 yr (Q-33), comparison with the CSN and GEM maps (Q-66)
- [ ] Tornado and tree: `config/model.yaml`, rows (catalogue NonLinLoc, uncertainty methods, …), verdicts (D-LT-01)
- Figures: when Pablo builds a presentation or the manuscript, from the kept versions (D-FIG-02)
- [ ] Paper

## Crustal fault analysis (for the paper section on multi-fault ruptures; picked up again once the full hazard model exists)
Written down on 1 Dec so it is not lost (Pablo). The work itself is Brief CR_02.
- Three quantities, kept apart: ψ (input: the share of the slip rate declared seismic), the unspent slip (output of SHERIFS, its "NMS slip"; 0.40–0.44 on the Liquiñe–Ofqui, 0.05–0.11 on Fagnano) and the effective coupling ψ × (1 − unspent): single faults 0.80, SHERIFS about 0.46, inversion 0.26 (orchestrator's arithmetic, to be confirmed by CR_02).
- ψ scales every budget alike: it moves the level (the bump at Mw 6), not the unspent share. The unspent share comes from what differs between faults: relative slip rates, which faults sit in the longest ruptures, the rupture set, the target shape.
- The slip rates are class values (3.0 mm/yr on each of 34 main traces, parallel strands included). Trial in CR_02: SHERIFS with the arc rate shared among the strands at each latitude; if the unspent share drops, the rates were the cause.
- A slip distribution from the BEM model (in the BEM project, not in this repository) as the relative rates between strands: only if the shared-rate trial shows that relative rates matter, and only if it can be justified; not started.
- Single faults at four couplings (assumed 0.8, fitted to the Mw ≥ 6 count, as SHERIFS, as the inversion): at equal coupling the difference from the multi-fault model is linkage alone. UCERF3's "implied coupling coefficient" (field_2014 p. 1149) is the reference for a fitted coupling; SHERIFS's own text says an unspent share over 30–40 % needs a second look (chartier_2019).
- Completeness as a counter-argument (Pablo): if someone says the bump exists because Mw 6 events of the last century are missing, compare the Mw ≥ 6 count and the fitted coupling on the crustal table (from 1976) with the longer complete periods of the margin table (back to 1905 where the magnitudes are complete). Asked in CR_02; whether it lifts the rate is not known yet.
- Single faults cannot produce Aysén 1960 (Mw 7.7) without an unreasonable rupture; no coupling changes that.
- Results of CR_02 (1 Dec, D-CR-19): single faults meet the fit at ψ 0.11; SHERIFS at c 0.26–0.36; the inversion 0.26. The longer record lifts the Mw ≥ 6 rate by only 9 %, so the argument reads the other way round: missing events cannot explain the bump. The shared-rate run lowers SHERIFS to 1.08 of the fit but leaves 0.34 unspent, so relative rates move the level more than the unspent share; a BEM slip distribution would act the same way and stays an idea for the slip-rate discussion with the co-authors.
- Correction to the shared-rate trial (Pablo, 1 Dec): the secondary traces of the Liquiñe–Ofqui and the faults off the system also take part of the margin-parallel slip, so the arc rate is to be shared across all faults that cross a latitude, not across the system's traces only. The trial of CR_02 shared it among the 48 traces of the system (main and secondary) and left the 22 other faults at their own rates. The trial also took no account of orientation: it capped the plain sum of the slip rates of the traces crossing a latitude at 3 mm/yr and cut every trace by the same factor (`trials/sherifs_shared_rate/unspent.py`, `shared`), so an oblique trace lost as much as a parallel one. To redo, with every fault (the 22 included): on each transect across the arc, the sum of the faults' margin-parallel horizontal rates equals the arc total, where for slip rate s, rake λ, dip δ and angle θ between the fault's strike and the margin the rate is s (cos λ cos θ + sin λ cos δ sin θ), signs by convention: strike, rake and dip all enter (dip through the horizontal part of the dip-slip component; it drops out only for pure strike-slip or for a fault parallel to the margin). To check first: what the database-A slip rate is (net slip, horizontal, or the strike-slip component), and that every fault has a rake and a dip. Run as CR_03 (1 Dec): orientation alone removes 20 % of the budget; shared at an arc total of 3 mm/yr the model is at 1.40 of the fit (1.7 at 6.5 mm/yr), so partitioning narrows the gap and does not close it; all dips, rakes and slip rates are class values.
- BEM tryout (Pablo, 2 Dec: "we have time for a BEM tryout"), in a separate conversation in the BEM project, not here. Pablo's caveats on the existing model: made quickly, no control on the boundary conditions, no Antarctic plate, no friction or long-term control, faults unbounded and probably over-slipping. Use it for the relative rates between faults only, rescaled to an arc total, not for absolute rates. First step without a new BEM run: the exported rates of the existing scenarios as sharing weights, and whether the relative distribution is stable between scenarios. Hand-over: one table per scenario, a row per database-A fault id (the 70 faults of the region) with slip rate, rake or strike-slip and dip-slip parts, and a note on the boundary conditions; placed in `data/raw/faults/bem/` with its provenance. Then a CR brief redoes steps 3 and 4 of CR_03 with it.
- BEM tryout (2 Dec, `trials/bem_partition/`; Pablo: no substantial change): the relative rates of the BEM run (root to 50 km, base at plate speed) as weights moved half the budget off the main traces onto the secondary traces and the other faults; unspent 0.64 (other faults 0.80); N(≥ 6) 1.2 of the fit only because more slip stays unspent (effective coupling 0.29).
- Why slip stays unspent (orchestrator's reading of `cr-21/tables/mf_branches.csv` and `trials/sherifs_shared_rate/cr-20_per_trace.csv`, for the paper): SHERIFS keeps the regional GR shape, so with b near 1 most of the moment must go into the largest bins, which only the long linked ruptures reach; a fast trace that joins few of them can only spend in small bins, which the shape keeps small. The 3 mm/yr traces hold 93 % of the budget and 97 % of the unspent; traces in no multi-fault rupture leave 0.66, in 1–3 ruptures 0.45, in more than 10 only 0.08. Across the rows: jump 10 km 0.54, jump 15 km 0.40, jump 20 km 0.43 (longer jumps add nothing), Coulomb filter off 0.31 (links between the parallel strands help most), thickness 20 km 0.36. Spending more always adds Mw 6 events at fixed shape (Coulomb off: 2.0 of the fit against 1.8), so the unspent slip and the excess at Mw 6 are one excess seen from two sides: the slip-rate budget holds about three times the moment the catalogue supports. Candidate causes, not separable with class rates and four observed events: class slip rates too high on poorly connected strands; slip released aseismically or off the mapped faults; rarer ruptures larger than the set holds (the scaling law with larger magnitudes, HB08, gives the smallest Mw 6 excess, 1.2).
- Fitted couplings are analysis, not the tree: the tree keeps ψ 0.6 / 0.8 / 1.0 under SHERIFS and the inversion.

## Final run of 27 Nov: applied
Segments by footprints; new arc; no Moho fade; no Mw ≥ 8 rule (1600 own row); Aysén 1960 at the Centennial epicentre; acceptance tests drawn; moment constant 9.05; Antarctic 1.82 cm/yr; arc Mmax 7.7; three uncertainty methods; regional units for the faults; NonLinLoc row. Not applied, left to its stage: the depth-model kernel (IS); the Puerto Williams coordinates (HAZ checks them before its first run).

## Next base update (not now; one pass of DATA, CAT, STATS, then the sources read it)
Pablo, 29 Nov: another data update will come, probably as the final run. Collected for it:
1. Antarctic interface (D-CLS-14, decided 29 Nov): DATA builds the plane from 46.2° S, dip 15°, 5–50 km (`config/data.yaml` `interface.antarctic`); CAT switches the rule on (`config/catalog_antarctic.yaml` into `catalog.yaml`); STATS recomputes the Antarctic budget (area × 1.76) and the crustal fits (about 3 more weighted events south of 45° S); IF rebuilds the Antarctic source (Mmax 8.5 against 8.73 the area holds: to decide then); DECISIONS D-IF-10, D-CLS-07, D-CLS-13 and the method note reworded; figures that show the plane (39, 41) redrawn.
2. The Puerto Williams coordinates (DATA).
3. Catalogue (D-CAT-26): 1751 to Mw 8.5 by override (lomnitz_2004 p. 370); 1730 checked the same way; 1575 to Mw 9.0 once Hocking et al. 2021 is read.
4. Asked, not decided (Pablo in FIG, 1 Dec): the arc's nodal-plane split at 20° S instead of 19.1° S (a STATS setting, D-CR-05; planes unchanged, arc-north weights ± 0.07).
