# 261215 deck: meeting with Francisco Bravo (CSN)

Built from the preamble of `../261209_sergio/pres.tex` (foot line: Model, Comparison, Open points). 11 main slides, 32 backup. Slides carry a figure and at most one line; numbers and sources are in the `\note{}` of each slide.

- Compile from this folder: `pdflatex -output-directory=build pres.tex` twice; the PDF is `build/pres.pdf`.
- Figures made here (nothing computed, tables of psha_chile9 only), with `PYTHONPATH=../../psha_chile9/src`:
  - `python figs/hazmap.py haz-23`: `haz_map_pga475`, `haz_map_sa10_475`, and the two maps with the CSN ground-motion models (`haz_map_csn_arteta`, `haz_map_csn_nga`; the deck uses their south panel, cropped). Square-root colour scale. Saved as PNG; the deck reads JPEG copies (quality 88).
  - `python figs/compare.py`: `fig1_interface`, `fig2_inslab`, `fig3_bridge`, `cascade_coast`, `cascade_inland`, `site_*`, `gm_cb15_vs30`, from `runs/compare/csn-02/tables/`. The drawing code is csn-02's `figs.py` with plain step names, no notes under the tables, the two scaling steps merged.
- Copied unchanged from `runs/hazard/haz-22/figs/`: `haz_shares` (shares/contribution_proposed), `haz_tornado_*`, `haz_tornado_matrix`; `curve_01..25` are `curves/proposed/<site>.png`, north to south, legend cropped.
- From `../261209_sergio/figures/` (earlier runs, methods unchanged): `cat_*`, `is_section_30S_crop`, `src_*`, `if_master`, `gm_bias_large`, `gm_dist_inslab`, `gm_arteta_scaling`.
- Step names: "rate fit" is csn-02's "rate method" (their rate fit against ours, both on our catalogue); "our rerun of their model" is the port; "our refit of their rates" is the reproduction step.
- No longer used, can be deleted from `figures/`: `cascade_steps.png`, `haz_curves_all.png`, `haz_curves_calama.png`, `haz_curves_huasco.png`, `haz_shares_csn_nga.png`.
- Questions on the slides are technical only. Co-authorship and Crempien's paper are for Pablo to raise in person.
