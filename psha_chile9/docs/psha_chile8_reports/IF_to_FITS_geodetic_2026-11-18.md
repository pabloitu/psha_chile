# IF to FITS, 18 Nov: the geodetic (moment-rate) branch of the interface, for FITS to take over

(Copy of the claude.ai project doc `psha_chile8_reports/IF_to_FITS_geodetic_2026-11-18.md`, placed here on 22 Nov so sessions can read it. Paths are psha_chile8 paths; numbers are on the psha_chile8 fits of 18 Nov, four segments, 10–50 km sources.)

Pablo, 18 Nov: the question of how the interface rates meet the plate moment budget is a statistics question, so it goes to FITS. IF builds the sources from whatever FITS publishes. This note has everything IF found on 18 Nov. Detail and every table are in the WORKLOG, IF entries of 18 Nov from "interface sources published" to "geodetic branch checked against the references".

## The question
- The interface tree has a seismic branch (the GR fits) and a geodetic branch (moment balance), 0.5 / 0.5 (DECISIONS, Interface). The weight is still open for Pablo.
- How should a geodetic branch be built from the fits so that it agrees with the catalogue, and with what moment budget (χ, μ, width, v)? Should the moment balance apply per segment or only to the whole margin?

## How it is built today (`model/interface/nrml_2026-11-18/`, published, used by HAZ)
- The geodetic file is the seismic list (same b, corner, Mmax) with every rate multiplied by χ μ A v / seismic moment rate (practice of psha_chile6; μ 30 GPa, v 6.6 cm/yr, A = the 10–50 km Slab2 source, χ 0.7 / 0.8 / 0.9).
- Seismic moment / μ A v (χ_seis): margin 0.69, 26–17.6° S 0.25, 32–26° S 0.32, 37–32° S 0.56, 45.6–37° S 0.31. So at χ 0.8 the rates are multiplied by 1.16 (margin), 3.24 / 2.47 / 1.43 / 2.61 (segments, north to south), Mw 5 included.
- This explains the 13–17 % of the 16 Nov tornado row: there the margin factor was 1.32 on fits 16f.

## What the catalogue says (fits 2026-11-18, the counts of `fits/run.py fit`, Poisson likelihood `gr.loglik`)
- **Scaled branch:** rejected on every unit: Δ ln L −18 (margin) to −366 (26–17.6° S), p from 3e-9 to 4e-161. It adds Mw 6–7.5 events that the record does not have.
- **Geodetic b** (rate at the floor kept, b solved for the moment; the same as maximum likelihood with the moment as a constraint, since the Mw 5–6 events pin a):

  | unit | b fit | b at χ 0.8 | p |
  |---|---|---|---|
  | margin | 0.942 | 0.924 | 0.35 |
  | 37–32° S | 0.958 | 0.908 | 0.14 |
  | 45.6–37° S | 0.947 | 0.830 | 0.03 |
  | 32–26° S | 0.920 | 0.774 | 7e-6 |
  | 26–17.6° S | 0.916 | 0.752 | 4e-6 |

  The p-values are Poisson and ignore clustering.
- **Corner from the moment** (Rong et al. 2014, eq. 7 = Kagan 2002b; a and b from the catalogue): margin 9.59 at χ 0.8. Segments 9.74 / 9.14 / 9.27 / 10.23 (north to south), every one 0.2–1.2 above the magnitude whose Strasser rupture fills the segment source (m_area 9.08 / 8.84 / 8.81 / 9.00). 45.6–37° S needs Mw 10+; a third of its bootstrap replicates cannot reach χ 0.8 at all. The likelihood cannot test this construction: its extra moment lies above Mmax, where the fit leaves the bins out.
- Characteristic constructions are excluded (Pablo, 18 Nov).

## References read (in `refs/catalogs/` of psha_chile8; in `refs/` of psha_chile9)
- **Rong et al. (2014), BSSA 104:**
  - a and β from the catalogue (zone β or a generic β 0.65 ≈ b 1.0), the corner from Ṁ_T = χ μ W L u (their eq. 7, from Kagan 2002b), per whole Flinn–Engdahl zone, never per segment.
  - Budget of Kagan and Jackson (2013): χ 0.5, μ 49 GPa, W 104 km, "equivalent" to χ 0.85, μ 30 GPa, W 100 km. χ is the seismic coupling, 0.5–1.0 for subduction zones (Scholz and Campos 2012).
  - Andean South America: corner 8.89 ± 0.28 with the zone β (b 0.86), 9.42 with the generic β.
- **Métois et al. (2016), PAGEOPH 173:**
  - Interseismic coupling 38–18° S over 0–60 km: above 80 % on seven segments, six narrow low-coupling zones down to about 40 %.
  - North of 24° S the Andean sliver lowers the effective convergence by about 1 cm/yr.
  - Shallow part barely resolved; interseismic coupling is a slip deficit, not the seismic χ.
- **Cisternas et al. (2005), Nature 437:** Río Maullín, eight events in about 2 000 years; the best-defined intervals over the last millennium average nearly 300 years; 1960 ended a 385-year interval begun in 1575; 1837 released almost half the moment of 1960 (catalogue has Mw 8.6); the 1960 slip equals 250–350 years of plate motion (their convergence 8.4 cm/yr).
- Not in `refs/`, cited only through Rong et al.: Kagan and Jackson 2013, Bird and Kagan 2004, Scholz and Campos 2012.

## Checks of our numbers against the references
- With the Kagan and Jackson budget, our full-margin fit gives a corner of 9.40 from the moment, against Rong et al.'s 9.42 for Andean South America. The closed form (eq. 7) and the numerical solution on our tapered list agree within 0.01.
- Our budget at χ 0.8 (μ 30 GPa, W = A / L = 137 km on the margin, 129–143 km on the segments) is 1.21–1.35 times theirs per km of trench. At their budget, the full-margin seismic fit already releases 1.11 of it; the segments release 0.42 / 0.49 / 0.92 / 0.49.
- The four segment fits together release 49 % of the margin fit's moment: each segment's corner is capped by its own largest event. The large segment lever comes from segmenting the catalogue, not from plate motion.
- Mw ≥ 9 on 45.6–37° S: one per 2 220 years on the fit (tapered, ML), against about 300 years in Cisternas et al. One Mw 9.5 every 300 years is 2.7 times that source's χ 1 budget; Mw 9.2 every 300 years is 0.97 of it. The fit's 2 220 years does not match the "about 1 150 years" of the FITS note of 18 Nov (`handoffs/2026-11-18_IF_to_FITS.md`, question 2).

## Questions for FITS
1. Which construction of the moment-balanced branch: Rong et al. (corner from the moment) on the whole margin; per segment with a bound by the segment area (not in Rong et al.); or a geodetic b where the catalogue accepts it? With what test against the catalogue (the likelihood ratio above, with clustering)?
2. The budget: χ as seismic coupling, μ, the width (our 10–50 km source against W 104 km), v 6.6 cm/yr against the Andean-sliver correction north of 24° S; the Kagan and Jackson value as the reference point.
3. Per segment or per margin: the references balance moment per zone. Is a segmented geodetic branch defensible, given that the segment fits release half the margin's moment?
4. The 95th-percentile branches above the plate budget and the 1 150 years (open in `handoffs/2026-11-18_IF_to_FITS.md`).
5. Output wanted by IF: a fits table (new date) with the geodetic rows per unit and χ (b, rate, corner, Mmax for the list end), in the columns of `fits_2026-11-18.csv`. IF then writes them as the geodetic branch instead of scaling.

## Files (psha_chile8; read, copy; do not edit)
- Scripts (fits 2026-11-18, χ μ A v from `model/interface/tables/closure_2026-11-18.csv`): `model/interface/geo_alt_2026-11-18.py` (scaled, corner from the moment, deficit at Mmax); `geo_b_2026-11-18.py` (geodetic b); `geo_cml_2026-11-18.py` (constrained maximum likelihood, LR test); `drafts/geodetic/geo_lnl.py` (likelihood of every construction); `drafts/geodetic/fig_geodetic.py`, `fig_geodetic_ci.py` (figures, cluster-bootstrap bands).
- Figures: `drafts/geodetic/geodetic_constructions_chi08.png`; `drafts/geodetic/geodetic_B_C_chi08_ci.png`; `model/interface/figs/mfds.png`.
- Source geometry and areas: `model/interface/geometry/edges_2026-11-18.json`, `areas_2026-11-18.csv`; segment lengths 1 019 / 676 / 589 / 906 km, margin 3 191 km (top edge).
