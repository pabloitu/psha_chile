# CRUSTAL: background classes, fault sources, the multi-fault system and the join

Method note for the crustal sources. State: METHODS_03, second pass (13 Dec 2026): the frozen model (DECISIONS, "The model is frozen"), after the code review (`orchestration/REVIEW_CR.md`) and the decisions of 11 and 13 Dec.

- **Run of the model:** `runs/crustal/cr-25` (13 Dec; fits `stats-18`, catalogue `cat-35`, geometry `data-11`), the crust of the frozen model `final-2026-12`; its hazard is `haz-18` (sites), `haz-19` (grid), `haz-20` (disaggregation). Numbers are `cr-25`'s unless a run is named.
- **Earlier runs named below:** `cr-22` (6 Dec, the hazard runs to `haz-12`), `cr-23` (11 Dec, the reviewed code, reproduces `cr-22`), `cr-24` (11 Dec, the final run: as `cr-25` but single faults at 20 km).
- **Not in the frozen model:** the post-freeze items, in their own section below.
- Rules: D-CR-01 to D-CR-19, D-MF-01 to D-MF-04, the crustal parts of D-STA-05, 10, 11, 12, 13, D-LT-08, D-LT-09 and the two blocks of 11 Dec in `orchestration/DECISIONS.md`. Settings `config/crustal.yaml` and the crustal block of `config/model.yaml`; code `src/psha9/crustal/`. SHERIFS: `docs/methods/SHERIFS_setup.md`. Session reports: `orchestration/CR.md`, `REVIEW_CR.md`.
- Citations: "read" means the page was opened by the crustal review (`docs/review/REV_CR_provenance.csv`); "not read" means it was not.

## Flags (read these first)

**The note, the code and DECISIONS disagree** (as found on 12 Dec; not checked again against DECISIONS in the second pass)
1. D-CR-03 says "n per class from its S-test curve". The code takes the first local maximum from n = 5, and the test's own best is n = 3 in forearc, arc and backarc. n = 5 is a fixed choice (Pablo, 11 Dec: "Decisión práctica"), not a calibration.
2. D-CR-17 says "no class Mmax cap on linked ruptures". True for SHERIFS (tops 7.7 to 8.0). The inversion ends at the class Mmax, 7.7 (Pablo, 11 Dec: "ponlo a 7.7 y está bien"). D-CR-18 does not name the top.
3. D-CR-07 says 138 faults. Database A has 137 since 11 Dec (D-MF-01 has it).
4. D-CR-13 says the offshore forearc "keeps its fit". The files hold its fit minus three faults whose midpoint lies off the land polygon (Chacao, Mejillones north, Santa María): 0.168 against 0.173 per year at Mw ≥ 6 (REVIEW_MODEL, mismatch 7).
5. D-CR-13 and D-MF-01 still list 1879 among the Patagonia events "away from the system"; D-MF-04 (reversed 11 Dec) makes it an event of the system. The catalogue still has its epicentre 115 km from the trace.
6. The block "After phase 2" says CL-056c "ends about 5 km from AR-0056a". Measured: 16 km (5 km was its distance to CL-056d).
7. D-CR-16 says "no run checks Mw ≥ 7.5". Every run writes that check (`hist_checks.csv`, Mw ≥ 7.5 since 1830).
8. D-CR-14 names `cr-21` and 26 rows; D-CR-11 still names "B-mm"; D-CR-05 names `stats-11`; the numbers of D-CR-19 are `cr-21`'s. Stale, not wrong in substance.
9. D-CR-12 says "a rupture is dropped only for an unreasonable length" in its history; no length rule exists in the code.

**Ours and not approved:** three rows are left: the tapered single-fault shape (32), the faults outside the linked systems at the mean of six shapes (61), the fit-minus-faults join as the check (66). The other eleven of 12 Dec were approved by Pablo on 13 Dec (DECISIONS, "The rules not yet approved"; tagged in the table).

**Citations not read by this session:** Zaliapin and Ben-Zion 2013 (declustering, STATS), Frohlich 1992 (typing of mechanisms, read by CAT), Mendoza et al. 2015 (the Fagnano rate; no PDF), Chartier et al. 2017, Wells and Coppersmith 1994, Hanks and Bakun 2008 and Leonard 2010 (no PDF: the three laws were checked only against the SHERIFS and OpenQuake code), Danciu et al. 2021 and Petersen et al. 2024 (the cut and the join are "of the same kind as" ESHM20 and NSHM23, not checked against them), Kagan 2002, Santibáñez et al. 2019 and Costa et al. 2020 (searched, not read in full), Martinic 1988 and Cisternas and Vera 2008 (1879; not held), Sandoval and De Pascale 2020 and Aguilera-Cortés et al. 2024 (the CSN's Magallanes sources; not held), Biasi and Wesnousky 2016.

## 1. Method

### Background classes and their fits
The crustal area is split into four classes by polygon: forearc, arc, backarc and Patagonia (D-CLS-07, D-DAT-01). Each class has one fit from STATS (D-CR-01): the full-catalogue rate above Mw 5.0 (D-CR-02), its own b where it holds at least 30 complete events and the crustal family b otherwise (Patagonia; D-STA-12), Mmax as the largest weight-1 event plus 0.2 (D-STA-10) except the arc, fixed at 7.7 (Aysén 1960, no pad, D-CR-06), and the corner of the tapered line from Mmax and b. The crustal tables start in 1976 with a step at Mw 7.5 from 1905 (D-STA-05). The classes are split into regions for the comparison with the faults (D-CR-13): the inland forearc (epicentres on land) and the offshore forearc; the arc north of 38.0° S and the Liquiñe–Ofqui region (the arc south of it). A region has its own rate and the b, Mmax and corner of its class; the two regions with mapped faults are STATS rows, the other two are the class row minus the region row.

| unit (`stats-18`, tapered; the same values as `stats-13`) | events | b (sd) | rate ≥ 5.0 / yr | Mmax | corner | N(≥ 6) / yr |
|---|---|---|---|---|---|---|
| forearc | 899 | 1.036 (0.078) | 3.44 | 7.3 | 7.11 | 0.311 |
| inland forearc | 253 | 1.036 (class) | 1.53 | 7.3 | 7.11 | 0.138 |
| offshore forearc | 646 | 1.036 (class) | 1.91 | 7.3 | 7.11 | 0.173 |
| arc | 91 | 1.094 (0.143) | 1.59 | 7.7 | 7.52 | 0.128 |
| arc north of 38° S | 53 | 1.094 (class) | 0.88 | 7.7 | 7.52 | 0.070 |
| Liquiñe–Ofqui region | 38 | 1.094 (class) | 0.71 | 7.7 | 7.52 | 0.057 |
| backarc | 132 | 0.949 (0.240) | 1.88 | 7.7 | 7.48 | 0.210 |
| Patagonia | 15 | 1.022 (family) | 0.20 | 7.9 | 7.70 | 0.019 |

A fit becomes a list of rates on 0.1 bins from Mw 5.0. The tapered list ends at Mmax, its last bin carrying the rest of the line, as the interface and the in-slab (Pablo, 11 Dec; to `cr-23` it ran to 0.2 above Mmax: the same N at every magnitude, the moment of a list 2.2–2.3 % higher).

### Spatial pattern
The rate of a region is spread over the 0.1° crustal grid of `data-09` by a smoothed pattern of the events of its class (D-CR-03): the nearest-neighbour declustered events from Mw 5.0 (D-STA-13; zaliapin_benzion_2013, not read here), each as a rate w / (t_end − T_c(m)) over the margin table with its historical steps (7.0 from 1905, 7.5 from 1830), smoothed with the kernel of Helmstetter et al. (2007): a power kernel of exponent 1.5 whose bandwidth is the distance to the n-th neighbour (helmstetter_2007 p. 3, eq. 1, read). Ours, not the paper's: the bandwidth is at least 5 km (0.5 km there), the kernel is cut at 500 km and normalised within the cut, and events are weighted by their rate. n is 5 in every class. A split test (the pattern of the events before 2010 scored on those after, helmstetter_2007 p. 4, read) is run and written, but it does not set n: its best is n = 3 in three classes and the rule takes the first maximum from 5. One pattern per declustering algorithm; nearest neighbour is the model, the three window patterns are tornado rows. Each cell is a point source (D-CR-04): 0–30 km, hypocentre 10 km, the nodal planes of the cell's class, OpenQuake's `WC1994` rupture scaling with aspect ratio 1, source Mmin 5.0.

Nodal planes per class (D-CR-05, `stats-13/npd.csv`; mechanisms typed by their P, T and B plunges, frohlich_1992, read by CAT; the two largest types each at least 10 %, one plane each): forearc normal 150/55/−90 (0.46) and reverse 350/35/85 (0.54); arc south of 19.1° S strike-slip 10/90/180 (0.89) and normal 30/60/−125 (0.11); arc north of 19.1° S normal 320/45/−75 (0.53) and strike-slip 120/80/−15 (0.47); backarc reverse 10/55/95 (0.71) and strike-slip 135/75/−10 (0.29); Patagonia the Magallanes–Fagnano plane 110/90/0 (fewer than 15 mechanisms).

### The fault databases
Database A is the model (D-CR-07): the SARA release of the compilation of Santibáñez et al. (2019) with the slip rates of Costa et al. (2020), curated by Pablo to 137 faults (`data/raw/faults/faults_A_2026-11-22`, `CHANGES_faults.csv`), with four hand rows (Bajo Molle, Marga Marga, Laguna Verde, Carranza), four faults on the strands of Maldonado et al. (2021; CHAF; pp. 1–7 read for the Magallanes point below) and San Ramón on the 25 proved CHAF strands. 132 are sources (the Magallanes–Fagnano system as one); faults wholly outside the crustal area are not.

The CSN faults (the MASCSN26 fault sources, bravo_2026; restricted, never published) are a single-fault tornado row labelled "CSN" (Pablo, 9 Dec). Its slip rates are "as reported" only in name: the MASCSN26 files give earthquake rates, not slip rates, so for 126 of the 166 faults the slip rate was computed back from the published rates (exact for most; within 2 % for six), and for the rest it is the SARA or GPS value of the matched fault. The original slip-rate data are being sought. The row on the MASCSN moment budget was dropped on 9 Dec ("we dont use m-corrected").

Properties (D-CR-08): one slip rate per fault, the release's preferred value; for 114 faults a class value (0.1–1 → 0.5 mm/yr, 1–5 → 3.0, 0.01–0.1 → 0.055), for the rest a range midpoint or a measured value. Dip from the source text (">60" 72°, "<45" 37°); rake from the kinematic class. On the Liquiñe–Ofqui every one of the 70 faults carries a class slip rate (34 at 3.0, 36 at 0.5): nothing is measured. Whether the release's slip rate is net slip or its strike-slip part is not stated (1–2 % apart here).

### Single-fault sources
Each fault is a simple-fault source from the surface to the seismogenic thickness of its class (next section), width thickness / sin δ, aspect ratio 2, with the moment rate ψ μ L W s (youngs_1985 p. 953, eq. 15, read; μ 30 GPa, the convention; ψ 0.6 / 0.8 / 1.0). Mmin 6.0 (D-CR-09). Mmax by Leonard (2014, interplate, as OpenQuake has it: Mw = log A + 3.99; leonard_2014 pp. 2957–2958, Table 3, read) on the fault area. The moment goes into one of six shapes at 1/6 each (D-CR-11): the three relations of Anderson and Luco (anderson_1983 pp. 473–474, eq. 5, read); Youngs and Coppersmith (youngs_1985 pp. 952–953, read; where Mmax is below 6.6 the second Anderson–Luco relation stands in, on 24 of the 132 faults); a tapered line with its corner at Mmax, listed to 0.5 above it (ours); and the UCERF2 Type-B form (0.67 of the moment in a Gaussian on Mmax, σ 0.12, cut at 2σ; ucerf2_2007 p. 41, read), whose Gutenberg–Richter part starts at Mw 6.0 with the class b by Pablo's decision (UCERF2: 6.5, b 0.8 and 0).

Single faults are not a branch of the tree (their count test in the Liquiñe–Ofqui region fails: seven times the catalogue at ψ 0.8, p 10⁻⁵). They are the tornado row `segmented` and three rows "at a coupling" (ψ 0.12, fitted to the regional fit; c 0.47, that of the SHERIFS reference; c 0.25, that of the inversion). But in every file of the tree the faults outside the two linked systems are single-fault sources, at the mean of the six shapes and the thickness of their class.

### Seismogenic thickness by fault group
One thickness per class, single and linked faults alike (Pablo, 13 Dec; it replaces the 20 km of every single fault and the 15 km of the linked systems only):
- **Arc faults 15 km**, the Liquiñe–Ofqui and its region included, San Ramón and the reverse faults too ("15 kilómetros ya es caleta para una falla de bajo ángulo"). For the Liquiñe–Ofqui 15 km is an upper value: Pérez-Estay et al. (2020, `refs/perez-estay_2020.pdf`, pp. 13 and 17 of 27, read) give events to 12.5 km and a brittle–ductile transition at 10–12 km at 44° S; Lange et al. (lange_2008 pp. 19 and 21, read) hypocentres shallower than 10 km at 42° S. The 20 km row of the system stays.
- **Forearc faults 30 km**, never below the slab top under the trace ("yo le pondría 30 kilómetros nomás, parejo a todas las del antearco"). The slab top is Slab2 (hayes_2018), the shallowest node under points every 2 km of the trace, in whole kilometres. It acts on four faults: Santa María 24 km, Caleta Herradura 25, Mejillones north 27, Mejillones 28. Farías et al. (2011) and Bishop et al., named for the depth of the forearc faults: not read, no PDF.
- **Backarc faults 20 km** (16 faults; nothing read for them). **Magallanes–Fagnano 15 km**, the single joined source too.
- **Low dips.** The width is thickness / sin(dip) and is not capped (Pablo, 13 Dec). 41 of the 132 sources are wider than long; the large cases are La Cantera and Cerro Salinas (dip 20°, 58 km wide, 22 and 33 km long) and Bajo Molle (31°, 58 km wide, 8 km long).
- **Effect** (`cr-25` against `cr-24`, the same model with single faults at 20 km): forearc faults moment rate +49 %, N(≥ 6) +16 % (0.059 → 0.068 per year), Mmax +0.1 to +0.2; arc single faults moment rate −25 %, N(≥ 6) −9 %; the Fagnano single source Mmax 7.9 → 7.8, N(≥ 6) −15 %; backarc unchanged; SHERIFS and the inversion unchanged (they were at 15 km). The fault files of the tree gain 1.8 to 3.6 % in total rate. The inland forearc faults now expect 3.2 events of Mw ≥ 6 since 1976 against 3.3 observed (2.8 before); the arc north 0.81 against 3.9 (0.88 before). The effect on the hazard is in the hazard note (`haz-18`).

### The Magallanes–Fagnano system
Six sections of the SARA release, 446 km mapped, each at 5.9 mm/yr (4.4–6.8; the GPS rate of the whole zone, mendoza_2015, not read) (D-MF-01, D-MF-02). To `cr-23` it had seven sections and 490 km.
- **Maldonado et al. (2021) has no trace of it:** none of its 17 fault systems is the Magallanes–Fagnano (maldonado_2021 p. 6, Table 1, read) and its data end at 47.9° S. The CSN added its own traces (bravo_2026 pp. 75–77, read): four strands at 6.5 mm/yr and two faults at 1.0 mm/yr south-west of Punta Arenas that database A does not have.
- **A 67 km stretch has no trace in A** (between CL-056b and CL-056c; not 114 km, as earlier reports said). It is not unmapped ground: it comes from two curation rules, side strands out (15 Nov) and each country's database inside its border (119 km of the Argentine trace lie in Chile). The CSN's strands cover it. A second bridge of 16 km joins CL-056c to AR-0056a.
- **CL-056d left database A on 11 Dec.** It ran 38 of its 44 km beside CL-056c, 5–8 km away, both at the full rate. The orchestrator chose the strand, as Pablo asked, by the rule of 15 Nov (the strand beside the main trace goes): CL-056c is the longer and continues the trace east of the gap. Against the choice: the CSN's continuous strand to the Atlantic runs 6 km from CL-056d, and CL-056c lies on the CSN's "Deseado" fault. Effect: moment −8.9 %; the joined source no longer doubles back.
- **As a single source** (tornado rows): the sections joined west to east, the gaps bridged by straight lines; Mmax 7.8 by Leonard on the system area at 15 km (8.0 in `cr-23`, with seven sections and 20 km).
- **In the tree:** the sections are linked by SHERIFS; every run of neighbouring sections is a scenario (15; 21 in `cr-23`), the two gaps crossed, no Coulomb filter (no stiffness exists for it).
- **1879** (2 February, Ms 7–7.5) is an event of this system (D-MF-04 reversed, 11 Dec; bravo_2026 p. 121 and ammirati_2020 p. 1, read: felt VIII in Ushuaia, VII in Punta Arenas). No code names it. In `cat-27` it sits 25 km from Punta Arenas at Mw 7.0, older than every table that would count it, so it is in neither the rate nor the pattern; its epicentre is to be corrected through the overrides when Martinic (1988) or Cisternas and Vera (2008) is in `refs/`.
- The other Patagonia events of Mw ≥ 6 away from the system (1950, 1959, 1960, 1970, 1972) have no source above Mw 6: a limitation of the fault database (Pablo, 27 Nov: "Limitation honestly."). The 1950 Mw 6.9 lies 6 km from one of the CSN's two extra faults.

### The Liquiñe–Ofqui system: ruptures
All 48 traces of database A link (Pablo, 27 Nov: "Keep 48, all link"); the 22 other faults of the region take part as unlinked members (29 Nov: "I want those faults inside SHERIFS"). The rupture set follows the UCERF3 path rules (milner_2013 p. 2, Table T1, read): at least two subsections per trace, azimuth change at a junction and end to end at most 60°, cumulative azimuth 560°, cumulative rake 180°. Ours: subsections of 5 km (about half the seismogenic thickness there), azimuths of single subsections (of two there), no single-subsection connector, and a jump of 15 km (5 km there; 10 and 20 km are rows). Ours too is the Coulomb filter (UCERF3 has another, milner_2013 pp. 6–7): a scenario is kept when, walked from one of its ends, no jump lands on a receiver whose summed stiffness from the source trace is negative (the stiffness file is frozen, 22 Nov; unfiltered is a row). At 15 km with the filter: 97 whole-fault scenarios (46 at 10 km, 114 at 20 km, 121 unfiltered). Thickness 15 km in the tree, 20 km a row. A rupture's magnitude comes from its area by one of three laws at 1/3 each. The budget of a trace is ψ times its slip rate.

Two methods turn the budgets into rupture rates, at 0.5 / 0.5 (Pablo, 29 Nov: "Both methods for the tree for now"; 9 Dec: "the 2 goes in the LT as alternative hypothesis").

### SHERIFS
The code of Chartier et al. (chartier_2019 pp. 1680–1682, read; chartier_2017 not read; commit 4c12b37, run unchanged; `SHERIFS_setup.md`). The slip budget of every fault is spent step by step on the ruptures it takes part in, under a target shape, here one truncated Gutenberg–Richter line with the b of the region and the whole of it on the faults from Mw 6 (Pablo, 28 Nov: R = 1); what a fault cannot spend is its unspent slip. Three things are SHERIFS's own and are left as published:
- **Its laws.** "Le2010" is Leonard (2010), Mw = log A + 3.983 for strike-slip; "WC1994" is 3.98 + 1.02 log A minus 0.13 on every single fault; magnitudes rounded to 0.1. The inversion and the single faults use the OpenQuake forms (no 0.13). Under Wells and Coppersmith a single trace is one 0.1 bin smaller in SHERIFS than in the inversion.
- **Its moment constant.** SHERIFS uses log M0 = 1.5 Mw + 9.1, our code and the inversion 9.05: 12 % in moment for the same slip, between the two halves of the tree (stated, Pablo 11 Dec; small beside the spread of ψ).
- **Its sampling.** The code never applies its seed, so a branch is the mean of five runs and a run cannot be repeated bit for bit: `cr-23` against `cr-22`, N(≥ 6) −1.4 to +0.7 % on the tree branches, −4.2 % on the 10 km row. The raw outputs are kept with the run.

`cr-25`, reference branch (ψ 0.8, Leonard, 15 km): the faults of the region give 1.87 times the N(≥ 6) of the regional fit (the 48 traces 0.094 per year, the 22 others 0.016; the rate of the two traces north of 38° S is booked to the arc north), N(≥ 7) 0.0076 on the traces, a top of 7.7, 0.39 of the traces' budget unspent (0.61 of the others'). Over the nine tree branches 0.94–2.29 of the fit, tops 7.7–8.0, 0.39–0.44 unspent. Fagnano (six sections): N(≥ 6) 0.057, top 7.8, 0.05 unspent; over the branches 0.026–0.069, tops 7.8–8.2.

### The UCERF3-form inversion
D-CR-18; the equation set of Page et al. (2014; page_2014 pp. 1182–1184, Table 1, read). Every possible rupture is a source: the whole trace, every floating run of two or more subsections, and every path by the rules above, one magnitude each from its area, slipping M0 / (μ A) on its subsections. The unknowns are their yearly rates.
- **Rows.** The slip rate of every subsection, divided by its rate (weight 1; by 0.1 mm/yr where the rate is lower, p. 1182, eq. 1; no subsection is that slow) and in m/yr (weight 100); the regional fit per 0.1 bin (weight 10); a water level of 0.01 of the moment.
- **The target** is the full regional fit, with nothing off the faults (UCERF3 keeps an off-fault share; a stated limitation). The rows start at the first bin the sources reach, 6.1, and the seismicity model keeps the 6.0 bin on these branches.
- **The top** is the class Mmax of the region, 7.7 (Pablo, 11 Dec); no source lies above it. To `cr-23` it was UCERF3's California value 7.85, with a top of 7.8. No single trace exceeds 7.4, so only paths are cut.
- **A path is kept** only if its magnitude is at least one bin above that of its largest single-trace part (ours; removes under 0.4 %).
- **Sources:** 79 352 paths at 15 km give 37 786 / 34 963 / 23 495 sources by law with the top at 7.7 (counted in `trials/review2/cr/sizes.txt`; 42 043 / 39 284 / 28 153 with the 7.85 of `cr-23`).
- **The implied coupling.** The slip budget holds 2.4 to 4 times the moment of the fit (ψ 0.6 to 1.0), so every budget is scaled by the moment of the target over the moment of the budget (field_2014 p. 1149, read). The same page says UCERF3 gives this option zero weight. With it the inversion returns the catalogue fit by construction and ψ moves nothing: this half of the fault tree is tied to the seismicity. `cr-25`: 0.42 / 0.31 / 0.25 at ψ 0.6 / 0.8 / 1.0, that is 0.249 of the database slip rate.
- **The solver** is UCERF3's simulated annealing (page_2014 pp. 1187–1189, read): zero start, one rupture moved per step, Metropolis acceptance, rates not negative; the mean of 10 runs of 10⁸ steps, seeded. Ours: the size of a step, the last state returned instead of the best, the fixed number of steps.
- **Files.** Each linked rupture is written on its own 5 km subsections; floating runs go to their trace's source, whose floating ruptures follow Leonard (2014) in OpenQuake whatever the branch's law. Fagnano is SHERIFS on these branches too.

`cr-25`: the region's faults give N(≥ 6) 0.042 per year from Mw 6.1, 0.74 of the fit (on the fit with the 6.0 bin of the seismicity model); at Mw ≥ 7, 1.00 of the fit; top 7.7; 0.69 of the budget unspent at ψ 0.8; P(one Mw ≥ 7.7 since 1830) 0.033, the fit's own value (SHERIFS reference: 0.044). With the 7.85 and the longer lists of `cr-23`: top 7.8, P 0.028.

**Without the implied coupling** (three tornado rows, ψ 0.6 / 0.8 / 1.0, against the row of the inversion; Pablo, 11 Dec): the budget is ψ times the slip rate, as in SHERIFS. Result (`cr-25`): flat in ψ. The magnitude rows hold the solution at the catalogue (0.78 of the fit at Mw ≥ 6 at every ψ, 1.06–1.07 at Mw ≥ 7) and the slip that does not fit stays unspent (0.59 / 0.71 / 0.78 on the traces). The coupling that matches the catalogue is 0.25 of the database slip rate; these solutions spend 0.27–0.28. An inversion with magnitude rows cannot test the slip budget.

### Faults and seismicity: the join
In every region with mapped faults the seismicity model ends at Mw 6 and the faults carry everything above (Pablo, 27 Nov: "I think we should do seismicity until 6, and then only faults, to comply with ESHM20 model"; "EVERY REGION."). The 6.0 is ours: ESHM20's own value was not read. The offshore forearc keeps its fit minus three coastal faults. There is no seismicity-only branch; it is the row `no_faults`. A join of the kind of the US NSHM 2023 (the fit minus the faults; petersen_2024 not read) is kept only as the check of the faults against the fit (`join.csv`, `jump.csv`): above Mw 6 the faults of the tree (the mean of its branches) carry 1.14 times the N(≥ 6) of the fit in the Liquiñe–Ofqui region, 0.23 in the arc north, 0.46 in the inland forearc, 0.33 in the backarc and 4.9 times it in Patagonia (`cr-25`).

### The coupling of the Liquiñe–Ofqui region (analysis, not a tree setting)
Three quantities are kept apart (D-CR-12, D-CR-19): ψ, the share of the slip rate declared seismic; the unspent slip; the effective coupling c = ψ × (1 − unspent). `cr-25` (`coupling.csv`, `coupling_fit.csv`): single faults spend everything and meet the regional fit at ψ 0.12; SHERIFS leaves 0.41–0.47 unspent at every ψ and meets the fit at ψ 0.43–0.64 (c 0.25–0.34, by law); the inversion sits at c 0.25 by construction. The count observed since 1976 is 3.8 weighted events of Mw ≥ 6; the record back to 1905 lifts the observed rate by 9 %, so missing events do not explain the gap. Partitioning the arc rate across the 70 faults by orientation removes 39 % of the budget and leaves SHERIFS at 1.4 of the fit (CR_03); the slip rates of the model were not changed (Q-23, with the co-authors). BEM relative rates are not used (TRIED 93, 94).

### The tree and the tornado
Tree (D-LT-08, `tree.json`): the method first, SHERIFS / inversion at 0.5 / 0.5; under SHERIFS ψ 0.6 / 0.8 / 1.0 and the three laws (nine paths at 1/18); under the inversion the three laws (three paths at 1/6, its files at ψ 0.8). Fixed: full rates, the nearest-neighbour pattern, database A, the tapered line with pad 0.2 and the arc at 7.7, 20 km (single faults) and 15 km (the systems), jump 15 km with the filter.

Tornado (D-LT-06, D-LT-09): 30 rows besides the reference (26 in `cr-23`): declustered background rates; three window patterns; the fit cut at Mmax; class Mmax pad 0.0 and 0.4; the segmented system and three single-fault rows at a coupling; ψ 0.6 and 1.0; the two other laws; the inversion (`method_u3`); the system at 20 km; jumps of 10 and 20 km; no Coulomb filter; the three rows of the inversion without the implied coupling (new; `u3_free_psi060`, `_psi080`, `_psi100`, against `method_u3`); single-fault pads 0.2 and 0.4; the CSN faults; the catalogue rows (`cat_nll`, `cat_band20`, and new `cat_band125`), each the reference path rebuilt on its base; no faults. Two choices whose effect was known have no row: the 22 other faults as single sources (the region at 2.40 against 1.79 of the fit) and single-subsection ruptures.

### Checks of a run
The fault MFD per class and region against the fit (`class_mfd.csv`, `join.csv`); the count test of the Liquiñe–Ofqui region (expected against observed, Mw ≥ 6 and ≥ 7, Poisson probability per branch); the historical checks (Mw ≥ 7 since 1905, Mw ≥ 7.5 since 1830); the Mw ≥ 7.7 test (P of at least one since 1830: 0.03–0.13 on the multi-fault branches); the parse check of every OpenQuake file (131 files, 532 475 sources, none missing, rates within 3.3 × 10⁻⁵); 32 tests; the one-site job at Puerto Aysén (not run by this session).

## Post-freeze items (not in the frozen model)
From the list of DECISIONS, "The model is frozen" (13 Dec); no rerun before the co-authors answer.
- **SHERIFS's seed.** The original code never applies it, so each branch is the mean of five runs (Pablo: "ok"). Size: the linked N(≥ 6) moves 0.6–1.1 % between builds, the tree at the sites at most 0.4 %; one tornado level crossed the 10 % line by it (the jump distance, 8.6 → 10.6 %).
- **Mesamávida fault** (36° S; Vega-Ruiz et al. 2025, not read). In CHAF (three strands, 26 km), not in the CSN's database, so not added (Pablo: "Si la incluyó, debemos ponerla también"). Size: N(≥ 6) about 0.0014 per year and Mmax 6.6 with the generic values of the faults added from CHAF.
- **A hypocentre-depth distribution for the crustal point sources** (now one depth, 10 km): a future tornado row. Not measured.
- **The epicentre of 1879** waits for Martinic (1988) or Cisternas and Vera (2008); it changes no rate.

## 2. Chosen after a result
A record, not a defence: what was seen, and what was chosen. From REVIEW_AUDIT (A 2, A 3, A 9, A 10, A 11, section E; `docs/review/AUDIT_after_result.csv`, rows `CR_*`) and REVIEW_02.

1. **Kernel n.** Seen: the split test peaks at n = 3 in forearc, arc and backarc (the arc 14 log-likelihood units better than at 5). Chosen: the floor of 5 kept; Pablo, 11 Dec: "Decisión práctica". Effect on hazard not measured.
2. **Arc Mmax 7.7.** Pinned to one event, Aysén 1960; 7.9 with the pad before 24 Nov.
3. **Regions.** Seen: against the whole-arc fit the multi-fault system was 0.7–1.2 of the fit; against the fit of its own region (0.058 per year) 1.0–2.2. Chosen: the region (Pablo's rule, 26 Nov, older than the comparison).
4. **Class b in the regions.** Seen: the inland forearc's own b is 1.15 against the class 1.03; with the class b the fit expects 6.5 events of Mw ≥ 6 since 1976 against 2.9 observed. Chosen: the class b, one rule.
5. **The cut at Mw 6.** Seen: with it the backarc model holds a third of the observed Mw ≥ 6 rate (4.2 expected against 10.9) and the arc north half (2.0 against 3.9). Chosen: kept in every region; "no seismicity only branch".
6. **Thickness.** Seen: 20 km raises N(≥ 6) by 27 % and P(Mw 7.7) from 0.045 to 0.085. Chosen: 15 km on depth evidence; 20 km a row labelled "calibrated on 1960"; 12 km not run.
7. **Jump 15 km** (UCERF3: 5 km). The sets were judged by whether they reach the Mw 7.7 of 1960. The passing weights of Biasi and Wesnousky were not applied, on an estimate (not a run) that they remove the Mw 7.7 class. The unfiltered 20 km set was left out because its longest rupture is 726 km (the longest continental strike-slip rupture on record: 475 km).
8. **No SHERIFS background (R = 1).** Seen: it lifts the system's N(≥ 6) by 1.6–1.7. Chosen by Pablo on the session's recommendation.
9. **The 22 other faults inside the runs.** Seen: the region falls from 2.40 to 1.79 of the fit. Chosen; no tornado row for the alternative.
10. **Three laws.** The first recommendation was Leonard and Hanks–Bakun, the second being the only law with P(Mw 7.7) above 0.1; it became three laws at 1/3.
11. **Single faults out of the tree.** Seen: 7.1 times the regional fit, count test p 10⁻⁵.
12. **Both methods at 0.5 / 0.5.** The session had recommended SHERIFS alone, after seeing the inversion sit on the fit; Pablo chose both.
13. **The inversion was corrected several times on what its figures showed:** the target (the fit times SHERIFS's share, then the fit minus the other faults, then the fit); magnitude rows for every source, after a pile at Mw 6.7 was traced to two paths north of 38° S (those two traces are still fitted against the southern target and booked to the arc north); single-subsection ruptures in (the branch went from 0.76–0.80 to 1.02 of the fit) and out again (they were Mw 5.8–5.95 relabelled as 6.0); the top (a spike at Mw 7.9–8.0; now 7.7 by Pablo's decision); the annealing (99.3 % of the ruptures sat at the floor); the implied coupling (the fast traces released 14–29 % of their budget, the slow ones 67–71 %). Of two fallbacks of the exact solver the one that returned N(≥ 6) 0.032 "like the other branches" was kept, not the one that gave 0.092; the exact solver now serves the tests only.
14. **The weights of the inversion** were kept after a toy case showed equal weights give 1.18–1.56 of the target; they are UCERF3's.
15. **"The ψ set is not excluded by the catalogue"** rests on a 16–84 % interval of 3.8 weighted events; the level was the session's. By the same table ψ 1.0 is above the bound of one of the three laws (Leonard: 0.89). The set stayed 0.6–1.0 although the catalogue would ask for 0.43–0.64 under SHERIFS.
16. **The single-fault rows at a coupling** (0.12, 0.47, 0.25) are fitted by design and labelled so.
17. **The CSN row's slip rates** were made to reproduce the CSN's published rates (above).
18. **The crustal tornado rows of the model's table** (`haz-12`) come from older runs, on the rule "rerun only if a unit moves outside its bootstrap spread" (Patagonia moved +18 %, inside a spread a factor of three wide). The final run rebuilds every row.
19. **Tolerances set where the comparison passed:** 1 % in the test against psha_chile8 run 14; 10⁻⁴ in the OpenQuake read-back, after six sources read back at 6.2 × 10⁻⁵.
20. **The crustal step "7.5 from 1905"** (STATS) was written after the arc fit expected 0.6 old events against 1.8 observed.
21. **CL-056d** (above): chosen by a rule, with the argument against it stated.
22. **The inversion without the implied coupling** was kept as built after its result (flat in ψ) was seen (Pablo, 11 Dec).

## 3. Rules
Origin of every rule: *published* (key, page, read or not), *ours, approved* (Pablo's words and date; "no quote" where DECISIONS names him without words), *ours, not approved*. Counts: 13 published, 57 ours and approved (11 of them on 13 Dec), 3 ours and not approved (rows 32, 61, 66: not in the lists Pablo answered on 13 Dec).

| # | id | rule | origin | implemented in | effect |
|---|---|---|---|---|---|
| 1 | D-CR-01 | Four classes by polygon, one fit each | ours, approved (Pablo's polygons, 16 Nov; no quote) | `crustal.yaml` `classes`; `common.fit` | the fits table |
| 2 | D-CR-13 | Regions: Liquiñe–Ofqui = arc south of 38° S; forearc faults against the inland forearc | ours, approved ("remember we gotta fit only LOFS seismicity (south of ~38S) ... forearc inland", 26 Nov; "Yes, as built", 27 Nov) | `regions`; `common.unit_fit` | regional fit 0.057 / yr at Mw ≥ 6 |
| 3 | – | Arc north and offshore forearc = class row minus region row | ours, approved ("sí", 13 Dec) | `common.unit_fit` (`REST`) | – |
| 4 | D-CR-13 | The class b in every region | ours, approved ("its b val can be of the entire forearc", 26 Nov; "Yes, as built") | `common.unit_fit` | item 4 of section 2 |
| 5 | D-STA-11 | Lists on 0.1 bins, ending at Mmax, the last bin carrying the tail | ours, approved (11 Dec, "The rest yes.") | `fits.taper_end: 0`; `common.mfd` | rates unchanged; moment −2.3 % |
| 6 | D-CR-06 | Arc Mmax 7.7, no pad | ours, approved (Pablo, 24 Nov; no quote) | `fits.mmax_fixed` | corner 7.52 against 7.70 |
| 7 | D-STA-05 | Tables from 1976, Mw 7.5 from 1905 | ours, approved (Pablo, 27 Nov; no quote) | `stats.yaml`; `common.tables` | 1949 and 1960 count |
| 8 | D-CR-02 | Rates from the full catalogue | ours, approved ("Fix at full", 1 Dec) | `model.yaml` `reference.rates` | declustered −4.5 to 0 % (`haz-02`) |
| 9 | D-CR-03 | Pattern from the declustered events as rates over the margin table | ours, approved (D-IS-03, Pablo 27 Nov; no quote) | `background.events`, `sel` | – |
| 10 | D-CR-03 | Power kernel, exponent 1.5, bandwidth to the n-th neighbour | published (helmstetter_2007 p. 3, eq. 1, read) | `smooth.field`, `radii` | – |
| 11 | D-CR-03 | Bandwidth ≥ 5 km, normalised within the cut, events weighted by rate | ours, approved ("sí", 13 Dec) | `background.kernel` | not measured |
| 12 | D-CR-03 | Kernel reach 500 km | ours, approved (11 Dec: "a modelling choice") | `kernel.dmax_km` | not measured |
| 13 | D-CR-03 | n = 5 in every class | ours, approved ("Decisión práctica", 11 Dec) | `calibration.n_min`, `n_fixed` | not measured |
| 14 | D-STA-13 | Nearest-neighbour pattern fixed; window patterns rows | ours, approved (Pablo, 1 Dec) | `model.yaml` `reference.pattern` | rows |
| 15 | D-CR-04 | A region's rate spread by its class pattern; classes summed per cell | ours, approved ("Yes, as built", 27 Nov) | `build.bgfile` | – |
| 16 | D-CR-04 | Point sources 0–30 km, hypocentre 10 km, `WC1994`, aspect 1 | ours, approved (13 Dec; a tornado row with a hypocentre-depth distribution is a post-freeze item) | `background.point` | not measured |
| 17 | D-CR-05 | Mechanisms typed by P, T, B plunges | published (frohlich_1992 p. 195; read by CAT, not here) | `stats-13/npd.csv` | – |
| 18 | D-CR-05 | Two largest types, one plane each; under 15 mechanisms the fault system's plane; arc split at 19.1° S | ours, approved ("sí", 13 Dec) | `common.planes`, `plane_key` | not measured |
| 19 | D-CR-07 | Database A the model; the CSN faults a row | ours, approved ("fault database we use only ours", 30 Nov; "database B can be named (csn), we dont use m-corrected", 9 Dec) | `faults.model`, `rows` | row `db_B` |
| 20 | D-CR-07 | The CSN row's slip rates computed back from its published rates | ours, approved ("for now we use the restored slip rate", 9 Dec) | `faults_B_2026-11-22.gpkg` `sr` | item 17 |
| 21 | D-CR-08 | One slip rate per fault; dips from the text; class rates on the Liquiñe–Ofqui | ours, approved (Pablo, 17–22 Nov in DATA; no quote here) | `faults.load` | the budget is 3–4 × the fit's moment |
| 22 | D-MF-02 | Fagnano 5.9 mm/yr (4.4–6.8) | published (mendoza_2015 Table 3; not read, no PDF) | `faults_A` `sr` | – |
| 23 | D-MF-01 | CL-056d out; CL-056c carries the rate | ours, approved (orchestrator's choice as Pablo asked, 11 Dec; rule of 15 Nov) | database A | moment −8.9 % |
| 24 | D-CR-08 | Moment rate ψ μ L W s | published (youngs_1985 p. 953, eq. 15, read) | `faults.branch` | – |
| 25 | – | μ 30 GPa | ours, approved (11 Dec: "Rigidity 30 GPa (convention)") | `faults.mu` | – |
| 26 | D-CR-12 | ψ 0.6 / 0.8 / 1.0, equal weights | ours, approved ("keep as branch set", 27 Nov) | `faults.psi`; `tree.psi` | SHERIFS 1.87 of the fit at ψ 0.8, 0.94–2.29 over the nine branches |
| 27 | D-CR-12 | Thickness by class: arc 15 km, forearc 30 km under the Slab2 top, backarc 20 km, Fagnano 15 km; single and linked alike; 20 km a row of the Liquiñe–Ofqui | ours, approved ("Sí, a las 4"; "yo le pondría 30 kilómetros nomás, parejo a todas las del antearco", 13 Dec) | `faults.thickness`, `faults.slab`; `faults.thickness()` | forearc N(≥ 6) +16 %, arc single faults −9 % (`cr-24` → `cr-25`) |
| 28 | D-CR-09 | Fault Mmin 6.0; faults outside the area dropped; a fault's class from the cell nearest its midpoint | ours, approved ("sí", 13 Dec) | `faults.mmin`; `faults.sources` | – |
| 29 | D-CR-10 | Mmax by Leonard (2014) on the area | published (leonard_2014 pp. 2957–2958, Table 3, read) | `faults.leonard` | – |
| 30 | D-CR-11 | Anderson–Luco relations 1 to 3 | published (anderson_1983 pp. 473–474, eq. 5, read) | `faults.mfd` | – |
| 31 | D-CR-11 | Youngs–Coppersmith shape (Anderson–Luco 2 where Mmax < 6.6: ours) | published (youngs_1985 pp. 952–953, read) | `faults.mfd`; `shape_pars` | 24 of 132 faults fall back |
| 32 | D-CR-11 | Tapered shape, corner at Mmax, to 0.5 above | ours, not approved | `shape_pars.taper_pad` | – |
| 33 | D-CR-11 | UCERF2 Type-B shape with the GR from 6.0 and the class b | ours, approved ("Keep, as UCERF2"; "6.0, regional b", 28 Nov; form ucerf2_2007 p. 41, read) | `shape_pars.u2_*` | – |
| 34 | D-LT-04 | Six shapes at 1/6 | ours, approved ("Equal weights, exactly", 9 Dec) | `faults.shapes` | shapes span a factor 5 at Mw ≥ 6 |
| 35 | D-CR-19 | Single-fault rows at a coupling | ours, approved (Pablo asked for the rows, 1 Dec; no quote here) | `build.seg_files(scale)` | rows |
| 36 | D-MF-01 | Fagnano as one joined source, gaps bridged | ours, approved (11 Dec: the gap "stated") | `faults.sources`, `trace` | Mmax 7.8 at 15 km |
| 37 | D-CR-17 | All 48 traces link; the 22 others inside, unlinked | ours, approved ("Keep 48, all link", 27 Nov; "I want those faults inside SHERIFS", 29 Nov) | `systems.lofs`; `multifault.members` | item 9 |
| 38 | D-MF-01 | Fagnano: every run of neighbouring sections a scenario, gaps crossed, no filter | ours, approved ("Fagnano gets multi-ruptures", 27 Nov; the gap stated, 11 Dec) | `systems.fagnano`; `multifault.scenarios` | 15 scenarios |
| 39 | D-CR-17 | Path rules 60° / 60° / 560° / 180°, two subsections | published (milner_2013 p. 2, Table T1, read) | `multifault.paths`; `rupset.py` | – |
| 40 | D-CR-17 | 5 km subsections, single-subsection azimuths, no connector exception | ours, approved ("sí, está bien", 13 Dec) | `rupset.py` | not measured |
| 41 | D-CR-17 | Jump 15 km; 10 and 20 km rows | ours, approved ("ok keep it", 27 Nov) | `multifault.jump` | rows |
| 42 | D-CR-17 | The Coulomb filter | ours, approved ("we should have at least the coulomb filter on right?", 24 Nov; "ok keep it") | `multifault.pair_coulomb`, `scenarios` | unfiltered 2.14 against 1.87 of the fit |
| 43 | D-CR-17 | Three laws at 1/3 | ours, approved ("Yes, three laws.", 29 Nov) | `multifault.scaling`; `u3.area_mag` | by law, inside 0.94–2.29 of the fit |
| 44 | D-CR-17 | No class Mmax cap on SHERIFS's ruptures | ours, approved ("OK with DECISION 6 recommendations.", 29 Nov) | – | tops 7.7–8.0 |
| 45 | D-CR-17 | SHERIFS as published, unchanged | published (chartier_2019 pp. 1680–1682, read) | `multifault.write_run`, `run`; `SHERIFS_setup.md` | – |
| 46 | D-CR-17 | Target one truncated GR, all on the faults (R = 1) | ours, approved ("What you recommend with R=1.", 28 Nov) | `sherifs.bg_shares` | item 8 |
| 47 | D-CR-17 | A branch is the mean of five runs | ours, approved ("Average 5 runs", 27 Nov) | `sherifs.runs` | spread 1–2 % (12 % on the 10 km row) |
| 48 | – | SHERIFS inputs: `dsr` 0.005, `fit_quality` 10, the Example file's other settings | ours, approved ("sí, está bien", 13 Dec) | `multifault.sherifs` | not measured |
| 49 | – | SHERIFS's own laws and moment constant left as published | ours, approved (11 Dec: "documented"; "left as published") | – | 12 % in moment; one bin under one law |
| 50 | D-CR-17 | Fagnano by SHERIFS on the inversion branches | ours, approved ("sí", 13 Dec) | `build.mf_branch` | – |
| 51 | D-CR-18 | Slip rows, MFD rows, water level; weights 1 / 100 / 10 / 0.01 | published (page_2014 pp. 1182–1184, Table 1, read) | `multifault.u3`; `u3.system` | – |
| 52 | D-CR-18 | Sources: whole traces, floating runs of two or more subsections, every path | ours, approved ("Ok, go", 30 Nov) | `u3.sources` | – |
| 53 | – | A path at least one bin above its largest single-trace part | ours, approved (11 Dec: "documented") | `u3.sources` | under 0.4 % of paths |
| 54 | D-CR-18 | Target the full regional fit from 6.1; nothing off the faults | ours, approved ("Ok, go", 30 Nov) | `u3.branch`, `target` | a stated limitation |
| 55 | D-CR-18 | The top at the class Mmax, 7.7 | ours, approved ("ponlo a 7.7 y está bien", 11 Dec) | `u3.branch` (`mtop`) | top 7.7; P(Mw ≥ 7.7) equals the fit's |
| 56 | D-CR-18 | Slow slip rows divided by 0.1 mm/yr | published (page_2014 p. 1182, eq. 1, read; "Sí lo puedes cambiar", 11 Dec) | `u3.sr_min` | none |
| 57 | D-CR-18 | Every budget scaled by the implied coupling | published (field_2014 p. 1149, read; an option UCERF3 weights zero; "Ok, go", 30 Nov) | `u3.branch` | the branch equals the fit |
| 58 | D-CR-18 | Simulated annealing, mean of 10 runs | ours, approved ("Ok, go", 30 Nov; form page_2014 pp. 1187–1189, read) | `u3.anneal` | same bin sums as the exact solve |
| 59 | – | Step size, last state, 10⁸ steps | ours, approved ("sí, está bien", 13 Dec) | `u3._sa`; `u3.anneal` | not measured |
| 60 | D-CR-18 | Linked ruptures written on their own subsections | ours, approved ("Ok, go", 30 Nov) | `build.mf_file` | – |
| 61 | – | Faults outside the linked systems at the mean of six shapes, at the thickness of their class | ours, not approved | `build.mf_file` | – |
| 62 | D-CR-18 | The seismicity model keeps the 6.0 bin on the inversion branches | ours, approved ("Ok, go", 30 Nov) | `join.model_bg(m)` | 22 % of N(≥ 6) of the region |
| 63 | D-CR-11, 12, 17 | Tree: the two methods at 0.5 / 0.5, the multi-fault system alone, ψ under SHERIFS only | ours, approved ("Both methods for the tree for now"; "Yes, multi-fault.", 29 Nov; Pablo, 1 Dec) | `model.yaml` `tree` | 12 paths |
| 64 | D-CR-18 | The inversion without the implied coupling: three rows | ours, approved (11 Dec: "as a tornado row only"; kept as built) | `tornado.u3_free`; `u3.branch(implied=False)` | flat in ψ |
| 65 | D-CR-13 | The seismicity model ends at Mw 6 where faults are mapped | ours, approved ("seismicity until 6, and then only faults"; "EVERY REGION.", 27 Nov) | `join.cut`, `cut_regions` | item 5; row `no_faults` |
| 66 | D-CR-13 | The fit-minus-faults join as the check | ours, not approved | `join.background` | acts only offshore |
| 67 | D-CR-16 | The 1949 doublet stays in the Patagonia fit | ours, approved ("sí", 13 Dec) | – | Patagonia faults 4.9 × the fit at Mw ≥ 6 |
| 68 | D-MF-04 | 1879 is an event of the Fagnano system | ours, approved (11 Dec; bravo_2026 p. 121, ammirati_2020 p. 1, read) | no code | none until the override |
| 69 | D-MF-01 | Patagonia events off the system have no source | ours, approved ("Limitation honestly.", 27 Nov) | – | – |
| 70 | D-LT-09 | Catalogue rows: the reference path rebuilt on each base | ours, approved ("Nonlinloc as tornado."; "tiene que ir en el tornado", 11 Dec) | `catalogues`; `build.cat_row` | under 2 % on the fit |
| 71 | D-CR-19 | The coupling analysis, not in the tree | ours, approved (briefs of 1 Dec; "keep rounding up the models") | `build.coupling` | section 1 |
| 72 | – | Check windows, the 0.05 of the count test, tolerances | ours, approved ("sí, está bien", 13 Dec) | `checks`; `tests/test_crustal.py` | checks only |
| 73 | – | A rupture's rate written as Poisson probabilities | published (the OpenQuake file form) | `nrml.multi_fault` | – |

## 4. Tried and not used
One line each; the entries are in `docs/methods/TRIED_AND_DROPPED.md`.
- 72 The psha_chile8 re-coding of SHERIFS. 73 The NSHM23-form inversion. 74 Thickness 20 km (a row). 75 Faults joined to the fit, and a seismicity-only branch. 76 Own b for the regions. 77 Region-wise ψ, or measured slip rates with a low ψ. 78 Other jumps and rupture sets (rows). 79 Only the main traces link. 80 Whole-fault scenarios in the inversion, and smoothness rows. 81 The hybrid single-fault shape. 82 The SHERIFS share table. 83 A class Mmax cap on linked ruptures (see flag 2). 84 The 22 other faults as single sources. 85 Single faults in the tree. 86 SHERIFS alone in the tree. 87 Single-subsection ruptures. 88 The exact solve. 89 No moment fix in the inversion. 90 Window patterns (rows). 91 Missing events as the cause of the excess. 92 Partitioning the arc rate. 93, 94 BEM rates.
- New in METHODS_03: 94a The inversion's target as a share of the fit, and as the fit minus the other faults. 94b The declustered fit as the inversion's target. 94c The CSN faults on the CSN's moment budget. 94d The inversion top at UCERF3's 7.85. 94e Class lists to 0.2 above Mmax. 94f CL-056d as a second Fagnano strand.

## 5. Review with Pablo
(to be filled in the second step)
