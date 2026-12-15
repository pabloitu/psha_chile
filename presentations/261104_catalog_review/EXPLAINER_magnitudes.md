# Catalog explainer, part 3: magnitudes, the homogenization problem and its correction

Sources: `psha_chile7/a2/MAGNITUDES.md` (full review, 3–4 Nov), `ANNEX_magnitudes.md` (paper text), `ROUND3.md`
(fits), `HOMOGENIZATION_review.md` (literature). Code: `a2/homog.py`, `a2/annex_mag.py`. Figures:
`psha_chile7/outputs/a2/homog/annex/A1–A7`, `outputs/a2/mag/M3_source_mix.png`. Corrected catalog:
`outputs/a2/homog/catalog_mw.csv` (rebuilt on the 2026-11-04 freeze; every magnitude identical to the 3 Nov
build).

## 1. Where each event's magnitude comes from

**Cabello et al. (2025)** merge six sources: CERESIS-GEM, ISC-GEM, ISC, USGS (NEIC), GCMT and CSN.
- Each agency row carries its native magnitude and a converted Mw. The conversion uses per-agency linear
  relations to GCMT Mw (their Table 3), fitted by OLS on 4.5 < Mw < 6.5 and applied to all magnitudes.
- Md, Mc and unspecified m are taken as Mw (their section 3.2).

**Our dedup** keeps one magnitude per event (config `MAG_PREF`, `MAG_FALLBACK`), in this order of preference:
GCMT, ISC-GEM, any row with a native Mw, CSN, USGS, ISC, CERESIS-GEM. The value is always Cabello's converted
Mw of that row.

Then come the hand decisions in `overrides.csv` (22 events, mostly from Ruiz & Madariaga 2018) and the two
R&M additions.

**Magnitude source of the 50 214 events:** CSN 24 961, USGS 13 060, ISC 8 519, GCMT 2 286, ISC-GEM 815,
CERESIS-GEM 549, override 22, R&M 2.

**The source changes with time and size.** That is why agency biases damage the fits:

| era | CERESIS-GEM | ISC-GEM | ISC | USGS | CSN | GCMT | override / R&M |
|---|---|---|---|---|---|---|---|
| before 1900 | 116 | 0 | 0 | 0 | 0 | 0 | 3 |
| 1900–1963 | 433 | 211 | 132 | 20 | 2 | 0 | 7 |
| 1964–1999 | 0 | 489 | 5 028 | 7 838 | 3 | 610 | 7 |
| 2000–2013 | 0 | 104 | 2 478 | 3 617 | 13 184 | 854 | 6 |
| 2014–2022 | 0 | 11 | 881 | 1 585 | 11 772 | 822 | 1 |

| magnitude | CERESIS-GEM | ISC-GEM | ISC | USGS | CSN | GCMT | override / R&M |
|---|---|---|---|---|---|---|---|
| 3.9–4.5 | 0 | 0 | 6 676 | 4 644 | 19 969 | 0 | 0 |
| 4.5–5.0 | 40 | 1 | 1 358 | 5 385 | 4 160 | 402 | 0 |
| 5.0–5.5 | 170 | 367 | 332 | 2 715 | 721 | 1 217 | 0 |
| 5.5–6.0 | 126 | 235 | 91 | 293 | 88 | 435 | 0 |
| 6.0–7.0 | 161 | 186 | 54 | 22 | 22 | 214 | 4 |
| ≥ 7.0 | 52 | 26 | 8 | 1 | 1 | 18 | 20 |

"USGS" and "ISC" rows carry mb, ML, Md or Mw depending on the event; MAGNITUDES.md splits them by native scale
(`outputs/a2/mag/source_mix.csv`, Figure M3).

Before 1964 it is CERESIS-GEM and ISC-GEM. From 1964 to 1999 it is USGS and ISC, mostly mb. From 2000 on it
is CSN (ML). Above M 5.0 it is GCMT and ISC-GEM, with USGS still large at M 5.0–5.5.

## 2. The problem: the same earthquake gets a different Mw from different agencies

**The test** needs no reference magnitude. Agency rows of Cabello's file were matched one to one by time
(15 s) and distance (50 km), with no magnitude criterion: 23 710 pairs. A control shifted by one hour gives
13 matches.

In the file, for the **same earthquakes** (Figure A1, left):
- Mw from NEIC mb is 0.3–0.5 above Mw from ISC mb;
- Mw from NEIC mb is 0.3–0.4 above Mw from CSN ML;
- CSN Mc (taken as Mw) is 0.6 below Mw from NEIC mb.

**Why it matters.**
- A source that is 0.3 too high moves its events up a third of a unit. That inflates its counts above any
  threshold by about 10^(0.3·b) ≈ 2.
- Because the dominant source changes with time and size, the offsets appear as completeness steps between
  periods and as a b-value that changes with the fit floor.
- These are exactly the problems the A2 fits ran into: b of 1.6–2.0 for intermediate-depth at floor 5.0, and a
  2–5× spread of N(M ≥ 7) across methods.

**The clearest symptom** (Figure A7): in the file, the 1964–1999 network records 11–12 intraslab-family events of
M ≥ 5.5 per year, more than the modern network (9.4). A sparser network cannot do that unless its magnitudes are
inflated. After the correction the old periods give 7–9 per year.

## 3. Four causes

1. **NEIC mb: the file does not follow the published equation.**
   - For all 15 500 NEIC mb rows the file holds about 1.03·mb + 0.28, not Table 3 eq. IV (Mw = 1.04·mb − 0.02),
     so about 0.3 higher.
   - Against GCMT Mw for the same earthquakes they are +0.28 to +0.36 too high.
   - An independent errors-in-variables fit (1 466 GCMT earthquakes) reproduces the *published* equation within
     0.00–0.08.
   - So it looks like a processing error in the file, not a method choice.
   - Weight: before 2000, NEIC mb supplies 43–46 % of the events of M 4.5–5.5.
2. **ISC mb saturates.** Cabello's linear ISC mb relation is right up to Mw ≈ 5.3, but 0.37–0.40 too low at
   Mw 5.5–6.5 against GCMT. Before 2000, ISC mb supplies 24 % of the M ≥ 6 events. Saturation is standard
   (Lolli et al. 2014; Di Giacomo et al. 2015).
3. **Md, Mc and unspecified m are not converted.** They are 0.2–0.6 off the other agencies' converted Mw for the
   same earthquakes. Before 2000 they are most events of M 4.0–4.5.
4. **Heaping.** The CSN ML relation has slope 0.80. Native 0.1 steps become 0.08 steps, so rounding to 0.1
   puts two native values into every fourth bin (4.0, 4.4, 4.8, 5.2). This breaks every bin-by-bin estimator
   (maximum curvature, binned tests, the joint detection model).

**A mechanism that is real but not the main cause:** OLS conversion selected on GCMT Mw over-converts small
events (regression dilution; synthetic test A3). The conversions that matter most validate against independent
data where that mechanism would show, so the main errors are the four above.

**Claims withdrawn on 3 Nov (so they don't come back):**
- "Cabello's Mw is 0.4 too high at M4–4.5": this was a binning artifact.
- The round-2 constant offsets (ISC +0.3, CSN +0.1, USGS −0.1).
- The full reverse-regression re-homogenization, which over-corrected ML.
- Using the cat_handler_2 duplicate groups as calibration pairs: they were selected with |dM| ≤ 0.8.

## 4. The correction: keep what validates, fix what fails

| scale | rows | action |
|---|---|---|
| NEIC mb | 10 404 | published Table 3 eq. IV restored |
| ISC mb | 5 484 | Cabello + continuous hinge above converted 5.2: Mw = z + 0.70·(z − 5.2), constant beyond z = 6.3; fitted (L1) to 134 GCMT pairs |
| ISC/USGS Md, CSN Mc, unspecified m | 6 500 | native + median offset to the validated scale sharing most earthquakes, split at 50 km depth; offsets −0.32 to +0.46 |
| CSN ML, ISC/USGS ML, agency Mw, Ms | ≈ 25 000 | unchanged (validate: CSN ML vs corrected NEIC mb within ±0.15, vs GCMT 0.0–0.16) |
| GCMT, ISC-GEM, CERESIS-GEM, hand overrides | 3 670 | unchanged |

- **Dithering.** Every converted value is computed from its native value plus a uniform draw within its 0.1 bin
  (fixed seed), then rounded. This removes the heaping.
- **Uncertainty per event:** σ = 0.07 (GCMT), 0.25 (kept relations), or the measured scatter (offsets).
  Tinti & Mulargia weights are available as a sensitivity (−5 to −10 % on rates).
- **The validation pairs are rebuilt by time and distance only.** No magnitude criterion is used anywhere in the
  calibration.

**Net effect on counts:** N(M ≥ 4) 50 214 → 46 841; N(M ≥ 5) 9 278 → 7 419; N(M ≥ 5.5) 2 680 → 2 308;
N(M ≥ 6) 927 → 941. 25 125 magnitudes change by more than 0.05, about 6 000 of them by dithering alone.

## 5. Validation (Figures A1, A1b, A2)

| check | file | corrected |
|---|---|---|
| NEIC mb − GCMT at converted 5.5 / 6.0 | +0.28 / +0.36 | +0.14 / +0.07 |
| ISC mb − GCMT at 5.5 / 6.0 | −0.37 / −0.40 | +0.22 / −0.03 |
| same event: ISC mb − NEIC mb, M 3.75–5.25 | −0.31 to −0.47 | −0.07 to −0.24 |
| same event: CSN ML (≤ 50 km) − NEIC mb | −0.29 to −0.39 | −0.15 to +0.04 |
| same event: CSN Mc (> 50 km) − NEIC mb | −0.59 to −0.70 | 0.00 to 0.01 |

Calibrating on half the earthquakes and validating on the other half gives the same numbers (A1b).

## 6. Effect on the fits (ROUND3, fixed floors, `v3/compare_floors.csv`)

| class, floor | b across methods: file → corrected | N(M≥6)/yr | N(M≥7)/yr | GR shape test passes |
|---|---|---|---|---|
| interface, 5.5 | 0.91–1.15 → 0.91–0.99 | 3.7–4.8 → 3.4–4.9 | 0.28–0.59 → 0.37–0.58 | 0/12 → 9/12 |
| intraslab, 5.5 | 0.94–1.63 → 1.01–1.25 | 0.50–0.90 → 0.42–0.74 | 0.012–0.10 → 0.026–0.056 | 7/12 → 12/12 |
| intermediate-depth, 5.0 | 1.26–2.01 → 1.19–1.30 | 1.5–5.0 → 2.1–2.8 | 0.015–0.22 → 0.11–0.18 | 0/12 → 0/12 |
| Jujuy nest, 5.5 | 1.16–1.36 → 1.10–1.29 | 0.24–0.35 → 0.25–0.35 | 0.009–0.018 → 0.015–0.025 | 3/12 → 11/12 |
| forearc, 5.5 | 0.91–1.25 → 0.89–1.22 | 0.17–0.33 → 0.17–0.32 | 0.006–0.020 → 0.004–0.015 | 10/12 → 11/12 |
| backarc, 5.5 | 1.16–1.27 → 1.03–1.29 | 0.12–0.18 → 0.15–0.24 | 0.006–0.011 → 0.007–0.019 | 6/6 → 12/12 |

- **b stops depending on the floor** for the subduction classes. At floors 4.0–5.3, b is now within ±0.1:
  interface 1.05–1.13, intraslab 1.25–1.35, intermediate-depth 1.17–1.28. Table-free b-positive since 2000
  agrees: 1.06 / 1.10 / 1.14.
- **N(M ≥ 6) barely moves** (GCMT supplies those magnitudes).
- **N(M ≥ 7), extrapolated with b, rises ×1.5–2.5** for the intraslab family, because b was too high.
- **Mc estimators agree much better** (spread across eight estimators): interface 1980–99 3.7 → 1.6,
  2000–06 2.8 → 0.8; intermediate-depth 2000–06 2.4 → 0.4.
- **The hazard model has not yet been rerun** with the corrected catalog. The tornado's (a, b) row (up to 14 %)
  is the current measure of how much this can move PGA.

## 7. What the correction does not fix

1. **Interface b falls from ~1.05 to 0.8 between M 5.5 and 6.5**, on GCMT magnitudes, so it is not a conversion
   artifact. Either a tapered or characteristic upper end, or completeness of the early periods.
2. **Intermediate-depth still fails the shape test**, driven by 1900–1963 events of M ≥ 6.4: historical
   magnitudes (CERESIS, ISC-GEM), not modified. These are also the events with CERESIS "free" depths
   (part 2, 1.4).
3. **Intra-arc** gets worse (few events; its local ML may need a crustal relation).
4. **The CSN ML vs ISC mb triangle does not close.** CSN ML stays 0.3 above ISC mb for shared events, although
   both validate against NEIC mb and GCMT. Residual homogenization uncertainty: about ±0.2 at M 4–5.
5. **Absolute Mw at M 4–4.5 is only known to ±0.2**: CSN Mw and USGS Mw differ by 0.3 there.
6. **2007–2013 completeness** (after Maule, the Iquique foreshocks) is not fixed. The joint detection model
   breaks under short-term incompleteness.

## 8. To verify before showing it

1. **NEIC mb claim.** Open Cabello et al. (2025) Table 3 and confirm eq. IV is Mw = 1.04·mb − 0.02. The file
   comparison is in `outputs/a2/mag/table3_check.csv`. This is the one statement that says the published file is
   wrong, to a co-author: check it by hand.
2. **Row counts differ between the notes.** "15 500 NEIC mb rows" is in the file. "10 404" is the rows in the
   catalog per MAGNITUDES.md, but "events in the fitted families" per the annex. Settle which, before quoting.
3. **ISC mb hinge**: 134 GCMT pairs above converted 5.0, held constant above 6.3. Show it as an empirical fix,
   not a relation.
4. **Literature**: HOMOGENIZATION_review.md marks some references **[unconfirmed]**. Keep those out of the slides.
5. **Pre-1964 magnitudes** (CERESIS-GEM 433 events in 1900–1963, ISC-GEM) are untouched. Their weight in the
   intermediate-depth fit is open.
