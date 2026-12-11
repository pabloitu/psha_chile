# Manuscript context: the crustal faults paper (draft, 8 Dec 2026; updated 9 Dec)

Working notes, not final. Edit freely.

## Change of plan (Pablo, 8 Dec, by voice)
- The faults paper runs the fault models on top of a published base model, the CSN model (or GEM), not on top of our full psha_chile9 model.
- Reason: "all of the works that we have been doing on the catalog, on the classification, on the in-slab and on the interface would get lost if we actually put it on a paper that the scientific question is about crustal faults."
- A second paper, either on the in-slab effect or on the full hazard model, carries that work.
- Base: the CSN model. It is published as a report, not in a journal; Pablo would have the CSN's permission. GEM as a check.
- Changes to the base: Arteta 2023 replaced for crustal ("definitely we would do some changes like changing the Arteta model"), NGA-West2 the default.

## After the meeting with Sergio Ruiz (Pablo, 9 Dec)
- The paper split is open again: "Still not sure >> could also be: 1 full model methodological paper, 1 faults paper, 1 intraslab paper. Not sure to use the CSN/GEM base yet." So the base of this paper (CSN, GEM or our own model) is undecided (Q-100).
- Fault model: "We are settling on using the GEM, with our modifications (e.g., I removed some aysen small traces, which where double-counting the sliprate and the area)." The GEM database with Pablo's edits is the reference; the edits are already in `cr-22`.
- Fault method: "the 2 goes in the LT as alternative hypothesis": SHERIFS and the inversion, both branches of the tree.
- Database B "can be named (csn)": in text and figures it is the CSN fault database; its row uses the restored slip rates; the magnitude-corrected row is dropped. Pablo will try to get the original slip rates.
- Crustal ground motion: NGA-West2; Arteta 2023 and its incompatibility kept as backup for the collaborators.

## Figures (about five; Pablo: "I would prefer to make much less figures")
1. **The fault model.** The fault logic tree, with the slip rates: where they come from and how they are modelled, the multi-fault ruptures included.
2. **Magnitude–frequency distributions with the moment budget.**
3. **The hazard map** with the faults on top of the CSN base, and next to it the ratio to the base without faults.
4. **Hazard curves at towns near faults,** plus some spectral curves. Towns by group (suggestions, to check against the fault databases):
   - coastal faults: Antofagasta and Taltal (Atacama fault system), Pichilemu, Arauco and Concepción (Santa María fault);
   - Santiago, next to the San Ramón fault;
   - main Cordillera: some of its faults, e.g. Los Andes or San José de Maipo;
   - the south, on the Liquiñe–Ofqui system: Pucón, Hornopirén, Puerto Aysén, Coyhaique.
5. **Something related to the tornado** of the fault choices (ψ, MFD shape, Mmax and scaling, multi-fault rules, the background cut, crustal GMMs).

Supplement candidates: our OpenQuake build of the CSN model against their published values; Arteta against NGA-West2 in the south; GEM as a second base; the fault table; the double-counting test; the BEM details.

## Open decisions
- How the CSN crustal background is cut where faults are added (double counting).
- Fault database B: may be named ("CSN", 9 Dec); whether its data can be published is still open (it stays in `data/restricted/`).
- Site condition: Vs30 800 (ours) or 900 (CSN's).
- The base model of the paper (CSN, GEM or ours): open (Q-100).
- Disaggregation: `haz-11` (9–10 Dec) covers the 25 sites of our model, not yet towns near faults on a CSN base.

## What already exists to start from
- The CSN model in OpenQuake at our sites and on the grid (comparison runs of 2 Dec; `csn_exact`, `csn_nga` in `haz-08` / `haz-09`).
- The crustal fault models: `runs/crustal/cr-22` (SHERIFS and the inversion, ψ, multi-fault system, tornado rows); the BEM slip partition and the unspent-slip analysis (CR, BEM reports).
- The Nov 2025 model and the latest model with and without faults at Pucón, Hornopirén, Puerto Aysén (`trials/nov2025_model/`).
