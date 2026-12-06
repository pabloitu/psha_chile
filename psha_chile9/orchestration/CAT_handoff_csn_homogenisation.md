# CAT handoff: the CSN's magnitude homogenisation, next to ours, Cabello and Candia (from HAZ, 3 Dec 2026)

Pablo, 3 Dec: "We have been doing a comparison of catalogs homogenization, with cabello and candia. Can we send a dossier to CAT, so he can write on top the CSN homogenizations analysis as well? Then also record that the effect on the tables." A dossier, not a brief: the orchestrator turns it into CAT's next brief. Framing as for Cabello and Candia: compared by method, not criticised.

## 1. What exists

- **Ours against Cabello and Candia.** `docs/methods/CATALOGUE.md` (Candia and Macedo 2026 "compared, not used"; Cabello et al. 2025 our source before 1904 only, D-CAT-02). Figures, `docs/FIGURES.md`:
  - topic 9 G / H: b (Aki) against the fit floor, 1976 and 2011 on, full and GK declustered; each catalogue on its own events (`figures/catalog/mw_b_floor.py`, `mw_b_floor_decl.py`, helpers `figures/catalog/mw_common.py`);
  - topics 31 B, 32 G / I: fits and the large-event check.

  Result: our b stays near 1.0 over the floors 4.7–5.8; Cabello's swings up to 1.56 near 4.8, Candia's to 1.36 near 4.6 (from 2011).
- **CAT's report of 3 Dec** (`orchestration/CAT.md`, `trials/csn_magnitudes/`; D-CAT-26): the CSN Mw on our events lowers our margin rates through the events that cross Mw 5.0 (we convert ISC MS, they ISC mb), not through the large events. Matched events of Mw ≥ 6 agree on average.
- **HAZ's work** (`orchestration/HAZ.md` Q6 and the section "Tornado rows prepared, not run"; `docs/methods/CSN_COMPARISON.md`):
  - `trials/interface_bridge/catalogue.py`: matching (`match`), their classes, their fit, our fit on their catalogue and on ours with their magnitudes;
  - `trials/tornado_rows/rows.py floors`: b and rates against the floor, ours and with the CSN Mw.

## 2. The CSN catalogue

- File: `data/restricted/mascsn26/github_73b5a8d/CATALOG/CAT_MASCSN26.csv`, version 3 (header "12/03/2026"), 44 836 events of M ≥ 4. Columns: `mag`, `mag_type` and `mag_agency` (the value chosen), `author` (the source catalogue), `MWconv` (their Mw).
- Their own homogenisation (bravo_2026 ch. 3):
  - sources ComCat and the ANSS historic catalogue, the ISC Bulletin, ISC-GEM (with the supplementary list), ISC-EHB, Centennial, SARA pre-1964 (CERESIS), Potin et al. 2025, and the CSN catalogue (pp. 11–15);
  - a scale-and-agency hierarchy (Table 7, p. 25: Mw ISC-GEM, GCMT ≥ 5.4, GUC, NEIC ≤ 7.0, GFZ, GCMT < 5.4; then Ms ISC, NEIC; then mb ISC, NEIC, …);
  - orthogonal regressions to the Mw of GCMT and GUC, per scale and agency, with bootstrap errors (Table 6, p. 24; e.g. mb ISC: 1.07 mb − 0.26 ± 0.24; Ms: 0.68 Ms + 2.04 up to 6.2);
  - historical revisions marked CAT2025 (pp. 25–27).

  Cabello et al. 2025 is not cited in their report, and no record of the file names it.
- What is selected near Mw 5 (MWconv 4.8–5.2, from 1990): ISC mb 1 243 events, ISC-GEM Mw 768, GUC Mw 473, NEIC Mw 195, GCMT 116, GUC Md 103. Over the whole file, ISC mb is the chosen value for 18 533 events.
- Their completeness analysis groups events in 1-unit bins above Mw 5 (p. 56). We did not find a stated minimum magnitude for their Weichert fit.

## 3. The effect on our tables (margin, tapered ML, our classes)

**Their Mw on our matched events, the stats-11 completeness tables held** (HAZ, `trials/tornado_rows/fits.csv`; CAT's `effect.csv` agrees):

| | b | N(≥ 7) | N(≥ 8) | N(≥ 8.5) | interface PGA 475 yr, coast |
|---|---|---|---|---|---|
| ours (cat-23) | 0.959 | 0.354 | 0.0387 | 0.0125 | – |
| CSN Mw | 1.005 | −10.5 % | −19.4 % | −23.0 % | −7 % |
| CSN Mw, Mc(t) re-measured | – | – | – | – | −12 % |
| CSN Mw on Mw < 6 only (CAT) | 1.002 | −9.5 % | −18.1 % | −22.0 % | – |
| CSN Mw on Mw ≥ 6 only (CAT) | 0.961 | −1.1 % | −1.5 % | −1.1 % | – |

**Against the fit floor** (`trials/tornado_rows/floors.csv`, tables held):

| floor | b, ours | b, CSN Mw | N(≥ 8) CSN / ours |
|---|---|---|---|
| 5.0 | 0.959 | 1.005 | 0.81 |
| 5.2 | 0.944 | 1.023 | 0.67 |
| 5.4 | 0.939 | 0.979 | 0.81 |
| 5.6 | 0.928 | 0.944 | 0.91 |
| 5.8 | 0.931 | 0.921 | 1.00 |
| 6.0 | 0.939 | 0.906 | 1.07 |

- The arithmetic of the −19 %: 10.5 % more events above 5.0 and b +0.046 over three units, 1.105 × 10^(−0.046 × 3) = 0.80.
- Ours keeps b within 0.031 over the floors; the CSN Mw on the same events drift by 0.12.

**Their whole catalogue, our fit** (their events, our classes, our completeness held): interface −8 % (HAZ bridge, `catalogue_T11.csv`).

## 4. Proposed work for CAT

1. Add the CSN catalogue to topic 9 (b against the floor, on its own events, as Cabello and Candia), and to 31 / 32 if useful.
2. Add the test "their Mw on our events" (matched, the tables held) for the three catalogues, or for the CSN only if Cabello and Candia were not matched event by event. This is the test that shows the effect on our rates.
3. Record the effect on the tables (section 3) next to it, and write the comparison into `docs/methods/CATALOGUE.md` (the comparison part), with the figures through FIG's registry.
4. Say what each homogenisation chooses near Mw 5 and why, with sources:
   - ours: the scale with the smallest scatter on Chilean pairs, D-MAG-02 and D-MAG-07;
   - theirs: the hierarchy of Table 7.

   Say also where neither choice can be tested (no measured Mw for those events).

## 5. Caveats

- The completeness tables held in section 3 were measured on our magnitudes; re-measured, the effect is larger (−12 %), in the same direction.
- ISC-GEM versions differ between their file and our download (up to ±0.2 on 111 shared events, CAT).
- 77 ISC-GEM supplementary events of 1904–1963 have an Mw in theirs and none in our download (CAT, point 3).
