# STATS session

## Brief STATS_01 (20 Nov): declustering, completeness and the reference fits

**Goal:** `runs/stats/stats-01`: the declustered catalogues, the completeness tables, the magnitude-error weights and the full-catalogue fits per unit (both shapes, Mmax, bootstrap, checks), with their check figures, from `runs/catalog/cat-05`, ported from psha_chile8 `fits/` (porting map T1–T4 and T10), compared by eye with the psha_chile8 fits of `2026-11-18`.

**Read first:** `psha_chile9/CLAUDE.md`; `docs/PORTING_MAP.md` section STATS, rows T1–T4 and T10; in `orchestration/DECISIONS.md` the Statistics section, D-DAT-01, D-CLS-01 to 10, D-MAG-01 and 09, D-CAT-15; `docs/LEARNINGS.md` sections Completeness, b-value and rates, Declustering and the pitfalls Fits; psha_chile8 `fits/FITS.md`, `fits/DECLUSTER.md`, `fits/FIGURE_STYLE_fmd.md` and the project copy `psha_chile8_reports/FITS_state_2026-11-18.md`; the psha_chile8 code `fits/decluster.py`, `table.py`, `mc_maps.py`, `sigma.py`, `gr.py`, `run.py`, `compare.py`, `synth.py`, `domains.py`, `figs.py`.

**What changed upstream since psha_chile8 (expected differences):**
- Units (D-STA-06) count only events inside their area (D-DAT-01): crustal classes from the `data-07` polygons (`outside` not fitted); in-slab inside the in-slab area; interface segments between the limits 45.55, 37, 32, 26, 17.1° S. Events north of 17.1° S are fitted nowhere.
- The catalogue: native magnitudes (the 1904–1963 in-slab events of Mw ≥ 7 about 0.4 lower, D-CAT-15), the new location and depth orders (D-CAT-12, 14), the interface band to a slab top of 60 km and the new outer rise (D-CLS-03, 09), the 30 literature rows (D-CAT-23; the forearc's largest weight-1 event is now 1715, Mw 7.1). Columns: `w_nonquake` replaces `w_unclassified`; `basis` is new.

**Tasks:**
1. Port T1–T4 and T10 into `src/psha9/stats/` with `config/stats.yaml`: declustering, four algorithms per family (D-STA-13); completeness, instrumental and historical steps with their checks (D-STA-01 to 03); the magnitude-error weight (D-MAG-09); the fits: both shapes, Mmax, corner, the cluster bootstrap and the checks (D-STA-04, 07 to 11). The fits write parameters, not bin lists (D-STA-11). Leave behind what psha_chile8 marked as trial (D-STA-14).
2. Run, write `stats-01`, with the check figures of psha_chile8 (FMD panels per unit, completeness, Mc maps) and the weight-1 against all-weights figure (D-STA-15). Compare with the psha_chile8 fits of `2026-11-18`: rate above 5.0, b, Mmax and N(≥ 7) per unit, old and new side by side, with the reason for each change larger than the bootstrap spread.

**Decided with Pablo in the session** (one at a time: the figure or table, a recommendation in two or three sentences, his answer under "Decisions with Pablo"):
- a. Q-48: which completeness table each unit takes (the inconsistency with D-STA-01 first).
- b. D-STA-05: whether the in-slab period can start in 1905 again, now that the Abe values are lower.
- c. Q-50: b against the fit floor 4.5–6.0 per unit.
- d. Q-52: the upper limit of the tapered likelihood, and the band of the large-event check.
- e. Q-49: Hakimhashemi and Grünthal (2012) as a check of the historical steps.

**Out of scope (next STATS briefs):** declustered fits and pad tables (T5, T6), the crustal b trial (D-STA-12) and Aysén 1960 (Q-51, Q-61), the moment rates (Q-53, Q-56), the geodetic construction (T7), nodal planes (T8), the in-slab depth model (T9); paper figures (FIG).

**Time:** the bootstrap (2 000 resamples per unit and shape) may take long: estimate it from the psha_chile8 code before the first full run and tell Pablo; runs over ten minutes in the background with a log.

**Done when:** `stats-01` exists with the check figures and the comparison with psha_chile8; a–e answered or listed as left to do.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report STATS_01 (20 Nov)

### Done
- **Port (task 1):** T1–T4 and T10 are in `src/psha9/stats/`: `gr.py` (estimators), `decluster.py`, `table.py` (completeness, the two published checks, Mc maps), `run.py` (units, fits, rows, comparison), `figs.py`. Settings in `config/stats.yaml`. 17 tests in `tests/test_stats.py`, all passing.
- **Left behind (D-STA-14, LEARNINGS):** the estimator comparison of `compare.py` (Aki–Utsu, Ogata–Katsura, least squares, pooled b), the corner fitted freely, the predictive band, the window rule for the instrumental steps, the declustering variants `gk`, `nn`, `nn_depth` and the Mw 3.5 declustered files, `synth.py`, `domains.py`. From `sigma.py` only the table of σ and count per kind of Mw and period is kept.
- **Run (task 2):** `runs/stats/stats-01`, from `cat-05` and `data-07`, 16 minutes (the bootstrap about half a minute; the Mc maps and the declustering take the rest).
- **Units:** an event counts in a unit only inside its area. Interface: sub-class Nazca between 45.55 and 17.1° S, segments at 37, 32, 26° S. In-slab: the sub-class inside the in-slab area. Crustal: the sub-class of the `data-07` polygons (`outside` not fitted).
- **Completeness:** Mc(t) is read on all events inside the crustal or the in-slab area, once for the whole margin and once per latitude band of the interface segments. Mw 5.0 complete from: whole margin 1990 (1981 in psha_chile8), 26–17.1° S 1964, 32–26° S 1977, 37–32° S 1964, 45.55–37° S 2000; Mw 5.1 from 1964 everywhere. Historical steps from the config: 7.0 from 1905, 7.5 from 1830, 8.5 from 1550.
- **Declustering:** of 15 749 events of Mw ≥ 4.5 kept: Gardner–Knopoff 44 %, Grünthal 34 %, Uhrhammer 62 %, nearest neighbour 77 %; of 178 events of Mw ≥ 7 kept: 160, 160, 147, 157. Nearest neighbour: b of the catalogue 1.05, threshold log10 η −6.09.
- **Fits** (tapered; 5–95 % in brackets; Mw ≥ 7 fitted / observed inside the table):

| unit | Mmax | b (sd) | rate above 5.0 | N(≥ 7) | Mw ≥ 7 |
|---|---|---|---|---|---|
| interface | 9.7 | 0.952 (0.027) | 26.6 (19.4–36.0) | 0.332 (0.245–0.429) | 52.0 / 52.0 |
| interface, 45.55–37° S | 9.7 | 0.913 (0.108) | 3.19 (1.41–5.63) | 0.048 (0.009–0.101) | 7.6 / 10.9 |
| interface, 37–32° S | 9.2 | 0.969 (0.042) | 8.45 (4.52–14.1) | 0.098 (0.049–0.154) | 15.1 / 11.0 |
| interface, 32–26° S | 8.7 | 0.917 (0.030) | 7.78 (5.60–11.0) | 0.113 (0.072–0.162) | **17.1 / 9.8** |
| interface, 26–17.1° S | 9.2 | 0.904 (0.040) | 6.45 (4.33–9.22) | 0.100 (0.057–0.148) | 15.9 / 20.8 |
| in-slab, shallow | 8.2 | 1.125 (0.048) | 8.72 (7.90–9.67) | 0.048 (0.033–0.067) | 3.0 / 2.6 |
| in-slab, intermediate | 8.2 | 1.189 (0.033) | 23.8 (22.8–25.0) | 0.098 (0.076–0.125) | 6.1 / 9.7 |
| Jujuy nest | 7.4 | 1.210 (0.098) | 3.46 (3.06–3.86) | 0.009 (0.004–0.018) | 0.6 / 1.0 |
| crustal, all classes | 7.9 | 1.025 (0.080) | 6.76 (5.75–7.95) | 0.056 (0.025–0.106) | 2.8 / 2.0 |
| crustal, forearc | 7.3 | family | 3.13 | 0.015 | 0.7 / 1.0 |
| crustal, arc | 7.9 | family | 1.48 | 0.012 | 0.6 / 0 |
| crustal, backarc | 7.7 | family | 2.01 | 0.015 | 0.8 / 1.0 |
| crustal, Patagonia | 7.9 | family | 0.14 | 0.001 | 0.1 / 0 |

- **Checks:** every unit passes the large-event check at Mw ≥ 7 and 8 except interface 32–26° S at Mw ≥ 7 (bold; 16.2 / 10.0 in psha_chile8, just inside). The line cut at Mmax gives the same b within 0.004. Kijko–Smit agrees within 0.03; b-positive within the spread except 45.55–37° S (1.09, 38 pairs) and the crustal family (1.24, 48 pairs).
- **Weight-1 events only (D-STA-15):** b lower by 0.05–0.08 on the interface, within 0.05 elsewhere. Rate above 5.0 as a share of the all-weights fit: interface 0.79, shallow in-slab 0.52, forearc 0.33, crustal family 0.66; other units 0.93–1.0.
- **Magnitude-error weight:** it removes 7–13 % of the counted events per unit (historical values, σ 0.5, count 0.55 each).
- **Comparison with psha_chile8 (18 Nov), changes larger than the bootstrap spread:**

| unit | change | reason |
|---|---|---|
| interface 26–17.1° S | Mmax 9.1 → 9.2 | Arica 1868 (Mw 9.0, 17.15° S) is inside the segment now (limit 17.1, was 17.6° S) |
| crustal, forearc | Mmax 7.2 → 7.3 | the 1715 event, Mw 7.1 (D-CAT-23) |
| crustal, Patagonia and family | Mmax 8.0 → 7.9 | the 1949 Magallanes events are 7.7 and 7.6 with native magnitudes (7.8, Centennial, before) |
| crustal, backarc | rate above 5.0: 0.38 → 2.01; N(≥ 7) × 5 | the new backarc polygon holds the San Juan–Mendoza events that were `outside` (138 events in the table, 25 before) |
| crustal family | rate above 5.0: 5.46 → 6.76 | the backarc |

  Inside the spread: interface margin b 0.942 → 0.952, segments within 0.03, in-slab within 0.04, rates within 8 % except 26–17.1° S (+19 %, the new northern limit).
- **Trials for a–e** (trial, not used): `trials/stats_a_e/`.

### Outputs (run ids, paths)
- `runs/stats/stats-01/`: `fits.csv` (parameters per unit and shape, the interface (a, b) branches, checks), `fits_floor.csv`, `compare_psha8.csv`, `completeness.csv` (table per unit), `completeness_steps.csv` (measured steps per series), `mc_series.csv`, `mc_nodes.csv`, `historical_checks.csv`, `declustered_{gk,gk_gruenthal,gk_uhrhammer,nn}.csv`, `declustered_kept.csv`, `sigma_kinds.csv`, `run.yaml`. Log: `runs/stats/stats-01.log`.
- Known flaw of `stats-01`: `a_sd` and the (a, b) covariance of Patagonia are empty in `fits.csv` (a few bootstrap replicates hold no event). Nothing reads them; fixed in the code for the next run.
- Code changed after the run (two lines of `run.py`): that fix, and the lookup of the newest run now skips unfinished runs and unclassified catalogues.

### Figures to look at (paths, and what to compare with)
In `runs/stats/stats-01/figs/`; compare with psha_chile8 `fits/figs/2026-11-18/` and `fits/FIGURES/completeness/`:
- `fmd_interface_segments.png`, `fmd_classes.png` (against the same names);
- `mc_time.png`, `historical.png`, `mc_maps.png` (against `mc_time`, `historical`, `mc_maps`);
- `large_event_check.png`, `b_floor.png` (against the same names; the floor now runs from 4.5);
- `weight1.png` (new, D-STA-15).

For a–e, in `trials/stats_a_e/` (trial, not used): `a_compare.png`, `a_fmd.png`, `b_inslab.png`, `d_likelihood.png`, `e_hg.png`.

### Decisions with Pablo (in his words)
- **a, Q-48 (which table each unit takes):** kept as it is: each unit takes the completeness measured over the region it covers (a segment its latitude band; the interface margin, in-slab and crustal units the whole margin). Pablo, on the proposal to count every event by its latitude band: "Im confused then honestly. Why are we doing ithis by latitude band now?"; after the explanation and the recommendation to keep it: "ok lets go". Shown first: the three choices (as now, margin table for all, each event by its band) give fits within the bootstrap spread in every unit (`a_compare.png`).
- **b, D-STA-05 (in-slab from 1905):** "No, keep 1964". From 1905 the intermediate class fails the check (14.1 fitted, 24.8 observed), b 1.19 → 1.15, N(≥ 7) +19 %.
- **c, Q-50 (fit floor):** "Yes, keep 5.0", in every unit.
- **d, Q-52 (tapered likelihood, band of the check):** "Yes, keep both": the likelihood up to Mmax for both shapes, the 5–95 % band with the cluster dispersion.
- **e, Q-49 (Hakimhashemi and Grünthal):** "Yes, check only": a check at Mw 7.0 and 7.5, the magnitude not lowered; 8.5 from 1550 by the historical record, 7.0 stays at 1905.

(b to e were answered with the buttons of the app; the wording of the buttons was mine.)

### Questions for Pablo (numbered, each with a recommendation)
1. **The whole-margin step "5.0 from 1990" rests on one window** of 1 110 (ending 1989.8); without it the step is 1981, as in psha_chile8. This is the open question of short Mc(t) episodes. Recommendation: accept it as measured (D-STA-02); the alternatives of item a show the fits do not depend on it.
2. **Interface 32–26° S fails the Mw ≥ 7 check** (17.1 fitted, 9.8 observed). Recommendation: name it in the paper as in psha_chile8; the shared-b option of the interface (Q-15) is the place to revisit it.
3. **Q-52, parts not tried:** declustered mainshock counts against a Poisson band, the predictive spread of the bootstrap, and the M-test (Serafini et al.). Shown: a Poisson band gives the same verdicts as the negative binomial. Recommendation: close Q-52 with the decision of item d.
4. **Q-48, the option "latest step of the regions a unit covers"** was not rerun; psha_chile8 dropped it (it discarded about 550 complete events). Recommendation: closed by item a.
5. **Region of the completeness reading:** all events inside the crustal or the in-slab area (my choice; psha_chile8 used its domain box). Recommendation: confirm.
6. **Named events in the class panels** now come from the catalogue: the three largest weight-1 events of a unit before its first year, named from `named_events.csv`. Magallanes 1907 (not in the catalogue) is no longer drawn. Recommendation: confirm.
7. **Not ported:** `synth.py` and the estimator comparison. The synthetic results named in D-STA-16 are those of psha_chile8. Recommendation: do not port; port `synth.py` only if a later brief needs synthetic catalogues.

### Requests for other sessions
- **Orchestrator:** `psha_chile8_reports/FITS_state_2026-11-18.md` is not on disk; psha_chile8 `fits/FITS.md` and `fits/tables/fits_2026-11-18.csv` were used.
- **CAT / orchestrator:** `runs/catalog/cat-06` and `cat-07` appeared at 17:18 while this session worked. `stats-01` reads `cat-05`. Name the catalogue for the update rerun (`stats-02`).
- **FIG:** `psha9.common.plots` does not exist yet; `stats/figs.py` takes the class colours and names from `catalog/class_figs.py` and sets its own darkgrid look.

### Learnings (proposed lines)
- Completeness: on cat-05 the three table choices (the unit's own region, the margin table for all, each event by its latitude band) give the same fits within the bootstrap spread. The choice is one of wording.
- In-slab: the Abe rule of D-CAT-15 removed the excess before 1964 at Mw ≥ 7.5 (2.3 observed, 1.3 expected) but moved it to Mw 7.0–7.4 (12.6 against 4.4); 13 of the 20 intermediate events of Mw ≥ 7 in 1905–1963 are still Abe mB values.
- Fits: below a floor of 5.0, b moves by more than its spread and in opposite directions per family (interface up, shallow in-slab and crustal down): the magnitudes below 5, not the seismicity.
- Fits: keeping the empty bins above Mmax in the tapered likelihood moves b by ≤ 0.001; the effect found for the open line (B11) does not come back.
- Completeness: lowering the magnitude until Hakimhashemi–Grünthal returns a year gives the year of the smaller events; on the catalogue the year jumps by a century per 0.1.
- Completeness: the Mw 7.0 step at 1905 or 1920 changes the interface N(≥ 7) by 1 %.
- Working: a lookup of "the newest run" must skip unfinished runs; another session may be writing one.

### Left to do
- Update rerun on the new catalogue when it is named (`stats-02`), which also clears the Patagonia `a_sd` flaw.
- Out of scope here, next STATS briefs: declustered fits and pad tables (T5, T6), the crustal b trial, Aysén 1960, moment rates, the geodetic construction, nodal planes, the in-slab depth model.

### Addendum: trial of the segment limit at 23° S (20 Nov; trial, not used)
Asked by Pablo after the report ("It is only a trial, dont wanna change the segments unless it has its merits"); the request is also in `orchestration/CAT.md`. In `trials/segments_23/` (`seg23.py`, `seg23.csv`, `seg23.png`, `mc_series_23.csv`): catalogue, completeness steps and clusters of `stats-01`, only the limit moved from 26 to 23° S; no shape, config or run changed. Read: metois_2016 p. 1438–1439 (Mejillones is one of six low-coupling zones; the latitudes are in their figure 3, not on these pages).

| limit | segment | events | b (sd) | rate above 5.0 | N(≥ 7) (5–95 %) | Mw ≥ 7 fitted / observed | Mw ≥ 8 | share of the segments' moment rate | share of the margin footprint |
|---|---|---|---|---|---|---|---|---|---|
| 26° S | 32–26° S | 598 | 0.917 (0.030) | 7.78 | 0.113 (0.072–0.162) | 17.1 / 9.8, outside | 2.7 / 2.6 | 17 % | 19 % |
| 26° S | 26–17.1° S | 510 | 0.904 (0.040) | 6.45 | 0.100 (0.057–0.148) | 15.9 / 20.8 | 3.4 / 4.3 | 31 % | 32 % |
| 23° S | 32–23° S | 763 | 0.902 (0.028) | 10.3 | 0.160 (0.112–0.217) | 24.4 / 17.0 | 4.0 / 3.6 | 27 % | 29 % |
| 23° S | 23–17.1° S | 326 | 0.951 (0.053) | 4.11 | 0.052 (0.023–0.084) | 8.0 / 13.4 | 1.6 / 3.2 | 16 % | 22 % |

- Mmax unchanged (8.7 and 9.2). Completeness: 32–23° S gets one more step (5.0 from 1977, 5.1 from 1976, 5.2 from 1964); 23–17.1° S as before (5.0 from 1964).
- b does not differ between the two segments with either limit (difference over its error: 0.3 at 26° S, −0.8 at 23° S).
- With 23° S every segment passes the large-event check. The mismatch is moved, not removed: the northern segment then has more large events than its fit expects (13.4 against 8.0 at Mw ≥ 7, 3.2 against 1.6 at Mw ≥ 8), inside the band because it holds fewer events; its N(≥ 7) interval is wider (a factor 3.7 between the 5th and 95th percentile, 2.6 before).
- Eight interface events of Mw ≥ 7 change segment (24–26° S), among them Antofagasta 1995 (Mw 8.0, 23.4° S) and Taltal 1966 (Mw 7.7).
- Reading: on the fits alone the two limits are a draw. The case for 23° S is the published boundary; no source for 26° S was found in the decisions searched.

### Addendum 2: trial of the northern end at the Arica elbow (20 Nov; trial, not used)
Asked by Pablo ("lowering the upper bound to the Arica elbow, where the continental margin bends … the two combinations (with 26 and 23). I believe seting the bend is more realistical right? even if we lose historical events"). In `trials/segments_23/` (`bend.py`, `bend.csv`, `bend_lost.csv`, `bend.png`). The elbow is taken at 18.5° S, the largest change of the coast's strike (Natural Earth 10 m land; Arica is at 18.48° S). The western edge turns more gradually, from N3°E south of 21.5° S to N51°W north of 18° S, fastest at 19.6° S.

| northern end | unit | events | Mmax | b (sd) | rate above 5.0 | N(≥ 7) (5–95 %) | Mw ≥ 7 fitted / observed | Mw ≥ 8 |
|---|---|---|---|---|---|---|---|---|
| 17.1° S | 26–17.1° S | 510 | 9.2 | 0.904 (0.040) | 6.45 | 0.100 (0.057–0.148) | 15.9 / 20.8 | 3.4 / 4.3 |
| 17.1° S | 23–17.1° S | 326 | 9.2 | 0.951 (0.053) | 4.11 | 0.052 (0.023–0.085) | 8.0 / 13.4 | 1.6 / 3.2 |
| 17.1° S | whole margin | 1 941 | 9.7 | 0.952 (0.027) | 26.6 | 0.332 (0.245–0.429) | 52.0 / 52.0 | 10.6 / 13.1 |
| 18.5° S | 26–18.5° S | 426 | 9.1 | 0.919 (0.046) | 5.51 | 0.080 (0.041–0.126) | 12.5 / 15.9 | 2.5 / 2.9 |
| 18.5° S | 23–18.5° S | 242 | 9.1 | 1.001 (0.077) | 3.16 | 0.031 (0.008–0.065) | 4.8 / 8.6 | 0.8 / 1.9 |
| 18.5° S | whole margin | 1 865 | 9.7 | 0.957 (0.029) | 25.6 | 0.312 (0.225–0.411) | 48.8 / 47.2 | 9.8 / 11.7 |

- Every unit passes the large-event check in all combinations. Completeness of the northern bands unchanged (5.0 from 1964).
- Events of Mw ≥ 7 that leave the fits (interface weight > 0, 18.5–17.1° S): 1513 (8.7), 1590 (7.7), 1604 (8.7), 1831 (7.4, at 18.5° S), 1833 (7.5), Arica 1868 (9.0), 1913 (7.0), 1988 (7.1), 2001-07-07 (7.6); and 80 events of Mw ≥ 5 since 1964. The three of Mw ≥ 8.7 have their epicentres 5–35 km south of the 17.1° S limit.
- Mmax of the northern segment 9.2 → 9.1 (Iquique 1877, Mw 8.9, in place of Arica 1868). Footprint north of the elbow: 32 100 of 478 900 km² (7 %).
- With 23° S and the elbow together the northern segment holds 242 events: b 1.00 ± 0.08 and N(≥ 7) uncertain by a factor 8.
- Open with the change: D-DAT-01 makes the fit area the source area, so an interface that ends at the elbow leaves no interface source north of Arica (18.48° S).

### Update: stats-02 on cat-07 (20 Nov)
`runs/stats/stats-02` (reads `cat-07`, `data-07`; log `runs/stats/stats-02.log`), same settings and method as `stats-01`. Every fit, completeness step, historical check and large-event check is identical to `stats-01` to the third decimal, and the check figures are the same except two: `fmd_classes.png` (Pica 1768 is drawn in the intermediate in-slab panel as an event not in the fit, labelled "1768" because it has no row in `named_events.csv`; request to CAT: add its name) and `historical.png` (one more event in the Mw 7.5–8.4 class, before 1830, so no rate changes). The catalogue differs in two events: Pica 1768 (Mw 7.7, in-slab, literature) is new and lies before the in-slab period; 1821-07-10 (16.1° S) went from Mw 8.2 interface to Mw 7.0 split and lies north of 17.1° S, outside every unit. The Patagonia `a_sd` flaw of `stats-01` is gone. `stats-02` is the current run.
