# PLAN

One session per stage, end to end. Each brief lists its stage's questions from `QUESTIONS.md`; everything else the session decides with the stated default and lists under "Defaults taken".

## Done
- [x] Setup: design, environment, references, porting map
- [x] DATA: frozen geometry and documented inputs → `data-09`
- [x] CAT: catalogue, magnitudes, classification → `cat-15` / `cat-17`
- [x] STATS: completeness, fits, declustering, planes, depth model → `stats-06`; moment budget and rule H → `stats-09`

- [x] METHODS_01 (24 Nov): method notes DATA, CATALOGUE, CLASSIFICATION, STATS in `docs/methods/`, every rule reviewed by Pablo
- [x] FIG_01 (rejected) and FIG_02 part A (24–26 Nov): figure audit and picks, `docs/FIGURES_audit_picks_2026-11-26.md`

## Next
- [x] STATS_07 (27 Nov): three uncertainty methods as tornado rows, whole sequences the reference → `stats-10` (with the files FIG needs)
- [x] CAT_5 (26 Nov): alternative catalogue with NonLinLoc depths (`cat-18`–`cat-21`), a tornado candidate
- [x] CR_01 (26–30 Nov): crustal sources `cr-20`: seismicity to Mw 6 where faults are mapped, multi-fault systems by SHERIFS and by the inversion; published for HAZ
- [x] CAT_06 (27 Nov): final catalogue `cat-22` / `cat-23` (every class total within 1 % of before)
- [x] NonLinLoc catalogue on the final recipe (27 Nov): `cat-24` / `cat-25`, tornado row
- [x] STATS_08 (27 Nov): final fits `stats-11` on `cat-23`; NonLinLoc row `stats-12`; nothing outside its spread. **Base closed (D-ORC-05).**
- [ ] Source method notes (interface, in-slab, crustal) in `docs/methods/`, reviewed rule by rule as the base
- [x] IF_01 (27 Nov): interface sources `if-02`, published for HAZ (Q-88 open: the largest rupture)
- [x] IS_01 (27 Nov): in-slab sources `is-03` (n = 3, historical events kept), published for HAZ
- [x] FIG_03 (27–29 Nov): the base figures final, 63 approved; registry `docs/FIGURES.md`
- [ ] FIG: interface (topic 59, `if-03`), in-slab (topic 58, `is-03`) and crustal (`cr-20`; list in CR.md, Requests) figures
- [ ] GMM: port GMM-FIT and the comparison sets (co-author answers Q-30–32)
- [ ] IF: the two Q-88 tornado rows (upper cut of the Gaussian; budget from 10 km), before the tornado
- [ ] HAZ: city and grid runs (Q-33, Q-66)
- [ ] Tornado and tree: `config/model.yaml`, rows (catalogue NonLinLoc, uncertainty methods, …), verdicts (D-LT-01)
- Figures: when Pablo builds a presentation or the manuscript, from the kept versions (D-FIG-02)
- [ ] Paper

## Final run of 27 Nov: applied
Segments by footprints; new arc; no Moho fade; no Mw ≥ 8 rule (1600 own row); Aysén 1960 at the Centennial epicentre; acceptance tests drawn; moment constant 9.05; Antarctic 1.82 cm/yr; arc Mmax 7.7; three uncertainty methods; regional units for the faults; NonLinLoc row. Not applied, left to its stage: the depth-model kernel (IS); the Puerto Williams coordinates (HAZ checks them before its first run).

## Next base update (not now; one pass of DATA, CAT, STATS, then the sources read it)
Pablo, 29 Nov: another data update will come, probably as the final run. Collected for it:
1. Antarctic interface (D-CLS-14, decided 29 Nov): DATA builds the plane from 46.2° S, dip 15°, 5–50 km (`config/data.yaml` `interface.antarctic`); CAT switches the rule on (`config/catalog_antarctic.yaml` into `catalog.yaml`); STATS recomputes the Antarctic budget (area × 1.76) and the crustal fits (about 3 more weighted events south of 45° S); IF rebuilds the Antarctic source (Mmax 8.5 against 8.73 the area holds: to decide then); DECISIONS D-IF-10, D-CLS-07, D-CLS-13 and the method note reworded; figures that show the plane (39, 41) redrawn.
2. The Puerto Williams coordinates (DATA).
