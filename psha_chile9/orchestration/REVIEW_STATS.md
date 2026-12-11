# REVIEW_STATS: review of `src/psha9/stats/` (REV_STATS, 11 Dec)

Brief: `orchestration/REVIEW.md`, Brief REVIEW_01. Group: `src/psha9/stats/`, `tests/test_stats.py` (and the four other test files of the stats modules), `config/stats*.yaml`. Run reproduced: `stats-13`.

## Report REVIEW_01 STATS

### Main result: mismatches and values without a source

**Mismatches with the page (3 rows, 2 findings)**

1. **The Antarctic plate poles have the wrong sign of longitude.** `config/stats.yaml`, `geodetic.antarctic.poles`: AN 64.315, **83.984**, 0.8695 and SA 54.999, **85.752**, 0.6365. The table (bird_2002 p. 6, Table 1, "Pole Longitude, deg. E") gives **−83.984** and **−85.752**.
   - With the table's signs the AN–SA pole is at 86.4° N, 40.7° W, and the trench-normal rate on the plane's trench is **1.97 cm/yr**. The run records 1.80 (1.82 on the old trench, the typed `v`).
   - By D-IF-10 the hazard does not move while the Antarctic rate is set by Pablo's rule: the rule fixes the rate, not the coupling (read in DECISIONS; IF's code not opened). What moves is the rate quoted (1.80 → 1.97 cm/yr) and the coupling that goes with it (0.072 → about 0.067, by 0.072 × 1.82 / 1.97; for IF to recompute).
   - Not fixed. Question 1.
2. **The Grünthal window is not the equation as printed.** `stats/decluster.py:gk_window`. van Stiphout et al. (vanstiphout_2012 p. 10, eq. 2) print the distance and the time with a square, (0.037 + 1.02 M)², and the two magnitude ranges of the time window the other way round. The code has square roots and 10^(2.8 + 0.024 M) from Mw 6.5 up.
   - The code equals OpenQuake's `GruenthalWindow` (3.26.2; source opened and compared). The print cannot be right: a square in the exponent gives a window of about 10¹⁷ km at Mw 6.
   - A tornado row only (`decl_gruenthal`). Not fixed. Question 2.

**Differs from its source, stated (2)**

3. **The `hg` row's step "8.0 from 1730" is not the run's own Hakimhashemi–Grünthal result.** `config/stats_hg.yaml`. The check written every run gives 1570 for Mw ≥ 8.0 (`historical_checks.csv` of `stats-09` to `stats-16`). 1731 appears only in `trials/stats_a_e/e_hg.csv`, for Mw ≥ 8.1 to 8.3. The other two steps (1904, 1834) are the run's own. The value is Pablo's (3 Dec, quoted in the file). Question 3.
4. **Our Hakimhashemi–Grünthal bands are [M, M + 0.5); the paper's classes are M ± 0.25** (hakimhashemi_2012 p. 2539, Table 1). Two more details are ours, not the paper's: the F-test is two-sided (the paper does not say), and the first 10 intervals are not tested (the paper, p. 2533, notes the instability below 10 and says it "cannot be a rule"). A check only, except in the `hg` row.

**Decided values with no reference behind the decision (2)**

5. **Rigidity 30 GPa and convergence 6.6 cm/yr** (`geodetic.mu`, `geodetic.v`; D-IF-02). Neither DECISIONS nor the method notes name a reference. The GEM paper read for rule H uses 32 GPa (pagani_etal_2021 p. 230). Question 4.

**Source "none" (37 rows)**

Most are plain constants, seeds, search limits and settings of report tables (Earth radius, days per year, iteration counts). These carry a rule or a setting of the method and have no decision id and no reference, or only part of one:

| where | what | reaches |
|---|---|---|
| `completeness.bstab`, `ks` | fewest events 50; KS p 0.1 and 200 simulations (Clauset et al. 2009 named in the code, not in REFERENCES) | the measured steps (the margin's 5.0 from 1990) |
| `table.py:shibolt` | the error of b, 2.3 b² … (Shi and Bolt 1982, not named, not in REFERENCES) | the same |
| `table.py:steps` | a magnitude is complete from the last window whose Mc and 16th percentile are above it (in the method note, no decision id) | the same |
| `decluster.fs` | foreshock window = aftershock window | the three window rows |
| `decluster.py:nearest_neighbour` | distances of at least 1 km | the nearest-neighbour clusters |
| `run.py` (`te`) | the catalogue ends one day after its last event (typed in three places) | every rate, by 1 / 366 yr |
| `depth.min_layer`, `edge`; `depth.py:zone` | one event added to each slice; slice middle below 5 events; 0.5 km inside the slice | the slice weights and depths (not in the method note) |
| `gr.py:check` | half an event of tolerance | the large-event check only |
| `gr.py:dispersion`, `uncertainty.py:cov` | cluster dispersion Σc² / Σc; covariance H⁻¹ J H⁻¹ (derivations) | the check; the Poisson row |
| `geodetic.py` (`phi`, `LR`) | likelihood-ratio test of the constructions | record columns only |
| `planes.fault.backarc` | plane 10 / 40 / 90 "Precordillera thrust" | nothing (never used) |
| `mech.py:kagan` | Kagan angle (no reference named) | a reported number |

**No PDF, so not checked (15 rows):** Weichert 1980, Woessner and Wiemer 2005, Zaliapin and Ben-Zion 2013 (d_f 1.6, the proximity, the two modes), Gardner and Knopoff 1974 and Uhrhammer 1986 (their windows checked through van Stiphout only), Kijko and Smit 2012, van der Elst 2021, Kostrov 1974, Tinti and Mulargia 1987, Aki and Richards; the ± 2σ cut of oq-mbtk (not in the environment).

**Checked against the page and equal (16 of the 20 PDF rows, and two values inside decision rows):** the moment constant 9.05 (hanks_1979 p. 2349 eq. 7); the magnitude-error weight (epri_2012 eqs 3.3.1-1, 3.3.1-2, PDF p. 187); Kagan's corner (kagan_2002_b p. 733 eq. 12); the tapered and the truncated line (kagan_2002 p. 523 eqs 11, 9); the Gardner–Knopoff and Uhrhammer windows (vanstiphout_2012 pp. 9–10 eqs 1, 3); Hakimhashemi–Grünthal's eq. 3 and level 0.8; Albarello's eqs 2, 5, 6, 7 (pp. 1695–1697); the ESHM20 rule of 30 events (danciu_2021 PDF p. 47); Frohlich's limits and 35.26° (p. 195); Strasser's 4.441, 0.846, 0.286 (p. 944 Table 1); the kernel power 1.5 (helmstetter_2007 eq. 2); Kagan's eq. 32 (kagan_2010 p. 1317); the Pearson–Tukey weights (keefer_bodily_1983 p. 597).

### Done
- **Provenance:** 137 rows in `docs/review/STATS_provenance.csv`. 20 checked against a PDF page (16 equal, 3 mismatch rows that make 2 findings, 1 that differs from the paper); 51 compared with the decision they name; 15 not possible (no PDF); 51 not checked (nothing to open); 37 of the 137 with source "none".
- **Code:** 62 lines removed, 43 added, in 9 modules, the test file and the config.
- **Reproduction: identical.** `stats-17` (the five stages on the reviewed code, completeness measured again) against `stats-13`: the 39 tables and the bootstrap file are byte-identical, and the 20 check figures are identical. Only `run.yaml` differs: the dates, the run ids, the planes timing, the new key `fit.nboot_floors`, the removed key `geodetic.cisternas`, and the line that names the code as reviewed.
- **Rules of the method note** (its table of 40 rows): every function and config key the note names exists and does what the row says. Three things in the code are in neither the note nor DECISIONS: the slice smoothing of the depth model (one event added per slice, the 5-event and 0.5 km limits), the 1 km floor of the nearest-neighbour distance, and the likelihood-ratio columns of `fits_geodetic.csv`.
- **Clean.** Removed:
  - the `quick` mode of the four entry points (`run`, `extend`, `geodetic`, `uncertainty`): no caller;
  - the "both" depth set of `depth.py:pick` (TRIED_AND_DROPPED #45);
  - the config key `geodetic.cisternas`: nothing read it;
  - a dead expression in `extend.py:fig_n`, an unused import, a repeated import in the test.
- **Left in the code because something still calls it** (brief, step 2):
  - the options `oblique` and `fallback` of the nodal planes (#44): `figures/stats/npd_arc.py` and three other figure scripts, `trials/stats03/items.py`, `tests/test_planes.py`;
  - constructions A, B, C and the likelihood-ratio test of `geodetic.py` (#46), and the single-event bootstrap behind it (#52): the pipeline writes them to `fits_geodetic.csv` "for the record" (method note), and `figures/stats/geodetic_*.py` call them;
  - the Riedel-Hornig depth set (#45): the pipeline writes `depth_cells_rh.csv` for testing (D-IS-04);
  - `mech.py:aux`: `figures/stats/npd_classes.py`, `tests/test_planes.py`.
- **Style.** Hard-coded defaults that repeated the config are gone (`mc_ks`, `bpositive`); the bootstrap count of the floor check moved from `run.py` to the config (`fit.nboot_floors`); section comments of `run.py:main` cut to one line each; two stale docstrings of `mech.py` corrected (it described both planes at half weight; the model takes one plane at the full weight). No underscore helpers exist; the one-line helpers left are each used from several places or by figures.
- **Tests:** the 34 tests of the five stats test files pass on the reviewed code. No routine was rewritten, so no test was added.

### Outputs (run ids, paths)
- `docs/review/STATS_provenance.csv`: the provenance table (columns of the brief plus `note`).
- `runs/stats/stats-17`: the chain of `stats-13` on the reviewed code (overlay `config/stats_review.yaml`; log `runs/stats/stats-17.log`). Not a new model run; no source reads it.
- Code changed: `src/psha9/stats/` (`gr.py`, `table.py`, `run.py`, `extend.py`, `geodetic.py`, `uncertainty.py`, `depth.py`, `mech.py`, `figs.py`), `tests/test_stats.py`, `config/stats.yaml` (one key added, one removed).

### Figures to look at (paths, and what to compare with)
None changed: the 20 figures of `runs/stats/stats-17/figs/` are pixel for pixel those of `runs/stats/stats-13/figs/`.

### Decisions with Pablo (in his words)
None in this session.

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- The rerun is `stats-17`, by an overlay (`config/stats_review.yaml`), so `config/stats.yaml` still names `stats-13`.
- "Checked: yes" in the table also covers a value compared with the decision it names; the count against PDF pages is given apart.
- The psha_chile8 comparisons stay (four tables, one figure per run): the pipeline calls them. They make the run need `../psha_chile8` (see Requests).
- The `quick` mode is removed although handy for trials: nothing called it, and it held two typed bootstrap counts.
- The unused arc reverse plane (`planes.pick.arc.reverse`) and the unused backarc fault plane stay in the config; listed in the table.
- The provenance file is named `STATS_provenance.csv`, as REV_CAT's.
- No number was changed, the wrong pole signs included.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
1. **Antarctic poles.** The two longitudes are typed with the wrong sign; the table gives 1.97 cm/yr trench-normal, not 1.80. Recommendation: correct the signs and the typed rate at the final run, keep the source rate as your rule sets it (hazard unchanged), and quote 1.97 cm/yr with the coupling restated by IF (about 0.067 instead of 0.072).
2. **Grünthal window.** The code follows OpenQuake, not the printed equation of van Stiphout et al. Recommendation: keep the code; cite OpenQuake's implementation beside van Stiphout and say the printed equation has a misprint. The original source of the window is not in `refs/`.
3. **The `hg` row at Mw 8.0.** 1730 is the method's year for Mw ≥ 8.1, not for Mw ≥ 8.0 (1570). Recommendation: keep the row as you set it and describe it as "8.0 from 1730, the method's year for Mw ≥ 8.1". As built the row moves the hazard by −0.0 to −0.25 % (`haz-12`); a row at 1570 was not run.
4. **30 GPa and 6.6 cm/yr.** Which references do you want cited? Recommendation: name them in D-IF-02; no change of value.

### Requests for other sessions
- **IF / REV_SRC:** if question 1 is accepted, the Antarctic coupling quoted in D-IF-10 and `docs/methods/INTERFACE.md` changes with the rate (the source rate does not).
- **METHODS:** in `docs/methods/STATS.md`:
  - add the three code-only rules (depth-slice smoothing, the 1 km floor, the likelihood-ratio columns), and say that the 50-event minimum, the 16th-percentile step rule and the foreshock window are ours;
  - the flags "not in REFERENCES" (Zaliapin and Ben-Zion, van der Elst, kagan_2010) and "no PDF" (Frohlich 1992, Keefer and Bodily 1983) are out of date: the first three are in REFERENCES now, the last two have PDFs; `kagan_jackson_2010.pdf` is Kagan (2010), checked on its first page;
  - the "Settings" line misses `config/stats_hg.yaml`;
  - the Hakimhashemi–Grünthal details of finding 4.
- **Orchestrator (REFERENCES):** `bird_2002.pdf` is Bird (2003), G-cubed, 10.1029/2001GC000252 (page header read): `bird_2002` and `bird_2003` are one paper. Named in the code and missing from REFERENCES (none read): Clauset et al. 2009, Cao and Gao 2002, Shi and Bolt 1982, Tinti and Mulargia 1987, Wiemer and Wyss 2000, Kaverina et al. 1996, Aki and Richards.
- **Orchestrator (final-run brief):**
  - the chain of STATS is a trial script, `trials/base_update/run_stats.sh` (five stages in the order run, extend, geodetic, uncertainty, planes, `OMP_NUM_THREADS=1`); the pipeline script should carry it;
  - the run reads four files of `../psha_chile8` for comparison tables only (`compare`, `extend.compare`, `planes.compare`, `depth.compare`). For a repository that runs alone: drop the comparisons (four tables and `figs/depth_vs_psha8.png` less per run) or copy the four files into `data/`. I recommend dropping them; say so and it is one edit;
  - whether constructions A, B, C leave `fits_geodetic.csv` and the code (the brief says dropped methods stay in TRIED_AND_DROPPED only; the method note keeps them "for the record"; figure scripts in `figures/stats/` import `geodetic.py`).
- **FIG:** signatures changed: `table.mc_ks`, `gr.bpositive` (no defaults), `run.floors`, `extend.one`, and `main()` of the four entry points (no `quick`). No figure script calls them.
- **REV_CAT:** `stats/depth.py` imports `catalog/classify.py` and `stats/run.py` imports `catalog/class_figs.py`; `stats/geodetic.py` builds the Antarctic plane with `data_processing/build.py`. A change there changes STATS.

### Learnings (proposed lines)
- A typed table of plate poles needs its column header read: PB2002 gives longitude in degrees east, negative for the west.
- van Stiphout et al. (2012) eq. 2 is misprinted; the Grünthal window is taken from OpenQuake.
- CEUS-SSC's exp(−β²σ²/2) is for observed magnitudes; for magnitudes that are regression estimates the report uses the opposite sign (eq. 3.3.1-11). Which case ours is rests on the inverse regression of D-MAG-07 (CAT's; not checked here); worth one sentence in the paper.
- "The magnitude that fills a unit" is computed two ways from the same table of Strasser et al.: rule H uses Mw on area (margin 9.29), the master units invert area on Mw (9.67 on the margin's surface). Both are in the notes; they should not be compared with each other.
- Do not edit a package while its chain runs: each stage imports the code afresh.

### Left to do
- Nothing of the brief.
- Waiting on answers: the pole signs (question 1) and, from the orchestrator, the psha_chile8 comparisons and constructions A, B, C. Each is a small edit and a rerun of the chain (about 20 minutes).
- Not done, by choice: typed values that are settings but sit in the code stay there (the one-day end of the catalogue, the coupling 0.8 of the geodetic figures, the border grid of `depth.py`, the magnitudes of two report tables); they are listed in the provenance table. The docstrings of `mech.py` and `depth.py` open on their own line, unlike the other modules; left as they are.
- The twins `stats-14`, `stats-15` and `stats-16` were not rerun (the brief names `stats-13`); they use the same code with another catalogue or table.

## Report REVIEW_02 STATS

Brief REVIEW_02: methods without a reference, and hidden adjustments. Reading only: the code, the configs, `docs/methods/STATS.md`, DECISIONS, the STATS session files (`orchestration/STATS.md`, `archive/STATS_1.md` to `STATS_6.md`: their "Decisions with Pablo" and "Defaults taken" in full, the rest by keyword), and psha_chile8's notes for the steps that were ported (`DECISIONS.md`, `WORKLOG.md`, `fits/`). No code changed, nothing rerun.

Tables: `docs/review/STATS_methods.csv`, 60 steps: 19 published (11 with the page opened, 8 not), 24 ours and approved, 17 ours and not approved.

### (a) Ours, not approved
No decision, or a decision that only records a session's default. Ordered by what they reach.

1. **The cap of the moment-constrained model never goes below the fitted corner** (`geodetic.py:construct`; a default of STATS_06). Pablo's rule (23 Nov) reads "Cap the corner at the magnitude whose rupture fills the unit". On the margin the area gives 9.29 and the fitted corner is 9.484, so the default, not the rule, sets the cap of the model's unit. D-IF-13 states it as ours and "kept in the review of 24 Nov"; no words of Pablo on it. Question 2.
2. **Rigidity 30 GPa, convergence 6.6 cm/yr, and the surface as map area / cos(dip)** (`geodetic.mu`, `v`, `area`; defaults of STATS_06, the first two from psha_chile7, 6 Oct). No reference, no words of Pablo. The surface adds 4–6 % to the budget. (Question 4 of REVIEW_01.)
3. **How Mc of a window is estimated and turned into a step** (`table.py:mc`, `steps`): the larger of b-stability and KS; fewer than 50 events ends the search; a step counts only if Mc and its 16th bootstrap percentile are above the magnitude. In DECISIONS (D-STA-02) since psha_chile8, written by the sessions; Pablo's words cover "used as measured" and "monotonically decreasing", not the estimator. It sets the margin's step "5.0 from 1990" (one window; 1981 without it). Question 3.
4. **Half an event of tolerance in the large-event check** (`gr.py:check`). In the psha_chile8 code already; I found no line that sets it or says why. Patagonia passes Mw ≥ 7 only by it (0.09 expected, 1.4 observed; D-CR-16). Question 1.
5. **The slice smoothing of the depth model** (`depth.py:zone`): one event added to each slice, the slice middle below 5 events, 0.5 km inside the slice, a zone of at least 6 km. From psha_chile8 (WORKLOG, "shares (+1 event per layer)"); no decision.
6. **The Antarctic rate typed as 1.82 cm/yr and its poles** (defaults of STATS_08; the wrong signs of REVIEW_01), and the surface taken from the catalogue run's plane (STATS_09).
7. **Smaller defaults, tornado rows or reports only:**
   - the 1 km floor of the nearest-neighbour distance, and the b given to that method;
   - declustered fits keep the table and Mmax of the full catalogue;
   - master units: seg5 split by the epicentre, the surfaces, Mmax at least the filling magnitude;
   - the two covariance methods: squared weights, the dispersion measured inside each completeness period, a normal of log N;
   - the runs behind the catalogue rows take the completeness of `stats-13`;
   - an interface event outside every footprint goes to the nearest (three events; no source reads the segments);
   - the automatic historical rule (it sets no step now);
   - our reading of Hakimhashemi–Grünthal (bands, two-sided test, 10 intervals);
   - the likelihood-ratio test of the dropped constructions.

### (b) Ours, approved by Pablo, without a reference (to state as our choice in the paper)
- **Mmax = the largest weight-1 event + 0.2**, and the corner set from Mmax and b (Kagan's equation is published; using it as a rule is ours). psha_chile8 DECISIONS, "(Pablo, 15 Nov)"; attributed, not quoted.
- **The arc without a pad** (Mmax 7.7, Aysén 1960). Attributed to Pablo, 24 Nov.
- **The historical steps** 7.0 from 1905, 7.5 from 1830, 8.5 from 1550.
- **The periods:** in-slab from 1964 ("No, keep 1964"); crustal from 1976 plus 7.5 from 1905 ("No, keep 7.5 under the justification of including such events -- they existed and got observed ---, acknoledgins that we prefer that number than the 7 for the complete table").
- **The floor Mw 5.0** ("Yes, keep 5.0").
- **The bootstrap of whole sequences**, and the three uncertainty methods ("We tornado this whole stuff. We use the three methods, the whole sequence you proposed, the negative binomial with 2yrs, and the traditional poisson a,b covariance estimate."). No published use of the first was found. The 2-year window is ours.
- **The large-event check** with the cluster dispersion ("Yes, keep both", a button whose wording the session wrote).
- **The moment-constrained model** (rule H; "OK. we keep it." for the Gaussian): after the GEM hybrid, but the Gaussian holds only the remainder, so it is not the published model. Coupling 0.8 fixed ("The coupling can be trimmed then").
- **The (a, b) branches** at the percentiles of N(≥ 8.8, at most Mmax − 0.3). "(6 Oct) … (Pablo, 15 Nov)"; no reference for 8.8 and 0.3.
- **Nearest-neighbour declustering as changed by us** (inside each family, the largest event kept, threshold from the events since 1964), and the foreshock window equal to the aftershock window. "(Pablo, 15 Nov, B12)"; "NN is okay, can decide it for myself, as long as we have the tornado."
- **The magnitude-error weight applied per event to every magnitude.** The equation is CEUS-SSC's; the per-event use on all magnitude types is ours ("(Pablo, 15 Nov)").
- **Nodal planes:** oblique mechanisms to their largest plunge ("No, dont want an extra class/sm."), two types of at least 10 % ("two representative forearcs are enough"), one typed plane per type ("keep the picks as they are."), the arc split ("Yes, split the arc at 19.1, keep the forearc"), Patagonia's fault plane ("ok").
- **The depth model:** the 95 % zone, three slices, which depth sources count ("Our catalog will be used for depths. Riedel Hornig is only for testing or calibrating models."; "goes in as depth distribution, no other alternatives").
- **The Antarctic rows:** budget only, b of seg1, Mmax 8.5 ("Keep the reasonable geodetic").
- **The six master units** ("fix the master own fits and will be discussed with coauthors (sergio ruiz in particular)") and **the row `hg`** (3 Dec, quoted in its config).

**Published, but the page was never opened (8 steps).** The method is a paper's; whether the code follows it is not known:
- Woessner and Wiemer 2005 (Mc in moving windows, b-stability), Clauset et al. 2009 (KS), Weichert 1980 (the likelihood), Zaliapin and Ben-Zion 2013 (nearest neighbour): these four carry the model.
- **Kostrov 1974** (the representative mechanism): Pablo approved it as "our current method (referenced)", and nobody has read the paper. Question 4.
- Wiemer and Wyss 2000, Kijko and Smit 2012, van der Elst 2021, Tinti and Mulargia 1987: checks and a figure.

### (c) Possible tuning to a result
Each was set after looking at a check figure or the record. None was set against a hazard level, the CSN's map or psha_chile8's results, as far as the files read show.

| what | what it was compared with | size | Pablo |
|---|---|---|---|
| 7.5 complete from 1830, not the automatic 1845 | 1845 "would leave out 1833 (Mw 7.5) and 1835 (Mw 8.3)" (TRIED_AND_DROPPED #51) | not given; two events of Mw ≥ 7.5 | attributed, 24 Nov |
| in-slab fits from 1964 | from 1905 the intermediate class fails the large-event check (14.1 fitted, 24.8 observed) | from 1905: b 1.19 → 1.15, N(≥ 7) +19 % | "No, keep 1964" |
| crustal step 7.5 from 1905 | it brings in Aysén 1960 and the 1949 Magallanes events | Patagonia N(≥ 5) × 1.20 | quoted in (b) |
| arc Mmax 7.7, no pad | the magnitude of Aysén 1960 | Mmax 7.9 → 7.7 | attributed, 24 Nov |
| Mmax from weight-1 events only | the forearc: 7.0 (Pichilemu) instead of 7.2 (1960-12-02, "whose class rests on one depth") | one unit, 0.2 in Mmax | attributed, 16 Nov |
| nearest neighbour keeps the largest event of a cluster | keeping the first "drop[s] great mainshocks" (psha_chile8 `fits/FITS.md`) | not given | attributed, 15 Nov |
| depth model without ISC, CSN web and ComCat depths | with them the zone is 0.615 of the thickness and 10 km deeper (psha_chile8 `REPORT_C14.md`) | zone 0.615 → 0.44–0.475 | attributed, 15 Nov |
| half-event tolerance of the check | not known | Patagonia passes only by it | none |
| cap at the fitted corner | "so the cap never lowers a fitted corner … on seg1 it reflects 1960" (STATS_06) | margin cap 9.484, not 9.29 | none |
| forearc normal plane typed NW | Pablo's reading of the faults ("but faults are NW or WNW (e.g. Pichilemu)") | 42° from the computed plane | quoted |
| 2-year window | 90 % of the Maule sequence within 1.3–1.7 yr (trial `omori.py`) | interface hazard −14 / +16 % against −13 / +15 % for whole sequences | "the negative binomial with 2yrs" |
| Antarctic Mmax 8.5 | "from the area" of the old plane; the plane is 1.76 × larger now and holds Mw 8.73 (D-CLS-14) | not given | D-IF-10 |

### Hidden adjustments (brief, step 2)
Every case found, approved or not. "Approved" as in the lists above.

| where | what it does | size | who and why | approved |
|---|---|---|---|---|
| `gr.py:magw` | scales each count by exp(−β²σ²/2) | −7 to −13 % of the counted events per unit; a historical event counts 0.55 | psha_chile8, 15 Nov: converted magnitudes overcount by 6–9 % | yes (attributed) |
| `fit.pad` 0.2; `pad_of.arc` 0; `mmax_weight` 1 | shift and exceptions of Mmax | pads 0.0 / 0.4: −2 / +2 % on the interface hazard | list (b), (c) | yes |
| `run.py:top` | a master unit's Mmax raised to its filling magnitude | master3 8.8, master4 8.4 | IF_07 trial; brief STATS_09 | no (tornado row) |
| `completeness.historical`; `inslab.since`; `crustal.since`, `steps` | years typed in | list (c) | list (c) | yes |
| `table.py:mc` | **silent fallback:** if the KS estimate fails (too few events, or every cut rejected) the b-stability value is used alone; if b-stability fails the window counts as failed | not measured (the run does not record which estimate set Mc) | psha_chile8; the code says only "a window whose estimator fails does not count" | no |
| `table.py:mc_one` | failed bootstrap estimates are left out of the percentiles | not measured | psha_chile8 | no |
| `table.py:steps` | with no window above a magnitude, it is complete from the first window (1964) | by design | psha_chile8 | no |
| `gr.py:check` | ± 0.5 event | list (a) 4 | not found | no |
| `gr.py:dispersion`; `uncertainty.py:dispersion` | dispersion never below 1 | widens only | psha_chile8; STATS_07 default | check: yes; row: no |
| `gr.py:ml_shape`, `weichert` | b held inside 0.2–3.0 (and β inside 0.05–12) without a message | none: the fits of `stats-13` have b 0.72–1.21 | numerical | no |
| `decluster.py:nn_clusters`, `nearest_neighbour`, `one` | the largest event kept; 1 km floor; threshold from the events since 1964; inside each family | list (c); the rest not given | psha_chile8, 15 Nov | partly (list (a) 7, (b)) |
| `decluster.fs` | foreshock window = aftershock window | not given (a variant without it existed in psha_chile8) | psha_chile8, B12 | yes (attributed) |
| `run.py:rule` | Patagonia takes the family b; regional units take the class b, Mmax and corner | Patagonia only (15 events) | ESHM20 rule; STATS_08 default | yes; regional: no |
| `mech.py:rows` | types below 10 % or beyond the two largest dropped, the rest renormalised to 1 | the dropped share is below 10 % per type | Pablo, 16 and 20 Nov | yes |
| `planes.pick`, `planes.fault`, `planes.parts` | planes typed per class; Patagonia's fault plane; the arc split | forearc normal 42° off its computed plane | list (b) | yes |
| `depth.drop`, `depth.local`, `depth.since`; nest out | which depths enter the depth model | list (c) | Pablo, 15–16 Nov | yes (attributed) |
| `depth.py:zone` | + 1 event per slice; 5-event and 0.5 km limits; zone ≥ 6 km | my estimate: small in dense cells, toward one third in sparse ones | psha_chile8 | no |
| `depth.py:histograms` | each event's weight is spread to sum to its own weight inside 500 km | conserves the weight | psha_chile7 settings | no words |
| `geodetic.py:construct` (H) | the Gaussian's rate is set so the total moment equals χ μ A v | the characteristic part once per 1 178 yr on the margin at χ 0.8 (± 2σ) | Pablo's rule, 23 Nov | yes |
| `geodetic.py:construct` (cap) | cap raised to the fitted corner | list (a) 1 | STATS_06 default | no words |
| `geodetic.py:area` | budget surface × 1 / cos(dip) | + 4–6 % | STATS_06 default | no words |
| `geodetic.mu`, `v`, `chi` | 30 GPa, 6.6 cm/yr, 0.7 / 0.8 / 0.9 | χ 0.7 / 0.9: −3 to +3 % on the interface hazard | psha_chile7, 6 Oct; χ fixed by Pablo, 1 Dec | χ yes; μ, v no |
| `geodetic.antarctic` | rate set by the budget at χ 0.5 and the typed 1.82 cm/yr; b borrowed from seg1; Mmax 8.5 | superseded: IF sets the coupling by Pablo's rule on these rows | psha_chile8 (Oct); STATS_08 | rule yes; typed rate no |
| `geodetic.py:plane` | **silent fallback:** if the catalogue run has no Antarctic plane, DATA's old plane is used | none in `stats-13` (the catalogue's plane is used) | STATS_09 | no |
| `run.py` (`newest`) | if the config names no catalogue or geometry, the newest run is read | none: the config names both | CLAUDE.md rule | n.a. |
| `fit.ab` | control magnitude 8.8, at most Mmax − 0.3 | margin 95th / 5th 2.10 | 6 Oct; Pablo, 15 Nov | yes (attributed) |
| `uncertainty.window` | 2 yr, from the trial `omori.py` | list (c) | Pablo, 27 Nov | yes |
| `stats_hg.yaml` | 8.0 from 1730, from the trial `e_hg.csv` | row −0.0 to −0.25 % | Pablo, 3 Dec | yes |
| `stats_nll.yaml`, `stats_band20.yaml` | completeness copied from `stats-13` | none claimed | STATS_08, STATS_09 defaults | no |
| `run.py` (`te`) | the catalogue ends one day after its last event | 1 / 366 yr on every period | psha_chile8 | no |

Not found in STATS: a branch on an event id or name, a factor that scales a rate to a target other than the moment budget, a number copied from a hazard result. The psha_chile8 comparison tables are written, never read back.

### Done
- Walked the five stages from the catalogue to the tables and wrote one row per step (60) in `docs/review/STATS_methods.csv`.
- Searched the code and the four configs for scalings, caps, floors, typed years and planes, fallbacks and forced totals; traced each to the session file or psha_chile8 note that set it.
- No code or config changed. Nothing rerun.

### Outputs (run ids, paths)
- `docs/review/STATS_methods.csv`.

### Figures to look at (paths, and what to compare with)
None made.

### Decisions with Pablo (in his words)
None in this session.

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- "Approved" needs Pablo's words or a line of DECISIONS that names him; a rule that sits in DECISIONS without his name counts as not approved.
- A button answer counts as his words, marked as a button.
- psha_chile8's notes were read for ported steps, though the brief names only the psha_chile9 session file.
- The hidden-adjustment table is in the report only, not in a second csv.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
1. **Half-event tolerance of the large-event check.** Nobody decided it. Recommendation: keep it and say in the paper that weighted counts get half an event of tolerance; it decides no number of the model, and the one decision taken on the check (in-slab from 1964) does not depend on it (14.1 against 24.8).
2. **The cap of the moment-constrained model.** Your rule caps the corner at the magnitude that fills the unit (9.29 on the margin); the code caps at the fitted corner where that is higher (9.484). Recommendation: keep the code and approve it in your words: capping at 9.29 would lower a corner the catalogue fits, and D-IF-13 already states it as ours.
3. **The Mc estimator.** The larger of two estimates, the 16th-percentile rule and the silent use of b-stability alone when KS fails are the sessions'. Recommendation: keep; state them as ours; and allow one count, at the final run, of how many windows fall back (one line of output, no change of result).
4. **Kostrov 1974.** Approved as "referenced", never read. Recommendation: get the paper before it is cited; the model's planes are the typed ones, so nothing changes meanwhile.

### Requests for other sessions
- **Orchestrator (papers to get, none in `refs/`):** Woessner and Wiemer 2005, Zaliapin and Ben-Zion 2013, Weichert 1980, Clauset et al. 2009, Kostrov 1974; then Gardner and Knopoff 1974, Uhrhammer 1986, Cao and Gao 2002, Shi and Bolt 1982, Tinti and Mulargia 1987.
- **Orchestrator (DECISIONS):** D-STA-02, D-STA-10, D-STA-13 and D-IF-02 hold session choices without Pablo's name; after his answers, add his words or mark them "ours".
- **METHODS:** state in `docs/methods/STATS.md` the items of list (a) as ours, and for the published steps of list (b) how the code differs from the paper (the magnitude-error weight per event; nearest neighbour as changed; the ESHM20 rule without its other conditions; rule H against the GEM hybrid).
- **IF / REV_SRC:** list (a) 1 and 6 are read by the interface sources (the cap; the Antarctic rows).

### Learnings (proposed lines)
- A rule ported from psha_chile8 carries its date in DECISIONS but often not Pablo's words; the words are in psha_chile8's `DECISIONS.md` and `WORKLOG.md`, or nowhere.
- A session default that changes a rule Pablo worded (the cap) should go back to him as a question, not into "Defaults taken".
- `max(a, b)` with a missing value silently keeps the other one; a fallback like that should be counted in the run.

### Left to do
- Nothing of the brief.
- The sizes marked "not given" or "not measured" need a run to fill (not allowed here): the 1830 step, the largest-event rule of the nearest neighbour, the KS fallback, the slice smoothing.
- The session files were read in full only in their decision and default sections; a tuning mentioned only in a "Done" paragraph could have been missed by the keyword search.

## Report REVIEW_03 STATS

11 Dec. Code, configs and tests changed; no model run rebuilt. Dry tests in `trials/review2/stats/` (trial, not used), read-only on `runs/`.

### Main result
- **The seven items: six done, one stopped at a request.** Item 7 (the convergence from Angermann et al. 1999 and Quiero et al. 2022; Kostrov 1974) needs PDFs that are not in `refs/`.
- **The Antarctic coupling number moves with the corrected rate.** With the poles as printed, the trench-normal rate on the plane of D-CLS-14 is 1.97 cm/yr (1.80 with the mistyped longitudes; 0.0182 was typed). The typed rate is now 0.0197. Pablo's rule (D-IF-10) keeps the source rate, so the coupling it reports becomes **0.066** (exact 0.0664), not 0.072 (0.0718), and N(≥ 6) of the source 0.0751 per year against 0.0757 (−0.8 %, the rounding to three decimals). DECISIONS and Brief REVIEW_03 SRC quote 0.072: the rule is unchanged, the number is not.
- **Taking construction A out breaks one line of the interface build** (`src/psha9/interface/build.py:160`, the Antarctic list of the truncated-shape branches reads the row of construction A). The seismic truncated Antarctic row holds the same numbers (checked on `stats-13`). For REV_SRC.
- **Completeness windows on one estimate, counted on the inputs of `stats-13`:** 14 of 1,629 windows took b-stability alone because the KS test found no cut (12 on the margin, all with Mc 3.5–4.5, below the fit floor of 5.0; one in seg1, one in seg6). 171 windows have no Mc at all (b-stability found no cut; such a window does not count, as the note says). Mc and its percentiles are unchanged by the counting.

### Done
1. **Pole signs and the typed rate.** `config/stats.yaml`: `geodetic.antarctic.poles` AN [64.315, −83.984, 0.8695], SA [54.999, −85.752, 0.6365] (bird_2002 p. 6, Table 1, opened in REVIEW_01); `v` 0.0182 → 0.0197. Checked on the trench of the plane of `stats-13` (68 points, 46.2–52.1° S; `antarctic_rate.py`):

   | poles | AN–SA speed, cm/yr | trench-normal, cm/yr | typed v, m/yr | coupling by the rule | N(≥ 6) of the source, per yr |
   |---|---|---|---|---|---|
   | as printed (west) | 2.02 | 1.97 | 0.0197 | 0.066 (0.0664) | 0.0751 |
   | as typed before (east) | 1.85 | 1.80 | 0.0182 | 0.072 (0.0718) | 0.0757 |

   The rows STATS writes for the Antarctic plane (at coupling 0.5) rise by 8.2 %: N(≥ 6) 0.525 → 0.569 per year (tapered).
2. **`config/stats_hg.yaml`:** 8.0 from 1570, the year the method gives on our events for Mw ≥ 8.0 (column `hg2012` of `historical_checks.csv`, 1570.1); 7.0 from 1904 and 7.5 from 1834 as before; run id `stats-18`.
3. **`config/stats_band125.yaml`:** new, as `stats_band20.yaml`: the chain on `cat-33`, the completeness tables of the reference run; run id `stats-19`.
4. **Constructions A, B, C and the likelihood-ratio test are out** of `stats/geodetic.py` and of `fits_geodetic.csv`. Gone: the three constructions in `construct` (now rule H only), `loglik`, `top_of`, the cluster factor φ and the event-bootstrap fits made only for it, the check figure `geodetic_mfd_chi08.png` (the four constructions), the columns `phi`, `dlnL`, `LR`, `p_poisson`, `p_cluster`, the config key `geodetic.list_end`. The table goes from 324 rows to 69 (18 seismic, 51 rule H). The check figure `moment_ratio.png` loses the panels of B and C and shows the fitted corner instead.
   Dry test (`geodetic_rows.py`, the new code on the inputs of `stats-13`): the 64 seismic and rule-H rows of the units equal `stats-13` in every column (largest difference 0); the 5 Antarctic rows equal it at the old typed rate.
   **What breaks:**
   - Pipeline: `interface/build.py:160` (see Main result).
   - `figures/stats/geodetic_rules.py`: the figure of the four constructions; no longer runs (its subject is gone).
   - `figures/stats/geodetic_margin_segments.py`: draws construction B on the margin against the segments; no longer runs.
   - `figures/stats/moment_ratio.py`: runs, two panels instead of three.
   - Still run: `geodetic_H_mfd.py`, `geodetic_deficit.py`, `record_m85.py`, `geodetic_gem.py` (it uses the event-alone option of `fit_all`, kept for it and said so in the docstring).
   - Trials (records, not run): `trials/stats06_geodetic/merge.py`, `perp.py`, `q56.py`, `fig_item_b.py`; `trials/master_segments/geo_limits.py`.
5. **The psha_chile8 comparisons are out of the pipeline.** Gone: `run.compare`, `extend.psha8`, `planes.compare_npd`, `planes.compare_cells`, `planes_figs.fig_vs8`; the outputs `compare_psha8.csv`, `declustered_compare_psha8.csv`, `npd_compare_psha8.csv`, `depth_compare_psha8.csv`, `figs/depth_vs_psha8.png`; the config keys `compare`, `extend.compare`, `extend.psha8_methods`, `planes.compare`, `depth.compare`. STATS reads nothing outside the repository now. `declustered_compare.csv` stays: it compares the declustered fits with the full catalogue, not with psha_chile8, and two figure scripts read it.
6. **The count of windows on one estimate.** `stats/table.py`: `mc_both` returns the two estimates, `mc` is their larger as before; `mc_series.csv` gets two columns, `ks_none` (1 where the window took b-stability alone) and `ks_none_boot` (how many of its 30 bootstrap samples did). `stats/run.py` prints one line and writes `found.mc_windows` in `run.yaml` (per series: windows, on b-stability alone, with no Mc, bootstrap samples on b-stability alone). On the inputs of `stats-13` (`mc_count.py`; Mc, 16th and 84th percentile equal to `stats-13`):

   | series | windows | b-stability alone (KS no cut) | no Mc | bootstrap samples on b-stability alone |
   |---|---|---|---|---|
   | margin | 1,153 | 12 (Mc 3.5–4.5, windows ending 2005–2026) | 125 | 2,632 of 34,590 |
   | seg1 | 34 | 1 (Mc 5.0, ending 1990) | 2 | 89 of 1,020 |
   | seg2 | 160 | 0 | 23 | 340 of 4,800 |
   | seg3 | 101 | 0 | 7 | 235 of 3,030 |
   | seg4 | 68 | 0 | 7 | 201 of 2,040 |
   | seg5 | 18 | 0 | 0 | 34 of 540 |
   | seg6 | 65 | 1 (Mc 4.8, ending 2000) | 3 | 170 of 1,950 |
   | seg7 | 30 | 0 | 4 | 87 of 900 |
   | all | 1,629 | 14 (0.9 %) | 171 (10.5 %) | 3,788 of 48,870 (7.8 %) |

   The two cases are not symmetric: where KS finds no cut the window takes b-stability; where b-stability finds none the window has no Mc and does not count, whatever KS gives. The Mc maps (a check figure) are not counted.
7. **Convergence and Kostrov: stopped at a request.** `refs/` holds no PDF of Angermann et al. (1999), Quiero et al. (2022), Cembrano et al. (2026) or Kostrov (1974) (198 files searched by name). Nothing computed; the margin's rate (`geodetic.v`, 6.6 cm/yr) and `mech.py` are untouched.
- **Tests:** the test of constructions A, B, C removed; one added (`test_mc_where_one_estimate_fails`: `mc` keeps b-stability where KS fails, gives none where b-stability fails, and `mc_one` counts it). The five STATS test files: 34 passed.
- **Dry runs of the two stages whose `main` changed** (`run` and `planes`, written into `trials/review2/stats/dry_run/` and `dry_planes/`, on the inputs of `stats-13`): both finish; their 24 tables equal `stats-13` (22 byte-identical; `mc_series.csv` equal with its two new columns; `fits.csv` equal in its columns, the uncertainty stage adds the others later); the four psha_chile8 tables and `depth_vs_psha8.png` are not written; the log has the line "Mc windows on b-stability alone (KS found no cut): margin 12 of 1153, seg1 1 of 34, …" and `run.yaml` has `found.mc_windows` (`dry_compare.csv`).
- `extend.main` and `geodetic.main` write only under `runs/stats/`, so they were not run; their changed parts were run through `geodetic_rows.py` and `fig_check.py` (geodetic) or are three deleted lines (extend).

### Outputs (run ids, paths)
- No run. Configs: `config/stats.yaml` (changed), `config/stats_hg.yaml` (changed), `config/stats_band125.yaml` (new).
- Code: `src/psha9/stats/geodetic.py`, `run.py`, `extend.py`, `planes.py`, `planes_figs.py`, `table.py`; `tests/test_geodetic.py`, `tests/test_stats.py`.
- Trials (not used by the pipeline): `trials/review2/stats/` — `antarctic_rate.py` / `.csv`, `geodetic_rows.py` / `fits_geodetic_new.csv`, `mc_count.py` / `mc_windows.csv` / `mc_series_counted.csv`, `fig_check.py`, `dry_compare.py` / `.csv`, `dry_run/`, `dry_planes/`, the `.log` of each.
- The final run's STATS folder will hold 54 files instead of 60 (four comparison tables and two figures fewer).

### Figures to look at (paths, and what to compare with)
- `trials/review2/stats/moment_ratio.png` against `runs/stats/stats-13/figs/moment_ratio.png`: the left panel is the same; the right panel now shows the fitted corner, the magnitude that fills the unit and Mmax (the cap of the moment-constrained model is the larger of the first two); the panels of B and C are gone.

### Decisions with Pablo (in his words)
None in this session. Applied from DECISIONS, block "After the code review": "arregla el error de tipeo de los polos antárticos"; "cambiamos entonces el ser fiel a HG 2012"; "tiene que ir en el tornado" (the ± 12.5 km band).

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- Typed Antarctic rate to four decimals, 0.0197 m/yr (1.9709 cm/yr computed), as the value before.
- Run ids of the overlays: `stats-18` (hg, 1570) and `stats-19` (± 12.5 km); the final-run brief may renumber. `stats-16` (hg with 1730) is left as it is.
- With the likelihood-ratio test gone, the cluster factor φ and the event-bootstrap fits that only fed it are gone too (two of fourteen fit jobs fewer in the geodetic stage).
- `fit_all` keeps its event-alone option because `figures/stats/geodetic_gem.py` calls it.
- `moment_ratio.png`: the middle panel keeps the fill magnitude and Mmax and shows the fitted corner in place of the corner of B; the panel of b of C is removed.
- The Antarctic rows of `fits_geodetic.csv` are now the seismic rows (both shapes) and the rule-H rows (tapered) only.
- The count is written per series, for the windows and for their bootstrap samples; the windows with no Mc are counted beside it.
- `mc_series.csv` gets the two count columns rather than a separate file.
- `declustered_compare.csv` kept (not a psha_chile8 comparison). The "ported from psha_chile8" lines of the module docstrings kept (provenance, not a comparison).
- `config/stats_review.yaml` (the overlay of `stats-17`, REVIEW_01) left in place.
- The two dry runs of the edited stages were made though the brief does not list them: their `main` functions changed and nothing else would run them before the final run.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
None. (The coupling number 0.066 against 0.072 is the same rule and the same source rate within 0.8 %; it goes to the orchestrator below.)

### Requests for other sessions
- **Pablo / orchestrator (papers into `refs/`, item 7 waits for them):** Angermann, Klotz and Reigber (1999); Quiero et al. (2022); Cembrano et al. (2026, Andean Geology 53(2)); Kostrov (1974).
- **REV_SRC (interface build):** `interface/build.py:160` reads `("A", "antarctic", "trunc", χ, bottom)`; that row no longer exists. Read the Antarctic row with `construction == "seismic"` and `shape == "trunc"` instead (same b 0.844, rate, budget and N(≥ 5…8) on `stats-13`; its χ is empty, so not through the dictionary key). `tests/test_interface.py` writes its own table and is not affected.
- **REV_SRC / orchestrator (the Antarctic coupling):** with the typed rate 0.0197 the rule gives 0.066, not 0.072 (table in Done 1). DECISIONS ("0.072"), D-IF-10 and Brief REVIEW_03 SRC item 2 ("nothing changes") quote the old number. If 0.072 must stay as a number, the rate has to stay 0.0182, which is the mistyped poles.
- **REV_SRC (tornado configs, item 3 of its brief):** the STATS runs to read are `stats-18` (`hg`) and `stats-19` (`cat_band125`) once the final run makes them.
- **FIG:** `figures/stats/geodetic_rules.py` and `geodetic_margin_segments.py` no longer run (constructions A, B, C); `figures/stats/moment_ratio.py` draws two panels. Drop or redraw.
- **METHODS_03 (`docs/methods/STATS.md`, not edited here):** line 202 ("The other constructions stay in the table for the record") is no longer true; the psha_chile8 comparison files of the outputs list are gone; the Mc paragraph can state the count (14 of 1,629 windows on b-stability alone; 171 with no Mc) and the asymmetry of the two cases; the Antarctic rate 1.97 cm/yr and the coupling 0.066; the `hg` row at 8.0 from 1570.
- **Final-run brief:** the STATS chain is `run`, `extend`, `geodetic`, `uncertainty`, `planes`; `config/stats.yaml` still names `stats-13`, `cat-27` and `data-09`, to be set to the final ids; the three overlays take `completeness_from` and their own ids from it.

### Learnings (proposed lines)
- A typed number that the run also computes (the Antarctic rate) should be read from the computed value, or the run should stop when the two differ; the typed 0.0182 survived a plane change and a sign error.
- A row that another stage reads by a construction name is an interface between stages: before removing a construction, search the other packages for its letter.
- Python's `max(a, b)` keeps `a` when `b` is missing and gives missing when `a` is: the order of the arguments was the rule.

### Left to do
- Item 7, when the PDFs are in `refs/`: the trench-normal rate on our margin from Angermann's Euler vector against 6.6 cm/yr; `mech.py` against Kostrov (1974).
- `extend.main` and `geodetic.main` first run end to end in the final run.

## REVIEW_03, follow-up

11 Dec. The two requests of `REVIEW_SRC.md` (Report REVIEW_03 SRC, Requests). Code changed; no model run rebuilt. Checks in `trials/review2/stats/` (trial, not used), read-only on `runs/`.

### Main result
- **The (a, b) pairs are written for every unit.** The interface-only test is gone from `stats/run.py:row` and `stats/uncertainty.py:columns`. On the inputs of `stats-13` the fit table has the pairs on all 48 rows (24 units, two shapes) instead of 28; the 28 interface rows and every other column are equal to `stats-13` (largest difference 0).
- **The Antarctic rows of `fits_geodetic.csv` have an empty `chi`,** and there are two of them (the tapered and the cut list), not five: the three rows labelled rule H were copies of the tapered one.
- **For SRC:** the columns exist only in a STATS run made by the changed code. `stats-13` to `stats-17` hold them for the interface units alone, so the in-slab can read them from the final run on, not before.

### Done
1. **Pairs for every unit.** `run.py:row` calls `pairs` for every unit; `uncertainty.py:columns` likewise (its unit argument, read only by that test, is gone). Columns, unchanged in name and order: `ab_M`, `ab_sd_logN`, `Nctrl_ml`, `a_p05`, `b_p05`, `Nctrl_p05`, `a_p95`, `b_p95`, `Nctrl_p95` in `fits.csv` and `fits_declustered.csv`; the same with the prefixes `nb_` and `poisson_` after the uncertainty stage (without `ab_M` and `Nctrl_ml`, which do not depend on the method).
   - Dry run of the first stage (`dry_run2/`, inputs of `stats-13`; `followup.py`): 48 of 48 rows filled, none empty; the units that take b from their family (Patagonia, the two crustal regions) are filled too.
   - The in-slab pairs, tapered line (cut line in `pairs_all_units.csv`):

     | sub-class | controlling Mw | a, b | 5th: a, b | 95th: a, b |
     |---|---|---|---|---|
     | shallow | 7.6 | 6.581, 1.139 | 6.946, 1.214 | 6.217, 1.065 |
     | intermediate | 7.9 | 7.232, 1.177 | 7.474, 1.226 | 6.990, 1.127 |
     | Jujuy nest | 7.1 | 6.521, 1.208 | 7.299, 1.367 | 5.743, 1.050 |

   - Against the route the in-slab uses now (the same routine on the covariance printed at five decimals; rebuilt by me from the rows of `stats-13`, not SRC's own call): in-slab a within 0.004, b within 0.0002, the rate at the controlling magnitude within 0.6 %. Over all units the largest is 2.0 % (Patagonia, 15 events).
   - The uncertainty stage writes only under `runs/`, so its routine was called as its `one` does (Poisson covariance, tapered line, `stats-13` inputs): the 14 interface units equal `stats-13` to 5 × 10⁻⁷ (the rounding of the table); the 10 other units are now filled, none empty.
2. **Antarctic rows.** `geodetic.py:antarctic` builds them from the seismic rows of the margin only and writes `chi` empty; the plane's own coupling stays in `chi_an` (0.5). On the rows of the REVIEW_03 trial: two rows, equal to the two seismic Antarctic rows to 2 × 10⁻⁶ (the table's rounding). On `stats-13` the three rule-H Antarctic rows equal the seismic tapered row in every column but the label and `chi` (`followup.log`). `fits_geodetic.csv` goes from 69 rows to 66.
- **Tests:** none added or changed; the five STATS test files: 34 passed.

### Outputs (run ids, paths)
- No run. Code: `src/psha9/stats/run.py`, `uncertainty.py`, `geodetic.py`.
- Trials: `trials/review2/stats/followup.py`, `followup.log`, `pairs_all_units.csv`, `antarctic_rows_followup.csv`, `dry_run2/`.

### Figures to look at (paths, and what to compare with)
None.

### Decisions with Pablo (in his words)
None.

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- The three rule-H Antarctic rows are dropped rather than left with an empty `chi`: they would be three identical rows, and no code reads them (the interface build reads the seismic rows; the figure scripts in `figures/stats/` loop over the units of the fits, which do not include the Antarctic plane, by a search of the folder). This replaces the line of Report REVIEW_03 that lists them.
- "Every unit" taken literally: the crustal units get the pairs too, as the request says to drop the test.
- `bottom` stays 50 on the Antarctic rows (not asked; the plane has its own surface in `area_km2`).
- The first stage was run dry once more (`dry_run2/`), since `row` changed.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
None.

### Requests for other sessions
- **REV_SRC (in-slab):** the pairs are in the fit tables of any STATS run made from now on (columns in Done 1; `ab_M` is the controlling magnitude). `stats-13`, `stats-14`, `stats-15` do not hold them for the in-slab, so the two lines of `inslab/common.py` can change with the final run, or now with the build stopping on an empty column. Expect the in-slab rates at the controlling magnitude to move by up to 0.6 % against today's route (rounding of the printed covariance).
- **REV_SRC (interface):** nothing to change; the Antarctic rows it reads (`construction == "seismic"`) are as before. The key `("H", "antarctic", …)` no longer exists in the table.
- **METHODS_03 (`docs/methods/STATS.md`, not edited here):** where it says the (a, b) pairs are written for the interface, they are written for every unit; the Antarctic plane has two rows in `fits_geodetic.csv`.

### Learnings (proposed lines)
- A number another stage needs is written once, by the stage that owns the routine, for every unit: a second copy from a rounded table moved the rate by up to 0.6 %.

### Left to do
- Item 7 of REVIEW_03 (PDFs), as above.
- `uncertainty.main` with the pairs of every unit first runs end to end in the final run.
