# psha_chile8 results deck, part 1: catalogue and statistics

Co-author working review, English, 10 slides plus title and backup. Agreed 15–16 Nov 2026. Cabello et al. (2025) and Candia and Macedo (2026) sit inside the slides of each analysis. Built on the frozen catalogue of 16 Nov (`catalog/frozen/2026-11-16/`) and the fits of 16 Nov (`fits_2026-11-16b`: Mmax from weight-1 events, forearc 7.2).

| # | message | figure | source |
|---|---|---|---|
| 0 | title | – | – |
| 0b | the starting point: fits on Cabello et al. (2025) bend below Mw 6; floors raised to 5.6–6.0 | `old_if_fmd`, `old_is_fmd` (reuse as is, 4 Nov deck) | psha_chile6 forecast_slides, Oct 2026 |
| 1 | one Mw, epicentre and depth per event, each by a fixed source order; Cabello and Candia keep Mw-typed values and convert the rest with forward fits | `fig_rules` (restyled from `catalog/figs/rules/rules_fig.py`) | frozen DECISIONS_NOTE |
| 2 | the conversion: our inverse relations against Cabello's and Candia's forward ones, on the calibration pairs | `fig_conv` (new) | `relations_2026-11-16a.csv`, `explore/P1/tables/pairs_2026-11-16.csv` |
| 2b | why we homogenised: our b holds from Mw 4.7 to 5.8, theirs does not; rates level | `fig_bstab` (restyled test 7) | `mw_tests_2026-11-16a.csv` |
| 3 | class weights; band ±15 km is the largest choice; their events take our weights | `fig_classes` (new map and section) | frozen catalogue |
| 4 | one completeness table for every class and the three catalogues | `fig_completeness` (restyled B9 auto table) | `fits/tables/table_2026-11-16.csv` |
| 5 | same table and method: their b 0.14–0.24 higher, N(≥ 5) 1.7–2.6 times ours; Cabello lists 24 % of its Mw ≥ 5 events twice | `fig_fmd` (new) | `explore/P1/tables/fits_2026-11-16.csv` |
| 6 | large events against our fits at Mw 6.5–8: 37 of 41 inside the Poisson band | `fig_large_ours` (new) | `fits_2026-11-16b.csv` |
| 6b | large events since 1976 from the line on 5.0–6.5: ours and Cabello pass, Candia 5 of 10 | `fig_test3` (new) | `explore/P1/tables/test3_2026-11-16.csv` |
| 7 | the magnitude-error weight: our addition, rates −8 to −11 % | `fig_sigma` (new left, restyled B9 right) | frozen fits, `magerr_paired.csv` |
| 8 | events without a measured depth count by weights; weight-1 rates; question | `fig_depth` (new) | `fits_2026-11-16b.csv` |
| 9 | declustering: two options of one factor | `fig_decluster` (new, replaces `declustered_N7`) | `fits_declustered_2026-11-16b.csv` |
| 10 | summary and open points | – | – |
| B0 | their Mw minus ours on the same events | `fig_mw` | `explore/P1` |
| B1 | fits per class | `fig_fmd_classes` (restyled) | `fits_2026-11-16b.csv` |
| B2 | interface segments with the (a, b) branches | `fig_segments` (restyled) | the same |
| B3 | table of the P1 fits | – | `explore/P1/REPORT.md` |

Decisions for the comparison (Pablo, 15 Nov): their events matched to ours and given our classes, data kept apart in `explore/P1/`; our completeness table; no magnitude-error weight on their catalogues (said on the slides); their catalogues as given (each to its own end, Candia's full record list without its duplicates).

Later parts, each its own conversation: source models (S1–S5, C14), tornado (E17), hazard results.
