# QUESTIONS: what is still open

Only what is truly open, by the stage that answers it. Science questions change the hazard noticeably (outside the bootstrap spread, or more than about 5 %) or the method defended in the paper; they come to Pablo or the co-authors. Checks are work a session does with the stated default and lists under "Defaults taken" in its report. A closed question becomes a rule in `DECISIONS.md` and leaves this file.

## For the co-authors (tree weights; send early)
| id | question | default until they answer |
|---|---|---|
| Q-13 | Rate convention: full catalogue or declustered in the seismic model (and the philosophy note: rates from the full catalogue, clustering in the step to probability) | full / declustered 0.5 / 0.5 |
| Q-14 | Declustering in the tree: full against nearest neighbour, or the four algorithms | nearest neighbour in the tree, the others tornado rows |
| Q-15 | Interface b per segment: own / shared / whole margin | 1/3 each |
| Q-17 | Fault database A or B | A in the tree, B and B-mm tornado rows |
| Q-18 | Fault linkage and method: multi-fault alone, by SHERIFS and by the inversion | multi-fault in the tree, SHERIFS / inversion 0.5 / 0.5; single-fault a tornado row |
| Q-30 | GMM set and weights; calibration on all magnitudes or large ones | GMM-FIT, equal weights, also shown rank-based |
| Q-31 | GMM truncation | 3σ |
| Q-32 | Arteta et al. (2023) in the crustal set | comparison only |

## STATS
None open (Q-85, Q-86, Q-87 decided 27 Nov; in DECISIONS).

## IF (interface sources)
| id | question | who | default |
|---|---|---|---|
| Q-88 | The largest rupture. On the margin the lists reach Mw 9.7 (seismic) and 10.0 (rule H), above the magnitude that fills the whole margin (9.5–9.67): under 0.001 per year, but 17–35 % of the rule H moment; OpenQuake puts those on the whole 3 300 km surface. On seg1 the list reaches 9.7 where the area holds 8.9–9.4 (1960 was 9.5). Cap the margin at a 1960-size rupture, make the cap a tornado row, or accept and state it | Pablo | as built (`if-02`); the tornado shows whether it matters |

## IS (in-slab sources)
None open (Q-57: n = 3; Q-58: historical events kept; 27 Nov, in DECISIONS).

## CR (crustal and faults)
Closed in CR on 27–30 Nov (in DECISIONS, D-CR-11 to D-CR-18; run `cr-20`). One question left, for the co-authors:
| id | question | who | default |
|---|---|---|---|
| Q-23 | The slip rate of the Liquiñe–Ofqui: the class value 3 mm/yr per trace against 6.5–25 mm/yr published for the master fault, and whether one arc rate is shared among the strands that cross a latitude (`trials/partition/latitude.png`). The catalogue supports about 1 mm/yr | co-authors, through Pablo | the release values; the inversion applies the implied coupling, SHERIFS spends what it can |
Stated as limitations: no source for the Patagonia Mw ≥ 6 events away from Fagnano (Q-28); all Mw ≥ 6 of the Liquiñe–Ofqui region on mapped faults; the Aysén 1960 location sensitivity waits for the next base update.

## HAZ (hazard runs)
| id | question | who | default |
|---|---|---|---|
| Q-33 | Hazard grid with full settings, or interface Mmin 6.0 and 0.2 bins | Pablo | full settings if time allows |
| Q-66 | Vs30 of the CSN and GEM maps, and a matching run of ours | Pablo | read both reports; one extra run |
Check for the tornado stage: it calls upstream stages with overrides and keeps the results in its own run folder (Q-47).

## Catalogue (closed)
| id | question | who | default |
|---|---|---|---|
| Q-89 | Antarctic interface class: decided 29 Nov (D-CLS-14): classified against a plane from 46.2° S, dip 15°, to 50 km; applied at the next base update | – | prepared (overlay), not applied |

| id | question | who | default |
|---|---|---|---|
| Q-84 | Potin depth errors: note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`) | Pablo sends it; S. Ruiz | the NonLinLoc row (`cat-25`, `stats-12`) carries it in the tornado; the answer explains the row, it does not reopen the catalogue |
