# 261215 deck: meeting with Francisco Bravo (CSN)

Built 14 Dec 2026 from the preamble of `../261209_sergio/pres.tex` (foot line: Model, Comparison, Open points). 10 main slides, 3 backup. Text kept short; numbers and sources are in the `\note{}` of each slide.

- Compile: `pdflatex -output-directory=build pres.tex` twice, then copy `build/pres.pdf`.
- `figures/`, copied unchanged from psha_chile9:
  - `haz_map_pga475.jpg`: `figs/hazmap.py` on `runs/hazard/haz-19/tables/grid_proposed.csv`: the official layout, square-root colour scale from 0.01 to 1.6 g (the official map runs to 2 g on a log scale). JPEG, quality 88. The final grid `haz-23` was still running on 14 Dec; when it is in: `PYTHONPATH=../../psha_chile9/src python figs/hazmap.py haz-23`, then convert to JPEG and recompile.
  - `haz_shares.png`: `runs/hazard/haz-22/figs/shares/contribution_proposed.png`
  - `haz_curves_huasco.png`, `haz_curves_calama.png`, `haz_tornado_calama.png`: `runs/hazard/haz-22/figs/curves/proposed/`, `figs/tornado/`
  - `fig1_interface.png`, `fig2_inslab.png`, `fig3_bridge.png`, `cascade_steps.png`, `site_Huasco_coast.png`, `site_Calama.png`: `runs/compare/csn-02/figs/`
  - `logo_gfz.png`: from the 9 Dec deck
- Numbers in the notes from `orchestration/WATER.md`, Report WATERFALL_01 (haz-22).
- Questions on the slides are technical only. Co-authorship and Crempien's paper are for Pablo to raise in person.
