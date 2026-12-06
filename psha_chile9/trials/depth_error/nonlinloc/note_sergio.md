# Depth errors for the Potin et al. (2024) catalogue: a NonLinLoc relocation in the CSN 3D models

Draft note for Sergio Ruiz (Pablo Iturrieta, 22 Nov 2026). Side result of the PSHA catalogue work; not used in the catalogue.

## Why we ask
Our PSHA catalogue classifies each event (interface, in-slab, crustal) by its depth and the depth error. Every source we use gives a per-event depth error (ISC, ISC-EHB, CSN in the ISC Bulletin, ComCat, GCCEL, ISC-GEM), except the CSN web lists and the revised catalogue of Potin et al. (2024), which gives date, location, depth, magnitude and RMS only (p. 486). For Potin's 118 004 events we now use a depth error per depth range, measured against GCCEL. We wanted to know whether a per-event error could be obtained, and why one was not published.

## What we did
- Potin's own arrival times (doi 10.5281/zenodo.13173435: 1.10 M P and 0.93 M S picks, with pick uncertainties) relocated with NonLinLoc (Lomax et al. 2000; v7.1.07, unchanged) in the six CSN 3D models of the same release (doi 10.5281/zenodo.13146424, "CSN version 2019"), as Riedel-Hornig et al. (2026) did for 2017–2021. Depth error σ_z from the location PDF.
- Travel-time error term as in the control file of Lomax and Savvaidis (2022) (2 % of the travel time, 0.02–1 s); station corrections from a first pass. Each event located in the model window whose centre is closest to it.
- 117 422 of the 118 004 events located. Scored against GCCEL (Bergman et al. 2023, 611 events) and the IPOC catalogue of Sippl et al. (2018, 13 221 events).

## Results
- Median σ_z 7.1 km (10–90 %: 3.4–25 km); larger before 1995 (median 10.4 km) and in 2006–2012 (8.9 km) than after 2012 (6.1 km) (figure a); offshore 9.9 km against 6.1 km onshore.
- The σ_z tells good from bad depths: Potin's misfit to GCCEL and Sippl grows with σ_z (figure b). Against GCCEL, 65 % of the misfits lie within 1σ (68 % expected); 70 % with a 5 km minimum. A single σ per depth range is about the right size on average but sorts events much less well (Sippl: rank correlation 0.18 against 0.30).
- The NonLinLoc depths are a median 2–3 km deeper than Potin's, in every depth range and offshore as well; station corrections from our first pass do not remove it.

![](fig_note.png)

*(a) NonLinLoc depth σ of the Potin events by period. (b) Median |Potin − reference depth| in bins of σ, NonLinLoc (blue) and the per-depth-range table (orange), against GCCEL (circles) and Sippl et al. 2018 (squares); dashed: the median expected if σ is right (0.67 σ).*

## What we found on why there are no errors
Potin (2016, thesis, pp. 104–113) locates with LOCIN, a grid search of the Tarantola–Valette posterior density, the approach of NonLinLoc, and notes that this density gives the location uncertainty; confidence contours are shown for seven reference Alpine events only. The final hypocentres come from the joint inversion in INSIGHT (pp. 119–148), where confidence is assessed for the velocity model only and a full resolution operator is said to be impracticable for models of that size (p. 142). The Alps catalogue of the thesis has no per-event errors either. Our reading is that per-event errors were not part of that workflow, rather than left out by choice; we have not found this stated.

## Questions
1. Were per-event depth errors considered for the 2024 catalogue? Do LOCIN location densities (or INSIGHT posterior errors) exist for these events?
2. Is the "CSN version 2019" model on Zenodo the model of the final 2024 locations? If not, the 2–3 km depth offset may come from the model.
3. Are INSIGHT's station terms available? Our NonLinLoc station corrections do not reproduce Potin's depths.
4. Would you consider a NonLinLoc σ_z in these models a fair depth error for the 1982–2020 catalogue, as in Riedel-Hornig et al. (2026) for 2017–2021? Was a NonLinLoc relocation of the earlier years discussed?

Files: `trials/depth_error/nonlinloc/` (README, scripts, `potin_table_vs_nll.csv`), results in `trials/depth_error/RESULTS.md`.
