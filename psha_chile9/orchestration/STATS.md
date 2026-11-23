# STATS session

Finished briefs and reports: `orchestration/archive/STATS_1.md` (STATS_01), `STATS_2.md` (STATS_02, STATS_03), `STATS_3.md` (STATS_04: `stats-05`), `STATS_4.md` (STATS_05: `stats-06`, current fits).

## Brief STATS_06 (22 Nov): moment rates and the geodetic branch of the interface

**Goal:** `runs/stats/stats-07`: `stats-06` plus the moment rates of every interface unit against the plate budget, and the geodetic (moment-balance) branch built as parameters per unit and χ, for IF to turn into sources (porting map T7). A method brief: the construction is chosen with Pablo, on the numbers.

**Read first:** `psha_chile9/CLAUDE.md`; in `orchestration/DECISIONS.md` the Interface section (D-IF-01 to 11) and D-STA-07 to 11, D-DAT-03; QUESTIONS Q-11, Q-12, Q-13, Q-16, Q-53, Q-56; `docs/psha_chile8_reports/IF_to_FITS_geodetic_2026-11-18.md` (everything psha_chile8 found, with its references and numbers); the STATS_05 report (`orchestration/archive/STATS_4.md`); `docs/LEARNINGS.md` section Interface; psha_chile8 code `model/interface/geo_alt_2026-11-18.py`, `geo_b_2026-11-18.py`, `geo_cml_2026-11-18.py`, `drafts/geodetic/geo_lnl.py`, `fig_geodetic.py`, `fig_geodetic_ci.py`; papers `refs/rong_2014.pdf`, `metois_2016.pdf`, `cisternas_2005.pdf`.

**What changed since psha_chile8's note:** seven segments and the interface north to 15.5° S (D-IF-03; Arica 1868 now inside seg7); the source top at the western edge, so the areas are about 10 % above a 10–50 km band (edge–50 and edge–60 footprints in `data/raw/shapes/interface_footprints.geojson`, km² in D-IF-03); the final catalogue `cat-16` and the fits `stats-06` (own b per segment, cluster bootstrap); nearest neighbour as the declustered reference. The tornado row `seg_geo08` of D-IF-11 was defined on four segments.

**Tasks:**
1. Moment rates (Q-53): per unit (margin, seg1–seg7), shape (tapered, truncated), pad (0.0 / 0.2 / 0.4), full and nearest-neighbour declustered: the seismic moment rate and its ratio to the budget χ μ A v (μ 30 GPa, v 6.6 cm/yr, A the edge–50 and the edge–60 footprint, χ 0.7 / 0.8 / 0.9), with the bootstrap band; also the recurrence of Mw ≥ 9 on seg1 against Cisternas et al. (2005).
2. Port the constructions and test them against the catalogue, per unit and χ:
   - A, rates scaled to the budget (psha_chile6 practice);
   - B, corner from the moment (Rong et al. 2014, eq. 7; a and b from the catalogue), with the corner against the magnitude whose rupture fills the unit (Strasser 2010);
   - C, geodetic b (the rate at the floor kept, b solved for the moment).
   The likelihood-ratio test against the catalogue with the cluster bootstrap, not plain Poisson.
3. The Antarctic interface (D-IF-10): its geodetic parameters (χ 0.5, 1.8 cm/yr with its cited source, the area of the Antarctic plane in `runs/data/data-08`, b of seg1 of the same branch, Mmax 8.5).
4. A small trial for Q-56: the chosen construction on the nearest-neighbour declustered fit against the full fit.
5. Write `stats-07` = `stats-06` plus `fits_geodetic.csv` (per unit, χ and construction: b, rate above 5.0, corner, Mmax for the list end, in the columns of `fits.csv`) and `moment_rates.csv`, with figures: MFD panels seismic against geodetic with their bands, and the ratio table. Compare with the psha_chile8 numbers of the note.

**Decided with Pablo in the session** (one at a time: what is done now, in plain terms; a comparison figure; a small table; the recommendation in two or three sentences; his answer under "Decisions with Pablo", in his words):
- a. The construction (Q-11): A, B or C, or B on the margin and C on the segments.
- b. Margin only, or segments too: the segment fits together release about half the margin's moment (psha_chile8), so a segmented geodetic branch is the larger lever.
- c. The budget: the width (edge–50 or edge–60), v (6.6 cm/yr, or lower north of 24° S for the Andean sliver, metois_2016), χ as seismic coupling; the Kagan and Jackson (2013) value as a reference point (via Rong et al.).
- d. The 95th-percentile (a, b) branches above the plate budget (Q-16).
- e. The declustered convention for the geodetic branch (Q-56).
- f. The tornado row of D-IF-11 on seven segments.
- g. Only after a–f: the seismic / geodetic weight (Q-12; 0.5 / 0.5 now), and whether Pablo's moment-deficit idea (D-IF-01) comes back.

**Out of scope:** building the sources (IF); changes to the fits of `stats-06`, the catalogue or the shapes; paper figures (FIG).

**Time:** the likelihood tests with the cluster bootstrap may take a while; estimate before the first full run and tell Pablo; over ten minutes in the background with a log.

**Done when:** `stats-07` exists with `fits_geodetic.csv`, `moment_rates.csv` and the figures; a–g answered or listed as left to do.

**Report:** below this brief, with the headings of CLAUDE.md.
