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

## Report STATS_06 (23 Nov)

### Done
- **Moment rates (task 1, Q-53)** per unit, shape, pad, catalogue, bottom and χ, with the cluster-bootstrap band: `moment_rates.csv`.
  - Seismic moment / μAv, full catalogue, tapered, pad 0.2, edge–50 surface area:

    | Unit | Margin | seg1 | seg2 | seg3 | seg4 | seg5 | seg6 | seg7 |
    |---|---|---|---|---|---|---|---|---|
    | χ_seis | 0.56 | 0.33 | 0.46 | 0.37 | 0.28 | 0.13 | 0.21 | 0.26 |

  - Pad 0 / 0.4 on the margin: 0.44 / 0.72. Nearest neighbour, pad 0: 0.34.
  - The seven segment fits together release 0.54 of the margin fit's moment (psha_chile8: 0.49).
  - Mw ≥ 9 on seg1, seismic fit: one per 1 620 yr (band 480–20 500), against about 300 yr in cisternas_2005 p. 406.
- **Areas.** The DATA footprint km² are map areas. The budget uses the fault surface: map / cos(Slab2 dip) over the nodes in each footprint, 4–6 % more (margin edge–50 515 567 → 538 743 km²).
- **Constructions A, B, C (task 2)** ported and tested with the likelihood ratio divided by the cluster factor φ. φ is the ratio of the cluster to the event bootstrap variance of log Ṁ: 1.4–5.3 per unit.
  - A, rates scaled: rejected everywhere (LR 200–800).
  - C, geodetic b: rejected on most segments (p < 0.05). On the margin p 0.13.
  - B, corner from the moment: never rejected. But the segment corners rise 0.4–1.1 above the magnitude whose rupture fills the segment, and on seg1 a third of the resamples cannot reach χ 0.8 even with the list to Mw 10.5.
  - These results led to the rule H.
- **Rule H**, Pablo's revision of a/b, added as construction H in `src/psha9/stats/geodetic.py` and written as `stats-08`:
  - It is B (catalogue rates and b kept), with the corner capped at the larger of the fitted corner and m_fill. m_fill is the Strasser magnitude that fills the unit's edge–50 surface.
  - Where the cap binds, the rest of the budget goes into a characteristic box 0.5 wide below the cap, uniform in magnitude. The 0.5 width follows youngs_1985 p. 953–954.
  - The list ends at the larger of Mmax and the cap.
  - Test: `tests/test_geodetic.py` (5 pass).
- **Rule H per unit**, χ 0.8, edge–50:

  | Unit | Cap | Box (Mw) | One box event per (yr), χ 0.7 / 0.8 / 0.9 | Mw ≥ 8.5 since 1550, observed / H / seismic | p (LR, cluster) |
  |---|---|---|---|---|---|
  | Margin | 9.67 | 9.2–9.6 | 3 920 / 1 080 / 625 | 7.7 / 6.5 / 6.0 | 0.78 |
  | seg7 | 8.98 | 8.5–8.9 | 210 / 171 / 144 | 1.4 / 3.4 / 0.7 | 0.17 |
  | seg6 | 8.89 | 8.4–8.8 | 131 / 108 / 93 | 0.9 / 4.1 / 0.6 | 0.06 |
  | seg5 | 8.54 | 8.1–8.5 | 97 / 78 / 65 | 0 / 1.8 / 0 | 0.02 |
  | seg4 | 8.70 | 8.3–8.7 | 113 / 88 / 72 | 1.7 / 3.1 / 0.6 | 0.22 |
  | seg3 | 8.41 | 8.0–8.4 | 137 / 100 / 79 | 0 / 0.4 / 0.2 | 0.37 |
  | seg2 | 8.99 | 8.5–8.9 | 320 / 226 / 175 | 2.6 / 3.5 / 1.4 | 0.42 |
  | seg1 | 9.47 (fitted corner; m_fill 9.08) | 9.0–9.4 | 746 / 586 / 482 | 1.3 / 1.8 / 1.0 | 0.58 |
  | Seven segments summed | | | | 7.9 / 18.1 / 4.3 | Poisson P(≤ 8) 0.007 |

  - The observed counts are weighted counts (class and magnitude-error weights).
  - **Margin.** The cap binds only slightly: corner 9.67 against B's 9.75. Mw ≥ 9 comes once per 205 yr under H against 274 yr on the seismic fit.
  - **seg1 against cisternas_2005 p. 406 (about 300 yr).** Mw ≥ 9 once per 430 yr under H (seismic 1 620 yr). The box events, Mw 9.0–9.4, come once per 586 yr.
  - **seg1's cap.** The cap is seg1's fitted corner (9.47), because 1960 (Mw 9.5) is larger than the segment's median-fill magnitude 9.08.
  - **The segments overshoot the record.** Each segment alone passes or nearly passes. Seg5 and seg6 are weakest: LR p 0.02 and 0.06, and seg6 expects 4.1 Mw ≥ 8.5 since 1550 against 0.9 observed. Summed, the seven segments under H expect 18 Mw ≥ 8.5 events since 1550 against 8 in the record, complete since 1550 (D-STA-03). That is 2.3 times the record: Poisson P 0.007, roughly 0.05 with a cluster factor of 2. The margin under H expects 6.5.
- **Rule H with the Gaussian, `stats-09`** (Pablo: "OK. we keep it."; "Yes, write stats-09"):
  - Cap = the larger of the fitted corner and Strasser's direct median Mw = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1).
  - The leftover budget goes into a Gaussian on the cap: σ 0.286 (the same table), cut at ±2σ (oq-mbtk `get_dt_gaussian`).
  - The list ends at the larger of Mmax and the top of the Gaussian.
  - The record check adds Mw ≥ 7.5 since 1830.
  - χ 0.8, edge–50:

    | Unit | Cap | One characteristic event every (yr) | Mw ≥ 7.5 since 1830, obs / H | Mw ≥ 8.5 since 1550, obs / H | p (LR, cluster) |
    |---|---|---|---|---|---|
    | Margin | 9.48 | 1 140 | 31.8 / 27.0 | 7.7 / 6.4 | 1.0 |
    | seg7 | 8.98 | 583 | 3.9 / 3.9 | 1.4 / 1.5 | 1.0 |
    | seg6 | 8.89 | 378 | 4.8 / 4.3 | 0.9 / 1.8 | 1.0 |
    | seg5 | 8.38 | 127 | 2.9 / 6.9 | 0 / 1.9 | 0.07 |
    | seg4 | 8.51 | 145 | 4.2 / 7.4 | 1.7 / 2.6 | 0.30 |
    | seg3 | 8.27 | 149 | 3.4 / 6.0 | 0 / 1.0 | 0.39 |
    | seg2 | 8.99 | 812 | 7.9 / 7.5 | 2.6 / 1.9 | 1.0 |
    | seg1 | 9.47 | 1 933 | 5.0 / 4.1 | 1.3 / 1.2 | 1.0 |
    | Seven summed | | | 32.0 / 40.1 (P 0.11) | 7.9 / 11.9 (P 0.16) | |

  - χ 0.7 / 0.9, seven summed: Mw ≥ 8.5 10.4 / 13.3 (P 0.29 / 0.09); Mw ≥ 7.5 38.0 / 42.2 (P 0.19 / 0.06).
  - The moment equals the budget on every unit. No observed event lies above a list end. H fits the catalogue better than the seismic fit on five of eight units (negative LR).
  - Seg1 against the records:
    - Mw ≥ 9 once per 889 yr (cisternas_2005 p. 406: about 300 yr);
    - Mw ≥ 8.6 once per 469 yr (turbidites as quoted by pagani_etal_2021 p. 236: 292 ± 93);
    - with the box it was 430 and 301 yr. The Gaussian sits on seg1's fitted corner 9.47, so its moment goes into fewer, larger events. Pablo: "RECURRENCE problem is okay honestly".
- **Merged neighbours, trial, not used** (`trials/stats06_geodetic/merge.py`, `merge.csv`, `merge_geometry.csv`).
  - Each pair of neighbouring segments was fitted as one unit (weights added; completeness the later year of the two; area the sum) under the seismic fit and H.
  - The moment is never overshot: the segment budgets add up to the margin's. The overshoot is in the number of events: the same moment released in smaller ruptures needs more events.
  - Expected Mw ≥ 8.5 since 1550 at χ 0.8 (observed 7.9):
    - seven segments: 18.1;
    - one pair merged: 14.7 (seg7+seg6) to 18.9 (seg4+seg3);
    - every other pair merged: 14.0 (7+6, 5+4, 3+2, 1) and 15.0 (7, 6+5, 4+3, 2+1);
    - margin: 6.5.
  - Merging lowers the overshoot only a little.
- **GEM hybrid on our units, trial, not used** (`trials/stats06_geodetic/gem.py`, `gem.csv`, `gem_mfd_chi08.png`, `gem_record.png`).
  - Recipe, as pagani_etal_2021 p. 230, 235 and the GEM code (oq-mbtk `openquake/mbt/tools/mfd.py`, `get_dt_gaussian`, `merge`):
    - a truncated GR from the catalogue (nearest-neighbour declustered, as GEM, and the full catalogue);
    - a characteristic Gaussian on Mchar = 4.441 + 0.846 log10 A (strasser_etal_2010 p. 944, Table 1), σ 0.286, cut at ±2σ, carrying the whole χμAv;
    - GR below the first bin where the characteristic rate is higher, characteristic above;
    - the list cut at Mchar + 0.5σ.
  - Counts pass, χ 0.8, nearest neighbour against its own record:
    - Mw ≥ 7.5 since 1830, seven segments summed: 30 expected against 27 observed (P 0.31);
    - Mw ≥ 8.5 since 1550: 11 against 8 (P 0.24);
    - the margin is low: 19 against 27, and 5 against 8.
  - But the hybrid releases only 0.39–0.55 of the budget on the segments (0.44 summed) and 0.58 on the margin. The cut at Mchar + 0.5σ drops the upper part of the Gaussian, and the GR replaces it below the join.
  - Its largest magnitude lies below events that happened (seg1 8.9 against 1960 Mw 9.5; seg7 8.7 against 1868; seg6 8.7 against 1877; seg2 8.7 against 1730, 1751 and 2010; margin 9.4 against 1960), so the likelihood is zero on five of eight units. GEM's own Nazca table has the same gap (segment 1: Mchar 9.17, Mmax observed 9.60, p. 236).
  - So the GEM counts pass because about half the budget is not released, not because of a better shape.
- **Time-dependent moment deficit, trial, not used** (`trials/stats06_geodetic/deficit.py`, `deficit.csv`, `deficit_test.csv`, `deficit_sawtooth.png`).
  - Formulation:
    - Deficit D(t) = χμAv (t − t0) − Σ M0 of the unit's interface events since t0, where t0 is the first great event since 1550 (great: Mw ≥ Mc − 0.5).
    - Mc is the cap of H (Strasser Mw(A) or the fitted corner).
    - Clock τ = D / χμAv.
    - Renewal of the characteristic event with mean T = M0(Mc) / χμAv, Brownian passage time, α 0.3 / 0.5 / 0.7.
    - Conditional 50-yr probability against Poisson with the same T.
    - Retrospective test: log-likelihood of the great-event times on the load clock against Poisson.
  - References, read:
    - nishenko_1985 p. 3592: time-predictable recurrence; normal recurrence with σ 15–25 % of T; conditional probabilities against Poisson for the Chilean segments.
    - poulos_2019 p. 66: declustered Chilean mainshocks only partly Poisson, with inter-event times close to exponential.
  - Not read: Shimazaki and Nakata 1980; Matthews, Ellsworth and Reasenberg 2002 (BPT); Field et al. 2015 (UCERF3-TD); Michel et al. 2023 and Rollins et al. 2024 (northern Chile deficit since 1877 ≈ Mw 8.6, from search abstracts only).
  - Results, χ 0.8, α 0.5:
    - Δ ln L (BPT − Poisson): margin −16; seg2 −699; the other segments −1.2 to +1.4, with 0–1 great events after t0 each.
    - Seg2: 1751 (Mw 9.0) came 21 yr after 1730 (Mw 9.0), both assigned whole to seg2, so the deficit goes negative and 2010 happens on a negative deficit.
    - Deficit before each great event / its moment: 0.09–1.5. Time-predictable recurrence would put it near 1.
    - Deficit now: seg6 Mw 8.76 (northern Chile, since 1877; the search abstracts give ≈ 8.6); seg4 Mw 8.7, above its cap 8.51 (1922 released half of it).
    - 50-yr probability, BPT / Poisson: seg4 0.83 / 0.54; seg5 0.79 / 0.58; seg3 0.76 / 0.61; seg6 0.35 / 0.23; seg7 0.03 / 0.17; seg1 0.00 / 0.06; seg2 0.00 / 0.19.
  - Limits: historical events are assigned whole to one segment, not by rupture extent (1730 spans about 28.6–36.4° S), and great events below Mw 8.5 are complete only from 1830.
- **Antarctic interface (task 3).**
  - Area: the plane in `data-08` is 66 065 km² on its surface (57 800 on the map, D-IF-10).
  - Velocity: PB2002 AN–SA (bird_2002 p. 6, Table 1) gives 1.86 cm/yr, 1.82 trench-normal, against the 1.8 cm/yr of D-IF-10.
  - Parameters: χ 0.5, Mmax 8.5, b 0.907 from seg1, Kagan corner 8.27. The rate above Mw 5 is 2.95/yr from the budget; Mw ≥ 8 once per 250 yr. The rows are in `fits_geodetic.csv`, unit `antarctic`.
- **Q-56 trial (task 4)**, trial, not used (`trials/stats06_geodetic/q56.py`, `q56.csv`).
  - On the nearest-neighbour fit, B needs larger corners: seg6 10.7, and seg1 cannot be reached. Under H the box grows by the same amount.
  - The margin seismic Ṁ is 0.34 of μAv under nn at pad 0, against 0.44 on the full catalogue.
- **Comparison with psha_chile8** (IF note of 18 Nov):
  - χ_seis on the margin is 0.69 → 0.56. The causes are areas about 10 % larger (edge–50, surface), the interface to 15.5° S and cat-16.
  - B's corner on the margin is 9.59 → 9.75, and C's b is 0.924 → 0.918.
  - Mw ≥ 9 on the south segment is 2 220 → 1 620 yr on the seismic fit.
  - The segments-to-margin moment is 0.49 → 0.54.
- **References for the rule.**
  - youngs_1985 p. 953–954, read: the box is 0.5 wide below the upper magnitude, the exponential part ends at the box, and the box density is tied to the exponential density one unit lower. Our box takes its rate from the remaining budget instead.
  - The GEM hybrid for subduction interfaces, read in the GEM model documentation. Sources: Philippines (PHL), App. C.3, PDF p. 16; Pacific Islands (PAC, Johnson, Pagani and Styron), App. H.3, PDF p. 25.
    - A characteristic earthquake per interface segment, with its magnitude from the segment area (Strasser 2010, Allen and Hayes 2017 or Thingbaijam and Mai 2017).
    - Its rate is the time needed to accumulate its slip from convergence and coupling.
    - It is joined to the seismicity GR at the intersection: GR below, characteristic above. It is used per segment.
    - Ours differs in one point: the GR moment is kept and only the remainder goes into the box, so the total meets the budget.
  - pagani_etal_2021 (Pagani, Johnson and Garcia Pelaez, Geol. Soc. Spec. Publ. 501, 225–244, online 2020), read: the GEM method, applied to the Nazca interface in eight segments.
    - p. 230: per segment, a GR fitted to the declustered seismicity (Weichert), plus a characteristic part following a double-truncated Gaussian around a median Mchar from the segment area (Strasser 2010, Allen and Hayes 2017 or Thingbaijam 2017). Its moment rate comes from area, convergence, μ 32 GPa and coupling (Scholz and Campos 2012, Heuret 2011). The hybrid takes the higher rate of the two in each bin; Mmax comes from the characteristic part. They call it conceptually similar to youngs_1985.
    - p. 235: lists run from Mw 6.0 to Mchar + 0.5σ, with σ the standard deviation of the scaling relation (Thingbaijam). That σ is the width of their characteristic part.
    - p. 236, Table 3, segment 1 (southern Chile, 1960 and 2010): Mchar 9.17, 68 mm/yr, coupling 0.80. Checked against lake turbidites (Moernaut et al. 2018, not read): 292 ± 93 yr for Mw ≥ 8.6. The stacked segment MFDs match the historical MFD up to Mw 8.0; nothing is shown above it.
    - Our seg1 against the same numbers, as quoted by pagani_etal_2021 (Moernaut not read; their segment 1 is not exactly ours): under H at χ 0.7 / 0.8 / 0.9, Mw ≥ 8.6 once per 338 / 301 / 271 yr, against 292 ± 93 (seismic fit 619 yr); Mw ≥ 7.7 once per 81 / 79 / 76 yr, against 139 ± 69 (seismic 91 yr).
    - Differences from H: their characteristic part gets the whole budget and the higher bin wins, so the total moment is not held to the budget; ours keeps the GR moment and puts only the rest in the box. Their width is the scaling σ; ours is the 0.5 of youngs_1985.
  - Not read:
    - Marinière et al. 2021, BSSA (moment-balanced GR on Colombia–Ecuador; the PDF was too large to fetch);
    - Kagan, Jackson and Geller 2012, SRL (the case against the characteristic model).

### Outputs (run ids, paths)
- `runs/stats/stats-07`: stats-06 plus `moment_rates.csv` and `fits_geodetic.csv` with A, B, C (the first pass, before rule H).
- `runs/stats/stats-08`: the same plus H with the 0.5 box (superseded).
- `runs/stats/stats-09`: the same with H as the Gaussian: the run for IF. Columns `cap`, `char` (yearly rate of the characteristic part), `T_char`, and the record check `n75`/`n85`/`n90` observed and expected. Log `runs/stats/stats-09.log`.
  - `fits_geodetic.csv`: per unit, construction, shape, bottom and χ: b, rate above 5.0, corner, Mmax, list_end, cap, box (yearly rate of the box, spread evenly over its five 0.1 bins), the record check (n85/n90 observed and expected), LR and p_cluster; plus the Antarctic rows.
  - `moment_rates.csv`, `run.yaml` (areas map / surface, φ, PB2002 rates).
  - Log: `runs/stats/stats-08.log`.
- Code and config: `src/psha9/stats/geodetic.py` (entry `python -m psha9.stats.geodetic`); `config/stats.yaml` section `geodetic` (run: stats-08); `tests/test_geodetic.py`.
- Trials, not used: `trials/stats06_geodetic/` (q56, fig_item_b, fig_record, quick).

### Figures to look at
- `runs/stats/stats-09/figs/geodetic_H_mfd_chi08.png`: rule H with the Gaussian against the seismic fit, with 95 % bands and the cap, per unit; the last panel is the margin against the seven segments summed. Compare with `geodetic_mfd_chi08.png` (A, B, C).
- `trials/stats06_geodetic/segments_map.png`: map of the seven segments with names, limits, cities and the interface Mw ≥ 8.5 since 1550.
- `trials/stats06_geodetic/record_m85.png`: Mw ≥ 8.5 since 1550, observed against the seismic fit and H per unit and summed.
- `runs/stats/stats-08/figs/moment_ratio.png`: χ_seis per unit, every pad, shape and catalogue.
- `trials/stats06_geodetic/item_b_margin_segments.png`: B, margin against segments.

### Decisions with Pablo
- a: "use B. keep going"
- a/b revised: "the geodetic branch is an alternative, physics-informed branch (the moment budget and the rupture size constrain a statistical magnitude distribution), on both geometries (margin and seven segments) with one rule: Keep the catalogue rates below the largest events (B). Cap the corner at the magnitude whose rupture fills the unit. Where the cap binds, put the remaining budget into a characteristic bump at the cap magnitude (Youngs & Coppersmith 1985). Report per unit: the cap, the bump's recurrence, and the check against the historical record (complete for M ≥ 8.5 since 1550) and against Cisternas et al. (2005) for seg1. Keep seg_geo08 dropped. Then c–g as agreed: defaults yourself under "Defaults taken", ask me only what matters."
- f: `seg_geo08` stays dropped (above).
- Characteristic part (after the GEM trial, asked "Adopt rule H with GEM's Gaussian (σ 0.286, ±2σ) instead of the box?"): "OK. we keep it."
- On merging segments: "Ok, keep the previous segments."
- On the record check: "RECURRENCE problem is okay honestly, likely to the short catalog compared to the process. Im just worried of moment overshoot."
- Out of scope: the Andean sliver correction ("completely out of the scope") and the seismic / geodetic weight ("The decision was to keep both, until otherwise").

### Defaults taken
- **Cap.** The cap is the larger of m_fill and the fitted corner, so the cap never lowers a fitted corner. This binds on seg1, seg2, seg6 and seg7, whose fitted corners lie above m_fill; on seg1 it reflects 1960.
- **Box.** 0.5 wide below the cap, uniform in magnitude (youngs_1985 p. 954). Its rate is the remaining budget over the box's mean moment.
- **c, budget.** μ 30 GPa; v 6.6 cm/yr everywhere; χ 0.7 / 0.8 / 0.9; edge–50 surface area (edge–60 rows kept in the csv).
  - Kagan–Jackson as a reference only: their budget (via rong_2014 p. 2363, χ 0.85, μ 30 GPa, W 100 km) is 0.71 of ours at χ 0.8 on the margin (W = A / L = 149 km, L 3 620 km). It equals about χ 0.57 on our area. Our margin seismic fit releases 0.98 of it.
- **d, Q-16.** No clipping of seismic branches above the budget. At χ 0.8 only seg1's 95th percentile is above it (1.37 times the budget; 12 % of resamples). It is the cluster spread of 1960, and the geodetic branch carries the budget anyway.
- **e, Q-56.** The geodetic branch is built on the full catalogue (D-STA-07, χ μ A v counts all slip). Nearest neighbour stays a tornado row of the seismic branch.
- **g, weight.** Seismic / geodetic stays 0.5 / 0.5 (decided: keep both). The box is the moment-deficit idea of D-IF-01 in its referenced form: the deficit goes into the largest events, at the size the unit can hold.

### Questions for Pablo
None open. The overshoot of the box version (question 1 before) is settled by the Gaussian, `stats-09`: seven segments summed 11.9 against 7.9 Mw ≥ 8.5 since 1550 (P 0.16).

### Requests for other sessions
- **IF:**
  - Read `runs/stats/stats-09/fits_geodetic.csv`, construction H, taper, bottom 50, χ 0.7 / 0.8 / 0.9.
  - The tapered GR (b, rate_mlo, corner) runs to `list_end`, with the tail lumped into the last bin.
  - Add `char` per year spread over the 0.1 bins whose centres lie within `cap` ± 2 × 0.286, with weights from a normal pdf on `cap`, σ 0.286, summing to 1 (`geodetic.gauss`; config `mw_area`).
  - The Antarctic rows are unit `antarctic`.
  - Drop `seg_geo08` from D-IF-11.
- **DATA:** label the footprint km² as map areas, or add the surface areas. The Antarctic plane is 66 065 km² on its surface, against the 57 800 km² of D-IF-10.
- **Orchestrator:**
  - D-IF-10: the velocity source is PB2002 (bird_2002 p. 6), 1.86 cm/yr.
  - Add to `docs/REFERENCES.md`: strasser_etal_2010 (read, p. 944 Table 1); pagani_etal_2021 (read; published online 2020); as not read: Moernaut et al. 2018; Marinière et al. 2021; Kagan, Jackson and Geller 2012; Kagan and Jackson 2013; Scholz and Campos 2012.
  - Add the GEM PHL and PAC model documentation (read) if Pablo wants them in `refs/`.

### Learnings (proposed lines)
- Interface: a moment-balanced branch per segment must be checked against the summed record of large events. Each segment can pass alone while the sum fails.
- Interface: budget areas on the fault surface (map / cos dip) are 4–6 % above the footprint map areas.
- Interface: the magnitude a unit's area holds comes from Strasser's Mw(A) regression (p. 944), not the inverted log A(Mw), which puts it 0.2–0.4 higher.
- Interface: GEM's hybrid as published (whole budget in the characteristic part, higher bin wins, list cut at Mchar + 0.5σ) releases only 40–60 % of χμAv and can end below observed events. Keep the GR moment and put only the rest in the characteristic part.

### Left to do
- IF builds the geodetic sources from `stats-09`.
