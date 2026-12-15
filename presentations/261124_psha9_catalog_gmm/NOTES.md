# 261124 deck: psha_chile9 catalogue and GMMs

Built 24 Nov from `../261116_psha8_results/pres.tex` (title, style, voice and the psha_chile8 slides) and the brief `claude/BRIEF_deck_psha9_catalog_gmm.md` (project doc). 128 pages: 100 main, 28 backup.

## How it is built
- `pres.tex` is the source. The new figures are in `figures/`, copied unchanged from the psha_chile9 runs and trials and from `psha_chile8/gmm/figures/`. The large maps are JPEG (quality 88), and every figure is at most 2600 px wide. The GMM figures had their title line cropped.
- Old figures are read from `../261116_psha8_results/figures/` (`\graphicspath`). The old deck is not touched.
- Slides from psha_chile8 carry the tag "psha_chile8" at the top right (`\prev`). There are 53 of them: faults, hazard, logic tree, the comparisons with Cabello and Candia, the interface and in-slab models, the crustal background, and the magnitude error and depth-source slides.
- Magnitudes and relations: `cat-04` and `cat-15` give the same `magnitudes.csv` and `relations.json` (same md5), so the `cat-04` magnitude figures are the final ones.

## Choices taken while Pablo was away (24 Nov)
1. Forward against inverse regression is on a main slide, worded neutrally. The published relations (`relations_others`) are in the backup only (DECISIONS: co-authors or supplement).
2. The mechanism map (17g) and the magnitude map (cat-04) are used as they are, marked.
3. The logic tree is the 17 Nov version, marked psha_chile8.
4. Main weight on catalogue building, magnitudes, depths, classification and GMMs. Moment budget: three main slides, the rest in the backup.

## Suggestions: figures to add, redraw or remove
Redraw (psha_chile9 figures not yet in slide style):
- The psha_chile9 check figures use small fonts and a default style, not the pituPLOTS slides theme. That covers `mw_relations`, `mw_acceptance`, `mw_converted_vs_regional`, `mw_csn_outliers`, `compare_17g_*`, the calibration figures and the class figures. A slide-size redraw (bigger fonts, no inner titles) would help most on: conversions, acceptance, why ± 15 km, mechanism rule, events without a depth.
- `map_mw` (cat-04) and the mechanism map (17g): redraw on cat-15 / cat-17.
- `record_m85` was drawn before stats-09 (box version of rule H: seven segments 18 expected). With the Gaussian it is 11.9. Redraw from stats-09 before it goes to a main slide.
- `seg_limits_map` has a title inside (backup only).
- psha_chile8 slides that the psha_chile9 catalogue now changes:
  - "Magnitude errors" (`fig_sigma`) and "Where depths come from" (`fig_depth`): the depth order and the errors changed, so redraw on cat-15.
  - "Conversion: ours, Cabello and Candia", "b-value stability", "Fits: ours vs Cabello and Candia", "Large events from the small ones": still 16f / 17g. Rerun P1 on cat-15, or move to the backup (DECISIONS: no criticism of other catalogues).

Add:
- `psha_chile9/trials/method_review/fig_review.png`: every classification setting against cat-08 on the two blind tests. CAT_04 calls it the candidate validation figure for the paper. It is not in the brief, so I left it out; for a hazard expert it is the strongest single figure for the classification.
- Interface, in-slab and crustal source models on psha_chile9 once IF, IS and CR have built them (three slides are still psha_chile8).

Update:
- Logic tree: it differs from DECISIONS (23 Nov):
  - The rate model is now seismic or moment-constrained (rule H), not the χ branches.
  - The geometry is seven segments, not four.
  - Seismogenic thickness is fixed at 20 km (D-CR-12), while the tree has 10 / 20 km.
  - Secondary traces are 0.5 / 0.5 (D-CR-14), while the tree has them always in.
  - The fault pad for single faults is 1/3 each.
  - Truncation is 3σ until the co-authors set it.
- Hazard slides: psha_chile8 runs, marked. Replace after the first psha_chile9 runs.

Could go to the backup if the deck is too long:
- Sections north / centre / south (3 slides; all 14 sections are in the backup).
- "Between- and within-event variability", "Normalised residuals", "Residual trends: in-slab".
- "Class weights and Mmax pad", "b against the fit floor".
