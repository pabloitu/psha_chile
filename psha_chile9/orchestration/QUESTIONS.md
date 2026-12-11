# QUESTIONS: what is still open

Only what is truly open, by the stage that answers it. Science questions change the hazard noticeably (outside the bootstrap spread, or more than about 5 %) or the method defended in the paper; they come to Pablo or the co-authors. Checks are work a session does with the stated default and lists under "Defaults taken" in its report. A closed question becomes a rule in `DECISIONS.md` and leaves this file.

## For the co-authors (tree weights; send early)
| id | question | default until they answer |
|---|---|---|
| Q-100 | The paper split: full-model methods paper, faults paper, in-slab paper, or fewer; whether the faults paper uses the CSN or GEM model as its base (Pablo, 9 Dec: "Still not sure") | Pablo, co-authors | after the model is consolidated |
| Q-101 | The ground-motion models (Pablo, 9 Dec: "GMM is the biggest question"): what is left to settle beyond the set `proposed` | Pablo | `proposed` |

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
| Q-23 (9 Dec: the GEM database with Pablo's edits is the reference; the per-trace rate question stays for the paper) | The slip rate of the Liquiñe–Ofqui: the class value 3 mm/yr per trace against 6.5–25 mm/yr published for the master fault, and whether one arc rate is shared among the strands that cross a latitude (`trials/partition/latitude.png`). The catalogue supports about 1 mm/yr. Partitioned across all faults by orientation (CR_03), the model is still 1.40 of the fit at an arc total of 3 mm/yr; every dip, rake and slip rate there is a class value, and the database does not say what its slip rate is (net or strike-slip) | co-authors, through Pablo | the release values; the inversion applies the implied coupling, SHERIFS spends what it can |
Stated as limitations: no source for the Patagonia Mw ≥ 6 events away from Fagnano (Q-28); all Mw ≥ 6 of the Liquiñe–Ofqui region on mapped faults; the Aysén 1960 location sensitivity waits for the next base update.

## HAZ (hazard runs)
| id | question | who | default |
|---|---|---|---|
| Q-92 | Why Huasco coast and Fray Jorge coast are so high (`haz-08`, `proposed`, PGA 475 yr: 1.54 and 1.46 g against the CSN's 0.90 and 0.85; interface 64 and 62 % of it). The disaggregation `haz-11` runs on the night of 9 Dec; then, once the model is consolidated, the CSN model reproduced factor by factor, interface first (Pablo, 9 Dec) | HAZ, then Pablo | open |
| Q-66 | Comparison with the GEM model, the same way as the CSN (D-HAZ-12) | later | – |
Check for the tornado stage: it calls upstream stages with overrides and keeps the results in its own run folder (Q-47).

## Catalogue
| id | question | who | default |
|---|---|---|---|
| Q-84 | NonLinLoc for Potin's depths: whether to use it, and how (Pablo, 9 Dec: "still not decided what to do (got no info from sergio if we should still use it to get the errors). We also need a little more analysis.") | Pablo; S. Ruiz | the NonLinLoc twin stays a tornado row (`cat-28` / `cat-29`, `stats-14`); CAT_11: it does not make the shallow in-slab or forearc weights firmer, and the ± 20 km band moves them 5–10 times more |
