# CAT session

Finished. Briefs and reports in `orchestration/archive/`: CAT_1 (`cat-02`), CAT_2 (classification, `cat-04` / `cat-05`), CAT_3 (literature and segments, `cat-06` / `cat-07`), CAT_4 (calibration and final catalogue, `cat-08` to `cat-15` / `cat-16`). `cat-17` (= `cat-16`) is in DATA_4. CAT_5 (alternative catalogue with NonLinLoc depths, `cat-18` to `cat-21`) is in `orchestration/CAT_5.md`.

## Brief CAT_06 (27 Nov): the final catalogue (final run, part 1)

**Goal:** one rebuild of the catalogue with the changes collected since the freeze (PLAN.md, "Final run"; D-ORC-06), nothing else. It replaces `cat-15` / `cat-17` as the catalogue of the model. STATS then runs once on it.

**Read first:** `psha_chile9/CLAUDE.md`; `orchestration/PLAN.md` ("Final run"); `orchestration/DECISIONS.md` (D-ORC-06, D-CAT-23, D-CAT-25, D-CLS-03, D-MAG-02, D-DAT-07); `orchestration/METHODS.md`, the "Final run" list in the report; `orchestration/CAT_5.md` (the state of `config/catalog.yaml`: `cat-18` / `cat-20`, with the new arc polygon); `docs/methods/CATALOGUE.md` and `CLASSIFICATION.md`, their flags.

**Changes, each small and already decided by Pablo:**
1. The new arc polygon in the Potin depth rule (already the config since 23 Nov; `cat-18` / `cat-20` have it).
2. The Moho fade at 40 km removed: one sharp crustal / in-slab boundary at the slab top (D-CLS-03).
3. The Mw ≥ 8 rule removed from the code; 1600-02-28 gets an "own criterion" interface row in the overrides file (D-CAT-23).
4. Aysén 1960 on the western trace of the Liquiñe–Ofqui duplex: reverse the lon / lat override rows 112–113 of `data/raw/catalog/manual/overrides_A6.csv` so the event takes the Centennial epicentre (D-CAT-25). First check that the Centennial epicentre lies on the western master trace (Canal Costa; Kanamori and Stewart 1979 place it at 45.5° S, 73.5° W, 0.4–3 km from that trace): give Pablo the distances of the Centennial, ISC-GEM and Kanamori–Stewart positions to the western and eastern traces of database A, and wait for his word on which position goes in the row.
5. One moment constant, 9.05, in `catalog/locate.py` (`NM`); it changes only the stored `mech_mw` column.
6. The class check figures on the seven segments; the acceptance tests and the other build figures drawn on the final build (the build figures were last drawn on `cat-04`).
Same frozen sources; nothing downloaded; no other rule, setting or override changes. The overrides file is in `data/raw`: these two edits are the ones the brief allows; add the CHANGES.md line.

**Tasks:**
1. Apply the changes; run the build and the classification as the next two run ids; `config/catalog.yaml` names them.
2. Compare with `cat-18` / `cat-20` (same arc polygon): class totals at Mw ≥ 4.5, 5, 6 and 7; the list of events of Mw ≥ 6 whose class weights changed, with the change that caused it; the Mw ≥ 7 table. One short table per change if you can separate them cheaply (four classification runs in `trials/` are fine).
3. Tests when code changes (the removed rule, the fade).
4. Proposed lines for `docs/methods/CATALOGUE.md` and `CLASSIFICATION.md` where a flag is now resolved (do not rewrite the notes).

**Defaults:** housekeeping decided by you and listed under "Defaults taken". The only question for Pablo is the Aysén position (change 4), unless the comparison shows something outside the bootstrap spread of the fits: then stop and say so.

**Out of scope:** the alternative NonLinLoc catalogue (it stays a tornado candidate); magnitudes, matching, depth rules, band width; STATS.

**Time:** build and classification minutes each, as before.

**Done when:** the two runs exist, the comparison is reported, Pablo has confirmed the Aysén row.

**Report:** below this brief, with the headings of CLAUDE.md. Last chat line: "Report written to `orchestration/CAT.md`."

## Report CAT_06 (27 Nov)

### Done
- Changes 1–6 applied, nothing else. Build `cat-22`, classification `cat-23`; `config/catalog.yaml` names them.
  1. New arc polygon: already in the config (as in `cat-18` / `cat-20`).
  2. Moho fade removed: `classify.by_depth` has crustal above the slab top and in-slab below, one sharp boundary (D-CLS-03); setting `classify.crustal.moho` removed.
  3. Mw ≥ 8 rule removed (code, the shares base, setting `classify.m_interface`); 1600-02-28 (`cl16000228200000`) has an "own criterion" interface row in `overrides_A6.csv` (petitbreuilh_2019 p. 4; Pablo, 22 Nov) (D-CAT-23).
  4. Aysén 1960 (`cl19600606055549`): the lon / lat rows 112–113 now give the Centennial epicentre (73.502° W, 45.700° S), was ISC-GEM (D-CAT-25). Distances to the traces of database A (`faults_A_2026-11-22`), km:

| position | Canal Costa (western master, 3 mm/yr) | Quitralco (west, 0.5) | Riesco–Mañihuales (east branch, 0.5) | Río Cuervo (eastern master, 3) | Punta Mano–Lago Yulton (east, 3) |
|---|---|---|---|---|---|
| Centennial (EHB), 73.502° W 45.700° S | 3.2 | 7.9 | 26.3 | 31.8 | 44.9 |
| ISC-GEM v13, 72.919° W 45.748° S (until `cat-20`) | 48.8 | 31.7 | 4.9 | 12.6 | 12.9 |
| Kanamori and Stewart 1979 (not read), 73.5° W 45.5° S | 0.4 | 21.0 | 44.8 | 32.4 | 45.7 |

  5. `NM` in `catalog/locate.py` uses 9.05: `mech_mw` of 3 002 events rises by 0.03 (median); nothing else reads it.
  6. Class check figures on the seven segments (`class_checks.segments`: 15.5, 19.1, 23.3, 26, 29.9, 32, 37, 45.55° S); the acceptance tests and the build figures drawn on `cat-22`.
- `CHANGES.md` (data/raw) § 8: the two override edits, and the Potin NonLinLoc table of CAT_5.
- Build check: `cat-22` differs from `cat-18` only in the Aysén lat / lon, the 1600 class hint and `mech_mw`.
- Class totals (summed weights):

| Mw ≥ | run | interface | in-slab | crustal | outer rise |
|---|---|---|---|---|---|
| 4.5 | cat-20 | 4972.5 | 8789.8 | 1295.8 | 688.0 |
| 4.5 | cat-23 | 4972.6 | 8781.0 | 1304.4 | 688.0 |
| 5 | cat-20 | 2130.9 | 3020.1 | 568.0 | 326.0 |
| 5 | cat-23 | 2131.1 | 3012.8 | 575.1 | 326.0 |
| 6 | cat-20 | 398.6 | 434.8 | 93.7 | 59.0 |
| 6 | cat-23 | 398.7 | 433.9 | 94.4 | 59.0 |
| 7 | cat-20 | 88.4 | 72.9 | 11.7 | 6.0 |
| 7 | cat-23 | 88.5 | 72.8 | 11.7 | 6.0 |

- Per change, Mw ≥ 4.5 (trial `t1`: the code changes on `cat-18`):

| change | interface | in-slab | crustal | events changed |
|---|---|---|---|---|
| Moho fade removed | +0.2 | −8.8 | +8.6 | 663 |
| Mw ≥ 8 rule removed + 1600 own row | 0 | 0 | 0 | 1 (interface either way; without its row it would be in-slab by `nodepth_deep`) |
| Aysén Centennial epicentre | 0 | 0 | 0 | 1 (crustal, arc sub-class, before and after) |
| shares of the other no-depth events | 0 | 0 | 0 | 0 |

- Events of Mw ≥ 6 with changed weights: 83, all from the fade. 74 are no-depth events whose shares moved (73 by under 0.01, 1963-12-03 by 0.03); 9 have a measured depth. The largest moves: 2002-04-18 Mw 6.6 at 60.6 km (crustal 0.03 → 0.18), 1987-03-06 Mw 6.0 at 42 km (crustal 0.47 → 0.59), 2020-09-11 Mw 6.2 at 54 km (crustal 0.06 → 0.16), 1988-02-22 Mw 6.6 at 65.5 km (crustal 0 → 0.03), 1963-12-03 Mw 6.3 (crustal 0.36 → 0.38). List: `trials/final_run/compare.md`.
- Mw ≥ 7: 179 events, 13 changed, all split no-depth events by ≤ 0.01; the table is `trials/final_run/m7_cat-23.csv`. Mw ≥ 7 by rule: 46 (was 47; 1600 now has its own row).
- Acceptance tests (`cat-22/acceptance.csv`): all pass except the three conversion bins that failed on `cat-04` too (NEIC mb 5.0–5.5: +0.11, +0.12; SJA ML 5.0–5.25: +0.10), the D-CAT-24 limitation. b range over floors 0.08–0.17; declustered Mw ≥ 5.5 rate within 14 % of its mean; N ≥ 7 observed 34 against 29–35 predicted.
- Tests: `test_no_moho_fade`, `test_great_event_without_depth_takes_the_shares`; all 74 tests pass.
- Nothing outside the bootstrap spread of the fits: every class total moves by under 1 %.

### Outputs (run ids, paths)
- `runs/catalog/cat-22` (build), `runs/catalog/cat-23` (classified); logs `runs/catalog/cat-22.log`, `cat-23.log`, `cat-22_figs.log`, `cat-23_figs.log`.
- Code: `src/psha9/catalog/classify.py`, `locate.py`; `tests/test_classify.py`; `config/catalog.yaml`.
- Data: `data/raw/catalog/manual/overrides_A6.csv` (rows 112–113 and a new last row), `data/raw/CHANGES.md` § 8.
- Trials (trial, not used): `trials/final_run/t1_code_on_cat-18/`, `compare.py`, `compare.md`, `m7_cat-23.csv`.

### Figures to look at
- `runs/catalog/cat-22/figs/mw_acceptance.png` against `runs/catalog/cat-04/figs/mw_acceptance.png`.
- `runs/catalog/cat-23/figs/class_band.png` (seven segments) against `runs/catalog/cat-20/figs/class_band.png`.
- `runs/catalog/cat-23/figs/sections/` against `cat-20`: the change shows only between 40 km and the slab top.

### Decisions with Pablo (in his words)
- Aysén 1960 position: "Centennial".

### Defaults taken
- The Aysén rows keep their override form (new value = Centennial, reference engdahl_2002) rather than being deleted, so the position stays documented.
- The 1600 row cites petitbreuilh_2019 p. 4 for the eruptive sequence and Pablo's 22 Nov words for the class.
- The class check segments use the latitude limits of D-IF-03 on the trench (15.5° S at the north, not 17.1° S).
- Plain-text tables in `compare.md` (no install of `tabulate`).

### Questions for Pablo
None.

### Requests for other sessions
- STATS (STATS_08): read `runs/catalog/cat-23` (`config/stats.yaml` still reads `cat-16`).
- FIG: `config/fig.yaml` reads `cat-15` / `cat-17`; CR: `config/crustal.yaml` reads `cat-17`. Move them to `cat-22` / `cat-23` when the final fits exist.
- DATA: the Puerto Williams coordinates (PLAN, final run item 12) are DATA's, not checked here.
- Orchestrator: STATUS row CAT → `cat-22` / `cat-23`; D-CAT-23 / D-CAT-24 "47 events of Mw ≥ 7 by rule" → 46, and 1600-02-28 "interface by own criterion" (no longer by the Mw ≥ 8 rule); D-CLS-03: the fade sentence can go; D-CAT-25 done.

### Proposed lines for the methods notes (flags now resolved)
- CLASSIFICATION.md flag 1 / row 13: "Resolved in `cat-23`: the Moho fade is removed; crustal above the slab top, in-slab below (663 events of Mw ≥ 4.5 change; crustal +8.6, in-slab −8.8)."
- CLASSIFICATION.md rule 3 / row 21: "Removed in `cat-23`; 1600-02-28 is interface by an own-criterion row of the overrides file."
- CLASSIFICATION.md flag 5: "Resolved in `cat-23`: the check figures use the seven segment limits of D-IF-03."
- CLASSIFICATION.md flag 6: "`cat-23` has 1 429 events of Mw ≥ 4.5 with shares."
- CATALOGUE.md flag 4 / row 22: "Resolved: acceptance tests drawn on `cat-22`; the same three conversion bins as `cat-04` fail (D-CAT-24)."
- CATALOGUE.md flag 5 / row 37: "`cat-23` has 46 events of Mw ≥ 7 by rule."
- CATALOGUE.md row 40: "Aysén 1960 at the Centennial epicentre, 3.2 km from Canal Costa (D-CAT-25)."
- CATALOGUE.md (D-MAG-02): "`mech_mw` uses 9.05 from `cat-22`."

### Learnings
- A classification-only change can be separated from an override change by classifying the previous build with the new code (one run of seconds).

### Addendum (27 Nov): the NonLinLoc catalogue is a tornado row
- Pablo: "I will leave it in tornado row ... Build the nonlinloc catalog stuff." CAT_5 (`orchestration/CAT_5.md`) had built it on the old code; it was not picked up into PLAN or `config/model.yaml`.
- Rebuilt on the final recipe: `runs/catalog/cat-24` (build) and `cat-25` (classified), `PSHA9_CATALOG_ALT=catalog_nll.yaml`; they differ from `cat-22` / `cat-23` only in Potin's depths and depth errors (NonLinLoc p4, 117 421 of 118 003 events; σ at least 5 km, above 20 km low quality, as for every source). `cat-19` / `cat-21` are superseded.
- Class totals, `cat-25` against `cat-23`:

| Mw ≥ | interface | in-slab | crustal | outer rise |
|---|---|---|---|---|
| 4.5 | 4897.3 (−1.5 %) | 8872.4 (+1.0 %) | 1284.3 (−1.5 %) | 691.0 (+0.4 %) |
| 5 | 2125.0 (−0.3 %) | 3031.2 (+0.6 %) | 571.8 (−0.6 %) | 326.0 (0) |
| 6 | 395.4 (−0.8 %) | 437.2 (+0.8 %) | 94.4 (0) | 59.0 (0) |
| 7 | 88.5 (0) | 72.8 (+0.1 %) | 11.7 (0) | 6.0 (0) |

- Interface band unchanged (best depths w 4.5 km, within ± 15 km 95 %); acceptance tests as `cat-22` (the two NEIC mb bins fail, the SJA ML bin passes at 0.10).
- Figures: `runs/catalog/cat-25/figs/` against `runs/catalog/cat-23/figs/`.
- Request, orchestrator / tornado: a catalogue row in `config/model.yaml`: `runs/catalog/cat-23` (reference) against `runs/catalog/cat-25` (Potin depths by NonLinLoc), through STATS and the hazard. Q-84 (Sergio) stays open: it explains the row, it does not gate it.

### Left to do
- Nothing for this brief. Waiting on others: Q-84 (Sergio's answer on Potin depths).
