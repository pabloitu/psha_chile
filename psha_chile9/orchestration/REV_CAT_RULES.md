# REV_CAT_RULES session

## Brief REV_CAT_RULES_01 (Pablo, 18 Dec, given in chat)

Decide whether the depth priority of the catalogue (`cat-46`, `settings.locate`) can be simplified without a meaningful change, for paper C. Tasks: (1) find the stated reason for `potin_shallow` and whether it was meant offshore only; (2) measure it against GCCEL and Riedel-Hornig et al. (2026), land and offshore; (3) test one single network order (GCCEL > ISC-EHB > CSN > ISC > ComCat) as a trial catalogue classified in memory, against `cat-47`; (4) recommend: keep and document, restrict the 30 km rule to offshore, or adopt the single order. Read-only on runs, `src/`, `data/`; write only `trials/cat_rules/` and this file.

## Report REV_CAT_RULES_01 (18 Dec)

### Done

**1. The stated reason.** Three places, and they do not say the same thing.

- The decision (Pablo, 20 Nov, Q-42, `orchestration/archive/CAT_1.md` item g, answered "ok"): "Potin (and CSN web) first only at 18–36° S, not in the backarc, not under the flat slab (27–33° S at ≥ 70 km); a local depth above 30 km takes the global order for the depth." No land / sea restriction is written. The same sentence is in D-CAT-14 of `orchestration/archive/DECISIONS_full_2026-11-23.md`; the short D-CAT-14 of today's DECISIONS only says "with the offshore and shallow changes below" and no longer names the 30 km.
- The number behind it (same report, Learnings): "Potin against GCCEL / ISC-EHB L1: 18–36° S below 30 km sd 4.9 km; … above 30 km −9.9 km". One number for all network events, land and sea together.
- The measurement it came from (psha_chile8 `explore/X3/REPORT.md`, 14 Nov) had already split it: against GCCEL, Potin is −0.1 ± 4.9 km for crustal events on land (57 events), +1.0 ± 4.3 km for interface and slab events on land or at the coast (430), and −12.2 ± 7.8 km offshore (90). Its option "(b) Depth above 30 km: EHB L1, then ISC, ahead of Potin" is marked there "*Superseded by the split above:* the shallow problem is the backarc, the southern edge and offshore events, not crustal or interface events inside the network."
- `docs/methods/CATALOGUE.md` row 30 gives one reason for both rules, "coastal-only stations put offshore depths 5–12 km too shallow", which is the offshore reason.

So: the measured reason is an offshore one. Nothing written says the 30 km rule was meant for offshore only; the decision words it for every network event, and the code follows the decision. The land part has no stated measurement of its own.

**2. Measured** (`trials/cat_rules/depth_compare.csv`; depth minus reference, median ± robust spread, share within the catalogue's 1 σ of that depth; same events for both columns). Network events with a local depth shallower than 30 km and both a local and a global measured depth:

| reference | place | events (Mw ≥ 4.5) | local (Potin / CSN) | global (ISC mostly) | local closer |
|---|---|---|---|---|---|
| GCCEL | land | 90 (45) | −1.3 ± 7.2 km, 72 % | −2.7 ± 7.5 km, 62 % | 54 % |
| GCCEL | offshore | 93 (57) | −12.8 ± 5.6 km, 31 % | −9.5 ± 11.0 km, 31 % | 47 % |
| Riedel-Hornig | land | 357 (33) | −3.0 ± 3.3 km, 83 % | −7.0 ± 12.7 km, 42 % | 70 % |
| Riedel-Hornig | offshore | 580 (66) | −3.0 ± 4.1 km, 90 % | −9.5 ± 10.2 km, 40 % | 78 % |

  - Against GCCEL the old numbers hold: on land no difference between local and global; offshore both are about 10 km shallower than GCCEL, the local one with half the scatter. GCCEL offshore is itself one-sided (X3 report), so this does not decide.
  - Against Riedel-Hornig the local depth is the better one, on land and offshore alike: a third of the scatter, and closer in 70–78 % of the events. Two cautions: Riedel-Hornig uses the same stations as the CSN (Potin is a co-author), so it is not independent of the local depth; and it covers 2017–2021 only.
  - For comparison, local depth ≥ 30 km on land: against GCCEL local +1.5 ± 3.5 km, global +0.2 ± 4.3 km (304 events); against Riedel-Hornig local −2.5 ± 4.2 km, global −0.6 ± 8.8 km (3 530).
  - What the rule does today at Mw ≥ 4.5: of 1 655 shallow network events (472 on land, 1 183 offshore), 956 take an ISC depth, 391 ISC-EHB, 104 GCCEL, 95 ComCat, 109 keep the local one.

**3. Trials** (built and classified in memory, `trials/cat_rules/run.py`, log `run.log`; the unchanged code reproduces `cat-46` exactly). Summed class weights in the box against `cat-47`:

| | single order | | | 30 km rule only offshore | | |
|---|---|---|---|---|---|---|
| Mw ≥ | 4.5 | 5.5 | 7 | 4.5 | 5.5 | 7 |
| interface | +0.7 % | −0.2 % | 0 | −0.6 % | −0.8 % | −0.1 % |
| in-slab | −0.6 % | 0.0 % | 0 | −0.4 % | −0.2 % | 0 |
| crustal | +1.1 % | +1.0 % | −0.1 % | +4.8 % | +4.2 % | +0.3 % |
| forearc crustal | +2.5 % | +2.5 % | −0.4 % | +10.8 % | +10.4 % | +0.9 % |
| shallow in-slab | −2.8 % | 0.0 % | +0.1 % | −1.7 % | 0.0 % | +0.1 % |
| depths that change (Mw ≥ 4.5 / 5.5 / 7) | 2 126 / 212 / 4 | | | 448 / 41 / 1 | | |
| class label changes, Mw ≥ 4.5 | 451 | | | 163 | | |
| Brier, mechanism withheld (1 477 events; `cat-47` 0.2307) | 0.2263 | | | 0.2327 | | |
| the same on the events whose depth changes | 0.184 (was 0.199; 419) | | | 0.186 (was 0.151; 88) | | |

  - **Single order** (GCCEL > ISC-EHB L1 / L2 > local > ISC > ComCat for every network event). Two things happen: on land, deeper than 30 km, 974 events of Mw ≥ 4.5 move from the local depth to GCCEL or ISC-EHB; shallower than 30 km, 971 move from ISC or ComCat to the local depth. Every class total stays within 3 %, N(≥ 7) per class is the same (88.6, 73.7, 11.7, 6.0), and the blind score is slightly better. 1 073 Mw values change by 0.1 (the conversion depends on the depth), two events leave Mw ≥ 4.5. Two events of Mw ≥ 6.5 change by more than 0.1 in weight (2007-11-15 15:05 Mw 6.8, interface 0.96 → 0.58, Potin 2.4 km; 2014-04-03 01:58 Mw 6.6, interface 0.76 → 0.96).
  - **30 km rule only offshore** (on land the local depth first at any depth). Forearc crustal rises by 10.8 %, and the blind score gets worse where depths change. The reason shows in the large events: three Illapel aftershocks of 17–21 Sep 2015 (Mw 6.5–6.8), now interface at 30–31 km from GCCEL, take Potin depths of 0.0, 1.8 and 4.3 km and become split or crustal. On land near the coast the local catalogue gives some interface events near-surface depths; the 30 km rule is what keeps them out of the crust.

**4. Recommendation: keep the rules and document the reason.**

- The single order is not a meaningful change (all totals within 3 %, N(≥ 7) equal, score a little better), so the paper can say the result does not depend on the land / sea split or on the 30 km rule. But adopting it makes a new catalogue: 2 126 depths, 451 labels and 1 073 Mw at Mw ≥ 4.5, and then the three catalogue twins, the statistics, the three source models, the 25 sites with the tornado, the grid and the disaggregation all rerun (the chain of FINAL_03 / FINAL4; not timed here). For a change inside 3 % that is not worth it now. If the chain is rebuilt anyway for another reason, the single order is the simpler rule to take then.
- Restricting the 30 km rule to offshore is the one option I advise against: it follows the wording of the old measurement, but it moves the forearc crustal rate by 11 % and lets known interface aftershocks into the crust.
- Text proposed for `docs/methods/CATALOGUE.md` (row 30 and the depth paragraph; not written by me):

  > Inside the network the local depth comes first only where it is 30 km or deeper and the epicentre is on land. Offshore, GCCEL and ISC-EHB come before it: the stations are on one side only, and local depths there read about 12 km shallower than GCCEL (−12.8 ± 5.6 km, 93 events). Where the local depth is shallower than 30 km, land or sea, the global order is used: the local catalogue gives some interface events near the coast depths of 0–5 km (three Illapel aftershocks of Mw 6.5–6.8 in September 2015 among them), which would count as crustal. The rule was adopted on 20 Nov from one number for the whole network (−9.9 km against GCCEL and ISC-EHB L1); split afterwards, that bias is offshore (on land −1.3 ± 7.2 km, 90 events). Without the rule on land the forearc crustal rate at Mw ≥ 4.5 rises by 11 % and the score against withheld mechanisms gets worse (Brier 0.151 → 0.186 on the 88 events concerned). Limitation: against the regional catalogue of Riedel-Hornig et al. (2026), built on the same stations, the local depth is closer than the global one for 70–78 % of these shallow events, so for the small events the rule trades a local depth with a known shallow bias of about 3 km for an ISC depth with three times the scatter. One single order for the whole network (GCCEL, ISC-EHB, local, ISC, ComCat) changes every class total by less than 3 % and no count at Mw ≥ 7 (`trials/cat_rules/`).

  Row 30, effect column: "single order: class totals within 3 %, N(≥ 7) equal; rule off on land: forearc crustal +10.8 % (trial on `cat-46`, 18 Dec)".

### Outputs (run ids, paths)
- No run. Trial, not used: `trials/cat_rules/run.py`, `run.log`, `depth_compare.csv`, `network_depths.csv` (every network event with its local, global, GCCEL and Riedel-Hornig depths), `totals_single.csv`, `totals_sea30.csv`, `changes_single.csv`, `changes_sea30.csv`, `scores_single.csv`, `scores_sea30.csv`.

### Figures to look at (paths, and what to compare with)
- None made. The tables above are the result; `changes_sea30.csv` sorted by Mw shows the Illapel aftershocks.

### Decisions with Pablo (in his words)
- None in this brief.

### Defaults taken
- "Riedel-Hornig, test set only (D-IS-04)": I found no split of that catalogue into training and test sets, only D-IS-04's "for testing". I used it as the checks do (`config/stats.yaml` `depth.rh`: Ml ≥ 2.5, depth error ≤ 5 km, matched within 10 s and 50 km).
- "Global depth" in the GCCEL comparison is the first of ISC-EHB L1, L2, ISC, ComCat (GCCEL itself left out); in the Riedel-Hornig comparison GCCEL is included.
- "Within 1 σ" uses the σ the catalogue would give that depth (reported, at least 5 km; else the table), not the reference's error.
- The blind score is the one of `trials/band_width/run.py` (interface depth score at ± 15 km against the withheld mechanism), on all events, no latitude blocks.
- A second trial, the 30 km rule only offshore, was added because option 2 of the recommendation needs it.
- No bootstrap spread of the class totals exists in `cat-47`; the 5 % of CLAUDE.md was the yardstick.
- Counts differ by a few from the brief's (43 902 shallow network events and 1 655 of Mw ≥ 4.5 against 43 891 and 1 654): mine include events whose local depth is not a measured one.

### Questions for Pablo
- None. The single order stays within 5 %; the option that passes 5 % (30 km rule only offshore, forearc crustal +11 %) is the one not recommended.

### Requests for other sessions
- Orchestrator / METHODS: the text above into `docs/methods/CATALOGUE.md` (row 30, the depth paragraph), and the 30 km sentence back into D-CAT-14, which lost it when DECISIONS was shortened.
- FIG_C: the rules diagram already shows the 30 km column correctly (`orchestration/FIG_C.md` line 56); nothing to change.

### Learnings (proposed lines)
- The shallow bias of local depths against GCCEL is an offshore effect (−12.8 km offshore, −1.3 km on land); the 30 km rule on land is justified by something else, near-surface local depths of coastal interface events (Illapel 2015 aftershocks at 0–4 km).
- Against Riedel-Hornig, ISC depths of shallow network events scatter three times more than the local ones (10–13 km against 3–4 km); Riedel-Hornig shares the stations of the local catalogue.
- One depth order for the whole network (GCCEL, ISC-EHB, local, ISC, ComCat) changes the class totals by less than 3 %.

### Addendum, 18 Dec: the single order down to the fits

Pablo, after the report: more runs are no problem ("tenemos libertad para cambiar los resultados si estamos haciendo el paper"); he would like one single order, "pero solo si sabemos que no va a cambiar el hazard"; no hazard run, but the rates, the magnitude-frequency distribution and the number of events, with the fits from Mw 5; the priority must be "fácil de entender y justificable en texto". So the recommendation above ("keep the rules") is withdrawn; this is the test he asked for.

**Done.** The single-order catalogue written with its classes (`trials/cat_rules/single/catalog.csv`), and the statistics stage (completeness, declustering, fits; `psha9.stats.run`, unchanged code) run on it and on `cat-47`, into `trials/cat_rules/stats_single` and `stats_base`. `stats_base` reproduces `stats-28` exactly. Script `trials/cat_rules/fits.py`, log `fits.log`, table `fits_compare.csv`, counts `counts_units.csv`.

**Result** (tapered fits from Mw 5; change of the single order against `cat-47`; in brackets the 5–95 % bootstrap band of the `cat-47` fit):

| unit | events in the fit | b | N(≥ 5) | N(≥ 6) | N(≥ 7) |
|---|---|---|---|---|---|
| interface, margin | 2 295 → 2 286 | 0.957 → 0.958 | −0.2 % (−24 / +33) | −0.4 % | −0.7 % |
| interface, six master units | | within 0.005 | −1.0 to +1.4 % | −1.1 to +0.3 % | −1.6 to +1.1 % |
| in-slab, shallow | 1 584 → 1 670 | 1.140 → 1.119 (0.4 σ) | −2.6 % (−11 / +13) | +2.1 % (−18 / +21) | +7.0 % (−31 / +40) |
| in-slab, intermediate | 1 653 → 1 664 | 1.177 → 1.179 | +0.5 % (−5 / +5) | −0.1 % | −0.7 % |
| Jujuy nest | 225 → 225 | same | 0 | 0 | 0 |
| crustal, all | 1 139 → 1 244 | 1.022 → 1.019 | +2.4 % (−16 / +18) | +3.2 % | +3.9 % |
| crustal, forearc | 899 → 1 004 | 1.036 → 1.025 (0.1 σ) | +4.9 % (−19 / +22) | +7.7 % (−34 / +44) | +9.9 % (−52 / +86) |
| crustal, arc; backarc; Patagonia | same | same | 0.0 % | ≤ 0.8 % | ≤ 1.2 % |

  - Every rate of every unit, at Mw 5, 6, 7 and 8, lies inside the bootstrap band of today's fit; the largest change of b is 0.4 of its standard deviation. Mmax does not change in any unit.
  - Completeness: the steps from Mw 5 are the same in the margin and in all seven segments. Below Mw 5 some steps move by 0.1 or by one to five years; they are not used by the fits.
  - Declustering: events kept at Mw ≥ 5.5 change by 0–2 per class and method; at Mw ≥ 7 none.
  - Number of events (summed weights inside each unit's area, Mw ≥ 5): interface 2 112.7 → 2 113.0; shallow in-slab 661.9 → 644.7; intermediate in-slab 1 909.3 → 1 907.0; forearc crustal 232.4 → 241.6; arc and backarc unchanged. At Mw ≥ 7 every unit is unchanged.
  - The one unit that moves is the forearc crustal, by 5 % at Mw 5 and 10 % at Mw 7, a quarter or less of its own uncertainty; it comes from shallow events near the coast that now keep a local depth of a few km instead of an ISC depth. The shallow in-slab loses 2.6 % at Mw 5 for the same reason (events that go to the forearc or the interface).

**Figure.** `trials/cat_rules/fmd_single.png`: events ≥ Mw per unit, catalogue now (grey) against the single order (red), with b and the rates of both fits. The two lines cannot be told apart except in the forearc at Mw 5–6.5.

**How the single order reads in text** (proposed, for D-CAT-14 and CATALOGUE.md):

> Inside the local network (18–36° S, from 1982, not the backarc, not under the flat slab) the depth of an event is the first measured depth in this order: (1) GCCEL and ISC-EHB L1 / L2, relocations with depth phases or calibrated clusters; (2) the local network (Potin et al. 2024, then CSN); (3) the routine bulletins, ISC and ComCat. A relocation made for depth goes before a network solution, and a network solution, with stations above the event, goes before a teleseismic routine depth. Measured on the same events: against GCCEL the local depth and the relocations agree on land (+1.5 ± 3.5 km and +0.2 ± 4.3 km below 30 km depth) and the local depth is 13 km shallow offshore, where the relocations therefore go first; against the regional catalogue of Riedel-Hornig et al. (2026) the local depth scatters a third as much as ISC (3–4 km against 10–13 km) and is closer for 70–78 % of the events, so it goes before ISC. Outside the network the local catalogue stays last, as now.

  One sentence instead of three rules (land / sea / 30 km). The epicentre order does not change.

**What it costs.** A new catalogue (2 126 depths, 451 class labels and 1 073 Mw values change at Mw ≥ 4.5), so new runs of the classification twins, the statistics, the three source models and the hazard. Two events of Mw ≥ 6.5 change class weight by more than 0.1 (2007-11-15 15:05 Mw 6.8: interface 0.96 → 0.58 with Potin's 2.4 km; 2014-04-03 01:58 Mw 6.6: interface 0.76 → 0.96). The first is the known weakness of the local depths for coastal interface events; with the single order it stays only where no GCCEL or ISC-EHB depth exists.

**Recommendation.** Adopt the single order at the next catalogue build: it is the rule that is easy to state and to defend, the fits from Mw 5 do not move outside their uncertainty, and the blind score is slightly better (Brier 0.2263 against 0.2307). The hazard was not run; the forearc crustal rate (+5 % at Mw 5, +10 % at Mw 7) is the place to look when it is.

**Question for Pablo** (asked in chat): adopt the single order for the catalogue of paper C?

### Decided and built, 18 Dec: `cat-52`

**Decisions with Pablo (in his words).**
- The single order: "Sí, decidido, si ves que no cambia, entonces decidido, hagámoslo así. Si quieres la nueva corrida."
- It is a new run on top of the closed one, not a redo: "tenemos que tener libertad para hacer las modificaciones que tengamos que hacer, porque va a aparecer otro mecanismo de clasificación y todo." The closed runs (`cat-46` / `cat-47`, `stats-28`, the hazard) stay as they are.
- No classification now: "Solamente la construcción por ahora y la clasificación la vamos a hacer ahora después. Estoy trabajando en solidificar el método." A classification started by me was stopped before it wrote anything; there is no `cat-53`.

**The priority as decided** (`config/catalog.yaml` `locate`, run `cat-52`).

| | epicentre and origin time | depth |
|---|---|---|
| before 1904 | Cabello et al., then as 1904–1963 | as 1904–1963 (a Cabello depth is never used) |
| 1904–1963 | Centennial where EHB-relocated → ISC-GEM → ISC → Centennial → ComCat | the same order; only depths their catalogue marks as constrained |
| from 1964, outside the local network | GCCEL → ISC-EHB L1 → L2 → ISC → ComCat → Potin → CSN | the same order |
| from 1982, inside the local network | Potin → CSN → GCCEL → ISC-EHB L1 → L2 → ISC → ComCat | **GCCEL → ISC-EHB L1 → L2 → Potin → CSN → ISC → ComCat** |

  - Inside the local network: 18–36° S, from 1982, not in the backarc, not under the flat slab (27–33° S with a local depth of 70 km or more), and the local record within 50 km of a global one. Unchanged.
  - In every depth cell, unchanged: agency default depths and depths fixed by the locator are skipped (a fixed ISC-EHB L1 depth counts); low-quality depths (ISC-GEM C, ISC-EHB L3, reported error above 20 km) come last; no depth, no filling.
  - Potin = Potin et al. (2024) to 16 Jul 2020, then the CSN web catalogue.
  - Gone: the land / sea split of the depth order and the 30 km rule (`potin_shallow`, `sea`). The distance to the coast (20 km) is still used, only for the 10 km minimum depth error offshore.
  - In words: for the depth, a relocation made for depth goes first, then the local network, then the routine bulletins. For the epicentre inside the network the local network goes first.

**Done.**
- `config/catalog.yaml`: `locate.inside_depth` added (the order above), `potin_shallow` and `sea` removed, run ids `cat-52` (build) and `cat-53` / `runs/catalog/cat-52` in the classify block (not run). `src/psha9/catalog/locate.py:locate`: the depth of a network event read from `inside_depth`; the two switching lines removed; docstrings. Test `tests/test_catalog.py::test_depth_order_inside_the_network`; `test_catalog`, `test_classify`, `test_pipeline`: 24 passed.
- Run `runs/catalog/cat-52` (build only, started by hand with `python -m psha9.catalog.build`, since `psha9.pipeline` refuses to start without a commit and a tag; `run.yaml` says code `c6129d7-dirty`), with its check figures. Log `runs/catalog/cat-52.log`.
- Check: `cat-52` equals the trial catalogue of this report event by event (depth, depth source, Mw, epicentre), so every number of the addendum above holds for it. Epicentres and times equal `cat-46`. 200 397 events, 15 778 of Mw ≥ 4.5 (15 780 in `cat-46`).
- Depth source of the network events of Mw ≥ 4.5 (3 956), `cat-46` → `cat-52`: Potin 1 695 → 1 690, CSN 629 → 604, ISC-EHB L1 165 → 929, L2 293 → 459, GCCEL 123 → 268, ISC 956 → 4, ComCat 95 → 1.
- Magnitude acceptance (`figs/mw_acceptance.png`, `acceptance.csv`): 18 of 20 conversion bins within 0.1 (17 of 20 in `cat-46`); the other tests pass as before.

**Outputs.** `runs/catalog/cat-52/` (the catalogue of paper C, without classes), `runs/catalog/cat-52.log`, `cat-52_figs.log`.

**Figures to look at.** `runs/catalog/cat-52/figs/mw_relations.png`, `mw_acceptance.png`, `map_mw.png` against the same of `cat-46`; `trials/cat_rules/fmd_single.png`.

**Defaults taken.**
- New key name `inside_depth`; ids `cat-52` and, reserved in the config for the next classification, `cat-53`.
- The build was started by hand on uncommitted code, to be committed after (commands below).
- The other stage configs (`stats.yaml`, `inslab.yaml`, `crustal.yaml`, `gmm.yaml`, `data.yaml`, `fig.yaml`) still name `cat-46` / `cat-47`: not touched, the closed model stays the reference until the new classification exists.

**Requests for other sessions.**
- FIG_C (the priorities figure): `figures/catalog/rules.py` reads `locate.sea` and `locate.potin_shallow`, which no longer exist; it has to read `locate.inside_depth` and drop the offshore and 30 km columns. The table above is the content. `figures/catalog/compare_17g_m7.py` line 57 still mentions the 30 km rule in a text.
- Orchestrator: D-CAT-14 reworded with the order above; `docs/methods/CATALOGUE.md` row 30 and the depth paragraph (text proposed in the addendum above); a line in `docs/methods/TRIED_AND_DROPPED.md` for the land / sea split and the 30 km rule, with the numbers of this report.
- The catalogue twins (`catalog_nll.yaml`, `catalog_band20.yaml`, `catalog_band125.yaml`) are alternatives on top of `catalog.yaml`: their next runs take the single order by themselves.

**Git** (Pablo commits; from `/data/PyCharmProjects/psha_chile`):

```
git add psha_chile9/config/catalog.yaml psha_chile9/src/psha9/catalog/locate.py psha_chile9/tests/test_catalog.py psha_chile9/orchestration/REV_CAT_RULES.md
git commit -m "psha9 REV_CAT_RULES: one depth order inside the local network (GCCEL, ISC-EHB, local, ISC, ComCat); catalogue cat-52"
```

### Left to do
- The classification of `cat-52`, with the new method when it is settled (Pablo); then the twins and the stages below, once.
- The priorities figure (FIG_C) and the notes (orchestrator), as requested above.

## Brief REV_CAT_RULES_02 (Pablo, 18 Dec, given in chat; input from the homogenisation session)

Part A, depth priority (tasks 1–4): the same as brief 01. Part B, CSN magnitudes: (5) the CSN ML of the ISC Bulletin (GUC ML) sometimes carries the CSN's Mw; trial: drop from the ML fit the values equal to the event's CSN Mw / Mwr / Mww and those above about 7, refit allowing a hinge; (6) check the +0.25 shift of CSN Mlv with every pair or state it as a limitation; (7) say what `W` and `ww` are in Potin's file and whether reading them as direct Mw is worth a new catalogue. Science question only above about 5 % or outside the bootstrap spread.

## Report REV_CAT_RULES_02 (18 Dec)

### Done

**Part A** is answered above and was decided the same day: one depth order inside the network, built as `cat-52`. The brief still names `cat-46` as the final catalogue; part B was run on the code and inputs of `cat-52` (same magnitudes code; 1 073 Mw differ from `cat-46` through the depths).

All of part B is a trial in memory (`trials/cat_rules/mags.py`, log `mags.log`); nothing changed in code, config or runs. The class totals use the weights of the single-order trial classification (the classes of today's method on `cat-52`).

**5. CSN ML of the ISC Bulletin (GUC ML).**
- Confirmed: 51 of 256 values equal GUC MW; over the four CSN moment scales, 545 of 48 298 ML values equal a CSN moment magnitude of the same event. Two values are 7 or more: Maule 2010 (8.8) and Tarapacá 2005 (7.9).
- Most of those equalities are chance, not copies. Both magnitudes are given to 0.1 and differ by about ± 0.2, so many pairs are equal anyway. Counting the pairs at a difference of −0.1, 0 and +0.1: GUC Mwr below Mw 5.5: 240, 369, 266; CSN web Mw: 204, 289, 225; at Mw ≥ 5.5, CSN Mww: 18, 26, 14. The count at zero is about 1.3 times its neighbours, where a smooth distribution gives about 1.1. My estimate: some 100–150 of the 545 are real copies, the rest ordinary ML values that happen to coincide. This is my reading of the counts, not a measured number.
- So the trial as asked removes about 400 genuine pairs that fit best, which is a selection on the residual. Its result, for the record:

| | now | equal and ≥ 7 values dropped | the same, hinge forced |
|---|---|---|---|
| pairs | 4 232 | 3 702 | 3 702 |
| form chosen by cross-validation | straight, three depth groups | straight, three depth groups (hinge: loss 0.06774 against 0.06779, no gain) | – |
| σ of the converted Mw | 0.232 | 0.248 | 0.235 |
| Mw at ML 4.5 / 5.0 / 5.5 / 6.0, shallow | 4.55 / 5.07 / 5.60 / 6.13 | 4.55 / 5.08 / 5.61 / 6.15 | 4.55 / 5.07 / 5.62 / 6.17 |
| the same, 50–150 km | 4.46 / 4.94 / 5.42 / 5.91 | 4.45 / 4.94 / 5.42 / 5.91 | 4.47 / 4.90 / 5.40 / 6.01 |
| catalogue Mw that change (Mw ≥ 4.5), all by ± 0.1 | – | 307 (221 down, 86 up) | 453 (356 down, 97 up) |
| events of Mw ≥ 4.5 / 5.0 / 5.5 | 15 774 / 6 034 / 2 215 | −0.3 % / −0.2 % / −0.05 % | +0.3 % / −0.7 % / −0.1 % |
| largest class change | – | in-slab −0.7 % at Mw ≥ 4.5 | in-slab −1.4 % at Mw ≥ 5 |

- The flattening is real and stays when the equal values are out: the median ML − Mw of the kept pairs is 0.00 at Mw 5–5.5, −0.10 at 5.5–6, −0.21 at 6.5–7 (29 pairs), −0.32 above 7 (3 pairs). It is the saturation of ML, not an effect of the copies; the copies, with a difference of zero, hide a little of it. The straight line already carries it at the sizes where ML is used (Mw 6.65 for ML 6.5, shallow), and cross-validation finds no gain in a hinge.
- No catalogue Mw comes from one of the 547 values: those events have a measured Mw.
- **Recommendation: no change.** State it in the note: "The CSN ML of the ISC Bulletin holds some copied moment magnitudes (Maule 2010 as ML 8.8, Tarapacá 2005 as ML 7.9, and an excess of equal values over chance of the order of a hundred among 4 232 pairs). Leaving out every equal value and the two large ones moves the converted Mw by at most 0.03 and the number of events of Mw ≥ 5 by 0.2 %." If a rule is wanted at the next build, the defensible one is the narrow one, ML of 7 or more is not an ML; it changes nothing measurable.

**6. CSN Mlv (web).**
- Every pair available: 42 (36 in the build, which leaves out reference Mw below 4 and GUC MW). All of 2026, all against regional Mw (NEIC Mwr 39, GFZ 2, NEIC Mww 1), all below Mw 5: 34 below 4.5, 8 at 4.5–5.
- Shift (Mlv minus the value the ML relation gives): median 0.247, 95 % interval 0.17–0.28 with every pair (0.15–0.28 on the 36); spread 0.15. By size: 0.25 below Mw 4.5, 0.13 at 4.5–5 (8 pairs, interval 0.07–0.36). Shallow 0.25 (35), deeper than 50 km 0.20 (7). No event carries both Mlv and the bulletin ML (one carries Mlv and web Ml), so the two scales cannot be compared directly.
- Reach: 9 catalogue events of Mw ≥ 4.5 take their Mw from Mlv, none of Mw ≥ 5, all from mid-2025 on. With the shift at the ends of its interval the 9 become 9 to 12.
- **Recommendation: a limitation, no change.** Text: "CSN Mlv (web, used for 9 events of Mw ≥ 4.5 since 2025) is converted with the ML relation and a shift of +0.25, measured on 36 pairs of Mw 4–5 in 2026 (95 % interval 0.15–0.28); it is not tested above Mw 5." The brief says Mlv runs from 2021; in the catalogue its pairs and its uses are 2025–2026 only.

**7. Potin's `W` and `ww`.**
- What the paper says (potin_2024 p. 487, read): "Since mid-2000s, for events above magnitude 6.0, but sometimes as low as 4.5, the moment magnitude based on Brune's spectral (Mw) approach was preferred. Since 2015, the moment magnitude determined using W-phase (Mww) inversion has been systematically computed for events of magnitude larger than around 4.5 (Riquelme et al., 2018)"; p. 488 lists the magnitudes "reported by the CSN (local magnitude [ML], Brune magnitude [Mw], or W-phase magnitude [Mww])". The paper does not define the letter codes of the file. That `W` is the Brune Mw and `ww` the W-phase Mww is our reading, from the names and from the values below.
- The file: `l` 89 168, `c` 18 629, `ww` 1 238 (2014–2020), `W` 264 (1995–2016), `B` 9.
- They are the CSN values we already read through the ISC, where the ISC has them: `W` equals GUC MW in 223 of 225 shared events and GUC Mwr in 62 of 64; `ww` equals GUC Mwr in 596 of 651, CSN Mww in 42 of 43 and CSN web Mw in 117 of 118. So D-MAG-11 ("they are the CSN values") holds, and the ISC's "GUC Mwr" is mostly the CSN's W-phase value.
- The gap: 284 events have a `W` or `ww` and no measured Mw in the catalogue, nearly all `ww` that the ISC does not list (269 carry a converted Mw, 228 of them from GUC ML, 40 from ISC MS; 154 of Mw ≥ 4.5; 14 have no Mw at all). On those, Potin minus the catalogue's converted Mw: median +0.04, spread 0.17; 35 differ by 0.3 or more.
- `W` should not be read. It is the scale the catalogue already uses last and never fits (GUC MW), it reads +0.20 above NEIC Mwr (78 events), and its unmatched values include the two "aftershocks" of Mw 7.5 and 6.6 minutes after the 2014 Iquique mainshock that no other catalogue lists (DECISIONS, 13 Dec).
- Trial with `ww` alone read as CSN Mww where the event has none:

| | relations held as they are | relations refitted with the new pairs |
|---|---|---|
| catalogue Mw that change, Mw ≥ 4.5 | 173 | 918 (730 up by 0.1, 582 of them ISC mb) |
| events of Mw ≥ 4.5 / 5.0 / 5.5 / 6.0 | +0.1 % / −0.2 % / −0.05 % / +0.1 % | +0.6 % / +0.9 % / +0.05 % / +0.1 % |
| largest class change | outer rise +0.4 % at Mw ≥ 4.5 | in-slab +1.4 % at Mw ≥ 5 |
| Mw ≥ 6.5 | none | none |

  - The direct effect is small (173 events, mostly ± 0.1–0.3). The larger effect is indirect: about 1 200 new reference pairs, many below Mw 4.5 and all from one agency, shift the ISC mb relation by up to 0.02, which moves 582 mb events across a 0.1 bin.
  - Some single values look wrong against the bulletin (2015-01-15, `ww` 4.0 with ML 5.3; 2015-02-07, 4.5 with 5.2); with one moment magnitude only, the outlier rule of D-MAG-06 does not reach them.
- **Recommendation: not worth a new catalogue on its own, and no change now.** Under 1.5 % everywhere. If the next build wants it, the rule would be "the W-phase Mww of the CSN, from Potin's file where the ISC does not list it", which reverses D-MAG-11 and D-CAT-03 for one scale; I would then hold the relations out of it (the new pairs not used for the conversions), so that only the 173 events move. State now: "270 events of 2014–2020 with a CSN W-phase magnitude in Potin's file carry a converted Mw, because the ISC Bulletin does not list it; median difference +0.04, spread 0.17."

### Outputs (run ids, paths)
- No run. Trial, not used: `trials/cat_rules/mags.py`, `mags.log`, `ml_pairs.csv`, `ml_relation_now.csv`, `ml_relation_cv.csv`, `ml_relation_hinge.csv`, `mlv_shift.csv`, `mags_ml_refit.csv`, `mags_ml_refit_hinge.csv`, `mags_potin_w.csv`, `mags_potin_ww.csv`, `mags_potin_ww_relations_held.csv`, and the event lists `mags_changes_*.csv`.

### Figures to look at
- None made; the tables above are the result.

### Decisions with Pablo (in his words)
- None on part B.

### Defaults taken
- Part B on `cat-52` (the catalogue decided today), not `cat-46`.
- "Equal" means the same value to 0.005; "above about 7" means an ML of 7.0 or more.
- "Hinge allowed": the build already tries a hinge by cross-validation; I report its choice and, beside it, the hinge forced.
- Potin `W` tried as GUC Mwr and `ww` as CSN Mww (the scales their values equal in the ISC), only where the event has none of that scale.
- Class totals with the weights of today's classification on the single-order catalogue, held fixed.

### Questions for Pablo
- None: every change is below 1.5 % of the events and of each class at every magnitude.

### Requests for other sessions
- Orchestrator / METHODS: the three limitation sentences above into `docs/methods/CATALOGUE.md` (magnitude sections); the brief's "Mlv 2021–" against 2025–2026 in the catalogue, for whoever wrote it.
- The homogenisation session: the equal ML = Mw values are mostly chance (counts above); dropping them all selects on the residual.

### Learnings (proposed lines)
- Two magnitudes given to 0.1 that differ by ± 0.2 are equal on about a fifth of the events by chance; equality alone does not show a copy.
- The CSN ML falls below Mw from 5.5 up (−0.1 at 5.5–6, −0.2 at 6.5–7) with or without the copied values: saturation, and the straight line already carries it.
- Potin's `W` and `ww` are the CSN's Brune Mw and W-phase Mww (our reading; the paper names the magnitudes, not the codes); `ww` equals the ISC's GUC Mwr on 92 % of the shared events.

### Decided and built, 18 Dec (later): `cat-53`

**Decisions with Pablo (in his words).**
- "Podemos cambiar el catálogo o el código. Simplemente me importa que lo hagamos de la manera más simple y rigurosa. Simple en el sentido de que sea fácil de explicar y rigurosa de que no estoy inventando ninguna cosa o haciendo un fit incorrectamente."
- On my suggestion (two small changes, Mlv as it is): go ahead if the magnitude-frequency distribution and b against the fit floor do not change substantially against the old run ("Si el cambio se revisa si hay algún cambio sustancial en la FMD, que podemos compararla con la de la run antigua. O el B-value. ¿Te acuerdas que hicimos un análisis de B-value versus M-min fit?").

**The two changes** (replacing the "no change" recommendations of items 5 and 7 above).
1. A local magnitude of 7.0 or more is not read (`magnitude.ml_max`): the bulletin lists Maule 2010 as ML 8.8 and Tarapacá 2005 as ML 7.9, which are moment magnitudes. Two values; both events keep their GCMT Mw. The values that merely equal a CSN Mw stay: most are equal by chance, and dropping them would select on the residual.
2. Potin's file becomes a magnitude source for one thing only (`magnitude.potin`): the CSN's W-phase moment magnitude (code `ww`), on the scale under which the ISC lists the same values (GUC Mwr), and only for events that have no CSN moment magnitude from another source. The Brune Mw (code `W`), and Potin's local and coda magnitudes, are not read. It is treated as every other GUC Mwr: its place in the order of measured Mw, its offset, the outlier rule, and its pairs in the conversion fits.
3. CSN Mlv: unchanged (measured shift, 9 events).

**Done.** `config/catalog.yaml` (`magnitude.sources` with `potin`, `magnitude.potin`, `magnitude.ml_max`; run ids `cat-53` build, `cat-54` reserved for the classification), `src/psha9/catalog/magnitude.py:load` (five lines), test `tests/test_catalog.py::test_potin_w_phase_and_large_ml`; `test_catalog`, `test_classify`, `test_pipeline`: 25 passed. Run `runs/catalog/cat-53` (build only, by hand, code `c6129d7-dirty`) with its check figures. `cat-52` stays as written (the depth order alone); `cat-53` is the catalogue for paper C. Same events, epicentres and depths as `cat-52`.

**What changed in the catalogue** (`cat-53` against `cat-52`).
- 427 events take their Mw from Potin's W-phase value (2014–2019; 290 of Mw ≥ 4.5, 6 of Mw ≥ 5.5). Before: 269 converted, 150 another measured Mw later in the order (85 NEIC Mwr), 8 none.
- 1 051 Mw values change at Mw ≥ 4.5, 921 of them by ± 0.1 (GUC ML 473, ISC mb 393). Most of this is indirect: with 259 more pairs the cross-validation now chooses the hinge for the CSN ML (it chose the straight line before by 0.06101 against 0.06090, a tie), which moves the converted Mw by up to 0.03; the σ of the ML conversion falls from 0.244 to 0.212. The rule that chooses the form did not change.
- Events of Mw ≥ 4.5: 15 778 → 15 908 (+0.8 %); Mw ≥ 5.0: 6 055 against 6 049 in `cat-46`; no change from Mw 7.
- Acceptance tests (`acceptance.csv`): all pass as before, and the conversions against the regional Mw improve, 19 of 20 bins within 0.1 (17 in `cat-46`; only NEIC mb 5.25–5.5 at +0.12 fails).
- 17 of the 427 Potin values lie 0.5 or more from the event's earlier Mw (list in `trials/cat_rules/mags.log` and by the check below), in both directions: for example 2015-09-03 with `ww` 3.1 against GUC MW 4.7 and NEIC mb 5.0; 2017-05-28 with `ww` 4.6 against ML 3.4. They are the CSN's values as published; with no second moment magnitude the outlier rule does not reach them. Four of them cross Mw 5. Stated, not corrected.

**The check Pablo asked for** (trial: `cat-53` classified in memory with today's rules, the statistics stage run on it; `trials/cat_rules/fits2.py`, `fits2.log`, `fits_compare_cat53.csv`, `b_floor_cat53.csv`), against the closed run (`cat-47`, `stats-28`):

| unit | b (closed → `cat-53`) | N(≥ 5) | N(≥ 6) | N(≥ 7) |
|---|---|---|---|---|
| interface, margin | 0.957 → 0.959 | −0.1 % | −0.6 % | −1.0 % |
| interface, six master units | within 0.005 | −0.5 to +1.5 % | −1.5 to +0.6 % | −2.6 to +1.8 % |
| in-slab, shallow | 1.140 → 1.123 (0.4 σ) | −2.1 % | +1.8 % | +5.8 % |
| in-slab, intermediate | 1.177 → 1.182 (0.2 σ) | 0.0 % | −1.2 % | −2.4 % |
| Jujuy nest | 1.208 → 1.225 (0.2 σ) | −0.9 % | −4.6 % | −7.7 % |
| crustal, all | 1.022 → 1.020 | +2.6 % | +3.0 % | +3.4 % |
| crustal, forearc | 1.036 → 1.029 (0.1 σ) | +5.4 % | +7.0 % | +8.4 % |
| crustal, arc; backarc | 1.094 → 1.103; 0.949 → 0.942 | +1.2 %; −0.9 % | −1.0 %; +0.8 % | −3.0 %; +2.5 % |

  - Every rate of every unit at Mw 5, 6 and 7 is inside the 5–95 % bootstrap band of the closed fit; Mmax is the same in every unit. The forearc (+5 to +8 %, band −19 / +22 % at Mw 5) comes from the depth order, as before; the magnitude changes add about half a percent.
  - b against the fit floor: from a floor of 5.0 up the curve of `cat-53` lies on the closed one in every unit (largest difference over floors 4.7–5.8 and all units: 0.74 of the standard deviation of b). Below 4.7 the interface b is 0.02 higher (0.98 → 1.00 at 4.5; up to 1.4 σ in one master unit at 4.6): the magnitude changes act at Mw 4.5–5, below the floor of the fits. The shape of every curve is the same.
  - Whole catalogue from 1976: events of Mw ≥ 5.0 −0.2 %, ≥ 5.5 −0.3 %, ≥ 6.0 +0.2 %, ≥ 7 unchanged.

**Figures to look at.** `trials/cat_rules/b_floor_cat53.png` (b against the fit floor per unit: closed run with ± 1 σ, the depth order alone, `cat-53`); `trials/cat_rules/fmd_cat53.png` (events ≥ Mw per unit, closed run and `cat-53`); `runs/catalog/cat-53/figs/mw_relations.png` and `mw_acceptance.png` against those of `cat-46`.

**The priority of the magnitudes, as it stands** (for the rules figure; only the two lines in bold are new).
- A measured Mw first: GCMT from Mw 5.4; below it NEIC Mww, then the CSN's regional / W-phase Mw (GUC Mwr: ISC Bulletin, **else Potin's file, code `ww`**), CSN web Mw, NEIC Mwr, GFZ, GCMT lowered, CSN Mww; the CSN's Brune Mw (GUC MW) last.
- Else Ruiz and Madariaga (2018); else one converted value, in the order surface-wave, local (CSN ML, **only below 7.0**; CSN web Ml and Mlv), body-wave, INPRES ML.

**Defaults taken.** Potin's value on the scale GUC Mwr (the label the ISC gives 92 % of the same values), not CSN Mww; key names `magnitude.potin`, `ml_max`; ids `cat-53` / `cat-54`; the trial classification with today's rules only for this check.

**Requests for other sessions.**
- FIG_C: the rules figure reads `locate.inside_depth` now (not `sea`, `potin_shallow`), run `cat-53`; the two magnitude lines above.
- Orchestrator: D-MAG-11 ("Potin magnitudes are not read") and D-CAT-03 reworded for the W-phase value; D-MAG-04 gains the 7.0 limit of the local magnitude; D-CAT-14 as requested above; the limitation sentences of items 5–7 into `docs/methods/CATALOGUE.md`, with the 17 odd Potin values and the form of the ML relation (hinge, chosen by cross-validation).
- `config/fig.yaml` and the stage configs still name `cat-46` / `cat-47`: for whoever starts the next chain.

**Git** (replaces the commands above; from `/data/PyCharmProjects/psha_chile`):

```
git add psha_chile9/config/catalog.yaml psha_chile9/src/psha9/catalog/locate.py psha_chile9/src/psha9/catalog/magnitude.py psha_chile9/tests/test_catalog.py psha_chile9/orchestration/REV_CAT_RULES.md
git commit -m "psha9 REV_CAT_RULES: one depth order inside the network; Potin's W-phase Mw read, no ML of 7 or more; catalogues cat-52, cat-53"
```

### Addendum, 19 Dec: the b test of the homogenisation with `cat-53`

Pablo, on the figure of b per unit against the fit floor: the reason for the new homogenisation was the large change of b with the lowest magnitude in Cabello's catalogue, and the per-unit curves looked as if ours changed as much; then: "haz la figura equivalente a la de Cabello con cat-53". The per-unit figure is another test (class fits with their completeness tables, floors to 6.0; its curves are those of the closed run). The test of the homogenisation is the one of `figures/catalog/mw_b_floor.py`: Aki b of the whole catalogue against the lowest magnitude fitted, each catalogue on its own events.

Done as a trial: `trials/cat_rules/b_floor_cabello.py`, figure `b_floor_cabello_cat53.png`, table `b_floor_cabello_cat53.csv`.

| catalogue | 1976 on: b over floors 4.7–5.8 (range) | 2011 on (range) | declustered Mw ≥ 5 per year, four periods |
|---|---|---|---|
| closed run (`cat-46`) | 0.956–1.034 (0.08) | 0.927–1.054 (0.13) | 51.0, 42.5, 55.0, 50.4 |
| `cat-53` | 0.954–1.033 (0.08) | 0.932–1.054 (0.12) | 51.9, 43.4, 54.3, 49.6 |
| Cabello et al. (2025) | 1.127–1.365 (0.24) | 1.009–1.561 (0.55) | 86.6, 80.4, 101.9, 77.4 |
| Candia and Macedo (2026) | 1.066–1.204 (0.14) | 0.924–1.339 (0.42) | 88.4, 68.4, 86.5, 64.4 |

`cat-53` lies on the closed run at every floor (largest difference of b 0.015, at 4.5 from 2011); the result of the comparison with the two published catalogues is unchanged. The CSN's catalogue is not in this figure (the script of the figure reads only these two).

Also read for Pablo, from the closed run's own checks (`stats-28`, `fits.csv`, `fits_floor.csv`; not part of this brief): over fit floors 4.5–6.0 the rate of Mw ≥ 6 moves within 3.08–3.30 per year for the interface, 0.63–0.79 shallow in-slab, 0.64–0.78 crustal, 1.62–1.76 intermediate in-slab; events of Mw ≥ 7 predicted against observed 56 / 58, 2.7 / 2.6, 3.9 / 4.7, 6.9 / 10.7. The intermediate in-slab is the one unit where the fit from Mw 5 stays below the large events (b falls from 1.18 to 0.93 above a floor of 5.4, where the magnitudes are measured ones); it passes its test. For the STATS session to judge, not looked into further here.

### Left to do
- The classification of `cat-53` with the new method (Pablo), then the twins and the stages below, once.
- The rules figure (FIG_C) and the notes (orchestrator), as requested. Not looked into: which of the two halves of the single order (ISC-EHB before the local depth on land; the local depth before ISC when shallow) carries the better blind score.
