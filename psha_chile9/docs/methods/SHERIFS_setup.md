# SHERIFS: the original code and its environment

The multi-fault sources of the Liquiñe–Ofqui system are computed with SHERIFS as published (Chartier et al. 2017, 2019; `chartier_2019`), run unchanged. The psha_chile8 ports (`multifault.partition`, `sherifs13.py`) are not SHERIFS and are not used (CR handoff, 24 Nov: they lack one-system spending, the adaptive bin choice, the rupture weights, the target setting and the rerun to `fit_quality`).

## Code
- Repository: github.com/tomchartier/SHERIFS, commit `4c12b37` ("adding outside faults capability for multipoint bg", v1.3), cloned 26 Nov 2026 to `/data/PyCharmProjects/SHERIFS` (beside the model repository, not inside it; nothing in it is changed).
- The pipeline copies `1_SHERIFS.py` and `lib/` into the run folder (`runs/crustal/<id>/sherifs/`) and runs there, one input per branch (`psha9.crustal.multifault`).

## Environment
- conda `psha9_sherifs`: Python 3.10, numpy 1.23 (the code fails on numpy 2), scipy, matplotlib, shapely, geojson, toml, pandas, tk (tkinter is imported by the figure modules).
- Made with `conda create -n psha9_sherifs python=3.10 "numpy=1.23" scipy matplotlib shapely geojson toml pandas tk` (26 Nov 2026; numpy 1.23.5, scipy 1.15.2, matplotlib 3.10.9, shapely 2.1.2).
- Check: `python 1_SHERIFS.py input/Example/sherifs_in.toml` from a copy of the repository runs the Example in about 40 s.
- Run with `MPLBACKEND=Agg` and `OMP_NUM_THREADS=1`.

## Input layout (one run = one scaling law)
Written by `multifault.write_run` into `sherifs/data/<name>/` and `sherifs/input/<name>/`:
- `sections.geojson`: one LineString per Liquiñe–Ofqui trace with `si` (index), `up_s_d` 0, `lo_s_d` (the thickness), `dip`, `rake`, `oriented` "E", `Domain` "Active Shallow Crust", `shear_modulus` "30", `sr_min` = `sr_mean` = `sr_max` = the slip budget (ψ × slip rate, mm/yr), `model` "LOFS".
- `ruptures.txt`: `set <name>` then one line per multi-fault scenario with its fault indices.
- `bg_seismicity.txt`, `bg.geojson`, `Background_properties.txt`: the background workaround (below).
- `LT.toml`: `Models ["LOFS"]`, `MFD_shape [["GR", b]]`, `Background`, `scenario_set`, `Scaling_Laws [[law, "Area", "m"]]`.
- `sherifs_in.toml`: from the Example file with `Run_Name`, the paths, `option_bg "zone"`, `dsr`, `Mmin 6.0`, `Mmax_range [0, 10]`, `nb_sample 1`, `Random_seed`, figures off.

Output read: `<name>/ssm/lt_branches_id.txt` (branch ids) and `<name>/ssm/log_b_<id>/mfd_1.pkl`: `[bg, fault names, fault MFDs, scenario names, scenario MFDs, scenario Mmax, slip repartition]`, rates per 0.1 bin from Mmin; `<name>/ssm/log_b_<id>/ruptures.txt` maps a scenario to its faults.

## Workarounds, all in the input (none in the code)
- `option_bg "none"` crashes: a box zone around the traces with model "LOFS" is given as a MultiPolygon, with the on-fault share `BG_1`; the model does not use SHERIFS's background (the join is ours, D-CR-13).
- `Mmax_range` stays at `[0, 10]`: a tighter range makes SHERIFS redraw the scaling coefficients until every rupture fits.
- One scaling law per run: `Sources_Logic_Tree_Creator.py` line 501 applies the last law of `LT.toml` to every branch.
- `Shaw2009mod` reads an undefined variable in this commit and is not used.
- WC1994 (area) subtracts 0.13 for single faults, and magnitudes are rounded to 0.1: kept as in the code.
