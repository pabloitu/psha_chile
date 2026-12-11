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
