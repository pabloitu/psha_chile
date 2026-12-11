# GMM session

## Brief GMM_01 (2 Dec): the ground-motion fit on the final catalogue

**Goal:** the residual analysis of psha_chile8 (GM1, 15 Nov) redone on the final catalogue, by code in psha_chile9, so the choice of the ground-motion sets rests on the classes and magnitudes the model uses. A port and a rerun: no new method, no weights decided here. One session, end to end.

**Why:** GM1 scored the records with the psha_chile8 catalogue of 15 Nov. Since then the magnitudes were reconverted and the classes changed (`cat-23`; for example the 2013 and 2015 events near Concepción moved from in-slab to interface). The fourth place of both sets is close (interface Youngs 1997 5.3 against Parker 2020 5.5; in-slab Youngs 1997 and Zhao 2016 tied at 5.8), Zhao 2006 and Montalva 2016 were scored only for the GEM comparison, and the Mw ≥ 6.5 ranking rests on 36 interface and 10 in-slab events. In `haz-03` the set fitted on Mw ≥ 6.5 gives +3 to +43 % against the set fitted on all events (median +12 %): the largest choice in the model.

**Read first:**
- `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (GMMs; D-HAZ-01); `docs/PORTING_MAP.md` row G1; `docs/LEARNINGS.md` (GMMs and sites).
- psha_chile8 (read-only): `gmm/` (`records.py`, `screen.py`, `residuals.py`, `scores.py`, `summary.py`, `gm1_run.py`, `gm1_figs.py`), `gmm/REPORT_GM1.md`, `gmm/tables/` (the 15 Nov tables, for the comparison).
- Inputs: the flatfiles `data/raw/ground_motion/bastias_2026-11-15/`; the final catalogue `runs/catalog/cat-23` (events, class weights, Mw, depths).

**Tasks:**
1. Port into `src/psha9/gmm/`, settings in `config/gmm.yaml`; no dates or paths in code. Tests for the silent errors (a record matched to the wrong event, a class read from the wrong column).
2. `runs/gmm/gmm-01`: records matched to the events of `cat-23`, screened as GM1 did, residuals and scores (LLH, EDR; PGA, SA(0.2), SA(1.0)) for the 14 candidates of GM1 plus Zhao et al. (2006) and Montalva et al. (2016) as full candidates (Montalva 2016 marked deprecated in OpenQuake), per class, on all events and on the Mw ≥ 6.5 events. Before the long step: say how long.
3. The ranking by the GM1 rule (mean of the LLH and EDR ranks over the three periods) and the top four per class, for all events and for Mw ≥ 6.5; where a model's global and South America versions both rank, keep one.
4. How firm the ranks are: resample whole events (not records), 1 000 times; for each model the share of resamples in which it is in the top four, and its rank interval. Both subsets.
5. What changed against 15 Nov, in one table: records that changed class, Mw (by how much) or dropped out, and which rank changes follow from them.
6. The check figures of GM1 from the psha_chile8 code as it is (paths only; no new designs).

**Defaults (list them in the report):**
- The class of a record: the class of its event's largest class weight between interface and in-slab; an event whose largest weight is another class leaves the analysis. Report how many records sit on events with a split weight, and the scores on weight-1 events only as a check.
- Sites and the models' arguments as GM1 had them.

**Do not change:** `config/model.yaml` (the sets `fit`, `fit65`, `csn` stay as they are; `haz-03` ran with them). Put the sets that come out of this run under Requests, for Pablo and the orchestrator.

**Questions for Pablo:** none expected. If the top four of a set changes, that is the result: report it with the table of task 5 and the shares of task 4.

**Out of scope:** weights, truncation (Q-31), crustal models (no records), hazard runs.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/GMM.md`."

## Report GMM_01 (2 Dec)

### Done
- **Port.** GM1 is ported into `src/psha9/gmm/`: `records.py`, `residuals.py`, `scores.py`, `run.py`, `compare.py`, `figs.py`. Settings are in `config/gmm.yaml`, including the 16 candidates per class with their OpenQuake arguments. There are no dates or paths in the code. Run it with `python -m psha9.gmm.run`; it takes about 5 minutes.
- **Tests.** `tests/test_gmm.py` has 9 tests, all passing. They cover:
  - the event match: the nearest event in time inside the distance window, and the second pass with its |ΔMw| limit;
  - the class taken from the weights, not from the `cls` label;
  - the top four with one version per model;
  - the GM1 mean-rank rule and the event bootstrap;
  - LLH, the τ/φ split, one GMM against a direct hazardlib call, and the candidate texts against GM1.
- **Port check.** I ran the new code on the 15 Nov record table and compared it with the GM1 scores. On the same 4 321 interface and 5 085 in-slab records, LLH and EDR match to 1e-14 (`port_check.csv`).
- **gmm-01 on `cat-23`.** Interface: 529 events, 5 292 records. In-slab: 384 events, 4 968 records. On 15 Nov it was 431 / 4 326 and 382 / 5 095.
  - Residuals and scores for the 16 candidates: the 14 of GM1, plus Zhao et al. (2006) and Montalva et al. (2016). Montalva 2016 is marked deprecated in the config.
  - Scored per class on all events, on Mw ≥ 6.5 (interface 37 events, in-slab 10), and on weight-1 events as the check.
  - The ranks were resampled over whole events 1 000 times.
- **Change table against 15 Nov**, and the ranks along a chain of record sets, so each rank change can be traced to one kind of record change.
- **The eight GM1 check figures** in `figs/`.

**Result 1: top four by the GM1 rule, all 16 candidates** (rank = the mean of the LLH and EDR ranks over PGA, SA(0.2) and SA(1.0); one of a model's global and South America versions kept). The share is how often the model is in the top four across the 1 000 event resamples; "place" is its 5–95 % position.

| class, events | top four (share in top four) | next (share) |
|---|---|---|
| interface, all | Zhao 2006 (1.00), Montalva 2016 (0.98), Montalva 2017 (1.00), Zhao 2016 (1.00) | Youngs 1997 (0.00), AG20 SAM (0.02) |
| interface, Mw ≥ 6.5 | Zhao 2006 (0.99), Montalva 2016 (0.90), Parker SA (0.92), AG20 SAM (0.43) | Zhao 2016 (0.44), Youngs 1997 (0.12) |
| in-slab, all | Montalva 2016 (1.00), Montalva 2017 (1.00), Abrahamson 2015 (1.00), Zhao 2006 (0.63) | AG20 SAM (0.28), Zhao 2016 (0.04) |
| in-slab, Mw ≥ 6.5 | Parker SA (1.00), Zhao 2016 (0.86), AG20 SAM (0.52), Kuehn SAM (0.59) | Abrahamson 2015 (0.36), Idini 2017 (0.30) |

Places (5–95 %) in `rank_boot.csv`. Examples:
- interface, all: Zhao 2006 1–1, Montalva 2017 2–4;
- in-slab, Mw ≥ 6.5: Zhao 2016 1–8, Abrahamson 2015 1–15. With 10 events the in-slab ranks are loose.

**Result 2: the four places among the 14 GM1 candidates only** (Zhao 2006 and Montalva 2016 left out, ranks recomputed among the 14).

| class, events | 15 Nov (`config/model.yaml`) | gmm-01, among the 14 |
|---|---|---|
| interface, all (`fit`) | Montalva 2017, Zhao 2016, AG20 SAM, Youngs 1997 | the same |
| in-slab, all (`fit`) | Montalva 2017, Abrahamson 2015, AG20 SAM, Youngs 1997 | the same (Youngs 1997 6.00 against Zhao 2016 6.33: no tie now) |
| interface, Mw ≥ 6.5 (`fit65`) | Parker SA, AG20 SAM, Zhao 2016, Montalva 2017 | Parker SA, AG20 SAM, Zhao 2016, **Youngs 1997** (5.83 against Montalva 2017 6.00) |
| in-slab, Mw ≥ 6.5 (`fit65`) | Parker SA, Zhao 2016, AG20 SAM, Kuehn SAM | the same |

So the final catalogue changes one place: Youngs 1997 replaces Montalva 2017 in the interface `fit65`, by 0.17 in mean rank. The larger change comes from scoring Zhao 2006 and Montalva 2016 as full candidates: together they take 2 or 3 of the 4 places in the sets of all events, and 2 of the 4 interface places on Mw ≥ 6.5.

**Result 3: weight-1 check.** The rule keeps events with split class weights, and they carry most interface records: 382 of 529 interface events and 3 887 of 5 292 records are split. The in-slab figure is 41 events and 656 records. Scored on weight-1 events only (interface 147 events, in-slab 343):
- the interface top four is the same as on all events;
- in-slab, AG20 SAM takes fourth from Zhao 2006, which is the same close pair as in the bootstrap.

**Result 4: what changed against 15 Nov** (`changes_summary.csv`, `changes_events.csv`, `rank_steps.csv`).
- **Records that changed class:** 328, on 18 events, almost all from in-slab to interface. Among them are the 2015 and 2013 Concepción-area events, Coquimbo 2019 (90 records) and 2018 (63).
- **Mw changes:** 157 records on 20 events, all ±0.1 and all below Mw 6.5.
- **Depth changes:** 311 events have a new depth, 13 of them Mw ≥ 6.5. Several interface events GM1 had at 2–5 km are now at 18–30 km, for example 2011-01-02 (Mw 7.1) and 2015-09-16 (Mw 7.1).
- **Records dropped:** 39 (24 now below Mw 5.0; 15 whose largest weight is now crustal or outer rise).
- **Records that came in:** 878. Of these, 742 are on 85 split events below Mw 6.5, which GM1 dropped. The rest are on single-class events.

Rank chain, 16 candidates (S0 15 Nov records → S1 records in both → S2 + class changes → S3 + Mw and depth changes → S4 gmm-01):
- **Interface, all:** the same four at every step. The class changes (S2) put Zhao 2016 ahead of Montalva 2017; the split events that came in (S4) put it back.
- **In-slab, all:** fourth place moves between Zhao 2006 and AG20 SAM. Dropping the 34 in-slab records (S1) gives it to AG20 SAM; the class changes (S2) give it back to Zhao 2006.
- **Interface, Mw ≥ 6.5:** the one new event (S4: 37 against 36 events) moves Montalva 2016 above Parker SA.
- **In-slab, Mw ≥ 6.5:** the top four never changes. The depth changes (S3) move Zhao 2016 from 3.33 to 2.50.

### Outputs (run ids, paths)
- `runs/gmm/gmm-01/` (log `runs/gmm/gmm-01.log`), reads `runs/catalog/cat-23`:
  - `records.csv` (one row per record, with the `split` flag and both weights);
  - `selection_counts.csv`, `dropped_records.csv` (the step that dropped each record), `unmatched_events.csv`, `duplicate_pairs.csv`, `review_mw.csv`;
  - `residuals_interface.csv.gz`, `residuals_inslab.csv.gz`, `residuals_summary.csv` (bias, τ and φ of the model and of the data), `trends.csv`, `trends_bins.csv`;
  - `scores.csv` (LLH, EDR, κ, 16–84 % from the event bootstrap; per class and subset `all` / `m65` / `w1`);
  - `mean_rank.csv`, `top4.csv`, `rank_boot.csv` (share in the top four, 5–50–95 % of place and of mean rank);
  - `changes_records.csv`, `changes_events.csv`, `changes_summary.csv`, `rank_steps.csv`, `port_check.csv`.
- Code: `src/psha9/gmm/{records,residuals,scores,run,compare,figs}.py`; settings: `config/gmm.yaml`; tests: `tests/test_gmm.py`.

### Figures to look at (paths, and what to compare with)
Compare each with the same file in `psha_chile8/gmm/figures/`.
- `runs/gmm/gmm-01/figs/scores.png`: LLH and EDR of the 16 candidates, ordered by mean rank. Zhao 2006 and Montalva 2016 are new.
- `figs/data.png`: about 100 more interface events, from the split events and the class changes.
- `figs/trends_interface.png`, `trends_inslab.png`: event terms against depth, now on the new catalogue depths.
- `figs/tau_phi.png`, `z_interface.png`, `z_inslab.png`, `resid_example.png`.

### Decisions with Pablo (in his words)
None in this session.

### Defaults taken
- "Keep one" (task 3) is applied only to the global and South America versions (AG20, Parker 2020, Kuehn 2020). Montalva 2016 and 2017, and Zhao 2006 and 2016, are scored as separate models and can both be in a top four. My first run grouped them; I deleted it before anyone read it and reran gmm-01.
- A last-place tie is broken by the mean LLH rank, as in the 15 Nov `fit` set. No last place is tied in gmm-01.
- The class rule breaks ties in the order interface, in-slab, crustal, outer rise. There are no ties in the data. The smallest leading weight kept is 0.51.
- Backarc stations come from the `arc` polygon of `data/raw/shapes/crustal_classes.geojson`, not from psha_chile8's `data/intraarc.shp`.
- Scores are on the common records only: the records every one of the 16 models can be evaluated on (Idini 2017 needs a soil type), as GM1 ranked.
- GM1's other subsets (events from 2017, measured Vs30, the location flag, the shallow and intermediate in-slab split, backarc off, ztor) are not run. The brief names all events and Mw ≥ 6.5.
- The model screening table (`screen.py`) is not ported; the 16 candidates are in the config.
- An Mw change counts from 0.05.
- Figures: the code of `gm1_figs.py` with the paths changed. The pituPLOTS theme is replaced by `psha9.common.plots` (`apply(12)`, `darkgrid`). The GM1 suptitles stay, although FIGURE_STYLE says no titles. These are check figures, not paper figures.
- The rank interval is the 5–95 % of the place across the resamples. The scores' own bootstrap uses the same 1 000 resamples, with a different seed.

### Questions for Pablo
1. **Montalva 2016 and 2017 as one model.** They are two versions from the same authors. Montalva 2016 scores better in both classes (in-slab mean rank 1.17 against 4.00), but it is deprecated in OpenQuake, and with both counted a set holds the same model twice. Recommendation: count them as one model and keep the better-scoring version in each set. Then:
   - interface all: Zhao 2006, Montalva 2016, Zhao 2016, Youngs 1997 (Youngs 5th at 5.67, AG20 SAM 5.83: close);
   - in-slab all: Montalva 2016, Abrahamson 2015, Zhao 2006, AG20 SAM.
2. **Zhao 2006 in the sets.** It is first on the interface on all events and on Mw ≥ 6.5 (share in the top four 1.00 and 0.99), and fourth in-slab (0.63). Recommendation: accept it as a full candidate, as the brief scored it, and let the sets take it. Its interface τ (0.31–0.33) is much below the data's (0.67–0.72), which matters for the hazard spread. That is Q-31 (truncation), not this brief.

### Requests for other sessions
For Pablo and the orchestrator; `config/model.yaml` is unchanged.
- **Sets by the brief's rule, all 16 candidates:**
  - `fit`: interface [ZhaoEtAl2006SInter, MontalvaEtAl2016SInter, MontalvaEtAl2017SInter, ZhaoEtAl2016SInter]; in-slab [MontalvaEtAl2016SSlab, MontalvaEtAl2017SSlab, AbrahamsonEtAl2015SSlab, ZhaoEtAl2006SSlab].
  - `fit65`: interface [ZhaoEtAl2006SInter, MontalvaEtAl2016SInter, ParkerEtAl2020SInter (region SA, saturation SA_S), AbrahamsonGulerce2020SInter (region SAM)]; in-slab [ParkerEtAl2020SSlab (SA, SA_S), ZhaoEtAl2016SSlab, AbrahamsonGulerce2020SSlab (SAM), KuehnEtAl2020SSlab (SAM)].
- **Sets among the 14 of GM1:**
  - `fit`: unchanged (both classes).
  - `fit65`: interface Montalva 2017 → Youngs 1997; in-slab unchanged.
- **HAZ:** every model above except Zhao 2006 and Montalva 2016 (both classes) is already in the three sets run in `haz-03` (D-GMM-01, D-HAZ-10). A new set needs those two added to the jobs only if Pablo takes them.

### Learnings (proposed lines)
- Most interface records sit on events with split class weights (382 of 529 events, 3 887 of 5 292 records). GM1 kept split events only from Mw 6.5, so 742 records on 85 split events came in with the final catalogue.
- Scored as full candidates, Zhao et al. (2006) and Montalva et al. (2016) take 2–3 of the 4 places in the sets of all events: the 15 Nov sets rest on leaving them out.
- The fourth place is the loose one: in-slab Zhao 2006 is in the top four in 63 % of resamples, AG20 SAM in 28 %; on Mw ≥ 6.5 the second to fourth places move widely.
- Between the catalogues, 311 record events got new depths; interface events GM1 had at 2–5 km are now at 18–30 km.

### Left to do
- Pablo: Questions 1 and 2, then the sets in `config/model.yaml` (orchestrator).

### Addendum (2 Dec, after Pablo: "LLH is not sufficient to choose. Also residual and lack of bias is needed")
- **gmm-02** (`runs/gmm/gmm-02/`, log `runs/gmm/gmm-02.log`) supersedes gmm-01. The numbers are the same (same records, scores, top four, bootstrap); it adds figures and a table:
  - `figs/bias.png`: the bias of every model with its 90 % interval, per class, on all events and on Mw ≥ 6.5. The bias is the mean of the random-intercept model (Abrahamson & Youngs 1992, not read; as GM1's `mixed`), with standard error 1/√Σ nₑ/(φ² + nₑτ²).
  - `figs/slopes_interface.png`, `slopes_inslab.png`: the straight-line slopes, with 90 % intervals, of δB against Mw and depth and of δW against Rrup and Vs30, for all 16 models.
  - `figs/residuals/<class>_<model>.png` (32 figures): all residuals of each model, three periods by four variables, as GM1's example figure.
  - `figs/z_<class>.png`: now all 16 models, not only the 8 of the sets.
  - `model_table.csv`: per class, subset, model and period: bias, its standard error, the data's τ and φ, the spread of z, LLH, EDR, κ, mean rank, place, bootstrap share and place interval.
- **What the bias shows** (ln(observed / predicted); positive: the model predicts too low):
  - **Interface, all events:** Zhao 2006, Montalva 2016 and 2017 are within ±0.11 at all three periods. Zhao 2016 is too high at SA(0.2) (−0.36), Youngs 1997 too high everywhere (−0.4 to −0.57). AG20 SAM is +0.18 at short periods and −0.25 at 1 s; Parker SA +0.35 / +0.22 / −0.48.
  - **Interface, Mw ≥ 6.5:** Zhao 2006 and AG20 SAM are within ±0.08. Montalva 2017 is too high on the large events (−0.28 to −0.36), Montalva 2016 less so (−0.11 to −0.15).
  - **In-slab, all events:** Montalva 2016 is within ±0.05 and Montalva 2017 between +0.09 and +0.22. Abrahamson 2015, Zhao 2006 and AG20 SAM are +0.13 to +0.45 at short periods and −0.3 to −0.4 at 1 s. Zhao 2016 is too high (about −0.5).
  - **In-slab, Mw ≥ 6.5:** the intervals are wide (10 events). Parker SA, Zhao 2016 and Montalva 2016 are within ±0.18.
- **What the trends show:**
  - On the interface, the event terms rise with depth for nearly every model: +2 to +2.8 ln per 100 km at PGA, the deeper interface events underpredicted (LEARNINGS, GMMs and sites). Zhao 2006 (+1.3), Zhao 2016 (+0.7) and the two Kuehn versions (+0.9) rise least.
  - Against Mw, Zhao 2006 is flat; Montalva 2016 and 2017 fall slightly (−0.1 per unit).
- **A bias score in the rank.** Adding |bias| as a third score, ranked like LLH and EDR at the three periods, changes one top four: in-slab Mw ≥ 6.5 takes Montalva 2016 in place of Kuehn SAM. The other three sets keep the same four models; only the order of Montalva 2016 and 2017 on the interface changes.

Question for Pablo:
3. **Selection rule with bias.** Recommendation: add |bias| as a third score to the mean rank (LLH, EDR, |bias| at PGA, SA(0.2) and SA(1.0)). This is one rule without a threshold; EDR already penalises a scaled bias through κ (Kale & Akkar 2013). The trends are shown, not scored: the depth trend of the interface event terms is common to almost all models and would not separate them.

### Addendum 2 (2 Dec, after Graeme's notes, relayed by Pablo)
Graeme's notes: "GMM LLH fits are incomplete. Need between-event and event-term residuals, same as R and Mw. Are they offset? Variability systematically higher than GMM uncertainty. What are the fits' applications? Mw/depth range. Bommer 2010 criteria. Why downscale or use others, are they applicable?"

Trials, not used: `trials/gmm_graeme/sigma_bands.py` (→ `sigma_bands.csv`), `trials/gmm_graeme/screen_rank.py`. Both read gmm-02 only.

- **Residuals and offset.** These are already in gmm-02:
  - The residual figures: δB (event terms) against Mw and depth, δW against Rrup and Vs30, for all 16 models (`figs/residuals/`, `figs/slopes_*.png`).
  - The offset: the bias c of the random-intercept model, r = ln(obs) − ln(pred) = c + δB + δW (`figs/bias.png`, `model_table.csv`; Addendum 1).
- **Variability against the models' σ.** PGA, the median over the 16 models; ratio = data σ / model σ:

  | class | Mw band | events | data τ | data φ | data σ | model σ | ratio (min–max) |
  |---|---|---|---|---|---|---|---|
  | interface | 5.0–5.5 | 312 | 0.80 | 0.69 | 1.07 | 0.78 | 1.36 (1.12–2.02) |
  | interface | 5.5–6.0 | 131 | 0.74 | 0.61 | 0.96 | 0.78 | 1.21 (1.03–1.77) |
  | interface | 6.0–6.5 | 49 | 0.83 | 0.59 | 1.02 | 0.78 | 1.29 (1.15–1.66) |
  | interface | 6.5–7.0 | 22 | 0.52 | 0.55 | 0.76 | 0.77 | 0.95 (0.85–1.26) |
  | interface | 7.0–7.5 | 5 | 0.48 | 0.54 | 0.73 | 0.77 | 0.96 (0.81–1.32) |
  | interface | ≥ 7.5 | 10 | 0.36 | 0.67 | 0.76 | 0.77 | 0.98 (0.88–1.61) |
  | in-slab | 5.0–5.5 | 269 | 0.68 | 0.68 | 0.96 | 0.78 | 1.23 (1.07–1.62) |
  | in-slab | 5.5–6.0 | 79 | 0.41 | 0.65 | 0.78 | 0.78 | 1.00 (0.88–1.39) |
  | in-slab | 6.0–6.5 | 26 | 0.41 | 0.65 | 0.77 | 0.78 | 0.96 (0.79–1.42) |
  | in-slab | 6.5–7.0 | 8 | 0.39 | 0.61 | 0.72 | 0.78 | 0.94 (0.79–1.21) |

  - Graeme is right for the small events: the data's σ is 20–35 % above the models' σ below Mw 6.5 on the interface and below Mw 5.5 in-slab. The excess is in τ (the event terms), not in φ.
  - From Mw 6.5 up, the data's σ matches the models' σ (ratio 0.9–1.0).
  - A likely cause is the small events' own Mw and depth errors (catalogue Mw, ±0.1–0.3), which go straight into δB. This is not tested.
  - The data range: interface Mw 5.0–8.8, hypocentral depth 3–68 km (median 27), Rrup 13–300 km; in-slab Mw 5.0–7.8, depth 12–186 km (median 102), Rrup 26–300 km.
- **What the fit is for.** The hazard is driven by Mw ≥ 6.5 on the interface and in-slab. The all-events ranking weights the Mw 5–6.5 events (about 90 % of the events), where the data scatter more than any model and which matter little for the hazard. The Mw ≥ 6.5 ranking is the one that matches the use.
- **Applicability (Bommer et al. 2010, not read; cotton_2006, not read).** These are exclusion criteria applied before ranking: wrong tectonic regime, not peer-reviewed, data not documented, superseded by a later model, period range, functional form, error structure. As I recall them, Bommer et al. (2010) drop a strict Mw/distance range criterion in favour of checking the extrapolation (to check against the paper). The ranges below are from memory, not read; to check against each paper before use.

  | model | data region | superseded by | flag for our use |
  |---|---|---|---|
  | AG20 GLO / SAM | global NGA-Sub, SAM terms | – | – |
  | P20 GLO / SA | global NGA-Sub, SA terms | – | – |
  | K20 GLO / SAM | global NGA-Sub, SAM terms | – | – |
  | M17 | Chile | – | – |
  | M16 | Chile | M17 (same authors) | deprecated in OpenQuake |
  | I17 | Chile | – | site term by site period, not Vs30 |
  | Y97 | global, 1990s | – | rock/soil classes only; old data |
  | Z16 | Japan | – | single region |
  | Z06 | Japan | Z16 (same group) | low τ (Questions 2) |
  | A15 (BC Hydro) | global | AG20 (its NGA-Sub update) | – |
  | S20 | Japan | – | single region |
  | A21 | Colombia–Ecuador | – | single region |
  | AB03 | global, 1990s | – | bias +2.2 (interface); known to overpredict at large Mw (not read) |

- **Effect of a successor screen** (M16, Z06, A15 and AB03 out; then the GM1 rule):

  | class | subset | LLH + EDR | LLH + EDR + abs(bias) |
  |---|---|---|---|
  | interface | all | M17, Z16, AG20 SAM, Y97 | same |
  | interface | Mw ≥ 6.5 | P20 SA, AG20 SAM, Z16, Y97 | P20 SA, AG20 SAM, Z16, K20 SAM |
  | in-slab | all | M17, AG20 SAM, Y97, Z16 | M17, AG20 SAM, Y97, P20 SA |
  | in-slab | Mw ≥ 6.5 | P20 SA, Z16, AG20 SAM, K20 SAM | same |

  - Youngs 1997 stays in three sets even with abs(bias) ranked, although its interface bias is −0.57 (all events). A rank only orders the models; it does not say a model is good enough.
- **"Why downscale or use others, are they applicable?"** It is not clear to me what "downscale" refers to: the adjusted sets (GMM-FIT, GMM-1R) against published models used as they are, or a reduced σ. Pablo to clarify (Question 7).

Questions for Pablo:
4. **Which ranking chooses the sets.** Recommendation: the Mw ≥ 6.5 ranking chooses; the all-events ranking is a check. The large events drive the hazard, and only there do the data's σ and the models' σ agree.
5. **Screen before ranking (Bommer et al. 2010).** Recommendation: exclude a model when a later model from the same authors or group is among the candidates (M16 → M17, Z06 → Z16, A15 → AG20), and AB03. This is one rule with a citation. It answers Questions 1 and 2: M16 and Z06 are out.
6. **A bias limit beside the rank: withdrawn.** I tried it in the trial: keep a model only if the 90 % interval of its bias holds zero at PGA, SA(0.2) and SA(1.0). On the interface, one model passes on all events (Montalva 2017) and one on Mw ≥ 6.5 (AG20 SAM); in-slab, none passes on all events. With hundreds of events the intervals are narrow, and most models are biased at one period at least (Parker SA: +0.35, +0.22, −0.48). Recommendation: no limit; bias enters as the third rank score (Question 3).
7. **Graeme's "downscale".** What is meant: the adjusted sets, or σ?

- **Montalva (after Pablo: "and no Montalva?").** After the screen, Montalva 2017 stays a candidate (Montalva 2016 goes as its earlier version). It is first on all events in both classes (mean rank 2.67 interface, 2.50 in-slab; share in the top four 1.00), with bias −0.05 to +0.04 on the interface and +0.09 to +0.22 in-slab. On Mw ≥ 6.5 it misses the top four:
  - interface: 5th (5.33), just behind Youngs 1997 (5.17); it predicts too high on the large events, −0.28 to −0.36 (about 3–5 standard errors); share in the top four 0.06, place 4–13;
  - in-slab: 8th (8.17), 10 events; bias +0.12 to +0.20 with standard errors of about 0.2.
  - So it is in the sets if Question 4 goes to all events, and out if it goes to Mw ≥ 6.5. The 15 Nov fit65 had it tied fourth on the interface with the 14 GM1 candidates (`config/model.yaml`).
- **Crustal (after Pablo: "consider crustal models too").** GMM_01 scored interface and in-slab only; the crustal sets in `config/model.yaml` are taken from the literature (NGA-West2 four in fit and 1r; Arteta 2023 in csn and arteta; Akkar, Bindi, Boore in gem). Trial `trials/gmm_graeme/crustal_count.py`, not used: with the same screen and crustal kept, the flatfile has 383 crustal records on 52 events (28 with crustal weight 1):
  - Mw 5.0–5.5: 36 events; 5.5–6.0: 10; 6.0–6.5: 1; ≥ 6.5: 5 (Pichilemu 2010 Mw 7.0 and 6.9, normal; the 16 Mar 2014 Mw 6.7 off Iquique; 2004 Mw 6.5 at 35.2° S; San Juan 2021 Mw 6.5);
  - near field: 28 records within 50 km, 126 within 100 km; the five large events have no record within 60 km.
  - That is too little to rank four of eight crustal models on: on Mw ≥ 6.5 a ranking would rest on five events recorded at 60–180 km, and the crustal hazard is set within about 50 km of the faults.
  - The Bommer screen still applies to the crustal candidates: NGA-West2 (global, active crust), Arteta 2023 (northern Andes), Akkar 2014 and Bindi 2014 (Europe and Middle East). None is superseded within the list.

Questions for Pablo (continued):
8. **The crustal sets.** Recommendation: no ranking. Keep the crustal sets from the literature and run the 52 events as a bias check only: bias with its interval and the residual figures, no top four, in gmm-03. A crustal model with bias outside about two standard errors on these events is named in the report, not removed.

Left to do (after Questions 3, 4, 5, 7 and 8): a new run (gmm-03) with the screen and the chosen rule, and the sets under Requests updated.

### Addendum 3 (5 Dec): Montalva 2017 in-slab at the coastal sites
Asked by Pablo: is Montalva 2017 in-slab used inside its validity range at the coastal sites (distance, depth, magnitude), and how does it compare with the other in-slab models near the source? Context: HAZ Requests (GMM, Q4), HAZ_02 Q16 and D-HAZ-13. In haz-07 at Fray Jorge coast (in-slab 1.13 of 1.60 g), "in-slab without Montalva 2017" is −15 %; with the in-slab from 50 km, −20 % together.

Trials, not used (`trials/m17_slab/`; figure `trials/m17_slab/m17_slab_coast.png`: a bias against Rhypo, b hazard by Rhypo at Fray Jorge coast, c PGA 475 yr per model):
- `near.py`: a point-source disaggregation of the is-04 reference in-slab (`is_slab_ref` + `is_nest_ref`) at PGA 475 yr, Vs30 800, truncation 3 σ, per model; outputs `pga475.csv`, `disagg_*.csv`.
  - Rhypo is exact, which is what Montalva 2017, Abrahamson 2015 and Youngs 1997 use. Rrup is Rhypo minus half the rupture side (strasser_etal_2010 p. 944 Table 1).
  - It reproduces HAZ's Montalva 2017 value at Fray Jorge coast (1.87 g).
- `records.py`: the in-slab records of gmm-02 by distance, and each model's bias on the near ones (`near_bias.csv`).
- `medians.py`: the median PGA of each model against distance (`medians.csv`).

**Validity range.** The paper is not read (montalva_2017, no PDF), so its stated range is not known to me. Its data are the Chilean records of Bastías & Montalva (2016, not read), which bastias_2026 extends. So our gmm-02 in-slab records (384 events, Mw 5.0–7.8, hypocentres 12–186 km) are an upper bound of what it was fit to.

- **Where its coastal hazard comes from** (Montalva 2017 alone):

  | site | in-slab PGA 475 yr | Rhypo < 50 km | hypocentre < 50 km | mean Rhypo | mean Mw | mean depth |
  |---|---|---|---|---|---|---|
  | Fray Jorge coast | 1.87 g | 89 % | 97 % | 35 km | 6.1 | 29 km |
  | Huasco coast | 1.52 g | 79 % | 93 % | 41 km | 6.2 | 34 km |
  | Mejillones | 1.03 g | 63 % | 89 % | 48 km | 6.2 | 38 km |
  | Valparaíso | 1.14 g | 59 % | 87 % | 48 km | 6.3 | 34 km |

- **Against its data:**
  - Magnitude is inside the data (Mw 5–6.5 carries 67 % at Fray Jorge coast).
  - Distance and depth are at the edge. No in-slab record lies closer than Rhypo 31 km. Only 54 records on 29 events lie within 60 km (Mw 5.0–6.7). The events with a record within 100 km have hypocentres at 34–96 km (median 65), while the coast's Montalva hazard sits at about 29 km.
  - So at Fray Jorge coast, Montalva 2017 is used mostly at distances and depths where it has few records or none.
- **The model's form** (OpenQuake `montalva_2017.py`; BC Hydro form, abrahamson_2015 not read). At PGA the slope of ln PGA against ln(Rhypo + 10 e^{0.4(M−6)}) is θ2 + θ14 = −2.48 at Mw 7.2, against −1.75 for Abrahamson 2015. With almost no anelastic term (θ6 −0.0004 against −0.0012), the median climbs fastest of all models as Rhypo shortens. Above Mw 7.2 its magnitude scaling flattens. So it is the highest model for close, moderate events and not for large ones.
- **Medians** (PGA g, Vs30 800, site above the source):

  | scenario | M17 | P20 SA | Z16 | K20 SAM | AG20 SAM | I17 | A15 | Y97 |
  |---|---|---|---|---|---|---|---|---|
  | Mw 6.0, depth 50, Rhypo 50 | 0.24 | 0.17 | 0.13 | 0.10 | 0.15 | 0.11 | 0.08 | 0.11 |
  | Mw 7.0, depth 30, Rhypo 30 | 1.46 | 0.83 | 1.00 | 0.85 | 0.69 | 0.51 | 0.42 | 0.35 |
  | Mw 7.0, depth 50, Rhypo 50 | 0.66 | 0.82 | 0.54 | 0.49 | 0.57 | 0.32 | 0.27 | 0.25 |
  | Mw 7.5, depth 50, Rhypo 50 | 0.65 | 1.44 | 0.98 | 0.97 | 1.18 | 0.54 | 0.49 | 0.36 |
  | Mw 7.0, depth 30, Rhypo 104 | 0.13 | 0.10 | 0.09 | 0.08 | 0.05 | 0.07 | 0.06 | 0.08 |

- **Against the near-source records** (PGA bias, ln(obs/pred); negative: the model predicts too high; ± one standard error):

  | records | events | M17 | Y97 | Z16 | I17 | AG20 SAM | P20 SA | A15 | K20 SAM |
  |---|---|---|---|---|---|---|---|---|---|
  | Rhypo < 60 km | 29 | **−0.63 ± 0.20** | −0.01 ± 0.23 | +0.06 ± 0.24 | −0.17 ± 0.20 | +0.36 ± 0.23 | +0.43 ± 0.22 | +0.52 ± 0.19 | +0.68 ± 0.22 |
  | hypocentre < 50 km | 36 | −0.47 ± 0.17 | −0.59 ± 0.19 | −0.28 ± 0.19 | −0.47 ± 0.18 | +0.46 ± 0.19 | +0.46 ± 0.18 | +0.25 ± 0.17 | +0.43 ± 0.18 |
  | Rhypo < 100 km | 117 | −0.07 ± 0.08 | +0.14 ± 0.08 | +0.10 ± 0.08 | −0.03 ± 0.07 | +0.61 ± 0.08 | +0.66 ± 0.08 | +0.75 ± 0.07 | +0.86 ± 0.08 |

  - Within 100 km Montalva 2017 fits the records, and the NGA-Sub models and Abrahamson 2015 predict 1.8–2.4 × too low.
  - Within 60 km, the range the coast's hazard comes from, Montalva 2017 predicts about 1.9 × too high (e^0.63). Youngs 1997, Zhao 2016 and Idini 2017 fit those records within one standard error.
  - The records are few (29 events), and none is closer than 31 km.
- **In-slab PGA 475 yr per model** (point-source trial; the haz runs are the reference):

  | model | Fray Jorge coast | Huasco coast | Mejillones | Valparaíso |
  |---|---|---|---|---|
  | M17 | 1.87 | 1.52 | 1.03 | 1.14 |
  | P20 SA | 1.19 | 1.17 | 0.80 | 0.90 |
  | Z16 | 0.86 | 0.77 | 0.54 | 0.60 |
  | AG20 SAM | 0.81 | 0.80 | 0.57 | 0.62 |
  | Y97 | 0.76 | 0.69 | 0.54 | 0.58 |
  | K20 SAM | 0.74 | 0.70 | 0.49 | 0.55 |
  | I17 | 0.54 | 0.50 | 0.37 | 0.41 |
  | A15 | 0.47 | 0.44 | 0.32 | 0.36 |
  | fit (M17, A15, AG20 SAM, Y97) | 1.14 | 0.97 | 0.67 | 0.75 |

  - The models that fit the records within 60 km (Y97, Z16, I17) give 0.54–0.86 g at Fray Jorge coast. Montalva 2017 gives 1.87 g.
  - With Montalva 2017 the hazard at Fray Jorge coast is 89 % from Rhypo < 50 km. With P20 SA and AG20 SAM it is only 34–36 %, and their hazard comes from Mw 7–8.5 at 50–100 km.
- **The link with the sources above 50 km (Q-90).** 97 % of Montalva 2017's hazard at Fray Jorge coast comes from in-slab hypocentres shallower than 50 km. That is why the two levers in haz-07 overlap. Cutting the sources removes the distances where Montalva 2017 is highest; removing Montalva 2017 removes the model that rises most at those distances.

Question for Pablo:
9. **Montalva 2017 in the in-slab sets.**
   - At the coast it is used at the edge of its data: 59–89 % of its hazard comes from Rhypo < 50 km and 87–97 % from hypocentres above 50 km, where the records are few.
   - On the closest records (Rhypo < 60 km, 29 events) it predicts about 1.9 × too high, while Youngs 1997, Zhao 2016 and Idini 2017 fit them.
   - Recommendation: take Montalva 2017 out of the in-slab sets and keep it in the interface sets.
   - The reason is the Bommer et al. (2010, not read) applicability step: the model is not supported by data at the distances that control the hazard where it matters most. It is still the best model on the in-slab records overall, which are mostly at Rhypo > 100 km.
   - Decide this together with Q-90 (the sources above 50 km), as HAZ asks, because the two remove the same hazard.
   - The CSN set gives it 0.34 in-slab (bravo_2026 Table 27, p. 105), but the CSN's in-slab sources start at 50 km, so the CSN never uses it at these distances.

Defaults taken:
- The disaggregation is a point-source trial (Rrup approximated for the Rrup models), not an OpenQuake run. It matches HAZ's Montalva 2017 value at Fray Jorge coast (1.87 g); HAZ's runs remain the reference.
- Sites: the two coastal maxima of haz-05, plus Mejillones and Valparaíso (approximate centre, −71.62, −33.05).

Missing papers: montalva_2017 (its data range and stated validity), bastias_montalva_2016 (not in REFERENCES), abrahamson_2015, bommer_2010.


## Brief GMM_02 (5 Dec): Contreras & Boroschek (2015), and the sets chosen on the residuals

**Kind:** a new run `gmm-03` (`runs/gmm/gmm-03/`) and a report. `config/model.yaml` is not changed; the sets go under Requests.

**Why (Pablo, 5 Dec):** the hazard needs two sets: the exact set the CSN used, and the best set we fit. "Podemos hacer el fit por log-likelihood y cuál fitea más, pero al mismo tiempo hay que revisar los residuales, hay que revisar los bias, hay que revisarlo todo." Implement Contreras & Boroschek "independiente si está en referencia o no". A rigorous between-event and within-event bias analysis of all models, at least the best ranked, across magnitudes; then the best 4, 3 or 2 for each zone.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/DECISIONS.md` (Ground motion, D-GMM-*, D-HAZ-10 to D-HAZ-13); this file, Report GMM_01 and its Addenda 1–3 (your gmm-02 work, Questions 3–9 still open); `orchestration/HAZ.md` Requests (GMM) and Q16; `docs/methods/CSN_COMPARISON.md`; bravo_2026 Table 27 (p. 105), the CSN's models and weights per source type.

**Part A. Contreras & Boroschek (2015).**
- The paper: ACHISINA XI Congreso Chileno de Sismología e Ingeniería Sísmica, paper 188, on boroschek.com (3.75 MB). Download it only if Pablo's prompt to you says the download is approved; otherwise do Parts B–D without it and list it under Requests. Save it as `refs/contreras_boroschek_2015.pdf` and add it to `docs/REFERENCES.md`.
- Implement it as an OpenQuake GSIM class in the repo, next to any other local model (find where; if none, `src/psha9/gmm/`), for the source types the paper covers (interface and in-slab), with its σ as published. Every coefficient with its table and page.
- Test: medians and σ against the paper's own values or figures at several scenarios (a test file in `tests/`). Periods outside the paper's range (it stops at about 2 s): say what the class does there; do not extrapolate silently.
- A congress paper, not peer reviewed: it enters the `csn` set because the CSN uses it; it is also scored with the other candidates in Part C, flagged as such.

**Part B. The `csn` set, exactly as the CSN.** From bravo_2026 Table 27: every model, its version and options (region, saturation, site term) and its weight, per source type (interface, in-slab, crustal), checked page by page. Where OpenQuake's implementation differs from the paper the CSN cites, say so. Where we differ from the CSN in site condition (Vs30 800 against their 900), state it; do not change it.

**Part C. The residuals of every candidate, before the choice.**
- Records: the gmm-02 flatfile (final catalogue). Candidates: the 16 of gmm-02 plus Contreras & Boroschek 2015, all scored; the successor screen of Question 5 shown as a column, not applied.
- Decomposition, per class and period (PGA, SA 0.1, 0.2, 0.5, 1.0, 2.0 s): r = c + δB + δS2S + δWS by mixed effects (Al Atik et al. 2010; Abrahamson & Youngs 1992): the bias c with its standard error; the event terms δB; the station terms δS2S where stations repeat; the within-event δWS. τ, φ, φSS of the data against the model's own.
- Trends, each as a binned mean with its interval and a fitted slope with its interval:
  - δB against Mw (bands 5.0–5.5, 5.5–6.0, 6.0–6.5, 6.5–7.0, 7.0–7.5, ≥ 7.5) and against hypocentral depth;
  - δWS against distance (Rrup and Rhypo, with the near-source bins below 60 km apart) per Mw band, and against Vs30;
  - the normalised residuals against N(0, 1).
- Scores: LLH (Scherbaum et al. 2009), EDR (Kale & Akkar 2013) and |c|, for the subsets all events, Mw ≥ 6.0 and Mw ≥ 6.5, with bootstrap over events.
- Addendum 3's near-source result (Montalva 2017 in-slab) goes into this frame, not apart.
- Crustal: the same decomposition on the 52 events as a bias check (Question 8); no ranking unless the data allow it; say so.

**Part D. The choice, per zone (interface, in-slab; crustal if the data allow).**
- Propose one written rule, the same for every zone: the models whose scores cannot be told apart from the best (by the bootstrap) and that show no bias or trend beyond a stated limit over the magnitudes and distances that drive the hazard (Mw ≥ 6.5; the near-source bins), at the periods we will map. The number per zone (2, 3 or 4) follows from the rule, not set in advance.
- State how Questions 3–7 and 9 are answered by the rule, and where the rule needs Pablo.
- Weights: equal within the set unless the rule gives a reason; state it.
- Hazard check: the chosen sets and `csn` against haz-07's set `fit` at the 25 sites, by reweighting or a short HAZ-style job on this machine (rs1 only if needed; never rs28).

**Downloads:** Contreras & Boroschek 2015 as in Part A. Other papers not held (Al Atik et al. 2010; Bommer et al. 2010; Cotton et al. 2006; Montalva et al. 2017; Abrahamson et al. 2016; Bastías & Montalva 2016): list them under Requests and mark claims from them "not read".

**Questions for Pablo:** at the end, one: the sets per zone, with one table (models × scores × bias × trends per Mw band), the figures, and your recommendation. Everything else is a default, listed.

**Out of scope:** truncation (Q-31), the site model, sources.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/GMM.md`."

## Report GMM_02 (5 Dec)

### Done
- **Part A.** C&B 2015 downloaded (`refs/contreras_boroschek_2015.pdf`, 12 pp.) and added to `docs/REFERENCES.md`.
  - It is now an OpenQuake GSIM, `src/psha9/gmm/gsims.py`, with two classes: `ContrerasBoroschek2015SInter` and `ContrerasBoroschek2015SSlab`.
  - Equation: eq. 1 (contreras_boroschek_2015 p. 7), log10 Y = C1 + C2 Mw + C3 H + C4 R − g log10 R + C5 Z, with R = √(Rrup² + Δ²), Δ = C6·10^(C7 Mw) and g = C8 + C9 Mw.
  - Distance: Rrup for Mw ≥ 6 and Rhypo below (p. 4).
  - Site term: Z = 0 (rock) for Vs30 ≥ 900, else soil (D.S. 61, p. 7).
  - Coefficients: the large and small sets split at Mw 6.5 (Tables 1–4, p. 8). σ is total, as published, converted from log10 to ln.
  - Periods: the tables cover PGA and 0.04–2 s. In between, the class interpolates in log period. Outside (SA 3 s, SA 0.02 s) it raises an error, so nothing is extrapolated silently.
  - Tests (`tests/test_gsims.py`, 11 pass):
    - eq. 1 by hand for two scenarios;
    - readings from Fig. 6 (interface M8.8, H 30 km; PGA, SA 0.4, 1.0 and 2.0 s at 20 and 600 km; rock and soil; within 20 %);
    - readings from Fig. 9 (in-slab M8, H 75 km);
    - the magnitude split, Rhypo below Mw 6, the Vs30 800/900 factor and the period range.
  - One paper inconsistency: in Fig. 9 the interface curve reads 10–20 % above eq. 1 near the source, while Fig. 6 matches eq. 1. The interface tests use Fig. 6.
- **Part B.** The `csn` set as bravo_2026 Table 27 (p. 105) gives it:

  | source | models (OQ class) | weights |
  |---|---|---|
  | interface | CB15, Idini 2017 (`IdiniEtAl2017SInter`), Montalva 2017 (`MontalvaEtAl2017SInter`), Youngs 1997 (`YoungsEtAl1997SInter`), Zhao 2016 (`ZhaoEtAl2016SInter`) | 0.2 each |
  | in-slab | CB15, Montalva 2017, Youngs 1997 | 0.34 / 0.34 / 0.32 |
  | crustal | Arteta 2023 | 1.0 |

  - The report gives no versions or options; the defaults taken are listed below.
  - Where OpenQuake or our site condition could differ, at our Vs30 800 against their 900:
    - Idini: soil class sI at both 800 and 900, so no difference.
    - Youngs: rock above 760, so no difference.
    - Zhao 2016: site class I above 600, so no difference.
    - Montalva 2017: backarc False; the site term is continuous in Vs30, so there is a small difference.
    - Arteta 2023: which version the CSN used (Vs30 or HVSR) is not stated. We use `ArtetaEtAl2023_Vs30`.
    - **CB15: our 800 is soil by its own rule, where the CSN's 900 is rock.** That raises the median by 10^C5, about ×1.6–2.2. This is the one large 800/900 difference. It is stated here and not changed.
  - Residual bias of CB15 under its own rule against all sites taken as rock (ln):
    - interface, all events: PGA −0.81 against −0.24; SA 1.0 s −0.46 against +0.09;
    - interface, Mw ≥ 6.5: PGA −0.33 against +0.30;
    - in-slab, all events: PGA −0.60 against −0.06.
    - 84–89 % of the records are soil by its rule.
- **Part C.** Run gmm-03:
  - Data: 17 candidates (the 16 of gmm-02 plus CB15). Interface 529 events / 5292 records; in-slab 384 / 4968; crustal 52 / 383.
  - Decomposition: crossed event and station terms by EM, giving c ± se, τ, φS2S and φSS against the model's own.
  - Trends: c + δB per Mw band; δB against depth; δWS against Rrup and Rhypo per Mw band and against Vs30; z against N(0,1).
  - Scores: LLH, EDR and |c| on all events, Mw ≥ 6.0 and Mw ≥ 6.5, with 1000 event-bootstrap resamples. p_best is the share of resamples where a model ranks at least as well as the best.
  - The successor and congress flags are columns only.
  - Main results:
    - **Interface, Mw ≥ 6.5 (37 events).** Ranked first is Z06 (p_best 1.0, a superseded model), then M16, P20_SA, AG20_SAM and Z16. M17 is 9th with bias −0.33/−0.29/−0.36 (PGA / SA 0.2 / SA 1.0), so it predicts too high. CB15 is 13th (−0.36/−0.51/−0.19); I17 −0.67/−0.73/−0.29; Y97 −0.38/−0.32/−0.42.
    - **In-slab, Mw ≥ 6.5 (10 events).** Ranked first is P20_SA (p_best 1.0), then Z16 (0.27); M17 is 7th.
    - **Near source (< 60 km) fits the same frame as Addendum 3.**
      - In-slab (29 events): M17 is the most biased near the source, at −0.63 / −0.61 / −0.77. P20_SA (+0.43/+0.07/−0.22) and Z16 (+0.06/−0.30/−0.46) are inside or close to the noise.
      - Interface (190 events): at SA 1.0 s every model predicts too high (−0.17 to −0.75), and every set is at about −0.35 to −0.40. This is common to all models, so it is a limitation, not a selector.
    - **σ.**
      - Interface, all events: the data give τ 0.49–0.63, φS2S 0.48–0.55, φSS 0.40–0.45 and σ 0.84–0.92, against model σ 0.66–0.88, and z_sd 1.07–1.56.
      - Interface, Mw ≥ 6.5: data σ 0.70–0.78, about equal to the models' (z_sd 0.9–1.1).
      - Crustal: data σ 0.92–0.98 against model σ 0.56–0.88.
    - **Trends.**
      - δB against depth (interface): about +0.03 per km.
      - δWS against ln Rhypo, Mw 6.5–9.5: P20_SA −0.12, AG20_SAM −0.02, Z16 +0.14.
    - **Crustal (52 events, 5 with Mw ≥ 6.5): no ranking.** Bias with 90 % interval:

      | model | PGA | SA 0.2 s | SA 1.0 s |
      |---|---|---|---|
      | A23 | +0.12 ± 0.17 | +0.06 ± 0.15 | −0.04 ± 0.16 |
      | CY14 | +0.17 | +0.33 | −0.07 |
      | ASK14 | +0.32 | +0.45 | −0.04 |
      | CB14 | +0.20 | +0.42 | −0.08 |
      | BSSA14 | +0.49 | +0.56 | +0.10 |
      | B14 | +0.71 | +0.77 | +0.10 |
      | AK14 | +0.83 | +0.98 | +0.04 |

      The NGA-West2 models predict too low at SA 0.2 s on these small events.
- **Part D.** The rule, written once for every zone:
  - **R1 (screen).** The Cotton 2006 criteria 2 (not peer reviewed) and 4 (superseded), as the CSN applies them (bravo_2026 p. 88; cotton_2006 not read), and one regional version per model family:
    - M16, Z06 and A15 are out as superseded;
    - the _GLO versions are out because the _SAM/_SA versions are kept;
    - CB15 is out of the fit set as a congress paper but stays in `csn`.
  - **R2 (scores).** On Mw ≥ 6.5, at the mapped periods (PGA, SA 0.2, SA 1.0), keep the models with p_best ≥ 0.05 on the mean rank of LLH, EDR and |c|.
  - **R3 (bias).** The equal-weight set must have its 90 % bias interval containing zero on Mw ≥ 6.5 and on the Mw bands ≥ 6.5, at each mapped period. The near-source bins are reported, not used to choose, because the interface SA 1.0 s bias is common to every model.
  - **Result.** Interface {P20_SA, AG20_SAM, Z16}; in-slab {P20_SA, Z16}, with equal weights (no reason found for others). Crustal: no ranking; the literature sets are kept.
  - **Hazard check.** Three local jobs on the haz-07 reference source paths (if-06 margin, is-04 reference, cr-21 reference) at the 25 sites, every candidate once. The sets were then read out as weighted means of curves, and compared with haz-07 `fit` (ratio, 475 yr; median over the sites, then the range):

    | set | PGA | SA 0.2 s | SA 1.0 s |
    |---|---|---|---|
    | proposed, total | 1.10 (0.99–1.55) | 1.14 (0.99–1.53) | 1.03 (0.93–1.08) |
    | proposed, interface family | 1.03 (0.75–1.10) | 1.05 | 1.00 |
    | proposed, in-slab family | 1.19 (0.97–1.57) | 1.28 (1.00–1.58) | 0.93 |
    | fit65, total | 1.11 (1.00–1.43) | 1.13 | 1.07 |
    | csn with NGA crustal | 1.00 (0.91–1.06) | 1.08 (0.93–1.27) | 1.05 (0.99–1.23) |
    | csn (A23 crustal) | 1.02, up to 13× in the south | up to 19× | up to 10× |

    - At 2475 yr the pattern is the same: proposed 1.16 / 1.14 / 1.12.
    - The largest rises with proposed are at the in-slab-dominated sites: Calama, Arica, and Santiago centro and Peñalolén.
    - **The csn set's crustal model A23** gives 0.57–0.82 g at 475 yr PGA at Concepción, Valdivia, Pucón, Puerto Montt, Punta Arenas and Puerto Williams, where the NGA-West2 models give 0.05–0.33 g.
      - Three effects add up: σ 0.88 against 0.63 for ASK14; no magnitude saturation (M 8.5 at 5 km: 0.66 g against 0.43 g); and slow distance decay at large magnitude (M 8 at 100 km: 0.13 g against 0.06 g).
      - The large southern fault sources (LOFS, Magallanes) bring all three into play.
      - The crustal data (Mw ≤ 7) cannot test this. It is a property of A23 used outside its data, not of our sources; arteta_2023 is not read, so its stated validity range is not checked.

### Outputs
- `runs/gmm/gmm-03/`:
  - `records`, `residuals_{interface,inslab,crustal}.csv.gz`, `terms_*.csv.gz`;
  - `stats.csv`, `trends.csv`, `trends_bins.csv`, `scores.csv`, `boot.csv`;
  - `model_table.csv` (everything per class, subset, model and period, with the flags);
  - `run.yaml`, and the log `runs/gmm/gmm-03.log`.
- Code:
  - new: `src/psha9/gmm/gsims.py`, `decomp.py`, `plots.py`;
  - changed: `records.py` (crustal class, rx/ry0), `residuals.py` (station column, CB15 import), `run.py`;
  - `config/gmm.yaml` (run gmm-03, six periods, crustal block, CB15 entries, flags);
  - tests: `tests/test_gsims.py` and `tests/test_gmm.py`, 23 pass.
- Trial, not used, in `trials/gmm_sets/`:
  - `rule.py` → `screened_boot.csv`;
  - `sets.py` → `set_bias.csv`;
  - `jobs/{if,is,cr}`, `run.py`, `readout.py` → `hazard_sets.csv`, `hazard_ratios.csv`; OQ calcs 764 (cr), 766 (is), 767 (if);
  - `decision.py` → `decision.png`.

### Figures to look at
- `trials/gmm_sets/decision.png`: the decision figure.
  - Top: set bias per Mw band and near source for fit, fit65, proposed and csn.
  - Bottom: the hazard of each set over haz-07 `fit` at the 25 sites.
- `runs/gmm/gmm-03/figs/` (per class):
  - `ranks_*`: mean rank with its interval and p_best;
  - `bias_*`: bias with 90 % interval on three subsets, plus near source;
  - `bias_mw_*`, `db_depth_*`, `dws_rrup_*`, `dws_rhypo_*`, `dws_vs30_*`, `sigma_*`, `z_*`.
  - Compare `ranks_interface.png` and `bias_interface.png` with gmm-02's equivalents: the ranking on Mw ≥ 6.5 now also uses |c|.

### Decisions with Pablo
- "Podemos hacer el fit por log-likelihood y cuál fitea más, pero al mismo tiempo hay que revisar los residuales, hay que revisar los bias, hay que revisarlo todo." Done as rules R2 and R3 above.
- Contreras & Boroschek implemented "independiente si está en referencia o no": in `csn`, scored, flagged ‡.
- "Baja cualquier paper o documento que necesites": only C&B 2015 was downloaded; see Requests.

### Defaults taken
- Crossed random effects fitted by EM with conditional variances. The se of c is 1/√Σ nₑ/(φS2S² + φSS² + nₑτ²), with event-bootstrap intervals for the scores.
- |c| inside the bootstrap: a GLS mean with τ and φ fixed at the full-sample values.
- Crustal rx and ry0: a planar surface from the hypocentre and the mechanism's strike (strike taken modulo 360); without a strike, rx = −rjb and ry0 = rjb.
- z1pt0 and z2pt5 at −999 (OQ computes them from Vs30).
- CB15 site term by its own rule (Vs30 < 900 is soil), as published; the all-rock bracket is in Part B.
- Common records limited by I17's site parameters, as in gmm-02. The w1 subset of gmm-02 was dropped (replaced by the Mw bands).
- Hazard check: one local job per family on the haz-07 reference source branch, not the full source tree. The set curves are weighted means of single-model curves.
- The first launch of the trial hung (the script had no main guard, so the workers re-ran it). Its 16 stale "submitted" entries (calcs 745–760) were deleted from the OQ database.
- The csn interface/in-slab sets were also read with NGA crustal (`csn_nga_crustal`) to separate A23's effect.
- Cotton 2006, Al Atik 2010, Abrahamson & Youngs 1992, Montalva 2017 and arteta_2023 were not downloaded, so claims from them are marked not read.

### Questions for Pablo
1. **The sets per zone.** Recommendation:
   - interface {P20_SA, AG20_SAM, Z16}, 1/3 each;
   - in-slab {P20_SA, Z16}, 1/2 each;
   - crustal: the four NGA-West2 models at 1/4, as now. No ranking: 52 events, 5 with Mw ≥ 6.5.
   - `csn` kept exactly as Table 27 as the second set.

   | zone | model | mean rank Mw ≥ 6.5 (screened) | p_best | bias PGA / SA 0.2 / SA 1.0, Mw ≥ 6.5 | bias PGA per band 6.5–7.0 / 7.0–7.5 / ≥ 7.5 |
   |---|---|---|---|---|---|
   | interface | P20_SA | 2.00 | 1.00 | +0.05 / +0.06 / −0.16 | +0.22 / +0.12 / −0.05 |
   | interface | AG20_SAM | 3.11 | 0.14 | +0.07 / +0.06 / −0.03 | +0.24 / +0.13 / −0.12 |
   | interface | Z16 | 3.33 | 0.25 | +0.02 / −0.17 / +0.20 | −0.01 / −0.05 / +0.10 |
   | interface | K20_SAM (out) | 4.78 | 0.03 | +0.18 / +0.24 / −0.01 | +0.44 / +0.14 / +0.03 |
   | interface | M17 (out) | 5.44 | 0.04 | −0.33 / −0.29 / −0.36 | −0.23 / −0.40 / −0.23 |
   | interface | Y97 (out) | 5.67 | 0.03 | −0.38 / −0.32 / −0.42 | −0.38 / −0.45 / −0.32 |
   | in-slab | P20_SA | 1.89 | 1.00 | +0.03 / −0.08 / −0.16 | +0.09 / – / – |
   | in-slab | Z16 | 2.22 | 0.17 | +0.02 / −0.10 / −0.18 | −0.03 / – / – |
   | in-slab | AG20_SAM (out) | 4.89 | 0.00 | +0.37 / +0.29 / −0.19 | +0.38 / – / – |
   | in-slab | M17 (out) | 5.67 | 0.01 | +0.20 / +0.20 / +0.11; near source −0.63 / −0.61 / −0.77 | +0.05 / – / – |

   - Set bias on Mw ≥ 6.5 (90 % interval):
     - proposed interface +0.05 ± 0.13 / −0.02 ± 0.14 / 0.00 ± 0.10;
     - proposed in-slab +0.03 ± 0.16 / −0.09 ± 0.16 / −0.17 ± 0.18;
     - haz-07 `fit` interface −0.16 / −0.18 / −0.15 (predicts too high);
     - csn interface −0.34 / −0.41 / −0.21.
   - Hazard change against `fit`: median +10 % PGA, +14 % SA 0.2 s, +3 % SA 1.0 s at 475 yr; up to +55 % at Calama, from the in-slab family.
   - Figure: `trials/gmm_sets/decision.png`.
   - How the open questions are answered:
     - Q3 yes, |c| is a score;
     - Q4 Mw ≥ 6.5 chooses;
     - Q5 the screen is applied in D, not in C;
     - Q6 replaced by the set-level bias test;
     - Q9 Montalva 2017 in-slab is out, by score and by the near-source bias;
     - Q1 and Q2 follow from the screen;
     - Q8 crustal has no ranking;
     - Q7 (Graeme's "downscale") stays open: not decided by this rule.
   - Separately, for HAZ to know: `csn` with A23 multiplies the southern hazard by up to 13–19 times (see Part D).

### Requests for other sessions
- **HAZ / orchestrator.** `config/model.yaml`:
  - a set `proposed`: interface P20_SA, AG20_SAM, Z16 at 1/3; in-slab P20_SA, Z16 at 1/2; crustal NGA-West2 at 1/4;
  - a set `csn`, exactly as Table 27, including CB15 and the unequal in-slab weights 0.34 / 0.34 / 0.32.
  - `sets.py` handles equal weights only, so it needs exact weights.
- **HAZ.** OQ jobs that use CB15 must import `psha9.gmm.gsims` before the engine starts: an in-process launcher, as in `trials/gmm_sets/run.py`, with an `if __name__ == "__main__"` guard. The readout must import it too.
- **HAZ.** A23 in the csn crustal set dominates the southern hazard: up to 0.8 g PGA at 475 yr where NGA-West2 gives 0.05–0.33 g. Show it, and keep it apart from the subduction comparison.
- **Papers to obtain:** Al Atik et al. 2010; Abrahamson & Youngs 1992; Bommer et al. 2010; Cotton et al. 2006; Montalva et al. 2017; Abrahamson et al. 2016; Bastías & Montalva 2016; Arteta et al. 2023 (its validity range in magnitude and distance).

### Learnings
- OQ trial jobs run in-process with processpool need an `if __name__ == "__main__"` guard. Without it each spawned worker re-runs the script and submits another job, and they all hang in "submitted".
- OQ refuses `sites_csv` together with `site_model_file`; use the site model alone.
- A custom GSIM must also be imported to read a datastore that names it.
- CB15's site rule makes Vs30 800 soil (×1.6–2.2). Rock/soil labels in the CSN's `Intensity.csv` do not follow Vs30.
- A23 has no magnitude saturation and σ 0.88: above the data (Mw > 7) it diverges from NGA-West2.

### Left to do
- Pablo's answer to Question 1, then the sets go in `config/model.yaml` (orchestrator) and a HAZ run.
- The papers under Requests; the "not read" claims are then checked.

### Addendum 1 (5 Dec): in-slab chosen on Mw ≥ 6.0
- Pablo asked whether the in-slab set changes if it is chosen on Mw ≥ 6.0. In-slab events are smaller but can be destructive, and Mw ≥ 6.5 has only 10 events against 36 for Mw ≥ 6.0.
- Trial, not used: `trials/gmm_sets/inslab_m60.py`.
- **R2 on Mw ≥ 6.0** (screened, p_best):
  - kept: Z16 1.00, P20_SA 0.23, I17 0.06;
  - out: Y97 0.01, and M17 0.00 (bias +0.23 / +0.22 / +0.42, so it predicts too low on these events).
  - **Montalva does not come back.**
- **R3**, set bias on Mw ≥ 6.0 (PGA / SA 0.2 / SA 1.0, 90 %):
  - {Z16, P20_SA, I17}: −0.04 ± 0.12 / **−0.15 ± 0.12** / −0.04 ± 0.09. It fails at SA 0.2 s: I17 predicts too high (−0.42 at SA 0.2 s).
  - {Z16, P20_SA}: +0.10 ± 0.12 / −0.01 ± 0.12 / +0.02 ± 0.09. It passes, and also on Mw 6.0–6.5 and Mw ≥ 6.5.
- **The same set results**: in-slab {P20_SA, Z16}, whether chosen on Mw ≥ 6.0 or on Mw ≥ 6.5. This needs one addition to the rule: when the set fails R3, drop the kept model with the lowest p_best and test again.
- In-slab hazard over `fit`, 475 yr, median (range) over the 25 sites:
  - {Z16, P20_SA}: PGA 1.19 (0.97–1.57), SA 0.2 s 1.28, SA 1.0 s 0.93;
  - {Z16, P20_SA, I17}, had it passed: PGA 1.07 (0.84–1.40), SA 0.2 s 1.13, SA 1.0 s 0.86.

### Addendum 2 (5 Dec): proposed read out of haz-07, and the two trees for the model
- haz-07 ran every model once on the full trees, so the proposed sets can be read straight out of its jobs (`post.pick`).
  - Trial, not used: `trials/gmm_sets/haz07_proposed.py` → `haz07_proposed.csv`.
  - The `fit` column reproduces haz-07 `tables/hazard.csv`.
  - These numbers replace the local single-branch check of Part D, which ran 10–15 % below the full-tree mean.
- PGA 475 yr, mean, all three families, fit → proposed:
  - Fray Jorge coast 1.61 → 1.49; Huasco coast 1.47 → 1.51; La Serena 1.03 → 1.22;
  - Calama 0.60 → 0.92; Arica 0.51 → 0.67; Santiago centro 0.50 → 0.67; Concepción 0.90 → 0.90;
  - the highest value across the 25 sites goes from 1.61 to 1.51.
  - Interface alone changes by −5 to +7 %. The rises are in-slab, inland (P20_SA replacing A15 and Y97). The coastal drop comes from removing Montalva.
- **Pablo (5 Dec):** "this is more reasonable, way more reasonable"; wrap up the proposed tree and make sure the CSN tree is the same as the CSN's.
- **Request to the orchestrator / HAZ: the two trees for `config/model.yaml`.**
  ```yaml
  proposed:
    interface: {ParkerEtAl2020SInter (region SA, saturation_region SA_S): 1/3, AbrahamsonGulerce2020SInter (region SAM): 1/3, ZhaoEtAl2016SInter: 1/3}
    inslab: {ParkerEtAl2020SSlab (region SA, saturation_region SA_S): 1/2, ZhaoEtAl2016SSlab: 1/2}
    crustal: {AbrahamsonEtAl2014: 1/4, BooreEtAl2014: 1/4, CampbellBozorgnia2014: 1/4, ChiouYoungs2014: 1/4}
  csn:   # bravo_2026 Table 27, p. 105, exact
    interface: {ContrerasBoroschek2015SInter: 0.2, IdiniEtAl2017SInter: 0.2, MontalvaEtAl2017SInter: 0.2, YoungsEtAl1997SInter: 0.2, ZhaoEtAl2016SInter: 0.2}
    inslab: {ContrerasBoroschek2015SSlab: 0.34, MontalvaEtAl2017SSlab: 0.34, YoungsEtAl1997SSlab: 0.32}
    crustal: {ArtetaEtAl2023_Vs30: 1.0}
  ```
  - The present `csn` in `config/model.yaml` lacks CB15 and has equal weights. It should be renamed (for example `csn_no_cb15`) or replaced.
  - Three things HAZ needs:
    1. `gmm/sets.py` must accept per-model weights;
    2. the job launcher must import `psha9.gmm.gsims` before the engine starts, on this machine and on rs1 (the repo there must have `src/psha9/gmm/gsims.py`), with an `if __name__ == "__main__"` guard;
    3. the readout must import it too.
  - CB15 at Vs30 800 is soil by its own rule (Part B). A23 needs the D-GMM-03 flag in the south.

### Addendum 3 (5 Dec): Parker 2020, SA_N against SA_S
- OpenQuake's Parker 2020 has two South America saturation regions, `SA_N` and `SA_S`. All our sets use `SA_S` for the whole margin, carried over from psha_chile8.
- What the choice changes in the median (SA_S over SA_N, OQ 3.26 coefficients):
  - **in-slab: 2.1–2.3× at PGA, 1.9–2.0× at SA 0.2 s, about 1.0 at SA 1.0 s** (c0slab 9.99 against 9.25 at PGA; Mb 7.25 against 7.30);
  - interface: 1.00–1.01 (the larger c0 is offset by Mb 8.6 against 8.5).
- The gmm-03 residuals support SA_S for our records: P20_SA in-slab bias on Mw ≥ 6.5 is +0.03 / −0.08 / −0.16. With SA_N the medians would be about ln 2.1 ≈ 0.75 lower, so the model would predict far too low (bias about +0.8).
- Where the paper puts the north–south boundary, and which region Chile belongs to, is not read: parker_2020 is not held. Add it to the papers under Requests.
- If the paper assigns northern Chile to SA_N, P20_SA in-slab would drop by about half at PGA there. That is against our residuals, so it should be checked against the paper before the sets are final.
- **Resolved (5 Dec, paper read).** The PEER Report 2020/03 is now held (`refs/parker_2020.pdf`, added to `docs/REFERENCES.md`).
  - Intraslab: earthquakes in the southern part of South America, "namely, Chile", have larger short-period motions than those in the northern section, given as Ecuador and Colombia. The model therefore carries separate sub-regional constants (parker_2020 p. 31).
  - Interface: the south constant is set from 13 events, and the north one (2 events) is matched to it below mc (p. 32). The two in-slab constants converge above about 0.2 s (p. 32).
  - mc: interface SA_N 8.5 / SA_S 8.6; intraslab 7.30 / 7.25 (Table 4.1, p. 26).
  - **Chile is SA_S, so our setting is correct for the whole margin.** The exact boundary, including where Peru falls, is not given in these passages (it follows Campbell 2020, not read). It does not matter for our model, which lies entirely in Chile.

### Addendum 4 (5 Dec): the two trees set up for the next runs; the crustal model of the CSN
- **Pablo (5 Dec):** "We can set up on giving these proposed models, and then also use the CSN exact models. But just make a point on the crustal … the A23 model is horrible because of the decay … creates huge hazard very far away of the faults, which is not reality … the next runs we're gonna build with this new improved branches."
- **Done.**
  - `config/model.yaml`: two new sets.
    - `proposed`: interface P20_SA (SA, SA_S), AG20_SAM, Z16 at 1/3; in-slab P20_SA (SA, SA_S), Z16 at 1/2; crustal the four NGA-West2 models.
    - `csn_exact`: bravo_2026 Table 27 with CB15 and the table's weights (interface 0.2 × 5; in-slab 0.34 / 0.34 / 0.32; crustal A23 1.0).
    - `model: fit`, `csn` and `hazard.yaml` `gmm_union` are not changed. Switching the model and the union is for the orchestrator and HAZ, so that nothing running now changes underneath.
  - `src/psha9/gmm/sets.py`: a set may carry `weights` per family, in the order of its models. Without it, weights are equal; a union of sets is equal. The weights are checked for count and sum.
  - `src/psha9/gmm/oqrun.py` (new): runs OpenQuake jobs with `psha9.gmm.gsims` imported, in place of `oq engine --run`.
  - Check: both sets written by `hazard.jobs.gmm_tree` load as OpenQuake GMM logic trees with the right weights (CB15 resolved).
  - Tests: `tests/test_gmm.py` gains a weights test; 35 pass in `test_gmm`, `test_gsims` and `test_hazard`.
- **Requests to HAZ** (its files):
  1. `hazard/remote.py` runs `oq engine --run job.ini`. Jobs with CB15 need `PYTHONPATH=<repo>/src python -m psha9.gmm.oqrun job.ini` instead, on this machine and on rs1, with `src/psha9/gmm/` in the files pushed to rs1.
  2. `post.pick` gives the models of a set equal shares. For `csn_exact` read out of a union job, it must use `gmm.sets.weights(set, family)`.
  3. `jobs.gmm_rows` already loops over every set, so the next "all" build will add the rows `gmm_proposed` and `gmm_csn_exact` (interface, in-slab). `gmm_csn_exact` fails without point 1.
- **The crustal model of the CSN (A23).** It stays in `csn_exact` because it is the CSN's choice, but it should not be read as crustal hazard in the south:
  - **Values.** PGA at 475 yr: A23 alone gives 0.57–0.82 g at Concepción, Valdivia, Pucón, Puerto Montt, Punta Arenas and Puerto Williams, where the four NGA-West2 models give 0.05–0.33 g. That makes the CSN total 13–19 times the `proposed` total at Punta Arenas and Puerto Williams.
  - **Cause, three properties of the OQ implementation adding up:**
    - σ 0.88 against 0.63–0.65 for ASK14;
    - no magnitude saturation (M 8.5 at 5 km: 0.66 g against 0.43 g);
    - slow decay with distance at large magnitude (M 8 at 100 km: 0.13 g against 0.06 g; at 200 km: 0.07 g against 0.02 g).
    - The large southern fault sources (LOFS, Magallanes) bring out all three, far from the traces.
  - **Data.** Our 52 crustal events (Mw ≤ 7) cannot test it. On them, A23 is unbiased (+0.12 / +0.06 / −0.04).
  - **Paper.** arteta_2023 is not read: its magnitude and distance range is not checked. Requested.
  - **Recommendation for the figures.** Show the CSN comparison twice: `csn_exact` as published, and with NGA-West2 crustal (`csn_nga_crustal` in `trials/gmm_sets/readout.py`), so the subduction difference is not hidden by A23. Keep the D-GMM-03 flag on every southern value.

### State saved (5 Dec)
- **Done:** Report GMM_02 and Addenda 1–4. Pablo accepted `proposed` ("way more reasonable") and asked for `csn_exact` beside it. Both are in `config/model.yaml`, with set weights (`sets.py`) and the launcher `psha9.gmm.oqrun`; 35 tests pass.
- **Outputs:** `config/model.yaml` (sets `proposed`, `csn_exact`), `src/psha9/gmm/sets.py`, `src/psha9/gmm/oqrun.py`, `tests/test_gmm.py`, `refs/parker_2020.pdf`. Trials, not used: `trials/gmm_sets/` (`decision.png`, `hazard_sets.csv`, `hazard_ratios.csv`, `haz07_proposed.csv`, `inslab_m60.py`).
- **Left to do:**
  1. Orchestrator: set `gmm.model` to `proposed` and `hazard.yaml` `gmm_union` to cover `proposed` and `csn_exact` (Question 1 answered by Pablo, 5 Dec).
  2. HAZ: the three requests of Addendum 4 (launcher on this machine and rs1, weighted `post.pick`, the new `gmm_*` rows), then the next run.
  3. Figures: the CSN comparison shown as published and with NGA-West2 crustal; D-GMM-03 flag on southern values.
  4. Papers to obtain (Requests above); arteta_2023 first, for its magnitude and distance range. Then check the "not read" claims.
  5. Q7 (Graeme's "downscale") still open.

## Report METHODS_02 (6 Dec)
- **Note written:** `docs/methods/GROUND_MOTION.md` (new), in the METHODS_01 format. It covers:
  - the records (bastias_2026 flatfiles, match, class, screen);
  - the candidates;
  - the decomposition (c, δB, δS2S, δWS, τ, φ);
  - the scores and the rule R1–R3 with its result table;
  - Montalva 2017 out, and why;
  - Parker SA_S;
  - `proposed` and `csn_exact` with their weights;
  - Contreras & Boroschek as a local model, soil at Vs30 800;
  - the Arteta flag;
  - truncation, how HAZ reads the sets, and the effect on the hazard.
  - There are 17 rules (9 not Pablo's, 8 his), 11 lines under "Tried and not used" (entries 95–105), and an empty review section.
- **Flags found:**
  1. R1–R3 run only in trial scripts (`trials/gmm_sets/rule.py`, `sets.py`, `inslab_m60.py`). The pipeline writes unscreened p_best, and the sets were copied into `config/model.yaml` by hand.
  2. `gmm-03` reads `cat-23`, not the final `cat-27` (Antarctic plane class, four overrides). The event classes and Mw of the scores are from before the base update; this cannot be checked without a rerun.
  3. The Mw bands of R3 differ between the set test (6.5–7.5, ≥ 7.5) and the per-model columns (6.5–7.0, 7.0–7.5, ≥ 7.5). DECISIONS names none.
  - No DECISIONS number failed to reproduce. Claims resting on unread papers are listed in the note: cotton_2006, the decomposition and score papers, Arteta 2023, the model papers except contreras_boroschek_2015 and parker_2020, and Campbell 2020.
- **Nothing rerun or changed** except the new note.

### Addendum 5 (11 Dec): the scores checked against their papers; EDR removed from the rule
- **Papers read** (now in `refs/`, rows in `docs/REFERENCES.md`): cotton_2006 (criteria 2 and 4, p. 139: R1 confirmed); scherbaum_2009 (LLH = −(1/N) Σ log2 g(x_i), eq. 1 p. 3235, as coded; KL weights eq. 14 p. 3244, with expert judgment "still needed" when data are few); kale_2013 (EDR, eq. 6–11 pp. 1073–1075). Held, not read: scherbaum_2004, abrahamson_1992, al_atik_2010. Neither score paper combines scores; the merged mean rank has no source.
- **κ of the EDR** was fitted the wrong way round (observations on predictions; the paper regresses the predictions on the observations, p. 1075). With the paper's κ, Kuehn 2020 SAM entered the interface set (`trials/gmm_sets/edr_paper.py`), adding about 8 % to the coastal interface hazard (Huasco coast 1.16 → 1.25 g, single-branch trial job on the haz-07 sources).
- **Pablo (11 Dec):** "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice."
- **Rule without EDR** (`trials/gmm_sets/no_edr.py`): R2 = mean rank of LLH and |bias|. The sets are unchanged: interface {Parker SA, AG20 SAM, Zhao 2016} (p_best 1.00 / 0.27 / 0.20; Kuehn 0.04 and Montalva 0.04 just below the cut), set bias +0.05 / −0.02 / 0.00 on Mw ≥ 6.5; in-slab {Parker SA, Zhao 2016} on Mw ≥ 6.5 and on Mw ≥ 6.0.
- **Also checked:** LLH alone would bring Montalva back on the interface ({Parker, Zhao, Montalva}, passing R3 at the edge); Kuehn is the highest interface model at the coast (Huasco coast 1.53 g alone against 1.02–1.32 for the three).
- **Requests:** the pipeline still ranks with `config/gmm.yaml` `rank.scores: [llh, edr, abs_bias]` and `decomp.boot` hard-codes the three scores; the rule (R1–R3) itself lives in `trials/gmm_sets/` (method note flag 1). Moving the rule, without EDR, into `src/psha9/gmm/` is a code change and a new run (`gmm-04`) for the orchestrator to schedule. DECISIONS D-GMM-01 needs "LLH, EDR and |bias|" → "LLH and |bias|".

### State saved (11 Dec)
- **Done since 5 Dec** (all trials, not used; `trials/gmm_sets/`):
  - LLH and residuals of the proposed models with Montalva and Idini as references (`proposed_*.png`);
  - the rule on Mw ≥ 7.0 / 7.5 (`large_events.*`: Parker first in all, the set unbiased, ranks loose);
  - residual against distance on the large events;
  - interface disaggregation at Fray Jorge coast (`disagg_fjc/`, calc 779: 89 % from Rrup < 30 km, mean Mw 8.4, ε about +1.5) and at 11 coastal sites (`disagg_coast/`: one distance bin per site, Mw ≥ 8 about 70 %);
  - medians at 25 km against Mw with the near-source records (`near_scaling.*`: no record above Mw 8.3 within 30 km; Zhao and Kuehn the steepest);
  - within-event residuals and station terms at the coastal stations, per model (`coast_residuals.*`: no distance bias where data exist; station terms mostly negative);
  - the scores separately and as bar figures at five periods (`score_ranks*.png`);
  - the papers of Addendum 5; the rule without EDR (`no_edr.py`): same sets.
- **Decisions with Pablo (11 Dec):** EDR removed from the rule ("remove kale and akkar criteria"). The proposed sets stand.
- **Left to do:**
  1. Consolidate the rule into the pipeline: `src/psha9/gmm/` gets R1–R3 (screen flags, LLH + |bias| ranks with p_best, set bias with the drop step), `config/gmm.yaml` `rank.scores: [llh, abs_bias]`, a test of the set-bias and drop step, and a new run `gmm-04` on the final catalogue (`cat-27`; method note flags 1–3). It should reproduce the proposed sets; if so, no hazard rerun.
  2. In `gmm-04`, report how stable the two borderline models are (Kuehn and Montalva at p_best 0.04): p_best over several bootstrap seeds.
  3. DECISIONS D-GMM-01: "LLH, EDR and |bias|" → "LLH and |bias|" (orchestrator).
  4. Papers still to obtain: zhao_2016, kuehn_2020, abrahamson_gulerce_2020, montalva_2017, arteta_2023 (the large-magnitude scaling of Zhao and Kuehn is unchecked against their papers). Read the held abrahamson_1992, al_atik_2010, scherbaum_2004.
  5. Figures for the paper or supplement (FIG session): the score bars, the near-source scaling with records, the coastal disaggregation with the residuals.

## Brief GMM_03 (11 Dec): the selection rule in the pipeline, without EDR; gmm-04 on the final catalogue
Drafted by the GMM session at Pablo's request ("write the brief", 11 Dec), from the State saved (11 Dec) above; the orchestrator may edit it before it runs.

**Goal.** The sets of `config/model.yaml` come from a rule that today lives in trial scripts (`trials/gmm_sets/rule.py`, `sets.py`, `inslab_m60.py`, `no_edr.py`) on residuals of `gmm-03`, which read `cat-23`. Make the rule part of the pipeline, without EDR (Pablo, 11 Dec: "remove kale and akkar criteria"), and run it once on the final catalogue as `gmm-04`. Expected outcome: the same sets (interface {Parker 2020 SA SA_S, Abrahamson–Gülerce 2020 SAM, Zhao 2016}; in-slab {Parker 2020 SA SA_S, Zhao 2016}). Nothing else changes.

**Read first.** `CLAUDE.md`; `orchestration/DECISIONS.md` D-GMM-01 to 05; `docs/methods/GROUND_MOTION.md` (rules and flags 1–4); this file from Report GMM_02 down, Addendum 5 and State saved (11 Dec); `trials/gmm_sets/no_edr.py`.

**Tasks.**
1. **Rule in code.** In `src/psha9/gmm/` (a module `select.py`, or inside `run.py`), with its settings in `config/gmm.yaml` (a `select` block):
   - R1: the screen from the candidate flags (`successor`, `congress`, the `_GLO` version where the regional one is kept);
   - R2: per class and subset, the mean rank of LLH and |bias| at the map periods (PGA, SA 0.2, SA 1.0), the event bootstrap (1 000) and p_best; keep p_best ≥ 0.05. `rank.scores: [llh, abs_bias]`; `decomp.boot` takes the score list from the config instead of hard-coding LLH, EDR and |bias|. EDR, κ and MDE stay computed and written as columns, not used;
   - R3: the equal-weight set's 90 % bias interval (crossed decomposition of the set residual) holds zero on the subset and its bands (interface Mw ≥ 6.5, 6.5–7.5, ≥ 7.5; in-slab Mw ≥ 6.5, and the check on Mw ≥ 6.0 with 6.0–6.5 and ≥ 6.5); else drop the kept model with the lowest p_best and test again;
   - output `sets.csv` (class, subset, the models kept at R2, the R3 steps, the final set with its bias per band) and the comparison with `config/model.yaml` `proposed`.
2. **Stability.** p_best of every screened model over five bootstrap seeds (Kuehn 2020 SAM and Montalva 2017 sit at 0.04 on the interface in `gmm-03`): say whether any seed moves either across 0.05.
3. **Tests** (`tests/test_gmm.py`): the set bias and the drop step on a small synthetic case; R2 with two scores.
4. **Run `gmm-04`** on the final catalogue (`cat-27`, the catalogue of the final base; the flatfiles unchanged). Report the record and event counts per class against `gmm-03` (the Antarctic plane class and the four overrides may move events between classes), and the sets.
5. **Check figures** in `runs/gmm/gmm-04/figs/`, ported from the trials: the score bars per period (`trials/gmm_sets/score_ranks.py`), the bias per Mw band of the sets (`decision.py`, top row), the near-source medians against Mw with the records (`near_scaling.py`).
6. **Method note.** `docs/methods/GROUND_MOTION.md`: run id `gmm-04`, the rule as coded, flags 1–4 closed or restated.

**Out of scope.** No change to `config/model.yaml` and no hazard run: if `gmm-04` gives other sets, stop and ask Pablo with the numbers (a question, not a change). No new candidates. The backbone question (Addendum 6) is not part of this brief.

**Report.** Below this brief, with the headings of `CLAUDE.md`.

### Addendum 6 (11 Dec): would a backbone suit the subduction ground motion?
- **Question (Pablo):** a backbone approach, and would it lower the hazard?
- **Sources held.** parker_2020 recommends, for application regions, logic-tree branches on its regional constant c0, sized from the spread of the regional constants: 0.43 for Cascadia interface PGA (pp. 81–82). The NZ NSHM 2022 uses backbone GMMs for subduction, with upper and lower branches at the 10th and 90th percentiles of a lognormal (gerstenberger_2024 p. 18). Atkinson 2022/2024 (the NZ backbones) not read.
- **Rough estimate** (`trials/gmm_sets/backbone.py`; interface only; per-model curves of the trial job on the haz-07 sources; Parker 2020 SA as the centre, three branches at ±1.645 σμ with weights 0.185 / 0.63 / 0.185; PGA 475 yr):

  | site | proposed set | Parker alone | backbone σμ 0.15 | σμ 0.25 | σμ 0.43 |
  |---|---|---|---|---|---|
  | Huasco coast | 1.16 | 1.02 | 1.03 | 1.06 | 1.15 |
  | Fray Jorge coast | 1.08 | 0.96 | 0.98 | 1.00 | 1.09 |
  | Mejillones | 0.97 | 0.89 | 0.90 | 0.93 | 1.01 |
  | Valparaíso | 0.86 | 0.82 | 0.83 | 0.85 | 0.92 |
  | Concepción | 0.82 | 0.79 | 0.80 | 0.82 | 0.89 |
  | Calama | 0.23 | 0.29 | 0.30 | 0.30 | 0.33 |

- **Reading.** The backbone lowers the coastal interface hazard only if σμ is small: −9 to −3 % at σμ 0.15–0.25, about the same as the set at 0.43. Inland it raises it (Parker is the highest of the three there). The lowering comes from Parker's flatter scaling above Mw 8.3, which no record tests, so the choice moves from "which models" to "how large σμ": statistical errors from our records (set bias se 0.06–0.14 on Mw ≥ 6.5) would give a small σμ that ignores the untested scaling.

### Addendum 7 (11 Dec): uncertainty inside each model in OpenQuake; state
- **Pablo:** the backbone "doesnt helps much"; are there options in OpenQuake for epistemic uncertainty inside each model (σ, μ, stress drop)?
- **σμ (median uncertainty) in OQ 3.26.** `sigma_mu_epsilon` exists in ParkerEtAl2020 (table per saturation region), KuehnEtAl2020 (South America tables) and AbrahamsonGulerce2020 (a general term the OQ docstring says "should be applied only to the global model"); none in Zhao 2016. Measured (σμ in ln, coastal scenarios, Vs30 800): Parker SA_S interface 0.13 PGA / 0.12 SA 1.0, in-slab 0.21 / 0.15; Kuehn SAM interface 0.13–0.15, in-slab 0.15–0.16; AG20 SAM 0.27–0.43. As symmetric branches they widen the fractiles and raise the mean slightly (about +1–2 % from the backbone estimate at σμ 0.15); they do not lower it. The source papers' σμ chapters are not read.
- **Aleatory σ.** AG20 `ergodic=False` (non-ergodic σ) would lower the hazard but is for site-specific use; the national map keeps the ergodic σ.
- **Stress drop.** Not a parameter of the empirical models in the set; not checked in other OQ models.
- **The lever that lowers the coast** is the σ truncation (3σ, D-GMM-05, for the co-authors): about 19 % of the Fray Jorge coast interface hazard comes from ε 2–3 (`disagg_fjc/`). Not computed.
- **State.** Left to do is unchanged from "State saved (11 Dec)", with Brief GMM_03 written above; add for Pablo and the co-authors: σμ branches (no) and the truncation level (open, D-GMM-05). The backbone stays an option for a tornado row with a stated σμ (Addendum 6).

### Orchestrator, 11 Dec: one more task for Brief GMM_03 (Pablo: "We can get the residuals binned, its okay")
**Why.** The hazard session's split (`orchestration/HAZ.md`, Addendum HAZ_05) shows the models of `proposed` cross with distance: interface Zhao 2016 is 17–29 % above Parker 2020 in hazard at 26 km (Huasco and Fray Jorge coast), equal near 40 km, and 36–49 % below beyond 80 km; in-slab Zhao 2016 and Parker 2020 sit about 50 % apart between 29° and 33° S (La Serena 1.00 against 1.49 g). The hazard of the coast is controlled at short distance (haz-11: interface Mw 9–9.5 at 20–30 km, in-slab Mw 7–7.5 at 30–45 km, ε about 1.5).

**7. Residuals by distance, on `gmm-04`.** For each model of `proposed` and each class (interface, in-slab), the event-corrected residual δWS and the total residual (c + δB + δWS) in Rrup bins 0–30, 30–45, 45–70, 70–120, 120–200, > 200 km, at PGA, SA 0.2 and SA 1.0, for all events and for Mw ≥ 6.5 (and Mw ≥ 7 if it holds records under 45 km): mean, its standard error by event bootstrap, and the record and event counts per bin. Mark bins with fewer than 3 events. Write `tables/resid_distance.csv` and one check figure per class (`figs/resid_distance_<class>.png`: bins on the x axis, one line per model, error bars). Say in one paragraph per class whether the data under 45 km favour one model, and whether that would move the set under the rule (it does not change `config/model.yaml`; a different set is a question for Pablo with the numbers, as the brief says).

## Report GMM_03 (11 Dec)

### Done
- **The rule in code.** New `src/psha9/gmm/select.py`:
  - `screen` (R1 from the candidate flags);
  - `choose` (R2: `decomp.boot` with the score list of `config/gmm.yaml` `rank.scores: [llh, abs_bias]`, p_best ≥ `select.p_best`; R3: `set_bias`, the crossed bias of the equal-weight set per band and period, dropping the lowest p_best until every interval holds zero);
  - `stability` (p_best over `select.seeds`);
  - `resid_distance` (task 7).
- **Supporting changes.**
  - `decomp.boot` takes the score list; EDR, κ and MDE are still computed and written, not ranked.
  - `run.py` runs the choice for the classes of `select`, writes `tables/` and compares the sets with the model's set (`model_keys`: the candidates whose OpenQuake text is in `config/model.yaml` `proposed`).
  - `plots.py` gains four check figures.
  - `config/gmm.yaml`: run `gmm-04`, catalogue `cat-27`, `rank.scores`, the `select` block (bands, seeds, distance bins, the scenario of the scaling figure).
- **Tests.** `tests/test_gmm.py` gains four tests: the set bias holds zero for an unbiased pair and not for a biased one; the drop step; the two-score ranking; the screen. 39 pass in `test_gmm`, `test_gsims` and `test_hazard`.
- **`gmm-04` on `cat-27`.** The records are identical to `gmm-03`: 10 643 records (interface 529 events / 5 292 records, in-slab 384 / 4 968, crustal 52 / 383). Event match, class, Mw, depth and split flag are the same for every record; the Antarctic plane class and the four overrides touch no recorded event.
- **Sets (`tables/sets.csv`): the same as `config/model.yaml` `proposed`.** R3 holds at the first step in each case.

  | class, subset | p_best (R2) | set bias PGA / SA 0.2 / SA 1.0 (90 %) |
  |---|---|---|
  | interface, Mw ≥ 6.5 (37 events) | Parker 1.00, AG20 SAM 0.27, Zhao 0.20 (Kuehn SAM 0.04, Montalva 0.04) | +0.05 ± 0.13 / −0.02 ± 0.14 / 0.00 ± 0.10; 6.5–7.5 and ≥ 7.5 hold zero |
  | in-slab, Mw ≥ 6.5 (10 events) | Parker 1.00, Zhao 0.23 (Montalva 0.04) | +0.03 ± 0.16 / −0.09 ± 0.16 / −0.17 ± 0.18 |
  | in-slab check, Mw ≥ 6.0 (36 events) | Zhao 1.00, Parker 0.30 | +0.09 ± 0.12 / −0.02 ± 0.12 / +0.02 ± 0.09; both bands hold zero |

- **Stability (five seeds, `tables/stability.csv`).**
  - Interface: Kuehn 2020 SAM 0.043 / 0.044 / 0.041 / 0.043 / **0.051**; Montalva 0.034–0.045. Kuehn crosses 0.05 at one seed of five. With Kuehn in, the set {Parker, AG20, Zhao, Kuehn} passes R3 (+0.08 ± 0.13 / +0.05 ± 0.14 / 0.00 ± 0.10, Addendum 5), so the interface set depends on the seed for Kuehn.
  - In-slab: Parker and Zhao are stable (Zhao 0.21–0.26 on Mw ≥ 6.5; Parker 0.30–0.33 on Mw ≥ 6.0); no other model reaches 0.05.
- **Task 7, residuals by distance** (`tables/resid_distance.csv`, `figs/resid_distance_<class>.png`). Within-event δWS and total c + δB + δWS of each model of `proposed`, from each model's all-event decomposition, in Rrup bins 0–30, 30–45, 45–70, 70–120, 120–200 and > 200 km, at PGA, SA 0.2 and SA 1.0. Subsets: all events, Mw ≥ 6.5 and Mw ≥ 7 (Mw ≥ 7 holds 6 records under 30 km and 26 at 30–45 km). Each bin has its mean, an event-bootstrap standard error, the record and event counts, and a mark when it has fewer than 3 events. I also computed the crossed bias of each model and of the set on the records under 45 km (Mw ≥ 6.5: 14 events, 49 records; Mw ≥ 7: 8 events, 32 records):

  | under 45 km, Mw ≥ 6.5 | PGA | SA 0.2 | SA 1.0 |
  |---|---|---|---|
  | Parker 2020 SA | −0.01 ± 0.22 | −0.07 ± 0.26 | −0.33 ± 0.13 |
  | AG20 SAM | −0.24 ± 0.23 | −0.21 ± 0.26 | −0.28 ± 0.17 |
  | Zhao 2016 | −0.52 ± 0.19 | −0.75 ± 0.29 | −0.37 ± 0.20 |
  | the set | −0.26 ± 0.21 | −0.34 ± 0.26 | −0.30 ± 0.17 |
  | Parker + AG20 | −0.12 ± 0.23 | −0.14 ± 0.26 | −0.27 ± 0.16 |

  - **Interface.**
    - The data under 45 km favour Parker. It fits at PGA and SA 0.2. AG20 is a little high (−0.2). Zhao 2016 predicts 1.7–2.1 × too high (−0.52, −0.75), with intervals that exclude zero; on Mw ≥ 7 it is −0.39 / −0.60.
    - This matches the hazard split of HAZ_05: Zhao is 17–29 % above Parker at 26 km.
    - Zhao's within-event term shows the same shape across distance: −0.16 under 45 km to +0.3 beyond 200 km (Mw ≥ 6.5).
    - At SA 1.0 every model predicts too high under 45 km (−0.28 to −0.37), the limitation already stated.
    - Under the rule as it stands, nothing moves: R3 has no distance band. With a band Rrup < 45 km in R3, the set fails at PGA and SA 0.2 and Zhao (the lowest p_best of the three) would be dropped. {Parker, AG20} then passes at PGA and SA 0.2 but not at SA 1.0, where no set passes. That is a question (Question 2).
  - **In-slab.**
    - Under 45 km there are 8 records on 7 events, all below Mw 6.5 (set −0.96 ± 0.66 at PGA; Zhao's total −0.62 and Parker's −0.07 at 30–45 km, on 6 events).
    - At Mw ≥ 6.5 the nearest records are 45–70 km (2 events, marked).
    - The data cannot choose between Parker and Zhao at the 30–45 km that carry the coastal in-slab hazard. The rule is unaffected.
- **Method note.** `docs/methods/GROUND_MOTION.md`: run `gmm-04`; flags 1–3 closed; a section "Residuals by distance".

### Outputs (run ids, paths)
- `runs/gmm/gmm-04/` (log `runs/gmm/gmm-04.log`), reading `runs/catalog/cat-27`. The files of `gmm-03`, plus `tables/select_boot.csv`, `select_steps.csv`, `sets.csv`, `stability.csv` and `resid_distance.csv`.
- Code: `src/psha9/gmm/select.py` (new); `decomp.py`, `run.py`, `plots.py` (changed); `config/gmm.yaml`; `tests/test_gmm.py`.

### Figures to look at (paths, and what to compare with)
- `runs/gmm/gmm-04/figs/resid_distance_interface.png`, `resid_distance_inslab.png`: task 7. Compare the 0–30 and 30–45 bins of Zhao (green) with Parker.
- `figs/scores_interface.png`, `scores_inslab.png`: LLH and |bias| per period. Compare with `trials/gmm_sets/score_ranks_*.png` (the same without EDR).
- `figs/set_bias_interface.png`, `set_bias_inslab.png`: the R3 test of the chosen sets.
- `figs/near_scaling.png`: interface medians at 25 km against Mw with the records under 30 km. Compare with `trials/gmm_sets/near_scaling.png`.

### Decisions with Pablo (in his words)
- 11 Dec: "remove kale and akkar criteria. It is not cited too much and doesnt sounds a standard criterion in practice" (EDR out of R2).
- 11 Dec, through the orchestrator: "We can get the residuals binned, its okay" (task 7).

### Defaults taken
- `resid_distance` uses each model's all-event decomposition (c and δB from all events) for every magnitude subset, and Rrup for both classes.
- The total residual is c + δB + δWS, as the task says; the station term δS2S is left out.
- The near-source crossed bias table (under 45 km) is an addition to task 7, computed with `select.set_bias` on the gmm-04 residuals; it is not written as a table of the run.
- R1 drops a `_GLO` model only where its group has a regional version among the candidates; all three groups have one, so this is the same as `gmm-03`.
- The scaling figure's scenario (site above the rupture, Rrup 25 km, Vs30 800) is in `config/gmm.yaml` `select.scaling`.
- The R3 set bias uses the records every model of the set holds.

### Questions for Pablo
1. **Kuehn 2020 SAM at the cut.** Its interface p_best is 0.041–0.051 over five seeds, so it enters at one seed. With it, the set {Parker, AG20, Zhao, Kuehn} also passes R3, and the coastal interface hazard would rise by about 8 % (Addendum 5). Recommendation: fix the seed of `config/gmm.yaml` (`rank.boot_seed: 2`) and state the borderline in the paper. Don't raise the bootstrap count to settle it: that would be tuning the cut.
2. **A distance band in R3.** Under 45 km on Mw ≥ 6.5, Zhao 2016 interface predicts 1.7–2.1 × too high at PGA and SA 0.2 (14 events, 49 records), and the set −0.26 / −0.34. The current rule tests magnitude bands only, so Zhao stays. Recommendation: add a near-source band (Rrup < 45 km) at PGA and SA 0.2 only to R3. SA 1.0 fails for every model there, so it would remove every set. Zhao 2016 would then leave the interface set, giving {Parker, AG20}. This changes the model's set and the coastal hazard, so it needs your decision and a HAZ rerun. If not, keep the rule and state the near-source over-prediction as a limitation.

### Requests for other sessions
- **Orchestrator.** DECISIONS D-GMM-01: "LLH, EDR and |bias|" → "LLH and |bias|"; the rule now runs in `gmm-04` (`src/psha9/gmm/select.py`).
- **HAZ.** Nothing to rerun unless Question 1 or 2 changes the set.

### Learnings (proposed lines)
- The final catalogue (`cat-27`) changes no recorded event: the ground-motion records and residuals are the same as on `cat-23`.
- Near the source (under 45 km, Mw ≥ 6.5) the interface models differ more than the set's bias over all distances shows: Zhao 2016 −0.52 against Parker −0.01 at PGA.
- A p_best cut at 0.05 with 37 events leaves two models within ±0.01 of the cut (Kuehn, Montalva); one seed of five moves Kuehn across.

### Left to do
- Pablo: Questions 1 and 2.
- The model papers still to obtain (zhao_2016, kuehn_2020, abrahamson_gulerce_2020, montalva_2017, arteta_2023), and reading the held abrahamson_1992, al_atik_2010 and scherbaum_2004.
- FIG: the figures of the GMM choice for the paper or supplement.

### Addendum to Report GMM_03 (11 Dec): Question 2 answered
- **Hazard without Zhao 2016** (`trials/gmm_sets/without_zhao.py`, `.csv`, `.png`; haz-08 full trees read out, the readout reproduces haz-08). Total PGA 475 yr without Zhao on the interface only:
  - the coastal hot spots fall by 3–4 % (Huasco coast 1.54 → 1.48 g, Fray Jorge coast 1.46 → 1.41, Mejillones 1.21 → 1.17);
  - inland and the south rise by up to 7 % (Santiago centro 0.67 → 0.70, Puerto Montt 0.45 → 0.48).
  - Without Zhao on both families the total rises almost everywhere (La Serena +19 %, Santiago centro +14 %), because Zhao is the lower in-slab model.
- **Pablo (11 Dec):** "Keep the rule". R3 stays on magnitude bands. The near-source over-prediction of the interface models under 45 km (Zhao 2016 −0.52 / −0.75 at PGA / SA 0.2; the set −0.26 / −0.34) is a stated limitation.
- **Question 1** (Kuehn at the cut) is still open; recommendation unchanged: keep `rank.boot_seed: 2` and state the borderline.
- **Question 1 answered (Pablo, 11 Dec): "Yes, fix the seed".** `config/gmm.yaml` `rank.boot_seed: 2` stays, with a comment. Kuehn 2020 SAM is stated as borderline (interface p_best 0.041–0.051 over five seeds; in the set it would add about 8 % to the coastal interface hazard). No open questions remain from Brief GMM_03.
