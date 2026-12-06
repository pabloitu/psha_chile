# Potin depth errors by method (trial, not used, 21 Nov)

Scores in `compare_scores.csv` (pass 1 alone: `nll/compare_scores_p1.csv`), logs in `nll/`. dz = Potin depth − reference depth; sigma_total² = sigma² + sigma_ref². Within 1 sigma should be 68 %; log-likelihood higher is better; Spearman of sigma with |dz| (does sigma tell good from bad depths).

## All matched events

| method | GCCEL (611) med sigma | within 1σ | loglik | Spearman | Riedel-Hornig (22 111) med sigma | within 1σ | loglik | Spearman |
|---|---|---|---|---|---|---|---|---|
| table (cat-08) | 5.0 | 66 % | −5.13 | 0.41 | 7.4 | 79 % | −3.68 | 0.15 |
| linearized a priori | 1.6 | 45 % | −7.43 | 0.38 | 2.8 | 54 % | −3.80 | 0.40 |
| linearized a posteriori | 1.8 | 48 % | −8.12 | 0.40 | 1.7 | 46 % | −4.08 | 0.43 |
| NonLinLoc p1 (defaults) | 5.1 | 66 % | −3.91 | 0.39 | 6.0 | 78 % | −3.43 | 0.48 |
| NonLinLoc p2 (+ station corrections) | 4.9 | 66 % | −3.92 | 0.40 | 5.9 | 78 % | −3.43 | 0.48 |
| NonLinLoc p3 (pick errors only) | 3.1 | 58 % | −4.68 | 0.34 | 3.8 | 61 % | −3.53 | 0.44 |

Bootstrap (599 events, 30 resamples, p2 settings; 585 of them on Riedel-Hornig): median sigma 2.0 km, within 1σ 47 %, loglik −3.78, Spearman 0.40; NonLinLoc p2 on the same events: 5.8 km, 77 %, −3.43, 0.48.

## Ranking checks
- RMS: Spearman with |dz| 0.19 (GCCEL), 0.06 (Riedel-Hornig). Normalized RMS 0.11, 0.05. Not a depth error.
- Closest station / depth (p2): Spearman 0.49 (GCCEL), 0.22 (Riedel-Hornig). Ratio ≤ 1.4: median |dz| 3.0 km (374) and 3.8 km (17 097); > 1.4: 11.4 km (237) and 4.9 km (5016). Gomberg et al. 1990 not read.

## NonLinLoc against Potin's hypocentre
NonLinLoc depth − Potin depth, all events: median +2.3 km (p1), +2.7 (p2), +3.2 (p3); MAD 2.6–2.8 km; 65 % within 5 km, 85 % within 10 km. Station corrections from pass 1 do not bring NonLinLoc closer to Potin: Insight also inverts the velocities jointly (potin_2024 p. 486), which NonLinLoc on the published models does not repeat. The sigma is therefore the error of the NonLinLoc hypocentre, used for Potin's.

## Checks (21 Nov, after review)
- Code: linearized derivatives agree with the arrival README (azimuth, inclination 0 = up, at the source); pick columns read right; matching one-to-one (no event matched twice); no failed NonLinLoc chunk. 88 % of events keep all their picks in their window, 4 % lose more than 20 % (stations outside the window grid).
- Riedel-Hornig is not independent of NonLinLoc: they located with NonLinLoc on Potin's 3D model (riedelhornig_2026 p. 3; Potin is a co-author). NonLinLoc depths agree with them better than Potin's do (median |dz| 2.7 against 4.0 km), and their errors come from the same kind of PDF. Scores against Riedel-Hornig favour NonLinLoc by construction. Only GCCEL (611 events, 1986–2020, mostly 18–54 km) is independent.
- On GCCEL alone: NonLinLoc p2 and the table have the same share within 1 sigma (66 %) and the same overall ranking (Spearman 0.40 and 0.41); NonLinLoc has the higher log-likelihood (−3.9 against −5.1). By depth band, NonLinLoc ranks better above 40 km (0.36–0.37 against −0.62 and 0.31), the table better at 40–70 km (0.31 against 0.16).
- The size of the NonLinLoc sigma is set by the travel-time error term LOCGAU2 (2 % of the travel time, 0.05–2 s), from the NonLinLoc sample file. Without it (p3) sigma falls from about 5 to 3 km. Neither sippl_2018 nor riedelhornig_2026 gives their values: no reference for this setting yet.
- NonLinLoc − Potin depth is positive in every depth band (1.3–4.6 km), offshore as well as onshore (2.8 km west of 72° W), so not a topography datum; it grows from 1.5 km (before 1995) to 3.2 km (after 2012). The tomography release is labelled "version 2019", the catalogue is of 2024: the published model may not be the one of the final catalogue (not checked).
- Bootstrap sample: 585 of 599 events on Riedel-Hornig, 16 on GCCEL, so its test is mostly against the non-independent reference.

## Reading
- Against the independent reference (GCCEL), NonLinLoc is as well calibrated as the table, ranks about the same, and has the higher likelihood; against Riedel-Hornig its advantage is not a fair test (same locator and model). Station corrections change nothing.
- Without the model-error term (p3) and with the formal errors (linearized, bootstrap), sigma is too small: about 2–3 km where 5–6 km is needed (the underestimate of Pavlis 1986, cited in sippl_2018 p. 5).
- The table is near the right size on average but barely ranks events against Riedel-Hornig (0.15); against GCCEL it ranks as well as NonLinLoc, mostly through depth (larger sigma at shallow depth).
- Not done: events in overlapping windows located in both; errors by era and offshore.

## Second round (21–22 Nov)
### Travel-time error setting (LOCGAU, LOCGAU2)
None of sippl_2018, sippl_2023, riedelhornig_2026 or Münchmeyer et al. (Atacama, arXiv 2501.14396) states its values. Published values exist only in Lomax's control files: Lomax 2008 BSSA e-supplement (LOCGAU 0.02 0.0, LOCGAU2 0.02 0.01 2.0) and Lomax and Savvaidis 2022 JGR, Zenodo 13693145, Parkfield control file (LOCGAU 0.05 0.0, LOCGAU2 0.02 0.02 1.0). The 2 % of travel time is the same in all of them and in our runs. Pass p4 uses the Lomax and Savvaidis 2022 values (with station corrections): median sigma 4.8 km on GCCEL against 4.9 km in p2, scores within 0.01 of p2 everywhere. The sigma size does not depend on the part that differs from the published files; p4 is the referenced setting.

### Sippl et al. 2018 as a third reference
`sippl_2018/` (SOURCE.md): 2007–2014, NonLinLoc with a 1D model and double-difference relocation, own picks; Potin also used the IPOC stations, so it shares stations, not picks or model. No per-event errors: scores use sigma_ref = 0, so the share within 1 sigma is an upper bound; ranking and likelihood comparisons between methods are fair. 13 221 events (Ml >= 2.5).

| method | med sigma | within 1σ | loglik | Spearman |
|---|---|---|---|---|
| table (cat-08) | 7.4 | 80 % | −4.12 | 0.18 |
| linearized a priori | 2.2 | 34 % | −11.2 | 0.23 |
| NonLinLoc p2 | 6.0 | 74 % | −3.46 | 0.30 |
| NonLinLoc p3 (pick errors only) | 3.2 | 48 % | −4.89 | 0.29 |
| NonLinLoc p4 (Lomax and Savvaidis 2022) | 5.9 | 73 % | −3.49 | 0.30 |

RMS: Spearman 0.14; closest station / depth: median |dz| 3.2 km (ratio <= 1.4, 10 730) and 5.3 km (> 1.4, 2496).

### Published errors of the other catalogues
- ISC Bulletin in ISF2 (`published_errors/`, fetch_isf.py, parse_isf.py): 89 442 events 1964–2026, >= 99 % of the FDSN fetch in every year; 271 542 origins of all agencies with their depth errors (`isf_origins.csv`, coverage `isf_coverage.csv`). Free depths with an error: ISC 100 %, ISC-EHB 100 %, IDC 100 %, SJA 97 %, GUC 85 %, GFZ 77 %, NEIC 49 %; none for USCGS, NEIS, MOS, BJI.
- CSN: neither the web lists nor the event database (evtdb.csn.uchile.cl) publish errors. ComCat: older USGS origins have no vertical error in the event detail either; the NEIC origins in ISF fill part of it. GCMT: error for free centroid depths only. Potin: none (NonLinLoc above). Centennial: not checked (README snapshot empty).
- Published errors scored on GCCEL (free depths; `isf_scores_gccel.csv`). GCCEL is built from ISC arrivals, so this is not independent for ISC, ISC-EHB, NEIC:

| agency | n | med sigma | within 1σ | loglik | Spearman | med abs dz |
|---|---|---|---|---|---|---|
| ISC | 629 | 4.7 | 63 % | −3.70 | 0.10 | 3.9 |
| ISC-EHB | 238 | 1.9 | 58 % | −3.50 | 0.16 | 3.6 |
| GUC (CSN) | 669 | 3.3 | 50 % | −4.96 | 0.27 | 5.2 |
| NEIC | 315 | 4.9 | 65 % | −3.75 | 0.10 | 4.3 |
| IDC | 290 | 6.2 | 72 % | −3.80 | 0.59 | 4.6 |

### Reading, second round
- Against the two references that do not share Potin's model (GCCEL, Sippl), NonLinLoc has the higher likelihood than the table (−3.9 against −5.1; −3.5 against −4.1); it ranks better on Sippl (0.30 against 0.18) and alike on GCCEL (0.40 against 0.41).
- With the Lomax and Savvaidis 2022 setting the result is the same, so the setting now has a reference.
- The published errors of ISC and NEIC are about the right size but hardly rank (0.10); GUC errors are too small (50 % within 1σ).

## Floors on the reported errors (22 Nov, `floors.py`, `floors.csv`)
Free depths with a reported error, sigma = max(reported, floor), against GCCEL (its error included) and Sippl 2018 (no error, so an upper bound on the misfit share). Share within 1σ and log-likelihood on GCCEL:

| source | n | med reported | 0 km | 3 km | 5 km | best loglik at |
|---|---|---|---|---|---|---|
| ISC | 629 | 4.7 | 63 %, −3.70 | 64 %, −3.62 | 70 %, −3.50 | 6 km |
| ISC-EHB | 238 | 1.9 | 58 %, −3.50 | 63 %, −3.36 | 76 %, −3.28 | 5 km |
| GUC (CSN in ISC) | 669 | 3.3 | 50 %, −4.96 | 52 %, −4.61 | 60 %, −4.06 | 10 km |
| NEIC | 314 | 4.9 | 65 %, −3.75 | 65 %, −3.72 | 69 %, −3.59 | 8 km |
| ComCat | 342 | 4.7 | 61 %, −3.90 | 64 %, −3.79 | 68 %, −3.61 | 8 km |
| ISC-GEM | 195 | 5.4 | 77 %, −3.43 | 77 %, −3.43 | 78 %, −3.43 | none needed |

Against Sippl 2018 every source needs a larger floor (10 km or more); local and teleseismic depths differ systematically there (median dz −2 km for Potin), and Sippl's own error is not known, so this reference is not used for the size.
Reading: reported errors as given are too small (formal errors, Pavlis 1986 cited in sippl_2018 p. 5); a 5 km minimum brings ISC, ISC-EHB, NEIC and ComCat to 68–76 % within 1σ with the best or near-best likelihood; 3 km is not enough; GUC stays short (60 %).

## NonLinLoc p4 against the table on the cat-11 Potin depths (22 Nov, `potin_table_vs_nll.csv`)
87 576 Potin depths in cat-11 (all have a p4 sigma). Median table 7.4 km, NonLinLoc 6.6 km (10–90 %: 3.3–21.4); NonLinLoc below 5 km for 33 %, larger than the table for 41 %. By depth: < 30 km table 10.4 / NLL 7.9; 30–70 km 5.0 / 6.0; ≥ 70 km 7.4 / 6.1. By era (NLL): 1982–1995 11.0, 1996–2005 5.9, 2006–2012 8.2, 2013–2020 5.8 (the table has no era). Offshore 10.4 / 9.9. Mw ≥ 4.5 (1471): 5.0 / 7.0.
Scores with the 5 km minimum of the reported errors: GCCEL within 1σ 70 %, loglik −3.78 (table 66 %, −5.13; NLL without minimum 65 %, −3.95); Sippl 2018 loglik −3.47 (table −4.15), Spearman 0.29 (table 0.18).
