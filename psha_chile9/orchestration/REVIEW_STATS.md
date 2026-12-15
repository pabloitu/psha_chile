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

## Report METHODS_03

12 Dec. Brief: `orchestration/METHODS.md`, METHODS_03. Notes only: no code, config, data, test or run changed. One trial script was added (`trials/review2/stats/convergence.py`, read-only, for item 7 of REVIEW_03, whose paper arrived in `refs/`).

### Main result
- **Notes changed:** `docs/methods/STATS.md`, `docs/methods/SEGMENTATION.md`; three entries added to `docs/methods/TRIED_AND_DROPPED.md` (#117 to #119).
- **Rules per origin tag.**

  | note | rules | published | ours, approved by Pablo | ours, not approved |
  |---|---|---|---|---|
  | `STATS.md` | 49 | 7 | 31 | 11 |
  | `SEGMENTATION.md` | 6 | 0 | 5 | 1 |

  - Of the 7 published rules, 4 have every cited page read (the magnitude-error weight, the moment constant, the 30-event rule of b, the area regression of Strasser); each is equal to its paper or differs in a way the note states. 3 rest in part on a paper nobody read: the two line shapes (the likelihood of Weichert 1980), the declustering algorithms (Zaliapin and Ben-Zion 2013), the mechanism types (Kostrov 1974, for the summed tensor).
  - Of the 31 approved, 5 rest only on an attribution to Pablo without a quote (rows 6, 8, 15, 32, 42: Mmax, the weight-1 figure, the controlling magnitude of the (a, b) pairs, the 1949 doublet, the slice smoothing). Where an answer was a button whose wording the session wrote, the row says so.
  - The 11 not approved are session defaults. Three reach the tree: where Mc(t) is read (row 1, the measured steps), the details of the nearest neighbour (row 43, the clusters behind the bootstrap and the spatial patterns) and the normal behind the (a, b) pairs (row 44). The others reach tornado rows, record units or nothing measurable.
- **The convergence against its reference (new).** Angermann et al. (1999) is in `refs/` now and read. Its Euler vector gives, on our western edge (15.5–45.55° S), a plate speed of 6.4 cm/yr and a trench-normal rate of 5.9 cm/yr. The model's 6.6 cm/yr is the speed of the southern half (6.55 at 35–45° S): 3 % above the mean speed and 12 % above the mean trench-normal rate. Question 1.

### Done
1. **`STATS.md` brought in line with the reviewed code and DECISIONS.**
   - Header: the runs of the model with `[final]` marks, the four overlay configs, the five-stage chain, no psha_chile8 comparison.
   - Method text, new or rewritten: how Mc of a window is estimated, that the two estimates are not treated alike, and the count (14 of 1 629 windows on b-stability alone, 171 with no Mc); the three differences of our Hakimhashemi–Grünthal reading; the Patagonia check with the 1905 step; how the magnitude-error weight, the 30-event rule, the nearest neighbour and the mechanism types differ from their papers; the Grünthal window as OpenQuake has it; the half event of tolerance; the slice smoothing of the depth model; the budget's three values with their origin; the moment-constrained model as GEM's hybrid with the budget conserved, with its two differences and the cap; no constructions A, B, C (the table 324 → 66 rows); the Antarctic rate 1.97 cm/yr, two rows, the coupling written with its rate; the (a, b) pairs for every unit; the row of Hakimhashemi–Grünthal at 8.0 from 1570 and the ± 12.5 km row; the 18 % in-slab shortfall among the things stated in the paper.
   - Section 2: the list of rules that are ours and not approved, at the top; the papers never opened; 14 flags; a new list "Chosen after a result" (29 lines); the rules table with an origin column and nine new rows (41–49) for rules the code held and the note did not.
   - Section 5: a record of what the review changed.
2. **`SEGMENTATION.md`:** origin tags (a sixth row for the seven limits themselves), "Chosen after a result" (six lines: the limits reopened after 32–26° S failed its check; 26° S kept; seg3 and seg4; own b; no merges; the record test), two new flags, the run ids.
3. **`TRIED_AND_DROPPED.md`:** #117 the Kagan–Jackson budget as the budget; #118 the limit at 23° S and the northern end at the Arica elbow; #119 merging neighbouring segments. The last two were lines of the "not entered" list; they are entries now, from the archived reports. The year blocks of REVIEW_AUDIT D were already #54.
4. **Item 7 of REVIEW_03, the part that could be done** (`convergence.py`, `convergence.csv`): the vector is the final solution of the paper's Table 2 (48.8° N, 91.7° W, 0.59° per million years; p. 332).

   | band | speed, cm/yr | trench-normal, cm/yr |
   |---|---|---|
   | margin, 15.5–45.55° S | 6.41 | 5.88 |
   | 40–45° S | 6.55 | 6.26 |
   | 35–40° S | 6.55 | 5.94 |
   | 30–35° S | 6.51 | 5.92 |
   | 25–30° S | 6.42 | 5.86 |
   | 20–25° S | 6.29 | 6.05 |
   | 15–20° S | 6.10 | 5.16 |

   - Check of my reading of the vector: it gives 6.4, 5.0, 6.5 and 6.4 cm/yr at the four island sites, against the 6.6, 5.1, 6.6 and 6.0 the paper observes (it reports residuals of about 2 mm/yr; my site coordinates are approximate).
   - NUVEL-1A, from the same table: 7.9 cm/yr speed, 7.3 trench-normal on our edge.
   - Not done: Quiero et al. (2022), Cembrano et al. (2026) and Kostrov (1974) are not in `refs/`.

### Flags found
In `STATS.md` (numbers as in the note):
- 7, new: 6.6 cm/yr against Angermann's vector (above).
- 8, new: D-IF-10 still says 1.80 cm/yr on the new trench; it is 1.97 with the poles as printed.
- 9, new: D-STA-02 names the larger of two estimates and nothing of the 50-event limit, the 16th-percentile rule or the case where one estimate fails.
- 10, new: D-IF-01 still names `stats-11/fits_geodetic.csv`, "construction H".
- 11, new: the numbers of the `hg` row (`stats-16`, `haz-12`) are those of 8.0 from 1730; the row is now 1570 and has no run; the trial before gave the other sign.
- 1–6 and 12–14 kept from METHODS_02 (D-STA-06, D-STA-16, D-STA-07's missing file, the Antarctic folds, Albarello read two ways, D-STA-14 gone; the numbers of D-STA-12, D-STA-17 and D-IF-07 are those of `stats-11`). The earlier flag on D-IF-10's old plane is closed: DECISIONS has the new plane.
- Reference states corrected in the note: three keys are in REFERENCES now, two papers have PDFs and were read. Not in REFERENCES: Angermann et al. 1999, Quiero et al. 2022, Cembrano et al. 2026, and seven papers named in the code.

In `SEGMENTATION.md`: the two b rows listed under a sentence of Pablo that names other rows (REVIEW_AUDIT A 12); CAT_03's working notes say first that 26° S has no published basis and later give one.

### Outputs (run ids, paths)
- `docs/methods/STATS.md`, `docs/methods/SEGMENTATION.md`, `docs/methods/TRIED_AND_DROPPED.md` (index rows and entries 117–119; two lines of its "not entered" list point to them).
- Trial, not used: `trials/review2/stats/convergence.py`, `convergence.csv`, `convergence.log`.
- No run.

### Figures to look at (paths, and what to compare with)
None.

### Decisions with Pablo (in his words)
- **The convergence of the budget (Question 1), 13 Dec:** "no, we keep the 6.6"; "we talked about it, and no hay que poner la velocidad normal a la fosa, hay que poner la total". The budget takes the total plate speed, 6.6 cm/yr. Written into `STATS.md` (the budget, flag 7, row 38).
  - He asked where the 6.6 comes from. In the paper read: it is the observed velocity of Robinson Crusoe Island relative to stable South America (angermann_1999, abstract p. 329; Table 1 p. 331: 11.4 north and 65.0 east mm/yr). Whether psha_chile7 took it from there is not recorded.
  - What follows and is not changed: the Antarctic rows use the trench-normal rate (1.97 cm/yr; the total there is 2.02). The source rate does not depend on it (the coupling rule); the coupling quoted would read 0.065 at 2.02 (my arithmetic). For after the final run, if he wants the two alike.

Quoted in the notes from DECISIONS: "dejémoslo así ... es fácil de explicar" (the half event); "arregla el error de tipeo de los polos antárticos"; "cambiamos entonces el ser fiel a HG 2012"; "tiene que ir en el tornado"; "leave as is, write it in the report" (the moment-constrained model).

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- One tag per row. A row that mixes a published method with our changes is tagged by what decides it, and its cell names the other part.
- "Approved" also where DECISIONS attributes the rule to Pablo without a quote, or where the block of 11 Dec keeps it without his words (the Mc estimator, the slice smoothing); the cell says "attributed" or "no quote".
- The rows keep the numbers of METHODS_02 (1–40); new rules are rows 41–49, not sorted in.
- "Chosen after a result" is one list in section 2, not a line under each rule.
- The moment-constrained model is called so in the text; "rule H" appears once, to tie it to the code and the column `construction`.
- `[final]` is put on what the final run changes or makes (the Antarctic rate and rows, the pairs of every unit, the table without A, B, C, the window count, the two new rows); the fit tables of `stats-13` are not marked one by one: the second pass replaces them all.
- The trial of the convergence was made now, though this brief is notes only: it is item 7 of REVIEW_03, left "when the PDFs are in `refs/`", and it reads `data/raw/shapes/western_edge.geojson` only.
- In `TRIED_AND_DROPPED.md` the two segment trials were entered under Statistics, where their reports are.
- The pages cited for the segment limits were not opened again; the note says so.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
1. **The convergence of the budget. Answered on 13 Dec: 6.6 kept, the total speed (Decisions).** As asked: one value, 6.6 cm/yr, for the whole margin; it equals the plate speed of Angermann's vector at 35–45° S. On the whole edge the same vector gives 6.4 cm/yr as speed and 5.9 as the trench-normal rate; the Antarctic plane uses the trench-normal rate. With 5.9 the budget at coupling 0.8 is the budget of 0.71 as built.

   | convergence, cm/yr | what it is | budget against the model | equal to coupling |
   |---|---|---|---|
   | 6.6 | the model; the speed at 35–45° S | 1.00 | 0.80 |
   | 6.4 | mean speed on our edge | 0.97 | 0.78 |
   | 5.9 | mean trench-normal rate on our edge | 0.89 | 0.71 |

   Recommendation: keep 6.6 in the final run (it is running) and say in the paper what it is: the plate speed, not the trench-normal rate, cited to Angermann et al. (1999). The effect of the alternative is inside the tornado row of coupling 0.7 (about −3 % on the interface hazard, −2.4 % on the total, `haz-02`, D-IF-02); no new row. If you prefer the trench-normal rate for consistency with the Antarctic plane, it is one setting and the interface rebuilt, after the final run. No figure made: the table is the comparison.

### Requests for other sessions
- **Orchestrator (REFERENCES):** keys for Angermann, Klotz and Reigber (1999, EPSL 171, 329–334; `angermann_etal_1999.pdf`, read), Quiero et al. (2022) and Cembrano et al. (2026), both without a PDF; the seven papers named in the STATS code (REVIEW_01 list).
- **Orchestrator (DECISIONS):** D-IF-10 (1.97 cm/yr, flag 8); D-STA-02 (the estimator as coded, flag 9); D-IF-01 (no "construction H", `stats-13`); D-STA-06, D-STA-16, D-STA-12, D-STA-17, D-IF-07 (numbers and units of `stats-11`); D-IF-02 (the references of μ and v).
- **Pablo (papers):** Quiero et al. (2022), Cembrano et al. (2026), Kostrov (1974); and, to close "published, never opened": Woessner and Wiemer (2005), Zaliapin and Ben-Zion (2013), Weichert (1980), Clauset et al. (2009).
- **REV_SRC (`INTERFACE.md`):** the STATS note now says 0.066 at 1.97 cm/yr and 0.072 at 1.82, the cap and the two differences from GEM's hybrid in the words of DECISIONS; the two notes should read the same.
- **Second pass, after FINAL_01:** replace every `[final]` in the two notes (the fit table, the Antarctic rows, the pairs of the in-slab and crustal units, the window count, the rows `hg` at 1570 and ± 12.5 km, the run ids).

### Learnings (proposed lines)
- A value cited to a paper is checked against the paper on our own geometry before the citation is written: 6.6 cm/yr is a plate speed at one latitude, not the margin's trench-normal rate.
- A note keeps three things apart for every rule: where the method comes from, who approved it and in which words, and what was seen before it was chosen.

### Left to do
- The second pass for `[final]`, when the final run reports.
- Item 7 of REVIEW_03: Quiero et al. (2022) for the convergence and Kostrov (1974) for `mech.py`, when the PDFs are in `refs/`.
- Section 4 of both notes ("Review with Pablo") is empty: his review by hand is the next step.

## Report METHODS_03, second pass

13 Dec. Brief: Pablo's message of 13 Dec (the model is frozen: `final-2026-12` + `cr-25`). Notes only: no code, config, data, test or run changed. Three trial scripts read the frozen runs (`trials/review2/stats/frozen.py`, `frozen2.py`, `frozen3.py`; read-only on `runs/`).

### Main result
- **Notes changed:** `docs/methods/STATS.md`, `docs/methods/SEGMENTATION.md`. No mark for the final run is left in either.
- **The fits of the frozen model are those the notes already described.** `stats-18` against `stats-13`: b, a, the rates, Mmax, corners and large-event checks of the 48 fits are equal; so are the completeness tables, the historical checks, the Mc series, the nodal planes and the depth model. What moved:

  | what | `stats-13` | `stats-18` | cause |
  |---|---|---|---|
  | nearest-neighbour clusters | 12 128 | 12 134 | five magnitudes +0.1 in `cat-34` |
  | standard deviations of 8 units (seg2's b) | 0.058 | 0.055 | the bootstrap resamples those clusters |
  | margin, (a, b) branches apart (whole sequences) | 2.10 | 2.07 | the same |
  | margin, band of the moment ratio at χ 0.8 | 0.48–1.00 | 0.50–0.99 | the same |
  | Antarctic plate rate, cm/yr | 1.82 typed, 1.80 computed | 1.97 | poles corrected |
  | Antarctic N(≥ 6) at coupling 0.5 | 0.525 | 0.569 | the rate; IF's coupling 0.072 → 0.066, same source rate |
  | rows of `fits_geodetic.csv` | 324 | 66 | no constructions A, B, C; two Antarctic rows |
  | rows with (a, b) pairs | 28 | 48 | every unit |

- **Rules per origin tag after the approvals of 13 Dec.**

  | note | rules | published | ours, approved by Pablo | ours, not approved |
  |---|---|---|---|---|
  | `STATS.md` | 49 | 7 | 41 (10 on 13 Dec) | 1 |
  | `SEGMENTATION.md` | 6 | 0 | 5 | 1 |

  The one rule left is the same in both notes: an interface event outside every footprint goes to the nearest segment (three events; no source reads the segments). It is in none of the lists of 13 Dec that DECISIONS names.

### Done
1. **Every mark replaced by the number of the frozen run** (`STATS.md`).
   - The count of completeness windows: 1 629 windows, 14 on b-stability alone (12 on the margin with Mc 3.5–4.5; one in seg1, one in seg6), 171 with no Mc; the same as the trial.
   - The Antarctic rate 1.97 cm/yr (total 2.02) and the two rows: N(≥ 5) 3.97, N(≥ 6) 0.569 per year at a coupling of 0.5.
   - The table without A, B, C: 66 rows (18 seismic, 48 moment-constrained).
   - The (a, b) pairs of every unit. In-slab, 95th / 5th: 2.5, 1.9, 4.7. Crustal units hold them too and no crustal code reads them; the backarc's are 150 times apart under whole sequences (b with sd 0.235 on 132 events).
   - The row of Hakimhashemi–Grünthal at 8.0 from 1570 (`stats-22`): margin b +0.008, N(≥ 7) −3.8 %, N(≥ 8) −5.5 %; interface hazard −3.8 to 0 % (`haz-18`). The numbers of 1730 kept as the record. Flag 11 closed.
   - The ± 12.5 km band (`stats-21`): interface b −0.010 to −0.020, N(≥ 5) −5.5 to −9.4 %; shallow in-slab +16.5 % and forearc +23 %, outside their spread; depth zone 0.435; hazard interface 0 to +1.7 %, in-slab −0.8 to +8.4 %.
   - The other two rows on their new ids (`stats-19` NonLinLoc, `stats-20` ± 20 km): the numbers of `stats-14` and `stats-15` hold.
2. **Header and run ids** of both notes on the frozen runs; the numbers of the notes are now those of `stats-18`, and section 5 of `STATS.md` has a record "The frozen runs" of what differs from `stats-13`.
3. **The decisions of 13 Dec for this area** (DECISIONS, "The rules not yet approved, from METHODS_03"), tagged in the table and in the text:
   - where Mc(t) is read (row 1), with Pablo's caveat added to the things stated in the paper;
   - the details of nearest neighbour (43), the two covariance methods and the normal behind the pairs (44);
   - no seismic branch clipped above the budget (13), with the numbers: the margin's 95th percentile is 0.99 of the budget at χ 0.8;
   - the technical items: the Antarctic surface (17), the master-unit details (18), the completeness of the reference for the catalogue rows (19), the end of the catalogue and the bounds of b (49);
   - 6.6 cm/yr as the total plate speed (already written on 13 Dec).
4. **"After the freeze"**, a new section of `STATS.md`: the items of the post-freeze list that touch the fits or the budget, each with the size DECISIONS gives (Copiapó 1859 and the audit corrections, about +0.8 % of the interface rate at Mw ≥ 7; the NEIC mb of 1964–72, +0.13 % interface and +0.11 % in-slab; the effective convergence, 1–2 % of the total at Huasco, estimated; the corner-lowering branch, no value). Also: what was decided on 13 Dec and is already what the runs do, and that `data/raw` is ahead of the frozen runs. `SEGMENTATION.md` has one line: nothing on the list touches the limits.
5. **Stated in the paper** (`STATS.md`): the items of the magnitude audit that touch the fits (the 47 Ms-based events, crustal +3.3 % at Mw ≥ 5 with ISC-GEM's values; the in-slab events of 1971), as DECISIONS records them.
6. **Hazard sizes read again on `haz-18`**, with one definition written in the header: the smallest and largest change of a row over the 25 sites, three periods and two return periods, in % of the family's hazard. Ten cells of the rules table (rows 5, 6, 12, 15, 27, 28, 37, 38, 39, 47) and the `master_own` size in `SEGMENTATION.md`.

### Flags found
- **15, new (`STATS.md`): FINAL_01 names the wrong cause for one difference.** Its table puts the change of the standard deviations ("up to 9 % in 16 rows") on the (a, b) pairs. The 16 rows are the eight units whose nearest-neighbour rows changed, two shapes each; the pairs change no standard deviation. My reading from the tables (`frozen3.log`); the bootstrap was not run again.
- **7, kept:** the margin on the total plate speed, the Antarctic rows on the trench-normal rate (1.97 against 2.02). No effect on the source. In "After the freeze" as an item of this note, not of DECISIONS.
- **8, kept:** D-IF-10 still says 1.80 cm/yr.
- **The hazard sizes of the earlier note do not match `haz-18`** read over all sites, periods and return periods:

  | row | earlier note | `haz-18`, interface hazard |
  |---|---|---|
  | moment-constrained model against the seismic fits | +5 to +7 % | 0 to +15.6 % |
  | coupling 0.7 / 0.9 against 0.8 | −3 to +3 % | −5.8 / +5.7 % |
  | six master units | −27 to +17 % | −41.9 to +12.0 % |
  | (a, b) branches, whole sequences | −13 / +15 % | −18.7 / +22.2 % |
  | Mmax pad 0.0 / 0.4 | −2 / +2 % | −7.0 / +7.7 % |
  | cut shape | 0 % | −3.4 to +0.8 % |
  | declustered rates | −22 to +14 % | −20.6 to +40.1 % |

  The earlier sizes came from older hazard runs and I do not know how they were read (which sites and periods). The sources barely changed, so the difference is mostly the reading, not the model. The note now gives one reading with its definition.

### Outputs (run ids, paths)
- `docs/methods/STATS.md`, `docs/methods/SEGMENTATION.md`.
- Trial, not used: `trials/review2/stats/frozen_cols.py`, `frozen.py`, `frozen2.py`, `frozen3.py` and their logs.
- No run.

### Figures to look at (paths, and what to compare with)
None.

### Decisions with Pablo (in his words)
None in this pass. Quoted in the notes from DECISIONS (13 Dec): "es un supuesto razonable" and "quizás los terremotos profundos son más difíciles de detectar que unos terremotos grandes de interfaz" (where Mc is read); "sí" (rows 43, 44); "sí, margen completo" (row 13); "sí, está bien" (the technical items); "ocupa la solución más rigurosa y que más se atenga a la referencia" (the moment-constrained list); "Yes, 7.5 ± 0.5" (Copiapó 1859).

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- Rows 7 and 46 of `STATS.md` (the fits give parameters and the sources make the bins; the automatic historical rule) are tagged approved on 13 Dec. The technical batch names "file organisation" and "checks", not these rows; the cells say it is my reading.
- Row 45 (`SEGMENTATION.md` row 2) stays "not approved": I could match it to no item of the lists.
- The hazard sizes of the rules table were read again on `haz-18`, beyond the marked cells, so that the notes use one hazard run and one definition.
- The fit table of `STATS.md` changed in three cells only (the standard deviations of seg2, forearc, backarc); every other printed value is equal in `stats-18`.
- The record of 1730 for the row of Hakimhashemi–Grünthal (`stats-16`, `haz-12`) is kept in the note, marked as the record.
- `orchestration/AUDIT_MATCH.md` and `AUDIT_MW.md` were not read; their items and sizes are taken from DECISIONS and the note says so.
- The crustal thickness by fault group is not written into these notes: no STATS rule or number depends on it. `haz-18`, which is on `cr-25`, is named as the hazard run.
- The post-freeze items are one section at the end of the method part, not marks spread over the text.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
None.

### Requests for other sessions
- **Orchestrator (DECISIONS, the batch of 13 Dec):** say whether "checks" and "file organisation" of the technical items meant STATS rows 46 and 7. And put the one rule left (an interface event outside every footprint goes to the nearest; STATS row 45, SEGMENTATION row 2) in the next batch.
- **Orchestrator (FINAL.md):** the cause in the table of `stats-18` against `stats-13` (flag 15).
- **REV_HAZ (`HAZARD.md`) and REV_SRC (`INTERFACE.md`, `INSLAB.md`):** the hazard size of a tornado row needs one reading in every note. `STATS.md` uses the range over 25 sites, three periods, two return periods, in % of the family's hazard, from `haz-18/tables/tornado.csv`. If `HAZARD.md` uses another, I change mine.
- **REV_HAZ, seen in passing, not checked:** `haz-18/tables/tornado.csv` holds a row `z60_geo08`; FINAL_01 lists it as gone.
- **Orchestrator (DECISIONS):** as on 12 Dec: D-IF-10 (1.97 cm/yr), D-STA-02, D-IF-01, D-STA-06, D-STA-16, D-STA-12, D-STA-17, D-IF-07 (2.07 on the margin now).

### Learnings (proposed lines)
- A hazard size is written with its reading: the run, the sites, the periods and return periods, and whether it is a share of the family or of the total. The same row read −27 to +17 % and −41.9 to +12.0 %.
- Before naming the cause of a difference between two runs, list which units differ: 16 rows were exactly the eight units whose clusters changed.

### Left to do
- The secondary trial of the effective convergence (post-freeze list): not started. Cembrano et al. (2026) and Quiero et al. (2022) are not in `refs/`.
- Item 7 of REVIEW_03 for Kostrov (1974), when the PDF is in `refs/`.
- Section 4 of both notes ("Review with Pablo") is empty: his review by hand.

## Full margin per segment

13 Dec. Brief: Pablo's message of 13 Dec (supplementary figure, no model change). A trial on the frozen run `stats-18`, read-only on `runs/`; no code, config, note or run changed. Trial, not used.

### Main result
- **No model fails a segment.** At Mw ≥ 7, 7.5, 8 and 8.5 the observed count lies inside the 5–95 % band in 7 of 7 segments under each of the three models.
- **On the whole the full margin is at least as consistent as the segmented models, with 2 fitted numbers instead of 14 or 12.** Poisson log-likelihood summed over the seven segments (higher is better):

  | threshold | full margin, shared by area | seven segments, own fits | six master units |
  |---|---|---|---|
  | Mw ≥ 7 | **−14.9** | −17.7 | −17.1 |
  | Mw ≥ 7.5 | −13.5 | **−12.8** | −12.9 |
  | Mw ≥ 8 | **−9.9** | −10.4 | −10.2 |
  | Mw ≥ 8.5 | **−8.1** | −8.1 | −8.3 |
  | segments inside the band, each threshold | 7 of 7 | 7 of 7 | 7 of 7 |
  | fitted numbers (b and rate per unit) | 2 | 14 | 12 |

  - The margin is ahead at Mw ≥ 7 (by 2.8 and 2.2), a little behind at 7.5 (0.7), ahead at 8 (0.5, 0.3) and level at 8.5.
  - The four thresholds hold the same large events, so they are not four independent tests; I give no sum over thresholds.
  - At Mw ≥ 8.5 the own fit of 23.3–26° S has Mmax 8.2, expects nothing and sees nothing; that gives the own fits 0.5 at that threshold.
- **Where each model is furthest from its record, Mw ≥ 7** (expected / observed):

  | segment, ° S | observed | full margin | own fit | master units |
  |---|---|---|---|---|
  | 15.5–19.1 | 9.2 | 8.0 | 6.1 | 5.6 |
  | 19.1–23.3 | 8.7 | 8.2 | 6.8 | 6.0 |
  | 23.3–26 | 7.1 | 4.7 | 6.3 | 6.7 |
  | 26–29.9 | 6.4 | 6.6 | 10.5 | 9.7 |
  | 29.9–32 | 3.8 | 3.5 | 8.7 | 5.4 |
  | 32–37 | 10.8 | 9.6 | 12.4 | 14.8 |
  | 37–45.55 | 11.4 | 15.2 | 9.6 | 9.0 |
  | sum | 57.3 | 55.8 | 60.4 | 57.2 |
  | expected over observed, range | | 0.66–1.34 | 0.66–2.30 | 0.61–1.47 |

  The observed column is the count under the margin's b; under the other two models it differs by up to 0.4 events (see "How it is counted").
  - The margin is low at 23.3–26° S (4.7 against 7.1) and high at 37–45.55° S (15.2 against 11.4). At 32–37° S it is low for the larger events: 4.6 expected against 7.7 observed at Mw ≥ 7.5 and 1.9 against 3.8 at Mw ≥ 8, both inside the band near its upper edge.
  - The own fits are high at 29.9–32° S (8.7 against 3.8) and 26–29.9° S (10.5 against 6.6), as the notes already say.

### How it is counted
- **Expected count.** The events a fit expects inside the completeness table at and above the threshold, as the large-event check does (`gr.check`): bins of Mw 7.0–7.4 since 1905, 7.5–8.4 since 1830, 8.5 and above since 1550, up to the unit's Mmax.
  - Full margin: the margin fit times the segment's share of the fault surface (the edge–50 km footprints of the budget; the seven add up to the margin, 538 742 km²).
  - Own fits: the fit of the segment.
  - Master units: each unit's fit shared among its segments by fault surface. 32–37 and 29.9–32° S share one unit; 23.3–26° S takes the unit north of 25.5° S and 9 209 km² of the unit south of it, as the run shares it.
- **Observed count.** The weighted count of the check: class weight times the magnitude-error weight, inside the same table. The magnitude-error weight uses the b of the fit, so each model has its own count; they differ by 0.4 events at most.
- **Band.** 5–95 % of a negative binomial around the expected count, with the dispersion of the nearest-neighbour clusters of that segment (1 to 4.4; 4.4 at 37–45.55° S, the 1960 sequence), and half an event of tolerance on both sides.
- **Score.** Poisson log-likelihood of the observed count given the expected one, per segment, summed. The counts are weighted and not whole numbers, so the factorial is taken as a gamma function.
- **Check of the trial.** The 14 fits rebuilt in the script equal `stats-18/fits.csv` (b, rate, expected and observed Mw ≥ 7; largest difference 5 × 10⁻⁶). The seven segments under the margin model add up to the margin's check of the run (55.8 / 57.3 at Mw ≥ 7, 11.2 / 14.6 at Mw ≥ 8).

### Done
1. The trial script, the per-segment table (84 rows: 4 thresholds, 7 segments, 3 models) and the table of scores.
2. One figure, four panels (one per threshold), segments north to south, the three models side by side with their bands, the observed count on each, the score of each model in the panel.

### Outputs (run ids, paths)
- `trials/review2/stats/margin_per_segment.py`, `.log`.
- `trials/review2/stats/margin_per_segment.csv` (per segment), `margin_per_segment_scores.csv` (per threshold and model).
- `trials/review2/stats/margin_per_segment.png`, `.pdf`.
- No run. Reads `stats-18`, `cat-35`, `data-11`.

### Figures to look at (paths, and what to compare with)
- `trials/review2/stats/margin_per_segment.png`. In each segment, compare where the black diamond (observed) sits against the three coloured markers (expected) and their bars. Thick bar: the 5–95 % band; thin line: the half event of tolerance.
- Proposed caption: "Large earthquakes per interface segment, north to south, against three rate models: the full-margin fit shared by fault surface (dark blue), the own fit of each of the seven segments (light blue) and the six master units (orange). Markers: events expected inside the completeness table (Mw 7.0 from 1905, 7.5 from 1830, 8.5 from 1550). Thick bars: 5–95 % band of the count (negative binomial with the dispersion of the earthquake clusters); thin lines: half an event of tolerance. Diamonds: weighted count observed. In each panel, the number of segments inside the band and the Poisson log-likelihood summed over the segments."

### Decisions with Pablo (in his words)
None.

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- Each model is scored against the count under its own b, as the check does. With one count for all three (the margin's) the result is the same: 7 of 7 everywhere, the log-likelihoods within 0.13 (columns `*_common` of the tables).
- The dispersion is that of the segment's clusters, for the three models alike.
- A threshold counts every bin at and above it inside the table, as the check; not one window per threshold.
- The band is that of the count given the fit (the check's). The uncertainty of the fits is not in it.
- Colours: two blues for the margin and the segments (the house rule for interface figures); the master units orange, since FIGURE_STYLE has no colour for a third series.
- Scores written inside each panel, as the brief asks, though FIGURE_STYLE keeps notes out of figures.
- No sum of the scores over thresholds (they share events).
- The figure is in the trial folder, PNG and PDF, 17.5 cm wide.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
None.

### Requests for other sessions
- **FIG:** if the figure goes into the supplement, port it to `figures/` from the script and the two tables.
- **REV_SRC (`INTERFACE_SEGMENTATION.md`):** the per-segment numbers of the frozen run are in `margin_per_segment.csv`, if the note is to cite them.

### Learnings (proposed lines)
- With counts this small the 5–95 % band passes every model; a summed likelihood separates them where pass or fail does not.
- The weighted count of a check depends on the b of the fit it is checked against; say which b when one observed number is shown for several models.

### Left to do
- Nothing in this brief.

### Addition (13 Dec): the moment-constrained full margin in the same check
Pablo, 13 Dec: "Can you make the same check for the geodetic full margin branch? ... so we also know that that branch is sufficient." Added to the same script, figure and tables as a fourth model. The figure and the two tables above are replaced by the four-model versions (112 rows per segment; the observed count is now a black tick, the diamond being this model's marker).

- **The branch passes everywhere and scores as well as the seismic margin or better.** 7 of 7 segments inside the band at each threshold. Summed Poisson log-likelihood:

  | threshold | full margin, seismic fit | full margin, moment-constrained | seven segments, own fits | six master units |
  |---|---|---|---|---|
  | Mw ≥ 7 | −14.9 | −14.9 | −17.7 | −17.1 |
  | Mw ≥ 7.5 | −13.5 | −13.4 | **−12.8** | −12.9 |
  | Mw ≥ 8 | −9.9 | **−9.7** | −10.4 | −10.2 |
  | Mw ≥ 8.5 | −8.1 | **−7.8** | −8.1 | −8.3 |
  | events expected on the margin, Mw ≥ 7 / 7.5 / 8 / 8.5 | 55.8 / 26.8 / 11.2 / 6.0 | 56.6 / 27.6 / 12.0 / 6.8 | | |
  | events observed on the margin | 57.3 / 32.3 / 14.6 / 8.3 | the same | | |

  - It is the seismic line below the largest events plus the characteristic part, so the two margin models differ only at the top: 0.8 events more at every threshold over the whole margin, which brings it closer to the record from Mw 7.5 up (the seismic margin is 2.3 events short at Mw ≥ 8.5, this branch 1.5).
  - Its weak places are those of the seismic margin: 23.3–26° S low at Mw ≥ 7 (4.8 expected, 7.1 observed), 37–45.55° S high (15.5 against 11.4), 32–37° S low for the larger events (4.7 against 7.7 at Mw ≥ 7.5).
- **What the model is here.** The list of the tree, as the interface stage builds it (`interface/mfd.py:rule_h` on the row of `stats-18/fits_geodetic.csv`, coupling 0.8, bottom 50 km, the Gaussian cut at −2σ and +0.5σ, the list to Mmax 9.7), shared among the segments by fault surface. Same observed count, dispersion and band as the seismic margin (it has the margin's b).
- **Check.** The list rebuilt in the script holds the budget (ratio 1.000000) and equals `if-10` (`tables/record.csv`): characteristic rate 0.001630 per year; 27.61 events expected at Mw ≥ 7.5 and 6.83 at Mw ≥ 8.5 inside the table, against 27.609 and 6.831.
- **Limits of what this shows.** Sharing by fault surface says where the events are expected, not how far a rupture runs: an Mw 9 of this branch is counted in one segment, as an observed one is by its epicentre. And the band of the check does not include the uncertainty of the budget (coupling, convergence).
- **Defaults taken:** purple for this branch, the colour the STATS figures already use for it; "2 fitted numbers" in the table of scores, the budget not being fitted to the catalogue; the tree's coupling 0.8 only, not the 0.7 and 0.9 rows.
- **Outputs:** the same files (`margin_per_segment.py`, `.log`, `.csv`, `_scores.csv`, `.png`, `.pdf`). Caption to add after "the own fit of each of the seven segments (light blue)": "the moment-constrained full-margin model shared by fault surface (purple)"; and "Black ticks: weighted count observed" in place of the diamonds.

## Report FINAL_03 (REV_STATS)

13 Dec. Brief: `orchestration/FINAL.md`, "Brief FINAL_03", step 1, the REV_STATS part; DECISIONS, "One final run, after every note is validated", items 1–16. No model run; nothing written under `runs/` or `data/raw/`; no git command.

### Main result
- **The STATS part is implemented and tested.** One setting changes the model: the convergence of the budget, 6.6 → 6.7 cm/yr. The STATS tests pass (36), and the whole suite in `tests/` passes but for one test of the catalogue that is not mine (150 passed, 1 failed; Requests).
- **What 6.7 does, from a dry check on the rows of `stats-18`** (no run):

  | at coupling 0.8, the model's list | 6.6 cm/yr | 6.7 cm/yr |
  |---|---|---|
  | budget, N m per year | 8.534 × 10²⁰ | 8.663 × 10²⁰ (+ 1.5 %) |
  | share of the budget the margin fit releases | 0.711 | 0.701 |
  | characteristic earthquake, once per | 614 yr | 583 yr |
  | N(≥ 8) / N(≥ 8.5) / N(≥ 9) of the list | | + 0.2 / + 0.6 / + 1.6 % |
  | N(≥ 9), mean of the two rate models | | + 0.9 % |
  | events expected inside the table, Mw ≥ 7.5 / ≥ 8.5 (observed 32.3 / 8.3) | 27.61 / 6.83 | 27.65 / 6.87 |

  - In the hazard, by interpolation of the coupling rows of `haz-18` (0.9 against 0.8 is + 12.5 % of budget and 0 to + 5.7 % of interface hazard): up to about + 0.7 % on the moment-constrained branch and half of that on the tree. My estimate, not a run.
- **Albarello (flag 5 of `STATS.md`): early on synthetic catalogues, late on the real one.** Both sentences came from psha_chile8; "late on synthetic catalogues" was a wrong shortening. Fixed in the note.
- **The supplementary figure "Full margin per segment"** is done (the two sections above). It is drawn on `stats-18`; it is to be drawn again on the final run.

### Done, item by item
| item | line of DECISIONS | what was done | files | test or check |
|---|---|---|---|---|
| Convergence 6.7 cm/yr | "One final run", item 12: "The convergence rate is 6.7 cm/yr, cited to Métois et al. 2013 ... It replaces 6.6 in the budget." | `geodetic.v` 0.066 → 0.067, with the citation in a comment | `config/stats.yaml` | `tests/test_geodetic.py::test_budget_of_the_margin` (the value, χ μ A v on the margin's surface, 8.663 × 10²⁰); `::test_rows_keep_the_budget_of_the_reference` (no overlay config carries another budget); dry check `trials/review2/stats/convergence67.py` |
| The citation, in the note | item 12 | the budget section, flag 7, row 38, "After the freeze" and a record in section 5 of `STATS.md` | `docs/methods/STATS.md` | page read: metois_2013 p. 1 |
| The citation, in REFERENCES | item 12 | `metois_2013` marked as the source of the convergence; three new keys for its sources (`angermann_1999`, read; `kendrick_2003`, `vigny_2009`, not held, not read) | `docs/REFERENCES.md` | – |
| No effective convergence, a limitation | item 12: "No effective convergence (Pablo, 13 Dec); stated as a limitation." | written in the budget section and in "After the freeze"; nothing in the code | `docs/methods/STATS.md` | – |
| Albarello's sentence | "Validation of STATS.md": "Albarello's contradiction (flag 5) checked by REV_STATS" | section 1 and flag 5 rewritten; the two lines of `TRIED_AND_DROPPED.md` (#30 and the list at its top) closed | `docs/methods/STATS.md`, `docs/methods/TRIED_AND_DROPPED.md` | `trials/review2/stats/albarello_synth.py` (300 synthetic catalogues, two cases) |
| The figure "Full margin per segment" | "Validation of INTERFACE.md": "Shown in a supplementary figure, segment by segment (REV_STATS, "Full margin per segment")" | done before this brief; the script now takes the run ids, to draw it on the final run | `trials/review2/stats/margin_per_segment.py` | run again on `stats-18` / `if-10`: the same numbers |

### What the cited page says (metois_2013 p. 1, read)
- Introduction: "At these latitudes, the Nazca and South American plates converge at a rate of 67 mm yr⁻¹ (Angermann & Klotz 1999; Kendrick et al. 2003; Vigny et al. 2009)". "These latitudes" are 18–24° S, North Chile. We take the value for the whole margin; the note says so.
- Summary, same page: at these latitudes 10 to 12 mm/yr, 15 % of the convergence, are taken by the rotation of an Andean block, which "reduces the accumulation rate on the subduction interface to 56 mm yr⁻¹ in this area". This is the effective convergence item 12 leaves out. Question 1.
- The first of the three sources is the paper in `refs/` (Angermann, Klotz and Reigber 1999; read on 12 Dec). Its Euler vector gives 6.4 cm/yr on our edge as a mean, so 6.7 is 4.5 % above it. Kendrick et al. 2003 and Vigny et al. 2009 are not held and not read.

### Albarello: how it was settled
- **The records.** psha_chile8 `fits/FITS.md`: on synthetic catalogues Albarello is "7–38 years early up to 7.0, 53–123 early at 7.5", and its answer on the real catalogue for Mw ≥ 7.5 (about 1907) is called "its late answer ... a hint that the 19th-century record above 7.5 is short". psha_chile8 DECISIONS shortened this to "places completeness late on synthetic catalogues". The note carried both.
- **The run's own check** (`stats-18/historical_checks.csv`, real catalogue): Albarello gives 1927 for Mw ≥ 7.0 and ≥ 7.5, against the table's 1905 and 1830. Late.
- **Our code on synthetic catalogues** (the run cannot say this, so a trial: events from the margin fit since 1500, the table's steps as the truth; year found minus true year, median and 5–95 %):

  | class | three in ten earlier events kept | nothing before the steps |
  |---|---|---|
  | Mw ≥ 7.0 (true 1905) | −18 (−218 to +22) | +2 (−18 to +42) |
  | Mw ≥ 7.5 (true 1830) | −23 (−183 to +37) | +17 (−23 to +77) |
  | Mw ≥ 8.0 (true 1830) | −123 (−223 to −3) | −63 (−203 to +37) |
  | Mw ≥ 8.5 (true 1550) | +117 (+57 to +197) | +117 (+57 to +198) |

  Negative is early. With a partial earlier record, as a historical catalogue is, it runs early at 7.0 to 8.0, in the direction psha_chile8 found and by less. For Mw ≥ 8.5 it returns about 1667 whatever the case: the span of the record sets it, not the data.

### Outputs (run ids, paths)
- Changed: `config/stats.yaml`, `tests/test_geodetic.py`, `docs/methods/STATS.md`, `docs/methods/TRIED_AND_DROPPED.md`, `docs/REFERENCES.md`, `trials/review2/stats/margin_per_segment.py`.
- New, trial, not used: `trials/review2/stats/convergence67.py`, `.csv`, `.log`; `albarello_synth.py`, `.csv`, `.log`.
- No run. The run ids in `config/stats*.yaml` are still those of the frozen runs (`stats-18` to `stats-22`); the chain sets the new ones.

### Tests
- `tests/test_stats.py`, `test_extend.py`, `test_geodetic.py`, `test_planes.py`, `test_uncertainty.py`: 36 passed (34 before, two new).
- The whole of `tests/`: 150 passed, 1 failed, `tests/test_catalog.py::test_moved_records` (the catalogue's matching, being changed by REV_CAT for item 4; not touched here).

### Figures to look at (paths, and what to compare with)
None new. `trials/review2/stats/margin_per_segment.png` is unchanged.

### Decisions with Pablo (in his words)
None in this brief. Implemented from DECISIONS: "ok use metois"; "I dont wanna calculate poles, just use a referenced value".

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- The numbers of `STATS.md` stay those of the frozen runs (6.6); the note gives what 6.7 changes from the dry check. They are replaced after the final run.
- The brief asks to settle Albarello "from the run's own check". The run's check is on the real catalogue and gives "late"; the sentence in doubt was about synthetic catalogues, so I also ran our code on synthetic ones (a trial, no run).
- The new reference keys are in a section at the end of `REFERENCES.md`; no DOI is given for them, none was read on a page. The first source is entered with its three authors, as its PDF has them (metois_2013 prints two).
- The second new test reads the overlay configs and fails if one of them sets a budget of its own.
- The per-segment script takes the STATS and interface run ids as arguments (default the frozen ones).
- Not done, because not on the list of items 1–16 or of my part: the nearest-neighbour margin row leaving the tornado ("Validation of STATS.md", presentation only); the stop with an error in place of the corner-lowering branch (13 Dec, "at the clean-up"); the Antarctic rows on the total plate speed (flag 7).

### Questions for Pablo (numbered, each with a recommendation; only science questions)
1. **The paper cited for 6.7 cm/yr takes 15 % off on the same page.** Métois et al. (2013) give 67 mm/yr as the plate convergence at 18–24° S and 56 mm/yr as what loads the interface there, after the Andean block. Item 12 decides no effective convergence, stated as a limitation, and the post-freeze list put its size at about 2 % of the budget (partitioning) and 1–2 % of the total hazard at Huasco. In North Chile, by this paper, what is left out is 15 % of the budget: the same as a coupling of 0.67 instead of 0.8, just outside the coupling row of 0.7 (−5.8 to 0 % of interface hazard for that row in `haz-18`, on the moment-constrained branch).
   - Recommendation: keep the decision and the 6.7. Say in the paper that the budget takes the whole plate convergence, that Métois et al. remove 15 % at 18–24° S, and that the coupling rows (0.7 to 0.9) cover it nearly. No new row, no run. If you prefer, the 0.7 row can be named as the one that stands for it.

### Requests for other sessions
- **Orchestrator and the readiness session (step 2): run `pytest tests`, not `pytest` from the repository.** From the repository, pytest also collects two scripts outside `tests/`: `figures/crustal/count_test.py` (fails on a database key that is gone) and `logs/final/prep/queue_test.py`. The second builds and **starts two OpenQuake jobs on this machine when it is imported** (`remote.start`, host "local"). In my run it stopped before building anything, on a setting its old config lacks (`mmin`); nothing was started and no server was contacted. It should not carry a name pytest collects, or `testpaths = tests` should be set.
- **REV_CAT:** `tests/test_catalog.py::test_moved_records` fails: `r.dt` on a row is read by pandas as the datetime accessor (the column is named `dt`); `r["dt"]` would read the column.
- **REV_SRC (`INTERFACE.md`, `INTERFACE_SEGMENTATION.md`):** 6.6 cm/yr is still written in `INTERFACE.md` (the budget of section 1 with 8.53 × 10²⁰, the line on Angermann and Quiero as "not read", the post-freeze row, flag 11, the list of unread papers, row 19) and in `INTERFACE_SEGMENTATION.md` section 9. It is 6.7 cm/yr, metois_2013 p. 1 (read), 8.66 × 10²⁰ N m per year at coupling 0.8; Quiero et al. and Cembrano et al. are no longer cited for it.
- **REV_HAZ (the chain):** nothing of STATS is rebuilt by hand; `config/stats.yaml` holds 0.067 and the overlays inherit it. After the chain: `python trials/review2/stats/margin_per_segment.py <stats run> <interface run>` draws the supplementary figure on the final run.
- **Orchestrator (DECISIONS):** item 12 names "Angermann & Klotz 1999" as metois_2013 prints it; the paper is Angermann, Klotz and Reigber (1999). D-IF-02 still gives no value or reference for the convergence.
- **Pablo (papers), only if they are to be read:** Kendrick et al. 2003 (J. S. Am. Earth Sci. 16, 125–131), Vigny et al. 2009 (PEPI 175, 86–95).

### Learnings (proposed lines)
- From the repository root pytest collects every `*_test.py`; a script that acts when imported must not be named so, and the suite is run as `pytest tests`.
- A value taken from a paper is written with the place the paper gives it for (67 mm/yr is for 18–24° S), and the same page is read for what the paper does with it next.

### Left to do
- After the final run: the numbers of `STATS.md` and `SEGMENTATION.md` on the new runs; the supplementary figure drawn again.
- The four papers of "Validation of STATS.md" (Woessner and Wiemer 2005, Clauset et al. 2009, Weichert 1980, Zaliapin and Ben-Zion 2013) against the code, when they are in `refs/`.

## Report FINAL_03 (REV_STATS), additions: items 17 and 19

13 Dec. Brief: Pablo's message of 13 Dec (two additions to the STATS part: DECISIONS, "One final run", items 17 and 19). Code, config and tests changed; no model run; nothing written under `runs/` or `data/raw/`. The trial on `cat-35` is in `trials/review2/stats/` (trial, not used). **Stopped here: nothing is built on the new steps until Pablo says so.**

### Main result
- **Antarctic count (item 17): five events, coupling 0.138, as expected.** From 1964: two events, 0.088. STATS now writes the count; the rule itself is applied in the interface code, which is REV_SRC's and still reads the old count (Requests).
- **Completeness (item 19): the whole change comes from Woessner and Wiemer; Clauset changes no fit.**
  - With b_ave over five cutoffs instead of six, the margin's table is complete at Mw 5.0 from 1975 instead of 1990. Every unit on that table moves, inside its bootstrap spread.
  - With Clauset's rule the steps from Mw 5.0 up are those of `stats-18`; only steps below Mw 5, which no fit reads, move.
  - The trial's own copy of the old estimators reproduces `stats-18` exactly (Mc and its percentiles in 1 187 windows; the fits to 2 × 10⁻⁵), so the differences below are the methods'.
- **One thing to know before deciding (Question 1):** the formula of Woessner and Wiemer, as printed, can be read both ways, five cutoffs or six, and that choice alone is what moves the model.

### The table: new against `stats-18` (tapered fits, catalogue `cat-35`)
"New" is both methods together; it equals Woessner and Wiemer alone in every number. Clauset alone equals `stats-18` in every number.

| unit | completeness steps, `stats-18` → new | b | N(≥ 5) per yr | N(≥ 6) per yr | N(≥ 7) per yr | from |
|---|---|---|---|---|---|---|
| interface margin | 5.0 from 1990, 5.1 from 1964 → 5.0 from 1975, 5.1 from 1964 | 0.957 → 0.942 (−1.6 %) | 29.27 → 28.60 (−2.3 %) | 3.230 → 3.270 (+1.2 %) | 0.356 → 0.374 (+4.9 %) | Woessner–Wiemer |
| in-slab shallow | the same change | 1.139 → 1.152 (+1.2 %) | 8.77 → 8.87 (+1.1 %) | 0.636 → 0.624 (−1.9 %) | 0.0433 → 0.0412 (−4.8 %) | Woessner–Wiemer |
| in-slab intermediate | the same change | 1.177 → 1.187 (+0.9 %) | 25.50 → 25.71 (+0.8 %) | 1.696 → 1.670 (−1.5 %) | 0.1104 → 0.1062 (−3.8 %) | Woessner–Wiemer |
| Jujuy nest | the same change | 1.208 → 1.191 (−1.4 %) | 3.46 → 3.42 (−1.3 %) | 0.212 → 0.218 (+2.7 %) | 0.0093 → 0.0099 (+6.2 %) | Woessner–Wiemer |
| crustal, all classes | 5.0 from 1990, 5.1 from 1976 → 5.0 from 1976 | 1.022 → 1.020 (−0.2 %) | 7.08 → 7.07 (−0.2 %) | 0.672 → 0.673 (+0.2 %) | 0.0594 → 0.0598 (+0.7 %) | Woessner–Wiemer |
| crustal forearc | the same change | 1.036 → 1.002 (−3.3 %) | 3.44 → 3.33 (−3.1 %) | 0.311 → 0.326 (+4.8 %) | 0.0163 → 0.0181 (+11.2 %) | Woessner–Wiemer |
| crustal arc | the same change | 1.094 → 1.089 (−0.4 %) | 1.59 → 1.58 (−0.5 %) | 0.128 → 0.128 (+0.6 %) | 0.0090 → 0.0092 (+1.6 %) | Woessner–Wiemer |
| crustal backarc | the same change | 0.949 → 0.992 (+4.5 %) | 1.88 → 1.96 (+4.1 %) | 0.210 → 0.198 (−5.7 %) | 0.0202 → 0.0174 (−14.0 %) | Woessner–Wiemer |
| crustal Patagonia (family b) | the same change | 1.022 → 1.020 | 0.200 → 0.221 (+10.7 %) | 0.0190 → 0.0211 (+11.1 %) | 0.0017 → 0.0019 (+11.6 %) | Woessner–Wiemer (15 → 17 events) |
| Antarctic source | none (budget only; b of 37–45.55° S, whose steps from 5.0 do not move) | 0.844 → 0.844 | 0.527 → 1.098 (+108 %) | 0.0755 → 0.1572 (+108 %) | 0.0107 → 0.0223 (+108 %) | the count of item 17 (coupling 0.066 → 0.138); neither completeness method |

- Crustal steps also hold "7.5 from 1905", and the interface the historical steps (7.0 from 1905, 7.5 from 1830, 8.5 from 1550); unchanged.
- Events inside the tables: margin 2 292 → 2 382; shallow in-slab 1 582 → 1 664; intermediate 1 653 → 1 778; forearc 899 → 942; backarc 132 → 151.
- Every change of b is within one bootstrap standard deviation of `stats-18` (margin −0.015 against 0.026; forearc −0.034 against 0.080; backarc +0.043 against 0.235). The margin's N(≥ 7) stays inside its 5–95 % band (0.267 to 0.455).
- The large-event check at Mw ≥ 7 passes in every unit, as before.
- Not in the table: the six master units and the regional units (they take the margin's table and would move like it); the hazard (no run).

### Why each method does what it does (the margin, 1 153 windows of 250 events)
| | `stats-18` | Woessner–Wiemer alone | Clauset alone | both |
|---|---|---|---|---|
| windows with a lower Mc / a higher Mc | | 214 / 8 | 26 / 399 | 125 / 401 |
| mean change of Mc | | −0.05 | +0.07 | +0.04 |
| windows without an Mc | 125 | 45 | 125 | 45 |
| windows where KS gives none (b-stability alone) | 12 | 16 | 183 | 221 |
| steps from Mw 5.0 | 5.0 from 1990, 5.1 from 1964 | 5.0 from 1975, 5.1 from 1964 | 5.0 from 1990, 5.1 from 1964 | 5.0 from 1975, 5.1 from 1964 |
| steps below Mw 5.0 | 4.3 from 2016, 4.4 from 2011, 4.8 from 1990 | 4.3 from 2016, 4.4 from 2011, 4.7 from 1994, 4.8 from 1985, 4.9 from 1980 | 4.1 from 2024, 4.2 from 2022, then as `stats-18` | 4.1 from 2023, 4.2 from 2016, 4.4 from 2010, 4.5 to 4.7 from 1996–1994, 4.8 from 1990, 4.9 from 1980 |

- **Woessner–Wiemer.** With five cutoffs b_ave reaches less far up, so b counts as stable at a lower cutoff: Mc falls in 214 windows, mostly before 1990, and 80 windows that had no Mc now have one. The Mw 5.0 step of `stats-18` (1990) rested on one window; it is 1975 now.
- **Clauset.** The cutoff of the smallest distance lies at the old cutoff or a little above it (399 windows up, by 0.1 on the median), and the plausibility test rules out the exponential in 16 % of the windows (183; a test at 0.1 rules out one good window in ten by construction). Those windows take b-stability alone, as the rule of 11 Dec has it. None of this reaches Mw 5.0.

### Done
1. **Item 17, the Antarctic count** (`stats/geodetic.py`, `config/stats.yaml`).
   - `footprint(edges)`: the surface footprint of the plane from its edges (trench to 50 km), the strips merged so the folds count once. `footprint_events`: every event of Mw ≥ 6 with its epicentre inside, any class, each as one event, flagged from 1960 and from 1964; an event of the `exclude` list is listed and not counted.
   - The Antarctic rows of `fits_geodetic.csv` get two columns, `footprint6_1960` and `footprint6_1964`; the events go to a new table of the run, `antarctic_events.csv`. The columns of the class count (`obs6_1964`, `events6_1964`) stay, for the record.
   - The events, on `cat-35` and the plane of `stats-18` (`trials/review2/stats/antarctic_count.py`, `antarctic_events.csv`):

     | date | Mw | lon, lat | class weight, interface | counted from 1960 | from 1964 |
     |---|---|---|---|---|---|
     | 1960-05-23 | 6.1 | −75.70, −48.09 | 0.84 | yes | |
     | 1960-06-02 | 6.6 | −74.25, −46.34 | 0.44 | yes | |
     | 1963-05-19 | 6.4 | −75.40, −46.53 | 0.93 | yes | |
     | 1972-02-09 | 6.0 | −74.07, −51.84 | 0.07 | yes | yes |
     | 2024-11-08 | 6.3 | −75.64, −46.78 | 0.97 | yes | yes |
     | 1970-06-14 | 6.5 | −74.04, −52.03 | 0 | no: 20 km outside the footprint, and on the exclude list (strike-slip, as item 17 records it) | no |

   - The coupling, by the rule as the interface stage applies it, on the row of `stats-18` (plane 116 012 km², 1.97 cm/yr, b 0.844):

     | count | events | years | coupling | N(≥ 6) of the source, per yr |
     |---|---|---|---|---|
     | footprint, from 1960 | 5 | 66.9 | 0.138 | 0.157 |
     | footprint, from 1964 | 2 | 62.9 | 0.088 | 0.100 |
     | the class, from 1964 (`stats-18`, `if-10`) | 1 | 62.9 | 0.066 | 0.075 |

   - Ten other events of Mw ≥ 6 since 1960 lie within a degree of the footprint's box and outside the footprint (56 to 255 km; the Aysén events of 1960, 1965, 1991 and 2007 among them); listed in `antarctic_count.log`.
2. **Item 19, the estimators** (`stats/table.py`, `config/stats.yaml`).
   - b-value stability: b_ave over five cutoffs, Mco to Mco + 0.4 (woessner_wiemer_2005 p. 689, read).
   - KS: the cutoff that minimises the KS distance to the fitted exponential (clauset_2009 pp. 671–672, eq. 3.9, read), then the plausibility test of pp. 675–677 (read): synthetic samples that draw each event from the fitted exponential with probability n_tail / n and from the events below the cutoff otherwise; each synthetic sample fitted again with its own cutoff; p the share with a larger distance; ruled out at p ≤ 0.1. The old code took the lowest cutoff not rejected, simulated the tail only and kept the cutoff fixed.
   - The combination is unchanged: the larger of the two; b-stability alone where KS gives none; no Mc where b-stability finds none.
3. **The trial on `cat-35`** (`mc_methods.py`): the four combinations of old and new estimators on the windows, seeds and resamples of the run, for the margin and 37–45.55° S; the steps; the fits of ten units and the Antarctic list.

### Outputs (run ids, paths)
- Changed: `src/psha9/stats/table.py`, `src/psha9/stats/geodetic.py`, `config/stats.yaml`, `tests/test_stats.py`, `tests/test_geodetic.py`.
- Trial, not used: `trials/review2/stats/mc_methods.py`, `.log`, `mc_methods_steps.csv`, `mc_methods_fits.csv`, eight `mc_methods_series_*.csv`; `antarctic_count.py`, `.log`, `antarctic_events.csv`.
- No run.

### Tests
- New, `tests/test_stats.py`: `test_bstab_averages_five_cutoffs` (a sixth cutoff would change the answer); `test_ks_scan_against_a_plain_loop` (the fast scan against one written bin by bin); `test_ks_of_clauset_finds_the_cutoff_or_rules_the_fit_out` (a known Mc found, never below it; two spikes ruled out). Changed: `test_mc_of_a_thinned_sample` (b-stability at the true 5.0, KS at 5.0 to 5.3).
- New, `tests/test_geodetic.py`: `test_antarctic_events_by_the_footprint` (inside and outside, any class, the magnitude, the two first years, an excluded event).
- STATS tests: 40 passed. The whole of `tests/`: 168 passed.

### Figures to look at (paths, and what to compare with)
None made. The eight `mc_methods_series_*.csv` hold Mc(t) per variant if a figure is wanted.

### Decisions with Pablo (in his words)
None in this brief. Implemented from DECISIONS items 17 ("we should get all events within the footprint for safety"; "Ok. Approved") and 19 ("Yes").

### Defaults taken (housekeeping you decided yourself, one line each, so Pablo can reverse any)
- The fit is ruled out at p ≤ 0.1, as the paper words it (p. 677); item 19 writes "p ≥ 0.1". They differ only at p exactly 0.1.
- 200 synthetic samples per test, as before (the paper asks 1 / (4 ε²) for an accuracy ε of p: 200 gives 0.035; it used 1 000 to 10 000).
- A cutoff must keep 50 events and may not exceed Mw 7.0, as before (ours). The cap of 3 000 simulated events is gone: the synthetic samples have the size of the sample.
- The exponential is the binned one with the maximum-likelihood b of the bins, in both estimators (ours; the papers work with their own estimators of the slope).
- The step rule, the windows of 250 events and the bootstrap of each window are untouched. Woessner and Wiemer take the mean of the bootstrap as Mc (p. 689); ours takes the window's own Mc and its 16th percentile. Not in item 19, so left.
- 1970-06-14 is on the exclude list with the reason as DECISIONS gives it; I did not read the abstract. It is outside the footprint in any case.
- The notes (`STATS.md`) are not changed for items 17 and 19 yet: after Pablo's word on the steps.

### Questions for Pablo (numbered, each with a recommendation; only science questions)
1. **Five cutoffs or six in b_ave: the paper's formula can be read both ways, and this alone moves the model.** Woessner and Wiemer (p. 689) write that b_ave "is calculated from b-values of successive cutoff magnitudes in half a magnitude range dM = 0.5", and print the sum from Mco = 1.5 to 2, divided by 5, "for a bin size of 0.1". From 1.5 to 2.0 in steps of 0.1 there are six cutoffs; the divisor is five. Item 19 takes five (Mco to Mco + 0.4); `stats-18` took six.
   - With five: Mw 5.0 complete from 1975 on the margin's table, and the table above (margin N(≥ 7) +4.9 %, forearc +11 %, backarc −14 %, Patagonia +11 %; all inside the spread).
   - With six: `stats-18`.
   - Recommendation: five, as decided: it is the divisor the paper prints, and five bins of 0.1 are half a magnitude. But since nothing else here changes a fit, I would look at the authors' own code first (ZMAP, the function behind this method), which I have not read and is not in `refs/`. If you want that, it is one file to fetch; if not, say "five" and the steps above are the model's.
2. **The margin's Mw 5.0 step from 1975 instead of 1990.** It adds 90 events of 1975–1990 to the margin's fit and lowers b by 0.015. Recommendation: accept it with question 1; the rule is "as measured, no persistence" (D-STA-02), and the old 1990 rested on a single window.

### Requests for other sessions
- **REV_SRC (`interface/build.py:coupling`, `config/interface.yaml`, `tests/test_interface.py`): the coupling rule is applied there, not in STATS.** As it is, the final run would still give 0.066: `coupling` reads `obs6_1964` (the weighted count of the class, rounded) and `since: 1964`. For item 17 it must read the column `footprint6_1960` of the Antarctic row (whole events, not rounded weights) with the years counted from 1960, and write the count from 1964 (`footprint6_1964`) beside it. Expected on the final run: 5 events, tail mean 10.513, coupling 0.138, N(≥ 6) 0.157 per year; and 2 events, 0.088. The events are in `antarctic_events.csv` of the STATS run. `INTERFACE.md` (the rule, rule 16) follows.
- **REV_HAZ (the chain):** the Mc series cost about the same as before; no new step. The Mc map of the run (`mc_nodes.csv`) is made with the new estimators too.
- **Orchestrator (DECISIONS item 19):** "p ≥ 0.1" against the paper's "ruled out if p ≤ 0.1"; and question 1.

### Learnings (proposed lines)
- When a method is changed to follow its paper, each change is run alone before the two together: here one of the two did all of it.
- A formula is copied with its limits and its divisor, and checked that the two agree, before "as the paper" is written.

### Left to do
- After Pablo's word on the steps: `STATS.md` (the two estimators as the papers give them with what stays ours; the Antarctic count and its events; rows 2 and 16; the "published, never opened" list, where these two papers are now read), `SEGMENTATION.md` if the master units move.
- Weichert (1980) and Zaliapin and Ben-Zion (2013): DECISIONS item 19 records them as matching the code (the orchestrator's reading); I have not read them.

### After Pablo's answer (13 Dec): five cutoffs, and the notes
- **Decision, Question 1.** Pablo, 13 Dec: "no sé, 5. La que tú recomiendas, en realidad, porque no tengo opinión sobre esto. Si necesitas ver código de CMap, quizá en Seismostats pueda haber una reimplementación de ZMap." So: b_ave over five cutoffs, Mco to Mco + 0.4, as item 19 and as the code now has it. With it the steps of the trial are the steps the final run will measure (Question 2: the margin's Mw 5.0 from 1975).
- **The check he pointed to.** SeismoStats (the package of the Swiss Seismological Service; `seismostats/analysis/estimate_mc.py`, function `estimate_mc_b_stability`, main branch, fetched on 13 Dec; the commit was not identified) averages five cutoffs: `mc_plus = np.arange(mc, mc + stability_range, delta_m)` with `stability_range = 0.5`, and its docstring says "in line with the 5x0.1 in the orginial paper". It compares |b_avg − b| with the standard deviation of b at Mco, as ours. It is a reimplementation, not ZMAP; ZMAP itself was not read. The package is not installed here and nothing of it is used.
- **Notes changed** (`docs/methods/STATS.md`, `docs/methods/SEGMENTATION.md`):
  - the two estimators as their papers, with what stays ours and the ambiguity of the formula (section 1, Completeness; row 2);
  - the steps of the final run and the table of the fits on them (section 1; section 5, "FINAL_03");
  - the Antarctic count by the footprint, its five events and the coupling 0.138 (section 1, the Antarctic plane rows; row 16);
  - "After the freeze": two rows, for items 17 and 19;
  - "published, never opened": Woessner and Wiemer (2005) and Clauset et al. (2009) are read now;
  - row 45 of `STATS.md` and row 2 of `SEGMENTATION.md` (an interface event outside every footprint goes to the nearest): approved in "Validation of STATS.md" (Pablo, 13 Dec: "agree with everything"). No rule of either note is "not approved" now: `STATS.md` 7 published, 42 approved; `SEGMENTATION.md` 6 approved.
  - The numbers of both notes stay those of the frozen runs; what the final run changes is written beside them as trial numbers.
- **Still for other sessions:** REV_SRC, the coupling rule in `interface/build.py:coupling` (Requests above); without it the final run gives 0.066.
- **Tests after the note edits:** none needed (no code changed since the 168 passed).

## Report FIXES_01 (REV_STATS)

14 Dec. The report is in `orchestration/FIXES.md`, under "Report FIXES_01 (REV_STATS)", as the brief asks. In short:
- **Item 30 (measured, nothing changed):** with 200 bootstrap samples and 20 seed sets the margin's Mw 5.0 step is 1964 under the model's own rule (19 of 20), 1990 with the window's Mc as the bootstrap mean of Woessner and Wiemer (20 of 20), and 1964 under any rule that needs two windows with no event in common. From 1990 to 1964 the interface moves by +9 % at N(≥ 7) and +17 % at N(≥ 8). The rule is Pablo's to choose (Question 1 there).
- **The corner branch of `stats/geodetic.py:96-97`:** read by bootstrap replicates (4 % of the margin's at coupling 0.8), so not removed; one test added.
- **`docs/methods/STATS.md`** on the final runs (`stats-23`, `if-12`, `is-09`, `haz-22`).
- Nothing in `config/`, the source runs or the chain's code changed. STATS tests: 41 passed.
- Trials: `trials/fixes/stats/`.
- **Question 1 answered (Pablo, 14 Dec): "Keep 1990 (mean)".** The window's Mc is the mean of 200 resamples, two windows in a row; the table and the fits of `stats-23` stay. The rule goes into the code at the next rebuild, after step 4; only the margin's Mw 5.0 step is measured under it.
- **14 Dec, later:** every series measured (`trials/fixes/stats/mc_table.py`; tables in `FIXES.md`, "Addition (14 Dec)"). One window, no run length: "two windows in a row" dropped.

## Report FINAL_04, step 1 (REV_STATS)

15 Dec. The report is in `orchestration/FINAL4.md`, under "Report FINAL_04, step 1 (REV_STATS)". In short:
- **Item 32:** Allen–Hayes in the moment-constrained Gaussian (σ 0.267; the margin's centre stays on the fitted corner, 9.484, since the relation fills the margin at no magnitude) and in the master units' filling magnitude (Mmax of units 2, 3, 4: 9.2 → 9.3, 8.8 → 8.7, 8.4 → 8.3). Tree's branch: characteristic event once per 592 → 603 yr, N(≥ 9) −0.6 %.
- **Item 33 in the code:** the window's Mc is the mean of 200 bootstrap samples (`completeness.step_rule: mean`). Margin table and every fit of the tree as in `stats-23`; segments 2 and 4 take Mw 5.0 from 1995 and 2000.
- Tests: 183 passed, 1 failed (REV_CR's, `min_reach`). Trials: `trials/final4/stats/`.
