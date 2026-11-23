# STATS session

Finished briefs and reports: `orchestration/archive/STATS_1.md` (STATS_01), `STATS_2.md` (STATS_02, STATS_03), `STATS_3.md` (STATS_04: `stats-05`).

## Brief STATS_05 (22 Nov): the fits on the final catalogue

**Goal:** `runs/stats/stats-06`: `stats-05` run again on the final catalogue `runs/catalog/cat-16` (classes on the build `cat-15`) and `runs/data/data-08`, same settings and code. A change for STATS only in its input: the weights are no longer rounded. Then the comparison with `stats-05`.

**Read first:** `psha_chile9/CLAUDE.md`; the STATS_04 report (`orchestration/archive/STATS_3.md`); in `orchestration/DECISIONS.md` D-CAT-01, D-CAT-14, D-CLS-05.

**What changed upstream (`cat-16` against `cat-08`):**
- Weights as computed, no rounding (D-CLS-05; `classify.hard` 1.0, which `stats/depth.py` also reads): forearc crustal N(≥ 5) about +16 %.
- Reported depth errors, at least 5 km (D-CAT-14); a reported σ above 20 km makes a depth low quality (1 320 depths changed source, 93 of Mw ≥ 4.5).
- 1918 Copiapó (Mw 7.8) at the ISC-GEM epicentre (it now counts in seg4); Acarí 2013 interface (literature).
- Mw ≥ 4.5: interface 4 972.6, in-slab 8 793.8, crustal 1 292.7, outer rise 688.0 (`cat-08`: 5 105, 8 738, 1 217, 687).

**Tasks:**
1. `config/stats.yaml`: `catalog: runs/catalog/cat-16` by name. Nothing else changes.
2. Run `stats-06` with the three entry points (fits, extend, planes), all check figures.
3. Compare with `stats-05` per unit: rate above 5.0, b, Mmax, N(≥ 7), the large-event checks, the declustered fits, the planes and the depth fractions; the reason for each change larger than the bootstrap spread (rounding, depth σ, 1918, Acarí).

**Decided with Pablo in the session:** only what moves more than the spread, one item at a time (what changed, a comparison figure, a small table, the recommendation). If nothing does, nothing to decide.

**Out of scope:** the moment rates and the geodetic construction (STATS_06, next); changes to the catalogue, the shapes or the method.

**Time:** about 15 minutes (`stats-05`: 12.5 min fits and extend, 2.5 min planes); in the background with a log.

**Done when:** `stats-06` exists with its check figures and the comparison.

**Report:** below this brief, with the headings of CLAUDE.md.

## Report STATS_05 (22 Nov)

### Done
- `config/stats.yaml`: `catalog: runs/catalog/cat-16`; run names set to `stats-06` (run, extend base and run, planes run and stats_in). Nothing else changed; no code changed.
- Ran `stats-06` with the three entry points, 15 min, the same as the estimate.
- Compared with `stats-05` per unit: full and declustered fits (all five methods), large-event checks, planes, depth fractions.

**Results**
- **Nothing moves more than the spread.** For every unit and method, the stats-05 rates above 5 and above 7 lie inside the stats-06 5–95 % band, and every change of b is under 1.645 sd.
- Completeness tables, Mmax and the b rule are unchanged: all own except Patagonia.
- **Large-event checks:** all pass, as in stats-05.
- **Interface:** N5 ×0.98, b 0.962 → 0.959. 2 178 → 2 291 events; more rows carry a weight below 1 now that weights are not rounded.
  - seg4: observed Mw ≥ 7 5.6 → 6.0 (1918 Copiapó now in seg4).
  - seg7: 8.4 → 9.2 (Acarí 2013 now interface).
  - Both pass.
- **Forearc:** N5 ×1.16, N7 ×1.18, b 1.038 → 1.032, inside the band. 426 → 896 events with weight > 0, from the unrounded weights (D-CLS-05). This is the +16 % the brief expected. The declustered branches move the same way (nearest neighbour N5 ×1.10).
- **In-slab shallow:** N5 ×1.04; observed Mw ≥ 7 3.6 → 2.6 (one event's weight moved to the forearc), still passing.
- **In-slab intermediate, Jujuy, arc, backarc, Patagonia:** unchanged (within 1 %).
- **Planes:**
  - Forearc normal / reverse 0.53 / 0.47 → 0.45 / 0.55 (91 by weight, was 79). The reverse mean is now 8° from the pick (was 35°): the new weight is mostly N–S thrusts.
  - In-slab shallow normal / reverse 0.55 / 0.45 → 0.51 / 0.49.
  - The other classes are unchanged.
- **Depths:** fractions unchanged (catalogue set 0.439, rh 0.475), although 41 616 of the 59 587 depth-set events changed σ. Why:
  - The depth model uses each event's depth as a point. σ enters only through the in-slab weight, which comes from the classification near the slab top.
  - ISC depths, which brought most of the new σ, are left out of the depth set (`depth.drop`). Potin carries 93 % of the weight, and only 316 depths in the set changed.
  - The 17 063 added events have small weights (median 0.05, 1 199 in total, +3 %) and sit about 2 km below the slab top. The fraction is the 95 % depth-below-top quantile, the deep tail, so they don't move it. They raise the top slice slightly (w1 median +0.01, up to +0.6 in a few cells).

### Outputs (run ids, paths)
- `runs/stats/stats-06/` (reads cat-16, data-08): the same files and figures as stats-05. `run.yaml` has `parts` for extend and planes.
- Log: `runs/stats/stats-06.log`.
- Trial, not used: `trials/stats05/compare.py`, with `compare_fits.csv`, `compare_npd.csv` and `compare_depth.csv`.

### Figures to look at
- `runs/stats/stats-06/figs/large_event_check.png` against stats-05: seg4 and seg7 observed counts up slightly, all pass.
- `runs/stats/stats-06/figs/ternary.png` against stats-05: the forearc reverse star sits on the cluster now.
- `runs/stats/stats-06/figs/fmd_classes.png` against stats-05: forearc counts.

### Decisions with Pablo
- "ALL CHANGES GOOD." Nothing moved beyond the spread.
- Depth fractions unchanged despite the new depth σ (explained under Depths): "keep the depth model as it is".

### Questions for Pablo
- None.

### Requests for other sessions
- Source-model session: take `stats-06` (in place of `stats-05`). `npd.csv` has the same classes, including `arc_north`; only the forearc and in-slab shallow type weights changed.

### Learnings (proposed lines)
- Unrounded class weights double the rows with weight > 0 in the mixed classes (forearc 426 → 896) and raise the forearc rate by about 16 %, inside the bootstrap band. The other units move by less than 4 %.

### Left to do
- Moment rates and geodetic construction (STATS_06), on stats-06.
