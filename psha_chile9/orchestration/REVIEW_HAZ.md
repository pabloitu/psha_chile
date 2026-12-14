# REVIEW_HAZ: ground motion, hazard, comparison, common (REV_HAZ, 11 Dec)

Group: `src/psha9/gmm/`, `src/psha9/hazard/`, `src/psha9/compare/`, `src/psha9/common/`, `sync.sh`; their tests and configs. Briefs REVIEW_01 and REVIEW_02 of `orchestration/REVIEW.md`. A new session: it wrote none of this code.

## Report REVIEW_01 REV_HAZ

### The main result: mismatches, and values without a source

**Mismatches (the code against the page I opened): two.**

| # | where | the code has | the source has | effect |
|---|---|---|---|---|
| 1 | `gmm/scores.py` `kappa`, `gmm/decomp.py` `boot` | the EDR's κ from the line of the observations on the predictions | kale_2013 p. 1075, eq. 9–10: the line of the predictions on the observations | Known (GROUND_MOTION.md flag 4). EDR left the choice rule on 11 Dec, so the model is not touched. The run still writes `edr` and `kappa` columns that are not the published EDR. |
| 2 | `config/model.yaml` `gmm.sets.gem` (the tornado row "GEM South America") | Zhao 2006, Abrahamson 2015 (high), Montalva 2016 / Abrahamson 2015, Montalva 2016 / Akkar 2014, Bindi 2014, Boore 2014, equal weights; named "v2016.0.0" in psha_chile8's GM1 report | the GEM document we hold (gem_sam_doc pp. 17–18, Table 5): interface Montalva 2017, Parker 2020, Kuehn 2020 at 0.33 / 0.33 / 0.34; in-slab the same three; crust Boore, Campbell–Bozorgnia, Chiou–Youngs, Cauzzi at 0.25 | No document we hold lists the set in the code, or its weights. It is a tornado comparison row only, not the model. |

**Checked and equal.** Contreras & Boroschek (2015): all 280 coefficients of Tables 1–4 (p. 8) against `gmm/gsims.py`, by script on the PDF's text and by eye on the page: 280 equal, 0 different (`docs/review/HAZ_cb15_coefficients.csv`, one line per value). Its equation (p. 7, eq. 1, signs read on the page), the split at Mw 6.5, Rrup from Mw 6 (p. 4) and rock at Vs30 ≥ 900 (p. 7) are as coded. The CSN's models and weights (bravo_2026 Table 27, p. 105), their fault branches (Figure 74, p. 129), their in-slab zone 6 (Table 16, p. 56), their site and periods (pp. 2, 131); the two screen criteria (cotton_2006 p. 139); LLH and its weights (scherbaum_2009 eq. 1 p. 3235, eq. 14 p. 3244); the MDE and EDR equations (kale_2013 pp. 1073–1075); the event term (abrahamson_1992 eq. 10, p. 507); Parker's southern region (parker_2020 pp. 26, 31–32).

**Three values without a source that I would not leave as they are** (Questions 1–3):
1. **Idini et al. (2017) soil classes** (`config/gmm.yaml` `idini`, `gmm/records.py` `idini_soil`). psha_chile8's GM1 report, item 14, says the class limits were written "from memory and not checked against the paper", and asks to check them. The paper is not in `refs/`. The code never assigns class sV. This is the one place in my group where a paper's content is used unread.
2. **Idini reads rock and Contreras & Boroschek reads soil at the same Vs30 800** in the CSN sets (`config/hazard.yaml` `site.soiltype: 1`; `gsims.py` Vs30 < 900 is soil). The residual stage's own mapping would give Idini class sII, not sI, for a flat H/V site under Vs30 900. And D-HAZ-01 says "comparisons with other maps use their Vs30", yet `csn_exact` runs at 800.
3. **Contreras & Boroschek beyond its data**: the regressions cover Mw 5.0–8.8 (interface) and 5.0–7.8 (in-slab) (p. 7); the code applies no limit, so the hazard runs use it up to the sources' largest magnitudes. The CSN's report does not say how they treat this.

**The other values with source "none": 50 of 102 rows.** None is a made-up coefficient; they are thresholds and settings that a session or psha_chile8 chose and no decision or paper states. By kind:
- record selection, inherited from psha_chile8: the two match windows, the Mw-difference drop, Mw ≥ 5, Rrup ≤ 300 km, the default dip and rake, which nodal plane, the hypocentre at mid-width;
- the choice rule's numbers that came with the set (D-GMM-01) and that Pablo never spoke on: p_best ≥ 0.05, 1 000 resamples, the band edges, the global-version screen;
- diagnostics: bins, "at least 3 / 5 / 10" counts, the 60 km near-source limit;
- hazard settings: mesh 10 km, 0.1 bins, the levels, 10 000 draws, the disaggregation bins, the coordinates of the added towns, the tolerances of the read-back checks;
- the comparison: the SCC 0.75 branch as 0.75 × the SCC 1 file.
REVIEW_02 below says which of these are approved.

### Done
- **Counts.** Provenance: 102 rows (`docs/review/HAZ_provenance.csv`); 28 checked against the page (four of them the 280 coefficients); 18 rest on a decision id; 50 "none", of which 2 (Idini) cannot be checked without the paper; the other 6 are constants, arithmetic and figure settings; 2 mismatches (3 rows). Code: 533 lines removed, 162 added in the group's code, configs and tests; 437 lines of trial scripts added in `trials/review_haz/`. Reproduction: `gmm-05` identical to `gmm-04`. `haz-13` (three tree jobs of `haz-08` at two sites): the job files are identical; the interface and crustal jobs agree with `haz-08` to rounding (3 × 10⁻⁵ and 3 × 10⁻⁶ in the probabilities); the in-slab job differs by up to 0.1 % in a probability and 0.008 % in the mean ground motion, which is not rounding: it is OpenQuake treating point sources differently in a run of ten sites or fewer, not our code (Reproduce, below).
- **Pablo, 11 Dec, in this session:** "compare every coefficient of the Contreras & Boroschek 2015 GSIM … with Tables 1–4 of the paper, not a sample." Done: 280 of 280 equal (above).
- **Found on the way, better than what the notes say:**
  - the 1.25 of the usable period (1 / (1.25 f_lc)) has a source: bastias_2026 p. 13, the flatfiles' own rule (after Akkar and Bommer 2006). The note gave none.
  - the CSN's in-slab zone 6 was "about 25–31° S, read by eye from Figure 13"; their text gives it exactly: the in-slab zones are divided at 18, 25 and 31° S (bravo_2026 p. 38).
  - the CSN's own report is not consistent: Table 27 (p. 105) has "Arteta et al. (2023)" and "Idini et al. (2017)", Figure 74 (p. 129) "Arteta et al. 2021" and "Idini et al. 2016". The code follows the table.
- **The method notes against the code.**
  - GROUND_MOTION.md: every rule of its table is in the code. Three rows still point to the trial (`trials/gmm_sets/rule.py`); the rule is in `gmm/select.py` since `gmm-04`. Row 5 still names EDR as a ranked score. The result table of "The choice rule" gives the p_best of the old rule with EDR (AG20 0.14, Zhao 0.25); `gmm-04` and `gmm-05` give Parker 1.00, AG20 0.27, Zhao 0.20, Kuehn 0.04, Montalva 0.04, as the text above that table says.
  - HAZARD.md: every rule is in the code where the note says. The 10 % line is now `config/hazard.yaml` `branch_line` (was a constant in `verdicts.py`).
  - In the code and in no note or decision: the floor of the tornado table (a ground motion under the lowest level is set to that level, flagged; 147 of 3 874 lines at PGA 475 yr, all in-slab and interface at Punta Arenas and Puerto Williams); the average of a level with mixed bases (one level, the interface source bottom); the 5 % that triggers the Arteta note; our Antarctic plane skipped in the comparison's band rates.
- **Clean.** Removed, with nothing in the pipeline or in a trial calling it:
  - `gmm/compare.py` (the comparison with psha_chile8's GM1 tables), `run.rank_all` and `run.table` (the GM1 top-four rule), `scores.boot_ranks`, `residuals.summary` and `residuals.trends` (replaced by `decomp`), with their two tests and the config keys only they read (`compare`, `compare_date`, `procs`, `rank.top`);
  - the lighter interface settings of the grid (TRIED_AND_DROPPED 108): `jobs.light`, the job kind "light", `tables.lighter`, config `light`; the options of `haz-04` for run-time estimates (latitude strips, one set alone);
  - `combine.convergence` (never called), the classed maps of `grid.py` ("trial, not used", HAZ.md 7 Dec).
- **Left in, and why.**
  - `gmm/figs.py` (the GM1 figures; the run does not draw them): `trials/m17_slab/fig.py` imports its colours.
  - `scores.ranks`, `scores.top`: `trials/gmm_graeme/screen_rank.py` uses them.
  - the EDR option of `decomp.boot`: `trials/gmm_sets/edr_paper.py` and `no_edr.py` patch that function's text.
  - `post.wquant`: the test of the combination uses it as the independent definition.
  - `tables.compare` (against psha_chile8 and an earlier run): `haz-08` wrote that table.
  - `compare/csn.py` whole: `csn-01` and D-HAZ-12 rest on it. Its `maps` step is broken since 6 Dec (it reads three constants `grid.py` no longer has); not fixed, because a fix cannot be checked without redrawing a run's figures (Left to do).
- **Style.** The code was already terse. Changed: stale docstrings (GM1, GMM_02 wording) rewritten; a leftover `if False`; the events file read once, not three times; one return-period function (`jobs.rp`) for a table and two copies; settings out of the code into the configs (`grid.cities`, `grid.noise`, `branch_line`, `select.distance.nboot` and `seed`, `compare.yaml` `zone6`). Left in the code and listed in the CSV: the small counts of the diagnostics (3, 5, 10), `DD` of the MDE sum, the figure constants.
- **Two labels were wrong and are fixed** (figures only):
  - `gmm/plots.py`: the rank figure's axis said "mean rank (LLH, EDR, |bias|)"; the rank is LLH and |bias| since `gmm-04`. It now reads the config.
  - `hazard/curves.py`: the set names and the Arteta flag were keyed to the old set names (`csn`), so the curves and shares of `csn_exact` in `haz-08` carry no flag, against D-GMM-03 ("never shown without that note"). Keyed to the present sets now.
- **Reproduce.**
  - `gmm-05` (cat-27, the code as reviewed): every table is byte-identical to `gmm-04` (14 tables), and the six compressed residual and term tables are equal cell by cell (`docs/review/HAZ_reproduction_gmm.txt`). The sets are the model's. 31 of 34 figures are byte-identical; the three `ranks_*.png` differ by the corrected axis label only.
  - `haz-13`: `tree_if`, `tree_is` and `tree_cr_A_t15` (the SHERIFS half of the crustal tree) of `haz-08`, with `haz-08`'s own settings, at Santiago centro and Pucón, on this machine through the HAZ queue (`trials/review_haz/haz13.sh`, log `runs/hazard/haz-13.log`).
    - The job files the reviewed code writes are those of `haz-08`: `source_lt.xml` and `gmm_lt.xml` byte-identical for the three jobs, `job.ini` identical but for the description line; the ground-motion block of `config/model.yaml` equals the one in `haz-08`'s `run.yaml`.
    - Every realization curve at both sites and the three periods against `haz-08`'s datastores (`docs/review/HAZ_reproduction_haz.csv`, `.txt`):

      | job | realizations | largest relative difference of a probability of exceedance | largest change of the mean ground motion, 475 / 2475 yr |
      |---|---|---|---|
      | `tree_if` (calc 782, 239 s) | 80 | 3.2 × 10⁻⁵ | 2 × 10⁻⁵ % / 3 × 10⁻⁵ % |
      | `tree_is` (calc 783, 1 037 s) | 24 | 9.5 × 10⁻⁴ (Pucón, SA 1.0); Santiago centro 7 × 10⁻⁵ | −0.006 % / −0.008 % (Pucón); Santiago centro −0.0005 % |
      | `tree_cr_A_t15` (calc 784, 191 s) | 63 | 2.5 × 10⁻⁶ | 2 × 10⁻⁵ % / 2 × 10⁻⁶ % |

    - Interface and crustal: rounding (single-precision curves, another machine). Not bit-identical.
    - **In-slab: not rounding, and not our code.** The difference is one-sided (`haz-13` lower) and thirty times that of the other jobs. The inputs are the same files; only the number of sites differs. OpenQuake 3.26.2 takes another path for runs of ten sites or fewer (`max_sites_disagg`, default 10): `haz-13`'s log shows tasks `classical_disagg`, `haz-08`'s (25 sites) only `classical`. In that path a point source beyond `pointsource_distance` (100 km, D-HAZ-02) of one site but within it of the other keeps its full finite ruptures at both sites; with many sites the far site gets the collapsed rupture (`openquake/hazardlib/contexts.py`, lines 352–369, read in the installed engine). The in-slab sources are point sources, and at Pucón most of them are far, so it shows there. I did not confirm this by a run with more than ten sites (that would be a check outside the brief).
    - This gives a partial size for the unsourced setting `pointsource_distance` 100 km: up to 0.1 % in probability at Pucón, from the sources near one of the two sites and far from the other only.
    - The site table through the reviewed table code (`hazard/tables.py` `trees`, `bysets`, `hazard`; interface and in-slab, the five sets `haz-08` ran) against `haz-08`'s `tables/hazard.csv`: 120 lines, mean and five quantiles, largest change 0.014 % (in-slab, Pucón); no value empty in one run only.
    - By the brief, a difference that is not rounding stops it: reported here, no code adjusted. Steps 1–5 were complete when it appeared.
- **Tests.** The group's tests pass on the final code (49: `test_gmm`, `test_gsims`, `test_hazard`, `test_disagg`, `test_compare`, `test_plots`; log `trials/review_haz/tests.log`), and every module of the group imports. Two tests left with the code they tested; one added (`test_return_periods_of_the_config_poes`) for the new return-period function.

### Outputs (run ids, paths)
- `runs/gmm/gmm-05/` (log `runs/gmm/gmm-05.log`); `runs/hazard/haz-13/` (log `runs/hazard/haz-13.log`; datastores in `~/oqdata`, calcs 782, 783, 784).
- `docs/review/HAZ_provenance.csv` (102 rows), `HAZ_cb15_coefficients.csv` (280), `HAZ_methods.csv` (47), `HAZ_reproduction_gmm.txt`, `HAZ_reproduction_haz.csv` and `.txt`.
- `trials/review_haz/` (trial, not used by the pipeline): `cb15_tables.py`, `provenance.py`, `methods.py`, `gmm05.sh`, `compare_gmm.py`, `haz13.py`, `haz13.sh`, `tests.sh`.

### Figures to look at (paths, and what to compare with)
- `runs/gmm/gmm-05/figs/ranks_interface.png` against `runs/gmm/gmm-04/figs/ranks_interface.png`: the axis label only.
- Nothing else changed. No hazard figure was redrawn (three jobs do not make the tables).

### Decisions with Pablo (in his words)
- 11 Dec: "compare every coefficient of the Contreras & Boroschek 2015 GSIM (src/psha9/gmm/gsims.py) with Tables 1–4 of the paper, not a sample." Done.
- 11 Dec, the scope of the hazard rerun: "run only a few jobs of haz-08 (one interface, one in-slab, one crustal, at two sites) on one machine, as one script with a log."

### Defaults taken
- The three jobs are the trees (`tree_if`, `tree_is`, `tree_cr_A_t15`, the SHERIFS half of the crustal tree), at Santiago centro and Pucón, on this machine (pansito, `host: local`, 8 workers).
- `haz-13` takes its settings from `haz-08`'s `run.yaml`, held in `trials/review_haz/haz13.py`; `config/hazard.yaml` stays at the last pipeline run (`haz-12`), with only the dead keys out and three keys in.
- `config/gmm.yaml` is now at `gmm-05`, with a key `code` naming the review.
- Text of the PDFs read with `pdftotext`; the page of Tables 1–4 and of eq. 1 also read as an image.
- A decision id counts as a source in the CSV ("decision"); whether Pablo's words stand behind it is REVIEW_02.
- `gmm/compare.py` deleted as a file (no git command; Pablo commits).
- Three files of my group had uncommitted edits when I started (`hazard/jobs.py` and `remote.py`: a `--run` argument; `sync.sh`: the default remote folder). Not mine; kept.

### Questions for Pablo
1. **The Idini et al. (2017) soil classes are from memory.** Recommendation: give me the paper (Bull. Earthq. Eng. 15, 1853–1880); the class limits are one table. Until then, say in the note that Idini's site term is unchecked. It cannot change the model (Idini's p_best is 0.000–0.020 over the seeds, far from the cut), only the two CSN sets.
2. **The CSN sets at our Vs30 800: Contreras & Boroschek as soil (× 1.6–2.2 on its median, already stated), Idini as rock.** D-HAZ-01 says comparisons use the other map's Vs30. Recommendation: in the final run, read the CSN comparison (`csn_exact`) at their Vs30 900, where both models are rock as in the CSN's own run; keep `csn_nga` at 800 as the tornado row and state the soil rule there.
3. **Contreras & Boroschek above Mw 8.8 (interface) and 7.8 (in-slab).** Recommendation: keep it, as the CSN uses it, and state it in the list "Stated in the paper" of the note. No change.
4. **The "GEM" tornado row is not the GEM set of the document we hold.** Recommendation: replace it by Table 5 of gem_sam_doc (Montalva 2017, Parker 2020, Kuehn 2020 at 0.33 / 0.33 / 0.34) in the final run, or drop the row; do not keep a set named after GEM that no document of ours lists.
5. **The EDR columns.** They are written by every run with κ the wrong way round. Recommendation: remove EDR, κ and MDE from the run (you took the criterion out); the trial that used the paper's κ stays in `trials/gmm_sets/`.

### Requests for other sessions
- **Orchestrator, method notes (I do not edit them):** GROUND_MOTION.md: the result table of the choice rule (old p_best), rows 5, 6, 10, 12 of the rules table (EDR; the trial path), "bastias_2026 not read" (p. 13 read for the 1.25), a line for Contreras & Boroschek's magnitude range. HAZARD.md: the lighter settings are gone from the code. CSN_COMPARISON.md and D-HAZ-12: zone 6 is 25–31° S by their text (p. 38), not by eye.
- **Orchestrator, `config/model.yaml` (not mine to change):** the sets `fit65`, `1r` and `arteta` are read by no run now (D-LT-09 dropped the first two); `tests/test_hazard.py` uses `1r`, `fit65` and `csn` as fixtures. Remove them with the tests' fixtures, or leave them named as history.
- **References:** idini_2017 (Question 1). No row or PDF for: the OpenQuake engine, the NGA-West2 models, Montalva 2017, Zhao 2016, Kuehn 2020, Abrahamson–Gülerce 2020, Arteta 2023, the GEM 2016 ground-motion tree.
- **Pablo, `sync.sh`:** it has a `push` mode (rsync without delete of data, runs, refs, trials to a server). Your own rule for servers is pull-only syncs. Say if `push` should go.
- **FIG / HAZ:** the next full hazard run draws the Arteta flag on the `csn_exact` curves and shares (it was missing in `haz-08`).

### Learnings (proposed lines)
- A reviewed stage can be rerun with an old run's settings by loading that run's `run.yaml` into the stage's config in a trial script; the config file stays at the last run.
- A check figure's text can go stale when a rule changes (the rank label, the Arteta flag): labels should read the config or the set names, never repeat them.
- `pdftotext -layout` keeps a paper's coefficient tables line by line; a script can then compare every value with the code.
- OpenQuake computes point sources differently in a run of ten sites or fewer (`max_sites_disagg`): a rerun at two sites differs from the 25-site run by up to 0.1 % in probability (in-slab), though the inputs are the same. Compare hazard runs at more than ten sites.

### Left to do
- An exact rerun of the in-slab job needs more than ten sites, so that OpenQuake takes the same path as `haz-08`; for the final-run brief, if a bit-level check of the hazard stage is wanted.
- The full `haz-08` (all jobs, tables, figures) is for the final run. Changed here and only imported and unit-tested, not run on data: `hazard/grid.py` (config keys, classed maps out), `hazard/verdicts.py` (the line from the config), `hazard/curves.py` (labels), `hazard/disagg.py` (return period), `compare/csn.py` (zone 6 from the config).
- `compare/csn.py` `maps`: broken since 6 Dec; fix when the CSN comparison is taken up again (Q-92 is parked).

## Report REVIEW_02 REV_HAZ

No code changed for this brief. Table of every step: `docs/review/HAZ_methods.csv` (47 rows: 11 published, 9 ours and approved, 27 ours and not approved). "Approved" means Pablo's words are in DECISIONS or a session file; a decision id alone does not count.

### (a) Ours, not approved
Nothing here is hidden: each is in a report's "Defaults taken", a method note or the code's own docstring. But no words of Pablo stand behind them.
1. **How the records are chosen and described** (inherited from psha_chile8): the match windows, the Mw-difference drop (213 records), Mw ≥ 5 and Rrup ≤ 300 km, the class by the largest weight with split events kept (4 731 of 10 643 records), the rupture geometry built from the catalogue (default dip and rake for 168 of 965 events; hypocentre at mid-width for 10 318 records), scores on the records every model can evaluate.
2. **The Idini soil classes** (from memory; Question 1 above) and **Idini as rock at Vs30 800**.
3. **The split of the residuals** into event, station and within-event terms by our own EM, without the covariance between event and station terms (the papers named give the terms, not this algorithm).
4. **The screen of global versions** where a South America version exists (not one of Cotton's criteria; changes no set).
5. **The numbers inside the choice rule** that came with the set: p_best ≥ 0.05, 1 000 resamples, the mean of ranks, the band edges of the bias test, the 90 % level. The rule itself is approved (b).
6. **The "GEM" set** of the tornado row (mismatch 2).
7. **The hazard settings**: integration distance 600 / 500 / 300 km, point sources collapsed beyond 100 km, mesh 10 km, 0.1 bins, the levels; tornado rows from Mw 5.5 (D-HAZ-02, 03, 06 hold them, without your words).
8. **The 10 % line** that makes a level a branch (D-LT-01, 6 Oct and 17 Nov; I found no words of yours). You then decided every level one by one, so the line itself chose nothing alone.
9. **How the hazard is assembled**: the crustal tree as two jobs; every model run once and each set read out by reweighting; the families added in rate space; quantiles over joint realizations (10 000 draws on the grid). These are exact or measured (tests; noise ≤ 3.7 %), but ours.
10. **Zero hazard for a job with no source in range**, and the two rules of the tornado table (floor at the lowest level; average with 0 for mixed bases).
11. **The disaggregation** at the total's ground motion, one job per site, and a tornado row disaggregated at tree × row / reference (2–9 % off for two rows, HAZARD.md flag 4).
12. **The comparison with the CSN**: the SCC 0.75 branch as 0.75 × the SCC 1 file; rates per band by rupture centre; our Antarctic plane skipped. Outside the model, and parked ("No need to reproduce the CSN model yet").

### (b) Ours, approved by Pablo without a reference (to state as our choice in the paper)
1. **The choice rule of the ground-motion sets** (D-GMM-01, D-GMM-06): rank on Mw ≥ 6.5 by LLH and |bias|, keep what cannot be told from the best, then the set's bias must hold zero. "LLH is not sufficient to choose. Also residual and lack of bias is needed" (2 Dec); "I guess we're choosing MW 6.5" (5 Dec); "this is more reasonable, way more reasonable" (5 Dec, on the result); "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice" (11 Dec); "Keep the rule" (11 Dec). LLH is published; combining it with a bias score by mean rank is ours (neither score paper combines scores).
2. **The fixed bootstrap seed**: "Yes, fix the seed" (11 Dec).
3. **Equal weights** in every set: "Equal weights, exactly" (9 Dec).
4. **Truncation at 3 σ**: "Truncation at 3sigma" (9 Dec); "mantén 3σ … Pondré las referencias para saber porqué" (6 Dec). The references are still to come.
5. **Crustal models not ranked**, the four NGA-West2: "Crustal as NGA" (9 Dec).
6. **Arteta et al. (2023) flagged and out of our tree**: "Keep Arteta, with note" (2 Dec); "the A23 model is horrible because of the decay" (5 Dec).
7. **Contreras & Boroschek coded by us** as the CSN uses it: "independiente si está en referencia o no" (5 Dec).
8. **The sites** (the towns added, the two coast maxima) and **rock, Vs30 800**.
9. **The grid on one machine, full settings**; **the tornado with the model in bold**.

### (c) Possible tuning to a result
Each is a stated rule applied to every model, and each has a reason on record. But each was set after a result was seen, and moved it. I list them so they can be defended, not because I found a hidden one.
1. **Choosing on Mw ≥ 6.5 instead of all events.** With today's rule on all events (`gmm-05` `boot.csv`, all 17 candidates): on the interface Montalva 2017 is first (p_best 1.00) and Parker 2020 SA ninth (0.00); in-slab Montalva 2016 and 2017 are first and second. On Mw ≥ 6.5, among the screened models, Parker is first in both and Montalva 2017 is out. The subset was set on 5 Dec, after the grid of 2 Dec ("insanely high", D-HAZ-11) and after `haz-07` showed Montalva 2017 alone giving 1.87 g in-slab at Fray Jorge coast; your words of 5 Dec on the in-slab check, as GROUND_MOTION.md records them (rules table, row 12): "see if … Montalva would appear again in the mix, which is actually what we don't want". Reason on record: Mw ≥ 6.5 drives the hazard, and there the data's σ matches the models'. Size: Fray Jorge coast 1.61 → 1.49 g, but Calama 0.60 → 0.92 and Santiago centro 0.50 → 0.67 g (D-GMM-01): the rule lowered the coast and raised the inland.
2. **The cut p_best ≥ 0.05.** Kuehn 2020 SAM sits at 0.043 and Montalva 2017 at 0.037 on the interface (`gmm-05`). With Kuehn in, the coastal interface hazard is about 8 % higher (GMM.md Addendum 5). The cut was written on 5 Dec with the set; nobody chose 0.05 against 0.04.
3. **The seed fixed at 2** after the scan showed Kuehn in at seed 6 (0.051). Approved; stated as borderline.
4. **EDR out of the rule** on 11 Dec, the day the paper's κ showed that the correct EDR brings Kuehn in (+8 %, Huasco coast 1.16 → 1.25 g in a trial job). Your reason is the criterion's standing, and without EDR the sets are what they were; but the order of events should be told as it was.
5. **No distance band in the bias test**, after the residuals by distance showed Zhao 2016 about 1.7–2.1 × too high under 45 km: a band would drop Zhao (coast −3 to −4 %, inland up to +7 %). "Keep the rule"; stated as a limitation.
6. **The drop step of the bias test** was added when the in-slab check on Mw ≥ 6.0 let Idini in. No effect on the model's set (the same either way).
7. **Arteta 2023 out, NGA-West2 unranked**: decided after its southern values were seen (0.57–0.82 g against 0.05–0.33 g). The reasons (no saturation, σ 0.88, slow decay) are in the note; the paper is not read.
None of the hazard code (`hazard/`) holds a value set to move a result: its numbers are settings, tolerances and figure constants.

### Done
- Walked the three stages from inputs to outputs; one row per step in `docs/review/HAZ_methods.csv`, with the page I opened or the decision and your words.
- Searched code and configs for factors, floors, clips, minimum counts, fallbacks, branches on names and special-case tables. All cases, approved or not:

| where | what it does | size | set by, why | your words |
|---|---|---|---|---|
| `config/gmm.yaml` `subsets`, `select` | the choice on Mw ≥ 6.5 | (c) 1 | GMM_02, 5 Dec | "I guess we're choosing MW 6.5" |
| `select.p_best`, `rank.nboot` | the cut 0.05, 1 000 resamples | (c) 2 | GMM_02 | none |
| `rank.boot_seed` | fixed seed | (c) 3 | GMM_03 | "Yes, fix the seed" |
| `rank.scores` | EDR out | (c) 4 | GMM Addendum 5 | "remove kale and akkar criteria" |
| `select.<class>.bands` | bias test on magnitude bands only | (c) 5 | GMM_03 | "Keep the rule" |
| `gmm/select.py` `screen` | successors, congress papers, global twins out | large: unscreened, the interface models with p_best ≥ 0.05 on Mw ≥ 6.5 are Zhao 2006 (1.00), Montalva 2016 (0.22), Parker (0.08), AG20 (0.07), and Zhao 2016 (0.04) is out (`gmm-05` `boot.csv`, before the bias test) | GMM_02; cotton_2006 p. 139, criterion 4 | with the set |
| `gmm/records.py` `build` | drops events whose two Mw differ by ≥ 0.5 | 213 records | psha_chile8 | none |
| `gmm/records.py` `build` | depth: catalogue, else assigned, else flatfile | never used: all 10 643 depths are the catalogue's | psha_chile8 | none |
| `gmm/records.py` `mechanism` | default dip and rake without a mechanism | 168 of 965 events | psha_chile8 | none |
| `gmm/records.py` `build`, `rx_ry0` | top of rupture not above 0; hypocentre not above 0.5 km; Rx = −Rjb without a strike | 50 records clipped; 0 crustal records under 0.5 km | psha_chile8, GMM_02 | none |
| `gmm/records.py` `idini_soil` | soil class 0 without an H/V period: the record leaves every model's scores | 16 records | psha_chile8 | none |
| `gmm/decomp.py` | subsets under 5 events skipped; near-source bias from 3 events; trends from 10 values; 1 km floor in the log | diagnostics | GMM_02 | none |
| `gmm/decomp.py` `boot` | \|bias\| in the bootstrap with τ and φ fixed at the full sample | not measured | GMM_02 | none |
| `gmm/gsims.py` | Vs30 < 900 is soil; no magnitude limit | × 1.6–2.2 on its median at Vs30 800 (stated, D-GMM-03) | GMM_02 | "independiente si está en referencia o no" |
| `config/hazard.yaml` `site.soiltype` | Idini reads rock at Vs30 800 | not measured | HAZ_01 | none |
| `config/model.yaml` `truncation` | 3 σ | not measured | psha_chile8 | "Truncation at 3sigma" |
| `config/hazard.yaml` `tornado_mmin` | tornado rows from Mw 5.5, trees from 5.0 | 2–9 % in rate for two disaggregated rows | HAZ_01, run time | none |
| `hazard/tables.py` `tornado` | ground motion under the lowest level set to it, flagged | 147 of 3 874 lines at PGA 475 yr (`haz-12`), far south only | HAZ (the function's docstring) | none |
| `hazard/tables.py` `tornado` | level with mixed bases: mean of the changes and 0 | one level (interface source bottom) | HAZ | none |
| `hazard/remote.py`, `post.py` | no source in range: zero hazard | far south in-slab | HAZ_02 | "Yes, run them" (2 Dec, the jobs beside it) |
| `hazard/jobs.py` `targets` | SA(0.2) at 2475 yr from the nearest grid point where `haz-08` stopped at 6 g | 4 sites, 0.1–2.5 km away | HAZ_04 | none |
| `hazard/disagg.py` `row_targets` | ratio 1 where the reference rate is 0 | none seen | HAZ_04 | none |
| `hazard/combine.py`, `tables.py` | probability clipped under 1; rate floor 1e-30 in the shares | numerical | psha_chile8 | none |
| `hazard/jobs.py` `weights`, `post.py` `pick` | weights renormalised to 1 (last weight takes the rounding) | 1e-12 | psha_chile8 | none |
| `config/hazard.yaml` `extra_sites` | two sites at the grid maxima of `haz-05` | reading points | HAZ, 4 Dec | "Add both, and something else …" |
| `config/hazard.yaml` `levels` | top level 6 → 10 g after `haz-08` | SA(0.2) at 2475 yr on the coast | HAZ_03 | none (housekeeping) |
| `hazard/tables.py` `csn` | Arteta note from 5 % | a flag | HAZ_03 | "Keep Arteta, with note" |
| `hazard/verdicts.py` | sets other than the model's are "comparison", by name | a label | HAZ_01 | D-GMM-03 |
| `hazard/remote.py` QUEUE | a job with Contreras & Boroschek runs through our launcher, by name; waits above 8 cores of other users | none on results | HAZ_03 | D-HAZ-08 |
| `hazard/figs.py` `REF`, `SHORT` | label tables per level and row | labels | ported | – |
| `compare/csn.py` | SCC 0.75 = 0.75 × SCC 1; ids prefixed; "antarctic" sources skipped; capped values flagged | outside the model | CSN_01 | none |

- **Normalisations to a target:** none in my group beyond weights summing to 1. No rate, moment or hazard level is forced to a value.
- **A trial's number now fixed in a config:** the set `proposed` (first from `trials/gmm_sets/`, now reproduced by the pipeline: `gmm-04`, `gmm-05`, column `same_as_model` true); the seed 2; the two coast sites; the old set `fit` (psha_chile8's top four).
- **Branches on a named event, year, region or fault:** none in `gmm/` or `hazard/`. By model name only (Idini's soil class, Contreras & Boroschek's launcher), and "antarctic" in the comparison.

### Outputs (run ids, paths)
- `docs/review/HAZ_methods.csv`. No run.

### Figures to look at
- None.

### Decisions with Pablo (in his words)
- None in this brief.

### Defaults taken
- "Approved" needs Pablo's words in DECISIONS, GMM.md, HAZ.md or CSN.md; a decision id without words is listed under (a) with that note.
- HAZ.md and GMM.md read at their decision, default and question blocks and by search, not line by line (HAZ.md is 275 kB).
- Sizes are the session files' or the notes' numbers unless a run of mine is named.

### Questions for Pablo
1. **(c) 1 and 2 are the ones a reviewer will ask about.** The model's ground-motion set depends on two choices made with the hazard in view: the subset Mw ≥ 6.5, and a cut at 0.05 that two models miss by 0.01. Recommendation: no change to the model; in the paper state the rule as ours, show the all-events ranking beside it (Montalva first), and give the hazard with Kuehn in (+8 % on the coast) and with Montalva's set as the bracket. Both numbers exist (`trials/gmm_sets/`, the tornado's single-model rows).
2. **The record selection (a) 1 has never been put to you.** Recommendation: approve it as inherited, in one line of DECISIONS; nothing in it looks tuned, and none of it was changed since psha_chile8.

### Requests for other sessions
- **Orchestrator:** decision ids, with Pablo's yes, for the rules that have none: zero hazard without a source in range; the disaggregation at the total's ground motion; the tornado table's floor and mixed-base average; the record selection.

### Learnings (proposed lines)
- A decision id is not an approval: several D-HAZ and D-LT entries hold a session's or a brief's default with no words of Pablo. A column "whose words" in DECISIONS would have made this review one grep.

### Left to do
- Nothing for this brief.

## Report REVIEW_03 REV_HAZ

Brief: `orchestration/REVIEW.md`, Phase 2, REVIEW_03 HAZ (four items), after the DECISIONS block "After the code review (Pablo, 11 Dec)". Code, configs and tests changed; no run of the model rebuilt. The measurements are dry tests on `gmm-05`, `haz-08` and `haz-09`, read only, in `trials/review2/haz/` (log `run.log`).

### Done
**1. EDR, κ and MDE out of the ground-motion runs.**
- Removed: the three functions (`gmm/scores.py` `mde`, `kappa`, `edr`), the record's `mde` column of the residual tables (`gmm/residuals.py`), the EDR part of the two bootstraps (`scores.score`, `decomp.boot`), the `edr`, `kappa`, `mde` columns of `scores.csv` and `model_table.csv`, the label in `gmm/plots.py`. `scores.py` went from 118 to 43 lines.
- With them the old top-four rule on LLH and EDR (`scores.ranks`, `scores.top`) and its two tests: nothing in the pipeline called it.
- Dry test (`gmm_scores.py`): the code as it is now on the residual tables of `gmm-05` gives the same numbers as `gmm-05` in every column that stays: `scores.csv` (738 lines), `boot.csv` (123), `tables/select_boot.csv` (30), `tables/sets.csv` (3); largest difference 0. The sets are the model's. Six columns are gone from `scores.csv`: `edr`, `edr_16`, `edr_84`, `first_edr`, `kappa`, `mde`.

**2. The tornado level with mixed bases.**
- What it was: one level, the interface "source bottom", held two rows with two bases: 60 km under the seismic rates, measured against the reference, and 60 km under the moment-constrained rates, measured against the moment-constrained row. Its average was the mean of the two changes and 0, in per cent, not on the curves as for every other level.
- What it is now (`hazard/tables.py` `tornado`): every level has one base. Where the rows of a level name different bases, the rows not measured against the family's reference become a level of their own, named "<level>, under <what the base is>". Each level then gets the usual average (its rows' and its base's curves, equal weights). The special average is gone from the code.
- Dry test on `haz-08` (`tornado_base.py`): the 19 974 lines outside "source bottom" are identical (difference 0, same base). The level itself, change of the total PGA 475 yr over the 25 sites:

  | | row | measured against | min | median | max (%) |
  |---|---|---|---|---|---|
  | before | 60 km | reference | −3.80 | −1.41 | +2.94 |
  | before | 60 km, moment-constrained | moment-constrained | −1.12 | +0.01 | +5.20 |
  | before | average (mean of the two and 0) | "mixed" | −1.58 | −0.36 | +2.71 |
  | now, level "source bottom" | 60 km | reference | −3.80 | −1.41 | +2.94 |
  | now, level "source bottom" | average | reference | −1.89 | −0.70 | +1.47 |
  | now, level "source bottom, under moment-constrained …" | 60 km, moment-constrained | moment-constrained | −1.12 | +0.01 | +5.20 |
  | now, the same level | average | moment-constrained | −0.54 | 0.00 | +2.60 |

  The rows do not move; only the average does. Both levels stay under the 10 % line, so the verdict (fixed) is the same.
- The alternative I did not take: both rows against the reference. The moment-constrained 60 km row would then carry the change of the rate model as well (at Santiago centro +25 % in the interface instead of +9.5 %), which is not a statement about the source bottom.
- The tornado figures drawn from the dry table: the code runs and the new level shows with the base "50 km" (`figs.py`, two lines changed for it).

**3. The tornado rows of the next run.**
- `config/model.yaml` was edited by REVIEW_MODEL while I worked (I did not touch it). It now holds what the next run needs, and I checked it against the brief:

  | row | brief | `model.yaml` now |
  |---|---|---|
  | Hakimhashemi–Grünthal completeness, 8.0 from 1570 (`hg`) | new | interface `catalogue: [..., hg]`; **not** in the in-slab rows (below) |
  | the interface band at ± 12.5 km (`band125`) | new | in the catalogue rows of the three families |
  | the inversion without the implied coupling, ψ 0.6 / 0.8 / 1.0 | new | crustal `u3_free: [0.6, 0.8, 1.0]` |
  | fault database B with corrected magnitudes (`db_Bmm`) | out | not in `model.yaml` (`db: [B]`); still written by the crustal build (`cr-22` `tornado.json`) |
  | the "GEM" ground-motion set | out | removed, with `fit65`, `1r`, `arteta` |

- One difference to settle: the brief of SRC (item 3) asks the `hg` row for interface **and** in-slab; `model.yaml` and REVIEW_MODEL keep it on the interface only (D-IF-16). The hazard code runs whatever `tornado.json` holds.
- In my group: `config/hazard.yaml` `gmm_rows` is now `[csn_nga, fit]` (with `gem` there the job builder would now stop, the set being gone). `hazard/figs.py`: the labels of `db_Bmm` and of the five models only the GEM set used are out; labels for the ± 12.5 km rows are in (`band125`, `cat_band125`, the ids by the pattern of `band20`).
- `tests/test_hazard.py` no longer uses the removed sets (`1r`, `fit65`, `csn` as fixtures): one test takes its sets from `haz-02`'s own `run.yaml`, one from the run's `gmm_union`.
- What the hazard stage reads of a new row: `id`, `level`, `value`, `against`, and its files and weights. Nothing else is needed for it to run and to enter the table and the figures. A row without a short label shows its `value` text.
- Rows of the next run as `model.yaml` stands (REVIEW_MODEL's count, which I did not recount from a build, since the source runs do not exist yet): interface 30 and two ground-motion rows, in-slab 22 and two, crustal 30 (the 27 of `cr-22` less `db_Bmm`, plus `cat_band125` and three `u3_free`); the crustal sets of `csn_nga` and `fit` are the model's, so no crustal ground-motion row.

**4. Zero hazard with no source in range.**
- How `haz-09` (the grid, 48 jobs) handled it (`zero_hazard.py`):
  - One job had no source at all within its distance: the in-slab tree on the southernmost chunk (`tree_is_c12`, 2 903 sites south of 53.4° S, in-slab distance 500 km). OpenQuake stops such a job with the message "far from all seismic sources"; the queue records it as zero hazard, not as a failure (`build.json` `no_sources`), and the read-out gives zero curves with the tree's branches and weights (`remote.py`, `post.load`; test `test_no_sources_is_zero_hazard`).
  - Inside the other jobs OpenQuake itself returns a zero curve at a site with no source in range: in-slab at 5 700 of 34 841 grid sites in all (south of 51.8° S), interface at 89 (south of 55.1° S), crustal at none.
  - The totals are complete: no empty cell at any site, period or return period, mean or quantile. The families add as rates, and a zero adds nothing.
  - The columns of a single family are empty where its curve does not reach the probability at the lowest level (0.001 g): in-slab 8 060 to 9 370 sites depending on period and return period (9 018 at PGA 475 yr), interface 105 to 319. An empty cell means "under 0.001 g or no source"; the table does not tell the two apart.
- `haz-08` (25 sites in one job per tree): no job without sources; the in-slab curve is zero at Punta Arenas and Puerto Williams, and their in-slab cells are empty (12 lines). The disaggregation (`haz-11`, one job per site) recorded four in-slab jobs at these two towns as zero, the same way.
- Does the final run need anything: no change. Three things to know:
  - the rule rests on the text of the engine's message (OpenQuake 3.26.2, frozen, D-ENV-01); with another engine version a job without sources would stop the queue as a failure, which is loud, not silent;
  - the four empty totals of `haz-08` are another matter: SA(0.2) at 2475 yr above its top level of 6 g at four coast sites. The levels reach 10 g since `haz-09`, and the grid has none empty;
  - the notes should say what an empty family cell means (Requests).

**Also, from the same decision block.** `hazard/tables.py` `compare` read psha_chile8's reference table (`config/hazard.yaml` `compare.psha8`). The block says "The psha_chile8 comparisons out of the pipeline"; the Phase 2 briefs name it only for CAT and STATS, and REVIEW_MODEL lists it as open for HAZ (its mismatch 11). I took that half out; the comparison with an earlier run of ours stays (Defaults taken).

**Tests.** The group's tests pass on the final code, with `config/model.yaml` as REVIEW_MODEL left it: 47 (49 before, less the two of the removed rule), and every module of the group imports (`trials/review2/haz/run.log`).

### Outputs (run ids, paths)
- No run. Code: `src/psha9/gmm/scores.py`, `residuals.py`, `decomp.py`, `run.py`, `plots.py`; `src/psha9/hazard/tables.py`, `figs.py`; `config/gmm.yaml` (a comment), `config/hazard.yaml` (`gmm_rows`, `compare`); `tests/test_gmm.py`, `tests/test_hazard.py`.
- `trials/review2/haz/` (trial, not used by the pipeline): `gmm_scores.py`, `tornado_base.py`, `zero_hazard.py`, `run.sh`, `run.log`; `run/` (the dry tornado table and its figures; `run/jobs` is a link to `haz-08`'s jobs, nothing written there).

### Figures to look at (paths, and what to compare with)
- `trials/review2/haz/run/figs/tornado_full/Santiago_centro.png` against `runs/hazard/haz-12/figs/tornado_full/Santiago_centro.png`: the interface level "source bottom" is now two lines, each with its own base. It is a dry figure on `haz-08`'s jobs, so the GEM rows are still in it; trial, not used.

### Decisions with Pablo (in his words)
- None in this brief. It applies the block of 11 Dec: EDR, κ and MDE out; "the mixed-base level is fixed (all options against one base)"; the "GEM" row out; "The psha_chile8 comparisons out of the pipeline".

### Defaults taken
- The mixed-base level is split into one level per base, not measured against the reference alone (item 2). The new level takes its name from the base row's own description in `tornado.json`; with today's sources it reads "source bottom, under moment-constrained (rule H), χ 0.8". It is long on the check figures.
- `scores.ranks` and `scores.top` removed with EDR (in REVIEW_01 I had left them for a trial).
- Trials that no longer reproduce their numbers with the present code, their outputs kept where they are: `trials/gmm_graeme/screen_rank.py` (used the removed rule); `trials/gmm_sets/edr_paper.py`, `no_edr.py`, `score_ranks.py` (EDR); `trials/gmm_sets/rule.py`, `large_events.py` (they call the bootstrap with its default scores, which were LLH, EDR and |bias| and are now LLH and |bias|).
- `gmm/figs.py` (the old GM1 figures, not drawn by any run; one panel of it is EDR) left untouched: it cannot run on today's tables anyway, and `trials/m17_slab/fig.py` imports two constants from it.
- The psha_chile8 half of `tables.compare` removed, though my brief does not list it.
- Labels added only for the row ids I could infer (`band125`, `cat_band125`); none for the `u3_free` rows, whose ids the crustal build will set.
- `config/hazard.yaml` and `config/gmm.yaml` stay at their last runs (`haz-12`, `gmm-05`); the final-run brief sets the new ones.
- No unit test for the split of the level: it sits inside `tornado`, which reads datastores; the dry test on `haz-08` is the check.

### Questions for Pablo
- None. Nothing here changes the model or a number of it.

### Requests for other sessions
- **Orchestrator / SRC:** the `hg` row for the in-slab: the SRC brief says yes, `model.yaml` says interface only. One of the two.
- **CR:** `db_Bmm` out of the crustal build's `tornado.json` (the hazard stage runs every row it finds when the run asks for all). For the three `u3_free` rows: one `level` name and one `against` for the three (I would measure them against the inversion tied to the catalogue, the row `method_u3`), and tell FIG the ids for short labels.
- **Orchestrator, the final-run brief, `config/hazard.yaml`:** `run`, `sources` (the new interface, in-slab and crustal runs), `jobs.trees` the three families, `jobs.rows` all rows of the three families, `reuse` empty (the tornado of `haz-12` reuses crustal rows of `haz-02` and `haz-03`; the final run should hold every row itself), `compare` off or a run of ours, `grid.cities` and `disagg.targets` on the new runs. Compare with `haz-08` at more than ten sites (Learnings of REVIEW_01).
- **METHODS_03 (notes; I do not edit them):** GROUND_MOTION.md: EDR, κ and MDE are no longer computed (the list of scores, rule R2's sentence, flag 4, rows 5 and 99 of the tables). HAZARD.md, "The tornado": every level has one base and a level is split by base; the ground-motion rows are `csn_nga` and `fit`; the rule "no source in range is zero hazard" with what an empty family cell means (under 0.001 g or no source); the rule still has no decision id.
- **Orchestrator:** `gmm/figs.py` and the `figs` block of `config/gmm.yaml` can go with the final repository if the trial that imports its colours may break.

### Learnings (proposed lines)
- A config shared by sessions working in parallel can change under a running task: `config/model.yaml` lost a set between two passes of my dry test. A dry test on an old run should carry that run's own settings (`run.yaml`), and tests should not use the model's set names as fixtures.
- An average of percentages measured against different bases is not a level's average; one level, one base.
- A function's default arguments are part of what a trial script ran: changing the default scores of the bootstrap silently changes what the old trials would give.

### Left to do
- Nothing for this brief.
- For the final run: the settings of `config/hazard.yaml` above; short labels and the base label of the `u3_free` level once the crustal build names it; `compare/csn.py` `maps` is still broken (parked with the CSN comparison, Q-92).
- Not run on data (imported and unit-tested only), as after REVIEW_01: `hazard/grid.py`, `verdicts.py`, `curves.py`, `disagg.py`, `compare/csn.py`; and now `tables.compare` (the half that stays).

## Report METHODS_03 (13 Dec)

Brief: `orchestration/METHODS.md`, Brief METHODS_03, for the notes of REV_HAZ, done after the final run (Pablo, 12 Dec: "using the final run ids and numbers. Notes only, no code or config changes"). No code, config, data, test or run was touched.

### Main result
- **`docs/methods/GROUND_MOTION.md` and `docs/methods/HAZARD.md` describe the reviewed code and DECISIONS, with the numbers of the final run** (`gmm-06`, `haz-14`, `haz-16`, `haz-17`). No `[final]` marks: the final run is in. The one part still open is the disaggregation (`haz-15`, running when this was written): the hazard note carries the numbers of `haz-11` there, named as such.
- **Rules per origin tag:**

  | note | rules | published | ours, approved | ours, not approved |
  |---|---|---|---|---|
  | GROUND_MOTION | 27 | 8 | 11 | 8 |
  | HAZARD | 24 | 1, in part (the engine's calculation) | 11 | 12 |

  Five of the hazard note's "approved" rules rest on DECISIONS (block of 11 Dec, "Hazard rules ours") or on an attribution, without a quote; the table says so.
- **Ours, not approved** (the list Pablo reviews first):
  - ground motion: how the records are chosen (213 dropped by the Mw check); the class by the largest weight with split events kept (4 731 of 10 643 records); the rupture geometry built from the catalogue; Idini's soil classes, written "from memory" and never checked; scores on the common records; the EM split of the residuals; the trend and near-source diagnostics; the screen of global versions. Also the numbers inside the approved rule (the cut 0.05, 1 000 resamples, the mean of ranks, the band edges, the 90 % level).
  - hazard: the job settings (distances, mesh, bins, levels, rows from Mw 5.5); how the hazard is assembled (two crustal jobs, sets read out by reweighting, the sum of rates, the quantiles); the tornado's measure and the 10 % line; a row disaggregated at tree × row / reference; the family shares.
- **Flags found** (note, code and DECISIONS disagree): 5 in the ground-motion note, 8 in the hazard note. The ones that matter:
  - DECISIONS still names the runs before the final one (`gmm-04` on `cat-27`; `haz-12`'s table as the tornado of the model; the crustal rows as reused from `haz-02` / `haz-03`). In the final run every tornado row is from `haz-14`.
  - D-GMM-03 quotes Arteta 2023 at 0.57–0.82 g against 0.05–0.33 g in the south; `haz-14` gives 0.36–0.61 g against 0.04–0.28 g (the crustal sources changed since 5 Dec).
  - DECISIONS (11 Dec) says of the mixed-base tornado level "(all options against one base)"; the code splits the level by base. Both rows against the reference would put the rate model's change into the "source bottom" row.
  - D-HAZ-07 gives the grid as PGA only; D-HAZ-03 is silent on crustal rows; the three rules of 11 Dec have no decision id.
  - Two quotes of Pablo of 5 Dec stand only in the ground-motion note.

### Done
- `GROUND_MOTION.md`:
  - header with the final runs and the origin tags; EDR, κ and MDE no longer computed; the result table with the p_best of `gmm-06`;
  - the in-slab check on Mw ≥ 6.0 as it comes out now (Zhao 2016 and Parker kept at step 0, Idini at 0.01), with the old path (Idini in, then dropped) told as history;
  - the tornado rows `csn_nga` and `fit`, no "GEM" row, with the sizes of the ground-motion levels in `haz-14`;
  - Arteta 2023 with the numbers of `haz-14`, and what the final run showed: one fault section taken out moves the crustal hazard by 1.4–3.1 % with the model's set and by 13–15 % with the CSN's own;
  - a new section "Chosen after a result", 14 items: Mw ≥ 6.5 against all events; the cut 0.05; the seed; EDR out on the day its correct form brought Kuehn in; the per-model bias test that was tried and withdrawn (REVIEW_AUDIT C 2); what the likelihood alone would give; the successor screen; and seven more;
  - the rules table with an origin column (27 rows), the flags rewritten.
- `HAZARD.md`, rewritten:
  - the final runs; the tornado with one base per level and the split "source bottom"; the floor; the ground-motion rows; all 81 rows from `haz-14`;
  - a new part "Zero hazard and empty cells": no source in range is zero hazard; an empty family cell means under 0.001 g or no source;
  - a new part "How the runs are made": the chain, the overlays, `start` and `wait` (the request of Report FINAL_01);
  - "Chosen after a result", 7 items, first a table of the 13 levels where the 10 % line and the tree disagree, each with its spread in `haz-14` and the reason on record;
  - the rules table with an origin column (24 rows).
- `CSN_COMPARISON.md`: one paragraph at the top saying it is parked (Q-92) and that its numbers are of the runs of 6–10 Dec. Nothing else changed.
- `TRIED_AND_DROPPED.md`: eight entries added from REVIEW_AUDIT D and E, each with its index row: 105a EDR as a score; 105b a distance band in the bias test; 105c the backbone; 105d σμ branches; 105e the "GEM" row; 112a the three ways to lower the Fray Jorge coast through the segment rates; 112b the stacked "ingredients" toward the CSN's value; 112c the tornado level averaged over two bases.

### Outputs (run ids, paths)
- No run. Notes: `docs/methods/GROUND_MOTION.md`, `docs/methods/HAZARD.md`, `docs/methods/CSN_COMPARISON.md` (one paragraph), `docs/methods/TRIED_AND_DROPPED.md` (eight entries; added by `logs/final/tried_add.py`).

### Figures to look at
- None new. For the notes: `runs/hazard/haz-14/figs/tornado_matrix.png`; `runs/gmm/gmm-06/figs/` (residuals by distance).

### Decisions with Pablo (in his words)
- "After Brief FINAL_01 is finished (...), do Brief METHODS_03 in orchestration/METHODS.md for your notes: GROUND_MOTION.md and HAZARD.md, using the final run ids and numbers. Notes only, no code or config changes." (12 Dec)

### Defaults taken
- The numbers are those of the final run, so nothing is marked `[final]`; where a number belongs to an older run by its nature (the effect of the rule on `haz-07`, the trials), the run is named beside it.
- New TRIED_AND_DROPPED entries are numbered 105a–e and 112a–c, as REV_CR numbered its additions (94a–f), so no existing number moves.
- What the likelihood alone would choose is read from the mean LLH rank in `gmm-06` `model_table.csv` (no bootstrap; the note says so). Reading a table, not a run.
- `CSN_COMPARISON.md` was not brought in line with the final run: the brief asks only for the parked line.
- The record of 5 Dec in the ground-motion note ("Effect", old set → `proposed` on `haz-07`) is kept beside the final values.

### Questions for Pablo
- None on the science.

### Requests for other sessions
- **Orchestrator, DECISIONS:** the final run ids in the top block and D-GMM-06 (`gmm-06`, `haz-14`, `haz-16`, `haz-17`, `haz-15`); D-GMM-03's Arteta numbers (0.36–0.61 g against 0.04–0.28 g in `haz-14`); D-HAZ-07 (the grid holds three IMTs); D-HAZ-03 (crustal rows from their files' Mmin); ids for the three rules of 11 Dec; the wording of the mixed-base clause; D-LT-09 (no reused rows).
- **Orchestrator, REFERENCES:** rows for the OpenQuake engine, the four NGA-West2 models, Arteta et al. (2023), Akkar and Bommer (2006). Papers to get: Arteta et al. (2023) and Idini et al. (2017) (the soil classes are still unchecked).
- **Pablo:** the two quotes of 5 Dec that stand only in the ground-motion note ("I guess we're choosing MW 6.5"; "Montalva would appear again in the mix…"): confirm them or strike them.

### Learnings (proposed lines)
- A note written after the final run needs no placeholder marks; write the notes once the numbers exist where the schedule allows.
- A rule approved "as it stands" still holds numbers nobody spoke on; list them apart from the rule.

### Left to do
- Done 13 Dec, 07:55: the disaggregation numbers of `haz-15` are in `HAZARD.md` ("Effect", flag 8, rows 4 and 22): the same as `haz-11` to 0.5 points of share. They are on `cr-24`; after FINAL_02 (`cr-25`, `haz-20`) the note's hazard numbers need one more pass.
- Pablo's review of the two notes by hand (the second step of the brief).

## Report FIXES_01 (14 Dec), pointer
The brief and the report are in `orchestration/FIXES.md`, heading "Report FIXES_01 (REV_HAZ)". Done on 14 Dec, 02:40 to 03:00, with step 4 running: the quantile rule of OpenQuake measured at the 25 sites and prepared as a patch (`trials/fixes_haz/quantile_rule.patch`); Kuehn 2020 alone measured in a trial (`trials/fixes_haz/kuehn/`); the notes `HAZARD.md`, `CSN_COMPARISON.md`, `GROUND_MOTION.md`, `INTERFACE.md` brought to the final run. Left: the code change, the fractile tables, the row `gmm_kuehn` and the disaggregation scenarios, after the step-4 tables.
