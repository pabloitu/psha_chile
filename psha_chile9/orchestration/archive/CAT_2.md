# CAT session

Finished briefs and reports: `orchestration/archive/CAT_1.md` (CAT_01, 20 Nov: `cat-02`).

## Brief CAT_02 (20 Nov): classification, and the great events classed by rule

**Goal:** `runs/catalog/cat-03`: `cat-02` with class weights and sub-classes for every event (C7), on the DATA geometry `runs/data/data-07`; then the list of Mw ≥ 7 events whose class still comes from a rule, with proposed literature rows (D-CAT-23).

**Read first:** `psha_chile9/CLAUDE.md`; `docs/methods/CLASSIFICATION.md` (the method; where it differs from DECISIONS, DECISIONS wins: the interface band is fixed from the western edge to 60 km, D-CLS-08, and outer rise follows D-CLS-09 and D-DAT-02); `docs/PORTING_MAP.md` CAT rows C7–C8; in `orchestration/DECISIONS.md` the Classification section, D-CAT-19, 22, 23, D-DAT-01 to 03; the CAT_01 report, "Left to do" (`orchestration/archive/CAT_1.md`); psha_chile8 `catalog/classify.py`, `classify_check.py`.

**Tasks:**
1. Port C7 into `src/psha9/catalog/` (settings in `config/catalog.yaml`), reading `cat-02`, `runs/data/data-07` and Slab2 from `data/raw/slab2/`:
   - interface band on the slab top from the western edge to 60 km (D-CLS-08); Antarctic interface from 45.55° S (D-CLS-07);
   - outer rise: shallow, no slab under it and outside the crustal area; the Chile Rise inset replaces the 75 km rule; Scotia–Antarctic events are outer rise (17g put most of them in the Antarctic interface class) (D-CLS-09);
   - crustal sub-classes from `crustal_classes.geojson` (Patagonia south of the arc, 48.5° S); crustal events outside the crustal area `outside` (D-CLS-10); events north of 17.1° S keep their class (Q-72);
   - an event of Mw ≥ 8 without a measured depth is interface (D-CAT-23); every event gets a class, deep-focus and outer rise included (D-CAT-22).
2. Run, write `cat-03`, and port the classification check figures (C8): map by class (class colours of `palette.py`), depth below the slab top by class weight and slab-top depth (Q-46), class shares. Compare with 17g: class totals by family and Mw band, and the events whose class changed.
3. The 52 events whose epicentre moved (`trials/compare/epicentre_changed_cat-02.csv`): each event's new class against its 17g class, with the reason (epicentre, depth, both, or a rule); the 10 outer-rise events first, and the in-slab events that became much shallower (2010-09-30, 2015-06-20, 2010-05-27, 2022-11-13, 2013-09-29).
4. D-CAT-23: every event of Mw ≥ 7 in the collection box whose class still comes from a rule after task 1 (no measured depth, or a depth σ ≥ 20 km): class, weights, rule; for each, what the papers in `refs/` say (key, page) and a proposed overrides row (D-CAT-17); papers not in `refs/` listed for Pablo. If the context runs short, finish tasks 1–3 and the list, and leave the literature to the next brief.

**Decided with Pablo in the session** (one at a time: figure or list, a recommendation in two or three sentences, his answer under "Decisions with Pablo"):
- a. Q-69: the band's offset and width around the slab top from interface-like thrusts with good depths (the depth range is fixed by D-CLS-08).
- b. Q-46: the in-slab depth figure.
- c. Q-74: outer-rise events still inside the crustal area at 45.3–46.3° S.
- d. The class changes of the 52 moved events.
- e. Q-60: should the shares for events without a depth depend on magnitude?
- f. The D-CAT-23 rows proposed in task 4.

**Out of scope:** the calibration of the weights (Q-68, a later brief); paper, supplement and presentation figures (FIG, after this brief); changes to `data/raw/shapes/` (ask DATA through the report); psha_chile8.

**Time:** estimate the classification run from the psha_chile8 code before the first run and tell Pablo; runs over ten minutes in the background with a log.

**Done when:** `cat-03` exists with the check figures and the comparison with 17g; the lists of tasks 3 and 4; a–f answered or listed as left to do.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report CAT_02 (20 Nov)

### Done
- Task 1: C7 ported into `src/psha9/catalog/classify.py`, settings under `classify:` in `config/catalog.yaml`; tests `tests/test_classify.py` (scores by depth, band offset, mechanism misfit, odds lift, west of the edge), 5 pass. Changes against psha_chile8 `classify.py`, all from the brief or DECISIONS:
  - the western edge replaces the trench; crustal sub-classes from the polygons of `data-07`; Antarctic interface from 45.55° S;
  - the interface band exists where the slab top is not deeper than 60 km and ends there sharply; the 50–65 km fade of psha_chile8 is gone (my reading of D-CLS-08, question 2);
  - outer rise: west of the edge whatever the depth (D-CLS-01); shallow events between the edge and the crustal area (the Chile Rise inset, and the sea south-west of Patagonia); Scotia–Antarctic events (no slab, outside the crustal area, south of 45.55° S, nearest line SC/AN), tested before the Antarctic interface. In the inset an event is outer rise even where Slab2 still exists under the wedge (5 events);
  - an event of Mw ≥ 8 without a measured depth is interface (rule `great_no_depth`);
  - no "unclassified" class: an event with no slab under it is crustal down to 300 km (6 events of Mw ≥ 4.5 deeper than 50 km, largest Mw 5.1, question 1) and in-slab deep focus below (1 event); non-earthquakes have their own weight `w_nonquake`;
  - the low-quality depths of D-CAT-14 (`depth_kind` "low quality", 164 events) count as depths, with their σ;
  - shares: the first slab-top bin ends at 60 km; historical limit 1904; assigned depth for crustal literature classes 10 km;
  - new column `basis` (literature, depth, rule, source flag): "rule" marks D-CAT-23's "class by rule, not reviewed".
- Copied into `data/raw/slab2/`: the Slab2 dip and strike grids (`sam_slab2_dip_…`, `sam_slab2_str_…`, same version and date tag as the three already there, from `psha_chile/data/slab_2.0/`). The mechanism test needs them.
- Task 2: `cat-03` (classification of `cat-02`), check figures (`src/psha9/catalog/class_figs.py`) and the comparison with 17g. I deleted and rewrote `cat-03` once, minutes after writing it, because the first version did not use the low-quality depths; nobody had read it.
- Task 3: the 52 moved events, `trials/compare/moved_classes_cat-03.csv` (trial, not used).
- Task 4: the 78 events of Mw ≥ 7 classed by a rule, checked against `refs/` (two helper agents searched the PDFs; I checked the cited passages of bravo_2026, barrientos_2018 and read the three papers Pablo added myself). Tables in `trials/great_events/` (trial, not used).
- a–f gone through with Pablo. After f: 30 accepted rows appended to `data/raw/catalog/manual/overrides_A6.csv` (29 class rows, 1 Mw row; the edit is `trials/great_events/apply.py`, run once), then `cat-04` (the catalogue built again with them) and `cat-05` (its classification). Against `cat-02` / `cat-03` only those rows changed: 29 class hints, the Mw of 1715, and the class weights of 9 events.
- Run times (estimate given before the first run: 3–5 min): classification 9 s, its figures 10 s, catalogue build 53 s.

### Outputs (run ids, paths)
- **`runs/catalog/cat-05/` (use this one):** `catalog.csv` (the `cat-04` catalogue with the class columns), `classes.csv`, `class_geometry.csv`, `class_shares.csv`, `class_band.csv`, `m7_by_rule.csv` (49 events), `compare_17g_classes.csv`, `compare_17g_classes_same_events.csv`, `compare_17g_class_changed.csv`, `run.yaml`, `figs/`.
- `runs/catalog/cat-04/`: the catalogue before classification, as `cat-02` plus the 30 rows, with the CAT_01 check figures.
- `runs/catalog/cat-03/`: classification of `cat-02`, before the rows of f; the figures shown in a–e come from it. Kept, not for use.
- Mw ≥ 4.5 in the box, `cat-05` (15 749 events): interface 4 943, in-slab 8 842, crustal 1 275, outer rise 687, non-earthquake 2 (summed weights); 3 318 events are split.
- Trials, not used: `trials/band_width/` (width test of a), `trials/q74/` (c, with the mechanisms near the Chile Rise), `trials/compare/moved_classes.py` and `moved_classes_cat-03.csv` (d; tied to `cat-03`), `trials/great_events/` (review table, proposed rows, `apply.py`).

### Figures to look at (paths, and what to compare with)
- `runs/catalog/cat-05/figs/class_map.png`: events by class with the western edge and the crustal area; compare with `runs/data/data-07/figs/overview.png` (17g classes).
- `figs/compare_17g_classes.png` and `compare_17g_classes_same_events.csv`: summed weights against 17g on the same events (new Mw), `cat-05`:

  | Mw | interface | in-slab | crustal | outer rise |
  |---|---|---|---|---|
  | 4.5–5.5 | 3 659 → 3 787 (+4 %) | 7 115 → 6 981 (−2 %) | 925 → 880 (−5 %) | 440 → 494 (+12 %) |
  | 5.5–7.0 | 675 → 700 (+4 %) | 803 → 780 (−3 %) | 193 → 180 (−7 %) | 97 → 108 (+11 %) |
  | ≥ 7.0 | 78.3 → 81.0 | 56.5 → 53.8 | 10.2 → 11.2 | 7 → 6 |

  1 209 events change class or a weight by 0.2 or more (165 of Mw ≥ 5.5, 12 of Mw ≥ 7; `compare_17g_class_changed.csv`). Causes: the band reaching a slab top of 60 km (more interface; the historical Copiapó events at 27.35° S, slab top 55 km, go from in-slab to split, 0.64 interface); the edge in place of the trench; 110 Scotia–Antarctic events to outer rise; the new depths of `cat-02`; at Mw ≥ 7 the rows of f.
- `figs/class_band.png` and `class_band.csv` (a): interface-type thrusts (mechanism misfit ≤ 1) against the Slab2 top. Best depths (GCCEL, ISC-EHB L1), 349 events: median 1.1 km below Slab2 (segments −1.1 to +3.7), scatter 6.7 km against a median depth σ of 5–10 km, 95 % within ±15 km (80 % within ±10, 98 % within ±20). Offshore +4.4 km, onshore −0.8 km.
- `figs/class_depth.png` (b, Q-46): depth below the slab top per slab-top range, with weights, weight-1 events only, and events with a mechanism.
- `figs/class_shares.png` (e): the shares per slab-top range, latitude band and magnitude range.
- `trials/band_width/band_width.png`, `scores.csv`, `cross_validation.csv`, `riedel_spread.csv` (trial, input for the calibration brief): see Decisions, a.
- `trials/q74/q74_cat-03.png` (c).

### Decisions with Pablo (in his words)
- a. Q-69. "FIRST, we dont move the slab2 data. We can use cross validation, or use Riedel catalog to test an appropriate width. Is that wwhat you;'ve done?" I had not; I then ran both as a trial and proposed 12.5 km. His answer: "Then we shouldnt have done this 15km check in this phase, but wait until the next right? If yes, skip the work here and we do it later? Right. Remember that the method needs to be simple and explainable to classify and give weights". Outcome: no offset, the band stays Slab2 ± 15 km, the same everywhere; the width is tested in the calibration brief (Q-68), not here. The trial result, as input for that brief only: with withheld mechanisms (1 470 events, 975 interface-type) the best Brier score is at 12.5 km, four of five latitude blocks choose 12.5 km when left out, and the summed interface weight is 0.99 of the mechanism count at 12.5 km against 1.11 at 15 km; with the depths of riedelhornig_2026 on 107 matched events the best is 10–12.5 km. The curve is flat between 10 and 15 km. Asked again at the end where the 15 km is calibrated, Pablo confirmed: "keep 15 km, add that to the report. We will try after fits so we see how much everything changes." So: the 15 km rests on this brief's measurement (the band holds 95 % of the interface-type thrusts with the best depths); the stricter test of the width (Q-68) is run after the STATS fits, so that its effect on the fits is seen.
- b. Q-46. "Yes, agree": the gap in the in-slab depths below the slab top is made by the band, not a real boundary; no change to the rules; the in-slab depth model reads all events with their weights; the figure stays a check figure of every run.
- c. Q-74. "nah, no limitation. It is what is is. Do you have the fm for those events, including outer rise, just in case?" The 9 events of 17g's outer rise that lie inside the crustal area east of the inset (largest Mw 5.5) stay as the rules class them (5 Antarctic interface, 3 crustal forearc, 1 split); not stated as a limitation; the inset is not changed. Mechanisms: 91 of the 187 events of Mw ≥ 4.5 at 44.5–47.2° S have one (outer rise: 49 strike-slip, 24 normal, 12 oblique, none reverse), saved in `trials/q74/mechanisms_45-47S.csv`.
- d. "Yes, accept": the 17 class changes among the 52 moved events (35 unchanged; depth 8, epicentre 3, both 5, rule 1). Five 17g outer-rise events now lie just east of the edge at 39–42° S and are in-slab or split in-slab / crustal (largest 1998-04-01 Mw 6.7, 2000-12-20 Mw 6.4); the in-slab events that became shallower are interface (2015-06-20, 2010-09-30) or split (2010-05-27, 2022-11-13); 2013-09-29, split in 17g, is interface.
- e. Q-60. "Yes, keep two": the shares keep two magnitude ranges (below and from Mw 5.5), no third. Interface share over the shallow slab 0.66 / 0.71 / 0.76 at Mw 4.5–5.5 / 5.5–6.5 / ≥ 6.5 (88 events in the last); 1 440 events of Mw ≥ 4.5 take shares. The other half of Q-60 (how other models do it, a default depth with a large σ) is not done.
- f. D-CAT-23. After my first list: "PLaced the references. recheck" (comte_pardo_1991, dorbath_etal_1990, benavente_etal_2022). On the revised list: "Yes, accept all". Accepted:
  - interface (8): 1784 Arequipa (dorbath_etal_1990 p. 575, comte_pardo_1991 p. 34, benavente_etal_2022 p. 10, bravo_2026 p. 139); 1796 Copiapó and 1851-04-02 (bravo_2026 p. 139, Tabla A1); 1833-09-18 (dorbath_etal_1990 p. 575, comte_pardo_1991 p. 35); 1871-10-05 (comte_pardo_1991 p. 37, sippl_2023 p. 6); 1913-07-28 (dorbath_etal_1990 p. 576); 1933-02-23 (comte_pardo_1991 p. 40); 1960-05-22 10:30 (cifuentes_1989 pp. 667–669);
  - in-slab (18): 1870 Calama (comte_pardo_1991 p. 37); 1913-08-06 (dorbath_etal_1990 p. 576, comte_pardo_1991 p. 40); 1910, 1915, 1953-12 (bravo_2026, astiz_1988 p. 130); 13 events at 80–630 km of astiz_1988 Table A (pp. 130–131);
  - crustal (3): 1879 Magallanes (bravo_2026 p. 121, lomnitz_2004 p. 373); 1927-11-21 Aysén (barrientos_2018 p. 468); 1715-08-23 on the Purgatorio fault with Mw 7.1 ± 0.2 (benavente_etal_2022 pp. 1, 10; bravo_2026 p. 25), which raises the largest weight-1 forearc event from 7.0 to 7.1;
  - left by rule: 1878 (comte_pardo_1991 p. 38 intraplate, bravo_2026 and lomnitz_2004 interface: split stays); 1821 and 1600-02-28 (interface by the Mw ≥ 8 rule; their Mw to the literature brief); 1543, 1582, 1681, 1831, 1906-12-26 (in the interplate analysis of comte_pardo_1991 without evidence); 1925, 1940-10-04, 1946-08-02, 1928-12-02 (split).
  - Seven of the rows change a class (1796, 1833, 1851, 1871, 1933 split → interface; 1913-07-28 outer rise → interface; 1913-08-06 split → in-slab), plus 1715 and the 1960 foreshock. 49 events of Mw ≥ 7 keep a class by rule (`m7_by_rule.csv`): 32 with nothing in the papers, 17 where the papers do not settle it.

### Questions for Pablo
1. An event with no slab under it and a depth of 50–300 km is classed crustal (6 events of Mw ≥ 4.5, largest 5.1: three of the Aysén 2007 swarm with ComCat depths of 55–60 km among them). Recommend: keep; psha_chile8 left them unclassified, D-CAT-22 asks for a class.
2. The band ends sharply where the slab top passes 60 km; the 50–65 km fade is gone. Recommend: keep (D-CLS-08), and let the calibration brief test it with the width.
3. 1913-08-06 is in-slab by the literature but keeps its low-quality depth of 25 ± 20 km (slab top 29 km); D-CLS-02 assigns a depth only where there is none. Recommend: leave (north of 17.1° S, outside every source).
4. The three new PDFs are named `comte_pardo_1991`, `dorbath_etal_1990`, `benavente_etal_2022`, not in the key style. Recommend: rename to `comte_1991`, `dorbath_1990`, `benavente_2022` when the REFERENCES rows are written (the overrides file cites authors and years, not keys).
5. Two run ids per catalogue now (`cat-04` built, `cat-05` classified). Recommend: keep, and tell STATS to read `cat-05`.

### Requests for other sessions
- Orchestrator: the decisions above into DECISIONS (D-CLS-01 class list with non-earthquake and no "unclassified"; D-CLS-03 band to a slab top of 60 km without the fade; D-CAT-01 current run `cat-05`; D-CAT-23 done, 49 left by rule); Q-46 and Q-74 closed, Q-69 offset closed and width to Q-68, Q-60 half answered; REFERENCES rows for the three new papers; `data/raw/README.md` rows for the Slab2 dip and strike grids and the 30 override rows (`CHANGES.md`).
- Calibration brief (Q-68), after the STATS fits (Pablo, 20 Nov), with the change of the fits between 15 km and the tested width reported: the width (trial in `trials/band_width/` as a start), the sharp lower end, the mechanism factor 3.9 (measured with psha_chile8's band), the crustal fractions.
- STATS: read `runs/catalog/cat-05/catalog.csv`. `w_nonquake` replaces `w_unclassified`; `basis` is new; the in-slab depth model uses the weights (b); the forearc has a weight-1 event of Mw 7.1 (1715).
- FIG: the class colours are copied in `class_figs.py` because `psha9.common.plots` does not exist yet; candidates: class map, depth below the slab top, the band figure.
- Literature brief: Mw of 1821 (8.2 in the catalogue; Ms 7.0 in comte_pardo_1991 p. 34; not among the great events of dorbath_etal_1990) and of 1600-02-28 (Mw 8.1, days of the Huaynaputina eruption); the 32 events with nothing in the papers. Cited as sources but not in `refs/`: Giovanni et al. (2002), Vigny and Klein (2022), Martinic (1988), Ammirati et al. (2020), Comte et al. (1986), Beck et al. (1998), Christensen and Ruff (1987), Thouret et al. (2002), Greve (1964), Montessus de Ballore (1911–1916), Abe (1981), Gutenberg and Richter (1954), Duda (1963), the supplement table S1 of candia_2026.

### Learnings (proposed lines)
- Interface-type thrusts with the best depths sit on Slab2 (median 1 km below; segments −1 to +4 km) and scatter 7 km, no more than their depth errors: the data give no offset and cannot resolve a width; ±15 km holds 95 % of them. Offshore they read 4 km below, the known one-sided depth bias.
- Depth alone hardly beats a constant interface share with our depths (Brier 0.218 against 0.223) and clearly does with the depths of riedelhornig_2026 (0.18 against 0.25); the width matters mostly through the interface total (11 % high at 15 km on the events with a mechanism).
- The gap in the in-slab depths just below a shallow slab top is made by the interface band and by counting weight-1 events only; with weights the distribution is continuous.
- Moving the band's limit from a slab top of 50 to 60 km turns historical events without a depth near Copiapó (slab top 55 km) from in-slab into split.
- For the historical events of southern Peru and northern Chile, comte_pardo_1991 and dorbath_etal_1990 state classes with reasons (tsunami, inland damage); Tabla A1 of bravo_2026 gives classes without a basis and disagrees for 1878.
- A width test run ahead of its brief was stopped by Pablo: tuning waits for the brief that owns it, and the method must stay simple and explainable.
- The classification of 200 000 events takes 9 s; the estimate from psha_chile8 (minutes) was far too high.

### Left to do
- Calibration of the weights (Q-68) with the width, and the literature half of Q-60.
- 49 events of Mw ≥ 7 still classed by a rule; the Mw of 1821 and 1600-02-28.
- `docs/methods/CLASSIFICATION.md` still describes a band set from data with an offset; not updated in this brief.
- The psha_chile8 sections figure and the sensitivity table of `classify_check.py` are not ported (the brief asked for the map, the depth figure and the shares).
- Paper, supplement and presentation figures: FIG.
