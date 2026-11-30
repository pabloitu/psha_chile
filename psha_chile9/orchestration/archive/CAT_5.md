# CAT_5: alternative catalogue with NonLinLoc depths for Potin

## Brief
From Pablo in chat (26 Nov): "run the NonLinLoc with the Potin catalog, and create the new catalog with the new depths. Homogenizing magnitudes is not necessary with the new depths, just having an alternative full catalog to do the tests." Later: "the buffer can be newly calibrated if necessary."

## Done
- Potin events table with the NonLinLoc depths: the pass p4 relocations of CAT_04 reused, not rerun (Lomax and Savvaidis 2022 setting + station corrections, σ_z = √CovZZ). 117 421 of 118 003 events take the NonLinLoc depth and σ; 582 not located keep Potin's depth and the table σ. Time, epicentre and magnitudes unchanged. Same rules as the model catalogue: σ at least 5 km, σ above 20 km is low quality.
- One switch in `match.py`: `PSHA9_CATALOG_ALT=<file in config/>` replaces keys of `catalog.yaml` (dictionaries one level deep). `config/catalog_nll.yaml` holds the alternative: run ids and the Potin table date only.
- Matched baseline built with the current `catalog.yaml` (the arc polygon changed on 23 Nov after cat-15, so cat-16 is not a clean reference): `cat-18` / `cat-20`. Alternative: `cat-19` / `cat-21`. The baseline equals cat-16 within 0.1 in every class total.
- Class weights, Mw ≥ 4.5:

| class | cat-20 baseline | cat-21 NonLinLoc | change |
|---|---|---|---|
| interface | 4972.5 | 4897.1 | −1.5 % |
| in-slab | 8789.8 | 8880.9 | +1.0 % |
| crustal | 1295.8 | 1276.0 | −1.5 % |
| outer rise | 688.0 | 691.0 | +0.4 % |
| split events | 2783 | 2949 | +166 |

- Band (buffer) check: no recalibration needed. Best depths: w 4.5 km against 4.3 km (baseline bootstrap 3.1–5.5); within ±15 km 95 % in both; all depths 89 % in both. The all-depth offset grows from 1.5 to 2.2 km (the 2–3 km deeper NonLinLoc depths), and the band is centred at Slab2 (offset 0) in both, so nothing changes.

- Rates of Mw ≥ M per class, 1982–2020, not declustered, no completeness (same events, only the weights differ), change cat-21 against cat-20:

| Mw ≥ | interface | in-slab | crustal, forearc |
|---|---|---|---|
| 4.5 | −1.8 % | +1.4 % | −3.9 % |
| 5.0 | −0.7 % | +0.8 % | −3.0 % |
| 5.5 | −0.3 % | +0.4 % | −0.5 % |
| 6.0 | −1.7 % | +2.1 % | +0.2 % |

  The forearc is the most sensitive at small magnitudes, where Potin is often the only depth. Trial, not used.

## Outputs (run ids, paths)
- `data/raw/catalog/potin_2026-11-26_events.csv` (added, MANIFEST row), written by `trials/depth_error/nonlinloc/potin_nll_events.py`.
- `config/catalog_nll.yaml`; `config/catalog.yaml` run ids now `cat-18` (build) and `cat-20` (classify, reads cat-18).
- `runs/catalog/cat-18`, `cat-19` (build), `cat-20`, `cat-21` (classify); logs `runs/catalog/cat-18.log` … `cat-21_figs.log`.

## Figures to look at
- `runs/catalog/cat-21/figs/` against `runs/catalog/cat-20/figs/`: the band figure and the sections.
- `trials/depth_error/nonlinloc/sections_cat20_cat21/pair_*.png`: sections side by side at 20.3, 24, 30.3, 33 and 35° S (trial, not used).
- `trials/depth_error/nonlinloc/rates_cat20_cat21.png` (`.csv`, `.py`): class rates and their change (trial, not used).

## Decisions with Pablo (in his words)
- "Homogenizing magnitudes is not necessary with the new depths, just having an alternative full catalog to do the tests."
- "the buffer can be newly calibrated if necessary" (not necessary, see Done).

## Defaults taken
- NonLinLoc p4 reused, not rerun.
- Depth and σ from NonLinLoc; Potin's epicentre and time kept (matching unchanged).
- The Maule mainshock (Potin index 53514) is not in the frozen Potin table and stays out.
- Baseline rebuilt with the current recipe (cat-18/20) rather than compared with cat-15/16.

## Questions for Pablo
1. Tornado row: catalogue cat-21 against cat-20, through STATS and the hazard. Recommendation: wait for Sergio's answer on the model version (note_sergio.md, question 2), since the 2–3 km offset may be a model mismatch.

## Requests for other sessions
- STATS / hazard: for the tornado test, `runs/catalog/cat-21` (alternative) against `runs/catalog/cat-20` (baseline). `config/stats.yaml` still reads cat-16; cat-20 is cat-16 with the new arc polygon.

- Orchestrator: `CAT.md` says the session is finished and does not list this file; please add CAT_5 there (I do not write CAT.md).
- Orchestrator: `config/catalog.yaml` now names `cat-18` / `cat-20`, the current recipe with the 23 Nov arc polygon (cat-20 = cat-16 within 0.1 per class). Whether STATS moves from cat-16 to cat-20 is yours to decide.

## Learnings
- To compare two catalogues, join their `catalog.csv` on `event_id` (ids are stable while matching is unchanged) and compare the `w_*` columns; the tornado row itself is the hazard with `config/stats.yaml` `catalog:` set to each run.
- An alternative catalogue is a settings overlay (`PSHA9_CATALOG_ALT`), not a second copy of `catalog.yaml`.

## Left to do
- Tornado row once Pablo decides (question 1).
