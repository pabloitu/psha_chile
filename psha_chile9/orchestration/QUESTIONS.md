# QUESTIONS: what is still open

Only what is truly open, by the stage that answers it. Science questions change the hazard noticeably (outside the bootstrap spread, or more than about 5 %) or the method defended in the paper; they come to Pablo or the co-authors. Checks are work a session does with the stated default and lists under "Defaults taken" in its report. A closed question becomes a rule in `DECISIONS.md` and leaves this file.

## For the co-authors (tree weights; send early)
| id | question | default until they answer |
|---|---|---|
| Q-13 | Rate convention: full catalogue or declustered in the seismic model (and the philosophy note: rates from the full catalogue, clustering in the step to probability) | full / declustered 0.5 / 0.5 |
| Q-14 | Declustering in the tree: full against nearest neighbour, or the four algorithms | nearest neighbour in the tree, the others tornado rows |
| Q-15 | Interface b per segment: own / shared / whole margin | 1/3 each |
| Q-17 | Fault database A or B | A in the tree, B and B-mm tornado rows |
| Q-18 | Fault linkage: single / multi-fault, or multi-fault alone | 0.5 / 0.5 |
| Q-30 | GMM set and weights; calibration on all magnitudes or large ones | GMM-FIT, equal weights, also shown rank-based |
| Q-31 | GMM truncation | 3σ |
| Q-32 | Arteta et al. (2023) in the crustal set | comparison only |

## IF (interface sources)
None for Pablo. Checks: the segment Mmax against 1960 (seg1's area holds a median Mw 9.08, 1960 was 9.5; rule H already caps at the fitted corner); the largest plausible rupture on the margin (full-margin ruptures exist at tiny rates above Mw 9.67).

## IS (in-slab sources)
| id | question | who | default |
|---|---|---|---|
| Q-57 | Kernel calibration with other training / test splits, so n stands without the floor n ≥ 5 (also crustal) | Pablo after IS | keep n if one split gives a clear maximum |
| Q-58 | A large historical event in the pattern without it dominating a cell (79 % of Concepción's in-slab rate from one event in psha_chile6) | Pablo after IS | pattern with and without historical events, share of the largest event per city |

## CR (crustal and faults)
| id | question | who | default |
|---|---|---|---|
| Q-19 | Fault Mmax for long multi-fault ruptures: Leonard alone, or Thingbaijam / Shaw on the Liquiñe–Ofqui scenarios | Pablo after CR | Leonard; trial of the others |
| Q-20 | Seismogenic thickness 20 km against D90 per class | Pablo after CR | trial 15 / 20 / 25 km |
| Q-21 | Fault excess over the catalogue fit (arc 3.6× at Mw 6, Patagonia 3×): accept and discuss, or a lever (fault Mmin, partial ruptures) | Pablo | accept and discuss; Mmin 6.0 / 6.5 as a stated option, never tuned to the catalogue |
| Q-22 | ψ per class (lower in the arc), and ψ constrained by the fault count test | Pablo | 0.6 / 0.8 / 1.0 everywhere; trial per class |
| Q-23 | Slip rates: Liquiñe–Ofqui (class 3.0 against 14–19 mm/yr measured), Fagnano (5.9 against 7.8–15.7), the CHAF-added faults (0.5 against MASCSN26) | Pablo | release values; compare |
| Q-28 | 1879 Magallanes (Mw 7.0) in the Patagonia background | Pablo | through the pattern (D-MF-04) |
| Q-62 | Crustal Mmax and pad in the joint fault–background MFD | Pablo after CR | quick fits and hazard at the fault cities |
| Q-63 | Multi-fault rupture set: jumps, subsection length, the whole-fault rule | Pablo after CR | trials |
| Q-64 | Background near faults: a taper above Mw 6 near the traces, and the background Mmax | Pablo after CR | no taper; trial 10–20 km |
| Q-65 | Magallanes–Fagnano: the joined main trace or the published traces | Pablo after CR | joined trace; CR compares |
Checks for CR (defaults, no question): Fagnano Mmax 8.2 in the old table against 7.7 (Q-34); the forearc record above its fit, reported with the join (Q-35); join per ψ or one background (Q-24), report first; the psha_chile8 multi-fault files in OpenQuake 3.26.2 (Q-70).

## HAZ (hazard runs)
| id | question | who | default |
|---|---|---|---|
| Q-33 | Hazard grid with full settings, or interface Mmin 6.0 and 0.2 bins | Pablo | full settings if time allows |
| Q-66 | Vs30 of the CSN and GEM maps, and a matching run of ours | Pablo | read both reports; one extra run |
Check for the tornado stage: it calls upstream stages with overrides and keeps the results in its own run folder (Q-47).

## Catalogue (frozen)
| id | question | who | default |
|---|---|---|---|
| Q-84 | Potin depth errors: note to Sergio Ruiz (`trials/depth_error/nonlinloc/note_sergio.md`) | Pablo sends it; S. Ruiz | reopen the catalogue only if the answer moves the class totals |
