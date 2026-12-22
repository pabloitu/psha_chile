# FAULTS_RESEARCH: what the fault models tell us about Chile's crust, and how to put faults in the hazard rigorously

Session file. Brief, then the report below it.

## Brief FAULTS_01 (orchestrator, 14 Dec)

A **new** Claude Code session on pansito. Unattended overnight and as long as it takes: this is a research project of many hours, not a check. Never stop to ask; take the simplest reading, write it down, go on. Stop only for a real blocker, written at the top of the report.

### Why
Pablo, 14 Dec: "a full research on the fault topic to understand the SHERIFS model, to understand the inversion model, and what can we learn about the fault system, seismicity, and long-term deformation that they exhibit … I need to look at papers, I need to do calculations, I need to have some pathway to look at tomorrow."

**Pablo's prior, stated so that it is tested, not served:** he wants multi-fault ruptures to exist, and he is uneasy that they lower the hazard so much; he wonders whether a position "closer to the faults" is right. Treat this as one hypothesis among several. Test it with the same rigour as its opposite (the catalogue-calibrated coupling of AUDIT_01, finding 1, which lowers the hazard further). If the evidence goes against his prior, say so plainly at the top. A recommendation chosen because it gives a higher or lower hazard is worthless to him.

### Read first
`CLAUDE.md`; `orchestration/AUDIT_FINAL.md` (the report, above all findings 1, 9, 10, Part 4, and `runs/audit/audit-01/part4/`); `docs/methods/CRUSTAL.md` and the SHERIFS and inversion set-up notes; DECISIONS items on the crust (buffers, the Liquiñe–Ofqui region cut whole, Mesamávida, Magallanes–Fagnano, the seed); `orchestration/FINAL.md` (14 Dec, 01:40: the single-fault preview); the `haz-22` crustal tornado (`runs/hazard/haz-22/tables/tornado.csv`, family `crustal`).

### What you may do
Read all code, configs, notes and results. Search and read the web (papers online, open-access full texts, supplements). Write and run your own code in `runs/faults/faults-01/`: SHERIFS runs, inversion runs (from copies of the inputs), statistics, OpenQuake jobs, importing from `src/psha9` but never changing it. Jobs locally on pansito, one at a time, at most half its cores; the estimated time in `logs/faults.log` before each job. You may use reader sessions for the literature, each with one written brief in your folder (read only; write only in your folder; no git; papers cited at the page or marked "not read").

**Do not:** change `config/`, `data/`, `src/`, `tests/`, any other `runs/` folder; touch the running chain (`logs/final3/`, the grid and disaggregation runs) or rs1, rs28, rs80; run git; download or save files (cite web-read papers by link, marked "read on the web"). Permissions: in the first ten minutes, run one example of every kind of command you will need (Python, SHERIFS, the inversion, OpenQuake, a web search and a page fetch), so any prompt comes while Pablo is still there; afterwards use only commands that do not ask, and skip and record a step that would.

### Part A. Literature (papers read, page cited)
1. **SHERIFS:** Chartier et al. 2017, 2019, 2021 and its applications (e.g. Eastern Mediterranean, Marmara, the Corinth rift, the European model): how it builds rupture scenarios, what the "non-modelled" or unspent slip means, the authors' own thresholds and interpretations, how users calibrated it against catalogues.
2. **The UCERF3 grand inversion:** Field et al. 2014, Page et al. 2014, the NZ NSHM 2022 inversion, and later work: targets, regularisation, what the inversion cannot represent, how slip-rate misfit and moment deficits were treated, the "implied coupling" option and why UCERF3 gave it zero weight.
3. **Observed multi-fault ruptures:** Kaikōura 2016, Ridgecrest 2019, Kahramanmaraş 2023, Denali 2002, Landers 1992, and others: jump distances, how often, and what they say about rupture-set rules (jump distance, Coulomb filter, thickness).
4. **Seismic against geological moment:** coupling of crustal faults (Bird and Kagan 2004; others), off-fault and distributed deformation (e.g. Milliner et al., Dolan and Haravitch), geodetic against geological against seismic rates, supercycles and quiet phases.
5. **Chile:** the Liquiñe–Ofqui fault system (Cembrano and co-authors, Lavenu and Cembrano, Rosenau, Wang et al. GPS, Stanton-Yonge et al., the 2007 Aysén sequence, the Scientific Reports 2021 papers on its Holocene and Quaternary slip), the Magallanes–Fagnano (Smalley, Lodolo, Mendoza 2015 and 2021), the forearc and backarc faults; slip rates, their methods and uncertainty; the Cembrano et al. 2026 kinematic argument against 25 mm/yr.
6. **How national and regional models put faults in:** USGS 2023, NZ NSHM 2022, ESHM20, Italy, Japan, the Andes (GEM South America, the CSN): single against multi-fault, weights, background near faults, how they reconcile slip rates with catalogues.

### Part B. Calculations on our model
1. **What the fault system exhibits:** per region and per fault, geological moment rate, moment rate released by each model (single, SHERIFS at ψ 0.6 / 0.8 / 1.0 and calibrated, the inversion), unspent slip, and what the regional catalogue supports, with uncertainties. Where the unspent slip sits (short traces, regional faults outside the system, near which towns).
2. **Testing the fault models against the record:** a likelihood of the catalogue under each fault model (counts and magnitude-frequency shape, by region, with the catalogue's completeness), the way AUDIT_01 began it for the Liquiñe–Ofqui (`part4/lofs_likelihood.csv`). Can the record tell the models apart; how strongly; where it cannot.
3. **Positions between "the record" and "the faults"** (Pablo's "closer to the faults"): build and measure, at least,
   - multi-fault at the coupling calibrated on the region's rate (AUDIT_01 finding 1);
   - multi-fault at the geological rates with the unspent moment put back as background seismicity near the faults (in the fault buffers), not dropped;
   - multi-fault with rupture-set rules from the observed ruptures of Part A3;
   - a weighting of the fault models by their likelihood against the record (B2);
   - the Magallanes–Fagnano with a characteristic shape;
   - any other position the literature of Part A supports.
   For each: the moment it releases, its fit to the record, and the crustal and total PGA at 475 and 2475 yr at Pucón, Hornopirén, Puerto Aysén, Punta Arenas, Puerto Williams, Talca and Santiago (local OpenQuake jobs, few sites).
4. **Rigour of the two methods:** the seeds (25 for SHERIFS), the inversion's best against last state, ruptures shorter than the seismogenic thickness (Page et al.), the WC1994 branches that cannot meet their target (AUDIT_01 finding 9).

### Part C. What it means
What the models and the record together say about the crust of south-central Chile: how much of the geological slip is seismic, where the long-term deformation goes, whether the record is a quiet phase, what remains unknown and what data would settle it.

### Report: a pathway for tomorrow
Below, as `## Report FAULTS_01`. At the top, two pages in plain words:
1. the answer to Pablo's question: can multi-fault ruptures exist in the model without lowering the hazard below what the evidence supports, and which position the evidence favours, with its strongest counter-argument;
2. a table of the positions of B3: moment, fit to the record (likelihood), PGA at the seven sites, published support, and what it would take to put it in the model (one crustal rebuild, a tree change, a tornado row);
3. a recommended path with a confidence level, and the two alternatives Pablo could defend instead;
4. what it gives paper B: the claims it supports, with their evidence.
Then the usual sections (Done, Outputs, Figures to look at, Defaults taken, Questions for Pablo, Left to do), and the full material in `runs/faults/faults-01/` (`literature/` with one file per topic, `calc/`, `jobs/`, `figs/`). No acronym without its meaning. Write the report as you go, part by part, so a stop leaves what is done readable.

## Report FAULTS_01

Session of 14 Dec, 02:22 to about 04:45, pansito, unattended. No blocker. Everything is in
`runs/faults/faults-01/`: `PART_A.md` (literature), `PART_B.md` (calculations), `PART_C.md` (what it means), and the
folders `literature/`, `calc/`, `jobs/`, `figs/`. Nothing was changed in `config/`, `data/`, `src/`, `tests/` or
another `runs/` folder; no git command that changes anything (one read-only `git diff`, under Defaults); nothing on
the servers; one line per job in `logs/faults.log`.

Words: PGA, peak ground acceleration; 475 and 2475 yr, the return periods of 10 % and 2 % in 50 years; Mw, moment
magnitude; N(>= 6), yearly number of earthquakes of Mw 6 or more; psi, the share of a fault's slip rate declared
seismic (0.6 / 0.8 / 1.0 in the tree); coupling c, the share of the geological moment that ends in earthquakes of
Mw 6 or more; SHERIFS, the fault-system code of Chartier et al.; "the inversion", our form of the grand inversion of
UCERF3 (third Uniform California Earthquake Rupture Forecast); NSHM23, the 2023 United States National Seismic Hazard
Model; "the record", the weighted events of a region inside the completeness table of the margin (Mw 6.0 from 1964,
7.0 from 1905, 7.5 from 1830); log-likelihood differences are natural logarithms (−1 is a factor 0.37, −5 a factor
0.007).

### 1. The answer

**Multi-fault ruptures can stay in the model, and they are not what makes its hazard low. The positions the record
likes best give the hazard of the tree of `haz-22` or less (+6 to −18 % at 475 yr; the two that also honour the
slip rates +6 to −9 %). A hazard about 20 % higher is not
excluded, but it needs one specific thing to be true (the surplus moment released in Mw 7.0–7.2 ruptures, four
expected since 1905 where one or two happened). The case for a lower hazard rests on evidence that points that way
without deciding it (the fjord record, a thinner seismogenic layer, the quiet north). Pablo's prior holds in one sense and fails in another: the faults do seem to release most of their
geological moment in earthquakes (so "closer to the faults" is right for the moment), but they release it in rare
large ruptures, and those barely move the hazard at a site.**

The five results behind it (tables and pages in `PART_B.md` and `PART_A.md`):

1. **The record needs multi-fault ruptures and rejects the alternatives that raise the hazard.** Single faults at
   psi 0.8 expect 24 events of Mw 6.0–6.9 since 1964 where 3.65 are recorded, and cannot make the Mw 7.7 of 1960:
   log-likelihood −16 against the reference path, −4 even at their own best coupling. SHERIFS with its unspent moment
   put back as background near the traces expects 17: −7. The twelve branches of the tree lie within 1.3 of each
   other; the record cannot rank them, and weighting the tree by it changes the hazard by 1 %.
2. **Counted in moment, the record is not short.** One Mw 7.7 in 197 years is 2.0e18 N m/yr; the geological rate of
   the region is 2.47e18 (0.78–4.2e18 over the slip-rate classes of the database). The "coupling of 0.26" is the
   moment of a Gutenberg–Richter line with b 1.09 fitted to Mw 5–6 events, which expects 0.12 events of Mw 7.5 or
   more in the window where one happened. The shortfall is in the number of Mw 6–7 events only. UCERF3 met the same
   thing (implied couplings of 0.37–0.75 on its Gutenberg–Richter branches) and dropped those branches rather than
   believe the couplings (field_2014 p. 1151; the passage rechecked by me in the PDF); no national model read weights a seismic share below
   0.5.
3. **A position exists that honours the slip rates and the record, and its hazard is the tree's.** The inversion
   without the implied coupling, with the catalogue holding the rates only up to Mw 7.2 and the rest free, spends 84 %
   of the budget (coupling 0.68 against 0.26), puts the surplus in Mw 7.3–7.5 ruptures about 140 km long, is among the
   best fits to the record (+0.9 against the reference path), and gives a total PGA at 475 yr of
   0.392 / 0.481 / 0.353 g at Pucón / Hornopirén / Puerto Aysén: +6 / 0 / −5 % against the tree (+6 / +3 / −2 % at
   2475 yr). Two and a half times the moment, the same hazard. **Where the surplus goes decides:** with the catalogue
   holding only to Mw 6.9 the same inversion spends 99 % of the budget in Mw 7.0–7.2 ruptures of about 85 km (one
   every 30 years on the system) and the total rises by 19 / 25 / 19 % (15–24 % at 2475 yr); the record expects 4.0
   events of Mw 7.0–7.4 since 1905 under it and holds one (probability 0.09), a log-likelihood of −1.5 against the
   reference path and −2.4 against the form held to 7.2. Held to 7.4 (coupling 0.59, +1.1): +5 / −6 / −9 %.
4. **Why: near a fault the hazard is made by Mw 6–7 ruptures next to the site** (78–99 % of the rate of exceeding
   the 475-yr and the 2475-yr PGA under the model's three fault models; a proxy with one ground-motion model). A
   position raises the hazard only if it adds events in that band, and that is the band the record counts. At equal
   moment, linking lowers the crustal PGA by 6–18 % (audit); the published values are 5–15 % (NSHM23 outside
   California, field_2024 p. 564) and a similar drop on the Levant main strand. The rest of the 30–45 % between
   single and multi-fault is moment the two methods do not spend: SHERIFS leaves 41 % of the slip (33 % of the
   moment) unspent, which is a product of its target and not of the increment, the seeds or the section length (38 %
   with 15 km sections), and is above every threshold its authors set (30–40 %; score zero in their Marmara scheme);
   the inversion is scaled to the catalogue.
5. **The one independent long record points down, not up.** The sediments of the Aysén fjord hold a local
   Liquiñe–Ofqui event about every 2 100 years (Wils et al. 2018, abstract and Table 3, rechecked by me); the models
   put a rupture of Mw 6 or more within 10 km of the 2007 area every 44 yr (single faults), 98 yr (SHERIFS), 289 yr
   (inversion), 496 yr (the position of point 3, the closest). The sediments may miss events, so this is a direction,
   not a test.

**The position the evidence favours:** multi-fault, with the Mw 6–7 rates at the level of the record and the
geological moment spent above Mw 7.2. The tree of `haz-22` is not that position in its mechanics (its two discounts,
SHERIFS's unspent slip and the implied coupling, have no physical standing), but it lands on the same Mw 6–7 rates
and therefore on the same hazard.

**Strongest counter-argument (for a higher hazard):** the record of Mw 6–7 events may be a quiet phase in the north.
Every Mw >= 6 event of the record lies south of 44.8° S; north of 44.5° S (Pucón, Hornopirén) SHERIFS expects 4.9
events since 1964 and none is recorded (probability 0.007), while in the south four are recorded where it expects
1.9. The quiet stretch is the one above the 1960 megathrust rupture, which was about half strike-slip (Kanamori et
al. 2019). If that is a stress shadow, the post-1964 north cannot calibrate anything and the south's count (a
coupling near 1 under SHERIFS) would be the better guide: a hazard 11–17 % higher (the psi 1.0 row). Against it: the
shadow is untested in the literature and the two nearest calculations disagree in sign; a shadow lasting 66 years
fits a slow fault, not the fast rates; the Californian corrections for 1906 were factors of 1.2–2.5, not 4; and an
elastic model (Stanton-Yonge et al. 2016 pp. 2001, 2005) gives the northern master fault 0.5 mm/yr against 3.5 in
the south, which makes the north quiet for good. **Strongest counter-argument for a lower hazard:** the fjord record
(point 5), a seismogenic layer of 8–12 km in five local studies against our 15 km, and the two-zone reading of the
same along-strike pattern (−13 / −17 % at Pucón / Hornopirén, +9 % at Puerto Aysén).

### 2. The positions
Total PGA with the interface and in-slab trees of `haz-22` at their means. "Against the tree": the crustal tree of
`haz-22`. Likelihood of the Liquiñe–Ofqui record against the reference path (SHERIFS psi 0.8): negative is worse.
`calc/b3_hazard.csv`, `calc/b3_fit.csv`; figure `figs/positions_hazard.png`.

| position | moment above Mw 6 over geological | N(>= 6) per yr | expected / observed Mw 6.0-6.9 since 1964 (3.65) | expected Mw >= 7 since 1905 (obs. 1.76) | log-likelihood of the record against the reference path | total PGA 475 yr, g: Pucón / Hornopirén / Puerto Aysén | against the tree, % | total PGA 2475 yr, g | against the tree, % |
|---|---|---|---|---|---|---|---|---|---|
| the crustal tree of haz-22 (SHERIFS 0.5, inversion 0.5) | mixture |  |  |  |  | 0.369 / 0.481 / 0.371 | +0 / +0 / +0 | 0.698 / 0.899 / 0.700 | +0 / +0 / +0 |
| SHERIFS psi 0.8 (the reference path) | 0.47 | 0.110 | 6.4 | 0.9 | +0.0 | 0.390 / 0.530 / 0.401 | +6 / +10 / +8 | 0.717 / 0.959 / 0.748 | +3 / +7 / +7 |
| single faults, psi 0.8 | 0.80 | 0.398 | 24.4 | 1.2 | -16.1 | 0.496 / 0.701 / 0.560 | +35 / +46 / +51 | 0.834 / 1.171 / 1.006 | +19 / +30 / +44 |
| tree 0.5 + single faults psi 0.8 0.5 (the 14 Dec preparation) | mixture |  |  |  |  | 0.444 / 0.610 / 0.475 | +20 / +27 / +28 | 0.778 / 1.064 / 0.882 | +11 / +18 / +26 |
| tree 0.9 + single faults psi 0.8 0.1 (the weight US 2023 gives its unlinked branch) | mixture |  |  |  |  | 0.386 / 0.511 / 0.393 | +5 / +6 / +6 | 0.717 / 0.940 / 0.744 | +3 / +5 / +6 |
| SHERIFS psi 0.44 (c 0.26, fitted to the regional N>=6) | 0.26 | 0.060 | 3.5 | 0.5 | +0.1 | 0.351 / 0.453 / 0.352 | -5 / -6 / -5 | 0.672 / 0.852 / 0.654 | -4 / -5 / -7 |
| SHERIFS psi 0.20 (c 0.12, lower end of the fit) | – |  |  |  |  | 0.317 / 0.402 / 0.312 | -14 / -16 / -16 | 0.633 / 0.768 / 0.563 | -9 / -15 / -20 |
| inversion (implied coupling, c 0.26) | 0.26 | 0.059 | 3.4 | 0.5 | +0.1 | 0.370 / 0.460 / 0.361 | +0 / -4 / -3 | 0.705 / 0.878 / 0.689 | +1 / -2 / -2 |
| single faults at c 0.12 (fitted to the regional N>=6) | 0.12 | 0.059 | 3.6 | 0.2 | -4.6 | 0.336 / 0.418 / 0.330 | -9 / -13 / -11 | 0.656 / 0.802 / 0.610 | -6 / -11 / -13 |
| SHERIFS psi 0.8 + its unspent moment as background near the traces | 0.74 | 0.282 | 17.2 | 1.1 | -7.0 | 0.473 / 0.621 / 0.501 | +28 / +29 / +35 | 0.817 / 1.054 / 0.874 | +17 / +17 / +25 |
| SHERIFS psi 0.8, jump 5 km | 0.36 | 0.100 | 5.9 | 0.8 | -0.4 | 0.368 / 0.496 / 0.376 | -0 / +3 / +1 | 0.690 / 0.916 / 0.705 | -1 / +2 / +1 |
| SHERIFS psi 0.8, jump 5 km + its unspent moment as background | 0.75 | 0.356 | 21.9 | 1.0 | -11.4 | 0.481 / 0.612 / 0.488 | +30 / +27 / +31 | 0.824 / 1.042 / 0.853 | +18 / +16 / +22 |
| SHERIFS psi 0.8, jump 10 km | – |  |  |  |  | 0.356 / 0.491 / 0.390 | -4 / +2 / +5 | 0.675 / 0.908 / 0.735 | -3 / +1 / +5 |
| the tree, branches weighted by the likelihood of the record | mixture |  |  |  |  | 0.367 / 0.479 / 0.371 | -1 / -0 / -0 | 0.695 / 0.895 / 0.697 | -0 / -0 / -0 |
| SHERIFS psi 0.8, target b 0.8 | 0.42 | 0.058 | 3.2 | 0.9 | +0.5 | 0.344 / 0.466 / 0.365 | -7 / -3 / -2 | 0.663 / 0.877 / 0.683 | -5 / -2 / -2 |
| SHERIFS psi 0.8, characteristic target + the fit as background Mw 6.0-6.9 | 0.39 | 0.064 | 3.8 | 0.5 | +0.6 | 0.310 / 0.395 / 0.339 | -16 / -18 / -9 | 0.621 / 0.747 / 0.598 | -11 / -17 / -15 |
| inversion at psi 0.8, catalogue rows to Mw 6.9, free above | 0.80 | 0.088 | 3.5 | 4.1 | -1.5 | 0.439 / 0.602 / 0.442 | +19 / +25 / +19 | 0.802 / 1.076 / 0.868 | +15 / +20 / +24 |
| inversion at psi 0.8, catalogue rows to Mw 7.2, free above | 0.68 | 0.068 | 3.5 | 1.5 | +0.9 | 0.392 / 0.481 / 0.353 | +6 / +0 / -5 | 0.742 / 0.923 / 0.688 | +6 / +3 / -2 |
| inversion at psi 0.8, catalogue rows to Mw 7.4, free above | 0.59 | 0.063 | 3.5 | 0.9 | +1.1 | 0.386 / 0.452 / 0.338 | +5 / -6 / -9 | 0.736 / 0.875 / 0.650 | +5 / -3 / -7 |
| SHERIFS, psi 0.25 north of 44.5 S and 1.0 south | 0.29 | 0.063 | 3.7 | 0.5 | +0.3 | 0.322 / 0.399 / 0.406 | -13 / -17 / +9 | 0.637 / 0.759 / 0.760 | -9 / -16 / +9 |
| SHERIFS psi 0.6 | 0.35 | 0.081 | 4.7 | 0.7 | +0.3 | 0.368 / 0.485 / 0.370 | -0 / +1 / -0 | 0.693 / 0.899 / 0.692 | -1 / -0 / -1 |
| SHERIFS psi 1.0 | 0.59 | 0.137 | 8.0 | 1.2 | -0.6 | 0.408 / 0.561 / 0.431 | +11 / +17 / +16 | 0.737 / 1.001 / 0.803 | +5 / +11 / +15 |
| inversion without implied coupling, psi 0.8 | 0.28 | 0.061 | 3.5 | 0.5 | +0.2 | 0.369 / 0.410 / 0.320 | -0 / -15 / -14 | 0.709 / 0.798 / 0.590 | +1 / -11 / -16 |
| no faults (seismicity model alone) | 0.26 | 0.059 | 3.4 | 0.5 | +0.1 | 0.296 / 0.375 / 0.338 | -20 / -22 / -9 | 0.606 / 0.704 / 0.589 | -13 / -22 / -16 |

Talca and Santiago: 0.637 and 0.659 g at 475 yr, 1.275 and 1.267 g at 2475 yr under every position (without any
fault the total changes by less than 0.1 %).

Magallanes–Fagnano (Punta Arenas, Puerto Williams); likelihood of the Patagonia record:

| Magallanes–Fagnano as | expected Mw 6.0-6.9 since 1964 (obs. 1.63) | expected Mw >= 7.5 since 1830 (obs. 1.40) | log-likelihood of the Patagonia record | coupling the record prefers (68 %) | total PGA 475 yr, g: Punta Arenas / Puerto Williams | total PGA 2475 yr, g |
|---|---|---|---|---|---|---|
| SHERIFS, Gutenberg–Richter target (the model, psi 0.6 / 0.8 / 1.0) | 4.3 | 0.26 | -6.1 | 0.33 (0.05–0.73) | 0.059 / 0.098 | 0.124 / 0.181 |
| SHERIFS, Gutenberg–Richter target, psi 0.8 | 4.3 | 0.26 | -6.1 | 0.33 (0.05–0.73) | 0.061 / 0.104 | 0.125 / 0.189 |
| one joined source, mean of six shapes | 3.8 | 0.34 | -5.6 | 0.45 (0.12–0.93) | 0.062 / 0.095 | 0.128 / 0.178 |
| SHERIFS, Youngs–Coppersmith target | 1.3 | 0.40 | -4.3 | 1.69 (0.60–3.41) | 0.056 / 0.061 | 0.128 / 0.170 |
| one joined source, Youngs–Coppersmith shape | 1.4 | 0.52 | -4.1 | 1.73 (0.63–3.47) | 0.060 / 0.055 | 0.132 / 0.155 |
| one joined source, UCERF2 characteristic shape | 2.3 | 0.36 | -4.6 | 1.00 (0.35–1.97) | 0.059 / 0.074 | 0.131 / 0.166 |
| no fault |  |  | -6.4 |  | 0.040 / 0.006 | 0.109 / 0.028 |

Published support and what each would take:

| position | published support | to put it in the model |
|---|---|---|
| the tree of `haz-22` | both methods are published; but SHERIFS's unspent 41 % is above its authors' thresholds (chartier_2019 pp. 1683, 1686) and the implied coupling had zero weight in UCERF3 (field_2014 p. 1149) | nothing |
| single faults, alone or at 0.5 | older national models; NSHM23 keeps an unlinked branch at 0.1 and says it over-predicts (field_2024 pp. 527, 565) | the patch on file (`trials/single_faults_tree/`), one crustal rebuild; at 0.1 only a weight |
| psi fitted to the regional N(>= 6) (audit finding 1) | none as a tree value: no national model below 0.5; Italy weighted models by tests and states the bias (meletti_2021 pp. 15–16) | one crustal rebuild (psi 0.20 / 0.44 / 0.75) |
| unspent moment back as background | none: no model returns a large unspent share (UCERF3 4–10 %, New Zealand 10 %) | new code in the build; rejected by the record |
| rupture rules from observed ruptures (jump 5 km) | the widest step crossed by a strike-slip rupture is 5 km (biasi_wesnousky_2016 p. 1113); NSHM23 penalises longer jumps | a tornado row: one rupture set, five SHERIFS runs, one job; but it cannot make an Mw 7.7 (top 7.5) |
| weights by likelihood | Italy (above) | weights in `config/model.yaml`; changes 1 % |
| another target shape on the faults (b 0.8; characteristic with the seismicity model to Mw 6.9) | NSHM23 b-value branches 0–1 on faults; New Zealand b 0.82–1.09; Marmara's bimodal target | the target per branch in `multifault.write_run`, one crustal rebuild |
| inversion at the slip rates, catalogue rows to Mw 7.2 | UCERF3's option "relax the MFD constraint" (zero weight there: not needed on its characteristic branches); NSHM23 fits slip rates and frees the shape on faults (field_2024 pp. 539–540) | one parameter in `u3.branch` (top of the catalogue rows; `implied=False`), one crustal rebuild; first as a tornado row |
| two zones along strike | none; the split was chosen after seeing the events | not for the model; a statement in the paper |
| Fagnano with a characteristic shape | United States practice on fast transforms (b = 0 branch at 0.2 in 2023); recurrence 750–2 000 yr in the literature (Mendoza et al. 2022: 957 ± 165 yr) | a tornado row: SHERIFS with the Youngs–Coppersmith target, or the joined source with that shape (both run here) |

### 3. Recommended path
**Recommended (confidence: high that the positions 30–50 % above the tree are wrong; moderate that the tree's level
is right to about ±10 %, with a tail to +20 % that the record disfavours but does not exclude; low on the
along-strike question):**
1. **Keep the crustal tree as in `haz-22` for the final model** (multi-fault only; SHERIFS and the inversion at
   0.5 / 0.5). No rebuild. The positions within 1.3 log-units of the reference path span −22 % (no faults at all) to
   +17 % (psi 1.0) of the tree's total at 475 yr; the best-fitting ones (the inversion at the slip rates with the catalogue held to Mw 7.2 or 7.4)
   are at +6 to −9 %; the positions 27–51 % higher are rejected (single faults, the unspent slip as background); the
   one tolerated position near +20 % (surplus in Mw 7.0–7.2) is the least liked of its family.
2. **In the paper, state the coupling of each half of the tree** (SHERIFS 0.32–0.59, the inversion 0.26; the record
   allows 0.13 to 0.97 under SHERIFS) **and call SHERIFS's unspent slip what it is**, a product of the method that acts
   as a second discount, not aseismic slip. Give the mechanism of point 4 as the reason multi-fault models are lower.
3. **In the next crustal rebuild, two tornado rows:** the inversion at the slip rates with the catalogue rows to
   Mw 7.2 (and its neighbours 6.9 and 7.4, run here), and the Magallanes–Fagnano with a characteristic shape. If the
   first holds with seeds, a smoothness row and the three scaling laws, it should replace the implied-coupling
   inversion in the next version of the tree: it is the form with a precedent, it keeps the slip rates, and it says
   in one sentence where the moment goes.
4. **For the faults paper, the along-strike pattern and the moment argument are the findings**, not a coupling number.

**Alternative A, "the record"** (audit finding 1): psi under SHERIFS fitted to the regional N(>= 6) (0.20 / 0.44 /
0.75): −5 / −6 / −5 % at 475 yr. Defence: the fjord record; a thin seismogenic layer; the inversion already sits
there. Weakness: a coupling of 0.26 is below every published practice, and with the two large events counted the
record prefers 0.34–0.46.

**Alternative B, "the faults"**: a voice for the geological rates in the tree, either the single-fault system at the
0.1 that NSHM23 gives its unlinked branch (+5 / +6 / +6 %), or SHERIFS alone (0 / +4 / +4 %), or psi 1.0 (+11 /
+17 / +16 %), or, the one with a mechanism behind it, the inversion at the slip rates with the catalogue held only to
Mw 6.9 as a branch (+19 / +25 / +19 % alone). Defence: national practice (seismic share 0.5–1.0), and the stress-shadow candidate in the north.
Weakness: the single-fault system is rejected by the record at any coupling, and at 0.5 it would carry +20 to +28 %
on a hypothesis with a relative likelihood of about 1e-7.

### 4. What it gives paper B
1. **A fault system whose record cannot rank the multi-fault models but rejects the segmented one** (likelihood in
   four magnitude bands, with the coupling profiled: `calc/b2_lofs_likelihood.csv`, `figs/coupling_by_model.png`).
2. **The moment–count dichotomy**: 0.9 of the geological moment in the record, 0.12–0.26 by counts; the coupling
   fitted to counts measures the b of the target line. The Californian precedent (field_2014 pp. 1149–1151).
   `figs/lofs_mfd_positions.png`.
3. **SHERIFS's unspent slip is structural**: 41 % by slip, 33 % by moment; unchanged by the increment (audit), the
   seeds (0.3 % in N(>= 6) between 5 and 25) and the section length (38 %); larger with fewer links (55–58 %); most of
   it on the long, fast, linked traces. Above the authors' own thresholds; no published application kept such a
   branch as a main model.
4. **Why multi-fault models lower the hazard**: the Mw 6–7 band next to the site carries it; 6–18 % at equal moment,
   as published; an inversion at 0.68 of the geological moment gives the same PGA as one at 0.26 when the surplus sits
   above Mw 7.2, and 19–25 % more when it sits at Mw 7.0–7.2: the hazard question becomes a question about the rate
   of Mw 7.0–7.2 ruptures, which a 122-year record of one or two events cannot settle.
5. **The along-strike asymmetry**: all five independent events of Mw >= 6 south of 44.8° S (probability 0.0015
   under the model's own shares; split chosen after the fact), the north silent above the 1960 rupture; three
   readings and the data that would separate them (`PART_C.md` 3 and 5; `figs/alongstrike.png`).
6. **The fjord record as a bound**: every fault model puts ruptures next to the Aysén fjord 3 to 39 times more often
   than its sediments record; the model spending the most moment is the closest.
7. **The Magallanes–Fagnano**: its record favours a characteristic shape (likelihood ratio 6–8) and a coupling near
   1; with it Puerto Williams falls from 0.098 to 0.055–0.074 g at 475 yr and from 0.181 to 0.155–0.170 g at 2475 yr.
8. **Two defects of the inversion with their fix**: the Wells–Coppersmith branches cannot meet their target because
   their first bin is reached by six sources; the same happens when ruptures shorter than the thickness are dropped.
   Start each branch's rows at the first bin with enough sources.

### Done
- **Permissions** (02:22–02:27): Python, the SHERIFS environment, OpenQuake (`python -m openquake.commands`), a web
  search and a page fetch; none asked.
- **Part A**: eight reader sessions under one written brief (`AGENT_BRIEF.md`: read only, one output file each, no
  git, no downloads saved by them, every paper marked read / read on the web / abstract only / not read), one per
  topic of the brief plus Pablo's other repositories (A7, as he asked in chat) and the stress-shadow question (A8,
  opened by the along-strike result). Synthesis in `PART_A.md`. I rechecked two citations that carry the top of this
  report in the local PDFs (field_2014 on the implied coupling; Wils et al. 2018, abstract and Table 3).
- **B1**: moment by region and by fault with the ends of the slip-rate classes; the unspent slip by trace length,
  kind and site; the along-strike table.
- **B2**: likelihood of the record under every fault model (four bands, two completeness tables), the coupling each
  model prefers with intervals, the other regions, the Magallanes–Fagnano by shape, the Aysén fjord check.
- **B3**: 33 positions with hazard at seven sites (24 for the Liquiñe–Ofqui, of them 18 with moment and fit; 6 for
  the Magallanes–Fagnano): from the rows and the tree of `haz-22` (read from their datastores), the audit's two jobs
  at the fitted psi, and ten local OpenQuake jobs of this session (calcs 823 to 832 in `~/oqdata`, 8–10 min each on
  8 cores, one at a time). The control job reproduces `haz-22` to the fourth
  digit.
- **B4**: 25 against 5 SHERIFS seeds (the audit's 40 runs re-read); the inversion's last against best state; ruptures
  no shorter than the thickness; the Wells–Coppersmith branches; SHERIFS on 15 km sections (five runs); the inversion
  at the slip rates (nine annealings).
- **Part C** in `PART_C.md`.

### Outputs (run ids, paths)
- `runs/faults/faults-01/` (`run.yaml`, `README.md`): `PART_A.md`, `PART_B.md`, `PART_C.md`; `literature/A1`–`A8`;
  `calc/` (scripts `fx.py`, `hz.py`, `b1_*`, `b2_*`, `b3_*`, `b4_*`, `figs.py`; tables `b1_faults.csv`,
  `b1_regions.csv`, `b1b_alongstrike.csv`, `b1b_zones.csv`, `b1c_zone_share.csv`, `b2_lofs_likelihood.csv`,
  `b2b_regions_likelihood.csv`, `b2c_aysen_paleo.csv`, `b3_shapes.csv`, `b3_sections.csv`, `b3_fit.csv`,
  `b3_hazard.csv`, `b3_hazard_wide.csv`, `b3_tree_weights.csv`, `b3_proxy_mag.csv`, `b3_positions_table.md`,
  `b3_fagnano_table.md`, `b4_u3.csv`, `b4_char.csv`, `b4_seeds25.csv`); `jobs/` (SHERIFS runs, source files, job
  folders with `calc.txt`); `figs/`.
- Log: `logs/faults.log`.

### Figures to look at
- `runs/faults/faults-01/figs/lofs_mfd_positions.png`: the region's magnitude distribution under seven positions
  against the record. Compare with `runs/crustal/cr-26/figs/mf_arc_sherifs.png`.
- `figs/alongstrike.png`: the models' share of N(>= 6) by latitude against the events. Nothing to compare with yet.
- `figs/coupling_by_model.png`: the coupling the record prefers by model, with the tree's range and the audit's 0.26.
  Compare with `runs/crustal/cr-26/figs/coupling.png`.
- `figs/positions_hazard.png`: total PGA of every position against the tree at the three sites, with the likelihood.
  Compare with the crustal tornado of `haz-22`.

### Decisions with Pablo (in his words)
None during the run (unattended). His instructions at the start, in chat: "I want to identify ... ways to reconcile
the low seismicity observations with the large geological rates, and as well to understand if do we really have a
low hazard with the multi-ruptures scenarios. Shouldn't we have it a little bit larger? I don't know. Take a look.";
"you can search in the other repositories within PyCharm projects, because I have a lot of references, particularly
those related to rate and state, and probably in Vega".

### Defaults taken
- "The final model": `haz-22` and `cr-26`, as the audit.
- Likelihood in four magnitude bands (6.0–6.4, 6.5–6.9, 7.0–7.4, 7.5 and more), not 0.1 bins: a model is not
  rejected for lacking the exact bin of an event known to 0.2. Margin table (6.0 from 1964) as the main case, the
  crustal fit table (from 1976) beside it.
- The 6 June 1960 Mw 7.7 and the 1927 Mw 7.0 count as events of the Liquiñe–Ofqui region with weight 1, as in the
  catalogue.
- A scaling of the fault rates stands for a change of coupling (exact for single faults, near-linear for SHERIFS).
- "Unspent moment back as background": per trace, a truncated Gutenberg–Richter with the region's b from Mw 6.0 to
  the trace's own single-fault Mmax (at least 6.5), on the grid cells within 10 km of the trace.
- "Rupture-set rules from observed ruptures": jump 5 km with the model's Coulomb filter. The passing probabilities of
  Biasi and Wesnousky were not applied (they need the step and the gap at each junction measured apart).
- Target shapes run with SHERIFS's own forms ("GR" with another b, "YC"); the characteristic position adds the
  regional fit for Mw 6.0–6.9 as background over the region's pattern.
- The two-zone position: psi 0.25 north of 44.5° S, 1.0 south; the split chosen after seeing the events.
- The inversion at the slip rates: the model's rules, weights and annealing; catalogue rows to Mw 6.9, 7.0–7.4; top
  7.7 (8.0 once); Leonard only; Fagnano as the reference. The 7.2 was chosen after seeing 6.9.
- SHERIFS on sections: 15 km pieces, every contiguous run within a trace plus the model's 97 whole-trace scenarios;
  the full path enumeration on sections was stopped after 12 minutes (too many paths).
- A job changes the Liquiñe–Ofqui and the Fagnano at once where the sites are more than 300 km apart; sites outside
  a variant keep the reference value.
- Totals with the interface and in-slab at their tree means (as the audit).
- The hazard-by-magnitude split and the 25-seed effect by the audit's proxy (one ground-motion model), not by jobs.
- The fjord check counts a rupture with a member trace within 10 km of (−72.95, −45.38).
- Readers' files kept as they wrote them. The fetch tool cached some open PDFs in the session's own folder under
  `~/.claude`, outside the repository; nothing was saved into `refs/`.
- For about fifteen minutes the annealings (3–5 threads) ran beside an OpenQuake job (8 cores): above half the
  cores.
- A slip of mine, repaired: the script that writes this report cut the last six lines of the brief above (it matched
  the words of the heading inside the brief's own sentence); I restored them from the text read at the start (the brief
  part has its original 8 153 bytes again) and fixed the script. One read-only `git diff` on this file to check it
  (the file is not tracked, so it showed nothing); no other git command.

### Questions for Pablo
1. **The tree for the final model.** Keep it as in `haz-22`? Recommendation: yes; the positions that fit best and
   honour the slip rates are within 9 % of it, the others that fit as well are lower, and the one tolerated position
   near +20 % is the least liked of its family.
2. **The inversion's implied coupling.** Replace it in the next version by the inversion at the slip rates with the
   catalogue rows to Mw 7.2? Recommendation: a tornado row in the next rebuild (with seeds, a smoothness row and the
   three laws), then decide; state now that the implied coupling had zero weight in UCERF3.
3. **The Magallanes–Fagnano.** A characteristic shape? The record favours it (ratio 6–8), and it lowers Puerto
   Williams by 25–44 % at 475 yr. Recommendation: a tornado row and the statement; no tree change before the
   co-authors see it.
4. **Seismogenic thickness of the Liquiñe–Ofqui.** Five local studies give 8–12 km; the tree has 15 km and a row at
   20 km. Recommendation: add a row at 12 km (moment −20 %).
5. **The along-strike pattern.** State it in the paper and ask the co-authors whether the class rate of 3 mm/yr
   should fall northward (the elastic models give 0.5 mm/yr in the north)? Recommendation: yes to both; no zonal
   coupling in the model, since the split was chosen after seeing the events.
6. **The 6 June 1960 event.** The moment argument and the rejection of single faults at any coupling rest on it; its
   place and depth are not unique. Recommendation: say so, and give both readings (with it: coupling near 0.9 in
   moment; without it: the low coupling stands).
7. **SHERIFS in the tree** with 41 % unspent, above its authors' thresholds. Recommendation: keep it in this version
   (its rates fit the record) with its coupling stated; do not present the unspent slip as aseismic.

### Requests for other sessions
- REV_CR: start the target rows of each inversion branch at the first bin reached by enough sources (the
  Wells–Coppersmith 6.1 bin has six; `calc/b4_u3.csv`); a parameter for the top magnitude of the catalogue rows in
  `u3.branch`, if Pablo agrees to question 2; the SHERIFS target shape as a parameter of `multifault.write_run`;
  `multifault.scenarios` builds its cache name from the subsection length (a change of `paths.sub_km` silently starts
  a new enumeration).
- Orchestrator: the audit's finding 1 (coupling 0.26) to be read with the likelihood result (0.34–0.46 preferred
  under SHERIFS; 95 % range 0.13–0.97); `docs/methods/CRUSTAL.md` gives the unspent slip by slip budget (0.41–0.47);
  by moment it is 0.33.
- Notes (METHODS): "unspent slip" described as a product of the method; the mechanism of the lower multi-fault
  hazard (the Mw 6–7 band).
- REV_HAZ: nothing to rerun; the positions table is at seven sites only.

### Learnings (proposed lines)
- A coupling fitted to counts under a Gutenberg–Richter line measures the line's b: check the moment of the record
  (its largest events) beside it.
- Near a fault the PGA at 475 and 2475 yr comes from Mw 6–7 ruptures next to the site: test a fault position on that
  band first; moment above Mw 7.2 hardly moves it.
- SHERIFS's unspent slip is set by its target and rupture set, not by the increment, the seeds or the section length.
- A likelihood on 0.1 bins rejects a model for one missing bin: use bands at least as wide as the magnitude error.
- Read `multifault.scenarios` before changing `paths.sub_km` in memory: the cache name carries it.
- A crustal job at seven sites with Santiago takes 8–10 minutes on 8 cores; an annealing of the inversion 2 minutes
  on 3–5 threads; a SHERIFS run on 206 sections 47 s.

### Left to do
- The inversion at the slip rates: seeds, a smoothness row, the other two scaling laws, psi 0.6 and 1.0 as hazard
  (their rates are in `calc/b4_char.csv`); it is one solution of many.
- Thickness 12 km: not run.
- The passing probabilities of Biasi and Wesnousky on the rupture set: needs the step and gap at each junction.
- The 1960 stress change on the Liquiñe–Ofqui with an oblique slip model: a calculation with the boundary-element
  set-up of `bem_learning/examples/lofs_3`; not done (outside this folder).
- Positions for the forearc and backarc faults: the record does not constrain them and they move no site of the
  seven; not built.
- The 25 sites and the grid: not run (servers).
- Papers not obtained, listed with links at the end of each `literature/A*.md` (among them Wang et al. 2007, Rosenau
  et al. 2006, Dolan and Haravitch 2014, Milner et al. 2022, Page 2021, Schwartz 2018, Visini et al. 2020,
  Astudillo-Sotomayor et al. 2023, Bakun 1999, Harris and Simpson 1998). Cembrano et al. 2026 was read on the web
  (p. 347); it is not in `refs/`.

### Addendum, 14 Dec, 13:00–13:40 (after Pablo's questions in chat)

#### Decisions with Pablo (in his words)
- On single faults as an independent hypothesis: "Definitely, it doesnt explain mmax. Yes, agree with the south."
- "Tectonics B. Paper B."
- Open, not decided: "For paper A, are you sure we should 0,1/0.9?? ... I gues yes."; "I really have time to explore
  now, or never again, which fault models should be presented in the hazard."

#### Done
- **What SHERIFS's unspent slip measures** (`calc/b5_unspent.py`, `b5_unspent_members.csv`,
  `b5_unspent_experiments.csv`; reference branch). 17 of the 97 scenarios reach Mw 7.5 or more and hold 18 of the 48
  linked traces. Those traces spend almost everything (0.5 mm/yr traces 0 % unspent, 3 mm/yr traces 14 %); the traces
  outside them leave 39 % and 53 %. In slip: 0.57 mm/yr unspent of a length-weighted budget of 1.79 mm/yr on the
  linked traces. Three experiments, five runs each: every linked trace at 3 mm/yr (budget +32 %): unspent 50 %,
  N(>= 6) 0.103 (reference 0.110); the 0.5 mm/yr traces taken out of the scenarios: 36 %, 0.105; every linked trace at
  the mean 2.24 mm/yr: 50 %, 0.077. **The rate of the system is set by the traces of the largest ruptures; slip added
  elsewhere becomes unspent. The unspent slip of a trace says whether it can join an Mw >= 7.5 scenario, not how it
  slips.**
- **The boundary-element slip rates of 2 Dec** (`data/raw/faults/bem/`, re-read; `calc/b6_bem_transect.py`,
  `b6_bem_transect.csv`). Plate motion under the oceanic plate with the 15 km faults as mapped: in-plane 0.08–1.2
  mm/yr per trace, length-weighted mean 0.51 mm/yr (database 1.79); with a root to 50 km and the dipping base at plate
  speed 0.93; root to the slab 1.26. Budget 28 / 52 / 70 % of the database's. Net dextral rate across the arc: 0.23 /
  0.72 / 1.26 mm/yr against 3.4 in the database and 6.5 for the forearc sliver from GPS (Wang et al. 2007, abstract
  only). No northward decrease on the mapped strands (3 mm/yr-class traces, root to 50 km: 0.55 mm/yr at 37.8–40° S,
  0.96 at 40–42, 0.78 at 42–44.5, −0.28 at 44.5–45.75, 0.43 south of it); near Aysén the dextral slip sits on the
  traces the database classes as slow (Quitralco 1.75, Fiordo Aysén–Puerto Cisnes 1.66, Riesco–Mañihuales 1.21 mm/yr)
  and the north–south strands reverse.
- **The inversion at the boundary-element slip rates** (catalogue rows to Mw 7.2; `calc/b4_char.csv`, tags `_bem_*`):
  moment above Mw 6 of 5.6e17 / 9.2e17 / 1.24e18 N m/yr (no root / root to 50 km / root to the slab), 97 / 88 / 89 % of
  the budget spent, N(>= 7) 0.0042 / 0.0071 / 0.0096 per year, log-likelihood −6.4 / −5.4 / −5.2 (class rates: −4.8).
  With these rates the catalogue's moment is 0.5 to 1.1 of the geological one: the tension of slip against record is
  the size of the class values. Hazard of the root-to-50-km case (calc 833, `jobs/job_K_char_psi0.8_m7.2_top7.7_Le2010_bem_kin_fm_r50_plate/`):
  total PGA at 475 yr 0.370 / 0.429 / 0.311 g at Pucón / Hornopirén / Puerto Aysén, 0 / −11 / −16 % against the tree
  (+2 / −7 / −21 % at 2475 yr).
- **Rate-and-state friction and the seismic share** (`literature/A9_rate_state_partition.md`, a ninth reader file).
  The share of slip that is seismic is a steep function of patch size over nucleation length (Chen and Lapusta 2009:
  below 0.01 at 1.5 critical radii, about 0.3 at 1.8, about 0.8 at 4.2; Pablo's Caburgua runs: 50 % at one nucleation
  length, 93–99.6 % for a 20 km fault). A share of 0.26 on a uniformly weakening fault needs a nucleation radius of
  about 3 km (reader's arithmetic), a knife edge; the robust route is most of the plane velocity-strengthening with
  locked patches, plausible for a hot, altered, fluid-rich fault (wet granite weakens only at about 100–350 °C;
  phyllosilicate-rich gouge strengthens), with no friction measurement on Liquiñe–Ofqui fault rock found. Partly
  creeping faults still give Mw 6.5–7 (Longitudinal Valley: 80–90 % aseismic and an Mw 6.8 on a locked patch).
  **In no mechanism read does low coupling remove moment evenly over magnitudes: the implied coupling has no physical
  counterpart.** Smooth simulated faults are periodic; clustering needs widths of hundreds of nucleation lengths or
  fault interaction. A shear drop of 0.1 MPa is erased in 17–26 yr at 3 mm/yr, 1 MPa in 175–260 yr (reader's
  arithmetic from Dieterich 1994). Several key papers were abstracts only (listed in the file).

#### Questions for Pablo
8. **A third branch for the tree, or not.** The inversion at the slip rates with the catalogue held to Mw 7.2 changes
   the tree's mean by about 2 % if added at a third. Recommendation: add it only if the crust is rebuilt for another
   reason; otherwise a tornado row and paper B.
9. **The boundary-element model.** The three set-ups asked for (plate motion under the oceanic plate; the faults alone
   to 15 km; a single shear zone below) are the runs of 2 Dec and carry 4–19 % of the sliver rate. The run not done is
   a continuous master fault joined to its root. Recommendation: run it and scale it to the GPS rate before using any
   boundary-element rate in the model.

### Addendum 2, 14 Dec evening: continuous master faults in the boundary-element model (Pablo: "yes, set up the continuous master fault BEM run. Reproduce stanton-yonge results to see if that is the cause.")
In `bem_learning/examples/lofs_4/` (`README.md`, `build_master.py`, `run_sy.py`, `summarise.py`, `summary.csv`; nothing
of lofs_3 changed). Paper read by me at pp. 1996–2002 (Table 1, Figs 2, 4, 7). Median dextral rate on the eastern
master fault, 0–15 km, at 37.5–40 / 40–42 / 42–44 / 44–46.5° S, mm/yr:
- the paper's set-up (Nazca loading ending at 47° S, fault 50 km deep in the north thinning southward): 2.5 / 2.5 / 0.5 / 0.3;
- our loading (Antarctic plate south of the Chile Rise), same fault: 2.4 / 2.4 / 0.2 / 0.1;
- our loading, continuous but 0–15 km only: 0.75 / 0.86 / 0.09 / 0.06 (the 70 strands of lofs_3: 0.3–0.5 / 0.4–1.0 / about 0);
- our loading, down to the slab: 5.7 / 6.9 / 2.0 / 0.6; with the dipping base at plate speed 7.0 / 9.2 / 4.2 / 0.8.
**The low rates of the December runs come from the depth of the faults more than from their being in pieces**: a surface
to the slab carries 6–7 mm/yr in the north, the size of the sliver rate from GPS (6.5 mm/yr). **The paper's gradient
(3.5 mm/yr in the south, 0.5 in the north, p. 2001) is not reproduced**: every case is fast north of 42° S and slow south
of 44° S. Limits: vertical surfaces and traces read from figures; three runs were needed (the first two had bad
elements, kept in `run1/`, `run2/`), and the second and third differ by about a third at 37.5–42° S; frictionless
faults, so the rates are upper values for this loading.
- **Check of the loading** (`lofs_4/gps_check.py`; Pablo: "yes, run the GPS check"): without upper-plate faults the model
  gives 27–32 mm/yr toward N75–78°E at the coast at 33–38° S and 13–16 mm/yr 150–200 km inland, as the model vectors
  of the paper's Fig. 5 (read by eye; its Table S1 is not held, so no number-by-number test). The margin-parallel
  velocity across the arc falls southward (4.2 mm/yr at 38° S, 2.5 at 42° S, 0.4 at 46° S): the loading is right to
  first order, and it is the loading that makes the south slow.

### Paper outline (discussed with Pablo, 14 Dec evening; his request: "Write it very simple, dont oversell anything, dont write to please my prejudices, and be very honest if its worth publishing.")

**Question.** In a fault system with poorly known slip rates and a short earthquake record, how much does the choice of
fault model change the hazard, and what can the record tell us about that choice? Second, narrower: why do the mapped
slip rates of the Liquiñe–Ofqui predict far more Mw 6–7 earthquakes than have been recorded?

**Hypotheses tested.** (1) faults break one at a time; (2) faults break together, the rate set by a system-wide
magnitude distribution (SHERIFS); (3) faults break together, rates fitted to the catalogue (the inversion as built);
(4) faults break together, slip rates respected, the catalogue binding only the magnitudes where it has data (the
inversion bound to Mw 7.2).

**Results.**
1. Near a fault the hazard is set by Mw 6–7 earthquakes close to the site (78–99 % of it for PGA); models with the same
   rate in that band give the same hazard whatever their total moment. Weaker at long periods: at 1 s and 2475 yr the
   moment above Mw 7.2 moves the total by about 10 % (`calc/b7_spectra.csv`).
2. Linking faults lowers the hazard by 6–18 % at equal moment (published: 5–15 %).
3. The record rejects single faults, mainly because they predict five to six times too many Mw 6–7 events.
4. The record cannot rank the multi-fault models.
5. The mismatch between slip rates and record is in the count of Mw 6–7 events; whether it is also one in moment
   depends on one earthquake (6 June 1960, Mw 7.7).
6. Each of the two published methods contains a discount with no physical meaning (SHERIFS's unspent slip; the scaling
   of slip rates to the catalogue); both happen to give a plausible Mw 6–7 rate.
7. All recorded Mw >= 6 events are at the southern end; the north has none since 1964 where the models expect about
   five.

**Interpretation.** The fault produces few Mw 6–7 events for its mapped slip rate: slip rates too high, part of the
slip aseismic (which the arc setting would favour; a slip rate measured in the field is total slip and need not come
out as earthquakes), or a quiet period after 1960. The data cannot separate these. Aseismic slip removes moment for
good; stored slip comes back. For short periods the ambiguity matters less than it seems, because the record
constrains the band that controls the hazard; for long periods and long return periods (dams: the crust is 60–96 % of
the hazard at Hornopirén and Puerto Aysén at 10 000 yr, `calc/b8_shares.csv`) it matters more.

**What is weak.** Five independent earthquakes carry every statistical statement, and the north–south pattern was
noticed after looking. The Mw 7.7 of 1960 carries the moment argument; its place, depth and mechanism are uncertain.
Slip rates are class values. The best-fitting model was tuned after a result (7.2 after 6.9). One region. The
boundary-element work does not reproduce the published study and moves by a third with the trace: it should carry no
claim. No creep measurement exists.

**Worth publishing?** As a methods and sensitivity paper, yes: result 1 with 2 and 6, and results 3–4 as an account of
how little a short record decides. Not as a paper on how the Liquiñe–Ofqui releases its slip: three explanations and
no data to choose; the north–south pattern is an observation of five events; the 1960 unloading is a hypothesis we did
not test. One independent constraint would make it stronger: a geodetic profile across the arc, a dated slip history
in the north, or the 1960 stress change with an oblique slip model.

**The CSN fault database against database A** (asked by Pablo): still more inconsistent. Single faults expect 57 events
of Mw >= 6 in the region since 1976 against 20 for A and 3.8 observed; its segments stop at Mw 6.7 (report Tabla 17),
so all its moment sits in the band the record constrains. Its range for the Liquiñe–Ofqui (4–12 mm/yr) does bracket
the GPS sliver rate. Its slip rates in our row were, for 126 of 166 faults, computed from its published earthquake
rates (moment over rigidity times area; not a backslip model).

**The claim on coupling.** "A lower coupling is required because the fault lies in the arc" does not survive as
"required". Wording that does: the fault produces few Mw 6–7 events for its slip rate; in the south part of the slip is
seismic, in rare large ruptures; in the north no earthquake of Mw 6 or more is recorded, and the slip there is released
aseismically, as the arc setting would favour, or is being stored since 1960; the record cannot tell these apart.

### The 1960 rupture and the arc fault: a first elastic calculation (exploratory; Pablo: "yes, set up the 1960 stress calculation. You can make rough approximations")
`bem_learning/examples/lofs_4/stress_1960.py`, `stress_1960.csv`. Source: 20 m mean slip on the locked interface
37.5–46° S (Mw 9.3), three slip directions; receiver: the East master fault, 0–15 km; loading rate from the
plate-loaded solution on a locked fault. Bands 37.5–40 / 40–42 / 42–44 / 44–45 / 45–46.5° S.
- **Dextral shear falls north of 42° S and rises at the southern end** for a thrust rupture (−0.38 / −0.29 / +0.22 /
  +0.03 / +0.49 MPa) and for slip parallel to convergence (−0.45 / −0.50 / −0.02 / −0.16 / +0.30); with half
  strike-slip it falls everywhere north of 45° S (−0.44 / −0.68 / −0.29 / −0.39 / +0.05).
- **The drop equals 290–670 years of plate loading** (0.87–1.0 kPa/yr north of 42° S): about one megathrust cycle. In
  this elastic picture the dextral load on the arc fault builds between great earthquakes and is taken away by them;
  66 years after 1960 the north is early in the cycle.
- **The same rupture unclamps the fault by 1–2.5 MPa** (0.2–1.8 with half strike-slip), and the plate loading clamps it
  again at about 3 kPa/yr. With a friction of 0.4 the Coulomb change is positive almost everywhere: the reading
  depends on the friction taken, low friction giving the shadow, ordinary friction a fault promoted in 1960 and
  clamped since.
- Limits: elastic only; invented slip distribution; one master fault; no stress on the mapped strands.
- **Second pass** (Pablo: drop the strike-slip mechanism of Kanamori et al. 2019, contested by Savage; use a published
  slip): slip shape after barrientos_1990 Fig. 6 (three peaks, read by eye; moment 9.5·10²² N m, p. 593; Moreno et al.
  2009 is not held). Dextral shear change: thrust −0.49 / −0.28 / +0.24 / −0.63 / +0.73 MPa; parallel to convergence
  −0.56 / −0.42 / −0.03 / −0.79 / +0.50. The drop north of 42° S (270–640 years of loading) and the rise at 45–46.5° S
  hold for both slip shapes; the 44–45° S band changes sign with the shape. Unclamping 1.1–3.4 MPa. Pablo's reading of
  the unclamping: real, and expected in 1960 (the Mw 7.7 of 6 June); it acts at once, the shear deficit lasts.

### The boundary-element model on rebuilt meshes (15 Dec; Pablo: "with those meshes, run everything again, using the sensible combinations")
Meshes rebuilt step by step with faultmesher in `bem_learning/examples/lofs_5/` (README there): Slab2 interface
34–46° S, base from the Slab2 thickness with a flat part 1000 km to the west, Antarctic plane (dip 15°, 5–50 km) with
an assumed 20 km thick plate, 50 km gap between the plates, 70 strands to 12 km, the two master faults as in
stanton-yonge_2016 (dipping, 50 km deep in the north to 6 km in the south) and as vertical faults freed to 12, 20 or
50 km. Loading as in the paper (flat bases at plate velocity, interface locked above 45 km, frictionless faults, no
remote stress). Results in `lofs_5/sy_results.csv`, `master_results.csv`, `strands_results.csv`. Right-lateral rate at
0–12 km, mm/yr, bands 37.5–40 / 40–42 / 42–44 / 44–46.5° S on the East fault:
- **The paper's pattern is not reproduced by any combination.** Their faults, Nazca alone, dipping base free (their
  set-up): 2.0 / 1.9 / −0.2 / −0.4; with the Antarctic plate 2.0 / 2.0 / −0.1 / −0.2; dipping base at plate speed
  2.8 / 3.2 / 1.0 / 0.3. West fault at most 0.4, vertical slip under 1. The paper (p. 2001): 0.5 in the north, 3.5 in
  the south, 7 of thrust on the West fault. The rebuilt southern slab did not change the earlier result.
- **The rate scales with the depth the fault is free to.** Vertical faults: 0.5 / 0.6 / −0.1 / −0.1 (12 km),
  0.9 / 1.0 / −0.1 / −0.2 (20 km), 2.1 / 2.5 / −0.2 / −0.5 (50 km); with the dipping base at plate speed and 50 km:
  3.0 / 4.2 / 1.7 / 0.5, West 1.4–2.0. The south stays slow in all of them.
- **The Antarctic plate matters only for the West fault** (50 km: 0.5–1.4 with it, −0.8 to −0.4 without).
- **Strands to 12 km:** main strands median 0.26 mm/yr right-lateral (database class value 3); north-east secondary
  strands 0.28 (class 0.5); north-west faults 0.3–1.0 left-lateral (class 0.5). All database rates here are class
  values, not measurements, so no fit can be tested. Two strands (CL-006o, CL-006p) are numerically unusable.
- **1960 on these faults** (barrientos_1990 slip shape; frictionless, so upper bounds), East fault free to 50 km, m:
  thrust −1.2 / −0.4 / +0.8 / +0.5, slip opposite to convergence −1.5 / −1.0 / +0.1 / +0.2. North of 42° S the
  earthquake moves the fault left-laterally by an amount equal to 200–750 years of its modelled loading; in the south
  it moves it right-laterally. Free to 12 km the slips are a quarter of that, and so is the loading: the ratio stays.
  Elastic superposition of the two is valid; the time after 1960 (post-seismic flow) is not in it.
- Reading: the plate loading gives little margin-parallel shear south of 42° S whatever the fault geometry; the
  6.5 mm/yr of the GPS sliver and the active south need something this loading does not contain. Not checked: what in
  the paper's mesh produces its fast south.
- **Cycle average** (locked interface slipping at plate rate; `lofs_5/*_cyc_results.csv`): left-lateral north of 44° S
  in every case (their faults −1.6 / −1.9 / −1.0 / 0.0, base at plate speed −1.3 / −1.3 / −0.3 / +0.4; vertical 50 km
  −1.7 / −2.5 / −1.4 / +0.1), West fault left-lateral. My rough sum (loading plus one 1960 per 300 years) had suggested
  a right-lateral south; this run does not confirm it. A left-lateral arc fault is not what geology shows, so the
  set-up is not consistent over a full cycle and gives no long-term rate; the single-event result (1960 sets the north
  back, pushes the south forward) stands on its own.
