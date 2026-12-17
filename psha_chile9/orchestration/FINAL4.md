# FINAL4: the final run, from scratch

Session file. Brief FINAL_04, one part per session; each session reports below under its own heading.

## Brief FINAL_04 (orchestrator, 15 Dec)

The papers are built on this run (DECISIONS item 37, the freeze rule). Read DECISIONS items 26–37 first: they are what changes against `haz-22`. Everything else stays as in `haz-22` and the runs it reads.

**What changes:**
- **Crust (items 34, 35, 36):** single faults back in the tree, 0.5 against 0.5 for the multi-fault branch (SHERIFS and the inversion as now); on the single-fault branch psi 0.6 / 0.8 / 1.0 at equal weights, the six single-fault MFD shapes, the background cut by the single-fault buffers (start from `trials/single_faults_tree/`, which has psi 0.8 only). SHERIFS with 25 seeds (805 + i, i = 0–24); the inversion with fixed seeds, keeping the annealing's best solution, and its catalogue rows starting at the first magnitude bin enough sources reach (`runs/faults/faults-01/calc/b4_u3.csv`). New rows: the inversion at the slip rates with the catalogue holding rates only to Mw 7.2 (no implied coupling; as run in `runs/faults/faults-01/`); the Magallanes–Fagnano with a Youngs–Coppersmith target; the Liquiñe–Ofqui seismogenic thickness at 12 km.
- **Interface statistics (item 32):** Allen–Hayes 2017 in place of Strasser 2010 in the moment-constrained Gaussian (σ and area magnitude, `config/stats.yaml:199`, `stats/geodetic.py:244`) and in the master units' filling magnitude (`stats.yaml:93`). Strasser stays only as the row `msr_strasser`.
- **In-slab (item 36):** a row with the in-slab rupture aspect ratio from the in-slab scaling's own length and width instead of 1.
- **Ground motion (item 28):** the row `gmm_kuehn` (Kuehn 2020 alone on the interface), if not already in.
- **Hazard (item 29):** fractiles by OpenQuake 3.26's quantile rule, at the sites and on the grid (the grid's fractiles from the model's own realizations, not from random draws).
- **Completeness (item 33):** unchanged; no 1964 row.

**Rules:** sessions never run git; Pablo commits and tags. New run ids for everything. Tests for every code change. Nothing on the servers before step 3. No change to `data/raw/`. psha_chile8 read-only.

### Step 1. Implement (each session its part), with tests
- **REV_CR:** the crustal changes above; `pytest` on the crust; a dry build with the new tree, giving the branch list and weights.
- **REV_STATS:** item 32 in the statistics; tests; the change of the moment-constrained rows' Gaussian (σ, centre, cap) and of the master units' Mmax against `stats-23`, as a short table.
- **REV_SRC:** the in-slab aspect-ratio row; tests.
- **REV_HAZ:** the tree with the single-fault branch, every new row wired into the tornado (crust three, in-slab one, `gmm_kuehn`), the quantile rule in `hazard/combine.py` and the grid's fractiles, the run ids, and the deployment: the 25 sites over rs1, rs28 and rs80; then (step 4) the grid split over rs1 and rs28 and the disaggregation on rs80 at the same time, the grid without faults after it. Give each step's estimated time in `logs/final4/chain.log` before it starts.
- When all four have reported, Pablo commits and tags (`final-2026-12g`).

### Step 2. Readiness check (a fresh session, blind)
As READY.md for FINAL_03: every item above done and tested, `pytest tests` passes, `python -m psha9.pipeline --dry` shows nothing missing, the working tree clean at the tag. Report in `orchestration/READY4.md`: READY or the list of what is not.

### Step 3. The chain from scratch to the 25 sites, then stop
From the catalogue, at the tag, no `--no-tag`, no restart in the middle unless an error stops it. Pansito plugged in, sleep off. At the stop, REV_HAZ reports:
- the tornado at PGA 475 yr with verdicts (the new rows included);
- the 25 sites at PGA 475 and 2475 yr, SA(0.2) and SA(1.0) at 475 yr;
- against `haz-22`: only changes worth a sentence. The higher crustal hazard in the south is expected and needs no discussion (Pablo, 15 Dec); tiny changes need no explanation.

Target: the tornado ready on 16 Dec.

### Step 4. Grid and disaggregation, on Pablo's word (16 Dec)
Grid on rs1 and rs28, disaggregation on rs80 at the same time, the grid without faults after the disaggregation. Then:
- `orchestration/FINAL_MODEL.md`: the tag, every run id (data, catalogue, statistics, sources, ground motion, hazard sites, grid, disaggregation), the DECISIONS items the run implements, and checksums of the final tables. Nothing it names is edited again.
- In each final run folder, `numbers.csv`: the key numbers of that run (as the audit's `runs/audit/audit-01/scripts/merge_numbers.py` collects them), so every number the papers quote can be traced to its run. The method notes are not refreshed now.

## Report FINAL_04, step 1 (REV_STATS)

15 Dec. Code, settings and tests; no run, nothing on the servers, no git.

### Done
**1. Item 32: Allen–Hayes in place of Strasser in the statistics.**
- One function, `stats/run.py:m_fill(area, msr)`: the magnitude whose median rupture has an area, from the area relation of the OpenQuake class that sizes the ruptures of the sources. It serves the master units' Mmax and the cap of the moment-constrained rows. Until now the two used two different equations of Strasser (the master units the area relation inverted, the cap the regression of Mw on area).
- Settings: `interface.master.fill` and `geodetic.mw_area.msr` are `AllenHayesInterfaceBilinear`; the Gaussian's σ is 0.267, the scatter of Mw in the bilinear area relation (allen_hayes_2017 p. 1245, Table 2, read today: log S = −5.62 + 1.22 Mw to Mw 8.63 and 2.23 + 0.31 Mw above; σ of the area 0.256, of Mw 0.267). OpenQuake's class returns 0.266 for it, the value of the paper's linear relation; the setting holds the paper's number.
- **One judgement, stated:** Allen–Hayes gives the whole margin's surface (538 743 km²) at no magnitude; its line extrapolated says Mw 11.3, and its stated range ends at 137 000 km². `m_fill` returns none where the relation fills a unit at no magnitude up to Mw 11 (the convention of the interface stage's area check), and the cap is then the fitted corner. For the margin this is what `stats-23` had (the corner, 9.484, was above Strasser's 9.29).
- Strasser is left in STATS nowhere. It stays in the interface stage as the row `msr_strasser`.

**2. The completeness rule of item 33 in the code** (not in the brief's list, which says "unchanged"; Pablo, 15 Dec, to "Which estimator sets the table: the mean of 200 samples or the old rule with 200 samples?": "Yes, mean of two samples", read as 200).
- `stats/table.py`: each window's bootstrap has 200 samples and its mean is written to `mc_series.csv`; `steps` takes the window's Mc as that mean (woessner_wiemer_2005 p. 690, read again today: the mean of the bootstrap is the estimate, results stable above 200 samples). A magnitude is complete from the end of the last window whose mean is above it; that step rule is ours.
- `config/stats.yaml`: `completeness.series.nboot: 200` and `completeness.step_rule: mean`. The rule until `stats-23` is one line away: `step_rule: percentile`, `nboot: 30`.
- Why now: item 33 states the table as set by this estimator, and the chain is rebuilt from scratch. With the old rule the margin's Mw 5.0 step depends on the seed (1990 in 3 of 5 seed sets, FIXES_01); with the same catalogue and seed it would give 1990 again, but any change of the catalogue would draw again.
- Checked on the catalogue of `stats-23` with the code as it now runs (`trials/final4/stats/mc_rule.py`): the margin's table from Mw 5.0 is the run's (5.0 from 1990, 5.1 from 1964); every unit of the tree keeps its fit (interface, in-slab, crust: differences below 0.001 %). Segment 2 goes to 5.0 from 1995 and segment 4 to 5.0 from 2000 (own fits N(≥ 7) −14.1 % and −5.6 %); these are in the supplementary comparison of the segments, not in the tree or a tornado row. The steps equal the trial of 14 Dec for all 8 series.
- If the orchestrator wants the brief to the letter, the two settings above restore the old rule; say so before the tag.

### What item 32 changes against `stats-23`
Trial `trials/final4/stats/item32.py` (trial, not used), on the catalogue and tables of `stats-23`. The Strasser rows rebuilt through the same code equal `fits_geodetic.csv` within 0.1 % (48 rows; the file's rounding).

**The margin's moment-constrained row, coupling 0.8** (the tree's branch; 0.7 and 0.9 move alike):

| | `stats-23` (Strasser) | Allen–Hayes |
|---|---|---|
| σ of the Gaussian | 0.286 | 0.267 |
| magnitude that fills the margin | 9.29 | none |
| centre of the Gaussian (the cap) | 9.484, the fitted corner | 9.484, the fitted corner |
| the Gaussian as the sources read it (centre − 2 σ to + 0.5 σ) | 8.912 to 9.627 | 8.950 to 9.618 |
| its bins, and the list's last bin | 9.0 to 9.6; 9.7 | 9.0 to 9.6; 9.7 |
| characteristic event, sources' list | 0.001690 per yr, once per 592 yr | 0.001659, once per 603 yr (−1.9 %) |
| the same in the STATS row (± 2 σ) | 0.000882, once per 1 134 yr | 0.000905, once per 1 106 yr (+2.6 %) |
| N(≥ 8), N(≥ 8.5), N(≥ 9), N(≥ 9.5), sources' list | 0.04101, 0.01446, 0.005417, 0.001252 | −0.08 %, −0.22 %, −0.58 %, +0.66 % |
| moment of the list | the budget | the budget |
| record: expected at Mw ≥ 8.5 (8.3 observed), at Mw ≥ 9 (3.3 observed) | 6.51, 2.20 | 6.52, 2.21 |

No hazard was run; a change of half a percent of the rates above Mw 9 in one branch is far below anything a site would show (my judgement, not measured).

**The segments' moment-constrained rows** (not in the tree or the tornado): the cap moves where the filling magnitude is above the fitted corner.

| segment | fills at: Strasser → Allen–Hayes | cap: `stats-23` → now | characteristic rate, sources' list |
|---|---|---|---|
| 1 | 8.81 → 9.48 | 9.450 → 9.478 | −30 % |
| 3 | 8.27 → 8.32 | 8.274 → 8.318 | −10 % |
| 4 | 8.51 → 8.55 | 8.507 → 8.546 | −11 % |
| 5 | 8.38 → 8.42 | 8.380 → 8.423 | −8 % |
| 2, 6, 7 | 8.64 → 8.82, 8.59 → 8.62, 8.57 → 8.61 | the corner, unchanged | −1.9 % (σ alone) |

Segment 1 (147 250 km²) is above the 137 000 km² where Allen–Hayes's stated range ends; its 9.48 is on the relation's own line beyond its data, as item 31 accepts for the magnitudes above 9.5.

**The master units** (the row `master_own`):

| unit | surface, km² | fills at: Strasser → Allen–Hayes | Mmax | corner | b | N(≥ 7) | N(≥ 8) | checks at Mw ≥ 7 and ≥ 8 |
|---|---|---|---|---|---|---|---|---|
| 1 | 147 250 | 9.1 → 9.5 | 9.7 (the event) | same | same | same | same | pass |
| 2 | 126 051 | 9.0 → 9.3 | 9.2 → 9.3 | 8.998 → 9.098 | 1.0054 → 1.0061 | −0.3 % | +0.4 % | pass |
| 3 | 73 154 | 8.8 → 8.6 | 8.8 → 8.7 (now the event) | 8.558 → 8.457 | 0.8729 → 0.8698 | +1.3 % | −2.9 % | pass |
| 4 | 36 088 | 8.4 → 8.3 | 8.4 → 8.3 | 8.140 → 8.039 | 0.8202 → 0.8174 | +0.6 % | −18 % | pass |
| 5 | 79 334 | 8.8 → 8.6 | 9.1 (the event) | same | same | same | same | pass |
| 6 | 76 862 | 8.8 → 8.6 | 9.2 (the event) | same | same | same | same | pass |

Allen–Hayes makes the large units fill at a higher magnitude and the small ones at a lower one than Strasser, because its area grows more slowly above Mw 8.6.

### Outputs (run ids, paths)
- No run. Code: `src/psha9/stats/run.py` (`m_fill`, `masters`), `src/psha9/stats/geodetic.py` (`construct`, `geodetic`, the module text), `src/psha9/stats/table.py` (`mc_one`, `mc_series`, `steps`, the module text). Settings: `config/stats.yaml`.
- Tests: `tests/test_geodetic.py` (two new, one changed), `tests/test_stats.py` (one extended, two adapted).
- Trials, not used: `trials/final4/stats/item32.py` (`item32.log`, `item32_rows.csv`, `item32_lists.csv`, `item32_masters.csv`), `trials/final4/stats/mc_rule.py` (`mc_rule.log`, `mc_rule_series.csv`, `mc_rule_fits.csv`).

### Tests
- New: the filling magnitude by Allen–Hayes on both branches of the relation, none for the margin's surface, and both settings on the relation; the cap on the corner where no magnitude fills the unit; the steps under the bootstrap mean and under the old rule.
- `pytest tests`: 183 passed, 1 skipped, 1 failed. The failure is `tests/test_crustal.py::test_inversion_branch_with_and_without_the_implied_coupling` (`KeyError: 'min_reach'` in `crustal/u3.py`), REV_CR's item 35 with its setting not yet in the config; not touched by this change.
- The interface tests pass with the new σ (they bound the Gaussian by 0.286, which still holds it).

### Figures to look at
None made.

### Decisions with Pablo (in his words)
- 15 Dec, to the estimator of the completeness table: "Yes, mean of two samples." (read as the mean of 200 samples, the first of the two choices asked).
- 15 Dec, later, after I said the estimator is now in the code although the brief says "unchanged": "Yes, do it like that." So item 2 of "Done" stands; the orchestrator can name the setting in DECISIONS item 33.
- Item 32, 14 Dec: "Just use Allen Hayes".

### Defaults taken
- Where Allen–Hayes fills a unit at no magnitude, the cap is the fitted corner (above).
- σ 0.267 from the paper's table, not OpenQuake's 0.266.
- The filling magnitude inverts the area relation OpenQuake uses for the ruptures (its `get_median_area`), not the class's own inverse, which switches branch at 74 000 km² while the two lines meet near 80 000 km²; the two differ by up to 0.04 for segments 6 and 7 and master units 5 and 6, and no cap or Mmax depends on it.
- The run's first 30 bootstrap samples of each window are the ones `stats-23` drew (same seeds), so its 16th percentiles change only by the 170 added samples.
- `docs/methods/STATS.md` not refreshed (the brief); it holds one paragraph of 14 Dec on the reopened completeness question, not committed until now.

### Questions for Pablo
None.

### Requests for other sessions
- **REV_SRC:** `config/interface.yaml:31` says "sigma 0.286 of STATS" in a comment; it is 0.267 now. `interface/mfd.py` reads the σ from STATS, so no code changes. The tests of `rule_h` in `tests/test_interface.py` write 0.286 as the bound; they pass, and could read the setting.
- **REV_HAZ:** the catalogue rows (`config/stats_nll.yaml`, `_band20`, `_band125`, `_hg`) read `completeness_from: stats-23`; they need the new run id. The statistics stage now takes about five minutes longer (200 samples per window).
- **FIG:** `figures/stats/geodetic_deficit.py:40` and `figures/stats/geodetic_gem.py:27` hold Strasser's 4.441, 0.846 and 0.286 as numbers; `geodetic_gem.py` is the GEM comparison and may be meant so. `fits_geodetic.csv` will have no `m_fill` for the margin.
- **Orchestrator:** item 2 above goes beyond the brief's "Completeness: unchanged"; DECISIONS item 33 could name the settings (`step_rule: mean`, 200 samples) and that segments 2 and 4 take Mw 5.0 from 1995 and 2000.

### Learnings (proposed lines)
- A scaling relation with a saturating area has no filling magnitude for a large unit; a rule that takes "the larger of" must say what happens then.
- When a note says a rule sets a table, the code that builds the table must run that rule before the next rebuild.

### Left to do
- Nothing from step 1. After the final run: `STATS.md` to the new run ids, with the rest of the notes.

### Git commands (Pablo runs them; from `/data/PyCharmProjects/psha_chile`)
```bash
git add psha_chile9/config/stats.yaml psha_chile9/src/psha9/stats/run.py psha_chile9/src/psha9/stats/geodetic.py psha_chile9/src/psha9/stats/table.py psha_chile9/tests/test_geodetic.py psha_chile9/tests/test_stats.py psha_chile9/docs/methods/STATS.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/FINAL4.md psha_chile9/orchestration/REVIEW_STATS.md
```
```bash
git commit -m "psha9 FINAL_04 step 1 (REV_STATS): Allen-Hayes in the moment-constrained Gaussian and the master units' filling magnitude (item 32); completeness by the mean of 200 bootstrap samples (item 33); tests"
```
`trials/final4/` is ignored by `psha_chile9/.gitignore` and stays on this disk. `FIXES.md` and `STATS.md` carry yesterday's completeness tables, not committed yet.

## Report FINAL_04, step 1 (REV_SRC)

15 Dec. The in-slab aspect-ratio row of DECISIONS item 36, with tests. No run built, no git, nothing on the servers, nothing under `data/raw/`.

### Done
- **The row `aspect_own`** (level "rupture aspect ratio") is in the in-slab tornado. In it each rupture takes the aspect ratio (length over width) that the in-slab scaling relation's own length and width give at its magnitude, instead of 1. The tree is unchanged; the reference stays at 1.
- **The relation** (strasser_etal_2010 p. 945, Table 2, intraslab events; read by me today): log10 L = −2.350 + 0.562 Mw and log10 W = −1.058 + 0.356 Mw, so L / W = 10^(−1.292 + 0.206 Mw): 0.69 at Mw 5.5, 1.0 at Mw 6.3, 1.41 at Mw 7, 2.27 at Mw 8, 2.50 at Mw 8.2.
  - The same paper (p. 948, read) says its fitted aspect-ratio relations are less well constrained than those for L, W and A, and finds it "preferable to use the well-constrained relations for L and W". So the row follows the paper's own advice.
  - The rupture area stays that of the relation's area line (OpenQuake's `StrasserIntraslab`); only the shape changes. L × W of the two lines is not exactly the area line: −6 % at Mw 5.5, +3 % at Mw 7, +10 % at Mw 8 (my arithmetic).
- **How it is written.** A point source carries one ratio. In the row, the list of a cell is cut into sources of five 0.1 bins (5.0–5.4, 5.5–5.9, …, 8.0–8.2), each with the ratio at the mean magnitude of its bins; every bin is then within 10 % of the relation's ratio (the length and width within 5 %). Every bin rate, hypocentre, plane and zone limit is the cell's own.
- **The reference is untouched:** written with the new code on the present runs, the reference files equal those of `is-09` byte for byte (slab and nest).
- **Tests** (`tests/test_inslab.py`, four new, nine in all): the ratio equals L / W of the paper's two lines; the row is in the tornado against the reference with its own files; cutting the list keeps every bin rate and gives no source to a part without rate; OpenQuake reads the row's sources back with the same magnitudes, rates and ratios. `pytest tests/test_inslab.py`: 9 passed. `pytest tests`: 182 passed, 1 skipped (the skip is not mine).
- **Dry write of the real row** (trial, not used; `trials/aspect_own/`, files outside `runs/`), on `stats-23` / `cat-41`:

  | file | sources | size | N(≥ 5.5) and N(≥ 7) against the reference, as OpenQuake reads them |
  |---|---|---|---|
  | slab, reference | 17 890 | 21 MB | — |
  | slab, row | 125 230 (7 per cell) | 106 MB | equal within 2 × 10⁻¹⁴ |
  | nest, reference | 215 | 0.2 MB | — |
  | nest, row | 1 075 (5 per cell) | 0.8 MB | equal within 2 × 10⁻¹⁵ |

  No hypocentre outside its zone, every weight sums to 1.
- **What the row changes in the ruptures OpenQuake builds** (`trials/aspect_own/sizes.py`, with OpenQuake's own rule: where the width, inclined by the dip, does not fit the zone of the cell, the width is cut to the zone and the length grows to keep the area). For the median zone of 34.4 km:

  | Mw | area, km² | reference: L × W, km (65° planes) | row: L × W, km (65°) | length, row against reference: 65° / 35° planes |
  |---|---|---|---|---|
  | 5.5 | 47 | 6.8 × 6.8 | 6.0 × 7.8 | −13 % / −13 % |
  | 6.5 | 363 | 19 × 19 | 21 × 17 | +11 % / +11 % |
  | 7.0 | 1 012 | 32 × 32 | 40 × 26 | +25 % / +25 % |
  | 7.5 | 2 818 | 74 × 38 | 74 × 38 | 0 / +40 % |
  | 8.0 | 7 852 | 207 × 38 | 207 × 38 | 0 / +5 % |
  | 8.2 | 11 830 | 311 × 38 | 311 × 38 | 0 / 0 |

  - The row acts between Mw 6.5 and 7.5. Over all zones and both dips the length changes by −13 to +40 %.
  - **To know, not changed:** on the steep planes the zone, not the aspect ratio, sets the shape from about Mw 7.2 in the reference and Mw 7.4 in the row. At Mw 8 the reference already builds 207 × 38 km ruptures (L / W 5.4) where the relation's own lines give 140 × 62 km (L / W 2.3). The zone is the depth model's (0.44 of the slab thickness), so a wider rupture cannot fit at a dip of 65°. It follows from D-IS-04 and OpenQuake's rule; it was not stated in `INSLAB.md`.
- **Pablo's answer to the FIXES_01 question** ("State it so", 15 Dec) is written into the FIXES_01 report (`FIXES.md`, `REVIEW_SRC.md`) and as one clause in `INSLAB.md`: the shortfall is stated as 18 % below the record and inside its 90 % interval, the fits kept.

### Outputs (run ids, paths)
- No run. Code: `src/psha9/inslab/build.py` (`aspect`, `bands`; `point` takes the ratio; `write` cuts the list in the row). Settings: `config/model.yaml` (`inslab.reference.aspect: 1.0`, `inslab.tornado.aspect: [own]`), `config/inslab.yaml` (`sources.aspect_own`, `sources.aspect_bins`; `sources.aspect` moved to the reference of `model.yaml`). Tests: `tests/test_inslab.py`.
- In the next in-slab run the row's files are `nrml/is_slab_aspect-own.xml` and `nrml/is_nest_aspect-own.xml`; `tornado.json` has 24 rows with the base (23 in `is-09`); `tree.json` lists `aspect: 1.0` among the fixed levels.
- Trial, not used: `trials/aspect_own/` (`dry.py`, `sizes.py`, `run.sh`, `tests.sh`, `dry.log`, `dry.csv`, `sizes.log`, `rupture_sizes.csv`, `tests_inslab.log`, `tests_all.log`). The NRML files of the dry write are in the session's scratch folder and are not kept.

### Figures to look at
None.

### Decisions with Pablo (in his words)
- On the FIXES_01 question (the wording of the in-slab shortfall), 15 Dec: "State it so".
- The row itself is DECISIONS item 36 (Pablo, 15 Dec: "Do all").

### Defaults taken
- The row is named `aspect_own`, its level "rupture aspect ratio", its value "length over width of the scaling relation".
- The list is cut every five bins (0.5 in Mw), the ratio taken at the mean magnitude of the bins. A finer cut makes the row's file larger (one source per bin would be 590 000 sources) for a change of at most 5 % in a length.
- OpenQuake 3.26.2 also has a magnitude-dependent ratio for point sources (`aspectRatioFunction`), but only as a straight line between two magnitudes. The relation's ratio is exponential in Mw; a line through its ends is 25 % above it at Mw 7. Not used; the cut list also reads in any OpenQuake version.
- The area stays the relation's area line; only the ratio comes from L and W.
- The nest takes the same row (its relation is the same).
- The row is defined for the reference relation only (`sources.aspect_own` holds Strasser's lines). The Allen–Hayes row keeps the ratio 1; a build that asks for "own" with a relation that has no lines stops with a message.
- The reference keeps its source ids and its text, so its files do not change; the row's sources are named `<cell id>m<k>`.
- `sources.aspect` left `config/inslab.yaml`: the ratio is now an option of `config/model.yaml`, like the scaling relation.
- "State it so" written into `INSLAB.md` as one clause, though FINAL_04 does not refresh the notes: it is Pablo's wording decision, not a number.

### Questions for Pablo
None for the run. One point to state in the paper, with my recommendation: the in-slab ruptures of Mw ≥ 7.5 on the steep planes are long and narrow because the depth zone cuts their width (207 × 38 km at Mw 8). Recommendation: leave it (it follows from the depth model you approved) and state it with the row's result; if the row moves the coast by more than a few percent, look at the zone cut before anything else.

### Requests for other sessions
- **REV_HAZ:** the new in-slab row is `aspect_own`, level "rupture aspect ratio", against `reference`, one branch, files `is_slab_aspect-own.xml` and `is_nest_aspect-own.xml`. `hazard/figs.py` (its table of reference labels, lines 52–53) needs `("inslab", "rupture aspect ratio"): "1"`. The slab file is 106 MB with 125 230 point sources (7 per cell): allow for it in the row job's time and in the push to the servers.
- **Readiness check (step 2):** the in-slab `tornado.json` must hold 24 rows with the base, `aspect_own` among them.
- **Orchestrator:** D-IS-10 does not name the aspect ratio; item 36 is now where it is decided as a row.

### Learnings (proposed lines)
- Before writing "OpenQuake cannot", read the installed version's code: 3.26.2 has `aspectRatioFunction` for point sources (two-point straight line only).
- OpenQuake's `get_rupdims` returns the length, the horizontal projection of the width and the height, not the width.
- A point-source rupture wider than its zone is cut to the zone and lengthened: with a thin zone the aspect ratio of the large ruptures is set by the zone, not by `ruptAspectRatio`.

### Left to do
- Nothing in step 1. The row's size in the hazard comes with step 3 (REV_HAZ's tornado).
- At the next refresh of the notes: the row, and the zone cut of the large ruptures, in `INSLAB.md`.

### Git commands for Pablo (from `/data/PyCharmProjects/psha_chile`)
```
git add psha_chile9/src/psha9/inslab/build.py psha_chile9/tests/test_inslab.py psha_chile9/config/inslab.yaml psha_chile9/config/model.yaml psha_chile9/docs/methods/INSLAB.md psha_chile9/orchestration/FINAL4.md psha_chile9/orchestration/FIXES.md psha_chile9/orchestration/REVIEW_SRC.md
git commit -m "psha9 FINAL_04 step 1 (REV_SRC): in-slab tornado row aspect_own, the rupture aspect ratio from Strasser's own length and width (DECISIONS item 36); tests"
```
`config/model.yaml` and the three orchestration files also hold other sessions' changes of today, so this commit carries them; the brief plans one commit and the tag `final-2026-12g` when all four have reported. `trials/aspect_own/` is ignored by `psha_chile9/.gitignore`; to keep its scripts and tables: `git add -f psha_chile9/trials/aspect_own/dry.py psha_chile9/trials/aspect_own/sizes.py psha_chile9/trials/aspect_own/run.sh psha_chile9/trials/aspect_own/tests.sh psha_chile9/trials/aspect_own/dry.csv psha_chile9/trials/aspect_own/rupture_sizes.csv`.

## Report FINAL_04, step 1 (REV_HAZ, 15 Dec, 22:15)

Nothing was started: no job, nothing on the servers, no run written. REV_SRC had reported when this was written; REV_CR and REV_STATS were still working (their lines are in `config/model.yaml`, `crustal.yaml`, `stats.yaml`).

### Done

1. **The tree with the single-fault branch.** The hazard reads the crustal tree from the crustal run's `tree.json`, so the branch enters with REV_CR's build. On the hazard side (`hazard/jobs.py`, `parts`): the single-fault paths have no sections file and become a job of their own, `tree_cr_single` (on the grid one per chunk; in the disaggregation one more part). A job now also holds one background file only: paths of one sections file with different backgrounds are split (REV_CR's `min_reach` can give the inversion a background from Mw 6.2 under Wells–Coppersmith and from 6.1 under the two other laws). That is the failure of `haz-03` (two backgrounds in one job, the inversion lost most of its background), which the split by sections file avoided only because the two methods had different sections files.
2. **Every new row in the tornado.** The sites run takes every row of the three `tornado.json` (`rows: all`), so the three crustal rows and the in-slab row enter with their builds, each with the row it is measured against. Added here: their labels in the tornado figure (`hazard/figs.py`), by level name as `crustal/build.py` and `inslab/build.py` write them today: thickness 12 km (against 15 km), the inversion at the slip rates with the catalogue rows up to Mw 7.2 (against the inversion tied to the catalogue), the Magallanes–Fagnano with a Youngs–Coppersmith target (against the truncated GR), the in-slab aspect ratio from the scaling's own length and width (against 1). The labels of the multi-fault rows go by level now: their ids carry the rupture set's key, which changed (`_x22` to `_x23`) and left those rows without a label in `haz-22`.
3. **`gmm_kuehn`.** In: the set `kuehn` in `config/model.yaml` (Kuehn et al. 2020, South America, alone on the interface) and `gmm_rows: [csn_nga, fit, kuehn]` in `config/hazard.yaml`. One job more at the 25 sites (`row_if_gmm_kuehn`, the interface reference path), no branch, no change of the tree or the mean.
4. **The quantile rule.** At the sites it is in since FIXES_01 (`combine.exact`, `post.wquant`; `haz-26`). On the grid (`hazard/grid.py`): the fractiles are now those of the model's own realizations, every combination of one realization per family, by the same function as at the sites; no draw is left in the grid code, and the noise table (`grid_noise.csv`) and its settings (`draws`, `noise`) are gone. Combinations per site in the final run: 8 640 (the model's set), 5 400 and 21 600 (the two CSN readings).
5. **The run ids**: one script, `logs/final4/set_ids.py` (below). Not applied yet, on purpose (see "Requests").
6. **The deployment**: `config/hazard_grid.yaml` rs28 and rs1 (three shares to two), `config/hazard_disagg.yaml` rs80 alone, `config/hazard_nofaults.yaml` rs80; the 25 sites over rs1, rs28, rs80 as before. The chain (`pipeline.py`) sends the grid, then the disaggregation, waits for the grid and writes its tables, waits for the disaggregation and writes its tables and figures, then sends the grid without faults to rs80 and waits for it. Step 4 starts with `--from haz_grid_start`.
7. **Estimated time per step**: `config/pipeline.yaml` (new) holds the log folder (`logs/final4`) and the minutes per step; the chain prints "starts, about N min" before each step and "done in N min" after it. `logs/final4/start.sh` (step 3) and `start4.sh` (step 4) send those lines to `logs/final4/chain.log`.

### Outputs (run ids, paths)

**Run ids**, the next free id of every stage on disk today (`python logs/final4/set_ids.py`, without `--write`, prints this table and the 83 lines of 18 config files it would change; comments are left):

| step | config | old | new |
|---|---|---|---|
| data | `data.yaml` | data-12 | data-13 |
| catalogue, classified | `catalog.yaml` | cat-40, cat-41 | cat-46, cat-47 |
| NonLinLoc twin | `catalog_nll.yaml` | cat-42, cat-43 | cat-48, cat-49 |
| band ± 20 km, ± 12.5 km | `catalog_band20.yaml`, `catalog_band125.yaml` | cat-44, cat-45 | cat-50, cat-51 |
| statistics and its four twins | `stats*.yaml` | stats-23 to stats-27 | stats-28 to stats-32 |
| interface | `interface.yaml` | if-12 | if-13 |
| in-slab | `inslab.yaml` | is-09 | is-10 |
| crustal | `crustal.yaml` | cr-26 | cr-28 (`cr-27` is the tables-only run of 14 Dec) |
| ground motion | `gmm.yaml` | gmm-07 | gmm-08 |
| 25 sites | `hazard.yaml` | haz-22 | haz-27 |
| grid | `hazard_grid.yaml` | haz-23 | haz-28 |
| disaggregation | `hazard_disagg.yaml` | haz-25 (never run) | haz-29 |
| grid without faults | `hazard_nofaults.yaml` | haz-24 | haz-30 |

The script counts from the highest id on disk when it runs, so a run another session builds before then (a dry build in `cr-28`) moves the table by itself. Tried on a copy of `src` and `config` (`trials/final4_haz/ids_on_a_copy.sh`; trial, not used): 83 lines written, then `--dry`: no id taken, no run "NOT MADE BY THE CHAIN", no input missing.

**Deployment and times** (estimates from the job times of `haz-11`, `haz-22`, `haz-23`, `haz-24`; not measured on the new model):

| step | machines | jobs | estimate |
|---|---|---|---|
| chain to the ground-motion step | pansito | | about 2.5 h, of which the crust 90 min (my placeholder: REV_CR's number goes into `config/pipeline.yaml`) |
| 25 sites, tornado | rs1, rs28, rs80 | 99 or 100 (94 on today's sources, + the single-fault part, 3 crustal rows, 1 in-slab row) | about 3.5 h (`haz-22`: 93 jobs, 2.6 h, 4.8 machine-hours; a fourth period adds a third per job) |
| grid | rs28 (3 shares), rs1 (2) | 60 (12 chunks × interface, in-slab, three crustal parts) | about 20 machine-hours, 10 to 12 h; tables by enumeration about 50 min |
| disaggregation | rs80 | about 720 (585 before; one more crustal part) | about 14 h (0.9 to 1.7 min a job on rs80 in `haz-11`) |
| grid without faults | rs80, after the disaggregation | 1 | about 1.5 h |

Step 4 as a whole: about 16 h if the machines are free (the queue waits while other users hold more than 8 cores). The disaggregation on rs80 alone is the long leg. If the inversion splits into two jobs (item 1), add 12 grid jobs and about 150 disaggregation jobs.

Files changed: `src/psha9/hazard/jobs.py`, `grid.py`, `combine.py` (docstring), `figs.py`; `src/psha9/pipeline.py`; `config/hazard.yaml`, `hazard_grid.yaml`, `hazard_disagg.yaml`, `hazard_nofaults.yaml`, `model.yaml` (the set `kuehn`; the file also holds REV_CR's and REV_SRC's lines), `config/pipeline.yaml` (new); `tests/test_hazard.py`, `tests/test_pipeline.py`; `docs/methods/GROUND_MOTION.md` (three sentences on the Kuehn row). Outside git: `logs/final4/set_ids.py`, `start.sh`, `start4.sh`; `trials/final4_haz/` (trial, not used: the timing of the enumeration, the id pass on a copy).

**Tests**: `tests/test_hazard.py`, `test_pipeline.py`, `test_gsims.py`, `test_disagg.py`: 48 passed, 1 skipped (the disaggregation run that does not exist). New or changed: the single faults and a second background as jobs of their own (on made-up paths; no run holds such a tree yet); the grid's quantiles equal the enumeration and OpenQuake's `quantile_curve`, with the drawing function disabled; the Kuehn row (one model at weight 1, against the reference, the model's set unchanged); every model of the union and of the ground-motion rows has the four periods; the labels of the new rows; the order of step 4 and its machines; each step prints its estimate before it starts. The whole suite was not run: three sessions were editing.

### Figures to look at

None: nothing ran.

### Decisions with Pablo (in his words)

- The row `gmm_kuehn` (15 Dec, about 22:05), asked because the brief wants it and Pablo had said "No, kuhn no ira" the night before: **"Sí, como fila"**. It reverses the note in FIXES.md (15 Dec, 00:35); DECISIONS item 28 stands as written ("Row only").

### Defaults taken

- The single-fault tree job is named `tree_cr_single`; a job is split by background file too.
- Logs of the chain in `logs/final4/` (set in `config/pipeline.yaml`, no longer in the code).
- Step 4 starts with `--from haz_grid_start` (was `--from haz_nofaults_start`).
- The grid shares stay rs28 three, rs1 two (their speed on the grid's crustal jobs in `haz-19`).
- The chain waits for the grid before the disaggregation, since the grid is expected first; if the disaggregation ends first, rs80 idles until the grid's tables are written.
- `compare` stays off in `config/hazard.yaml`: the comparison with `haz-22` at step 3 is a report script, with the fractiles against `haz-26` (the same jobs under the new quantile rule).
- Kuehn 2020 with the South America adjustment (`region: SAM`), as in the ranking (`config/gmm.yaml`, K20_SAM) and the trial of 14 Dec.
- `docs/methods/GROUND_MOTION.md`: only the three sentences that said the Kuehn row was taken back. HAZARD.md still describes the drawn grid fractiles and the old order of step 4 (the notes are not refreshed now).

### Questions for Pablo

None.

### Requests for other sessions

- **Orchestrator, the order of commit, check and ids.** With the new ids in the configs, the tests that read the run their config names fail until the chain has built those runs: on the copy, 12 of the tests of `tests/test_hazard.py` (no `tree.json` in `if-13`, `is-10`, `cr-28`), and the other stages' likewise. As in FINAL_03, the readiness check's `pytest tests` has to run on the present ids. Proposed: the four reports; commit; READY4 on that commit (pytest, `--dry` with "EXISTS" lines, as READY.md); then the id pass, a second commit, the tag `final-2026-12g`, `--dry` clean; start.
- **REV_CR.** (1) Your time for the crustal step with 25 SHERIFS runs goes into `config/pipeline.yaml` (`minutes.crustal`, 90 now). (2) The single-fault paths of the tree must all read one background file, and the row `segmented` the files of the tree's paths at psi 0.8 (it is how the figure marks it as a branch, and how I check the single-fault job at step 3). (3) If the inversion's paths read two backgrounds, the hazard runs it as two jobs; nothing to do on your side.
- **REV_SRC.** Done as asked: `("inslab", "rupture aspect ratio"): "1"` and the label of `aspect_own` are in `hazard/figs.py`. The row's 125 230 sources (seven times the reference's) are inside the estimate of the 25 sites: an in-slab row took 1 to 2 min in `haz-22`, so about 10 min for this one (not measured); the 106 MB file is copied once.
- **Orchestrator.** `logs/final/` held the step logs of the earlier chains; the new chain writes to `logs/final4/`.

### Learnings (proposed lines)

- Hazard: one OpenQuake job holds one background file; `jobs.parts` splits by sections file and by background.
- Hazard: figure labels of rows whose id changes with the run go by level, not by id.
- Orchestration: the id pass comes after the readiness check's tests and before the tag.

### Left to do

- The id pass (`python logs/final4/set_ids.py --write`, then `python -m psha9.pipeline --dry`), after the readiness check's tests, before the tag.
- When REV_CR has reported: read its `tornado.json` form against items 1 and 2 above (level names, the files of `segmented`), and take its crustal time.
- Step 3, at the stop: the tornado with verdicts, the 25 sites, the changes against `haz-22` worth a sentence; and one check of my own, the single-fault job at psi 0.8 against the row `segmented`.
- Not tested and not testable before the run: the queue lock on the servers, a job with four periods, a single-fault tree job in OpenQuake.

Git commands (Pablo). Now, mine alone; `config/model.yaml` and this file are shared and go with the last commit:

```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/src/psha9/hazard/jobs.py psha_chile9/src/psha9/hazard/grid.py psha_chile9/src/psha9/hazard/combine.py psha_chile9/src/psha9/hazard/figs.py psha_chile9/src/psha9/pipeline.py psha_chile9/config/hazard.yaml psha_chile9/config/hazard_grid.yaml psha_chile9/config/hazard_disagg.yaml psha_chile9/config/hazard_nofaults.yaml psha_chile9/config/pipeline.yaml psha_chile9/tests/test_hazard.py psha_chile9/tests/test_pipeline.py psha_chile9/docs/methods/GROUND_MOTION.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04 (REV_HAZ): single-fault tree part as its own job, one background per job; grid fractiles by enumeration (item 29); row gmm_kuehn (item 28); step 4 on rs1+rs28 / rs80, estimates per step; labels of the new rows"
```

When the four have reported and the readiness check's tests have passed, the ids, everything left, and the tag:

```
cd /data/PyCharmProjects/psha_chile/psha_chile9 && PYTHONPATH=src /data/miniforge3/envs/psha9/bin/python logs/final4/set_ids.py --write
git -C /data/PyCharmProjects/psha_chile add -u psha_chile9
git -C /data/PyCharmProjects/psha_chile add psha_chile9/orchestration/FINAL4.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04: the final run from scratch (DECISIONS items 26-37), configs on the final run ids"
git -C /data/PyCharmProjects/psha_chile tag final-2026-12g
cd /data/PyCharmProjects/psha_chile/psha_chile9 && PYTHONPATH=src /data/miniforge3/envs/psha9/bin/python -m psha9.pipeline --dry | head -3
```

`git add -u` takes every tracked file that changed under `psha_chile9`, the other sessions' notes included: a start is refused while any tracked file is changed. `orchestration/READY4.md` is added the same way as `FINAL4.md` once it exists. The untracked `orchestration/AUDIT_FINAL.md`, `FAULTS_RESEARCH.md` and `WATER.md` are not mine and do not stop a start. The last line must print `git describe --tags: final-2026-12g` with no "a real start is refused".

## Report FINAL_04, step 1 (REV_CR, 15 Dec, 23:10)

State: **done**. Items 34, 35 and 36 are in the code and the settings of the crust, each with a test; `pytest tests/test_crustal.py`: 42 pass, 1 skipped (the test of the tree on a built run, which runs once the new run exists). A dry build ran end to end: 30 tree paths, 35 tornado rows, every OpenQuake file parsed. No git, nothing on the servers, no run written.

### Done

**1. Single faults in the tree (item 34).** `config/model.yaml` (`tree.system: [mf, seg]`, new set `psi_seg`), `crustal/build.py` (new function `tree`).

| part | weight | paths | weight of a path | background file |
|---|---|---|---|---|
| multi-fault, SHERIFS: ψ 0.6 / 0.8 / 1.0 × three scaling laws | 0.25 | 9 | 1/36 | `cr_bg_full_nn_taper_mfA.xml` |
| multi-fault, inversion: three scaling laws (files at ψ 0.8) | 0.25 | 3 | 1/12 | `…_mfA_u3_m61.xml` (Leonard, Hanks–Bakun), `…_mfA_u3_m62.xml` (Wells–Coppersmith) |
| single faults: ψ 0.6 / 0.8 / 1.0 × six MFD shapes | 0.50 | 18 | 1/36 | `cr_bg_full_nn_taper_segA_fpad00.xml` |

- **Branch sets** (equal weights inside each): `system` mf / seg; `method` sherifs / u3 (under mf); `psi` (under sherifs); `scaling` (under mf); `psi_seg` 0.6 / 0.8 / 1.0 (under seg); `fshape` al1, al2, al3, yc, tap, u2 (under seg).
- **Path ids:** `mf_full_A_sherifs_j15c_psi{060,080,100}_t15_{Le2010,WC1994,HB08}`; `mf_full_A_u3_j15c_psi080_t15_{Le2010,WC1994,HB08}`; `seg_full_A_psi{060,080,100}_tcls_{al1,al2,al3,yc,tap,u2}_fpad00`. The 30 rows with weights and files: `trials/final4/cr/tree_paths.csv`.
- The 18 single-fault files are byte-identical to those of `cr-26`. The row `segmented` is the six paths of the tree at ψ 0.8, same files (checked on the dry build, and by a test on the run).
- The tornado's reference path is unchanged: the SHERIFS reference.

**2. Fixes (item 35).**
- **SHERIFS with 25 seeds** (805 to 829): `config/crustal.yaml` `sherifs.runs: 25`. The runs still to make go eight at a time (`sherifs.workers`), each in its own folders; a test shows runs made one at a time are the same as those made together. Against `cr-26` (5 seeds): N(≥ 6) of the Liquiñe–Ofqui traces −0.4 to +1.0 % on the nine tree branches, +2.6 % on the 10 km jump row, −1.0 % on the 20 km jump row; Fagnano −0.6 to +1.2 %. Spread among the runs 1.3–2.0 % (6.3 % on the 10 km jump row).
- **The inversion returns the best state of each annealing run** (`u3._sa`). Under Leonard and Hanks–Bakun the result is the same as `cr-26`'s to four digits, as the research found.
- **The inversion's seeds were already fixed** (seed 0 + run number); a test now shows two solves are identical.
- **The catalogue rows start at the first bin at least 30 sources reach** (`u3.min_reach`; `u3.first_bin`). Sources per bin: Wells–Coppersmith 6 at Mw 6.1 and 528 at 6.2; Leonard 84 and Hanks–Bakun 192 at 6.1. So Wells–Coppersmith starts at 6.2 and the two others stay at 6.1; any number from 7 to 84 gives the same. Effect on the three Wells–Coppersmith branches: the region's faults give 0.60 of the fit at Mw ≥ 6 (0.76 in `cr-26`) and 1.00 at Mw ≥ 7; the 6.0 and 6.1 bins go to the seismicity model (a new background file, `…_u3_m62`).

**3. Three rows (item 36).**

| row id | against | what it is | result in the dry build |
|---|---|---|---|
| `LOFS_z12_psi0.8_Le2010_j15c_x23` | reference | the linked systems at 12 km (15 km in the tree) | traces N(≥ 6) 0.081 per year (0.093), region's faults 1.60 times the fit (1.85); **top Mw 7.6: it cannot make the Mw 7.7 of 1960** (P = 0); Fagnano 0.050 (0.056) |
| `u3_free_m72` | `method_u3` | the inversion at ψ 0.8 times the slip rates, no implied coupling, the catalogue rows only up to Mw 7.2, free above it to 7.7 | region's faults 0.94 of the fit at Mw ≥ 6, 3.1 times it at Mw ≥ 7; 0.62 of the database slip rate spent (0.26 in the tree's inversion); P(Mw ≥ 7.7 since 1830) 0.015 |
| `fagnano_yc` | reference | the Magallanes–Fagnano by SHERIFS with its Youngs–Coppersmith target | Fagnano N(≥ 6) 0.007 per year (0.056 with the line), N(≥ 7.5) 0.0017 (0.0010), 0.22 of its slip unspent (0.06) |

Level names as written to `tornado.json`: "multi-fault thickness (km)", "inversion at the slip rates, catalogue rows up to Mw", "target shape of the Magallanes–Fagnano (SHERIFS)".

**4. Dry build** (`trials/final4/cr/build`, trial, not used; inputs of `cr-26`: `stats-23`, `cat-41`; SHERIFS runs 1–5 of `cr-26` reused, 6–25 and every inversion made). 144 source files (137 in `cr-26`): 96 byte-identical to `cr-26` (66 single-fault, 26 backgrounds, 3 sections), 28 multi-fault files changed (the seeds; the Wells–Coppersmith inversion), 12 single-fault files of the two rows "at a coupling" (the coupling they copy moved in its third digit), 7 new. Parse check: 138 files, 615 895 sources, none missing, rates within 6.2 × 10⁻⁵.

### Outputs (run ids, paths)
- Code: `src/psha9/crustal/build.py`, `multifault.py`, `u3.py`; `tests/test_crustal.py` (six new tests, two extended).
- Settings: `config/crustal.yaml` (`sherifs.runs`, `sherifs.workers`, `u3.min_reach`, `thickness_rows`); `config/model.yaml` (crustal tree and tornado; already in commit `705bad2` with REV_HAZ's lines).
- Trial, not used (`trials/final4/cr/`, not in git): `dry.py`, `dry.log`, `build/` (2.2 GB, can be deleted), `summary.py`, `summary.txt`, `tree_paths.csv`, `reach.txt`, `check.log`, `tests.log`.
- No run id taken: the next crustal run is `cr-28`, set by REV_HAZ's script.

### Figures to look at
None made.

### Decisions with Pablo (in his words)
None in this step; items 34–36 are his of 15 Dec.

### Defaults taken
- **`min_reach` 30** ("some tens" in FAULTS_RESEARCH.md); the result does not depend on it between 7 and 84.
- **The 12 km row moves both linked systems**, the Fagnano too, as the 20 km row always did (one level, "multi-fault thickness"). Only the Liquiñe–Ofqui at 12 km is a small change if wanted.
- **On the single-fault branch the Liquiñe–Ofqui region is cut whole at Mw 6**, as in the row `segmented` of `haz-22` and the preparation of 14 Dec; elsewhere the 10 km buffers. The background does not depend on ψ or shape, so the 18 paths share one file.
- The Youngs–Coppersmith target is SHERIFS's own `YC` with the b of the class, as the research ran it; nothing else in the run changes.
- The best state is kept by a short record of the moves made since it, so the 10⁸ steps cost the same.
- The crustal row at a coupling "as the inversion" follows the Leonard branch, as before.
- The stale comment of `model.yaml` (single-fault thickness 20 km) is corrected.
- **A slip of mine in the trial script:** `dry.py` had no main guard, so the parse check's worker processes ran the script again (16 copies of the catalogue rows). I stopped my own processes; the build itself had finished before. The pipeline is not affected (its steps are modules with a guard). The parse check was then run by the guarded script.

### Questions for Pablo
None. Two facts to read before the tornado: the 12 km row has no Mw 7.7 (its top is 7.6), and the Wells–Coppersmith inversion now leaves Mw 6.0–6.1 to the seismicity model.

### Requests for other sessions
- **REV_HAZ.** (1) Time of the crustal step: the dry build took 32 min with a fifth of the SHERIFS runs reused (about 35 from scratch), the tests 8, the parse check 3; the figures and the one-site job were not timed. About 60 min; your 90 is safe. (2) Done: the 18 single-fault paths read one background file and `segmented` is the tree's six paths at ψ 0.8. (3) The inversion's three paths read two backgrounds: Leonard and Hanks–Bakun `…_u3_m61`, Wells–Coppersmith `…_u3_m62`. (4) The 12 km row has its own sections file (`cr_sections_A_t12.xml`) and background file, as the 20 km row.
- **Orchestrator.** Item 36 says "the Liquiñe–Ofqui seismogenic thickness at 12 km"; as built the row moves the Fagnano too (default above).

### Learnings (proposed lines)
- A trial script that calls pipeline code needs `if __name__ == "__main__":`: OpenQuake's parse starts worker processes that import the script again.
- A target row that a handful of sources must fill alone is missed; count the sources per bin before trusting the first bin.

### Left to do
- Nothing in step 1. The method notes are not refreshed now (the brief); `CRUSTAL.md` and `SHERIFS_setup.md` are on `cr-26` and will need items 34–36 after the run.

### Git commands
```
git add psha_chile9/config/crustal.yaml psha_chile9/src/psha9/crustal/build.py psha_chile9/src/psha9/crustal/multifault.py psha_chile9/src/psha9/crustal/u3.py psha_chile9/tests/test_crustal.py psha_chile9/docs/methods/CRUSTAL.md psha_chile9/docs/methods/SHERIFS_setup.md psha_chile9/orchestration/FINAL4.md psha_chile9/orchestration/REVIEW_CR.md
git commit -m "psha9 FINAL_04 step 1 (REV_CR): single faults in the crustal tree at 0.5 (item 34); SHERIFS 25 seeds, inversion best state and first bin (item 35); rows 12 km, inversion to Mw 7.2, Fagnano YC (item 36); FIXES_01 double count and notes"
```
The commit also takes what FIXES_01 left uncommitted on my side: the double-count fix in `build.py` with its test, and the two notes.

## Report FINAL_04, step 1 (REV_HAZ), addition after REV_CR's and REV_STATS's reports (15 Dec, 23:35)

Nothing started. This closes the two points my report left open and replaces its job counts and times.

### Done
- **The hazard side on REV_CR's dry build** (`trials/final4_haz/on_cr_dry.py`, trial, not used; it reads `trials/final4/cr/build`, no config changed):
  - The crustal tree is **four jobs**, each with one background file: `tree_cr_A_t15` (SHERIFS, 9 paths, share 0.25), `tree_cr_A_t15_u3_m61` (the inversion under Leonard and Hanks–Bakun, 2 paths, 0.1667), `tree_cr_A_t15_u3_m62` (the inversion under Wells–Coppersmith, 1 path, 0.0833), `tree_cr_single` (the single faults, 18 paths, 0.50). The two inversion jobs are the split by background of my report, item 1: without it the three paths would have run in one job with two backgrounds.
  - The row `segmented` reads the files of six tree paths, so the figure marks it as a branch. The three new rows carry the level names the labels expect (12 km against 15 km; Mw 7.2 against "tied to the catalogue"; Youngs–Coppersmith against "truncated GR"). No row of `cr-26` is missing.
- **Changed after that:** the split jobs are named by the last word of their background (`_m61`, `_m62`; they were `_1`, `_2`); the test of the number of crustal jobs counts the backgrounds of the tree (it expected three); the times in `config/pipeline.yaml`.
- **REV_STATS's request** (`completeness_from: stats-23` in the four overlays): the id script changes those lines (they are among its 83).

### Outputs
Jobs and times, replacing the table of my report (estimates, not measured on the new model):

| step | machines | jobs | estimate |
|---|---|---|---|
| chain to the ground-motion step | pansito | | about 2.5 h (statistics 12 min a run, five runs, REV_STATS; crust 60 min, REV_CR) |
| 25 sites, tornado | rs1, rs28, rs80 | 100 (6 tree jobs, 93 rows, the Mw 9.5 job) | about 3.5 h |
| grid | rs28 (3 shares), rs1 (2) | 72 (12 chunks × interface, in-slab, four crustal parts) | about 22 machine-hours, 11 to 13 h; tables about 50 min |
| disaggregation | rs80 | about 860 | about 16 h |
| grid without faults | rs80, after the disaggregation | 1 | about 1.5 h |

Step 4 as a whole: about 18 h with free machines. Splitting the disaggregation over the three machines again would not shorten it: rs1 and rs28 are busy with the grid for 11 to 13 h, and their disaggregation jobs take three to four times rs80's.

Run ids: unchanged (`cr-28`; REV_CR's dry build is in `trials/`).

Tests: `tests/test_hazard.py`, `test_pipeline.py`, `test_gsims.py`, `test_disagg.py`: 48 passed, 1 skipped.

### Left to do
- The readiness check on the present ids; then the id pass, the commit and the tag `final-2026-12g` (commands in my report above).
- Step 3 at the stop, as in my report.

Git commands (Pablo):

```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/src/psha9/hazard/jobs.py psha_chile9/tests/test_hazard.py psha_chile9/config/pipeline.yaml psha_chile9/orchestration/FINAL4.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04 (REV_HAZ): the inversion's two backgrounds as two jobs named by background, times per step after REV_CR and REV_STATS; report"
```

## Report FINAL_04 (REV_HAZ): the run ids applied (15 Dec, 23:06)

On Pablo's "go" (15 Dec, 23:00). `orchestration/READY4.md` did not exist, so the part of the readiness check that the new ids break was run first.

### Done
- **`pytest tests` on the old ids**, at commit `116b702`: **193 passed, 2 skipped** in 171 s (`logs/final4/pytest_before_ids.log`). From here on the tests that read the run their config names fail until the chain has built those runs (12 of `tests/test_hazard.py` on the copy, and the other stages' likewise); `tests/test_pipeline.py` passes on the new ids (7 passed).
- **The id pass**: `python logs/final4/set_ids.py --write`, 83 lines in 18 config files, settings only (`logs/final4/set_ids.log`). The ids are those of the table in my report: `data-13`; `cat-46` / `cat-47`, `cat-48` / `cat-49` (NonLinLoc), `cat-50` (± 20 km), `cat-51` (± 12.5 km); `stats-28` to `stats-32`; `if-13`; `is-10`; `cr-28`; `gmm-08`; `haz-27` (25 sites), `haz-28` (grid), `haz-29` (disaggregation), `haz-30` (grid without faults).
- **`python -m psha9.pipeline --dry`** on the new ids (`logs/final4/dry_after_ids.txt`): no id taken, no run "NOT MADE BY THE CHAIN", no input missing.

### Requests for other sessions
- **Readiness check (step 2):** `pytest tests` cannot pass on the new ids; its result on the old ones is the log above. `--dry` is clean now.
- **Orchestrator:** a start is refused while any tracked file of the repository is changed, not only under `psha_chile9`: today that is `DECISIONS.md`, `SEGMENTATION.md`, `INTERFACE_SEGMENTATION.md` and nine files of `presentations/261215_bravo/` (none mine).

### Left to do
- Pablo: the commit and the tag `final-2026-12g`; then `--dry` must show no "a real start is refused".
- The time in the heading of my addition above was written without looking at the clock: it was about 22:50, not 23:35.

Git commands (Pablo):

```
git -C /data/PyCharmProjects/psha_chile add -u
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04: configs on the final run ids (data-13, cat-46 to 51, stats-28 to 32, if-13, is-10, cr-28, gmm-08, haz-27 to 30); DECISIONS and notes"
git -C /data/PyCharmProjects/psha_chile tag final-2026-12g
```

`git add -u` takes every tracked file that changed in the repository, the nine presentation files included: the start check reads the whole repository, so they have to be committed (or stashed) before the start.

## Report FINAL_04, step 3 (REV_HAZ): the chain at the stop (16 Dec, 02:45)

The chain ran from the catalogue to the 25 sites at the tag `final-2026-12g` and stopped there. The grid and the disaggregation are not started.

### Done
- **Start** (15 Dec, 23:12; Pablo: "Yes, start it"): `logs/final4/start.sh`, detached, commit `4b5e552`, no `--no-tag`. Before it: `--dry` at the tag with no refusal, no id taken, nothing missing; no OpenQuake job executing here or on the servers; rs1 free, rs28 with Pablo's own jobs on about 12 of 192 cores, rs80 idle. `orchestration/READY4.md` did not exist; the test part of the readiness check is `logs/final4/pytest_before_ids.log` (193 passed, 2 skipped, on the old ids).
- **One stop, at the ground-motion step** (00:50). `gmm-08` was written whole (the same files as `gmm-07`; its table of sets equals `gmm-07`'s). The step's last line is the check that the rule's sets are the model's; the rule keeps Kuehn 2020 on the interface too and the model keeps three (DECISIONS item 28), so the step ends with an error, as `gmm-07` did on 13 Dec. I should have said so before the start. Nothing in the hazard reads that run. Started again from the 25 sites at 00:51 (`logs/final4/start2.sh`, same tag, clean tree). `gmm-08`'s `run.yaml` has no `tag` line for that reason (`gmm-07` neither).
- **Times** (`logs/final4/chain.log`): catalogue and its three variants 5 min; statistics 7 to 10.5 min a run; interface 1.5; in-slab 11; crust 40 (its tests: 43 passed on `cr-28`); the 25 sites 97 min (estimate 210): 100 jobs, all in, 2.95 machine-hours (rs1 1.41, rs28 0.87, rs80 0.66), no job over 5 min. The last job was in at 02:25, before the VPN's nightly drop.
- **The tree jobs against the rows that read the same files** (the check that found the lost background in `haz-03`): the single-fault job at ψ 0.8 against the row of single faults, the SHERIFS job's reference path against the reference row, the inversion job (Leonard) against the inversion row. Mean curves equal within 2 × 10⁻⁵ in all three.

### Outputs (run ids, paths)
`data-13`; `cat-46` / `cat-47`, `cat-48` / `cat-49`, `cat-50`, `cat-51`; `stats-28` to `stats-32`; `if-13`; `is-10`; `cr-28`; `gmm-08`; **`haz-27`** (`runs/hazard/haz-27/tables/`: `hazard.csv`, `hazard_models.csv`, `shares.csv`, `tornado.csv`, `verdicts.csv`, `spread.csv`, `single.csv`, `csn.csv`, `mmax.csv`). Numbers below: `logs/final4/report3.py`, `report3.log`.

### The 25 sites (mean of the model, g, Vs30 800)

| site | PGA 475 | PGA 2475 | SA(0.2) 475 | SA(0.3) 475 | SA(1.0) 475 | PGA 475 against `haz-22` |
|---|---|---|---|---|---|---|
| Arica | 0.677 | 1.265 | 1.595 | 1.169 | 0.306 | 0.0 % |
| Iquique | 0.943 | 1.754 | 2.274 | 1.691 | 0.436 | 0.0 % |
| Calama | 0.939 | 1.666 | 2.163 | 1.489 | 0.347 | 0.0 % |
| Mejillones | 1.178 | 2.286 | 2.901 | 2.158 | 0.535 | 0.0 % |
| Antofagasta | 1.041 | 2.053 | 2.564 | 1.933 | 0.479 | 0.0 % |
| Chañaral | 1.028 | 2.048 | 2.524 | 1.899 | 0.466 | 0.0 % |
| Copiapó | 0.731 | 1.459 | 1.759 | 1.345 | 0.360 | 0.0 % |
| Huasco coast | 1.480 | 2.823 | 3.646 | 2.627 | 0.592 | 0.0 % |
| La Serena | 1.235 | 2.334 | 2.911 | 2.072 | 0.476 | 0.0 % |
| Ovalle | 0.962 | 1.854 | 2.294 | 1.682 | 0.416 | 0.0 % |
| Fray Jorge coast | 1.399 | 2.658 | 3.436 | 2.474 | 0.563 | 0.0 % |
| Fray Jorge 24 km E | 1.193 | 2.288 | 2.882 | 2.090 | 0.492 | 0.0 % |
| Los Vilos | 1.158 | 2.236 | 2.786 | 2.021 | 0.476 | 0.0 % |
| Valparaíso | 1.117 | 2.133 | 2.732 | 2.026 | 0.511 | 0.0 % |
| Santiago centro | 0.659 | 1.267 | 1.523 | 1.118 | 0.299 | 0.0 % |
| Santiago Peñalolén | 0.650 | 1.234 | 1.493 | 1.096 | 0.298 | 0.0 % |
| Talca | 0.637 | 1.275 | 1.506 | 1.150 | 0.318 | 0.0 % |
| Concepción | 0.883 | 1.796 | 2.199 | 1.697 | 0.438 | 0.0 % |
| Pucón | 0.444 | 0.778 | 1.042 | 0.831 | 0.274 | +20.5 % |
| Valdivia | 0.619 | 1.292 | 1.528 | 1.216 | 0.337 | 0.0 % |
| Puerto Montt | 0.433 | 0.918 | 1.035 | 0.835 | 0.250 | 0.0 % |
| Hornopirén | 0.610 | 1.064 | 1.422 | 1.132 | 0.374 | +26.9 % |
| Puerto Aysén | 0.475 | 0.882 | 1.082 | 0.845 | 0.268 | +27.9 % |
| Punta Arenas | 0.061 | 0.126 | 0.126 | 0.110 | 0.044 | +3.0 % |
| Puerto Williams | 0.097 | 0.179 | 0.214 | 0.180 | 0.063 | −1.4 % |

SA(0.3) is new (the CSN's short period); `haz-22` has none.

### Against `haz-22`: what is worth a sentence
- **Nothing moves north of Pucón.** Interface and in-slab are within 0.1 % at every site and period (Allen–Hayes in the moment-constrained Gaussian and the statistics' 200 samples change nothing one can see). The crust is within 0.1 % from Arica to Concepción and at Valdivia.
- **The south, as expected** (single faults at 0.5 in the tree): the total at 475 yr, PGA / SA(0.2) / SA(1.0): Pucón +20.5 / +22.5 / +18.5 %, Hornopirén +26.9 / +29.2 / +33.1 %, Puerto Aysén +27.9 / +31.3 / +43.7 %; at PGA 2475 yr +11.4, +18.4, +26.1 %. The preview of 14 Dec (ψ 0.8 alone) gave +20 to +28 % at PGA 475 yr. The crust's share of the PGA 475 yr hazard at Pucón goes from 47 to 64 %, at Hornopirén from 70 to 83 %.
- **The band widens there** (total PGA 475 yr against `haz-26`, the same model under the same quantile rule; 5 % / median / 95 %): Pucón +3 / +14 / +30 %, Hornopirén +4 / +18 / +43 %, Puerto Aysén +3 / +17 / +51 %; Puerto Williams −28 / −4 / +4 % (0.077 → 0.055 g at 5 %). Elsewhere no fractile moves.

### The tornado at PGA 475 yr, with verdicts
The rule: a level is a branch when its options spread the total by 10 % or more at some site. Change of the total against the row each is measured against; "in the tree" is what the model holds now.

The new rows:

| row | measured against | total, PGA 475 yr | by the 10 % rule | in the tree |
|---|---|---|---|---|
| single faults (ψ 0.8, six shapes) | the multi-fault reference | Pucón +28.2 %, Hornopirén +33.0 %, Puerto Aysén +41.2 %, Punta Arenas +2.0 %, Puerto Williams −9.1 %; nothing elsewhere | branch | branch, 0.5 / 0.5 |
| linked systems 12 km thick (15 km in the tree) | reference | Pucón −4.4 %, Puerto Aysén −1.4 %, Punta Arenas −6.0 %, Puerto Williams −8.5 %, Hornopirén +0.8 % | with the 20 km row the level spreads 15.9 % at Puerto Williams (−8.5 to +7.4): branch | fixed at 15 km |
| inversion at the slip rates, catalogue rows up to Mw 7.2 | the inversion tied to the catalogue | Pucón +6.1 %, Hornopirén +4.8 %, Puerto Aysén −2.4 % (SA(1.0): Pucón +11.0 %) | fixed, −2.4 to +6.1 % | row only |
| Magallanes–Fagnano with a Youngs–Coppersmith target | reference (truncated GR line) | **Puerto Williams −41.3 %** (0.104 → 0.061 g), Punta Arenas −8.8 %; nothing elsewhere. At 2475 yr: −9.9 % at Puerto Williams, at most +2.6 % at another site | branch (one site) | fixed (the line) |
| in-slab aspect ratio from the scaling's own length and width | reference (ratio 1) | −0.9 % (Calama) to +0.6 % (Ovalle) | fixed | row only |
| Kuehn 2020 alone on the interface | the model's three interface models | interface +23 to +41 % from Arica to Hornopirén (median +33 %); total up to +32.9 % (Concepción), +30.9 % Antofagasta, +9.7 % Santiago; SA(1.0): interface median +81 %, total up to +74 % (Antofagasta) | comparison | not in the tree (item 28) |

The Kuehn row repeats the trial of 14 Dec (+6 to +41 %, median +34 %, total up to +33 % at Concepción).

Every level whose options spread the total by 10 % or more (`tables/verdicts.csv`, sorted by spread inside each setting):

| setting | level | spread, % | at | total, % | by the rule | in the tree |
|---|---|---|---|---|---|---|
| interface | ground motion: the CSN's subduction models | 54.4 | Concepción | −34.0 to +20.4 | comparison | comparison |
| interface | ground motion: the earlier fit set | 51.9 | Concepción | −31.5 to +20.4 | comparison | comparison |
| interface | declustered rates (four methods) | 34.9 | Valdivia | −14.4 to +20.5 | branch | fixed (full catalogue) |
| interface | ground motion: Kuehn 2020 alone | 32.9 | Concepción | −0.3 to +32.9 | comparison | comparison |
| interface | (a, b) by the two other uncertainty methods | 30.2 | Valdivia | −13.6 to +16.6 | branch | fixed |
| interface | (a, b) percentiles | 28.0 | Valdivia | −12.6 to +15.4 | branch | branch |
| interface | geometry: six master units | 21.9 | Mejillones | −21.9 to +8.0 | branch | fixed (full margin) |
| interface | ground motion: the model's three | 20.0 | Puerto Montt | −12.0 to +8.4 | branch | branch |
| interface | rupture scaling (Strasser, Thingbaijam) | 19.9 | Concepción | −0.1 to +19.9 | branch | fixed (Allen–Hayes) |
| in-slab | ground motion: the earlier fit set | 61.3 | Fray Jorge coast | −48.6 to +41.2 | comparison | comparison |
| in-slab | ground motion: the CSN's subduction models | 59.8 | Fray Jorge coast | −48.6 to +41.2 | comparison | comparison |
| in-slab | ground motion: the model's two | 40.9 | La Serena | −22.2 to +18.7 | branch | branch |
| in-slab | declustered rates (four methods) | 22.2 | Calama | −0.5 to +21.7 | branch | fixed (full catalogue) |
| in-slab | spatial pattern | 20.2 | Calama | −20.2 to +9.3 | branch | fixed (nearest neighbour) |
| in-slab | (a, b) percentiles | 19.1 | La Serena | −8.7 to +10.5 | branch | branch |
| crustal | without faults | 93.9 | Puerto Williams | −93.9 to +0.9 | branch | fixed (with faults) |
| crustal | single faults at a coupling | 73.1 | Puerto Williams | −73.1 to +16.4 | branch | fixed |
| crustal | Magallanes–Fagnano target shape | 41.3 | Puerto Williams | −41.3 to 0.0 | branch | fixed (new row) |
| crustal | single faults against multi-fault | 41.2 | Puerto Aysén | −9.1 to +41.2 | branch | branch (new in the tree) |
| crustal | fault database of the single faults (CSN's) | 40.8 | Punta Arenas | −1.8 to +40.8 | branch | fixed |
| crustal | ground motion: the model's four | 25.7 | Punta Arenas | −11.7 to +16.0 | branch | branch |
| crustal | ψ under SHERIFS | 21.8 | Puerto Williams | −12.2 to +9.7 | branch | branch |
| crustal | inversion without the implied coupling, ψ | 21.8 | Puerto Williams | −14.6 to +9.7 | branch | fixed |
| crustal | single-fault Mmax pad | 18.4 | Puerto Williams | −18.4 to 0.0 | branch | fixed |
| crustal | scaling law of the linked ruptures | 16.4 | Puerto Williams | −16.4 to 0.0 | branch | branch |
| crustal | thickness of the linked systems (12, 20 km) | 15.9 | Puerto Williams | −8.5 to +7.4 | branch | fixed (was fixed by the rule in `haz-22`, 7.0 %) |
| crustal | SHERIFS against the inversion | 13.4 | Hornopirén | −13.4 to +0.1 | branch | branch |

Below 10 %, fixed by the rule (spread in %): interface: seismic against moment-constrained 6.1 (in the tree as a branch, as before), coupling 4.9, source bottom 4.8 and 4.0, Mmax pad 3.4, historical completeness 2.6, catalogue 2.5, aspect ratio 2.4, upper end of the characteristic magnitude 2.2, budget area 1.6, MFD shape 0.6. In-slab: sources from 50 km down 9.6, catalogue 6.5, Mmax pad 4.7, rupture scaling 4.0, lower zone limit 3.5, hypocentre layers 1.9, **aspect ratio 0.9**, MFD shape 0.2, uncertainty method 0.2. Crustal: spatial pattern 9.7, jump distance 8.4, **inversion up to Mw 7.2: 6.1**, background rates 4.2, Coulomb filter 4.0, hypocentre depth 2.1, catalogue 0.9, class Mmax pad 0.2, background MFD 0.1.

Against `haz-22` no level changes its verdict except the thickness of the linked systems (the 12 km row took it over the line, at three sites of the south); three levels are new (Fagnano target, inversion to Mw 7.2, in-slab aspect ratio) and the Kuehn comparison.

The Mw 9.5 measurement (the interface lists ended at Mw 9.5): interface −3.9 to 0 %, total −2.2 to 0 % at PGA 475 yr; to −3.4 % of the total at SA(1.0).

### Figures to look at
- `runs/hazard/haz-27/figs/tornado/<site>.png` (25 sites): start with `Puerto_Aysén.png` (single faults against multi-fault in bold on the left, the 12 km and Mw 7.2 rows), `Puerto_Williams.png` (the Fagnano target, third bar) and `Concepción.png` (Kuehn alone). Compare with `runs/hazard/haz-22/figs/tornado/`.
- `runs/hazard/haz-27/figs/tornado_matrix.png`: sites by levels.
- `runs/hazard/haz-27/figs/crustal_faults.png`: single faults against multi-fault per site.

### Decisions with Pablo (in his words)
- "Yes, start it" (15 Dec, 23:10). On the VPN: "All G, vpn should be down 3:30-4am as usual".
- Question 1 below, the Magallanes–Fagnano's target shape (16 Dec): **"Keep as a row"**. The tree keeps the truncated GR line; the Youngs–Coppersmith target stays the tornado row `fagnano_yc`, stated in paper B with its numbers. My reading: the check of that target against the fault's record stays a request to REV_CR for the paper, not a condition of step 4.

### Defaults taken
- The restart from the 25 sites after the ground-motion step's check, without asking: the difference it reports is the one decided in item 28, and `gmm-08` equals `gmm-07`.
- My note on the start was held in `logs/final4/` until now, so that the tree stayed clean at the tag for a restart.

### Questions for Pablo
1. **The Magallanes–Fagnano's target shape. Answered: "Keep as a row" (above).** Now: the truncated GR line, in the tree alone. The row with SHERIFS's Youngs–Coppersmith target lowers Puerto Williams by 41 % at PGA 475 yr (0.104 → 0.061 g) and Punta Arenas by 9 %; at 2475 yr Puerto Williams −10 %. No other site moves at 475 yr. In REV_CR's dry build the characteristic target gives the fault 0.007 events of Mw ≥ 6 a year against 0.056, and 0.0017 of Mw ≥ 7.5 against 0.0010. Item 36 says no row changes the tree; by the freeze rule (item 37) a move of 10 % or more at a site counts as big only if both alternatives are consistent with the data, and that I have not checked: it is REV_CR's or the fault research's to say against the 1879 and 1949 events. Recommendation: keep the tree as decided, state the row in paper B with these numbers, and ask REV_CR for the consistency of the characteristic target with the record before the grid goes out, since it decides Puerto Williams.

Not a question, to know: the thickness of the linked systems passes the 10 % line only as the sum of two rows of under 10 % each (12 km −8.5 %, 20 km +7.4 %, Puerto Williams); the 12 km row cannot make the Mw 7.7 of 1960 (REV_CR).

### Requests for other sessions
- **REV_CR:** question 1, the consistency of the Youngs–Coppersmith target on the Fagnano with its record.
- **Orchestrator:** the ground-motion step ends the chain with an error whenever the rule's sets differ from the model's, which item 28 makes permanent; one line in `gmm/run.py` (the interface difference of item 28 as the expected result) would let a chain run through. Not changed here: it is code the chain imports and the run was under way.
- **Orchestrator:** this report changes a tracked file after the tag. Step 4 is a real start: it needs the tree clean and a tag on HEAD, so after the commit of this report HEAD needs a tag again (`final-2026-12h`, or the same code under another name: `git diff --stat final-2026-12g HEAD -- psha_chile9/src psha_chile9/config` is empty).

### Learnings (proposed lines)
- The ground-motion step stops the chain while the rule and the model differ; start the chain knowing it, or restart from the 25 sites.
- A session's notes on a running chain stay out of tracked files until the chain is at its stop.

### Left to do
- Step 4 on Pablo's word: `logs/final4/start4.sh` (grid on rs28 and rs1, disaggregation on rs80, then the grid without faults), about 18 h by the estimates; the 25 sites ran in under half of theirs.
- Then `orchestration/FINAL_MODEL.md` and `numbers.csv` in each final run folder (brief, step 4).

Git commands (Pablo):

```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/orchestration/FINAL4.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04 step 3 (REV_HAZ): the chain at the stop, haz-27; tornado with verdicts, the 25 sites, against haz-22"
```

## Report FINAL_04, step 4 (REV_HAZ): the deployment without rs80 (16 Dec, 10:45)

Nothing sent yet. Pablo read the tornado and gave the word for step 4 with one change.

### Decisions with Pablo (in his words)
- "Check servers before sending. Preferable not use rs80" (16 Dec, 10:25); after the check of rs1 and rs28: "Ok! Let's go!". It replaces the brief's deployment (the disaggregation on rs80 at the same time as the grid).

### Done
- **Servers, read only, at 10:22 and 10:26:** no OpenQuake job or queue of ours on any; rs1 load 1.3 (another user on about 2 of 128 cores); rs28 load 1.1 (Pablo's own `vega_catalog` job, not counted by the queue and not touched); rs80 idle.
- **Machines:** `config/hazard_disagg.yaml` rs28 three shares, rs1 two (as the grid); `config/hazard_nofaults.yaml` rs28.
- **Order** (`pipeline.py`): the three runs share two machines and a machine runs one job at a time, so they go one after another: the grid is sent and waited for (72 jobs: 44 on rs28, 28 on rs1); then the disaggregation is sent and, while it runs, the grid's tables and maps are made here (new step `haz_grid_tables`); the grid without faults goes to rs28 last. Sent together, the two queues would have taken turns job by job and the maps would have come at the end.
- **Times** (`config/pipeline.yaml`; estimates from the job times of `haz-27`, when the machines were free): grid about 14 h, disaggregation about 11.5 h, grid without faults about 2 h: **about 27 h**, against about 18 h with rs80.
- **Tests:** `tests/test_hazard.py`, `test_pipeline.py`, `test_gsims.py`, `test_disagg.py`: 48 passed, 1 skipped, now on the runs of the chain (`if-13`, `is-10`, `cr-28`). `--dry --from haz_grid_start`: seven steps, the three ids free, nothing missing.

### Defaults taken
- The grid without faults stays last, after the disaggregation (the brief's order).
- A new step name, `haz_grid_tables`, so that the servers do not idle while the grid's tables are made.

### Left to do
- Pablo: the commit and a tag (`final-2026-12i`; code that the chain imports is unchanged against `final-2026-12g` except `pipeline.py`'s order of step 4, and the two machine lines of the configs). Then the start: `logs/final4/start4.sh`.

Git commands (Pablo):

```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/src/psha9/pipeline.py psha_chile9/config/hazard_disagg.yaml psha_chile9/config/hazard_nofaults.yaml psha_chile9/config/pipeline.yaml psha_chile9/tests/test_pipeline.py psha_chile9/orchestration/FINAL4.md
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04 step 4 (REV_HAZ): no rs80 (Pablo, 16 Dec); grid, disaggregation and grid without faults one after another on rs28 and rs1"
git -C /data/PyCharmProjects/psha_chile tag final-2026-12i
```

## Report FINAL_04, step 4 (REV_HAZ): grid, disaggregation and grid without faults in (17 Dec, 19:00)

Step 4 ran at the tag `final-2026-12i` on rs28 and rs1 only, from 16 Dec 10:48 to 17 Dec 18:27, without an error or a restart. The final run is complete.

### Done
- **Grid `haz-28`**: 72 jobs, all in, 11.9 machine-hours (estimate 22), 7.1 h; tables by enumeration and maps 69 min. 34 841 nodes, four periods, three ground-motion sets; no node without a total.
- **Disaggregation `haz-29`**: 861 jobs, all in, 23 machine-hours, finished on the servers after 12.3 h (rs28 05:35, rs1 06:17 on 17 Dec; estimate 11.5 h). The laptop stopped fetching at about 23:00 on 16 Dec, when the VPN went down, and took it up again at 12:34 on 17 Dec after Pablo reconnected; in at 16:05. Tables and 171 figures made.
- **Grid without faults `haz-30`**: one job on rs28, 23 min of computing; sent 16:06, in at 18:27 (the fetch waited for the VPN again).
- **`orchestration/FINAL_MODEL.md`** with the tags, every run id, the DECISIONS items and the checksums (`orchestration/FINAL_MODEL.sha256`, 414 files).
- Numbers below: `logs/final4/report4.py`, `report4.log`; the grid with and without faults: `trials/fixes_haz/faults_in_maps/with_without_haz28.csv` and `.log` (trial script, not used by the model).

### The grid
- **Largest values** (the model's set, mean): at the coast of Huasco (71.54° W, 28.93° S), as in `haz-23`: PGA 1.487 g at 475 yr and 2.838 g at 2475 yr; SA(0.2) 3.657 and 7.335 g; SA(0.3) 2.633 and 5.273 g; SA(1.0) 0.592 and 1.214 g. Median node, PGA 475 yr: 0.425 g.
- **Against the 25 sites `haz-27`** (the grid point nearest each site): the model's mean −2.7 to +8.5 %, median −0.1 %. The +8 % are Pucón, whose nearest node is 2.1 km away and closer to the Liquiñe–Ofqui traces; it was +4 to +5 % in `haz-23`, before the single faults. At the three sites with a node within 1 km the fractiles agree to 0.0 %: the grid and the sites now read the same quantile rule.
- **Against the grid of 14 Dec `haz-23`** (PGA 475 yr, the model's set): the mean is unchanged north of 37.6° S (within 1 %; the nodes up to 25 km north of the Liquiñe–Ofqui region's limit at 37.8° S rise by up to 20 %). In the region it rises by up to +78 % (73.64° W, 46.13° S: 0.257 → 0.457 g), 1 934 of 8 272 nodes of 38–47° S by more than 10 %; south of 47° S by up to +158 % near the western end of the Magallanes–Fagnano (70.54° W, 54.13° S: 0.106 → 0.273 g) and down by up to −11 % at 249 nodes. Expected: the single faults in the tree. The fractiles also move in the north, where the mean does not (median of the total down by up to 7 % at 17–27° S and 14 % at 27–33° S): `haz-23`'s were random draws, these are the model's realizations.
- **Faults in the maps** (`haz-28` against the crust of `haz-30`, total, largest node): the Liquiñe–Ofqui region +158 % at PGA 475 yr (+85 % in the pair of 14 Dec), +124 % at 2475 yr; 33–38° S up to +136 %; the north as before (17–27° S +4.4 %, 27–33° S +0.4 %); the Magallanes–Fagnano 0.012 → 0.374 g. Lower with faults than without only east of the Liquiñe–Ofqui (to −16 % at PGA 475 yr, 808 nodes below −10 %), as before.

### The disaggregation
- **It adds up:** for the model's trees (94 site, period and return-period cases) the families' rates sum to the target within 1.2 % (median 0.4 %); the bins sum to each family's curve within 0.2 % wherever the family holds more than 5 % of the hazard. The tornado rows disaggregated at their own totals are off by up to 6.5 % for the ± 20 km band and 5.8 % for the six master units (their totals are estimated from the tree, as in `haz-15`, where it was 8.6 and 7.7 %); the other five rows within 0.9 %.
- **The audit's Part 5 scenarios, on the final model** (FIXES_01 part 6; they were read on `haz-15`):

| site, PGA | family | share | mean Mw | mean distance, km | mean ε |
|---|---|---|---|---|---|
| Huasco coast, 475 yr (1.480 g) | interface | 61 % | 8.55 | 26 | 1.51 |
| | in-slab | 39 % | 7.17 | 47 | 1.67 |
| Huasco coast, 2475 yr (2.823 g) | interface | 62 % | 8.81 | 25 | 2.03 |
| | in-slab | 38 % | 7.34 | 43 | 1.97 |
| Fray Jorge coast, 475 yr (1.399 g) | interface | 59 % | 8.56 | 27 | 1.52 |
| | in-slab | 41 % | 7.14 | 48 | 1.69 |
| Fray Jorge coast, 2475 yr (2.658 g) | interface | 60 % | 8.82 | 26 | 2.03 |
| | in-slab | 40 % | 7.32 | 45 | 1.97 |

  At 475 yr 81 % of the rate comes from ε > 1; at 2475 yr half from ε > 2. Against `haz-15` at 475 yr: the interface share 61 % (64 %), its mean Mw 8.55 (8.66); the in-slab 39 % (36 %), Mw 7.2 at 47 km as before. The crust is 0.1 % at both sites.

### Outputs (run ids, paths)
- `runs/hazard/haz-28/tables/grid_proposed.csv`, `grid_csn_exact.csv`, `grid_csn_nga.csv`, `grid_check.csv`; `figs/grid/` (24 maps: three sets × four periods, png and pdf).
- `runs/hazard/haz-29/tables/disagg.csv`, `disagg_bins.csv`, `disagg_step1.csv` to `disagg_step4.csv`; `figs/disagg/` (171 figures).
- `runs/hazard/haz-30/`: the datastore of the crust without faults on the grid (no table of its own; read by the with-and-without script).
- `orchestration/FINAL_MODEL.md`, `orchestration/FINAL_MODEL.sha256`.

### Figures to look at
- `runs/hazard/haz-28/figs/grid/proposed_PGA_475.png` and `proposed_SA10_475.png`, against `runs/hazard/haz-23/figs/grid/` (the south is where they differ).
- `runs/hazard/haz-29/figs/disagg/huasco_coast_PGA_475.png` and `huasco_coast_PGA_2475.png`.

### Decisions with Pablo (in his words)
- None in this step beyond the deployment ("Preferable not use rs80"; "Ok! Let's go!").

### Defaults taken
- No map of the faults' effect was made again; the numbers are from the trial script of 14 Dec run on the new pair.
- The checksum file lists tables, `run.yaml` and the source manifests, not the OpenQuake datastores or the source files.

### Questions for Pablo
None.

### Requests for other sessions
- **Orchestrator: `numbers.csv` in each final run folder** (brief, step 4). The audit's file it refers to holds 2 516 claims of the method notes, each checked by hand against a run; `merge_numbers.py` only joins those lists. Writing them again on the new runs is the notes' refresh, stage by stage (CATALOGUE and CLASSIFICATION 603, STATS 655, INTERFACE and its segmentation 405, INSLAB 224, CRUSTAL 144, GROUND_MOTION 110, HAZARD and the CSN comparison 118). I can do the hazard runs (`haz-27` to `haz-30`) from their tables; the other stages belong to their sessions. Proposal: one brief for all, after Pablo says which numbers the papers need first.
- **Orchestrator:** `gmm-08` has no tag line in its `run.yaml` (its closing check fails by item 28); FINAL_MODEL.md says so.

### Learnings (proposed lines)
- With the VPN down the fetch waits and resumes by itself; the jobs on the servers are not affected. A run's wall time is then set by the reconnect, not by the machines.
- rs1 takes about three times rs28's time on the grid's interface jobs and twice on the crustal ones; shares of three to two leave rs28 idle at the end.

### Left to do
- `numbers.csv` (above).
- The method notes on the final runs (not refreshed now, by the brief): HAZARD.md still describes the drawn grid fractiles and the earlier order of step 4.

Git commands (Pablo):

```
git -C /data/PyCharmProjects/psha_chile add psha_chile9/orchestration/FINAL4.md psha_chile9/orchestration/FINAL_MODEL.md psha_chile9/orchestration/FINAL_MODEL.sha256
git -C /data/PyCharmProjects/psha_chile commit -m "psha9 FINAL_04 step 4 (REV_HAZ): grid haz-28, disaggregation haz-29, grid without faults haz-30; FINAL_MODEL.md with tags, runs and checksums"
```
