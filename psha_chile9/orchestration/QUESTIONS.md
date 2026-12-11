# QUESTIONS: what is still open

Only what is truly open, by the stage that answers it. Science questions change the hazard noticeably (outside the bootstrap spread, or more than about 5 %) or the method defended in the paper; they come to Pablo or the co-authors. Checks are work a session does with the stated default and lists under "Defaults taken" in its report. A closed question becomes a rule in `DECISIONS.md` and leaves this file.

## For the co-authors (tree weights; send early)
| id | question | default until they answer |
|---|---|---|
| Q-100 | The paper split: full-model methods paper, faults paper, in-slab paper, or fewer; whether the faults paper uses the CSN or GEM model as its base (Pablo, 9 Dec: "Still not sure") | Pablo, co-authors | after the model is consolidated |
| Q-101 | The σ truncation (3σ, D-GMM-05); the sets are settled (D-GMM-06, 11 Dec) | co-authors | 3σ |
| Q-102 | The moment-constrained interface model: replace rule H by GEM's hybrid (higher rate per bin; pagani_etal_2021 p. 230) with Strasser, if Huasco and Fray Jorge move little; the cap (9.29 / 9.67 / 9.48) and the area / cos(dip) (Pablo, 11 Dec) | REVIEW phase 2, then Pablo | rule H |
| Q-103 | The Antarctic coupling: the rule's 0.072 against Pablo's 0.1 (withdrawn 11 Dec "para que no es que estemos cocinando datos, simplemente lo discutimos") | co-authors | 0.072 |
| Q-104 | Contreras & Boroschek beyond Mw 8.8 / 7.8 in the CSN sets | co-authors | as the CSN |

## IF (interface sources)
None open: the tree is decided (D-IF-03, D-IF-16). For the co-authors: `master_own`, the six master units, if they want a segmented half (a change of weights once its branches are built).

## IS (in-slab sources)
None open (Q-90, Q-91 closed 11 Dec, in DECISIONS).

## CR (crustal and faults)
Closed in CR on 27–30 Nov (in DECISIONS, D-CR-11 to D-CR-18; run `cr-20`). One question left, for the co-authors:
| id | question | who | default |
|---|---|---|---|
| Q-23 (9 Dec: the GEM database with Pablo's edits is the reference; the per-trace rate question stays for the paper) | The slip rate of the Liquiñe–Ofqui: the class value 3 mm/yr per trace against 6.5–25 mm/yr published for the master fault, and whether one arc rate is shared among the strands that cross a latitude (`trials/partition/latitude.png`). The catalogue supports about 1 mm/yr. Partitioned across all faults by orientation (CR_03), the model is still 1.40 of the fit at an arc total of 3 mm/yr; every dip, rake and slip rate there is a class value, and the database does not say what its slip rate is (net or strike-slip) | co-authors, through Pablo | the release values; the inversion applies the implied coupling, SHERIFS spends what it can |
Stated as limitations: no source for the Patagonia Mw ≥ 6 events away from Fagnano (Q-28; Punta Arenas and its 19th-century event to check, Pablo 11 Dec); all Mw ≥ 6 of the Liquiñe–Ofqui region on mapped faults; the Aysén 1960 location sensitivity waits for the next base update.

## HAZ (hazard runs)
| id | question | who | default |
|---|---|---|---|
| Q-92 | Why Huasco coast and Fray Jorge coast are so high (PGA 475 yr 1.54 and 1.46 g against the CSN's 0.90 and 0.85). Disaggregation done (`haz-11`): interface Mw 9–9.5 at ~26 km plus in-slab Mw ~7.2 at ~45 km, ε ~1.5; part of it is Zhao16 at short distance (+17 to +29 % over Parker at 26 km). Reproducing the CSN model: parked (Pablo, 11 Dec: "No need to reproduce the CSN model yet") | Pablo | after the final run |
| Q-66 | Comparison with the GEM model, the same way as the CSN (D-HAZ-12) | later | – |
Check for the tornado stage: it calls upstream stages with overrides and keeps the results in its own run folder (Q-47).

## Catalogue
None open (Q-84 closed 11 Dec).
