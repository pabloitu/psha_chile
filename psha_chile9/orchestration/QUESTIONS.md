# QUESTIONS: what is still open

Only what is truly open, by the stage that answers it. Science questions change the hazard noticeably (outside the bootstrap spread, or more than about 5 %) or the method defended in the paper; they come to Pablo or the co-authors. Checks are work a session does with the stated default and lists under "Defaults taken" in its report. A closed question becomes a rule in `DECISIONS.md` and leaves this file.

## For the co-authors (tree weights; send early)
| id | question | default until they answer |
|---|---|---|
| Q-14 | The spatial pattern: decided 1 Dec, nearest neighbour alone in both families, by the tests of IS_02 and IS_03 (D-STA-13) | to inform, not to ask |
| Q-17 | Fault database A or B | A in the tree, B and B-mm tornado rows |
| Q-18 | Fault linkage and method: multi-fault alone, by SHERIFS and by the inversion | multi-fault in the tree, SHERIFS / inversion 0.5 / 0.5; single-fault a tornado row |
| Q-30 | GMM sets: decided for the model 5 Dec, `proposed` (D-GMM-01), with `csn_exact` beside it; to inform the co-authors | to inform, not to ask |
| Q-31 | GMM truncation | 3σ |
| Q-98 | Graeme's "why downscale or use others" (GMM_02, question 7): what "downscale" means (the adjusted sets, or σ) | Pablo, Graeme | open |
| Q-32 | Arteta et al. (2023) in the crustal set | comparison only |

## Base update (CAT, STATS)
Decided 6 Dec: one update (DECISIONS, first block). Briefs CAT_09, STATS_09.
| id | question | who | default |
|---|---|---|---|
| Q-99 | How firm is the shallow in-slab under the coast (Pablo, 6 Dec: "Maybe hazard doesn't change, but our certainty will"; to be solved with a plot once CAT and STATS are built, not before the tornado): under 26–34° S, the shallow in-slab weight at Mw ≥ 5 and ≥ 6.5 split by how certain each event's class is (in-slab ≥ 0.9, 0.1–0.9, < 0.1) and by depth source (Potin, GCCEL, ISC-EHB, ISC, CSN, other), for `cat-27`, the NonLinLoc twin `cat-29` and the ± 20 km band `cat-30`; how much split weight NonLinLoc turns into a clear class, and in which direction; why the depths come from where they do (offshore rule, years outside Potin's 1982–2020, area). Table asked of CAT_10; the plot after | CAT, then Pablo | open |

## IF (interface sources)
None open: the tree is decided (D-IF-03, D-IF-16). For the co-authors: `master_own`, the six master units, if they want a segmented half (a change of weights once its branches are built).

## IS (in-slab sources)
| id | question | who | default |
|---|---|---|---|
| Q-90 | In-slab shallower than 50 km under the coast: (a) the class weights as they are, stated; (b) the CSN's crop, in-slab from 50 km and the shallower part of each split event to the interface (bravo_2026 p. 38). The slab-top rule is already the model (D-IS-04). HAZ: decide together with Montalva 2017 at short distance, since the two overlap (D-HAZ-13), and after the smoother pattern (Q-94) | Pablo | (a), with `from50` a tornado row (D-IS-13) |
| Q-91 | The in-slab scaling relation (Pablo, 3 Dec: "maybe we need to check scaling relations of IS, if they change anything"): Strasser intraslab in the tree, Allen–Hayes intraslab a row (−2.1 % at most over the 21 sites in `haz-02`). To check at the coastal sites, where the shallow in-slab is at short distance and rupture size sets the distance | IS | Strasser intraslab |

## CR (crustal and faults)
Closed in CR on 27–30 Nov (in DECISIONS, D-CR-11 to D-CR-18; run `cr-20`). One question left, for the co-authors:
| id | question | who | default |
|---|---|---|---|
| Q-23 | The slip rate of the Liquiñe–Ofqui: the class value 3 mm/yr per trace against 6.5–25 mm/yr published for the master fault, and whether one arc rate is shared among the strands that cross a latitude (`trials/partition/latitude.png`). The catalogue supports about 1 mm/yr. Partitioned across all faults by orientation (CR_03), the model is still 1.40 of the fit at an arc total of 3 mm/yr; every dip, rake and slip rate there is a class value, and the database does not say what its slip rate is (net or strike-slip) | co-authors, through Pablo | the release values; the inversion applies the implied coupling, SHERIFS spends what it can |
Stated as limitations: no source for the Patagonia Mw ≥ 6 events away from Fagnano (Q-28); all Mw ≥ 6 of the Liquiñe–Ofqui region on mapped faults; the Aysén 1960 location sensitivity waits for the next base update.

## HAZ (hazard runs)
| id | question | who | default |
|---|---|---|---|
| Q-92 | What still makes ours above the CSN on the coast after the pruning, the new kernel and `proposed` (Fray Jorge coast 1.49 g in `haz-07` read with `proposed`, against the CSN's 0.85 g): the shallow in-slab (Q-90) and the site (Vs30 800 against 900). To be measured again on `haz-08` | Pablo | open |
| Q-66 | Comparison with the GEM model, the same way as the CSN (D-HAZ-12) | later | – |
Check for the tornado stage: it calls upstream stages with overrides and keeps the results in its own run folder (Q-47).

## Catalogue (closed)
| id | question | who | default |
|---|---|---|---|
| Q-89 | Antarctic interface class: decided 29 Nov (D-CLS-14): classified against a plane from 46.2° S, dip 15°, to 50 km; applied at the next base update | – | prepared (overlay), not applied |

| id | question | who | default |
|---|---|---|---|
| Q-84 | Potin depth errors: note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`) | Pablo sends it; S. Ruiz | the NonLinLoc row (`cat-25`, `stats-12`) carries it in the tornado; the answer explains the row, it does not reopen the catalogue |
