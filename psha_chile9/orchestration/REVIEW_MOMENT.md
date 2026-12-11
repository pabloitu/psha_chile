# REVIEW_MOMENT: the moment-constrained interface model against GEM's hybrid (Q-102)

Brief: `orchestration/REVIEW.md`, Phase 2, "REVIEW_MOMENT" (11 Dec). New session. Everything here is a trial in `trials/review2/moment/`; no code, config or run of the model was changed.

## Report REVIEW_03 MOMENT (11 Dec)

### Done

**The result in five lines.**
- GEM's hybrid as the paper's text describes it, on our margin with Strasser, is the seismic fit cut at Mw 9.4. It ends below 1960 (Mw 9.5), releases 63 % of the budget (the seismic fit: 71 %), and gives the hazard of the seismic branch within 0.7 %.
- The paper is not clear on the upper end: the text says Mchar + 0.5σ (pagani_etal_2021 p. 235), its Fig. 6 (p. 237) looks like Mchar + 2σ. With the whole Gaussian the list goes to Mw 10.0 and holds 128 % of the budget.
- The script that builds GEM's hybrid is not in oq-mbtk. It holds the Gaussian and a join, and neither is called anywhere.
- GEM's rule for the characteristic magnitude is Strasser's Mw on area, 9.29, on the meshed fault surface. The fitted corner (9.48) has no part in it; 9.67 answers another question.
- Replacing the as-built list by GEM's as written lowers the interface tree by 4.7–5.3 % at the five sites (PGA 475 yr); about 2–4 % of the total (estimate).

**1. What GEM does, as read.**

The paper (pagani_etal_2021, pages opened):
- p. 230: a Gutenberg–Richter list from the catalogue (Weichert), cut at the largest observed magnitude + 0.5; a "double-truncated Gaussian" on the median magnitude of the segment's area; its moment rate from the area of the complex fault surface, the convergence rate, a shear modulus of 32 GPa and a coupling coefficient; the scaling relation chosen among Strasser (2010), Allen and Hayes (2017) and Thingbaijam (2017); the hybrid takes "the higher occurrence rate of the two models for each bin"; the maximum magnitude comes from the Gaussian.
- p. 231: palaeoseismic and historical recurrence validate the list; they do not change it.
- p. 235: the list runs from Mw 6.0 to Mchar + 0.5σ in 0.1 bins; Mchar from Thingbaijam (2017), σ "its associated standard deviation".
- p. 236, Table 3 (read for the parameters): Chile is segments 1 and 2: Mchar 9.17 and 8.99, convergence 68 and 79 mm/yr, coupling 0.80 and 0.95.
- p. 237, Fig. 6 (read for the truncation): the Gaussian of segment 1 runs from about Mw 8.6 to about 9.75, read off the plot. That is about Mchar ± 0.58, far above Mchar + 0.5σ for any σ of the three relations. The text and the figure disagree, or the figure is not the published list.
- Not in the paper: the lower truncation of the Gaussian, and whether its rate is set before or after the cut at + 0.5σ.

oq-mbtk (Pablo's checkout at `/data/PyCharmProjects/oq-mbtk-test/oq-mbtk`, read only):
- `openquake/mbt/tools/mfd.py:get_dt_gaussian(mag, std, std_factor=2, mwdt=0.1)`: a Gaussian cut at ± 2σ by default, widened by one bin on each side; the weights are the density at the bin centres, scaled to sum 1. It has no one-sided cut.
- `mfd.py:merge(mfdexp, mfdchar)`: lines the two lists up at their top end and takes the Gaussian from the first bin where it is higher, for every bin above. On our margin this equals "the higher rate per bin".
- Neither function is called anywhere in the checkout. The step that sets the Gaussian's rate from the moment and cuts the list at + 0.5σ is not there, so that part of GEM's recipe is the paper's text alone.
- `openquake/mbi/sub/mmax_int_from_area.py`: the magnitude from the area. Area: `ComplexFaultSurface.from_fault_data(edges, 10.).get_area()`, the meshed 3-D surface. Magnitude: `msr.get_median_mag(area)` + ε σ. For Strasser that is Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1, opened); for Thingbaijam OpenQuake inverts the one relation (orthogonal regression; thingbaijam_etal_2017 Table 1, opened).

**2. Dry test: the lists** (`hybrid.py`; margin, `stats-13`; budget 8.53 × 10²⁰ N m/yr = 0.8 × 30 GPa × 538 743 km² × 6.6 cm/yr).

The as-built list of `if-08` is reproduced exactly (moment ratio 1.0).

| List | Gaussian on Mw | List ends | Moment / budget | Mw ≥ 9 every | Mw ≥ 7.5 since 1830 | Mw ≥ 8.5 since 1550 | Mw ≥ 9 since 1550 |
|---|---|---|---|---|---|---|---|
| Observed | | | | | 32.3 | 8.3 | 3.3 |
| Seismic fit | – | 9.7 | 0.71 | 270 yr | 26.8 | 6.1 | 1.8 |
| Moment-constrained, as built (`if-08`) | 9.48 | 9.7 | 1.00 | 188 yr | 27.6 | 6.8 | 2.5 |
| GEM hybrid as written (Strasser, to + 0.5σ) | 9.29 | 9.4 | 0.63 | 253 yr | 27.0 | 6.2 | 1.9 |
| GEM hybrid, whole Gaussian (± 2σ) | 9.29 | 10.0 | 1.28 | 180 yr | 27.7 | 6.9 | 2.7 |
| GEM hybrid on 9.67 (Strasser inverted, σ 0.32) | 9.67 | 9.8 | 0.83 | 257 yr | 26.9 | 6.1 | 1.9 |
| GEM hybrid, Thingbaijam (GEM's own relation) | 9.51 | 9.5 | 0.81 | 224 yr | 27.2 | 6.4 | 2.1 |
| As built, cap 9.29 (corner lowered to it) | 9.29 | 9.7 | 1.00 | 136 yr | 29.0 | 8.2 | 3.5 |
| As built, cap 9.67 | 9.67 | 9.8 | 1.00 | 230 yr | 27.1 | 6.3 | 2.1 |
| Fitted line untouched, rest of the budget on 9.29 | 9.29 | 9.7 | 1.00 | 153 yr | 28.4 | 7.6 | 3.1 |

- No list fails the record check (smallest Poisson probability 0.18).
- In GEM's hybrid the Gaussian carries the whole budget (one event per 177 yr if it stood alone) but wins only from the bin Mw 9.2 up: below, the catalogue line is higher. Cut at 9.4, three bins of it remain.
- Over Mw 9.2–9.6 the as-built list and GEM's Gaussian nearly coincide (figure). The two lists differ in where they end and in the total moment.
- Variants that change nothing: `merge` in place of the higher rate per bin (identical); the list from Mw 6.0 (moment − 0.7 %); GEM's cut Gutenberg–Richter shape in place of our tapered one (0.62); μ 32 GPa (0.65 of our budget).
- This repeats TRIED_AND_DROPPED #48 (23 Nov: 0.58 of the budget on the margin, list to 9.4) on the present base with Strasser. The result stands.

**3. Dry test: the interface hazard** (`hazard.py`; one OpenQuake job, calc 785, local, 28 min; 25 sites; the tornado settings: Mmin 5.5, both scaling relations at 0.5, the model's interface GMMs). The seismic and as-built lists are the files of `if-08`; they reproduce `haz-08`'s row within 0.23 % (another machine).

Interface alone, PGA 475 yr, g, and the change against the as-built list:

| Site | Seismic | As built | GEM as written | GEM whole Gaussian | GEM on 9.67 | As built, cap 9.29 | As built, cap 9.67 |
|---|---|---|---|---|---|---|---|
| Huasco coast | 1.170 | 1.287 | 1.175 (−8.7 %) | 1.325 (+3.0) | 1.189 (−7.6) | 1.368 (+6.3) | 1.233 (−4.2) |
| Fray Jorge coast | 1.086 | 1.199 | 1.091 (−9.0) | 1.238 (+3.3) | 1.104 (−7.9) | 1.276 (+6.4) | 1.144 (−4.5) |
| La Serena | 0.730 | 0.816 | 0.733 (−10.1) | 0.844 (+3.5) | 0.744 (−8.8) | 0.872 (+6.9) | 0.775 (−5.0) |
| Antofagasta | 0.892 | 0.982 | 0.887 (−9.7) | 1.012 (+3.1) | 0.907 (−7.6) | 1.034 (+5.4) | 0.940 (−4.3) |
| Concepción | 0.829 | 0.909 | 0.823 (−9.4) | 0.937 (+3.2) | 0.843 (−7.2) | 0.953 (+4.8) | 0.873 (−3.9) |

The interface tree read as 0.5 seismic + 0.5 list (the seismic half at its fit only), change against the tree with the as-built list, PGA 475 yr:

| Site | GEM as written | GEM whole Gaussian | GEM on 9.67 | As built, cap 9.29 | As built, cap 9.67 |
|---|---|---|---|---|---|
| Huasco coast | −4.7 % | +1.6 | −4.1 | +3.4 | −2.4 |
| Fray Jorge coast | −4.7 | +1.7 | −4.1 | +3.6 | −2.3 |
| La Serena | −5.3 | +2.0 | −4.6 | +4.0 | −2.6 |
| Antofagasta | −5.0 | +1.6 | −4.0 | +3.0 | −2.2 |
| Concepción | −4.9 | +1.6 | −3.8 | +2.6 | −2.0 |
| 25 sites, range | −6.4 to 0 | 0 to +2.4 | −5.4 to 0 | 0 to +4.6 | −3.0 to +0.2 |

- GEM as written is the seismic branch: within 0.7 % of it at the five sites (PGA 475 yr).
- At 2475 yr the tree changes by −4.9 to −5.8 % with GEM as written; SA(1.0) at 475 yr by −5.7 to −6.4 %.
- On the total (all tectonic settings), an estimate from `haz-08`'s ratio of total to interface change at each site, not computed: GEM as written about −2.9 % at Huasco coast, −2.8 % at Fray Jorge coast, −1.8 % at La Serena, −3.6 % at Antofagasta, −4.4 % at Concepción.
- The list from Mw 6.0 in place of 5.5 changes nothing (0.03 %).

The list "fitted line untouched, rest of the budget on 9.29" (a second job at Pablo's request, calc 786, 7 min, the same settings), PGA 475 yr:

| Site | As built, g | Gaussian on 9.29, g | Branch alone | Interface tree |
|---|---|---|---|---|
| Huasco coast | 1.287 | 1.332 | +3.5 % | +1.9 % |
| Fray Jorge coast | 1.199 | 1.242 | +3.7 | +2.0 |
| La Serena | 0.816 | 0.847 | +3.8 | +2.2 |
| Antofagasta | 0.982 | 1.011 | +2.9 | +1.6 |
| Concepción | 0.909 | 0.932 | +2.5 | +1.3 |

Over the 25 sites the tree changes by 0 to +2.5 % (PGA 475 yr), 0 to +1.7 % at 2475 yr, 0 to +2.6 % for SA(1.0) at 475 yr.

**4. The cap and the budget area.**
- Three values for the margin's 538 743 km²: Strasser's Mw on area 9.29; the same paper's area on Mw inverted 9.67; the fitted corner 9.48.
- GEM's rule implies 9.29: `get_median_mag(area)` is the Mw-on-area regression (σ 0.286).
- 9.67 is the magnitude whose median rupture area equals the margin. OpenQuake uses that direction to place ruptures; it is not GEM's characteristic magnitude.
- 9.48 is ours (D-IF-13). It happens to lie midway between the two directions of Strasser (9.29 and 9.67) and near Thingbaijam's orthogonal fit (9.51).
- What each gives under the as-built rule, interface branch alone, PGA 475 yr at the five sites: 9.29 +4.8 to +6.9 %; 9.48 the model; 9.67 −3.9 to −5.0 %. In the record check 9.29 is closest (8.2 against 8.3 observed at Mw ≥ 8.5; 3.5 against 3.3 at Mw ≥ 9).
- The budget area: GEM uses the meshed surface of the complex fault (p. 230; `mmax_int_from_area.py`), so a 3-D surface as ours, not the map area. Ours (map area / cos dip, 538 743 km²) is 1.1 % above the mesh of `if-08` (532 944 km²). Nothing to change.
- GEM's shear modulus is 32 GPa (p. 230), ours 30: + 6.7 % on the budget.

**5. Recommendation** (no change made).
- Keep the moment-constrained list as built, and describe it as GEM's hybrid with the budget conserved: the same parts (catalogue line, Gaussian from Strasser's area relation with its σ, + 0.5σ of the paper, − 2σ of GEM's function), with two stated differences: the Gaussian holds only what the catalogue line does not release, and the list runs to Mmax so it includes 1960.
- GEM's hybrid as written goes in the tornado as a row (and the whole-Gaussian reading beside it), not in the tree: it stops below 1960, it is not tied to the budget, and in the tree it would be a second copy of the seismic branch.
- The Gaussian's centre stays on the fitted corner (9.48). A first recommendation for 9.29 is withdrawn (in the session, after Pablo's question on the whole margin): GEM applies its area rule to segments (9.17 for its southern Chile segment, Table 3), never to a whole margin, so 9.29 on our single source is not GEM's value. The corner follows from the largest observed event (Mmax = 1960 + the pad), so the missing moment already sits in events of Valdivia's size. 9.29 is a sensitivity: +1.3 to +2.2 % on the interface tree.
- Strasser on Valdivia's extent cannot be the limit: on our southern unit (37–45° S, 143 800 km²) it gives Mw 8.80 (9.07 inverted), below 1960 itself; and the budget in events of that size is the segment route that the record did not support (D-IF-03). Not computed here.
- Where the whole margin shows is the rupture size OpenQuake draws at the top of the list, in both rate models: by Strasser's median a Mw 9.5 takes about 370 000 km² (about 2 300 km of the margin) and Mw 9.67 all of it (arithmetic, not a run). The levers there are the scaling relation and the pad, not the Gaussian.

### Outputs (run ids, paths)
All trial, not used by the pipeline, in `trials/review2/moment/`:
- `hybrid.py`: the lists, the record checks, the figures; with `job`, the source files and the job folder.
- `hazard.py`: reads the job; `run.sh`: starts it.
- `summary.csv` (one row per list), `lists.csv` (rates per bin), `hazard.csv` (25 sites, three IMTs, 475 and 2475 yr).
- `nrml/` (14 source files), `job/` and `job_929/` (the OpenQuake jobs, `oq.log`); calcs 785 and 786 on this machine, `~/oqdata/calc_785.hdf5`, `calc_786.hdf5`.
- Read: `runs/stats/stats-13`, `runs/interface/if-08`, `runs/hazard/haz-08/tables/tornado.csv`.

### Figures to look at (paths, and what to compare with)
- `trials/review2/moment/mfd_three.png`: seismic fit, as built, GEM as written and with the whole Gaussian; cumulative, and per bin at the upper end. Compare with `runs/stats/stats-13/figs/geodetic_H_mfd_chi08.png`.
- `trials/review2/moment/mfd_929.png`: seismic fit, as built (Gaussian on 9.48) and the Gaussian on 9.29, each Gaussian alone dotted.
- `trials/review2/moment/lists.png`: the same with the cap variants.

### Decisions with Pablo (in his words)
- **The interface stays as it is** (Pablo, 11 Dec, after the two jobs and the figures; asked "we leave the interface as is?" and told what that means): "leave as is, write it in the report". So: the rate model seismic / moment-constrained 0.5 / 0.5, the moment-constrained list as built (`if-08`: the Gaussian on the fitted corner, Mw 9.48, cut 2σ below and 0.5σ above, holding the part of the budget the fitted line does not release); GEM's hybrid as written does not replace it. This answers questions 1 and 2 and closes Q-102. No code, config or run changes.
- Earlier in the session: "write the report when it finishes. And then we discuss the implicances here. I would love to see the resulting MFD, in contrast to the old one and the seismic one". The figure was sent.
- "run the 9.29 job and show me the MFD": done (`job_929`, `mfd_929.png`).
- On the area: "Why is the mmax by strasser by the full margin? Do you think we should somehow limit that value to the extent of Valdivia? We are really going crazy with putting the whole margin as the limit". Answered in the session (Recommendation, last three points); open as question 3.

### Defaults taken
- oq-mbtk read from the checkout found on this machine (`/data/PyCharmProjects/oq-mbtk-test/oq-mbtk`); nothing downloaded or installed; its two functions loaded by file path.
- Pages 236–237 of pagani_etal_2021 read beyond the brief's 229–235: Table 3 and Fig. 6 were needed for the truncation.
- GEM's Gaussian put on our bins (centres x.x0) by a half-bin shift of its own function.
- The catalogue line of the hybrid: the tapered fit of `stats-13` on the full catalogue (the model's); GEM's own is a cut line on a declustered catalogue (that version: TRIED_AND_DROPPED #48).
- Our μ, convergence, coupling 0.8 and area for every list; GEM's 32 GPa as a variant.
- "To Mchar + 0.5σ" read as the bin that holds it, as `interface/mfd.py:rule_h` does.
- σ of the inverted Strasser relation in Mw: 0.304 / 0.952 = 0.319.
- The job: local, 25 sites, 16 source paths in one job, the tornado settings.
- The record check as `interface/mfd.py:record`, with Mw ≥ 9 added.
- The total-hazard change given as an estimate from `haz-08`, not computed.

### Questions for Pablo
Questions 1 and 2 are answered (Pablo, 11 Dec: "leave as is"): 1 (a), and 9.48. Question 3 is open.

1. **The second rate model of the interface tree.** (a) the as-built list, described as GEM's hybrid with the budget conserved, GEM as written a tornado row; (b) GEM's hybrid as written in the tree: the interface drops 4.7–5.3 % at the five sites, the branch equals the seismic one and ends below 1960; (c) the seismic fits alone, the budget reported as a check (the fit releases 71 % of it). Recommendation: (a).
2. **The centre of the Gaussian.** 9.48 (the fitted corner) or 9.29 (Strasser's Mw on the whole margin's area). Recommendation: 9.48, as built, stated as our choice: the missing moment in events of the size of the largest observed one. 9.29 raises the interface tree by 1.3–2.2 % at the five sites; it can be a tornado row.
3. **The rupture sizes at the top of the list** (Pablo: "We are really going crazy with putting the whole margin as the limit"). With Strasser, a Mw 9.5 rupture is about 2 300 km long on our margin. Is that to be limited (the pad, the scaling relation, a largest rupture length), or stated as it is? Recommendation: measure first what the bins above Mw 9.5 add to the hazard (they come once per 830–1 700 yr); no change before that.

### Requests for other sessions
- METHODS_03 (`docs/methods/INTERFACE.md`) and the orchestrator (D-IF-01, D-IF-13, the review block of DECISIONS):
  - σ "its associated standard deviation" and the + 0.5σ end are pagani_etal_2021 p. 235, not p. 230;
  - the ± 2σ is the default of oq-mbtk's `get_dt_gaussian`, not in the paper: the − 2σ cut is GEM's code default, not ours alone;
  - the paper's text and its Fig. 6 disagree on the upper end;
  - GEM's shear modulus is 32 GPa.
- Orchestrator: Q-102 closed by Pablo's decision above; the wording "GEM's hybrid with the budget conserved, with its two stated differences" for the notes and the paper was part of what he was told "as is" means.
- REVIEW_MODEL / REVIEW_03 HAZ, optional and not decided by Pablo: tornado rows "GEM's hybrid as written" (and one with the whole Gaussian) and "Gaussian on 9.29" against the moment-constrained branch; sizes measured here at the five sites, PGA 475 yr: −8.7 to −10.1 %, +3.0 to +3.5 % and +2.5 to +3.8 % on that branch. They can be cited from this trial without a new run.
- Pablo: GEM's published South America interface source files would settle text against figure; they are not in the project. The script that builds the hybrid is not in oq-mbtk.

### Learnings (proposed lines)
- GEM's hybrid does not conserve the plate budget: on our margin 63 % as written, 128 % with the whole Gaussian.
- oq-mbtk holds the Gaussian (`get_dt_gaussian`, ± 2σ) and a join (`merge`) but not the script that builds the hybrid; `mbi/sub/mmax_int_from_area.py` is GEM's rule for the characteristic magnitude (meshed area, Mw on area).
- pagani_etal_2021: the text (p. 235, + 0.5σ) and Fig. 6 (p. 237) disagree on the upper end of the interface lists.
- An interface row job of 16 source paths and 25 sites takes 28 min on this machine, 12 of them before the hazard stage.

### Left to do
- Nothing for the brief.
- Question 3 (the rupture sizes above Mw 9.5) is open; if Pablo wants it measured: one job with the lists cut at Mw 9.5. It can wait until after the final run.
