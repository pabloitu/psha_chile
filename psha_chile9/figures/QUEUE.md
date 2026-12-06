# FIGURES queue: the undated rows of `docs/FIGURES.md`, in the order to go through them (FIG_03, 1 Dec)

One line per topic; the letters are the registry rows. "Now" means the data exist (data-09, cat-23, stats-11; IS/IF runs once
named in `config/fig.yaml`); "waits" names the stage whose run is missing. Procedure as before: kept version, Pablo's note,
side-by-side in `figures/out/compare/`, Pablo's ok by number, final copies, the row dated. Rows with "as is" are copied, not redrawn.

## Block A: STATS leftovers (now)

| topic | rows | n | what | plan |
|---|---|---|---|---|
| 24 historical completeness | A | 1 | cumulative large events (B9) | redraw on cat-23 |
| 26 completeness table | G | 1 | magnitude–time with the tables (B9) | redraw on stats-11 tables |
| 27 FMD per class | D, U | 2 | GR / truncated / tapered explainer (slide, as is); a_fmd trial | D copy; U redraw on stats-11 |
| 29 declustered fits | AD | 1 | interface margin declustered | redraw on stats-11 (`declustered_nn.csv`) |
| 32 large-event check | F | 1 | large events per era (B9) | redraw on cat-23 and stats-11 tables |
| 35 pads | A | 1 | crustal pad test (slide) | belongs with the crustal sources: moved to block C |
| 36 ternary and nodal planes | A, D, F, V–AB, AF, AG, AH | 13 | plane families, planes, Kagan explainer (as is), per-class ternary + stereonet (7), stats04 c_* (3) | F copy; the seven per-class panels from one script on `mech_events.csv`; A, D, AF–AH redraw |
| 37 in-slab depth | H, AD, AG | 3 | depth bias per source, depth–latitude histogram, sections with events | redraw on `depth_events.csv` / cat-23 (shares code with 37 AH/AI) |
| 41 segments map | L, M | 2 | bend, seg23 trial | redraw on data-09 / cat-23 |
| 42 moment ratio | A, C | 2 | margin against segments; deficit sawtooth (set aside in the audit) | A redraw on stats-11 geodetic; C ask |
| 43 rule H | B, C | 2 | rules A/B/C/H compared; GEM hybrid | redraw on stats-11 geodetic |
| already decided | 27 B (to 63), 41 C (needs HAZ), 41 G/J (set aside) | | | none |

Block A: 28 rows, about 16 scripts (35 A counted in block C).

## Block B: interface and in-slab models (now, once the run ids are in `config/fig.yaml`)

| topic | rows | n | what | plan |
|---|---|---|---|---|
| 59 interface model | A, H, I, J | 4 | Antarctic geometry (house style), closure, MFDs with rate branches (paper), N(≥8) per branch | IF run; two blues (margin, segments) |
| 58 in-slab model | I, T, U, V, W, AH, AJ | 7 | kernel calibration (I and T: keep T), layer weights, zone against psha_chile7, sources against catalogue, GK pattern (paper), sources on sections | IS run; I folded into T |

Block B: 11 rows, about 9 scripts.

## Block C: crustal model, by topic (2 Dec; reviewed one by one with Pablo; closed 3 Dec)

The audit's rows (54–57, 22 B/E, 35 A) plus what CR asked FIG for (CR.md, CR_01 Requests, items 1–8) and the new round of
CR_02 / CR_03; rows marked "new" are not yet in docs/FIGURES.md. Run: `cr-21` (config/fig.yaml); trial scripts take the run
folder as their argument (CR_01 Requests).

| order | topic | rows |
|---|---|---|
| C1 | Inputs: the fault databases and the model's faults | 54 H Maldonado Mmax (literature); 54 L GEM against CHAF; 54 U database A against B (B restricted: analysis only); 54 X the model's fault map with the classes (paper); 54 P Magallanes–Fagnano segments |
| C2 | Slip rates | 54 M MASCSN slip restored against Table 17; new: slip-rate partitioning against latitude (`trials/partition/latitude.png`, CR req. 6); new: margin-parallel rate per transect and sharing factor (`trials/slip_partition/profile.png`, CR_03) |
| C3 | The background seismicity | 55 F / K grid against the events; 55 R kernel calibration; 55 S rate pattern (paper); 55 U class fits (same as 27 X crustal); 55 V GK against NN pattern; 35 A pad test |
| C4 | Single faults and the join | 56 BN join with Leonard Mmax; 56 BH / BO count tests; 56 BI counts by magnitude; 56 BJ moment rates; 56 BK near-fault share; 56 BL / BP fault-share map; 56 BG / BQ faults, background and the join per class (paper) |
| C5 | The multi-fault rupture set | 57 L sketch; 57 N two example ruptures; 57 P / AA rupture set; 57 AB largest ruptures; 57 S study by jump and thickness |
| C6 | SHERIFS | new: the step-by-step toy (`trials/sherifs_toy/`, one fault A–J, two faults K–N, forms, schematic; CR req. 8); new: the three laws, `mf_arc_sherifs.png` (CR req. 2); 22 B / E with `mf_map.png`: slip spent in linked ruptures; new: the unspent slip per trace and the shared-rate run (`trials/sherifs_shared_rate/cr-20_unspent.png`, CR_02); 54 V Fagnano multi-fault (old method) |
| C7 | The inversion (UCERF3 form) | new: the walk-through (`trials/u3_toy/`, one fault A–F, two faults K, L; CR req. 7); new: the three laws, `mf_arc_u3.png` (CR req. 2); new: the corner and its annealed mean (`trials/u3_toy/jagged.py`, `trials/anneal/`; CR req. 4); new: the moment-rate fix, released slip per fault (`trials/moment_fix/`; CR req. 5) |
| C8 | All together: the Liquiñe–Ofqui region as one model | new: `lofs_model.png` (SHERIFS) and `lofs_model_u3.png` (inversion), the candidate main-text figure (CR req. 1); new: the method comparison, nine branches each (`trials/method_branch/sherifs_vs_u3.py`; CR req. 3); 57 X the multi-fault MFD (paper; overlaps the two above) |
| C9 | Posterior analysis | new: the effective coupling per method (`coupling.png`, D-CR-19, CR_02); new: the partitioned rates through SHERIFS and the inversion (CR_03 step 4, a table now) |

Block C: 34 audit rows and about 14 new figure groups (the two toys hold some 30 small panels).

Review PDF `figures/out/review/block_C_review.pdf` (2 Dec); Pablo's notes by item:

| item | row | Pablo, 2 Dec | to do |
|---|---|---|---|
| 1 | 54 H | "Ok" | copy as is (slide) |
| 2 | 54 L | "Redo with basemap. Dont use GEM, but Database A. Improve visibility of faults. FagnanaoMagallanes" | redraw: database A against CHAF on the basemap, thicker traces, down to Magallanes–Fagnano |
| 3 | 54 U | "Same" | redraw as 54 L (analysis only, B restricted) |
| 4 | 54 X | "Yes, redo on cr-21" | redraw |
| 5 | 54 P | — | (open) |
| 6 | 54 M | asked what the dots are; then "Santa maria lanalgue and morguilla,. bibio alumine, are perhaps NW TRansvesales (they can be added ujp with FTA?). YOU CAN come up with a better classification. Also use house style" | drawn: `crustal/mascsn_slip` (the 26 grouped by place and strike, NW faults next to FTA) |
| 7 | partition latitude | — | (open) |
| 8 | slip_partition profile | "oK, NEW FOR SUPPLEMENT" | redraw in the house style, supplement |
| 9 | 55 F / K | "OK" | take the final run's grid_events |
| 10 | 55 R | "Ok" | redraw at page width |
| 11 | 55 S | "Yes. Use basemap, the opacity and all" | redraw NN, basemap, per-value opacity |
| 12 | 55 U | "Ok" | drop (27 X) |
| 13 | 55 V | "OK? THE PANELS DONT show which is which" | redraw with the GK and NN tags |
| 14 | 35 A | "OK remove" | drop |
| 15 | 56 BN | "single fault comparison between al 3 databases. Redo the figure with house style. Make those plots as epistemic uncertainty actually, for different Mmax model and the three couplings" | drawn: `crustal/lofs_single` |
| 16 | 56 BH / BO | "Update with house style" | drawn: `crustal/count_test` |
| 17, 18 | 56 BI, BJ | "Ok" | take the final run's figures |
| 19 | 56 BK | "Ok? looks repeated. Maybe figures can be merged" | take the final run's figure only (the kept one is the same check on psha_chile8) |
| 20 | 56 BL / BP | "Looks horrible. I think we can elimiate this, not useful" | drop |
| 21 | 56 BG / BQ | "Sure do" | drawn: `crustal/join_regions` (LOFS and Patagonia with the multi-fault methods) |
| 22 | 57 L | "Please try improvinfg the figure a little" | drawn: `crustal/mf_sketch` |
| 23, 24 | 57 N, 57 P / AA | "all multi ruptures in a folder ... Order their filename decreasingly by length" | drawn: `crustal/ruptures/` (j15c allowed 118, removed 24) |
| 25, 30, 40 | 57 AB?, mf_arc_sherifs, 57 X | "These looks kinda the same? ... different color palet ... not uniting the fault MFD with that small jump line at 6 ... epistemic uncertainty ... check that the 7.7 event could have been used in the fit, but not the 1927" | drawn: `crustal/lofs_laws`; 1960 Mw 7.7 in the fit (Mw ≥ 7.5 from 1905), 1927 Mw 7.0 not (Mw < 7.5 from 1976) |
| 27–29 | SHERIFS toy | "sub-folder that says sherifs explanation ... house style ... narrative ... Name them numerically" | drawn: `crustal/sherifs_explanation/` (10) |
| 31 | 22 B / E | "Ok" | take the final run's mf_map |
| 32 | unspent slip | "Dont get this figure honestly" | (open, explained) |
| 33 | 54 V | "Ok, remove" | drop |
| 34 | inversion toy | "store together in a folder for story telling, same as SHERIFS" | drawn: `crustal/inversion_explanation/` (11) |
| 35 | mf_arc_u3 | "This looks like an old iteration" | (explained: the inversion meets the target on every branch); folded into `crustal/lofs_laws` |
| 36 | anneal | "Ok" | in the inversion story (09, 10) |
| 37 | moment fix | "Dont really get this figure" | in the inversion story (11) |
| 38 | lofs_model | "important ... cumulative of both models, or ... incremental + cumulative ... redo the legend and text as ... a paper figure ... different color palletes" | drawn: `crustal/lofs_model` (cumulative), `lofs_model_inc` |
| 39 | method comparison | "Super. Improve legend" | drawn: `crustal/lofs_methods` |
| 41, 42 | coupling, CR_03 table | "Ok" | as suggested |
| 2, 3, 4 | 54 L, U, X | as above | drawn: `crustal/faults_A_chaf`, `faults_A_B`, `faults_model` |
| 8, 10, 11, 13 | profile, 55 R, S, V | as above | drawn: `crustal/slip_profile`, `kernel_nn`, `kernel_all`, `pattern_nn`, `pattern_nn_gk` |

Closed 3 Dec (Pablo: "Yes, close block C", with 5 and 7 "Keep them", as is): every row dated or set aside in `docs/FIGURES.md`; new rows 54 Z, AA, 56 BW, 57 AD–AI; set aside 35 A, 54 V, 55 U, 56 BL/BP, 57 X; folded 22 E, 55 F, 56 BO/BQ, 57 N/AA/AB/S; the CR_03 table (item 42) is a supplement table, no figure.

## Block D: ground motion (waits for GMM)

| topic | rows | n | what |
|---|---|---|---|
| 45 GMM data | B | 1 | strong-motion data |
| 46 GMM residuals | B–G | 6 | tau/phi, trends (2), normalised residuals (2), slide |
| 47 GMM ranking | B, C | 2 | scores; ranking table (paper) |
| 48 GMM bias | B | 1 | mean residual per model |
| 49 GMM large events | A | 1 | LLH all against Mw ≥ 6.5 |
| 50 GMM sets | B, C | 2 | PGA 475 per set (slide); sets on scenarios |

Block D: 13 rows.

## Block E: hazard (waits for HAZ, tornado, logic tree)

| topic | rows | n | what |
|---|---|---|---|
| 41 segments map | C | 1 | segmented against one margin, hazard change |
| 60 hazard curves and shares | H–N, P, Q, W–AB, AD | 16 | curves grid, epistemic band, shares by period, UHS, GMM medians (3), SARA comparison, PGA map, summary (paper), shares (paper), four city curves, steps |
| 61 tornado | J–W, X, Y–AB | 19 | full tornado per city (14), matrix (paper), compact per city (4) |
| 62 logic tree | B | 1 | the tree (paper, slide) |

Block E: 37 rows.

## Block F: context and side figures (any time; mostly as is)

| topic | rows | n | what |
|---|---|---|---|
| 1 class map | C | 1 | backup, as is |
| 8 conversions | H, M | 2 | kept psha_chile8 / trial figures, no note |
| 51 comparison with 17g | D, G | 2 | Mw ≥ 7 changed; class weights against 17g (cat-04 / cat-17 run figures: redraw on cat-23?) |
| 52 basemap | F | 1 | sea variants, records the basemap choice (as is) |
| 53 fitting methods | C, T, U, W, X, Y | 6 | stationarity (B9), methods, synthetic methods, in-slab 1964 vs 1905, likelihood, HG step |
| 63 context | A, B, E | 3 | rate-and-state spatial/temporal (Istanbul, as is), tectonic setting |
| set aside | 27 B (to 63), 41 G, 41 J | 3 | 27 B merges with 63 A/E; 41 G/J set aside by Pablo, 29 Nov |

Block F: 18 rows.

## Block G: CAT leftovers (now; kept versions without a use or a note)

| topic | rows | n | state |
|---|---|---|---|
| 9 b against the fit floor | F, G | 2 | no use set: competing kept versions, Pablo to pick or drop |
| 10 residuals against depth and size | E, F, G | 3 | no use set |
| 14 CSN outliers | A | 1 | no use set |
| 15 interface band | B, D | 2 | no use set |
| 17 depth sources and errors | M, O | 2 | no use set |
| 19 calibration | D, E, F, I, J, L | 6 | analysis, no note: redraw on cat-23 or keep the kept files |
| 20 class sensitivity | D | 1 | analysis, no note |
| 21 Jujuy nest | A | 1 | analysis, no note |
| 22 Liquiñe–Ofqui events | B, E | 2 | analysis, no note |
| 23 Mc(t) | D, E | 2 | analysis, no note |

Block G: 22 rows; the ten rows without a use need Pablo's pick first.

Total undated: 160 rows. Now: blocks A (28), B (11), G (22); later: C (31), D (13), E (37); any time: F (18).
